-- F5 body menu and the small status HUD.
local treatment = require("leonida.body.treatment")

local body_menu = {}

local function wound_state(b, w, now)
  if b:wound_bleed(w) > 0.05 then
    return string.format("bleeding %.1f ml/s", b:wound_bleed(w))
  end
  if w.infection >= b.med.INFECTED_AT then
    return "infected"
  end
  if w.tourniquet_at then
    return "tourniquet on"
  end
  return string.format("healing %d%%", math.floor(w.heal * 100))
end

local function treat_items(app, target)
  local b, lo = app.body:body(), app.gear:loadout()
  local now, at_home = app.clock:now(), app.gear:at_home()
  local items = {}
  for _, id in ipairs(treatment.options(b, target, now)) do
    local n = lo:count_item(id, at_home)
    items[#items + 1] = { label = b.med.items[id].name, detail = "x" .. n, action = function()
      local ok, reason = app.body:begin_treatment(id, target, app.host.time.now(), now, lo, at_home)
      if not ok then
        app.host.ui.notify(reason)
      end
      return ok and "close" or nil
    end }
  end
  if target.wound and target.wound.tourniquet_at then
    items[#items + 1] = { label = "Release tourniquet", action = function()
      treatment.release_tourniquet(target.wound)
      return "close"
    end }
  end
  if #items == 0 then
    items[1] = { label = "Nothing you carry helps here" }
  end
  return items
end

local function target_item(app, label, detail, target)
  return { label = label, detail = detail, action = function()
    return { title = label, items = treat_items(app, target) }
  end }
end

function body_menu.root(app)
  return function()
    local b = app.body:body()
    local now = app.clock:now()
    local med = b.med
    local items = {
      { label = "Blood", detail = string.format("%d%%", math.floor(b.data.blood / med.BLOOD_MAX * 100)) },
      { label = "Pain", detail = tostring(math.floor(app.body.pain)) },
    }
    for _, w in ipairs(b.data.wounds) do
      local label = med.wounds[w.kind].label .. ", " .. med.parts[w.part].label
      items[#items + 1] = target_item(app, label, wound_state(b, w, now), { wound = w })
    end
    for part, f in pairs(b.data.fractures) do
      items[#items + 1] = target_item(app, "Fracture, " .. med.parts[part].label,
        f.splinted and "splinted" or "unsplinted", { fracture = part })
    end
    items[#items + 1] = target_item(app, "Whole body (drugs, blood)", nil, { body = true })
    items[#items + 1] = { label = "Scars", detail = tostring(#b.data.scars) }
    return { title = "Body (" .. app.session.character .. ")", items = items }
  end
end

-- Bottom-left status, right of the minimap. Hidden when you're healthy.
function body_menu.draw_hud(app)
  local b = app.body:body()
  local labels = app.body:labels(app.clock:now())
  local blood = b.data.blood / b.med.BLOOD_MAX
  if #labels == 0 and blood > 0.99 then
    return
  end
  local x, y = 0.165, 0.80
  app.host.ui.rect(x, y, 0.12, 0.008, { 40, 10, 10, 200 })
  app.host.ui.rect(x, y, 0.12 * blood, 0.008, { 200, 30, 30, 255 })
  for i = 1, math.min(4, #labels) do
    app.host.ui.text(x, y + 0.006 + i * 0.022, labels[i], { scale = 0.3, color = { 255, 210, 200, 255 } })
  end
end

return body_menu

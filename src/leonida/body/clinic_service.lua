-- Clinics in the world: blips, unlocking, the treatment menu, paying,
-- and the clock jumping forward while you're under.
local clinic = require("leonida.body.clinic")
local util = require("leonida.core.util")

local service = {}
service.__index = service

function service.new(env)
  env.section.unlocked = env.section.unlocked or {}
  return setmetatable({ env = env, host = env.host, clinics = env.content.clinics, blips = {} }, service)
end

function service:visible(def)
  return self.env.flags:all(def.requires)
end

function service:is_unlocked(id, def)
  return def.unlock_price == nil or self.env.section.unlocked[id] == true
end

function service:refresh_blips()
  self:cleanup()
  for id, def in pairs(self.clinics) do
    if self:visible(def) then
      self.blips[id] = self.host.world.add_blip_coord(def.pos, { sprite = "clinic", name = def.name })
    end
  end
end

function service:cleanup()
  for id, b in pairs(self.blips) do
    self.host.world.remove_blip(b)
    self.blips[id] = nil
  end
end

function service:unlock(id, def)
  if not self.env.wallet:debit(def.unlock_price, "clinic:" .. id) then
    self.host.ui.notify("They want " .. util.format_money(def.unlock_price) .. " up front.")
    return
  end
  self.env.section.unlocked[id] = true
  self.env.on_change()
  self.host.ui.notify(def.name .. " will see you now.")
end

-- Pays, applies the treatment and moves the clock on.
function service:treat(def, price, run)
  if not self.env.wallet:debit(price, "clinic") then
    self.host.ui.notify("Not enough cash: " .. util.format_money(price))
    return nil
  end
  local body = self.env.body:body()
  run(body, self.env.clock:now())
  self.host.time.skip(def.minutes or 60)
  self.env.on_change()
  self.host.ui.notify(string.format("%s: done. %d game hours later.", def.name, math.floor((def.minutes or 60) / 60)))
  return "close"
end

function service:service_items(def)
  local body, now = self.env.body:body(), self.env.clock:now()
  local items = {}
  for _, sid in ipairs(clinic.available(body, def, now)) do
    local n, price = clinic.quote(body, def, sid, now)
    local label = clinic.SERVICES[sid].label .. (n > 1 and (" x" .. n) or "")
    items[#items + 1] = { label = label, detail = util.format_money(price), action = function()
      return self:treat(def, price, function(b, t) clinic.perform(b, def, sid, t) end)
    end }
  end
  return items
end

function service:buy_item(id)
  local item = self.env.content.medical.items[id]
  if not self.env.wallet:debit(item.price, "medical:" .. id) then
    self.host.ui.notify("Not enough cash for " .. item.name)
    return
  end
  local placed = self.env.gear:loadout():add_item(id, 1)
  self.host.ui.notify("Bought " .. item.name .. (placed.stash and ", sent to your stash" or ""))
  self.env.on_change()
end

function service:shop_items(def)
  local items = {}
  for _, id in ipairs(def.sells or {}) do
    local item = self.env.content.medical.items[id]
    items[#items + 1] = { label = "Buy " .. item.name, detail = util.format_money(item.price),
      action = function() self:buy_item(id) end }
  end
  return items
end

function service:menu(def)
  return function()
    local body, now = self.env.body:body(), self.env.clock:now()
    local items = {}
    local total = clinic.quote_all(body, def, now)
    if total > 0 then
      items[1] = { label = "Treat everything", detail = util.format_money(total), action = function()
        return self:treat(def, total, function(b, t) clinic.perform_all(b, def, t) end)
      end }
    end
    for _, item in ipairs(self:service_items(def)) do
      items[#items + 1] = item
    end
    local refused = clinic.refused_count(body, def)
    if refused > 0 then
      items[#items + 1] = { label = "They won't touch your gunshot wounds here", detail = tostring(refused) }
    end
    if #items == 0 then
      items[1] = { label = "Nothing for them to treat" }
    end
    for _, item in ipairs(self:shop_items(def)) do
      items[#items + 1] = item
    end
    return { title = def.name .. "   " .. util.format_money(self.env.wallet:balance()), items = items }
  end
end

function service:point(id, def)
  if not self:is_unlocked(id, def) then
    return { pos = def.pos, radius = 1.5,
      prompt = def.name .. "  retainer " .. util.format_money(def.unlock_price) .. "  [E] pay",
      use = function() self:unlock(id, def) end }
  end
  return { pos = def.pos, radius = 1.5, prompt = def.name .. "  [E] see the doctor",
    use = function() self.env.menu:open(self:menu(def)) end }
end

-- Provider for core.interact.
function service:points()
  local out = {}
  for id, def in pairs(self.clinics) do
    if self:visible(def) then
      out[#out + 1] = self:point(id, def)
    end
  end
  return out
end

return service

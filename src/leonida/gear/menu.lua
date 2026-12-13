-- F4 gear menu: what you're wearing, where each weapon sits, and moving
-- weapons and gear around. Stash access only at home.
local gear_menu = {}

local SLOT_ORDER = { "outer", "under_left", "chest", "armor", "belt_front", "belt_right", "belt_left",
  "belt_back", "thigh", "sling", "back", "carry", "legs", "ankle" }

local function where_label(lo, rec)
  if rec.where == "mount" then
    return lo.cat.items[lo.data.equipped[rec.slot]].name
  end
  return rec.where
end

local function weapon_targets(svc, rec)
  local lo, at_home = svc:loadout(), svc:at_home()
  local items = {}
  local function add(label, target)
    items[#items + 1] = { label = label, action = function()
      local ok, reason = lo:move_weapon(rec, target, at_home)
      svc.host.ui.notify(ok and "Moved" or reason)
      svc:push_weapons()
      svc.env.on_change()
      return ok and "close" or nil
    end }
  end
  for _, m in ipairs(lo:mounts()) do
    add("To " .. lo.cat.items[lo.data.equipped[m.slot]].name, { where = "mount", slot = m.slot, index = m.index })
  end
  add("Into bag", { where = "bag" })
  if at_home then
    add("Into stash", { where = "stash" })
  end
  return items
end

local function weapons_menu(svc)
  return function()
    local lo = svc:loadout()
    local items = {}
    for _, rec in ipairs(lo.data.weapons) do
      if rec.where ~= "stash" or svc:at_home() then
        items[#items + 1] = {
          label = lo.cat.weapons[rec.id].label, detail = where_label(lo, rec),
          action = function() return { title = "Move " .. lo.cat.weapons[rec.id].label, items = weapon_targets(svc, rec) } end,
        }
      end
    end
    return { title = "Weapons", items = items }
  end
end

local function wear_items(svc)
  local lo = svc:loadout()
  local items = {}
  for _, slot in ipairs(SLOT_ORDER) do
    local g = lo:gear(slot)
    if g then
      items[#items + 1] = { label = g.name, detail = "take off", action = function()
        lo:unequip(slot)
        svc:push_weapons()
        svc.env.on_change()
      end }
    end
  end
  for id, n in pairs(lo.data.owned) do
    if n > 0 then
      items[#items + 1] = { label = lo.cat.items[id].name, detail = "put on", action = function()
        lo:equip(id)
        svc.env.on_change()
      end }
    end
  end
  return items
end

local function space_detail(lo)
  return string.format("pockets %d free, bag %d free", lo:pocket_free(), lo:bag_free())
end

function gear_menu.root(svc)
  return function()
    local lo = svc:loadout()
    local items = {
      { label = "Weapons", detail = #lo.data.weapons .. " carried/stored", action = function() return weapons_menu(svc) end },
      { label = "Space", detail = space_detail(lo) },
      { label = "Armour", detail = tostring(lo:armor()) },
    }
    if svc:at_home() then
      items[#items + 1] = { label = "Change gear", action = function()
        return function() return { title = "Change gear", items = wear_items(svc) } end
      end }
      items[#items + 1] = { label = "Pack supplies from stash", action = function()
        lo:pack_from_stash()
        svc.env.on_change()
        svc.host.ui.notify("Packed what fits")
      end }
    end
    return { title = "Gear (" .. svc.env.session.character .. ")", items = items }
  end
end

return gear_menu

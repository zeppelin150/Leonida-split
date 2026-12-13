-- What one character wears and carries. Pure state and rules.
--
-- Weapons live in a mount (ready to draw), a bag (carried, not drawable)
-- or the home stash. Consumables live in pockets, bags or the stash.
-- The host only gives the character the weapons that sit in mounts.
local loadout = {}
loadout.__index = loadout

function loadout.new(data, catalog, item_space)
  data.equipped = data.equipped or {}
  data.owned = data.owned or {}
  data.weapons = data.weapons or {}
  data.pockets = data.pockets or {}
  data.bags = data.bags or {}
  data.stash = data.stash or {}
  return setmetatable({ data = data, cat = catalog, item_space = item_space or {} }, loadout)
end

-- Gear ---------------------------------------------------------------

function loadout:gear(slot)
  local id = self.data.equipped[slot]
  return id and self.cat.items[id] or nil
end

function loadout:add_gear(id)
  self.data.owned[id] = (self.data.owned[id] or 0) + 1
end

function loadout:equip(id)
  local item = self.cat.items[id]
  if not item or (self.data.owned[id] or 0) < 1 then
    return false, "you don't have that"
  end
  local current = self.data.equipped[item.slot]
  if current then
    self:unequip(item.slot)
  end
  self.data.owned[id] = self.data.owned[id] - 1
  self.data.equipped[item.slot] = id
  return true
end

-- Anything held by the removed gear goes to the stash.
function loadout:unequip(slot)
  local id = self.data.equipped[slot]
  if not id then
    return false
  end
  for _, w in ipairs(self.data.weapons) do
    if w.slot == slot then
      w.where, w.slot, w.mount = "stash", nil, nil
    end
  end
  self.data.equipped[slot] = nil
  self.data.owned[id] = (self.data.owned[id] or 0) + 1
  self:spill_bag_weapons()
  self:spill_items()
  return true
end

function loadout:spill_bag_weapons()
  for _, w in ipairs(self.data.weapons) do
    if w.where == "bag" and self:bag_free() < 0 then
      w.where = "stash"
    end
  end
end

function loadout:sum_gear(field)
  local total = 0
  for _, id in pairs(self.data.equipped) do
    total = total + (self.cat.items[id][field] or 0)
  end
  return total
end

function loadout:armor()
  return self:sum_gear("armor")
end

function loadout:move_rate()
  local rate = 1
  for _, id in pairs(self.data.equipped) do
    rate = rate * (self.cat.items[id].move_rate or 1)
  end
  return rate
end

-- Space ----------------------------------------------------------------

local function count_space(pool, sizes)
  local used = 0
  for id, n in pairs(pool) do
    used = used + n * (sizes[id] or 1)
  end
  return used
end

function loadout:pocket_free()
  return self:sum_gear("pockets") - count_space(self.data.pockets, self.item_space)
end

function loadout:bag_free()
  local used = count_space(self.data.bags, self.item_space)
  for _, w in ipairs(self.data.weapons) do
    if w.where == "bag" then
      used = used + self:weapon_space(w.id)
    end
  end
  return self:sum_gear("storage") - used
end

function loadout:weapon_space(id)
  local w = self.cat.weapons[id]
  return w and self.cat.weapon_space[w.class] or 2
end

-- Moves items that no longer fit after gear came off into the stash.
function loadout:spill_items()
  local pools = { { self.data.pockets, function() return self:pocket_free() end },
    { self.data.bags, function() return self:bag_free() end } }
  for _, pair in ipairs(pools) do
    local pool, free = pair[1], pair[2]
    for id, n in pairs(pool) do
      while free() < 0 and n > 0 do
        n = n - 1
        self.data.stash[id] = (self.data.stash[id] or 0) + 1
      end
      pool[id] = n > 0 and n or nil
    end
  end
end

require("leonida.gear.weapons").install(loadout)
require("leonida.gear.items").install(loadout)

return loadout

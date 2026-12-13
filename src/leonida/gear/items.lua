-- Consumables in pockets, bags and the home stash, installed onto the
-- loadout class. Pockets are quick to reach; bags add access time.
local items = {}

function items.item_size(self, id)
  return self.item_space[id] or 1
end

-- Puts n units somewhere: pockets, then bags, then the stash. Returns a
-- table of where they went, e.g. { pockets = 2, stash = 1 }.
function items.add_item(self, id, n)
  local placed = {}
  local size = self:item_size(id)
  for _ = 1, n or 1 do
    local where = "stash"
    if self:pocket_free() >= size then
      where = "pockets"
    elseif self:bag_free() >= size then
      where = "bags"
    end
    local pool = self.data[where]
    pool[id] = (pool[id] or 0) + 1
    placed[where] = (placed[where] or 0) + 1
  end
  return placed
end

function items.count_item(self, id, at_home)
  local n = (self.data.pockets[id] or 0) + (self.data.bags[id] or 0)
  if at_home then
    n = n + (self.data.stash[id] or 0)
  end
  return n
end

local ACCESS_ORDER = { "pockets", "bags", "stash" }

-- Removes one unit and returns the pool it came from, or nil.
function items.take_item(self, id, at_home)
  for _, where in ipairs(ACCESS_ORDER) do
    local pool = self.data[where]
    if (where ~= "stash" or at_home) and (pool[id] or 0) > 0 then
      pool[id] = pool[id] - 1
      if pool[id] == 0 then
        pool[id] = nil
      end
      return where
    end
  end
  return nil
end

-- Extra seconds to dig an item out of a bag.
function items.access_time(self, where)
  if where ~= "bags" then
    return 0
  end
  local worst = 0
  for _, id in pairs(self.data.equipped) do
    worst = math.max(worst, self.cat.items[id].access or 0)
  end
  return worst
end

-- Moves everything that fits from the stash onto the body.
function items.pack_from_stash(self)
  for id, n in pairs(self.data.stash) do
    self.data.stash[id] = nil
    local placed = self:add_item(id, n)
    if placed.stash then
      self.data.stash[id] = placed.stash
    end
  end
end

function items.install(class)
  for k, v in pairs(items) do
    if k ~= "install" then
      class[k] = v
    end
  end
end

return items

-- Weapon placement rules, installed onto the loadout class.
-- A weapon record is { id, ammo, where = "mount"|"bag"|"stash", slot, mount }.
local weapons = {}

local function accepts(mount, class)
  for _, c in ipairs(mount.classes) do
    if c == class then
      return true
    end
  end
  return false
end

function weapons.mounts(self)
  local out = {}
  for slot, id in pairs(self.data.equipped) do
    for i, m in ipairs(self.cat.items[id].mounts or {}) do
      out[#out + 1] = { slot = slot, index = i, def = m }
    end
  end
  table.sort(out, function(a, b) return a.def.draw < b.def.draw end)
  return out
end

function weapons.occupant(self, slot, index)
  for _, w in ipairs(self.data.weapons) do
    if w.where == "mount" and w.slot == slot and w.mount == index then
      return w
    end
  end
  return nil
end

function weapons.class_of(self, id)
  local w = self.cat.weapons[id]
  return w and w.class or nil
end

function weapons.free_mount(self, class)
  for _, m in ipairs(self:mounts()) do
    if accepts(m.def, class) and not self:occupant(m.slot, m.index) then
      return m
    end
  end
  return nil
end

-- Places a new weapon: best free mount, then bag space. Returns the
-- record, or nil and a reason.
function weapons.stow_weapon(self, id, ammo)
  local class = self:class_of(id)
  if not class then
    return nil, "unknown weapon"
  end
  local rec = { id = id, ammo = ammo or 0 }
  local m = self:free_mount(class)
  if m then
    rec.where, rec.slot, rec.mount = "mount", m.slot, m.index
  elseif self:bag_free() >= self:weapon_space(id) then
    rec.where = "bag"
  else
    return nil, "no room"
  end
  self.data.weapons[#self.data.weapons + 1] = rec
  return rec
end

function weapons.stash_weapon(self, id, ammo)
  local rec = { id = id, ammo = ammo or 0, where = "stash" }
  self.data.weapons[#self.data.weapons + 1] = rec
  return rec
end

function weapons.find_weapon(self, id, where)
  for _, w in ipairs(self.data.weapons) do
    if w.id == id and (where == nil or w.where == where) then
      return w
    end
  end
  return nil
end

function weapons.remove_weapon(self, rec)
  for i, w in ipairs(self.data.weapons) do
    if w == rec then
      table.remove(self.data.weapons, i)
      return true
    end
  end
  return false
end

local function move_to_mount(self, rec, slot, index)
  local gear = self:gear(slot)
  local m = gear and gear.mounts and gear.mounts[index]
  if not m or not accepts(m, self:class_of(rec.id)) then
    return false, "doesn't fit there"
  end
  if self:occupant(slot, index) then
    return false, "that spot is taken"
  end
  rec.where, rec.slot, rec.mount = "mount", slot, index
  return true
end

local function move_to_bag(self, rec)
  if rec.where ~= "bag" and self:bag_free() < self:weapon_space(rec.id) then
    return false, "no bag space"
  end
  rec.where, rec.slot, rec.mount = "bag", nil, nil
  return true
end

-- target: { where = "mount", slot, index } | { where = "bag" } | { where = "stash" }
function weapons.move_weapon(self, rec, target, at_home)
  if (rec.where == "stash" or target.where == "stash") and not at_home then
    return false, "the stash is at home"
  end
  if target.where == "mount" then
    return move_to_mount(self, rec, target.slot, target.index)
  elseif target.where == "bag" then
    return move_to_bag(self, rec)
  end
  rec.where, rec.slot, rec.mount = "stash", nil, nil
  return true
end

function weapons.is_covered(self, slot)
  for _, id in pairs(self.data.equipped) do
    for _, s in ipairs(self.cat.items[id].covers or {}) do
      if s == slot then
        return true
      end
    end
  end
  return false
end

function weapons.conceal_of(self, rec)
  local m = self:gear(rec.slot).mounts[rec.mount]
  if self:is_covered(rec.slot) then
    return math.max(m.conceal, self.cat.COVERED_CONCEAL)
  end
  return m.conceal
end

-- Ready weapons with everything the host needs to show and draw them.
function weapons.drawable(self)
  local out = {}
  for _, w in ipairs(self.data.weapons) do
    if w.where == "mount" then
      local m = self:gear(w.slot).mounts[w.mount]
      out[#out + 1] = { id = w.id, ammo = w.ammo, draw = m.draw, visual = m.visual,
        conceal = self:conceal_of(w), hidden = self:is_covered(w.slot) }
    end
  end
  return out
end

-- 0 = nothing anyone could notice, 1 = a gun in plain sight.
function weapons.exposure(self, in_hand)
  if in_hand and self:find_weapon(in_hand, "mount") then
    return 1
  end
  local worst = 0
  for _, d in ipairs(self:drawable()) do
    worst = math.max(worst, 1 - d.conceal)
  end
  return worst
end

function weapons.draw_time(self, id)
  local rec = self:find_weapon(id, "mount")
  if not rec then
    return nil
  end
  return self:gear(rec.slot).mounts[rec.mount].draw
end

function weapons.install(class)
  for k, v in pairs(weapons) do
    if k ~= "install" then
      class[k] = v
    end
  end
end

return weapons

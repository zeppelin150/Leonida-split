-- Hypothetical GTA VI harness: shows holstered weapons on Lucia and Jason.
-- GTA VI keeps handguns concealed (they appear in hand) and shows long
-- guns on the back. This module adds visible holsters for handguns.
--
-- It talks to the game through a runtime adapter `rt` the GTA VI host
-- will implement with natives (docs/gta6/harness.md lists which):
--   rt.equip_garment(name) / rt.remove_garment(name)
--   rt.set_attach_point_visible(point, visible)
--   rt.weapon_at_attach_point(point) -> bool
--   rt.spawn_weapon_prop(weapon) -> handle | nil
--   rt.attach_prop(handle, bone, offset, rot)
--   rt.delete_prop(handle)
--
-- Two routes per mount. If the mount has a probed attach point, the game
-- renders the weapon itself (route A). Otherwise a prop is attached to a
-- bone (route B, like the GTA V host).
local harness = {}
harness.__index = harness

function harness.new(rt, map, log)
  return setmetatable({
    rt = rt, map = map, log = log or function() end,
    worn = {}, props = {}, visible_points = {},
  }, harness)
end

-- Garments ------------------------------------------------------------

function harness:wanted_garments(drawable, character)
  local want = {}
  for _, d in ipairs(drawable) do
    local mount = self.map.mounts[d.visual]
    local garment = mount and mount.garment and mount.garment[character]
    if garment then
      want[garment] = true
    end
  end
  return want
end

function harness:sync_garments(drawable, character)
  local want = self:wanted_garments(drawable, character)
  for name in pairs(self.worn) do
    if not want[name] then
      self.rt.remove_garment(name)
      self.worn[name] = nil
    end
  end
  for name in pairs(want) do
    if not self.worn[name] then
      self.rt.equip_garment(name)
      self.worn[name] = true
    end
  end
end

-- Weapons on the body ---------------------------------------------------

local function show_by_prop(self, d, mount)
  if self.props[d.id] then
    return
  end
  local handle = self.rt.spawn_weapon_prop(d.id)
  if handle then
    self.rt.attach_prop(handle, mount.bone, mount.offset, mount.rot)
    self.props[d.id] = handle
  end
end

-- Returns "point", id when the game shows it at an attach point,
-- "prop" when a prop shows it, or nil when it stays out of sight.
function harness:show_one(d, in_hand)
  local mount = self.map.mounts[d.visual]
  if not mount or mount.native or d.hidden or d.id == in_hand then
    return nil
  end
  if mount.attach_point then
    self.rt.set_attach_point_visible(mount.attach_point, true)
    return "point", mount.attach_point
  end
  show_by_prop(self, d, mount)
  return "prop"
end

function harness:clear_props(keep)
  for id, handle in pairs(self.props) do
    if not keep[id] then
      self.rt.delete_prop(handle)
      self.props[id] = nil
    end
  end
end

function harness:hide_points(keep)
  for point in pairs(self.visible_points) do
    if not keep[point] then
      self.rt.set_attach_point_visible(point, false)
      self.visible_points[point] = nil
    end
  end
end

-- drawable: from the gear loadout (id, visual, hidden). in_hand: weapon id.
function harness:show(drawable, in_hand, character)
  self:sync_garments(drawable, character)
  local keep_props, keep_points = {}, {}
  for _, d in ipairs(drawable) do
    local kind, point = self:show_one(d, in_hand)
    if kind == "point" then
      keep_points[point] = true
      self.visible_points[point] = true
    elseif kind == "prop" then
      keep_props[d.id] = true
    end
  end
  self:clear_props(keep_props)
  self:hide_points(keep_points)
end

function harness:draw_anim(visual)
  local mount = self.map.mounts[visual]
  return mount and mount.draw_anim or self.map.default_draw_anim
end

-- First PC session: find which attach points hold the player's weapons.
-- Holster a pistol, call this, and record the result in the map.
function harness:probe()
  local found = {}
  local lo, hi = self.map.probe_range[1], self.map.probe_range[2]
  for point = lo, hi do
    if self.rt.weapon_at_attach_point(point) then
      found[#found + 1] = point
    end
  end
  self.log("weapons found at attach points: " .. table.concat(found, ", "))
  return found
end

function harness:cleanup()
  self:clear_props({})
  self:hide_points({})
  for name in pairs(self.worn) do
    self.rt.remove_garment(name)
  end
  self.worn = {}
end

return harness

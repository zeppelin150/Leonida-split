-- Spawns mission groups (peds, vehicles), applies combat tiers, and tracks
-- every handle so the runner can clean up on pass, fail or unload.
local spawner = {}
spawner.__index = spawner

function spawner.new(env)
  return setmetatable({ env = env, entities = {}, blips = {}, groups = {} }, spawner)
end

-- Spreads `count` points evenly on a circle around the area centre.
function spawner.ring_point(area, i, count)
  local angle = (i - 1) / math.max(count, 1) * 2 * math.pi
  local r = area.radius or 0
  return { x = area.pos.x + math.cos(angle) * r, y = area.pos.y + math.sin(angle) * r, z = area.pos.z }
end

-- `vars` lets a group appear only when a condition holds, e.g. extra
-- guards when the alarm was not silenced during the hack.
function spawner.should_spawn(group, vars)
  if group.when and not vars[group.when] then
    return false
  end
  if group.unless and vars[group.unless] then
    return false
  end
  return true
end

function spawner:track(name, handle)
  self.entities[#self.entities + 1] = handle
  local list = self.groups[name]
  if not list then
    list = {}
    self.groups[name] = list
  end
  list[#list + 1] = handle
end

function spawner:arm_ped(ped, group)
  local world = self.env.host.world
  if group.weapon then
    world.give_weapon(ped, group.weapon, group.ammo or 500)
  end
  if group.tier then
    self.env.director:apply(ped, group.tier)
  end
  if group.hostile == false then
    return
  end
  if group.aware == false then
    world.guard(ped)
  else
    world.attack_player(ped)
  end
  self.blips[#self.blips + 1] = world.add_blip_entity(ped, { sprite = "enemy", colour = "red" })
end

function spawner:spawn_ped(group, i)
  local pos = spawner.ring_point(group.area, i, group.count or 1)
  local ped = self.env.host.world.spawn_ped(group.model, pos, group.heading or 0)
  if not ped then
    self.env.host.log("failed to spawn " .. tostring(group.model))
    return
  end
  self:track(group.group, ped)
  self:arm_ped(ped, group)
end

function spawner:spawn_vehicle(group, i)
  local pos = spawner.ring_point(group.area, i, group.count or 1)
  local veh = self.env.host.world.spawn_vehicle(group.model, pos, group.heading or 0)
  if veh then
    self:track(group.group, veh)
  end
end

function spawner:spawn_group(group, vars)
  if not spawner.should_spawn(group, vars) then
    return false
  end
  local fn = group.kind == "vehicle" and self.spawn_vehicle or self.spawn_ped
  for i = 1, group.count or 1 do
    fn(self, group, i)
  end
  if group.aware == false and self.env.awareness then
    self.env.awareness:watch(group.group, self.groups[group.group] or {})
  end
  return true
end

function spawner:spawn_all(groups, vars)
  for _, g in ipairs(groups or {}) do
    self:spawn_group(g, vars)
  end
end

function spawner:alive_in(names)
  local world = self.env.host.world
  local alive = 0
  for _, name in ipairs(names) do
    for _, h in ipairs(self.groups[name] or {}) do
      if world.exists(h) and not world.is_dead(h) then
        alive = alive + 1
      end
    end
  end
  return alive
end

-- delete = true removes everything (fail/abort); false hands the
-- entities back to the game so bodies and cars don't vanish on pass.
function spawner:cleanup(delete)
  local world = self.env.host.world
  for _, b in ipairs(self.blips) do
    world.remove_blip(b)
  end
  for _, h in ipairs(self.entities) do
    if world.exists(h) then
      if delete then
        world.delete(h)
      else
        world.release(h)
      end
    end
  end
  self.entities, self.blips, self.groups = {}, {}, {}
end

return spawner

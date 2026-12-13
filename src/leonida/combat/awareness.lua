-- Enemy awareness. Hostile groups can start unaware (standing guard,
-- loitering) and only turn on the player once they've made them.
--
-- Leonida is open-carry, so the law doesn't care what's on your hip.
-- Enemies do: a visible gun gets you made in seconds, a concealed one
-- lets you walk up close. Firing, or hurting one of them, ends it.
local awareness = {}
awareness.__index = awareness

awareness.SIGHT_RANGE = 35
awareness.HEARING_RANGE = 80
awareness.BASE_RATE = 0.04      -- per second per watcher, unarmed or concealed
awareness.EXPOSED_RATE = 0.55   -- added per second at exposure 1
awareness.DECAY = 0.05          -- per second while nobody is watching
awareness.MAX_WATCHERS = 3

function awareness.new(host, events)
  return setmetatable({ host = host, events = events, groups = {} }, awareness)
end

-- peds: handles already spawned and told to stand around.
function awareness:watch(name, peds)
  self.groups[name] = { peds = peds, level = 0, aware = false }
end

function awareness:is_aware(name)
  local g = self.groups[name]
  return g == nil or g.aware
end

function awareness:alert(name)
  local g = self.groups[name]
  if not g or g.aware then
    return
  end
  g.aware, g.level = true, 1
  for _, ped in ipairs(g.peds) do
    if self.host.world.exists(ped) and not self.host.world.is_dead(ped) then
      self.host.world.attack_player(ped)
    end
  end
  self.events:emit("awareness:alerted", { group = name })
end

-- Counts living members who can see the player, and notes if any was hurt.
function awareness:scan(g)
  local world = self.host.world
  local watchers, hurt = 0, false
  for _, ped in ipairs(g.peds) do
    if not world.exists(ped) or world.is_dead(ped) then
      hurt = true
    elseif world.sees_player(ped, awareness.SIGHT_RANGE) then
      watchers = watchers + 1
    end
  end
  return math.min(watchers, awareness.MAX_WATCHERS), hurt
end

function awareness:heard_shot()
  if not self.host.player.is_shooting() then
    return false
  end
  local pos = self.host.player.position()
  return #self.host.world.peds_near(pos, awareness.HEARING_RANGE) > 0
end

function awareness:step(name, g, dt, exposure, shot)
  local watchers, hurt = self:scan(g)
  if hurt or shot then
    self:alert(name)
    return
  end
  if watchers == 0 then
    g.level = math.max(0, g.level - awareness.DECAY * dt)
    return
  end
  local rate = (awareness.BASE_RATE + exposure * awareness.EXPOSED_RATE) * watchers
  g.level = g.level + rate * dt
  if g.level >= 1 then
    self:alert(name)
  end
end

-- exposure: 0-1 from the gear system (1 = gun in hand or in plain sight).
function awareness:tick(dt, exposure)
  local shot = nil
  for name, g in pairs(self.groups) do
    if not g.aware then
      if shot == nil then
        shot = self:heard_shot()
      end
      self:step(name, g, dt, exposure, shot)
    end
  end
end

-- Highest suspicion among unaware groups, for the HUD.
function awareness:suspicion()
  local worst = 0
  for _, g in pairs(self.groups) do
    if not g.aware then
      worst = math.max(worst, g.level)
    end
  end
  return worst
end

function awareness:clear()
  self.groups = {}
end

return awareness

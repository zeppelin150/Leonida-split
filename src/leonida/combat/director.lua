-- Applies combat profiles to mission spawns and, optionally, hardens
-- ambient cops and hostiles near the player. Work per frame is capped.
local profiles = require("leonida.combat.profiles")

local director = {}
director.__index = director

local SCAN_INTERVAL_MS = 750
local SCAN_RADIUS = 90
local MAX_APPLY_PER_SCAN = 6

function director.new(host, settings)
  return setmetatable({
    host = host,
    settings = settings,
    handled = {},
    next_scan = 0,
  }, director)
end

function director:multiplier()
  return self.settings.difficulty or 1
end

function director:apply(ped, tier)
  local profile = profiles.resolve(tier, self:multiplier())
  if not profile then
    self.host.log("unknown combat tier: " .. tostring(tier))
    return false
  end
  self.host.combat.apply(ped, profile)
  self.handled[ped] = true
  return true
end

function director:forget_dead()
  for ped in pairs(self.handled) do
    if not self.host.world.exists(ped) then
      self.handled[ped] = nil
    end
  end
end

function director:harden_ped(ped)
  local kind = self.host.world.ped_kind(ped)
  local tier = profiles.ambient[kind]
  if tier then
    self:apply(ped, tier)
    return true
  end
  self.handled[ped] = true
  return false
end

function director:scan_ambient()
  local pos = self.host.player.position()
  local peds = self.host.world.peds_near(pos, SCAN_RADIUS)
  local applied = 0
  for i = 1, #peds do
    if applied >= MAX_APPLY_PER_SCAN then
      return
    end
    local ped = peds[i]
    if not self.handled[ped] and self:harden_ped(ped) then
      applied = applied + 1
    end
  end
end

function director:tick(now)
  if not self.settings.harden_ambient or now < self.next_scan then
    return
  end
  self.next_scan = now + SCAN_INTERVAL_MS
  self:forget_dead()
  self:scan_ambient()
end

return director

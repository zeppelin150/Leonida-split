-- Maps core combat profiles onto GTA V ped natives through LuaV.
local combat = {}

-- Combat attribute ids from the community-documented GTA V list.
-- Verify in game; a wrong id is harmless but has no effect.
local ATTRIBUTES = {
  use_cover = { 0 },
  use_vehicles = { 1 },
  blind_fire = { 12 },
  flank = { 42 },
  no_flee = { 46, 58 },
  perfect_accuracy_bursts = { 72 },
}

local PATTERNS = {
  burst_short = "FIRING_PATTERN_SHORT_BURSTS",
  burst = "FIRING_PATTERN_BURST_FIRE",
  full_auto = "FIRING_PATTERN_FULL_AUTO",
}

local FLEE_ATTRIBUTE_CAN_FLEE = 2

local function apply_flags(ped, flags)
  for name, on in pairs(flags or {}) do
    for _, id in ipairs(ATTRIBUTES[name] or {}) do
      PED.SET_PED_COMBAT_ATTRIBUTES(ped, id, on == true)
    end
  end
  if flags and flags.no_flee then
    PED.SET_PED_FLEE_ATTRIBUTES(ped, FLEE_ATTRIBUTE_CAN_FLEE, false)
  end
  if flags and flags.no_critical_hits then
    PED.SET_PED_SUFFERS_CRITICAL_HITS(ped, false)
  end
end

local function apply_stats(ped, p)
  PED.SET_PED_ACCURACY(ped, p.accuracy)
  ENTITY.SET_ENTITY_MAX_HEALTH(ped, p.health)
  ENTITY.SET_ENTITY_HEALTH(ped, p.health, 0, 0)
  PED.SET_PED_ARMOUR(ped, p.armor)
  PED.SET_PED_COMBAT_ABILITY(ped, p.ability)
  PED.SET_PED_COMBAT_MOVEMENT(ped, p.movement)
  PED.SET_PED_SHOOT_RATE(ped, p.shoot_rate)
  PED.SET_PED_SEEING_RANGE(ped, p.see_range)
end

function combat.apply(ped, profile)
  apply_stats(ped, profile)
  local pattern = PATTERNS[profile.pattern]
  if pattern then
    PED.SET_PED_FIRING_PATTERN(ped, MISC.GET_HASH_KEY(pattern))
  end
  apply_flags(ped, profile.flags)
end

return combat

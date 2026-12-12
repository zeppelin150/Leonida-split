-- Enemy difficulty tiers. Numbers are game-agnostic intents; each host
-- maps them to its own functions (see hosts/*/combat.lua).
--
-- accuracy       0-100 hit chance
-- health         total health (player baseline is about 200)
-- armor          0-100
-- ability        0 poor, 1 average, 2 professional
-- movement       0 stationary, 1 defensive, 2 will advance, 3 will retreat
-- shoot_rate     percent of the default fire rate
-- see_range      metres
-- pattern        firing pattern name
-- flags          behaviour switches the host translates to combat attributes
local profiles = {}

profiles.tiers = {
  street = {
    accuracy = 30, health = 180, armor = 0, ability = 1, movement = 2,
    shoot_rate = 100, see_range = 60, pattern = "burst_short",
    flags = { use_cover = true },
  },
  crew = {
    accuracy = 45, health = 220, armor = 25, ability = 1, movement = 2,
    shoot_rate = 120, see_range = 80, pattern = "burst",
    flags = { use_cover = true, flank = true, use_vehicles = true },
  },
  pro = {
    accuracy = 60, health = 260, armor = 60, ability = 2, movement = 2,
    shoot_rate = 140, see_range = 100, pattern = "full_auto",
    flags = { use_cover = true, flank = true, blind_fire = true, no_flee = true },
  },
  elite = {
    accuracy = 75, health = 320, armor = 100, ability = 2, movement = 2,
    shoot_rate = 160, see_range = 120, pattern = "full_auto",
    flags = {
      use_cover = true, flank = true, blind_fire = true, no_flee = true,
      perfect_accuracy_bursts = true, no_critical_hits = true,
    },
  },
}

-- Ambient tiers used by the director when it hardens non-mission peds.
profiles.ambient = {
  cop = "crew",
  swat = "pro",
  army = "elite",
  hostile = "street",
}

local function scale_value(key, value, multiplier)
  if key == "accuracy" or key == "armor" then
    return math.min(100, math.floor(value * multiplier + 0.5))
  end
  if key == "health" or key == "shoot_rate" then
    return math.floor(value * multiplier + 0.5)
  end
  return value
end

-- Returns a copy of the named tier with numbers scaled by `multiplier`.
function profiles.resolve(name, multiplier)
  local base = profiles.tiers[name]
  if not base then
    return nil
  end
  local m = multiplier or 1
  local out = {}
  for k, v in pairs(base) do
    if type(v) == "number" then
      out[k] = scale_value(k, v, m)
    else
      out[k] = v
    end
  end
  out.tier = name
  return out
end

return profiles

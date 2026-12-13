-- Turns GTA V health and armour drops into damage events for the body
-- system: { amount, kind, part, armored }.
local damage = {}

-- Ped bone ids from the GTA V skeleton, mapped to body parts.
local BONE_PART = {
  [31086] = "head", [39317] = "head", [12844] = "head",
  [45509] = "arm_l", [61163] = "arm_l", [18905] = "arm_l", [64729] = "arm_l",
  [40269] = "arm_r", [28252] = "arm_r", [57005] = "arm_r", [10706] = "arm_r",
  [58271] = "leg_l", [63931] = "leg_l", [14201] = "leg_l",
  [51826] = "leg_r", [36864] = "leg_r", [52301] = "leg_r",
}

local BLADES = { "WEAPON_KNIFE", "WEAPON_MACHETE", "WEAPON_SWITCHBLADE", "WEAPON_BATTLEAXE", "WEAPON_BOTTLE", "WEAPON_DAGGER" }
local WEAPON_TYPE_MELEE = 1
local WEAPON_TYPE_ANY = 2

local last = { health = nil, armor = nil }

local function hit_by_blade(ped)
  for _, name in ipairs(BLADES) do
    if WEAPON.HAS_ENTITY_BEEN_DAMAGED_BY_WEAPON(ped, MISC.GET_HASH_KEY(name), 0) then
      return true
    end
  end
  return false
end

local function classify(ped)
  if hit_by_blade(ped) then
    return "blade"
  elseif WEAPON.HAS_ENTITY_BEEN_DAMAGED_BY_WEAPON(ped, 0, WEAPON_TYPE_MELEE) then
    return "melee"
  elseif WEAPON.HAS_ENTITY_BEEN_DAMAGED_BY_WEAPON(ped, 0, WEAPON_TYPE_ANY) then
    return "bullet"
  elseif PED.IS_PED_IN_ANY_VEHICLE(ped, false) then
    return "vehicle"
  end
  return "fall"
end

local function hit_part(ped)
  local ok, bone = PED.GET_PED_LAST_DAMAGE_BONE(ped, 0)
  if ok and bone then
    return BONE_PART[bone] or "torso"
  end
  return "torso"
end

local function clear(ped)
  ENTITY.CLEAR_ENTITY_LAST_DAMAGE_ENTITY(ped)
  WEAPON.CLEAR_ENTITY_LAST_WEAPON_DAMAGE(ped)
  PED.CLEAR_PED_LAST_DAMAGE_BONE(ped)
end

-- Called once per frame by the body service.
function damage.events()
  local ped = PLAYER.PLAYER_PED_ID()
  local health, armor = ENTITY.GET_ENTITY_HEALTH(ped), PED.GET_PED_ARMOUR(ped)
  local prev_h, prev_a = last.health or health, last.armor or armor
  last.health, last.armor = health, armor
  local lost_h, lost_a = prev_h - health, prev_a - armor
  if lost_h <= 0 and lost_a <= 0 then
    return {}
  end
  local ev = {
    amount = math.max(lost_h, 0) + math.max(lost_a, 0),
    kind = classify(ped), part = hit_part(ped), armored = lost_a > 0 and lost_h < 5,
  }
  clear(ped)
  return { ev }
end

-- Keeps the baseline in step when the mod changes health itself.
function damage.rebase()
  local ped = PLAYER.PLAYER_PED_ID()
  last.health, last.armor = ENTITY.GET_ENTITY_HEALTH(ped), PED.GET_PED_ARMOUR(ped)
end

return damage

-- The player's real weapons on GTA V: read and set the carried set, the
-- weapon in hand, and holstered weapon props attached to the body.
local arsenal = {}

local UNARMED = "WEAPON_UNARMED"

-- Where holstered weapons sit. Bone ids from the GTA V skeleton; offsets
-- and rotations are first guesses to tune in game.
local ANCHORS = {
  hip = { bone = 11816, pos = { 0.02, 0.0, 0.20 }, rot = { -90, 0, 90 } },
  shoulder = { bone = 24818, pos = { -0.05, 0.15, -0.12 }, rot = { 0, 90, 0 } },
  ankle = { bone = 63931, pos = { 0.10, 0.05, 0.0 }, rot = { 0, 90, 90 } },
  chest = { bone = 24818, pos = { 0.05, 0.18, 0.08 }, rot = { 0, 0, 180 } },
  back = { bone = 24818, pos = { 0.08, -0.18, 0.0 }, rot = { 0, 145, 0 } },
  belt_left = { bone = 11816, pos = { -0.05, 0.0, -0.20 }, rot = { -90, 0, -90 } },
  thigh = { bone = 51826, pos = { 0.0, 0.08, -0.12 }, rot = { 0, 90, 90 } },
  appendix = { bone = 11816, pos = { 0.12, 0.10, 0.02 }, rot = { -90, 0, 0 } },
}

local props = {}
local names_by_hash = {}

local function hash(name)
  local h = MISC.GET_HASH_KEY(name)
  names_by_hash[h] = name
  return h
end
hash(UNARMED)

-- candidates: weapon names the mod knows about.
function arsenal.weapons(candidates)
  local ped = PLAYER.PLAYER_PED_ID()
  local out = {}
  for _, name in ipairs(candidates) do
    local h = hash(name)
    if WEAPON.HAS_PED_GOT_WEAPON(ped, h, false) then
      out[#out + 1] = { id = name, ammo = WEAPON.GET_AMMO_IN_PED_WEAPON(ped, h) }
    end
  end
  return out
end

-- Makes the carried set exactly `list` among `candidates`. Weapons the
-- mod doesn't know (parachute, jerry can) are left alone.
function arsenal.set_weapons(list, candidates)
  local ped = PLAYER.PLAYER_PED_ID()
  local want = {}
  for _, w in ipairs(list) do
    want[w.id] = w.ammo or 0
  end
  for _, name in ipairs(candidates) do
    local h = hash(name)
    local has = WEAPON.HAS_PED_GOT_WEAPON(ped, h, false)
    if want[name] and not has then
      WEAPON.GIVE_WEAPON_TO_PED(ped, h, want[name], false, false)
    elseif not want[name] and has then
      WEAPON.REMOVE_WEAPON_FROM_PED(ped, h)
    end
  end
end

function arsenal.current_weapon()
  local h = WEAPON.GET_SELECTED_PED_WEAPON(PLAYER.PLAYER_PED_ID())
  return names_by_hash[h] or "OTHER"
end

function arsenal.equip_weapon(name)
  WEAPON.SET_CURRENT_PED_WEAPON(PLAYER.PLAYER_PED_ID(), hash(name), true)
end

local function spawn_prop(ped, name, anchor)
  local h = hash(name)
  WEAPON.REQUEST_WEAPON_ASSET(h, 31, 0)
  if not WEAPON.HAS_WEAPON_ASSET_LOADED(h) then
    return nil -- try again on the next sync
  end
  local obj = WEAPON.CREATE_WEAPON_OBJECT(h, 0, 0.0, 0.0, 0.0, true, 1.0, 0, 0, 0)
  local p, r = anchor.pos, anchor.rot
  ENTITY.ATTACH_ENTITY_TO_ENTITY(obj, ped, PED.GET_PED_BONE_INDEX(ped, anchor.bone),
    p[1], p[2], p[3], r[1], r[2], r[3], false, false, false, false, 2, true, 0)
  return obj
end

local function clear_prop(name)
  if props[name] and ENTITY.DOES_ENTITY_EXIST(props[name]) then
    ENTITY.DELETE_ENTITY(props[name])
  end
  props[name] = nil
end

-- list: drawable weapons from the gear system; hidden ones sit under a
-- jacket and get no prop. The weapon in hand is not shown holstered.
function arsenal.show_gear(list, in_hand)
  local ped = PLAYER.PLAYER_PED_ID()
  local want = {}
  for _, d in ipairs(list) do
    if not d.hidden and d.id ~= in_hand and ANCHORS[d.visual] then
      want[d.id] = d.visual
    end
  end
  for name in pairs(props) do
    if not want[name] then
      clear_prop(name)
    end
  end
  for name, visual in pairs(want) do
    if not props[name] then
      props[name] = spawn_prop(ped, name, ANCHORS[visual])
    end
  end
end

function arsenal.clear_props()
  for name in pairs(props) do
    clear_prop(name)
  end
end

return arsenal

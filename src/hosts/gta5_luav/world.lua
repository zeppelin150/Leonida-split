-- Spawning, blips, markers and ped queries on GTA V through LuaV.
-- LuaV passes booleans strictly: always pass true/false, never 0/1.
local world = {}

local MODEL_LOAD_FRAMES = 300
local PED_TYPE_MISSION = 26

-- Blip sprite and colour ids. Sprites are from the community blip list;
-- check them in game and adjust if any look wrong.
local SPRITES = {
  objective = 1, enemy = 1, job = 280, hacker = 521,
  property_for_sale = 374, property_owned = 40, computer_store = 521, clinic = 61,
}
local COLOURS = { red = 1, green = 2, blue = 3, yellow = 5, white = 0 }

local PED_KIND_BY_TYPE = { [6] = "cop", [27] = "swat", [29] = "army" }
local RELATIONSHIP_DISLIKE = 4

local function hash(name)
  return MISC.GET_HASH_KEY(name)
end

-- Blocks for a few frames while the model streams in. LuaV runs scripts
-- inside Script Hook V's fiber, so BUILTIN.WAIT(0) is safe here.
local function load_model(model)
  local h = hash(model)
  if not STREAMING.IS_MODEL_VALID(h) then
    return nil
  end
  STREAMING.REQUEST_MODEL(h)
  for _ = 1, MODEL_LOAD_FRAMES do
    if STREAMING.HAS_MODEL_LOADED(h) then
      return h
    end
    BUILTIN.WAIT(0)
  end
  return nil
end

function world.spawn_ped(model, pos, heading)
  local h = load_model(model)
  if not h then
    return nil
  end
  local ped = PED.CREATE_PED(PED_TYPE_MISSION, h, pos.x, pos.y, pos.z, heading or 0, false, true)
  STREAMING.SET_MODEL_AS_NO_LONGER_NEEDED(h)
  return ped ~= 0 and ped or nil
end

function world.spawn_vehicle(model, pos, heading)
  local h = load_model(model)
  if not h then
    return nil
  end
  local veh = VEHICLE.CREATE_VEHICLE(h, pos.x, pos.y, pos.z, heading or 0, false, true, false)
  STREAMING.SET_MODEL_AS_NO_LONGER_NEEDED(h)
  return veh ~= 0 and veh or nil
end

function world.delete(e)
  ENTITY.DELETE_ENTITY(e)
end

function world.release(e)
  ENTITY.SET_ENTITY_AS_NO_LONGER_NEEDED(e)
end

function world.exists(e)
  return ENTITY.DOES_ENTITY_EXIST(e)
end

function world.is_dead(e)
  return ENTITY.IS_ENTITY_DEAD(e, false)
end

function world.position(e)
  return ENTITY.GET_ENTITY_COORDS(e, true)
end

function world.give_weapon(ped, weapon, ammo)
  WEAPON.GIVE_WEAPON_TO_PED(ped, hash(weapon), ammo, false, true)
end

function world.attack_player(ped)
  PED.SET_PED_RELATIONSHIP_GROUP_HASH(ped, hash("HATES_PLAYER"))
  TASK.TASK_COMBAT_PED(ped, PLAYER.PLAYER_PED_ID(), 0, 16)
  PED.SET_PED_KEEP_TASK(ped, true)
end

local function name_blip(blip, name)
  HUD.BEGIN_TEXT_COMMAND_SET_BLIP_NAME("STRING")
  HUD.ADD_TEXT_COMPONENT_SUBSTRING_PLAYER_NAME(name)
  HUD.END_TEXT_COMMAND_SET_BLIP_NAME(blip)
end

local function style_blip(blip, opts)
  opts = opts or {}
  HUD.SET_BLIP_SPRITE(blip, SPRITES[opts.sprite] or 1)
  if opts.colour then
    HUD.SET_BLIP_COLOUR(blip, COLOURS[opts.colour] or 0)
  end
  if opts.name then
    name_blip(blip, opts.name)
  end
  if opts.route then
    HUD.SET_BLIP_ROUTE(blip, true)
  end
  return blip
end

function world.add_blip_coord(pos, opts)
  local blip = HUD.ADD_BLIP_FOR_COORD(pos.x, pos.y, pos.z)
  style_blip(blip, opts)
  if not (opts and opts.route) then
    HUD.SET_BLIP_AS_SHORT_RANGE(blip, true)
  end
  return blip
end

function world.add_blip_entity(e, opts)
  return style_blip(HUD.ADD_BLIP_FOR_ENTITY(e), opts)
end

function world.remove_blip(blip)
  if blip and HUD.DOES_BLIP_EXIST(blip) then
    HUD.REMOVE_BLIP(blip)
  end
end

-- Flat cylinder on the ground, type 1 in GTA V.
function world.draw_marker(pos, radius, color)
  local c = color or { 240, 200, 80, 110 }
  local d = (radius or 1) * 2
  GRAPHICS.DRAW_MARKER(1, pos.x, pos.y, pos.z - 1.0, 0, 0, 0, 0, 0, 0, d, d, 0.6,
    c[1], c[2], c[3], c[4], false, false, 2, false, "", "", false)
end

function world.peds_near(pos, radius)
  local out = {}
  local me = PLAYER.PLAYER_PED_ID()
  for _, ped in ipairs(worldGetAllPeds()) do
    if ped ~= me then
      local p = ENTITY.GET_ENTITY_COORDS(ped, true)
      local dx, dy = p.x - pos.x, p.y - pos.y
      if dx * dx + dy * dy <= radius * radius then
        out[#out + 1] = ped
      end
    end
  end
  return out
end

local LOS_TRACE = 17

function world.sees_player(ped, range)
  local me = PLAYER.PLAYER_PED_ID()
  local a, b = ENTITY.GET_ENTITY_COORDS(ped, true), ENTITY.GET_ENTITY_COORDS(me, true)
  local dx, dy, dz = a.x - b.x, a.y - b.y, a.z - b.z
  if dx * dx + dy * dy + dz * dz > range * range then
    return false
  end
  return ENTITY.HAS_ENTITY_CLEAR_LOS_TO_ENTITY(ped, me, LOS_TRACE)
end

-- Unaware enemies stand around until they make the player.
function world.guard(ped)
  TASK.TASK_START_SCENARIO_IN_PLACE(ped, "WORLD_HUMAN_GUARD_STAND", 0, true)
  PED.SET_PED_KEEP_TASK(ped, true)
end

function world.ped_kind(ped)
  if PED.IS_PED_A_PLAYER(ped) then
    return "player"
  end
  local kind = PED_KIND_BY_TYPE[PED.GET_PED_TYPE(ped)]
  if kind then
    return kind
  end
  if PED.GET_RELATIONSHIP_BETWEEN_PEDS(ped, PLAYER.PLAYER_PED_ID()) >= RELATIONSHIP_DISLIKE then
    return "hostile"
  end
  return "civilian"
end

return world

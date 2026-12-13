-- The player character on GTA V through LuaV.
local player = {}

function player.ped()
  return PLAYER.PLAYER_PED_ID()
end

function player.position()
  return ENTITY.GET_ENTITY_COORDS(PLAYER.PLAYER_PED_ID(), true)
end

function player.is_dead()
  return ENTITY.IS_ENTITY_DEAD(PLAYER.PLAYER_PED_ID(), false)
end

function player.wanted_level()
  return PLAYER.GET_PLAYER_WANTED_LEVEL(PLAYER.PLAYER_ID())
end

function player.set_wanted(level)
  local id = PLAYER.PLAYER_ID()
  PLAYER.SET_PLAYER_WANTED_LEVEL(id, level, false)
  PLAYER.SET_PLAYER_WANTED_LEVEL_NOW(id, false)
end

function player.clear_wanted()
  PLAYER.CLEAR_PLAYER_WANTED_LEVEL(PLAYER.PLAYER_ID())
end

-- The mod must never run inside GTA Online.
function player.in_online_session()
  return NETWORK.NETWORK_IS_SESSION_STARTED()
end

function player.is_shooting()
  return PED.IS_PED_SHOOTING(PLAYER.PLAYER_PED_ID())
end

function player.teleport(pos)
  PED.SET_PED_COORDS_KEEP_VEHICLE(PLAYER.PLAYER_PED_ID(), pos.x, pos.y, pos.z)
end

return player

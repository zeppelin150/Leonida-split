-- Applies body debuffs on GTA V: sprint, walk speed, injured walk, aim
-- shake, blood-loss blur, health regen, sepsis drain, collapse.
local damage = require("hosts.gta5_luav.damage")

local fx = {}

local INJURED_WALK = "move_m@injured"
local state = { limp = false, shake = 0, blur = 0, drain = 0 }

local function set_limp(ped, on)
  if on == state.limp then
    return
  end
  state.limp = on
  if on then
    STREAMING.REQUEST_ANIM_SET(INJURED_WALK)
    if STREAMING.HAS_ANIM_SET_LOADED(INJURED_WALK) then
      PED.SET_PED_MOVEMENT_CLIPSET(ped, INJURED_WALK, 1.0)
    else
      state.limp = false -- retry next frame
    end
  else
    PED.RESET_PED_MOVEMENT_CLIPSET(ped, 1.0)
  end
end

-- Only touch the camera when the shake changes by a noticeable step.
local function set_shake(amount)
  local step = math.floor(amount * 10 + 0.5) / 10
  if step == state.shake then
    return
  end
  state.shake = step
  if step <= 0 then
    CAM.STOP_GAMEPLAY_CAM_SHAKING(true)
  else
    CAM.SHAKE_GAMEPLAY_CAM("HAND_SHAKE", step)
  end
end

local function set_blur(amount)
  local step = math.floor(amount * 20 + 0.5) / 20
  if step == state.blur then
    return
  end
  state.blur = step
  if step <= 0 then
    GRAPHICS.CLEAR_TIMECYCLE_MODIFIER()
  else
    GRAPHICS.SET_TIMECYCLE_MODIFIER("damage")
    GRAPHICS.SET_TIMECYCLE_MODIFIER_STRENGTH(step)
  end
end

function fx.apply(e)
  local ped, pid = PLAYER.PLAYER_PED_ID(), PLAYER.PLAYER_ID()
  PLAYER.SET_PLAYER_SPRINT(pid, e.can_sprint)
  PED.SET_PED_MOVE_RATE_OVERRIDE(ped, e.move_rate)
  PLAYER.SET_PLAYER_HEALTH_RECHARGE_MULTIPLIER(pid, e.regen)
  set_limp(ped, e.limp)
  set_shake(e.aim_shake)
  set_blur(e.blur)
end

-- Sepsis drains fractional health; it builds up until a whole point.
function fx.damage(amount)
  state.drain = state.drain + amount
  if state.drain < 1 then
    return
  end
  local ped = PLAYER.PLAYER_PED_ID()
  local whole = math.floor(state.drain)
  state.drain = state.drain - whole
  ENTITY.SET_ENTITY_HEALTH(ped, math.max(0, ENTITY.GET_ENTITY_HEALTH(ped) - whole), 0, 0)
  damage.rebase()
end

function fx.kill()
  ENTITY.SET_ENTITY_HEALTH(PLAYER.PLAYER_PED_ID(), 0, 0, 0)
end

function fx.stumble()
  PED.SET_PED_TO_RAGDOLL(PLAYER.PLAYER_PED_ID(), 1500, 2500, 0, false, false, false)
end

function fx.armor()
  return PED.GET_PED_ARMOUR(PLAYER.PLAYER_PED_ID())
end

function fx.set_armor(n)
  PED.SET_PED_ARMOUR(PLAYER.PLAYER_PED_ID(), n)
  damage.rebase()
end

return fx

-- Assembles the GTA V host table the core expects.
local player = require("hosts.gta5_luav.player")
local damage = require("hosts.gta5_luav.damage")
local body_fx = require("hosts.gta5_luav.body_fx")
local arsenal = require("hosts.gta5_luav.arsenal")

local function log(msg)
  print("[leonida] " .. tostring(msg))
end

player.damage_events = damage.events
player.apply_effects = body_fx.apply
player.damage = body_fx.damage
player.kill = body_fx.kill
player.stumble = body_fx.stumble
player.armor = body_fx.armor
player.set_armor = body_fx.set_armor
player.weapons = arsenal.weapons
player.set_weapons = arsenal.set_weapons
player.current_weapon = arsenal.current_weapon
player.equip_weapon = arsenal.equip_weapon
player.show_gear = arsenal.show_gear
-- GTA V has no bandage pieces to put on the player; GTA VI will reuse
-- Jason's bandage assets per body part here.
player.show_dressings = function() end
-- GTA V has no Adrenaline item.
player.adrenaline_active = function() return false end

-- Undo anything the mod left on the character or screen.
local function cleanup()
  arsenal.clear_props()
  GRAPHICS.CLEAR_TIMECYCLE_MODIFIER()
  CAM.STOP_GAMEPLAY_CAM_SHAKING(true)
  PED.RESET_PED_MOVEMENT_CLIPSET(PLAYER.PLAYER_PED_ID(), 1.0)
  PED.SET_PED_MOVE_RATE_OVERRIDE(PLAYER.PLAYER_PED_ID(), 1.0)
  PLAYER.SET_PLAYER_HEALTH_RECHARGE_MULTIPLIER(PLAYER.PLAYER_ID(), 1.0)
end

return {
  name = "gta5_luav",
  -- GTA V lacks GTA VI's stealth detection, Focus bar and Adrenaline,
  -- so the mod provides its own versions here.
  features = { detection = false, focus = false, adrenaline = false },
  time = require("hosts.gta5_luav.time"),
  player = player,
  world = require("hosts.gta5_luav.world"),
  combat = require("hosts.gta5_luav.combat"),
  ui = require("hosts.gta5_luav.ui"),
  input = require("hosts.gta5_luav.input"),
  storage = require("hosts.gta5_luav.storage"),
  log = log,
  cleanup = cleanup,
}

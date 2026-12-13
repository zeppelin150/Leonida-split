local body_mod = require("leonida.body.state")
local effects = require("leonida.body.effects")
local treatment = require("leonida.body.treatment")
local rng = require("leonida.core.rng")
local med = require("leonida_content.medical")

local T = {}

local DAY = 24 * 60

local function new_body(seed)
  return body_mod.new({}, med, rng.new(seed or 3))
end

local function shot(b, part, amount, now)
  return b:take_damage({ kind = "bullet", part = part or "torso", amount = amount or 30 }, now or 0)[1]
end

function T.torso_shot_bleeds_out_in_minutes(t)
  local b = new_body()
  shot(b, "torso", 30)
  local seconds = 0
  while not b:is_dead() and seconds < 3600 do
    b:tick_real(1)
    seconds = seconds + 1
  end
  t.ok(b:is_dead(), "untreated torso shot is lethal")
  t.ok(seconds > 120 and seconds < 600, "between 2 and 10 minutes, got " .. seconds)
end

function T.bandage_slows_hemostatic_stops(t)
  local b = new_body()
  local w = shot(b, "torso", 30)
  local raw = b:wound_bleed(w)
  treatment.apply(b, "bandage", { wound = w }, 0)
  t.near(b:wound_bleed(w), raw * 0.15)
  treatment.apply(b, "hemostatic", { wound = w }, 0)
  t.eq(b:wound_bleed(w), 0)
end

function T.armor_turns_bullets_blunt(t)
  local b = new_body()
  local w = b:take_damage({ kind = "bullet", part = "torso", amount = 40, armored = true }, 0)[1]
  t.eq(w.kind, "blunt")
  t.eq(b:bleed_rate(), 0)
end

function T.small_hits_graze(t)
  local b = new_body()
  t.eq(shot(b, "arm_l", 10).kind, "graze")
end

function T.gunshot_takes_about_a_week_when_treated(t)
  local b = new_body()
  local w = shot(b, "leg_l", 20)
  for _, item in ipairs({ "hemostatic", "suture_kit", "disinfectant" }) do
    treatment.apply(b, item, { wound = w }, 0)
  end
  local days = 0
  while #b.data.wounds > 0 and days < 30 do
    b:tick_game(DAY, days * DAY)
    days = days + 1
  end
  t.ok(days >= 6 and days <= 9, "healed in " .. days .. " days")
  t.eq(#b.data.scars, 1, "gunshots always scar")
end

function T.unsutured_heals_much_slower(t)
  local b = new_body()
  local w = shot(b, "leg_l", 20)
  treatment.apply(b, "hemostatic", { wound = w }, 0)
  b:tick_game(7 * DAY, 0)
  t.ok(#b.data.wounds == 1, "still open after a week")
end

function T.dirty_open_wound_gets_infected(t)
  local b = new_body()
  local w = shot(b, "arm_r", 30)
  treatment.apply(b, "bandage", { wound = w }, 0)
  for h = 1, 48 do
    b:tick_game(60, h * 60)
  end
  t.ok(w.infection >= med.INFECTED_AT, "infection " .. w.infection)
  treatment.apply(b, "antibiotics", { body = true }, 48 * 60)
  local before = w.infection
  for h = 49, 60 do
    b:tick_game(60, h * 60)
  end
  t.ok(w.infection < before, "antibiotics reduce it")
end

function T.tourniquet_limbs_only(t)
  local b = new_body()
  local torso = shot(b, "torso", 30)
  local leg = shot(b, "leg_r", 30)
  t.ok(not treatment.can_use(b, "tourniquet", { wound = torso }, 0))
  t.ok(treatment.can_use(b, "tourniquet", { wound = leg }, 0))
end

function T.blood_regenerates_once_bleeding_stops(t)
  local b = new_body()
  b.data.blood = 3500
  b:tick_game(120, 120)
  t.ok(b.data.blood > 3500)
  shot(b, "torso", 30)
  local before = b.data.blood
  b:tick_game(60, 180)
  t.eq(b.data.blood, before, "no regen while bleeding")
end

function T.adrenaline_masks_pain_then_wears_off(t)
  local b = new_body()
  shot(b, "torso", 60)
  b:surge(0)
  local masked = b:pain(0, 1000)
  local full = b:pain(0, 61000)
  t.ok(masked < full * 0.5, "masked " .. masked .. " vs " .. full)
  b.data.painkillers_until = 100
  t.ok(b:pain(0, 61000) < full)
end

function T.debuffs_from_injuries(t)
  local b = new_body()
  local fx = effects.compute(b, 0, 1)
  t.ok(fx.can_sprint)
  t.eq(fx.regen, 1)
  b:add_fracture("leg_l")
  b.data.blood = 3000
  shot(b, "arm_r", 30)
  fx = effects.compute(b, b:pain(0, 999999), 1)
  t.ok(not fx.can_sprint, "broken leg")
  t.ok(fx.limp)
  t.ok(fx.move_rate < 0.6)
  t.eq(fx.regen, 0, "no regen with open wounds")
  t.ok(fx.blur > 0, "blood loss blurs")
  t.ok(fx.focus < 0.8)
  t.ok(fx.aim_shake > 0.5)
end

function T.splint_eases_fracture(t)
  local b = new_body()
  b:add_fracture("leg_l")
  local before = effects.compute(b, 0, 1).move_rate
  treatment.apply(b, "splint", { fracture = "leg_l" }, 0)
  t.ok(effects.compute(b, 0, 1).move_rate > before)
end

function T.hospital_stabilises_but_wounds_remain(t)
  local b = new_body()
  shot(b, "torso", 60)
  b.data.blood = 2100
  local fee = b:hospitalize(0)
  t.ok(fee >= med.HOSPITAL_BASE_FEE)
  t.eq(b:bleed_rate(), 0)
  t.ok(b.data.blood >= 4000)
  t.eq(#b.data.wounds, 1)
end

return T

-- Gear and body running together inside the app on the fake host.
local app_mod = require("leonida.app")
local content = require("leonida_content.init")
local fake = require("fake_host")

local T = {}

local function frame(app, h, ms)
  h.t = h.t + (ms or 100)
  app:tick()
  h.release_keys()
end

local function boot()
  local h = fake.new()
  local app = app_mod.new(h, content)
  frame(app, h)
  return app, h
end

function T.picked_up_pistol_is_holstered_and_drawn_slowly(t)
  local app, h = boot()
  h.pick_up("WEAPON_PISTOL", 30)
  frame(app, h, 600)
  local rec = app.gear:loadout():find_weapon("WEAPON_PISTOL")
  t.eq(rec.where, "mount", "lucia's shoulder holster")
  h.current = "WEAPON_PISTOL"
  frame(app, h, 16)
  t.eq(h.current, "WEAPON_UNARMED", "holstered while drawing")
  frame(app, h, 700)
  t.eq(h.current, "WEAPON_PISTOL", "drawn after the shoulder draw time")
end

function T.rifle_without_room_is_dropped(t)
  local app, h = boot()
  h.pick_up("WEAPON_CARBINERIFLE", 90)
  frame(app, h, 600)
  t.eq(app.gear:loadout():find_weapon("WEAPON_CARBINERIFLE"), nil)
  local still_has = false
  for _, w in ipairs(h.weapons) do
    if w.id == "WEAPON_CARBINERIFLE" then still_has = true end
  end
  t.ok(not still_has, "removed from the character")
end

function T.shot_bleeds_until_treated(t)
  local app, h = boot()
  h.shoot("torso", 30)
  frame(app, h)
  t.ok(app.body:body():bleed_rate() > 1)
  local before = app.body:body().data.blood
  frame(app, h, 1000)
  t.ok(app.body:body().data.blood < before)
  t.eq(h.fx.regen, 0)
  local w = app.body:body().data.wounds[1]
  local ok = app.body:begin_treatment("bandage", { wound = w }, h.t, app.clock:now(), app.gear:loadout(), false)
  t.ok(ok, "starter bandage")
  for _ = 1, 60 do frame(app, h, 100) end
  t.ok(w.bandaged_at ~= nil, "bandage applied after its time")
end

function T.bleeding_out_kills_then_hospital_bills(t)
  local app, h = boot()
  app.wallet:credit(10000)
  h.shoot("torso", 70)
  for _ = 1, 400 do
    frame(app, h, 1000)
    if h.dead then break end
  end
  t.ok(h.dead, "bled out")
  h.dead = false
  frame(app, h)
  t.ok(app.wallet:balance() < 10000, "hospital bill")
  t.eq(app.body:body():bleed_rate(), 0)
  t.ok(#app.body:body().data.wounds > 0, "still wounded")
end

function T.cop_notices_exposed_gun(t)
  local app, h = boot()
  app:swap_character() -- jason: hip holster, no jacket
  h.pick_up("WEAPON_PISTOL", 30)
  frame(app, h, 600)
  h.cops_seeing = 1
  for _ = 1, 10 do frame(app, h, 500) end
  t.eq(h.wanted, 1)
end

function T.concealed_gun_is_ignored(t)
  local app, h = boot() -- lucia: jacket over shoulder holster
  h.pick_up("WEAPON_PISTOL", 30)
  frame(app, h, 600)
  h.cops_seeing = 1
  for _ = 1, 10 do frame(app, h, 500) end
  t.eq(h.wanted, 0)
end

function T.armor_only_from_plate_carrier(t)
  local app, h = boot()
  h.armor_value = 100
  frame(app, h, 600)
  t.eq(h.armor_value, 0, "no carrier, no armour")
end

function T.pain_slows_hacking(t)
  local app, h = boot()
  app:give_starter_deck()
  h.shoot("torso", 70)
  frame(app, h, 61000)
  t.ok(app.body:focus() < 1)
end

return T

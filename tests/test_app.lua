-- End-to-end on the fake host: split the story, build a deck, buy parts,
-- and run Lucia's bank job through the terminal.
local app_mod = require("leonida.app")
local content = require("leonida_content.init")
local fake = require("fake_host")

local T = {}

local function frame(app, h, ms)
  h.t = h.t + (ms or 16)
  app:tick()
  h.release_keys()
end

local function type_line(app, h, line)
  h.type_text(line)
  frame(app, h)
  h.press("ENTER")
  frame(app, h)
end

local function wait_procs(app, h)
  for _ = 1, 600 do
    frame(app, h, 500)
    if app.console.session:running_count() == 0 then
      return
    end
  end
end

local function split(app)
  app:offer_branch()
  app.menu:activate() -- "Split up" is the first item
end

function T.boot_and_split(t)
  local h = fake.new()
  local app = app_mod.new(h, content)
  t.eq(app.branch:state(), "vanilla")
  split(app)
  t.eq(app.branch:state(), "split")
  t.ok(app.flags:has("deck.unlocked"))
  t.eq(app.ledger:owner_of("eclipse_towers"), "lucia")
  t.eq(app.ledger:owner_of("del_perro_heights"), "jason")
  t.ok(not app.menu:is_open())
end

function T.store_purchase_flow(t)
  local h = fake.new()
  local app = app_mod.new(h, content)
  split(app)
  app.wallet:credit(5000)
  h.pos = content.deck.stores.dd_mirror_park.pos
  h.press("E")
  frame(app, h)
  t.ok(app.menu:is_open(), "store menu opened")
  h.press("ENTER") -- first item
  frame(app, h)
  t.ok(app.deck:owns_part("scrap_frame"))
  t.eq(app.wallet:balance(), 4600)
end

function T.online_session_suspends(t)
  local h = fake.new()
  local app = app_mod.new(h, content)
  split(app)
  local before = h.live_blips()
  t.ok(before > 0)
  h.online = true
  frame(app, h)
  t.eq(h.live_blips(), 0, "blips removed online")
  h.online = false
  frame(app, h)
  t.ok(h.live_blips() > 0, "restored offline")
end

local function upgrade_deck(app)
  app:give_starter_deck()
  for _, id in ipairs({ "quantra_oc", "ram_128", "nvme_16", "mesh_relay", "crypto_l2", "milspec_shell" }) do
    app.deck:add_part(id)
    app.deck:install(id)
  end
  for _, id in ipairs({ "killswitch", "decryptor" }) do
    app.deck:add_program(id)
    app.deck:load_program(id)
  end
end

local function hack_bank(app, h)
  for _, n in ipairs({ "CCTV", "ALARM", "OPS" }) do
    type_line(app, h, "CRACK " .. n)
    wait_procs(app, h)
  end
  for _, line in ipairs({ "CONNECT CCTV", "LOOP CAM_*", "CONNECT ALARM", "DISABLE ALARM_MAIN", "CRACK VAULT" }) do
    type_line(app, h, line)
  end
  wait_procs(app, h)
  for _, line in ipairs({ "CONNECT VAULT", "DISABLE TIMELOCK", "OPEN DOOR_VAULT", "DECRYPT VAULT_LEDGER.ENC" }) do
    type_line(app, h, line)
  end
  wait_procs(app, h)
  type_line(app, h, "DOWNLOAD VAULT_LEDGER.ENC")
  wait_procs(app, h)
  type_line(app, h, "LOGOUT")
  h.press("ESC")
  frame(app, h)
end

function T.lucia_bank_job_end_to_end(t)
  local h = fake.new()
  local app = app_mod.new(h, content)
  split(app)
  upgrade_deck(app)
  local m = app.missions.lucia_01_night_deposit
  h.pos = m.start.pos
  h.press("E")
  frame(app, h)
  t.eq(app.runner.state, "running")
  h.pos = m.stages[1].objective.pos
  frame(app, h)
  t.eq(app.runner.stage_index, 2)
  h.press("J")
  frame(app, h)
  t.ok(app.console.visible, "deck open")
  hack_bank(app, h)
  frame(app, h)
  t.ok(app.runner.vars.alarm_silenced, "alarm silenced var")
  t.ok(not app.runner.vars.alarm_tripped)
  t.eq(app.runner.stage_index, 3)
  frame(app, h, 5000)
  frame(app, h)
  t.eq(app.runner.stage_index, 5, "no guards spawned, straight to getaway")
  frame(app, h)
  t.eq(app.runner.state, "passed")
  t.eq(app.wallet:balance(), m.reward)
end

function T.save_round_trip(t)
  local h = fake.new()
  local app = app_mod.new(h, content)
  split(app)
  app.wallet:credit(777)
  app:unload()
  local app2 = app_mod.new(h, content)
  t.eq(app2.branch:state(), "split")
  t.eq(app2.wallet:balance(), 777)
  t.eq(app2.ledger:owner_of("eclipse_towers"), "lucia")
end

return T

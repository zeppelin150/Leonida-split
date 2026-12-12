local definition = require("leonida.mission.definition")
local runner_mod = require("leonida.mission.runner")
local director_mod = require("leonida.combat.director")
local events = require("leonida.core.events")
local wallet = require("leonida.core.wallet")
local flags_mod = require("leonida.story.flags")
local spawner = require("leonida.mission.spawner")
local content = require("leonida_content.init")
local fake = require("fake_host")

local T = {}

local function env_for(h)
  return {
    host = h, events = events.new(), wallet = wallet.new({}), flags = flags_mod.new({}),
    director = director_mod.new(h, { difficulty = 1 }), content = content,
    session = { character = "jason" }, on_change = function() end,
  }
end

local function step(r, h, ms)
  h.t = h.t + (ms or 100)
  r:tick(h.t)
end

function T.content_missions_validate(t)
  local _, errors = definition.load_all(content.missions)
  t.eq(#errors, 0, table.concat(errors, "; "))
end

function T.validation_catches_bad_missions(t)
  local errs = definition.validate({ id = "x", title = "X", start = { pos = { x = 0, y = 0 } },
    stages = { { objective = { type = "teleport" } }, { objective = { type = "goto" } } } })
  t.eq(#errs, 2)
end

function T.spawn_conditions(t)
  t.ok(spawner.should_spawn({}, {}))
  t.ok(not spawner.should_spawn({ when = "a" }, {}))
  t.ok(spawner.should_spawn({ when = "a" }, { a = true }))
  t.ok(not spawner.should_spawn({ unless = "a" }, { a = true }))
end

function T.dock_work_full_run(t)
  local h = fake.new()
  local env = env_for(h)
  local r = runner_mod.new(env, {})
  local m = content.missions[1]
  t.ok(r:start(m, h.t))
  h.pos = m.stages[1].objective.pos
  step(r, h)
  t.eq(r.stage_index, 2)
  t.ok(r.spawner:alive_in({ "crew" }) == 5, "crew spawned")
  h.kill_all("ped")
  step(r, h)
  t.eq(r.stage_index, 3)
  for _ = 1, 80 do
    step(r, h, 1000)
  end
  t.ok(r.spawner:alive_in({ "wave1" }) + r.spawner:alive_in({ "wave2" }) > 0 or r.stage_index == 4, "waves came")
  t.eq(r.stage_index, 4)
  t.ok(h.wanted >= 2, "chase started")
  h.wanted = 0
  step(r, h)
  t.eq(r.state, "passed")
  t.eq(env.wallet:balance(), m.reward)
  t.ok(env.flags:has("fence.unlocked"))
  t.ok(r:is_completed(m.id))
end

function T.death_fails_and_cleans_up(t)
  local h = fake.new()
  local env = env_for(h)
  local r = runner_mod.new(env, {})
  local m = content.missions[1]
  r:start(m, h.t)
  h.pos = m.stages[1].objective.pos
  step(r, h)
  h.dead = true
  step(r, h)
  t.eq(r.state, "failed")
  local n = 0
  for _ in pairs(h.entities) do
    n = n + 1
  end
  t.eq(n, 0, "spawns deleted")
  t.eq(env.wallet:balance(), 0)
end

function T.result_returns_to_idle(t)
  local h = fake.new()
  local r = runner_mod.new(env_for(h), {})
  r:start(content.missions[1], h.t)
  r:abort(h.t)
  step(r, h, 6000)
  t.eq(r.state, "idle")
end

return T

-- Runs one mission at a time: stages in order, fail checks, rewards,
-- cleanup. States: idle, running, passed, failed.
local definition = require("leonida.mission.definition")
local spawner_mod = require("leonida.mission.spawner")
local util = require("leonida.core.util")

local runner = {}
runner.__index = runner

local RESULT_SHOW_MS = 5000

function runner.new(env, section)
  section.completed = section.completed or {}
  return setmetatable({ env = env, data = section, state = "idle" }, runner)
end

function runner:is_active()
  return self.state == "running"
end

function runner:is_completed(id)
  return self.data.completed[id] ~= nil
end

function runner:start(mission, now)
  if self.state == "running" then
    return false, "a job is already running"
  end
  self.mission = mission
  self.vars = {}
  self.stage_index = 0
  self.started_at = now
  self.spawner = spawner_mod.new(self.env)
  self.state = "running"
  self.env.host.ui.subtitle(mission.title, 4000)
  self.env.events:emit("mission:started", { id = mission.id })
  self:next_stage(now)
  return true
end

function runner:current_stage()
  return self.mission.stages[self.stage_index]
end

function runner:objective_module(stage)
  return definition.objectives[stage.objective.type]
end

function runner:finish_stage()
  local stage = self:current_stage()
  if not stage then
    return
  end
  local mod = self:objective_module(stage)
  if mod.finish then
    mod.finish(self, stage.objective)
  end
end

function runner:next_stage(now)
  self:finish_stage()
  self.stage_index = self.stage_index + 1
  local stage = self:current_stage()
  if not stage then
    self:pass(now)
    return
  end
  self.stage_state = {}
  self.hud = nil
  self.spawner:spawn_all(stage.spawns, self.vars)
  if stage.objective.label then
    self.env.host.ui.subtitle(stage.objective.label, 6000)
  end
  self:objective_module(stage).start(self, stage.objective, now)
end

function runner:check_fail()
  local fail = self.mission.fail or {}
  if fail.player_dead ~= false and self.env.host.player.is_dead() then
    return "you died"
  end
  for _, group in ipairs(fail.protect or {}) do
    if self.spawner:alive_in({ group }) == 0 then
      return group .. " were killed"
    end
  end
  return nil
end

function runner:tick(now)
  if self.state ~= "running" then
    self:tick_result(now)
    return
  end
  local reason = self:check_fail()
  if reason then
    self:fail(reason, now)
    return
  end
  local stage = self:current_stage()
  local status, why = self:objective_module(stage).tick(self, stage.objective, now)
  if status == "done" then
    self:next_stage(now)
  elseif status == "failed" then
    self:fail(why or "objective failed", now)
  end
end

function runner:end_mission(state, now)
  self:finish_stage()
  if self.env.awareness then
    self.env.awareness:clear()
  end
  self.state = state
  self.result_until = now + RESULT_SHOW_MS
  self.hud = nil
end

function runner:grant_rewards()
  local m = self.mission
  if m.reward and m.reward > 0 then
    self.env.wallet:credit(m.reward, "mission:" .. m.id)
  end
  for _, f in ipairs(m.sets_flags or {}) do
    self.env.flags:set(f)
  end
end

function runner:pass(now)
  local m = self.mission
  self:end_mission("passed", now)
  self.spawner:cleanup(false)
  self:grant_rewards()
  self.data.completed[m.id] = math.floor((now - self.started_at) / 1000)
  self.env.on_change()
  self.result_text = "JOB COMPLETE  " .. util.format_money(m.reward or 0)
  self.env.events:emit("mission:passed", { id = m.id })
end

function runner:fail(reason, now)
  self:end_mission("failed", now)
  self.spawner:cleanup(true)
  self.result_text = "JOB FAILED  " .. reason
  self.env.events:emit("mission:failed", { id = self.mission.id, reason = reason })
end

-- Abandon from the dev menu or on unload.
function runner:abort(now)
  if self.state == "running" then
    self:fail("abandoned", now or 0)
  end
end

function runner:tick_result(now)
  if self.result_until and now < self.result_until then
    self.env.host.ui.text(0.5, 0.42, self.result_text, { scale = 0.9, align = "center", color = { 255, 220, 120, 255 } })
  elseif self.state ~= "idle" and self.state ~= "running" then
    self.state = "idle"
  end
end

function runner:draw_hud()
  if self.state == "running" and self.hud then
    self.env.host.ui.text(0.5, 0.90, self.hud, { scale = 0.45, align = "center" })
  end
end

return runner

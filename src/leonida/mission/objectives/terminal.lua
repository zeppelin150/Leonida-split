-- Jack into a target network with the cyber deck and meet its goals.
-- { type = "terminal", target = "bank_great_ocean",
--   on_trace = "alarm" | "fail", alarm_wanted = 3, label = "..." }
--
-- The target's `effects` turn what the player did into mission vars,
-- e.g. alarm_silenced, which later stages can check with when/unless.
local o = {}

local JACK_KEY = "J"

function o.validate(obj)
  if not obj.target then
    return "terminal needs target"
  end
  return nil
end

local function target_def(run, obj)
  return run.env.content.targets[obj.target]
end

function o.start(run, obj)
  local def = target_def(run, obj)
  run.stage_state.phase = "approach"
  run.stage_state.blip = run.env.host.world.add_blip_coord(def.pos, { sprite = "hacker", colour = "green", route = true })
end

local function apply_effects(run, net)
  for _, e in ipairs(net.def.effects or {}) do
    if net:goal_met(e) then
      run.vars[e.var] = true
    end
  end
end

local function try_jack_in(run, obj)
  local host = run.env.host
  host.ui.help("[" .. JACK_KEY .. "] jack in with your deck")
  if not host.input.pressed(JACK_KEY) then
    return
  end
  local session, reason = run.env.console:open(target_def(run, obj), run.env.deck)
  if session then
    run.stage_state.phase = "connected"
  else
    host.ui.notify("Deck: " .. reason)
  end
end

local function on_traced(run, obj)
  run.vars.alarm_tripped = true
  if obj.on_trace == "fail" then
    return "failed", "you were traced"
  end
  run.env.host.player.set_wanted(obj.alarm_wanted or 3)
  return nil
end

-- Called once the player has dismissed a finished session.
local function settle(run, obj, session)
  apply_effects(run, session.net)
  local _, all_met = session:goals()
  if session.state == "traced" then
    local status, reason = on_traced(run, obj)
    if status then
      return status, reason
    end
  end
  if all_met then
    return "done"
  end
  run.stage_state.phase = "approach"
  run.env.host.ui.notify("Job not finished. Jack in again.")
  return "running"
end

function o.tick(run, obj)
  local console = run.env.console
  if run.stage_state.phase == "approach" then
    try_jack_in(run, obj)
    return "running"
  end
  local session = console.session
  if not session or session.state == "active" or console.visible then
    if session and not console.visible and session.state == "active" then
      run.env.host.ui.help("[F6] reopen deck")
    end
    return "running"
  end
  console:close()
  return settle(run, obj, session)
end

function o.finish(run)
  if run.stage_state.blip then
    run.env.host.world.remove_blip(run.stage_state.blip)
  end
  if run.env.console.session then
    run.env.console:close()
  end
end

return o

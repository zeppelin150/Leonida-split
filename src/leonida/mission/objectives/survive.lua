-- Stay alive for a duration while waves arrive.
-- { type = "survive", seconds = 90,
--   waves = { { at = 20, spawns = { group defs... } }, ... } }
local util = require("leonida.core.util")

local o = {}

function o.validate(obj)
  if type(obj.seconds) ~= "number" or obj.seconds <= 0 then
    return "survive needs seconds"
  end
  return nil
end

function o.start(run, obj, now)
  run.stage_state.started = now
  run.stage_state.next_wave = 1
end

local function release_waves(run, obj, elapsed)
  local waves = obj.waves or {}
  local i = run.stage_state.next_wave
  while waves[i] and elapsed >= waves[i].at do
    run.spawner:spawn_all(waves[i].spawns, run.vars)
    run.env.host.ui.notify(waves[i].message or "More of them are coming")
    i = i + 1
  end
  run.stage_state.next_wave = i
end

function o.tick(run, obj, now)
  local elapsed = (now - run.stage_state.started) / 1000
  release_waves(run, obj, elapsed)
  local left = obj.seconds - elapsed
  run.hud = "hold out " .. util.format_time(left * 1000)
  if left <= 0 then
    return "done"
  end
  return "running"
end

return o

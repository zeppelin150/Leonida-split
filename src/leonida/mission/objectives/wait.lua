-- A timed beat for staging: show a message, wait, move on.
-- { type = "wait", seconds = 4, message = "..." }
local o = {}

function o.validate(obj)
  if type(obj.seconds) ~= "number" then
    return "wait needs seconds"
  end
  return nil
end

function o.start(run, obj, now)
  run.stage_state.until_ms = now + obj.seconds * 1000
  if obj.message then
    run.env.host.ui.subtitle(obj.message, obj.seconds * 1000)
  end
end

function o.tick(run, obj, now)
  if now >= run.stage_state.until_ms then
    return "done"
  end
  return "running"
end

return o

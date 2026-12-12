-- Lose the cops. { type = "lose_wanted", min_level = 2 }
-- min_level raises the wanted level at the start if it is lower, so a
-- getaway always has a chase.
local o = {}

function o.validate()
  return nil
end

function o.start(run, obj)
  local player = run.env.host.player
  local min = obj.min_level or 0
  if min > 0 and player.wanted_level() < min then
    player.set_wanted(min)
  end
end

function o.tick(run)
  local level = run.env.host.player.wanted_level()
  run.hud = level > 0 and "lose the cops" or nil
  if level == 0 then
    return "done"
  end
  return "running"
end

return o

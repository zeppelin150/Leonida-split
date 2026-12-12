-- Reach a point. { type = "goto", pos = vec, radius = 6, label = "..." }
local util = require("leonida.core.util")

local o = {}

function o.validate(obj)
  if not obj.pos then
    return "goto needs pos"
  end
  return nil
end

function o.start(run, obj)
  local world = run.env.host.world
  run.stage_state.blip = world.add_blip_coord(obj.pos, { sprite = "objective", colour = "yellow", route = true })
end

function o.tick(run, obj)
  local pos = run.env.host.player.position()
  run.env.host.world.draw_marker(obj.pos, obj.radius or 6)
  if util.dist(pos, obj.pos) <= (obj.radius or 6) then
    return "done"
  end
  return "running"
end

function o.finish(run)
  if run.stage_state.blip then
    run.env.host.world.remove_blip(run.stage_state.blip)
  end
end

return o

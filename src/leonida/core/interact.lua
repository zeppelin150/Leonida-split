-- Shared "walk up and press E" handling for shops, properties, mission
-- starts and the deck workbench. Providers return candidate points; the
-- nearest active one in range gets the prompt.
--
-- point = { pos = vec, radius = number, prompt = string, use = function,
--           marker = bool }
local util = require("leonida.core.util")

local interact = {}
interact.__index = interact

local USE_KEY = "E"
local MARKER_DRAW_RANGE = 40

function interact.new(host)
  return setmetatable({ host = host, providers = {}, enabled = true }, interact)
end

function interact:add_provider(fn)
  self.providers[#self.providers + 1] = fn
end

function interact:collect()
  local all = {}
  for i = 1, #self.providers do
    local points = self.providers[i]() or {}
    for j = 1, #points do
      all[#all + 1] = points[j]
    end
  end
  return all
end

local function nearest(points, pos)
  local best, best_d = nil, math.huge
  for i = 1, #points do
    local p = points[i]
    local d = util.dist(p.pos, pos)
    if d <= (p.radius or 2) and d < best_d then
      best, best_d = p, d
    end
  end
  return best
end

function interact:draw_markers(points, pos)
  for i = 1, #points do
    local p = points[i]
    if p.marker ~= false and util.dist(p.pos, pos) < MARKER_DRAW_RANGE then
      self.host.world.draw_marker(p.pos, p.radius or 2, p.color)
    end
  end
end

function interact:tick()
  if not self.enabled then
    return
  end
  local pos = self.host.player.position()
  local points = self:collect()
  self:draw_markers(points, pos)
  local p = nearest(points, pos)
  if not p then
    return
  end
  self.host.ui.help(p.prompt)
  if self.host.input.pressed(USE_KEY) then
    p.use()
  end
end

return interact

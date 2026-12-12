-- Puts available jobs on the map and starts them when the player walks
-- into the start point and presses E.
local launcher = {}
launcher.__index = launcher

function launcher.new(env, missions, runner)
  return setmetatable({ env = env, missions = missions, runner = runner, blips = {} }, launcher)
end

function launcher:available(m)
  if self.runner:is_completed(m.id) and not m.repeatable then
    return false
  end
  if m.character and m.character ~= self.env.session.character then
    return false
  end
  return self.env.flags:all(m.requires)
end

function launcher:sorted_available()
  local out = {}
  for _, m in pairs(self.missions) do
    if self:available(m) then
      out[#out + 1] = m
    end
  end
  table.sort(out, function(a, b) return a.id < b.id end)
  return out
end

function launcher:cleanup()
  for id, blip in pairs(self.blips) do
    self.env.host.world.remove_blip(blip)
    self.blips[id] = nil
  end
end

function launcher:refresh_blips()
  self:cleanup()
  if self.runner:is_active() then
    return
  end
  for _, m in ipairs(self:sorted_available()) do
    self.blips[m.id] = self.env.host.world.add_blip_coord(m.start.pos, { sprite = "job", name = m.title })
  end
end

function launcher:start(m, now)
  local ok, reason = self.runner:start(m, now)
  if not ok then
    self.env.host.ui.notify(reason)
    return
  end
  self:cleanup()
end

-- Provider for core.interact.
function launcher:points()
  if self.runner:is_active() then
    return {}
  end
  local out = {}
  for _, m in ipairs(self:sorted_available()) do
    out[#out + 1] = {
      pos = m.start.pos, radius = m.start.radius or 2,
      prompt = m.title .. "  [E] start job",
      use = function() self:start(m, self.env.host.time.now()) end,
    }
  end
  return out
end

return launcher

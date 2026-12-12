-- Minimal publish/subscribe bus used to decouple systems.
local events = {}
events.__index = events

function events.new(log)
  return setmetatable({ handlers = {}, log = log }, events)
end

function events:on(name, fn)
  local list = self.handlers[name]
  if not list then
    list = {}
    self.handlers[name] = list
  end
  list[#list + 1] = fn
  return fn
end

function events:off(name, fn)
  local list = self.handlers[name]
  if not list then
    return
  end
  for i = #list, 1, -1 do
    if list[i] == fn then
      table.remove(list, i)
    end
  end
end

-- Handlers are isolated: one failing handler does not stop the others.
function events:emit(name, payload)
  local list = self.handlers[name]
  if not list then
    return
  end
  for i = 1, #list do
    local ok, err = pcall(list[i], payload)
    if not ok and self.log then
      self.log("event '" .. name .. "' handler failed: " .. tostring(err))
    end
  end
end

return events

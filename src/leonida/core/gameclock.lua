-- Turns the game's hour:minute clock into a running count of game
-- minutes, so wounds can take game days to heal across play sessions.
local gameclock = {}
gameclock.__index = gameclock

local DAY = 24 * 60

function gameclock.new(section)
  section.total = section.total or 0
  return setmetatable({ data = section, last = nil }, gameclock)
end

function gameclock:now()
  return self.data.total
end

-- Returns how many game minutes passed since the previous call. A wrap
-- past midnight counts forward; the first call after loading returns 0.
function gameclock:feed(hour, minute)
  local stamp = hour * 60 + minute
  if self.last == nil then
    self.last = stamp
    return 0
  end
  local delta = stamp - self.last
  if delta < 0 then
    delta = delta + DAY
  end
  self.last = stamp
  self.data.total = self.data.total + delta
  return delta
end

return gameclock

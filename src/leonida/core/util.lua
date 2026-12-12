-- Small helpers shared by the core. Pure Lua 5.1 / Luau subset.
local util = {}

function util.copy(t)
  local out = {}
  for k, v in pairs(t) do
    out[k] = v
  end
  return out
end

function util.deep_copy(value)
  if type(value) ~= "table" then
    return value
  end
  local out = {}
  for k, v in pairs(value) do
    out[util.deep_copy(k)] = util.deep_copy(v)
  end
  return out
end

-- Returns a new table with every key of `defaults` that `t` does not set.
function util.with_defaults(t, defaults)
  local out = util.copy(defaults)
  for k, v in pairs(t or {}) do
    out[k] = v
  end
  return out
end

function util.clamp(x, lo, hi)
  if x < lo then
    return lo
  end
  if x > hi then
    return hi
  end
  return x
end

function util.dist(a, b)
  local dx, dy, dz = a.x - b.x, a.y - b.y, (a.z or 0) - (b.z or 0)
  return math.sqrt(dx * dx + dy * dy + dz * dz)
end

function util.dist2d(a, b)
  local dx, dy = a.x - b.x, a.y - b.y
  return math.sqrt(dx * dx + dy * dy)
end

function util.vec(x, y, z)
  return { x = x, y = y, z = z or 0 }
end

function util.contains(list, value)
  for i = 1, #list do
    if list[i] == value then
      return true
    end
  end
  return false
end

function util.count_keys(t)
  local n = 0
  for _ in pairs(t) do
    n = n + 1
  end
  return n
end

function util.format_money(amount)
  local s = tostring(math.floor(amount))
  local sign = ""
  if string.sub(s, 1, 1) == "-" then
    sign = "-"
    s = string.sub(s, 2)
  end
  local out = s
  while true do
    local replaced, n = string.gsub(out, "^(%d+)(%d%d%d)", "%1,%2")
    out = replaced
    if n == 0 then
      break
    end
  end
  return sign .. "$" .. out
end

function util.format_time(ms)
  local total = math.floor(math.max(ms, 0) / 1000)
  local m = math.floor(total / 60)
  local s = total - m * 60
  return string.format("%d:%02d", m, s)
end

return util

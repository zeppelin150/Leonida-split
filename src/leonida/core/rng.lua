-- Seeded Park-Miller generator. Deterministic across Lua 5.1, LuaJIT and
-- Luau because it only uses double arithmetic below 2^53.
local rng = {}
rng.__index = rng

local MOD = 2147483647
local MUL = 48271

function rng.new(seed)
  local s = math.floor(seed or 1) % MOD
  if s <= 0 then
    s = s + MOD - 1
  end
  return setmetatable({ state = s }, rng)
end

function rng:next_raw()
  self.state = (self.state * MUL) % MOD
  return self.state
end

-- Float in [0, 1).
function rng:float()
  return (self:next_raw() - 1) / (MOD - 1)
end

-- Integer in [lo, hi].
function rng:int(lo, hi)
  return lo + math.floor(self:float() * (hi - lo + 1))
end

function rng:pick(list)
  return list[self:int(1, #list)]
end

return rng

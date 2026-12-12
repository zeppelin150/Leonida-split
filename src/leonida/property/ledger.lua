-- Property ownership state: what is owned, who owns it, daily income and
-- upkeep, and the uncollected stash at each property. No game calls.
local ledger = {}
ledger.__index = ledger

function ledger.new(section, catalog, wallet, on_change)
  section.owned = section.owned or {}
  section.stash = section.stash or {}
  section.day = section.day or 0
  section.last_hour = section.last_hour
  return setmetatable({
    data = section, catalog = catalog, wallet = wallet,
    on_change = on_change or function() end,
  }, ledger)
end

function ledger:get(id)
  return self.catalog[id]
end

function ledger:owner_of(id)
  return self.data.owned[id]
end

function ledger:is_owned(id)
  return self.data.owned[id] ~= nil
end

-- Returns ok, reason.
function ledger:can_buy(id, character, flags)
  local p = self.catalog[id]
  if not p then
    return false, "unknown property"
  end
  if self:is_owned(id) then
    return false, "already owned"
  end
  if p.owner and p.owner ~= character then
    return false, "not available to " .. tostring(character)
  end
  if p.requires and not flags:all(p.requires) then
    return false, "locked"
  end
  if not self.wallet:can_afford(p.price) then
    return false, "not enough cash"
  end
  return true
end

function ledger:buy(id, character, flags)
  local ok, reason = self:can_buy(id, character, flags)
  if not ok then
    return false, reason
  end
  self.wallet:debit(self.catalog[id].price, "property:" .. id)
  self.data.owned[id] = character
  self.data.stash[id] = 0
  self.on_change()
  return true
end

-- Grants a property for free (story homes after the time skip).
function ledger:grant(id, character)
  if not self.catalog[id] or self:is_owned(id) then
    return false
  end
  self.data.owned[id] = character
  self.data.stash[id] = 0
  self.on_change()
  return true
end

function ledger:settle_day()
  for id in pairs(self.data.owned) do
    local p = self.catalog[id]
    local net = (p and p.income or 0) - (p and p.upkeep or 0)
    self.data.stash[id] = (self.data.stash[id] or 0) + net
  end
  self.data.day = self.data.day + 1
  self.on_change()
end

-- Feed the in-game clock hour every so often; settles a day on wrap.
function ledger:on_clock(hour)
  local last = self.data.last_hour
  self.data.last_hour = hour
  if last ~= nil and hour < last then
    self:settle_day()
    return true
  end
  return false
end

-- Moves the stash into the wallet. Negative stash (upkeep debt) is paid
-- from the wallet if possible. Returns the amount moved.
function ledger:collect(id)
  local amount = self.data.stash[id] or 0
  if amount > 0 then
    self.wallet:credit(amount, "stash:" .. id)
  elseif amount < 0 then
    if not self.wallet:debit(-amount, "upkeep:" .. id) then
      return 0
    end
  end
  self.data.stash[id] = 0
  self.on_change()
  return amount
end

function ledger:owned_by(character)
  local out = {}
  for id, owner in pairs(self.data.owned) do
    if owner == character then
      out[#out + 1] = id
    end
  end
  table.sort(out)
  return out
end

return ledger

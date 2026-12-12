-- The mod's cash balance. Kept separate from the game's own money until a
-- host can read and write real character cash safely.
local wallet = {}
wallet.__index = wallet

function wallet.new(section, events, on_change)
  if section.balance == nil then
    section.balance = 0
  end
  return setmetatable({ data = section, events = events, on_change = on_change }, wallet)
end

function wallet:balance()
  return self.data.balance
end

function wallet:changed(delta, reason)
  if self.on_change then
    self.on_change()
  end
  if self.events then
    self.events:emit("wallet:changed", { delta = delta, reason = reason, balance = self.data.balance })
  end
end

function wallet:credit(amount, reason)
  if amount <= 0 then
    return false
  end
  self.data.balance = self.data.balance + amount
  self:changed(amount, reason)
  return true
end

function wallet:can_afford(amount)
  return self.data.balance >= amount
end

function wallet:debit(amount, reason)
  if amount <= 0 or not self:can_afford(amount) then
    return false
  end
  self.data.balance = self.data.balance - amount
  self:changed(-amount, reason)
  return true
end

return wallet

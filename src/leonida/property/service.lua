-- In-world side of property ownership: blips, purchase prompts and stash
-- collection. All state changes go through the ledger.
local util = require("leonida.core.util")

local service = {}
service.__index = service

local CLOCK_POLL_MS = 2000
local SPRITE_FOR_SALE = "property_for_sale"
local SPRITE_OWNED = "property_owned"

function service.new(host, ledger, flags, session)
  return setmetatable({
    host = host, ledger = ledger, flags = flags, session = session,
    blips = {}, next_clock = 0,
  }, service)
end

function service:visible(id, p)
  if self.ledger:is_owned(id) then
    return self.ledger:owner_of(id) == self.session.character
  end
  if p.owner and p.owner ~= self.session.character then
    return false
  end
  return self.flags:all(p.requires)
end

function service:refresh_blips()
  for id, blip in pairs(self.blips) do
    self.host.world.remove_blip(blip)
    self.blips[id] = nil
  end
  for id, p in pairs(self.ledger.catalog) do
    if self:visible(id, p) then
      local sprite = self.ledger:is_owned(id) and SPRITE_OWNED or SPRITE_FOR_SALE
      self.blips[id] = self.host.world.add_blip_coord(p.pos, { sprite = sprite, name = p.name })
    end
  end
end

function service:buy(id)
  local ok, reason = self.ledger:buy(id, self.session.character, self.flags)
  local p = self.ledger:get(id)
  if ok then
    self.host.ui.notify("Purchased " .. p.name .. " for " .. util.format_money(p.price))
    self:refresh_blips()
  else
    self.host.ui.notify("Can't buy " .. p.name .. ": " .. reason)
  end
end

function service:collect(id)
  local amount = self.ledger:collect(id)
  local p = self.ledger:get(id)
  if amount > 0 then
    self.host.ui.notify("Collected " .. util.format_money(amount) .. " from " .. p.name)
  elseif amount < 0 then
    self.host.ui.notify("Paid " .. util.format_money(-amount) .. " upkeep on " .. p.name)
  else
    self.host.ui.notify(p.name .. ": nothing to collect")
  end
end

function service:point_for(id, p)
  if self.ledger:is_owned(id) then
    local stash = self.ledger.data.stash[id] or 0
    return {
      pos = p.pos, radius = 1.5,
      prompt = p.name .. "  stash " .. util.format_money(stash) .. "  [E] collect",
      use = function() self:collect(id) end,
    }
  end
  return {
    pos = p.pos, radius = 1.5,
    prompt = p.name .. "  " .. util.format_money(p.price) .. "  [E] buy",
    use = function() self:buy(id) end,
  }
end

-- Provider for core.interact.
function service:points()
  local out = {}
  for id, p in pairs(self.ledger.catalog) do
    if self:visible(id, p) then
      out[#out + 1] = self:point_for(id, p)
    end
  end
  return out
end

function service:tick(now)
  if now < self.next_clock then
    return
  end
  self.next_clock = now + CLOCK_POLL_MS
  if self.ledger:on_clock(self.host.time.clock_hour()) then
    self.host.ui.notify("New day: property income added to your stashes")
  end
end

function service:cleanup()
  for id, blip in pairs(self.blips) do
    self.host.world.remove_blip(blip)
    self.blips[id] = nil
  end
end

return service

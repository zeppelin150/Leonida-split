local ledger = require("leonida.property.ledger")
local wallet = require("leonida.core.wallet")
local flags = require("leonida.story.flags")
local content = require("leonida_content.init")

local T = {}

local function setup(balance)
  local w = wallet.new({ balance = balance })
  local f = flags.new({})
  local l = ledger.new({}, content.properties, w)
  return l, w, f
end

function T.locked_until_split(t)
  local l, _, f = setup(1000000)
  local ok, reason = l:can_buy("vespucci_garage", "lucia", f)
  t.ok(not ok)
  t.eq(reason, "locked")
  f:set("story.split")
  t.ok(l:buy("vespucci_garage", "lucia", f))
end

function T.character_restriction(t)
  local l, _, f = setup(1000000)
  f:set("fence.unlocked")
  local ok = l:can_buy("sandy_trailer", "lucia", f)
  t.ok(not ok)
  t.ok(l:buy("sandy_trailer", "jason", f))
end

function T.needs_cash(t)
  local l, w, f = setup(100)
  f:set("story.split")
  local ok, reason = l:buy("vespucci_garage", "lucia", f)
  t.ok(not ok)
  t.eq(reason, "not enough cash")
  t.eq(w:balance(), 100)
end

function T.day_rollover_and_collect(t)
  local l, w, f = setup(85000)
  f:set("story.split")
  l:buy("vespucci_garage", "jason", f)
  t.eq(w:balance(), 0)
  l:on_clock(22)
  t.ok(not l:on_clock(23))
  t.ok(l:on_clock(1), "wrapped")
  t.eq(l.data.stash.vespucci_garage, 1500)
  t.eq(l:collect("vespucci_garage"), 1500)
  t.eq(w:balance(), 1500)
end

function T.upkeep_debt_paid_from_wallet(t)
  local l, w = setup(1000)
  l:grant("eclipse_towers", "lucia")
  l:settle_day()
  t.eq(l.data.stash.eclipse_towers, -150)
  l:collect("eclipse_towers")
  t.eq(w:balance(), 850)
end

function T.owned_by_character(t)
  local l = setup(0)
  l:grant("eclipse_towers", "lucia")
  l:grant("del_perro_heights", "jason")
  t.eq(l:owned_by("lucia")[1], "eclipse_towers")
  t.eq(#l:owned_by("jason"), 1)
end

return T

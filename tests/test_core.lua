local json = require("leonida.core.json")
local rng = require("leonida.core.rng")
local events = require("leonida.core.events")
local util = require("leonida.core.util")
local store = require("leonida.core.store")
local wallet = require("leonida.core.wallet")
local fake = require("fake_host")

local T = {}

function T.json_round_trip(t)
  local data = { a = 1, b = "two \"q\"\n", c = { 1, 2, 3 }, d = { x = true, y = false }, e = {} }
  local back = json.decode(json.encode(data))
  t.eq(back.a, 1)
  t.eq(back.b, data.b)
  t.eq(#back.c, 3)
  t.eq(back.d.y, false)
  t.eq(type(back.e), "table")
end

function T.json_rejects_garbage(t)
  t.ok(not pcall(json.decode, "{bad"), "should fail")
  t.ok(not pcall(json.decode, "[1,2] x"), "trailing chars")
end

function T.json_numbers(t)
  local back = json.decode(json.encode({ n = -12.5, big = 123456789 }))
  t.eq(back.n, -12.5)
  t.eq(back.big, 123456789)
end

function T.rng_is_deterministic(t)
  local a, b = rng.new(42), rng.new(42)
  for _ = 1, 20 do
    t.eq(a:int(1, 100), b:int(1, 100))
  end
  local r = rng.new(7)
  for _ = 1, 200 do
    local v = r:int(3, 5)
    t.ok(v >= 3 and v <= 5, "range")
  end
end

function T.events_isolate_failures(t)
  local logged = {}
  local bus = events.new(function(s) logged[#logged + 1] = s end)
  local hits = 0
  bus:on("x", function() error("boom") end)
  bus:on("x", function() hits = hits + 1 end)
  bus:emit("x", {})
  t.eq(hits, 1)
  t.eq(#logged, 1)
end

function T.format_helpers(t)
  t.eq(util.format_money(1234567), "$1,234,567")
  t.eq(util.format_money(-500), "-$500")
  t.eq(util.format_time(75000), "1:15")
end

function T.store_persists_and_throttles(t)
  local h = fake.new()
  local s = store.new(h.storage, 1)
  local sec = s:section("wallet", { balance = 5 })
  sec.balance = 99
  s:mark_dirty()
  s:tick(10000)
  t.ok(h.files.save_1 ~= nil, "written")
  local s2 = store.new(h.storage, 1)
  t.eq(s2:section("wallet").balance, 99)
  sec.balance = 1
  s:mark_dirty()
  s:tick(11000)
  t.eq(store.new(h.storage, 1):section("wallet").balance, 99, "throttled")
end

function T.store_survives_corrupt_file(t)
  local h = fake.new()
  h.files.save_1 = "{not json"
  local s = store.new(h.storage, 1, function() end)
  t.eq(type(s:section("x")), "table")
end

function T.wallet_rules(t)
  local w = wallet.new({})
  t.ok(not w:debit(10), "empty wallet")
  t.ok(w:credit(100))
  t.ok(not w:credit(-5), "no negative credit")
  t.ok(w:debit(40))
  t.eq(w:balance(), 60)
end

return T

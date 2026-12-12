local profiles = require("leonida.combat.profiles")
local director = require("leonida.combat.director")
local fake = require("fake_host")

local T = {}

function T.tiers_get_harder(t)
  local order = { "street", "crew", "pro", "elite" }
  for i = 2, #order do
    local a, b = profiles.tiers[order[i - 1]], profiles.tiers[order[i]]
    t.ok(b.accuracy > a.accuracy, order[i] .. " accuracy")
    t.ok(b.health >= a.health, order[i] .. " health")
  end
end

function T.multiplier_scales_and_caps(t)
  local p = profiles.resolve("elite", 2)
  t.eq(p.accuracy, 100)
  t.eq(p.armor, 100)
  t.eq(p.health, 640)
  t.eq(p.tier, "elite")
  t.eq(profiles.resolve("nope"), nil)
end

function T.ambient_hardening_respects_toggle_and_budget(t)
  local h = fake.new()
  local settings = { difficulty = 1, harden_ambient = false }
  local d = director.new(h, settings)
  for _ = 1, 10 do
    h.world.spawn_ped("cop", { x = 0, y = 0, z = 0 })
  end
  for id, e in pairs(h.entities) do
    e.ped_kind = (id % 2 == 0) and "cop" or "civilian"
  end
  d:tick(1000)
  t.eq(next(h.applied), nil, "off by default")
  settings.harden_ambient = true
  d:tick(2000)
  local n = 0
  for _, p in pairs(h.applied) do
    n = n + 1
    t.eq(p.tier, "crew")
  end
  t.eq(n, 5)
  local before = n
  d:tick(2100)
  n = 0
  for _ in pairs(h.applied) do
    n = n + 1
  end
  t.eq(n, before, "throttled between scans")
end

return T

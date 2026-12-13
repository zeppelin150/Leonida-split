-- Minimal test runner. Run from the repo root:
--   lua5.1 tests/run.lua      or      luajit tests/run.lua
package.path = "src/?.lua;src/?/init.lua;tests/?.lua;" .. package.path

local suites = {
  "test_core",
  "test_deck",
  "test_terminal",
  "test_property",
  "test_mission",
  "test_combat",
  "test_app",
  "test_gear",
  "test_body",
  "test_survival",
  "test_gta6_harness",
}

local t = { passed = 0, failed = 0 }

function t.eq(actual, expected, msg)
  if actual ~= expected then
    error((msg or "values differ") .. ": expected " .. tostring(expected) .. ", got " .. tostring(actual), 2)
  end
end

function t.ok(cond, msg)
  if not cond then
    error(msg or "expected true", 2)
  end
end

function t.near(actual, expected, tol, msg)
  if math.abs(actual - expected) > (tol or 1e-6) then
    error((msg or "not near") .. ": expected " .. expected .. ", got " .. actual, 2)
  end
end

local function run_suite(name)
  local suite = require(name)
  local names = {}
  for case in pairs(suite) do
    names[#names + 1] = case
  end
  table.sort(names)
  for _, case in ipairs(names) do
    local ok, err = pcall(suite[case], t)
    if ok then
      t.passed = t.passed + 1
    else
      t.failed = t.failed + 1
      print("FAIL " .. name .. "." .. case .. ": " .. tostring(err))
    end
  end
end

for _, name in ipairs(suites) do
  run_suite(name)
end

print(string.format("%d passed, %d failed", t.passed, t.failed))
if t.failed > 0 then
  os.exit(1)
end

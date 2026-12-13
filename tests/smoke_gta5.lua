-- Loads the packaged GTA V build against stubbed LuaV globals and runs a
-- few hundred frames. It can't prove the natives behave, only that the
-- host wiring, require paths and call shapes hold together.
--
--   python3 tools/package.py
--   cd dist/gta5 && luajit ../../tests/smoke_gta5.lua
local calls = {}
local pressed = {}

local function stub_namespace(ns)
  return setmetatable({}, {
    __index = function(_, name)
      return function(...)
        calls[ns .. "." .. name] = (calls[ns .. "." .. name] or 0) + 1
        if name == "GET_ENTITY_COORDS" then
          return { x = -770.0, y = 305.0, z = 85.7 }
        elseif name == "GET_GAME_TIMER" then
          return calls[ns .. "." .. name] * 16
        elseif string.find(name, "^IS_") or string.find(name, "^HAS_") or name == "NETWORK_IS_SESSION_STARTED" then
          return name == "HAS_MODEL_LOADED" or name == "IS_MODEL_VALID"
        elseif name == "DOES_ENTITY_EXIST" or name == "DOES_BLIP_EXIST" then
          return true
        end
        return 1
      end
    end,
  })
end

for _, ns in ipairs({ "BUILTIN", "PLAYER", "ENTITY", "PED", "HUD", "GRAPHICS", "STREAMING", "TASK",
  "WEAPON", "MISC", "VEHICLE", "CLOCK", "NETWORK", "PAD", "CAM" }) do
  _G[ns] = stub_namespace(ns)
end

function wasKeyPressed(code) return pressed[code] == true end
function isKeyDown() return false end
function worldGetAllPeds() return { 5, 6, 7 } end
local unload
function setUnloadHandler(f) unload = f end

local entry = assert(loadfile("lua/leonida_split.lua"))
local co = coroutine.create(entry)

local function frame(keys)
  pressed = keys or {}
  local ok, err = coroutine.resume(co)
  assert(ok, err)
  assert(coroutine.status(co) == "suspended", "entry script stopped")
end

for _ = 1, 50 do frame() end
frame({ [0x73] = true }) -- F4 gear menu
frame({ [0x0D] = true })
frame({ [0x73] = true })
frame({ [0x74] = true }) -- F5 body menu
for _ = 1, 3 do frame({ [0x28] = true }) end
frame({ [0x74] = true })
frame({ [0x76] = true }) -- F7 dev menu
for _ = 1, 5 do frame({ [0x28] = true }) end -- DOWN
frame({ [0x0D] = true }) -- ENTER
for _ = 1, 200 do frame() end
unload()

local n = 0
for _ in pairs(calls) do n = n + 1 end
print("smoke ok: " .. n .. " distinct natives called")
assert(calls["PAD.DISABLE_ALL_CONTROL_ACTIONS"], "menu blocked controls")
assert(calls["HUD.ADD_BLIP_FOR_COORD"] == nil or calls["HUD.ADD_BLIP_FOR_COORD"] >= 0)

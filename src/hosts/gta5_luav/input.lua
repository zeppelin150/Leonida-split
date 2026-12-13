-- Keyboard input through LuaV's key state functions (Windows virtual key
-- codes). typed() turns this frame's key presses into terminal characters.
local input = {}

local VK = {
  ENTER = 0x0D, BACK = 0x08, TAB = 0x09, ESC = 0x1B, UP = 0x26, DOWN = 0x28,
  E = 0x45, J = 0x4A, F4 = 0x73, F5 = 0x74, F6 = 0x75, F7 = 0x76, F8 = 0x77,
}
local VK_SHIFT = 0x10
local VK_SPACE = 0x20
local VK_MINUS = 0xBD
local VK_PERIOD = 0xBE
local VK_NUMPAD_MULTIPLY = 0x6A

function input.pressed(name)
  local code = VK[name]
  return code ~= nil and wasKeyPressed(code)
end

-- Characters that mean something different with shift held.
local SHIFTED = { ["8"] = "*", ["-"] = "_" }

local function char_for(code)
  if code >= 0x41 and code <= 0x5A then
    return string.char(code)
  end
  if code >= 0x30 and code <= 0x39 then
    return string.char(code)
  end
  local extra = { [VK_SPACE] = " ", [VK_MINUS] = "-", [VK_PERIOD] = ".", [VK_NUMPAD_MULTIPLY] = "*" }
  return extra[code]
end

local function apply_shift(c, shift)
  if shift and SHIFTED[c] then
    return SHIFTED[c]
  end
  return c
end

local TYPED_CODES = {}
for code = 0x30, 0x39 do TYPED_CODES[#TYPED_CODES + 1] = code end
for code = 0x41, 0x5A do TYPED_CODES[#TYPED_CODES + 1] = code end
TYPED_CODES[#TYPED_CODES + 1] = VK_SPACE
TYPED_CODES[#TYPED_CODES + 1] = VK_MINUS
TYPED_CODES[#TYPED_CODES + 1] = VK_PERIOD
TYPED_CODES[#TYPED_CODES + 1] = VK_NUMPAD_MULTIPLY

function input.typed()
  local out = {}
  local shift = isKeyDown(VK_SHIFT)
  for _, code in ipairs(TYPED_CODES) do
    if wasKeyPressed(code) then
      out[#out + 1] = apply_shift(char_for(code), shift)
    end
  end
  return out
end

return input

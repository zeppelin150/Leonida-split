-- Text, rectangles and HUD messages on GTA V through LuaV. Coordinates
-- are screen fractions with (0, 0) at the top left.
local ui = {}

local FONTS = { default = 0, mono = 0, title = 1 }
local JUSTIFY = { center = 0, left = 1, right = 2 }
local WHITE = { 255, 255, 255, 255 }

local function push_string(s)
  HUD.ADD_TEXT_COMPONENT_SUBSTRING_PLAYER_NAME(s)
end

local function set_alignment(align, x)
  local j = JUSTIFY[align or "left"] or 1
  HUD.SET_TEXT_JUSTIFICATION(j)
  if j == 2 then
    HUD.SET_TEXT_WRAP(0.0, x)
  end
end

function ui.text(x, y, s, opts)
  opts = opts or {}
  local c = opts.color or WHITE
  local scale = opts.scale or 0.35
  HUD.SET_TEXT_FONT(FONTS[opts.font or "default"] or 0)
  HUD.SET_TEXT_SCALE(scale, scale)
  HUD.SET_TEXT_COLOUR(c[1], c[2], c[3], c[4])
  set_alignment(opts.align, x)
  HUD.SET_TEXT_OUTLINE()
  HUD.BEGIN_TEXT_COMMAND_DISPLAY_TEXT("STRING")
  push_string(s)
  HUD.END_TEXT_COMMAND_DISPLAY_TEXT(x, y, 0)
end

-- DRAW_RECT takes the centre; the core passes the top-left corner.
function ui.rect(x, y, w, h, color)
  local c = color or WHITE
  GRAPHICS.DRAW_RECT(x + w / 2, y + h / 2, w, h, c[1], c[2], c[3], c[4], false)
end

function ui.notify(s)
  HUD.BEGIN_TEXT_COMMAND_THEFEED_POST("STRING")
  push_string(s)
  HUD.END_TEXT_COMMAND_THEFEED_POST_TICKER(false, true)
end

function ui.help(s)
  HUD.BEGIN_TEXT_COMMAND_DISPLAY_HELP("STRING")
  push_string(s)
  HUD.END_TEXT_COMMAND_DISPLAY_HELP(0, false, false, -1)
end

function ui.subtitle(s, ms)
  HUD.BEGIN_TEXT_COMMAND_PRINT("STRING")
  push_string(s)
  HUD.END_TEXT_COMMAND_PRINT(ms or 4000, true)
end

-- Called every frame while a menu or the terminal is open, so typing
-- doesn't also steer the character or open the pause menu.
function ui.block_controls()
  PAD.DISABLE_ALL_CONTROL_ACTIONS(0)
end

return ui

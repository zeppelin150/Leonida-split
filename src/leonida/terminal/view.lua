-- Draws a terminal session full screen with host rectangles and text.
-- Coordinates are screen fractions (0-1), which every host can support.
local view = {}

local BG = { 6, 12, 8, 235 }
local FG = { 120, 255, 150, 255 }
local DIM = { 70, 150, 90, 255 }
local WARN = { 255, 170, 60, 255 }
local DANGER = { 255, 70, 60, 255 }

local LEFT, TOP, WIDTH, HEIGHT = 0.06, 0.06, 0.88, 0.88
local LINE_H = 0.024
local SCALE = 0.32
local VISIBLE_LINES = 30

local function text(host, x, y, s, color)
  host.ui.text(x, y, s, { scale = SCALE, color = color, font = "mono" })
end

local function bar(host, x, y, w, frac, color)
  host.ui.rect(x, y, w, 0.010, { 30, 50, 35, 255 })
  host.ui.rect(x, y, w * math.max(0, math.min(1, frac)), 0.010, color)
end

local function trace_color(trace)
  if trace >= 75 then
    return DANGER
  elseif trace >= 40 then
    return WARN
  end
  return FG
end

local function draw_header(host, s)
  text(host, LEFT + 0.01, TOP + 0.01, s.net.def.name, FG)
  text(host, LEFT + 0.55, TOP + 0.01, "TRACE " .. math.floor(s.trace) .. "%", trace_color(s.trace))
  bar(host, LEFT + 0.55, TOP + 0.04, 0.14, s.trace / 100, trace_color(s.trace))
  text(host, LEFT + 0.71, TOP + 0.01, "BATT " .. math.floor(s.battery) .. "s", DIM)
  bar(host, LEFT + 0.71, TOP + 0.04, 0.14, s.battery / math.max(s.stats.session_seconds, 1), DIM)
end

local function draw_lines(host, s)
  local first = math.max(1, #s.lines - VISIBLE_LINES + 1)
  local y = TOP + 0.07
  for i = first, #s.lines do
    text(host, LEFT + 0.01, y, s.lines[i], FG)
    y = y + LINE_H
  end
end

local function draw_input(host, s, now)
  local cursor = (math.floor(now / 500) % 2 == 0) and "_" or " "
  local y = TOP + HEIGHT - 0.035
  host.ui.rect(LEFT, y - 0.005, WIDTH, 0.03, { 12, 24, 16, 255 })
  text(host, LEFT + 0.01, y, "> " .. s.input .. cursor, FG)
end

local function draw_footer(host)
  text(host, LEFT + 0.01, TOP + HEIGHT + 0.005,
    "ENTER run   TAB complete   UP/DOWN history   ESC hide deck", DIM)
end

function view.draw(host, s, now)
  host.ui.rect(LEFT, TOP, WIDTH, HEIGHT, BG)
  draw_header(host, s)
  draw_lines(host, s)
  if s.state == "active" then
    draw_input(host, s, now)
  end
  draw_footer(host)
end

return view

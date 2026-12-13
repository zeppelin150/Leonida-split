-- Owns the on-screen terminal: opens a session against a target, routes
-- keyboard input to it while visible, ticks it, and draws it.
local session_mod = require("leonida.terminal.session")
local view = require("leonida.terminal.view")
local util = require("leonida.core.util")

local console = {}
console.__index = console

function console.new(host)
  return setmetatable({ host = host, session = nil, visible = false, last = nil }, console)
end

-- Returns the session, or nil plus a reason the deck can't connect.
function console:open(target_def, deck)
  if not deck:is_operational() then
    return nil, "deck incomplete: missing " .. table.concat(deck:missing_slots(), ", ")
  end
  local stats = deck:stats()
  local dist = self:distance_to(target_def)
  if dist > stats.range then
    return nil, string.format("out of range (%dm, your NIC reaches %dm)", math.floor(dist), stats.range)
  end
  -- Pain and blood loss make hacking slower (focus comes from the body).
  stats.power = stats.power * (self.focus_fn and self.focus_fn() or 1)
  self.session = session_mod.new(target_def, stats, deck:loaded_programs())
  self.visible = true
  self.last = nil
  return self.session
end

function console:distance_to(target_def)
  return util.dist(self.host.player.position(), target_def.pos)
end

function console:close()
  self.session = nil
  self.visible = false
end

local KEY_ACTIONS = {
  ENTER = function(s) s:submit() end,
  BACK = function(s) s:backspace() end,
  TAB = function(s) s:complete() end,
  UP = function(s) s:history_step(-1) end,
  DOWN = function(s) s:history_step(1) end,
}

function console:handle_input()
  local input = self.host.input
  if input.pressed("ESC") then
    self.visible = false
    return
  end
  for key, fn in pairs(KEY_ACTIONS) do
    if input.pressed(key) then
      fn(self.session)
    end
  end
  local typed = input.typed()
  for i = 1, #typed do
    self.session:type_char(typed[i])
  end
end

function console:toggle()
  if self.session then
    self.visible = not self.visible
  end
end

-- Range is checked every frame: walking out of NIC range drops the link.
function console:check_range()
  local s = self.session
  if s.state == "active" and self:distance_to(s.net.def) > s.stats.range + 5 then
    s:print("!! SIGNAL LOST: moved out of range")
    s.state = "dropped"
  end
end

function console:tick(now)
  local s = self.session
  if not s then
    return
  end
  local dt = self.last and (now - self.last) / 1000 or 0
  self.last = now
  s:tick(dt)
  self:check_range()
  if self.visible then
    self.host.ui.block_controls()
    if s.state == "active" then
      self:handle_input()
    elseif self.host.input.pressed("ESC") or self.host.input.pressed("ENTER") then
      self.visible = false
    end
    view.draw(self.host, s, now)
  end
end

return console

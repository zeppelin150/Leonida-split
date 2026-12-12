-- One terminal session on a target network: typed input, command history,
-- output scrollback, background processes, trace and battery.
--
-- States: active -> done (logged out) | traced (trace hit 100) |
--         drained (battery ran out)
local network = require("leonida.terminal.network")
local commands = require("leonida.terminal.commands")

local session = {}
session.__index = session

local MAX_LINES = 200
local MAX_HISTORY = 30
local MAX_INPUT = 64

function session.new(target_def, deck_stats, loaded_programs)
  local self = setmetatable({
    net = network.new(target_def),
    stats = deck_stats,
    programs = loaded_programs,
    lines = {},
    input = "",
    history = {},
    history_pos = nil,
    procs = {},
    next_pid = 1,
    trace = 0,
    battery = deck_stats.session_seconds,
    state = "active",
    current = nil,
    spoof_used = false,
  }, session)
  self:print("LEONIDA//DECK  v0.1   link established: " .. target_def.name)
  self:print("type HELP for commands")
  self:connect_entry()
  return self
end

function session:connect_entry()
  local entry = self.net:node(self.net.def.entry)
  if entry and entry.cracked then
    self.current = entry.id
    self:print("connected to " .. entry.id)
  end
end

function session:print(text)
  self.lines[#self.lines + 1] = text
  if #self.lines > MAX_LINES then
    table.remove(self.lines, 1)
  end
end

function session:has_program(id)
  for i = 1, #self.programs do
    if self.programs[i] == id then
      return true
    end
  end
  return false
end

-- Trace rises with noisy actions; stealth (0-0.9) dampens it.
function session:add_trace(amount)
  local stealth = math.min(self.stats.stealth or 0, 0.9)
  self.trace = math.min(100, self.trace + amount * (1 - stealth))
end

-- Typing ------------------------------------------------------------

function session:type_char(c)
  if self.state ~= "active" or #self.input >= MAX_INPUT then
    return
  end
  self.input = self.input .. string.upper(c)
end

function session:backspace()
  self.input = string.sub(self.input, 1, -2)
end

function session:remember(line)
  if line ~= "" and self.history[#self.history] ~= line then
    self.history[#self.history + 1] = line
    if #self.history > MAX_HISTORY then
      table.remove(self.history, 1)
    end
  end
  self.history_pos = nil
end

function session:history_step(delta)
  if #self.history == 0 then
    return
  end
  local pos = self.history_pos or (#self.history + 1)
  pos = math.max(1, math.min(#self.history + 1, pos + delta))
  self.history_pos = pos
  self.input = self.history[pos] or ""
end

function session:submit()
  if self.state ~= "active" then
    return
  end
  local line = self.input
  self.input = ""
  self:remember(line)
  self:print("> " .. line)
  commands.run(self, line)
end

-- Tab completes the last word against commands and visible ids.
function session:complete()
  local head, last = string.match(self.input, "^(.-)(%S*)$")
  if last == "" then
    return
  end
  local candidates = commands.completions(self, head == "")
  for i = 1, #candidates do
    if string.sub(candidates[i], 1, #last) == last then
      self.input = head .. candidates[i]
      return
    end
  end
end

-- Processes ---------------------------------------------------------

function session:running_count()
  local n = 0
  for _ in pairs(self.procs) do
    n = n + 1
  end
  return n
end

-- Starts a background job. `noise` is trace per second while it runs.
function session:spawn(label, seconds, noise, on_done)
  if self:running_count() >= self.stats.processes then
    self:print("ERR: no free process slots (RAM)")
    return nil
  end
  local pid = self.next_pid
  self.next_pid = pid + 1
  self.procs[pid] = { pid = pid, label = label, total = seconds, left = seconds, noise = noise, on_done = on_done }
  self:print(string.format("[%d] %s started (%ds)", pid, label, math.ceil(seconds)))
  return pid
end

function session:kill(pid)
  if not self.procs[pid] then
    return false
  end
  self.procs[pid] = nil
  return true
end

function session:advance_proc(pid, p, dt)
  p.left = p.left - dt
  self:add_trace(p.noise * dt)
  if p.left <= 0 then
    self.procs[pid] = nil
    self:print(string.format("[%d] %s complete", pid, p.label))
    p.on_done()
  end
end

function session:update_state()
  if self.trace >= 100 then
    self.state = "traced"
    self:print("!! TRACE COMPLETE. CONNECTION SEVERED. SECURITY ALERTED.")
  elseif self.battery <= 0 then
    self.state = "drained"
    self:print("!! BATTERY DEPLETED")
  end
end

function session:tick(dt)
  if self.state ~= "active" then
    return
  end
  self.battery = self.battery - dt
  local pids = {}
  for pid in pairs(self.procs) do
    pids[#pids + 1] = pid
  end
  table.sort(pids)
  for i = 1, #pids do
    local p = self.procs[pids[i]]
    if p then
      self:advance_proc(pids[i], p, dt)
    end
  end
  self:update_state()
end

function session:logout()
  self.state = "done"
  self.procs = {}
end

function session:goals()
  return self.net:goals_status()
end

return session

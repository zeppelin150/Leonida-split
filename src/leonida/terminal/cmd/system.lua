-- HELP, STATUS, PS, KILL, CLEAR, GOALS, LOGOUT
local cmds = {}

local function help_line(name, cmd, available)
  local line = string.format("  %-10s %s", cmd.usage or name, cmd.help)
  if not available then
    line = line .. "  [needs " .. cmd.program .. "]"
  end
  return line
end

cmds.HELP = {
  usage = "HELP", help = "list commands",
  run = function(s)
    local commands = require("leonida.terminal.commands")
    s:print("available commands:")
    for _, name in ipairs(commands.sorted_names()) do
      local cmd = commands.registry[name]
      s:print(help_line(name, cmd, commands.available(s, cmd)))
    end
  end,
}

cmds.STATUS = {
  usage = "STATUS", help = "deck stats, trace and battery",
  run = function(s)
    local st = s.stats
    s:print(string.format("cpu power %.1f   ram %d procs   crypto lvl %d   stealth %d%%",
      st.power, st.processes, st.crypto, math.floor(st.stealth * 100)))
    s:print(string.format("trace %d%%   battery %ds   node %s",
      math.floor(s.trace), math.floor(s.battery), s.current or "none"))
  end,
}

cmds.PS = {
  usage = "PS", help = "list running processes",
  run = function(s)
    if s:running_count() == 0 then
      s:print("no processes running")
      return
    end
    for pid, p in pairs(s.procs) do
      local pct = math.floor((1 - p.left / p.total) * 100)
      s:print(string.format("  [%d] %-24s %3d%%", pid, p.label, pct))
    end
  end,
}

cmds.KILL = {
  usage = "KILL <pid>", help = "stop a process",
  run = function(s, args)
    local pid = tonumber(args[1] or "")
    if pid and s:kill(pid) then
      s:print("killed " .. pid)
    else
      s:print("ERR: no such process")
    end
  end,
}

cmds.CLEAR = {
  usage = "CLEAR", help = "clear the screen",
  run = function(s)
    s.lines = {}
  end,
}

cmds.GOALS = {
  usage = "GOALS", help = "show job objectives",
  run = function(s)
    local status = s:goals()
    if #status == 0 then
      s:print("no objectives on this job")
    end
    for _, g in ipairs(status) do
      s:print((g.met and "  [x] " or "  [ ] ") .. g.label)
    end
  end,
}

cmds.LOGOUT = {
  usage = "LOGOUT", help = "disconnect and close the deck",
  run = function(s)
    s:print("logging out...")
    s:logout()
  end,
}

return cmds

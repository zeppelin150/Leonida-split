-- Command dispatcher for the terminal. Each group module returns a table
-- of NAME -> { usage, help, program (optional), run(session, args) }.
local commands = {}

local GROUPS = {
  require("leonida.terminal.cmd.system"),
  require("leonida.terminal.cmd.net"),
  require("leonida.terminal.cmd.node"),
  -- Parenthesised: in Lua 5.4+ require returns a second value that a
  -- trailing call would add to the table.
  (require("leonida.terminal.cmd.ops")),
}

local registry = {}
for _, group in ipairs(GROUPS) do
  for name, cmd in pairs(group) do
    if type(cmd) == "table" and cmd.run then
      cmd.name = name
      registry[name] = cmd
    end
  end
end

commands.registry = registry

local function split(line)
  local out = {}
  for word in string.gmatch(line, "%S+") do
    out[#out + 1] = word
  end
  return out
end

function commands.available(session, cmd)
  return cmd.program == nil or session:has_program(cmd.program)
end

function commands.run(session, line)
  local args = split(string.upper(line))
  local name = table.remove(args, 1)
  if not name then
    return
  end
  local cmd = registry[name]
  if not cmd then
    session:print("unknown command '" .. name .. "'. type HELP")
    return
  end
  if not commands.available(session, cmd) then
    session:print("ERR: " .. name .. " needs the " .. cmd.program .. " program loaded on your deck")
    return
  end
  cmd.run(session, args)
end

function commands.sorted_names()
  local names = {}
  for name in pairs(registry) do
    names[#names + 1] = name
  end
  table.sort(names)
  return names
end

local function add_ids(out, list)
  for i = 1, #list do
    out[#out + 1] = list[i].id
  end
end

-- First word completes command names; later words complete ids.
function commands.completions(session, first_word)
  if first_word then
    return commands.sorted_names()
  end
  local out = {}
  add_ids(out, session.net:visible_nodes())
  if session.current then
    local devices, files = session.net:items_on(session.current)
    add_ids(out, devices)
    add_ids(out, files)
  end
  return out
end

return commands

-- SCAN, CONNECT, CRACK, SPOOF
local cmds = {}

local SCAN_NOISE = 1
local CONNECT_NOISE = 0.5
local SPOOF_AMOUNT = 25

-- Crack time grows with the square of node security and falls with CPU.
function cmds.crack_seconds(security, power)
  return 5 * security * security / math.max(power, 1)
end

function cmds.crack_noise(security)
  return 0.8 + 0.4 * security
end

local function node_label(n)
  local status = n.cracked and "OPEN" or ("SEC " .. n.security)
  return string.format("  %-10s %-10s %s", n.id, n.kind or "node", status)
end

cmds.SCAN = {
  usage = "SCAN", help = "list reachable nodes",
  run = function(s)
    s:add_trace(SCAN_NOISE)
    for _, n in ipairs(s.net:visible_nodes()) do
      s:print(node_label(n))
    end
  end,
}

local function find_visible(s, id)
  if not id then
    s:print("ERR: give a node id")
    return nil
  end
  if not s.net:is_visible(id) then
    s:print("ERR: no route to " .. id)
    return nil
  end
  return s.net:node(id)
end

cmds.CONNECT = {
  usage = "CONNECT <node>", help = "move to a cracked node",
  run = function(s, args)
    local n = find_visible(s, args[1])
    if not n then
      return
    end
    if not n.cracked then
      s:print("ERR: " .. n.id .. " is locked. CRACK it first")
      return
    end
    s:add_trace(CONNECT_NOISE)
    s.current = n.id
    s:print("connected to " .. n.id)
  end,
}

cmds.CRACK = {
  usage = "CRACK <node>", help = "break a node's security (noisy)",
  run = function(s, args)
    local n = find_visible(s, args[1])
    if not n then
      return
    end
    if n.cracked then
      s:print(n.id .. " is already open")
      return
    end
    local secs = cmds.crack_seconds(n.security, s.stats.power)
    s:spawn("crack " .. n.id, secs, cmds.crack_noise(n.security), function()
      n.cracked = true
      s:print(n.id .. " security bypassed")
    end)
  end,
}

cmds.SPOOF = {
  usage = "SPOOF", help = "feed the tracer a fake route (once per session)",
  program = "spoofer",
  run = function(s)
    if s.spoof_used then
      s:print("ERR: spoofed route already burned this session")
      return
    end
    s.spoof_used = true
    s.trace = math.max(0, s.trace - SPOOF_AMOUNT)
    s:print("trace pushed back to " .. math.floor(s.trace) .. "%")
  end,
}

return cmds

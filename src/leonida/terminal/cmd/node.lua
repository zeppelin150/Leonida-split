-- LIST, QUERY, PING: reading what is on the current node.
local cmds = {}

local function require_node(s)
  if not s.current then
    s:print("ERR: not connected to a node")
    return false
  end
  return true
end

local function file_flags(f)
  local parts = {}
  if f.encryption > 0 then
    parts[#parts + 1] = f.decrypted and "decrypted" or ("ENC" .. f.encryption)
  end
  if f.downloaded then
    parts[#parts + 1] = "downloaded"
  end
  return table.concat(parts, ",")
end

local function list_matches(filter, id)
  return filter == nil or string.find(id, filter, 1, true) ~= nil
end

cmds.LIST = {
  usage = "LIST [term]", help = "list devices and files on this node",
  run = function(s, args)
    if not require_node(s) then
      return
    end
    local devices, files = s.net:items_on(s.current)
    local filter = args[1]
    for _, d in ipairs(devices) do
      if list_matches(filter, d.id) then
        s:print(string.format("  %-14s %-9s %s", d.id, d.kind, d.state))
      end
    end
    for _, f in ipairs(files) do
      if list_matches(filter, f.id) then
        s:print(string.format("  %-14s file %dMB  %s", f.id, f.size, file_flags(f)))
      end
    end
  end,
}

local function query_file(s, f)
  s:print(string.format("%s  %dMB  encryption %d", f.id, f.size, f.encryption))
  if f.downloaded and f.decrypted and f.contents then
    s:print("  " .. f.contents)
  elseif not f.decrypted then
    s:print("  contents encrypted")
  else
    s:print("  DOWNLOAD to read")
  end
end

local function on_current(s, item)
  return item and item.node == s.current
end

cmds.QUERY = {
  usage = "QUERY <id>", help = "details on a device or file",
  run = function(s, args)
    if not require_node(s) then
      return
    end
    local id = args[1] or ""
    local d, f = s.net.devices[id], s.net.files[id]
    if on_current(s, d) then
      s:print(string.format("%s  type %s  state %s", d.id, d.kind, d.state))
    elseif on_current(s, f) then
      query_file(s, f)
    else
      s:print("ERR: nothing called " .. id .. " on " .. s.current)
    end
  end,
}

cmds.PING = {
  usage = "PING <device>", help = "locate a device in the building",
  run = function(s, args)
    local d = s.net.devices[args[1] or ""]
    if not d or not s.net:node(d.node).cracked then
      s:print("ERR: no reply")
      return
    end
    s:add_trace(0.5)
    s:print(string.format("%s responded from zone %s", d.id, d.zone or "unknown"))
  end,
}

return cmds

-- LOOP, DISABLE, OPEN, DECRYPT, DOWNLOAD: changing things on the target.
local network = require("leonida.terminal.network")

local cmds = {}

local LOOP_NOISE = 2
local DISABLE_NOISE = 4
local OPEN_NOISE = 4

-- Finds devices on the current node matching an id or "PREFIX*".
local function devices_here(s, pattern, kind)
  local out = {}
  if not s.current or not pattern then
    return out
  end
  local devices = s.net:items_on(s.current)
  for _, d in ipairs(devices) do
    if network.matches(pattern, d.id) and (kind == nil or d.kind == kind) then
      out[#out + 1] = d
    end
  end
  return out
end

local function act_on(s, args, kind, new_state, noise)
  local targets = devices_here(s, args[1], kind)
  if #targets == 0 then
    s:print("ERR: no matching " .. kind .. " on this node")
    return
  end
  for _, d in ipairs(targets) do
    d.state = new_state
    s:add_trace(noise)
    s:print(d.id .. " -> " .. new_state)
  end
end

cmds.LOOP = {
  usage = "LOOP <cam|CAM_*>", help = "feed cameras a recorded loop",
  program = "looper",
  run = function(s, args)
    act_on(s, args, "camera", "looped", LOOP_NOISE)
  end,
}

local DISABLE_KINDS = { alarm = true, timelock = true, sensor = true }

cmds.DISABLE = {
  usage = "DISABLE <device>", help = "kill an alarm, sensor or timelock",
  program = "killswitch",
  run = function(s, args)
    local d = devices_here(s, args[1])[1]
    if not d or not DISABLE_KINDS[d.kind] then
      s:print("ERR: nothing here that DISABLE can touch")
      return
    end
    act_on(s, args, d.kind, "disabled", DISABLE_NOISE)
  end,
}

-- A door can be held by another device, e.g. a vault door by its timelock.
local function blocked_by(s, door)
  local req = door.requires
  if not req then
    return nil
  end
  local holder = s.net.devices[req.device]
  if holder and holder.state ~= req.state then
    return req.device
  end
  return nil
end

cmds.OPEN = {
  usage = "OPEN <door>", help = "release a door lock",
  run = function(s, args)
    local door = devices_here(s, args[1], "door")[1]
    if not door then
      s:print("ERR: no such door on this node")
      return
    end
    local blocker = blocked_by(s, door)
    if blocker then
      s:print("ERR: " .. door.id .. " is held by " .. blocker)
      return
    end
    act_on(s, args, "door", "open", OPEN_NOISE)
  end,
}

local function file_here(s, id)
  local f = s.net.files[id or ""]
  if not f or f.node ~= s.current then
    s:print("ERR: no such file on this node")
    return nil
  end
  return f
end

cmds.DECRYPT = {
  usage = "DECRYPT <file>", help = "break file encryption",
  program = "decryptor",
  run = function(s, args)
    local f = file_here(s, args[1])
    if not f then
      return
    end
    if f.decrypted then
      s:print(f.id .. " is not encrypted")
      return
    end
    if s.stats.crypto < f.encryption then
      s:print("ERR: needs a level " .. f.encryption .. " crypto module")
      return
    end
    local secs = 6 * f.encryption * f.size / math.max(s.stats.power, 1)
    s:spawn("decrypt " .. f.id, secs, 1, function()
      f.decrypted = true
    end)
  end,
}

cmds.DOWNLOAD = {
  usage = "DOWNLOAD <file>", help = "copy a file to your deck",
  run = function(s, args)
    local f = file_here(s, args[1])
    if not f then
      return
    end
    if f.downloaded then
      s:print("already have " .. f.id)
      return
    end
    s:spawn("download " .. f.id, f.size * 3, 0.5, function()
      f.downloaded = true
    end)
  end,
}

return cmds

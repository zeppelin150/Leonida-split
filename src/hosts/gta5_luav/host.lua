-- Assembles the GTA V host table the core expects.
local function log(msg)
  print("[leonida] " .. tostring(msg))
end

return {
  name = "gta5_luav",
  time = require("hosts.gta5_luav.time"),
  player = require("hosts.gta5_luav.player"),
  world = require("hosts.gta5_luav.world"),
  combat = require("hosts.gta5_luav.combat"),
  ui = require("hosts.gta5_luav.ui"),
  input = require("hosts.gta5_luav.input"),
  storage = require("hosts.gta5_luav.storage"),
  log = log,
}

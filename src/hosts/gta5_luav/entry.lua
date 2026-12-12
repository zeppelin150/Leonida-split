-- LuaV entry script. The packager copies this to
--   <GTA V folder>/lua/leonida_split.lua
-- and the rest of the mod to <GTA V folder>/lua/leonida_split/.
--
-- LuaV resumes each script once per frame; coroutine.yield() hands the
-- frame back. Errors in a frame are logged and the mod keeps running;
-- after too many in a row it shuts itself down instead of spamming.
package.path = "lua/leonida_split/?.lua;lua/leonida_split/?/init.lua;" .. package.path

local MAX_CONSECUTIVE_ERRORS = 30

local host = require("hosts.gta5_luav.host")
local app_mod = require("leonida.app")
local content = require("leonida_content.init")

local app = app_mod.new(host, content)

setUnloadHandler(function()
  app:unload()
end)

local errors = 0
while true do
  local ok, err = pcall(app.tick, app)
  if ok then
    errors = 0
  else
    errors = errors + 1
    host.log("frame error: " .. tostring(err))
    if errors >= MAX_CONSECUTIVE_ERRORS then
      host.log("too many errors, stopping. Fix and reload with Ctrl+Backspace.")
      app:unload()
      return
    end
  end
  coroutine.yield()
end

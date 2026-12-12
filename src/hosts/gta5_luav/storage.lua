-- Save files under <GTA V folder>/lua/leonida_split/saves/. LuaJIT's io
-- library is available in LuaV; the core never touches io directly.
local storage = {}

local DIR = "lua/leonida_split/saves/"

local function path(key)
  return DIR .. string.gsub(key, "[^%w_%-]", "_") .. ".json"
end

function storage.read(key)
  local f = io.open(path(key), "rb")
  if not f then
    return nil
  end
  local data = f:read("*a")
  f:close()
  return data
end

-- Writes to a temp file first so a crash mid-write can't eat the save.
function storage.write(key, data)
  local final = path(key)
  local tmp = final .. ".tmp"
  local f = io.open(tmp, "wb")
  if not f then
    return false
  end
  f:write(data)
  f:close()
  os.remove(final)
  return os.rename(tmp, final) ~= nil
end

return storage

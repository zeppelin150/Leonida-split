-- Persistent save data. Sections are plain tables owned by each system;
-- the store serialises them to one JSON blob through host.storage.
local json = require("leonida.core.json")

local store = {}
store.__index = store

local VERSION = 1
local MIN_INTERVAL_MS = 5000

function store.new(storage, slot, log)
  local self = setmetatable({
    storage = storage,
    key = "save_" .. tostring(slot or 1),
    data = { version = VERSION, sections = {} },
    dirty = false,
    last_write = -MIN_INTERVAL_MS,
    log = log or function() end,
  }, store)
  self:load()
  return self
end

function store:load()
  local raw = self.storage.read(self.key)
  if not raw or raw == "" then
    return
  end
  local ok, decoded = pcall(json.decode, raw)
  if ok and type(decoded) == "table" and type(decoded.sections) == "table" then
    self.data = decoded
  else
    self.log("save file unreadable, starting fresh: " .. tostring(decoded))
  end
end

-- Returns the section table, creating it from `defaults` when missing.
function store:section(name, defaults)
  local s = self.data.sections[name]
  if type(s) ~= "table" then
    s = {}
    self.data.sections[name] = s
  end
  for k, v in pairs(defaults or {}) do
    if s[k] == nil then
      s[k] = v
    end
  end
  return s
end

function store:mark_dirty()
  self.dirty = true
end

function store:flush()
  local ok, encoded = pcall(json.encode, self.data)
  if not ok then
    self.log("save failed: " .. tostring(encoded))
    return false
  end
  self.storage.write(self.key, encoded)
  self.dirty = false
  return true
end

-- Writes at most once per MIN_INTERVAL_MS while dirty.
function store:tick(now_ms)
  if self.dirty and now_ms - self.last_write >= MIN_INTERVAL_MS then
    self.last_write = now_ms
    self:flush()
  end
end

return store

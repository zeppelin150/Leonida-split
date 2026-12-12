-- The cyber deck: parts owned, parts installed per slot, programs loaded,
-- and the stats the terminal uses. Pure state, no game calls.
--
-- Slots and what they drive:
--   chassis  required, sets shielding (trace resistance)
--   cpu      required, crack and decrypt speed
--   ram      required, concurrent processes
--   storage  required, program capacity in GB
--   nic      required, connection range in metres and stealth
--   battery  required, session length in seconds
--   crypto   optional, highest encryption level it can break
local build = {}
build.__index = build

build.REQUIRED_SLOTS = { "chassis", "cpu", "ram", "storage", "nic", "battery" }
build.ALL_SLOTS = { "chassis", "cpu", "ram", "storage", "nic", "battery", "crypto" }

function build.new(section, parts, programs, on_change)
  section.owned_parts = section.owned_parts or {}
  section.installed = section.installed or {}
  section.owned_programs = section.owned_programs or {}
  section.loaded = section.loaded or {}
  return setmetatable({
    data = section, parts = parts, programs = programs,
    on_change = on_change or function() end,
  }, build)
end

function build:owns_part(id)
  return (self.data.owned_parts[id] or 0) > 0
end

function build:add_part(id)
  if not self.parts[id] then
    return false
  end
  self.data.owned_parts[id] = (self.data.owned_parts[id] or 0) + 1
  self.on_change()
  return true
end

function build:add_program(id)
  if not self.programs[id] or self.data.owned_programs[id] then
    return false
  end
  self.data.owned_programs[id] = true
  self.on_change()
  return true
end

function build:owns_program(id)
  return self.data.owned_programs[id] == true
end

-- Installs a part, returning any part it replaced to the inventory.
function build:install(id)
  local part = self.parts[id]
  if not part or not self:owns_part(id) then
    return false, "you don't own that part"
  end
  local current = self.data.installed[part.slot]
  if current == id then
    return false, "already installed"
  end
  self.data.owned_parts[id] = self.data.owned_parts[id] - 1
  if current then
    self.data.owned_parts[current] = (self.data.owned_parts[current] or 0) + 1
  end
  self.data.installed[part.slot] = id
  self:unload_overflow()
  self.on_change()
  return true
end

function build:installed_part(slot)
  local id = self.data.installed[slot]
  return id and self.parts[id] or nil
end

function build:missing_slots()
  local out = {}
  for i = 1, #build.REQUIRED_SLOTS do
    local slot = build.REQUIRED_SLOTS[i]
    if not self.data.installed[slot] then
      out[#out + 1] = slot
    end
  end
  return out
end

function build:is_operational()
  return #self:missing_slots() == 0
end

local function stat(part, key, fallback)
  if part and part[key] then
    return part[key]
  end
  return fallback
end

function build:stats()
  return {
    power = stat(self:installed_part("cpu"), "power", 0),
    processes = stat(self:installed_part("ram"), "processes", 0),
    capacity = stat(self:installed_part("storage"), "capacity", 0),
    range = stat(self:installed_part("nic"), "range", 0),
    stealth = stat(self:installed_part("nic"), "stealth", 0) + stat(self:installed_part("chassis"), "shielding", 0),
    session_seconds = stat(self:installed_part("battery"), "seconds", 0),
    crypto = stat(self:installed_part("crypto"), "level", 0),
  }
end

function build:used_capacity()
  local used = 0
  for id in pairs(self.data.loaded) do
    used = used + (self.programs[id] and self.programs[id].size or 0)
  end
  return used
end

-- Drops programs from the end of the alphabet until they fit again.
function build:unload_overflow()
  local cap = self:stats().capacity
  local ids = self:loaded_programs()
  local i = #ids
  while self:used_capacity() > cap and i >= 1 do
    self.data.loaded[ids[i]] = nil
    i = i - 1
  end
end

function build:load_program(id)
  local prog = self.programs[id]
  if not prog or not self:owns_program(id) then
    return false, "you don't own that program"
  end
  if self.data.loaded[id] then
    return false, "already loaded"
  end
  if self:used_capacity() + prog.size > self:stats().capacity then
    return false, "not enough storage"
  end
  self.data.loaded[id] = true
  self.on_change()
  return true
end

function build:unload_program(id)
  if not self.data.loaded[id] then
    return false
  end
  self.data.loaded[id] = nil
  self.on_change()
  return true
end

function build:has_loaded(id)
  return self.data.loaded[id] == true
end

function build:loaded_programs()
  local out = {}
  for id in pairs(self.data.loaded) do
    out[#out + 1] = id
  end
  table.sort(out)
  return out
end

return build

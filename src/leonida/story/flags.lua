-- Persisted story flags. Missions, properties and shops gate on these.
local flags = {}
flags.__index = flags

function flags.new(section, on_change)
  section.set = section.set or {}
  return setmetatable({ data = section, on_change = on_change or function() end }, flags)
end

function flags:has(name)
  return self.data.set[name] == true
end

function flags:all(names)
  for i = 1, #(names or {}) do
    if not self:has(names[i]) then
      return false
    end
  end
  return true
end

function flags:set(name)
  if self.data.set[name] then
    return
  end
  self.data.set[name] = true
  self.on_change()
end

function flags:clear(name)
  if not self.data.set[name] then
    return
  end
  self.data.set[name] = nil
  self.on_change()
end

function flags:list()
  local out = {}
  for name in pairs(self.data.set) do
    out[#out + 1] = name
  end
  table.sort(out)
  return out
end

return flags

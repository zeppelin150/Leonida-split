-- Runtime model of a target system (a bank's security network, an office
-- LAN...). Built from a content definition; holds what the player has
-- cracked, changed and downloaded during one terminal session.
local util = require("leonida.core.util")

local network = {}
network.__index = network

local function index_devices(self, node_id, list)
  for _, d in ipairs(list or {}) do
    self.devices[d.id] = {
      id = d.id, kind = d.kind, zone = d.zone, node = node_id,
      state = d.state or "active", requires = d.requires,
    }
  end
end

local function index_files(self, node_id, list)
  for _, f in ipairs(list or {}) do
    local enc = f.encryption or 0
    self.files[f.id] = {
      id = f.id, node = node_id, size = f.size or 1, encryption = enc,
      decrypted = enc == 0, downloaded = false, contents = f.contents,
    }
  end
end

local function index_node(self, def)
  local node = util.copy(def)
  node.cracked = def.security == 0
  node.links = def.links or {}
  self.nodes[def.id] = node
  index_devices(self, def.id, def.devices)
  index_files(self, def.id, def.files)
end

function network.new(def)
  local self = setmetatable({
    def = def, nodes = {}, devices = {}, files = {}, order = {},
  }, network)
  for i, nd in ipairs(def.nodes) do
    index_node(self, nd)
    self.order[i] = nd.id
  end
  return self
end

function network:node(id)
  return self.nodes[id]
end

-- Nodes the player can see: the entry node plus anything linked from a
-- cracked node.
function network:visible_nodes()
  local seen = { [self.def.entry] = true }
  for _, id in ipairs(self.order) do
    local n = self.nodes[id]
    if n.cracked then
      for _, link in ipairs(n.links) do
        seen[link] = true
      end
    end
  end
  local out = {}
  for _, id in ipairs(self.order) do
    if seen[id] then
      out[#out + 1] = self.nodes[id]
    end
  end
  return out
end

function network:is_visible(id)
  for _, n in ipairs(self:visible_nodes()) do
    if n.id == id then
      return true
    end
  end
  return false
end

function network:items_on(node_id)
  local devices, files = {}, {}
  for _, d in pairs(self.devices) do
    if d.node == node_id then
      devices[#devices + 1] = d
    end
  end
  for _, f in pairs(self.files) do
    if f.node == node_id then
      files[#files + 1] = f
    end
  end
  table.sort(devices, function(a, b) return a.id < b.id end)
  table.sort(files, function(a, b) return a.id < b.id end)
  return devices, files
end

-- Pattern support for goals and commands: "CAM_*" matches a prefix.
local function matches(pattern, id)
  local prefix = string.match(pattern, "^(.-)%*$")
  if prefix then
    return string.sub(id, 1, #prefix) == prefix
  end
  return pattern == id
end
network.matches = matches

local function device_goal_met(self, goal)
  local found = false
  for id, d in pairs(self.devices) do
    if matches(goal.device, id) then
      found = true
      if d.state ~= goal.state then
        return false
      end
    end
  end
  return found
end

local function file_goal_met(self, goal)
  local f = self.files[goal.file]
  if not f then
    return false
  end
  if goal.state == "decrypted" then
    return f.decrypted
  end
  return f.downloaded
end

function network:goal_met(goal)
  if goal.device then
    return device_goal_met(self, goal)
  end
  if goal.file then
    return file_goal_met(self, goal)
  end
  if goal.node then
    return self.nodes[goal.node] ~= nil and self.nodes[goal.node].cracked
  end
  return false
end

function network:goals_status()
  local out, all = {}, true
  for i, goal in ipairs(self.def.goals or {}) do
    local met = self:goal_met(goal)
    out[i] = { label = goal.label or "objective " .. i, met = met }
    all = all and met
  end
  return out, all
end

-- Summary handed back to the mission so later stages can react.
function network:outcome()
  local out = { devices = {}, files = {} }
  for id, d in pairs(self.devices) do
    out.devices[id] = d.state
  end
  for id, f in pairs(self.files) do
    out.files[id] = f.downloaded
  end
  return out
end

return network

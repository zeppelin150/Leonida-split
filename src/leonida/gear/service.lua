-- In-game side of gear: keeps the character's real weapons in line with
-- what their gear can hold, adds draw time, shows holstered weapons, and
-- reports how exposed they are for enemy awareness.
local loadout_mod = require("leonida.gear.loadout")
local util = require("leonida.core.util")

local service = {}
service.__index = service

local SYNC_MS = 500
local HOME_RADIUS = 30
local UNARMED = "WEAPON_UNARMED"

local function weapon_names(content)
  local out = {}
  for id in pairs(content.gear.weapons) do
    out[#out + 1] = id
  end
  table.sort(out)
  return out
end

function service.new(env)
  return setmetatable({
    env = env, host = env.host, cache = {}, next_sync = 0, last_weapon = UNARMED,
    drawing = nil, draw_mult = 1, candidates = weapon_names(env.content),
  }, service)
end

local function item_sizes(med)
  local out = {}
  for id, it in pairs(med.items) do
    out[id] = it.space or 1
  end
  return out
end

function service:fresh_loadout(character, data)
  local lo = loadout_mod.new(data, self.env.content.gear, item_sizes(self.env.content.medical))
  for _, id in ipairs(self.env.content.gear.starter[character] or {}) do
    lo:add_gear(id)
    lo:equip(id)
  end
  for id, n in pairs(self.env.content.medical.starter) do
    lo:add_item(id, n)
  end
  data.initialized = true
  return lo
end

function service:loadout()
  local character = self.env.session.character
  if not self.cache[character] then
    local section = self.env.section
    local data = section[character] or {}
    section[character] = data
    if data.initialized then
      self.cache[character] = loadout_mod.new(data, self.env.content.gear, item_sizes(self.env.content.medical))
    else
      self.cache[character] = self:fresh_loadout(character, data)
    end
  end
  return self.cache[character]
end

-- After a character swap the game's weapons belong to the old character.
function service:on_character_changed()
  self.host.player.set_weapons({}, self.candidates)
  self.last_weapon = UNARMED
  self:push_weapons()
end

function service:at_home()
  local pos = self.host.player.position()
  for _, id in ipairs(self.env.ledger:owned_by(self.env.session.character)) do
    if util.dist(pos, self.env.ledger:get(id).pos) <= HOME_RADIUS then
      return true
    end
  end
  return false
end

function service:push_weapons()
  local list = {}
  for _, d in ipairs(self:loadout():drawable()) do
    list[#list + 1] = { id = d.id, ammo = d.ammo }
  end
  self.host.player.set_weapons(list, self.candidates)
end

-- Weapons the character picked up or bought in the game world.
function service:adopt(id, ammo)
  local lo = self:loadout()
  local rec, reason = lo:stow_weapon(id, ammo)
  local label = self.env.content.gear.weapons[id].label
  if not rec then
    self.host.ui.notify("No room for the " .. label .. " (" .. reason .. "). Left it.")
  elseif rec.where == "bag" then
    self.host.ui.notify(label .. " packed in your bag. It can't be drawn from there.")
  end
  self.env.on_change()
end

local function index_by_id(list)
  local out = {}
  for _, w in ipairs(list) do
    out[w.id] = w
  end
  return out
end

-- Reconciles game weapons with the loadout and refreshes ammo counts.
function service:sync_weapons()
  local lo = self:loadout()
  local held = index_by_id(self.host.player.weapons(self.candidates))
  for id, w in pairs(held) do
    local known = self.env.content.gear.weapons[id]
    local rec = lo:find_weapon(id, "mount")
    if rec then
      rec.ammo = w.ammo
    elseif known then
      self:adopt(id, w.ammo)
    end
  end
  for _, rec in ipairs(lo.data.weapons) do
    if rec.where == "mount" and not held[rec.id] and lo:class_of(rec.id) == "throwable" then
      lo:remove_weapon(rec)
    end
  end
  self:push_weapons()
end

function service:sync_armor(at_home)
  local cap = self:loadout():armor()
  local current = self.host.player.armor()
  if current > cap then
    self.host.player.set_armor(cap)
  elseif at_home and current < cap then
    self.host.player.set_armor(cap)
  end
end

require("leonida.gear.draw").install(service)

function service:tick(now)
  self:tick_draw(now)
  if now < self.next_sync then
    return
  end
  self.next_sync = now + SYNC_MS
  local at_home = self:at_home()
  self:sync_weapons()
  self:sync_armor(at_home)
  self.host.player.show_gear(self:loadout():drawable(), self.last_weapon)
end

-- How visible the character's weapons are right now, 0-1. Enemies use
-- this to make you; the law doesn't care (Leonida is open carry).
function service:exposure()
  local in_hand = self.last_weapon ~= UNARMED and self.last_weapon or nil
  return self:loadout():exposure(in_hand)
end

return service

-- Composition root: builds every system around one host and runs them
-- each frame. The host is the only thing that knows which game this is.
local events_mod = require("leonida.core.events")
local store_mod = require("leonida.core.store")
local wallet_mod = require("leonida.core.wallet")
local interact_mod = require("leonida.core.interact")
local flags_mod = require("leonida.story.flags")
local branch_mod = require("leonida.story.branch")
local ledger_mod = require("leonida.property.ledger")
local property_service = require("leonida.property.service")
local build_mod = require("leonida.deck.build")
local shop_mod = require("leonida.deck.shop")
local workbench_mod = require("leonida.deck.workbench")
local director_mod = require("leonida.combat.director")
local awareness_mod = require("leonida.combat.awareness")
local console_mod = require("leonida.terminal.console")
local menu_mod = require("leonida.ui.menu")
local dev_menu = require("leonida.ui.dev_menu")
local definition = require("leonida.mission.definition")
local runner_mod = require("leonida.mission.runner")
local launcher_mod = require("leonida.mission.launcher")
local gameclock_mod = require("leonida.core.gameclock")
local rng_mod = require("leonida.core.rng")
local gear_service = require("leonida.gear.service")
local gear_menu = require("leonida.gear.menu")
local body_service = require("leonida.body.service")
local body_menu = require("leonida.body.menu")
local clinic_service = require("leonida.body.clinic_service")

local app = {}
app.__index = app

app.VERSION = "0.1.0"

local SETTINGS_DEFAULTS = { difficulty = 1.0, harden_ambient = false, character = "lucia" }

local function merge_stores(content)
  local out = {}
  for id, s in pairs(content.deck.stores) do
    out[id] = s
  end
  for id, s in pairs(content.stores or {}) do
    out[id] = s
  end
  return out
end

local function build_state(self, host, content)
  self.store = store_mod.new(host.storage, 1, host.log)
  self.settings = self.store:section("settings", SETTINGS_DEFAULTS)
  self.session = { character = self.settings.character }
  self.events = events_mod.new(host.log)
  local dirty = function() self.store:mark_dirty() end
  self.on_change = dirty
  self.wallet = wallet_mod.new(self.store:section("wallet"), self.events, dirty)
  self.flags = flags_mod.new(self.store:section("story_flags"), dirty)
  self.ledger = ledger_mod.new(self.store:section("property"), content.properties, self.wallet, dirty)
  self.branch = branch_mod.new(self.store:section("story"), self.flags, self.ledger, self.events, content.homes)
  self.deck = build_mod.new(self.store:section("deck"), content.deck.parts, content.deck.programs, dirty)
  self.clock = gameclock_mod.new(self.store:section("clock"))
end

local function build_survival(self, host, content)
  local common = { host = host, content = content, session = self.session, on_change = self.on_change }
  local gear_env = { section = self.store:section("gear"), ledger = self.ledger, settings = self.settings }
  local body_env = { section = self.store:section("body"), wallet = self.wallet }
  for k, v in pairs(common) do
    gear_env[k], body_env[k] = v, v
  end
  self.gear = gear_service.new(gear_env)
  self.body = body_service.new(body_env, rng_mod.new(host.time.now() + 1))
  self.console.focus_fn = function() return self.body:focus() end
  self.clinics = clinic_service.new({ host = host, content = content, section = self.store:section("clinics"),
    flags = self.flags, wallet = self.wallet, body = self.body, gear = self.gear, clock = self.clock,
    menu = self.menu, on_change = self.on_change })
end

local function build_systems(self, host, content)
  self.director = director_mod.new(host, self.settings)
  self.awareness = awareness_mod.new(host, self.events)
  self.console = console_mod.new(host)
  self.menu = menu_mod.new(host)
  local missions, errors = definition.load_all(content.missions)
  for _, e in ipairs(errors) do
    host.log("mission error: " .. e)
  end
  self.missions = missions
  self.env = {
    host = host, events = self.events, wallet = self.wallet, flags = self.flags,
    director = self.director, console = self.console, deck = self.deck, awareness = self.awareness,
    content = content, session = self.session, on_change = self.on_change,
  }
  self.runner = runner_mod.new(self.env, self.store:section("missions"))
  self.launcher = launcher_mod.new(self.env, missions, self.runner)
  self.properties = property_service.new(host, self.ledger, self.flags, self.session)
  self.all_stores = merge_stores(content)
  local catalog = { stores = self.all_stores, parts = content.deck.parts, programs = content.deck.programs,
    gear = content.gear.items, medical = content.medical.items }
  self.shop = shop_mod.new(host, catalog, self.deck, self.wallet, self.flags, self.menu,
    function() return self.gear:loadout() end)
  self.workbench = workbench_mod.new(host, self.deck, self.ledger, self.session, self.menu)
end

local function wire_interactions(self)
  self.interact = interact_mod.new(self.host)
  self.interact:add_provider(function() return self.launcher:points() end)
  self.interact:add_provider(function() return self.properties:points() end)
  self.interact:add_provider(function() return self.shop:points() end)
  self.interact:add_provider(function() return self.workbench:points() end)
  self.interact:add_provider(function() return self.clinics:points() end)
  local refresh = function() self:refresh_world() end
  self.events:on("mission:passed", refresh)
  self.events:on("mission:failed", refresh)
  self.events:on("story:split", refresh)
  self.events:on("awareness:alerted", function() self.host.ui.notify("They've made you.") end)
end

function app.new(host, content)
  local self = setmetatable({ host = host, content = content, suspended = false }, app)
  build_state(self, host, content)
  build_systems(self, host, content)
  build_survival(self, host, content)
  wire_interactions(self)
  self:refresh_world()
  host.ui.notify("Leonida Split " .. app.VERSION .. " loaded. F7 opens the dev menu.")
  return self
end

function app:save_soon()
  self.store:mark_dirty()
end

function app:mission_ids()
  local ids = {}
  for id in pairs(self.missions) do
    ids[#ids + 1] = id
  end
  table.sort(ids)
  return ids
end

function app:refresh_world()
  self.launcher:refresh_blips()
  self.properties:refresh_blips()
  self.shop:refresh_blips()
  self.clinics:refresh_blips()
end

function app:swap_character()
  local next_char = self.session.character == "lucia" and "jason" or "lucia"
  self.session.character = next_char
  self.settings.character = next_char
  self:save_soon()
  self.gear:on_character_changed()
  self:refresh_world()
end

function app:take_split()
  if self.branch:take_split() then
    self.host.ui.subtitle("Two years later.", 6000)
    self.host.ui.notify("Lucia and Jason have their own places now. Check the map.")
  end
  return "close"
end

function app:offer_branch()
  if not self.branch:offer() then
    self.host.ui.notify("Branch already " .. self.branch:state())
    return
  end
  self.menu:open({ title = "Chapter four is over", items = {
    { label = "Split up: jump two years", action = function() return self:take_split() end },
    { label = "Not yet", action = function()
      self.branch:decline()
      return "close"
    end },
  } })
end

function app:give_starter_deck()
  for _, id in ipairs(self.content.deck.starter.parts) do
    self.deck:add_part(id)
    self.deck:install(id)
  end
  for _, id in ipairs(self.content.deck.starter.programs) do
    self.deck:add_program(id)
    self.deck:load_program(id)
  end
  self.host.ui.notify("Starter deck installed")
end

local MENU_KEYS = {
  F4 = function(self) return gear_menu.root(self.gear) end,
  F5 = function(self) return body_menu.root(self) end,
  F7 = function(self) return dev_menu.root(self) end,
}

function app:toggle_menu(key)
  if self.menu:is_open() then
    self.menu:close()
    return
  end
  self.console.visible = false
  self.menu:open(MENU_KEYS[key](self))
end

function app:handle_hotkeys()
  local input = self.host.input
  for key in pairs(MENU_KEYS) do
    if input.pressed(key) then
      self:toggle_menu(key)
      return
    end
  end
  if input.pressed("F6") and not self.menu:is_open() then
    self.console:toggle()
  elseif input.pressed("F8") then
    local p = self.host.player.position()
    self.host.log(string.format("POSITION { x = %.2f, y = %.2f, z = %.2f }", p.x, p.y, p.z))
    self.host.ui.notify("Position written to the log")
  end
end

-- Never run alongside an online session.
function app:check_online()
  local online = self.host.player.in_online_session()
  if online and not self.suspended then
    self.runner:abort(self.host.time.now())
    self:cleanup_world()
  elseif not online and self.suspended then
    self:refresh_world()
  end
  self.suspended = online
  return online
end

function app:tick_ui(now)
  self.console:tick(now)
  if self.menu:is_open() then
    self.menu:tick()
  elseif not self.console.visible then
    self.interact:tick()
    body_menu.draw_hud(self)
    self:draw_suspicion()
  end
end

-- Fills while unaware enemies are watching you; a full bar means a fight.
function app:draw_suspicion()
  if self:native("detection") then
    return
  end
  local level = self.awareness:suspicion()
  if level <= 0.02 then
    return
  end
  local ui = self.host.ui
  ui.text(0.5, 0.06, "SUSPICION", { scale = 0.3, align = "center", color = { 255, 200, 120, 255 } })
  ui.rect(0.45, 0.09, 0.1, 0.006, { 40, 30, 10, 200 })
  ui.rect(0.45, 0.09, 0.1 * math.min(level, 1), 0.006, { 255, 170, 40, 255 })
end

function app:tick_survival(now)
  local t = self.host.time
  local minutes = self.clock:feed(t.clock_hour(), t.clock_minute())
  self.body:tick(now, minutes, self.clock:now(), self.gear:loadout():move_rate())
  self.gear.draw_mult = self.body.fx and self.body.fx.draw_mult or 1
  self.gear:tick(now)
  local dt = self.last_frame and (now - self.last_frame) / 1000 or 0
  self.last_frame = now
  if not self:native("detection") then
    self.awareness:tick(math.min(dt, 1), self.gear:exposure())
  end
end

-- Systems the game already has (GTA VI: detection arrows, Focus,
-- Adrenaline). The mod defers to them instead of drawing its own.
function app:native(feature)
  return self.host.features ~= nil and self.host.features[feature] == true
end

function app:tick()
  if self:check_online() then
    return
  end
  local now = self.host.time.now()
  self:handle_hotkeys()
  self:tick_survival(now)
  self.runner:tick(now)
  self.runner:draw_hud()
  self:tick_ui(now)
  self.director:tick(now)
  self.properties:tick(now)
  self.store:tick(now)
end

function app:cleanup_world()
  self.launcher:cleanup()
  self.properties:cleanup()
  self.shop:cleanup()
  self.clinics:cleanup()
end

function app:unload()
  self.runner:abort(self.host.time.now())
  self:cleanup_world()
  self.store:flush()
  if self.host.cleanup then
    self.host.cleanup()
  end
end

return app

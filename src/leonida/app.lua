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
local console_mod = require("leonida.terminal.console")
local menu_mod = require("leonida.ui.menu")
local dev_menu = require("leonida.ui.dev_menu")
local definition = require("leonida.mission.definition")
local runner_mod = require("leonida.mission.runner")
local launcher_mod = require("leonida.mission.launcher")

local app = {}
app.__index = app

app.VERSION = "0.1.0"

local SETTINGS_DEFAULTS = { difficulty = 1.0, harden_ambient = false, character = "lucia" }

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
end

local function build_systems(self, host, content)
  self.director = director_mod.new(host, self.settings)
  self.console = console_mod.new(host)
  self.menu = menu_mod.new(host)
  local missions, errors = definition.load_all(content.missions)
  for _, e in ipairs(errors) do
    host.log("mission error: " .. e)
  end
  self.missions = missions
  self.env = {
    host = host, events = self.events, wallet = self.wallet, flags = self.flags,
    director = self.director, console = self.console, deck = self.deck,
    content = content, session = self.session, on_change = self.on_change,
  }
  self.runner = runner_mod.new(self.env, self.store:section("missions"))
  self.launcher = launcher_mod.new(self.env, missions, self.runner)
  self.properties = property_service.new(host, self.ledger, self.flags, self.session)
  self.shop = shop_mod.new(host, content.deck, self.deck, self.wallet, self.flags, self.menu)
  self.workbench = workbench_mod.new(host, self.deck, self.ledger, self.session, self.menu)
end

local function wire_interactions(self)
  self.interact = interact_mod.new(self.host)
  self.interact:add_provider(function() return self.launcher:points() end)
  self.interact:add_provider(function() return self.properties:points() end)
  self.interact:add_provider(function() return self.shop:points() end)
  self.interact:add_provider(function() return self.workbench:points() end)
  local refresh = function() self:refresh_world() end
  self.events:on("mission:passed", refresh)
  self.events:on("mission:failed", refresh)
  self.events:on("story:split", refresh)
end

function app.new(host, content)
  local self = setmetatable({ host = host, content = content, suspended = false }, app)
  build_state(self, host, content)
  build_systems(self, host, content)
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
end

function app:swap_character()
  local next_char = self.session.character == "lucia" and "jason" or "lucia"
  self.session.character = next_char
  self.settings.character = next_char
  self:save_soon()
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

function app:handle_hotkeys()
  local input = self.host.input
  if input.pressed("F7") then
    if self.menu:is_open() then
      self.menu:close()
    else
      self.console.visible = false
      self.menu:open(dev_menu.root(self))
    end
  elseif input.pressed("F6") and not self.menu:is_open() then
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
  end
end

function app:tick()
  if self:check_online() then
    return
  end
  local now = self.host.time.now()
  self:handle_hotkeys()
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
end

function app:unload()
  self.runner:abort(self.host.time.now())
  self:cleanup_world()
  self.store:flush()
end

return app

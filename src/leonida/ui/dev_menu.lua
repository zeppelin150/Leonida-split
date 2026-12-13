-- F7 developer menu for testing on GTA V: switch character, drive the
-- story branch, grant cash, start jobs directly, tune difficulty and
-- teleport to points of interest.
local util = require("leonida.core.util")

local dev = {}

local DIFFICULTIES = { 0.75, 1.0, 1.25, 1.5, 2.0 }

local function next_difficulty(current)
  for i, d in ipairs(DIFFICULTIES) do
    if d == current then
      return DIFFICULTIES[(i % #DIFFICULTIES) + 1]
    end
  end
  return 1.0
end

local function jobs_menu(app)
  return function()
    local items = {}
    for _, id in ipairs(app:mission_ids()) do
      local m = app.missions[id]
      items[#items + 1] = {
        label = m.title, detail = app.runner:is_completed(id) and "done" or nil,
        action = function()
          app.launcher:start(m, app.host.time.now())
          return "close"
        end,
      }
    end
    return { title = "Start job", items = items }
  end
end

local function teleport_items(app)
  local items = {}
  local function add(label, pos)
    items[#items + 1] = { label = label, action = function()
      app.host.player.teleport(pos)
      return "close"
    end }
  end
  for _, s in pairs(app.all_stores) do
    add("Store: " .. s.name, s.pos)
  end
  for _, c in pairs(app.content.clinics) do
    add("Clinic: " .. c.name, c.pos)
  end
  for _, p in pairs(app.content.properties) do
    add("Property: " .. p.name, p.pos)
  end
  for _, id in ipairs(app:mission_ids()) do
    add("Job: " .. app.missions[id].title, app.missions[id].start.pos)
  end
  table.sort(items, function(a, b) return a.label < b.label end)
  return items
end

local function story_menu(app)
  return function()
    return { title = "Story", items = {
      { label = "Branch state", detail = app.branch:state() },
      { label = "Trigger end of chapter four", action = function()
        app:offer_branch()
        return "close"
      end },
      { label = "Flags", detail = #app.flags:list() .. " set" },
    } }
  end
end

local function settings_items(app)
  local s = app.settings
  return {
    { label = "Difficulty", detail = "x" .. s.difficulty, action = function()
      s.difficulty = next_difficulty(s.difficulty)
      app:save_soon()
    end },
    { label = "Harden ambient cops and gangs", detail = s.harden_ambient and "on" or "off", action = function()
      s.harden_ambient = not s.harden_ambient
      app:save_soon()
    end },
  }
end

function dev.root(app)
  return function()
    local items = {
      { label = "Playing as", detail = app.session.character, action = function() app:swap_character() end },
      { label = "Story", action = function() return story_menu(app) end },
      { label = "Add $10,000", detail = util.format_money(app.wallet:balance()), action = function()
        app.wallet:credit(10000, "dev")
      end },
      { label = "Give starter deck parts", action = function() app:give_starter_deck() end },
      { label = "Start job", action = function() return jobs_menu(app) end },
      { label = "Abandon current job", action = function()
        app.runner:abort(app.host.time.now())
        return "close"
      end },
      { label = "Teleport", action = function()
        return { title = "Teleport", items = teleport_items(app) }
      end },
    }
    for _, item in ipairs(settings_items(app)) do
      items[#items + 1] = item
    end
    return { title = "Leonida Split (dev)", items = items }
  end
end

return dev

-- The workbench at an owned home: install parts, load programs, and see
-- what the deck still needs.
local build = require("leonida.deck.build")

local workbench = {}
workbench.__index = workbench

function workbench.new(host, deck, ledger, session, menu)
  return setmetatable({ host = host, deck = deck, ledger = ledger, session = session, menu = menu }, workbench)
end

function workbench:slot_items(slot)
  local items = {}
  for id, count in pairs(self.deck.data.owned_parts) do
    local p = self.deck.parts[id]
    if count > 0 and p and p.slot == slot then
      items[#items + 1] = {
        label = p.name, detail = "x" .. count,
        action = function()
          local ok, reason = self.deck:install(id)
          self.host.ui.notify(ok and ("Installed " .. p.name) or reason)
          return ok and "close" or nil
        end,
      }
    end
  end
  if #items == 0 then
    items[1] = { label = "No spare parts for this slot", detail = "buy at a computer store" }
  end
  return { title = "Install " .. slot, items = items }
end

function workbench:slots_menu()
  return function()
    local items = {}
    for _, slot in ipairs(build.ALL_SLOTS) do
      local part = self.deck:installed_part(slot)
      items[#items + 1] = {
        label = slot, detail = part and part.name or "-- empty --",
        action = function() return self:slot_items(slot) end,
      }
    end
    return { title = "Cyber deck: parts", items = items }
  end
end

function workbench:toggle_program(id, prog)
  local ok, reason
  if self.deck:has_loaded(id) then
    ok = self.deck:unload_program(id)
  else
    ok, reason = self.deck:load_program(id)
  end
  if not ok and reason then
    self.host.ui.notify(prog.name .. ": " .. reason)
  end
end

function workbench:programs_menu()
  return function()
    local items = {}
    local ids = {}
    for id in pairs(self.deck.data.owned_programs) do
      ids[#ids + 1] = id
    end
    table.sort(ids)
    for _, id in ipairs(ids) do
      local prog = self.deck.programs[id]
      items[#items + 1] = {
        label = prog.name,
        detail = (self.deck:has_loaded(id) and "LOADED " or "") .. prog.size .. "GB",
        action = function() self:toggle_program(id, prog) end,
      }
    end
    local cap = self.deck:stats().capacity
    return { title = string.format("Programs  %d/%dGB", self.deck:used_capacity(), cap), items = items }
  end
end

function workbench:status_detail()
  local missing = self.deck:missing_slots()
  if #missing == 0 then
    return "operational"
  end
  return "missing " .. #missing
end

function workbench:root_menu()
  return function()
    return {
      title = "Workbench",
      items = {
        { label = "Parts", detail = self:status_detail(), action = function() return self:slots_menu() end },
        { label = "Programs", action = function() return self:programs_menu() end },
      },
    }
  end
end

-- Provider for core.interact: one bench per home the current character owns.
function workbench:points()
  local out = {}
  for _, id in ipairs(self.ledger:owned_by(self.session.character)) do
    local p = self.ledger:get(id)
    if p.workbench then
      out[#out + 1] = {
        pos = p.workbench, radius = 1.2, prompt = "Workbench  [E] work on deck",
        use = function() self.menu:open(self:root_menu()) end,
      }
    end
  end
  return out
end

return workbench

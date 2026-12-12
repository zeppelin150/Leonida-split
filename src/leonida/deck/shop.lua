-- Computer stores: walk in, press E, buy deck parts and programs.
local util = require("leonida.core.util")

local shop = {}
shop.__index = shop

function shop.new(host, catalog, deck, wallet, flags, menu)
  return setmetatable({
    host = host, stores = catalog.stores, parts = catalog.parts,
    programs = catalog.programs, deck = deck, wallet = wallet,
    flags = flags, menu = menu, blips = {},
  }, shop)
end

function shop:open_stores()
  local out = {}
  for id, store in pairs(self.stores) do
    if self.flags:all(store.requires) then
      out[id] = store
    end
  end
  return out
end

function shop:refresh_blips()
  self:cleanup()
  for id, store in pairs(self:open_stores()) do
    self.blips[id] = self.host.world.add_blip_coord(store.pos, { sprite = "computer_store", name = store.name })
  end
end

function shop:buy_part(id)
  local part = self.parts[id]
  if not self.wallet:debit(part.price, "part:" .. id) then
    self.host.ui.notify("Not enough cash for " .. part.name)
    return
  end
  self.deck:add_part(id)
  self.host.ui.notify("Bought " .. part.name .. ". Install it at a workbench.")
end

function shop:buy_program(id)
  local prog = self.programs[id]
  if self.deck:owns_program(id) then
    self.host.ui.notify("You already own " .. prog.name)
    return
  end
  if not self.wallet:debit(prog.price, "program:" .. id) then
    self.host.ui.notify("Not enough cash for " .. prog.name)
    return
  end
  self.deck:add_program(id)
  self.host.ui.notify("Bought " .. prog.name .. ". Load it at a workbench.")
end

function shop:part_items(store)
  local items = {}
  for _, id in ipairs(store.parts or {}) do
    local p = self.parts[id]
    items[#items + 1] = {
      label = p.name, detail = p.slot .. "  " .. util.format_money(p.price),
      action = function() self:buy_part(id) end,
    }
  end
  return items
end

function shop:program_items(store)
  local items = {}
  for _, id in ipairs(store.programs or {}) do
    local p = self.programs[id]
    local owned = self.deck:owns_program(id)
    items[#items + 1] = {
      label = p.name, detail = owned and "owned" or util.format_money(p.price),
      action = function() self:buy_program(id) end,
    }
  end
  return items
end

function shop:store_menu(store)
  return function()
    local items = self:part_items(store)
    local progs = self:program_items(store)
    for i = 1, #progs do
      items[#items + 1] = progs[i]
    end
    return { title = store.name .. "   " .. util.format_money(self.wallet:balance()), items = items }
  end
end

-- Provider for core.interact.
function shop:points()
  local out = {}
  for _, store in pairs(self:open_stores()) do
    out[#out + 1] = {
      pos = store.pos, radius = 1.5, prompt = store.name .. "  [E] browse",
      use = function() self.menu:open(self:store_menu(store)) end,
    }
  end
  return out
end

function shop:cleanup()
  for id, blip in pairs(self.blips) do
    self.host.world.remove_blip(blip)
    self.blips[id] = nil
  end
end

return shop

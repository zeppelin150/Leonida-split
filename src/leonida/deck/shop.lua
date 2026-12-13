-- Computer stores: walk in, press E, buy deck parts and programs.
local util = require("leonida.core.util")

local shop = {}
shop.__index = shop

-- catalog = { stores, parts, programs, gear, medical }; loadout_fn returns
-- the current character's gear loadout (for gear and medical items).
function shop.new(host, catalog, deck, wallet, flags, menu, loadout_fn)
  return setmetatable({
    host = host, stores = catalog.stores, parts = catalog.parts,
    programs = catalog.programs, gear = catalog.gear, medical = catalog.medical,
    deck = deck, wallet = wallet, flags = flags, menu = menu, blips = {},
    loadout = loadout_fn,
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

function shop:buy_gear(id)
  local g = self.gear[id]
  if not self.wallet:debit(g.price, "gear:" .. id) then
    self.host.ui.notify("Not enough cash for " .. g.name)
    return
  end
  self.loadout():add_gear(id)
  self.host.ui.notify("Bought " .. g.name .. ". Put it on at home (F4).")
end

function shop:buy_medical(id)
  local m = self.medical[id]
  if not self.wallet:debit(m.price, "medical:" .. id) then
    self.host.ui.notify("Not enough cash for " .. m.name)
    return
  end
  local placed = self.loadout():add_item(id, 1)
  local where = placed.stash and "sent home to your stash" or "packed"
  self.host.ui.notify("Bought " .. m.name .. ", " .. where)
end

function shop:simple_items(ids, catalog, buy)
  local items = {}
  for _, id in ipairs(ids or {}) do
    local entry = catalog[id]
    items[#items + 1] = {
      label = entry.name, detail = util.format_money(entry.price),
      action = function() buy(self, id) end,
    }
  end
  return items
end

local function append(dst, src)
  for i = 1, #src do
    dst[#dst + 1] = src[i]
  end
end

function shop:store_menu(store)
  return function()
    local items = self:part_items(store)
    append(items, self:program_items(store))
    append(items, self:simple_items(store.gear, self.gear, shop.buy_gear))
    append(items, self:simple_items(store.medical, self.medical, shop.buy_medical))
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

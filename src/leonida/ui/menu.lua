-- Generic list menu used by shops, the workbench and the dev menu.
-- A menu is { title, items = { { label, detail, action } } }. Actions may
-- return a new menu to push (submenus) or "close".
local menu = {}
menu.__index = menu

local BG = { 10, 10, 14, 220 }
local HILITE = { 60, 120, 200, 230 }
local TEXT = { 235, 235, 235, 255 }
local DETAIL = { 170, 170, 170, 255 }
local X, Y, W, ROW = 0.03, 0.12, 0.32, 0.032
local MAX_ROWS = 14

function menu.new(host)
  return setmetatable({ host = host, stack = {} }, menu)
end

function menu:is_open()
  return #self.stack > 0
end

function menu:open(def)
  self.stack = { { def = def, sel = 1 } }
end

function menu:push(def)
  self.stack[#self.stack + 1] = { def = def, sel = 1 }
end

function menu:close()
  self.stack = {}
end

function menu:top()
  return self.stack[#self.stack]
end

-- Menus can be functions so they rebuild with fresh state each frame.
local function resolve(def)
  if type(def) == "function" then
    return def()
  end
  return def
end

function menu:move(delta)
  local top = self:top()
  local items = resolve(top.def).items
  if #items == 0 then
    return
  end
  top.sel = ((top.sel - 1 + delta) % #items) + 1
end

function menu:activate()
  local top = self:top()
  local item = resolve(top.def).items[top.sel]
  if not item or not item.action then
    return
  end
  local result = item.action()
  if result == "close" then
    self:close()
  elseif type(result) == "table" or type(result) == "function" then
    self:push(result)
  end
end

function menu:back()
  table.remove(self.stack)
end

function menu:handle_input()
  local input = self.host.input
  if input.pressed("UP") then
    self:move(-1)
  elseif input.pressed("DOWN") then
    self:move(1)
  elseif input.pressed("ENTER") then
    self:activate()
  elseif input.pressed("BACK") or input.pressed("ESC") then
    self:back()
  end
end

function menu:draw_item(item, row, selected)
  local y = Y + ROW * row
  if selected then
    self.host.ui.rect(X, y, W, ROW, HILITE)
  end
  self.host.ui.text(X + 0.008, y + 0.004, item.label, { scale = 0.34, color = TEXT })
  if item.detail then
    self.host.ui.text(X + W - 0.008, y + 0.004, item.detail, { scale = 0.34, color = DETAIL, align = "right" })
  end
end

function menu:draw()
  local top = self:top()
  local def = resolve(top.def)
  local items = def.items
  local first = math.max(1, math.min(top.sel - MAX_ROWS + 1, #items - MAX_ROWS + 1))
  local rows = math.min(#items, MAX_ROWS)
  self.host.ui.rect(X, Y - ROW * 1.3, W, ROW * (rows + 1.3), BG)
  self.host.ui.text(X + 0.008, Y - ROW * 1.15, def.title, { scale = 0.42, color = TEXT })
  for row = 0, rows - 1 do
    local i = first + row
    self:draw_item(items[i], row, i == top.sel)
  end
end

function menu:tick()
  if not self:is_open() then
    return
  end
  self.host.ui.block_controls()
  self:handle_input()
  if self:is_open() then
    self:draw()
  end
end

return menu

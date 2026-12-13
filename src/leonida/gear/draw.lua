-- Draw timing, installed onto the gear service. When the player picks a
-- weapon the host holsters it, the draw time passes, then the weapon is
-- put in hand. Injuries slow the draw (draw_mult from the body system).
local draw = {}

local UNARMED = "WEAPON_UNARMED"

function draw.start_draw(self, id, now)
  local seconds = self:loadout():draw_time(id)
  if not seconds then
    -- Not a weapon the gear system manages (phone, parachute...).
    self.last_weapon = id
    return
  end
  self.host.player.equip_weapon(UNARMED)
  self.drawing = { id = id, ready_at = now + seconds * self.draw_mult * 1000 }
end

function draw.finish_draw(self)
  local id = self.drawing.id
  self.drawing = nil
  self.host.player.equip_weapon(id)
  self.last_weapon = id
end

function draw.tick_draw(self, now)
  local current = self.host.player.current_weapon()
  if self.drawing then
    if current ~= UNARMED and current ~= self.drawing.id then
      self:start_draw(current, now)
    elseif now >= self.drawing.ready_at then
      self:finish_draw()
    end
    return
  end
  if current == self.last_weapon then
    return
  end
  if current == UNARMED then
    self.last_weapon = UNARMED
    return
  end
  self:start_draw(current, now)
end

function draw.install(class)
  for k, v in pairs(draw) do
    if k ~= "install" then
      class[k] = v
    end
  end
end

return draw

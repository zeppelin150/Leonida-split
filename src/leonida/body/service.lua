-- In-game side of the body system: turns hits into wounds, runs bleeding
-- and healing, applies debuffs, handles treatment, bleeding out and the
-- hospital after you go down.
local body_mod = require("leonida.body.state")
local effects = require("leonida.body.effects")
local treatment = require("leonida.body.treatment")

local service = {}
service.__index = service

local MAX_DT = 1.0
local STUMBLE_CHANCE_PER_SEC = 0.04

function service.new(env, rng)
  return setmetatable({
    env = env, host = env.host, med = env.content.medical, rng = rng,
    cache = {}, last_real = nil, was_dead = false, task = nil, fx = nil, pain = 0,
  }, service)
end

function service:body()
  local character = self.env.session.character
  if not self.cache[character] then
    local data = self.env.section[character] or {}
    self.env.section[character] = data
    self.cache[character] = body_mod.new(data, self.med, self.rng)
  end
  return self.cache[character]
end

local function describe_hit(self, w)
  local def = self.med.wounds[w.kind]
  return def.label .. ", " .. self.med.parts[w.part].label
end

function service:on_damage(events, real_ms, game_now)
  local b = self:body()
  for _, ev in ipairs(events) do
    for _, w in ipairs(b:take_damage(ev, game_now)) do
      self.host.ui.notify(describe_hit(self, w))
    end
  end
  b:surge(real_ms)
  self.task = nil
  self.env.on_change()
end

function service:on_respawn(game_now)
  local fee = self:body():hospitalize(game_now)
  local paid = math.min(fee, self.env.wallet:balance())
  self.env.wallet:debit(paid, "hospital")
  self.host.ui.notify(string.format("Hospital patched you up. Bill: $%d. Wounds still need time.", fee))
  self.env.on_change()
end

-- Returns true while the player is dead (nothing else should run).
function service:check_death(game_now)
  local dead = self.host.player.is_dead()
  if self.was_dead and not dead then
    self:on_respawn(game_now)
  end
  self.was_dead = dead
  return dead
end

function service:check_bleed_out()
  local b = self:body()
  if b:is_dead() then
    self.host.ui.notify("You bled out.")
    self.host.player.kill()
    self.was_dead = true
  elseif b.data.blood < self.med.BLOOD_COLLAPSE and self.rng:float() < STUMBLE_CHANCE_PER_SEC * self.dt then
    self.host.player.stumble()
  end
end

function service:announce_healed(healed)
  for _, w in ipairs(healed) do
    self.host.ui.notify(describe_hit(self, w) .. " has healed")
  end
  if #healed > 0 then
    self.env.on_change()
  end
end

function service:apply_effects(game_now, real_ms, minutes, gear_rate)
  local b = self:body()
  self.pain = b:pain(game_now, real_ms)
  self.fx = effects.compute(b, self.pain, gear_rate)
  self.host.player.apply_effects(self.fx)
  if self.fx.health_drain > 0 and minutes > 0 then
    self.host.player.damage(self.fx.health_drain * minutes)
  end
end

function service:tick(real_ms, minutes, game_now, gear_rate)
  self.dt = self.last_real and math.min(MAX_DT, (real_ms - self.last_real) / 1000) or 0
  self.last_real = real_ms
  if self:check_death(game_now) then
    return
  end
  local events = self.host.player.damage_events()
  if #events > 0 then
    self:on_damage(events, real_ms, game_now)
  end
  -- The game's own Adrenaline item also masks pain while it lasts.
  if self.host.player.adrenaline_active and self.host.player.adrenaline_active() then
    self:body():surge(real_ms)
  end
  local b = self:body()
  b:set_time(game_now)
  b:tick_real(self.dt)
  self:announce_healed(b:tick_game(minutes, game_now))
  self:check_bleed_out()
  self:apply_effects(game_now, real_ms, minutes, gear_rate)
  self:tick_task(real_ms, game_now)
  self:update_dressings()
end

-- Body parts with clinic dressings on them, for the host to show. On
-- GTA VI these reuse Jason's bandage pieces on each part.
function service:dressed_parts()
  local parts, list = {}, {}
  for _, w in ipairs(self:body().data.wounds) do
    if w.dressed_at and not parts[w.part] then
      parts[w.part] = true
      list[#list + 1] = w.part
    end
  end
  table.sort(list)
  return list
end

function service:update_dressings()
  local key = table.concat(self:dressed_parts(), ",")
  if key ~= self.dressing_key then
    self.dressing_key = key
    self.host.player.show_dressings(self:dressed_parts())
  end
end

-- Treatment ----------------------------------------------------------------

function service:begin_treatment(item_id, target, real_ms, game_now, loadout, at_home)
  local b = self:body()
  if self.task then
    return false, "already treating"
  end
  if not treatment.can_use(b, item_id, target, game_now) then
    return false, "won't help with that"
  end
  local where = loadout:take_item(item_id, at_home)
  if not where then
    return false, "you have none"
  end
  local item = self.med.items[item_id]
  local seconds = (item.seconds + loadout:access_time(where)) * ((self.fx and self.fx.draw_mult) or 1)
  self.task = { item = item_id, target = target, ends = real_ms + seconds * 1000, total = seconds * 1000 }
  self.env.on_change()
  return true
end

function service:tick_task(real_ms, game_now)
  local t = self.task
  if not t then
    return
  end
  self.host.ui.block_controls()
  local frac = 1 - (t.ends - real_ms) / t.total
  self.host.ui.rect(0.4, 0.86, 0.2, 0.012, { 40, 40, 40, 200 })
  self.host.ui.rect(0.4, 0.86, 0.2 * math.max(0, math.min(1, frac)), 0.012, { 220, 60, 60, 255 })
  self.host.ui.text(0.5, 0.83, "Applying " .. self.med.items[t.item].name, { scale = 0.35, align = "center" })
  if real_ms >= t.ends then
    treatment.apply(self:body(), t.item, t.target, game_now)
    self.task = nil
    self.env.on_change()
  end
end

function service:labels(game_now)
  return effects.labels(self:body(), self.pain, game_now)
end

function service:focus()
  return self.fx and self.fx.focus or 1
end

return service

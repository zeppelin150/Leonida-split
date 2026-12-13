-- One character's body: blood, wounds, fractures, scars, drugs. Pure
-- rules; the body service feeds it damage and time.
local body = {}
body.__index = body

function body.new(data, med, rng)
  data.blood = data.blood or med.BLOOD_MAX
  data.wounds = data.wounds or {}
  data.fractures = data.fractures or {}
  data.scars = data.scars or {}
  data.next_id = data.next_id or 1
  return setmetatable({ data = data, med = med, rng = rng, adrenaline_until = 0 }, body)
end

-- Wounds ---------------------------------------------------------------

function body:add_fracture(part)
  if self.med.parts[part].limb and not self.data.fractures[part] then
    self.data.fractures[part] = { splinted = false, heal = 0 }
    return true
  end
  return false
end

function body:add_wound(kind, part, sev, now)
  local def = self.med.wounds[kind]
  local p = self.med.parts[part]
  local w = {
    id = self.data.next_id, kind = kind, part = part, sev = sev,
    bleed = def.bleed * sev * p.bleed, heal = 0, infection = 0, opened_at = now,
  }
  self.data.next_id = w.id + 1
  self.data.wounds[#self.data.wounds + 1] = w
  if def.fracture and self.rng:float() < def.fracture * sev then
    self:add_fracture(part)
  end
  return w
end

local function severity(amount)
  return math.max(1, math.min(3, math.floor(amount / 25) + 1))
end

local function bullet_kind(ev)
  if ev.armored then
    return "blunt"
  end
  return ev.amount < 15 and "graze" or "gunshot"
end

local KIND_FOR = {
  bullet = bullet_kind,
  blade = function() return "laceration" end,
  melee = function() return "blunt" end,
  fall = function() return "blunt" end,
  vehicle = function() return "blunt" end,
  explosion = function() return "laceration" end,
}

-- ev = { amount, kind, part, armored }. Returns the new wounds.
function body:take_damage(ev, now)
  local pick = KIND_FOR[ev.kind] or KIND_FOR.melee
  local kind = pick(ev)
  local amount = ev.armored and ev.amount * self.med.ARMOR_BLUNT_SHARE or ev.amount
  local out = { self:add_wound(kind, ev.part or "torso", severity(amount), now) }
  if ev.kind == "explosion" or ((ev.kind == "fall" or ev.kind == "vehicle") and amount >= 30) then
    out[#out + 1] = self:add_wound("blunt", ev.part or "leg_l", severity(amount), now)
  end
  return out
end

-- Bleeding (real seconds) --------------------------------------------------

-- Game time, set by the body service each frame; the syringe's hold
-- runs on it.
function body:set_time(now)
  self.now = now
end

function body:syringe_holding(w)
  return w.hemostatic_until ~= nil and (self.now or 0) < w.hemostatic_until
end

function body:wound_bleed(w)
  if w.sutured or self:syringe_holding(w) then
    return 0
  end
  if w.hemostatic_until then
    return w.bleed * self.med.REOPEN_SHARE
  end
  return w.bleed
end

function body:bleed_rate()
  local total = 0
  for _, w in ipairs(self.data.wounds) do
    total = total + self:wound_bleed(w)
  end
  return total
end

function body:tick_real(dt)
  self.data.blood = math.max(0, self.data.blood - self:bleed_rate() * dt)
  for _, w in ipairs(self.data.wounds) do
    local clot = self.med.wounds[w.kind].clot
    w.bleed = math.max(0, w.bleed * (1 - clot * dt))
  end
end

function body:is_dead()
  return self.data.blood <= self.med.BLOOD_DEATH
end

function body:max_infection()
  local worst = 0
  for _, w in ipairs(self.data.wounds) do
    worst = math.max(worst, w.infection)
  end
  return worst
end

require("leonida.body.healing").install(body)

return body

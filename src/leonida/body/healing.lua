-- Game-time body rules: healing, infection, blood regeneration, drugs,
-- pain and hospital care. Installed onto the body class.
local healing = {}

local DAY = 24 * 60

local function is_dirty(self, w, now)
  return w.bandaged_at ~= nil and now - w.bandaged_at > self.med.BANDAGE_DIRTY_MIN
end

local function is_open(self, w)
  local def = self.med.wounds[w.kind]
  return def.needs_suture and not w.sutured or (not def.needs_suture and w.heal < 0.5)
end

local function infection_rate(self, w, now)
  local def = self.med.wounds[w.kind]
  if not is_open(self, w) then
    return w.disinfected and 0 or def.infect * w.sev * 0.05
  end
  local rate = def.infect * w.sev
  if w.disinfected then
    rate = rate * 0.15
  end
  if is_dirty(self, w, now) then
    rate = rate * 1.5
  end
  if w.tourniquet_at and now - w.tourniquet_at > self.med.TOURNIQUET_SAFE_MIN then
    rate = rate + 30
  end
  return rate
end

local function heal_rate(self, w)
  local def = self.med.wounds[w.kind]
  local rate = 1 / (def.heal_days * DAY)
  if def.needs_suture and not w.sutured then
    rate = rate * 0.35
  end
  if w.infection >= self.med.INFECTED_AT then
    rate = rate * 0.3
  end
  if self:wound_bleed(w) > 0.05 then
    return 0
  end
  return rate
end

function healing.antibiotics_active(self, now)
  return (self.data.antibiotics_until or -1) > now
end

function healing.painkillers_active(self, now)
  return (self.data.painkillers_until or -1) > now
end

-- Antibiotics suppress new infection and clear about 12 points an hour.
local function update_wound(self, w, minutes, now)
  local per_min = infection_rate(self, w, now) / 60
  if healing.antibiotics_active(self, now) then
    per_min = per_min * 0.2 - 0.2
  end
  local change = per_min * minutes
  w.infection = math.max(0, math.min(100, w.infection + change))
  w.heal = w.heal + heal_rate(self, w) * minutes
end

function healing.scar_from(self, w, now)
  local def = self.med.wounds[w.kind]
  if self.rng:float() < def.scar then
    self.data.scars[#self.data.scars + 1] = { kind = w.kind, part = w.part, at = now }
    return true
  end
  return false
end

local function heal_wounds(self, minutes, now)
  local kept, healed = {}, {}
  for _, w in ipairs(self.data.wounds) do
    update_wound(self, w, minutes, now)
    if w.heal >= 1 then
      healed[#healed + 1] = w
      self:scar_from(w, now)
    else
      kept[#kept + 1] = w
    end
  end
  self.data.wounds = kept
  return healed
end

local function heal_fractures(self, minutes)
  local f_cfg = self.med.FRACTURE
  for part, f in pairs(self.data.fractures) do
    local rate = 1 / (f_cfg.heal_days * DAY)
    if not f.splinted then
      rate = rate * f_cfg.unsplinted_rate
    end
    f.heal = f.heal + rate * minutes
    if f.heal >= 1 then
      self.data.fractures[part] = nil
    end
  end
end

function healing.regenerate(self, minutes)
  if self:bleed_rate() > 0.05 or self:max_infection() >= self.med.SEPSIS_AT then
    return
  end
  self.data.blood = math.min(self.med.BLOOD_MAX, self.data.blood + self.med.REGEN_PER_GAME_MIN * minutes)
end

-- Advances game time. Returns wounds that finished healing.
function healing.tick_game(self, minutes, now)
  if minutes <= 0 then
    return {}
  end
  local healed = heal_wounds(self, minutes, now)
  heal_fractures(self, minutes)
  self:regenerate(minutes)
  return healed
end

-- Pain ---------------------------------------------------------------------

local function wound_pain(self, w)
  local def = self.med.wounds[w.kind]
  return def.pain * w.sev * self.med.parts[w.part].pain * (1 - w.heal * 0.7)
end

function healing.raw_pain(self, now)
  local total = 0
  for _, w in ipairs(self.data.wounds) do
    total = total + wound_pain(self, w)
  end
  for _, f in pairs(self.data.fractures) do
    total = total + (f.splinted and self.med.FRACTURE.splinted_pain or self.med.FRACTURE.pain)
  end
  if self:max_infection() >= self.med.INFECTED_AT then
    total = total + 15
  end
  return total
end

-- real_ms drives adrenaline, which masks most pain right after a hit.
function healing.pain(self, now, real_ms)
  local p = self:raw_pain(now)
  if self:painkillers_active(now) then
    p = p - 40
  end
  if real_ms < self.adrenaline_until then
    p = p * 0.2
  end
  return math.max(0, math.min(100, p))
end

function healing.surge(self, real_ms)
  self.adrenaline_until = real_ms + self.med.ADRENALINE_SECONDS * 1000
end

-- Hospital -----------------------------------------------------------------

-- What a hospital does after you go down: stops the bleeding, closes and
-- cleans every wound, splints fractures, transfuses. Healing time still
-- has to pass. Returns the bill.
function healing.hospitalize(self, now)
  local serious = 0
  for _, w in ipairs(self.data.wounds) do
    w.sutured, w.disinfected, w.hemostatic, w.tourniquet_at = true, true, nil, nil
    w.bandaged_at, w.infection = now, 0
    if w.kind == "gunshot" or w.sev >= 2 then
      serious = serious + 1
    end
  end
  for _, f in pairs(self.data.fractures) do
    f.splinted = true
  end
  self.data.blood = math.max(self.data.blood, self.med.BLOOD_MAX * 0.8)
  self.data.antibiotics_until = now + DAY
  return self.med.HOSPITAL_BASE_FEE + serious * self.med.HOSPITAL_FEE_PER_WOUND
end

function healing.install(class)
  for k, v in pairs(healing) do
    if k ~= "install" then
      class[k] = v
    end
  end
end

return healing

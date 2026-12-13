-- Turns body state into debuffs the host applies and a status list the
-- HUD shows. All values are game-agnostic intents:
--   stamina      0-1, below CAN_SPRINT_AT the character can't sprint
--   move_rate    walking speed multiplier
--   limp         use an injured walk
--   aim_shake    0-1.5 camera sway while aiming
--   focus        0.2-1, scales precision and hacking speed
--   blur         0-1 vision loss from blood loss
--   regen        health regeneration multiplier (0 while wounds are open)
--   health_drain game health lost per game minute (sepsis)
local effects = {}

effects.CAN_SPRINT_AT = 0.45

local function limb_fractures(b)
  local legs, arms, legs_splinted, arms_splinted = 0, 0, 0, 0
  for part, f in pairs(b.data.fractures) do
    local limb = b.med.parts[part].limb
    if limb == "leg" then
      legs = legs + 1
      legs_splinted = legs_splinted + (f.splinted and 1 or 0)
    elseif limb == "arm" then
      arms = arms + 1
      arms_splinted = arms_splinted + (f.splinted and 1 or 0)
    end
  end
  return { legs = legs, arms = arms, legs_open = legs - legs_splinted, arms_open = arms - arms_splinted }
end

local function blood_loss(b)
  return 1 - b.data.blood / b.med.BLOOD_MAX
end

local function fever(b)
  local inf = b:max_infection()
  if inf >= b.med.SEPSIS_AT then
    return 1
  elseif inf >= b.med.INFECTED_AT then
    return 0.5
  end
  return 0
end

local function leg_rate(fr)
  if fr.legs_open > 0 then
    return 0.55
  elseif fr.legs > 0 then
    return 0.8
  end
  return 1
end

local function clamp(x, lo, hi)
  return math.max(lo, math.min(hi, x))
end

function effects.compute(b, pain, gear_move_rate)
  local fr = limb_fractures(b)
  local loss = blood_loss(b)
  local fv = fever(b)
  local stamina = clamp(1 - loss * 1.2 - fv * 0.3 - fr.legs * 0.4 - pain * 0.004, 0, 1)
  local move = leg_rate(fr) * (gear_move_rate or 1)
  if loss > 0.35 then
    move = move * 0.85
  end
  return {
    stamina = stamina,
    can_sprint = stamina >= effects.CAN_SPRINT_AT and fr.legs_open == 0,
    move_rate = move,
    limp = fr.legs > 0 or pain >= 60,
    aim_shake = clamp(pain / 100 * 0.8 + fr.arms_open * 0.6 + fr.arms * 0.25 + loss * 0.8, 0, 1.5),
    focus = clamp(1 - pain / 150 - loss * 0.6 - fv * 0.3, 0.2, 1),
    blur = clamp((loss - 0.2) * 3, 0, 1),
    regen = (#b.data.wounds > 0 or fv >= 1) and 0 or 1,
    health_drain = fv >= 1 and b.med.SEPSIS_HEALTH_DRAIN_PER_GAME_MIN or 0,
    draw_mult = 1 + fr.arms * 0.6 + pain / 200,
  }
end

local function bleed_label(rate)
  if rate >= 4 then
    return "Bleeding heavily"
  elseif rate >= 1 then
    return "Bleeding"
  elseif rate > 0.05 then
    return "Bleeding lightly"
  end
  return nil
end

local function add(list, s)
  if s then
    list[#list + 1] = s
  end
end

local function pain_label(pain)
  if pain >= 60 then
    return "Severe pain"
  elseif pain >= 25 then
    return "In pain"
  end
  return nil
end

local function infection_label(b)
  local inf = b:max_infection()
  if inf >= b.med.SEPSIS_AT then
    return "Sepsis"
  elseif inf >= b.med.INFECTED_AT then
    return "Infected"
  end
  return nil
end

local function drug_labels(out, b, now)
  if b:painkillers_active(now) then
    out[#out + 1] = "Painkillers"
  end
  if b:antibiotics_active(now) then
    out[#out + 1] = "On antibiotics"
  end
end

function effects.labels(b, pain, now)
  local out = {}
  add(out, bleed_label(b:bleed_rate()))
  add(out, pain_label(pain))
  add(out, infection_label(b))
  for part, f in pairs(b.data.fractures) do
    out[#out + 1] = "Fractured " .. b.med.parts[part].label .. (f.splinted and " (splinted)" or "")
  end
  drug_labels(out, b, now)
  return out
end

return effects

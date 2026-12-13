-- Treatment effects. The field kit uses one (the hemostatic syringe);
-- clinics use the rest. A target is { wound = w } | { fracture = part }
-- | { body = true }.
local treatment = {}

local DAY = 24 * 60

local function bleeding(b, w)
  return b:wound_bleed(w) > 0.05
end

local effects = {
  -- Field: stab it into the wound. Holds for a few game hours.
  syringe = {
    can = function(b, t) return t.wound and not t.wound.sutured and bleeding(b, t.wound) end,
    apply = function(b, t, now) t.wound.hemostatic_until = now + b.med.HEMOSTATIC_HOLD_MIN end,
  },
  -- Clinic: suture, clean and dress.
  close = {
    can = function(b, t) return t.wound and b.med.wounds[t.wound.kind].needs_suture and not t.wound.sutured end,
    apply = function(_, t, now)
      local w = t.wound
      w.sutured, w.disinfected, w.dressed_at, w.hemostatic_until = true, true, now, nil
    end,
  },
  clean = {
    can = function(_, t) return t.wound and not t.wound.disinfected end,
    apply = function(_, t, now)
      t.wound.disinfected = true
      t.wound.dressed_at = now
    end,
  },
  -- Surgery takes a closed wound a quarter of the way to healed.
  surgery = {
    can = function(_, t) return t.wound and t.wound.sutured and t.wound.heal < 0.75 end,
    apply = function(_, t) t.wound.heal = t.wound.heal + 0.25 end,
  },
  set_fracture = {
    can = function(b, t) return t.fracture and not b.data.fractures[t.fracture].splinted end,
    apply = function(b, t) b.data.fractures[t.fracture].splinted = true end,
  },
  antibiotics = {
    can = function(b, t, now) return t.body and b:max_infection() > 0 and not b:antibiotics_active(now) end,
    apply = function(b, _, now) b.data.antibiotics_until = now + 3 * DAY end,
  },
  pain_management = {
    can = function(b, t, now) return t.body and b:raw_pain(now) > 0 and not b:painkillers_active(now) end,
    apply = function(b, _, now) b.data.painkillers_until = now + DAY end,
  },
  transfuse = {
    can = function(b, t) return t.body and b.data.blood < b.med.BLOOD_MAX - 100 end,
    apply = function(b) b.data.blood = b.med.BLOOD_MAX end,
  },
}

treatment.effects = effects

function treatment.can_effect(b, effect, target, now)
  local e = effects[effect]
  return e ~= nil and e.can(b, target, now) and true or false
end

function treatment.apply_effect(b, effect, target, now)
  effects[effect].apply(b, target, now)
end

-- Field items --------------------------------------------------------------

function treatment.can_use(b, item_id, target, now)
  local item = b.med.items[item_id]
  return item ~= nil and treatment.can_effect(b, item.effect, target, now)
end

function treatment.apply(b, item_id, target, now)
  treatment.apply_effect(b, b.med.items[item_id].effect, target, now)
end

-- Field items usable on a target, sorted by name.
function treatment.options(b, target, now)
  local out = {}
  for id in pairs(b.med.items) do
    if treatment.can_use(b, id, target, now) then
      out[#out + 1] = id
    end
  end
  table.sort(out)
  return out
end

return treatment

-- Clinic services: what each one does, what it can be done to, and what
-- it costs. Pure rules over a body; the clinic service handles the world.
local treatment = require("leonida.body.treatment")

local clinic = {}

-- per: "wound" | "fracture" | "body" decides how a service is priced.
clinic.SERVICES = {
  close_wounds = { label = "Close wounds", effect = "close", per = "wound" },
  clean_wounds = { label = "Clean and dress wounds", effect = "clean", per = "wound" },
  surgery = { label = "Surgery (faster recovery)", effect = "surgery", per = "wound" },
  set_fractures = { label = "Set and cast fractures", effect = "set_fracture", per = "fracture" },
  antibiotics = { label = "Antibiotics course", effect = "antibiotics", per = "body" },
  pain = { label = "Pain management", effect = "pain_management", per = "body" },
  transfusion = { label = "Blood transfusion", effect = "transfuse", per = "body" },
}

-- Order services run in for "treat everything": clean before close.
clinic.ORDER = { "clean_wounds", "close_wounds", "surgery", "set_fractures", "antibiotics", "pain", "transfusion" }

local function refused(def, w)
  for _, kind in ipairs(def.refuses or {}) do
    if w.kind == kind then
      return true
    end
  end
  return false
end

local function candidate_targets(b, def, per)
  local out = {}
  if per == "wound" then
    for _, w in ipairs(b.data.wounds) do
      if not refused(def, w) then
        out[#out + 1] = { wound = w }
      end
    end
  elseif per == "fracture" then
    for part in pairs(b.data.fractures) do
      out[#out + 1] = { fracture = part }
    end
  else
    out[1] = { body = true }
  end
  return out
end

-- Targets this clinic will actually treat with a service right now.
function clinic.targets(b, def, service_id, now)
  local svc = clinic.SERVICES[service_id]
  local out = {}
  for _, t in ipairs(candidate_targets(b, def, svc.per)) do
    if treatment.can_effect(b, svc.effect, t, now) then
      out[#out + 1] = t
    end
  end
  return out
end

function clinic.quote(b, def, service_id, now)
  local n = #clinic.targets(b, def, service_id, now)
  return n, n * (def.prices[service_id] or 0)
end

function clinic.perform(b, def, service_id, now)
  local svc = clinic.SERVICES[service_id]
  local targets = clinic.targets(b, def, service_id, now)
  for _, t in ipairs(targets) do
    treatment.apply_effect(b, svc.effect, t, now)
  end
  return #targets
end

-- The services on offer that have something to do, in treatment order.
function clinic.available(b, def, now)
  local out = {}
  for _, id in ipairs(clinic.ORDER) do
    if def.prices[id] and clinic.quote(b, def, id, now) > 0 then
      out[#out + 1] = id
    end
  end
  return out
end

-- "Treat everything" covers care, not the optional surgery upsell.
local function everything(b, def, now)
  local out = {}
  for _, id in ipairs(clinic.available(b, def, now)) do
    if id ~= "surgery" then
      out[#out + 1] = id
    end
  end
  return out
end

function clinic.quote_all(b, def, now)
  local total = 0
  for _, id in ipairs(everything(b, def, now)) do
    local _, price = clinic.quote(b, def, id, now)
    total = total + price
  end
  return total
end

function clinic.perform_all(b, def, now)
  local done = 0
  for _, id in ipairs(everything(b, def, now)) do
    done = done + clinic.perform(b, def, id, now)
  end
  return done
end

-- Wounds refused here, so the menu can say why.
function clinic.refused_count(b, def)
  local n = 0
  for _, w in ipairs(b.data.wounds) do
    if refused(def, w) then
      n = n + 1
    end
  end
  return n
end

return clinic

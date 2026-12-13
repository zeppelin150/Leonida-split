-- What each medical item does, and what it can be used on.
-- A target is { wound = w } | { fracture = part } | { body = true }.
local treatment = {}

local function bleeding(b, w)
  return b:wound_bleed(w) > 0.05
end

local handlers = {
  bandage = {
    can = function(b, t, now)
      local w = t.wound
      return w and not w.sutured and (bleeding(b, w) or (w.bandaged_at and now - w.bandaged_at > b.med.BANDAGE_DIRTY_MIN))
    end,
    apply = function(_, t, now) t.wound.bandaged_at = now end,
  },
  hemostatic = {
    can = function(b, t) return t.wound and bleeding(b, t.wound) and not t.wound.sutured end,
    apply = function(_, t, now)
      t.wound.hemostatic = true
      t.wound.bandaged_at = now
    end,
  },
  tourniquet = {
    can = function(b, t)
      return t.wound and b.med.parts[t.wound.part].limb ~= nil and bleeding(b, t.wound)
    end,
    apply = function(_, t, now) t.wound.tourniquet_at = now end,
  },
  suture = {
    can = function(b, t)
      return t.wound and b.med.wounds[t.wound.kind].needs_suture and not t.wound.sutured
    end,
    apply = function(_, t)
      t.wound.sutured = true
      t.wound.tourniquet_at = nil
    end,
  },
  disinfect = {
    can = function(_, t) return t.wound and not t.wound.disinfected end,
    apply = function(_, t) t.wound.disinfected = true end,
  },
  antibiotics = {
    can = function(b, t, now) return t.body and not b:antibiotics_active(now) end,
    apply = function(b, _, now) b.data.antibiotics_until = now + 24 * 60 end,
  },
  painkillers = {
    can = function(b, t, now) return t.body and not b:painkillers_active(now) end,
    apply = function(b, _, now) b.data.painkillers_until = now + 240 end,
  },
  splint = {
    can = function(b, t) return t.fracture and not b.data.fractures[t.fracture].splinted end,
    apply = function(b, t) b.data.fractures[t.fracture].splinted = true end,
  },
  transfuse = {
    can = function(b, t) return t.body and b.data.blood < b.med.BLOOD_MAX - 100 end,
    apply = function(b) b.data.blood = math.min(b.med.BLOOD_MAX, b.data.blood + 450) end,
  },
}

function treatment.can_use(b, item_id, target, now)
  local item = b.med.items[item_id]
  local h = item and handlers[item.effect]
  return h ~= nil and h.can(b, target, now) and true or false
end

function treatment.apply(b, item_id, target, now)
  handlers[b.med.items[item_id].effect].apply(b, target, now)
end

-- Items usable on a target, sorted by name.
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

-- Freeing a tourniquet needs no item.
function treatment.release_tourniquet(w)
  w.tourniquet_at = nil
end

return treatment

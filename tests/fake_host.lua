-- In-memory host for headless tests. Records UI output and simulates a
-- tiny world: entities with positions and health, a player, a clock.
local fake = {}

function fake.new()
  local h = {
    t = 0, hour = 12, files = {}, logs = {}, notes = {}, helps = {}, subs = {},
    keys = {}, typed = {}, entities = {}, next_handle = 100, blips = {},
    pos = { x = 0, y = 0, z = 0 }, dead = false, wanted = 0, online = false,
    applied = {}, attackers = {}, minute = 0, damage = {}, fx = nil, health = 200,
    stumbles = 0, weapons = {}, current = "WEAPON_UNARMED", shown = {}, armor_value = 0,
    seen = {}, all_seen = false, guarding = {}, shooting = false, equips = {},
  }

  h.time = {
    now = function() return h.t end,
    clock_hour = function() return h.hour end,
    clock_minute = function() return h.minute end,
    skip = function(minutes)
      local total = h.hour * 60 + h.minute + minutes
      h.hour = math.floor(total / 60) % 24
      h.minute = total % 60
    end,
  }

  h.player = {
    ped = function() return 1 end,
    position = function() return h.pos end,
    is_dead = function() return h.dead end,
    wanted_level = function() return h.wanted end,
    set_wanted = function(n) h.wanted = n end,
    clear_wanted = function() h.wanted = 0 end,
    in_online_session = function() return h.online end,
    teleport = function(p) h.pos = p end,
    is_shooting = function() return h.shooting end,
    damage_events = function()
      local out = h.damage
      h.damage = {}
      return out
    end,
    apply_effects = function(fx) h.fx = fx end,
    damage = function(n) h.health = h.health - n end,
    kill = function() h.dead = true end,
    stumble = function() h.stumbles = h.stumbles + 1 end,
    weapons = function()
      local out = {}
      for i, w in ipairs(h.weapons) do out[i] = { id = w.id, ammo = w.ammo } end
      return out
    end,
    set_weapons = function(list)
      h.weapons = {}
      for i, w in ipairs(list) do h.weapons[i] = { id = w.id, ammo = w.ammo } end
    end,
    current_weapon = function() return h.current end,
    equip_weapon = function(id)
      h.current = id
      h.equips[#h.equips + 1] = id
    end,
    show_gear = function(list) h.shown = list end,
    show_dressings = function(parts) h.dressings = parts end,
    adrenaline_active = function() return h.adrenaline == true end,
    armor = function() return h.armor_value end,
    set_armor = function(n) h.armor_value = n end,
  }

  local function new_entity(kind, model, pos)
    local id = h.next_handle
    h.next_handle = id + 1
    h.entities[id] = { kind = kind, model = model, pos = pos, dead = false, ped_kind = "hostile" }
    return id
  end

  h.world = {
    spawn_ped = function(model, pos) return new_entity("ped", model, pos) end,
    spawn_vehicle = function(model, pos) return new_entity("vehicle", model, pos) end,
    delete = function(e) h.entities[e] = nil end,
    release = function(e) h.entities[e] = nil end,
    exists = function(e) return h.entities[e] ~= nil end,
    is_dead = function(e) return h.entities[e] ~= nil and h.entities[e].dead end,
    position = function(e) return h.entities[e].pos end,
    give_weapon = function() end,
    attack_player = function(e) h.attackers[e] = true end,
    add_blip_coord = function(pos, opts)
      local b = #h.blips + 1
      h.blips[b] = { pos = pos, opts = opts, live = true }
      return b
    end,
    add_blip_entity = function(e, opts)
      local b = #h.blips + 1
      h.blips[b] = { entity = e, opts = opts, live = true }
      return b
    end,
    remove_blip = function(b) if h.blips[b] then h.blips[b].live = false end end,
    draw_marker = function() end,
    peds_near = function()
      local out = {}
      for id, e in pairs(h.entities) do
        if e.kind == "ped" then out[#out + 1] = id end
      end
      table.sort(out)
      return out
    end,
    ped_kind = function(e) return h.entities[e] and h.entities[e].ped_kind or "civilian" end,
    sees_player = function(e) return h.seen[e] == true or h.all_seen end,
    guard = function(e) h.guarding[e] = true end,
  }

  h.combat = { apply = function(ped, profile) h.applied[ped] = profile end }

  h.ui = {
    text = function() end,
    rect = function() end,
    notify = function(s) h.notes[#h.notes + 1] = s end,
    help = function(s) h.helps[#h.helps + 1] = s end,
    subtitle = function(s) h.subs[#h.subs + 1] = s end,
    block_controls = function() end,
  }

  h.input = {
    pressed = function(k) return h.keys[k] == true end,
    typed = function() return h.typed end,
  }

  h.storage = {
    read = function(k) return h.files[k] end,
    write = function(k, v) h.files[k] = v end,
  }

  h.log = function(s) h.logs[#h.logs + 1] = s end

  -- Test helpers
  function h.press(k) h.keys = { [k] = true } end
  function h.release_keys() h.keys = {} h.typed = {} end
  function h.type_text(s)
    h.typed = {}
    for i = 1, #s do h.typed[i] = string.sub(s, i, i) end
  end
  function h.shoot(part, amount, armored)
    h.damage[#h.damage + 1] = { kind = "bullet", part = part, amount = amount or 30, armored = armored }
  end
  function h.pick_up(id, ammo)
    h.weapons[#h.weapons + 1] = { id = id, ammo = ammo or 60 }
  end
  function h.kill_all(kind)
    for _, e in pairs(h.entities) do
      if kind == nil or e.kind == kind then e.dead = true end
    end
  end
  function h.live_blips()
    local n = 0
    for _, b in ipairs(h.blips) do if b.live then n = n + 1 end end
    return n
  end

  return h
end

return fake

local loadout = require("leonida.gear.loadout")
local content = require("leonida_content.init")

local T = {}

local function sizes()
  local out = {}
  for id, it in pairs(content.medical.items) do
    out[id] = it.space
  end
  return out
end

local function new_lo(gear_ids)
  local lo = loadout.new({}, content.gear, sizes())
  for _, id in ipairs(gear_ids or {}) do
    lo:add_gear(id)
    lo:equip(id)
  end
  return lo
end

function T.pistol_goes_to_holster(t)
  local lo = new_lo({ "hip_holster" })
  local rec = lo:stow_weapon("WEAPON_PISTOL", 48)
  t.eq(rec.where, "mount")
  t.eq(#lo:drawable(), 1)
end

function T.rifle_without_sling_or_bag_has_no_room(t)
  local lo = new_lo({ "hip_holster" })
  local rec, reason = lo:stow_weapon("WEAPON_CARBINERIFLE", 120)
  t.eq(rec, nil)
  t.eq(reason, "no room")
end

function T.rifle_in_backpack_is_not_drawable(t)
  local lo = new_lo({ "backpack" })
  local rec = lo:stow_weapon("WEAPON_CARBINERIFLE", 120)
  t.eq(rec.where, "bag")
  t.eq(#lo:drawable(), 0)
  t.eq(lo:bag_free(), 14)
end

function T.second_pistol_needs_second_holster(t)
  local lo = new_lo({ "hip_holster", "shoulder_holster" })
  lo:stow_weapon("WEAPON_PISTOL")
  local second = lo:stow_weapon("WEAPON_COMBATPISTOL")
  t.eq(second.where, "mount")
  t.eq(lo:stow_weapon("WEAPON_SNSPISTOL"), nil)
end

function T.fastest_mount_first(t)
  local lo = new_lo({ "shoulder_holster", "hip_holster" })
  lo:stow_weapon("WEAPON_PISTOL")
  t.near(lo:draw_time("WEAPON_PISTOL"), 0.35)
end

function T.jacket_conceals_shoulder_holster(t)
  local lo = new_lo({ "shoulder_holster" })
  lo:stow_weapon("WEAPON_PISTOL")
  t.near(lo:exposure(nil), 0.5)
  lo:add_gear("jacket")
  lo:equip("jacket")
  t.near(lo:exposure(nil), 0.1, 1e-9)
  t.eq(lo:exposure("WEAPON_PISTOL"), 1, "in hand is always exposed")
end

function T.slung_rifle_is_exposed(t)
  local lo = new_lo({ "rifle_sling", "jacket" })
  lo:stow_weapon("WEAPON_CARBINERIFLE")
  t.eq(lo:exposure(nil), 1)
end

function T.items_fill_pockets_then_bag_then_stash(t)
  local lo = new_lo({ "med_pouch" }) -- 6 pockets
  local placed = lo:add_item("bandage", 8)
  t.eq(placed.pockets, 6)
  t.eq(placed.stash, 2)
  t.eq(lo:count_item("bandage", false), 6)
  t.eq(lo:count_item("bandage", true), 8)
  t.eq(lo:take_item("bandage", false), "pockets")
end

function T.stash_needs_home(t)
  local lo = new_lo({})
  lo:add_item("splint", 1)
  t.eq(lo:take_item("splint", false), nil)
  t.eq(lo:take_item("splint", true), "stash")
end

function T.unequip_moves_contents_to_stash(t)
  local lo = new_lo({ "hip_holster", "med_pouch" })
  lo:stow_weapon("WEAPON_PISTOL")
  lo:add_item("bandage", 4)
  lo:unequip("belt_right")
  lo:unequip("belt_back")
  t.eq(lo:find_weapon("WEAPON_PISTOL").where, "stash")
  t.eq(lo.data.stash.bandage, 4)
end

function T.move_weapon_rules(t)
  local lo = new_lo({ "hip_holster", "backpack" })
  local rec = lo:stow_weapon("WEAPON_PISTOL")
  t.ok(lo:move_weapon(rec, { where = "bag" }))
  t.eq(#lo:drawable(), 0)
  local ok, reason = lo:move_weapon(rec, { where = "stash" }, false)
  t.ok(not ok)
  t.eq(reason, "the stash is at home")
  t.ok(lo:move_weapon(rec, { where = "mount", slot = "belt_right", index = 1 }))
end

function T.armor_and_move_rate(t)
  local lo = new_lo({ "plate_carrier", "duffel" })
  t.eq(lo:armor(), 100)
  t.near(lo:move_rate(), 0.95 * 0.92)
end

return T

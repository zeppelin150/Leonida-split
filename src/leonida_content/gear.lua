-- Weapons, wearable gear and where things can be carried.
--
-- Space is one unit system for every container. Weapon classes decide
-- which mounts accept them:
--   compact   small pistols, fits any holster
--   sidearm   full-size pistols and tasers
--   pdw       machine pistols and SMGs
--   long      rifles and shotguns
--   melee     knives, bats
--   throwable grenades
local gear = {}

gear.weapon_space = { compact = 2, sidearm = 2, pdw = 4, long = 6, melee = 2, throwable = 1 }

-- Keys are GTA V weapon names for the test bed; GTA VI content will swap
-- them for its own names.
gear.weapons = {
  WEAPON_SNSPISTOL = { label = "Compact pistol", class = "compact" },
  WEAPON_PISTOL = { label = "Pistol", class = "sidearm" },
  WEAPON_COMBATPISTOL = { label = "Combat pistol", class = "sidearm" },
  WEAPON_STUNGUN = { label = "Taser", class = "sidearm" },
  WEAPON_MICROSMG = { label = "Machine pistol", class = "pdw" },
  WEAPON_SMG = { label = "SMG", class = "pdw" },
  WEAPON_CARBINERIFLE = { label = "Carbine", class = "long" },
  WEAPON_PUMPSHOTGUN = { label = "Pump shotgun", class = "long" },
  WEAPON_KNIFE = { label = "Knife", class = "melee" },
  WEAPON_BAT = { label = "Bat", class = "melee" },
  WEAPON_GRENADE = { label = "Grenade", class = "throwable" },
}

-- slot     where it is worn; one item per slot
-- mounts   ready-to-draw positions: classes, draw seconds, conceal 0-1,
--          visual anchor for the host
-- pockets  small item space, quick access
-- storage  bag space: holds weapons but they can't be drawn from it
-- covers   slots this layer hides (a jacket over a shoulder holster)
gear.items = {
  hip_holster = {
    name = "Hip holster", slot = "belt_right", price = 120,
    mounts = { { classes = { "sidearm", "compact" }, draw = 0.35, conceal = 0.35, visual = "hip" } },
  },
  shoulder_holster = {
    name = "Shoulder holster", slot = "under_left", price = 240,
    mounts = { { classes = { "sidearm", "compact" }, draw = 0.6, conceal = 0.5, visual = "shoulder" } },
  },
  thigh_holster = {
    name = "Thigh holster", slot = "thigh", price = 210,
    mounts = { { classes = { "sidearm", "compact" }, draw = 0.45, conceal = 0.2, visual = "thigh" } },
  },
  appendix_holster = {
    name = "Appendix holster (inside the waistband)", slot = "belt_front", price = 90,
    mounts = { { classes = { "compact", "sidearm" }, draw = 0.4, conceal = 0.75, visual = "appendix" } },
  },
  ankle_holster = {
    name = "Ankle holster", slot = "ankle", price = 160,
    mounts = { { classes = { "compact" }, draw = 1.1, conceal = 0.95, visual = "ankle" } },
  },
  chest_rig = {
    name = "Chest rig", slot = "chest", price = 650,
    mounts = { { classes = { "sidearm", "compact" }, draw = 0.5, conceal = 0.05, visual = "chest" } },
    pockets = 6,
  },
  rifle_sling = {
    name = "Rifle sling", slot = "sling", price = 90,
    mounts = { { classes = { "long", "pdw" }, draw = 0.8, conceal = 0.0, visual = "back" } },
  },
  knife_sheath = {
    name = "Knife sheath", slot = "belt_left", price = 60,
    mounts = { { classes = { "melee" }, draw = 0.4, conceal = 0.6, visual = "belt_left" } },
  },
  med_pouch = { name = "Med pouch", slot = "belt_back", price = 80, pockets = 6 },
  backpack = { name = "Backpack", slot = "back", price = 300, storage = 20, access = 3.0, conceal = 1.0 },
  duffel = { name = "Duffel bag", slot = "carry", price = 200, storage = 32, access = 4.0, conceal = 1.0, move_rate = 0.92 },
  jacket = {
    name = "Loose jacket", slot = "outer", price = 180, pockets = 2,
    covers = { "under_left", "belt_right", "belt_left", "belt_back", "belt_front" },
  },
  cargo_pants = { name = "Cargo pants", slot = "legs", price = 110, pockets = 4 },
  plate_carrier = {
    name = "Plate carrier", slot = "armor", price = 2400, armor = 100, conceal = 0.0, move_rate = 0.95,
  },
}

-- What a covered mount's concealment rises to under a jacket.
gear.COVERED_CONCEAL = 0.9

gear.starter = {
  lucia = { "jacket", "shoulder_holster", "cargo_pants", "med_pouch" },
  jason = { "hip_holster", "rifle_sling", "cargo_pants", "med_pouch", "backpack" },
}

return gear

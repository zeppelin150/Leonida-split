-- Body and medical tuning. Tuned to make gunfights frightening: one
-- untreated torso round can bleed you out in a few minutes, and a bad
-- wound costs you most of a game week.
--
-- Bleeding is in ml per real second; healing, infection and drug timers
-- run on game minutes (one GTA day is 48 real minutes).
local medical = {}

medical.BLOOD_MAX = 5000
medical.BLOOD_DEATH = 2000
medical.BLOOD_COLLAPSE = 2700
medical.REGEN_PER_GAME_MIN = 3

medical.parts = {
  head = { bleed = 1.3, pain = 1.4, label = "head" },
  torso = { bleed = 1.4, pain = 1.1, label = "torso" },
  arm_l = { bleed = 0.8, pain = 1.0, label = "left arm", limb = "arm" },
  arm_r = { bleed = 0.8, pain = 1.0, label = "right arm", limb = "arm" },
  leg_l = { bleed = 0.9, pain = 1.0, label = "left leg", limb = "leg" },
  leg_r = { bleed = 0.9, pain = 1.0, label = "right leg", limb = "leg" },
}

-- bleed      base ml/s at severity 1
-- clot       share of bleed that stops per real second on its own
-- heal_days  game days to heal when properly treated
-- needs_suture  heals at 35% speed until sutured
-- pain       pain points at severity 1
-- infect     infection points per game hour while open and dirty
-- scar       chance a healed wound leaves a scar
-- fracture   chance on a limb hit
medical.wounds = {
  gunshot = { label = "Gunshot wound", bleed = 5.5, clot = 0.0005, heal_days = 7, needs_suture = true,
    pain = 38, infect = 3.0, scar = 1.0, fracture = 0.25 },
  graze = { label = "Graze", bleed = 1.4, clot = 0.006, heal_days = 2, pain = 14, infect = 1.0, scar = 0.5 },
  laceration = { label = "Laceration", bleed = 2.6, clot = 0.003, heal_days = 3, needs_suture = true,
    pain = 22, infect = 2.0, scar = 0.6 },
  blunt = { label = "Blunt trauma", bleed = 0, clot = 1, heal_days = 1.5, pain = 18, infect = 0,
    scar = 0, fracture = 0.15 },
}

medical.FRACTURE = { heal_days = 10, unsplinted_rate = 0.15, pain = 35, splinted_pain = 14 }

-- Armour stops penetration but you still take the hit.
medical.ARMOR_BLUNT_SHARE = 0.4

-- Pain is masked for this long after being hurt, then comes back.
medical.ADRENALINE_SECONDS = 60

medical.INFECTED_AT = 25
medical.SEPSIS_AT = 60
medical.SEPSIS_HEALTH_DRAIN_PER_GAME_MIN = 0.25
medical.TOURNIQUET_SAFE_MIN = 120
medical.BANDAGE_DIRTY_MIN = 24 * 60

-- Consumables. `effect` names a handler in leonida/body/treatment.lua.
-- seconds is how long applying it takes.
medical.items = {
  bandage = { name = "Bandage", effect = "bandage", seconds = 5, space = 1, price = 35 },
  hemostatic = { name = "Hemostatic gauze", effect = "hemostatic", seconds = 7, space = 1, price = 140 },
  tourniquet = { name = "Tourniquet", effect = "tourniquet", seconds = 4, space = 1, price = 60 },
  suture_kit = { name = "Suture kit", effect = "suture", seconds = 25, space = 1, price = 220 },
  disinfectant = { name = "Disinfectant", effect = "disinfect", seconds = 4, space = 1, price = 25 },
  antibiotics = { name = "Antibiotics (course)", effect = "antibiotics", seconds = 2, space = 1, price = 300 },
  painkillers = { name = "Painkillers", effect = "painkillers", seconds = 2, space = 1, price = 40 },
  splint = { name = "Splint", effect = "splint", seconds = 15, space = 2, price = 90 },
  blood_bag = { name = "Blood bag", effect = "transfuse", seconds = 30, space = 2, price = 900 },
}

medical.starter = { bandage = 2, painkillers = 1 }

medical.HOSPITAL_BASE_FEE = 1500
medical.HOSPITAL_FEE_PER_WOUND = 2000

return medical

-- Body and medical tuning. Tuned to make gunfights frightening: one
-- untreated torso round can bleed you out in a few minutes, and a bad
-- wound costs you most of a game week.
--
-- Bleeding is in ml per real second; healing, infection and drug timers
-- run on game minutes (one GTA day is 48 real minutes). Field treatment
-- is the hemostatic syringe only; clinics (leonida_content/clinics.lua)
-- close wounds, set bones, treat infection and pain.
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
-- needs_suture  heals at 35% speed until a clinic closes it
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

-- The hemostatic syringe stops a wound bleeding for a few game hours.
-- After that it reopens at a fraction of its old rate unless a clinic
-- has closed it, so the syringe buys time to get to a doctor.
medical.HEMOSTATIC_HOLD_MIN = 6 * 60
medical.REOPEN_SHARE = 0.3

-- Field items. v1 has one: everything else happens at a clinic.
-- seconds is how long using it takes.
medical.items = {
  hemostatic_syringe = { name = "Hemostatic syringe", effect = "syringe", seconds = 2.5, space = 1, price = 450 },
}

medical.starter = { hemostatic_syringe = 2 }

medical.HOSPITAL_BASE_FEE = 1500
medical.HOSPITAL_FEE_PER_WOUND = 2000

return medical

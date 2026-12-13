-- Gear and medical stores. GTA V test positions, approximate (F8 to tune).
-- Weapons themselves are bought at the game's own gun stores and picked
-- up by the gear system.
return {
  outfitter_vespucci = {
    name = "Army surplus (Vespucci)",
    pos = { x = -1112.0, y = -1690.0, z = 4.4 },
    gear = { "hip_holster", "shoulder_holster", "ankle_holster", "knife_sheath", "rifle_sling",
      "chest_rig", "backpack", "duffel", "jacket", "cargo_pants", "med_pouch" },
    medical = { "bandage", "tourniquet" },
  },
  fence_armor = {
    name = "Back room armour (Sandy Shores)",
    pos = { x = 1963.5, y = 3742.0, z = 32.3 },
    requires = { "fence.unlocked" },
    gear = { "plate_carrier", "chest_rig" },
    medical = { "hemostatic", "blood_bag", "suture_kit" },
  },
  pharmacy_davis = {
    name = "Pharmacy (Davis)",
    pos = { x = 68.0, y = -1569.0, z = 29.6 },
    medical = { "bandage", "disinfectant", "painkillers", "antibiotics", "splint", "suture_kit" },
  },
  pharmacy_vinewood = {
    name = "Pharmacy (Vinewood)",
    pos = { x = 213.0, y = -20.0, z = 74.0 },
    medical = { "bandage", "hemostatic", "disinfectant", "painkillers", "antibiotics", "splint" },
  },
}

-- Gear stores. GTA V test positions, approximate (F8 to tune).
-- Weapons come from the game's own gun stores and are picked up by the
-- gear system. Medical care is at clinics (leonida_content/clinics.lua).
return {
  outfitter_vespucci = {
    name = "Army surplus (Vespucci)",
    pos = { x = -1112.0, y = -1690.0, z = 4.4 },
    gear = { "hip_holster", "shoulder_holster", "thigh_holster", "appendix_holster", "ankle_holster",
      "knife_sheath", "rifle_sling",
      "chest_rig", "backpack", "duffel", "jacket", "cargo_pants", "med_pouch" },
  },
  fence_armor = {
    name = "Back room armour (Sandy Shores)",
    pos = { x = 1963.5, y = 3742.0, z = 32.3 },
    requires = { "fence.unlocked" },
    gear = { "plate_carrier", "chest_rig" },
    medical = { "hemostatic_syringe" },
  },
}

-- Clinics. GTA V test positions, approximate (F8 to tune).
--
-- requires      story flags before it shows up
-- unlock_price  one-time retainer before they'll see you
-- refuses       wound kinds they won't treat
-- minutes       game time a visit takes (the clock jumps forward)
-- prices        per wound / fracture for wound services, flat for body ones
-- sells         field items you can buy there
return {
  urgent_care = {
    name = "Urgent care (Little Seoul)",
    pos = { x = -497.0, y = -335.0, z = 34.5 },
    refuses = { "gunshot" }, -- they'd have to report it
    minutes = 90,
    prices = { clean_wounds = 180, close_wounds = 450, set_fractures = 1200, antibiotics = 220, pain = 90 },
  },
  back_alley_doc = {
    name = "Back-alley doc (Strawberry)",
    pos = { x = 266.0, y = -1263.0, z = 29.3 },
    requires = { "fence.unlocked" },
    minutes = 150,
    prices = { clean_wounds = 300, close_wounds = 1500, set_fractures = 2500, antibiotics = 600, pain = 250 },
    sells = { "hemostatic_syringe" },
  },
  private_surgeon = {
    name = "Private surgeon (Rockford Hills)",
    pos = { x = -682.0, y = 89.0, z = 55.9 },
    requires = { "lucia.first_bank" },
    unlock_price = 25000,
    minutes = 60,
    prices = { clean_wounds = 600, close_wounds = 3000, surgery = 8000, set_fractures = 4000,
      antibiotics = 900, pain = 500, transfusion = 3500 },
    sells = { "hemostatic_syringe" },
  },
}

-- Properties. GTA V test locations, approximate; tune with F8 in game.
--
-- owner     only this character can buy or hold it (nil = either)
-- requires  story flags needed before it shows up
-- workbench where the deck workbench sits (homes only)
local properties = {
  eclipse_towers = {
    name = "Lucia's apartment (Eclipse Towers)", owner = "lucia",
    price = 0, income = 0, upkeep = 150, requires = { "story.split" },
    pos = { x = -773.9, y = 309.6, z = 85.7 },
    workbench = { x = -771.5, y = 311.8, z = 85.7 },
  },
  del_perro_heights = {
    name = "Jason's apartment (Del Perro Heights)", owner = "jason",
    price = 0, income = 0, upkeep = 150, requires = { "story.split" },
    pos = { x = -1447.1, y = -538.3, z = 34.7 },
    workbench = { x = -1444.6, y = -536.1, z = 34.7 },
  },
  vespucci_garage = {
    name = "Vespucci chop garage",
    price = 85000, income = 1800, upkeep = 300, requires = { "story.split" },
    pos = { x = -1150.2, y = -1520.4, z = 4.4 },
  },
  mirror_park_bar = {
    name = "Mirror Park bar",
    price = 140000, income = 2600, upkeep = 500, requires = { "story.split" },
    pos = { x = 1165.0, y = -645.0, z = 61.5 },
  },
  sandy_trailer = {
    name = "Sandy Shores trailer", owner = "jason",
    price = 22000, income = 400, upkeep = 50, requires = { "fence.unlocked" },
    pos = { x = 1973.6, y = 3816.3, z = 33.4 },
  },
}

return properties

-- Cyber deck parts, programs and the stores that sell them.
--
-- Store positions are GTA V test locations and are approximate: stand at
-- the counter in game, press F8, and paste the logged position here.
local deck = {}

deck.parts = {
  -- chassis: shielding adds to stealth
  scrap_frame = { slot = "chassis", name = "Scrap-frame chassis", price = 400, shielding = 0 },
  milspec_shell = { slot = "chassis", name = "Milspec shell", price = 6500, shielding = 0.15 },

  -- cpu: power speeds up CRACK and DECRYPT
  pentagram_2c = { slot = "cpu", name = "Pentagram 2-core", price = 800, power = 1 },
  hexcore_r5 = { slot = "cpu", name = "Hexcore R5", price = 3500, power = 2 },
  quantra_x9 = { slot = "cpu", name = "Quantra X9", price = 12000, power = 3 },
  quantra_oc = { slot = "cpu", name = "Quantra X9 (overclocked)", price = 28000, power = 4 },

  -- ram: concurrent processes
  ram_8 = { slot = "ram", name = "8GB RAM kit", price = 300, processes = 2 },
  ram_32 = { slot = "ram", name = "32GB RAM kit", price = 1800, processes = 3 },
  ram_128 = { slot = "ram", name = "128GB RAM kit", price = 7500, processes = 4 },

  -- storage: GB available for programs
  flash_4 = { slot = "storage", name = "4GB flash drive", price = 250, capacity = 4 },
  nvme_8 = { slot = "storage", name = "8GB NVMe module", price = 1500, capacity = 8 },
  nvme_16 = { slot = "storage", name = "16GB NVMe module", price = 5000, capacity = 16 },

  -- nic: range in metres and stealth
  usb_dongle = { slot = "nic", name = "USB wifi dongle", price = 200, range = 25, stealth = 0 },
  directional = { slot = "nic", name = "Directional antenna kit", price = 2200, range = 60, stealth = 0.05 },
  mesh_relay = { slot = "nic", name = "Mesh relay rig", price = 9000, range = 120, stealth = 0.15 },

  -- battery: session length in seconds
  power_bank = { slot = "battery", name = "Phone power bank", price = 100, seconds = 120 },
  laptop_cells = { slot = "battery", name = "Laptop cell pack", price = 900, seconds = 300 },
  field_battery = { slot = "battery", name = "Field battery", price = 4000, seconds = 600 },

  -- crypto: highest file encryption DECRYPT can break
  crypto_l1 = { slot = "crypto", name = "Crypto coprocessor L1", price = 3000, level = 1 },
  crypto_l2 = { slot = "crypto", name = "Crypto coprocessor L2", price = 11000, level = 2 },
  crypto_l3 = { slot = "crypto", name = "Crypto coprocessor L3", price = 30000, level = 3 },
}

deck.programs = {
  looper = { name = "LOOPER camera loop", size = 1, price = 1500 },
  killswitch = { name = "KILLSWITCH device kill", size = 2, price = 4000 },
  decryptor = { name = "DECRYPTOR", size = 2, price = 6000 },
  spoofer = { name = "SPOOFER trace decoy", size = 2, price = 9000 },
}

deck.stores = {
  dd_mirror_park = {
    name = "Digital Den (Mirror Park)",
    pos = { x = 1137.6, y = -470.4, z = 66.7 },
    requires = { "deck.unlocked" },
    parts = { "scrap_frame", "pentagram_2c", "hexcore_r5", "ram_8", "ram_32", "flash_4", "nvme_8",
      "usb_dongle", "directional", "power_bank", "laptop_cells" },
    programs = { "looper", "killswitch" },
  },
  dd_little_seoul = {
    name = "Digital Den (Little Seoul)",
    pos = { x = -658.0, y = -857.5, z = 24.5 },
    requires = { "deck.unlocked" },
    parts = { "hexcore_r5", "quantra_x9", "ram_32", "nvme_8", "nvme_16", "directional",
      "laptop_cells", "field_battery", "crypto_l1", "crypto_l2" },
    programs = { "decryptor" },
  },
  sandy_fence = {
    name = "Back room (Sandy Shores)",
    pos = { x = 1961.5, y = 3740.0, z = 32.3 },
    requires = { "fence.unlocked" },
    parts = { "milspec_shell", "quantra_oc", "ram_128", "mesh_relay", "crypto_l3" },
    programs = { "spoofer" },
  },
}

-- Dev menu "Give starter deck".
deck.starter = {
  parts = { "scrap_frame", "pentagram_2c", "ram_8", "flash_4", "usb_dongle", "power_bank" },
  programs = { "looper" },
}

return deck

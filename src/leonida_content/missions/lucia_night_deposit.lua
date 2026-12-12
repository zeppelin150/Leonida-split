-- Lucia's first deck job: hack the Great Ocean Highway branch from the
-- car park across the road. How cleanly she hacks decides what the
-- getaway looks like.
local bank = { x = -2962.6, y = 482.6, z = 15.7 }
local lot = { x = -2975.0, y = 465.0, z = 15.2 }

return {
  id = "lucia_01_night_deposit",
  title = "Night Deposit",
  character = "lucia",
  requires = { "story.split" },
  start = { pos = { x = -770.0, y = 305.0, z = 85.7 }, radius = 2 },
  reward = 32000,
  sets_flags = { "lucia.first_bank" },
  stages = {
    { objective = { type = "goto", pos = lot, radius = 8, label = "Park up across from the Fleeca branch" } },
    { objective = { type = "terminal", target = "bank_goh", on_trace = "alarm", alarm_wanted = 3,
      label = "Jack in and open the vault" } },
    { objective = { type = "wait", seconds = 4, message = "Crew is in. Watch the door." } },
    {
      spawns = {
        -- Guards respond only if the alarm went off.
        { group = "guards", model = "s_m_m_security_01", weapon = "WEAPON_PISTOL", tier = "street",
          count = 3, area = { pos = bank, radius = 12 }, unless = "alarm_silenced" },
        { group = "response", model = "s_m_y_swat_01", weapon = "WEAPON_CARBINERIFLE", tier = "pro",
          count = 4, area = { pos = bank, radius = 25 }, when = "alarm_tripped" },
      },
      objective = { type = "eliminate", groups = { "guards", "response" }, label = "Cover the crew's exit" },
    },
    { objective = { type = "lose_wanted", label = "Get clear" } },
  },
}

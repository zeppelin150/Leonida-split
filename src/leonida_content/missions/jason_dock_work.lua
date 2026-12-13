-- Jason's first job after the split: a container yard hit that turns into
-- a siege. Tests goto, eliminate, survive waves and lose_wanted.
local yard = { x = 500.0, y = -3050.0, z = 6.0 }

return {
  id = "jason_01_dock_work",
  title = "Dock Work",
  character = "jason",
  requires = { "story.split" },
  start = { pos = { x = -1442.0, y = -545.0, z = 34.7 }, radius = 2 },
  reward = 18000,
  sets_flags = { "fence.unlocked" },
  stages = {
    { objective = { type = "goto", pos = yard, radius = 15, label = "Get to the container yard on Elysian Island" } },
    {
      spawns = {
        -- The crew is loitering. Walk in with your gun hidden and you can
        -- get close; show it and they open up.
        { group = "crew", model = "g_m_y_mexgoon_01", weapon = "WEAPON_SMG", tier = "crew",
          count = 5, area = { pos = yard, radius = 18 }, aware = false },
      },
      objective = { type = "eliminate", groups = { "crew" }, label = "Take out the crew" },
    },
    {
      objective = {
        type = "survive", seconds = 75, label = "Hold the yard until the buyer shows",
        waves = {
          { at = 10, message = "Reinforcements pulling in", spawns = {
            { group = "wave1", model = "g_m_y_mexgoon_02", weapon = "WEAPON_CARBINERIFLE", tier = "pro",
              count = 4, area = { pos = yard, radius = 30 } },
          } },
          { at = 45, message = "They brought professionals", spawns = {
            { group = "wave2", model = "s_m_y_blackops_01", weapon = "WEAPON_CARBINERIFLE", tier = "elite",
              count = 3, area = { pos = yard, radius = 35 } },
          } },
        },
      },
    },
    { objective = { type = "lose_wanted", min_level = 2, label = "Lose the cops" } },
  },
}

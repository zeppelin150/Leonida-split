-- Clock functions for GTA V through LuaV.
return {
  now = function()
    return MISC.GET_GAME_TIMER()
  end,
  clock_hour = function()
    return CLOCK.GET_CLOCK_HOURS()
  end,
}

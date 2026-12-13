-- Clock functions for GTA V through LuaV.
return {
  now = function()
    return MISC.GET_GAME_TIMER()
  end,
  clock_hour = function()
    return CLOCK.GET_CLOCK_HOURS()
  end,
  clock_minute = function()
    return CLOCK.GET_CLOCK_MINUTES()
  end,
  -- Moves the game clock on (a clinic visit).
  skip = function(minutes)
    local h = math.floor(minutes / 60)
    CLOCK.ADD_TO_CLOCK_TIME(h, minutes - h * 60, 0)
  end,
}

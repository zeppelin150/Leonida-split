"""Where Islas del Sol makes its money: the straw market, the rum house, the shed where the parade is glued together, and the hall for the ships.

They stand in four different parts of the town, one of each, and have nothing in common but the sun (the stand-ins are in tools/terrain/kit_sol_trade.py):

                    shape                                        colours                              what one sees from afar
    straw market    three naves on painted posts, lanterns       straw, coral, turquoise, yellow      gables plaited out of boards, like one huge basket
    rum house       stone house, mill tower, still hall          bare coral stone, butter, bottle     a windmill with its bare arms, copper in an arch
    Junkanoo hall   a tin shed behind a false front              magenta, yellow, turquoise, orange   the front is a face: eyes, a crown, a door for a mouth
    cruise hall     one long hall of glass under five sails      white, sea glass, one coral line     the roof itself, and a name in tall letters
"""
from shop.order import model

from . import sol_trade_cruise, sol_trade_junk, sol_trade_rum, sol_trade_straw


@model("sol_straw_market_{:02d}", (1,), dirt=.9)
def straw_market(m, n):
    """Forty women have sold here since the old market burned, and each says the others buy theirs from a ship."""
    sol_trade_straw.market(m)


@model("sol_rum_distillery_{:02d}", (1,), dirt=1.)
def rum_distillery(m, n):
    """Ron Caracol: cane, then molasses, then nothing for six years but the patience of oak."""
    sol_trade_rum.distillery(m)


@model("sol_junkanoo_hall_{:02d}", (1,), dirt=.9)
def junkanoo_hall(m, n):
    """The shack of Los Gallos. They have come second eleven times, and will tell you why."""
    sol_trade_junk.hall(m)


@model("sol_cruise_hall_{:02d}", (1,), dirt=.4)
def cruise_hall(m, n):
    """Five sails that never leave. On Tuesdays and Fridays two ships come in and four thousand people ask where the toilets are."""
    sol_trade_cruise.hall(m)

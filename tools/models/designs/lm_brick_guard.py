"""The Old Coast Guard Offices: a brick storehouse of the 1850s on the harbour, its render falling off in sheets, where the coast guard sat until the shops moved in."""
from shop.order import model

from .lm_brick_guard_back import back, roof
from .lm_brick_guard_front import front
from .lm_brick_guard_market import market
from .lm_brick_guard_sides import cornice, lane_side, yard_side
from .lm_brick_guard_stand import behind, yard
from .lm_brick_guard_street import street


@model("cayo_old_coast_guard_offices", dirt=.6, soil="#8d7a62")
def guard(m, n):
    front(m, market)
    yard_side(m), lane_side(m), back(m)
    for side in (1, -1):
        cornice(m, side)
    roof(m)
    street(m), yard(m), behind(m)

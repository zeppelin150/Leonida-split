"""The Second National Bank: a little Moorish bank of 1897 in stripes of red and cream, on a corner lot, with a turret over its door."""
from shop.order import model

from .lm_brick_bank_back import back_wall, roof
from .lm_brick_bank_balcony import BAYS, balcony, front
from .lm_brick_bank_life import street, yard
from .lm_brick_bank_lobby import lobby
from .lm_brick_bank_plan import C, FRONT, GATE, HALF, LAST, LEFT, RIGHT
from .lm_brick_bank_tower import door_wall, returns, turret
from .lm_brick_bank_walls import plinth, walls


@model("cayo_second_national_bank", dirt=.35, soil="#8d7a62")
def bank(m, n):
    walls(m)
    side = .5 - GATE / HALF / 2
    left, right = C[1] + (C[2] - C[1]) * side, C[2] + (C[1] - C[2]) * side          # the door breaks the plinth
    plinth(m, [LAST[0], LAST[1], RIGHT[1], *C[:2], left])
    gap = [(FRONT[0][0] - BAYS[3] + s * .575, FRONT[0][1]) for s in (1, -1)]
    plinth(m, [right, *C[2:4], FRONT[0], gap[0]])
    plinth(m, [gap[1], FRONT[1], LEFT[1]])
    door_wall(m)
    front(m)
    balcony(m)
    back_wall(m)
    roof(m)
    lobby(m)
    street(m)
    yard(m)
    turret(m)
    returns(m)

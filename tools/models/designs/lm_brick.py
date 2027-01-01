"""The Old Costume House: the custom house of 1891 in deep red brick, now a museum of clothes."""
from shop.order import model

from .lm_brick_house import walls
from .lm_brick_house_life import life
from .lm_brick_house_porch import porch
from .lm_brick_house_roof import pipes, roof


@model("cayo_old_costume_house", dirt=.45, soil="#8d7a62")
def costume_house(m, n):
    walls(m)
    porch(m)
    roof(m)
    pipes(m)
    life(m)

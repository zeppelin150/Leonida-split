"""Casa Marea: the big hotel of 1920 at the end of the street, built for people who came by train and stayed the winter."""
from shop.order import model

from .lm_hotels_marea_front import front
from .lm_hotels_marea_green import green, mending
from .lm_hotels_marea_roof import roof
from .lm_hotels_marea_sea import sea
from .lm_hotels_marea_walls import half


@model("cayo_casa_marea", dirt=.5, soil="#9a8a6c")
def casa_marea(m, n):
    for left in (False, True):
        with m.at(mirror=left):
            half(m, left)
    front(m)
    sea(m)
    roof(m)
    green(m)
    mending(m)

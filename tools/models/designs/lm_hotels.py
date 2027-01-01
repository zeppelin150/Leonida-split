"""Two grand hotels and a buoy: Casa Marea by the sea, Hotel La Caracola on the corner of the main street, and the Southernmost-ish Point."""
from shop.order import model

from .lm_hotels_point import buoy, pad, tourists


@model("cayo_southernmost_ish_point", dirt=.35)
def point(m, n):
    pad(m)
    buoy(m)
    tourists(m)

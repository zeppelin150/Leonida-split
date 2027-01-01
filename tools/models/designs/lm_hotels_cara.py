"""Hotel La Caracola: seven storeys of 1926 on the main street, the tallest thing in town then and, by order of the town, for ever."""
from shop.order import model

from .lm_hotels_cara_back import back
from .lm_hotels_cara_bar import bar
from .lm_hotels_cara_roof import roof
from .lm_hotels_cara_street import street
from .lm_hotels_cara_tower import blade, tower


@model("cayo_hotel_la_caracola", dirt=.5, soil="#9a8a6c")
def caracola(m, n):
    street(m)
    bar(m)
    tower(m)
    blade(m)
    roof(m)
    back(m)

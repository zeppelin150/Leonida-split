"""The big money on Islas del Sol: a casino built like a sandcastle, the pink grand hotel of 1922, and a temple that was never Mayan."""
from shop.order import model

from .resort_casino import casino
from .resort_hotel import grand_hotel
from .resort_temple import water_temple


@model("sol_casino_01", dirt=.45, soil="#b9a888")
def casino_monte_sol(m, n):
    casino(m)


@model("sol_grand_hotel_01", dirt=.45, soil="#b9a888")
def el_colonial(m, n):
    grand_hotel(m)


@model("sol_water_temple_01", dirt=.45, soil="#b9a888")
def templo_del_agua(m, n):
    water_temple(m)

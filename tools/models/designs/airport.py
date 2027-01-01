"""The airport: the terminal of 1957 with its hall of glass, the roof over the kerb in front of it, and the bridges that reach out to the planes.

The same terminal stands on Cayo Hueso and on Islas del Sol, so nothing on it names the place.
"""
from shop.order import model

from .airport_back import bags, kitchens
from .airport_bridge import cab, drive, tunnels, works
from .airport_canopy import shelter, waiting
from .airport_hall import hall
from .airport_inside import inside
from .airport_mural import pictures
from .airport_ops import block, roof
from .airport_roofs import roofs
from .airport_watch import watch
from .airport_wings import wing


@model("cayo_airport_terminal_01", dirt=.7)
def terminal(m, n):
    hall(m)
    wing(m, 1, bags)
    wing(m, -1, kitchens)
    inside(m)
    pictures(m)
    roofs(m)


@model("cayo_airport_canopy_01", dirt=.8)
def canopy(m, n):
    shelter(m)
    waiting(m)


@model("cayo_airport_jet_bridge_01", dirt=.5)
def jet_bridge(m, n):
    tunnels(m)
    cab(m)
    drive(m)
    works(m)


@model("cayo_cg_ops_center_01", dirt=.8)
def operations(m, n):
    block(m)
    roof(m)
    watch(m)

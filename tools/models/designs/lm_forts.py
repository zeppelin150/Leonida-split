"""The three brick forts of Cayo Hueso: Fort Zachary at the harbour mouth and the two Martini towers on the beach."""
from shop.order import model

from . import lm_forts_east, lm_forts_west, lm_forts_zach


@model("cayo_fort_west_martini", dirt=.55, soil="#a59a82")
def west_martini(m, n):
    """What the navy's guns and a hundred summers left of it, kept by a garden club."""
    lm_forts_west.fort(m)


@model("cayo_fort_zachary", dirt=.5, soil="#a59a82")
def zachary(m, n):
    """Six sides of brick in their own moat, half of them cut down by the army that came after."""
    lm_forts_zach.fort(m)


@model("cayo_fort_east_martini", dirt=.5, soil="#a59a82")
def east_martini(m, n):
    """A tower in a ring of vaults that never fired a shot, and the doll that has made up for it."""
    lm_forts_east.fort(m)

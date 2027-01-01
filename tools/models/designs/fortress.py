"""The fortress on Cayo Secreto: an old Spanish and English wall that the boss of Isla Rosa had cast over in concrete, and what his garrison lives with.

Gate, breach and stair belong to the wall, which has a walk along it 2.9 m up. The barracks, the ammunition store and the alarm posts stand in the yard. The tent is
the other side's: Merryweather's picket on its own cay.
"""
from shop.order import model

from . import fortress_barracks, fortress_breach, fortress_gate, fortress_small, fortress_store, fortress_tent


@model("sol_fort_gate_01", dirt=.8, soil="#a5957a")
def gate(m, n):
    """A ship's side for a gate, with her name cut in two."""
    fortress_gate.gate(m)


@model("sol_fort_breach_01", dirt=.8, soil="#a5957a")
def breach(m, n):
    """Where the wall came down, and what has been done about it so far."""
    fortress_breach.breach(m)


@model("sol_fort_stair_01", dirt=.9, soil="#a5957a")
def stair(m, n):
    """Steps to the wall walk."""
    fortress_small.stair(m)


@model("sol_alarm_post_01", dirt=.7, soil="#a5957a")
def alarm(m, n):
    """Horns on a pole, and the box with the button."""
    fortress_small.alarm(m)


@model("sol_guard_post_{:02d}", (1, 2), dirt=.7, soil="#a5957a")
def guard_post(m, n):
    """The north and the south barracks."""
    fortress_barracks.barracks(m, n)


@model("sol_ammo_store_01", dirt=.8, soil="#a5957a")
def ammo_store(m, n):
    """A powder house under turf."""
    fortress_store.store(m)


@model("sol_field_tent_01", dirt=.8, soil="#a5957a")
def field_tent(m, n):
    """The hired company's tent."""
    fortress_tent.tent(m)

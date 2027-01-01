"""Casino Monte Sol, a sandcastle as tall as a church: the founder had it drawn from one his daughter made on the beach with a bucket, and nobody at the bank dared to ask.
Four bucket towers, of which one is still under its bucket, a dome of glass over the tables, arches of gold, a red sign one can read from the bridge."""
import numpy as np

from parts import mouldings
from parts.walls import slab
from parts.wear import band
from shop.solids import box, floor, panel

from .resort_casino_back import back
from .resort_casino_dome import dome, rooftop
from .resort_casino_front import front
from .resort_casino_hall import hall
from .resort_casino_plan import BACK, CROWN, FRONT, GROUND, ROOF, SAND, TOWERS, TRIM, WIDE
from .resort_casino_side import side
from .resort_casino_towers import tower, unmoulded
from .resort_casino_yard import yard


def casino(m):
    shell(m)
    hall(m)
    front(m)
    for s in (-1, 1):
        side(m, s)
    back(m)
    for x, y in TOWERS:
        tower(m, x, y)
    unmoulded(m)
    dome(m)
    rooftop(m)
    yard(m)


def shell(m):
    """The ground the house stands on, the roof, and the wall above the canopy."""
    ground = [(-36, -27), (36, -27), (36, 27), (-36, 27)]
    floor(m, "concrete", [(-36, -27), (36, -27), (36, FRONT + .2), (-36, FRONT + .2)], GROUND, cut=3., tint="#cfc6b4")
    floor(m, "terrazzo", [(-36, FRONT + .2), (36, FRONT + .2), (36, 27), (-36, 27)], GROUND, cut=2., tint="#ead9c6")
    for a, b in zip(ground, ground[1:] + ground[:1]):
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        with m.along(a, b):
            panel(m, "concrete", slab(long, GROUND + .8, -.8), cut=3., tint="#c9c0ae")
    floor(m, "membrane", [(-WIDE + .3, BACK + .3), (WIDE - .3, BACK + .3), (WIDE - .3, FRONT - .3), (-WIDE + .3, FRONT - .3)], ROOF, cut=3., tint="#dcd8cc")
    rim = [((WIDE, FRONT), (-WIDE, FRONT)), ((-WIDE, FRONT), (-WIDE, BACK)), ((-WIDE, BACK), (WIDE, BACK)), ((WIDE, BACK), (WIDE, FRONT))]
    for a, b in rim:
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        with m.along(a, b):
            teeth(m, long)
            with m.at(0, .3, 0):
                panel(m, "stucco", slab(long - .6, CROWN - ROOF + .0125, ROOF) + (.3, 0), flip=True, cut=3., tint=SAND)


def teeth(m, long):
    """The top of a wall: a rope of wet sand, a flat top, and merlons as a child cuts them, none quite like the next."""
    mouldings.moulding(m, [(0, 0), (long, 0)], "string", z=CROWN - .62, h=.34, out=.16, stuff="smooth", tint=TRIM, joint=0, steps=1)
    box(m, "stucco", (.0, -.003, CROWN - .01), (long, .3, CROWN + .012), bevel=0, hide="bf", cut=3., tint=SAND)
    count = round((long - 8.6) / 2.05)
    for x in np.linspace(4.9, long - 4.9, count):
        w, h = m.rnd(.48, .56), m.rnd(.74, .84)
        box(m, "stucco", (x - w, -.03, CROWN - .03), (x + w, .31, CROWN + h), bevel=.07, hide="b", cut=3., tint=SAND, vary=.03)
    band(m, "streaks", 4.2, long - 4.2, CROWN - .64, 1.9, .45)

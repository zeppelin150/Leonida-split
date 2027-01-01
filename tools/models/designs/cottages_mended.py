"""The cottage that the storm went through. Half of it is old and sky blue, half of it is timber that came on a boat last month."""
import math

import parts.roofs_more          # noqa: F401  it is what knows how to lay patched tin
from parts import fittings, porch, rooftop, roofs, walls, wear
from parts.fittings import hang
from parts.doors import Door
from parts.windows import Window
from shop import letters
from shop.order import model
from shop.solids import beam, box, tube

from .cottages import FLOOR, FOOT, FRONT, LOW, flight, under, wall
from .cottages_frame import stoop, strew
from .cottages_green import growing
from .cottages_roofs import drain, folded
from .cottages_things import PINE, gas, lumber, plywood, sawhorses, tap, wreckage
from .cottages_yards import tarpaulin

COURSE, BLUE = .115, "#b9d8e6"          # one lapped board; what is left of the old paint
NEW = roofs.Style("corrugated", tint="#7f8c93", trim=PINE, under=PINE, age=.05, how=dict(pitch=.12, long=2.3, stuff="seam"))
OLD = roofs.Style("patched", trim="white", under="haint", age=.8, how=dict(loads=.6))


@model("sol_clapboard_cottage_{:02d}", (8,), dirt=1.15)
def mended(m, n):
    """One side of the roof is new and the other is held down with tyres; the porch roof is a tarpaulin, and the wing is so new that it isn't painted.
    On the sheet over the window it says that they are still here, and on the wall how high the water stood."""
    x0, x1, back, top, rise = -3.15, 1.2, -3.2, 3.1, 1.55
    mid, half, look = (x0 + x1) / 2, (x1 - x0) / 2, dict(tint=BLUE, high=top + .03, age=.95)
    under(m, [(x1, FRONT), (x0, FRONT), (x0, back), (x1, back), (3.45, -2.8), (3.45, 1.9)], rooms=((x0, back, x1, FRONT), (x1, -2.8, 3.45, 1.9)), stuff="cinder")
    patched_wall(m, (x1, FRONT), (x0, FRONT), [(.82, .72, Window(.62, 1.35, shutters="louvre", shade="oxblood", pitch=.07)), (2.1, 0, Door(.92, 2.06, "panel", "#9fc244"))],
                 [(2.66, 0, 4.35, 4), (1.15, 20, 3.3, 23)], rise=rise, **look)
    patched_wall(m, (x0, FRONT), (x0, back), [(1.5, .8, Window(.8, 1.25)), (4.7, .8, Window(.8, 1.25, shutters="board", shade="oxblood"))], [(2.2, 2, 4., 9), (5.35, 0, 6.3, 5)], **look)
    patched_wall(m, (x0, back), (x1, back), [(1.3, 0, Door(.82, 2., "plank", "white")), (3.1, .9, Window(1., 1., "slider"))], [(1.8, 0, 2.55, 7), (.5, 21, 2.2, 24)], rise=rise, **look)
    wall(m, (x1, back), (x1, FRONT), gone=[(.4, FOOT, 5.1, 2.6)], ends=(1, 1), weeds=0, **look)
    with m.at(mid, (FRONT + back) / 2, turn=90):
        folded(m, (FRONT - back) / 2, [(half, top), (0, top + rise), (-half, top)], (OLD, NEW), over=.3, rake=.3)
    wing(m, x1, 3.45, -2.8, 1.9)
    tarp_porch(m, x0, x1)
    marks(m, x0, x1)
    works(m, x0, x1, back)


def patched_wall(m, a, b, things, spots, **look):
    """An old wall with some of its boards replaced. spots are where, as (from, first board, to, last board), counted from the foot."""
    places = [(u, FOOT + COURSE * p, v, FOOT + COURSE * q) for u, p, v, q in spots]
    wall(m, a, b, things, gone=places, **look)
    with m.along(a, b):
        for u, p, v, q in places:
            walls.siding(m, [(u, p), (v, p), (v, q), (u, q)], tint=PINE, age=0., vary=.09)


def wing(m, x0, x1, back, front, low=2.34, high=2.74):
    """The new room along the side, in bare boards."""
    look = dict(tint=PINE, trim=PINE, kind="batten", age=0., weeds=.15)
    wall(m, (x1, front), (x0, front), [((x1 - x0) / 2, .75, Window(1., 1., "slider", trim="white"))], high=low, end=high, ends=(1, 0), **look)
    wall(m, (x1, back), (x1, front), [(1.2, .75, Window(.8, .95, "slider")), (3.5, .75, Window(.8, .95, "slider"))], high=low, **look)
    wall(m, (x0, back), (x1, back), [(1.1, 1.05, Window(.6, .6, "jalousie"))], high=high, end=low, ends=(0, 1), **look)
    with m.at((x0 + x1) / 2, (front + back) / 2, turn=-90):
        roofs.shed(m, front - back, x1 - x0, low, high, NEW, over=.26, side=.22)


def tarp_porch(m, x0, x1, edge=4.34):
    """New boards on new posts, and for a roof a tarpaulin from the wall to two poles. One bay of the rail is done."""
    for a, b, y in ((x0, -1.5, edge), (-.3, x1, edge), (-1.5, -.3, 3.62)):
        porch.deck(m, a, FRONT, b, y, FLOOR, stuff="paint", tint=PINE, age=.1, edge=False)
        for p, q in (((b, y), (a, y)), ((a, y), (a, FRONT)), ((b, FRONT), (b, y))):
            with m.along(p, q):          # the boards along its edge, which porch.deck would leave white
                beam(m, "paint", (0, .014, FLOOR - .106), (math.dist(p, q), .014, FLOOR - .106), .142, .04, up=(0, -1, 0), bevel=.003, tint=PINE)
    flight(m, 1.18, -.9, 3.62, tint=PINE, stuff="paint")
    for x, top in ((x1 - .1, 2.44), (-.25, FLOOR + 1.), (-1.55, FLOOR + 1.), (x0 + .1, 2.36)):
        box(m, "cement", (x - .2, edge - .29, LOW), (x + .2, edge + .11, .06), bevel=.015), porch.column(m, x, edge - .09, .05, top, "square", .1, PINE)
    fittings.post_shoe(m, x0 + .1, edge - .09, .054, .1, high=.12, tint="silver")
    for z in (.95, .55):
        beam(m, "paint", (x0 + .1, edge - .15, FLOOR + z), (-1.55, edge - .15, FLOOR + z), .13, .035, up=(0, -1, 0), bevel=.003, tint=PINE)
        beam(m, "paint", (x0 + .05, FRONT, FLOOR + z), (x0 + .05, edge - .1, FLOOR + z), .13, .035, up=(1, 0, 0), bevel=.003, tint=PINE)
    tarpaulin(m, ((x0 + .02, edge + .02, 2.42), (x1 + .02, edge + .02, 2.5), (x1 + .05, FRONT + .04, 2.96), (x0 + .02, FRONT + .04, 2.96)), .1, "royal", n=7,
              ties=((0, (x0 - .3, edge + .3, 0)), (1, (x1 + .4, edge + .3, 0))))
    tube(m, "rubber", hang((x0 + .1, edge - .09, 2.3), (.1, FRONT + .01, 2.72), .12, 6), .008, 4, end="none", tint="orange"), fittings.bulb(m, -1.55, 3.68, 2.38, .034, .05)
    beam(m, "paint", (x0, FRONT + .045, 2.97), (x1, FRONT + .045, 2.97), .1, .04, up=(0, 1, 0), bevel=.003, tint=PINE)
    lumber(m, .42, 3.95, FLOOR, turn=2, n=(3, 3, 2), long=1.2, blocks=False)
    strew(m, ("toolbox", -1.9, 3.4, 20), ("chair_blue", -2.65, 3.6, 15))


def marks(m, x0, x1):
    """The sheet over the window, the line the water left and what is written beside it, the number on the new door."""
    with m.along((x1, FRONT), (x0, FRONT)):
        plywood(m, 1.06, 1.42, 3.5, FLOOR + .66, -.024, "AQUÍ|SEGUIMOS")
    for a, b, x in (((x1, FRONT), (x0, FRONT), None), ((x0, FRONT), (x0, -3.2), 3.1)):
        with m.along(a, b):
            long = max(abs(a[0] - b[0]), abs(a[1] - b[1]))
            wear.band(m, "splash", 0, long, FOOT, .98, .95, -.022, holes=[(.3, 1., 1.3, 3), (1.6, 0, 2.6, 3)] if x is None else [(1., 1., 2., 3), (4.2, 1, 5.2, 3)], tint="umber")
            if x:
                box(m, "paint", (x - .5, -.027, 1.315), (x + .5, -.024, 1.33), bevel=0, hide="b", tint="oxblood")
                letters.flat(m, "paint", [("oxblood", letters.moved(letters.lay("HASTA AQUÍ", "marker", high=.13), x, 1.43))], y=-.0245)


def works(m, x0, x1, back):
    """Round the house: the sawhorses, the heap of what came off, the ladder, a generator with its cable through the window, and the pipe and tap behind."""
    sawhorses(m, 2.45, 3.25, 0, turn=12), lumber(m, 2.5, 2.2 + .32, 0, turn=-3, long=1.9), strew(m, ("bucket", 3.35, 3.85, 0), ("jerrycan", 3.5, 1.5, 70), z=0)
    wreckage(m, 2.5, -3.6)
    strew(m, ("generator", x0 - .05 + .9, back - .55, 180), z=0)
    tube(m, "rubber", [(x0 + .9, back - .3, .3), (x0 + 1.9, back - .5, .02), (x0 + 2.8, back - .25, .05), (x0 + 3.1, back - .06, .7), (x0 + 3.1, back - .03, 1.42)], .014, 5, tint="orange")
    stoop(m, x0 + 1.3, back, wide=1.05, deep=.8, rise=.68, side=-1)
    with m.along((x0, back), (x1, back)):
        tap(m, 4.05, hose=None), gas(m, 3.25, .34, tall=False, tint="#b0553f")
    with m.along((x0, FRONT), (x0, back)):
        with m.at(5.7, 0):
            rooftop.ladder(m, h=3., kind="wood", over=.7)
        drain(m, -.3, FRONT - back + .3, 3.14, .2, over=.3)
    with m.along((3.45, -2.8), (3.45, 1.9)):
        drain(m, -.2, 4.9, 2.39, .24, over=.26, butt="tub")
    growing(m, ("fanpalm", 3.5, -3.2, 1., 1.2))

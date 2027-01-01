"""The porch of Our Lady of the Reef: three arches under a band of old red, a small gable over the middle one; and what stands on the forecourt."""
import numpy as np

from parts import fittings, gardens, lamps, plants_more, porch_more, signs, signs_more, street, wear
from parts.doors import Arch, Door
from parts.mouldings import moulding, sunk
from shop.solids import beam, box, floor, lathe, plate

from .lm_churches import arcade

FLOOR, FAR, HALF, HIGH, THICK = .45, 20.1, 3.45, 3.5, .42
RUST, TILE = "#b85a30", "saltillo"


def porch(m, back, wall, trim):
    """back is where the church's front stands."""
    _arches(m, back, wall)
    _inside(m, back, trim)
    _crown(m, back, wall, trim)
    for k in range(3):
        box(m, "concrete", (-HALF - .2 - .02 * k, FAR - .3 - .03 * k, -.6 if k == 2 else .1), (HALF + .2 + .02 * k, FAR + .36 * (k + 1), FLOOR - .15 * k), bevel=.015, hide="b", tint="#b8b09d")
    with m.at(1.25, FAR + .1, 0):
        fittings.pipe_rail(m, [(0, 0, FLOOR), (0, .36, FLOOR), (0, 1.05, .02)], .92, 1, .021, .6, "#3a3b3b")


def _arches(m, back, wall):
    """The outer walls, drawn from both sides, for one walks through them."""
    side = lambda: Arch(1.55, 3.1, 2.5, "stucco", wall, THICK)
    front = [(1.215, side()), (HALF, Arch(2.12, 3.15, 2.45, "stucco", wall, THICK)), (2 * HALF - 1.215, side())]
    depth = FAR - back - .4
    arcade(m, (HALF, FAR), (-HALF, FAR), FLOOR, front, HIGH, wall, thick=THICK)
    arcade(m, (-HALF, FAR), (-HALF, FAR - depth), FLOOR, [(depth / 2 + .2, Arch(1.5, 3.0, 2.45, "stucco", wall, THICK))], HIGH, wall, thick=THICK)
    arcade(m, (HALF, FAR - depth), (HALF, FAR), FLOOR, [(depth / 2 - .2, Arch(1.5, 3.0, 2.45, "stucco", wall, THICK))], HIGH, wall, thick=THICK)
    for s in (-1, 1):          # the side walls end a pace before the church
        x0, x1 = sorted((s * HALF, s * (HALF - THICK)))
        m.quads("stucco", [[(x0, FAR - depth, FLOOR), (x1, FAR - depth, FLOOR), (x1, FAR - depth, FLOOR + HIGH), (x0, FAR - depth, FLOOR + HIGH)]], tint=wall)
    with m.along((HALF, FAR), (-HALF, FAR), FLOOR):
        for x in (0, 1.97, 4.51, 2 * HALF - .42):
            box(m, "stucco", (x - .03, -.05, 0), (x + .45, .1, .34), hide="b", tint="#b9ae8c")
        for x in (.21, 2.19, 4.72, 2 * HALF - .21):
            sunk(m, x - .12, .5, x + .12, 2.35, .04, .015, -.002, "stucco", wall)


def _inside(m, back, trim):
    """Red tiles, a blue ceiling, the big doors, and everything a parish has to tell its people."""
    side = HALF + .004                                            # as far as the outer face of the walls, for one walks out through the arches
    floor(m, TILE, [(-side, back - .05), (side, back - .05), (side, FAR - .02), (-side, FAR - .02)], FLOOR + .004)
    porch_more.ceiling(m, (-HALF + .1, back, HALF - .1, FAR - .1), FLOOR + HIGH - .03, .6)
    with m.along((HALF, back), (-HALF, back), FLOOR):
        with m.at(HALF, 0, 0):
            Door(2., 2.5, "panel", "#5d3423", double=True, transom=.42, knob="pull", trim=trim, step=False, wide=.14).draw(m)
        street.poster_case(m, "poster_regatta", 1.45, -.01, 1.05, .6, .85, roof=False)
        with m.at(1.45, -.03, 2.1):
            signs.lettered(m, [("HOLY MASS", "slab", "navy", 0, .09, .7, .1), ("DAILY 7:30", "slab", "#3b3b3b", 0, -.04, .6, .07), ("SUNDAY 7:30  9  10:30  12 EN ESPAÑOL", "slab", "#3b3b3b", 0, -.14, .84, .05)], .96, .42, tint="#e4dfcc", rim="navy")
        signs_more.posted(m, 5.5, 1.55, 1.0, .9, 3, ("notice", "poster_crab", "lost_parrot"))
        _stoup(m, 4.95), _stoup(m, 2.05)
        for x in (.62, 6.3):
            with m.at(x, -.28):
                gardens.potted(m, "fern", plain=True)
        lamps.coach_lantern(m, 2.05, 0, 2.35, .36), lamps.coach_lantern(m, 4.85, 0, 2.35, .36)
    lamps.spanish_lantern(m, 0, back + 1.6, FLOOR + HIGH - .03, .55, 1.15, plain=True)
    box(m, "canvas", (-.75, back + .25, FLOOR - .01), (.75, back + .95, FLOOR + .024), bevel=0, hide="b", tint="#4a3a30")


def _stoup(m, x):
    """A shell of holy water on a small shelf."""
    with m.at(x, -.02, 1.02):
        box(m, "marble", (-.06, -.1, -.22), (.06, .02, 0), hide="f")
        lathe(m, "marble", [(0, 0), (.06, .01), (.13, .07), (.15, .12), (.12, .11), (0, .05)], y=-.12, seg=12)


def _crown(m, back, wall, trim):
    """The red band, the moulding over it, a gable over the middle and the lead roof behind them."""
    z, far, ring = FLOOR + HIGH, FAR, [(HALF, back + .4), (HALF, FAR), (-HALF, FAR), (-HALF, back + .4)]
    for a, b in zip(ring, ring[1:]):
        beam(m, "gloss", (*a, z + .11), (*b, z + .11), .1, .24, bevel=.004, tint=RUST)
    moulding(m, ring, "cap", z + .2, .2, .24, stuff="gloss", tint=trim, face=.04, joint=0)
    e, top = .262, z + .392
    slope = [(HALF + e, far + e, top), (-HALF - e, far + e, top), (-HALF + .6, back, 4.8), (HALF - .6, back, 4.8)]
    m.quads("seam", [slope], tint="#a7acad")
    for s in (-1, 1):
        q = [(s * (HALF + e), back + .4, top), (s * (HALF + e), far + e, top), (s * (HALF - .6), back, 4.8)]
        m.put("seam", q, [(0, 1, 2) if s > 0 else (0, 2, 1)], tint="#a7acad")
    with m.along((1.75, far + .3), (-1.75, far + .3), top - .03):                      # the small gable
        plate(m, "stucco", [(0, 0), (3.5, 0), (1.75, .88)], .3, tint=wall)
        sunk(m, 1.35, .14, 2.15, .36, .03, -.02, -.002, "stucco", trim)
        for a, b in (((-.16, -.1), (1.75, .9)), ((1.75, .9), (3.66, -.1))):
            beam(m, "gloss", (a[0], .12, a[1] + .05), (b[0], .12, b[1] + .05), .44, .09, up=(0, 0, 1), tint=trim)
        for a, b in (((-.14, 0), (1.75, .97)), ((1.75, .97), (3.64, 0))):
            m.quads("seam", [[(a[0], .1, a[1] + .012), (b[0], .1, b[1] + .012), (b[0], 1.4, b[1] - .03), (a[0], 1.4, a[1] - .03)]], tint="#a7acad")


# the forecourt ----------------------------------------------------------------------------------------------------------

def front_things(m):
    """Two royal palms in their squares, the big sign on the grass, a lamp and a bench for the ones who came early."""
    floor(m, "concrete", [(-7.9, 16.6), (8.05, 16.6), (8.05, 22), (-7.9, 22)], .03, cut=2.2, tint="#bdb5a3")
    for x in (-5.45, 5.45):
        box(m, "concrete", (x - .75, 19.2, -.1), (x + .75, 20.7, .16), bevel=.02, hide="b", tint="#aaa290")
        floor(m, "soil", [(x - .62, 19.33), (x + .62, 19.33), (x + .62, 20.57), (x - .62, 20.57)], .17)
        plants_more.royal(m, 8.4 if x < 0 else 7.7, x=x, y=19.95, z=.1, r=.19)
        with m.at(x, 19.95, .17):
            gardens.tuft(m, "periwinkle", [(dx, dy, 0) for dx in (-.45, 0, .45) for dy in (-.42, .42)], .26)
    lamps.lamp_post(m, 7.6, 21.1, 0, high=3.9)
    _monument(m)
    signs_more.sandwich(m, None, None, x=-3.0, y=21.2, turn=188, lines=[("FISH FRY", "yellow"), ("FRIDAY 5 PM", "chalk"), ("BEHIND THE CHURCH", "chalk"), ("grouper if we caught any", "sky")])


def _monument(m):
    """A small wall with a gable of its own, the church's name and the hours on it."""
    with m.at(-10.2, 19.9, 0, turn=180 - 12):
        for x in (-1.3, 1.3):
            box(m, "stucco", (x - .2, -.22, -.5), (x + .2, .22, 1.42), bevel=.012, hide="b", tint="#dcd0a8")
            box(m, "stucco", (x - .26, -.28, 1.42), (x + .26, .28, 1.52), bevel=.012, tint="#e8e0c4")
        plate(m, "stucco", [(-1.12, -.5), (1.12, -.5), (1.12, 1.44), (0, 2.02), (-1.12, 1.44)], .26, y=-.13, tint="#dcd0a8")
        for a, b in (((-1.24, 1.42), (.03, 2.08)), ((-.03, 2.08), (1.24, 1.42))):
            beam(m, "stucco", (a[0], 0, a[1]), (b[0], 0, b[1]), .4, .1, up=(0, 0, 1), bevel=.01, tint="#e8e0c4")
        shape = [(-.98, .22), (.98, .22), (.98, 1.3), (0, 1.8), (-.98, 1.3)]
        with m.at(0, -.14):
            signs.lettered(m, [("OUR LADY", "slab", "navy", 0, 1.36, 1.1, .17), ("OF THE REEF", "slab", "navy", 0, 1.13, 1.5, .17), ("BUILT 1905 OF THE ISLAND ITSELF", "slab", "navy", 0, .97, 1.6, .07),
                               ("DAILY 7:30", "slab", "#3b3b3b", 0, .8, 1.2, .08), ("SUNDAY 7:30  9  10:30", "slab", "#3b3b3b", 0, .66, 1.5, .08), ("12 EN ESPAÑOL", "slab", "#3b3b3b", 0, .52, 1.2, .08),
                               ("CONFESSION SATURDAY 4, BRING A SANDWICH", "slab", "#3b3b3b", 0, .36, 1.75, .07)],
                           shape=shape, tint="#dfe6e8", rim="navy")
            m.quads("paint", [[(-.95, -.0315, 1.06), (.95, -.0315, 1.06), (.95, -.0315, 1.28), (0, -.0315, 1.76)]], tint="#9cc4d8")
        wear.band(m, "splash", -1.1, 1.1, .02, .5, .5, y=-.135)
        for x in (-.7, .7):
            lamps.path_light(m, x, -.75, 0, .22)
        gardens.tuft(m, "grass", [(x, -.2, 0) for x in np.arange(-1.2, 1.25, .4)], .2)

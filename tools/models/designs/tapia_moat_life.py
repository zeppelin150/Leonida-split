"""What grows along Hacienda Tapia's moat and what has been left beside it."""
import numpy as np

from parts import gardens, household_more, lamps, marine_more, plants, signs, wear
from shop.mesh import Model
from shop.solids import box, lathe, rod

from .hacienda_green import pot
from .hacienda_plan import IRON
from .tapia_moat_wall import TOP

IX, IY, OX, OY = 62., 50., 82., 70.


def things(m):
    green(m)
    pots(m)
    feeding(m)
    landings(m)


def green(m):
    """Bougainvillea that has got over the garden's side of the parapet and hangs down to where the spray stops it."""
    for (x, y), (dx, dy), long, colour in (((-34, -IY + .1), (1, 0), 7., "magenta"), ((20, -IY + .1), (1, 0), 5., "magenta"), ((46, IY - .1), (-1, 0), 6., "magenta"), ((-22, IY - .1), (-1, 0), 7., "orange"),
                                          ((IX - .1, 14), (0, 1), 6., "magenta"), ((-IX + .1, -30), (0, -1), 6., "orange")):
        s = np.linspace(0, long, 7)
        line = [(x + dx * v, y + dy * v, .62 + .16 * np.sin(v * 1.3)) for v in s]
        plants.bougainvillea(m, path=line, colour=colour, thick=.5, hang=1.9, foot=False, plain=True)
    for x, y, z in ((3., IY + .1, -.15), (-50, IY + .1, -.2), (50.6, -IY - .1, -.2), (-10., -IY - .1, -.15), (-IX - .1, 20., -.2), (IX + .1, -21., -.2)):
        with m.at(x, y, z):
            gardens.fern(m, .8, plain=True)


def pots(m):
    """Big clay pots on the garden's side, for whoever walks there to look at."""
    kit = Model("pot", 9)
    pot(kit, 0, 0, 0, .42, .62)
    with kit.at(0, 0, .58):
        gardens.spiky(kit, "agave", 1.25, plain=True)
    at = [(s * x, t * (IY - 1.25), TOP, 40 * k) for k, x in enumerate((6, 28, 50)) for s in (-1, 1) for t in (-1, 1)]
    at += [(s * (IX - 1.25), y, TOP, 30 * k) for k, y in enumerate((-36, -12, 36)) for s in (-1, 1)]
    m.place(kit, at, vary=.08)


def feeding(m):
    """The crane the sharks know by its squeak: a hook, two buckets, and a place on the slabs nobody has got clean."""
    with m.at(-IX + 1.05, -19., TOP):
        marine_more.davit(m, 0, 0, 0, 2.5, 2.3, .06, "white", 180, .7)
        for x, y, tint in ((.1, .7, "#c9cdc8"), (.35, 1.05, "#8b2a22")):
            lathe(m, "steel", [(0, .01), (.12, 0), (.16, .32), (.165, .33), (.15, .32), (.13, .2), (0, .2)], x, y, 0, 10, limit=45, tint=tint)
        for k, (x, y, w, d, red) in enumerate(((-.1, .8, 1.1, .9, "#5a1712"), (-.35, 1.35, .7, .9, "#6d1a14"), (.05, .3, .5, .4, "#4a1410"), (-.1, 2.0, .35, .3, "#5a1712"), (.2, 2.45, .22, .2, "#5a1712"))):
            wear.splat(m, x, y, .004 + .002 * k, w, d, red, .8)
    with m.along((-IX, IY), (-IX, -IY)), m.at(IY + 19.35):
        for x, w, h in ((-.2, .5, 1.9), (.25, .35, 1.3), (.6, .2, .8)):
            wear.runs(m, x, -.1, w, h, -.008, "#64201a")


def landings(m):
    """At the top of each stair a lamp; a pair of sandals at one of them, and at the other the post for a lifebelt. There is no lifebelt."""
    household_more.sandals(m, -IX - .5, 7.55, TOP, 70, "teal")
    lamps.ball(m, -IX + .25, 9.75, .55, .15, tint=IRON), lamps.ball(m, -OX - .25, 44.75, .55, .15, tint=IRON)
    with m.at(-OX - .3, 41.55, TOP, turn=90):
        box(m, "paint", (-.05, -.05, 0), (.05, .05, 1.75), bevel=.008, hide="b", tint="white")
        box(m, "paint", (-.42, -.085, .78), (.42, -.05, 1.62), bevel=.01, tint="red")
        with m.at(0, -.088, 1.45):
            signs.lettered(m, (("SALVAVIDAS", "plain", "red", 0, 0, .6, .13),), .7, .2, tint="white", thick=.01)
        for x, z in ((-.2, 1.2), (.2, 1.2), (0, .92)):
            rod(m, "steel", (x, -.08, z), (x, -.2, z + .03), .012, 5)
    with m.along((-IX, IY), (-IX, -IY)), m.at(39.6, 0, .3):
        signs.lettered(m, (("PROHIBIDO", "stencil", "red", 0, .07, .8, .12), ("BAÑARSE", "stencil", "red", 0, -.08, .7, .12)), .95, .36, tint="cream", rim="red", age=.3)

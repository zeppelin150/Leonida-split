"""The coast guard's operations centre beside the field: a white block that has stood through three hurricanes, a garage with an inflatable on its trailer, and on
the roof a watch room with glass that leans out, a radar under its dome, and a mast.
"""
import numpy as np

from parts import crests, fittings, household, lamps, machines, modern, planting, rooftop, steel, steel_more, street, walls, wear
from parts.marine import lifebuoy
from parts.military_more import flagpole
from parts.yard_more import drum
from shop.solids import beam, box, floor, rod

from .airport_ops_things import garage
from .airport_plan import members, words

LONG, DEEP, TOP = 24., 15., 6.95
WHITE, RED, NAVY, GREY, SILVER = "#ebe7dc", "#c4452f", "#24405f", "#5b6668", "#b4b9b5"
SPOTS = [1.5 + 3 * k for k in range(8)]
W, H, LOWER, UPPER = 1.3, 1.4, 1., 4.


def hole(x, z):
    return x - W / 2, z, x + W / 2, z + H


def block(m):
    """Four walls, each in its own frame with its left end at 0."""
    with m.along((LONG / 2, DEEP / 2), (-LONG / 2, DEEP / 2)):
        front(m)
    with m.along((-LONG / 2, -DEEP / 2), (LONG / 2, -DEEP / 2)):
        rear(m)
    for s in (-1, 1):
        with m.along((s * LONG / 2, -s * DEEP / 2), (s * LONG / 2, s * DEEP / 2)):
            flank(m, s)


def skin(m, long, holes, age):
    m.under = "spall"
    walls.render(m, [(0, 0), (long, 0), (long, TOP), (0, TOP)], holes, tint=WHITE, age=age, cut=1.3)
    stops = [-.03] + sorted(v for h in holes if h[1] < .5 for v in (h[0], h[2])) + [long + .03]
    for a, b in zip(stops[::2], stops[1::2]):
        box(m, "concrete", (a, -.05, -.02), (b, 0, .5), bevel=.01, cut=2, hide="fb", tint="#9aa09c")
    wear.band(m, "streaks", 0, long, TOP, 1.5, .55, holes=holes)
    wear.band(m, "splash", 0, long, .02, .9, .6, y=-.051, holes=holes)


def girdle(m, parts):
    """The red band round the house, with a blue line under it."""
    for a, b in parts:
        box(m, "paint", (a, -.02, 3.12), (b, 0, 3.68), bevel=0, hide="f", cut=2, tint=RED)
        box(m, "paint", (a, -.016, 2.99), (b, 0, 3.09), bevel=0, hide="f", cut=3, tint=NAVY)


def window(m, x, z, room, down, kind="roll"):
    """A window that can be shut against a storm: a curtain of slats in its guides, or a folded sheet hung from the head on two props."""
    at = hole(x, z)
    walls.reveals(m, [at], .16, "stucco", WHITE)
    lights = modern.sash(m, *at, .1, "steel", "#454e4f", 2, .05, .05, (z + .95,))
    modern.look_in(m, lights, at, .13, room, .3)
    box(m, "stone", (x - W / 2 - .12, -.1, z - .1), (x + W / 2 + .12, .0, z), bevel=.012, hide="f", tint="#cfc9bb")
    wear.stain(m, "rustrun", x - W / 2 + m.rnd(0, .3), z - .1, .25, .9, .7, y=-.002)
    if kind == "roll":
        steel_more.roller(m, x, z, W, H, 0, open=1 - down, tint=SILVER, age=.6, plain=True)
    else:
        propped(m, x, z)


def propped(m, x, z):
    """Corrugated aluminium on hinges, held open by two rods, with its number for the man who bolts it down."""
    n, top, out, low = 9, z + H + .1, .82, z + H * .52
    u = np.linspace(x - W / 2 - .1, x + W / 2 + .1, 2 * n + 1)
    fold = np.array([.035 * (k % 2) for k in range(2 * n + 1)])
    net = np.array([[(a, -.05 - f, top + f) for a, f in zip(u, fold)], [(a, -out - f, low + f) for a, f in zip(u, fold)]])
    m.both("seam", net[::-1], thick=.004, tint=SILVER, under="#9ba19d")
    beam(m, "steel", (u[0], -.03, top + .01), (u[-1], -.03, top + .01), .05, .05, bevel=0, tint=GREY)
    for a in (u[0] + .05, u[-1] - .05):
        rod(m, "steel", (a, -.01, z + .05), (a, -out + .04, low + .02), .012, 5, tint=GREY)


def front(m):
    """Towards the road: two doors for the boats' gear, the way in under its roof, three windows, eight more above."""
    doors = [(1.25, .02, 4.75, 2.9), (5.25, .02, 8.75, 2.9)]
    entry = (11.0, .02, 13.0, 2.6)
    low = [16.5, 19.5, 22.4]
    skin(m, LONG, [hole(x, UPPER) for x in SPOTS] + [hole(x, LOWER) for x in low] + doors + [entry], .35)
    girdle(m, [(0, LONG)])
    for k, x in enumerate(SPOTS):
        window(m, x, UPPER, ("work", "office", "desks", "work")[k % 4], (.0, .35, 0, 1., 0, 0, .55, 0)[k])
    for k, x in enumerate(low):
        window(m, x, LOWER, ("counter", "office", "work")[k], 0, "hung")
    words(m, "COAST GUARD · GUARDACOSTAS", "block", (8.6, .36), 18.2, 3.4, "#f4efe2", -.025)
    way_in(m, entry)
    garage(m, doors)
    lifebuoy(m, 9.9, 1.7, 0, plain=True)
    for x, high in ((.3, TOP), (23.75, TOP)):
        fittings.downpipe(m, x, 0, .1, high, .05, .1, WHITE, plain=True)
    street.camera(m, 14.0, 0, 2.75, "box", turn=30)
    for x in (1.0, 5.0, 9.0):
        fittings.bollard(m, x, -.45, 0, "pipe", .95, "yellow")
    forecourt(m)


def forecourt(m):
    """Cement before the doors with the trailer's tracks on it, and a bed of what stands the salt, edged with white stones."""
    for x in np.arange(.6, 9.4, 2.2):
        box(m, "concrete", (x + .01, -3.4, -.05), (min(x + 2.2, 9.4) - .01, 0, .022), bevel=.008, hide="fb", cut=1.7, tint="#bdb7a9")
    for x, w in ((2.3, .28), (3.8, .28), (6.9, .9)):
        wear.stain(m, "oil", x, -1.7, w, 2.8, .5, y=.024, flat=True)
    with m.at(0, 0, .0):
        q = [(14.9, -.95), (20.7, -.95), (20.7, -.06), (14.9, -.06)]
        planting.thicket(m, q, "beach", .7, back=(2,), standing=.3, plain=True)
    for x in np.arange(14.9, 20.8, .36):
        with m.at(x, -1.02 + m.rnd(-.02, .02), .05, turn=m.rnd(0, 90)):
            box(m, "stone", (-.12, -.09, -.08), (.12, .09, .1), bevel=.04, hide="b", tint="#eeeade")


def way_in(m, at):
    """Glass doors in a deep porch, steel plates for a hurricane leaning ready beside them, the crest over the roof."""
    a, b, c, d = at
    walls.reveals(m, [at], .35, "stucco", WHITE)
    members(m, "steel", [(x - .04, b, x + .04, d) for x in (a + .04, (a + c) / 2, c - .04)] + [(a, d - .1, c, d), (a, b, c, b + .2)], .28, .35, "f", tint=NAVY)
    modern.look_in(m, [(a + .08, b + .2, (a + c) / 2 - .04, d - .1), ((a + c) / 2 + .04, b + .2, c - .08, d - .1)], at, .34, "counter", 0)
    members(m, "steel", [((a + c) / 2 - .16, .95, (a + c) / 2 - .12, 1.4), ((a + c) / 2 + .12, .95, (a + c) / 2 + .16, 1.4)], .2, .23, "f", tint="silver")
    box(m, "gloss", (a - .5, -1.5, 2.72), (c + .5, 0, 2.94), bevel=.015, hide="f", cut=1.5, tint=NAVY)
    box(m, "gloss", (a - .45, -1.46, 2.94), (c + .45, -1.4, 3.36), bevel=.008, hide="b", tint=NAVY)
    words(m, "OPERATIONS CENTER", "block", (2.5, .25), (a + c) / 2, 3.15, "#f4efe2", -1.464)
    for x in (a - .35, c + .35):
        rod(m, "gloss", (x, -1.35, 0), (x, -1.35, 2.73), .045, 8, tint=WHITE)
    lamps.downlights(m, [((a + c) / 2, -.75, 2.715)], .1)
    box(m, "concrete", (a - .3, -1.5, -.02), (c + .3, 0, .06), bevel=.02, hide="fb", cut=1.5, tint="#b9b3a5")
    for k in range(5):
        box(m, "seam", (13.35 + k * .03, -.34 + k * .055, .06), (14.2 + k * .03, -.32 + k * .055, 1.9 - k * .1), bevel=0, hide="b", tint=SILVER)


def rear(m):
    """Behind: shut windows, a ladder to the roof, the generator with its drum of oil, coolers, the cable that comes in from the mast."""
    low = [7.5, 10.5, 22.5]
    door = (3.88, .02, 5.02, 2.11)
    skin(m, LONG, [hole(x, UPPER) for x in SPOTS] + [hole(x, LOWER) for x in low] + [door], .6)
    girdle(m, [(0, 1.0), (2.05, LONG)])
    for k, x in enumerate(SPOTS):
        window(m, x, UPPER, ("office", "boxes", "work", "desks")[k % 4], (1, .0, 1, 0, .6, 1, 0, 1)[k])
    for x in low:
        window(m, x, LOWER, "workshop", m.pick((1., .5)))
    steel_more.steel_door(m, 4.45, .02, 1.1, 2.08, tint=NAVY), lamps.bulkhead(m, 4.45, 0, 2.6, age=.5)
    steel.caged(m, TOP + .7, x=1.5, plain=True, tint="yellow")
    for x, z in ((8.95, 4.6), (12.0, 4.75), (17.9, 4.6), (9.1, 1.6)):
        rooftop.split(m, x, z - .4)
    box(m, "concrete", (13.2, -2.3, -.02), (18.2, -.3, .14), bevel=.02, cut=1.5, hide="b", tint="#b5ad9e")
    machines.generator(m, 15.7, -1.25, .14, 180, 3.0, 1.2, 1.6, "#d8d3c6", 3.6, foot="#b5ad9e")
    for k, (x, y) in enumerate(((19.1, -.5), (19.8, -.55), (19.45, -1.1))):
        drum(m, x, y, 0, (NAVY, RED, "#54605f")[k], turn=70 * k)
    household.gas_bottles(m, 12.3, -.4, 0)
    for k in range(3):
        fittings.meter(m, 20.9 + .5 * k, 0, 1.5, 2.8, plain=True)
    street.wheelie_bin(m, 2.9, -.5, 0, 184), street.wheelie_bin(m, 6.0, -.5, 0, 172, "#2f5b94")


def flank(m, s):
    """The short ends carry the stripe of the service, orange and blue on the slant, and its crest; the far one has lost some of both."""
    near, far = dict(at=7.4, u=3.4, age=.4, panes=[(13.4, UPPER)]), dict(at=4.3, u=11.7, age=.7, panes=[(1.3, UPPER), (14.0, UPPER), (1.3, LOWER)])
    end = near if s > 0 else far
    skin(m, DEEP, [hole(x, z) for x, z in end["panes"]], end["age"])
    for x, z in end["panes"]:
        window(m, x, z, "office", m.pick((.3, .6, 1.)))
    girdle(m, [(0, end["at"] - 1.2), (end["at"] + 4.5, DEEP)])
    stripe(m, end["at"])
    u = end["u"]
    badge(m, u, 5.2)
    words(m, "LEONIDA", "block", (3.4, .5), u, 2.45, NAVY, -.006, "paint")
    words(m, "SEARCH AND RESCUE", "block", (3.4, .26), u, 1.95, RED, -.006, "paint")
    machines.louvres(m, u - .6, .75, u + .6, 1.4, -.13, GREY, .14)


def stripe(m, x):
    """Up the whole wall, chipped at its foot and streaked from the roof."""
    for a, wide, tint in ((0, 2.1, RED), (2.45, .62, NAVY)):
        cuts = np.linspace(.5, TOP, 6)
        m.quads("paint", [[(x + a + k * .24, -.007, k), (x + a + wide + k * .24, -.007, k), (x + a + wide + j * .24, -.007, j), (x + a + j * .24, -.007, j)] for k, j in zip(cuts, cuts[1:])], tint=tint)
    wear.patches(m, "chips", x, x + 4.4, .5, TOP, .16, y=-.008, tint=WHITE, low=.3)
    wear.band(m, "streaks", x, x + 4.5, TOP, 2.5, .5, y=-.009)


def badge(m, x, z, r=1.05):
    """A round plate: a ring of blue, a ring of rope, an anchor and a buoy."""
    with m.at(x, 0, z):
        t = np.linspace(0, 2 * np.pi, 33)
        for a, b, y, tint in ((0, r, -.05, NAVY), (0, r * .74, -.058, "#f2ecd9")):
            net = np.array([[(q * np.sin(u), y, q * np.cos(u)) for u in t] for q in (a + .001, b)])
            m.grid("gloss", net, tint=tint)
        m.grid("gloss", np.array([[(r * np.sin(u), y, r * np.cos(u)) for u in t] for y in (-.05, 0)]), tint=NAVY)
        crests.relief(m, "anchor", 0, 0, 1.15, y=-.062, tint=RED, stuff="gloss")
        for k in range(12):
            u = k * np.pi / 6
            rod(m, "gloss", (r * .87 * np.sin(u), -.05, r * .87 * np.cos(u)), (r * .87 * np.sin(u), -.07, r * .87 * np.cos(u)), .045, 6, tint="#dca63a")
    wear.stain(m, "rustrun", x - .6, z - r + .1, .4, 1.4, .6, y=-.003)


def roof(m):
    """Grey skin inside a low wall with a rail of pipe on it."""
    q = [(LONG / 2, -DEEP / 2), (LONG / 2, DEEP / 2), (-LONG / 2, DEEP / 2), (-LONG / 2, -DEEP / 2)]
    floor(m, "membrane", q, TOP + .05, cut=1.9, tint="#c9c6bb", vary=.05)
    modern.parapet(m, q, TOP, .55, .24, WHITE, "chalk", spouts=4.2, age=.6)
    inner = [(x * .982, y * .97, TOP + .55) for x, y in q]
    steel.guard(m, inner + inner[:1], .55, rails=1, gap=2.2, tint=SILVER, toe=0, plain=True)
    flagpole(m, 5.6, size=1.35, x=-7.2, y=6.3, z=TOP + .05, stones=False, plain=True)
    for x, y in ((-3., -5.9), (-1.5, -5.9), (3.4, -5.8)):
        with m.at(x, y, TOP + .05):
            rooftop.condenser(m, .9, .9, .85)
    with m.at(-9.5, 4.6, TOP + .05):
        rooftop.hatch(m, 1., 1.)
    with m.at(-8.6, 1.2, TOP + .05):
        rooftop.solar(m, 2, 2, on="tar")

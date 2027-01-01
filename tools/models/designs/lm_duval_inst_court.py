"""The walled court behind the Instituto: a masonry stair up to a gallery, scenery doors under it, a tree in flower with a seat of tiles round its foot, a fountain
on the wall, costumes on a line, a piano under a sheet that is going to be mended when there is money.

In the frame of the lot, the street at +y; back() and what it calls are drawn in the frame of the long house's back wall, whose left end as one looks at it is 0.
"""
import numpy as np

from parts import cloth, fittings, fountains, gardens, mouldings, plants, plants_more, rooms, roofs, stone
from parts.walls import slab
from parts.wear import band, patches, stain
from shop import letters as writing
from shop.letters import lay, moved
from shop.solids import beam, box, floor, lathe, panel, rod, sweep, tube

from . import lm_duval_inst_play as play
from .lm_duval_bits import follow, sheet, slices
from .lm_duval_inst import BEAD, CHALK, OCHRE, PAVE, RED, face
from .lm_duval_inst_house import DADO, EAVE, END, GREEN, HALL, LOT, OLD, REAR, Tall, eave, tiles
from .lm_duval_iron import INK
from .lm_duval_joe_yard import wheelie
from .lm_duval_strand import Ring

BLUE = "#b4cdc8"                                                     # the wash on the breast wall of the stair
UP, OPEN, DEEP = 4.95, 6.2, 1.5                                     # the gallery's floor, where the stair reaches it, how far both stand out
RISE, GOING, STEPS, REST = (UP - PAVE) / 28, .27, 28, .9            # the stair, with a landing half way
START = OPEN + 27 * GOING + REST                                    # the lowest riser
WALL = LOT - .07, REAR + .07, 2.5                                   # the court's walls: outer faces, and height


def court(m):
    """Everything behind the long house."""
    ground(m)
    with m.along((-HALL, END), (HALL, END)):
        back(m)
        gallery(m)
        stair(m)
        under(m)
    fence(m)
    way_in(m)
    green(m)
    things(m)


def ground(m):
    """Clay tiles, a darker line round them, and what falls from the tree."""
    x, y = WALL[0], WALL[1]
    w, v = LOT - .17, REAR + .17                                    # the tiles end under the walls, whose footing looks out from under them
    floor(m, "saltillo", [(-w, v), (w, v), (w, END + .02), (-w, END + .02)], PAVE, cut=1.1)
    for a, b, c, d in ((-LOT, LOT, REAR, v), (-LOT, -w, v, END + .02), (w, LOT, v, END + .02)):
        floor(m, "concrete", [(a, c), (b, c), (b, d), (a, d)], PAVE, cut=2., tint="#a39d90")
    for a, b, c, d in ((-x, x, END - .4, END - .15), (-x, x, y + .2, y + .5), (-x, .5 - x, y + .5, END - .4), (x - .5, x, y + .5, END - .4)):
        floor(m, "oldbrick", [(a, c), (b, c), (b, d), (a, d)], PAVE + .004, cut=1.4)
    for _ in range(14):
        stain(m, m.pick(("mud", "blot", "blot", "oil")), m.rnd(-8, 8), m.rnd(-15.3, -10), m.rnd(.6, 1.6), m.rnd(.5, 1.3), m.rnd(.3, .7), PAVE + .008, flat=True)
    with m.at(5.5, -12.9, PAVE + .009):
        gardens.litter(m, -2.6, -2.4, 2.6, 2.2, .5, "petals petals fallen oak", plain=True)


# the back of the long house --------------------------------------------------------------------------------------------------

def back(m):
    """The wall behind the stage: an ochre foot, two doors on the gallery, two windows, the great door for the scenery."""
    spots = [(1.5, UP + .03, Tall("shut", 2.15, 1.1, pitch=.115)), (4.5, UP + .03, Tall("half", 2.15, 1.1, room="lamp", pitch=.115)), (9.7, 5.45, Tall("open", 2.05, pitch=.12)), (12.9, 5.45, Tall("shut", 2.05, pitch=.12))]
    holes = [u.hole(x, z) for x, z, u in spots]
    panel(m, "stucco", slab(2 * HALL, EAVE + .1, -.1), holes + [(1.2, 0, 3.5, 3.1)], cut=1.4, tint=OLD)
    for x, z, u in spots:
        with m.at(x, 0, z):
            u.draw(m)
    for a, b in ((0, 1.1), (3.6, 2 * HALL)):
        box(m, "stucco", (a, -.045, -.05), (b, 0, DADO), bevel=.012, cut=1.2, hide="bf", tint=OCHRE)
    for x in (.24, 2 * HALL - .24):
        box(m, "stucco", (x - .22, -.11, DADO), (x + .22, 0, EAVE - .26), bevel=.02, cut=1.3, hide="fbt", tint=OLD)
    band(m, "splash", 0, 2 * HALL, PAVE, .8, .9, y=-.05, holes=[(1.1, 0, 3.6, 3.1)])
    band(m, "streaks", 0, 2 * HALL, EAVE - .26, 1.5, .5, holes=holes), patches(m, "spall", 0, 2 * HALL, PAVE, EAVE - .26, .22, holes=[*holes, (1.1, 0, 3.6, 3.1)], cut=.55, big=1.)
    scenery(m, 2.35)


def scenery(m, x):
    """Two doors of green planks, tall enough for a painted castle, with a wicket in one of them and a word over them for people who are late."""
    for a, b, k in ((x - 1.15, x, 0), (x, x + 1.15, 1)):
        for j in range(6):
            u = a + (b - a) * (j + .5) / 6
            box(m, "paint", (u - .093, .04 + .004 * (j % 2), .02), (u + .093, .09, 3.1), bevel=0, hide="fb", tint=GREEN, vary=.08)
        for z in (.35, 1.6, 2.75):
            box(m, "paint", (a + .05, .005, z - .08), (b - .05, .045, z + .08), bevel=.006, hide="f", tint="#294a3b")
            box(m, "iron", (a + .02 if k == 0 else b - .5, -.006, z - .025), (a + .5 if k == 0 else b - .02, .006, z + .025), bevel=0, hide="f", tint=INK)
    m.quads("stucco", [[(x - 1.15, 0, 0), (x - 1.15, .1, 0), (x - 1.15, .1, 3.1), (x - 1.15, 0, 3.1)], [(x + 1.15, .1, 0), (x + 1.15, 0, 0), (x + 1.15, 0, 3.1), (x + 1.15, .1, 3.1)], [(x - 1.15, 0, 3.1), (x - 1.15, .1, 3.1), (x + 1.15, .1, 3.1), (x + 1.15, 0, 3.1)]], tint=OLD)
    box(m, "iron", (x - .2, -.03, 1.02), (x + .25, .01, 1.08), bevel=.004, tint=INK), box(m, "brass", (x + .04, -.05, .9), (x + .13, -.01, 1.02), bevel=.008, tint="gold")
    writing.flat(m, "gloss", [("#8a3128", moved(lay("ARTISTAS", "block", fit=(1.5, .24), space=.12, fine=.1), x, 3.42)), ("#8a3128", moved(lay("y los que llegan tarde", "script", fit=(1.1, .13), fine=.08), x, 3.2))], -.004)
    fittings.bulkhead(m, x + 1.5, 0, 2.9)
    stain(m, "drip", x - .6, 1., 1.1, 1., .7, .03)


# gallery and stair -------------------------------------------------------------------------------------------------------------

def gallery(m):
    """A walk along the upper doors on a wide arch and a narrow one, under a lean-to of the same clay as the big roof."""
    wide, slim = Ring(1.85, 3.25, -.1, 2.3, 16, .45), Ring(.55, 3.25, -.1, 5.2, 10)
    for y, turn, tint in ((-DEEP, 0, OLD), (-DEEP + .3, 180, "#ecceaa")):
        with m.at(0, y, 0, turn=turn):
            s = 1 if not turn else -1
            rings = [Ring(u.r, u.spring, u.foot, s * u.x, u.steps, u.flat) for u in (wide, slim)][::s]
            ends = sorted((0, s * OPEN))
            face(m, np.concatenate([[(ends[0], -.1)]] + [u.line(0.)[::-1] for u in rings] + [[(ends[1], -.1), (ends[1], UP - .2), (ends[0], UP - .2)]]), tint=tint, cut=1.1)
    with m.at(0, -DEEP, 0):
        for u in (wide, slim):
            follow(m, u.line, "stucco", [(0., .3), (0., 0.)], OLD), follow(m, lambda by, u=u: u.line(by, jambs=False), "smooth", BEAD, CHALK, feet=True)
        for path in ([(0, .3), (0, 0), (.45, 0), (.45, .3)], [(4.15, .3), (4.15, 0), (4.65, 0), (4.65, .3)], [(5.75, .3), (5.75, 0), (OPEN + .02, 0), (OPEN + .02, .1)]):
            mouldings.moulding(m, path, "foot", z=-.05, h=.9, out=.05, stuff="stucco", tint=OCHRE, joint=0, ends=True), mouldings.moulding(m, path, "cap", z=3.06, h=.19, out=.08, stuff="smooth", tint=OCHRE, joint=0, ends=True)
        m.quads("stucco", [[(0, .3, -.1), (0, 0, -.1), (0, 0, UP - .2), (0, .3, UP - .2)]], tint=OLD)
        holes = slices(wide, slim)
        band(m, "streaks", 0, OPEN, UP - .2, .9, .5, holes=holes), band(m, "splash", 0, .45, PAVE, .7, .8, y=-.06), patches(m, "spall", 0, OPEN, .8, UP - .22, .3, holes=holes, cut=.5, big=1.)
    box(m, "smooth", (-.06, -DEEP - .1, UP - .22), (OPEN + .02, 0, UP - .004), bevel=.015, cut=1.3, hide="f", tint=CHALK)
    floor(m, "saltillo", [(-.03, -DEEP - .06), (OPEN + .02, -DEEP - .06), (OPEN + .02, 0), (-.03, 0)], UP, cut=1.3)
    m.quads("saltillo", [[(-.03, -DEEP - .06, UP - .012), (OPEN + .02, -DEEP - .06, UP - .012), (OPEN + .02, -DEEP - .06, UP), (-.03, -DEEP - .06, UP)],
                           [(OPEN + .021, -DEEP - .06, UP - .024), (OPEN + .021, 0, UP - .024), (OPEN + .021, 0, UP), (OPEN + .021, -DEEP - .06, UP)]])
    rail(m, [(.0, -.08), (.0, -DEEP - .03), (OPEN, -DEEP - .03)], UP)
    for x in (.06, 3.0, OPEN - .06):
        box(m, "paint", (x - .06, -DEEP - .02, UP), (x + .06, -DEEP + .1, 7.22), bevel=.012, hide="b", tint=GREEN)
        for s in (-1, 1):
            beam(m, "paint", (x, -DEEP + .04, 6.8), (x + s * .38, -DEEP + .04, 7.2), .05, .06, up=(0, 1, 0), bevel=0, tint=GREEN)
    beam(m, "paint", (-.2, -DEEP + .04, 7.28), (OPEN + .2, -DEEP + .04, 7.28), .12, .14, bevel=.01, cut=2., tint=GREEN)
    lean_to(m)


def lean_to(m):
    """The gallery's roof, a little lower in the middle than it was."""
    a, b, low, high, out = -.35, OPEN + .35, 7.2, 7.95, -DEEP - .42
    p = np.array([(a, out, low), (b, out, low), (b, -.02, high), (a, -.02, high)])
    tiles(m, p)
    with roofs.laid(m, p - (0, 0, .03)) as flat:
        floor(m, "paint", flat, 0, cut=2., flip=True, tint="#cdba9d")
    eave(m, p[0], p[1], (high - low) / -out, .4, gap=.8)
    for x in (a + .02, b - .02):                                       # the ends of the tiles bedded in mortar
        beam(m, "cement", (x, -.02, high + .045), (x, out - .03, low + .035), .07, .19, bevel=.006, tint="#c9ad8c")
    end = [(0, -.02, high - .035), (a, -.02, high - .035), (a, -.02, high + .11), (0, -.02, high + .11)]       # where it runs out past the corner of the house
    m.quads("cement", [end, [(x, y - .004, z) for x, y, z in end[::-1]]], tint="#c9ad8c")


def rail(m, path, z, gap=.135, high=.95):
    """Plain square bars between two flat rails. 9 triangles a bar."""
    for a, b in zip(path, path[1:]):
        a, b = np.array(a, float), np.array(b, float)
        long = float(np.linalg.norm(b - a))
        for v, h in ((.1, .03), (high, .045)):
            beam(m, "iron", (*a, z + v), (*b, z + v), .045, h, bevel=0, tint=INK)
        for k in range(1, int(long / gap) + 1):
            p = a + (b - a) * min(k * gap / long, 1)
            rod(m, "iron", (*p, z + .1), (*p, z + high), .009, 4, end="none", tint=INK)


def treads():
    """The steps from the lowest up: (right edge, left edge, height of the tread)."""
    out = []
    for k in range(STEPS):
        right = START - k * GOING - REST * (k > 13)
        out.append((right, right - GOING - REST * (k == 13), PAVE + (k + 1) * RISE))
    return out


def stair(m):
    """Twenty-eight steps with painted tiles between them, behind a breast wall with a red back."""
    for right, left, z in treads()[:-1]:
        m.quads("azulejoband", [[(right - .02, -DEEP + .14, z - RISE), (right - .02, 0, z - RISE), (right - .02, 0, z - .03), (right - .02, -DEEP + .14, z - .03)]], [[(0, 0), (DEEP, 0), (DEEP, .15), (0, .15)]])
        box(m, "terracotta", (left - .026, -DEEP + .14, z - .035), (right, 0, z), bevel=.006, hide="flkb", tint="#c98a68")          # as far as the next riser, which stands back under its tread
    m.quads("azulejoband", [[(OPEN, -DEEP + .14, UP - RISE), (OPEN, 0, UP - RISE), (OPEN, 0, UP - .004), (OPEN, -DEEP + .14, UP - .004)]], [[(0, 0), (DEEP, 0), (DEEP, .15), (0, .15)]])
    half, low = START - 14 * GOING, PAVE + 14 * RISE
    line = [(START + .1, PAVE + 1.), (half, low + .98), (half - REST, low + .98), (OPEN, UP + .96)]
    big, small = Ring(.72, 1.95, -.1, 7.5, 14), Ring(.5, 1.25, -.1, 9.75, 10)
    with m.at(0, -DEEP, 0):
        face(m, np.concatenate([[(OPEN, -.1)], big.line(0.)[::-1], small.line(0.)[::-1], [(START + .1, -.1)], line]), tint=BLUE, cut=1.)
        for u in (big, small):
            follow(m, u.line, "stucco", [(0., .3), (0., 0.)], BLUE), follow(m, lambda by, u=u: u.line(by, jambs=False), "smooth", BEAD, CHALK, feet=True)
        for a, b in ((OPEN, big.x - big.r), (big.x + big.r, small.x - small.r), (small.x + small.r, START + .1)):
            box(m, "stucco", (a, -.04, -.05), (b, 0, DADO), bevel=.012, cut=1.2, hide="bf", tint=OCHRE)
        holes, back = slices(big, small), np.array(line[::-1]).T
        over = [(x, float(np.interp(x + .7, *back)) - .22, x + .7, 9.) for x in np.arange(OPEN, START, .7)]        # the air above the slope
        band(m, "splash", OPEN, START, PAVE, .7, .9, y=-.045, holes=holes), patches(m, "spall", OPEN, START, DADO, 5.8, .22, holes=holes + over, cut=.5, big=1.)
        for x, wide, long in ((8.05, .2, 1.1), (8.9, .15, .7), (9.7, .24, 1.3), (11.3, .18, .9), (12.1, .14, .6)):      # down from the joints of the red back
            stain(m, "drip", x, float(np.interp(x, *np.array(line[::-1]).T)) - wide * .34, wide, long, .8)
    inner = [(a[0], a[1] - 1.06) for a in line]
    for a, b, c, d in zip(line, line[1:], inner, inner[1:]):
        m.quads("stucco", [[(a[0], -DEEP + .14, a[1]), (c[0], -DEEP + .14, c[1] - .2), (d[0], -DEEP + .14, d[1] - .2), (b[0], -DEEP + .14, b[1])]], tint="#ecceaa")
    m.quads("stucco", [[(OPEN, -DEEP, UP - .1), (OPEN, -DEEP, UP + .97), (OPEN, -DEEP + .14, UP + .97), (OPEN, -DEEP + .14, UP - .1)]], tint="#ecceaa")          # its end at the landing
    sweep(m, "gloss", [(-.16, 0), (.03, 0), (.03, .045), (-.16, .045)], [(x, -DEEP, z) for x, z in line[::-1]], cut=1.5, tint=RED)
    _foot(m)


def _foot(m):
    """The pier the breast wall ends in, and the pot on it that is older than the school."""
    x, y = START + .2, -DEEP + .1
    box(m, "stucco", (x - .19, y - .19, -.05), (x + .19, y + .19, 1.3), bevel=.014, hide="b", tint=BLUE), box(m, "stucco", (x - .22, y - .22, -.05), (x + .22, y + .22, .5), bevel=.014, hide="b", tint=OCHRE)
    sheet(m, "gloss", [(x - .23, y - .23, 1.35), (x + .23, y - .23, 1.35), (x + .23, y + .23, 1.35), (x - .23, y + .23, 1.35)], .055, RED)
    with m.at(x, y, 1.35):
        gardens.potted(m, "geranium", "clay", .3, .26, plain=True)


def under(m):
    """Under the stair: a hole with folded chairs in it, and a green door nobody has the key to."""
    a, b = 6.5, 8.6
    dark = dict(tint="#8f846c")
    with m.at(0, -DEEP + .3, 0):
        m.quads("stucco", [[(a, 1.19, 0), (b, 1.19, 0), (b, 1.19, 3.), (a, 1.19, 3.)], [(a, 0, 0), (a, 1.19, 0), (a, 1.19, 3.), (a, 0, 3.)], [(b, 1.19, 0), (b, 0, 0), (b, 0, 3.), (b, 1.19, 3.)], [(a, 1.19, 2.8), (b, 1.19, 2.8), (b, 0, 2.8), (a, 0, 2.8)]], **dark)
        for k in range(7):
            x = 6.95 + k * .1
            box(m, "varnish", (x, .25, PAVE), (x + .05, .7, PAVE + .92 - .03 * (k % 2)), bevel=.006, hide="b", tint=m.pick(("#8a5a34", "#7a4c2c", "#5b3a24")))
        rod(m, "varnish", (7.95, .2, PAVE), (8.1, .4, 1.6), .014, 5, tint="#c9a673"), box(m, "wicker", (7.85, .12, PAVE), (8.1, .28, PAVE + .3), bevel=.02, tint="#c9a673")
    with m.at(7.5, -DEEP + .3, 0, turn=180):          # the inner side of the front wall, for who steps in
        face(m, np.concatenate([[(7.5 - b, -.1)], Ring(.72, 1.95, -.1, 0, 14).line(0.)[::-1], [(7.5 - a, -.1), (7.5 - a, 2.8), (7.5 - b, 2.8)]]), cut=1.5, **dark)
    with m.at(9.75, -DEEP + .22, 0):
        for k in range(6):
            u = -.5 + (k + .5) / 6
            box(m, "paint", (u - .081, 0, .02), (u + .081, .04, 1.8), bevel=0, hide="fb", tint=GREEN, vary=.1)
        box(m, "iron", (.28, -.02, .95), (.4, 0, 1.08), bevel=.004, hide="f", tint=INK)
    m.quads("stucco", [[(OPEN, -DEEP, -.1), (OPEN, 0, -.1), (OPEN, 0, UP - .2), (OPEN, -DEEP, UP - .2)][::-1]], tint="#ecceaa")


# walls round the court ------------------------------------------------------------------------------------------------------------

def fence(m):
    """Three rendered walls with a red back, a pair of plank gates in the last one, balls on the corners, and round the outside a tune."""
    x, y, high = WALL
    gate = 2.35, 4.55                                               # from the left end of the back wall, as one stands behind it
    for a, b, hole, song in (((-x, END), (-x, y), None, None), ((-x, y), (x, y), gate, (gate[1] + .5, .35, True)), ((x, y), (x, END), None, (.3, .3))):
        with m.along(a, b):
            long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            bare(m, long, high, hole)
            if hole:
                planks(m, *hole, high - .25)
            if song:
                play.tune(m, song[0], long - song[1], *song[2:])
    for s in (1, -1):
        (left, right), ball = sorted((s * (x - .22), s * (x + .02))), (s * (x - .1), y + .1, high + .3)
        box(m, "stucco", (left, y - .02, -.05), (right, y + .22, high + .3), bevel=.014, hide="b", tint=OLD)
        with m.at(*ball):
            lathe(m, "terracotta", [(0, -.004), (.16, -.004), (.16, .04), (.08, .07), (.13, .15), (.15, .22), (.1, .31), (0, .35)], seg=10, tint="#b5694c")


def bare(m, long, high, hole):
    """One wall so long, rendered on both sides, with its dirt and its back of red tiles. hole: where its gates are, from and to."""
    holes, z = [(hole[0], -.1, hole[1], high - .25)] if hole else [], high + (.004 if hole else 0)
    for y, tint in ((0., OLD), (.2, "#f0d1ac")):
        panel(m, "stucco", slab(long, high + .1, -.1), holes, y=y, flip=y > 0, cut=1.2, tint=tint)
    band(m, "splash", 0, long, PAVE, .7, .9, holes=holes), band(m, "streaks", 0, long, high, .8, .5, holes=holes)
    patches(m, "spall", 0, long, -.04, 1., .36, holes=holes, cut=.62, low=.9, big=.55)
    sweep(m, "terracotta", [(-.26, -.01), (.06, -.01), (.06, .03), (-.1, .12), (-.26, .03)], [(.004, 0, z), (long - .004, 0, z)], cut=1.3, tint="#b5694c")


def planks(m, a, b, high):
    """Two gates of old planks on strap hinges, and a board that has been asking the same thing for years."""
    w = (b - a) / 10
    for k in range(10):
        box(m, "paint", (a + k * w + .003, .06 + .005 * (k % 2), .04 + .01 * (k % 3)), (a + (k + 1) * w - .003, .1, high - .02), bevel=0, hide="t", tint=GREEN, vary=.12)
    for s in (a, (a + b) / 2):
        for z in (.4, high - .4):
            box(m, "paint", (s + .04, .03, z - .07), (s + (b - a) / 2 - .04, .062, z + .07), bevel=0, hide="f", tint="#294a3b")
    m.quads("stucco", [[(a, 0, 0), (a, .2, 0), (a, .2, high), (a, 0, high)], [(b, .2, 0), (b, 0, 0), (b, 0, high), (b, .2, high)], [(a, 0, high), (a, .2, high), (b, .2, high), (b, 0, high)]], tint=OLD)
    writing.flat(m, "wallpaint", [("#e9dfc2", moved(lay("SILENCIO", "stencil", fit=(.85, .2), fine=.05), a + .58, 1.25)), ("#e9dfc2", moved(lay("SE ENSAYA", "stencil", fit=(.85, .16), fine=.05), a + .58, 1.02))], .05)


def way_in(m):
    """The ends of the two passages: an arch with an iron gate left open on the sunny side, a plank door on the other."""
    x, high = WALL[0], 2.95
    wide = x - HALL
    arch = Ring(.47, 1.95, -.1, wide / 2, 12)
    for (a, b), yard in ((((x, END), (HALL, END)), False), (((HALL, END - .22), (x, END - .22)), True)):
        with m.along(a, b):
            left, right = -.002 * (not yard), wide + .002 * yard          # as far as the end of the wall, below
            face(m, np.concatenate([[(left, -.1)], arch.line(0.)[::-1], [(right, -.1), (right, high), (left, high)]]), tint="#f0d1ac" if yard else OLD, cut=1.)
            follow(m, lambda by: arch.line(by, jambs=False), "smooth", BEAD, CHALK, feet=True)
            if not yard:
                follow(m, arch.line, "stucco", [(0., .22), (0., 0.)], OLD)
                sweep(m, "gloss", [(-.25, 0), (.04, 0), (.04, .05), (-.25, .05)], [(0, 0, high), (wide, 0, high)], tint=RED)
                writing.flat(m, "gloss", [("#1f3f6e", moved(lay("PATIO", "roman", fit=(.62, .17), space=.12, fine=.1), wide / 2, 2.72))], -.004)
                with m.at(arch.x - arch.r + .01, .18, 0, turn=78):
                    iron_leaf(m, 2 * arch.r - .02, 1.95)
    for s, h in ((1, high), (-1, 2.5)):
        a, b = sorted((s * (x - .2), s * (x + .002)))
        box(m, "stucco", (a, END - (.22 if s > 0 else .218), WALL[2] - .1), (b, END, h), bevel=0, hide="btfk" if s > 0 else "bf", tint=OLD)
        deep = END - (.22 if s > 0 else .198)
        q = [(s * HALL, END, -.1), (s * HALL, deep, -.1), (s * HALL, deep, h), (s * HALL, END, h)]
        m.quads("stucco", [q if s > 0 else q[::-1]], tint="#f0d1ac")
    with m.along((-HALL, END), (-x, END)):
        panel(m, "stucco", slab(wide + .002, 2.6, -.1), [(.2, -.1, 1.2, 2.15)], cut=1., tint=OLD)
        side_way(m, .2, 1.2, 2.15)
        sweep(m, "gloss", [(-.25, 0), (.04, 0), (.04, .05), (-.25, .05)], [(0, 0, 2.5), (wide, 0, 2.5)], tint=RED)
    with m.along((-x, END - .2), (-HALL, END - .2)):
        panel(m, "stucco", slab(wide, 2.6, -.1), [(wide - 1.2, -.1, wide - .2, 2.15)], cut=1., tint="#f0d1ac")
        m.quads("paint", [[(wide - 1.2, .09, 0), (wide - .2, .09, 0), (wide - .2, .09, 2.15), (wide - 1.2, .09, 2.15)]], tint="#59635a")


def side_way(m, a, b, high):
    """Six boards on two ledges in a frame, a ring to pull, and over it the word that has sent every mover round to the other side: no piano goes through a metre."""
    wide = (b - a - .1) / 6
    for k in range(6):
        box(m, "paint", (a + .05 + k * wide + .002, .075 + .004 * (k % 2), .03), (a + .05 + (k + 1) * wide - .002, .1, high - .05), bevel=0, hide="bt", tint=GREEN, vary=.14)
    m.quads("paint", [[(a + .04, .1015, 0), (b - .04, .1015, 0), (b - .04, .1015, high - .04), (a + .04, .1015, high - .04)]], tint="#22392f")          # the dark between them
    for z in (.42, 1.62):
        box(m, "paint", (a + .07, .045, z), (b - .07, .08, z + .15), bevel=.006, hide="f", tint="#37705a"), box(m, "iron", (a + .05, .036, z + .05), (a + .62, .046, z + .1), bevel=0, hide="f", tint="black")
    for p, q, hide in (((a, .02, 0), (a + .05, .1, high), "bf"), ((b - .05, .02, 0), (b, .1, high), "bf"), ((a + .05, .02, high - .05), (b - .05, .1, high), "f")):
        box(m, "paint", p, q, bevel=.005, hide=hide, tint="#37705a")
    fittings.hoop(m, (b - .17, .05, 1.06), (0, 1, 0), .05, .007, "iron", 9, tint="black"), box(m, "iron", (b - .2, .062, 1.07), (b - .14, .08, 1.2), bevel=.004, hide="f", tint="black")
    m.quads("stucco", [[(a, 0, 0), (a, .2, 0), (a, .2, high), (a, 0, high)], [(b, .2, 0), (b, 0, 0), (b, 0, high), (b, .2, high)], [(a, 0, high), (a, .2, high), (b, .2, high), (b, 0, high)]], tint=OLD)
    box(m, "stone", (a - .06, -.3, 0), (b + .06, .06, .2), bevel=.02, hide="bf", tint="#b9b2a2")
    writing.flat(m, "wallpaint", [("#1f3f6e", moved(lay("PIANOS", "roman", fit=(.84, .15), space=.12, fine=.08), (a + b) / 2, high + .12))], -.0046, fade=.95)


def iron_leaf(m, w, h):
    """A narrow iron gate, its left edge at 0, with a hoop of bars rising over its head."""
    for x in np.linspace(.015, w - .015, 8):
        rod(m, "iron", (x, 0, .08), (x, 0, h + .38 * np.sqrt(max(1 - (2 * x / w - 1) ** 2, 0))), .009, 4, tint=INK)
    for z in (.1, 1., h):
        beam(m, "iron", (0, 0, z), (w, 0, z), .012, .035, up=(0, 0, 1), bevel=0, tint=INK)


# what grows, and what has been put down -------------------------------------------------------------------------------------------

def green(m):
    """A flame tree in a ring of tiles, bananas in the corner, bougainvillea that has come over from next door."""
    x, y = 5.6, -12.9
    t = np.linspace(0, 2 * np.pi, 15)[:-1]
    rim = np.stack([x + 1.05 * np.cos(t), y + 1.05 * np.sin(t)], -1)
    lathe(m, "azulejo", [(1., PAVE), (1., PAVE + .42)], x, y, 0, 14, limit=20), lathe(m, "marble", [(1.05, .42 + PAVE), (1.06, .48 + PAVE), (.72, .48 + PAVE), (.72, .36)], x, y, 0, 14, limit=40, tint="#d8cdb4")
    floor(m, "soil", (rim - (x, y)) * .71 + (x, y), PAVE + .36, cut=9.)
    plants_more.tree(m, "poinciana", 5.1, 6.2, 5.6, clear=2.75, r=.15, x=x, y=y, z=PAVE + .3)
    with m.at(-6.85, -14.05, PAVE):
        plants.banana(m, 2.3, 3, plain=True)
    with m.along((WALL[0] - .34, END - 1.), (WALL[0] - .34, WALL[1] + .2)):
        plants.bougainvillea(m, wall=(6.1, 0, 2.3, 2.75), colour="magenta", plain=True)
    for px, py, kind in ((-7.1, -10.9, "monstera"), (1.9, -15.2, "elephant"), (8.2, -9.1, "croton")):
        with m.at(px, py, PAVE):
            gardens.potted(m, kind, plain=True)


def things(m):
    """Fountain, bench, chairs set out for a rehearsal, costumes on a line, lamps on a wire, the piano, the bins."""
    x, y, _ = WALL
    with m.along((-x + .2, y + .2), (-x + .2, END)):
        fountains.wallfountain(m, 4.2, PAVE, 1.25, 2.05)
    stone.bench(m, -3.25, y + .55, PAVE, 1.5, tint="#cfc8b6")
    with m.at(-.2, y + .2, PAVE, turn=180):
        play.scenery(m, 0)
    for u, v, turn in ((-1.9, -13.4, 200), (-1.2, -14.2, 160), (-2.3, -12.4, 240)):
        with m.at(u, v, PAVE, turn=turn):
            rooms.chair(m, tint=m.pick(("#8a5a34", "#3f6b5a", "#b98a4a")))
    cloth.washing(m, (-3.1, END - DEEP - .1, 2.75), (-6.9, -14.9, 2.45), .2, ("dress", "shirt", "dress"), .72, order=True)
    fittings.string_lights(m, ((-1.4, END - DEEP - .05, 4.3), (5.3, -12.7, 3.3), (8.6, -15.5, 2.9)), .35, .62, plain=True)
    piano_under_sheet(m, 3.3, -10.35)
    for u, tint in ((7.1, "#3f6b4a"), (7.9, "#39536b")):
        with m.at(u, y + .68, PAVE, turn=180 + m.rnd(-9, 9)):
            wheelie(m, tint)


def piano_under_sheet(m, x, y):
    """The old piano: a blue sheet, a rope round it, and a note."""
    with m.at(x, y, PAVE, turn=184):
        cloth.laid(m, 2.1, 1.3, lambda a, b: np.where((np.abs(a) < .76) & (np.abs(b - .1) < .2), 1.22, np.where((np.abs(a) < .76) & (np.abs(b) < .36), .74, .12)), tint="#3f78a8", n=10)
        tube(m, "rope", [(-.9, -.44, .55), (-.3, -.5, .5), (.4, -.49, .56), (.9, -.42, .5)], .012, 4, end="flat")
        box(m, "smooth", (-.25, -.53, .3), (.2, -.515, .6), bevel=0, tint="#efe8d4")
        writing.flat(m, "gloss", [("#8a3128", moved(lay("NO TIRAR", "marker", fit=(.38, .1), fine=.06), -.025, .5)), ("#2b3f4a", moved(lay("todavía suena", "hand", fit=(.36, .08), fine=.08), -.025, .38))], -.533)

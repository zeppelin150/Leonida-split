"""Instituto San Marcos from the street, up to its balcony: three round arches on piers, a big round column either side of the middle one, a long balcony on
brackets. Cigar makers paid for it in 1924, a coin a week each, and it has been painted every time somebody left it money.

The upper floor is in lm_duval_inst_upper.py, the cornice and what stands on it in lm_duval_inst_crown.py, the loggia in lm_duval_inst_loggia.py, the stair hall in
lm_duval_inst_stair.py, the long house in lm_duval_inst_house.py, the court behind it in lm_duval_inst_court.py, the tune on its walls and the scenery of the
school play in lm_duval_inst_play.py.

Everything here is drawn in the frame of the front: u from the middle to the right as you look at it, outside is -y, the street lies at -y.
"""
import numpy as np

from parts import mouldings
from parts.wear import band, stain
from shop import letters as writing
from shop.solids import box, floor, lathe, plate, sweep

from .lm_duval_bits import follow, slices
from .lm_duval_iron import INK, post, railing
from .lm_duval_strand import Ring

FACE, HALF, THICK, DEEP, SIDE = 14.7, 7.9, .5, 3.6, 5.5             # the plane of the front, half of it, its wall, the back wall of the loggia, how deep the front block is
PAVE, FLOOR, KERB = .1, .16, -1.3                                   # pavement, loggia floor, where the lot ends
SPRING, LEDGE, SLAB, DECK = 2.95, 5.02, 5.5, 5.76                   # where the arches start, the line under the brackets, the balcony's underside and floor
BAY, MIDR, SIDER, COLUMN = 4.95, 1.62, 1.42, 2.56                   # middle of a side arch, the two radii, middle of a big column
CREAM, CHALK, OCHRE, RED, GILT = "#ffe0b8", "#fdf8ec", "#cf9c57", "#8f3128", "#c98f38"
ARCHES = tuple(Ring(r, SPRING, PAVE - .05, x, n) for r, x, n in ((SIDER, -BAY, 18), (MIDR, 0., 20), (SIDER, BAY, 18)))
BEAD = [(0., 0.), (0., -.04), (.02, -.06), (.05, -.045), (.13, -.045), (.15, -.07), (.19, -.06), (.2, 0.)]   # the moulding round an arch
EDGE = [(-8.2, .5), (-8.2, -1.1), (-2.95, -1.1), (-2.95, -1.27), (2.95, -1.27), (2.95, -1.1), (8.2, -1.1), (8.2, .5)]


def front(m):
    """The ground floor of the front and the balcony over it."""
    arcade(m)
    for s in (1, -1):
        with m.at(mirror=s < 0):
            cluster(m, COLUMN)
            corner(m)
            clover(m, 1.3, 4.62)
    shield(m)
    balcony(m)


# the wall on its arches ------------------------------------------------------------------------------------------------------

def face(m, shape, y=0., holes=(), tint=CREAM, cut=.85, stuff="stucco"):
    """A rendered wall of any outline, cut small enough for dirt to settle in its corners. holes: closed flat lines."""
    (x0, z0), (x1, z1) = np.min(shape, 0), np.max(shape, 0)
    nets = [[(x, z0 - 1), (x, z1 + 1)] for x in np.arange(x0 + cut, x1, cut)] + [[(x0 - 1, z), (x1 + 1, z)] for z in np.arange(z0 + cut * .8, z1, cut)]
    writing.flat(m, stuff, [(tint, [[np.asarray(shape, float)]])] + ([("-", [[np.asarray(h, float)] for h in holes])] if holes else []), y, nets)


def arcade(m):
    """Both faces of the wall, the arches through it, the mouldings round them and the yellow ones the curves start from."""
    foot = PAVE - .05
    shape = np.concatenate([[(-HALF, foot)]] + [u.line(0.)[::-1] for u in ARCHES] + [[(HALF, foot), (HALF, SLAB), (-HALF, SLAB)]])
    face(m, shape)
    with m.at(0, THICK, 0, turn=180):
        face(m, shape, tint="#f6d7ae", cut=1.3)
    for u in ARCHES:
        follow(m, u.line, "stucco", [(0., THICK), (0., 0.)], CREAM)
        follow(m, lambda by, u=u: u.line(by, jambs=False), "smooth", BEAD, CHALK, feet=True)
    for a, b in ((-BAY + SIDER, -MIDR), (MIDR, BAY - SIDER)):
        round_pier(m, [(a, 0), (b, 0), (b, THICK), (a, THICK)], True)
    for x, s in ((-HALF, -1), (HALF, 1)):
        a = s * (BAY + SIDER)
        path = [(a, THICK), (a, 0), (x, 0), (x, 1.05), (x - s * THICK, 1.05), (x - s * THICK, THICK)]
        round_pier(m, path if s > 0 else path[::-1], True)
    band(m, "streaks", -HALF, HALF, SLAB - .05, .9, .3, holes=slices(*ARCHES))


def round_pier(m, path, closed):
    """The ochre foot of a pier and the ochre mouldings where its arches start, all the way round it."""
    mouldings.moulding(m, path, "foot", z=PAVE - .05, h=.74, out=.06, stuff="stucco", tint=OCHRE, joint=0, closed=closed, ends=True)
    mouldings.moulding(m, path, "cap", z=SPRING - .19, h=.19, out=.1, stuff="smooth", tint=OCHRE, joint=0, closed=closed, ends=True)
    mouldings.moulding(m, path, "string", z=SPRING - .29, h=.05, out=.035, stuff="smooth", tint=OCHRE, joint=0, closed=closed, ends=True)


# the big columns ---------------------------------------------------------------------------------------------------------------

def shaft(m, x, y, z0, z1, r, first=168., turn=204., tint=CHALK):
    """Most of a round column with a moulded foot, a little fatter a third of the way up. 260 triangles."""
    h = z1 - z0
    line = [(r * 1.34, 0), (r * 1.34, r * .18), (r * 1.42, r * .32), (r * 1.3, r * .5), (r * 1.14, r * .56), (r * 1.1, r * .72), (r * 1.18, r * .84), (r * 1.02, r), (r, r * 1.2), (r * 1.01, h * .34), (r * .95, h * .7), (r * .87, h - .002), (r * 1.08, h - .002)]
    lathe(m, "smooth", line, x, y, z0, 12, limit=38, first=first, sweep=turn, tint=tint)


def cluster(m, c):
    """One of the two great piers beside the middle arch: an ochre pedestal in steps, a white column before flat ones in cream, two sets of ochre rings, a white
    block and a spreading head under the brackets. 1,500 triangles."""
    y, r, top = -.3, .29, 4.14
    for half, out in ((.74, .14), (.48, .64)):
        box(m, "stucco", (c - half, -out, PAVE - .1), (c + half, 0, .88 if half < .5 else .875), bevel=.014, hide="bf", tint=OCHRE, cut=.7)
        box(m, "stucco", (c - half - .035, -out - .035, PAVE - .1), (c + half + .035, 0, .34 if half < .5 else .335), bevel=.012, hide="bf", tint=OCHRE, cut=.7)
        mouldings.moulding(m, [(c - half, 0), (c - half, -out), (c + half, -out), (c + half, 0)], "string", z=.76, h=.1, out=.045, stuff="stucco", tint=OCHRE, joint=0)
    for half, out in ((.62, .118), (.44, .2)):
        box(m, "stucco", (c - half, -out, .84), (c + half, 0, LEDGE), bevel=.035, hide="tbf", tint=CREAM, cut=.9)
    shaft(m, c, y, .84, top, r, 158, 224)
    a = np.radians(np.linspace(186, 354, 10))
    bow = [(c + (r + .005) * np.cos(t), y + (r + .005) * np.sin(t)) for t in a]
    ways = [(c - .62, 0), (c - .62, -.118), (c - .44, -.118), (c - .44, -.2), *bow, (c + .44, -.2), (c + .44, -.118), (c + .62, -.118), (c + .62, 0)]
    for z, h, out in ((top, .06, .03), (top + .1, .13, .1), (top + .37, .05, .03), (top + .44, .11, .08)):
        sweep(m, "smooth", mouldings.trace("string", out, h), [(u, v, z) for u, v in ways], ring_closed=False, tint=OCHRE)
    lathe(m, "smooth", [(r * 1.01, top), (r * 1.01, top + .46)], c, y, 0, 12, first=158, sweep=224, tint=CHALK)
    box(m, "smooth", (c - .33, -.62, top + .54), (c + .33, 0, LEDGE - .04), bevel=.012, hide="tf", tint=CHALK)
    mouldings.moulding(m, [(c - .33, 0), (c - .33, -.62), (c + .33, -.62), (c + .33, 0)], [(0, 0), (.1, 0), (.1, .1), (1, .78, "hollow"), (1, 1), (0, 1)], z=LEDGE - .22, h=.5, out=.26, stuff="smooth", tint=CREAM, joint=0)
    band(m, "splash", c - .48, c + .48, PAVE, .5, .8, y=-.68), band(m, "streaks", c - .33, c + .33, LEDGE - .1, .4, .5, y=-.625)


def corner(m):
    """The pier at the corner: a slimmer column that only reaches the line of the arches, and on it a white block rolled at the top."""
    c, r, top = 7.34, .2, SPRING - .29
    box(m, "stucco", (c - .34, -.42, PAVE - .1), (c + .34, 0, .88), bevel=.014, hide="bf", tint=OCHRE, cut=.7)
    mouldings.moulding(m, [(c - .34, 0), (c - .34, -.42), (c + .34, -.42), (c + .34, 0)], "string", z=.76, h=.1, out=.045, stuff="stucco", tint=OCHRE, joint=0)
    box(m, "stucco", (c - .3, -.1, .84), (c + .3, 0, top + .3), bevel=.03, hide="tbf", tint=CREAM, cut=.9)
    shaft(m, c, -.2, .84, top, r, 148, 244)
    a = np.radians(np.linspace(190, 350, 9))
    ways = [(c - .3, 0), (c - .3, -.1), *[(c + (r + .005) * np.cos(t), -.2 + (r + .005) * np.sin(t)) for t in a], (c + .3, -.1), (c + .3, 0)]
    for z, h, out, kind in ((top, .05, .035, "string"), (top + .1, .19, .1, "cap")):
        sweep(m, "smooth", mouldings.trace(kind, out, h), [(u, v, z) for u, v in ways], ring_closed=False, tint=OCHRE)
    lathe(m, "smooth", [(r * 1.01, top), (r * 1.01, top + .12)], c, -.2, 0, 12, first=148, sweep=244, tint=CHALK)
    for z, down in ((top + .001, True), (top + .049, False), (top + .101, True), (SPRING - .001, False)):
        floor(m, "smooth", ways, z, cut=9., flip=down, tint=OCHRE)
        nooks(m, ways, z, down)
    roll = [(-.25, 0), (.25, 0), (.25, .1), (.2, .13), (.2, .2), (.25, .25), (.25, .34), (.19, .42), (.1, .4), (-.1, .4), (-.19, .42), (-.25, .34), (-.25, .25), (-.2, .2), (-.2, .13), (-.25, .1)]
    plate(m, "smooth", np.array(roll) + (c, SPRING), .3, y=-.34, back=False, tint=CHALK)
    for x in (MIDR + .01, BAY - SIDER - .01, BAY + SIDER + .01):
        drop(m, x, .2 if x > 3 and x < 4 else -.2)
    stain(m, "drip", c, SPRING - .3, .5, .9, .6)


def nooks(m, ways, z, down):
    """The two corners beside the bow, which a floor leaves out, for it takes only what has no nooks."""
    for (a, b, bow), flip in ((ways[:3], not down), (ways[:-4:-1], down)):
        nook = np.array([(*a, z), (*b, z), (*bow, z)])
        m.put("smooth", nook if flip else nook[::-1], [(0, 1, 2)], tint=OCHRE)


def drop(m, x, side):
    """What hangs under the spring of an arch: a fluted cup with a button on its tip, whole, for one sees it from behind through the arch. 110 triangles."""
    with m.at(x + side * .15, 0, SPRING - .29):
        lathe(m, "smooth", [(0, -.3), (.02, -.28), (.03, -.24), (.06, -.2), (.07, -.1), (.1, -.03), (.1, 0), (0, -.004)], seg=8, first=180, limit=40, tint=OCHRE)


def clover(m, x, z, r=.13):
    """A gilt four-leaved ring on the wall. 300 triangles."""
    a = np.radians(np.linspace(-52, 232, 7))
    lobe = np.stack([np.cos(a) * r * .8, np.sin(a) * r * .8 + r], -1)
    turns = [np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]]) for t in np.radians([0, 90, 180, 270])]
    loop = np.concatenate([lobe @ t for t in turns])
    sweep(m, "gloss", [(.03, 0), (.03, .03), (.0, .045), (-.03, .03), (-.03, 0)], [(x + u, 0, z + v) for u, v in loop], up=(0., -1., 0.), closed=True, ring_closed=False, tint=GILT)
    writing.flat(m, "smooth", [("#e6d8ae", [[loop + (x, z)]])], -.004)


def shield(m, x=0., z=4.72):
    """The arms over the middle arch: a blue field with gold bars in a rolled gold frame."""
    half = np.array([(0, -.33), (.14, -.24), (.24, -.1), (.25, .1), (.21, .16), (.25, .24), (.12, .27), (0, .33)])
    loop = np.concatenate([half, (half * (-1, 1))[::-1][1:-1]]) + (x, z)
    plate(m, "gloss", loop, .1, y=-.1, tint=GILT)
    small = (loop - (x, z)) * (.72, .74) + (x, z)
    writing.flat(m, "gloss", [("#2d6fa3", [[small]]), ("#e7c66a", [[np.array([(x - .04, z - .2), (x + .04, z - .2), (x + .04, z + .17), (x - .04, z + .17)])]])], -.104)
    for s in (-1, 1):
        mouldings.carved(m, "volute", x + s * .27, z + .1, .2, .2, -.05, .03, flip=s < 0, tint=GILT), mouldings.carved(m, "husk", x + s * .27, z - .12, .14, .24, -.04, .03, flip=s < 0, tint=GILT)


# the balcony --------------------------------------------------------------------------------------------------------------------

def balcony(m):
    """A slab from corner to corner on thirty brackets, red along its edge, and its black railing between square posts."""
    sweep(m, "smooth", [(-.35, 0), (0, 0), (0, .07), (.03, .085), (.03, .13), (.07, .18), (.07, .225), (.0, .225)], [(x, y, SLAB) for x, y in EDGE], caps="all", cut=1., tint=CHALK)
    sweep(m, "gloss", [(-.1, .22), (.095, .22), (.095, .262), (-.1, .262)], [(x, y, SLAB) for x, y in EDGE], caps="all", cut=1.2, tint=RED)
    for x0, x1, y in ((-8.2, -2.95, -1.1), (-2.95, 2.95, -1.27), (2.95, 8.2, -1.1)):
        floor(m, "saltillo", [(x0, y), (x1, y), (x1, .3), (x0, .3)], DECK, cut=1.), floor(m, "smooth", [(x0, y + .3), (x1, y + .3), (x1, .1), (x0, .1)], SLAB + .005, cut=1.2, flip=True, tint="#f6dab9")
    for s in (-1, 1):
        a, b = sorted((s * HALF, s * 8.2))
        floor(m, "saltillo", [(a, .3), (b, .3), (b, .5), (a, .5)], DECK), floor(m, "smooth", [(a, .1), (b, .1), (b, .5), (a, .5)], SLAB + .005, flip=True, tint="#f6dab9")
        box(m, "smooth", (a, .48, SLAB), (b, .52, DECK), bevel=0, hide="k", tint=CHALK)
    spots = [(-HALF, 0), (HALF, 0)]
    mouldings.consoles(m, spots, z=SLAB + .01, gap=.53, w=.17, h=.36, out=.92, stuff="smooth", tint=CHALK)
    mouldings.moulding(m, [(-HALF, SIDE), (-HALF, 0), (HALF, 0), (HALF, SIDE)], "string", z=LEDGE, h=.11, out=.05, stuff="smooth", tint=CHALK, joint=0, ends=True)
    way = [(-HALF + .02, .46), (-8.06, .46), (-8.06, -.97), (-2.84, -.97), (-2.84, -1.14), (2.84, -1.14), (2.84, -.97), (8.06, -.97), (8.06, .46), (HALF - .02, .46)]
    railing(m, way, DECK)
    for x, y in ((-8.06, -.97), (-2.84, -1.06), (2.84, -1.06), (8.06, -.97)):
        post(m, x, y, DECK)
    for x in (-8.06, 8.06):                                            # a square bar where the railing turns back into the wall
        box(m, "iron", (x - .031, .429, DECK), (x + .031, .491, DECK + 1.03), bevel=0, hide="b", tint=INK)
    band(m, "streaks", -8.2, -2.95, SLAB + .2, .2, .7, y=-1.132), band(m, "streaks", 2.95, 8.2, SLAB + .2, .2, .7, y=-1.132), band(m, "streaks", -2.95, 2.95, SLAB + .2, .2, .7, y=-1.302)
    for x in np.arange(-7.4, 7.6, 1.5):
        stain(m, "rustrun", x + m.rnd(-.3, .3), SLAB + .22, .12, .24, m.rnd(.4, .9), -1.305 if abs(x) < 2.9 else -1.135)

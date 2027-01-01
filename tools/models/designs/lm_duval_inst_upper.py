"""The upper floor of the Instituto: three tall windows onto the balcony, each under a plaster scroll of its own, two white columns with the years on their
blocks, and the name in an arc of red letters that have bled a little into the wall.

In the frame of the front: u to the right, the street at -y.
"""
import numpy as np

from parts import lamps, mouldings, orders, rooms
from parts.wear import band, stain
from shop import letters as writing
from shop.letters import lay, moved
from shop.solids import beam, box, lathe, plate, rod, sweep

from .lm_duval_bits import OUT, follow, louvred, slices
from .lm_duval_inst import BAY, CHALK, CREAM, DECK, HALF, RED, SLAB, face
from .lm_duval_strand import Ring

FOOT, CROWN = 10.35, 10.9                                           # foot and top of the great cornice
PAIR, BREAK = 2.25, -.5                                             # middle of an upper column, how far the blocks over them stand out
SASH = "#f3f2ec"
LIGHTS = tuple(Ring(.66, 8.26, DECK + .02, x, 8, .3) for x in (-BAY, 0., BAY))


def upper(m):
    """The wall over the balcony and everything on it below the cornice."""
    shape = [(-HALF, SLAB), (HALF, SLAB), (HALF, FOOT + .1), (2., FOOT + .1), (2., 11.), (-2., 11.), (-2., FOOT + .1), (-HALF, FOOT + .1)]
    face(m, shape, holes=[u.line(0.) for u in LIGHTS])
    for u, leaves in zip(LIGHTS, ("shut", "open", "ajar")):
        recess(m, u)
        french(m, u, leaves)
        scrolls(m, u.x)
    for s in (1, -1):
        with m.at(mirror=s < 0):
            column(m)
            pendant(m)
            uplight(m, 1.28)
    for s, year in ((-1, "1889"), (1, "1924")):
        writing.raised(m, "gloss", moved(lay(year, "roman", fit=(.46, .19), space=.06, fine=.03), s * PAIR, 9.86), .02, BREAK - .008, tint=RED, back=False, soft=0)
    name(m)
    holes = slices(*LIGHTS, n=2)
    band(m, "streaks", -HALF, HALF, FOOT, 1.3, .3, holes=holes), band(m, "splash", -HALF, HALF, DECK, .4, .4, holes=holes)


def uplight(m, x):
    """A flood lamp on the balcony's floor that looks up at the name and the columns: the two of them are all the lighting the front has after dark."""
    stuff, paint = lamps.glow(True)
    with m.at(x, -.98, DECK, turn=180 - x * 9):
        for s in (-1, 1):
            beam(m, "steel", (s * .15, 0, 0), (s * .15, 0, .15), .03, .008, bevel=0, tint="charcoal")
        with m.at(0, 0, .14, tip=-62):
            box(m, "steel", (-.14, -.05, -.1), (.14, .06, .1), bevel=.01, tint="charcoal"), box(m, stuff, (-.12, -.054, -.08), (.12, -.04, .08), bevel=.002, hide="f", tint=paint)


def name(m):
    """SAN MARCOS in an arc, a diamond at each end, and what the rain has drawn down from the letters."""
    word = [[q for q in letter] for letter in lay("SAN MARCOS", "western", fit=(2.55, .33), space=.1, fine=.022)]
    arc = lambda q: np.stack([np.sin(q[:, 0] / 4.6) * (4.6 + q[:, 1]), np.cos(q[:, 0] / 4.6) * (4.6 + q[:, 1]) - 4.6 + 10.0], -1)
    writing.raised(m, "gloss", [[arc(np.asarray(q)) for q in letter] for letter in word], .035, 0., tint=RED, back=False, soft=0)
    for s in (-1, 1):
        writing.raised(m, "gloss", [[arc(np.array([(s * 1.47 - .05, 0), (s * 1.47, -.06), (s * 1.47 + .05, 0), (s * 1.47, .06)]))]], .03, 0., tint=RED, back=False, soft=0)
    for x in np.arange(-1.2, 1.3, .3):
        stain(m, "rustrun", x + m.rnd(-.06, .06), 9.82 - .11 * x * x, .12, m.rnd(.25, .6), m.rnd(.3, .6))


# windows ------------------------------------------------------------------------------------------------------------------------

def recess(m, u):
    """The reveal of a window and the flat band round it, which the painters have run over the edge of more than once."""
    follow(m, u.line, "smooth", [(0., .3), (0., 0.)], CHALK)
    follow(m, u.line, "smooth", [(0., 0.), (0., -.035), (.05, -.035), (.06, -.055), (.19, -.055), (.21, -.02), (.21, 0.)], "#fde8cf")


def french(m, u, leaves):
    """A pair of glass doors with louvred ones before them under a light of leaded diamonds. leaves: shut, open or ajar."""
    w, y, z0, bar = u.r, .2, u.foot, 7.86
    look = dict(up=OUT, bevel=0, tint=SASH)
    for s in (-1, 1):
        beam(m, "gloss", (u.x + s * (w - .035), y, z0), (u.x + s * (w - .035), y, u.spring + .03), .07, .1, **look)
    beam(m, "gloss", (u.x - w, y - .01, bar), (u.x + w, y - .01, bar), .09, .12, **look)
    head = u.line(0., jambs=False)
    hood = np.concatenate([head, head[::-1] - (0, .07)])
    plate(m, "gloss", hood, .1, y=y - .053, back=False, tint=SASH)
    light(m, u, bar + .045, y)
    place = rooms.seen(m, "office" if leaves == "ajar" else "blind", 1.2)
    frame = (u.x - w + .07, z0, u.x + w - .07, bar - .04)
    mid = [(frame[0], frame[1] + .1, u.x - .04, frame[3] - .05), (u.x + .04, frame[1] + .1, frame[2], frame[3] - .05)]
    for a, b, c, d in mid:
        rooms.pane(m, place, a, b, c, d, frame, y + .02)
        for x in (a + .015, c - .015):
            beam(m, "gloss", (x, y + .005, b - .1), (x, y + .005, d + .05), .05, .05, **look)
        for z in (b - .02, b + .62, d + .01):
            beam(m, "gloss", (a, y + .005, z), (c, y + .005, z), .07 if z != b + .62 else .03, .045, **look)
    beam(m, "gloss", (u.x, y, z0), (u.x, y, bar), .085, .06, **look)
    high = bar - z0 - .06
    for s, turn in zip((-1, 1), dict(shut=(0, 0), open=(152, 149), ajar=(0, 96))[leaves]):
        with m.at(u.x + s * (w - .075), .1, z0 + .02, turn=-s * turn, mirror=s > 0):
            louvred(m, w - .08, high, SASH, turn > 0, .07)
    box(m, "smooth", (u.x - w, -.02, DECK), (u.x + w, .3, DECK + .035), bevel=.006, hide="bf", tint="#c9bfa4")


def light(m, u, z0, y):
    """The light over a window: a long diamond, and bars from its points to the corners."""
    w, top = u.r - .07, u.spring + u.r * u.flat - .07
    line = u.line(-.06, jambs=False)
    shape = np.concatenate([[(u.x - w, z0), (u.x + w, z0)], line[line[:, 1] > z0 + .02]])
    writing.flat(m, "gloss", [((.05, .07, .09), [[shape]])], y + .02)
    mid, a, b = (z0 + top) / 2 - .01, .36, (top - z0) / 2
    pts = [(-a, mid), (0, mid + b), (a, mid), (0, mid - b)]
    for (x0, v0), (x1, v1) in list(zip(pts, pts[1:] + pts[:1])) + [((-w, mid), pts[0]), (pts[2], (w, mid))] + [((s * .2, z0), (s * .2, mid - b * .44)) for s in (-1, 1)] + [((s * .2, mid + b * .44), (s * .2, top - .02)) for s in (-1, 1)]:
        rod(m, "gloss", (u.x + x0, y, v0), (u.x + x1, y, v1), .012, 4, end="none", tint=SASH)


def scrolls(m, x):
    """The plaster over a window: a little bottle at each end, a line that dips, swings up and curls, and a tablet in the middle nobody ever carved."""
    with m.at(x, 0, 0):
        t = np.radians(np.linspace(200, -130, 8))
        curl = np.stack([-.34 + .1 * (1 - np.linspace(0, .45, 8)) * np.cos(t), 9.12 + .1 * (1 - np.linspace(0, .45, 8)) * np.sin(t)], -1)
        half = np.concatenate([[(-.88, 8.2), (-.88, 8.98), (-.78, 8.98), (-.72, 8.9), (-.62, 8.85), (-.52, 8.88), (-.45, 8.98)], curl])
        for s in (-1, 1):
            q = half * (-s, 1)
            sweep(m, "smooth", [(.045, 0), (.035, .045), (-.01, .06), (-.045, .035), (-.045, 0)], [(a, 0, b) for a, b in (q if s < 0 else q[::-1])], up=OUT, smooth=True, limit=60, ring_closed=False, caps="all", tint=CHALK)
            lathe(m, "smooth", [(.05, 0), (.06, .05), (.035, .1), (.055, .2), (.03, .27), (.04, .3), (0, .35)], s * .88, -.02, 8.99, 8, first=180, sweep=180, tint=CHALK)
        tab = [(-.17, 8.72), (.17, 8.72), (.17, 9.34), (.13, 9.36), (.13, 9.44), (-.13, 9.44), (-.13, 9.36), (-.17, 9.34)]
        plate(m, "smooth", tab, .05, y=-.05, back=False, tint=CHALK)
        plate(m, "smooth", (np.array(tab) - (0, 9.08)) * (.66, .82) + (0, 9.08), .016, y=-.064, back=False, tint=CREAM)
        stain(m, "drip", 0, 8.72, .5, .5, .5), stain(m, "drip", -.6, 8.84, .4, .5, .4), stain(m, "drip", .6, 8.84, .4, .6, .5)


# columns -----------------------------------------------------------------------------------------------------------------------------

def column(m):
    """A white column with scrolls at its head, a flat one in cream on each side behind it, and the block over it."""
    x = PAIR
    for half, out in ((.52, .07), (.38, .15)):
        box(m, "stucco", (x - half, -out, DECK), (x + half, 0, FOOT), bevel=.03, hide="tbf", tint=CREAM, cut=.9)
        mouldings.moulding(m, [(x - half, 0), (x - half, -out), (x + half, -out), (x + half, 0)], "string", z=9.2, h=.08, out=.04, stuff="smooth", tint=CHALK, joint=0)
        mouldings.moulding(m, [(x - half, 0), (x - half, -out), (x + half, -out), (x + half, 0)], "foot", z=DECK, h=.3, out=.04, stuff="smooth", tint=CHALK, joint=0)
    box(m, "smooth", (x - .34, -.58, DECK), (x + .34, 0, DECK + .22), bevel=.012, hide="bf", tint=CHALK)
    orders.column(m, x, -.3, DECK + .22, 9.5, "ionic", r=.235, tint=CHALK, stuff="smooth")
    box(m, "smooth", (x - .3, BREAK, 9.5), (x + .3, 0, FOOT), bevel=.01, hide="tbf", tint=CHALK)
    for z, h, out in ((9.6, .05, .035), (10.14, .2, .09)):
        mouldings.moulding(m, [(x - .3, 0), (x - .3, BREAK), (x + .3, BREAK), (x + .3, 0)], "cap", z=z, h=h, out=out, stuff="smooth", tint=CHALK, joint=0)
    band(m, "streaks", x - .3, x + .3, FOOT, .5, .4, y=BREAK - .004)


def pendant(m):
    """Under the corner of the cornice: a block, the head of a column without its column, and a fluted drop."""
    x = 7.36
    for half, out, z0, z1 in ((.34, .3, 9.74, FOOT), (.38, .34, 10.16, 10.26), (.4, .36, 9.68, 9.75)):
        box(m, "smooth", (x - half, -out, z0), (x + half, 0, z1), bevel=.01, hide="f", tint=CHALK)
    for s in (-1, 1):
        mouldings.carved(m, "volute", x + s * .22, 9.52, .3, .3, -.3, .03, flip=s < 0, tint=CHALK)
    lathe(m, "smooth", [(0, 8.72), (.03, 8.75), (.045, 8.8), (.03, 8.86), (.07, 8.92), (.07, 8.96), (.15, 9.12), (.21, 9.3), (.24, 9.34), (.24, 9.4), (.2, 9.42), (.27, 9.55), (.3, 9.69)], x, 0, 0, 12, first=180, sweep=180, limit=45, tint=CHALK)
    stain(m, "drip", x, 8.9, .3, .9, .6)

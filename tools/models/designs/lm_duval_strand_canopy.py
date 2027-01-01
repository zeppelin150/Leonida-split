"""The canopy of The Stranded: deep enough to keep a queue dry, with a chain of blue and yellow lozenges round its edge, tall letters standing on it with red
tubes in them, a fan of coloured tin at either corner, and two boards whose letters somebody changes from a ladder on Mondays.

In the frame of the front: u to the right, the street at -y.
"""
import numpy as np

from parts import fittings
from parts.wear import band, stain
from shop import letters as writing
from shop.letters import grown, lay, moved
from shop.solids import beam, box, lathe, plate, rod, sweep

from .lm_duval_bits import gas
from .lm_duval_strand import DECK, PIL, PLUM, SOFFIT, WHITE

A, B, C, D = (-7.95, -.5), (-5.25, -2.75), (5.25, -2.75), (7.95, -.5)  # its edge, from the left end round to the right
NIGHT, BLUE, YELLOW, STEEL = "#1e2330", "#2268ac", "#e2b52c", "#c7cac6"
LOW, HIGH = SOFFIT + .17, SOFFIT + .57                                # the band with the lozenges


def canopy(m):
    """All of it, from the lamps underneath to the tubes on top."""
    edge(m)
    ceiling(m)
    with m.at(0, B[1] + .1, 0):
        letters(m)
        for s in (-1, 1):
            with m.at(s * abs(B[0]), -.06, DECK, mirror=s > 0):
                fan(m)
    with m.along(A, B):
        board(m, float(np.hypot(B[0] - A[0], B[1] - A[1])), (("Dry Goods", "script", "red", 1.75, .46), ("OPEN 24 HOURS EXCEPT NIGHTS", "heavy", "black", 1.9, .1),
                                                             ("T SHIRTS 3 FOR 10", "block", "black", 2.12, .3), ("UMBRELLAS 2 FOR 15", "block", "black", 2.12, .3)))
    with m.along(C, D):
        board(m, float(np.hypot(B[0] - A[0], B[1] - A[1])), (("NOW SHOWING", "heavy", "red", 1.5, .2), ("SUN CREAM", "block", "black", 1.75, .32), ("FLIP FLOP FESTIVAL", "block", "black", 2.12, .3),
                                                             ("41ST BIG YEAR", "block", "black", 1.9, .3)))
    stays(m)
    hanging(m)


# the edge --------------------------------------------------------------------------------------------------------------

def edge(m):
    """Steel mouldings above and below a dark band, and the lead on top."""
    path = [(A[0], 0, SOFFIT), (*A, SOFFIT), (*B, SOFFIT), (*C, SOFFIT), (*D, SOFFIT), (D[0], 0, SOFFIT)]
    sweep(m, "gloss", [(-.06, 0), (.06, 0), (.085, .03), (.085, .08), (.05, .11), (.03, .17), (-.02, .17)], path, ring_closed=False, cut=.8, tint=STEEL)
    sweep(m, "gloss", [(-.02, .17), (-.02, .57)], path, ring_closed=False, cut=.8, tint=NIGHT)
    sweep(m, "gloss", [(-.02, .57), (.03, .57), (.05, .62), (.1, .65), (.1, .72), (.04, .76), (-.3, .76)], path, ring_closed=False, cut=.8, tint=STEEL)
    deck = [(A[0] + .25, .9), (A[0] + .25, A[1] + .1), (B[0] + .05, B[1] + .28), (C[0] - .05, C[1] + .28), (D[0] - .25, D[1] + .1), (D[0] - .25, .9)]
    writing.flat(m, "seam", [("#8f928d", [[np.array(deck)]])], cuts=[[(x, -4), (x, 2)] for x in np.arange(-7, 7.5, 1.)], over=lambda q: (np.stack([q[:, 0], q[:, 1], np.full(len(q), DECK - .012)], -1), np.repeat([[0, 0, 1.]], len(q), 0)))
    for s in (-1, 1):
        a, b = sorted((s * 7.79, s * 8.04))
        box(m, "gloss", (a, -.05, SOFFIT + .0005), (b, 0, DECK - .004), bevel=0, tint=STEEL)
    for a, b in ((A, B), (B, C), (C, D)):
        with m.along(a, b):
            chain(m, 0, float(np.hypot(b[0] - a[0], b[1] - a[1])), LOW, HIGH, .02)
            band(m, "streaks", 0, float(np.hypot(b[0] - a[0], b[1] - a[1])), HIGH, .38, .5, y=.02)


def lens(x0, x1, z0, z1, n=7):
    """A pointed oval between two points."""
    u, mid, half = np.linspace(-1, 1, n), (z0 + z1) / 2, (z1 - z0) / 2
    up = half * (1 - u ** 2)
    x = (x0 + x1) / 2 + u * (x1 - x0) / 2
    return np.concatenate([np.stack([x, mid - up], -1), np.stack([x, mid + up], -1)[::-1][1:-1]])


def chain(m, a, b, z0, z1, y=0., pitch=1.16, r=.011):
    """Long blue lozenges and short yellow ones, point to point, with a white tube waving along either side of them. 330 triangles a pair."""
    count, mid, waves = max(1, round((b - a) / pitch)), (z0 + z1) / 2, [[], []]
    step, high, low = (b - a) / count, (z1 - z0) / 2 - .02, (z1 - z0) / 2 - .055
    for k in range(count):
        x = a + k * step
        for x0, x1, tall, paint in ((x, x + step * .69, high, BLUE), (x + step * .69, x + step, low, YELLOW)):
            shape = lens(x0 + .015, x1 - .015, mid - tall, mid + tall)
            plate(m, "gloss", shape, .025, y=y - .025, tint=paint)
            u = np.linspace(-1, 1, 7)[:-1]
            for s, wave in zip((-1, 1), waves):
                wave.append(np.stack([(x0 + x1) / 2 + u * (x1 - x0) / 2, mid + s * tall * (1 - u ** 2)], -1))
    for s, wave in zip((-1, 1), waves):
        gas(m, [np.concatenate(wave + [np.array([(b, mid)])])], "aqua", y - .05, r, .02, closed=False, seg=4)


# underneath ----------------------------------------------------------------------------------------------------------------

def below(z=SOFFIT):
    """Flat shapes laid on the underside: across, and out towards the street."""
    return lambda q: (np.stack([q[:, 0], -q[:, 1], np.full(len(q), z)], -1), np.repeat([[0, 0, -1.]], len(q), 0))


def ceiling(m):
    """White boards with plum rays, rings round the middle lamp, and a field of small lamps, some of them dead."""
    shape = np.array([(-7.7, -1.25), (-7.7, 0), (A[0], 0), (A[0], -A[1]), (B[0], -B[1]), (C[0], -C[1]), (D[0], -D[1]), (D[0], 0), (7.7, 0), (7.7, -1.25)])[::-1]
    a = np.linspace(0, 2 * np.pi, 33)[:-1]
    oval = lambda w, d: np.stack([w * np.cos(a), 1.32 + d * np.sin(a)], -1)
    rays = [np.array(q) for s in (-1, 1) for q in ([(s * 1.7, .9), (s * 3.9, .2), (s * 3.9, .75), (s * 1.8, 1.22)][::s], [(s * 1.8, 1.45), (s * 3.9, 1.95), (s * 3.9, 2.5), (s * 1.6, 1.75)][::s],
                                                   [(s * 4.5, .25), (s * 7.2, .25), (s * 7.2, .62), (s * 4.5, 1.1)][::s], [(s * 4.5, 1.5), (s * 5.9, 1.3), (s * 5., 2.3), (s * 4.5, 2.4)][::s])]
    cuts = [[(x, -2), (x, 4)] for x in np.arange(-7, 7.1, 1.4)] + [[(-9, v), (9, v)] for v in (0., .9, 1.9)]
    writing.flat(m, "gloss", [(WHITE, [[shape]]), (PLUM, [[q] for q in rays]), (PLUM, [[oval(1.45, .74)]]), (WHITE, [[oval(1.18, .58)]]), ("#c79a2b", [[oval(.9, .44)]]), (WHITE, [[oval(.82, .39)]])], over=below(SOFFIT + .004), cuts=cuts)
    for w, d, r in ((1.45, .74, .022), (1.18, .58, .02), (.9, .44, .02)):
        p = np.stack([w * np.cos(a), -1.32 - d * np.sin(a), 0 * a + SOFFIT - .008], -1)
        fittings.loop(m, "gloss", p, r, 5, tint=STEEL)
    with m.at(0, -1.32, SOFFIT):
        lathe(m, "lamp", [(0, -.1), (.16, -.085), (.24, -.04), (.25, 0)], seg=16, tint="#ffe3b0"), lathe(m, "chrome", [(.25, -.02), (.3, -.02), (.31, 0)], seg=16, tint="silver")
    spots(m)


def spots(m):
    """Three rows of lamps, as far as the boards reach, with room for the big one."""
    for x in np.arange(-6.6, 6.7, 1.1):
        for v in (.05, 1.05, 2.1):
            if abs(x) + v * .9 < 7.6 and (abs(x) > 1.6 or v == .05):
                spot(m, x, -v, m.chance(.86))


def spot(m, x, y, lit):
    """A lamp let into the boards. 50 triangles."""
    lathe(m, "chrome", [(.055, -.006), (.085, -.012), (.095, 0)], x, y, SOFFIT, 10, tint="silver")
    lathe(m, "lamp" if lit else "smooth", [(0, -.004), (.056, -.004)], x, y, SOFFIT, 10, tint="#ffdf9f" if lit else "#4d4a45")


# on top ----------------------------------------------------------------------------------------------------------------------

def letters(m):
    """Eight letters as tall as a child, sheet iron boxes with a plum face, a cream rim and a red tube round it, on two rails."""
    thin = moved(lay("STRANDED", "western", fit=(8.1, 1.3), fine=.012), 0, DECK + .74)
    writing.raised(m, "gloss", grown(thin, .022), .2, .1, tint="#e9e2d0", edge="#e2dbc9", back=True, soft=.006)
    worn = m.dice.uniform(0, 6, 2)
    writing.flat(m, "gloss", [(PLUM, grown(thin, -.012))], -.1035, tone=lambda q: .82 + .22 * np.sin(q[:, 0] * 3 + worn[0]) * np.sin(q[:, 1] * 5 + worn[1]))
    gas(m, [q for word in thin for q in word], "neon_red", -.135, .011, .09, seg=4)
    for v in (.13, .9):
        beam(m, "iron", (-4.15, .16, DECK + v), (4.15, .16, DECK + v), .05, .04, bevel=0, tint="charcoal")
    for x in np.linspace(-3.9, 3.9, 6):
        rod(m, "iron", (x, .18, DECK - .02), (x, .18, DECK + 1.), .018, 5, tint="charcoal"), rod(m, "iron", (x, .18, DECK + .9), (x, 1.25, DECK), .014, 5, tint="charcoal")
    for word in thin:
        q = np.concatenate(word)
        stain(m, "rustrun", float(q[:, 0].mean()), HIGH, .5, .3, .5, -.082)


def fan(m, r=1.42):
    """Five petals of painted tin that open from the corner over the letters, a tube down either side of each. 900 triangles."""
    turns = np.radians(np.linspace(4, 88, 6))
    for deep, far, y, paints in ((.14, .055, .12, ("#e9e2d0",) * 5), (.02, 0., -.03, (BLUE, YELLOW, "#2aa7a0", "#ece6d6", YELLOW))):
        for k, (p, q, paint) in enumerate(zip(turns, turns[1:], paints)):
            plate(m, "gloss", petal(p, q, r + far, far), deep, y=y - deep - .003 * (k % 2), tint=paint)
    for k, (p, q) in enumerate(zip(turns, turns[1:])):
        gas(m, [petal(p, q, r - .03, -.02)], ("neon_blue", "neon_yellow", "neon_aqua", "neon_white", "neon_yellow")[k], -.07, .009, .12, seg=4)
    box(m, "gloss", (-.14, -.09, -.02), (.2, .14, .15), bevel=.02, tint="#e9e2d0")
    for x, z in ((.5, .25), (.25, .8)):
        rod(m, "iron", (x, .1, z), (x + .1, 1.1, .02), .014, 5, tint="charcoal")


def petal(p, q, r, by=0.):
    """One petal between two angles, its end round: the fan's hinge is at 0, 0."""
    mid, half = (p + q) / 2, (q - p) / 2
    far = r * np.cos(half) * .93
    at, wide = np.array([np.cos(mid), np.sin(mid)]) * far, far * np.tan(half)
    a = np.linspace(-np.pi / 2, np.pi / 2, 8) + mid
    cap = at + np.stack([np.cos(a), np.sin(a)], -1) * (wide + by)
    way = np.array([np.cos(mid), np.sin(mid)]) * .14
    side = np.array([-np.sin(mid), np.cos(mid)]) * (.14 * np.tan(half) + by)
    return np.concatenate([[way - side], cap, [way + side]])


def board(m, long, lines, high=2.42):
    """A white glass board in a blue frame with lozenges, standing on the slant of the canopy, and the black letters that hang on its rails."""
    a, b, z = .12, long - .1, DECK + .03
    box(m, "gloss", (a, -.08, z), (b, .24, z + high), bevel=.015, tint="#dfe2dc")
    edge_ = .25
    box(m, "gloss", (a + .02, -.1, z + .02), (b - .02, -.08, z + high - .02), bevel=.006, hide="f", tint="#3d8fc4")
    box(m, "gloss", (a + edge_, -.115, z + edge_), (b - edge_, -.1, z + high - edge_), bevel=.006, hide="f", tint="#f2f1ea")
    for x0, x1, v in ((a + .05, b - .05, z + .02), (a + .05, b - .05, z + high - edge_ + .0)):
        chain(m, x0, x1, v + .015, v + edge_ - .035, -.1, .92, .008)
    sides(m, a, b, z, high, edge_)
    wide, v = b - a - 2 * edge_, z + high - edge_ - .06
    for k, (text, font, ink, w, h) in enumerate(lines):
        word = lay(text, font, fit=(min(w * wide / 2.2, wide - .12), h), fine=.02)
        tall = max(h, .2)
        v -= tall / 2
        writing.flat(m, "gloss", [(ink, moved(word, (a + b) / 2 + m.rnd(-.03, .03), v))], -.119)
        v -= tall / 2 + .065
    for v in np.arange(z + edge_ + .05, z + high - edge_, .36):
        box(m, "chrome", (a + edge_, -.121, v), (b - edge_, -.115, v + .014), bevel=0, hide="f", tint="silver")
    for x in (a + .5, b - .5):
        rod(m, "iron", (x, .2, z + 1.9), (x, 1.7, DECK), .018, 5, tint="charcoal")
    band(m, "streaks", a + .03, b - .03, z + high - .03, .8, .5, y=-.123)


def sides(m, a, b, z, high, wide):
    """Lozenges standing on end down both sides of a board."""
    for x in (a + wide / 2, b - wide / 2):
        count = 4
        step = (high - 2 * wide) / count
        for k in range(count):
            z0 = z + wide + k * step
            for v0, v1, paint, w in ((z0, z0 + step * .68, BLUE, .09), (z0 + step * .68, z0 + step, YELLOW, .075)):
                shape = lens(v0 + .01, v1 - .01, -w, w)[:, ::-1] + (x, 0)
                plate(m, "gloss", shape[::-1], .02, y=-.12, tint=paint)


def stays(m):
    """Chains that hold the canopy up, from iron roses on the wall."""
    for x, z, y in ((-3.62, 5.55, PIL), (3.62, 5.55, PIL)):
        with m.at(x, y, z, tip=90):
            lathe(m, "iron", [(.13, 0), (.13, .02), (.09, .035), (.05, .05), (0, .055)], seg=12, tint="#57534d")
        for aside in (-1.05, .55):
            rod(m, "iron", (x, y - .03, z), (x + aside * np.sign(x), B[1] + .35, DECK), .014, 5, tint="#57534d")
        stain(m, "rustrun", x, z - .05, .22, 1.3, .9, y - .003)


def hanging(m):
    """The shop's name on a white board under the canopy, for people who walk with their heads down."""
    fittings.chain(m, (1.95, -1.9, SOFFIT), (1.95, -1.9, SOFFIT - .16), 0, .005), fittings.chain(m, (2.75, -1.9, SOFFIT), (2.75, -1.9, SOFFIT - .16), 0, .005)
    box(m, "gloss", (1.78, -1.92, SOFFIT - .55), (2.92, -1.88, SOFFIT - .15), bevel=.008, tint="white")
    for turn in (0, 180):
        with m.at(2.35, -1.9, SOFFIT - .35, turn=turn):
            writing.flat(m, "gloss", [("red", lay("Dry Goods", "script", fit=(.94, .24), fine=.03))], -.0225)

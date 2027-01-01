"""The gate of Fort San Telmo, at the stern of the ship: a front of paler stone with the arms of a king who never saw it, a bell that rings when the last ferry leaves, the vaulted way in,
and the hatch where one pays."""
import math

import numpy as np

from parts import crests, doors, fittings, gardens, lamps, mouldings, signs, signs_more, wear, windows
from parts.ramparts import Lancet
from shop.solids import beam, box, lathe, panel, plate, rod

from .lm_churches import coursed
from .sol_church import tired
from .sol_fort_telmo import DECK, HONEY, KEEP, PALE, TRIM

HALF, FACE, BACK, HEAD = 4.75, -33.5, -27.6, 8.35               # half its width, its front, its back over the deck, its top
WAY = Lancet(3., 3.75, spring=2.2, lights=0, tint=TRIM, stuff="stone", wall=PALE, deep=.6, sill=False, steps=7)
DEEP = KEEP[1] - math.sqrt(12.8 ** 2 - 1.9 ** 2)                # where the way in comes out into the trench
TILL = (3.22, 1.15)                                             # where one pays: along the front, and how high the board is
CLERK = windows.Window(.84, .95, "sash", (1, 1), trim="#c98a3a", case="none", deep=.26, room="counter", plain=True)
RED, WOOD = "#8f3b2c", "#d2b58c"


def draw(m):
    body(m)
    passage(m)
    with m.along((-HALF, FACE), (HALF, FACE)), m.at(HALF):
        front(m)
        espadana(m)
        hatch(m)


def body(m):
    """Four walls and a platform between the two halves of the stern."""
    wide, long = 2 * HALF, BACK - FACE
    walls = (((-HALF, FACE), (HALF, FACE), wide, -1., [(HALF, 0., WAY), (HALF + TILL[0], TILL[1], CLERK)]), ((HALF, FACE), (HALF, BACK), long, -1., []), ((HALF, BACK), (-HALF, BACK), wide, DECK, []), ((-HALF, BACK), (-HALF, FACE), long, -1., []))
    for a, b, far, low, things in walls:
        with m.along(a, b):
            coursed(m, [(0, low), (far, low), (far, HEAD), (0, HEAD)], [u.hole(x, z) for x, z, u in things], PALE, (.52, .44), 1.2, vary=.05)
            for x, z, u in things:
                with m.at(x, 0, z):
                    u.draw(m)
            tired(m, far, HEAD - .3, max(low, .5), [(HALF - 1.7, 0, HALF + 1.7, 3.9), (HALF + 2.7, 1., HALF + 3.7, 2.2)] if things else (), .55)
    for s in (-1, 1):                                                         # where the breast wall runs up against it
        box(m, "stone", (s * 4.18 - .74, BACK - .2, DECK - .1), (s * 4.18 + .74, -26.97, 8.2), bevel=.02, hide="b", tint=TRIM)
    m.quads("stone", [[(-5.4, BACK - .6, DECK - .006), (5.4, BACK - .6, DECK - .006), (5.4, -26.6, DECK - .006), (-5.4, -26.6, DECK - .006)]], tint="#a8987b")
    n = 5
    for i in range(n):
        for j in range(3):
            x0, x1, y0, y1 = -HALF + wide * i / n, -HALF + wide * (i + 1) / n, FACE + long * j / 3, FACE + long * (j + 1) / 3
            m.quads("stone", [[(x0, y0, HEAD), (x1, y0, HEAD), (x1, y1, HEAD), (x0, y1, HEAD)]], tint=TRIM, vary=.07)
    mouldings.cornice(m, [(-HALF, FACE), (HALF, FACE), (HALF, BACK), (-HALF, BACK)], HEAD - .42, .42, .3, "dentils", True, tint=TRIM)


def passage(m):
    """Twelve paces through the wall under a limewashed vault, flags worn into a gutter, two lanterns, the gate's leaves folded back."""
    line = np.array([(WAY.w / 2, 0), *WAY.line(), (-WAY.w / 2, 0)])
    y0, y1 = FACE + .6, DEEP
    ys = np.linspace(y0, y1, 5)
    net = np.array([[(x, y, z) for x, z in line] for y in ys])
    m.grid("smooth", net, tint="#e6dcc4")
    for k, (a, b) in enumerate(zip(c := np.linspace(FACE - .1, DEEP + .05, 7), c[1:])):
        for x0, x1 in ((-1.5, -.4), (-.4, .55), (.55, 1.5)):
            m.quads("stone", [[(x0, a, .03), (x1, a, .03), (x1, b, .03), (x0, b, .03)]], tint=TRIM, vary=.08)
    _far_end(m)
    for s in (-1, 1):
        with m.at(s * 1.43, y0 + .15, .06):
            box(m, "paint", (-.045, 0, 0), (.045, 1.42, 2.55), bevel=.01, tint="#3f6b57", vary=.04)
            for z in (.35, 1.3, 2.2):
                beam(m, "iron", (-s * .055, .03, z), (-s * .055, 1.3, z), .09, .02, up=(-s, 0, 0), bevel=0, tint="black")
            fittings.bolts(m, [(-s * .05, y, z) for z in (.7, 1., 1.7, 1.95) for y in (.2, .5, .8, 1.1)], (-s, 0, 0), .024, "iron", "black", plain=True)
    lamps.onion_lantern(m, 0, -28.6, 3.45, drop=.35, size=1.2)


def front(m):
    """Flat piers on tall feet, the arms over the arch, and the year twice because the first mason got it wrong."""
    for x in (-4.1, -2.35, 2.35, 4.1):
        box(m, "stone", (x - .42, -.24, -.3), (x + .42, 0, .95), bevel=.02, hide="f", tint=TRIM)
        for z0, z1 in zip(c := np.linspace(.95, 6.7, 8), c[1:]):
            box(m, "stone", (x - .32, -.15, z0 + .008), (x + .32, 0, z1 - .008), bevel=.014, hide="f", tint="#e6dabf", vary=.06)
        box(m, "stone", (x - .44, -.26, 6.7), (x + .44, 0, 6.95), bevel=.03, hide="f", tint=TRIM)
    mouldings.moulding(m, [(-4.62, 0), (4.62, 0)], "cornice", 6.947, .5, .42, tint=TRIM, ends=True)
    over = WAY.line(.24)[::-1]
    for k, (p, q) in enumerate(zip(over, over[1:])):
        beam(m, "stone", (p[0], -.06, p[1]), (q[0], -.06, q[1]), .46, .13 + .012 * (k % 2), up=(0, -1, 0), bevel=.014, tint=TRIM if k % 2 else "#d3b58f", vary=.05)
    for s in (-1, 1):
        for z0, z1 in zip(c := np.linspace(0, 2.2, 5), c[1:]):
            box(m, "stone", (s * 1.74 - .23, -.125, z0 + .006), (s * 1.74 + .23, 0, z1 - .006), bevel=.014, hide="f", tint="#d3b58f", vary=.06)
    crests.arms(m, 0, 4.72, -.04, 1.35, (("#a3302a", "lighthouse"), ("#e8dcc0", "ship"), ("#e8dcc0", "key"), ("#2b5f94", "star")), motto="HASTA EL MAR", tilt=0)
    for x, text, w in ((-3.22, "ANNO 1763", 1.02), (3.22, "ANNO 1774", 1.02)):
        with m.at(x, -.0, 5.6):
            signs.lettered(m, [(text, "roman", "#5a4a34", 0, 0, w, .15)], .98, .34, tint=PALE, stuff="stone", thick=.06)
    for s in (-1, 1):
        lamps.onion_lantern(m, s * 2.35, -.15, 3.6, drop=.2, size=1.3, bracket=.42)
        wear.stain(m, "drip", s * 3.2, 6.9, 1.1, 2.6, .8, -.03)


def _far_end(m):
    """Where it comes out, in the trench."""
    with m.along((1.9, DEEP), (-1.9, DEEP)):                             # its far end, in the trench
        panel(m, "stone", [(0, 0), (3.8, 0), (3.8, DECK), (0, DECK)], [(.4, 0, 3.4, 3.75)], cut=.9, tint=HONEY, vary=.04)
        with m.at(1.9):
            doors.spandrels(m, WAY, back=False)
            over = WAY.line(.02)[::-1]
            for k, (p, q) in enumerate(zip(over[::2], over[2::2])):
                beam(m, "stone", (p[0], -.04, p[1]), (q[0], -.04, q[1]), .3, .1 + .006 * (k % 2), up=(0, -1, 0), bevel=.01, tint=PALE, vary=.05)          # they overlap at the crown


def espadana(m):
    """The wall on top that holds the bell, with curled shoulders and a ball on its head."""
    _curls(m)
    lathe(m, "stone", [(.2, 0), (.2, .08), (.09, .16), (.2, .3), (.24, .42), (.17, .58), (0, .64)], 0, .31, 11.92, 12, limit=50, tint=TRIM)
    box(m, "stone", (-.62, -.06, 9.0 - .14), (.62, .68, 9.0), bevel=.02, tint=TRIM)
    _bell(m)
    _balls(m)
    wear.stain(m, "soot", 0, 11.5, 1.2, 1.2, .5, -.004), wear.stain(m, "drip", -1.5, 9.7, .8, 1.3, .7, -.004), wear.stain(m, "drip", 1.7, 9.5, .7, 1.1, .7, -.004)


def _curls(m):
    """The wall itself: one shoulder on either side of the bell's opening, and the head over it."""
    half = [(0, 11.9), (.55, 11.7), (.95, 11.25), (1.05, 10.9), (1.35, 10.75), (1.38, 9.9), (1.7, 9.55), (2.3, 9.35), (2.5, 9.0), (2.55, HEAD)]
    for s in (-1, 1):                                                        # the shoulders
        side = [(x, z) for x, z in half if z <= 10.75] + [(.5, HEAD), (.5, 10.75)]
        q = [(s * x, z) for x, z in side]
        plate(m, "smooth", q if s > 0 else q[::-1], .62, y=.0, tint="#eee5cf")
    _head(m, [(x, z) for x, z in half if z >= 10.75])
    _coping(m, half)


def _coping(m, half):
    """Slabs all the way up its curled edge."""
    for a, b in zip(half, half[1:-1]):
        for s in (-1, 1):
            beam(m, "stone", (s * a[0], .31, a[1] + .04), (s * b[0], .31, b[1] + .04), .78, .09, up=(0, 0, 1) if abs(a[0] - b[0]) > abs(a[1] - b[1]) else (s, 0, 0), bevel=.012, tint=TRIM)


def _head(m, head):
    arch = [(.5 * math.cos(t), 10.3 + .5 * math.sin(t)) for t in np.radians(np.linspace(64, 116, 5))]
    plate(m, "smooth", [(x, z) for x, z in head[::-1]] + [(-x, z) for x, z in head[1:]] + [(-.5, 10.75), *[(x, z) for x, z in arch[::-1]], (.5, 10.75)], .62, y=.0, tint="#eee5cf")


def _bell(m):
    """Cast from a ship's, rung for the ferry and for hurricanes."""
    beam(m, "bare", (-.5, .31, 10.5), (.5, .31, 10.5), .12, .14, tint=WOOD)
    shape = [(.33, -.68), (.34, -.64), (.28, -.56), (.22, -.36), (.19, -.14), (.1, -.03), (0, 0)]
    lathe(m, "iron", shape, 0, .31, 10.43, 14, limit=40, tint="#6f9a86"), lathe(m, "iron", [(0, -.14), (.12, -.2), (.17, -.42), (.31, -.67), (.331, -.68)], 0, .31, 10.43, 14, limit=80, tint="#3f4a42")
    rod(m, "rope", (.06, .31, 9.75), (.3, .12, 9.02), .01, 4)


def _balls(m):
    for s in (-1, 1):
        box(m, "stone", (s * 4.3 - .3, .05, HEAD), (s * 4.3 + .3, .65, HEAD + .5), bevel=.02, hide="b", tint=TRIM)
        lathe(m, "stone", [(.26, 0), (.3, .1), (.16, .22), (.3, .5), (.22, .9), (.06, 1.25), (0, 1.3)], s * 4.3, .35, HEAD + .5, 10, limit=50, tint=TRIM)


def hatch(m):
    """Where one pays, beside the gate: a board let down on chains, a price list, and the cat's hours."""
    with m.at(TILL[0], 0, TILL[1]):
        box(m, "stone", (-.52, -.1, -.14), (.52, 0, 0), bevel=.015, hide="f", tint=TRIM), box(m, "stone", (-.52, -.1, .95), (.52, 0, 1.12), bevel=.015, hide="f", tint=TRIM)
        box(m, "paint", (-.42, -.5, -.03), (.42, -.03, .02), bevel=.006, tint="#c98a3a")
        for s in (-1, 1):
            fittings.chain(m, (s * .38, -.46, .02), (s * .38, -.03, .72))
            box(m, "paint", (s * .465 - .045, -.07, 0), (s * .465 + .045, 0, .95), bevel=.008, hide="f", tint="#c98a3a")
        with m.at(0, -.0, 1.34):
            signs.lettered(m, [("BOLETOS", "block", "cream", 0, 0, .74, .17)], .92, .28, tint=RED, thick=.07, rim="cream")
    with m.at(-3.22, 0, 1.65):
        rows = [("FORT SAN TELMO", "roman", "cream", 0, .34, .78, .12), ("OPEN WHEN THE FERRY IS IN", "block", "cream", 0, .17, .78, .07), ("NO KITES ON THE MAST", "block", "butter", 0, .02, .78, .075),
                ("THE GUNS ARE ASLEEP", "block", "cream", 0, -.12, .74, .07), ("MIND THE ADMIRAL'S STEP", "script", "cream", 0, -.31, .76, .1)]
        signs.lettered(m, rows, .94, .96, tint="#27405c", rim="cream", thick=.05)
    signs_more.flag(m, "flag_sol", .7, x=-4.1, z=5.2, pole=1.7, plain=True)
    for x in (-3.3, 3.3):
        with m.at(x - .55 * (x > 0), -.45, 0):
            gardens.potted(m, "agave", "clay", plain=True)

"""Casa Salina: a low white villa of our own day on the water, owed to somebody who sold salt. Two deep slabs and one long wall of reef stone that begins at the
kitchen, comes out through the glass and ends on the terrace; the living room is glass from the floor to the teak ceiling and stands open. A coconut palm grows
through a round hole in the roof, because it was there first.

Here are its walls and slabs; the rooms are in owned_modern_rooms.py and owned_modern_more.py, the terraces in owned_modern_deck.py.
"""
import math

import numpy as np

from parts.mouldings import blocks
from parts.smart import cladding, glassfront
from shop.outline import circle, fill
from shop.solids import beam, box, floor, panel, rod, sweep

from . import owned_modern_deck, owned_modern_more, owned_modern_rooms, owned_rooms as own
from .owned_modern_plan import BACK, BRONZE, CEIL, CORAL, DECK, EYE, FLOOR, FRONT, HALF, PIT, ROOF, SHELL, SPINE, TEAK, TRAV, UPPER, WHITE

# openings in the walls, as the house's own x or y from and to, and the heights; what stands in each is how many lights it has
HOLES = dict(front=[(-8.8, -1.6, FLOOR, 3.5, 4), (-.9, .9, FLOOR, 2.95, 0), (1.6, 5.4, FLOOR, 3.5, 2), (7.1, 9.6, 2.35, 2.9, 2)],
             back=[(-7., -3., 1.3, 2.95, 3), (1.6, 5.6, 1.42, 2.1, 3)], left=[(-5.5, -.5, 1.05, 3.0, 3)], right=[(-5.5, -1.5, 1.05, 3.0, 3)])
OPEN = (-5.2, -3.4)                                            # where the glass of the living room is pushed aside


def house(m):
    walls(m), base(m), slabs(m), spine(m), stair(m)
    upper(m)
    owned_modern_rooms.rooms(m), owned_modern_more.rooms(m), owned_modern_more.upstairs(m)
    owned_modern_deck.terrace(m), owned_modern_deck.roof_terrace(m), owned_modern_deck.garden(m)


# walls --------------------------------------------------------------------------------------------------------

def framed(side, inner=False):
    """The openings of a wall in its own frame, left to right, and how many lights each has."""
    return [(*sorted(SHELL.spot(side, u, inner) for u in (a, b)), low, high, n) for a, b, low, high, n in HOLES[side]]


def walls(m):
    """White render outside and smooth plaster inside, with the thickness of the wall to be seen in every opening."""
    for side in HOLES:
        a, b = SHELL.line(side)
        long = math.dist(a, b)
        cuts = framed(side)
        holes = [(a, low, c, high) for a, c, low, high, _ in cuts]
        with m.along(a, b):
            panel(m, "stucco", [(0, -.5), (long, -.5), (long, CEIL), (0, CEIL)], holes, cut=1.3, tint=WHITE)
            for hole, (*_, n) in zip(holes, cuts):
                own.jambs(m, hole, 0, .25, WHITE, "lrt" + "b" * (hole[1] > FLOOR), "stucco")
                lights(m, hole, n, side)
        inside(m, side)


def inside(m, side):
    a, b = SHELL.line(side, True)
    holes = [(p, low, q, high) for p, q, low, high, _ in framed(side, True)]
    with m.along(a, b):
        own.plain(m, math.dist(a, b), FLOOR, CEIL, holes, WHITE, skirt=.07)


def lights(m, hole, n, side):
    """Real glass in thin bronze frames. The large window of the living room slides: one of its sheets stands behind the next."""
    x0, z0, x1, z1 = hole
    if not n:
        return
    with m.at(x0, .12, z0):
        if side == "front" and x1 - x0 > 7:
            a, b = sorted(SHELL.spot("front", v) - x0 for v in OPEN)
            glassfront(m, x1 - x0, z1 - z0, (a, b), [0, a / 2, a, b, (b + x1 - x0) / 2, x1 - x0], 2.9, tint=BRONZE, deep=.09, wide=.05)
            with m.at(b, .1):
                glassfront(m, 1.8, 2.9, posts=[0, 1.8], transom=1.1, tint=BRONZE, deep=.05, wide=.06)
        else:
            tall = z1 - z0 > 2
            glassfront(m, x1 - x0, z1 - z0, posts=list(np.linspace(0, x1 - x0, n + 1)), transom=2.9 if tall else .0, tint=BRONZE, deep=.09, wide=.05)


def base(m):
    """The floor of pale stone with its step down to the sunken seats."""
    a, b, c, d, low = PIT
    floor(m, "travertine", [(-HALF, BACK), (HALF, BACK), (HALF, FRONT), (-HALF, FRONT)], FLOOR, [(a, c, b, d)], cut=2.2, tint=TRAV)
    floor(m, "teak", [(a, c), (b, c), (b, d), (a, d)], low, cut=1.5, tint="#cbb393")
    m.quads("travertine", [[(a, c, low), (a, d, low), (a, d, FLOOR), (a, c, FLOOR)], [(b, d, low), (b, c, low), (b, c, FLOOR), (b, d, FLOOR)],
                           [(b, c, low), (a, c, low), (a, c, FLOOR), (b, c, FLOOR)], [(a, d, low), (b, d, low), (b, d, FLOOR), (a, d, FLOOR)]], tint=TRAV)


# slabs --------------------------------------------------------------------------------------------------------

def level(m, stuff, outline, z, holes=(), up=True, **look):
    """A flat surface of any shape with holes of any shape in it."""
    p, t = fill(outline, holes)
    m.put(stuff, np.column_stack([p, np.full(len(p), z)]), t if up else t[:, ::-1], np.repeat([(0., 0, 1 if up else -1)], len(p), 0), p, **look)


def edge(m, ring, low, top, tint=WHITE):
    """The broad white edge of a slab, with a groove under it that stops the rain and a strip of metal on top."""
    way = [(x, y, low) for x, y in ring]
    high = top - low
    sweep(m, "stucco", [(-.34, .0), (-.05, .0), (-.05, .025), (-.02, .025), (-.02, 0), (0, 0), (0, high)], way, closed=True, ring_closed=False, cut=3., limit=30, tint=tint)
    sweep(m, "steel", [(0, high - .05), (.014, high - .05), (.014, high + .012), (-.14, high + .012), (-.14, high - .01)], way, closed=True, ring_closed=False, cut=9., limit=30, tint="#b9b6ae")


def slabs(m):
    """The roof, deeper over the front door and the palm than over the living room, with a lining of teak; a round hole with its own white rim."""
    ring = [(10.6, -9.9), (10.6, 7.), (2.1, 7.), (2.1, 6.1), (-11.1, 6.1), (-11.1, -9.9)]
    shrunk = [(10.3, -9.6), (10.3, 6.7), (2.4, 6.7), (2.4, 5.8), (-10.8, 5.8), (-10.8, -9.6)]
    x, y, r = EYE
    hole = circle(r, 28, x, y)
    edge(m, ring, CEIL, ROOF)
    level(m, "teak", shrunk, CEIL + .004, [hole], False, tint=TEAK), level(m, "membrane", [(a * .995, b * .99) for a, b in ring], ROOF + .002, [hole], tint="#d9d5cb")
    collar(m, x, y, r)
    for k in range(1, 9):          # the joints between the long boards of the ceiling
        z, v = CEIL, -9.6 + 15.4 * k / 9
        m.quads("dark", [[(-10.8, v + .012, z), (10.3, v + .012, z), (10.3, v, z), (-10.8, v, z)]])
    for a, b in ((10.2, 6.6), (2.5, 6.6), (-10.7, 5.7)):
        rod(m, "steel", (a, b, DECK), (a, b, CEIL + .01), .05, 12, end="none", tint=BRONZE)


def collar(m, x, y, r):
    """The round hole for the palm: its white lining, and a rim that keeps the rain of the roof out of it."""
    u, out = (np.array([(*p, 0) for p in circle(s, 29, x, y)]) for s in (r, r + .09))
    u, out = (np.append(ring[:-1], ring[:1], 0) for ring in (u, out))
    m.grid("stucco", [u[::-1] + (0, 0, z) for z in (CEIL, ROOF + .12)], tint=WHITE)
    m.grid("stucco", [out + (0, 0, ROOF), out + (0, 0, ROOF + .12), u + (0, 0, ROOF + .12)], tint=WHITE)


def spine(m):
    """The wall of reef stone: blocks with open joints, here and there one that stands out; it goes on above the roof, and the fire is in it."""
    x0, x1, y0, y1 = SPINE
    ring = [((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0))]
    look = dict(long=.95, high=.42, stuff="stone", tint="#e9d9b8", bond=.37, proud=.14, out=.03, gap=.008, vary=.07, back="#6b6355")
    for a, b in ring:
        with m.along(a, b):
            long = math.dist(a, b)
            fire = [(3.7, .62, 5.7, 1.14)] if a[0] == b[0] == x0 else []
            cladding(m, long, FLOOR - .2, CEIL, fire, **look), cladding(m, long, ROOF, ROOF + .84, **look)
            if fire:
                fireplace(m, fire[0])
    z = ROOF + .84
    box(m, "stone", (x0 - .06, y0 - .06, z), (x1 + .06, y1 + .06, z + .06), bevel=.01, tint="#d9d0bd")


def fireplace(m, hole):
    """A long low slot with a line of flames in it."""
    a, b, c, d = hole
    own.jambs(m, (a, b, c, d), -.005, .32, "#2a2724", "lrtb", "iron"), m.quads("iron", [[(a, .32, b), (c, .32, b), (c, .32, d), (a, .32, d)]], tint="#1b1a19")
    box(m, "iron", (a + .15, .1, b), (c - .15, .22, b + .04), bevel=0, tint="#1b1a19")
    box(m, "lamp", (a + .5, .145, b + .034), (c - .5, .175, b + .05), bevel=0, hide="b", tint="#ff9a4a")          # it lights the room a little
    for k in range(17):
        own.flame(m, a + .22 + (c - a - .44) * k / 16, .15 + .02 * (k % 2), b + .035, m.rnd(.14, .3), m.rnd(0, 90))


# the way up and the room on the roof --------------------------------------------------------------------------

def stair(m, n=23):
    """Slabs of white stone that stand out of a low wall, up the right side of the house to the roof, a handrail of bronze along them."""
    y0, y1, x0, x1 = 4., -8.7, HALF + .1, 11.85
    going, high = (y0 - y1) / n, ROOF / n
    for k in range(n):
        y, z = y0 - going * k, high * (k + 1)
        box(m, "concrete", (x0, y - going - .03, z - .09), (x1, y, z), bevel=.008, tint="#e6e2d8", vary=.02)
    beam(m, "stucco", (11.15, y0 + .1, -.16), (11.15, y1 - .0, ROOF - .28), .16, .24, bevel=.006, cut=3., tint=WHITE)
    box(m, "stucco", (x0 - .0, BACK + .1, ROOF - .2), (x1, y1 - .002, ROOF), bevel=.01, tint=WHITE), box(m, "stucco", (11.0, BACK + .15, -.3), (11.3, y1 - .3, ROOF - .2), bevel=.01, hide="tb", tint=WHITE)
    top = [(x1 - .05, y0 - going * (k + .5), high * (k + 1)) for k in range(0, n, 2)]
    for p in top:
        rod(m, "steel", p, np.add(p, (0, 0, .98)), .012, 6, end="none", tint=BRONZE)
    beam(m, "steel", np.add(top[0], (0, .2, .95)), np.add(top[-1], (0, -.2, 1.05)), .05, .03, bevel=.004, cut=4., tint=BRONZE)
    for lift in (.3, .52, .74):
        rod(m, "steel", np.add(top[0], (0, 0, lift)), np.add(top[-1], (0, 0, lift)), .005, 4, tint="silver")


def upper(m):
    """A box of dark teak on the roof, all glass towards the sea, under a slab of its own."""
    x0, x1, y0, y1, top = UPPER
    for side, a, b in (("left", (x0, y1), (x0, y0)), ("back", (x0, y0), (x1, y0)), ("right", (x1, y0), (x1, y1))):
        long = math.dist(a, b)
        with m.along(a, b):
            panel(m, "dark", [(0, ROOF), (long, ROOF), (long, top), (0, top)], y=-.014, cut=3.)
            stops = np.arange(0, long, .14)
            blocks(m, "teak", [(s + .008, -.035, ROOF + .05) for s in stops], [(min(s + .132, long), 0, top) for s in stops], "klr", "#b39a7c", .09, grain=True)
        with m.along(b, a):
            own.plain(m, long, ROOF + .06, top, (), "#e9e2d4", skirt=.06)
    with m.along((x1, y1), (x0, y1)), m.at(0, 0, ROOF + .06):
        glassfront(m, x1 - x0, top - ROOF - .06, (2.1, 4.0), [0, 2.1, 4., 5.5, x1 - x0], 2.35, tint=BRONZE, deep=.1, wide=.05)
        with m.at(4., .1):
            glassfront(m, 1.5, 2.35, posts=[0, 1.5], transom=1.1, tint=BRONZE, deep=.05, wide=.05)
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):          # posts in the corners, where the slats of two walls would leave a slit
        s, t = (1 if x == x0 else -1), (1 if y == y0 else -1)
        box(m, "teak", (min(x - .04 * s, x + .03 * s), min(y - .04 * t, y + .03 * t), ROOF), (max(x - .04 * s, x + .03 * s), max(y - .04 * t, y + .03 * t), top + .01), bevel=.004, hide="b", tint="#a58c6e")
    floor(m, "teak", [(x0, y0), (x1, y0), (x1, y1 + .05), (x0, y1 + .05)], ROOF + .06, cut=1.6, tint="#cbb393")
    m.quads("teak", [[(x1, y1 + .05, ROOF), (x0, y1 + .05, ROOF), (x0, y1 + .05, ROOF + .06), (x1, y1 + .05, ROOF + .06)]], tint="#cbb393")
    ring = [(x1 + .5, y0 - .4), (x1 + .5, y1 + 1.0), (x0 - .5, y1 + 1.0), (x0 - .5, y0 - .4)]
    edge(m, ring, top, top + .26)
    level(m, "teak", [(a * .97 - .15, b) for a, b in ring], top + .004, up=False, tint=TEAK), level(m, "membrane", [(a * .99 - .05, b * .995) for a, b in ring], top + .262, tint="#d9d5cb")


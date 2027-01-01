"""The stairs up the back: sixty-two steps, steep as the real ones, between two slopes of stone with a serpent's head at the foot of each, and the rails that the queue is led along."""
import math

import numpy as np

from parts import household_more
from parts.wear import stain
from shop.letters import flat, lay, moved
from shop.solids import beam, box, floor, panel, rod, tube

from .resort_temple_plan import DEEP, GROUND, HALF, OCHRE, PALE, RED, STAIR, STONE, TEAL, TOP

STEPS, FOOT, HEAD, DECK = 62, 16.05, 4.2, .5                           # the stair's foot and head, counted from the middle towards the back; the causeway's height


def stairs(m):
    with m.at(turn=180):                                                # seen from the back, where +y is the way out
        flight(m), sides(m), rails(m), causeway(m), queue(m)


def run(t):
    """The line of the steps' edges: 0 at the foot, 1 at the top."""
    return FOOT + (HEAD - FOOT) * t, DECK + (TOP - DECK) * t


def flight(m):
    t = np.linspace(0, 1, STEPS + 1)
    line = []
    for a, b in zip(t, t[1:]):
        (y0, z0), (_, z1) = run(a), run(b)
        line += [(y0, z0), (y0, z1)]
    line += [run(1)]
    net = np.array([[(x, y, z) for y, z in line] for x in np.linspace(-STAIR, STAIR, 3)])
    m.grid("cement", net, tint="#e0cda6")
    for k in range(0, STEPS, 2):                                        # a strip of yellow on every second edge, worn away in the middle
        y, z = run((k + 1) / STEPS)
        y += (FOOT - HEAD) / STEPS
        for x0, x1 in ((-1.38, -.5), (.45, 1.38)):
            m.quads("paint", [[(x1, y + .004, z - .06), (x0, y + .004, z - .06), (x0, y + .004, z), (x1, y + .004, z)]], tint="#d9b23c")


def sides(m):
    """The slopes either side, and the blocks they are made of."""
    for s in (-1, 1):
        x0, x1 = sorted((s * STAIR, s * (STAIR + .62)))
        (ya, za), (yb, zb) = run(0), run(1)
        top = [(ya + .55, za + .3), (yb + .0, zb + .78)]
        low = [(yb, zb - 3.4), (ya + .55, za - .6)]
        a, b, c, d = top[0], top[1], low[0], low[1]
        for x, way in ((x1, 1), (x0, -1)):
            p = [(x, *a), (x, *b), (x, *c), (x, *d)]
            m.put("ashlar", p, [(0, 1, 2), (0, 2, 3)] if way > 0 else [(0, 2, 1), (0, 3, 2)], tint=STONE)
        m.quads("smooth", [[(x1, *a), (x0, *a), (x0, *b), (x1, *b)], [(x0, *d), (x0, *a), (x1, *a), (x1, *d)], [(x1, *b), (x0, *b), (x0, *c), (x1, *c)]], tint=PALE)
        slope = np.subtract(b, a) / math.dist(a, b)
        for k in range(21):                                             # the serpent's back: bands of paint and stone, all the way up
            y, z = np.add(a, slope * (1.1 + k * .96))
            half = .36 if k % 3 == 0 else .25
            beam(m, "smooth", (x0 + .31, y - slope[0] * half, z - slope[1] * half + .0), (x0 + .31, y + slope[0] * half, z + slope[1] * half), .68 if k % 3 == 0 else .4, .14, up=(0, slope[1], -slope[0]), bevel=.03, tint=(TEAL, OCHRE, RED)[k % 3])


def rails(m):
    """Steel rails, bent by eleven summers of people who changed their minds halfway."""
    for x in (-1.2, 0, 1.2):
        line = [(x + m.rnd(-.03, .03), run(t)[0] + .1, run(t)[1] + 1.) for t in np.linspace(.0, 1., 13)]
        tube(m, "chrome", [(x, FOOT + 1., DECK + 1.0)] + line + [(x, HEAD - .7, TOP + 1.)], .026, 6)
        rod(m, "steel", (x, FOOT + .97, DECK), (x, FOOT + .97, DECK + 1.), .02, 5, end="none", tint="silver")
        for t in np.linspace(.02, .98, 15):
            y, z = run(t)
            rod(m, "steel", (x, y + .05, z), (x, y + .1, z + 1.), .02, 5, end="none", tint="silver")


def causeway(m):
    """A dam through the lagoon to the foot of the stairs."""
    half, a, b = 1.95, FOOT - .6, HALF - .3
    floor(m, "paving", [(-half, a), (half, a), (half, b), (-half, b)], DECK, cut=1.5, tint="#d9c7a3")
    for p, q in (((half, a), (half, b)), ((half, b), (-half, b)), ((-half, b), (-half, a))):
        with m.along(p, q):
            long = math.dist(p, q)
            panel(m, "ashlar", [(0, 0), (long, 0), (long, DECK), (0, DECK)], cut=2., tint=DEEP)
    box(m, "ashlar", (-half, b - .05, GROUND), (half, HALF, GROUND + .13), bevel=.01, hide="b", tint=PALE)
    for _ in range(6):
        stain(m, m.pick(("blot", "moss", "mud")), m.rnd(-1.4, 1.4), m.rnd(a + .8, b - .6), 1.2, .8, .5, DECK + .003, flat=True)


def queue(m):
    """Forty minutes from here; a board that says who may; a post with a clock; sandals of people who went down and never came back for them."""
    for x in (-.65, .65):
        for y0, y1 in ((FOOT + 1.1, 21.9),):
            for h in (.55, 1.):
                rod(m, "steel", (x, y0, DECK + h), (x, y1, DECK + h), .024, 6, tint="silver")
            for y in np.linspace(y0, y1, 5):
                rod(m, "steel", (x, y, DECK), (x, y, DECK + 1.), .024, 6, end="none", tint="silver")
    with m.at(1.72, 21.4, DECK, turn=0):                                # how tall one has to be
        rod(m, "iron", (0, 0, 0), (0, 0, 2.5), .04, 6, tint="charcoal")
    with m.along((2.45, 21.95), (1.05, 21.95)):
        box(m, "gloss", (.02, .0, DECK + 1.42), (1.38, .05, DECK + 2.5), bevel=.01, tint="#f3e2b4")
        words = ((2.28, "YOU MUST BE", .13), (2.05, "THIS TALL", .2), (1.82, "TO SUE US", .2), (1.6, "gracias", .13))
        flat(m, "paint", [("#8f2320", moved(lay(text, "heavy" if k < 3 else "script", high, fit=(1.15, high)), .7, DECK + z)) for k, (z, text, high) in enumerate(words)], -.006)
        box(m, "gloss", (.1, -.5, DECK + 1.32), (1.3, 0, DECK + 1.38), bevel=.01, tint=RED)
    for k in range(9):
        household_more.sandals(m, m.rnd(-1.8, -.95), m.rnd(FOOT + .9, 20.5), DECK + .002, m.rnd(0, 360), m.pick(("teal", "coral", "#e8b52e", "navy", "white")))

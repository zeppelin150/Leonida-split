"""The goods lift between the Dry Storage Company and the room under it. Both places draw the same one: a plate of patterned steel between four yellow posts, wire on
the two sides that stand in the corner, and a folding gate that somebody has pushed open for good.
"""
import numpy as np

from parts import lamps, signs_more
from parts.modern import bars
from parts.steel import bar
from shop.solids import box, lathe, rod, tube


YELLOW, STEEL = "#d9a521", "#5c6468"
HALF = 1.6


def lift(m, x, y, high):
    """The cage with its middle at x, y on the floor, open to the front and to the right; high is where its posts end."""
    with m.at(x, y):
        plate(m), posts(m, high), wire(m, high), head(m, high), gate(m), control(m), lamp(m, high)


def plate(m):
    """What one stands on, its edge striped."""
    a = HALF - .09
    m.quads("tread", [[(-a, -a, .1), (a, -a, .1), (a, a, .1), (-a, a, .1)]], tint="#8f979b")
    for side in range(4):
        with m.at(0, 0, 0, turn=90 * side):
            steps = np.linspace(-a, a, 15)
            for k, (p, q) in enumerate(zip(steps, steps[1:])):
                m.quads("paint", [[(p, -a, 0), (q, -a, 0), (q, -a, .1), (p, -a, .1)]], tint=YELLOW if k % 2 else "#1d1e1f")


def posts(m, high):
    for a in (-HALF, HALF):
        for b in (-HALF, HALF):
            bar(m, (a, b, 0), (a, b, high), "box", .14, .14, tint=YELLOW)
            for z in (.35, .75, 1.15):
                box(m, "paint", (a - .0745, b - .0745, z), (a + .0745, b + .0745, z + .16), bevel=0, tint="#1d1e1f")
            box(m, "steel", (a - .14, b - .14, 0), (a + .14, b + .14, .02), bevel=0, hide="b", tint=STEEL)


def wire(m, high):
    """Mesh in frames on the two sides towards the walls."""
    a, top = HALF - .08, high - .55
    for p, q in (((a, -HALF), (-a, -HALF)), ((-HALF, -a), (-HALF, a))):
        with m.along(p, q):
            long = 2 * a
            bars(m, "steel", [(0, .14, long, .19), (0, top - .05, long, top), (0, 1.1, long, 1.14), (long / 2 - .02, .19, long / 2 + .02, 1.1), (long / 2 - .02, 1.14, long / 2 + .02, top - .05)], -.02, .02, back=True, tint=YELLOW)
            m.both("mesh", [[(0, 0, .19), (long, 0, .19)], [(0, 0, top - .05), (long, 0, top - .05)]], tint="#8b9294")


def head(m, high):
    """The beams over it, its drum, its motor and the four ropes it hangs on."""
    for s in (-1, 1):
        bar(m, (-HALF, s * HALF, high - .1), (HALF, s * HALF, high - .1), "i", .2, .1, tint=YELLOW), bar(m, (s * HALF, -HALF + .055, high - .1), (s * HALF, HALF - .055, high - .1), "i", .19, .1, tint=YELLOW)
    bar(m, (-HALF, -.3, high - .12), (HALF, -.3, high - .12), "i", .16, .1, tint=STEEL), bar(m, (-HALF, .3, high - .12), (HALF, .3, high - .12), "i", .16, .1, tint=STEEL)
    with m.at(0, 0, high - .3):
        with m.facing((-.4, 0, 0), (0, 1, 0), (0, 0, 1)):
            lathe(m, "steel", [(0, 0), (.15, 0), (.15, .03), (.11, .04), (.11, .36), (.15, .37), (.15, .4), (0, .4)], seg=14, tint=STEEL)
        box(m, "paint", (.1, -.17, -.16), (.62, .17, .16), bevel=.02, tint="#2f6f5f")
    for a in (-1.35, 1.35):
        for b in (-1.35, 1.35):
            rod(m, "steel", (a, b, .1), (a * .25, b * .1, high - .22), .008, 5, end="none", tint="#3b4043")
    for a in (-1.35, 1.35):
        for b in (-1.35, 1.35):
            box(m, "steel", (a - .07, b - .07, .1), (a + .07, b + .07, .18), bevel=0, hide="b", tint=YELLOW)


def lamp(m, high):
    """A caged lamp under the beam, so that one sees what one is loading."""
    with m.along((.5, -HALF + .055), (-.5, -HALF + .055)):
        lamps.bulkhead(m, .5, 0, high - .32, .11)


def gate(m):
    """A folding gate of flat bars, pushed together against the left post of the front."""
    for k in range(7):
        x = -HALF + .13 + .065 * k
        box(m, "steel", (x - .008, HALF - .02, .16), (x + .008, HALF + .02, 2.1), bevel=0, tint=STEEL)
        if k:
            for z in (.3, .8, 1.3, 1.8):
                rod(m, "steel", (x - .065, HALF + .024, z), (x, HALF + .024, z + .22), .006, 4, tint="#9aa1a4"), rod(m, "steel", (x - .065, HALF + .032, z + .22), (x, HALF + .032, z), .006, 4, tint="#9aa1a4")


def control(m):
    """Three buttons in a box on a cable, and what one may not do."""
    tube(m, "rubber", [(1.45, -1.45, 2.9), (1.44, -1.44, 2.2), (1.42, -1.43, 1.45)], .012, 6, tint="black")
    with m.at(1.42, -1.43, 1.1):
        box(m, "plastic", (-.05, -.04, 0), (.05, .04, .36), bevel=.012, tint=YELLOW)
        for k, paint in enumerate(("#b3261e", "#1d1e1f", "#1f8a4c")):
            rod(m, "plastic", (0, .03, .08 + .1 * k), (0, .055, .08 + .1 * k), .024, 10, tint=paint)
    with m.along((HALF, HALF + .075), (-HALF, HALF + .075)):
        signs_more.notice(m, "danger", .0, 1.7, .26, "plate", rust=.2)

"""The dome over the tables, glass between ribs of gilt iron on a drum of sand, and what a roof as large as a field has to carry besides."""
import math

import numpy as np

from parts import machines, rooftop as top
from parts.wear import stain
from shop.solids import beam, box, floor, lathe, panel, rod

from .resort_casino_plan import BACK, DOME, FRONT, GOLD, ROOF, SAND, TRIM
from .resort_kit import bulbs, glass_dome, merlons, round_net, spot

X, Y, R = DOME
DRUM = 12.9


def dome(m):
    n = 56
    m.grid("stucco", round_net([(R, ROOF - .02), (R, 10.6), (R, DRUM)], n, x=X, y=Y), tint=SAND)
    lathe(m, "smooth", [(R, -.5), (R + .2, -.42), (R + .34, -.1), (R + .34, 0), (R - .9, 0)], X, Y, DRUM, n, tint=TRIM)
    lathe(m, "coral", [(R + .12, 0), (R + .12, .55), (R, .7)], X, Y, ROOF, n, tint="#d9c196")
    for k in range(28):
        turn = 360 * (k + .5) / 28
        x, y = spot(R, turn, X, Y)
        with m.at(x, y, ROOF, turn=turn + 90):                          # a wall's own frame, outside is -y
            oculus(m, k)
    points = [(*spot(R + .35, t, X, Y), DRUM - .05) for t in np.arange(0, 360, 2.25)]
    bulbs(m, points, [(*spot(1, t), 0) for t in np.arange(0, 360, 2.25)], .09, ("#ffe6ad", "#ffb44a"), back=True)          # from the merlons one sees them from behind
    merlons(m, R + .3, DRUM, 42, 1.25, .62, .55, X, Y, tint=SAND, first=4)
    glass_dome(m, R - .75, 9.9, DRUM + .02, X, Y, ribs=28, rings=6, sides=56, glass=("#157a78", "#2a9a93", "#d8962f", "#157a78", "#2a9a93", "#d8962f"), fade=.8, rib=.13, knob=False, inner="#d08a34")
    floor(m, "tar", [spot(R - .6, t, X, Y) for t in range(0, 360, 12)], DRUM + .004, cut=9., tint="#4a4038")
    crown(m)


def oculus(m, k):
    """Round lights in the drum, a shell over every other one."""
    a = np.radians(np.linspace(0, 360, 17))[:-1]
    ring = lambda r, y: [(r * math.cos(v), y, 2.05 + r * math.sin(v)) for v in a]
    panel(m, "led", [(p[0], p[2]) for p in ring(.78, 0)], y=-.06, cut=9., tint="#c98430" if k % 3 else "#7a4a1e")
    outer, inner = np.array(ring(1.02, -.05)), np.array(ring(.78, -.18))
    close = lambda q: np.vstack([q, q[:1]])
    m.grid("brass", np.array([close(outer), close(inner)]), tint=GOLD), m.grid("brass", np.array([close(inner), close(np.array(ring(.78, -.05)))]), tint=GOLD)
    for s in (0, 90):
        with m.at(0, -.1, 2.05, lean=s):
            box(m, "brass", (-.04, -.03, -.78), (.04, .03, .78), bevel=0, hide="tbf", tint=GOLD)
    stain(m, "drip", 0, 1.0, 1.2, .8, .5, -.03)


def crown(m):
    """What stands on the dome: a lantern of glass, and over it the gilt sun that turns with the wind."""
    z = DRUM + 9.75
    lathe(m, "brass", [(0, -.25), (2.5, -.25), (2.6, .05), (2.3, .2), (1.75, .25), (1.75, .5), (1.4, .5)], X, Y, z, 20, tint=GOLD)
    m.grid("led", round_net([(1.45, z + .45), (1.45, z + 1.9)], 16, x=X, y=Y), tint="#ffc868")
    for t in range(0, 360, 36):
        x, y = spot(1.62, t, X, Y)
        rod(m, "brass", (x, y, z + .4), (x, y, z + 1.95), .09, 6, end="none", tint=GOLD)
    lathe(m, "brass", [(0, 1.9), (1.9, 1.9), (1.95, 2.05), (1.4, 2.4), (.5, 2.75), (.2, 3.), (.12, 3.4), (.2, 3.55), (.12, 3.7)], X, Y, z, 20, tint=GOLD)
    with m.at(X, Y, z + 4.55):
        for k in range(12):
            with m.at(0, 0, 0, lean=30 * k):
                beam(m, "brass", (0, 0, .45), (0, 0, 1.15 if k % 2 else .9), .16, .07, taper=.1, bevel=0, tint=GOLD)
        lathe(m, "brass", [(0, -.52), (.3, -.42), (.5, -.1), (.5, .1), (.3, .42), (0, .52)], seg=14, limit=70, tint=GOLD)


# the roof -------------------------------------------------------------------------------------------------------------------------

def rooftop(m):
    """Coolers, ducts, the staff's hatch with a chair beside it, and letters nobody took down."""
    for x, y, turn in ((23.6, 9.4, 0), (23.6, 5.6, 0), (27.4, -12.8, 90), (23.8, -12.8, 90), (-24.6, -14, 90), (-28.2, -14., 90)):
        with m.at(x, y, ROOF, turn=turn):
            top.packaged(m, 2.9, 1.9, 1.6)
    ducts(m)
    for x, y in ((-24, 2), (-26.2, -2), (28, 2.), (-21.6, 12.2), (21.6, 14.5)):
        with m.at(x, y, ROOF):
            m.pick((top.stack, top.turbine))(m, on="tar")
    with m.at(-29.4, -5.5, ROOF):
        top.hatch(m, 1., 1., ajar=35)
    with m.at(29.5, -4.5, ROOF):
        top.solar(m, 2, 4, on="tar")
    machines.big_dish(m, 21.5, -20.5, ROOF, 205, 1.3)
    for _ in range(16):
        side = m.pick((-1, 1))
        x, y = side * m.rnd(21, 32), m.rnd(BACK + 2, FRONT - 2)
        stain(m, m.pick(("blot", "moss", "mud")), x, y, m.rnd(1.5, 4), m.rnd(1, 2.4), m.rnd(.3, .6), ROOF + .004, flat=True)
    paths(m)
    for x, y in ((25.5, 1.), (-30.5, 6.), (-22.5, -20.5), (19.5, 15.8)):
        top.puddle(m, x, y, ROOF, m.rnd(1.6, 2.6), m.rnd(1, 1.6))


def paths(m):
    """Slabs from the hatch to everything that breaks, patches where the felt has been mended."""
    lines = (((-29.4, -6.4), (-29.4, -18.6), (-20.4, -18.6)), ((-29.4, -4.4), (-29.4, 8.8), (-23., 8.8)), ((-20.4, -18.6), (21., -18.6), (21., -14.9)), ((26., -15.5), (30.6, -15.5), (30.6, 7.5), (25.4, 7.5)))
    for line in lines:
        for leg, ((x0, y0), (x1, y1)) in enumerate(zip(line, line[1:])):
            n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 1.25))
            for t in (np.arange(n) + .5) / n:
                with m.at(x0 + (x1 - x0) * t + m.rnd(-.04, .04), y0 + (y1 - y0) * t, ROOF, turn=math.degrees(math.atan2(y1 - y0, x1 - x0)) + m.rnd(-2, 2)):
                    box(m, "concrete", (-.56, -.4, 0), (.56, .4, .035 + .006 * leg), bevel=0, hide="b", tint="#b3ada0", vary=.08)
    for x, y, w, d in ((-27, 12.6, 3.2, 2.1), (25.2, 13., 4., 2.4), (-22.4, -8.2, 2., 3.), (24.5, -7., 2.6, 1.8), (-8., -23.2, 5., 1.6), (9.5, -22.9, 2.4, 2.4), (-20.6, 5.4, 1.6, 2.)):
        box(m, "membrane", (x - w / 2, y - d / 2, ROOF), (x + w / 2, y + d / 2, ROOF + .012), bevel=0, hide="b", cut=2., tint=m.pick(("#b4ae9f", "#f0ece2", "#c6bda8")))


def ducts(m):
    """Square ducts from the coolers to the drum."""
    for x0, y0, x1, y1 in ((22.1, 7.4, 17.2, 7.4), (22., -15.2, 15.2, -15.2), (-23.2, -12., -17.2, -12.)):
        a, b = sorted((x0, x1))
        box(m, "seam", (a, y0 - .45, ROOF + .5), (b, y0 + .45, ROOF + 1.25), bevel=.01, cut=2., tint="#a9aba6")
        for x in np.arange(a + .6, b, 1.6):
            box(m, "seam", (x - .03, y0 - .5, ROOF + .0), (x + .03, y0 + .5, ROOF + 1.3), bevel=0, tint="#8c8e8a")

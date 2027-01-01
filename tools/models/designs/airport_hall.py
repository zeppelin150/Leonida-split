"""The hall of the terminal: two walls of glass between white columns, and one long curved roof on trusses that run on outside as the arms of its eaves."""
import math

import numpy as np

from parts import lamps, smart, steel
from parts.wear import band
from shop.letters import lay, moved, raised
from shop.solids import beam, box, floor, lathe, rod

from .airport_plan import BACK, BAYS, CORAL, DOORS, FLOOR, FRONT, GLASS, HALL, LOW, SPRING, SUN, TEAL, WHITE, WIDE, members, outward, vault, words

HEAD, MID = 3.24, 5.9                        # over the doors; the rail half way up
CLEAR = "#8fb0aa"


def hall(m):
    ground(m)
    for y in (GLASS, -GLASS):
        with outward(m, y):
            glass_wall(m, y > 0)
    columns(m)
    roof(m)
    under_roof(m)
    eaves(m)
    for x in DOORS:
        way_in(m, x, x == 0)
    gates(m)
    name(m)


def ground(m):
    """The slab the whole building stands on, its edge a step to the pavement, and the hall's floor of pale cement with coral and teal laid into it."""
    lo, hi = (-43., -13.), (43., 13.)
    for a, b in ((lo, (43., -GLASS)), ((-43., GLASS), hi)):
        for x in np.arange(a[0], b[0], 3.44):
            floor(m, "paving", [(x + .006, a[1]), (x + 3.434, a[1]), (x + 3.434, b[1]), (x + .006, b[1])], FLOOR - .004 * (abs(x + 1.7) > HALL + 1), cut=1.7, tint="#d6cdbd", vary=.03)
    for s in (-1, 1):
        floor(m, "concrete", [(s * 42.5 - .5, -GLASS), (s * 42.5 + .5, -GLASS), (s * 42.5 + .5, GLASS), (s * 42.5 - .5, GLASS)], FLOOR, cut=2.4, tint="#b9b2a4")
    q = [(-43, -13), (43, -13), (43, 13), (-43, 13)]
    for a, b in zip(q, q[1:] + q[:1]):
        with m.along(a, b):
            long = math.dist(a, b)
            gap = .202 if long < 50 else 0          # the short sides end at the long ones
            box(m, "concrete", (gap, .0, -.6), (long - gap, .2, FLOOR + .004), bevel=0, cut=3, hide="bf", tint="#b5ad9e")
            band(m, "splash", 0, long, -.02, .14, .6)
    floor(m, "smooth", [(-HALL, -GLASS), (HALL, -GLASS), (HALL, GLASS), (-HALL, GLASS)], FLOOR + .006, cut=2.2, tint="#f3eadb", vary=.03)
    for x in BAYS[1:-1]:
        m.quads("smooth", [[(x - .09, -GLASS + .1, FLOOR + .0085), (x + .09, -GLASS + .1, FLOOR + .0085), (x + .09, GLASS - .1, FLOOR + .0085), (x - .09, GLASS - .1, FLOOR + .0085)]], tint=CORAL)
    for y in np.linspace(-GLASS, GLASS, 8)[1:-1]:
        m.quads("smooth", [[(-HALL + .1, y - .03, FLOOR + .011), (HALL - .1, y - .03, FLOOR + .011), (HALL - .1, y + .03, FLOOR + .011), (-HALL + .1, y + .03, FLOOR + .011)]], tint=TEAL)


def door_bay(x, half=1.36):
    """Whether a pane at x below the door head belongs to a way in."""
    return any(abs(x - d) < half for d in DOORS)


def glass_wall(m, front):
    """Two panes to a bay, rails at three heights, and above the last the glass goes up to the curve of the roof. The frame x runs the other way on the front."""
    xs = np.linspace(-HALL, HALL, 25)
    members(m, "gloss", [post(k, x, front) for k, x in enumerate(xs)], -.07, .07, "tb", tint=WHITE)
    for z in (HEAD, MID, LOW + .6):
        members(m, "gloss", [(a, z - .04, b, z + .04) for a, b in zip(xs[::2], xs[2::2])], -.055, .055, "lr", tint=WHITE)
    low = [(a, b) for a, b in zip(xs, xs[1:]) if not (front and door_bay((a + b) / 2))]
    members(m, "gloss", [(a, FLOOR, b, FLOOR + .2) for a, b in low], -.05, .05, "lrb", tint="#4a5557")
    panes = [[(a, 0, FLOOR + .2), (b, 0, FLOOR + .2), (b, 0, HEAD), (a, 0, HEAD)] for a, b in low]
    smart.sheet(m, panes + above_doors(xs), CLEAR, .2)


def post(k, x, front):
    """Every second one is thin; over a way in they end at the door's head."""
    wide = .032 if k % 2 else .05
    return x - wide, HEAD if front and door_bay(x, 1.3) else FLOOR, x + wide, vault(x) - .02


def above_doors(xs):
    """The panes over the height of the doors: two rows, and a third cut to the curve."""
    return [[(a, 0, z0), (b, 0, z0), (b, 0, z1 or vault(b)), (a, 0, z1 or vault(a))] for a, b in zip(xs, xs[1:]) for z0, z1 in ((HEAD, MID), (MID, LOW + .6), (LOW + .6, 0))]


def columns(m):
    """A white pipe at every bay, outside the glass, with a shoe of steel and a collar where the arms of the roof set off."""
    for s in (-1, 1):
        for x in BAYS:
            if s > 0 and x == 0:
                continue
            y, top = s * (GLASS + .32), vault(x) - .55
            lathe(m, "seam", [(.24, FLOOR), (.24, FLOOR + .03), (.15, FLOOR + .05), (.14, FLOOR + .3), (.14, top)], x, y, seg=12, limit=40, tint=WHITE)
            lathe(m, "seam", [(.155, FLOOR + .045), (.146, FLOOR + .3), (.146, FLOOR + .75), (.139, FLOOR + .752)], x, y, seg=12, tint=TEAL)
            beam(m, "gloss", (x, y, top + .04), (x, s * GLASS, top + .04), .084, .16, tint=WHITE, end="none")


def roof(m):
    """White sheet with standing seams that run over the vault from side to side."""
    n = 26
    xs = np.linspace(-WIDE, WIDE, n + 1)
    top = np.array([(x, vault(x) + .35) for x in xs])
    ys = np.linspace(BACK, FRONT, 12)
    way = np.gradient(top, axis=0)
    nrm = np.stack([-way[:, 1], 0 * xs, way[:, 0]], -1) / np.linalg.norm(way, axis=1)[:, None]
    for k, (y0, y1) in enumerate(zip(ys, ys[1:])):
        net = np.array([[(x, y, z) for x, z in top] for y in (y0, y1)])
        m.grid("seam", net, np.broadcast_to(nrm, net.shape), np.stack(np.broadcast_arrays(np.arange(n + 1) * 1.72, np.array([[y0], [y1]])), -1), tint="#dcdad0", vary=.035)
    for y in np.arange(BACK + .3, FRONT, .74):
        for a, b, na, nb in zip(top, top[1:], nrm, nrm[1:]):
            p, q, u = np.array([a[0], y, a[1]]), np.array([b[0], y, b[1]]), np.array([0, .018, 0])
            pu, qu = p + na * .05, q + nb * .05
            m.quads("seam", [[p - u, q - u, qu, pu], [q + u, p + u, pu, qu]], tint="#d2d0c6")
    for x in (-WIDE * .62, -WIDE * .2, WIDE * .2, WIDE * .62):          # a line of vents along the height of it
        with m.at(x, -1., vault(x) + .33, lean=-math.degrees(math.atan2(vault(x + .1) - vault(x - .1), .2))):
            box(m, "gloss", (-.5, -4.5, 0), (.5, 4.5, .42), bevel=.03, cut=2, tint="#cfcdc3")
            box(m, "gloss", (-.68, -4.7, .42), (.68, 4.7, .5), bevel=.02, cut=2, tint=WHITE)
            for s in (-1, 1):
                m.quads("dark", [[(s * .504, -4.4 * s, .1), (s * .504, 4.4 * s, .1), (s * .504, 4.4 * s, .34), (s * .504, -4.4 * s, .34)]], tint="#4a4d4c")


def under_roof(m):
    """Boards in the pale blue that keeps the swallows from building, purlins, and a truss from every column to the one across."""
    n = 26
    xs = np.linspace(-WIDE, WIDE, n + 1)
    for y0, y1 in zip(np.linspace(BACK, FRONT, 9), np.linspace(BACK, FRONT, 9)[1:]):
        net = np.array([[(x, y, vault(x)) for x in xs] for y in (y1, y0)])
        m.grid("smooth", net, tint="#e4f0ec", vary=.02)
    for x in xs[1:-1:2]:
        beam(m, "gloss", (x, BACK + .2, vault(x) - .07), (x, FRONT - .2, vault(x) - .07), .09, .14, bevel=0, cut=8, end="none", hide="t", tint=WHITE)
        m.quads("gloss", [[(x + s * .045, y, vault(x) - .14), (x - s * .045, y, vault(x) - .14), (x - s * .045, y, vault(x)), (x + s * .045, y, vault(x))] for s, y in ((-1, BACK + .2), (1, FRONT - .2))], tint=WHITE)
    for x in BAYS:
        h = vault(x) - .16
        steel.truss(m, (x, -GLASS - .3, h), (x, GLASS + .3, h), .95, 9, "warren", "pipe", .12, .065, WHITE, "gloss", plates=False)
        for s, far in ((1, FRONT - .25), (-1, -BACK - .25)):
            m.quads("gloss", arm(x, s * (GLASS + .3), s * far, h), tint=WHITE)


def arm(x, y0, y1, z, t=.05):
    """A cantilever that gets thinner towards the eave: a plate on edge with a flange under it."""
    a, b = (x, y0, z - .9), (x, y1, z - .16)
    up, out = np.array([0, 0, 1.]), np.array([t, 0, 0])
    a, b, c, d = np.array(a), np.array(b), np.array([x, y1, z + .08]), np.array([x, y0, z + .08])
    f = np.array([.11, 0, 0])
    q = [[a + out, b + out, c + out, d + out], [b - out, a - out, d - out, c - out], [a - f, b - f, b + f, a + f], [a + f + up * .03, b + f + up * .03, b - f + up * .03, a - f + up * .03],
         [a + f, b + f, b + f + up * .03, a + f + up * .03], [b + f, b - f, b - f + up * .03, b + f + up * .03], [b + out, b - out, c - out, c + out], [b - f, a - f, a - f + up * .03, b - f + up * .03]]
    return q if y1 > y0 else [k[::-1] for k in q]


def edge_ends(m, y, s, inner):
    """Plates over the ends of the white edge and of its coral line, which stand out past the gutters. inner: where its first piece ends."""
    for side in (-1, 1):
        x = side * WIDE
        along = np.array([-side * inner - x, 0, vault(inner) - vault(x)])          # inner is on the left; the right is the same mirrored
        u = np.array([along[2] * side, 0, -along[0] * side]) / np.linalg.norm(along)
        for out, up, wide, high, tint in ((0, .17, .06, .23, WHITE), (s * .065, .27, .01, .05, CORAL)):
            at = np.array([x, y + out, vault(x) + up])
            q = [at + (0, a * wide, 0) + u * b * high for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            m.quads("gloss", [q[::side]], tint=tint)


def eaves(m):
    """The roof's edge: white round the curve in front and behind with a coral line, a gutter along the low sides."""
    xs = np.linspace(-WIDE, WIDE, 27)
    for y, s in ((FRONT, 1), (BACK, -1)):
        line = [(x, y, vault(x) + .17) for x in (xs if s < 0 else xs[::-1])]
        for a, b in zip(line, line[1:]):
            beam(m, "gloss", a, b, .12, .46, bevel=0, cut=9, end="none", tint=WHITE, vary=.01)
            beam(m, "gloss", (a[0], y + s * .065, a[2] + .1), (b[0], y + s * .065, b[2] + .1), .02, .1, bevel=0, cut=9, end="none", tint=CORAL, vary=.02)
        edge_ends(m, y, s, xs[1])
    for s in (-1, 1):
        x = s * (WIDE + .07)
        box(m, "seam", (x - .12, BACK, SPRING - .03), (x + .1, FRONT, SPRING + .42), bevel=.02, cut=3, tint="#d6d3c8")
        for y in (-9., 9.):
            beam(m, "seam", (x, y, SPRING + .05), (x, y, LOW + .25), .12, .1, (0, 1, 0), 0, tint="#d6d3c8")


def way_in(m, x, stands_open):
    """A white portal that comes forward from the glass, with two leaves that slide; the middle one has stuck open since the hurricane and is held by a chock."""
    y = GLASS
    with outward(m, y, x):
        for s in (-1, 1):
            box(m, "seam", (s * 1.62 - .13, -.5, FLOOR), (s * 1.62 + .13, .12, HEAD - .05), bevel=.015, hide="b", tint=TEAL)
            members(m, "gloss", [(min(s * 1.36, s * 1.5), FLOOR, max(s * 1.36, s * 1.5), HEAD)], -.06, .06, "tb", tint=WHITE)
        box(m, "seam", (-1.75, -.565, HEAD - .1), (1.75, .125, HEAD + .36), bevel=.015, tint=TEAL)
        words(m, ("SALIDAS", "LLEGADAS", "SALIDAS")[DOORS.index(x)], "block", (1.9, .24), 0, HEAD + .12, "#f2ecd9", -.57)
        gap = 1.15 if stands_open else 0.
        for s in (-1, 1):
            leaf(m, s * (.69 + gap * .58), 1.34, HEAD - .12, s, .04 if stands_open else 0)
        lamps.downlights(m, [(-.9, -.3, HEAD - .1), (.9, -.3, HEAD - .1)], lights=stands_open)
        if stands_open:
            box(m, "rubber", (.95, -.16, FLOOR), (1.2, -.04, FLOOR + .07), bevel=.01, tint="#2b2b2c")
        box(m, "rubber", (-1.3, -1.35, FLOOR), (1.3, -.14, FLOOR + .014), bevel=.004, hide="b", tint="#54544f")


def leaf(m, x, w, top, s, back):
    """A sliding leaf: a thin frame, clear glass with a band of dots at the height of the eyes, a bar to push."""
    y = .02 + back
    a, b = x - w / 2, x + w / 2
    members(m, "steel", [(a, FLOOR + .01, a + .06, top), (b - .06, FLOOR + .01, b, top), (a + .06, FLOOR + .01, b - .06, FLOOR + .12), (a + .06, top - .08, b - .06, top)], y - .025, y + .025, tint="silver")
    smart.sheet(m, [(a, y, FLOOR), (b, y, FLOOR), (b, y, top), (a, y, top)], CLEAR, .2)
    members(m, "steel", [(a + .06, 1.18, b - .06, 1.24)], y - .05, y - .03, tint="silver")
    dots = [(a + .12 + k * .115, 1.62, a + .17 + k * .115, 1.67) for k in range(10)]
    for d, way in ((-.004, 1), (-.0037, -1)):          # both on one side of the glass, or one looks past the one at the back of the other
        m.quads("plastic", [[(p, y + d, q), (r, y + d, q), (r, y + d, t), (p, y + d, t)][::way] for p, q, r, t in dots], tint="#e9e5da")


def gates(m):
    """On the apron side four numbered doors of steel and glass in the foot of the wall."""
    for k, x in enumerate((-12.08, -4.03, 4.03, 12.08)):
        with outward(m, -GLASS, x):
            for s in (-1, 1):
                members(m, "gloss", [(min(s * .8, s * .9), FLOOR, max(s * .8, s * .9), HEAD)], -.1, .1, "b", tint=TEAL)
            members(m, "gloss", [(-.9, 2.5, .9, HEAD)], -.12, .1, tint=TEAL)
            words(m, f"PUERTA {k + 1}", "block", (1.3, .26), 0, 2.87, "#f2ecd9", -.125)
            members(m, "steel", [(-.03, FLOOR, .03, 2.5), (-.8, 1.05, -.03, 1.15), (.03, 1.05, .8, 1.15)], -.085, -.05, tint="silver")
            lamps.bulkhead(m, 0, -.12, 3.45, plain=True, lights=False, back=TEAL)


def name(m):
    """The name on a board of teal across the front, as wide as the three doors, and below it in English."""
    with outward(m, GLASS):
        box(m, "gloss", (-9, -.84, 6.46), (9, -.56, 8.16), bevel=.02, cut=2, tint=TEAL)
        for z in (6.5, 8.06):
            box(m, "gloss", (-9.02, -.87, z), (9.02, -.82, z + .06), bevel=.01, hide="f", cut=3, tint=SUN)
        raised(m, "led", moved(lay("AEROPUERTO INTERNACIONAL", "block", fit=(15.6, .84), fine=.02), 0, 7.56), .09, -.845, tint="#f2ecd9", edge="#bdb6a2")
        words(m, "INTERNATIONAL AIRPORT", "block", (9.4, .36), 0, 6.85, "#e6c468", -.845)
        for x in np.linspace(-8, 8, 5):
            rod(m, "steel", (x, -.7, 8.16), (x, -.7, vault(x) - .1), .03, 5, end="none", tint=WHITE)
        band(m, "streaks", -8.95, 8.95, 8.05, .7, .5, y=-.843)


"""The steps of the temple: each a sloping foot and over it a frame with signs in it, as the Maya built them, here in sprayed concrete on chicken wire, which shows by now."""
import math

import numpy as np

from parts import gardens, planting
from parts.wear import stain
from shop.letters import flat
from shop.mesh import Model
from shop.solids import box, floor, panel, rod, sweep

from .resort_temple_plan import CUT, DEEP, DIP, GROOVED, HIGH, NOTCH, OCHRE, PALE, RED, STAIR, STONE, TEAL, TIERS, groove

COURSES = ("#bdb48a", "#cbb78c", "#dcc79c", "#cfb78a", "#e2cfa8", "#d4bf95", "#e8d9b8")          # the crust's colour, step by step: green below, bleached above
FOOT = [(.34, 0), (.08, 1.05), (.16, 1.08), (.16, 1.26)]                # out and up: the slope, and the ledge over it
HEAD = [(-.1, 1.3), (-.1, 2.12), (.1, 2.16), (.14, 2.3), (.14, HIGH - .04), (.1, HIGH)]


def body(m):
    kits = [glyph(k) for k in range(6)]
    spots = [[] for _ in kits]
    for k, r in enumerate(TIERS):
        tier(m, k, r)
        for turn in range(0, 360, 90):
            with m.at(turn=turn), m.along((r, r), (-r, r)):
                signs(m, k, r, turn, spots)
    for kit, where in zip(kits, spots):
        for turn, x, r, z in where:
            with m.at(turn=turn), m.along((r, r), (-r, r)):
                m.place(kit, [(x, 0, z)])
    masks(m), weather(m)
    wounds(m)
    green(m)


def tier(m, k, r):
    """One step: its walls in one piece round four corners, or from groove to groove where the slides cut through its edge, and its floor."""
    z = HIGH * k
    shape = [(a, z + b) for a, b in FOOT + HEAD]
    corners = [(r, -r), (r, r), (-r, r), (-r, -r)]
    if k < GROOVED:
        ways = [(corners, True)]
    else:
        n, s = NOTCH, groove(90, k)                                     # left and right both bend towards the front
        ways = [([(-n, r), (-r, r), (-r, s + n)], False), ([(-r, s - n), (-r, -r), (r, -r), (r, s - n)], False), ([(r, s + n), (r, r), (n, r)], False)]
    crust = COURSES[k]
    for path, closed in ways:
        line = [(x, y, 0) for x, y in path]
        foot, head = shape[:4], shape[3:]
        sweep(m, "ashlar", foot[:2], line, closed=bool(closed), ring_closed=False, cut=1.6, limit=20, tint=crust)
        sweep(m, "smooth", foot[1:] + head[:1], line, closed=bool(closed), ring_closed=False, cut=3., limit=20, tint=PALE)
        sweep(m, "ashlar", head[:2], line, closed=bool(closed), ring_closed=False, cut=1.6, limit=20, tint=DEEP)
        sweep(m, "smooth", head[1:], line, closed=bool(closed), ring_closed=False, cut=3., limit=20, tint=PALE)
        sweep(m, "led", [(.07, z + 2.115), (.135, z + 2.115), (.135, z + 2.15), (.07, z + 2.15)], line, closed=bool(closed), caps=False, cut=9., limit=20, tint="#ffb04a")
    top = z + HIGH
    inner = TIERS[k + 1] - .4 if k < 6 else 0
    e = r + .1
    holes = [(-inner, -inner, inner, inner)] if inner else []
    if k < GROOVED:
        floor(m, "rubble", [(-e, -e), (e, -e), (e, e), (-e, e)], top, holes, cut=2.2, tint=STONE)
    else:
        grooved(m, k, r, e, top, inner, z)


def k_(z):
    return round(z / HIGH) % 2


def grooved(m, k, r, e, top, inner, z):
    """The floor of a step that three slides cut into, and the sides of their grooves."""
    n, d, s = NOTCH, r - CUT, groove(90, k)
    parts = [(-e, -e, e, -d), (-e, -d, -d, s - n), (d, -d, e, s - n), (-e, s + n, -d, d), (d, s + n, e, d), (-e, d, -n, e), (n, d, e, e), (-d, -d, d, d)]
    for x0, y0, x1, y1 in parts:
        hole = [(-inner, -inner, inner, inner)] if inner and x1 - x0 > 2 * inner and y1 - y0 > 2 * inner else []
        floor(m, "rubble", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], top, hole, cut=2.2, tint=STONE)
    for turn in (0, 90, -90):
        with m.at(turn=turn), m.at(groove(turn, k)):
            low = top - DIP
            m.quads("cement", [[(n, d, low), (-n, d, low), (-n, d, top), (n, d, top)], [(n, d, low), (n, d, top), (n, r - .2, top), (n, r - .2, low)], [(-n, d, low), (-n, r - .2, low), (-n, r - .2, top), (-n, d, top)],
                               [(-n, d, low), (n, d, low), (n, r + .085, low), (-n, r + .085, low)]], tint=STONE)
            for s in (-1, 1):                                           # a pillar either side of it
                a, b = sorted((s * (n - .02), s * (n + .3)))
                box(m, "smooth", (a, r - .5, z + .02), (b, r + .37, top + .05), bevel=.02, hide="b", cut=3., tint=PALE)
                box(m, "smooth", (a + .05, r + .3, z + 1.4), (b - .05, r + .4, z + 2.2), bevel=0, hide="k", tint=TEAL if k_(z) else RED)
            with m.along((n, r + .09), (-n, r + .09)):
                panel(m, "ashlar", [(0, z), (2 * n, z), (2 * n, low), (0, low)], tint=STONE, cut=2.)


# signs in the frames ------------------------------------------------------------------------------------------------------------

def glyph(k):
    """A sign that means nothing: the architect's nephew drew six. In a wall's frame, 1.1 by .7 m, raised 7 cm; about 70 triangles."""
    kit = Model("glyph", 60 + k)
    paint, second = ((RED, PALE), (TEAL, OCHRE), (OCHRE, RED), (PALE, TEAL), (TEAL, PALE), (RED, OCHRE))[k]
    bit = lambda x0, z0, x1, z1, out=.07, tint=paint: box(kit, "smooth", (x0, .1 - out - .1, z0), (x1, .1, z1), bevel=0, hide="f", tint=tint)
    bit(-.56, 0, -.46, .72), bit(.46, 0, .56, .72)
    marks = (((-.38, .08, .38, .2), (-.38, .08, -.24, .64), (-.38, .52, .2, .64), (.06, .32, .2, .64), (-.1, .32, .2, .42)),
             ((-.36, .06, .36, .16), (-.28, .22, .28, .32), (-.2, .38, .2, .48), (-.12, .54, .12, .66)),
             ((-.34, .1, -.06, .62), (.06, .1, .34, .62), (-.26, .28, -.14, .44), (.14, .28, .26, .44)),
             ((-.38, .3, .38, .42), (-.06, .06, .06, .66), (-.34, .06, -.2, .18), (.2, .54, .34, .66)),
             ((-.36, .46, -.04, .66), (.04, .46, .36, .66), (-.2, .06, .2, .36)),
             ((-.38, .06, -.26, .66), (-.16, .06, -.04, .5), (.06, .06, .18, .66), (.28, .06, .4, .5)))[k]
    for j, (a, b, c, d) in enumerate(marks):
        bit(a + .004 * j, b + .004 * j, c - .004 * j, d - .004 * j, .05 + .011 * j, second if j % 2 else paint)
    return kit


def free(k, turn, mid):
    """Whether there is room for a sign: no stairs, no groove of a slide, no mask."""
    return clear(k, turn, -mid, .6) and not any((turn - t) % 360 == 0 and k == j and abs(mid + s) < 1.5 for t, s, j in MASKS)


def clear(k, turn, x, room):
    """Whether x along a side of step k is so far from the stairs or from a slide's groove."""
    if turn == 180:
        return abs(x) >= STAIR + .7 + room
    return k < GROOVED or abs(x - groove(turn if turn < 180 else turn - 360, k)) >= NOTCH + room


def signs(m, k, r, turn, spots):
    """Which sign stands where along one side of a step; the ones behind stairs, slides and serpents are left out."""
    z, count = HIGH * k + 1.35, max(2, round(2 * r / 1.62))
    for j, x in enumerate((np.arange(count) + .5) * 2 * r / count):
        mid = x - r
        if free(k, turn, mid) and not m.chance(.07):                                           # some have fallen into the lagoon
            spots[(j * 5 + k * 3 + turn // 90) % 6].append((turn, x, r - .0, z))


MASKS = [(180, s * x, k) for s in (-1, 1) for x, k in ((5.1, 0), (4.5, 1), (4., 2))] + [(t, s * x, k) for t in (90, -90) for s in (-1, 1) for x, k in ((6.4, 0), (4.3, 2))] + [(0, -4.7, 0), (0, -4.2, 1), (0, 9., 1)]


def mask():
    """The god with the long nose, 2 m wide, square eyes, a curl in the middle of his face: in a wall's frame, his chin at z = 0. 420 triangles."""
    kit = Model("mask", 77)
    bit = lambda x0, z0, x1, z1, out, paint, back=.3: box(kit, "ashlar" if paint == STONE else "smooth", (x0, -out, z0), (x1, back, z1), bevel=.02, hide="f", tint=paint)
    bit(-1., 0, 1., 2.16, .12, STONE)
    for s in (-1, 1):
        pair = lambda a, b: sorted((s * a, s * b))
        for (a, b), z0, z1, out, paint in (((.24, .86), 1.06, 1.66, .2, TEAL), ((.34, .76), 1.14, 1.58, .26, PALE), ((.48, .64), 1.2, 1.5, .31, "#2a2320"), ((.2, .94), 1.7, 1.9, .3, RED), ((1., 1.32), .5, 1.5, .02, OCHRE), ((1.06, 1.26), .66, .98, .08, RED)):
            x0, x1 = pair(a, b)
            bit(x0, z0, x1, z1, out, paint)
    for k, x in enumerate((-.62, -.37, -.12, .13, .38)):
        bit(x, .3 - .05 * (k % 2), x + .2, .56, .24, PALE)
    bit(-.78, .56, .78, .72, .28, RED), bit(-.72, .08, .72, .24, .22, RED)
    nose = [(0, -.1, 1.42), (0, -.34, 1.3), (0, -.58, 1.04), (0, -.8, .9), (0, -1.02, .96), (0, -1.1, 1.14), (0, -1., 1.28), (0, -.88, 1.22)]
    for j, (a, b) in enumerate(zip(nose, nose[1:])):
        rod(kit, "smooth", a, b, .17 - .012 * j, 7, tint=OCHRE)
    for x in (-.66, -.22, .22, .66):
        bit(x - .15, 1.95, x + .15, 2.1, .2, TEAL)
    return kit


def masks(m):
    kit = mask()
    for turn, x, k in MASKS:
        r = TIERS[k]
        with m.at(turn=turn), m.along((r, r), (-r, r)):
            m.place(kit, [(r - x, -.24, HIGH * k + .1)])
            stain(m, "drip", r - x - .5, HIGH * k + 1.1, .7, .9, .6, -.368)
            stain(m, "moss", r - x + .5, HIGH * k + .59, .9, .48, .6, -.368)          # down to his chin and no further: the wall lies deeper there


def weather(m):
    """Rain under every ledge and green where the lagoon wets the lowest step."""
    for k, r in enumerate(TIERS):
        for turn in range(0, 360, 90):
            with m.at(turn=turn), m.along((r, r), (-r, r)):
                for _ in range(max(2, int(r / 2))):
                    x = m.rnd(.9, 2 * r - .9)
                    if clear(k, turn, r - x, 1.):
                        with m.at(x, -.215, HIGH * k + .53, tip=-14):
                            stain(m, m.pick(("drip", "drip", "moss")), 0, .46, m.rnd(.8, 1.8), m.rnd(.7, .95), .6, -.008)


# what time and the lowest bid have done ------------------------------------------------------------------------------------------------

def wounds(m):
    """Where the crust has come off: a hole with a ragged edge, foam the colour of a shrimp, wire."""
    for turn, x, k, w in ((0, -8.2, 0, 2.1), (0, 7.2, 1, 1.5), (-90, 4.6, 0, 1.8), (90, -6.3, 1, 1.7), (180, 7.4, 0, 2.3), (180, -6.5, 2, 1.4)):
        r, z = TIERS[k], HIGH * k
        with m.at(turn=turn), m.along((r, r), (-r, r)), m.at(r - x, -.215, z + .52, tip=-14):
            a = np.linspace(0, math.tau, 24)[:-1]
            edge = lambda s: [[np.array([(w / 2 * s * math.cos(v) * q, .42 * s * math.sin(v) * q) for v, q in zip(a, wild)])]]
            wild = m.dice.uniform(.8, 1.12, len(a))
            flat(m, "stucco", [("#c9b690", edge(1.1))], -.004), flat(m, "sand", [("#d98f78", edge(1.))], -.012), flat(m, "dark", [("#2b2420", edge(.66))], -.018)
            for j in np.arange(-w / 2 + .15, w / 2 - .1, .17):
                far = .36 * math.sqrt(max(0, 1 - (2 * j / w) ** 2))
                rod(m, "rust", (j, -.03, -far), (j + .02, -.03, far), .008, 3, end="none")
            for j in (-.18, 0, .18):
                rod(m, "rust", (-w * .4, -.035, j), (w * .4, -.035, j + .02), .008, 3, end="none")
            stain(m, "rustrun", .1, -.3, .7, .6, .7, -.02)


def green(m):
    """Vines over the edges, ferns on the floors, moss: the only things here that grow by themselves."""
    for k, turn, a, b in ((0, 0, 4.2, 11.5), (0, 0, -13.6, -9.), (1, 0, -7.2, -3.4), (3, 0, -8.6, -4.2), (0, 90, -12.5, -6.), (1, 90, 5.5, 11.5), (2, 90, -9.8, -5.),
                          (0, -90, 5.8, 13.), (1, -90, -11.6, -5.5), (3, -90, -8.8, -5.4), (0, 180, -12.8, -6.6), (1, 180, 4.6, 11.2), (2, 180, -9.5, -4.1), (4, 180, 3.2, 6.6), (5, 0, 1.9, 5.2)):
        r, z = TIERS[k] + .1, HIGH * (k + 1) + .01
        with m.at(turn=turn):
            planting.spill(m, [(b, r, z), (a, r, z)], long=1.5 + .5 * (k < 2), thick=.9, plain=True)
            for _ in range(3):
                with m.at(m.rnd(a, b), r - m.rnd(.3, .8), z):
                    gardens.tuft(m, m.pick(("arrow", "tuft", "weed", "dock")), [(m.rnd(-.3, .3), m.rnd(-.2, .2), 0) for _ in range(3)], m.rnd(.3, .6))
    for _ in range(44):
        k = m.pick((0, 0, 1, 1, 2, 3))
        r, a = TIERS[k] - m.rnd(.2, 1.3), m.rnd(-TIERS[k] + 1.5, TIERS[k] - 1.5)
        with m.at(turn=90 * m.pick((0, 1, 2, 3))):
            stain(m, m.pick(("moss", "moss", "blot")), a, r, m.rnd(1., 2.6), m.rnd(.6, 1.1), .6, HIGH * (k + 1) + .004, flat=True)

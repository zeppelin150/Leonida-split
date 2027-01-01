"""Fort San Telmo on Islas del Sol: a wedge of honey-coloured reef stone with its bow to the sea and its stern to the town, which is why the islanders call it the steamer. Its keep wears
what is left of a coat of limewash; sixteen faces lean in, nine guns look out, and one of them has been turned on the customs house.

This file has its outline, its leaning walls, the breast wall with its gun ports, and the deck. The keep with its two stairs is in sol_church_fort_keep.py, the gate in
sol_church_fort_gate.py, the guns, the kites and what else lies about in sol_church_fort_guns.py.
"""
import math
from contextlib import contextmanager

import numpy as np

from parts import gardens, mouldings, wear
from parts.mouldings import trace
from shop.colour import tint as light
from shop.mesh import unit
from shop.order import model
from shop.outline import circle
from shop.solids import box, floor, lathe, panel, rod

from .lm_churches import coursed
from .sol_church import tired

HONEY, PALE, TRIM, LIME, OXIDE = "#c6ad7e", "#d9c9a5", "#c0ab84", "#efe7d4", "#b4543a"
STERN = [(-23 * math.cos(math.pi * k / 8), -17.16 - 15.84 * math.sin(math.pi * k / 8)) for k in range(1, 8)]
RING = np.round([(0, 33), (-14.72, 13.2), (-23, 1.32), (-23, -17.16), *STERN, (23, -17.16), (23, 1.32), (14.72, 13.2)], 6)          # rounded, or the corner behind the gate is not at 0
LOW, DECK, TOP, THIN = -4., 6.76, 8.06, .84                      # the foot of the walls, the gun deck, the top of the breast wall, and how much smaller the ring is inside it
KEEP = (0., -13.2)                                               # the middle of the keep
GATE = 4.3                                                       # half of what the gatehouse hides
SOLE, WIDE, NARROW = 7.42, 2.1, .84                              # gun ports: height of their floor, width outside and inside
PORTS = {0: [12.4], 1: [9.2], 2: [2.6, 9.3, 15.2], 11: [3.3, 9.2, 15.9], 12: [5.3], 13: [12.3]}              # for each side, how far along its foot they are


@model("sol_fort_01", dirt=.6, soil="#9a8b6b")
def fort(m, n):
    """Started in 1763, finished when the war it was for had been over for eleven years."""
    from . import sol_church_fort_gate as gate
    from . import sol_church_fort_guns as guns
    from . import sol_church_fort_keep as keep
    for k, (a, b) in enumerate(sides()):
        face(m, k, a, b)
        breast(m, k, a, b)
    cordon(m)
    boxes(m)
    deck(m)
    keep.draw(m)
    gate.draw(m)
    guns.draw(m)


def scale(z):
    """How much smaller the ring has become at some height."""
    return 1 - .06 * (z - LOW) / (TOP - LOW)


def sides():
    """Every side of the ring on the ground, the two at the stern cut short where the gatehouse stands before them."""
    out = []
    for a, b in zip(RING, np.roll(RING, -1, 0)):
        if b[0] == 0 and b[1] < 0:
            b = a + (b - a) * (a[0] + GATE) / a[0]
        elif a[0] == 0 and a[1] < 0:
            a = b + (a - b) * (b[0] - GATE) / b[0]
        out.append((np.array(a), np.array(b)))
    return out


@contextmanager
def leaning(m, a, b, z0, z1):
    """The frame of a leaning side from z0 up, like m.along, and the four corners of its face in it: x along, z up the slope, -y out."""
    p = [np.append(q * scale(z), z) for q, z in ((a, z0), (b, z0), (b, z1), (a, z1))]
    ex = unit(p[1] - p[0])
    up = unit((p[3] - p[0]) - ex * ((p[3] - p[0]) @ ex))
    with m.facing(p[0], ex, np.cross(up, ex)):
        yield [((q - p[0]) @ ex, (q - p[0]) @ up) for q in p]


# walls -------------------------------------------------------------------------------------------------------------------

def face(m, k, a, b):
    """One side of the ship: rough reef stone underground, above it big blocks whose courses run up to the gun ports, and what two and a half centuries of rain have drawn on them."""
    with leaning(m, a, b, LOW, -.6) as q:
        panel(m, "coral", q, cut=2., tint="#b9a888")
    long = math.dist(a, b)
    shift = ((a * scale(TOP - .16) - a * scale(-.6)) @ (b - a)) / math.dist(a, b) - .15          # the ring is smaller up there, so its corners lie further along
    ports = [(s + shift - WIDE / 2, SOLE - .2 + .6, s + shift + WIDE / 2, 20.) for s in PORTS.get(k, ())]
    with leaning(m, a, b, -.6, TOP - .16) as q:
        coursed(m, q, ports, HONEY if k % 3 else "#bfa577", (.56, .46), 1.35, vary=.06, start=k % 2)
        weathered(m, k, long * .96, DECK + .35)


def weathered(m, k, long, top):
    """Soot and weed, limewash that held on in the lee, salt low down on the side to the sea, and on one side a fig that is taking the wall apart."""
    with m.at(.5):
        tired(m, long - 1., top, .7, age=.6, y=-.03)
    for i in range(round(long / 7)):
        w, h = min(long - 1., m.rnd(3., 7.)), m.rnd(1.4, 3.2)
        limewash(m, m.rnd(w / 2 + .3, max(w / 2 + .31, long - w / 2 - .3)), top - .5 - h / 2 - m.rnd(0, 3.) * (i % 2), w, h, m.rnd(.75, .95), -.031 - .0015 * (i % 3))
    for _ in range(2 * (k in (0, 12, 13))):
        _struck(m, m.rnd(1.5, long - 1.5), m.rnd(2.2, top - 2.5))
    if k == 12:
        with m.at(long * .3, -.035, .6):
            gardens.fig(m, 5.4, 6.6, .9, plain=True)


def limewash(m, x, z, w, h, much, y=-.031, tint="#ddd0b2"):
    """What is left of a coat of limewash round x, z: whole in the middle, in flakes towards its rim, and nowhere ended by a straight line."""
    a, b = np.meshgrid(np.linspace(-1, 1, round(w / .45) + 2), np.linspace(-1, 1, round(h / .45) + 2))
    lumps = m.dice.uniform(-.5, .5, a.shape)
    lumps = (lumps + np.roll(lumps, 1, 0) + np.roll(lumps, 1, 1)) / 1.7
    fade = np.clip(much * (1.08 - .8 * a ** 2 - .8 * b ** 2) + .55 * lumps, 0, 1)
    fade[[0, -1]] = fade[:, [0, -1]] = 0.
    net = np.stack([x + a * w / 2, np.full(a.shape, y), z + b * h / 2], -1)
    m.grid("wallpaint", net, uv=net[..., [0, 2]] * .9 + m.dice.uniform(0, 5, 2), tint=tint, fade=fade.ravel())


def _struck(m, x, z):
    """A ball that came over the reef in 1779 and stayed."""
    with m.at(x, -.02, z, tip=90):
        ring = [(r * m.rnd(.85, 1.2) * math.cos(t), r * m.rnd(.85, 1.2) * math.sin(t)) for t, r in zip(np.linspace(0, 2 * np.pi, 12)[:-1], np.full(11, .36))]
        q = np.array([(0, 0, .012), *[(u, v, .016) for u, v in ring]])
        m.put("coral", q, [(0, i + 1, (i + 1) % 11 + 1) for i in range(11)], tint="#8d7a5c")
        lathe(m, "iron", [(.13, 0), (.1, .09), (0, .13)], seg=10, limit=60, tint="#4a3b33")
    wear.stain(m, "rustrun", x, z - .05, .34, 1.5, .8, -.042)


def cordon(m):
    """The round string course at the height of the deck, which sheds the rain and sends ladders sliding; and the clay spouts under it."""
    z, h, round_ = DECK - .5, .36, [(0, 0), (.5, .04), (.87, .2), (1, .45), (.93, .7), (.6, .92), (0, 1)]
    mouldings.moulding(m, [tuple(q) for q in RING * scale(z + h / 2)], round_, z, h, .2, True, face=.02, tint=PALE, joint=1.5)
    for k, (a, b) in enumerate(sides()):
        if k in (3, 10) or k % 2:
            continue
        with leaning(m, a, b, -.6, TOP) as q:
            for s in (.3, .78):
                x = q[1][0] * s
                rod(m, "smooth", (x, .1, DECK + .24), (x, -.55, DECK + .14), .1, 9, tint=OXIDE)
                rod(m, "dark", (x, -.5, DECK + .15), (x, -.556, DECK + .139), .07, 9, tint="black")
                wear.stain(m, "drip", x, DECK - .1, .8, 3.6, .9, -.034), wear.stain(m, "moss", x, DECK - 1.2, .7, 2.6, .7, -.036)


def breast(m, k, a, b):
    """Four metres thick once, two and a half now: the sloping top of the wall in long stones, cut through by gun ports that widen outwards, and its inner side with a step to stand on."""
    a1, b1, a2, b2 = a * scale(TOP - .16), b * scale(TOP - .16), a * THIN, b * THIN
    with m.along(a1, b1):
        way = unit(np.append(b1 - a1, 0))[:2]
        local = lambda p: np.array([(p - a1) @ way, (p - a1) @ np.array([-way[1], way[0]])])
        outer, inner = (np.zeros(2), local(b1)), (local(a2), local(b2))
        ports = [s - .15 for s in PORTS.get(k, ())]
        cuts = [(0., inner[0][0])] + [c for s in ports for c in ((s - WIDE / 2, s - NARROW / 2), (s + WIDE / 2, s + NARROW / 2))] + [(outer[1][0], inner[1][0])]
        deep, lean = inner[0][1], .06 / (TOP - LOW) * abs(a[0] * b[1] - a[1] * b[0]) / math.dist(a, b)
        for i in range(0, len(cuts) - 1, 2):
            _top(m, cuts[i], cuts[i + 1], deep)
            _inside(m, cuts[i][1], cuts[i + 1][1], deep)
        for s in ports:
            _port(m, s, deep, lean)


def _top(m, left, right, deep):
    """The stones on top between two cuts: three rows, falling outwards so that shot would skip over."""
    z = lambda t: TOP - .16 + .16 * min(1, t * 1.6)
    rows = (0., .3, .625, 1.)                                            # bent where the cheeks of the ports are
    edge = lambda t, c: np.array([c[0] + (c[1] - c[0]) * t, deep * t, z(t)])
    n = max(1, round((right[0] - left[0]) / 1.5))
    for t0, t1 in zip(rows, rows[1:]):
        for j in range(n):
            f0, f1 = j / n, (j + 1) / n
            q = [edge(t, left) + (edge(t, right) - edge(t, left)) * f for t, f in ((t0, f0), (t0, f1), (t1, f1), (t1, f0))]
            m.quads("stone", [q], tint=PALE, vary=.075)
    q = [(left[0], -.03, TOP - .2), (right[0], -.03, TOP - .2), (right[0], 0, TOP - .16), (left[0], 0, TOP - .16)]
    m.quads("stone", [q], tint=PALE)
    x0, x1 = left[1] + .1, right[1] - .1
    if x1 - x0 > 2:
        wear.stain(m, "soot", (x0 + x1) / 2, deep * .82, (x1 - x0) * .8, deep * .3, .5, TOP + .002, flat=True)


def _inside(m, x0, x1, deep):
    """What the gunners saw of it."""
    with m.at(0, deep, 0, turn=180):
        coursed(m, [(-x1, DECK), (-x0, DECK), (-x0, TOP), (-x1, TOP)], (), HONEY, (.45, .41), 1.2, out=.02, vary=.06)
        wear.band(m, "splash", -x1 + .05, -x0 - .05, DECK, .6, .6)
        wear.band(m, "streaks", -x1 + .05, -x0 - .05, TOP, .7, .5)


def _port(m, s, deep, lean):
    """A gun port: cheeks that open outwards, a sole that falls towards the sea, scorched. lean: how far the wall below it comes out on every metre down."""
    o, i, z0, z1 = WIDE / 2, NARROW / 2, SOLE - .2, SOLE
    y = -.027 - lean * (TOP - .16 - z0)
    top = lambda t: TOP - .16 + .16 * min(1, t * 1.6)
    m.quads("stone", [[(s - o, y, z0), (s + o, y, z0), (s + i, deep, z1), (s - i, deep, z1)], [(s - o, y, z0 - .1), (s + o, y, z0 - .1), (s + o, y, z0), (s - o, y, z0)]], tint="#84765c")
    for g in (-1, 1):
        for t0, t1 in ((0., .625), (.625, 1.)):
            w = lambda t: o + (i - o) * t
            q = [(s + g * w(t0), deep * t0 + (y - .003) * (t0 == 0), z0 + (z1 - z0) * t0), (s + g * w(t1), deep * t1, z0 + (z1 - z0) * t1), (s + g * w(t1), deep * t1, top(t1)), (s + g * w(t0), deep * t0 - .03 * (t0 == 0), top(t0))]
            m.quads("stone", [q if g < 0 else q[::-1]], tint=HONEY, vary=.05)

    with m.at(s, deep, 0, turn=180):
        panel(m, "stone", [(-i, DECK), (i, DECK), (i, z1), (-i, z1)], tint=HONEY)


def boxes(m):
    """Sentry boxes at the bow and on both shoulders, limewashed under red oxide caps: the first thing one sees of the islands from the ferry."""
    for x, y, turn in ((0, 33, 180), (-23, 1.32, 270), (23, 1.32, 90)):
        far = .09 * 33 - .3 if x == 0 else .09 * 23                              # from its middle to the inner corner of the wall
        x, y = x * .93, y * .93 - .3 * (x == 0)
        sentry(m, x, y, turn)
        with m.at(x, y, DECK, turn=turn):
            _up(m, far)


def sentry(m, x, y, turn):
    """One of them, its slits to the sea and a low door behind, through which a man can still get in out of the rain."""
    r, z, h = 1.12, TOP - .1, 2.25
    with m.at(x, y, z, turn=turn):
        lathe(m, "stone", trace([(.0, -1.9), (.16, -1.8, "round"), (.16, -1.62), (.42, -1.3, "round"), (.42, -1.14), (.74, -.74, "round"), (.74, -.56), (1.06, -.14, "round"), (1.06, .02), (.98, .05)], r, r), seg=20, limit=50, tint=TRIM)
        _hollow(m, r, h)
        lathe(m, "stone", trace([(1., 0), (1.14, .05, "wave"), (1.14, .1), (1., .12)], r, 1.) + (0, h - .06), seg=20, limit=50, tint=TRIM)
        t = np.radians(np.linspace(0, 90, 7))
        lathe(m, "smooth", np.stack([r * 1.02 * np.cos(t), h + .05 + r * .92 * np.sin(t)], -1), seg=20, limit=60, tint=OXIDE)
        lathe(m, "stone", trace([(.2, 0), (.2, .08), (.08, .14, "hollow"), (.08, .2), (0, .46, "bead"), (0, .47)], r, r) + (0, h + .03 + r * .9), seg=10, limit=50, tint=LIME)
        for a in (-62, 0, 62):
            with m.at(turn=a):
                box(m, "stone", (-.17, -r - .05, .98), (.17, .2 - r, 1.7), bevel=.015, tint=TRIM)
                box(m, "dark", (-.055, -r - .056, 1.1), (.055, -r, 1.6), 0, hide="f", tint="black"), box(m, "smooth", (-.055, .1 - r, 1.1), (.055, .206 - r, 1.6), 0, hide="k", tint="#cfe0e8")
        a = np.radians(np.linspace(0, 360, 21))[:-1]
        ring = np.stack([(r + .006) * np.cos(a), (r + .006) * np.sin(a)], -1)
        wear.wrap(m, "streaks", np.roll(ring, -6, 0)[:19], h - .08, 1.5, .7)


def _hollow(m, r, h, thick=.15, wide=.36, head=1.98):
    """Its round wall, limewashed inside and out, with the doorway framed in stone, its floor and its ceiling."""
    edge, within = (math.degrees(math.asin((wide + .05) / q)) for q in (r, r - thick))
    lathe(m, "smooth", [(r, .03), (r, h * .5), (r, h)], seg=19, first=90 + edge, sweep=360 - 2 * edge, tint=LIME), lathe(m, "smooth", [(r, head), (r, h)], seg=2, first=90 - edge, sweep=2 * edge, tint=LIME)
    lathe(m, "smooth", [(r - thick, h), (r - thick, .1)], seg=19, first=90 + within, sweep=360 - 2 * within, tint="#e0d6bf"), lathe(m, "smooth", [(r - thick, h), (r - thick, head)], seg=2, first=90 - within, sweep=2 * within, tint="#e0d6bf")
    for z, over in ((.115, False), (h, True)):
        floor(m, "stone", circle(r - .02, 20), z, flip=over, tint="#cfc4ab" if over else "#a99b80")
    for s in (-1, 1):
        a, b = sorted((s * wide, s * (wide + .15)))
        box(m, "stone", (a, r * .7, 0), (b, r + .06, head), bevel=.015, hide="b", tint=TRIM)
    box(m, "stone", (-wide - .15, r * .7, head - .08), (wide + .15, r + .07, head + .12), bevel=.015, tint=TRIM), box(m, "stone", (-wide - .14, r * .68, -.1), (wide + .14, r + .05, .125), bevel=.01, tint=TRIM)


def _up(m, far):
    """Steps from the deck to the top of the wall, for whoever had the watch."""
    for k in range(1, 5):
        box(m, "stone", (-.62, far - .25, .26 * k - .262), (.62, far + .32 * (5 - k), .26 * k), bevel=.02, hide="bk", tint="#b9a988", vary=.06)


# the deck ------------------------------------------------------------------------------------------------------------------

def rim(angle, s=THIN):
    """How far the ring, s times as large, is from the keep's middle in that direction."""
    d, ring = np.array([math.cos(math.radians(angle)), math.sin(math.radians(angle))]), RING * s - KEEP
    best = 0.
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        e = b - a
        det = d[0] * -e[1] + d[1] * e[0]
        if abs(det) > 1e-9:
            t, u = (a[0] * -e[1] + a[1] * e[0]) / det, (d[0] * a[1] - d[1] * a[0]) / det
            best = max(best, t) if t > 0 and -1e-6 <= u <= 1 + 1e-6 else best
    return best


PATHS = (((0, -1.6), (0, 3.9)), ((0, 8.), (0, 23.5)), ((-4., .5), (-14.5, 2.)), ((10.9, -5.5), (2.6, 3.4)), ((1.5, 6), (7, 4.4)))          # where feet go


def deck(m):
    """Flagstones where the guns ran back, and within them the grass of the old drill yard, burnt by the sun and worn bare from the stair to the door and the well. A path of crushed shell
    goes round the keep."""
    from .sol_church_fort_keep import OPEN, OUT, R0
    corners = [math.degrees(math.atan2(y - KEEP[1], x - KEEP[0])) % 360 for x, y in RING * THIN]
    angles = sorted({round(a, 4) for a in [*np.arange(0, 360, 5.), *corners, OPEN[0] % 360, OPEN[1] % 360]}) + [360.]
    within = lambda a: (OPEN[0] % 360) < a < 360 + OPEN[1]
    with m.at(*KEEP, DECK):
        for a, b in zip(angles, angles[1:]):
            start = OUT if within((a + b) / 2) else R0
            far = [rim(a), rim(b)]
            near = [max(start, f - 3.4) for f in far]
            _sector(m, a, b, near, far, True)
            walk = [min(start + 2.1, n) for n in near]
            if max(near) > start + .05:
                _ring(m, a, b, start, walk)
                _sector(m, a, b, walk, near, False)
    with m.at(0, 0, DECK):
        trodden(m)


def trodden(m):
    """Bare earth where feet go, and round what people walk round."""
    for (x0, y0), (x1, y1) in PATHS:
        long = math.dist((x0, y0), (x1, y1))
        with m.at((x0 + x1) / 2, (y0 + y1) / 2, 0, turn=math.degrees(math.atan2(y1 - y0, x1 - x0))), m.at(tip=-90):
            limewash(m, 0, 0, long + 1.5, 1.5, .82, -.006, "#a5946a")
    for x, y, w in ((0, 6., 5.4), (-8.2, 2.2, 3.2), (7.2, 4.2, 4.6)):
        with m.at(x, y, 0, tip=-90):
            limewash(m, 0, 0, w, w * .85, .86, -.009, "#a5946a")


def _sector(m, a, b, near, far, paved):
    """A slice of the deck between two directions."""
    ca, cb = (np.array([math.cos(math.radians(t)), math.sin(math.radians(t))]) for t in (a, b))
    if max(far) - min(near) < .05:
        return
    n = max(1, round((max(far) - min(near)) / 1.15))
    for k in range(n):
        f0, f1 = k / n, (k + 1) / n
        ra0, ra1, rb0, rb1 = (r[0] + (r[1] - r[0]) * f for r, f in (((near[0], far[0]), f0), ((near[0], far[0]), f1), ((near[1], far[1]), f0), ((near[1], far[1]), f1)))
        q = [np.append(c * r, 0) for c, r in ((ca, ra0), (ca, ra1), (cb, rb1), (cb, rb0))]
        if paved:
            m.quads("stone", [q], tint="#7d6f58"), m.quads("stone", [_inset(q, .03)], tint="#b9a98a", vary=.1)
        else:
            at = np.array([p[:2] + np.array(KEEP) for p in q])
            m.quads("mown", [q], at, tint=_burnt(at))


def _inset(q, by):
    """A flagstone, a little smaller than its place and a hair above it."""
    q = np.array(q)
    mid = q.mean(0)
    off = q - mid
    return mid + off * (1 - by / np.maximum(np.linalg.norm(off, axis=1, keepdims=True), .1)) + (0, 0, .012)


def _ring(m, a, b, start, walk):
    """The shell path, with a row of stones on edge where the grass begins."""
    at = lambda t, r, z=.0: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)), z)
    m.quads("grit", [[at(a, start), at(a, walk[0]), at(b, walk[1]), at(b, start)]], tint="#e6dabf")
    if walk[0] > start + 2:
        m.quads("stone", [[at(a, walk[0] - .09, .05), at(a, walk[0] + .09, .05), at(b, walk[1] + .09, .05), at(b, walk[1] - .09, .05)],
                          [at(a, walk[0] + .09, .05), at(a, walk[0] + .09, -.02), at(b, walk[1] + .09, -.02), at(b, walk[1] + .09, .05)],
                          [at(a, walk[0] - .09, -.02), at(a, walk[0] - .09, .05), at(b, walk[1] - .09, .05), at(b, walk[1] - .09, -.02)]], tint=PALE, vary=.08)


def _burnt(at):
    """The colour of the grass at some places: green in the hollows, straw where it is trodden."""
    far = np.min([_off(at, np.array(p, float), np.array(q, float)) for p, q in PATHS], axis=0)
    dry = np.clip(1.15 - far / 2.2, 0, 1) * .85 + .3 * (.5 + .5 * np.sin(at[:, 0] * .55 + 1.3) * np.cos(at[:, 1] * .43))
    dry = np.clip(dry, 0, 1)[:, None]
    return light("#7f8f52") * (1 - dry) + light("#b39f68") * dry


def _off(at, p, q):
    t = np.clip((at - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)
    return np.linalg.norm(at - p - t[:, None] * (q - p), axis=1)

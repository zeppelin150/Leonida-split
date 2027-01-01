"""The round keep of Fort San Telmo and its two stairs: one climbs round its foot in a trench from the gate up to the gun deck, the other hugs its side from the deck to the roof."""
import math

import numpy as np

from parts import bends, fittings, lamps, mouldings, ramparts, signs, signs_more, wear, windows
from shop.colour import tint as light
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, panel, rod, tube

from .sol_fort_telmo import DECK, HONEY, KEEP, PALE, TRIM

R0, R1, ROOF, OUT = 9.2, 8.28, 13.05, 12.8               # the keep at the deck and at its roof, the roof's height, and the outer side of the trench
OPEN = (-98.6, 0.)                                       # where the trench is open to the sky
FIRST, LAST, COUNT = -80., -1.5, 39                      # the stair in it
ROUND = [(0., R0 + .5), (DECK, R0), (ROOF, R1), (ROOF + 1.4, R1)]
UP0, UP1, STEPS = 128., 206., 36                         # the stair to the roof, on the side to the sea
WHITE = "#e9e1cd"


def radius(z):
    return float(np.interp(z, *np.array(ROUND).T))


def draw(m):
    with m.at(*KEEP):
        walls(m)
        openings(m)
        trench(m)
        climb(m)
        roof(m)


# bent masonry ------------------------------------------------------------------------------------------------------------

def drum(m, r, spans, z0, z1, holes=(), tint=HONEY, course=.52, long=1.35, out=.026, inward=False, over=None, vary=.09, stuff="stone"):
    """Blocks laid round a circle whose radius is r(z), over the directions in spans; holes are (from, to, low, high), directions in degrees. inward looks at the middle. over(angle) is a height
    under which nothing is laid, for walls behind a stair. 10 to 16 triangles a block."""
    marks = _marks(holes, z0, z1)
    faces, tones = [], []
    for low, high in zip(marks, marks[1:]):
        if not over:
            _behind(m, r, _between(spans, holes, (low + high) / 2), low, high, stuff)
        n = max(1, round((high - low) / course))
        for k in range(n):
            a, b = low + (high - low) * k / n, low + (high - low) * (k + 1) / n
            for p, q in _between(spans, holes, (a + b) / 2):
                lay = [(c, d) for c, d in _joints(m, p, q, math.degrees(long / r(a)), k) if not over or b >= over((c + d) / 2)]
                for c, d in lay:
                    new = _bent(r, c, d, a, b, out, inward)
                    faces += new
                    tones += [light(tint) * max(.5, 1 + m.dice.normal(0, vary)) * (1 + m.dice.normal(0, vary * .16, 3))] * len(new)
    m.quads(stuff, faces, tint=np.repeat(np.array(tones), 4, 0))


def _marks(holes, z0, z1):
    """The heights at which an opening starts or ends, and so a course."""
    return sorted({z0, z1, *(z for h in holes for z in h[2:] if z0 < z < z1)})


def _between(spans, holes, z):
    """The directions in which there is wall at the height z."""
    return _clear(spans, [h[:2] for h in holes if h[2] < z < h[3]])


def _behind(m, r, spans, low, high, stuff):
    """A plain skin behind the blocks: what one would see through the thinnest joints."""
    for p, q in spans:
        t = np.radians(np.linspace(p, q, max(2, round((q - p) / 6)) + 1))
        m.grid(stuff, np.array([np.stack([(r(z) - .035) * np.cos(t), (r(z) - .035) * np.sin(t), 0 * t + z], -1) for z in (low, high)]), tint="#8a7c62")


def _clear(spans, holes):
    """What is left of some stretches without the holes."""
    for a, b in holes:
        spans = [piece for p, q in spans for piece in ((p, min(q, a)), (max(p, b), q)) if piece[1] - piece[0] > .05]
    return spans


def _joints(m, p, q, wide, k):
    n = max(1, round((q - p) / wide))
    step = (q - p) / n
    stops = [p + step * (i + .5 * (k % 2) + m.rnd(-.12, .12)) for i in range(n + 1)]
    stops = [p, *[s for s in stops if p + .2 * step < s < q - .2 * step], q]
    return zip(stops, stops[1:])


def _bent(r, c, d, a, b, out, inward, soft=.016):
    """One block: its face, and the four slopes into the joints round it."""
    n = 1 + (d - c > 7)
    way = -1 if inward else 1
    at = lambda t, z, o: np.array([(r(z) + way * o) * math.cos(math.radians(t)), (r(z) + way * o) * math.sin(math.radians(t)), z])
    s = math.degrees(soft / r(a))
    t0, t1 = np.linspace(c, d, n + 1), np.linspace(c + s, d - s, n + 1)
    q = []
    for i in range(n):
        q += [[at(t1[i], a + soft, out), at(t1[i + 1], a + soft, out), at(t1[i + 1], b - soft, out), at(t1[i], b - soft, out)],
              [at(t0[i], a, 0), at(t0[i + 1], a, 0), at(t1[i + 1], a + soft, out), at(t1[i], a + soft, out)],
              [at(t1[i], b - soft, out), at(t1[i + 1], b - soft, out), at(t0[i + 1], b, 0), at(t0[i], b, 0)]]
    q += [[at(c, a, 0), at(t1[0], a + soft, out), at(t1[0], b - soft, out), at(c, b, 0)], [at(t1[-1], a + soft, out), at(d, a, 0), at(d, b, 0), at(t1[-1], b - soft, out)]]
    return [x[::-1] for x in q] if inward else q


# the keep -----------------------------------------------------------------------------------------------------------------

DOOR, SIDE = (90., 1.9, 2.9), (28., 1.15, 2.3)                     # direction, width, height
LOOKS = [(58., 9.1, 1., 1.4), (8., 9.1, 1., 1.4), (-36., 9.1, 1., 1.4), (-90., 9.1, 1., 1.4), (-132., 9.1, 1., 1.4), (114., 9.4, .9, 1.3)]


def _hole(t, z, w, h):
    half = math.degrees(w / 2 / radius(z + h / 2))
    return t - half, t + half, z, z + h


def walls(m):
    """Reef stone, and over most of it limewash, thick where the trade wind does not reach."""
    holes = [_hole(t, DECK, w, h) for t, w, h in (DOOR, SIDE)] + [_hole(*look[:2], *look[2:]) for look in LOOKS]
    drum(m, radius, [(-180., 180.)], DECK, ROOF - .02, holes, WHITE, .56, 1.5, vary=.075)
    drum(m, radius, [OPEN], 0., DECK, (), HONEY, over=lambda t: stair(t) - .5)
    _weathered(m)
    c = [(R1 * math.cos(t) * 1.004, R1 * math.sin(t) * 1.004) for t in np.radians(np.arange(0, 360, 10.))]
    mouldings.moulding(m, c, "string", ROOF - .32, .34, .24, True, tint=TRIM, smooth=True)


def _weathered(m):
    """Soot under the ledge, dirt at the foot, and long damp marks between the windows."""
    line = [(z, r + .03) for z, r in ROUND]
    bends.girdle(m, line, "streaks", ROOF - .3, 1.9, .95)
    stops = [h for t, w, h_ in (SIDE, DOOR) for h in _hole(t, DECK, w + .9, h_)[:2]]
    for a, b in zip([stops[-1], *stops[1:-1:2]], [stops[0] + 360, *stops[2:-1:2]]):
        _splashed(m, a, b)
    for t in np.arange(-170, 180, 24.):
        if any(abs((t - u + 180) % 360 - 180) < 6 for u in (*[k[0] for k in LOOKS], 90, 150, 170, 190)):
            continue
        z = m.rnd(7.8, 9.6)
        with on(m, t, z), m.at(tip=-math.degrees(math.atan2(R0 - R1, ROOF - DECK))):
            wear.stain(m, m.pick(("drip", "blot", "moss")), 0, 2., m.rnd(.5, .9), 1.9, .8, -.05)


def _splashed(m, a, b, high=.7):
    """Dirt thrown up by the rain round the foot of the keep, from one direction to another, clear of its doors."""
    t, (v0, v1) = np.radians(np.linspace(a, b, max(2, round((b - a) / 7)) + 1)), wear.SPLASH
    net = np.array([np.stack([(radius(z) + .033) * np.cos(t), (radius(z) + .033) * np.sin(t), 0 * t + z], -1) for z in (DECK, DECK + high)])
    m.grid("atlas_grime", net, uv=np.stack(np.broadcast_arrays(t * R0 / high / 4, np.array([[v0 + .004], [v1 - .004]])), -1), fade=.8)


def on(m, t, z, h=0., by=0.):
    """The frame of a wall at direction t (0 is +x, 90 the sea) and height z, -y out."""
    r = radius(z + h / 2) + by
    return m.at(r * math.cos(math.radians(t)), r * math.sin(math.radians(t)), z, turn=t + 90)


def openings(m):
    """The powder door, green and iron-bound, a smaller one where the keeper sells stamps, and windows with boards and bars."""
    for (t, w, h), paint in ((DOOR, "#3f6b57"), (SIDE, "#5f8ea0")):
        with on(m, t, DECK, h):
            _framed(m, w, h)
            _leaves(m, w, h, paint)
            box(m, "stone", (-w / 2 - .3, -.75, -.1), (w / 2 + .3, .1, .1), bevel=.02, hide="b", tint=TRIM)
    for k, (t, z, w, h) in enumerate(LOOKS):
        with on(m, t, z, h):
            _framed(m, w, h, sill=True)
            windows.Window(w, h, "casement", (2, 3), trim="#5f8ea0", case="none", shutters="board" if k % 2 == 0 else None, shade="#5f8ea0", deep=.3, room="home", plain=True).draw(m)
            for x in np.linspace(-w / 2, w / 2, 6)[1:-1] if k % 2 else ():
                rod(m, "iron", (x, .1, .0), (x, .1, h), .014, 6, tint="black")
    with on(m, 90, DECK + 3.25):
        signs.lettered(m, [("REAL FUERTE DE SAN TELMO", "roman", "#5a4a34", 0, .12, 2.5, .17), ("1763 - 1774", "roman", "#5a4a34", 0, -.13, 1., .14)], 2.9, .62, tint=PALE, stuff="stone", thick=.1)
    for t in (80.5, 99.5):
        with on(m, t, DECK):
            lamps.onion_lantern(m, 0, 0, 2.5, drop=.2, size=1.3, bracket=.4)


def _framed(m, w, h, sill=False):
    """Cut stones round an opening, proud of the drum."""
    for s in (-1, 1):
        for k, (z0, z1) in enumerate(zip(c := np.linspace(0, h, 2 * max(1, round(h / .9)) + 1), c[1:])):
            wide = .34 if k % 2 else .22
            xs = sorted((s * (w / 2 - .008), s * (w / 2 + wide)))
            box(m, "stone", (xs[0], -.08, z0), (xs[1], .32, z1), bevel=.012, hide="f", tint=PALE, vary=.06)
    box(m, "stone", (-w / 2 - .34, -.1, h - .008), (w / 2 + .34, .32, h + .3), bevel=.015, hide="f", tint=PALE)
    if sill:
        box(m, "stone", (-w / 2 - .3, -.16, -.16), (w / 2 + .3, .32, .008), bevel=.015, hide="f", tint=PALE)
        wear.stain(m, "drip", 0, -.14, w, 1.3, .7, -.05)


def _leaves(m, w, h, paint):
    """Two leaves of planks with straps and studs, shut."""
    box(m, "dark", (-w / 2, .215, 0), (w / 2, .24, h), 0, hide="f", tint="black")
    for s in (-1, 1):
        x0, x1 = sorted((0, s * w / 2))
        box(m, "paint", (x0 + .008, .16, .1), (x1 - .008, .22, h), bevel=.006, hide="f", tint=paint, vary=.03)
        for z in (.55, h - .5):
            beam(m, "iron", (s * w / 2, .15, z), (s * .08, .15, z), .08, .02, up=(0, -1, 0), bevel=0, tint="black")
    fittings.bolts(m, [(x, .155, z) for z in (.95, 1.3, 1.65, 2.) if z < h - .6 for x in np.linspace(-w / 2 + .15, w / 2 - .15, 6)], r=.02, stuff="iron", tint="black", plain=True)
    wear.patches(m, "chips", -w / 2, w / 2, .1, .8, .5, .152, cut=.3, low=.5)


# the way up from the gate ------------------------------------------------------------------------------------------------------

def stair(t):
    """How high the steps are in that direction."""
    return DECK * float(np.clip(math.ceil((t - FIRST) / (LAST - FIRST) * COUNT) / COUNT, 0, 1))


def trench(m):
    """Steps worn in two lanes between the keep's battered foot and the wall of the ring, with a hand rail for the school parties."""
    edge = np.linspace(FIRST, LAST, COUNT + 1)
    for r, t in ((lambda z: radius(z) - .035, np.radians(np.linspace(*OPEN, 18))), (lambda z: OUT + .035, np.radians(np.linspace(0, -81.4, 15)))):
        m.grid("stone", np.array([np.stack([r(z) * np.cos(t), r(z) * np.sin(t), 0 * t + z], -1) for z in (0., DECK)]), tint="#8a7c62")
    p = lambda t, r, z: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)), z)
    low = lambda z: radius(z) - .04
    for k, (a, b) in enumerate(zip(edge, edge[1:])):
        z = DECK * (k + 1) / COUNT
        rs = (low(z), 10.5, 11.7, OUT + .02)
        for r, s in zip(rs, rs[1:]):
            m.quads("stone", [[p(a, r, z), p(a, s, z), p(b, s, z), p(b, r, z)], [p(a, r, z - DECK / COUNT), p(a, s, z - DECK / COUNT), p(a, s, z), p(a, r, z)]], tint=TRIM, vary=.07)
    m.quads("stone", [[p(LAST, R0 - .1, DECK), p(LAST, OUT, DECK), p(OPEN[1], OUT, DECK), p(OPEN[1], R0 - .1, DECK)]], tint=TRIM)
    for a, b in zip(s := np.linspace(OPEN[0] - 2, FIRST, 6), s[1:]):
        m.quads("stone", [[p(a, 9., .045), p(a, OUT + .3, .045), p(b, OUT + .3, .045), p(b, 9., .045)]], tint=TRIM, vary=.06)
    drum(m, lambda z: OUT, [(-81.4, 0.)], 0., DECK, (), HONEY, inward=True, over=lambda t: stair(t) - .5)
    _rails(m)
    with m.along(p(OPEN[0], OUT + .1, 0)[:2], p(OPEN[0], R0 - .2, 0)[:2]):
        panel(m, "stone", [(0, 0), (OUT - R0 + .3, 0), (OUT - R0 + .3, DECK), (0, DECK)], cut=.9, tint=HONEY, vary=.05)
        wear.band(m, "streaks", .1, 3.5, DECK, 2.6, .8), wear.band(m, "splash", .1, 3.5, .03, 1., .8)
        wear.stain(m, "moss", 1.2, 2.8, 1.4, 2.2, .8)
    a = np.radians(np.linspace(-1, -81, 25))
    wear.wrap(m, "streaks", np.stack([(OUT - .034) * np.cos(a), (OUT - .034) * np.sin(a)], -1), DECK - .05, 2., .8)


def _rails(m):
    """A kerb and an iron rail round the open trench, and a hand rail up the keep's side."""
    a = np.radians(np.linspace(*OPEN, 31))
    net = np.array([np.stack([q * np.cos(a), q * np.sin(a), 0 * a + z], -1) for q, z in ((OUT - .05, DECK - .06), (OUT - .05, DECK + .22), (OUT + .32, DECK + .22), (OUT + .32, DECK - .02))])
    m.grid("stone", net[::-1], tint=PALE), m.quads("stone", [net[:, -1]], tint=PALE)
    bends.shiprail(m, bends.Way.arc(OUT + .14, *OPEN, steps=30), DECK + .2, .95, 3, "#33413e", .022, 1.6)
    c = math.radians(OPEN[0])
    beam(m, "stone", (R0 * math.cos(c), R0 * math.sin(c), DECK + .08), ((OUT + .3) * math.cos(c), (OUT + .3) * math.sin(c), DECK + .08), .34, .3, up=(0, 0, 1), bevel=.02, tint=PALE)
    bends.shiprail(m, bends.Way([(OUT * math.cos(c), OUT * math.sin(c)), ((R0 + .1) * math.cos(c), (R0 + .1) * math.sin(c))]), DECK + .2, .95, 3, "#33413e", .022, 1.6)
    t = np.linspace(FIRST, LAST, 26)
    line = [((radius(stair(k) + 1) + .12) * math.cos(math.radians(k)), (radius(stair(k) + 1) + .12) * math.sin(math.radians(k)), DECK * (k - FIRST) / (LAST - FIRST) + .95) for k in t]
    tube(m, "iron", line, .022, 6, tint="#33413e")
    for k, q in zip(t[1::4], line[1::4]):                                                     # what holds it off the wall
        r = radius(q[2]) / math.hypot(*q[:2])
        rod(m, "iron", (q[0] * r, q[1] * r, q[2] - .06), q, .012, 5, tint="#33413e")


# the way up to the roof ----------------------------------------------------------------------------------------------------------

def climb(m):
    """A stair of solid stone that grows out of the keep, without a rail until an admiral fell off it."""
    edge, rise = np.linspace(UP0, UP1, STEPS + 1), (ROOF - DECK) / STEPS
    far = R0 + 1.35
    p = lambda t, r, z: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)), z)
    for k, (a, b) in enumerate(zip(edge, edge[1:])):
        z = DECK + rise * (k + 1)
        near = radius(z) - .05
        m.quads("stone", [[p(a, near, z), p(a, far, z), p(b, far, z), p(b, near, z)], [p(a, near, z - rise), p(a, far, z - rise), p(a, far, z), p(a, near, z)]], tint=TRIM, vary=.07)
    top = lambda t: DECK + rise * float(np.clip(math.ceil((t - UP0) / (UP1 - UP0) * STEPS - 1e-6), 0, STEPS))
    for a, b in zip(edge, edge[1:]):
        z = top((a + b) / 2)
        u = [math.radians(t) * far for t in (a, b)]
        m.quads("ashlar", [[p(a, far, DECK - .1), p(b, far, DECK - .1), p(b, far, z), p(a, far, z)]], [(u[0], DECK), (u[1], DECK), (u[1], z + .1), (u[0], z + .1)], tint=WHITE)
    a, b, z, low = UP1, UP1 + 9., ROOF + .025, DECK - .1
    m.quads("stone", [[p(a, R1 - .5, z), p(a, far, z), p(b, far, z), p(b, R1 - .5, z)]], tint=TRIM)
    for p0, p1, long in ((p(a, far, 0), p(b, far, 0), math.radians(b - a) * far), (p(b, far, 0), p(b, R1 - .4, 0), far - R1 + .4)):           # its broad end, in two flat faces
        q = [(*p0[:2], low), (*p1[:2], low), (*p1[:2], z), (*p0[:2], z)]
        m.quads("ashlar", [q], [(0, low), (long, low), (long, z), (0, z)], tint=WHITE)
    turns = np.linspace(UP0 + 1, UP1, 22)
    line = [p(t, far - .1, DECK + (ROOF - DECK) * (t - UP0) / (UP1 - UP0) + 1.) for t in turns] + [p(b, far - .1, ROOF + 1.)]
    tube(m, "iron", line, .024, 6, tint="#33413e")
    for q in line[::3] + [line[-1]]:
        rod(m, "iron", (q[0], q[1], q[2] - 1.05), q, .017, 5, tint="#33413e")
    bends.shiprail(m, [p(b, far - .1, 0)[:2], p(b, R1 + .1, 0)[:2]], ROOF, 1., 2, "#33413e", .022, 1.5)


def roof(m):
    """Brick tiles, thirteen merlons, and the mast."""
    floor(m, "brickfloor", circle(R1 - .1, 40), ROOF + .0, cut=2.5, tint="#d9b79a")
    gap = (UP1 - 1., UP1 + 9.4)
    t = np.radians(np.linspace(gap[1], gap[0] + 360, 45))
    ramparts.battlements(m, np.stack([(R1 - .0) * np.cos(t), (R1 - .0) * np.sin(t)], -1), ROOF - .02, .62, .42, 1.25, .95, .62, stuff="stone", tint=WHITE, cap=TRIM)
    with m.at(0, 0, ROOF):
        lathe(m, "stone", [(.75, 0), (.75, .3), (.5, .36), (.5, .6), (.3, .66), (0, .66)], seg=14, limit=40, tint=TRIM)
        signs_more.flag(m, "flag_sol", 2.3, z=0, pole=8.4, mast=True, wind=.72)
        for k in range(3):
            a = math.radians(120 * k + 40)
            rod(m, "iron", (2.6 * math.cos(a), 2.6 * math.sin(a), 0), (.02 * math.cos(a), .02 * math.sin(a), 5.6), .009, 4, tint="black")
    for t in (-60, 20, 75, 150):
        with m.at(5.6 * math.cos(math.radians(t)), 5.6 * math.sin(math.radians(t)), ROOF):
            wear.stain(m, "blot", 0, 0, 2., 2.4, .5, .004, flat=True)

"""The Tin Pagoda: a fish shed's worth of roofing tin, and a cook from Canton who knew what a roof should look like. Three roofs one over another, panes of every
colour between them, a round bar below and the catch of forty years hung from the ceiling.

Eight-sided, its corners at 22.5 degrees and every 45 after; the counter runs through r = 3.7 and is open towards -45. Counter, posts, stools and the heights of the
roofs are those of kit_pier.py, for patrons sit on the stools and four people work behind the bar.
"""
import math

import numpy as np

from parts import arcades, barroom, docks, fittings, household, lamps, marine_more, props, rooms, signs, signs_more, walls, yard_more
from parts.porch_more import decking
from parts.roofs import cap, cover, normal
from parts.shopfront import counter
from pictures.signs import drawing
from shop.letters import flat, moved, raised
from shop.order import model
from shop.outline import circle
from shop.solids import beam, box, lathe, panel, plate, rod, sweep, tube

from .waterfront import ENDS, board, solid_words, stool, words

FLOOR = .16
LOW, MIDDLE, TOP_ROOF = (9.0, 3.1, 4.68, 4.89), (5.94, 5.2, 2.79, 6.86), (3.78, 7.18, .2, 9.5)          # each: r and z at its eave, r and z where it ends
RED, TEAL, GOLD, MAGENTA, CREAM, NIGHT = "#a93a2a", "#2b8583", "#e0a438", "#b5356e", "#eddfbe", "#22304a"
SEATS = (MAGENTA, TEAL, GOLD, "#6c4a93", "#d9742e")


@model("cayo_mile_end_bar_01", dirt=1.)
def pagoda(m, n):
    _floor(m)
    _posts(m)
    _tiers(m)
    _lanterns(m)
    _ceiling(m)
    _bar(m)
    _middle(m)
    _catch(m)
    _sides(m)
    _name(m)


def corner(r, k, z=None):
    """The k-th corner of an eight-sided ring."""
    a = math.radians(45 * k - 22.5)
    return (r * math.cos(a), r * math.sin(a)) + (() if z is None else (z,))


def sides(r, z=0.):
    """Each side of a ring as a pair of corners, left to right seen from outside."""
    return [(corner(r, k), corner(r, k + 1)) for k in range(8)]


def _floor(m):
    """Boards on a kerb of concrete, worn grey where people dance and still red where nobody goes."""
    ring = [corner(8.1, k) for k in range(8)]
    decking(m, ring, FLOOR, .2, 22.5, "#e9d9c6", "dock", rim=.2)
    for a, b in sides(8.02):
        with m.along(a, b):
            panel(m, "cement", [(0, -.5), (math.dist(a, b), -.5), (math.dist(a, b), FLOOR - .03), (0, FLOOR - .03)], tint="#8d897d")
    lathe(m, "checker", [(4.55, FLOOR), (4.55, FLOOR + .012), (3.2, FLOOR + .012)], 0, 0, 0, 32, limit=20, tint="white")
    lathe(m, "rubber", [(3.1, FLOOR + .01), (1.1, FLOOR + .01)], 0, 0, 0, 24, limit=20, tint="#33302e")


def _posts(m):
    """Telegraph poles painted in rings, with sawn brackets out to the eave and in to the ceiling."""
    for k in range(8):
        x, y = corner(7.4, k)
        lathe(m, "gloss", [(.15, FLOOR), (.15, .9), (.135, .93), (.13, 3.36)], x, y, 0, 10, limit=45, tint=RED)
        for z, paint, low, top in ((.9, GOLD, [], [(.13, .98)]), (1.0, TEAL, [], [(.128, 1.08)]), (2.5, GOLD, [(.128, 2.5)], [])):          # closed where one looks in between ring and pole
            lathe(m, "gloss", [*low, (.152, z), (.158, z + .01), (.158, z + .07), (.15, z + .08), *top], x, y, 0, 10, limit=45, tint=paint)
        box(m, "cement", (x - .2, y - .2, FLOOR - .02), (x + .2, y + .2, FLOOR + .1), bevel=.02, tint="#a09b8e")
        with m.at(x, y, 2.45, turn=45 * k - 22.5):
            for s, long in ((1, 1.25), (-1, 1.0)):
                curve = [(0, 0), (s * long * .35, .12), (s * long * .7, .38), (s * long, .78 if s < 0 else .5), (s * long, .9 if s < 0 else .6), (s * long * .6, .6), (s * long * .25, .42), (0, .36)]
                plate(m, "gloss", curve[::s], .07, y=-.035, tint=TEAL)
    for r, z in ((7.4, 3.3), (8.55, 3.08)):
        for a, b in sides(r):
            beam(m, "gloss", (*a, z), (*b, z), .12, .17, bevel=.01, cut=3, tint=RED if r < 8 else CREAM)


# the roofs ------------------------------------------------------------------------------------------------------

def _slopes(tier):
    """The eight slopes of a roof, each from its eave's left end round."""
    r0, z0, r1, z1 = tier
    return [[(*a, z0), (*b, z0), (*c, z1), (*d, z1)] for (a, b), (d, c) in zip(sides(r0), sides(r1))]


def _tiers(m):
    paints = ("#c6c1b2", "#9fb9ad", "#b5552f")
    for j, tier in enumerate((LOW, MIDDLE, TOP_ROOF)):
        slopes = _slopes(tier)
        for k, q in enumerate(slopes):
            how = dict(mix=(("rust", None, .2), ("duct", ("#c98a6a", "#7fa79d", "#d9c27a")[(k + j) % 3], .14)), plain=j > 0)
            cover(m, "corrugated", q, paints[j], age=.55 + .1 * (k % 4), **how)
            _underside(m, q, j)
            cap(m, "corrugated", q[0], q[3], normal(slopes[k - 1]), normal(q), paints[j], .17)
            _edge(m, q, j)
            _horn(m, q[0], k, j, (tier[3] - tier[1]) / (tier[0] - tier[2]))
    _finial(m)


def _underside(m, q, j):
    """The boards and battens seen by who sits below."""
    q = np.array(q) - (0, 0, .035)
    m.quads("ply", [q[::-1]], tint=("#a58a68", "#5f8f88", "#8a4a38")[j])
    for v in np.linspace(.12, .88, 4 - j):
        a, b = q[0] + (q[3] - q[0]) * v, q[1] + (q[2] - q[1]) * v
        beam(m, "bare", a - (0, 0, .03), b - (0, 0, .03), .07, .05, bevel=0, cut=4)
    beam(m, "bare", q[0] - (0, 0, .07), q[3] - (0, 0, .07), .09, .12, bevel=0, cut=4)


def _edge(m, q, j):
    """Along the eave a strip of tin snipped into teeth, painted once."""
    a, b = np.array(q[0]), np.array(q[1])
    with m.along(a[:2], b[:2], a[2]):
        long, n = math.dist(a[:2], b[:2]), (17, 11, 7)[j]
        step = long / n
        for k in range(n):
            x0, x1 = k * step, (k + 1) * step
            paint = (GOLD, RED, TEAL)[j]
            for w, y in ((1, -.022), (-1, -.0217)):
                m.put("gloss", [(x0, y, .035), (x0, y, -.1), ((x0 + x1) / 2, y, -.22), (x1, y, -.1), (x1, y, .035)], [t[::w] for t in ((0, 1, 4), (1, 3, 4), (1, 2, 3))], np.repeat([[0, -w, 0.]], 5, 0), tint=paint)
        m.quads("gloss", [[(0, -.022, .035), (long, -.022, .035), (long, -.0217, .035), (0, -.0217, .035)]], tint=paint)


def _horn(m, at, k, j, slope):
    """The corner turned up like the real thing, out of a length of gutter, with a bell or a lamp under it."""
    size = (1., .8, .65)[j]
    with m.at(*at, turn=45 * k - 22.5):
        t = np.linspace(0, 1, 9)
        x, z = -1.15 + 1.55 * t, .02 + slope * np.maximum(1.15 - 1.55 * t, 0) + .5 * np.clip((t - .55) / .45, 0, 1) ** 2
        high = .17 * (1 - .8 * t ** 3)
        side = np.concatenate([np.stack([x, z], -1), np.stack([x - .05 * t, z + high], -1)[::-1]]) * size
        plate(m, "gloss", side, .09 * size, y=-.045 * size, tint=(RED, GOLD, TEAL)[j])
        tip = side[9] * (1, 1)
        lathe(m, "gloss", [(0, -.05), (.04, -.03), (.05, .0), (.03, .04), (0, .05)], tip[0], 0, tip[1] + .03, 7, limit=70, tint=GOLD if j != 1 else RED)
        if j < 2:
            x = .12 * size
            rod(m, "iron", (x, 0, .04), (x, 0, -.32), .006, 4, tint="charcoal")
            with m.at(x, 0, -.62):
                _paper_lamp(m, .17 if j == 0 else .13, (RED, GOLD, MAGENTA, "#2f8f8c")[k % 4])


def _paper_lamp(m, r, tint):
    lathe(m, "gloss", [(r * .45, .26), (r * .45, .29), (0, .3)], seg=8, limit=40, tint=NIGHT)
    lathe(m, "led", [(r * .45, 0), (r * .85, .05), (r, .13), (r * .85, .21), (r * .45, .26)], seg=9, limit=60, tint={RED: "#8f1c12", GOLD: "#a86a10", MAGENTA: "#8d1750"}.get(tint, "#0f5f5d"))
    lathe(m, "gloss", [(0, -.04), (r * .45, -.03), (r * .45, 0)], seg=8, limit=40, tint=NIGHT)
    for a in range(3):
        rod(m, "canvas", (.02 * math.cos(a * 2), .02 * math.sin(a * 2), -.03), (.03 * math.cos(a * 2), .03 * math.sin(a * 2), -.16), .006, 3, tint=GOLD)


def _finial(m):
    """Three floats and a marlin that shows the wind, out of a sheet of copper."""
    lathe(m, "gloss", [(.34, 9.34), (.3, 9.56), (.16, 9.62), (.09, 9.68)], 0, 0, 0, 12, limit=45, tint=TEAL)
    for z, r, paint in ((9.78, .17, GOLD), (10.02, .12, RED)):
        t = np.linspace(-math.pi / 2, math.pi / 2, 7)
        lathe(m, "gloss", list(zip(r * np.cos(t), z + r * np.sin(t))), 0, 0, 0, 12, limit=60, tint=paint)
    rod(m, "iron", (0, 0, 10.1), (0, 0, 10.5), .014, 6, tint="charcoal")
    fish = [q for p, letters in drawing("marlin") if p != "-" for word in letters for q in word]
    with m.at(0, 0, 10.42, turn=28):
        raised(m, "gloss", [[q * .95 + (-.05, -.3) for q in fish]], .02, 0, tint="#5f9a86", edge="#3f7464", soft=0, back=True)


def _lanterns(m):
    """Between the roofs walls of old window panes, every one another colour. After dark the whole thing glows like a lantern."""
    glass = ("#7a1f16", "#8d5a10", "#0f5f5d", "#1f4a78", "#7d1a4b", "#5f6f1d", "#8a7a4a")
    for j, (r, z0, z1, n) in enumerate(((4.5, 4.72, 5.56, 5), (2.7, 6.72, 7.5, 3))):
        for k, (a, b) in enumerate(sides(r)):
            with m.along(a, b):
                long = math.dist(a, b)
                box(m, "gloss", (0, -.03, z0 - .1), (long, .05, z0 + .1), bevel=.008, tint=(TEAL, RED)[j]), box(m, "gloss", (0, -.03, z1 - .08), (long, .05, z1 + .1), bevel=.008, tint=(TEAL, RED)[j])
                step = long / n
                for i in range(n):
                    for h in range(2):
                        p, q = i * step + .03, (i + 1) * step - .03
                        u, v = z0 + .1 + h * (z1 - z0 - .18) / 2 + .015, z0 + .1 + (h + 1) * (z1 - z0 - .18) / 2 - .015
                        m.quads("led", [[(p, .01, u), (q, .01, u), (q, .01, v), (p, .01, v)]], tint=glass[(3 * i + 2 * k + 5 * h + j) % 7], vary=.06)
                for i in range(n + 1):
                    box(m, "gloss", (i * step - .03, -.02, z0), (i * step + .03, .04, z1), bevel=0, hide="tbf", tint=CREAM)
                box(m, "gloss", (0, -.012, (z0 + z1) / 2 - .01), (long, .03, (z0 + z1) / 2 + .03), bevel=0, hide="fb", tint=CREAM)


def _ceiling(m):
    """A lid of boards under the lantern, painted as a sky by somebody with one pot of blue."""
    ring = np.array([corner(4.72, k) for k in range(8)])
    decking(m, ring, 4.74, .3, 0, "#2f5d80", "paint", flip=True, rim=0)
    for k in range(8):
        x, y = corner(4.9, k)
        rooms.pendant(m, x, y, 3.95, 1.0, .24, (GOLD, RED, TEAL, MAGENTA)[k % 4], seg=12)


# the bar --------------------------------------------------------------------------------------------------------

def _bar(m):
    """Seven sides of counter under rippled tin, twelve stools, and what stands on a bar at six in the evening."""
    ring = [corner(3.7, k) for k in range(8)]
    with m.at(0, 0, FLOOR):
        counter(m, ring, 1.15 - FLOOR, .56, "iron", TEAL, "teak", GOLD, True, stock=True, over=.16)
    for k in range(12):
        a = math.radians(30 * k) + .2
        x, y = 4.75 * math.cos(a), 4.75 * math.sin(a)
        stool(m, x, y, FLOOR, .66, SEATS[k % 5], pad="smooth")
    glasses = [(r * math.cos(a), r * math.sin(a)) for r, a in ((3.55, .1), (3.6, .42), (3.5, 1.3), (3.62, 1.75), (3.5, 2.6), (3.58, 3.2), (3.5, 3.9), (3.6, 4.55))]
    barroom.drinks(m, glasses, 1.155)
    for a, paints in ((52, (GOLD, "white", RED)), (180, (TEAL, GOLD, "white"))):
        with m.at(turn=a - 90):
            barroom.taps(m, 0, 3.3, 1.155, 0, paints)
    for a in (20, 110, 215):
        with m.at(3.42 * math.cos(math.radians(a)), 3.42 * math.sin(math.radians(a)), 1.155, turn=a):
            props.prop(m, "lantern", light=True)
    with m.at(turn=8):
        household.coolbox(m, 0, 2.55, FLOOR, 180, "aqua")
    with m.at(turn=200):
        household.coolbox(m, 0, 2.5, FLOOR, 180, "red")


def _middle(m):
    """The mast everything hangs from: a tower of bottles on two rings, mirrors behind them, notes and photographs above."""
    lathe(m, "varnish", [(.95, FLOOR), (.95, 1.05), (1.18, 1.07), (1.18, 1.12), (.62, 1.12)], 0, 0, 0, 16, limit=40)
    lathe(m, "chrome", [(.62, 1.12), (.62, 2.62)], 0, 0, 0, 16, limit=40, tint="#aebcc2")
    lathe(m, "varnish", [(.62, 2.62), (.9, 2.64), (.9, 2.74), (.5, 2.86), (.34, 2.9), (.3, 4.74)], 0, 0, 0, 16, limit=40)
    for z in (1.62, 2.14):
        lathe(m, "varnish", [(.62, z - .03), (1.0, z - .03), (1.0, z), (.62, z)], 0, 0, 0, 16, limit=40)
        lathe(m, "led", [(.93, z - .029), (.96, z - .05), (.99, z - .029)], 0, 0, 0, 16, limit=40, tint="#a86a10")
    for z, r, n in ((1.12, 1.06, 34), (1.62, .9, 30), (2.14, .9, 30)):
        for k in range(n):
            if m.chance(.94):
                _bottle(m, r, z, k * math.tau / n)
            if k % 2:
                _bottle(m, r - .14, z, (k + .5) * math.tau / n)
    notes(m, .33, 3.0, 4.6, 44)


def _bottle(m, r, z, a):
    h = m.rnd(.24, .33)
    with m.at(r * math.cos(a), r * math.sin(a), z):
        lathe(m, "bottleglass", [(.034, 0), (.037, h * .55), (.013, h * .74), (.013, h)], seg=6, limit=60, tint=m.pick(("#6a3c18", "#2f5a34", "#c9a765", "#dfe6dd", "#7d2420", "#2d5f7c", "#b08a2a")))
        lathe(m, "gloss", [(.015, h - .03), (.015, h + .006), (0, h + .008)], seg=5, limit=60, tint=m.pick((GOLD, RED, NIGHT)))


def notes(m, r, z0, z1, n):
    """Bills and snapshots stapled round a mast, each a little loose."""
    for _ in range(n):
        a, z, w, h = m.rnd(0, math.tau), m.rnd(z0, z1), m.rnd(.06, .08), m.rnd(.033, .055)
        out = np.array((math.cos(a), math.sin(a), 0))
        way, c = np.array((-out[1], out[0], 0)), out * (r + .006) + (0, 0, z)
        up = np.array((0, 0, 1)) + way * m.rnd(-.3, .3)
        q = [c - way * w - up * h + out * m.rnd(.005, .03), c + way * w - up * h + out * .01, c + way * w + up * h, c - way * w + up * h]
        m.quads("smooth", [q, [v - out * .0003 for v in q[::-1]]], tint=m.pick(("#9fb18b", "#b5bf9c", "#e6dfcc", "#8ea27c", "#d9c9a4")))


def _catch(m):
    """What hangs under the roof: a shark, a marlin, puffed fish, glass floats in nets, a canoe, bulbs from post to post."""
    with m.at(0, -5.6, 3.35, turn=4), m.along((-1, 0), (1, 0)):
        barroom.marlin(m, 1.0, 0, 0, 2.6)
    for x, y, z, turn, size in ((5.3, 2.2, 3.3, 60, .8), (-5.4, 2.0, 3.25, -40, 1.0), (-2.4, 5.2, 3.2, 20, .7)):
        with m.at(x, y, z, turn=turn):
            _shark(m, size) if size == 1.0 else _snapper(m, size)
    for k, (r, a) in enumerate(((5.9, 20), (6.0, 75), (5.8, 130), (5.9, 200), (6.0, 250), (5.7, 318))):
        x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        from_roof = 4.15 - (r - 5.7) * .4
        _puffer(m, x, y, 2.95 + .12 * (k % 3), from_roof) if k % 2 else _float(m, x, y, 2.9 + .1 * (k % 3), from_roof, ("#3f8f86", "#4a8f4f", "#8f6a2a")[k // 2])
    ring = [(*corner(7.05, k), 3.0) for k in range(8)]
    lamps.party_lights(m, ring + ring[:1], .28, .5, lights=False)


def _shark(m, size):
    _fish(m, size, [(-1.15, .02, .03), (-.9, .12, .1), (-.45, .2, .17), (.1, .2, .17), (.6, .1, .09), (.95, .035, .03)], "#5d6f7a", "#d9d8cf",
          [[(-.15, .17), (.22, .17), (.2, .5)], [(.9, 0), (1.0, 0), (1.28, .42), (1.12, .1), (1.2, -.2)], [(-.35, -.12), (-.05, -.12), (.05, -.36)]])


def _snapper(m, size):
    _fish(m, size, [(-.6, .02, .03), (-.42, .15, .07), (-.1, .24, .1), (.25, .15, .06), (.5, .05, .02)], "#b5452f", "#e0a58a",
          [[(-.3, .2), (.3, .12), (.22, .32), (-.15, .38)], [(.47, .0), (.78, .26), (.68, 0), (.78, -.26)], [(0, -.18), (.25, -.12), (.2, -.3)]])


def _fish(m, size, spine, back, belly, fins):
    """A fish of papier mache on two wires: rings along its spine, dark above and pale below, fins cut from board."""
    a = np.linspace(0, math.tau, 11)
    net = np.array([[(x, w * math.sin(t), h * math.cos(t)) for t in a[::-1]] for x, h, w in spine]) * size
    for lo, hi, paint in ((0, 4, back), (3, 8, belly), (7, 11, back)):
        m.grid("gloss", net[:, lo:hi], tint=paint)
    for fin in fins:
        plate(m, "gloss", (np.array(fin) * size)[::1 if _turns(fin) else -1], .02, y=-.01, tint=back)
    for s in ENDS:
        lathe(m, "smooth", [(0, -.02), (.022, 0), (0, .02)], spine[1][0] * size, s * spine[1][2] * size * .9, .05 * size, 6, limit=80, tint="black")
        rod(m, "iron", (s * .4 * size, 0, .15 * size), (s * .4 * size, 0, 1.0), .004, 3, end="none", tint="charcoal")


def _turns(p):
    p = np.array(p)
    q = np.roll(p, -1, 0)
    return (p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]).sum() > 0


def _puffer(m, x, y, z, top):
    """A porcupine fish, blown up and varnished."""
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        t = np.linspace(-math.pi / 2, math.pi / 2, 7)
        lathe(m, "smooth", list(zip(.17 * np.cos(t), .17 * np.sin(t))), seg=10, limit=70, tint="#d2ae62")
        for k in range(22):
            u, a = m.rnd(-.8, .9), k * 2.4
            d = np.array((math.sqrt(1 - u * u) * math.cos(a), math.sqrt(1 - u * u) * math.sin(a), u))
            tube(m, "smooth", [d * .165, d * .23], np.array([.009, .002]), 3, tint="#d9c08a")
        plate(m, "smooth", [(.15, -.03), (.28, -.08), (.28, .08), (.15, .03)], .01, tint="#b59a5a")
        rod(m, "iron", (0, 0, .16), (0, 0, top - z), .004, 3, end="none", tint="charcoal")


def _float(m, x, y, z, top, tint):
    with m.at(x, y, z):
        t = np.linspace(-math.pi / 2, math.pi / 2, 8)
        lathe(m, "gloss", list(zip(.15 * np.cos(t), .15 * np.sin(t))), seg=12, limit=70, tint=tint)
        for k in range(4):
            a = np.linspace(0, math.pi, 8)
            c, s = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
            for w in ENDS:
                tube(m, "rope", np.stack([w * .153 * np.sin(a) * c, w * .153 * np.sin(a) * s, .153 * np.cos(a)], -1), .005, 3)
        rod(m, "rope", (0, 0, .15), (0, 0, top - z), .006, 4, end="none")


def _sides(m):
    """Between the posts: the dart board on its wall of planks, the jukebox, a wall of posters, rails elsewhere, and two sides left open."""
    for k, (a, b) in enumerate(sides(7.4)):
        long = math.dist(a, b)
        with m.along(b, a, FLOOR) if k in (3, 4, 5) else m.along(a, b, FLOOR):
            if k in (3, 4, 5):
                _wall(m, long, k)
            elif k in (0, 6):
                _rail(m, long)


def _wall(m, long, k):
    """Planks up to the chest or over a man's head, seen from the bar side first; posters and the dart board hang there."""
    high = (1.2, 2.5, 1.2)[k - 3]
    x, n = .2, 0
    while x < long - .25:
        w = m.pick((.16, .2, .24))
        board(m, "paint", (x, -.02, .04), (min(x + w, long - .2) - .006, .02, high + m.rnd(-.02, .02)), .003, tint=m.pick((TEAL, TEAL, "#6fae9f", CREAM, RED, GOLD) if high > 2 else (TEAL, "#6fae9f", TEAL)), vary=.08)
        x, n = x + w, n + 1
    for z in (.3, high - .2):
        box(m, "bare", (.1, .02, z), (long - .1, .07, z + .09), bevel=.006, cut=3)
    if high < 2:
        box(m, "varnish", (.15, -.24, high + .02), (long - .15, .1, high + .06), bevel=.01, cut=2)
        return
    props.hang(m, "dartboard", 1.5, 1.73, -.06, light=False)
    with m.at(1.5, -.021, 1.73, tip=90):
        lathe(m, "rubber", [(.34, 0), (.34, .025), (0, .03)], seg=20, limit=45, tint="#2a2422")
    for s in ENDS:                                                  # its doors stand open, and on them is who owes whom a beer
        x = 1.5 + s * .62
        signs_more.chalkboard(m, ((("TITO", "butter"), ("501 | 340", "chalk"), ("180 | 95", "chalk")) if s < 0 else (("LUPE", "butter"), ("501 | 410", "chalk"), ("260 | 32", "chalk"))), x, 1.73, .46, .8, -.02)
    signs_more.posted(m, 3.9, 1.55, 1.9, 1.3, 7, y=-.03)


def _rail(m, long):
    """A shelf to lean on, in front of it the view."""
    for x in (.9, long / 2, long - .9):
        beam(m, "gloss", (x, 0, 0), (x, 0, 1.0), .07, .07, up=(0, 1, 0), bevel=.006, tint=RED)
    box(m, "varnish", (.2, -.16, 1.0), (long - .2, .16, 1.045), bevel=.01, cut=2)
    for z in (.35, .68):
        box(m, "gloss", (.2, -.02, z), (long - .2, .02, z + .09), bevel=.004, tint=TEAL, cut=2)


def _name(m):
    """The name over the way in, on the lowest roof, and a board that says what the fish is today."""
    a, b = sides(8.35)[2]
    with m.along(a, b):
        mid = math.dist(a, b) / 2
        for s in ENDS:
            beam(m, "iron", (mid + s * 1.9, .25, 3.3), (mid + s * 1.9, .25, 4.5), .05, .05, up=(0, 1, 0), bevel=0, tint="charcoal")
            beam(m, "iron", (mid + s * 1.9, .25, 4.35), (mid + s * 1.9, 1.3, 3.95), .04, .04, bevel=0, tint="charcoal")
        with m.at(mid, .2, 0):
            signs.neon(m, "TIN PAGODA", .5, "red", x=0, z=4.1, low="aqua", lights=False)
    with m.at(1.0, 7.5, FLOOR, turn=172, tip=-11):
        for s in ENDS:
            beam(m, "varnish", (s * .33, .02, 0), (s * .33, .02, 1.15), .04, .03, up=(0, 1, 0), bevel=.004)
        signs_more.chalkboard(m, (("HOY PARGO", "butter"), ("AYER PARGO", "chalk"), ("RON FRIO | 3", "chalk")), 0, .72, .62, .8)
        box(m, "ply", (-.31, -.003, .32), (.31, .03, 1.12), bevel=.003)
    with m.at(1.0, 7.5, FLOOR, turn=172), m.at(0, .44, 0, tip=11):
        for s in ENDS:
            beam(m, "varnish", (s * .33, .0, 0), (s * .33, .0, 1.15), .04, .03, up=(0, 1, 0), bevel=.004)
        box(m, "varnish", (-.33, -.012, .3), (.33, .012, .36), bevel=.003)
    with m.at(-6.2, .75, FLOOR, turn=-90):
        barroom.jukebox(m, 0, 0, 0, 0)
    with m.at(-5.3, -3.4, FLOOR):
        barroom.drum_table(m, 0, 0, 0, 20, RED, plain=True)
    with m.at(5.4, -4.3, FLOOR):
        barroom.drum_table(m, 0, 0, 0, 60, GOLD, plain=True)


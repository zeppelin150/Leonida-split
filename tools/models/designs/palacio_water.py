"""The pools of the Palacio del Sol: water in the shape of nothing in particular, its edge of cut stone, its painted floor, a deck of paving round it that reaches down to
solid ground. Nobody has cut the ground, so the floor lies just over it and is painted to look deep, and the water stands a finger over the deck behind its raised stones."""
import math

import numpy as np

from parts.mouldings import blocks
from parts.plants import bush, hedge
from parts.plants_more import palm
from shop.colour import tint as light
from shop.mesh import unit

from .palacio_kit import TURQUOISE, WHITE

DECK, WATER, FLOOR, STONE = .22, .28, .05, .36             # how high each lies


class Lagoon:
    """One pool's outline: the line of its water, its stones and its deck, all counted round from 0 to 30 as on the plan of the resort."""

    def __init__(self, n, w=64., d=44.):
        self.n, self.w, self.d = n, w, d

    def line(self, t, rx, ry, wob):
        t = np.asarray(t, float)
        return np.column_stack([np.cos(t * math.tau / 30) * rx * (1 + wob * np.sin(t * .63 + self.n)), np.sin(t * math.tau / 30) * ry * (1 + wob * np.cos(t * .42 + self.n * 2))])

    def whole(self, wanted, count):
        """A line round it that closes: the plan's waves don't quite meet where they began, which the last part of it makes up for."""
        t = np.linspace(0, 30, count + 1)
        p, first = self.line(t, *wanted), self.line([0.], *wanted)[0]
        late = np.clip((t - 28) / 2, 0, 1)[:, None]
        return t, p + (first - p[-1]) * late

    def edge(self, count=180):
        return self.whole((self.w * .42, self.d * .40, .10), count)

    def rim(self, count=180):
        return self.whole((self.w / 2, self.d / 2, .02), count)

    def spot(self, t, out, half):
        """Like at, but never so far out that something which reaches half its depth further would hang over the outer line."""
        rim, k = self.rim(360)[1], 0
        away = outward(rim)
        for k in np.arange(out, 0, -.05):
            p = np.array(self.at(t, k + half + .12)[:2])
            j = np.argmin(np.hypot(*(rim - p).T))
            if (p - rim[j]) @ away[j] < 0:
                break
        return self.at(t, k)

    def at(self, t, out=0.):
        """A spot so many metres out from the water's edge at t, and the way out there in degrees from +y."""
        p = self.line([t - .05, t, t + .05], self.w * .42, self.d * .40, .10)
        way = unit(p[2] - p[0])
        normal = np.array([way[1], -way[0]])
        return (*(p[1] + normal * out), math.degrees(math.atan2(-normal[0], normal[1])))


def outward(p):
    """The way out at each point of a closed line whose first point is its last."""
    way = np.gradient(np.vstack([p[-2], p, p[1]]), axis=0)[1:-1]
    return unit(np.column_stack([way[:, 1], -way[:, 0]]))


def level(p, z):
    return np.column_stack([p, np.broadcast_to(z, len(p))])


def basin(m, pool, deep, shallow="#bfeee6", dark="#2b93ad", wet="#5fcfd2"):
    """Its floor and its water. deep(x, y) says from 0 to 1 how deep a place looks."""
    _, p = pool.edge(90)
    rows = np.array([1., .92, .8, .62, .4, .2, 0.])
    net = np.stack([level(p * s, FLOOR) for s in rows])
    share = np.clip(deep(net[..., 0], net[..., 1]), 0, 1)[..., None] * np.clip((1.02 - rows) * 5, .15, 1)[:, None, None]
    m.grid("pooltiles", net, tint=(light(shallow) + (light(dark) - light(shallow)) * share).reshape(-1, 3))
    m.grid("water", np.stack([level(p * s, WATER) for s in rows]), tint=wet, fade=(.50 + .22 * share).reshape(-1))


def stones(m, pool, gaps=(), paint="#efe4cf", band=TURQUOISE, stuff="stone", wide=.45, count=150):
    """The coping: each stone in its own shade, rounded over the water, a band of small tiles under it. gaps are the stretches (from, to) without it."""
    t, p = pool.edge(count)
    out = outward(p)
    keep = np.flatnonzero(~np.any([np.zeros(count, bool), *[(a <= t[:-1]) & (t[:-1] <= b) for a, b in gaps]], axis=0))
    line = [(-.03, .30), (-.04, .345), (0, STONE), (wide, STONE - .01), (wide, DECK - .02)]
    nose = p[None] + out[None] * np.array(line)[:, :1, None]
    nose = np.dstack([nose, np.repeat(np.array(line)[:, 1:], len(p), 1)])
    a, b = nose[:, :-1][:, keep], nose[:, 1:][:, keep]
    q = np.stack([b[:-1], a[:-1], a[1:], b[1:]], 2)
    tone = light(paint) * m.dice.normal(1, .06, (len(keep), 1))
    m.quads(stuff, q.reshape(-1, 4, 3), tint=np.broadcast_to(tone[:, None], q.shape).reshape(-1, 3))
    low, top = level(p, FLOOR), level(p, .31)
    m.quads("pooltiles", np.stack([low[1:], low[:-1], top[:-1], top[1:]], 1)[keep], tint=band)
    ends = [(int(np.searchsorted(t, a)), 1) for a, _ in gaps] + [(int(np.searchsorted(t, b, "right")), -1) for _, b in gaps]
    for k, turn in ends:                                         # where it gives way to sand
        r = np.array([level(p[k:k + 1] + out[k:k + 1] * far, z)[0] for far, z in [(-.0, FLOOR), *line]])
        m.put(stuff, r, [(0, j, j + 1)[::turn] for j in range(1, len(r) - 1)], tint=paint)


def under_water(m, pool, spots):
    """Long lamps in the wall under the water, and the pale light they throw on the floor before them: they only glow."""
    for t in spots:
        x, y, turn = pool.at(t, -.012)
        with m.at(x, y, 0, turn=turn):
            m.quads("led", [[(-.32, 0, .11), (.32, 0, .11), (.32, 0, .21), (-.32, 0, .21)]], tint="#dffcf4")


def deck(m, pool, wide=.45, paints=("#e9cfae", "#f1e4cf", "#f1e4cf", "#e3c3a0", "#f1e4cf"), stuff="paving", skirt="#dcc8ac"):
    """Paving from the stones to the outer line in rings of two colours, and the wall under that."""
    _, p = pool.edge(120)
    _, q = pool.rim(120)
    p = p + outward(p) * (wide - .03)
    share = np.linspace(1, 0, len(paints) + 1)
    for a, b, paint in zip(share, share[1:], paints[::-1]):
        m.grid(stuff, np.stack([level(p + (q - p) * s, DECK) for s in (a, b)]), tint=paint)
    m.grid("stucco", np.stack([level(q, -2.), level(q, -.6), level(q, DECK - .1)]), tint=skirt)
    far = q + outward(q) * .06
    m.grid("stone", np.stack([level(far, DECK - .12), level(far, DECK + .03), level(q - outward(q) * .25, DECK + .03), level(q - outward(q) * .25, DECK - .02)]), tint="#efe4cf"), m.grid("stone", np.stack([level(q, DECK - .12), level(far, DECK - .12)]), tint="#efe4cf")


def beach(m, pool, a, b, reach=3.0, paint="#f3dfbb"):
    """Where the water runs out on sand: from the deck down under the surface between a and b."""
    count = round((b - a) * 7)
    t = np.linspace(a, b, count + 1)
    p = pool.line(t, pool.w * .42, pool.d * .40, .10)
    way = unit(np.gradient(p, axis=0))
    out = np.column_stack([way[:, 1], -way[:, 0]])
    end = np.minimum((t - a), (b - t))
    soft = np.clip(end / .9, 0, 1) ** .6
    prof = [(reach, .224), (reach - .5, .262), (1.4, .315), (.5, .312), (-.5, .285), (-1.8, .20), (-3.9, .125), (-4.1, -.04)]
    soft = np.clip(soft + .12 * np.sin(t * 9) * (soft < .99), 0, 1)
    rag = np.array([1., .7, .25, .1, .1, .3, .6, 1.])[:, None] * (.35 * np.sin(t * 5.1) + .22 * np.sin(t * 11.7 + 1))[None]
    net = np.stack([level(p + out * ((far * (.35 + .65 * soft if far > 0 else .06 + .94 * soft)) + r)[:, None], FLOOR - .05 + (z + .05 - FLOOR) * np.where(far < .2, np.minimum(1, soft * 1.7), 1.)) for (far, z), r in zip(prof, rag)])
    net[..., 2] += m.dice.normal(0, .006, net.shape[:2]) * (net[..., 2] > .24)
    wet = np.array([(1., 1., 1.), (1., 1., 1.), (1., 1., 1.), (.96, .96, .96), (.82, .84, .84), (.74, .86, .86), (.60, .86, .90), (.48, .82, .88)])[:, None]
    m.grid("sand", net, tint=(light(paint) * wet * np.ones((1, count + 1, 1))).reshape(-1, 3))


def planter(m, x, y, rx, ry, high=.75, paint=WHITE, flowers=("hibiscus", "ixora", "croton"), tree=0., turn=0., ring=.95, z=DECK):
    """A raised bed with a rounded edge one can sit on, full of bushes, perhaps with a palm. 700 triangles without it."""
    a = np.linspace(0, math.tau, 25)
    around = lambda d: np.column_stack([(rx + d) * np.cos(a), (ry + d) * np.sin(a)])
    with m.at(x, y, z, turn=turn):
        m.grid("stucco", np.stack([level(around(0), -.05), level(around(0), high - .1)]), tint=paint)
        m.grid("smooth", np.stack([level(around(0), high - .1), level(around(.07), high - .09), level(around(.07), high), level(around(-.24), high), level(around(-.24), high - .14)]), tint=WHITE)
        m.put("soil", [(0, 0, high - .08), *level(around(-.24), high - .12)], [(0, j, j + 1) for j in range(1, 25)], np.repeat([(0, 0, 1.)], 26, 0))
        n = max(5, round(math.pi * (rx + ry) / 1.45))
        for k in range(n):
            t = math.tau * k / n
            with m.at(rx * .64 * math.cos(t), ry * .64 * math.sin(t), high - .12):
                bush(m, m.pick(flowers), ring, ring * .8, plain=True)
        if tree:
            palm(m, tree, (m.rnd(-.5, .5), m.rnd(-.3, .3)), long=2.1, z=high - .15, plain=True)


def hedges(m, pool, stretches, high=.8, inset=.7):
    """Green along the outer line, in stretches (from, to) of it, which hides the service lane and shuts out the wind."""
    for a, b in stretches:
        p = pool.line(np.linspace(a, b, max(2, round((b - a) * 1.6) + 1)), pool.w / 2 - inset, pool.d / 2 - inset, .02)
        with m.at(z=DECK):
            for p0, p1 in zip(p, p[1:]):
                hedge(m, p0, p1, high, .6, plain=True)


def jet(m, a, b, high, z0, z1, wide=.07):
    """An arc of water from a at z0 over its crest at high down to b at z1, as falling water goes, white where it breaks."""
    t = np.linspace(0, 1, 9)
    a, b = np.array(a, float), np.array(b, float)
    way = unit(b - a)
    h, d = max(high - z0, .01), z1 - z0
    speed = 2 * h + 2 * math.sqrt(max(h * h - h * d, 0))
    p = np.column_stack([a + (b - a) * t[:, None], z0 + speed * t - (speed - d) * t ** 2])
    w = np.array([-way[1], way[0], 0]) * np.linspace(.35 * wide, wide, 9)[:, None]
    m.both("glass", np.stack([p - w, p + w], 1), tint="#f2fbfb", fade=.7), m.both("glass", np.stack([p - (0, 0, wide * .5), p + (0, 0, wide * .5)], 1), tint="#f2fbfb", fade=.7)


def span(m, a, b, rise=.9, wide=1.5, wood="#d9b88a", rail=WHITE, z0=STONE, z1=STONE):
    """A footbridge that bends up from a to b: planks on two beams, posts, a rail of two bars and a rope of lamps that only glow."""
    a, b = np.array(a, float), np.array(b, float)
    long = float(np.hypot(*(b - a)))
    n = round(long / .30)
    high = lambda s: z0 + (z1 - z0) * s / long + rise * np.sin(math.pi * s / long)
    with m.at(*a, 0, turn=math.degrees(math.atan2(*(b - a)[::-1]))):
        for k in range(n):
            s0, s1 = long * k / n, long * (k + 1) / n
            za, zb, tone = high(s0), high(s1), m.rnd(.86, 1.08)
            m.quads("paint", [[(s0, -wide / 2, za), (s1, -wide / 2, zb), (s1, wide / 2, zb), (s0, wide / 2, za)]], tint=light(wood) * tone)
            m.quads("paint", [[(s0, -wide / 2, za - .05), (s1, -wide / 2, zb - .05), (s1, -wide / 2, zb), (s0, -wide / 2, za)], [(s1, wide / 2, zb - .05), (s0, wide / 2, za - .05), (s0, wide / 2, za), (s1, wide / 2, zb)]], tint=light(wood) * tone * .9)
        _rails(m, long, high, wide, light(wood), rail)


def _rails(m, long, high, wide, wood, rail):
    """What the planks lie on, and on each side two bars, posts, and a lamp on every other post."""
    at = np.linspace(0, long, round(long / .30) + 1)                                                  # under every plank's own edge
    m.grid("paint", np.stack([np.column_stack([at, np.full(len(at), v), high(at) - .05]) for v in (wide / 2, -wide / 2)]), tint=wood * .8)
    at = np.linspace(0, long, 15)
    for side in (-1, 1):
        y = side * (wide / 2 - .09)
        for stuff, paint, low, top, half in (("paint", wood * .7, -.28, -.045, .05), ("gloss", rail, .92, 1.0, .045), ("gloss", rail, .46, .51, .025)):
            net = np.stack([np.column_stack([np.clip(at, .1, long - .1), np.full(15, y + dy), high(at) + dz]) for dy, dz in ((-half, top), (-half, low), (half, low), (half, top), (-half, top))])
            m.grid(stuff, net[::-1], tint=paint)
        posts = np.linspace(.12, long - .12, max(3, round(long / 1.5)) + 1)
        foot = np.column_stack([posts, np.full(len(posts), y), high(posts)])
        blocks(m, "gloss", foot - (.06, .06, .3), foot + (.06, .06, 1.08), "klrft", rail)
        blocks(m, "led", foot[1::2] + (-.035, -.035, 1.08), foot[1::2] + (.035, .035, 1.17), "klrft", "#ffe3b0")

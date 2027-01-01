"""Shaped ground for the greens of Palm Grove: one net with sharp lines in it where the mower turned, where the fringe begins and where a bunker opens, and the raked sand in it.

Outlines are closed curves through a few points. Where the ground lies is told by Land.height, and everything that stands on it asks there.
The ground outside is the island's own lawn strip at .07; the edge lies a little over it and then goes down steeply, for where the land falls away.
"""
import math

import numpy as np

from parts.leaves import cards
from shop.colour import tint
from shop.mesh import unit
from shop.outline import grow, wound

LIP, DOWN = .1, 1.3                                          # how far the sand stands in from the bunker's edge; how far down the ground's own side goes
FAIRWAY = np.array([.64, .93, .80])                          # the lawn picture in this tint is the walkthrough's own fairway
LIGHT, DARK, TEE = (tint(c) for c in ("#9dc05c", "#86ad4b", "#8fb255"))          # the two ways a mower leaves the grass lying, and what many feet leave of it


def curve(points, n=8):
    """A closed smooth line through points, n steps from each to the next."""
    p = np.asarray(points, float)
    t = np.arange(n)[:, None] / n
    a, b, c, d = (np.roll(p, k, 0)[:, None] for k in (1, 0, -1, -2))
    q = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
    return q.reshape(-1, 2)


def within(q, loop):
    """Which points lie inside a closed line."""
    q, a = np.asarray(q, float), np.asarray(loop, float)
    b = np.roll(a, -1, 0)
    x, y = q[:, None, 0], q[:, None, 1]
    over = (a[:, 1] > y) != (b[:, 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        hit = x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1]) + a[:, 0]
    return (over & hit).sum(1) % 2 == 1


def away(q, loop):
    """How far points are from a closed line, less than nothing inside."""
    q, a = np.asarray(q, float), np.asarray(loop, float)
    e = np.roll(a, -1, 0) - a
    w = q[:, None] - a
    t = np.clip((w * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-12), 0, 1)
    far = np.linalg.norm(w - e * t[..., None], axis=-1).min(1)
    return np.where(within(q, loop), -far, far)


def soft(x):
    """From 0 to 1 without a corner at either end."""
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Bunker:
    """A hole in the grass with sand in it. loop is its edge, deep how far the sand lies under the lip at its foot, floor its middle above the land, lip how much the
    turf is raised round it, face where the steep side is (degrees) with how much more it is raised there."""

    def __init__(self, points, floor=.16, lip=.1, face=None, more=.5, rake=.16):
        self.loop, self.floor, self.lip, self.more, self.rake = wound(curve(points, 6)), floor, lip, more, rake
        self.middle, self.face = self.loop.mean(0), None if face is None else math.radians(face)

    def raised(self, q):
        """What the bunker adds to the ground round it: a roll of turf, higher where its face is."""
        far = np.maximum(away(q, self.loop), 0)
        up = self.lip * np.exp(-(far / .55) ** 2)
        if self.face is not None:
            way = q - self.middle
            look = np.clip((way[:, 0] * math.cos(self.face) + way[:, 1] * math.sin(self.face)) / np.maximum(np.linalg.norm(way, axis=1), 1e-9), 0, 1)
            up = up + self.more * look ** 1.5 * np.exp(-(far / 1.5) ** 2)
        return up


class Land:
    """The ground of one hole. edge, green: outlines; tiers: (x, y, radius, height) swellings in the putting surface; humps the same outside it; tee: a small flat place,
    (x, y, turn, w, d); worn: (x, y, radius) where so many have stood that the grass has gone brown."""

    def __init__(self, edge, green, bunkers, humps=(), tiers=(), tee=None, cup=(0, 0), stripes=(25, 1.15), worn=(), base=.42):
        self.edge, self.green, self.bunkers, self.humps, self.tiers = wound(curve(edge)), wound(curve(green, 7)), bunkers, humps, tiers
        self.cup, self.stripes, self.base, self.tee = np.array(cup, float), stripes, base, None
        self.fringe, self.worn = grow(self.green, .75), worn
        if tee:
            x, y, turn, w, d = tee
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            self.tee = np.array([(x + c * a - s * b, y + s * a + c * b) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])

    def height(self, x, y):
        """How high the ground is, without the holes of the bunkers."""
        q = np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)), -1).reshape(-1, 2)
        far, rim = away(q, self.green), -away(q, self.edge)
        z = .11 + (self.base - .11) * soft(1 - far / 3.2)
        for a, b, r, h in self.humps:
            z = z + h * soft(1 - np.hypot(q[:, 0] - a, q[:, 1] - b) / r) * soft(far / 1.4)
        for a, b, r, h in self.tiers:
            z = z + h * soft(1.3 * (1 - np.hypot(q[:, 0] - a, q[:, 1] - b) / r)) * soft(1 - far / 2.)
        for k in self.bunkers:
            z = z + k.raised(q) * soft(far / .9 + .15)
        if self.tee is not None:
            z = z + (.3 - z) * soft(1 - away(q, self.tee) / .7)
        z = .11 + (z - .11) * soft(rim / 1.3) + .03 * np.sin(q[:, 0] * 1.1) * np.sin(q[:, 1] * .9 + 1) * soft(far)
        return z.reshape(np.broadcast(np.asarray(x), np.asarray(y)).shape)

    def on(self, x, y):
        return float(self.height(x, y))

    def normals(self, q):
        e = .05
        dx = (self.height(q[:, 0] + e, q[:, 1]) - self.height(q[:, 0] - e, q[:, 1])) / (2 * e)
        dy = (self.height(q[:, 0], q[:, 1] + e) - self.height(q[:, 0], q[:, 1] - e)) / (2 * e)
        return unit(np.stack([-dx, -dy, np.ones(len(q))], -1))


# the net -------------------------------------------------------------------------------------------------------------------

def _mown(land):
    """Where the mower turned: lines across the green from edge to edge, with points along them for the ground to bend at."""
    (turn, wide), out = land.stripes, []
    a = math.radians(turn)
    way, side = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    p = land.green
    u, v = p @ side, p @ way
    for c in np.arange(math.ceil(u.min() / wide) * wide + .03, u.max(), wide):
        u2, v2 = np.roll(u, -1), np.roll(v, -1)
        hit = (u > c) != (u2 > c)
        at = np.sort(v[hit] + (c - u[hit]) * (v2[hit] - v[hit]) / (u2[hit] - u[hit]))
        for lo, hi in zip(at[::2], at[1::2]):
            t = np.linspace(lo, hi, max(2, round((hi - lo) / 1.5) + 1))
            out.append(side * c + way * t[:, None])
    return out


def _spots(m, land, gap=1.35):
    """Corners between the lines, closer together where the ground rises and falls round a bunker."""
    lo, hi = land.edge.min(0), land.edge.max(0)
    x, y = np.meshgrid(np.arange(lo[0], hi[0], gap), np.arange(lo[1], hi[1], gap))
    q = [np.stack([x, y], -1).reshape(-1, 2) + m.dice.uniform(-.3, .3, (x.size, 2)) * gap]
    q += [grow(k.loop, by)[::step] for k in land.bunkers for by, step in ((.35, 1), (.8, 2), (1.5, 3))]
    q += [np.array([(a + r * k * math.cos(t), b + r * k * math.sin(t)) for k in (.35, .7, 1.05) for t in np.arange(7) * math.tau / 7 + k * 4]) for a, b, r in land.worn]
    q = np.concatenate(q)
    lines = [land.edge, land.fringe, land.green, *(k.loop for k in land.bunkers)]
    keep = (away(q, land.edge) < -.3) & (away(q, land.green) > .3)
    for loop in lines[1:]:
        keep &= np.abs(away(q, loop)) > .24
    for k in land.bunkers:
        keep &= away(q, k.loop) > .24
    return q[keep]


def _lines(land, cup):
    """All the lines the net has to follow: corners, and which of them are joined."""
    loops = [land.edge, land.fringe, land.green, cup, *(k.loop for k in land.bunkers)] + ([land.tee] if land.tee is not None else [])
    pts, edges = [], []
    for loop, closed in [(q, True) for q in loops] + [(q, False) for q in _mown(land)]:
        first = len(pts)
        pts += list(loop)
        edges += [(first + k, first + (k + 1) % len(loop)) for k in range(len(loop) - (not closed))]
    return pts, edges


def ground(m, land, rough=FAIRWAY):
    """The grass: stripes on the green, a fringe, and the rough running out into the fairway's own colour. The cup and the bunkers stay open. 900 to 1,500 triangles."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    cup = land.cup + .06 * np.array([(math.cos(a), math.sin(a)) for a in np.arange(10) * math.tau / 10])
    pts, edges = _lines(land, cup)
    pts += list(_spots(m, land))
    q, _, t, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 1e-4)
    q, t = np.array([tuple(p) for p in q]), np.array([list(f) for f in t])
    mid = q[t].mean(1)
    keep = within(mid, land.edge) & ~within(mid, cup) & ~np.any([within(mid, k.loop) for k in land.bunkers], axis=0)
    t, mid = t[keep], mid[keep]
    green, fringe = within(mid, land.green), within(mid, land.fringe)
    a = math.radians(land.stripes[0])
    light = np.floor((mid @ (-math.sin(a), math.cos(a)) - .03) / land.stripes[1]) % 2 == 0
    tee = within(mid, land.tee) if land.tee is not None else green & False
    _piece(m, land, "mown", q, t[green & light], LIGHT), _piece(m, land, "mown", q, t[green & ~light], DARK)
    _piece(m, land, "mown", q, t[tee], TEE), _piece(m, land, "lawn", q, t[fringe & ~green], (.80, 1., .85))
    _piece(m, land, "lawn", q, t[~(fringe | tee)], rough, True)
    _side(m, land, rough)


def _piece(m, land, stuff, q, t, paint, wild=False):
    """Some of the triangles in one colour. The rough has darker and drier places in it, but none at the edge."""
    if not len(t):
        return
    some, t = np.unique(t, return_inverse=True)
    q, t = q[some], t.reshape(-1, 3)
    tone = np.tile(np.asarray(paint, float), (len(q), 1))
    if wild:
        x, y = q.T
        lump = np.sin(x * .9 + 2 * np.sin(y * .5)) * np.sin(y * .8 + 1.3 * np.sin(x * .6)) * soft(-away(q, land.edge) / 2.5)
        tone = tone * (1 - .24 * np.clip(lump, 0, 1))[:, None] + np.clip(-lump, 0, 1)[:, None] * np.array([.22, .06, .0])
        for a, b, r in land.worn:
            much = np.clip(1.25 - np.hypot(x - a, y - b) / r, 0, 1)[:, None] * m.dice.uniform(.55, 1, (len(q), 1))
            tone = tone * (1 - much) + np.array([1., .72, .62]) * much
    m.put(stuff, np.concatenate([q, land.height(*q.T)[:, None]], 1), t, land.normals(q), q + m.slide(), tint=np.clip(tone, 0, 1))


def _side(m, land, rough):
    """From the edge down into the earth, for where the island falls away from the green."""
    rings = [(0, 0.), (.45, -.07), (.7, -.35), (.95, -DOWN)]
    line = np.concatenate([land.edge, land.edge[:1]])
    z = land.height(*line.T)
    p = np.stack([np.concatenate([np.concatenate([g := grow(land.edge, by), g[:1]]), (z + down)[:, None]], 1) for by, down in rings[::-1]])
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    uv = np.stack(np.broadcast_arrays(run[None], np.array([-1.7, -.8, -.45, 0])[:, None]), -1)
    m.grid("lawn", p, None, uv, tint=np.tile(rough, (p[..., 0].size, 1)))


# the sand --------------------------------------------------------------------------------------------------------------------

def sand(m, land, bunker, paint="#fff6e4", steps=(), bare=False):
    """A bunker: the turf hanging over its edge, a strip of earth under it, the sand lying up against that, raked in rings. steps are places (x, y) where a foot has gone in.
    About 24 triangles for every step of its edge and ring."""
    top, inner = bunker.loop, grow(bunker.loop, -LIP)
    close = lambda q: np.concatenate([q, q[:1]])
    high = land.height(*top.T)
    foot = np.minimum(np.maximum(bunker.floor + .12, high - .34 - .45 * np.maximum(high - .5, 0)), high - .07)
    edge, low = np.column_stack([top, high]), np.column_stack([inner, foot])
    under, cut = np.column_stack([grow(top, -.05), high - .035]), np.column_stack([grow(top, -.055), foot + (high - foot) * .42])
    if not bare:
        m.grid("soil", np.stack([close(low), close(cut)])[:, ::-1], tint="#c9b48c")
        m.grid("lawn", np.stack([close(cut), close((cut + under) / 2 - (0, 0, .01)), close(under), close(edge)])[:, ::-1], tint=np.repeat(np.array([(.34, .48, .4), (.44, .64, .5), (.58, .85, .7), FAIRWAY]), len(top) + 1, 0))
    rings = max(5, round(float(np.linalg.norm(inner - bunker.middle, axis=1).mean()) / bunker.rake))
    share = np.linspace(0, 1, rings + 1)[:, None, None]
    q = bunker.middle + (close(inner) - bunker.middle) * (1 - share)
    bowl = (1 - share[..., 0]) ** 2.2
    z = bunker.floor + (close(foot) - bunker.floor) * bowl
    for x, y in steps:
        z = z - .05 * np.exp(-((q[..., 0] - x) ** 2 + (q[..., 1] - y) ** 2) / .02)
    low = np.where(np.arange(rings + 1) % 2, .016, -.004)[:, None]
    p = np.concatenate([q, (z + low)[..., None]], -1)
    tone = np.repeat(np.where(np.arange(rings + 1) % 2, 1., .80)[:, None] * tint(paint), len(top) + 1, 0) * m.dice.uniform(.96, 1., (p[..., 0].size, 1))
    m.grid("sand", p, None, q * 1.3, tint=tone)
    bunker.sand = lambda x, y: bunker.floor + .02
    if not bare:
        _overhang(m, land, top, high, inner)


def _overhang(m, land, top, high, inner):
    """Grass hanging over the lip, which no mower reaches."""
    out = np.column_stack([unit(inner - top), np.zeros(len(top))])
    spots = []
    for k in range(len(top)):
        a, b = np.append(top[k], high[k]), np.append(top[(k + 1) % len(top)], high[(k + 1) % len(top)])
        for t in np.arange(0, 1, .24 / max(.01, np.linalg.norm(b - a))):
            spots.append((a + (b - a) * t, out[k]))
    root, way = (np.array(q) for q in zip(*spots))
    lean = m.dice.uniform(-.3, .9, len(root))[:, None]
    grow_ = unit(way + np.array([0, 0, 1.]) * lean + m.dice.normal(0, .25, way.shape))
    cards(m, "grass", root - way * .05 - (0, 0, .03), grow_, unit(np.cross(np.cross(grow_, (0, 0, 1.)), grow_)) + 1e-6, m.dice.uniform(.16, .3, len(root)), .34, droop=.9,
          tone=m.dice.uniform(.95, 1.3, len(root)), centre=root - (0, 0, 3.), bent=.9)


def tufts(m, land, n=90, size=.19, clear=(), tall=()):
    """Long grass in the rough, in bunches, thickest beside the bunkers, on the swellings and along the edge; clear: places (x, y, r) with none. 20 triangles each.
    tall: drifts (x, y, r, how many) of the knee-high grass with pale heads that is planted where nobody is meant to play from."""
    lo, hi = land.edge.min(0), land.edge.max(0)
    q = m.dice.uniform(lo, hi, (n * 14, 2))
    near, rim = np.min([away(q, k.loop) for k in land.bunkers], axis=0), away(q, land.edge)
    wish = .05 + np.exp(-((near - .5) / .6) ** 2) + sum(np.exp(-np.hypot(*(q - (a, b)).T) ** 2 / r ** 2) for a, b, r, h in land.humps) * .7
    wish = wish * (.4 + .6 * (np.sin(q[:, 0] * 1.7 + 1) * np.sin(q[:, 1] * 1.5) > -.1)) + .6 * np.exp(-((rim + .35) / .3) ** 2)
    keep = (near > .12) & (rim < -.1) & (away(q, land.fringe) > .25) & (m.dice.random(len(q)) < wish * .6) & _free(land, q, clear)
    blades(m, land, q[keep][:n], size)
    far = [np.column_stack([x + r * (k := m.dice.random(c) ** .6) * np.cos(a := m.dice.uniform(0, math.tau, c)), y + r * k * np.sin(a)]) for x, y, r, c in tall]
    if far:
        q = np.concatenate(far)
        q = q[(away(q, land.edge) < .2) & _free(land, q, clear)]
        _clumps(m, land, q, ("oats",), .85, 4, 1 / 3), _clumps(m, land, q + m.dice.normal(0, .2, q.shape), ("grass", "straw"), .42, 3)


def blades(m, land, spots, size=.15, each=10):
    """Bunches of single blades in the colour of the ground they stand on, which pictures of grass can't take: those turn black beside a lawn in the sun.
    Two triangles a blade, one for either side, both lit as the ground is."""
    n = len(spots) * each
    a, lean = m.dice.uniform(0, math.tau, n), m.dice.uniform(.15, .95, (n, 1))
    out = np.column_stack([np.cos(a), np.sin(a), 0 * a])
    q = np.repeat(spots, each, 0) + out[:, :2] * m.dice.uniform(.01, .07, (n, 1))
    root, up = np.column_stack([q, land.height(*q.T) - .015]), np.repeat(land.normals(spots), each, 0)
    long = size * np.repeat(m.dice.uniform(.6, 1.35, len(spots)), each)[:, None] * m.dice.uniform(.6, 1.1, (n, 1))
    side = np.column_stack([-np.sin(a), np.cos(a), 0 * a]) * .014
    p = np.stack([root - side, root + side, root + unit(up + out * lean) * long], 1)
    face = unit(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]))
    dry = (m.dice.random((n, 1)) < .18) * 1.
    tone = (np.array([.24, .44, .12]) * (1 - dry) + np.array([.62, .55, .27]) * dry) * m.dice.uniform(.7, 1.15, (n, 1))
    paint = (tone[:, None] * np.array([.55, .55, 1.25])[None, :, None]).reshape(-1, 3)
    k = np.arange(n)[:, None] * 3
    for turned, flat in (((0, 1, 2), face), ((1, 0, 2), -face)):
        lit = unit(up - flat * np.minimum((up * flat).sum(1, keepdims=True) - .12, 0))         # as near to the ground's own light as the side it looks to allows
        m.put("mown", p.reshape(-1, 3), k + np.array(turned), np.repeat(lit, 3, 0), tint=np.clip(paint, 0, 1))


def _free(land, q, clear):
    """Which spots are neither on the tee nor where something stands."""
    keep = np.ones(len(q), bool) if land.tee is None else away(q, land.tee) > .3
    for x, y, r in clear:
        keep &= np.hypot(q[:, 0] - x, q[:, 1] - y) > r
    return keep


def _clumps(m, land, q, names, size, ways, slim=1.3):
    """Cards standing round each spot, drawn from both sides. They take the light as the ground under them does, or they would stand black on it."""
    for k, name in enumerate(names):
        some = np.repeat(q[k::len(names)], ways, 0)
        if not len(some):
            continue
        a = m.dice.uniform(0, math.tau, len(some))
        side = np.stack([np.cos(a), np.sin(a), np.zeros(len(a))], -1)
        root = np.column_stack([some, land.height(*some.T) - .03]) + side * size * .12
        way = unit(side * m.dice.uniform(.15, .55, (len(some), 1)) + (0, 0, 1))
        long = size * m.dice.uniform(.65, 1.25, len(some))
        cards(m, name, root, way, unit(np.cross(way, np.cross(side, way))), long, long * slim, tone=m.dice.uniform(.95, 1.35, len(some)), centre=root - (0, 0, 3.), bent=.88, droop=.25, both=True)

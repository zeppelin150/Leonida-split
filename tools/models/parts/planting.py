"""Beds of any shape, grown full in one call: shrubs that run into each other against a wall, taller plants standing up out of them and low ones straying over
the edge; and ground cover for the shade under trees and stairs.

An outline is points in the floor, in either direction, and may bend inwards. Everything is drawn in the frame it is given. plain=True is the light form.
Beds that run straight along a wall with a plant for every place are gardens.bed; single plants are in plants.py, plants_more.py and gardens.py.
"""
import math

import numpy as np

from parts import gardens, plants, plants_more
from parts.names import Names
from parts.plants import UP, cards
from shop.mesh import unit
from shop.outline import fill, grow
from shop.solids import box, panel

MIXES = Names("mixes of plants", {          # what grows in heaps and how much of each, what stands up out of them, and what creeps over the edge
    "yard": ("button 3 hibiscus 3 glossy 2 croton 2 vine 1", "banana areca palmetto", "periwinkle fern arrow grass"),
    "wild": ("button 3 twiggy 2 seagrape 2 vine 3", "palmetto palmetto young", "weed straw dock tuft grass"),
    "shade": ("schefflera 3 glossy 2 hibiscus 1", "leafy ti banana", "fern fern arrow"),
    "beach": ("seagrape 4 button 2", "agave palmetto yucca", "straw tuft grass oats"),
    "show": ("croton 3 glossy 3 oleander 1 button 1", "ti areca agave", "periwinkle geranium"),
})
SPRAY = {"button": .36, "twiggy": .4, "glossy": .38, "hibiscus": .4, "croton": .42, "seagrape": .48, "oleander": .46, "vine": .42, "schefflera": .44, "ivy": .36}
FLOWERS = {"hibiscus": ("redflower", 5), "glossy": ("ixora", 12)}          # on some heaps of these, so many to a square metre
STANDING = {       # what stands up out of a bed: how high it is for the height of the shrubs, and how to draw it
    "banana": (1.75, lambda m, h, plain: plants.banana(m, h, 1, plain=True)),
    "areca": (1.5, lambda m, h, plain: plants.areca(m, h, 2 if plain else 3, plain=True)),
    "palmetto": (1.1, lambda m, h, plain: plants_more.palmetto(m, h * 1.1, h, 2 if plain else 3, plain=True)),
    "young": (1.3, lambda m, h, plain: _young(m, h, 5 if plain else 8)),
    "leafy": (.85, lambda m, h, plain: gardens.leafy(m, "monstera", h * .8, 6 if plain else 9, h * .42, plain=True)),
    "ti": (.9, lambda m, h, plain: gardens.spiky(m, "ti", h * 1.2, h * .35, plain=True)),
    "agave": (.7, lambda m, h, plain: gardens.spiky(m, "agave", h * 1.9, plain=True)),
    "yucca": (.9, lambda m, h, plain: gardens.spiky(m, "yucca", h * 1.3, h * .4, plain=True)),
}


def _young(m, high, count):
    """A young palm that has no trunk yet: feathers straight out of the ground. 12 triangles each."""
    for k in range(count):
        way = plants_more.toward(k * plants_more.GOLDEN, math.atan(m.rnd(.9, 2.4)))
        plants_more.feather(m, (0, 0, 0), way, high * m.rnd(1., 1.25), high * .5, m.rnd(.7, 1.2), .7, tone=m.rnd(.75, 1.), plain=True)


class Bed:
    """Spots all over an outline, and how far in from its free sides each one is: 0 at the edge, 1 as far in as it matters. back: the numbers of the sides
    that lean on a wall (0 runs from the first point to the second)."""

    def __init__(self, m, outline, back=()):
        q = np.asarray(outline, float)[:, :2]
        self.area = float(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)) / 2)
        if self.area < 0:
            q, back, self.area = q[::-1], [len(q) - 2 - k for k in back], -self.area
        self.q, self.back, step = q, {k % len(q) for k in back}, np.roll(q, -1, 0) - q
        self.out = np.stack([step[:, 1], -step[:, 0]], -1) / np.linalg.norm(step, axis=1, keepdims=True)
        self.free = [k for k in range(len(q)) if k not in self.back]
        lo, hi = q.min(0), q.max(0)
        p = lo + (hi - lo) * m.dice.random((int(200 * np.prod(hi - lo)) + 60, 2))
        self.spots = p = p[self.inside(p)]
        t = np.clip(((p[:, None] - q) * step).sum(-1) / (step ** 2).sum(1), 0, 1)
        far = np.linalg.norm(p[:, None] - q - step * t[..., None], axis=-1)[:, self.free or range(len(q))].min(1)
        self.share = np.clip(far / min(1.1, np.percentile(far, 97)), 0, 1)

    def inside(self, p):
        """Which points lie in the outline."""
        x, y, (ax, ay), (bx, by) = p[:, :1], p[:, 1:2], self.q.T, np.roll(self.q, -1, 0).T
        with np.errstate(divide="ignore", invalid="ignore"):
            cross = ((ay > y) != (by > y)) & (x < ax + (bx - ax) * (y - ay) / (by - ay))
        return cross.sum(1) % 2 == 1

    def sides(self):
        """Its free sides, each from one point to the next."""
        return [(self.q[k], self.q[(k + 1) % len(self.q)]) for k in self.free]

    def clear(self, p):
        """Which points are in front of the walls behind the bed."""
        return np.all([(p[:, :2] - self.q[k]) @ self.out[k] < -.03 for k in self.back] or [np.ones(len(p), bool)], 0)

    def apart(self, room, inner=0., most=10 ** 6):
        """Some of its spots, at least inner far in, none nearer to another than room allows, which is told how far in both are: x, y and how far in."""
        out, wide, far = [], room(self.share), np.full(len(self.spots), np.inf)
        for k in np.flatnonzero(self.share >= inner):
            if len(out) >= most:
                break
            if far[k] > 0:                                     # far: how much room is left between each spot and those taken
                out.append((*self.spots[k], self.share[k]))
                far = np.minimum(far, np.hypot(*(self.spots - self.spots[k]).T) - (wide + wide[k]) / 2)
        return out


def thicket(m, outline, mix="yard", high=1.3, back=(), dense=1., standing=.3, edge=1., rim=None, ground="soil", plain=False):
    """A bed of any outline, grown full: shrubs that run into each other, high in the middle or along a wall, taller plants standing up out of them, and low
    ones straying over the edge. 300 to 400 triangles a square metre (shade 500), 100 to 150 if plain.

    back numbers the sides that lean on a wall or a fence (0 runs from the first point to the second): there it stays high, and nothing grows through. mix is
    one of MIXES (yard, wild, shade, beach, show) or three lists written like those. high is how high the shrubs are; standing how many taller plants to a
    square metre; edge how thick the low ones are, 0 for none; rim sets stones, brick, scallop or timber round the free sides; ground is what lies under it
    all, or None.
    """
    bed, (shrubs, tall, low) = Bed(m, outline, back), (v.split() for v in MIXES.get(mix, mix))
    _ground(m, bed, ground, plain)
    for x, y, _ in bed.apart(lambda s: .9 + .2 * s, .55, round(bed.area * standing) if tall else 0):
        size, draw = STANDING[m.pick(tall)]
        with m.at(x, y, 0, turn=m.rnd(0, 360)):
            draw(m, high * size * m.rnd(.85, 1.1), plain)
    _shrubs(m, _heaps(m, bed, high, dense), shrubs, bed, high, plain)
    for a, b in bed.sides():
        if rim:
            gardens.kerb(m, rim, a, b, plain)
        if edge and low:
            _stray(m, a, b, low, high, edge, plain)


def _heaps(m, bed, high, dense):
    """The shrubs of a bed as round heaps: the further in the higher, and under a high one a lower one, or one would see through below it."""
    out = []
    for x, y, s in bed.apart(lambda s: high * (.26 + .2 * s) * 1.15 / dense):
        if s < .2 and m.chance(.3):
            continue                                           # gaps at the edge, where the ground shows
        r, top = high * (.17 + .15 * s) * m.rnd(.85, 1.15), high * (.34 + .62 * s ** .8) * m.rnd(.82, 1.08)
        out.append((x, y, max(top - r, r * .6), r))
        if top > 2.6 * r:
            way = plants_more.toward(m.rnd(0, 6.3), 0) * .35 * r
            out.append((x + way[0], y + way[1], r * .75, r * 1.05))
    return np.array(out or [(*bed.spots[0], high * .3, high * .3)])


def _shrubs(m, heaps, shrubs, bed, high, plain):
    """The leaves on the heaps of a bed. Neighbours are of one kind, as somebody planted them: a few at a time."""
    names, odds = shrubs[::2], np.array(shrubs[1::2], float)
    count = max(2, int(bed.area * .8) + 1)
    kinds = np.concatenate([m.dice.permutation(len(names)), m.dice.choice(len(names), count, p=odds / odds.sum())])[:count]     # each once before one comes again
    seeds = bed.spots[m.dice.integers(0, len(bed.spots), count)]
    group = np.linalg.norm(heaps[:, None, :2] - seeds, axis=-1).argmin(1)
    size = 1.45 if plain else 1.
    p, d, k = plants_more.spread(m, heaps, (.4 * size) ** 2 / (2.2 if plain else 2.5), 0., bed.clear)
    gloom, c = plants._gloom(heaps, high, .34), heaps[k, :3]
    for j in np.unique(group[k]):
        name, on = names[kinds[j]], group[k] == j
        long, look = SPRAY.get(name, .4) * size * min(1.1, .55 + .45 * high), (p[on], d[on], c[on])
        plants_more.sprays(m, name, *look, long, gloom, plain=plain)
        plants_more.shoots(m, name, *look, long, gloom, .05 if plain else .09)
        if name in FLOWERS and m.chance(.75):
            flower, many = FLOWERS[name]
            plants._flowers(m, [flower], *look, int(on.sum() * .06 * size ** 2 * many), plain)


def _stray(m, a, b, low, high, much, plain):
    """Low plants in loose bunches along one side of a bed, some inside and some over the edge; a bunch of one kind is about a metre long."""
    long = float(np.linalg.norm(b - a))
    out = np.array([b[1] - a[1], a[0] - b[0]]) / long
    t = np.sort(m.dice.random(int(long * much * (2.2 if plain else 3.6)) + 1))
    spots = np.column_stack([a + (b - a) * t[:, None] + out * m.dice.normal(-.08, .09, (len(t), 1)), np.zeros(len(t))])
    which = (np.floor(t * long / 1.1 + m.rnd(0, 9)) % len(low)).astype(int)
    for j in np.unique(which):
        mine = which == j
        _low(m, low[j], spots[mine], min(.42, .32 * high) * m.dice.uniform(.7, 1.25, mine.sum()), plain)


def _low(m, name, spots, size, plain):
    """Low plants of one kind, each a few leaves or sprays round its foot. A fern has more of them, which stand up in the middle and hang over outside."""
    if name != "fern":
        return gardens.tuft(m, name, spots, size, 2 if plain else 3, .7)
    ways = 5 if plain else 8
    i, foot = np.tile(np.arange(ways), len(spots)), np.repeat(spots, ways, 0)
    a, far = i * 2.4 + np.repeat(m.dice.uniform(0, 6.3, len(spots)), ways) + m.dice.normal(0, .2, len(i)), (i + .5) / ways
    out, long = np.stack([np.cos(a), np.sin(a), 0 * a], -1), np.repeat(size, ways) * (1.1 + .5 * far) * m.dice.uniform(.85, 1.1, len(i))
    cards(m, "fern", foot + out * .02, out + UP * (2.6 - 2.2 * far)[:, None], UP - out * .3, long, wide=long * (.5 if plain else .42), droop=.8 + far, rows=2,
          tone=.7 + .3 * far, rise=(.5, 1.), centre=foot - UP * .3, bent=.4)


def _ground(m, bed, stuff, plain):
    """The earth of a bed, a little above what is round it and sloping down to it at the sides, and dead leaves on it."""
    if not stuff:
        return
    points, triangles = fill(bed.q)
    m.put(stuff, np.column_stack([points, np.full(len(points), .025)]), triangles, np.tile((0., 0, 1), (len(points), 1)), points + 3.7, tint="#a08f78")
    rings = np.stack([np.column_stack([grow(bed.q, by), np.full(len(bed.q), z)]) for by, z in ((.05, 0), (0, .025))])[:, [*range(len(bed.q)), 0]]
    m.grid(stuff, rings, np.stack([unit(rings[0] - rings[1] + UP * .11), np.tile(UP, (len(bed.q) + 1, 1))]), rings[..., :2] + 3.7, tint="#a08f78")
    some = bed.spots[:int(bed.area * (3 if plain else 8))]
    with m.at(0, 0, .046):          # clear of a lawn that the bed may have been sunk into
        gardens._lie(m, "fallen", some)


CARPETS = Names("carpets of plants", {          # the plant, how far apart, how big, and whether its sprays lie along the ground
    "arrow": ("arrow", .24, .36, False), "fern": ("fern", .32, .36, False), "grass": ("grass", .2, .34, False), "periwinkle": ("periwinkle", .22, .32, False),
    "ivy": ("ivy", .21, .42, True), "pothos": ("vine", .21, .44, True), "sprigs": ("button", .2, .36, True),
})


def carpet(m, outline, kind="arrow", thick=1., back=(), ground="soil", plain=False):
    """Ground cover over an outline, thinner towards its free sides: arrow (arrow-shaped leaves for the shade), fern, grass, periwinkle, or ivy, pothos and
    sprigs, which creep along the floor. thick: how close it stands. 130 to 180 triangles a square metre, 30 to 60 if plain."""
    (name, room, size, creeps), bed = CARPETS[kind], Bed(m, outline, back)
    _ground(m, bed, ground, plain)
    spots = np.array([(x, y, 0, s) for x, y, s in bed.apart(lambda s: room * (1.25 - .25 * s) * (1.5 if plain else 1) / thick) if s > .06 or m.chance(.5)])
    size = size * (1.35 if plain else 1) * (.7 + .3 * spots[:, 3]) * m.dice.uniform(.85, 1.15, len(spots))
    if not creeps:
        return _low(m, name, spots[:, :3], size, plain)
    for j in range(1 if plain else 3):
        _creeping(m, name, spots[:, :3], size, .07 + .04 * j)


def _creeping(m, name, spots, size, lift):
    """Sprays that run along the floor, lying over each other like tiles."""
    a = m.dice.uniform(0, 6.3, len(spots))
    way = np.stack([np.cos(a), np.sin(a), m.dice.uniform(0, .35, len(spots))], -1)
    root = spots - way * (1, 1, .3) * size[:, None] * .45 + UP * lift
    cards(m, name, root, way, UP - way * .2, size, droop=m.dice.uniform(0, .4, len(spots)), fold=-.22, tone=m.dice.uniform(.7, 1., len(spots)), centre=spots - UP * .6, bent=.3)


# what hangs ---------------------------------------------------------------------------------------------------

def spill(m, line, kinds=("vine", "ivy"), long=1., thick=1., plain=False):
    """Plants that hang over the edge of a planter, a terrace or a flat roof: shoots that come up over it and bend down, and tails on the face below, long in one
    place and short in the next. line: points (x, y, z) along the edge, with the drop on the right hand. kinds: cells of the foliage picture (vine, ivy, button,
    periwinkle, fern), one after the other every metre and a half. long: how far down the longest reach. 90 triangles a metre, plain 33."""
    far = m.rnd(0, 9)
    for a, b in zip(np.asarray(line, float), np.asarray(line, float)[1:]):
        w = math.dist(a, b)
        x = m.dice.uniform(0, w, max(1, round(w * thick * (5.5 if plain else 9))))
        reach = long * (.55 + .45 * np.sin((x + far) * 1.7) * np.sin((x + far) * .61 + 1.)) * m.dice.uniform(.7, 1.1, len(x))
        which = np.floor((x + far) / 1.5 + m.dice.normal(0, .3, len(x))).astype(int) % len(kinds)
        with m.along(a[:2], b[:2]):
            for k in np.unique(which):
                on = which == k
                _hang(m, kinds[k], x[on], a[2] + (b[2] - a[2]) * x[on] / w, reach[on], plain)
        far += w


def _hang(m, name, x, z, reach, plain):
    """Shoots of one kind over an edge, in a wall's frame: up and out, then down; and tails that lie on the wall."""
    draw, n = m.dice.uniform, len(x)
    at = np.stack([x, draw(-.01, .16, n), z + .01], -1)
    way, face = np.stack([draw(-.5, .5, n), draw(-.9, -.4, n), draw(.1, .7, n)], -1), np.stack([draw(-.3, .3, n), draw(-.8, -.3, n), np.ones(n)], -1)
    cards(m, name, at, way, face, .34 + .45 * reach, droop=draw(1., 1.9, n), rows=2 if plain else 3, tone=draw(.75, 1., n), centre=at + (0, .3, -.4), bent=.4)
    at = np.stack([x + draw(-.2, .2, n), draw(-.07, -.02, n), z - draw(-.03, .2, n)], -1)
    way, face = np.stack([draw(-.25, .25, n), draw(-.2, -.02, n), np.full(n, -1.)], -1), np.stack([draw(-.3, .3, n), np.full(n, -1.), draw(0, .5, n)], -1)
    cards(m, name, at, way, face, .25 + .75 * reach, droop=draw(-.1, .3, n), rows=1 if plain else 2, tone=draw(.65, .92, n), rise=(.7, 1.), centre=at + (0, .5, .2), bent=.4)


GREENS = ("glossy", "ivy", "fern", "arrow", "schefflera", "croton", "grass")


def living_wall(m, w, h, kinds=GREENS, holes=(), dry=0., tray="charcoal", plain=False):
    """A hanging garden in a wall's frame, from 0, 0 to w, h: a dark felt back in a steel tray, and waves of plants rooted in it that grow up, out and over. holes:
    (left, bottom, right, top) of windows and signs to keep clear. dry: the share of it that has dried out, at its foot. 95 triangles a square metre, plain 55."""
    _tray(m, w, h, tray, holes)
    n = int(w * h * (12 if plain else 22))
    x, z = m.dice.uniform(.08, w - .08, n), m.dice.uniform(.02, h - .12, n)
    keep = ~np.any([(x > a - .12) & (x < c + .12) & (z > b - .3) & (z < d + .1) for a, b, c, d in holes] or [np.zeros(n, bool)], 0)
    wave = np.sin(x * .9 + 1.7 * np.sin(z * .55)) + .8 * np.sin(z * .8 - x * .45 + 1.) + m.dice.normal(0, .16, n)
    dead = z < h * dry * (.8 + .5 * np.sin(x * 1.3 + 1.) + .2 * np.sin(x * 7.))
    which = np.clip(((wave + 1.8) / 3.6 * len(kinds)).astype(int), 0, len(kinds) - 1)
    for k, name in enumerate(kinds):
        on = keep & ~dead & (which == k)
        _rooted(m, name, x[on], z[on], (.9 if name == "fern" else .62) * (1.4 if plain else 1.))
    some = keep & dead & (m.dice.random(n) < .55)
    _rooted(m, "straw", x[some], z[some], .5), _rooted(m, "wrack", x[some][::2], z[some][::2], .42)


def _tray(m, w, h, tint, holes):
    """The felt that living plants are rooted in, and the edges of the tray it lies in, round the holes in it too."""
    panel(m, "canvas", [(0, 0), (w, 0), (w, h), (0, h)], holes, -.09, 2., tint="#2f3a2a")
    for x0, z0, x1, z1, s in ((0, 0, w, h, 1), *((*hole, -1) for hole in holes)):
        for a, b, c, d in ((x0 - .05, z0 - .05, x1 + .05, z0), (x0 - .05, z1, x1 + .05, z1 + .05), (x0 - .05, z0, x0, z1), (x1, z0, x1 + .05, z1)):
            box(m, "steel", (a, -.15 if s > 0 else -.12, b), (c, 0, d), 0, 3., "f", tint=tint)


def _rooted(m, name, x, z, long):
    """Plants of one kind growing out of a wall at x, z: up and out at first, then over and down."""
    n, draw = len(x), m.dice.uniform
    if n:
        at = np.stack([x, np.full(n, -.07), z], -1)
        way = np.stack([m.dice.normal(0, .45, n), -draw(.35, .8, n), draw(.2, 1., n) * (-.3 if name == "fern" else 1.)], -1)
        face = np.stack([m.dice.normal(0, .3, n), -np.ones(n), draw(.2, .9, n)], -1)
        cards(m, name, at, way, face, long * draw(.75, 1.15, n), droop=draw(.1, .7, n), tone=draw(.72, 1., n), bent=.5, rows=2, centre=at + (0, .5, -.3))

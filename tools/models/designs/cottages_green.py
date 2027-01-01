"""What grows round the cottages from 02 on. The light bushes in parts.plants look clipped, and nobody here owns shears: these are canes that lean out of one
foot, bare at the bottom and leafy towards their ends, so that the wall shows through them."""
import math

import numpy as np

from parts import gardens, plants
from shop.mesh import unit
from shop.solids import floor, lathe

UP = np.array([0, 0, 1.])
SHRUBS = {          # which picture, how many canes, sprays on each, how long they are, flowers on it, and what the sun has done to its green
    "hibiscus": ("hibiscus", 6, 4, .42, "redflower pinkflower", None), "croton": ("croton", 5, 4, .42, None, None), "wild": ("vine", 6, 4, .48, None, (1., .93, .58)),
    "seagrape": ("seagrape", 5, 4, .5, None, None), "oleander": ("oleander", 5, 4, .52, None, None), "silver": ("button", 6, 4, .42, None, (1., 1., .9)),
    "ixora": ("glossy", 6, 4, .37, "ixora", None), "jasmine": ("vine", 6, 4, .42, "whitehead", None),
}


def growing(m, *rows):
    """Everything green beside a house: a kind, x, y, how wide along the wall, how high, and how deep if it is flatter than it is wide (x is its depth)."""
    for kind, x, y, wide, high, *deep in rows:
        with m.at(x, y):
            if kind in SHRUBS:
                shrub(m, kind, wide, high, *deep)
            else:
                TALL[kind](m, wide, high)


TALL = dict(banana=lambda m, w, h: plants.banana(m, h, plain=True), areca=lambda m, w, h: plants.areca(m, h, plain=True), fanpalm=lambda m, w, h: plants.fanpalm(m, h, plain=True),
            fern=lambda m, w, h: gardens.fern(m, w, plain=True), agave=lambda m, w, h: gardens.spiky(m, "agave", w, plain=True), arum=lambda m, w, h: gardens.leafy(m, "heart", h, 8, .42, plain=True))


def shrub(m, kind, wide=1.2, high=1., deep=None):
    """A loose bush, its canes leaning out of one foot. 250 to 350 triangles."""
    name, canes, each, size, flowers, tint = SHRUBS[kind]
    reach, size = np.array([(deep or wide) / 2, wide / 2, 0]), size * min(1.15, .55 + .45 * high)
    roots, ways, mids = [], [], []
    for k, turn in enumerate((np.arange(canes) + m.dice.normal(0, .22, canes)) * 2 * math.pi / canes + m.rnd(0, 6.3)):
        out, first = np.array([math.cos(turn), math.sin(turn), 0]) * reach, k == 0
        tip = out * m.rnd(.45, .8) * (.35 if first else 1) + UP * high * m.rnd(.55, .85) * (1.1 if first else 1)
        line = plants.bow(-UP * .05, tip, -.12, 4)
        plants.stalk(m, "bark", line, .011 + .007 * high, seg=3, tone=.75)
        t = np.linspace(.36, 1., each) + m.dice.normal(0, .04, each)
        way = unit(out * .9 + UP * .75 + m.dice.normal(0, .5, (each, 3)) * (1, 1, .35))
        way[-1] = unit(out * .5 + UP)
        roots.append(np.stack([np.interp(t, np.linspace(0, 1, 4), line[:, c]) for c in range(3)], -1)), ways.append(way)
        mids.append(np.repeat([out * .2 + UP * high * .35], each, 0))
    _leaves(m, name, *map(np.concatenate, (roots, ways, mids)), size, high, flowers, tint)


def _leaves(m, name, roots, ways, mids, size, high, flowers, tint):
    """The sprays of a shrub, each facing away from its middle, and flowers at the ends of some. They are folded like an open book, so that none is a
    blade when it is seen from its edge."""
    n = len(roots)
    face, long = np.cross(ways, m.dice.normal(0, 1, (n, 3))), size * m.dice.uniform(.75, 1.25, n)
    face = np.where(((face * (roots - mids)).sum(1) < 0)[:, None], -face, face) + UP * .3
    plants.cards(m, name, roots, ways, face, long, droop=m.dice.uniform(.1, .6, n), fold=.5, both=True, tone=lambda p: .58 + .42 * np.clip(p[..., 2] / high, 0, 1) ** .8,
                 centre=mids, bent=.75, tint=None if tint is None else np.tile(tint, (n, 1)))
    some, kinds = m.dice.choice(n, min(n, 9), replace=False), (flowers or "").split()
    for j, flower in enumerate(kinds):
        i = some[j::len(kinds)]
        plants.blooms(m, flower, roots[i] + ways[i] * long[i, None] * .8, ways[i] + unit(roots[i] - mids[i]), .055, -.4 if flower.endswith("flower") else .5)


def climbing(m, wide, high, kind, foot=.5, canes=5, sprays=14):
    """A light climber on a wall, in the wall's frame: canes that fan out from one root, and every spray sits on one of them. The one in parts.plants
    strews its leaves over the wall, and here and there a tuft hangs by itself. foot is where it comes out of the ground, between 0 and 1. 340 triangles."""
    t = np.linspace(0, 1, 6)
    for k in range(canes):
        rise, lean = high * m.rnd(.66, .96), .8 * wide * ((k + .5) / canes - foot)
        line = np.stack([wide * foot + lean * t ** .7 + .035 * np.sin(t * rise * 5 + 2 * k), np.full(6, -.03), t * rise - .06], -1)
        plants.stalk(m, "bark", line, .017, .4, 4, .8)
        u, out = m.dice.uniform(.1, 1, sprays) ** .75, m.dice.uniform(.02, .17, sprays)          # more of them the higher up
        at = np.stack([np.interp(u, t, line[:, c]) for c in range(3)], -1) + np.stack([m.dice.normal(0, .07, sprays), -out, np.zeros(sprays)], -1)
        way = unit(np.stack([m.dice.normal(0, .55, sprays), -m.dice.uniform(.1, .5, sprays), np.ones(sprays)], -1))
        face = np.stack([m.dice.normal(0, .35, sprays), -np.ones(sprays), m.dice.uniform(-.1, .5, sprays)], -1)
        size, green = .46 * m.dice.uniform(.7, 1.15, sprays) * (1.1 - .3 * u), np.arange(sprays) % 4 == 0
        for name, mine in ((kind, ~green), ("vine", green)):
            n = mine.sum()
            plants.cards(m, name, at[mine] - way[mine] * size[mine, None] * .5, way[mine], face[mine], size[mine], droop=m.dice.uniform(-.2, .5, n),
                         tone=.62 + .38 * (out[mine] / .17) * (.6 + .4 * u[mine]), centre=at[mine] * (1, 0, 1) + (0, .22, -.1), bent=.6)


def spill(m, line, thick, wide, colour="magenta", n=90, size=.46, away=(0, 0, 0)):
    """A bougainvillea grown over an eave: sprays over a line of points, a heap as thick and as wide round each as told, all looking out and up from it and
    their ends hanging. away is where it has no leaves, because the house is there. The light one in parts.plants shows its sheets edge-on at every bend."""
    line, t = np.asarray(line, float), np.sort(m.dice.uniform(0, 1, n))
    at = np.stack([np.interp(t, np.linspace(0, 1, len(line)), line[:, c]) for c in range(3)], -1)
    along = unit(np.gradient(at, axis=0) + 1e-6)
    d = m.dice.normal(0, 1, (n, 3)) + UP * .55 - np.asarray(away, float)
    d = unit(d - along * (d * along).sum(1, keepdims=True) * .6)
    far = np.interp(t, np.linspace(0, 1, len(wide)), wide)[:, None]
    root = at + d * (far, far, far * thick)[0] * m.dice.uniform(.35, .8, (n, 1))
    way = unit(np.cross(d, m.dice.normal(0, 1, (n, 3))) + d * .35 - UP * .25)
    for name, mine in ((colour, np.arange(n) % 4 > 0), ("vine", np.arange(n) % 4 == 0)):
        k = mine.sum()
        plants.cards(m, name, root[mine] - way[mine] * size * .35, way[mine], d[mine], size * m.dice.uniform(.8, 1.2, k), droop=m.dice.uniform(.3, .9, k), both=True,
                     tone=.62 + .38 * np.clip(d[mine][:, 2] * .6 + .6, 0, 1), centre=at[mine] - UP * .2, bent=.7)


def tyre_bed(m, x, y, tint="coral", plant="periwinkle", size=1., turn=0.):
    """A lorry's tyre laid flat, painted, filled with earth and planted. 190 triangles."""
    with m.at(x, y, turn=turn, size=size):
        ring = np.array([(.24, .15), (.3, .2), (.4, .18), (.43, .11), (.43, .05), (.38, -.02)])
        lathe(m, "paint", ring[::-1], seg=12, limit=60, tint=tint, vary=.06)
        floor(m, "soil", [(.28 * math.cos(a), .28 * math.sin(a)) for a in np.arange(8) * math.pi / 4], .15)
        with m.at(z=.15):
            BEDDED[plant](m)


def _low(name, size, n=5):
    return lambda m: gardens.tuft(m, name, [(.15 * math.cos(k * 2.4) * (k > 0), .15 * math.sin(k * 2.4) * (k > 0), 0) for k in range(n)], size, 3, .55)


BEDDED = dict(periwinkle=_low("periwinkle", .34), geranium=_low("geranium", .36), aloe=lambda m: gardens.spiky(m, "aloe", .62, plain=True), croton=lambda m: shrub(m, "croton", .6, .55),
              arum=lambda m: gardens.leafy(m, "heart", .55, 6, .36, plain=True))

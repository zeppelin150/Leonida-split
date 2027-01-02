"""What the small boats share: old coats of paint that show through, eyes on a bow, plates nailed over a split plank, nets in heaps, bamboo, cans."""
import math

import numpy as np

from parts import household, wear
from shop import letters
from shop.mesh import unit
from shop.outline import circle, fill
from shop.solids import beam, box, lathe, rod, tube

PROUD = -.017                                   # the lapped planks of a skiff stand so far out from her lines


def both(h, m, hang=False, **how):
    """A sheet for each of her sides, and +1 or -1: what to multiply y by there."""
    for left in (False, True):
        with h.sheet(m, left, hang, **how) as s:
            yield s, -1 if left else 1


def spot(s, stuff, outline, y=PROUD, **look):
    """A flat shape of paint on a sheet, its outline in x and z."""
    p, t = fill(np.asarray(outline, float))
    s.put(stuff, np.insert(p, 1, y, 1), t, np.tile((0., -1, 0), (len(p), 1)), p, **look)


def old_coat(m, h, tint, much=.5, down=(.07, .62), low=.3, ends=(.03, .93), stuff="wallpaint", y=PROUD):
    """An earlier paint showing where the last one has worn away: patches as long as a hand or an arm that run with the planks, most of them low down, where she is dragged up the beach.

    down: from how far under the rail to how far."""
    a, b = (h.long * (e - .5) for e in ends)
    x, z = np.linspace(a, b, 16), np.linspace(-down[1], -down[0], 5)
    for s, way in both(h, m, True):
        lumps = m.dice.random((len(z), len(x)))
        lumps = (lumps + np.roll(lumps, 1, 1) + np.roll(lumps, 2, 1)) / 3
        fade = .34 + much * (.1 + .95 * lumps) + low * .3 * np.linspace(1, 0, len(z))[:, None] ** 1.5
        fade[:, [0, -1]], fade[[0, -1]] = .3, np.minimum(fade[[0, -1]], .42)
        net = np.stack(np.broadcast_arrays(x[None] * way, y, z[:, None]), -1)[:, ::way]
        slide = m.dice.uniform(0, 5, 2)
        s.grid(stuff, net, uv=np.stack([net[..., 2] * 5.2, net[..., 0] * 2.3], -1) + slide, tint=tint, fade=np.clip(fade[:, ::way], 0, 1).ravel())


def called(m, h, text, port="", ink="navy", font="slab", high=.13, at=.2, drop=.16, low=.16, split=()):
    """Her name on both bows, and over her stern with her port under it, painted by hand before the last three seasons.

    split: the words for the left and the right half of her stern, row by row, where a motor hangs in the middle."""
    for s, way in both(h, m, True):
        letters.flat(s, "paint", [(ink, letters.moved(letters.lay(text, font, high), way * at * h.long, -drop - high))], PROUD - .004)
    with h.sheet(m, stern=True) as s:
        x, top = h.net[-1, 0, 0], h.net[-1, 0, 2]
        for k, row in enumerate(split):
            for words, side in zip(row, (-1, 1)):
                letters.flat(s, "paint", [(ink, letters.moved(letters.lay(words, font, high * (.8, .5)[k], fit=(x * .5, high * (.8, .5)[k])), side * x * .53, top - low - high * 1.15 * k))], -.006)
        for words, up, size in ((text, top - low, high * .85), (port, top - low - high * 1.05, high * .55)):
            if words and not split:
                letters.flat(s, "paint", [(ink, letters.moved(letters.lay(words, font, size, fit=(x * 1.45, size)), 0, up))], -.006)


def number(m, h, words, y, ink="navy", font="slab", high=.18, drop=.6):
    """Her registration on both sides, its middle at y, clear of scuppers and fenders."""
    for s, way in both(h, m, True):
        letters.flat(s, "paint", [(ink, letters.moved(letters.lay(words, font, high), way * y, -drop - high))], -.0075)


def splat(m, x, y, z, w, v, tint="#e6e2d6", much=.95):
    """What a bird leaves on a level place: white, ragged at the rim. 32 triangles. (The marks in the grime picture are dark whatever tint they get.)"""
    a, b = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 5))
    fade = np.clip(much * 1.15 - .8 * np.hypot(a, b) + m.dice.uniform(-.14, .14, a.shape), 0, 1)
    fade[[0, -1]] = fade[:, [0, -1]] = 0
    net = np.stack([x + a * w / 2, y + b * v / 2, np.full(a.shape, z)], -1)
    m.grid("wallpaint", net, uv=net[..., :2] * 3 + m.dice.uniform(0, 5, 2), tint=tint, fade=fade.ravel())


def runs(s, x, z, w, v, y=PROUD, tint="#e6e2d6"):
    """The same where it has run down a side: a tongue on a sheet, thick above, thinner and broken below."""
    a, b = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(1, 0, 7))
    fade = np.clip(.62 + .4 * (1 - b) - .55 * np.abs(a) ** 2 + s.dice.uniform(-.2, .2, a.shape), 0, 1)
    fade[[0, -1]] = fade[:, [0, -1]] = .1
    net = np.stack([x + a * w / 2 * (1 - .5 * b), np.full(a.shape, y), z - b * v], -1)
    s.grid("wallpaint", net, uv=np.stack([net[..., 0] * 5, net[..., 2] * 1.2], -1) + s.dice.uniform(0, 5, 2), tint=tint, fade=fade.ravel())


def eyes(m, h, y, z, size=.1, white="white", iris="navy", lid=None):
    """An eye on each bow, so that she finds her way home."""
    for s, way in both(h, m, cut=.09):
        leaf = lambda w, v: [(way * y + w * math.cos(a), z + v * math.sin(a) * abs(math.sin(a)) ** .4) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
        spot(s, "paint", leaf(size * 1.28, size * .8), PROUD, tint=lid or iris)
        spot(s, "paint", leaf(size * 1.05, size * .6), PROUD - .0015, tint=white)
        spot(s, "paint", circle(size * .44, 10) + (way * (y + size * .12), z), PROUD - .003, tint=iris)
        spot(s, "paint", circle(size * .15, 6) + (way * (y + size * .22), z + size * .16), PROUD - .0045, tint=white)


def band(m, h, tint, high, drop, y=PROUD - .0025):
    """A band of paint along both sides, drop under the rail."""
    a, b = -h.long * .478, h.net[-1, -1, 1] - .1
    for s, way in both(h, m, True):
        x = np.linspace(a, b, 15) * way
        x = x[::way]
        s.grid("paint", np.stack([np.stack([x, 0 * x + y, 0 * x + v], -1) for v in (-drop - high, -drop)]), tint=tint)


def quarters(m, h, tint):
    """A batten up each corner of her stern, over the ends of the planks."""
    for s in (1, -1):
        beam(m, "paint", h.net[32, 0] * (s, 1, 1) + (0, .012, -.01), h.net[48, 0] * (s, 1, 1) + (0, .012, .01), .05, .055, up=(0, 1, 0), bevel=.01, tint=tint)


def tin_patch(m, h, y, z, w=.34, v=.2, left=False, turn=4., stuff="zinc", tint=None):
    """A piece of a tin can or a roof nailed over a split plank, with rust under it."""
    with h.on(m, y, z, left), m.at(lean=turn):
        p = np.array([(-w / 2, -v / 2), (w / 2, -v / 2), (w / 2, v / 2), (-w / 2, v / 2)])
        for k, (a, b) in enumerate(zip(p, np.roll(p, -1, 0))):
            m.quads(stuff, [[(a[0], PROUD + .03, a[1]), (b[0], PROUD + .03, b[1]), (b[0] * .97, PROUD - .008, b[1] * .95), (a[0] * .97, PROUD - .008, a[1] * .95)]], tint=tint)
        m.quads(stuff, [[(a * .97, PROUD - .008, b * .95) for a, b in p]], tint=tint)
        for a in np.linspace(-.42, .42, 5):
            for s in (-1, 1):
                m.quads("rust", [[(a * w + i * .007, PROUD - .0095, s * v * .4 + j * .007) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]])
        wear.stain(m, "rustrun", 0, -v * .4, w * .8, .2, .5, PROUD - .002)


def net_heap(m, x0, x1, y0, y1, z, high, tint="#3f6d5a", floats=("orange", "white"), n=7, ropes=3, rows=(9, 11)):
    """A net dumped in the boat: a soft mound of folds, loose meshes over it, its head rope wandering through with the floats. 700 triangles."""
    u, v = np.meshgrid(np.linspace(-1, 1, rows[0]), np.linspace(-1, 1, rows[1]))
    shift = m.dice.uniform(0, 6, 4)
    folds = .16 * np.sin(u * 5 + v * 3 + shift[0]) + .13 * np.sin(v * 9 - u * 2 + shift[1]) + .09 * np.sin(u * 11 + shift[2]) + .07 * m.dice.uniform(-1, 1, u.shape)
    hump = .8 + .2 * np.cos((v + .25) * 3.1) - .12 * v
    dome = np.clip(1 - np.abs(u) ** 4, 0, 1) ** .6 * np.clip(1 - np.abs(v) ** 4, 0, 1) ** .6 * hump
    up = z + high * dome * (.84 + .72 * folds)
    at = lambda a, b: (np.interp(a, u[0], np.linspace(x0, x1, rows[0])), np.interp(b, v[:, 0], np.linspace(y0, y1, rows[1])))
    x, y = at(u, v)
    dark = np.clip(.62 + folds * 1.5, .25, 1.1)[..., None] * _light(tint)
    m.grid("canvas", np.stack([x, y, up - .025], -1), tint=dark.reshape(-1, 3))
    for lift in (.0, .03):
        wave = 1 + lift * 1.5
        m.grid("net", np.stack([x * wave, y, up + lift * dome], -1), uv=np.stack([x + lift * 9, y + folds * .8], -1) * 1.15, tint=tint, vary=.08)
    high_at = lambda a, b: np.interp(b, v[:, 0], [np.interp(a, u[0], row) for row in up]) + .035
    _head_rope(m, at, high_at, floats, n, ropes)


def _light(tint):
    from shop.colour import tint as light
    return light(tint)


def _head_rope(m, at, high_at, floats, n, ropes):
    """The rope that carries the floats, thrown over the heap to and fro and lying close on it."""
    b = np.linspace(-.84, .84, 13 * ropes)
    a = .6 * np.sin(b / .84 * ropes * 1.7 + m.rnd(0, 3)) + m.dice.uniform(-.05, .05, len(b))
    path = [(*map(float, at(i, j)), high_at(i, j)) for i, j in zip(a, b)]
    tube(m, "rope", path, .009, 4)
    for k in np.linspace(1, len(path) - 2, n).astype(int):
        with m.at(*path[k], turn=m.rnd(0, 180), tip=90 + m.rnd(-25, 25)):
            lathe(m, "plastic", [(0, -.07), (.045, -.05), (.056, 0), (.045, .05), (0, .07)], seg=7, limit=80, tint=m.pick(floats), vary=.1)


def bamboo(m, a, b, r=.03, tint="#d8c186", joints=6):
    """A cane from a to b, thinner at its tip, with its rings."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rod(m, "bare", a, b, r, 7, taper=.6, tint=tint)
    way = unit(b - a)
    for k in np.linspace(0, 1, joints + 2)[1:-1]:
        c, w = a + (b - a) * k, r * (1 - .4 * k) * 1.13
        rod(m, "bare", c - way * .012, c + way * .012, w, 7, tint="#8d7a4c")


def can(m, x, y, z, turn=0., tint="red", high=.34, w=.26, d=.17):
    """A fuel can: shouldered, with its handle and spout. 90 triangles."""
    with m.at(x, y, z, turn=turn):
        rings = [(1, 0), (1, .78), (.6, .96)]
        net = [[(s * w / 2 * k, t * d / 2 * k, high * v) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))] for k, v in rings]
        for j in range(4):
            m.grid("plastic", [[row[j], row[j + 1]] for row in net], tint=tint)
        m.quads("plastic", [net[-1][:4]], tint=tint)
        tube(m, "plastic", [(-w * .22, 0, high * .93), (-w * .2, 0, high * 1.13), (w * .1, 0, high * 1.13), (w * .14, 0, high * .93)], .014, 5, tint=tint)
        rod(m, "plastic", (w * .3, 0, high * .8), (w * .42, 0, high * 1.08), .022, 7, tint="black")


def bailer(m, x, y, z, turn=0.):
    """Half a bleach bottle to bail with."""
    with m.at(x, y, z + .06, turn=turn, tip=78):
        lathe(m, "plastic", [(.0, -.11), (.065, -.11), (.07, -.09), (.07, .1)], seg=8, limit=60, tint="chalk")
        lathe(m, "plastic", [(.066, .1), (.066, -.088), (0, -.1)], seg=8, limit=60, tint="chalk")


def coil(m, x, y, z, r=.2, turns=3, tint=None, thick=.012, stuff="rope", seg=4, per=11, rise=.9):
    """A light coil of rope or hose. 90 triangles a turn."""
    a = np.linspace(0, 2 * math.pi * turns, per * turns + 1)
    w = r * (1 - .1 * (a / (2 * math.pi) % 2)) * m.dice.uniform(.94, 1.05, len(a))
    tube(m, stuff, np.stack([x + w * np.cos(a), y + w * np.sin(a), z + thick + a / (2 * math.pi) * thick * rise], -1), thick, seg, tint=tint)


def painter(m, h, long=1.1, tint=None, side=.12):
    """The rope she is tied up with: round the breasthook and down into the bow."""
    y = h.net[-1, -1, 1]
    z = h.rail(y - .35)[1]
    tube(m, "rope", [(-.05, y - .45, z + .03), (.05, y - .33, z + .035), (.07, y - .5, z + .03), (side * .8, y - .75, z - .2), (side * .6, y - long - .15, h.skin_at([.72], [2.])[0, 0, 2] + .1)], .012, 5, tint=tint)


def pail(m, x, y, z, tint="white", full=None, turn=0.):
    """A bait bucket."""
    household.pail(m, x, y, z, turn, tint, full)


def brushed(s, way, y0, y1, z, high, tint, y=PROUD - .001, n=22):
    """One long stroke of a brush along her side: ragged edges, thin at both ends, never quite level."""
    x, k = np.linspace(y0, y1, n), np.linspace(-1, 1, 4)[:, None]
    lumps = s.dice.uniform(-.2, .2, (4, n))
    fade = np.clip(1.02 - .55 * np.abs(k) + lumps - 1.1 * np.abs(np.linspace(-1, 1, n)) ** 5, 0, 1)
    wob = np.interp(x, x[::4], s.dice.uniform(-.022, .022, len(x[::4])))
    net = np.stack(np.broadcast_arrays(x * way, y, z + .05 * (x / 3.2) ** 2 + wob + k * high / 2), -1)[:, ::way]
    s.grid("wallpaint", net, uv=np.stack([net[..., 2] * 2.3, net[..., 0] * .5], -1) + s.dice.uniform(0, 5, 2), tint=tint, fade=fade[:, ::way].ravel())


def taffrail(m, h, tint, stuff="paint", wide=.2):
    """A plank over the top of her stern, which closes the seam between the cap and the lining."""
    x, y, z = h.net[-1, 0]
    box(m, stuff, (-x + .04, y + .01, z - .05), (x - .04, y + wide, z + h.cap[1] * h.by + .006), .008, tint=tint)

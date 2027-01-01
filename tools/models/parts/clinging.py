"""What clings to walls, trees, wires and piles: creeping fig, orchids, Spanish moss, and the weed of the tide line. gardens.py knows them by the same names."""
import numpy as np

from parts.leaves import UP, _ring, cards
from shop.colour import shade, tint as light
from shop.mesh import unit
from shop.solids import tube

ORCHIDS = ("#d9a3c6", "#efe6ee", "#b0539a", "#e8c552", "#e6b8a0", "#f2eef0")


def fig(m, wide=2., high=2., cover=.8, plain=False):
    """Creeping fig lying close on stone or render, in the wall's own frame: x from 0 to wide, outside is -y; it climbs up from z = 0. About 50 triangles a
    square metre, 11 if plain."""
    count = int(wide * high * (3 if plain else 8) * cover) + 2
    u, v = m.dice.uniform(0, 1, (2, count))
    size = np.minimum((.92 - .5 * np.maximum(np.abs(2 * u - 1), v) ** 2) * m.dice.uniform(.8, 1., count), min(high * (.6 if plain else .95), wide * .71))     # smaller towards its edges
    half = size * .67
    z = (high * cover - size * .9).clip(0) * v ** 1.4
    a, b = (.1 * wide * (1 + np.sin(z * 3.1 + m.rnd(0, 6.3))) for _ in "lr")                     # its sides wander in and out with the height
    x = half + a + (wide - 2 * half - a - b) * u
    x, z = np.clip(x, half, np.maximum(wide - half, half)), z * (.75 + .25 * np.sin(x * 2.3 + 1))
    z, lean = _rooted(x, z, half, size), m.dice.normal(0, .12, count)
    layer = _apart(x, z, half, size, .006 + .0043 * np.arange(count)[np.argsort(z)].argsort() % .05)
    at = np.stack([x, -.004 - layer, np.maximum(z, .003)], -1)
    cards(m, "fig", at, np.stack([lean, lean * 0 - .012, np.ones(count)], -1), (0, -1, -.012), size, tone=m.dice.uniform(.78, 1, count), centre=np.stack([x, x * 0 + .5, z], -1), bent=.3)
    kept = m.dice.bit_generator.state
    k = m.dice.integers(0, count, count * (1 if plain else 3))                                 # young shoots standing off the wall, on the patches only
    x, z = x[k] + half[k] * m.dice.uniform(-.7, .7, len(k)), np.maximum(z[k], 0) + size[k] * m.dice.uniform(.1, .8, len(k))
    way = unit(np.stack([m.dice.normal(0, .7, len(k)), -m.dice.uniform(.3, .9, len(k)), np.ones(len(k))], -1))
    cards(m, "vine", np.stack([x, x * 0 - .004, z], -1), way, (0, -1, .4), m.dice.uniform(.1, .18, len(k)), tone=.95, centre=np.stack([x, x * 0 + .2, z - .1], -1), bent=.4)
    if plain:
        m.dice.bit_generator.state = kept                                                       # what a model draws after it stays as it was


def _rooted(x, z, half, size):
    """How high each patch sits when none hangs in the air: it is let down until it grows out of the ground or out of one below it."""
    for k in np.argsort(z):
        below = (np.abs(x - x[k]) < half * .8) & (z < z[k])
        z[k] = 0 if z[k] < .3 * size[k] else min(z[k], (z + size * .75)[below].max(initial=0))
    return z


def _apart(x, z, half, size, layer, tilt=.012):
    """How far off the wall each of these leaves lies: as layer says, or a little nearer or further where it would be in one plane with another that it covers."""
    levels = np.linspace(.004, .058, 64)
    for k in range(1, len(x)):
        on = (np.abs(x[:k] - x[k]) < half[:k] + half[k]) & (z[:k] < z[k] + size[k]) & (z[k] < z[:k] + size[:k])
        taken = (layer[:k] - tilt * (z[:k] - z[k]))[on]
        gap = lambda level: np.abs(np.subtract.outer(level, taken)).min(-1, initial=1)
        if gap(layer[k]) < .0009:
            free = levels[gap(levels) > .0009]
            layer[k] = free[np.abs(free - layer[k]).argmin()] if len(free) else layer[k]
    return layer


def moss(m, a=(-1, 0, 2.5), b=(1, 0, 2.5), much=.6, long=.7, plain=False):
    """Spanish moss hanging from a branch, a wire or a gutter that runs from a to b. About 65 triangles a metre, 8 if plain."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    count = max(2, int(np.linalg.norm(b - a) * much * (6 if plain else 14)))
    at = a + (b - a) * m.dice.random((count, 1)) + m.dice.normal(0, .025, (count, 3))
    way = np.column_stack([m.dice.normal(0, .06, (count, 2)), -np.ones(count)])
    size = long * m.dice.uniform(.35, 1.1, count)
    cards(m, "moss", at, way, m.dice.normal(0, 1, (count, 3)), size, wide=size * m.dice.uniform(.4, .8, count), droop=m.dice.uniform(-.15, .15, count),
          rows=1 if plain else 2, tone=m.dice.uniform(.7, 1, count), both=not plain)


# at the tide line ---------------------------------------------------------------------------------------------

def seaweed(m, spots, outs, size=.3, kind="gutweed", r=.5, plain=False):
    """Weed hanging from spots on rocks or timber; outs are the ways the surface looks there, r how round it is, for the weed to lie round it.

    kind: gutweed (green) or wrack (brown). 8 triangles each, 2 if plain.
    """
    spots, outs = np.asarray(spots, float).reshape(-1, 3), np.asarray(outs, float).reshape(-1, 3)
    count, green = len(spots), kind == "gutweed"
    size = np.broadcast_to(size, count) * m.dice.uniform(.6, 1.2, count)
    wide = size * (1.3 if green else 1.)
    start = (.008 if green and not plain else -.14) * np.ones(count) * (1 if green and not plain else size)     # wrack is cut off straight, so that end goes inside
    way = unit(outs * (.24 if green else .42) - UP + m.dice.normal(0, .1, (count, 3)))
    cards(m, kind, spots + outs * start[:, None], way, outs, size, wide=wide, droop=-.25, fold=0. if plain else -np.arcsin(np.clip(wide / 4 / r, .02, .9)), rows=1 if plain else 2,
          tone=m.dice.uniform(.65, 1, count), rise=(.45, 1.), centre=spots - outs * .3, bent=.4)


def weedy(m, x=0., y=0., r=.15, tide=.4, deep=.6, brown=.35, plain=False):
    """A skirt of weed round a pile, r in radius: tiers of it hanging from the height of high water down by deep. brown is the share of wrack.

    About 160 triangles, 24 if plain.
    """
    each, tiers = max(4, int(2 * np.pi * r / (.22 if plain else .17))), 3 if plain else 4
    out = np.concatenate([_ring(m, each, .3) for _ in range(tiers)])
    down = deep * (np.repeat(np.arange(tiers), each) * .6 / tiers + m.dice.uniform(0, .18, len(out)))
    spots, dark = out * r + (x, y, tide) - UP * down[:, None], m.dice.random(len(out)) < brown
    for kind, mine, big in (("gutweed", ~dark, .55), ("wrack", dark, .55)):
        if mine.any():
            seaweed(m, spots[mine], out[mine], deep * big, kind, r, plain)


def orchid(m, size=1., tint=None, lip="#7a2346", stems=2, wall=0., plain=False):
    """An orchid in bloom, half a metre high at size=1: strap leaves, and stems that bend over under their flowers, with buds at the end. gardens.potted(m, "orchid") has
    it in a pot. wall: how thick the trunk is that it is tied to, as a radius, or 9 for a wall; it is drawn in the frame of that, outside is -y, leans out and holds on with
    pale roots. tint: one of ORCHIDS if none is given. 720 triangles, 430 with one stem, plain 260 and 150."""
    tint, count = tint or m.pick(ORCHIDS), 4 if plain else 6
    out, rise = (_ring(m, count, .2), 1.) if not wall else (_ring(m, count, .2) * (1, .5, 1) - (0, .7, 0), .1)
    cards(m, "heart", out * .012 * size, out + UP * rise, UP - out * .4, size * m.dice.uniform(.2, .3, count), wide=.1 * size, droop=m.dice.uniform(.9, 1.5, count), fold=.35, part=(.07, 1.),
          rows=2 if plain else 3, tone=m.dice.uniform(.7, 1., count), centre=(0, 0, -.1 * size), bent=.35, both=not plain)
    first = m.rnd(0, 6.3)
    for k in range(stems):
        a = m.rnd(-2.3, -.8) if wall else first + 6.3 * k / stems + m.rnd(-.5, .5)
        _spray(m, np.array([np.cos(a), np.sin(a), 0]), m.rnd(.17, .28) * size, m.rnd(.88, 1.08) * size, tint, lip, plain)
    if wall and not plain:
        _hold(m, wall, size)


def _hold(m, r, size):
    """The roots by which an orchid holds on to a trunk of radius r, running down over the bark."""
    for x in m.dice.uniform(-.09, .09, 5) * size:
        side, down = np.array([.2, .8, 1.3]) * np.clip(x, -.7 * r, .7 * r), np.array([0, .06, .2 * m.rnd(.6, 1.2)]) * size
        tube(m, "gloss", np.stack([side, r - np.sqrt(r * r - side ** 2) - (.012, .003, .003), -down], -1), .0035, 3, end="none", tint="#c3c8ae")


def _spray(m, way, far, size, tint, lip, plain):
    """One stem of an orchid that bends over towards way, and the flowers along it, left and right in turn."""
    line = lambda f: way * far * f[:, None] ** 1.7 + UP * (size * .5 * np.sin(f * 2.1))[:, None]
    tube(m, "gloss", line(np.linspace(0, 1, 5 if plain else 8)), .0035 * size, 3, end="none", tint="#6f7a45")
    f = np.linspace(.42, .9, 4 if plain else 7)
    side = np.cross(way, UP) * np.where(np.arange(len(f)) % 2, 1, -1)[:, None]
    look = way + side * m.dice.uniform(.3, .8, (len(f), 1)) + UP * m.dice.uniform(-.35, .1, (len(f), 1))
    r = .05 * size * np.linspace(1.08, .8, len(f)) * m.dice.uniform(.92, 1.08, len(f))
    _flowers(m, line(f) + side * .022 * size, look, r, tint, lip, plain)
    if not plain:
        for at, wide in zip(line(np.array([.95, .985, 1.])) - UP * .008 * size, (.0095, .008, .006)):
            p = np.concatenate([np.eye(3), -np.eye(3)]) * (wide, wide, wide * 1.4) * size
            m.put("gloss", at + p, [(0, 1, 2), (1, 3, 2), (3, 4, 2), (4, 0, 2), (1, 0, 5), (3, 1, 5), (4, 3, 5), (0, 4, 5)], unit(p), tint=shade(tint, .8), vary=.1)


def _petal(turn, reach, wide, steps, stand):
    """One petal as a fan about the middle of its flower: places to the right, up and towards you."""
    a = np.linspace(-1, 1, steps)
    far, turn = reach * (1 - .45 * a ** 2), np.radians(turn) + wide * a
    return np.concatenate([[(0, 0, .02)], np.stack([far * np.cos(turn), far * np.sin(turn), np.broadcast_to(stand, steps)], -1)])


def _flowers(m, at, way, r, tint, lip, plain):
    """Flowers of radius r looking along way: three narrow petals behind, two broad ones before them, a dark lip. 34 triangles each, seen from both sides, 22 if plain."""
    way = unit(np.asarray(way, float))
    right = unit(np.cross(UP, way))
    up, body = np.cross(way, right), light(tint)
    fans = [_petal(a, 1., .42, 3, -.1) for a in (90, 212, 328)] + [_petal(a, 1.1, 1., 3 if plain else 5, .05) for a in (14, 166)]
    fans.append(np.array([(0, .02, .1), (-.24, -.16, .2), (0, -.5, .34), (.24, -.16, .2)]))
    q = np.concatenate(fans)
    paint = np.concatenate([np.concatenate([[body * .6 + np.array((.9, .8, .45)) * .4], np.tile(body, (len(f) - 1, 1))]) for f in fans[:5]] + [np.tile(light(lip), (4, 1)) * np.array([1.6, 1, .8, 1])[:, None]])
    t, n = [], 0
    for f in fans:
        t += [(n, n + k, n + k + 1) for k in range(1, len(f) - 1)]
        n += len(f)
    t = (np.array(t) + n * np.arange(len(at))[:, None, None]).reshape(-1, 3)
    q = q * np.broadcast_to(r, len(at))[:, None, None]
    flat = q[..., :1] * right[:, None] + q[..., 1:2] * up[:, None]
    p, n = np.asarray(at, float)[:, None] + flat + q[..., 2:] * way[:, None], way[:, None] + .5 * unit(flat + 1e-9)
    hue = np.clip(np.tile(paint, (len(at), 1)) * np.repeat(m.dice.uniform(.86, 1, len(at)), len(paint))[:, None], 0, 1)
    m.put("gloss", p, t, unit(n), tint=hue)
    m.put("gloss", p - way[:, None] * .0004, t[:, ::-1], unit(n - 2 * way[:, None]), tint=hue * .88)

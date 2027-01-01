"""Chimneys, and the lead round their feet: a plain one with clay pots or a slab, a Spanish one under a little roof of tiles, and an old one with a shoulder.
They stand at 0, 0, 0 on a roof that falls to +y at slope degrees. Where one stands across a ridge, a hip or a valley, lie tells how the roof runs round it:
z, lie = over(slopes, x, y); with m.at(x, y, z): chimney(m, lie=lie)."""
import math

import numpy as np

from shop.colour import shade, tint as light
from shop.outline import circle, grow, oblong
from shop.solids import box, lathe, rod, sweep

from . import roofs
from .clay import MORTAR
from .rooftop_foot import HIGH, disc as _disc, seal as _seal, sides as _sides
from .sheets import LEAD
from .walls import aside
from .wear import band, stain


# how the roof lies round one -----------------------------------------------------------------------------------

def over(planes, x, y, turn=0.):
    """How high a roof is at x, y, and a function that tells how much higher it is round about, for somebody standing there, turned by so many degrees. planes
    are the corners of its slopes, as roofs.hip, gable and shed give them, in the frame at hand."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    high = _height([np.asarray(p, float) for p in planes], x, y)
    return high, lambda u, v: _height([np.asarray(p, float) for p in planes], x + u * c - v * s, y + u * s + v * c) - high


def _height(planes, x, y):
    """How high the slopes are over a spot: where two lie over each other the upper one, where none does the lowest of them, carried on."""
    there, all_ = [], []
    for p in planes:
        n = roofs.normal(p)
        all_.append(p[0, 2] - ((x - p[0, 0]) * n[0] + (y - p[0, 1]) * n[1]) / n[2])
        q = np.roll(p, -1, 0)
        if ((q[:, 0] - p[:, 0]) * (y - p[:, 1]) - (q[:, 1] - p[:, 1]) * (x - p[:, 0]) >= -1e-6).all():
            there.append(all_[-1])
    return max(there) if there else min(all_)


LEADED = ((.131, 0, 0), (.13, 1, .006), (.01, 1, .004), (.004, 0, .15))          # from the edge up to the wall: how far out, how high in shares of the covering, and above that
MORTARED = ((.17, .5, 0), (.05, 1, .05), (.004, 1, .12))


def leads(m, w, d, lie, on="shingle", tint=LEAD):
    """The flashing round a block w by d that comes through a roof: turned up against each of its sides, and out over the covering, along every bend of it. On
    clay tiles it is mortar. lie(x, y) is the height of the roof there. 24 triangles on one slope, 36 across a ridge."""
    clay, high = "tile" in on, HIGH.get(on, .02)
    out, stuff, tint = (MORTARED, "cement", MORTAR) if clay else (LEADED, "seam", tint)
    rings = [grow(oblong(w, d), by) for by, *_ in out]
    for k in range(4):
        ends = [(r[k], r[(k + 1) % 4]) for r in rings]
        cuts = _bends(lie, *ends[0], *ends[-1])
        net = np.array([_over(lie, a + (b - a) * cuts[:, None], high * share + up) for (a, b), (_, share, up) in zip(ends, out)])
        net[:2] += m.dice.uniform(-.01, .01, net[:2].shape) * (1, 1, .6) * clay
        m.grid(stuff, net, None, tint=tint)


def _over(lie, line, up):
    """Points so much higher than the roof below them."""
    return [(x, y, lie(x, y) + up) for x, y in line]


def _bends(lie, *sides):
    """Where along lines given by their two ends, from 0 to 1, the roof under them bends: their ends, and wherever two straight pieces meet."""
    t, out = np.linspace(0, 1, 33), [0., 1.]
    for a, b in zip(sides[::2], sides[1::2]):
        z = np.array([lie(*(a + (b - a) * s)) for s in t])
        step = np.diff(z)
        for k in np.flatnonzero(np.abs(np.diff(step)) > 1e-5):
            first, last = step[max(k - 1, 0)], step[min(k + 2, len(step) - 1)]
            out.append((z[k + 2] - last * (k + 2) - z[k] + first * k) / (first - last) / 32 if abs(first - last) > 1e-6 else t[k + 1])
    out = np.sort(np.clip(out, 0, 1))
    return out[np.append(True, np.diff(out) > .004)]


# the chimneys -------------------------------------------------------------------------------------------------

def chimney(m, w=.75, d=.55, h=1.2, slope=0., on="shingle", kind="pots", stuff=None, tint=None, soot=.4, lie=None):
    """A chimney rising h above the roof at its middle. kind: pots (brick, with clay pots), cap (a slab on stumps), tiles (Spanish: stucco under
    a little tiled roof). soot: how black the rain has washed it below its head. lie: how the roof runs round it, if that isn't one slope. 410 to 530 triangles, with the
    tiled roof 900."""
    stuff = stuff or ("stucco" if kind == "tiles" else "brick")
    low = _foot(m, w, d, lie, on) if lie else -(d / 2 + .1) * math.tan(math.radians(slope)) - .1
    if not lie:
        _seal(m, w + .16, d + .2, slope, on)
    for out, a, b in ((0, low, h), (.035, h - .2, h - .11), (.07, h - .11, h)):
        box(m, stuff, (-w / 2 - out, -d / 2 - out, a), (w / 2 + out, d / 2 + out, b), bevel=.01, hide="bt" if a < .1 else "", tint=shade(tint, 1 - .5 * soot * (out > 0) * (kind != "tiles")))
    for long in _sides(m, w, d):
        stain(m, "soot", long / 2, h - .2, long * .95, .55, m.rnd(.3, .7))
        with aside(m):
            band(m, "streaks", 0, long, h - .2, min(.9, h * .55), soot, -.003)
    with m.at(0, 0, h):
        (_two if kind == "pots" else _lid)(m, w, d, stuff, tint, kind)


def _two(m, w, d, *_):
    """Clay pots bedded in mortar, not quite alike."""
    box(m, "cement", (-w / 2 - .03, -d / 2 - .03, 0), (w / 2 + .03, d / 2 + .03, .05), bevel=.02)
    for x, tall, tint in ((-w * .24, 1., "terracotta"), (w * .24, .8, "#a9654a")) if w > .6 else ((0, 1., "terracotta"),):
        with m.at(x, 0, 0):
            lathe(m, "stucco", [(.12, .04), (.095, .1), (.085, .3 * tall), (.105, .3 * tall + .03), (.105, .3 * tall + .07), (.075, .3 * tall + .07), (.075, .3 * tall)], seg=12, tint=tint)
            _disc(m, .078, .3 * tall + .01)


def shouldered(m, w=1.2, d=.65, h=2.4, slope=0., on="shingle", pots=3, stuff="brick", tint=None, foot=None, slim=.7, side=1, soot=.5, lie=None, stay=False, plain=False):
    """An old chimney: a broad foot for the fires of two rooms up to foot, a shoulder on one side (1 right, -1 left, 0 both), a shaft slim times as wide, courses
    that step out, and so many clay pots, no two as high, the last under a tin hat. Up a wall from the ground say on=None. stay: an iron rod holds it to the
    roof behind. lie and soot as for chimney. 590 triangles, plain 250."""
    lie = lie or (lambda x, y: -y * math.tan(math.radians(slope)))
    foot, slack = foot or h * .4, w * (1 - slim)
    x0, x1 = slack * (1 - side) / 2 - w / 2, w / 2 - slack * (1 + side) / 2
    low, up = _foot(m, w, d, lie, on), foot + slack * (.6 if side == 0 else 1.1)
    _walls(m, stuff, light(tint), d, ((-w / 2, w / 2, low, 1.), (-w / 2, w / 2, foot, 1.), (x0, x1, up, .84), (x0, x1, (up + h) / 2, 1.), (x0, x1, h - .28, 1 - .6 * soot)))
    for out, a, b, dark in ((.035, h - .3, h - .2, .5), (.075, h - .2, h - .09, .7), (.035, h - .09, h, .85)):
        box(m, stuff, (x0 - out, -d / 2 - out, a), (x1 + out, d / 2 + out, b), bevel=0 if plain else .01, tint=shade(tint, 1 - dark * soot))
    with m.at((x0 + x1) / 2):
        for long in _sides(m, x1 - x0, d):
            band(m, "streaks", 0, long, h - .3, min(.9, (h - up) * .7), soot, -.003)
        with m.at(0, 0, h):
            _row(m, x1 - x0, d, pots, soot, plain)
    if stay:
        rod(m, "iron", ((x0 + x1) / 2, .04 - d / 2, h * .74), ((x0 + x1) / 2, -d / 2 - 1.1, lie((x0 + x1) / 2, -d / 2 - 1.1) + .03), .012, 5, end="none", tint="charcoal")


def _foot(m, w, d, lie, on):
    """Lays the lead round a chimney's foot, and gives how deep that has to reach: to the ground if there is no roof."""
    if not on:
        return 0
    leads(m, w, d, lie, on)
    return min(lie(x, y) for x, y in oblong(w, d)) - .1


def _walls(m, stuff, paint, d, rings):
    """The four sides of a shaft whose width changes as it climbs: rings are (left, right, height, how dark), from its foot up."""
    c = np.array([[(x1, d / 2, z), (x0, d / 2, z), (x0, -d / 2, z), (x1, -d / 2, z)] for x0, x1, z, _ in rings])
    dark = np.array([tone for *_, tone in rings])
    for k in range(4):
        q = np.stack([c[:-1, k], c[:-1, k - 3], c[1:, k - 3], c[1:, k]], 1)
        m.quads(stuff, q, tint=(np.stack([dark[:-1], dark[:-1], dark[1:], dark[1:]], 1)[..., None] * paint).reshape(-1, 3))


def _row(m, w, d, count, soot, plain):
    """Clay pots bedded in mortar along the top of a shaft, no two as high, black inside. The last one has a tin hat against the rain."""
    bed = [np.c_[grow(oblong(w, d), -by), np.full(4, z)] for by, z in ((0, 0), (.09, .06))]
    m.grid("cement", np.array([[*r, r[0]] for r in bed]), None, tint="#8d877c"), m.quads("cement", [bed[1]], tint="#77716a")
    for k in range(count):
        x, tall, seg = w * ((k + .5) / count - .5), m.rnd(.26, .44), 7 if plain else 10
        shape = [(.108, .04), (.082, .12), (.078, tall - .06), (.1, tall - .03), (.1, tall), (.07, tall)]
        lathe(m, "stucco", shape[::2] + shape[-1:] if plain else shape, x, 0, 0, seg, limit=45, tint=shade(m.pick(("terracotta", "#a9654a", "#8f5a46")), 1 - .35 * soot))
        with m.at(x):
            _disc(m, .072, tall - .012, seg)
        if count > 1 and k == count - 1 and not plain:
            _hat(m, x, tall)


def _hat(m, x, z):
    """A tin hat on three legs over a pot."""
    lathe(m, "seam", [(.15, z + .1), (.12, z + .14), (0, z + .21)], x, 0, 0, 9, limit=30, tint="#77756f")
    lathe(m, "seam", [(0, z + .125), (.15, z + .1)], x, 0, 0, 9, limit=30, tint="#4a4844")
    for a, b in circle(.085, 3):
        rod(m, "iron", (x + a, b, z - .03), (x + a * 1.2, b * 1.2, z + .12), .006, 4, end="none", tint="charcoal")


def _lid(m, w, d, stuff, tint, kind):
    """A slab on four stumps, which keeps the rain out, and for a Spanish chimney a tiled roof on that."""
    for x, y in oblong(w - .14, d - .14):
        box(m, stuff, (x - .07, y - .07, 0), (x + .07, y + .07, .2), hide="bt", tint=tint)
    _disc(m, d * .34, .004), box(m, "cement", (-w / 2 - .08, -d / 2 - .08, .2), (w / 2 + .08, d / 2 + .08, .26), bevel=.012)
    if kind == "tiles":
        half, top = d / 2 + .05, (d / 2 + .05) * .6
        for bed in ([(-half, 0), (half, 0), (0, top)], [(-.13, top - .08), (.13, top - .08), (.08, top + .02), (-.08, top + .02)]):
            sweep(m, "cement", bed, [(-w / 2 - .03, 0, .26), (w / 2 + .03, 0, .26)], tint=MORTAR)
        for x in np.linspace(-w / 2 + .055, w / 2 - .055, max(3, round(w / .17))):
            for s in (-1, 1):
                roofs.half_tile(m, (x, s * (half + .08), .235), (x, s * .05, .24 + half * .55), .085, tint, seg=4, stop=.03)
        for s, lift in ((-1, .264), (1, .27)):
            roofs.half_tile(m, (s * (w / 2 + .07), 0, lift + top), (s * -.04, 0, lift + top), .1, tint, taper=.97, stop=.03)

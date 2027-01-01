"""The ground round a house: thin grass with the ways people have trodden through it and the places where nothing grows, shell and gravel tipped out of a lorry,
old asphalt.

Pictures of grass and sand can't fade into one another, so both are painted towards the same dull green where they meet, and the eye does the rest. Everything here is
level. z is the height of the grass, no lower than .03 or the land comes through; spots and ways lie half a centimetre over it by themselves. What ends in the open
gets a rim that runs out raggedly and dives under the land.
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.finish import noise
from shop.outline import area, cells, clip, lines, wound

from . import gardens, wear
from .names import Names

UP = np.array([0., 0, 1])
RIM = np.array([.178, .176, .05])                                                                  # the dull green in which everything ends, as light
LAWNS = Names("kinds of turf", {"lawn": [np.array(c) for c in ((.74, .66, .72), (1., .66, .44), (1., .74, .7))],          # what makes the picture of grass green, burnt, or trodden
         "mown": [light(c) for c in ("#869b4c", "#ab9e65", "#93914f")]})
GROUNDS = Names("kinds of ground", {"sand": ((.6, .48, .29), (.84, .84, .88)), "grit": ((.73, .73, .73), light("#ded3b8")), "soil": ((.16, .085, .058), (1., 1., 1.)),
           "gravel": ((.35, .215, .134), (1., 1., 1.)), "concrete": ((.8, .8, .8), light("#a7a196"))})          # how light the picture is, and its paint where it is bare


# lines and nets -----------------------------------------------------------------------------------------------------------

def along(points, step=.55):
    """A way through points cut into short pieces: its line, and the directions across it, to its left."""
    p = np.asarray(points, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.linspace(0, s[-1], max(4, round(s[-1] / step)) + 1)
    line = np.stack([np.interp(t, s, p[:, j]) for j in (0, 1)], -1)
    for _ in range(3):                                                                     # feet cut corners
        line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
    way = np.gradient(line, axis=0)
    return line, np.stack([-way[:, 1], way[:, 0]], -1) / np.hypot(*way.T)[:, None]


def _at(q, z):
    """Places (x, y) at one height, or each at a height of its own."""
    return np.concatenate([q, np.broadcast_to(z, q.shape[:-1])[..., None]], -1)


def _net(outline, holes, cut):
    """A convex outline cut into pieces no longer than cut, those in the holes (x0, y0, x1, y1) left out: points and triangles."""
    shape, gone = wound(outline), np.reshape(holes, (-1, 4)).astype(float)
    stops = [lines(shape[:, j].min(), shape[:, j].max(), cut, [*shape[:, j], *gone[:, (j, j + 2)].ravel()]) for j in (0, 1)]
    boxes = cells(*stops)
    mid = (boxes[:, None, :2] + boxes[:, None, 2:]) / 2
    boxes = boxes[~((mid > gone[None, :, :2]) & (mid < gone[None, :, 2:])).all(-1).any(1)]
    parts = [clip(np.array([(a, c), (b, c), (b, d), (a, d)]), shape) for a, c, b, d in boxes]
    flat = np.array([q[[0, j, j + 1]] for q in parts for j in range(1, len(q) - 1)]).reshape(-1, 2)
    pts, back = np.unique(np.round(flat, 5), axis=0, return_inverse=True)
    return pts, back.reshape(-1, 3)


def rim(m, outline, z, stuff="lawn", tint=None, out=.4, low=.25, tones=None):
    """What a patch of ground does where it ends: it runs out by about out, raggedly, and there dives under the land, to low below its own height. 8 triangles a metre.
    tones: light values for an N x 2 list of places, in place of a tint."""
    ring = wound(outline)
    line = np.concatenate([np.linspace(a, b, max(1, round(math.dist(a, b) / .55)), endpoint=False) for a, b in zip(ring, np.roll(ring, -1, 0))])
    way = np.roll(line, -1, 0) - np.roll(line, 1, 0)
    away = np.stack([way[:, 1], -way[:, 0]], -1) / np.hypot(*way.T)[:, None]
    reach = out * np.clip(.1 + 1.3 * noise(_global(m, line), 1.3, 31) + m.dice.normal(0, .12, len(line)), .1, 1.5)[:, None]
    line, away, reach = (np.concatenate([v, v[:1]]) for v in (line, away, reach))
    rows = np.array([_at(line + away * by, z - deep) for by, deep in ((reach + .15, low), (reach, .02), (0, 0))])
    tone = np.ones((len(line), 1)) * (tones(line) if tones else light(tint))
    m.grid(stuff, rows, np.broadcast_to(UP, rows.shape), rows[..., :2], tint=np.concatenate([tone] * 3))


def _global(m, q):
    """Places in the frame at hand as the whole model sees them, for tones that run on from one patch to the next."""
    return np.insert(q, 2, 0., axis=1) @ m.turned.T + m.moved


def _depth(q, ring):
    """How far inside a convex ring places lie."""
    way, gap = np.roll(ring, -1, 0) - ring, np.asarray(q)[..., None, :] - ring
    return ((way[:, 0] * gap[..., 1] - way[:, 1] * gap[..., 0]) / np.hypot(*way.T)).min(-1)


def _patch(m, stuff, outline, z, tones, holes=(), cut=1.1, out=0., rise=0., fine=1.):
    """Level ground over a convex outline in tones of its own, lumpy by rise in its middle, with a rim if out isn't 0. fine: how much smaller its picture is."""
    pts, t = _net(outline, holes, cut)
    lumps = rise * noise(_global(m, pts), 1.3, 17) * np.clip(_depth(pts, wound(outline)) / .9, 0, 1) if rise else 0
    m.put(stuff, _at(pts, z + lumps), t, np.broadcast_to(UP, (len(pts), 3)), pts * fine + m.slide(), tint=np.clip(tones(pts), 0, 1))
    if out:
        rim(m, outline, z, stuff, out=out, tones=tones)


# grass --------------------------------------------------------------------------------------------------------------------

def _trodden(q, ways, bald, over=1.1, full=.35):
    """How close to where people walk each place is: full at the edge of a way (points, wide) or a bald spot (x, y, w, d), 0 from over metres further on."""
    near, q = np.zeros(q.shape[:-1]), q[..., None, :]
    for points, wide, *_ in ways:
        far = np.sqrt(((q - along(points)[0]) ** 2).sum(-1)).min(-1) - wide / 2
        near = np.maximum(near, 1 + full - far / over)
    for x, y, w, d, *_ in bald:
        far = (np.hypot((q[..., 0, 0] - x) / w, (q[..., 0, 1] - y) / d) - 1) * (w + d) / 2
        near = np.maximum(near, 1 + full - far / over)
    return np.clip(near, 0, 1)


def turf(m, outline, z=.03, ways=(), bald=(), holes=(), dry=.5, rise=0., cut=1.1, out=0., stuff="lawn"):
    """Thin grass over a convex outline: greener in one place and straw in the next, yellow beside the ways (points, wide) and round the bald spots (x, y, w, d).
    dry runs from 0 to 1, rise makes it lumpy, out is how far its edge frays out into the land. holes: boxes (x0, y0, x1, y1), as under a house. An L is two outlines:
    the tones run on. stuff: lawn, or mown for short grass. 2 triangles a m2, 8 a metre of rim."""
    def tones(q):
        at, (green, straw, worn) = _global(m, q), LAWNS[stuff]
        burnt = np.clip((noise(at, 5.5, 5) + .5 * noise(at, 1.7, 9) - .95 + .5 * dry) * 2.6, 0, 1)[:, None]
        tone = green + (straw - green) * burnt
        return (tone + (worn - tone) * _trodden(q, ways, bald)[:, None] * .85) * (.86 + .3 * noise(at, .9, 13))[:, None]
    _patch(m, stuff, outline, z, tones, holes, cut, out, rise)


def _bare(m, q, z, mid, sink, stuff, tint, below=((), ())):
    """A net of sand, grit or soil over rows of places, each row running to the left of the way to the next: mid is 1 where it is bare and 0 where the grass takes over,
    sink how much higher than its rim it lies. Where it runs over the ways and spots below, it is as bare as they are and clears them."""
    worn = _trodden(q, *below, .3, -.1)
    mid, p = np.maximum(mid, worn), _at(q, z + .005 + sink + .011 * worn)
    picture, paint = GROUNDS[stuff]
    edge, paint = np.minimum(RIM / picture, 1), paint if tint is None else light(tint)
    tone = (edge + (paint - edge) * mid[..., None]) * m.dice.uniform(.93, 1.05, (*mid.shape, 1))
    m.grid(stuff, p[::-1], np.broadcast_to(UP, p.shape), q[::-1], tint=np.clip(tone[::-1], 0, 1).reshape(-1, 3))


PROFILES = {False: np.array([(-.5, -.36, -.14, .14, .36, .5), (0, .004, .006, .006, .004, 0), (0, .62, 1, 1, .62, 0)]),          # across a way: where, how high, how bare
            True: np.array([(-.5, -.3, .3, .5), (0, .005, .005, 0), (0, .85, .85, 0)])}


def path(m, points, wide=1.2, z=.03, open_=(False, False), tufts=True, stuff="sand", tint=None, plain=False, below=((), ())):
    """A way that feet have made through grass at z: pale where they go, its edges lost in the grass. open_: which of its ends lie against a pavement and stay as
    wide as they are. stuff: sand (crushed shell), grit, gravel, or soil, whose edge stays darker than grass; tint: its paint. below: the ways and the bald spots
    that it runs over, drawn before.
    18 triangles a metre and 10 for its tufts of straw, plain 6."""
    step = .55 + .55 * plain
    line, side = along(points, step)
    n = len(line)
    far = np.minimum(1, (np.minimum(np.arange(n) + 99 * open_[0], np.arange(n)[::-1] + 99 * open_[1]) + .6) * step / 1.65)          # it narrows over its last metre and a half
    across, sink, bare = PROFILES[bool(plain)]
    rag = 1 + np.where(across < 0, *m.dice.uniform(-.2, .24, (2, n, 1))) * (np.abs(across) >= .3)
    rows = line[:, None] + side[:, None] * (across * rag * wide * (.45 + .55 * far[:, None]))[..., None]
    _bare(m, rows, z, np.clip(bare * far[:, None] * m.dice.uniform(.7, 1.15, (n, len(across))), 0, 1), sink, stuff, tint, below)
    if tufts and not plain:
        edge = np.concatenate([rows[:, 0], rows[:, -1]])
        edge = edge[(m.dice.random(len(edge)) < .35) & (_trodden(edge, *below, .3, .5) < .5)]
        _straw(m, edge + m.dice.normal(0, .12, edge.shape), z, m.dice.uniform(.08, .2, len(edge)))


def bald(m, x=0., y=0., w=1.5, d=1., z=.03, stuff="sand", tint=None, plain=False):
    """A bare place in grass at z that reaches w and d from its middle: pale there, its rim wandering and gone to grass, straw round it. 220 triangles, plain 48."""
    around, share = (13, (.03, .6, 1.)) if plain else (23, (.02, .5, .8, 1.))
    a, share = np.linspace(0, 2 * math.pi, around), np.array(share)[:, None]
    r = 1 + .26 * np.sin(2 * a + m.rnd(0, 6)) + .15 * np.sin(3 * a + m.rnd(0, 6)) + .09 * np.sin(7 * a + m.rnd(0, 6)) * (not plain)
    q = np.stack([x + w * r * np.cos(a) * share, y + d * r * np.sin(a) * share], -1)
    mid = np.broadcast_to(np.interp(share, (0, .5, .8, 1), (1., .85, .5, 0)), q.shape[:2])
    _bare(m, q, z, mid, .005 * (1 - share ** 2), stuff, tint)
    if not plain:
        rag = q[-1][::2]
        _straw(m, rag + m.dice.normal(0, .16, rag.shape), z, .17)


def _straw(m, q, z, size):
    gardens.tuft(m, "straw", _at(q, z - .01), size, 2)


def clumps(m, spots, z=.03, size=.2, each=6, kinds=("grass", "grass", "straw"), ways=()):
    """Grass that the mower has missed: it stands in clumps about the spots (x, y), not scattered one by one, and not on the ways (points, wide). About 50 triangles a clump."""
    for x, y in spots:
        if any(np.hypot(*(along(points)[0] - (x, y)).T).min() < wide / 2 + .9 for points, wide, *_ in ways):
            continue
        n, r = max(2, round(each * m.rnd(.6, 1.4))), m.rnd(.25, .7)
        at = m.dice.normal(0, r, (n, 2)) * (1, .7) + (x, y)
        gardens.tuft(m, m.pick(kinds), _at(at, z - .01), size * m.dice.uniform(.6, 1.3, n), 2)


def lawn(m, outline, z=.03, ways=(), bare=(), holes=(), dry=.5, tufts=.06, out=.4, stuff="lawn", way="sand", tint=None, plain=False):
    """The yard of a house: turf over a convex outline with the ways (points, wide, and which ends are open) and bald spots (x, y, w, d) in it, each at a height of
    its own, clumps of longer grass, and a ragged rim all round. tufts: clumps a m2. way, tint: what shows where the grass is gone. 13 by 15 m with two ways and three
    spots: 2,700 triangles, plain 900."""
    turf(m, outline, z, ways, bare, holes, dry, cut=2. if plain else 1.1, out=out, stuff=stuff)
    for spot in bare:
        bald(m, *spot, z, way, tint, plain)
    for j, (points, wide, *ends) in enumerate(ways):
        path(m, points, wide, z, *ends[:1], stuff=way, tint=tint, plain=plain, below=(ways[:j], bare))
    spots = [*_somewhere(m, wound(outline), abs(area(outline)) * tufts * (1 - .6 * plain), 1.2), *_along_rim(m, wound(outline), 9. if plain else 4.)]
    clumps(m, [(x, y) for x, y in spots if not any(a < x < c and b < y < d for a, b, c, d in holes)], z, each=6 - 2 * plain, ways=ways)


def _along_rim(m, ring, gap):
    """Places here and there along an outline, where no mower goes."""
    return [a + (b - a) * (k + m.rnd(.2, .8)) / n for a, b in zip(ring, np.roll(ring, -1, 0)) for n in [max(1, round(math.dist(a, b) / gap))] for k in range(n)]


# tipped and rolled ------------------------------------------------------------------------------------------------------------

def yard(m, outline, stuff="grit", tint="#ded3b8", z=.03, out=.45, holes=(), cut=1.5):
    """What was tipped round a house so that one need not walk in the mud, over a convex outline: shell, gravel, tar, the bare earth of a drive. It lies a little
    uneven, paler here than there, and its edge frays out by out and dives into the land. 1 triangle a m2 and 8 a metre of rim."""
    tone = light(tint)
    _patch(m, stuff, outline, z, lambda q: tone * (.84 + .2 * noise(_global(m, q), 3.1, 23) + .12 * noise(_global(m, q), 1., 29))[:, None], holes, cut, out, .012)


TAR = "grit"                                                                                       # the small stones in it, a little smaller than in gravel


def asphalt(m, outline, z=.05, tint="#87857f", cracks=.03, mends=None, stains=.02, holes=(), out=.12, plain=False):
    """Asphalt gone grey in the sun over a convex outline, darker where oil and tyres have been, with trenches that were closed again and cracks that the weeds have
    found. cracks and stains: how many a m2. mends: a list of (from, to, how wide, paint), or how many; by default one for 60 m2. out: how far its rim crumbles.
    2 triangles a m2, 40 a crack with its weeds; 12 by 10 m 650, plain 250."""
    ring, tone = wound(outline), light(tint)
    _patch(m, TAR, ring, z, lambda q: tone * (.78 + .28 * noise(_global(m, q), 4.5, 3) + .16 * noise(_global(m, q), 1.6, 8))[:, None], holes, 1.5 + plain, out, fine=1.7)
    big = area(ring)
    for a, b, wide, paint in mends if np.iterable(mends) else _trenches(m, ring, round(big / 60) if mends is None else mends):
        mend(m, a, b, wide, z, paint)
    for q in _somewhere(m, ring, big * cracks / (1 + plain), .8):
        crack(m, *q, min(m.rnd(1.5, 4.), np.ptp(ring, 0).min() * .4), m.rnd(0, 360), z, weeds=not plain)
    for q in _somewhere(m, ring, big * stains, 1.4):
        wear.stain(m, m.pick(("blot", "soot", "mud")), *q, m.rnd(1.2, 2.6), m.rnd(.8, 1.6), m.rnd(.3, .6), z + .0075, flat=True)


def _somewhere(m, ring, count, by):
    """Places inside a convex ring, by that far from its edge, as many as can be found."""
    q = m.dice.uniform(ring.min(0), ring.max(0), (round(count) * 6, 2))
    return q[_depth(q, ring) > by][:round(count)] if len(q) else q


def _trenches(m, ring, count):
    """Where the asphalt has been dug up: a trench or a square hole here and there, none over another."""
    found = []
    for x, y in _somewhere(m, ring, count * 3, 1.):
        long, wide, way = m.rnd(1., 4.5), m.rnd(.6, 1.1), m.pick(((1, 0), (0, 1)))
        a, b = np.array((x, y)) - np.multiply(way, long / 2), np.array((x, y)) + np.multiply(way, long / 2)
        if len(found) < count and _depth((a, b), ring).min() > .7 and all(math.dist((x, y), at) > (long + other) / 2 + 1. for at, other in found):
            found.append(((x, y), long))
            yield a, b, wide, m.pick(("#6c6b68", "#787672", "#9d9a93", "#666563"))


def mend(m, a, b, wide=.8, z=.05, tint="#6c6b68"):
    """A trench from a to b, or a hole, that was filled with another year's asphalt, its rim sealed with tar. It lies 4 mm over asphalt at z. 4 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = (b - a) / np.hypot(*(b - a))
    side = np.array([-way[1], way[0]])
    for grow, high, paint in ((.05, .002, "#3c3b3a"), (0., .004, tint)):
        p = [a - way * grow - side * (wide / 2 + grow), b + way * grow - side * (wide / 2 + grow), b + way * grow + side * (wide / 2 + grow), a - way * grow + side * (wide / 2 + grow)]
        m.quads(TAR, [[(*q, z + high) for q in p]], [np.array(p) * 1.7], tint=paint)


def crack(m, x=0., y=0., long=3., turn=0., z=.05, weeds=True, tint="#4a443a"):
    """A crack that wanders, wide in its middle and closed at both ends, with grass in it if it has been there long enough. It lies 6 mm over ground at z.
    4 triangles a metre, 24 with its weeds."""
    n = max(5, round(long / .45))
    way = np.radians(turn) + np.cumsum(m.dice.uniform(-.5, .5, n))
    line = np.concatenate([[(x, y)], (x, y) + np.cumsum(.45 * np.stack([np.cos(way), np.sin(way)], -1), 0)])
    step = np.gradient(line, axis=0)
    side = np.stack([-step[:, 1], step[:, 0]], -1) / np.hypot(*step.T)[:, None] * (.004 + .016 * np.sin(np.linspace(0, math.pi, n + 1)))[:, None]
    m.grid("soil", [_at(line - side, z + .006), _at(line + side, z + .006)], tint=tint)
    if weeds and m.chance(.6):
        some = line[1:-1:2]
        gardens.tuft(m, m.pick(("grass", "grass", "dock")), _at(some, z), m.dice.uniform(.12, .26, len(some)), 3)

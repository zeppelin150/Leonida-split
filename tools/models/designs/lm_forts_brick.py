"""Brickwork for the three brick forts of Cayo Hueso: faces whose courses run on, arches with their bricks laid one by one, vaults, walls whose tops have come down,
salt and damp, mended places, roots.

Everything is drawn in a wall's own frame: x along it, z up, outside is -y. Brick takes its picture from where it stands in the wall, never from chance.
"""
import math

import numpy as np

from parts.masonry import kiln, slabs
from parts.wear import stain
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import unit
from shop.outline import cells, clip, lines
from shop.solids import tube


class Kiln:
    """What a fort is laid in. finer: how much smaller than its stuff says the bricks are drawn; paints: the same bricks for those laid one by one; salt: how much of
    it has bloomed white; damp: how dark the wall gets near its top; tide: how much salt the spray has left on its foot;
    bloom: the light values of a salted brick, which for red ones must stay cool, or they turn orange."""

    def __init__(self, tint, stuff="oldbrick", finer=1.4, course=.0804, paints=(), mortar="#c9bda4", salt=.5, damp=.4, lumps=.3, tide=0., bloom=(1., .95, .88)):
        self.tide, self.tint, self.stuff, self.finer, self.course = tide, light(tint), stuff, finer, course
        self.bloom = np.array(bloom)
        self.paints, self.mortar, self.salt, self.damp, self.lumps = paints, mortar, salt, damp, lumps

    def tone(self, m, p, tint=None, salt=None):
        """Light values for points in the frame at hand: one barrow of bricks is darker than the next, salt has made some of it pale, damp some of it dark."""
        at = np.asarray(p, float).reshape(-1, 3) @ m.turned.T + m.moved
        lumps = self.lumps * noise(at, 3.1, 7) + .5 * self.lumps * noise(at, .9, 3)
        out = (self.tint if tint is None else light(tint)) * (1 - lumps)[:, None]
        pale = np.clip((noise(at * (1, 1, .7), 2.3, 21) - .56) * 3.4, 0, 1) * (self.salt if salt is None else salt)
        if self.tide:                                                                    # the sea's own mark: pale and ragged up to a man's height
            pale = np.maximum(pale, np.clip(1.25 - at[:, 2] / 2.1 + 1.6 * (noise(at * (1, 1, .5), 1.3, 11) - .5), 0, 1) * self.tide * (at[:, 2] > -.2))
        out = out * (1 - pale[:, None]) + self.bloom * pale[:, None]
        wet = np.clip((noise(at * (1, 1, .35), 1.9, 33) - .55) * 3, 0, 1)[:, None] * self.damp
        return out * (1 - wet * np.array([.62, .55, .6]))

    def up(self, z):
        """The nearest height at which a course ends."""
        return round(z / self.course) * self.course


class Arch:
    """An arched opening w wide: straight to spring, then a piece of a circle that rises by rise (left out: half a round). Drawn about the middle of its foot."""

    def __init__(self, w, spring, rise=None, steps=12):
        self.w, self.spring, self.rise, self.steps = w, spring, min(w / 2, rise or w / 2), steps
        self.r = (w * w / 4 + self.rise ** 2) / (2 * self.rise)
        self.mid, self.half = spring + self.rise - self.r, math.acos(max(-1., min(1., 1 - self.rise / self.r)))
        self.h = spring + self.rise

    def bow(self, by=0., steps=None, a=1., b=-1.):
        """Points of the curve moved out by so much, from the right over the top to the left; a and b cut it short, 1 and -1 being its feet."""
        t = np.linspace(a * self.half, b * self.half, (steps or self.steps) + 1)
        return np.stack([(self.r + by) * np.sin(t), self.mid + (self.r + by) * np.cos(t)], -1)

    def boxes(self, x=0., z=0., cuts=7):
        """It as rectangles, for dirt that has to stop there."""
        xs = np.linspace(-self.w / 2, self.w / 2, cuts + 1)
        high = [self.mid + math.sqrt(max(0., self.r ** 2 - min(abs(a), abs(b)) ** 2 * (a * b > 0))) for a, b in zip(xs, xs[1:])]
        return [(x + a, z, x + b, z + h) for a, b, h in zip(xs, xs[1:], high)]


# faces ----------------------------------------------------------------------------------------------------------------

def net(m, k, p, n, uv, tint=None, stuff=None, salt=None):
    """A net of points p[i][j] that looks along n, whichever way round it was given."""
    p, n = np.asarray(p, float), np.broadcast_to(np.asarray(n, float), np.shape(p))
    i, j = (p.shape[0] - 2) // 2, (p.shape[1] - 2) // 2
    flip = np.cross(p[i, j + 1] - p[i, j], p[i + 1, j] - p[i, j]) @ n[i, j] < 0
    uv = np.asarray(uv, float)
    if flip:
        p, n, uv = p[::-1], n[::-1], uv[::-1]
    look = k.tone(m, p, tint, salt) if stuff in (None, k.stuff) else tint
    m.grid(stuff or k.stuff, p, n, uv * (k.finer if stuff in (None, k.stuff) else 1), tint=look)


def lay(m, k, pts, t, y=0., flip=False, tint=None, stuff=None):
    """Triangles over points (x, z) of a wall."""
    pts, t = np.asarray(pts, float), np.asarray(t).reshape(-1, 3)
    a, b, c = (pts[t[:, j]] for j in range(3))
    size = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    t, size = t[np.abs(size) > 1e-7], size[np.abs(size) > 1e-7]
    t = np.where((size > 0)[:, None] != flip, t, t[:, ::-1])
    p = np.stack([pts[:, 0], np.full(len(pts), y), pts[:, 1]], -1)
    look = k.tone(m, p, tint) if stuff in (None, k.stuff) else tint
    m.put(stuff or k.stuff, p, t, np.repeat([(0., 1. if flip else -1., 0.)], len(p), 0), pts * (k.finer if stuff in (None, k.stuff) else 1), tint=look)


def inside(x, z, boxes, dx=0., dz=0.):
    """Whether a place on a wall lies in one of the boxes (x0, z0, x1, z1), each made larger by dx to the sides and dz up and down."""
    return any(a - dx < x < c + dx and b - dz < z < d + dz for a, b, c, d in boxes)


def face(m, k, outline, arches=(), holes=(), y=0., cut=.9, flip=False, tint=None, stuff=None):
    """A flat piece of wall, its outline convex, cut round arches (x, foot, Arch) and square holes (x0, z0, x1, z1). flip makes it look in."""
    shape = np.asarray(outline, float)
    gone = [*holes, *((x - a.w / 2, z, x + a.w / 2, z + a.h) for x, z, a in arches)]
    pts, t = _tiles(shape, gone, cut)
    lay(m, k, pts, t, y, flip, tint, stuff)
    for x, z, a in arches:
        bow = a.bow() + (x, z)
        top = np.stack([bow[:, 0], np.full(len(bow), z + a.h)], -1)
        i, n = np.arange(len(bow) - 1), len(bow)
        lay(m, k, np.concatenate([bow, top]), np.concatenate([np.stack([i, i + n, i + n + 1], -1), np.stack([i, i + n + 1, i + 1], -1)]), y, flip, tint, stuff)


def _tiles(shape, gone, cut):
    """The outline cut into pieces no longer than cut, those in the boxes of gone left out: points and triangles."""
    stops = [lines(shape[:, j].min(), shape[:, j].max(), cut, [*shape[:, j], *np.reshape(gone, (-1, 4))[:, (j, j + 2)].ravel()]) for j in (0, 1)]
    parts = [clip(np.array([(a, c), (b, c), (b, d), (a, d)]), shape) for a, c, b, d in cells(*stops) if not inside((a + b) / 2, (c + d) / 2, gone)]
    flat = np.array([q[[0, j, j + 1]] for q in parts for j in range(1, len(q) - 1)]).reshape(-1, 2)
    pts, back = np.unique(np.round(flat, 5), axis=0, return_inverse=True)
    return pts, back.reshape(-1, 3)


def lining(m, k, a, y0, y1, x=0., z=0., jambs=True, cut=1.2, tint=None, salt=None, lip=(0., 0.)):
    """The inside of an arched way from y0 to y1: the curve, with its bricks lying lengthwise as in every barrel vault, and its two sides.
    lip: how much further the curve reaches at either end, where the mortar between the bricks round it (voussoirs) lies .002 before the wall."""
    bow, ys = a.bow(), lines(y0, y1, cut)
    run = z + a.spring + np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(bow, axis=0), axis=1))])
    way = unit(np.array([0, a.mid]) - bow)
    p = np.array([[(x + q[0], y, z + q[1]) for q in bow] for y in (ys[0] - lip[0], *ys[1:-1], ys[-1] + lip[1])])
    n = np.broadcast_to(np.stack([way[:, 0], 0 * way[:, 0], way[:, 1]], -1), p.shape)
    net(m, k, p, n, np.stack(np.meshgrid(ys, run, indexing="ij"), -1), tint, salt=salt)
    if jambs and a.spring > .01:
        for s in (-1, 1):
            jamb(m, k, x + s * a.w / 2, -s, ys, z + np.array(lines(0, a.spring, cut)), tint, salt)


def jamb(m, k, x, way, ys, zs, tint=None, salt=None):
    """An upright piece of wall across the frame, which looks along x to way 1 or -1."""
    y, z = np.meshgrid(ys, zs)
    net(m, k, np.stack([np.full(y.shape, float(x)), y, z], -1), (way, 0, 0), np.stack([y, z], -1), tint, salt=salt)


# arches of single bricks -------------------------------------------------------------------------------------------------

def voussoirs(m, k, a, x=0., z=0., y=0., rings=(.23, .23), plain=False, reach=(1., -1.), gone=0., out=.013, step=.083):
    """The bricks of an arch, standing on end side by side in rings, each a little proud of the wall. 10 triangles a brick, plain 2.
    reach: where a broken arch begins and ends, its feet being 1 and -1; gone: how many have dropped out."""
    by = 0.
    for wide in rings:
        n = max(3, round((reach[0] - reach[1]) * a.half * (a.r + by + wide / 2) / step))
        t = np.linspace(reach[0] * a.half, reach[1] * a.half, n + 1)
        gap = .0065 / (a.r + by + wide / 2)
        ends = [(t[1:] + gap, by + .006), (t[:-1] - gap, by + .006), (t[:-1] - gap, by + wide - .006), (t[1:] + gap, by + wide - .006)]
        loose = m.dice.normal(0, .002, (n, 4))
        q = np.stack([np.stack([x + (a.r + g + loose[:, j]) * np.sin(s), z + a.mid + (a.r + g + loose[:, j]) * np.cos(s)], -1) for j, (s, g) in enumerate(ends)], 1)
        keep = m.dice.random(n) >= gone
        bed = np.stack([a.bow(by + d, max(2, round(a.steps * (reach[0] - reach[1]) / 2)), *reach) + (x, z) for d in (wide, 0.)])
        p = np.insert(bed, 1, y - .002, axis=2)
        turned = slice(None, None, -1 if np.cross(p[0, 1] - p[0, 0], p[1, 0] - p[0, 0])[1] > 0 else 1)
        m.both("concrete", p[turned], (0., -1, 0), bed[turned], thick=.001, tint=k.mortar)          # from both sides, because in a ruin some arches stand alone
        with m.at(0, y - .002, 0):
            slabs(m, [*q[keep]], .004 if plain else np.clip(m.dice.normal(out, .003, int(keep.sum())), .005, .024), .004, ringtone(m, k, q[keep].mean(1), y), worn=.16, plain=plain, under=True)
        by += wide


def ringtone(m, k, mid, y):
    """Light values for single bricks: the kiln's own, and the salt and damp of the wall they stand in."""
    at = np.insert(mid, 1, y, axis=1)
    return np.clip(kiln(m, k.paints, len(mid), .1) * (k.tone(m, at) / k.tint) ** .8, .01, .95)


def opening(m, k, a, x=0., z=0., y=0., deep=.5, rings=(.23,), plain=False, back=False, cut=1.2, **look):
    """An arched way through a wall: its lining and the bricks round it, on the far side too if back."""
    lining(m, k, a, y, y + deep, x, z, cut=cut, lip=(.002, .002 * back))
    voussoirs(m, k, a, x, z, y, rings, plain, **look)
    if back:
        with m.at(x, y + deep, z, turn=180):
            voussoirs(m, k, a, 0, 0, 0, rings, plain, **look)


# tops that have come down --------------------------------------------------------------------------------------------------

def crest_of(k, points, long, m, brick=.23, ragged=1.):
    """Where each brick along a broken wall ends: how far along, and the heights between, in whole courses."""
    n = max(1, round(long / brick))
    xs, line = np.linspace(0, long, n + 1), np.asarray(points, float)
    high = np.interp((xs[1:] + xs[:-1]) / 2, line[:, 0], line[:, 1])
    drop = np.repeat(m.dice.choice([0, 0, 1, 1, 2, 3], n), m.dice.choice([1, 1, 2, 3, 4], n))[:n] * ragged          # bricks fall in flights, not one by one
    return xs, np.round(high / k.course - drop) * k.course


def ragged(m, k, points, thick=.5, foot=-.6, ends="lr", arches=(), back=True, top=None, cut=1.1, ragged_=1., brick=.23):
    """A wall whose top has come down brick by brick, in its own frame: points (x, z) say how high it still stands. arches: (x, foot, Arch), which must stay below the
    crest. top: the stuff and tint of its core, or None for brick. Gives back the steps of its crest."""
    long = points[-1][0]
    xs, zs = crest_of(k, points, long, m, brick, ragged_)
    low = min(zs.min(), max(z + a.h for _, z, a in arches) + 1e-6) if arches else k.up(zs.min() - k.course / 2)
    for y, flip in ((0., False), (thick, True))[:1 + back]:
        face(m, k, [(0, foot), (long, foot), (long, low), (0, low)], arches, y=y, flip=flip, cut=cut)
        _teeth(m, k, _runs(xs, zs, low), low, y, flip)
    _steps(m, k, xs, zs, thick, top)
    for s, x, h in ((-1, 0, zs[0]), (1, long, zs[-1])):
        if "lr"[s > 0] in ends:
            jamb(m, k, x, s, (0, thick), lines(foot, h, cut))
    return xs, zs


def _teeth(m, k, runs, low, y, flip):
    """What stands higher than low."""
    if runs:
        q = np.array([[(a, low), (b, low), (b, h), (a, h)] for a, b, h in runs]).reshape(-1, 2)
        first = np.arange(len(runs))[:, None] * 4
        lay(m, k, q, np.concatenate([first + (0, 1, 2), first + (0, 2, 3)]), y, flip)


def _runs(xs, zs, low):
    """Neighbours of one height as one piece, those that end at low left out."""
    out = []
    for a, b, h in zip(xs, xs[1:], zs):
        if h <= low + 1e-6:
            continue
        if out and abs(out[-1][2] - h) < 1e-6 and abs(out[-1][1] - a) < 1e-6:
            out[-1][1] = b
        else:
            out.append([a, b, h])
    return out


def _steps(m, k, xs, zs, thick, top):
    """The level tops of a broken wall and the upright bits between them."""
    flat = np.array([[(a, 0, h), (b, 0, h), (b, thick, h), (a, thick, h)] for a, b, h in _runs(xs, zs, -99)])
    _bits(m, k, flat, (0, 0, 1.), flat[..., :2], top)
    for s in (-1, 1):
        rise = [(x, *sorted((h0, h1))) for x, h0, h1 in zip(xs[1:-1], zs, zs[1:]) if (h1 - h0) * s < -1e-6]
        q = np.array([[(x, 0, a), (x, thick, a), (x, thick, b), (x, 0, b)][::s] for x, a, b in rise]).reshape(-1, 4, 3)
        _bits(m, k, q, (s, 0, 0.), q[..., 1:], top)


def _bits(m, k, q, n, uv, top):
    """Small squares of a wall's top, of brick or of whatever top names."""
    if len(q):
        stuff, tint, finer = (*top, 1) if top else (k.stuff, k.tone(m, q) * .8, k.finer)
        m.quads(stuff, q, uv.reshape(-1, 2) * finer, np.broadcast_to(n, q.shape), tint=tint)


def core(m, points, deep=.8, thick=.35, stuff="rubble", tint="#efe9dd", step=.4, y=0., rough=.5):
    """The white lime and coral rag that fills a fort's wall, laid bare along its broken top: a lumpy back of it over points (x, z)."""
    line = np.asarray(points, float)
    xs = lines(line[0, 0], line[-1, 0], step)
    high = np.interp(xs, line[:, 0], line[:, 1])
    way, lift = np.linspace(0, 1, 7), np.array([-1.3, .35, .85, 1., .9, .4, -1.3])
    fade = np.clip(np.minimum(np.arange(len(xs)), np.arange(len(xs))[::-1]) / 1.5, 0, 1)
    p = np.array([[(x + m.rnd(-.3, .3) * step * (0 < i < len(xs) - 1), y + deep * w + m.rnd(-.07, .07), h + thick * (l * f - 1.3 * (1 - f)) + m.rnd(-rough, rough) * thick * (0 < j < 6) * f)
                   for j, (w, l) in enumerate(zip(way, lift))] for i, (x, h, f) in enumerate(zip(xs, high, fade))])
    p = p if np.cross(p[0, 3] - p[0, 2], p[1, 2] - p[0, 2])[2] > 0 else p[::-1]
    m.both(stuff, p, None, p[..., :2] + (0, 1) * p[..., 2:], thick=.003, tint=light(tint) * m.dice.uniform(.72, 1.08, (p.shape[0] * p.shape[1], 1)))           # its ends stand open


def skinned(m, k, x, z, w, h, y=0., tint="#f0eade", under="rubble"):
    """A place where the outer bricks have fallen and the white lime behind them shows: its edge steps from brick to brick, and a dark line along its top says how
    thick they were. About 150 triangles."""
    rows = max(3, round(h / k.course))
    t = (np.arange(rows) + .5) / rows
    half = w / 2 * np.sqrt(np.clip(1 - (2 * t - .9) ** 2, .06, 1)) * m.dice.uniform(.75, 1.12, rows)
    for j in range(1, rows):                                                                # no course may stick out far past the one below it
        half[j] = np.clip(half[j], half[j - 1] - .2, half[j - 1] + .16)
    mid, q, shade = x + np.cumsum(m.dice.normal(0, .03, rows)), [], []
    for j, (c, r) in enumerate(zip(mid, half)):
        a, b, low = round((c - r) / .115) * .115, round((c + r) / .115) * .115, k.up(z) + j * k.course
        q.append([(a, y - .0035, low), (b, y - .0035, low), (b, y - .0035, low + k.course), (a, y - .0035, low + k.course)])
        shade += [[(a, y - .006, low), (a + .03, y - .006, low), (a + .03, y - .006, low + k.course), (a, y - .006, low + k.course)]]
    for (p, r), (o, u) in zip(zip(q, half), list(zip(q, half))[1:] + [(None, 0)]):
        top, ends = p[2][2], [(p[0][0], p[1][0])] if o is None else [(p[0][0], o[0][0]), (o[1][0], p[1][0])]
        shade += [[(a, y - .006, top - .035), (b, y - .006, top - .035), (b, y - .006, top), (a, y - .006, top)] for a, b in ends if b - a > .02]
    q = np.array(q)
    m.quads(under, q, q[..., (0, 2)], tint=np.repeat(light(tint) * m.dice.uniform(.8, 1.05, (rows, 1)), 4, 0))
    m.quads("concrete", shade, tint="#3a2822")


# marks -----------------------------------------------------------------------------------------------------------------

def mend(m, k, x, z, w, courses, tint="#c9aeae", y=0.):
    """A place mended with bricks of another kiln, toothed into the old ones: 2 triangles a course."""
    z, q = k.up(z), []
    for j in range(courses):
        a, b = (x + s * w / 2 + .11 * ((j + (s > 0)) % 2) + .22 * m.chance(.2) * s for s in (-1, 1))
        q.append([(a, y - .0035, z + j * k.course), (b, y - .0035, z + j * k.course), (b, y - .0035, z + (j + 1) * k.course), (a, y - .0035, z + (j + 1) * k.course)])
    q = np.array(q)
    m.quads(k.stuff, q, (q[..., (0, 2)] + (.47, 0)) * k.finer, tint=k.tone(m, q, tint, salt=.1))


def missing(m, k, spots, y=0., w=.2):
    """Bricks that have dropped out, and the holes that the builders' scaffold left: each one dark, with a light lower edge where dust lies. 4 triangles each."""
    q, dust = [], []
    for x, z in spots:
        z, half = k.up(z) + .008, w * m.rnd(.35, .65)
        q.append([(x - half, y - .0072, z), (x + half, y - .0072, z), (x + half, y - .0072, z + k.course - .014), (x - half, y - .0072, z + k.course - .014)])
        dust.append([(x - half, y - .0082, z), (x + half, y - .0082, z), (x + half, y - .0082, z + .013), (x - half, y - .0082, z + .013)])
    if q:
        m.quads("concrete", q, tint="#241a16")
        m.quads("concrete", dust, tint="#a08f7c")


def scattered(m, x0, x1, z0, z1, count, clear=()):
    """Spots over a wall, outside the squares in clear."""
    spots = [(m.rnd(x0, x1), m.rnd(z0, z1)) for _ in range(count)]
    return [(x, z) for x, z in spots if not any(a - .15 < x < c + .15 and b - .1 < z < d + .1 for a, b, c, d in clear)]


def wash(m, x0, x1, z0, z1, much=.4, y=0., clear=(), tint="#e9e4d8", step=.7, out=.005):
    """What is left of old whitewash, thick in some places and gone from others, fading out to the sides and the top. much runs from 0 to 1."""
    xs, zs = lines(x0, x1, step), lines(z0, z1, step)
    u, v = np.meshgrid((np.array(xs) - x0) / (x1 - x0), (np.array(zs) - z0) / (z1 - z0))
    left = (much * m.dice.uniform(.55, 1.45, u.shape) + .12) * np.clip(np.minimum(u, 1 - u) * 6, 0, 1) * np.clip((1 - v) * 4, 0, 1)
    q, fade = [], []
    for i, j in np.ndindex(len(zs) - 1, len(xs) - 1):
        part = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
        if max(left[a] for a in part) > .15 and not inside((xs[j] + xs[j + 1]) / 2, (zs[i] + zs[i + 1]) / 2, clear, step / 2, step / 2):
            q.append([(xs[b], y - out, zs[a]) for a, b in part]), fade.extend(left[a] for a in part)
    if q:
        q = np.array(q)
        m.quads("wallpaint", q, q[..., (0, 2)], tint=tint, fade=np.clip(fade, 0, 1))


def runs(m, x0, x1, z, count, clear=(), kinds=("drip", "drip", "soot"), size=(1., 2.4), strength=.6, y=0.):
    """What rain has carried down a wall from its top: a few broad marks, not a fringe."""
    for _ in range(count):
        x, w, h = m.rnd(x0 + .7, x1 - .7), m.rnd(.5, 1.5), m.rnd(*size)
        if not any(a - w / 2 < x < c + w / 2 and z - h < d and b < z for a, b, c, d in clear):
            stain(m, m.pick(kinds), x, z, w, h, strength * m.rnd(.6, 1.1), y)


def roots(m, x, z, count=7, spread=1.6, low=0., r=.05, tint="#b5a48d", y=0., clear=None):
    """The roots of a strangler fig, which has sat down on top of a wall and sends them to the ground over its face. About 130 triangles each."""
    for j in range(count):
        at, side = np.array([x + m.rnd(-.25, .25), z + m.rnd(-.05, .15)]), (j - (count - 1) / 2) / max(1, count - 1) * 2 * spread
        fat, n = r * m.rnd(.45, 1.25), 9
        goal = x + side + m.rnd(-.2, .2)
        pts, wob = [], m.rnd(0, 6)
        for i in range(n + 1):
            f = i / n
            px = at[0] + (goal - at[0]) * f ** .75 + .14 * math.sin(wob + f * 7) * math.sin(f * math.pi)
            pz = at[1] + (low - .1 - at[1]) * f ** 1.15
            px = clear(px, pz) if clear else px
            pts.append((px, y - fat * .5, pz))
        thin = np.linspace(fat * 1.2, fat * .55, n + 1)
        thin[0] = fat * .25                                                                     # or one looks into it from the top of the wall
        thin[-1] = thin[-1] if low <= 0 else .003                                               # one that hangs free runs out to a point
        tube(m, "bark", pts, thin, 6, end="none", tint=tint, vary=.1)

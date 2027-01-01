"""Old masonry with arches in it, for forts, churches, cellars, bridges and distilleries: walls cut round arches, the lining of an arched way, arches whose bricks were laid one
by one, barrel vaults, walls whose tops have come down. And what time does to them: bricks that fell out, mended places, leftover whitewash, roots in the joints.

Everything is drawn in a wall's own frame: x along it, z up, outside is -y. A Span knows how an arch runs, a Laid what a wall is laid in; WALLS has brick, red and coral.

    gate = vaults.Span(2.4, 1.7)                                     # 2.4 wide, straight up to 1.7, half a round on that
    vaults.face(m, [(0, 0), (8, 0), (8, 4), (0, 4)], [(4, 0, gate)])
    vaults.opening(m, gate, 4, deep=1.2)

Colour and damp come from where a place lies in the model, so two walls that meet go on into one another.
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import net_normals, unit
from shop.outline import cells, clip, lines
from shop.solids import tube

from .marine import trim
from .masonry import CORAL, OLD, kiln, slabs


class Laid:
    """What a wall is laid in. finer: how much smaller than its stuff says the bricks are drawn; course: how high one row is; paints: the same bricks for those laid one by
    one; rings and step: how deep the rings of an arch are and how wide one stone in them; brick: how long one is. salt: how much has bloomed white, and bloom the light
    values of that, which for red bricks must stay cool; damp: how dark the wet places get; tide: how much salt the spray has left on its foot."""

    def __init__(self, tint, stuff="oldbrick", finer=1.4, course=.0804, paints=OLD, mortar="#c9bda4", salt=.5, damp=.4, lumps=.3, tide=0., bloom=(1., .95, .88),
                 rings=(.23, .23), step=.083, brick=.23):
        self.tint, self.stuff, self.finer, self.course, self.paints, self.mortar = light(tint), stuff, finer, course, paints, mortar
        self.salt, self.damp, self.lumps, self.tide, self.bloom = salt, damp, lumps, tide, np.array(bloom)
        self.rings, self.step, self.brick = rings, step, brick

    def tone(self, m, p, tint=None, salt=None):
        """Light values for points in the frame at hand: one barrow of bricks is darker than the next, salt has made some of it pale, damp some of it dark."""
        at = np.asarray(p, float).reshape(-1, 3) @ m.turned.T + m.moved
        lumps = self.lumps * noise(at, 3.1, 7) + .5 * self.lumps * noise(at, .9, 3)
        out = (self.tint if tint is None else light(tint)) * (1 - lumps)[:, None]
        pale = np.clip((noise(at * (1, 1, .7), 2.3, 21) - .56) * 3.4, 0, 1) * (self.salt if salt is None else salt)
        if self.tide:                                                            # the sea's own mark: pale and ragged up to a man's height
            pale = np.maximum(pale, np.clip(1.25 - at[:, 2] / 2.1 + 1.6 * (noise(at * (1, 1, .5), 1.3, 11) - .5), 0, 1) * self.tide * (at[:, 2] > -.2))
        out = out * (1 - pale[:, None]) + self.bloom * pale[:, None]
        wet = np.clip((noise(at * (1, 1, .35), 1.9, 33) - .55) * 3, 0, 1)[:, None] * self.damp
        return out * (1 - wet * np.array([.62, .55, .6]))

    def up(self, z):
        """The nearest height at which a course ends."""
        return round(z / self.course) * self.course


WALLS = dict(brick=Laid("#e6d9f2", mortar="#cfc4ac", salt=.55, damp=.45),
             red=Laid("#b397b6", "redbrick", 1., .0667, mortar="#d6cfc2", salt=.6, damp=.45, bloom=(.76, .6, .8)),
             coral=Laid("#efe6d6", "coral", 1., .27, CORAL, "#a2977f", .3, .5, .3, rings=(.42,), step=.32, brick=.44))


def _laid(laid):
    return WALLS[laid] if isinstance(laid, str) else laid


class Span:
    """An arched opening w wide: straight to spring, then a piece of a circle that rises by rise (left out: half a round). Drawn about the middle of its foot."""

    def __init__(self, w, spring, rise=None, steps=12):
        self.w, self.spring, self.rise, self.steps = w, spring, min(w / 2, rise or w / 2), steps
        self.r = (w * w / 4 + self.rise ** 2) / (2 * self.rise)
        self.mid, self.half = spring + self.rise - self.r, math.acos(max(-1., min(1., 1 - self.rise / self.r)))
        self.h = spring + self.rise

    def bow(self, by=0., steps=None, a=1., b=-1.):
        """Points (x, z) of the curve moved out by so much, from the right over the top to the left; a and b cut it short, 1 and -1 being its feet."""
        t = np.linspace(a * self.half, b * self.half, (steps or self.steps) + 1)
        return np.stack([(self.r + by) * np.sin(t), self.mid + (self.r + by) * np.cos(t)], -1)

    def boxes(self, x=0., z=0., cuts=7):
        """It as rectangles (x0, z0, x1, z1), for dirt and whitewash that have to stop there."""
        xs = np.linspace(-self.w / 2, self.w / 2, cuts + 1)
        high = [self.mid + math.sqrt(max(0., self.r ** 2 - min(abs(a), abs(b)) ** 2 * (a * b > 0))) for a, b in zip(xs, xs[1:])]
        return [(x + a, z, x + b, z + h) for a, b, h in zip(xs, xs[1:], high)]


# faces ----------------------------------------------------------------------------------------------------------

def _net(m, k, p, n, uv, tint=None, salt=None):
    """A net of points p[i][j] that looks along n, whichever way round it was given."""
    p, n, uv = np.asarray(p, float), np.broadcast_to(np.asarray(n, float), np.shape(p)), np.asarray(uv, float)
    i, j = (p.shape[0] - 2) // 2, (p.shape[1] - 2) // 2
    if np.cross(p[i, j + 1] - p[i, j], p[i + 1, j] - p[i, j]) @ n[i, j] < 0:
        p, n, uv = p[::-1], n[::-1], uv[::-1]
    m.grid(k.stuff, p, n, uv * k.finer, tint=k.tone(m, p, tint, salt))


def _lay(m, k, pts, t, y=0., flip=False, tint=None):
    """Triangles over points (x, z) of a wall."""
    pts, t = np.asarray(pts, float), np.asarray(t).reshape(-1, 3)
    a, b, c = (pts[t[:, j]] for j in range(3))
    size = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    t, size = t[np.abs(size) > 1e-7], size[np.abs(size) > 1e-7]
    t = np.where((size > 0)[:, None] != flip, t, t[:, ::-1])
    p = np.stack([pts[:, 0], np.full(len(pts), y), pts[:, 1]], -1)
    m.put(k.stuff, p, t, np.repeat([(0., 1. if flip else -1., 0.)], len(p), 0), pts * k.finer, tint=k.tone(m, p, tint))


def _inside(x, z, boxes, dx=0., dz=0.):
    """Whether a place on a wall lies in one of the boxes (x0, z0, x1, z1), each made larger by dx to the sides and dz up and down."""
    return any(a - dx < x < c + dx and b - dz < z < d + dz for a, b, c, d in boxes)


def face(m, outline=((-4, 0), (4, 0), (4, 4), (-4, 4)), arches=(), holes=(), laid="brick", y=0., flip=False, tint=None, cut=.9):
    """A flat piece of old wall, its outline convex, cut round arches (x, foot, Span) and square holes (x0, z0, x1, z1). flip makes it look the other way, for a room's
    side. cut is how closely it is divided, which is what damp and salt need to show: 3 triangles a square metre, half of one with cut=2."""
    k, shape = _laid(laid), np.asarray(outline, float)
    gone = [*holes, *((x - a.w / 2, z, x + a.w / 2, z + a.h) for x, z, a in arches)]
    stops = [lines(shape[:, j].min(), shape[:, j].max(), cut, [*shape[:, j], *np.reshape(gone, (-1, 4))[:, (j, j + 2)].ravel()]) for j in (0, 1)]
    parts = [clip(np.array([(a, c), (b, c), (b, d), (a, d)]), shape) for a, c, b, d in cells(*stops) if not _inside((a + b) / 2, (c + d) / 2, gone)]
    flat = np.array([q[[0, j, j + 1]] for q in parts for j in range(1, len(q) - 1)]).reshape(-1, 2)
    pts, back = np.unique(np.round(flat, 5), axis=0, return_inverse=True)
    _lay(m, k, pts, back, y, flip, tint)
    for x, z, a in arches:
        bow, n = a.bow() + (x, z), a.steps + 1
        i, over = np.arange(n - 1), np.stack([bow[:, 0], np.full(n, z + a.h)], -1)
        _lay(m, k, np.concatenate([bow, over]), np.concatenate([np.stack([i, i + n, i + n + 1], -1), np.stack([i, i + n + 1, i + 1], -1)]), y, flip, tint)


def jamb(m, x, way, y0, y1, z0, z1, laid="brick", tint=None, salt=None, cut=1.2):
    """An upright piece of wall across the frame, from y0 to y1, which looks along x to way 1 or -1."""
    y, z = np.meshgrid(lines(y0, y1, cut), lines(z0, z1, cut))
    _net(m, _laid(laid), np.stack([np.full(y.shape, float(x)), y, z], -1), (way, 0, 0), np.stack([y, z], -1), tint, salt)


def lining(m, span, y0=0., y1=.5, laid="brick", x=0., z=0., jambs=True, tint=None, salt=None, cut=1.2):
    """The inside of an arched way from y0 to y1: the curve, its bricks lying lengthwise as in every barrel vault, and its two sides. 24 triangles for every 1.2 m, and 8 for
    the sides."""
    k, bow, ys = _laid(laid), span.bow(), lines(y0, y1, cut)
    run = z + span.spring + np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(bow, axis=0), axis=1))])
    way = unit(np.array([0, span.mid]) - bow)
    p = np.array([[(x + q[0], y, z + q[1]) for q in bow] for y in ys])
    _net(m, k, p, np.broadcast_to(np.stack([way[:, 0], 0 * way[:, 0], way[:, 1]], -1), p.shape), np.stack(np.meshgrid(ys, run, indexing="ij"), -1), tint, salt)
    for s in (-1, 1) if jambs and span.spring > .01 else ():
        jamb(m, x + s * span.w / 2, -s, y0, y1, z, z + span.spring, k, tint, salt, cut)


# arches of single bricks ----------------------------------------------------------------------------------------

def voussoirs(m, span, x=0., z=0., y=0., laid="brick", rings=None, step=None, out=.013, reach=(1., -1.), gone=0., plain=False):
    """The bricks or stones of an arch, standing on end side by side in rings, each a little proud of the wall. 10 triangles a brick, plain 2.

    rings: how deep each ring is, from the inside; step: how wide a stone; left out, they are as the wall is laid. reach: where a broken arch begins and ends, its feet being
    1 and -1. gone: the share that has dropped out."""
    k, by = _laid(laid), 0.
    step = step or k.step
    for wide in rings or k.rings:
        r = span.r + by
        n = max(3, round((reach[0] - reach[1]) * span.half * (r + wide / 2) / step))
        t, gap = np.linspace(reach[0] * span.half, reach[1] * span.half, n + 1), .0065 / (r + wide / 2)
        loose = m.dice.normal(0, .002, (n, 4))
        ends = ((t[1:] + gap, .006), (t[:-1] - gap, .006), (t[:-1] - gap, wide - .006), (t[1:] + gap, wide - .006))
        q = np.stack([np.stack([x + (r + g + loose[:, j]) * np.sin(s), z + span.mid + (r + g + loose[:, j]) * np.cos(s)], -1) for j, (s, g) in enumerate(ends)], 1)
        keep = m.dice.random(n) >= gone
        bed = np.stack([span.bow(by + d, max(2, round(span.steps * (reach[0] - reach[1]) / 2)), *reach) + (x, z) for d in (0., wide)])
        # the mortar behind them, from both sides, because in a ruin some arches stand alone
        m.both("concrete", np.insert(bed, 1, y - .002, axis=2)[:, ::-1], (0., -1, 0), bed[:, ::-1], thick=.001, tint=k.mortar)
        with m.at(0, y - .002, 0):
            high = .004 if plain else np.clip(m.dice.normal(out, .003, int(keep.sum())), .005, .05)
            slabs(m, [*q[keep]], high, .004, _ringtone(m, k, q[keep].mean(1), y), worn=.16, plain=plain, under=True)
        by += wide


def _ringtone(m, k, mid, y):
    """Light values for single bricks: the kiln's own, and the salt and damp of the wall they stand in."""
    at = np.insert(mid, 1, y, axis=1)
    return np.clip(kiln(m, k.paints, len(mid), .1) * (k.tone(m, at) / k.tint) ** .8, .01, .95)


def opening(m, span, x=0., z=0., y=0., deep=.5, laid="brick", rings=None, back=False, plain=False, cut=1.2, **look):
    """An arched way through a wall: its lining and the bricks round it, on the far side too if back. look goes to voussoirs."""
    lining(m, span, y, y + deep, laid, x, z, cut=cut)
    voussoirs(m, span, x, z, y, laid, rings, plain=plain, **look)
    if back:
        with m.at(x, y + deep, z, turn=180):
            voussoirs(m, span, 0, 0, 0, laid, rings, plain=plain, **look)


# vaults ---------------------------------------------------------------------------------------------------------

def barrel(m, w=4.5, long=8., spring=1.7, rise=None, laid="brick", ribs=0, ends="", x=0., y=0., z=0., turn=0., tint=None, steps=14, cut=1.2, plain=False):
    """A room under a barrel vault, as one sees it from within: two walls, the curve over them, and across it so many ribs of cut stone. It runs along y, its middle at x, y.

    ends: f and b shut it in front and behind; cut those round doors with face(flip=True) instead. Nothing is drawn of its outside: shell is its back, as one sees it from a
    roof. 32 triangles a metre, 8 with plain=True, and 140 for a rib."""
    k, span = _laid(laid), Span(w, spring, rise, 8 if plain else steps)
    with m.at(x, y, z, turn):
        lining(m, span, -long / 2, long / 2, k, tint=tint, cut=2.5 if plain else cut)
        for s in [e for e in "fb" if e in ends]:
            with m.at(0, long / 2 if s == "f" else -long / 2, turn=0 if s == "f" else 180):
                _lunette(m, k, span, tint, cut)
        for c in (np.arange(ribs) + .5) / max(ribs, 1) * long - long / 2:
            rib(m, span, c, plain=plain)


def _lunette(m, k, span, tint, cut):
    """The wall that shuts a vault, looking into it."""
    bow = span.bow()
    face(m, [(-span.w / 2, 0), (span.w / 2, 0), (span.w / 2, span.spring), (-span.w / 2, span.spring)], laid=k, tint=tint, cut=cut)
    pts = np.concatenate([bow, np.stack([bow[:, 0], np.full(len(bow), span.spring)], -1)])
    i, n = np.arange(len(bow) - 1), len(bow)
    _lay(m, k, pts, np.concatenate([np.stack([i, i + 1, i + n + 1], -1), np.stack([i, i + n + 1, i + n], -1)]), 0, False, tint)


def rib(m, span, y=0., wide=.3, deep=.16, x=0., z=0., stuff="stone", tint="stone", plain=False):
    """An arch of cut stone under a vault, its middle at y, that comes down both walls to the ground. It has no back, for that lies on the
    vault. 140 triangles, plain 84."""
    w, b, bow = wide / 2, 0 if plain else min(.03, deep * .3), span.bow()
    line = np.concatenate([[(span.w / 2, 0)], bow, [(-span.w / 2, 0)]]) + (x, z)
    shape = [(0, -w), (deep, -w), (deep, w), (0, w)] if plain else [(0, -w), (deep - b, -w), (deep, b - w), (deep, w - b), (deep - b, w), (0, w)]
    trim(m, stuff, shape, np.insert(line, 1, y, axis=1), up=(0, 1, 0), solid=False, tint=tint)


def shell(m, span, y0=0., y1=4., by=.35, x=0., z=0., stuff="concrete", tint="#d2cec2", step=.8):
    """The back of a vault, as one sees it from the roof: a skin of pale lime over the curve, moved out by so much, black along the gutters at its feet. 30 triangles a metre.
    It has no underside and no ends: barrel() is what one sees from within, and walls close it in front and behind."""
    bow, ys = span.bow(by) + (x, z), lines(y0, y1, step)
    p = np.array([[(q[0], y, q[1]) for q in bow[::-1]] for y in ys])
    sag, spots = np.abs(np.linspace(-1, 1, len(bow))), np.clip(noise(p.reshape(-1, 3), .9, 5) - .45, 0, 1).reshape(p.shape[:2])
    tone = light(tint) * ((1 - .55 * sag ** 5) * (1.1 - .55 * spots))[..., None]
    m.grid(stuff, p, net_normals(p), p[..., :2], tint=tone.reshape(-1, 3))


# tops that have come down ---------------------------------------------------------------------------------------

def _crest(m, k, points, long, loose):
    """Where each brick along a broken wall ends: how far along, and the heights between, in whole courses."""
    n = max(1, round(long / k.brick))
    xs, line = np.linspace(0, long, n + 1), np.asarray(points, float)
    high = np.interp((xs[1:] + xs[:-1]) / 2, line[:, 0], line[:, 1])
    drop = np.repeat(m.dice.choice([0, 0, 1, 1, 2, 3], n), m.dice.choice([1, 1, 2, 3, 4], n))[:n] * loose * .08 / k.course          # bricks fall in flights, not one by one
    return xs, np.round(high / k.course - drop) * k.course


def ragged(m, points=((0, 3.), (2, 2.6), (5, 1.2)), thick=.5, laid="brick", foot=0., ends="lr", arches=(), back=True, fill=None, loose=1., cut=1.1):
    """A wall whose top has come down brick by brick, from x = 0: points (x, z) say how high it still stands. 21 triangles a metre.

    arches: (x, foot, Span) in it, x the middle of each, which must end below the wall's top there. ends: the ends one can see, l and r. back=False leaves the far face off. fill: stuff and tint of what its
    top shows, where that is rubble and not brick. loose: how raggedly it broke. Gives back the steps of its top, (x, ...), (z, ...).
    """
    k, long = _laid(laid), points[-1][0]
    xs, zs = _crest(m, k, points, long, loose)
    pieces = [(y, flip, *piece) for y, flip in ((0., False), (thick, True))[:1 + back] for piece in _stretches(k, xs, zs, arches)]
    for y, flip, start, stop, low, mine, runs in pieces:
        face(m, [(start, foot), (stop, foot), (stop, low), (start, low)], mine, laid=k, y=y, flip=flip, cut=cut)
        if runs:                                                                                    # what stands higher than that
            q = np.array([[(a, low), (b, low), (b, h), (a, h)] for a, b, h in runs]).reshape(-1, 2)
            first = np.arange(len(runs))[:, None] * 4
            _lay(m, k, q, np.concatenate([first + (0, 1, 2), first + (0, 2, 3)]), y, flip)
    _steps(m, k, xs, zs, thick, fill)
    for s, x, h in [e for e, side in (((-1, 0, zs[0]), "l"), ((1, long, zs[-1]), "r")) if side in ends]:
        jamb(m, x, s, 0, thick, foot, h, k, cut=cut)
    return xs, zs


def _stretches(k, xs, zs, arches):
    """A broken wall as upright stretches: from, to, how high it is whole there, the arches in it and what stands higher. It is one, unless an arch reaches higher than the
    lowest place of its top; then every arch has one of its own."""
    cuts = [0, xs[-1]]
    if arches and max(z + a.h for _, z, a in arches) > zs.min():
        cuts = sorted({*cuts, *(x + side * a.w / 2 for x, _, a in arches for side in (-1, 1))})
    return [(a, b, *_stretch(k, xs, zs, arches, a, b)) for a, b in zip(cuts, cuts[1:])]


def _stretch(k, xs, zs, arches, start, stop):
    """How high one stretch is whole, the arches in it and what stands higher."""
    left, right = np.clip(xs[:-1], start, stop), np.clip(xs[1:], start, stop)
    here, mine = right - left > 1e-6, [q for q in arches if start < q[0] < stop]
    least = zs[here].min()
    low = min(least, max(z + a.h for _, z, a in mine) + 1e-6) if mine else k.up(least - k.course / 2)
    return low, mine, _runs(np.append(left[here], stop), zs[here], low)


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


def _steps(m, k, xs, zs, thick, fill):
    """The level tops of a broken wall and the upright bits between them."""
    flat = np.array([[(a, 0, h), (b, 0, h), (b, thick, h), (a, thick, h)] for a, b, h in _runs(xs, zs, -99)])
    _bits(m, k, flat, (0, 0, 1.), flat[..., :2], fill)
    for s in (-1, 1):
        rise = [(x, *sorted((h0, h1))) for x, h0, h1 in zip(xs[1:-1], zs, zs[1:]) if (h1 - h0) * s < -1e-6]
        q = np.array([[(x, 0, a), (x, thick, a), (x, thick, b), (x, 0, b)][::s] for x, a, b in rise]).reshape(-1, 4, 3)
        _bits(m, k, q, (s, 0, 0.), q[..., 1:], fill)


def _bits(m, k, q, n, uv, fill):
    """Small squares of a wall's top, of brick or of whatever fill names."""
    if len(q):
        stuff, tint, finer = (*fill, 1) if fill else (k.stuff, k.tone(m, q) * .8, k.finer)
        m.quads(stuff, q, uv.reshape(-1, 2) * finer, np.broadcast_to(n, q.shape), tint=tint)


def filling(m, points=((0, 2.), (4, 1.6)), deep=.8, thick=.35, y=0., stuff="rubble", tint="#efe9dd", step=.4, rough=.5):
    """The lime and coral rag that fills a fort's thick wall, laid bare along its broken top: a lumpy back of it over points (x, z), deep from y on. 60 triangles a metre."""
    line = np.asarray(points, float)
    xs = np.array(lines(line[0, 0], line[-1, 0], step))
    n, way, lift = len(xs), np.linspace(0, 1, 7), np.array([-1.3, .35, .85, 1., .9, .4, -1.3])
    f = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 1.5, 0, 1)[:, None]                  # it comes down to nothing at both ends
    inner, rim = np.pad(np.ones((n - 2, 7)), ((1, 1), (0, 0))), np.array([0, 1, 1, 1, 1, 1, 0.])
    x = xs[:, None] + m.dice.uniform(-.3, .3, (n, 7)) * step * inner
    z = np.interp(xs, line[:, 0], line[:, 1])[:, None] + thick * (lift * f - 1.3 * (1 - f)) + m.dice.uniform(-rough, rough, (n, 7)) * thick * rim * f
    p = np.stack([x, y + deep * way + m.dice.uniform(-.07, .07, (n, 7)), z], -1)[::-1]
    m.both(stuff, p, None, p[..., :2] + (0, 1) * p[..., 2:], thick=.012, tint=light(tint) * m.dice.uniform(.72, 1.08, (n * 7, 1)))          # its ends stand open


# marks ----------------------------------------------------------------------------------------------------------

def spots(m, x0, x1, z0, z1, count, clear=()):
    """So many places (x, z) strewn over a wall, outside the squares in clear. For missing, for weeds in the joints, for nails."""
    out = [(m.rnd(x0, x1), m.rnd(z0, z1)) for _ in range(count)]
    return [(x, z) for x, z in out if not _inside(x, z, clear, .15, .1)]


def missing(m, at=((0, 1.),), laid="brick", y=0., w=.2):
    """Bricks that have dropped out at those places (x, z), and the holes that the builders' scaffold left: each one dark, with a light lower edge where dust lies. 4 triangles
    each."""
    k, q, dust = _laid(laid), [], []
    hole = min(k.course - .014, .12)                                                        # a whole stone never falls out of a wall of coral, only the scaffold's holes show
    for x, z in at:
        z, half = k.up(z) + .008, w * m.rnd(.35, .65) * (1 if k.course < .15 else .7)
        for out, rows, high in ((.0072, q, hole), (.0082, dust, .013)):
            rows.append([(x - half, y - out, z), (x + half, y - out, z), (x + half, y - out, z + high), (x - half, y - out, z + high)])
    if q:
        m.quads("concrete", q, tint="#241a16")
        m.quads("concrete", dust, tint="#a08f7c")


def mended(m, x=0., z=1., w=.8, courses=8, laid="brick", tint="#c9aeae", y=0.):
    """A place mended with bricks of another kiln, toothed into the old ones. 2 triangles a course."""
    k, q, tooth = _laid(laid), [], _laid(laid).brick / 2
    z = k.up(z)
    for j in range(courses):
        a, b = (x + s * w / 2 + tooth * ((j + (s > 0)) % 2) + 2 * tooth * m.chance(.2) * s for s in (-1, 1))
        q.append([(a, y - .0035, z + j * k.course), (b, y - .0035, z + j * k.course), (b, y - .0035, z + (j + 1) * k.course), (a, y - .0035, z + (j + 1) * k.course)])
    q = np.array(q)
    m.quads(k.stuff, q, (q[..., (0, 2)] + (.47, 0)) * k.finer, tint=k.tone(m, q, tint, salt=.1))


def bared(m, x=0., z=1., w=1.4, h=1.1, laid="brick", y=0., under="rubble", tint="#f0eade"):
    """A place where the outer bricks have fallen and the white lime behind them shows: its edge steps from brick to brick, and a dark line along its top says how thick they
    were. Its foot is at z. 80 triangles."""
    k = _laid(laid)
    rows, half_brick = max(3, round(h / k.course)), k.brick / 2
    t = (np.arange(rows) + .5) / rows
    half = w / 2 * np.sqrt(np.clip(1 - (2 * t - .9) ** 2, .06, 1)) * m.dice.uniform(.75, 1.12, rows)
    for j in range(1, rows):                                                                # no course may stick out far past the one below it
        half[j] = np.clip(half[j], half[j - 1] - .2, half[j - 1] + .16)
    mid, foot = x + np.cumsum(m.dice.normal(0, .03, rows)), k.up(z) + k.course * np.arange(rows)
    a, b = (np.round(v / half_brick) * half_brick for v in (mid - half, mid + half))
    box = lambda x0, z0, x1, z1, out: [(x0, y - out, z0), (x1, y - out, z0), (x1, y - out, z1), (x0, y - out, z1)]
    q = np.array([box(a[j], foot[j], b[j], foot[j] + k.course, .0035) for j in range(rows)])
    shade = [box(a[j], foot[j], a[j] + .03, foot[j] + k.course, .006) for j in range(rows)]
    for j in range(rows):
        top = foot[j] + k.course
        ends = [(a[j], b[j])] if j + 1 == rows else [(a[j], a[j + 1]), (b[j + 1], b[j])]
        shade += [box(p, top - .035, r, top, .006) for p, r in ends if r - p > .02]
    m.quads(under, q, q[..., (0, 2)], tint=np.repeat(light(tint) * m.dice.uniform(.8, 1.05, (rows, 1)), 4, 0))
    m.quads("concrete", shade, tint="#3a2822")


def _openings(boxes):
    """Boxes (x0, z0, x1, z1) that stand side by side, as an arch's do, made into one."""
    out = []
    for a, b, c, d in sorted(map(tuple, boxes)):
        if out and abs(out[-1][2] - a) < 1e-6:
            x, low, _, high = out.pop()
            a, b, d = x, min(low, b), max(high, d)
        out.append((a, b, c, d))
    return out


def _stops(low, high, step, boxes, k):
    """Where a wall is cut from low to high so that the edges of the boxes are among its cuts: across with k = 0, up with 1."""
    return lines(low, high, step, [q[j] for q in boxes for j in (k, k + 2)])


def whitewash(m, x0=0., x1=4., z0=0., z1=2.4, much=.4, clear=(), y=0., tint="#e9e4d8", step=.7):
    """What is left of old whitewash, thick in some places and gone from others, fading out to the sides and the top. much runs from 0 to 1, clear lists squares without it, as
    Span.boxes gives them. 5 triangles a square metre."""
    holes = _openings(clear)                                                                         # cut along them, so that it runs up to their edges
    xs, zs = _stops(x0, x1, step, holes, 0), _stops(z0, z1, step, holes, 1)
    u, v = np.meshgrid((xs - x0) / (x1 - x0), (zs - z0) / (z1 - z0))
    left = (much * m.dice.uniform(.55, 1.45, u.shape) + .12) * np.clip(np.minimum(u, 1 - u) * 6, 0, 1) * np.clip((1 - v) * 4, 0, 1)
    q, fade = [], []
    for i, j in np.ndindex(len(zs) - 1, len(xs) - 1):
        part = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
        if max(left[a] for a in part) > .15 and not _inside((xs[j] + xs[j + 1]) / 2, (zs[i] + zs[i + 1]) / 2, holes):
            q.append([(xs[b], y - .005, zs[a]) for a, b in part])
            fade.extend(left[a] for a in part)
    if q:
        q = np.array(q)
        m.quads("wallpaint", q, q[..., (0, 2)], tint=tint, fade=np.clip(fade, 0, 1))


def roots(m, x=0., z=3., count=7, spread=1.6, low=0., r=.05, tint="#b5a48d", y=0., clear=None):
    """The roots of a strangler fig that has sat down on a wall at x, z and sends them to the ground, or to low, over its face. 110 triangles each.

    clear(x, z) gives back where a root has to run instead, to keep it out of an opening."""
    for j in range(count):
        side, fat = (j - (count - 1) / 2) / max(1, count - 1) * 2 * spread, r * m.rnd(.45, 1.25)
        x0, z0, goal, wob = x + m.rnd(-.25, .25), z + m.rnd(-.05, .15), x + side + m.rnd(-.2, .2), m.rnd(0, 6)
        f = np.linspace(0, 1, 10)
        px = x0 + (goal - x0) * f ** .75 + .14 * np.sin(wob + f * 7) * np.sin(f * math.pi)
        pz = z0 + (low - .1 - z0) * f ** 1.15
        if clear:
            px = np.array([clear(a, b) for a, b in zip(px, pz)])
        tube(m, "bark", np.column_stack([px, np.full(10, y - fat * .5), pz]), np.linspace(fat * 1.2, fat * .55, 10), 6, end="none", tint=tint, vary=.1)

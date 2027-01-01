"""Palm-leaf roofs: whole ones over walls or posts (thatch, palapa), tall ones with round ends (bell), one that has sunk in the middle (Sunk), and what they
are made of for a roof of your own: courses of leaf on any slope, roll over a hip or a ridge, rake up a gable, mended for new leaf among the old, and fringe
for anything that hangs. They are looked at from below as often as from outside, so rafters and canes are drawn too."""
import math

import numpy as np

from pictures.tiles import bit
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import net_normals, unit
from shop.outline import circle
from shop.solids import lathe, rod, tube

from . import fittings, roofs
from .rooftop import stick
from .roofs_small import POLE

CANE, DOWN, STRAW = "#b0955f", np.array([0, 0, -1.]), np.array([1.12, .98, .76])          # the scan of thatch is greyer than palm leaf in the sun


def _net(m, stuff, p, out, uv=None, tint=None, lit=False):
    """A net of points, turned over if need be so that it looks the way out points. lit: it also takes the light as if it faced that way."""
    p = np.asarray(p, float)
    turn = slice(None, None, -1 if (net_normals(p) * out).sum() < 0 else 1)
    tint = np.broadcast_to(tint, p.shape)[turn].reshape(-1, 3) if isinstance(tint, np.ndarray) else tint
    m.grid(stuff, p[turn], np.broadcast_to(out, p.shape)[turn] if lit else None, None if uv is None else np.asarray(uv)[turn], tint=tint)


def _run(line):
    """How far along a line each of its points is, from its middle."""
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    return far - far[-1] / 2


def _lump(m, count, by, ring):
    return np.resize(m.dice.uniform(-by, by, (count - ring, 1)), (count, 1))


def between(a, b, gap=.5, least=3):
    """Points from a to b about so far apart."""
    return np.linspace(a, b, max(least, round(float(np.linalg.norm(np.subtract(b, a))) / gap) + 1))


def fringe(m, lines, out, shade=1., tint=None):
    """Dry leaves hanging down over lines of points, given from their roots to their tips, 1.6 m to a repeat. They look the way out points."""
    p, (_, low, _, high) = np.array(lines), bit("fringe")
    far = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a, axis=1).mean() for a, b in zip(p, p[1:])])])
    v = high - .012 - (high - low - .014) * far / far[-1]
    uv = np.stack(np.broadcast_arrays(_run(p[0]) / 1.6 + m.rnd(), v[:, None]), -1)
    lumps = .84 + .36 * noise(p[0] @ m.turned.T + m.moved, .8, 3)[:, None]         # some bundles are older than others
    tone = STRAW * light(tint) * shade * lumps * m.dice.normal(1, .06, (len(p[0]), 1)) * np.interp(far / far[-1], (0, .4, 1), (.6, 1.1, .82))[:, None, None]
    _net(m, "atlas_roof", p, out, uv, tone, True)


# slopes, hips, edges -----------------------------------------------------------------------------------------------------

def courses(m, low, top, tint=None, step=.24, lift=.06, eave=2, frame=True, hang=.46, lining=True):
    """Palm leaf between a low line of points and a high one, left to right seen from outside (the first point again at the end goes round a house): thin
    layers whose torn tips lie on the layer below, no two equally far apart. eave: how many layers hang over the low edge. frame: rafters and canes under it,
    for those who look up, True for all the way to the top or so many canes. lining shuts it off below and at its cut edge; new leaf on an old roof doesn't
    need it. 60 triangles a square metre, 75 with the frame."""
    low, top = np.asarray(low, float), np.asarray(top, float)
    rise, ring = top - low, np.allclose(low[0], low[-1])
    along = np.gradient(np.concatenate([low[-2:-1], low, low[1:2]]), axis=0)[1:-1] if ring else np.gradient(low, axis=0)
    out, up, long = unit(np.cross(along, rise)), unit(rise), float(np.linalg.norm(rise, axis=1).max())
    at = lambda far, off: low + rise * np.reshape(far, (-1, 1)) / long + out * off
    gaps, tone, below = m.dice.uniform(.7, 1.3, max(2, round(long / step))), STRAW * light(tint), None
    for far in np.cumsum(gaps) * long / gaps.sum():
        slip = _lump(m, len(low), .05, ring)
        below = root, tip, high = _on_top(below, np.minimum(far + slip + .1, long), far + slip - hang, lift + _lump(m, len(low), .012, ring))
        tips = at(tip, high)
        fringe(m, [at(root, .012), tips], out, _bleach(m, tips) * m.rnd(.92, 1.08), tint)
    _eave(m, at, low, out, up, lift, eave, ring, tint)
    if lining:
        shut = ([at(0, -.015), at(long, -.015)], out, .5), ([at(.01, lift * .6), at(.01, -.05)], out - up, .2), ([at(far, -.05) for far in (.01, long / 2, long)], -out, .5)
        for rows, way, dark in shut:
            _net(m, "thatch", rows, way, tint=tone * dark)
    if frame:
        _hanging(m, low, out, up, tone), _canes(m, at, long, up, ring, frame)


def _on_top(below, root, tip, high):
    """A layer of leaf from its roots down to its tips, which lie so high above the roof, but never in the plane of the layer below it."""
    if below is not None:
        root0, tip0, high0 = below
        high = np.maximum(high, .012 + (high0 - .012) * (root0 - tip) / (root0 - tip0) + .006)
    return root, tip, high


def _eave(m, at, low, out, up, lift, layers, ring, tint):
    """What hangs over the low edge, each layer shorter and darker than the one before it."""
    lump = lambda by: _lump(m, len(low), by, ring)
    for j in range(layers):
        tip = low + out * (.07 - .045 * j) - up * (.25 - .1 * j + lump(.03)) + DOWN * (.06 + .1 * j + lump(.04))
        fringe(m, ([at(.33, lift * .5)] if j == 0 else []) + [at(.1, lift + .02 - .045 * j), tip], out, 1.05 - .22 * j, tint)


def _bleach(m, p):
    """Sun and rain work on a thatch in patches some metres wide: some of it goes silver, some stays brown. How much red, green and blue is left at each point."""
    old = np.clip(noise(p @ m.turned.T + m.moved, 2.3, 2) * 1.6 - .3, 0, 1)[:, None]
    return (1.14 + .3 * old) * (1 - old * np.array([.08, .03, -.08]))


def _hanging(m, low, out, up, tone):
    """Whole dead leaves that hang out of the edge of a thatch here and there."""
    for j in range(len(low) - 1):
        if m.chance(.4):
            way, long = unit(low[j + 1] - low[j]) * m.rnd(.09, .13), m.rnd(.42, .66)
            root = low[j] + (low[j + 1] - low[j]) * m.rnd() + out[j] * .06 - up[j] * .1
            tip = root + DOWN * long + way * m.rnd(-1, 1) + out[j] * m.rnd(0, .1)
            stick(m, "frond", [tip - way, tip + way, root + way, root - way], tint=np.repeat([tone * m.rnd(.75, 1.1)], 4, 0))


def _canes(m, at, long, up, ring, count):
    """Rafters under a thatch and bamboo across them, which bends where the roof does. count: how many of these, True for as many as it takes to the top."""
    eave, head = at(0, -.095) - up * .1, at(long, -.095)
    count = max(2, round(long / .42)) + 1 if count is True else count
    for j in range(0, len(eave) - ring, 2):
        if np.linalg.norm(head[j] - eave[j]) > .5:
            rod(m, "bare", eave[j], head[j], .032 + m.rnd(0, .01), 6, tint=POLE, vary=.08)
    for k in range(count):
        line = at(min(.42 * k + .05, long * .97), -.068)          # well below the lining, which bends where the roof sinks
        straight = not ring and np.linalg.norm(line[len(line) // 2] - (line[0] + line[-1]) / 2) < .03
        if np.linalg.norm(line[0] - line[1]) > .05:
            tube(m, "paint", line[::len(line) - 1] if straight else line, .012, 3 + ring, end="none", tint=CANE, vary=.1)


def roll(m, line, left, right, wide=.36, high=.15, tint=None, sticks=0., ends="ab"):
    """Leaf bent over a ridge or a hip along a line of points, two layers deep on either side. left and right are the outward ways of the slopes, sticks the gap
    between crossed poles that hold it down, ends the ones that are seen: a the first, b the last. The line may sag. 30 triangles for each point."""
    line = np.asarray(line, float)
    way, top = unit(np.gradient(line, axis=0)), unit(left + right)
    sides = [np.cross(n, way) for n in (left, right)]
    downs = [unit(q) * -np.sign(q @ top)[:, None] for q in sides]
    spot = lambda k, far, off: line + downs[k] * wide * far + (left, right)[k] * off
    lump = lambda by: _lump(m, len(line), by, False)
    rows = [spot(0, .85, 0), spot(0, .4, high * .6), line + top * high * .8, spot(1, .4, high * .6), spot(1, .85, 0)]
    _net(m, "thatch", rows, top, tint=STRAW * light(tint) * .45)
    for k, n in enumerate((left, right)):
        fringe(m, [spot(k, .3, high * .85), spot(k, 1.3 + lump(.14), .07)], n, 1.25, tint)
        fringe(m, [line + top * high * 1.2, spot(k, .42, high * 1.05), spot(k, 1. + lump(.14), .09)], n, 1.12, tint)
    across = [spot(0, 1.1, .05), *(r + top * high * .3 for r in rows[1:4]), spot(1, 1.1, .05)]
    for end in ends:
        j = "ab".index(end)
        edge, out = np.array([r[-j] for r in across]), way[-j] * (2 * j - 1)
        fringe(m, [edge - out * .05, edge + out * .04, edge + out * .08 + DOWN * .26], out, .95, tint)
    if sticks:
        _crossed_poles(m, line, way[0], top, [d[0] for d in downs], wide, high, sticks)


def _crossed_poles(m, line, way, top, downs, wide, high, gap):
    """Pairs of thin poles that cross over a ridge and hold its leaf down."""
    for far in np.arange(gap / 2, np.linalg.norm(line[-1] - line[0]), gap):
        for k in (0, 1):
            c = line[0] + way * (far + .05 * k)
            rod(m, "bare", c + downs[k] * wide * 1.25 + top * (high * .55), c - downs[k] * .26 + top * (high + .3), .019, 5, tint=POLE, vary=.1)


def rake(m, a, b, side, tint=None):
    """The end of a thatch over a gable, from its eave at a up to b: leaves hanging all the way up it. side is 1 or -1, the way out in x."""
    line, out, up = between(a, b, .55), np.array([side, 0, 0.]), unit(np.cross(np.cross(b - a, (0, 0, 1.)), b - a))
    for j in range(2):
        tip = line + out * (.1 - .09 * j) + DOWN * (.24 + .07 * j + _lump(m, len(line), .04, False))
        fringe(m, [line + up * (.125 - .03 * j) - out * (.07 + .02 * j), line + up * (.1 - .03 * j) + out * (.05 - .04 * j), tip], out + up * .5, 1. - .25 * j, tint)
    _net(m, "thatch", [line + up * .06, line - up * .05], out, tint=STRAW * light(tint) * .35)


_rake = rake          # its name when it stood in roofs_more


def mended(m, spot, x0, x1, u0, u1, long, tint=(1.17, 1.23, 1.04), step=.17):
    """New leaf pushed in under the old, layer by layer, still golden. It is widest in the middle and no two layers end in one line, or it would look like a
    mat thrown over the roof. spot(x, u, off) gives points of a slope that is long metres from eave to ridge, off above it, and the way it faces; on one that
    lies flat thatch.spot(corners) is such a function. 10 triangles a layer and metre."""
    middle, half = (x0 + x1) / 2, (x1 - x0) / 2
    for t in np.linspace(0, 1, max(4, round((u1 - u0) * long / step)) + 1):
        wide, c, u = half * (.42 + .58 * math.sin(math.pi * (.1 + .78 * t))) * m.rnd(.84, 1.1), middle + half * m.rnd(-.13, .13), u0 + (u1 - u0) * t
        x = np.linspace(c - wide, c + wide, max(3, round(wide * 2 / .45)) + 1)
        (roots, out), (tips, _) = spot(x, u + .12 / long, .03), spot(x, u - .34 / long, .105)
        fringe(m, [roots, tips + m.dice.uniform(-.02, .02, (len(x), 1)) * out], out, m.rnd(.9, 1.08), tint)


def spot(corners):
    """For mended: the function that finds points on a flat slope, x metres from the left end of its eave, and how long the slope is."""
    p = np.asarray(corners, float)
    n, way = roofs.normal(p), unit(p[1] - p[0])
    climb = p[-1] - p[0] - way * ((p[-1] - p[0]) @ way)
    return lambda x, u, off: (p[0] + np.reshape(x, (-1, 1)) * way + climb * u + n * off, n), float(np.linalg.norm(climb))


# whole roofs -------------------------------------------------------------------------------------------------------------

def thatch(m, w=5., d=4., z=2.4, rise=1.9, kind="hip", over=.55, rake=.35, tint=None, ridge=None, sticks=.9, plain=False):
    """A palm-leaf roof over walls or posts w by d whose beams are at z; its tips hang a metre lower. kind: hip, gable, or cone (w across). ridge is the ridge's length.
    5 by 4 m: 4,200 triangles with the poles and canes seen from below; plain leaves those out and has fewer, longer layers: 1,400."""
    gap, how = (1., dict(step=.4, hang=.62, frame=False)) if plain else (.66, {})
    if kind == "cone":
        return _cone(m, w / 2 + over, z - over * rise / (w / 2), rise * (1 + 2 * over / w), tint, gap, how)
    if w < d:
        with m.at(turn=90):
            return roofs.turned(thatch(m, d, w, z, rise, kind, over, rake, tint, ridge, sticks, plain))
    k, gable = rise / (d / 2), kind == "gable"
    low, top, ey = z + .12 - over * k, z + .12 + rise, d / 2 + over
    run = (max(w - d, w * .16) if ridge is None else ridge) / 2
    run, ex = (w / 2 + rake, w / 2 + rake) if gable else (run, w / 2 + over * (w / 2 - run) / (d / 2))
    c, tops = np.array([(ex, ey, low), (-ex, ey, low), (-ex, -ey, low), (ex, -ey, low)]), np.array([(run, 0, top), (-run, 0, top)])
    planes = [(c[0], c[1], tops[1], tops[0]), (c[1], c[2], tops[1], tops[1]), (c[2], c[3], tops[0], tops[1]), (c[3], c[0], tops[0], tops[0])]
    for p in planes[::1 + gable]:          # a gable roof has only the two long ones
        foot = between(p[0], p[1], gap)
        courses(m, foot, np.linspace(p[3], p[2], len(foot)), tint, **how)
    for j, end in enumerate(tops[[0, 1, 1, 0]]):
        if gable:
            _rake(m, c[j], end, np.sign(c[j][0]), tint)
        else:
            roll(m, between(c[j] + (end - c[j]) * .03, end, gap * .9) + (0, 0, .006 * (j % 2)), roofs.normal(planes[j - 1]), roofs.normal(planes[j]), .22, .11, tint, ends="a")
    roll(m, between(tops[1] - (.12, 0, 0), tops[0] + (.12, 0, 0), gap * .9), roofs.normal(planes[2]), roofs.normal(planes[0]), .36, .16, tint, sticks)
    return planes[::1 + gable]


def _cone(m, r, z, rise, tint, gap, how):
    count = max(10, round(2 * math.pi * r / gap))
    ring = lambda far, up: np.c_[np.resize(circle(far, count), (count + 1, 2)), np.full(count + 1, up)]
    courses(m, ring(r, z), ring(.05, z + rise), tint, **how)
    courses(m, ring(.42, z + rise - .42 * rise / r + .1), ring(.035, z + rise + .16), tint, .2, .05, 1, False, .3)
    with m.at(0, 0, z + rise + .17):
        lathe(m, "thatch", [(.05, -.1), (.075, .0), (.05, .07), (.1, .2), (.06, .26), (0, .27)], seg=7, limit=70, tint=(.8, .8, .8))
        lathe(m, "rope", [(.05, .035), (.072, .05), (.072, .085), (.05, .1)], seg=7, limit=70)


def palapa(m, w=5., d=4., high=2.9, rise=1.8, kind="hip", tint=None, bays=2, **how):
    """A whole thatched shelter: trunks in the ground, beams at high, knee braces and the roof. A cone up to 3.6 m across has one trunk. 5 by 4 m: 4,800 triangles.
    The leaf's tips hang a metre lower than the beams, 1.9 m above the ground as it stands here: much less, and people get them in their faces."""
    look = dict(tint=POLE, vary=.08)
    if kind == "cone" and w <= 3.6:
        rod(m, "bare", (0, 0, -.3), (0, 0, high + rise - .1), .075, 9, taper=.8, **look)
        for x, y in circle(w * .36, 6):
            rod(m, "bare", (0, 0, high - .55), (x, y, high + rise * .22), .03, 6, **look)
        return thatch(m, w, w, high, rise, "cone", tint=tint, **how)
    spots = circle(w / 2, 8, first=22.5) if kind == "cone" else [(x, s * d / 2) for s in (1, -1) for x in np.linspace(s * w / 2, -s * w / 2, bays + 1)]
    for k, (x, y) in enumerate(spots):
        p, q, odd = np.array([x, y, high - .06]), np.array([*spots[(k + 1) % len(spots)], high - .06]), k % 2          # clear of the leaf's lowest layer
        rod(m, "bare", (x, y, -.3), (x * .99, y * .99, high + .04), .075, 9, taper=.86, **look)
        rod(m, "bare", p - unit(q - p) * .2 - (0, 0, odd * .015), q + unit(q - p) * .2 - (0, 0, odd * .015), .055 - odd * .006, 7, **look)         # never two in one place
        for far in (q, np.array([*spots[k - 1], high])):
            rod(m, "bare", p - (0, 0, .55), p + unit(far - p) * .5 - (0, 0, .03), .03, 6, **look)
    return thatch(m, w, d, high, rise, kind, tint=tint, **how)


# a tall one with round ends ----------------------------------------------------------------------------------------------

def _track(reach, y0, y1, gap):
    """The way round a shape with two round ends, its middles at y0 and y1 on the y axis: for each point the middle it belongs to and its direction from there.
    Every line of a roof is made from the same points, so that the layers fit together. Counter-clockwise, the first point again at the end."""
    bow, side = max(6, round(math.pi * reach / gap)), max(1, round((y1 - y0) / gap))
    spots = [(y1, a) for a in np.linspace(0, math.pi, bow + 1)] + [(y, math.pi) for y in np.linspace(y1, y0, side + 1)[1:-1]]
    spots += [(y0, a) for a in np.linspace(math.pi, 2 * math.pi, bow + 1)] + [(y, 2 * math.pi) for y in np.linspace(y0, y1, side + 1)[1:-1]]
    return np.array(spots + spots[:1])


def _round(way, r, z, squash=1.):
    """The points of a track r from its middles, at height z. squash draws the round ends in or out."""
    mid, a = way.T
    return np.column_stack([r * np.cos(a), mid + r * squash * np.sin(a), np.broadcast_to(z, len(a))])


def bell(m, y0=-1.5, y1=1.5, levels=((4., 2.3), (2.6, 3.4), (.05, 6.2)), longer=0., tint=None, gaps=(.6, .8), sticks=.5, horns=True, frame=True, ridge=.34):
    """A tall thatch with round ends that swings out over the eaves like a bell, for a hall or a beach bar. levels: (reach from the ridge's line, height) of the
    eave, the knee and the top. y0 and y1 are the middles of the round ends; the ridge is longer by so much at each end, and the ends are steeper for it.
    horns: two poles crossed over each end of the ridge. About 7,500 triangles for a roof of 9 by 11 metres, 6,500 for this one."""
    (r0, z0), (r1, z1), (r2, z2) = levels
    low, high = _track(r0, y0, y1, gaps[0]), _track(r1, y0 - longer, y1 + longer, gaps[1])
    slope, squash = (z2 - z1) / (r1 - r2), 1 - longer / r1
    courses(m, _round(low, r0, z0), _round(low, r1 - .22, z1 + .1), tint, eave=3, frame=frame)
    courses(m, _round(high, r1 + .1, z1 - .1 * slope + .1, squash), _round(high, r2, z2), tint, frame=False)
    a, b = np.array([0, y0 - longer - .1, z2 + .02]), np.array([0, y1 + longer + .1, z2 + .02])
    left, right = (unit(np.array([s * slope, 0, 1.])) for s in (-1, 1))
    roll(m, between(a, b), left, right, ridge, .16, tint, sticks)
    for s, end in ((-1, a), (1, b)) if horns else ():
        _horns(m, end - (0, s * .12, 0), s)


def _horns(m, at, out, long=.95):
    """Two poles crossed over the end of a ridge, tied where they meet."""
    for s in (-1, 1):
        rod(m, "bare", at + (s * .62, 0, -.52), at + (-s * .3, out * .06, long - .42), .032, 6, taper=.75, tint=POLE, vary=.08)
    fittings.hoop(m, at + (0, out * .03, .1), (0, 1, .1), .07, .016, "rope", 8, None)


# one that nobody has looked after ----------------------------------------------------------------------------------------

class Sunk:
    """A gabled thatch whose ridge, along x, has dropped in the middle, and a piece of one slope has gone. w by d is the house, z its beams.
    Sunk(6, 5, 2.4, 2.2).draw(m), 2,150 triangles. spot(s, x, u) says where the slope on the side s (1 or -1 of y) is at x, a share u of the way up."""

    def __init__(self, w, d, z, rise, over=.75, rake=.5, sag=.4):
        self.half, self.d, self.sag, k = w / 2 + rake, d / 2 + over, sag, rise / (d / 2)
        self.low, self.top = z + .12 - over * k, z + .12 + rise
        self.long, self.out = math.hypot(self.top - self.low, self.d), [unit(np.array([0, s * (self.top - self.low), self.d])) for s in (1, -1)]

    def dip(self, x):
        """How far the ridge has sunk at x."""
        return self.sag * np.cos(np.clip(x / self.half, -1, 1) * math.pi / 2) ** 2 * (1 + .18 * np.sin(x * 2.3))

    def spot(self, s, x, u, off=0.):
        x = np.atleast_1d(np.asarray(x, float))
        low = np.column_stack([x, np.full(len(x), s * self.d), self.low - .3 * self.dip(x)])
        high = np.column_stack([x, np.zeros(len(x)), self.top - self.dip(x)])
        return low + (high - low) * np.reshape(u, (-1, 1)) + self.out[s < 0] * off

    def draw(self, m, hole=(1, -.8, 1.2, .3, .74), tint=None, gap=.75):
        """hole: the side it is on, from where to where along the ridge, and from where to where up the slope, as shares; None for a whole roof."""
        run = lambda a, b: np.linspace(a, b, max(2, round((b - a) / gap)) + 1)
        for s in (1, -1):
            for x0, x1, a, b in self._round(hole) if hole and s == hole[0] else [(-self.half, self.half, 0, 1)]:
                x = run(x0, x1)[::-s]
                courses(m, self.spot(s, x, a), self.spot(s, x, b), tint, eave=2 - (a > 0), frame=3 * (a == 0))
        roll(m, self.spot(1, run(-self.half - .05, self.half + .05), 1), self.out[1], self.out[0], .42, .16, tint)
        for s, e in ((s, e) for s in (1, -1) for e in (-1, 1)):
            rake(m, self.spot(s, e * self.half, 0)[0], self.spot(s, e * self.half, 1)[0], e, tint)
        if hole:
            self._bones(m, *hole)

    def _round(self, hole):
        """The four pieces of a slope that lie round a hole."""
        _, x0, x1, u0, u1 = hole
        return (-self.half, x0, 0, 1), (x1, self.half, 0, 1), (x0, x1, 0, u0), (x0, x1, u1, 1)

    def _bones(self, m, s, x0, x1, u0, u1):
        """Rafters and canes that show where the leaf has gone, one of them broken."""
        for k, x in enumerate(np.arange(x0 + .2, x1, .5)):
            a, b = (self.spot(s, x, u, -.1)[0] for u in (u0 - .06, u1 + .05))
            rod(m, "bare", a, b if k != 1 else a + (b - a) * .45 - (0, 0, .1), .036, 6, tint=POLE, vary=.1)
        for u in np.linspace(u0 + .04, u1 - .05, 4):
            a, b = (self.spot(s, x, u, -.05)[0] for x in (x0 - .1, x1 + .1 - .7 * (u > .6)))
            rod(m, "bare", a, b, .014, 5, tint=CANE, vary=.1)

    def patch(self, m, s, x0, x1, u0, u1):
        """New leaf among the old, from x0 to x1 and between two shares of the way up."""
        mended(m, lambda x, u, off: (self.spot(s, x, u, off), self.out[s < 0]), x0, x1, u0, u1, self.long)

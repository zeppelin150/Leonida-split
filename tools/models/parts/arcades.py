"""Arcades over a pavement, and lighter posts, rails, ceilings and joists for streets of houses: a quarter to a half as dear as the finest forms in porch, stone and orders.

A front is drawn in a wall's own frame: x from 0 to its length, left to right as you stand in the street, z up, outside is -y. Its face is at y = 0
and nothing of it reaches further back than its depth, so that people can walk through behind it from one end to the other.
The pavement and the ceiling are drawn about the middle of the building, its front to +y.
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import arc, lines
from shop.solids import beam, box, floor, lathe, panel, sweep

from .doors import Arch
from .mouldings import blocks, moulding, stones
from .orders import column
from .porch import _spots
from .screens import scroll
from .walls import aside
from .wear import CLEAR, STREAKS, band, free, patches, stain

PLINTH = [(0, 0), (1, 0), (1, .84), (0, 1)]                     # a pier's foot: out and up, as in mouldings.MOULDS
JOINT = "#6a6058"                                               # between two boards it is dark, in the sun too


class Segment(Arch):
    """An arch that is part of a larger circle and meets its piers at an angle. Arch itself leaves them upright, like half an egg."""

    def line(self, grow=0.):
        rise, half = self.h - self.spring, self.w / 2
        r = (half ** 2 + rise ** 2) / (2 * rise)
        a = math.degrees(math.asin(min(1., half / r)))
        return arc(r + grow, 90 - a, 90 + a, self.steps, 0, self.h - r)


# openings and what stands between them --------------------------------------------------------------------------

def bays(long, shares, pier=.5, end=.5):
    """The openings of an arcade, left and right of each: their widths go by shares, with piers so wide between them and at both ends."""
    clear, at, out = (long - 2 * end - pier * (len(shares) - 1)) / sum(shares), end, []
    for share in shares:
        out.append((at, at + share * clear))
        at += share * clear + pier
    return out


def between(long, openings):
    """What is left between the openings, left and right of each, those at the ends included."""
    stops = [0., *(v for o in openings for v in o), long]
    return list(zip(stops[::2], stops[1::2]))


def arches(m, long, high, openings, spring, rise=None, deep=.42, kind=Arch, tint="cream", inside=None, band_=None, ring=None, stuff="stucco", steps=14, age=.3, ends="lr"):
    """The wall that arches carry, from where they spring up to high, seen from both sides; piers and columns are drawn apart.

    rise is how high the arches curve, half their width if left out. band_ is a raised band round each (width, how far out, stuff, tint), ring what
    stone.archring gives. ends: which of its two ends to close, left and right; where two arcades meet at a corner one of them needs none. 140 triangles an
    arch, with a band 240.
    """
    units = [((a + b) / 2, kind(b - a, rise or (b - a) / 2, 0., stuff, tint, deep, band_, steps, ring)) for a, b in openings]
    holes, shape = [u.hole(x, spring) for x, u in units], [(0, spring), (long, spring), (long, high), (0, high)]
    panel(m, stuff, shape, holes, tint=tint), panel(m, stuff, shape, holes, deep, flip=True, tint=inside or tint)
    for x, u in units:
        with m.at(x, 0, spring):
            u.draw(m)
    m.quads(stuff, [[(a, deep, spring), (b, deep, spring), (b, 0, spring), (a, 0, spring)] for a, b in between(long, openings) if b - a > .01], tint=tint)
    m.quads(stuff, [[(x, p, spring), (x, q, spring), (x, q, high), (x, p, high)] for x, p, q in ((0, deep, 0),) * ("l" in ends) + ((long, 0, deep),) * ("r" in ends)], tint=tint)
    band(m, "streaks", 0, long, high, .9, age, holes=holes)


def runs(m, x0, x1, z, high, strength, holes=()):
    """What the rain has drawn below an edge at height z, in a wall's frame. wear.band makes that as dark at one end as at the other; but water spills where a
    gutter is full or a joint has opened, and leaves the wall between nearly clean. 3 triangles a metre."""
    slide, low = m.rnd(), z - high
    own = np.random.default_rng(int(slide * 2 ** 32))          # not m.dice: that would throw everything drawn after this wall differently
    spills = [(own.uniform(x0, x1), own.uniform(.35, .4 + .09 * (x1 - x0)), own.uniform(.6, 1.)) for _ in range(1 + round((x1 - x0) / 4))]
    wet = lambda x: strength * min(1., .2 + sum(top * math.exp(-((x - at) / wide) ** 2) for at, wide, top in spills))
    across, up = lambda x: slide + x / 4 / high, lambda v: STREAKS[0] + .004 + (v - low) / high * (STREAKS[1] - STREAKS[0] - .008)
    for a, b, c, d in _pieces(x0, x1, low, z, holes):
        m.quads("atlas_grime", [[(a, -CLEAR, c), (b, -CLEAR, c), (b, -CLEAR, d), (a, -CLEAR, d)]], [(across(a), up(c)), (across(b), up(c)), (across(b), up(d)), (across(a), up(d))],
                fade=np.array([wet(a), wet(b), wet(b), wet(a)]))


def _pieces(x0, x1, low, top, holes, step=.7):
    """A band of wall in pieces of about a step, without its holes: left, right, bottom and top of each."""
    sides = [v for h in holes for v in (h[0], h[2]) if x0 < v < x1]
    cuts = np.unique(np.round([*np.linspace(x0, x1, max(2, round((x1 - x0) / step) + 1)), *sides], 3))
    return [(a, b, c, d) for a, b in zip(cuts, cuts[1:]) for c, d in free(low, top, [(h[1], h[3]) for h in holes if h[0] < (a + b) / 2 < h[2]])]


def pier(m, x0, x1, z0, z1, deep=.42, tint="cream", trim="white", foot=.42, cap=.17, out=.035, age=.5, stuff="stucco"):
    """A square pier: a plinth, a plastered shaft that is losing its render low down, and a moulded cap where the arches spring. 260 triangles."""
    ring, low, high = [(x0, 0), (x1, 0), (x1, deep), (x0, deep)], z0 + foot * .9, z1 - cap
    moulding(m, ring, PLINTH, z0, foot, out, True, joint=0, tint=trim)
    box(m, stuff, (x0, 0, low), (x1, deep, high + .03), bevel=.016, cut=.9, hide="tb", tint=tint)
    moulding(m, ring, "cap", high, cap, out * 1.5, True, joint=0, tint=trim)
    m.quads("stone", [[(x, y, z1 - .004) for x, y in ring]], tint=trim)          # for the eye that looks down between two arches
    for a, b in zip(ring, ring[1:] + ring[:1]):
        with m.along(a, b):
            wide = math.dist(a, b)
            patches(m, "spall", .02, wide - .02, low, low + 1., age * .55, cut=.33, low=age * .6)
            band(m, "splash", 0, wide, z0, foot, age, y=-out), band(m, "splash", .01, wide - .01, low, .5, age * .8), band(m, "streaks", .01, wide - .01, high, .5, age)


def keystone(m, x, z, w=.2, h=.36, out=.075, tint="white"):
    """The wedge at the crown of an arch, whose underside is at z. 22 triangles."""
    stones(m, [[(x - w * .42, z - .03), (x + w * .42, z - .03), (x + w * .62, z + h), (x - w * .62, z + h)]], out, .018, tint=tint)
    m.quads("stone", [[(x + w * .42, 0, z - .03), (x - w * .42, 0, z - .03), (x - w * .43, 0, z + .01), (x + w * .43, 0, z + .01)]], tint=tint)          # its back, where it hangs into the arch


def twins(m, x, z0, z1, deep=.42, r=.1, gap=.42, tint="white", foot=.5, style="tuscan"):
    """Two slim columns side by side on one block, with another across their tops to carry the arches. 690 triangles."""
    wide = gap + 3.2 * r
    for a, b, grow in ((z0, z0 + foot, 0.), (z0, z0 + .1, .03), (z0 + foot - .07, z0 + foot, .025), (z1 - .2, z1, 0.), (z1 - .07, z1, .03)):
        box(m, "stone", (x - wide / 2 - grow, deep / 2 - 1.6 * r - grow, a), (x + wide / 2 + grow, deep / 2 + 1.6 * r + grow, b), bevel=.012, hide=("b" if a == z0 else "") + ("" if grow else "t"), tint=tint)
    for s in (-1, 1):
        column(m, x + s * gap / 2, deep / 2, z0 + foot, z1 - .2, style, r, tint=tint, plain=True, seg=12)


def ironpost(m, x, y, z0, z1, r=.055, tint="bottle", block="stone"):
    """A cast-iron column on a block of stone: a swelling foot, a collar at the height of a hand, a cap that spreads under the beam. 330 triangles."""
    box(m, "stone", (x - .17, y - .17, z0), (x + .17, y + .17, z0 + .22), bevel=.02, hide="b", tint=block)
    h = z1 - z0 - .22
    line = [(2.2, 0), (2.2, .04), (1.5, .09), (1.7, .14), (1.7, .18), (1.25, .24), (1.2, .9), (1.6, .93), (1.6, .97), (1., 1.02), (.86, h - .32), (1.3, h - .3), (1.3, h - .26), (.95, h - .22), (2.1, h - .05), (2.1, h)]
    lathe(m, "iron", [(r * a, b) for a, b in line], x, y, z0 + .22, 10, limit=50, tint=tint)


def spandrel(m, x, y, z, way, size=.62, tint="bottle"):
    """An iron bracket in the corner between a post and the beam at z, reaching out to way 1 or -1 along x: a bar bent to a quarter round and two scrolls in it."""
    bow = np.insert(arc(size, 180, 90, 8, size, -size) * (way, 1), 1, 0, 1) + (x, y, z)
    for a, b in zip(bow, bow[1:]):
        beam(m, "iron", a, b, .028, .014, up=(0, 1, 0), bevel=0, end="none", tint=tint)
    for a, b in (bow[:2], bow[:-3:-1]):                               # the two ends of the bar
        across, deep = np.cross(unit(a - b), (0, .014, 0)), np.array((0, .007, 0))
        m.quads("iron", [[a - across - deep, a - across + deep, a + across + deep, a + across - deep]], tint=tint)
    with m.at(x, y, z, mirror=way < 0):
        scroll(m, size * .24, -size * .26, size * .46, "C", flip=True, tint=tint, count=11)
        scroll(m, size * .62, -size * .1, size * .17, "S", flat=True, tint=tint, count=9)


# timber ------------------------------------------------------------------------------------------------------------

def turned(m, x, y, z0, z1, wide=.18, tint="white", foot=.34, seg=8):
    """A turned post: square at the foot and the head, a swelling shaft between two rings. 230 triangles, porch.column has one of 390."""
    r, a, b = wide / 2, z0 + foot * (z1 - z0), z1 - .11 * (z1 - z0)
    box(m, "gloss", (x - r, y - r, z0), (x + r, y + r, a), bevel=.012, hide="b", tint=tint), box(m, "gloss", (x - r, y - r, b), (x + r, y + r, z1), bevel=.012, hide="t", tint=tint)
    line = [(.7, 0), (1.05, .02), (1.05, .05), (.56, .085), (.84, .3), (.8, .42), (.52, .87), (.86, .9), (.86, .93), (.6, .96), (.75, 1)]
    lathe(m, "gloss", [(r * p, a + (b - a) * q) for p, q in line], x, y, 0, seg, limit=42, tint=tint)
    top = r - .0115
    m.quads("gloss", [[(x - top, y - top, z1 - .0004), (x + top, y - top, z1 - .0004), (x + top, y + top, z1 - .0004), (x - top, y + top, z1 - .0004)]], tint=tint)          # the beam on it may be thinner


def valance(m, a, b, z, high=.3, tint="white", wide=.1):
    """Boards hung side by side under a beam from a to b (x, y), each sawn to a point below: what keeps the low sun out of a gallery. 16 triangles a board."""
    a, b = np.array([*a, z]), np.array([*b, z])
    run = (b - a) / np.linalg.norm(b - a)
    spots, half, thick = _spots(a, b, wide)[0], run * (wide / 2 - .001), np.array([run[1], -run[0], 0]) * .008
    highs, ends = [high * (1. if k % 2 else .8) for k in range(len(spots))], []
    for k, p in enumerate(spots):
        foot, h = m.dice.normal(0, .004), highs[k]
        p = p + thick / 2
        front = [p - half, p - half - (0, 0, h * .7 + foot), p - (0, 0, h + foot), p + half - (0, 0, h * .7 + foot), p + half]
        for ring in (front, [q - thick for q in front[::-1]]):
            m.put("gloss", ring, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint=tint, vary=.04)
        _edges(m, front, thick, h * .7, [.7 * beside for beside in ([0., *highs][k], [*highs, 0.][k + 1])], tint)
        ends.append(h * .7 + foot)
    _joints(m, np.array([p - half for p in spots] + [spots[-1] + half]), ends, thick * .01)


def _joints(m, top, ends, hair):
    """What one sees between two boards, as far down as the sides of the shorter one go."""
    low = top - np.outer(np.minimum([*ends, 9], [9, *ends]), (0, 0, 1))
    inner = np.stack([top[:-1], low[:-1], low[1:], top[1:]], 1)
    m.quads("dark", np.concatenate([inner + hair, inner[:, ::-1] - hair]), tint=JOINT)


def _edges(m, front, thick, own, others, tint):
    """The sawn ends of a board, which one looks up at, and its sides as far down as the boards beside it don't hide them."""
    faces = [[p, p - thick, q - thick, q] for p, q in zip(front[1:3], front[2:4])]
    for top, low, up, way in ((front[0], front[1], others[0], 1), (front[4], front[3], others[1], -1)):
        if own > up:
            high = top - (0, 0, max(0., up - .01))
            faces.append([high, high - thick, low - thick, low][::way])
    m.quads("gloss", faces, tint=tint)


# rails -------------------------------------------------------------------------------------------------------------------

def ironrail(m, a, b, z, high=.95, tint="bottle", gap=.125, bay=1.9):
    """A light railing from a to b: square bars between flats, and in the middle of each bay a hoop between two more, if there is room for one. 75 triangles a metre and
    90 a bay."""
    long = math.dist(a, b)
    hoops = max(1, round(long / bay)) if long > .5 else 0
    with m.along(a, b, z):
        for h, wide, deep in ((.09, .012, .035), (high - .13, .01, .025), (high, .02, .05)):
            beam(m, "iron", (0, 0, h), (long, 0, h), deep, wide, bevel=0, cut=3., tint=tint)
        xs = np.linspace(0, long, max(2, round(long / gap)) + 1)
        xs[0], xs[-1] = .012, long - .012                             # not in the corner itself, where the next run begins
        blocks(m, "iron", [(x - .007, -.007, .09) for x in xs], [(x + .007, .007, high) for x in xs], "lrkf", tint)
        for x in (np.arange(hoops) + .5) * long / max(1, hoops):
            ring = [(x + .17 * math.cos(t), -.012, .09 + (high - .22) * (.5 + .44 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
            sweep(m, "iron", [(-.008, -.006), (.008, -.006), (.008, .006), (-.008, .006)], ring, up=(0, -1, 0), closed=True, tint=tint)


def splats(m, a, b, z, high=.95, tint="white", top=None, wide=.13, gap=.175):
    """A railing of boards sawn to a waist, as on the old galleries. 110 triangles a metre: for upper floors, for the boards are flat; porch.rail has thick ones."""
    long = math.dist(a, b)
    with m.along(a, b, z):
        beam(m, "gloss", (0, 0, high), (long, 0, high), .09, .05, bevel=.01, cut=3., tint=top or tint)
        beam(m, "gloss", (0, 0, .1), (long, 0, .1), .05, .06, bevel=.006, cut=3., tint=tint)
        count = max(1, round(long / gap))
        for x in (np.arange(count) + .5) * long / count:
            tone = tuple(np.clip(light(tint) * m.rnd(.93, 1.05), 0, 1))
            line = [(w * wide / 2, .12 + (high - .14) * t) for w, t in ((1, 0), (.42, .3), (.95, .5), (.42, .7), (1, 1))]
            net = np.array([[(x - w, 0, v), (x + w, 0, v)] for w, v in line])
            for way, side in ((1, net), (-1, net[:, ::-1])):          # so thin that no edge is missed
                m.grid("gloss", side - (0, way * .00001, 0), None, side[..., (0, 2)], tint=tone)


def balusters(m, path, z, high=.84, gap=.3, piers=2.6, tint="white", wide=.24, ends=True, plain=False):
    """A balustrade of turned stone along a path, as x, y: 50 triangles a baluster, for the ones that are seen from the street below; stone.balustrade has finer ones.
    plain: 20 a baluster, for upper floors. ends: whether piers stand at both ends, or the rails run out into something."""
    for k, (a, b) in enumerate(zip(path, path[1:])):
        stops = np.linspace(0, math.dist(a, b), max(1, round(math.dist(a, b) / piers)) + 1)
        bare = () if ends else (0., stops[-1])[k > 0:1 + (k == len(path) - 2)]
        with m.along(a, b, z):
            _balusters(m, stops, [x for x in stops[k > 0:] if x not in bare], high, gap, wide, tint, plain)
            _stumps(m, bare, high, wide, tint)


def _stumps(m, xs, high, wide, tint):
    """The ends of foot and rail where no pier hides them."""
    for x in xs:
        way, x = (1, x - .0005) if x else (-1, .0005)
        m.quads("stone", [[(x, -w * way, a), (x, w * way, a), (x, w * way, b), (x, -w * way, b)] for a, b, w in ((.0135, .0865, wide * .4 - .0135), (high - .0865, high - .0135, wide / 2 - .0135))], tint=tint)


def _balusters(m, stops, posts, high, gap, wide, tint, plain=False):
    """One straight piece of a balustrade: its foot and its rail, the piers, and what stands between the stops."""
    for h0, h1, w in ((0, .1, wide * .8), (high - .1, high, wide)):
        box(m, "stone", (0, -w / 2, h0), (stops[-1], w / 2, h1), bevel=.014, cut=2.6, hide="lrb"[:2 if h0 else 3], tint=tint)
    for x in posts:
        box(m, "stone", (x - wide * .56, -wide * .56, 0), (x + wide * .56, wide * .56, high + .05), bevel=.014, hide="b", tint=tint)
        w = wide * .56 - .0135
        m.quads("stone", [[(x - w, w, .0005), (x + w, w, .0005), (x + w, -w, .0005), (x - w, -w, .0005)]], tint=tint)          # its underside, where it stands out over the edge of a roof
    line = [(.05, .1), (.085, .36 * high), (.04, high - .1)] if plain else [(.06, .1), (.034, .1 + .12 * high), (.078, .38 * high), (.034, .78 * high), (.055, high - .1)]
    for p, q in zip(stops, stops[1:]):
        count = max(1, round((q - p - wide) / gap))
        for x in p + wide / 2 + (np.arange(count) + .5) * (q - p - wide) / count:
            lathe(m, "stone", line, x, 0, 0, 5 if plain else 6, limit=80, tint=tint, vary=.03)


# overhead and underfoot ---------------------------------------------------------------------------------------------

def boarded(m, x0, y0, x1, y1, z, tint="haint", wide=.15, stuff="paint", run="x", up=False):
    """Painted boards with dark joints between them: a ceiling seen from below, or with up a deck seen from above. 8 triangles a square metre."""
    way, along = 1 if up else -1, run == "x"
    _joint_dark(m, stuff, (x0, y0, x1, y1), z, way, along, tint)
    a0, a1, b0, b1 = (y0, y1, x0, x1) if along else (x0, x1, y0, y1)
    rows = np.linspace(a0, a1, max(2, round((a1 - a0) / wide)) + 1)
    for a, b in zip(rows, rows[1:]):
        joint = [m.rnd(b0 + .5, b1 - .5)] if b1 - b0 > 1 else []          # short boards are in one piece
        stops, drop = lines(b0, b1, 2.6, joint), m.dice.normal(0, .0015)
        drop = abs(drop) if up else drop                              # or one looks in under the wall that stands on a deck
        q = np.array([[(p, a + .003), (r, a + .003), (r, b - .003), (p, b - .003)][::way] for p, r in zip(stops, stops[1:])])
        flat = q if along else q[:, ::-1, ::-1]                       # turned over the diagonal, and round again so that they face the same way
        m.quads(stuff, np.insert(flat, 2, z + drop, 2), q, tint=tint, vary=.05)


def _joint_dark(m, stuff, size, z, way, along, tint):
    """What one sees through the joints of boards at z, from above them too, where they are another floor's ceiling; and at an open end the edges of the outermost boards."""
    x0, y0, x1, y1 = size
    sheet, look = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], dict(tint=JOINT) if way > 0 else {}          # a deck lies in the sun
    floor(m, "dark", sheet, z - .012 * way, cut=9., flip=way < 0, **look)
    with aside(m):          # no thicker than this, or it would lie in one plane with a lid that a model laid on it
        floor(m, "dark", sheet, z - .0121 * way, cut=9., flip=way > 0, **look)
    (dx, dy), (low, top) = (.001, .0035) if along else (.0035, .001), sorted((z, z - .013 * way))
    ring = [(x0 + dx, y0 + dy), (x1 - dx, y0 + dy), (x1 - dx, y1 - dy), (x0 + dx, y1 - dy)]
    edge = [[(*a, low), (*b, low), (*b, top), (*a, top)] for a, b in zip(ring, ring[1:] + ring[:1])]
    m.quads(stuff, edge + [q[::-1] for q in edge], tint=tint)          # both sides: one sees the inner one past the last board


def joists(m, x0, y0, x1, y1, z, gap=.62, wide=.07, high=.15, tint="white", stuff="gloss"):
    """Floor timbers from front to back whose tops are at z. 16 triangles each."""
    for x in np.linspace(x0 + .05, x1 - .05, max(2, round((x1 - x0) / gap) + 1)):
        beam(m, stuff, (x, y0, z - high / 2), (x, y1, z - high / 2), wide, high, bevel=0, cut=9., hide="t", end="none", tint=tint, vary=.04)
        a, b, low, top = x - wide / 2, x + wide / 2, z - high, z - .005          # hollow on top, clear of the floor that lies on them
        for p, q, y in ((a, b, y0), (b, a, y1)):
            m.put(stuff, [(x, y, top), (p, y, z), (p, y, low), (q, y, low), (q, y, z)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint=tint)
        m.quads(stuff, [[(a, y0, z), (x, y0, top), (x, y1, top), (a, y1, z)], [(x, y0, top), (b, y0, z), (b, y1, z), (x, y1, top)]], tint=tint)


def walk(m, half, y0, y1, z=.1, low=-.5, stuff="paving", tint=None, kerb="stone", edge=.26, age=.5):
    """The pavement from y0 at the shop's wall to y1 at the street, as wide as the building: kerb stones along its three open sides, and the footing under them."""
    path = [(half, y0), (half, y1), (-half, y1), (-half, y0)]
    moulding(m, path, [(1, 0), (1, .95), (0, 1), (-edge / .03, 1)], low, z - low, .03, tint=kerb, joint=1.1, vary=.05)
    floor(m, stuff, [(half - edge, y0), (half - edge, y1 - edge), (edge - half, y1 - edge), (edge - half, y0)], z - .001, cut=.9, tint=tint)
    worn(m, half - edge, y0, y1 - edge, z, age)


def worn(m, half, y0, y1, z, age):
    """What years of feet, rain and deliveries leave on a pavement: gum, spills, damp along the wall."""
    for _ in range(int(7 * age) + 2):
        stain(m, m.pick(("blot", "oil", "mud", "moss")), m.rnd(.6 - half, half - .6), m.rnd(y0 + .5, y1 - .4), m.rnd(.5, 1.3), m.rnd(.4, .9), m.rnd(.3, .7) * age, z, flat=True)

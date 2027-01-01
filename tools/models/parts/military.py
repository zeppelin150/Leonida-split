"""What soldiers put up in a hurry: sandbags, gabion walls, wire, blocks, a watchtower, nets, crates; and the marks that fighting leaves on walls.

Metres, standing at x, y on z. Walls run along points with the inside on the left, as fences do. Tents, guns, obstacles and poles are in military_more.py, razor wire in
yard_fences.py. It is all set dressing: nothing here works, and nothing copies a real make.
"""
import math

import numpy as np

from pictures.damage import CELLS as MARKS
from shop import stuffs
from shop.colour import tint as light
from shop.mesh import net_normals, unit
from shop.solids import beam, box, lathe, rod, tube

from . import roofs, steel
from .cloth import CELLS, SACK
from .fittings import bend, spaced
from .props import prop
from .steel import CONCRETE, bar
from .steel_more import SHEETS, mark, sheeting
from .wear import stain
from .yard_fences import barbed
from .yard_more import lamp_head

stuffs.add("camonet", "camonet", 2.4, alpha="MASK", two=True)
EARTH = ("sand", "#c4b08a", "#d2c3a2", "#b8a683")                                       # jute of several lots, all bleached


# sandbags -----------------------------------------------------------------------------------------------------

def _bag(plain):
    """One sandbag a metre long, wide and high, as points, normals, its place in the picture of jute (0 to 1) and triangles. 60 triangles, plain 32."""
    seg, ring = (6, ((-.5, .7, .5), (0, 1, 1), (.5, .7, .5))) if plain else (8, ((-.5, .8, .5), (-.33, 1, 1), (.33, 1, 1), (.5, .8, .5)))
    a = (np.arange(seg) + .5) / seg * 2 * math.pi
    round_ = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .75, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .65], -1) / 2
    p = np.array([[(s, v * w, .5 + u * h) for v, u in round_] for s, w, h in ring])
    n = np.array([[(s * 1.5, v, u) for v, u in round_] for s, w, h in ring])
    fold = np.abs(np.arange(seg) / seg * 2 - 1)                                            # the picture runs up one side and down the other
    uv = np.stack(np.broadcast_arrays(p[..., 0] + .5, fold), -1)
    i, j = np.meshgrid(np.arange(len(ring) - 1), np.arange(seg), indexing="ij")
    b, k = i.ravel() * seg + j.ravel(), i.ravel() * seg + (j.ravel() + 1) % seg
    t = np.concatenate([np.stack([b, k, k + seg], -1), np.stack([b, k + seg, b + seg], -1)])
    lid = np.array([(0, c, c + 1) for c in range(1, seg - 1)])
    first, many = len(ring) * seg, (len(ring) - 1) * seg
    ends = np.concatenate([p[0], p[-1]])
    return (np.concatenate([p.reshape(-1, 3), ends]), np.concatenate([n.reshape(-1, 3), np.repeat([(-1, 0, 0), (1, 0, 0)], seg, 0) + n[[0, -1]].reshape(-1, 3)]),
            np.concatenate([uv.reshape(-1, 2), ends[:, 1:] * (.5, .3) + (.5, .2)]), np.concatenate([t, lid[:, ::-1] + first, lid + first + seg]),
            np.r_[np.arange(first), np.arange(seg), np.arange(seg) + many])


def sandbags(m, at=((0, 0, 0),), turn=0., tip=0., size=(.56, .34, .195), tints=EARTH, soft=1., plain=False):
    """Sandbags, one at each spot (x, y, z), turned so many degrees each, no two filled alike. 60 triangles a bag, plain 32. Walls and rings are laid by the two below."""
    p, n, uv, t, same = _bag(plain)
    at, many, k = np.reshape(at, (-1, 3)).astype(float), np.size(at) // 3, CELLS["burlap"][0]
    big = np.array(size) * (1 + m.dice.normal(0, (.03, .05, .05), (many, 3)) * soft)
    lump = 1 + m.dice.normal(0, .035 * soft, (many, same.max() + 1, 1))[:, same]
    q = p * lump * big[:, None]
    q[..., 2] -= (p[:, 0] * 2) ** 2 * m.dice.uniform(.05, .2, (many, 1)) * big[:, 2:]      # the ends droop over the joints below
    a, b = (np.radians(np.broadcast_to(v, many))[:, None] for v in (turn, tip))
    way = np.broadcast_to(n, q.shape) / big[:, None]
    q, way = (np.stack([v[..., 0], v[..., 1] * np.cos(b) - v[..., 2] * np.sin(b), v[..., 1] * np.sin(b) + v[..., 2] * np.cos(b)], -1) for v in (q, way))
    q, way = (np.stack([v[..., 0] * np.cos(a) - v[..., 1] * np.sin(a), v[..., 0] * np.sin(a) + v[..., 1] * np.cos(a), v[..., 2]], -1) for v in (q, way))
    turned = np.where(m.dice.random((many, 1, 2)) < .5, uv, 1 - uv)
    uv = (np.clip(turned, 0, 1) * (1 - 16 / 512) + 8 / 512 + (k % 4, 3 - k // 4)) / 4
    tone = np.array([light(c) for c in tints])[m.dice.integers(len(tints), size=many)] * (1 + m.dice.normal(0, .07, (many, 1)))
    m.put(SACK, q + at[:, None], t + np.arange(many)[:, None, None] * len(p), unit(way), uv, tint=np.repeat(tone, len(p), 0))


def _on(path, s):
    """Points so many metres along a path, and the way it runs there, taken over the length of a bag."""
    run = np.append(0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1)))
    spot_ = lambda v: np.stack([np.interp(v, run, path[:, k]) for k in range(2)], -1)
    a, b = spot_(np.clip(s - .2, 0, run[-1])), spot_(np.clip(s + .2, 0, run[-1]))
    return (a + b) / 2, unit(b - a)


def sandbag_wall(m, points=((-2, 0), (2, 0)), high=1.1, deep=1, gaps=(), z=0., bag=(.56, .34, .195), tints=EARTH, worn=.25, sag=.6, close=False, plain=False):
    """A wall of sandbags along points, laid in courses with the joints broken, every fourth course across it when it is deep, settled and sagging, the top course ragged with
    its bags fallen outside and some split. deep: bags thick at its foot. gaps: (from, to, lowest, highest) in metres along it and up it, for a gun slot or a way through.
    780 triangles a metre at 1.1 m high, plain 420; 1,200 and 640 two bags deep."""
    path = np.array([*points, *points[:close]], float)[:, :2]
    long, rows = float(np.linalg.norm(np.diff(path, axis=0), axis=1).sum()), max(1, round(high / (bag[2] * .86)))
    a, out = m.dice.uniform(0, 6, 2), []
    for r in range(rows):
        for s, line, across in _course(r, rows, long, deep, bag, close):
            at, way = _on(path, s)
            inward = np.stack([-way[:, 1], way[:, 0]], -1)
            dip = sag * .11 * (1 + np.sin(s * 1.1 + a[0]) * .6 + np.sin(s * 2.7 + a[1]) * .4)
            at = at + inward * (line * bag[1] * .95 + r * .008 + m.dice.normal(0, .012, (len(s), 1)))
            turn = np.degrees(np.arctan2(way[:, 1], way[:, 0])) + 90 * across + m.dice.normal(0, 3.5, len(s))
            out.append(np.column_stack([at, z + r * bag[2] * .86 * (1 - dip), turn, s, np.full(len(s), r), *-inward.T]))
    out = np.concatenate(out)
    for lo, hi, low, top in gaps:
        out = out[~((out[:, 4] > lo) & (out[:, 4] < hi) & (out[:, 2] - z + bag[2] / 2 > low) & (out[:, 2] - z + bag[2] / 2 < top))]
    loose = (out[:, 5] == rows - 1) & (m.dice.random(len(out)) < worn)
    _fallen(m, out[loose & (m.dice.random(len(out)) < .6)], z, bag, tints, plain)
    sandbags(m, out[~loose, :3], out[~loose, 3], m.dice.normal(0, 2, (~loose).sum()), bag, tints, plain=plain)


def _course(r, rows, long, deep, bag, close):
    """One course: for each line of bags in it, how far along they lie, which line it is, and whether they lie across the wall."""
    if deep > 1 and r % 4 == 3:
        n = max(1, round(long / (bag[1] * .97)))
        return [((np.arange(n) + .5) * long / n, np.full((n, 1), (deep - 1) / 2), 1)]
    n, lines = max(1, round(long / (bag[0] * .95))), max(1, deep - r // 4)
    lines = range(lines) if r == rows - 1 else {0, lines - 1}                                    # what lies inside a thick wall is never seen
    whole, across = ((np.arange(n) + .5 + .5 * (r % 2) * close) * long / n) % long, np.zeros(0)
    if r % 2 and n > 1 and not close:                                                           # the odd courses end with a bag laid across
        whole, across = np.linspace(bag[1] + bag[0] / 2, long - bag[1] - bag[0] / 2, n - 1), np.array([bag[1] * .5, long - bag[1] * .5])
    return [(at, np.full((len(at), 1), k), turned) for k in lines for at, turned in ((whole, 0), (across, 1))]


def _fallen(m, rows, z, bag, tints, plain):
    """Bags that came down in front of their wall; some have split and run out."""
    if not len(rows):
        return
    far = m.dice.uniform(.28, .7, (len(rows), 1))
    at = np.column_stack([rows[:, :2] + rows[:, 6:8] * far, np.full(len(rows), z - .01)])
    sandbags(m, at, m.dice.uniform(0, 360, len(rows)), m.dice.uniform(-16, 16, len(rows)), bag, tints, plain=plain)
    for q in at[m.dice.random(len(rows)) < .5]:
        spill(m, q[0] + m.rnd(-.2, .2), q[1] + m.rnd(-.2, .2), z, m.rnd(.25, .4))


def spill(m, x=0., y=0., z=0., r=.35, high=None, stuff="sand", tint=None, seg=9):
    """A little heap of sand that has run out of a split bag. 36 triangles."""
    far, a = r * (1 + m.dice.normal(0, .14, seg + 1)), np.linspace(0, 2 * math.pi, seg + 1)
    far[-1], top = far[0], high or r * .32
    net = np.array([[(x + k * v * math.cos(b), y + k * v * math.sin(b), z + h) for v, b in zip(far, a)] for k, h in ((1, -.01), (.45, top * .7), (0, top))])
    n = net_normals(net)
    n[-1] = 0, 0, 1
    m.grid(stuff, net, n, tint=tint)


def sandbag_ring(m, r=1.7, high=1.05, x=0., y=0., z=0., slot=.9, way_in=.8, deep=1, sill=.75, turn=0., tints=EARTH, worn=.2, plain=False):
    """A round post of sandbags with a slot to the front (so wide, its sill so high; 0 for none) and a way in at the back (0 shuts it). 6,800 triangles, plain 3,600."""
    open_ = way_in / r / 2
    a = np.linspace(-math.pi / 2 + open_, 1.5 * math.pi - open_, 25)
    long = r * (2 * math.pi - 2 * open_)
    gaps = ((long / 2 - slot / 2, long / 2 + slot / 2, sill, 9.),) if slot else ()
    with m.at(x, y, z, turn):
        sandbag_wall(m, np.stack([r * np.cos(a), r * np.sin(a)], -1), high, deep, gaps, tints=tints, worn=worn, close=False, plain=plain)


# gabions, wire, blocks ----------------------------------------------------------------------------------------

def gabions(m, points=((-3.2, 0), (3.2, 0)), high=1.37, deep=1.06, tiers=1, z=0., tint="#b9a988", cell=1.07, fill="sand", close=False, plain=False):
    """A wall of wire cells lined with cloth and filled with earth, bulging, heaped along the top, rods down the joints. 114 triangles a cell, plain 29. Each tier above the
    first stands back a little."""
    p = [*points, *points[:close]]
    for t in range(tiers):
        for k, (a, b) in enumerate(zip(p, p[1:])):
            with m.along(a, b, z + t * high * .97), m.at(deep * bool(k or close), t * .12):
                long = math.dist(a, b) - deep * bool(k or close)
                _gabion_row(m, long, high, deep - t * .24, max(1, round(long / cell)), t == tiers - 1, tint, fill, plain)


def _gabion_row(m, long, high, deep, n, top, tint, fill, plain):
    """One straight run of cells."""
    fine, up = (2, 1) if plain else (3, 3)
    x, v = np.linspace(0, long, n * fine + 1), np.linspace(0, 1, up + 1)
    belly = np.abs(np.sin(np.linspace(0, math.pi * n, n * fine + 1))) * np.sin(math.pi * (.14 + .72 * v[:, None])) * .075 * (1 + m.dice.normal(0, .25, (up + 1, n * fine + 1)))
    tone = light(tint) * (1 + np.append(0, np.repeat(m.dice.normal(0, .05, n), fine)))[:, None]
    for s in (-1, 1):
        face = np.stack([np.broadcast_to(x, belly.shape), deep / 2 + s * (deep / 2 + belly), np.broadcast_to(v[:, None] * high, belly.shape)], -1)[:, ::-s]
        m.grid("canvas", face, tint=np.tile(tone[::-s], (up + 1, 1)))
        m.grid("gabion", face + (0, s * .012, 0), tint="silver")
    for e, way in ((0, 1), (long, -1)):
        end = np.array([[(e, c, h) for c in (deep, deep / 2, 0)][::way] for h in (0, high / 2, high)])
        end[1, 1, 0] -= way * .06
        m.grid("canvas", end, tint=tint), m.grid("gabion", end - (way * .012, 0, 0), tint="silver")
    if top:
        _heaped(m, x, deep, high, fill, plain)
    for c, y in np.ndindex(n + 1, 0 if plain else 2):
        rod(m, "iron", (long * c / n, y * (deep + .032) - .016, .02), (long * c / n, y * (deep + .032) - .016, high + .03), .011, 3, 9., tint="silver")


def _heaped(m, x, deep, high, fill, plain):
    """The earth along the top of a run of cells."""
    d = np.array([.02, .5, .98] if plain else [.02, .3, .7, .98]) * deep
    rise = np.sin(math.pi * d / deep)[:, None] * m.dice.uniform(.3, 1.3, (len(d), len(x))) * .14 * (np.minimum(x, x[-1] - x) > .01)
    m.grid(fill, np.stack([np.broadcast_to(x, rise.shape), np.broadcast_to(d[:, None], rise.shape), high - .07 + rise], -1), tint="#cdbf9f" if fill == "sand" else None)


def knife_rest(m, long=2.8, high=1.1, x=0., y=0., z=0., turn=0., steel_=False, tint=None, plain=False):
    """A barrier that can be carried into a road: two timber crosses on a pole (angle iron if steel_), strung with barbed wire. 440 triangles, plain 170."""
    w, c, stuff = high * .52, long / 2 - .3, "duct" if steel_ else "dock"
    with m.at(x, y, z, turn):
        for e, s in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            p, q = (e * c + s * .035, -s * w, 0), (e * c + s * .035, s * w, high)
            bar(m, p, q, "l", .07, t=.008, tint=tint or "rust") if steel_ else beam(m, stuff, p, q, .07, .09, None, 0, 1.3, tint=tint, vary=.08)
        rod(m, stuff, (-long / 2, 0, high / 2 + .09), (long / 2, 0, high / 2 + .09), .04, 6 if plain else 8, tint=None if steel_ else tint)
        if not plain:
            _lashed(m, c, high)
        _strung(m, c, w, high, plain)


def _lashed(m, c, high):
    """The rope that ties a knife rest's crosses to its pole, three turns to each."""
    for e, k in ((-c, 0), (-c, 1), (-c, 2), (c, 0), (c, 1), (c, 2)):
        tube(m, "rope", [(e + .1 * math.cos(a), .075 * math.sin(a), high / 2 + .06 + .08 * math.sin(a + k)) for a in np.linspace(0, 2 * math.pi, 7)], .008, 3, end="none")


def _strung(m, c, w, high, plain):
    """The wire of a knife rest: from cross to cross along its tips and feet, crossed on three sides, and two strands through its middle."""
    tips = [(-w, high), (w, high), (w, .04), (-w, .04)]
    for k, (a, b) in enumerate(zip(tips, tips[1:] + tips[:1])):
        barbed(m, [(-c, *a), (c, *a)], .04, thread=not plain)
        if k != 2:
            barbed(m, [(-c, *a), (c, *b)], .03, thread=False), barbed(m, [(-c, *b), (c, *a)], .03, thread=False)
    for a in (-.3, .3):
        barbed(m, [(-c, a * w * 2, high * .5 + a * .5), (c, a * w * 2, high * .5 + a * .5)], .05, thread=False)


def cast(m, line, stuff="concrete", x=0., y=0., cut=.12, loop=.1, **look):
    """A cast piece with four flat sides and its corners cut off: line gives half its width and the height, from the bottom up. loop: how far its lifting ring stands up.
    16 triangles a step, 6 for its top and 50 for the loop."""
    rings = [np.array([(x + a * r, y + b * r, h) for a, b in ((1, cut - 1), (1, 1 - cut), (1 - cut, 1), (cut - 1, 1), (-1, 1 - cut), (-1, cut - 1), (cut - 1, -1), (1 - cut, -1))]) for r, h in line]
    for p, q in zip(rings, rings[1:]):
        m.quads(stuff, np.stack([p, np.roll(p, -1, 0), np.roll(q, -1, 0), q], 1), **look)
    m.put(stuff, rings[-1], [(0, k, k + 1) for k in range(1, 7)], **look)
    if loop:
        top, k = line[-1][1], loop * .7
        tube(m, "rust", bend([(x - k, y, top - .02), (x - k, y, top + loop), (x + k, y, top + loop), (x + k, y, top - .02)], loop * .4, 2), .01, 4, end="none")


def block(m, long=1.5, wide=.75, high=.75, x=0., y=0., z=0., turn=0., tint=CONCRETE, lugs=True, hazard=False, plain=False):
    """A cast block that roads are shut with: lugs on top that the next one sits on, a lifting loop, chipped edges. hazard paints stripes on it. 216 triangles, plain 20."""
    with m.at(x, y, z, turn):
        box(m, "concrete", (-long / 2, -wide / 2, 0), (long / 2, wide / 2, high), 0 if plain else .035, 1.2, tint=tint, vary=.06)
        if plain:
            return
        for c in (np.arange(round(long / .75)) - (round(long / .75) - 1) / 2) * .75 if lugs else ():
            cast(m, [(.19, high - .01), (.13, high + .09)], x=c, loop=.07, tint=tint)
        for s in (0, 180):
            with m.at(turn=s), m.at(0, -wide / 2):
                if hazard:
                    for c in np.arange(round(long / .75)) * .75 - long / 2 + .375:
                        mark(m, "hazard", c, high * .5, .72, .18)
                mark(m, m.pick(("render0", "render1", "render2")), m.rnd(-.5, .5) * long * .8, m.rnd(.1, .9) * high, m.rnd(.12, .25), y=-.002)
                stain(m, "drip", m.rnd(-.4, .4) * long, high - .02, .5, high * .7, .8, -.008)


def tooth(m, high=.95, foot=1., top=.36, x=0., y=0., z=0., turn=0., tint=None, plain=False):
    """A dragon's tooth: a cast pyramid with its point cut off, on a skirt, a loop on top. 126 triangles, plain 22."""
    a, b = foot / 2, top / 2
    with m.at(x, y, z, turn):
        cast(m, [(a, 0), (b, high)] if plain else [(a, -.1), (a, .12), (a * .93, .15), (b * 1.07, high - .03), (b, high)], "cement", loop=.1 * (not plain), tint=tint, vary=.06)


def teeth(m, points=((-4, 0), (4, 0)), gap=1.5, rows=2, high=.95, plain=False):
    """Rows of dragon's teeth along points, set like a chequer board, the odd one tipped."""
    spots = spaced([(*q, 0.)[:3] for q in points], gap)
    for r in range(rows):
        for k, (a, b) in enumerate(zip(spots, spots[1:])):
            way = unit(b - a)
            at = a + (b - a) * (.25 + .5 * (r % 2)) + np.array([-way[1], way[0], 0]) * r * gap * .85
            with m.at(*at, turn=math.degrees(math.atan2(way[1], way[0])) + m.rnd(-6, 6), tip=m.rnd(-9, 9) * m.chance(.2)):
                tooth(m, high * m.rnd(.92, 1.05), plain=plain)


def hedgehog(m, size=1.5, x=0., y=0., z=0., turn=0., tint="rust", plain=False):
    """Three steel joists bolted crosswise, standing on three ends. 290 triangles, plain 36."""
    down = math.radians(35.26)
    with m.at(x, y, z + size / 2 * math.sin(down) + .03, turn):
        for k in range(3):
            a = math.radians(120 * k)
            way, off = np.array([math.cos(a) * math.cos(down), math.sin(a) * math.cos(down), -math.sin(down)]), np.array([-math.sin(a), math.cos(a), 0]) * .07
            look = dict(stuff="rust", tint=None) if tint == "rust" else dict(tint=tint)
            bar(m, off - way * size / 2, off + way * size / 2, "box" if plain else "i", .14, .11, t=.012, up=(0, 0, 1), **look)
            if not plain:
                steel.gusset(m, off * 1.9 + way * .02, way, off, .3, .2, .012, [(-.1, 0), (.1, 0)], tint="brown")


# a place to look out from -------------------------------------------------------------------------------------

def watchtower(m, h=9., size=2.6, walls="sheet", legs="steel", tint="army", roof="silver", x=0., y=0., z=0., turn=0., lamp=True, plain=False):
    """A guard tower h high to its eaves, floor 2.3 below them: braced legs, a boarded floor, a breast-high wall with a slot of air above it, a tin roof with four slopes, a
    searchlight, a caged ladder up the back. walls: sheet, block or bags. legs: steel or timber. 6,000 triangles, plain 2,500; half as
    many of blocks on timber, twice as many with bags."""
    floor, half = h - 2.3, size / 2
    with m.at(x, y, z, turn):
        if legs == "steel":
            steel.lattice(m, floor - .1, size * 1.3, size * .88, tint=tint, leg=.1, web=.055, ratio=1.25, bolted=1, plain=plain)
        else:
            _timber_legs(m, floor - .1, size * .62, size * .42, plain)
        for c in np.linspace(-half + .1, half - .1, 4):
            beam(m, "dock", (c, -half, floor - .08), (c, half, floor - .08), .07, .14, None, 0, 1.3)
        box(m, "dock", (-half, -half, floor - .01), (half, half, floor + .04), 0, 1.3)
        corners = np.array([(half, half), (-half, half), (-half, -half), (half, -half)]) * .96
        for c in corners:
            beam(m, "dock", (*c, floor), (*c, h), .09, .09, None, 0, 1.5, tint="brown")
        for k, (a, b) in enumerate(zip(corners, np.roll(corners, -1, 0))):
            with m.along(a, b, floor + .04):
                _breastwork(m, math.dist(a, b), walls, tint, k == 2, plain)
        _hat(m, half + .45, h, .32, roof)
        if lamp:
            lamp_head(m, half * .55, half + .1, floor + 1.12, .4, 25, plain=plain)
        with m.at(0, -half - .02, 0):
            steel.caged(m, floor + .05, .45, .12, tint=tint, over=1., plain=True, tie=3.)


def _timber_legs(m, h, foot_, top, plain):
    """Four raking poles with crossed braces."""
    at = lambda s, t, z: np.array([s, t, 0]) * (foot_ + (top - foot_) * z / h) + (0, 0, z)
    sides = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for s, t in sides:
        rod(m, "dark", at(s, t, -.2), at(s, t, h), .1, 6 if plain else 9, 1.5, taper=.85)
    n = max(2, round(h / 2.6))
    for k in range(n):
        for p, q in zip(sides, sides[1:] + sides[:1]):
            out = np.array([p[0] + q[0], p[1] + q[1], 0]) * .05
            for a, b, e in ((p, q, 1.), (q, p, 1.5)):
                beam(m, "dark", at(*a, h * k / n + .15) + out * e, at(*b, h * (k + 1) / n - .15) + out * e, .035, .12, out, 0, 1.5)


def _breastwork(m, long, walls, tint, gate, plain):
    """One side of a tower's wall, 1.05 m high, with a way through for the ladder at the back."""
    legs = ((0, long / 2 - .36), (long / 2 + .36, long)) if gate else ((0, long),)
    for a, b in legs:
        if walls == "block":
            box(m, "cinder", (a, -.06, 0), (b, .1, 1.05), 0 if plain else .006, 1.3), box(m, "concrete", (a - .02, -.09, 1.05), (b + .02, .13, 1.11), 0, 1.3, tint=CONCRETE)
        elif walls == "bags":
            sandbag_wall(m, ((a + .02, .06), (b - .02, .06)), 1.0, worn=0, plain=plain)
        else:
            sheeting(m, a, b, -.16, 1.05, "wave" if not plain else "box", (), -.05, tint, age=.5, dents=.4, screws=0, back="ribs", plain=True)
            beam(m, "dock", (a, .0, 1.05), (b, .0, 1.05), .12, .05, None, 0, 1.3, tint="brown"), beam(m, "dock", (a, .0, .5), (b, .0, .5), .05, .08, None, 0, 1.3, tint="brown")


def _hat(m, e, z, pitch, tint):
    """A roof of old tin with four slopes, its hips capped, boards along its eaves."""
    c, top = np.array([(e, e), (-e, e), (-e, -e), (e, -e)]), np.array([0, 0, z + e * pitch])
    for a, b in zip(c, np.roll(c, -1, 0)):
        with roofs.laid(m, np.array([(*a, z), (*b, z), top])) as flat, m.at(tip=-90):
            sheeting(m, 0, flat[1, 0], 0, [(0, .01), (flat[2, 0], flat[2, 1]), (flat[1, 0], .01)], "rib", tint=tint, age=.9, dents=0, screws=0, back="flat", plain=True)
        beam(m, "seam", (*a, z + .03), top + (0, 0, .03), .16, .02, None, 0, 1.3, tint=tint)
        beam(m, "dock", (*a * 1.004, z - .03), (*b * 1.004, z - .03), .03, .13, None, 0, 1.3, tint="brown")


# nets and crates ----------------------------------------------------------------------------------------------

def camonet(m, w=7., d=6., high=2.5, edge=1.25, x=0., y=0., z=0., turn=0., poles=((-.24, .16), (.26, .2), (-.2, -.24), (.24, -.2)), tints=("#6b6b3e", "#a08f63", "#47502f"), reach=1.2,
            sag=.35, every=1.7, plain=False):
    """A camouflage net over poles (their places as shares of its size), its edges drawn down to edge high by ropes to pegs that reach so far out. edge under .3 pegs it to the
    ground. 1,100 triangles, plain 440. Put a post, a lorry or crates under it."""
    nx, ny = (max(5, round(v / (1. if plain else .55))) + 1 for v in (w, d))
    u, v = np.meshgrid(np.linspace(-.5, .5, nx), np.linspace(-.5, .5, ny))
    held, pegs = _holds(m, u, v, w, d, high, edge, poles, every)
    p = np.stack([u * w, v * d, _hung(held, sag * .1)], -1)
    rim = np.maximum(np.abs(u), np.abs(v)) * 2
    p[..., :2] *= 1 - (.07 * np.clip(rim - .6, 0, 1) / .4 * np.isnan(held))[..., None]                       # between two pegs the edge draws in
    a = m.dice.uniform(0, 6, 4)
    blotch = np.sin(p[..., 0] * 1.5 + a[0]) + np.sin(p[..., 1] * 1.9 + a[1]) + np.sin((p[..., 0] + p[..., 1]) * 2.4 + a[2]) * .8
    paint = np.array([light(c) for c in tints])[np.digitize(blotch, (-.7, .8)) % len(tints)].reshape(-1, 3) * 1.25
    with m.at(x, y, z, turn):
        m.grid("camonet", p, uv=np.stack([u * w, v * d], -1) * 1.08 + m.dice.uniform(0, 5, 2), tint=paint)
        for edge_ in (p[0], p[-1], p[:, 0], p[:, -1]) if not plain else ():
            tube(m, "rope", edge_, .007, 3, end="none", tint="#8f8a66")
        for s, t in poles:
            i, j = round((t + .5) * (ny - 1)), round((s + .5) * (nx - 1))
            _pole(m, p[i, j], held[i, j], plain)
        for i, j in pegs:
            _guy(m, p[i, j], unit((*(p[i, j, :2] / (w, d) * 2) ** 3, 0)) * reach * (edge > .3) + (0, 0, -p[i, j, 2]), plain)


def _pole(m, at, top, plain):
    """A pole under a net, with a wooden hat so that it does not go through."""
    rod(m, "dark", (*at[:2], -.05), (*at[:2], top - .03), .026, 5 if plain else 7)
    if not plain:
        lathe(m, "ply", [(0, -.04), (.15, -.075), (.15, -.055), (0, -.02)], *at, 10, limit=30)


def _holds(m, u, v, w, d, high, edge, poles, every):
    """How high the net is held, where poles and pegs hold it, and which corners the pegs have."""
    ny, nx = u.shape
    held, pegs = np.full(u.shape, np.nan), list(dict.fromkeys(_pegged(nx, ny, w, d, every)))
    for q in pegs:
        held[q] = edge * m.rnd(.85, 1.12) if edge > .3 else .06
    for s, t in poles:
        i, j, top = round((t + .5) * (ny - 1)), round((s + .5) * (nx - 1)), high * m.rnd(.93, 1.05)
        held[i, j] = top
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            held[i + a, j + b] = top - .09
    return held, pegs


def _pegged(nx, ny, w, d, every):
    """Which corners along a net's edges have a peg, one about every so many metres; those at its own four corners come up twice."""
    for n, side in ((nx, lambda k: ((0, k), (ny - 1, k))), (ny, lambda k: ((k, 0), (k, nx - 1)))):
        for k in np.unique(np.round(np.linspace(0, n - 1, max(2, round((w if n == nx else d) / every)) + 1)).astype(int)):
            yield from side(k)


def _hung(held, load):
    """Heights of a net that hangs between the spots where it is held: every other corner sits a little lower than the middle of its neighbours."""
    ny, nx = held.shape
    each = np.arange(ny * nx).reshape(ny, nx)
    a, b = np.zeros((ny * nx, ny * nx)), np.zeros(ny * nx)
    for one, two in ((each[:, 1:], each[:, :-1]), (each[1:], each[:-1])):
        a[one.ravel(), two.ravel()] = a[two.ravel(), one.ravel()] = -1
    a[each.ravel(), each.ravel()] = -a.sum(1)
    b -= load
    fast = ~np.isnan(held.ravel())
    a[fast], b[fast] = np.eye(ny * nx)[fast], held.ravel()[fast]
    return np.linalg.solve(a, b).reshape(ny, nx)


def _guy(m, at, way, plain, r=.006):
    """A guy rope from a point down to its peg."""
    foot_, at = at + way, np.asarray(at, float)
    if math.hypot(way[0], way[1]) > .05:
        tube(m, "rope", [at, foot_ + (0, 0, .1)], r, 3, end="none", tint="chalk")
    beam(m, "dock", foot_ + (0, 0, .15) + unit((way[0], way[1], 1e-6)) * .05, foot_ - (0, 0, .1), .035, .025, None, 0)


def crates(m, cols=3, rows=2, high=3, x=0., y=0., z=0., turn=0., open=True, tins=2, tint=None, full=.75, plain=True):
    """Ammunition crates stacked on two bearers, the top rows ragged; one stands open beside them with brass in it, tins on top. 224 triangles a crate (900 with plain=False)."""
    with m.at(x, y, z, turn):
        for c in (-.14, .14):
            box(m, "dock", (-cols * .41, c * rows * 1.1 - .04, 0), (cols * .41, c * rows * 1.1 + .04, .06), 0, 1.3)
        tops = []
        for a, b in np.ndindex(cols, rows):
            n = high if m.chance(full) else max(1, high - int(m.dice.integers(1, 3)))
            at = np.array([(a - (cols - 1) / 2) * .83, (b - (rows - 1) / 2) * .5])
            for k in range(n):
                prop(m, "crate_army", *(at + m.dice.normal(0, .012, 2)), .062 + k * .302, m.rnd(-2.5, 2.5) + 180 * m.chance(.5), tint=tint, light=plain)
            tops.append((*at, .062 + n * .302))
        for k in range(tins):
            q = tops[int(m.dice.integers(len(tops)))]
            prop(m, "ammo_box", q[0] + m.rnd(-.2, .2), q[1] + m.rnd(-.08, .08), q[2], m.rnd(-40, 40), light=plain)
        if open:
            _open_crate(m, -cols * .415 - .55, m.rnd(-.1, .2), 75 + m.rnd(-15, 15))


def _open_crate(m, x, y, turn, tint="army"):
    """A crate with its lid leaning on it and a row of brass cases in straw. 330 triangles."""
    w, d, h, t = .4, .22, .26, .018
    with m.at(x, y, 0, turn):
        for lo, hi in (((-w, -d, 0), (w, -d + t, h)), ((-w, d - t, 0), (w, d, h)), ((-w, -d + t, 0), (-w + t, d - t, h)), ((w - t, -d + t, 0), (w, d - t, h))):
            box(m, "paint", lo, hi, 0, 1., tint=tint)
        box(m, "straw" if "straw" in stuffs.STUFFS else "thatch", (-w + t, -d + t, .02), (w - t, d - t, h * .55), 0, hide="lrfkb")
        for k in range(7):
            c = -w + .09 + k * .104
            lathe(m, "brass", [(.034, .1), (.036, h * .9), (.03, h * .93), (0, h * .93)], c, m.rnd(-.02, .02), 0, 7, limit=40, tint="gold")
        with m.at(0, -d - .015, 0, tip=-14):
            box(m, "paint", (-w, -t, 0), (w, 0, d * 2), 0, 1., tint=tint)
            for c in (-w * .7, w * .7):
                box(m, "paint", (c - .03, -t - .016, .02), (c + .03, -t, d * 2 - .02), 0, 1., tint=tint)


# what fighting leaves -----------------------------------------------------------------------------------------

def _flats(kind):
    """The flat strips of a ribbed sheet: where the middle of each lies, as a share of the gap between ribs, and how far out it stands."""
    _, deep, wave = SHEETS[kind][:3]
    return [((a + b) / 2, -deep * u) for (a, u), (b, v) in zip(wave, wave[1:] + ((1, 0),)) if u == v]


def bullets(m, x=0., z=1.4, w=2., h=.9, n=3, on="render", y=0., ribs=None, size=1., tint=None):
    """Bursts of bullet holes across a wall that looks to -y, its middle at x, z: n bursts of three to seven. on: render (craters .2 across) or steel (holes with torn bright
    edges, .09). ribs: the kind of sheet it is (box, rib, seam), so that holes sit on its flats; x then counts from the sheet's own edge. 2 triangles a hole."""
    names = [k for k in MARKS["damage"] if k.startswith(on)]
    for _ in range(n):
        at, step = np.array([x + m.rnd(-.5, .2) * w, z + m.rnd(-.5, .5) * h]), np.array([m.rnd(.13, .34), m.rnd(-.02, .16)])
        for k in range(int(m.dice.integers(3, 8))):
            a, b = at + step * k + m.dice.normal(0, .035, 2)
            out = y
            if ribs:
                pitch, (share, out) = SHEETS[ribs][0], m.pick(_flats(ribs))
                a, out = (math.floor(a / pitch) + share) * pitch, y + out
            big = (.19 if on == "render" else .085) * m.rnd(.7, 1.25) * size
            mark(m, m.pick(names), a, b, big, y=out - .002 * (k % 2), tint=tint, flip=m.chance(.5))


def scorch(m, x=0., z=1.2, w=2., h=None, y=0., strength=.9, flat=False):
    """Where something burned or went off: black in the middle, thinning outwards. flat lays it on the ground at x, z with y for its height. 2 triangles."""
    with m.at(x, z, y, turn=m.rnd(0, 360), tip=-90) if flat else m.at(x, y, z):
        mark(m, "scorch", 0, 0, w, h or w, fade=strength)


def cracks(m, x=0., z=1.2, h=1.8, y=0., n=1, strength=.9):
    """Cracks running up a wall. 2 triangles each."""
    for k in range(n):
        with m.at(x + m.rnd(-.4, .4) * k, y - .001 * k, z, lean=m.rnd(-12, 12) + 180 * m.chance(.5)):
            mark(m, m.pick(("crack1", "crack2")), 0, 0, h * .43, h, fade=strength)


def shellhole(m, x=0., z=1.6, w=.9, y=0.):
    """Where a shell struck a rendered wall without coming through: a crater, render gone round it, soot, cracks and splinter marks. 76 triangles."""
    scorch(m, x, z, w * 2.3, y=y, strength=.8)
    cracks(m, x + w * .3, z + w * .5, w * 1.6, y - .004), cracks(m, x - w * .4, z - w * .5, w * 1.4, y - .005)
    a, slide = np.linspace(0, 2 * math.pi, 13), m.dice.uniform(0, 9, 2)
    net = np.array([np.stack([x + r * np.cos(a), 0 * a + y - .008, z + r * np.sin(a)], -1) for r in (w * 1.25, w * .75, w * .2)])
    m.grid("spall", net, np.broadcast_to((0, -1., 0), net.shape), net[..., [0, 2]] + slide, fade=np.repeat((.5, .8, 1.), 13))       # the render has come away, less and less outwards
    mark(m, m.pick(("render0", "render1", "render2", "render3")), x, z, w * .5, y=y - .008, tint="#7f7469")         # the gouge in the block itself
    for a in m.dice.uniform(0, 6.3, 9):
        r = w * m.rnd(.6, 1.3)
        mark(m, m.pick(("render0", "render1", "render2", "render3")), x + r * math.cos(a), z + r * math.sin(a), m.rnd(.07, .2), y=y - .009)

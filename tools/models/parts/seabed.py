"""What lives on a sea bed and on whatever lies there, in the colours of warm shallow water: hard corals, sponges, sea fans, whips, mussels and barnacles, crusts and rust on old
steel, and sand drifted against a side. 40 to 400 triangles each, so that a wreck can carry a hundred. Every one comes out different.

Each piece stands on z = 0 and grows up, its foot a little sunk; in a wall's frame m.at(x, 0, z, tip=90) lets it grow out of the wall. Two ways to plant many at once, each kind
where it would live, the light ones on top and the shade's below:

    with seabed.overgrown(m, 80):                                    # a lorry that has been down there for twenty years
        lorries.lorry(m)
    seabed.grown(m, points, ways, 40)                                # or on any points of a surface and the ways it looks there

Weed is in gardens: seaweed, and tuft(m, "grass", spots, .3) for turtle grass. rocks.sunk() is the paint for the rock under it all.
"""
import math
from contextlib import contextmanager

import numpy as np

from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import net_cells, net_normals, unit
from shop.solids import tube

from . import rocks  # noqa: F401  its pictures: karst, and the lace of a sea fan
from .dice import aside, spend

HEADS = ("#a39a5c", "#8d7f4b", "#97a06a", "#a5805a", "#b09c52")
HORNS = ("#b08a4e", "#a5783f", "#b39a62")
BARRELS = ("#80503f", "#94674f", "#7d5f6c", "#94744e")
TUBES = ("#c9b13c", "#8a6496", "#a5764f", "#6f6a9a", "#c0a33e")
FANS = ("#7d4b95", "#8f5aa6", "#b0662f", "#8a4f7c", "#c4983a", "#6d4a8c")
RODS = ("#9a8452", "#8a6a8f", "#a08a5e", "#7b7146")
CRUSTS = ("#9a7a80", "#9c6844", "#80657a", "#96894e", "#77724a", "#77724a", "#62503a", "#8a8068")
SUN = (0., 0., 1.)


def _skin(m, stuff, p, tint, finer=4., closed=True, lie="round"):
    """A net of corners p[i][j], shaded round across the seam where it closes. Triangles without a size, as at the tip of a dome, are left out. lie: how its picture lies on it:
    round it like a label, folds (in rings that close in on its top), dome (from the top down) or flat."""
    wide = np.concatenate([p[:, -2:-1], p, p[:, 1:2]], 1) if closed else p
    n, t, flat = net_normals(wide)[:, 1:-1] if closed else net_normals(p), net_cells(p), p.reshape(-1, 3)
    t = t[np.linalg.norm(np.cross(flat[t[:, 1]] - flat[t[:, 0]], flat[t[:, 2]] - flat[t[:, 0]]), axis=1) > 1e-8]
    for end, near in ((0, 1), (-1, -2)):                                                    # a row that is one point looks one way
        if np.ptp(p[end], 0).max() < 1e-6:
            n[end] = unit(n[near].mean(0))
    m.put(stuff, p, t, n, LIES[lie](p) * finer + m.dice.uniform(0, 5, 2), tint=np.clip(tint, 0, 1).reshape(-1, 3))


def _far(p, axis):
    """How far along the net each corner lies, in metres."""
    return np.concatenate([np.take(p, [0], axis)[..., 0] * 0, np.cumsum(np.linalg.norm(np.diff(p, axis=axis), axis=2), axis)], axis)


LIES = dict(round=lambda p: np.stack([np.broadcast_to(_far(p, 1).mean(0), p.shape[:2]), _far(p, 0)], -1), folds=lambda p: np.stack([np.broadcast_to(_far(p, 1).mean(0) * .3, p.shape[:2]), _far(p, 0)], -1),
            dome=lambda p: unit(p[1:2, :, :2] - p[-1:, :, :2]) * (_far(p, 0)[-1:] - _far(p, 0))[..., None], flat=lambda p: p[..., :2] + (0, 1) * p[..., 2:] * .6)


def _body(m, rings, tint, shade, seg=9, wild=.14, lean=(0., 0.), x=0., y=0., finer=4., lie="round"):
    """A lumpy round body, from its foot up: rings (radius, height), how light each is, and how far its top leans over."""
    a, rows = np.linspace(0, math.tau, seg + 1), np.asarray(rings, float)
    own = m.dice.uniform(1 - wild, 1 + wild, seg) * m.dice.uniform(1 - wild * .4, 1 + wild * .4, (len(rows), seg))
    r, over = rows[:, :1] * np.column_stack([own, own[:, 0]]), np.clip(rows[:, 1:] / rows[:, 1].max(), 0, None) ** 1.5
    p = np.stack([x + r * np.cos(a) + lean[0] * over, y + r * np.sin(a) + lean[1] * over, np.broadcast_to(rows[:, 1:], r.shape)], -1)
    tone = np.reshape(shade, (-1, 1)) * (.35 + .65 * np.column_stack([own, own[:, 0]]))
    _skin(m, "karst", p, tone[..., None] * light(tint), finer, lie=lie)


def _horns(m, a, b, r, tint, tip, sides=4, stuff="karst", blunt=.7, shut=False):
    """Many tapered twigs at once, from a to b, r thick at the foot, paler at the tip: 3 triangles a side. shut closes the foot, where that can be seen."""
    a, b, r = np.reshape(a, (-1, 3)), np.reshape(b, (-1, 3)), np.broadcast_to(r, len(a))
    way = unit(b - a)
    u = unit(np.cross(way, np.where(np.abs(way[:, 2:]) < .9, SUN, (1., 0, 0))))
    turn = m.dice.uniform(0, 6, (len(a), 1)) + np.arange(sides) / sides * math.tau
    ring = u[:, None] * np.cos(turn)[..., None] + np.cross(way, u)[:, None] * np.sin(turn)[..., None]
    p = np.concatenate([a[:, None] + ring * r[:, None, None], (a + (b - a) * .78)[:, None] + ring * r[:, None, None] * blunt, b[:, None]], 1)
    n = np.concatenate([ring, unit(ring + .3 * way[:, None]), way[:, None]], 1)
    j, k = np.arange(sides), (np.arange(sides) + 1) % sides
    t = np.concatenate([np.stack(v, 1) for v in ((j, k, k + sides), (j, k + sides, j + sides), (j + sides, k + sides, j * 0 + 2 * sides))] + [np.array([(0, q + 1, q) for q in range(1, sides - 1)])] * shut)
    low, high = light(tint) * m.dice.uniform(.8, 1.15, (len(a), 1)), light(tip)
    colour = np.concatenate([np.repeat(c, sides, 1) for c in (low[:, None] * .7, low[:, None] * .6 + high * .4)] + [np.broadcast_to(high, (len(a), 1, 3))], 1)
    m.put(stuff, p, _each(t, len(a), 2 * sides + 1), n, p[..., :2] * 5 + p[..., 2:] * 3, tint=np.clip(colour, 0, 1).reshape(-1, 3))


def _about(m, count, tilt=(.2, .9)):
    """So many ways up and outwards, spread evenly round."""
    turn, out = np.arange(count) * 2.4 + m.rnd(0, 6), m.dice.uniform(*tilt, count)
    return unit(np.column_stack([np.cos(turn) * out, np.sin(turn) * out, np.sqrt(np.clip(1 - out ** 2, .02, 1))]))


# hard corals ----------------------------------------------------------------------------------------------------

def brain(m, r=.4, tint=None, heads=1, x=0., y=0., z=0., turn=0.):
    """A head of hard coral, wider than high and a little lopsided, or a clump of several: brain coral with its folds, or star coral. 88 triangles a head."""
    lie = m.pick(("folds", "folds", "dome"))          # a picture that runs round and round reads as a brain's folds
    with m.at(x, y, z, turn):
        for k in range(heads):
            big, a = r * (1 if k == 0 else m.rnd(.4, .75)), k * 2.3
            far = (r + big * .55) * (k > 0)
            rings = [(0, -.25 * big), (.84 * big, -.2 * big), (1.02 * big, .1 * big), (.97 * big, .38 * big), (.62 * big, .64 * big), (0, .72 * big)]
            _body(m, rings, tint or m.pick(HEADS), (.3, .4, .75, 1.05, 1.25, 1.3), 11, .1, x=far * math.cos(a), y=far * math.sin(a), finer=3 / max(r, .2), lie=lie)


def pillars(m, high=1., count=5, r=.09, tint=None, x=0., y=0., z=0., turn=0.):
    """Pillar coral: thick fingers that stand up out of one foot like a hand. 50 triangles a finger."""
    tint = tint or m.pick(HEADS)
    with m.at(x, y, z, turn):
        for k in range(count):
            a, far, h, w = k * 2.4, r * 1.5 * math.sqrt(k), high * m.rnd(.45, 1) * (1 if k else 1.1), r * m.rnd(.8, 1.25)
            out, rows = far * np.array([math.cos(a), math.sin(a)]), [(w * .9, -.1), (w, .2 * h), (w * 1.12, h - min(1.1 * w, .6 * h)), (w * .8, h - min(.35 * w, .2 * h)), (0, h)]
            _body(m, rows, tint, (.45, .8, 1.05, 1.2, 1.3), 7, .12, out * .5, *out, finer=8)


def plates(m, r=.5, count=3, tint=None, x=0., y=0., z=0., turn=0.):
    """Lettuce or sheet coral: thin shelves one under another, each wavy along its pale edge. They grow sideways, to -y, out of a wall at y = 0. 64 triangles a shelf."""
    turns, tint = np.linspace(-1.5, 1.5, 10), tint or m.pick(HEADS)
    flat = np.stack([np.sin(turns) * 1.15, -np.cos(turns), 0 * turns], -1)
    with m.at(x, y, z, turn):
        for k in range(count):
            at = np.array([m.rnd(-.4, .4) * r, .08 * r, -k * r * .45])
            wave = (.07 * np.sin(turns * 6 + m.rnd(0, 6)) + m.rnd(.05, .2)) * r
            rim = at + flat * r * m.dice.uniform(.88, 1.08, (10, 1)) * m.rnd(.75, 1.1) + wave[:, None] * SUN
            root = at + flat * .1 * r
            low = root - np.multiply(SUN, .34 * r)
            p = np.stack([low, rim - np.multiply(SUN, .05 * r), rim, root, low])          # a wedge: thin where it grows, thick where it holds
            p[:, (0, -1)] = rim[None, (0, -1)]                                            # and drawn out to a point at both ends
            _skin(m, "karst", p, np.repeat((.2, .7, 1.4, .55, .2), 10).reshape(5, 10, 1) * light(tint), closed=False, lie="flat")


def staghorn(m, size=.7, tint=None, tip="#ddd0a8", plain=False, x=0., y=0., z=0., turn=0.):
    """A thicket of staghorn coral: thin branches that fork and fork again, pale at their tips. 340 triangles, plain 110."""
    stems, sides = (4, 3) if plain else (7, 4)
    way = _about(m, stems, (.35, .95))
    long = size * m.dice.uniform(.6, 1., (stems, 1))
    foot = way * (1, 1, 0) * size * .12 - np.multiply(SUN, .05 * size)
    a, b = [foot], [foot + way * long]
    for share in (.45, .7) if plain else (.3, .5, .72):
        start, side = foot + way * long * share, unit(way * .9 + m.dice.normal(0, .55, (stems, 3)) + np.multiply(SUN, .35))
        a.append(start), b.append(start + side * long * (1.05 - share) * m.dice.uniform(.6, 1, (stems, 1)))
    with m.at(x, y, z, turn):
        _horns(m, np.concatenate(a), np.concatenate(b), size * np.repeat((.04, .028), (stems, stems * (len(a) - 1))), tint or m.pick(HORNS), tip, sides)


def elkhorn(m, size=1., blades=4, tint=None, tip="#e0d5b0", plain=False, x=0., y=0., z=0., turn=0.):
    """Elkhorn coral: broad flat antlers that reach out from one stem into the swell, their ends split into fingers. 110 triangles a blade, plain 55."""
    tint, t = tint or m.pick(HORNS), np.linspace(0, 1, 3 if plain else 5)
    way, fingers, sides = _about(m, blades, (.45, .85)), 3 if plain else 5, 3 if plain else 4
    with m.at(x, y, z, turn):
        for w in way:
            side, long = unit(np.cross(w, SUN)), size * m.rnd(.7, 1.05)
            line = np.array([w * s * long * (1, 1, .9 + .5 * (1 - s)) for s in t]) - np.multiply(SUN, .06 * size)
            over = unit(np.cross(side, np.gradient(line, axis=0)))                          # the way its flat top looks
            half, thick = size * (.05 + .17 * t ** 1.4)[:, None] * side, size * ((.05 - .02 * t) * (t < 1))[:, None] * over          # closed at its end
            tone = (light(tint) * (.55 + .6 * t[:, None]) * (1 - .25 * t[:, None] ** 3) + light(tip) * .35 * t[:, None] ** 3)[:, None]
            for s, dark in ((1, 1.), (-1, .6)):
                p = np.stack([line - s * half, line + s * thick, line + s * half], 1)          # a flat lens across
                _skin(m, "karst", p, np.repeat(tone * dark, 3, 1), closed=False, lie="flat")
            u = np.linspace(-.8, .8, fingers)[:, None]
            at = line[-1] + half[-1] * u * .82 - w * .1 * size
            _horns(m, at, at + (w * (1.1 - .5 * u ** 2) + side * u * .7 + np.multiply(SUN, .15)) * size * .3 * m.dice.uniform(.7, 1.1, (fingers, 1)), .038 * size, tint, tip, sides, shut=True)
        stem = [(.13 * size, -.1 * size), (.1 * size, .05 * size), (.04 * size, .14 * size), (0, .15 * size)]
        with aside(m):
            _body(m, stem, tint, (.4, .6, .7, .7), 6)
        spend(m, _body, stem[:3], tint, (.4, .6, .7), 6)                                   # it used to be open on top: what a reef draws after it stays as it was


# sponges and soft ones ------------------------------------------------------------------------------------------

def barrel(m, high=.8, r=.32, tint=None, flare=.1, seg=12, lean=.1, x=0., y=0., z=0., turn=0.):
    """A barrel sponge, or a vase with more flare: a ribbed wall that swells, a torn rim and the dark inside. 168 triangles, 112 with seg=8."""
    rings = np.array([(.5, -.08), (.74, .14), (.97, .42), (1. + flare * .4, .74), (.9 + flare, 1.), (.66 + flare, .96), (.47, .5), (.03, .42)])
    rib, torn = np.where(np.arange(seg) % 2, 1.03, .97) * m.dice.uniform(.93, 1.08, seg), m.dice.uniform(-.09, .05, seg)
    rib, torn, a, tint = np.append(rib, rib[0]), np.append(torn, torn[0]), np.linspace(0, math.tau, seg + 1), tint or m.pick(BARRELS)
    up = rings[:, 1:] * high + torn * (rings[:, 1:] > .9) * min(high, .8)
    out, over = rings[:, :1] * rib * r, up ** 2 / high * m.rnd(-lean, lean) * 2
    p = np.stack([out * np.cos(a) + over, out * np.sin(a), up], -1)
    tone = np.array([.5, .8, 1., 1.15, 1.45, .7, .22, .1])[:, None] * (.3 + .7 * rib)
    with m.at(x, y, z, turn):
        for part in (slice(0, 5), slice(4, 8)):                                             # the outside and the inside, with an edge between them
            _skin(m, "karst", p[part], tone[part][..., None] * light(tint), 2.5)


def tubes(m, high=.7, count=5, r=.06, tint=None, plain=False, x=0., y=0., z=0., turn=0.):
    """A clump of tube sponges out of one foot, open at the top. 70 triangles a tube, plain 30."""
    tint = tint or m.pick(TUBES)
    with m.at(x, y, z, turn):
        for k, way in enumerate(_about(m, count, (.05, .45))):
            h, w = high * m.rnd(.5, 1.), r * m.rnd(.8, 1.2)
            lean, far = way[:2] * h * .5, way[:2] * r * 3 * (k > 0)
            rows, shade = [(w * .7, -.05), (w, .3 * h), (w * .9, .7 * h), (w * 1.05, h)], (.5, .85, 1.05, 1.35)
            _body(m, rows[::3] if plain else rows, tint, shade[::3] if plain else shade, 5 if plain else 7, .08, lean, *far, finer=6)
            _mouth(m, w, h, tint, 5 if plain else 7, far, lean)


def _mouth(m, w, h, tint, seg, at, lean):
    """The open end of a tube: its rim and the dark down inside, which leans as the tube does."""
    a, down = np.linspace(0, math.tau, seg + 1), min(2.5 * w, .4 * h)
    rows = [(w * v, h + d, at + lean * ((h + d) / h) ** 1.5) for v, d in ((1.05, 0), (.72, .01), (.4, -down))]
    p = np.array([[(x + math.cos(s) * v, y + math.sin(s) * v, z) for s in a] for v, z, (x, y) in rows])
    _skin(m, "karst", p, np.reshape((1.35, .9, .1), (3, 1, 1)) * np.broadcast_to(light(tint), p.shape))


def fan(m, size=1., tint=None, bushy=False, x=0., y=0., z=0., turn=0.):
    """A sea fan: one bowed leaf of lace across the current, along x. bushy: the kind with thick rods, two of them through one another. 12 triangles, bushy 24."""
    u, v = np.meshgrid(np.linspace(0, 1, 4), np.linspace(0, 1, 3))
    with m.at(x, y, z, turn):
        for turned in (0, m.rnd(70, 110)) if bushy else (0,):
            bow = m.rnd(-.22, .22)
            p = size * np.stack([u - .5, bow * ((u * 2 - 1) ** 2 + v * v) + .06 * (u - .5), v - .03], -1)
            lit = unit(np.array((0, -.6 if bow < 0 else .6, 1.5)))                              # a cut-out lit from its own flat side would flash as one passes
            with m.at(turn=turned):
                m.grid("atlas_seafan", p, np.broadcast_to(lit, p.shape), np.stack([u * .48 + .01 + .5 * bushy, v * .97 + .004], -1),
                       tint=np.clip((.55 + .6 * v).reshape(-1, 1) * light(tint or m.pick(RODS if bushy else FANS)), 0, 1))


def whips(m, long=1.5, count=4, tint=None, r=.013, x=0., y=0., z=0., turn=0.):
    """Wire corals: thin springs that stand out from a wall or a deck and curl. 44 triangles each."""
    with m.at(x, y, z, turn):
        for k, way in enumerate(_about(m, count, (.1, .6))):
            far, side, t = long * m.rnd(.5, 1.1), unit(np.cross(way, SUN) + .01), np.linspace(0, 1, 8)[:, None]
            tube(m, "plastic", way * far * t - way * .03 + side * far * .22 * np.sin(t * 4.5 + k) * t, r, 3, tint=tint or m.pick(("#c9b04a", "#a5582e", "#8a6a8f")))


# small ones in crowds -------------------------------------------------------------------------------------------

def _strewn(m, wide, high, count):
    """Places over a patch, thick in its middle and thin at its edge, crowded and never in rows."""
    a, far = m.dice.uniform(0, math.tau, count), m.dice.random(count) ** .65 * m.dice.uniform(.8, 1.05, count)
    return np.column_stack([np.cos(a) * far * wide / 2, np.sin(a) * far * high / 2, np.zeros(count)])


def barnacles(m, wide=.3, high=.25, count=24, r=.028, tint="#b9b2a0", mouth="#2c2724", tall=.8, plain=False, x=0., y=0., z=0., turn=0.):
    """Barnacles in a patch, or along an edge if it is long and low: small cones, each open at the top. 16 triangles each, plain 10; 400
    cover a square metre, so a larger patch wants a larger count. With tint="#c9742c", mouth="#e0b04a",
    r=.045 and tall=1.6 they are the orange cup corals that hang under ledges."""
    at, sides = _strewn(m, wide, high, count), 4 if plain else 6
    r, a = r * m.dice.uniform(.5, 1.3, (count, 1)), np.arange(sides) / sides * math.tau + m.dice.uniform(0, 6, (count, 1))
    ring, lean = np.stack([np.cos(a), np.sin(a), 0 * a], -1), m.dice.normal(0, .25, (count, 1, 3)) * (1, 1, 0)
    foot, top = at[:, None] + ring * r[..., None] - np.multiply(SUN, .004), at[:, None] + (ring * .5 + (lean + SUN) * tall) * r[..., None]
    j, k = np.arange(sides), (np.arange(sides) + 1) % sides
    wall = np.concatenate([np.stack(v, 1) for v in ((j, k, k + sides), (j, k + sides, j + sides))])
    hole = np.array([(0, q, q + 1) for q in range(1, sides - 1)])
    tone, out = light(tint) * m.dice.uniform(.7, 1.15, (count, 1)), ring + np.multiply(SUN, .5)
    with m.at(x, y, z, turn):
        for p, t, n, colour in ((np.concatenate([foot, top], 1), wall, np.concatenate([out, out], 1), np.repeat(np.stack([tone * .6, tone * 1.1], 1), sides, 1)),
                                (top, hole, np.broadcast_to(SUN, top.shape), np.broadcast_to(light(mouth), top.shape))):
            m.put("karst", p, _each(t, count, p.shape[1]), unit(n), p[..., :2] * 8, tint=np.clip(colour, 0, 1).reshape(-1, 3))


def _each(t, count, corners):
    """The triangles of one piece for each of so many."""
    return (np.asarray(t)[None] + np.arange(count)[:, None, None] * corners).reshape(-1, 3)


def mussels(m, wide=.3, high=.2, count=36, size=.06, tint="#2b2e38", x=0., y=0., z=0., turn=0.):
    """A bank of mussels: blue-black shells on end, crowded on one another. 8 triangles each. Long and low it runs along an edge."""
    at, way = _strewn(m, wide, high, count), unit(m.dice.normal(0, .5, (count, 3)) + SUN)
    long = size * m.dice.uniform(.6, 1.2, (count, 1))
    u = unit(np.cross(way, m.dice.normal(0, 1, (count, 3))))
    v, foot = np.cross(way, u), at - way * long * .15
    ring = np.stack([foot + way * long * .55 + d for d in (u * long * .27, v * long * .17, -u * long * .27, -v * long * .17)], 1)
    p = np.concatenate([foot[:, None], ring, (foot + way * long)[:, None]], 1)
    n = np.concatenate([-way[:, None], unit(ring - (foot + way * long * .55)[:, None]), way[:, None]], 1)
    t = np.array([(0, 1 + (k + 1) % 4, 1 + k) for k in range(4)] + [(5, 1 + k, 1 + (k + 1) % 4) for k in range(4)])
    tone = light(tint) * m.dice.uniform(.7, 1.5, (count, 1))
    colour = np.stack([tone * .6, *[tone] * 4, tone * 1.5 + .05], 1)
    with m.at(x, y, z, turn):
        m.put("plastic", p, _each(t, count, 6), n, p[..., :2] * 4, tint=np.clip(colour, 0, 1).reshape(-1, 3))


# on old steel ---------------------------------------------------------------------------------------------------

def crust(m, wide=.6, high=.45, thick=.04, tint=None, x=0., y=0., z=0., turn=0.):
    """A lump of crust that has grown over a plate, pink, orange, olive or brown, its edge running out to nothing. 84 triangles."""
    with m.at(x, y, z, turn):
        a, own = np.linspace(0, math.tau, 15), m.dice.uniform(.55, 1.15, 14)
        own = own / 2 + (np.roll(own, 1) + np.roll(own, -1)) / 4                     # no spikes
        own, one = np.append(own, own[0]), light(tint or m.pick(CRUSTS))
        rows = ((0, -.3), (1.06, -.2), (.88, .3), (.5, .85), (0, 1.))          # its underside shows where it grows over an edge
        p = np.array([[(math.cos(s) * f * o * wide / 2, math.sin(s) * f * o * high / 2, h * thick * (1 if f > .9 or not f else .75 + .5 * o)) for s, o in zip(a, own)] for f, h in rows])
        other = light(m.pick(CRUSTS))
        spot = noise(p.reshape(-1, 3) @ m.turned.T + m.moved, .25, 4).reshape(len(rows), -1, 1)
        tone = (one * (1 - spot) + other * spot) * np.reshape((.4, .8, 1.05, 1.2, 1.25), (-1, 1, 1))
        for part, lie in ((slice(1, 5), "dome"), (slice(0, 2), "flat")):                    # apart, or the light would run round its edge
            _skin(m, "karst", p[part], tone[part], lie=lie)


def rusticles(m, long=1., deep=.35, count=12, tint="#b06a3e", x=0., y=0., z=0., turn=0.):
    """Rust that hangs in tongues like icicles from an edge along x. 9 triangles each."""
    at = np.column_stack([np.sort(m.dice.uniform(-.5, .5, count)) * long, m.dice.normal(0, .012, count), np.full(count, .02)])
    down = deep * m.dice.uniform(.2, 1., count) ** 1.3
    with m.at(x, y, z, turn):
        _horns(m, at, at + np.column_stack([m.dice.normal(0, .03, count), m.dice.normal(0, .02, count), -down]), .012 + .05 * down, tint, "#5e3a28", 3, "rust", .75)


def drift(m, long=4., deep=1.6, high=.6, tint="#e6dec8", stuff="sand", step=.4, x=0., y=0., z=0., turn=0.):
    """Sand drifted against a side, in a wall's frame: along x from 0 to long, highest at y = 0, running out to nothing towards -y and at both ends. 25 triangles a metre."""
    xs, far = np.linspace(0, long, max(4, round(long / step)) + 1), np.array([1., .74, .5, .28, .1, -.06])
    ends = np.sqrt(np.clip(np.minimum(xs, xs[::-1]) / min(1.2, long / 2), 0, 1))
    crest = high * ends * (.65 + .6 * noise(np.column_stack([xs, xs * 0, xs * 0]) @ m.turned.T + m.moved, 1.6, 9))
    wide = deep * (.35 + .65 * ends) * (.8 + .4 * noise(np.column_stack([xs, xs * 0 + 7, xs * 0]), 1.9, 3))
    p = np.stack([np.stack([xs, -wide * f, crest * np.clip(1 - f, 0, 1.06) ** 1.6 - .05 * f ** 4 - .012], -1) for f in far])
    with m.at(x, y, z, turn):
        m.grid(stuff, p, None, p[..., :2] + p[..., 2:] * (0, 1), tint=tint)


# planting -------------------------------------------------------------------------------------------------------

KINDS = dict(
    brain=lambda m, s: brain(m, m.rnd(.16, .5) * s, heads=m.pick((1, 1, 2, 3))),
    pillars=lambda m, s: pillars(m, m.rnd(.5, 1.2) * s, m.pick((3, 4, 6)), .08 * s),
    plates=lambda m, s: plates(m, m.rnd(.3, .7) * s, m.pick((2, 3, 4))),
    staghorn=lambda m, s: staghorn(m, m.rnd(.45, .9) * s, plain=s < .8),
    elkhorn=lambda m, s: elkhorn(m, m.rnd(.6, 1.3) * s, m.pick((3, 4, 5)), plain=s < .8),
    barrel=lambda m, s: barrel(m, m.rnd(.4, .95) * s, m.rnd(.18, .36) * s, m.pick(BARRELS), m.pick((-.1, .1, .5))),
    tubes=lambda m, s: tubes(m, m.rnd(.4, .9) * s, m.pick((3, 4, 5)), .055 * s, plain=s < .8),
    fan=lambda m, s: fan(m, m.rnd(.6, 1.5) * s),
    rods=lambda m, s: fan(m, m.rnd(.5, 1.2) * s, bushy=True),
    whips=lambda m, s: whips(m, m.rnd(.9, 1.9) * s, 3),
    crust=lambda m, s: crust(m, m.rnd(.3, 1.) * s, m.rnd(.25, .7) * s),
    barnacles=lambda m, s: barnacles(m, .35 * s, .25 * s, 18, .03 * s, plain=True),
    mussels=lambda m, s: mussels(m, .3 * s, .2 * s, 26, .06 * s),
    cups=lambda m, s: barnacles(m, .32 * s, .25 * s, 9, .045 * s, "#c9742c", "#e0b04a", 1.6))
TOP = ("brain", "fan", "rods", "crust", "staghorn", "barrel", "rods", "brain", "elkhorn", "fan", "tubes", "pillars")
SIDE = ("fan", "crust", "tubes", "crust", "plates", "fan", "rods", "crust", "whips", "barrel", "crust")
SHADE = ("cups", "crust", "cups", "tubes", "whips")


def grown(m, points, ways, count=40, size=1., apart=.5, mix=None, seed=0.):
    """Plants a surface: as many as count pieces on some of these points (k x 3), in groups, none closer than apart to the next, each leaning out the way the surface looks there.
    What looks up gets corals, sides get fans, sponges and shelves, undersides orange cups. mix: the kinds to choose from instead, names of KINDS. Gives back the spots used."""
    points, ways, up = np.reshape(points, (-1, 3)), unit(np.reshape(ways, (-1, 3))), unit(m._frame()[0] @ SUN)
    true, took = points @ m.turned.T + m.moved, []                                          # they crowd where the current serves them
    crowd = noise(true, 2.6 * size, seed + 51) + .5 * noise(true, .9 * size, seed + 52) + m.dice.normal(0, .3, len(points))
    for k in np.argsort(-crowd)[:count * 60]:
        if len(took) < count and (not took or ((points[took] - points[k]) ** 2).sum(1).min() > (apart * m.rnd(.6, 1.5)) ** 2):
            took.append(k)
    for k in took:
        _planted(m, points[k], ways[k], up, size, mix)
    return points[took]


def _planted(m, at, way, up, size, mix):
    """One piece of a kind that would live where a surface looks that way."""
    level = float(way @ up)
    kind = m.pick(mix or (TOP if level > .6 else SHADE if level < -.4 else SIDE))
    if level > -.4 and kind not in ("crust", "barnacles", "mussels", "cups", "plates"):          # these lie close, the others reach for the light
        way = unit(way + up * (.8 if level > -.2 else .2))
    side = unit(np.cross(up if abs(way @ up) < .95 else up[[1, 2, 0]], way))
    with m.facing(at, side, np.cross(way, side)):
        with m.at(tip=-90) if kind == "plates" else m.at(turn=m.rnd(0, 360)):
            KINDS[kind](m, size)


def strewn(m, corners, n, count):
    """So many places strewn evenly over triangles (k x 3 x 3), and the ways these look (k x 3): what grown wants."""
    a, b, c = corners[:, 0], corners[:, 1], corners[:, 2]
    size = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    k = m.dice.choice(len(a), count, p=size / size.sum())
    u, v = m.dice.random((2, count, 1))
    u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
    return a[k] + (b - a)[k] * u + (c - a)[k] * v, n[k]


def film(p, n, seed=0.):
    """The colours of what covers old iron and stone down there, for points and the ways they look: brown and olive turf, pink crust, orange where it is dark, silt on top."""
    soft = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)[:, None]
    fine, rgb = noise(p, .21, seed + 2), np.repeat(light("#77724a").reshape(1, 3), len(p), 0)
    for paint, much in (("#62503a", soft(noise(p, 1.7, seed), .3, .7)), ("#a8808a", soft(noise(p, .85, seed + 3) + .25 * fine, .66, .9) * .7),
                        ("#a8643a", soft(noise(p, .5, seed + 5) - .35 * np.clip(n[:, 2], 0, 1), .66, .8) * .8), ("#aaa184", soft(n[:, 2], .35, .95) * .6),
                        ("#cbc5ad", soft(fine, .72, .9) * .6)):
        rgb = rgb + (light(paint) - rgb) * much
    return rgb * (.62 + .75 * noise(p, .55, seed + 1) + .25 * fine)[:, None]


@contextmanager
def overgrown(m, count=60, size=1., coat=.7, apart=.5, mix=None, low=-1e9, seed=3., cut=.3):
    """Whatever is drawn inside has been lying on the sea bed: its colours dulled, a film of turf and crust over it, as thick as coat says from 0 to 1, and count corals, sponges
    and fans on it. low: nothing grows below that height, where it lies in the sand. Cut-outs such as nets and signs only get the film. Triangles larger than cut square metres
    are divided, so that the film can lie in patches; 0 leaves them whole."""
    old = {stuff: pile.count for stuff, pile in m.piles.items()}
    yield m
    faces, looks = [np.zeros((0, 3, 3))], [np.zeros((0, 3))]
    for stuff, pile in m.piles.items():
        first, flat = old.get(stuff, 0), not stuff.startswith("atlas")
        if pile.count > first:
            _divided(pile, first, cut if flat else 0)
            p, n, t = _filmed(pile, first, coat, seed)
            faces.append(p[t][:len(t) * flat]), looks.append(unit(n[t].sum(1))[:len(t) * flat])
    faces, looks = np.concatenate(faces), np.concatenate(looks)
    dry = faces[:, :, 2].min(1) > low
    if count and dry.any():
        turned, moved, m.turned, m.moved = m.turned, m.moved, np.eye(3), np.zeros(3)          # what was drawn is kept in the whole model's own frame
        try:
            grown(m, *strewn(m, faces[dry], looks[dry], count * 40), count, size, apart, mix, seed)
        finally:
            m.turned, m.moved = turned, moved


def _divided(pile, first, cut):
    """Cuts a pile's large triangles in four, and those again, from the corner first on. New corners lie on the old edges, so smaller ones beside them still fit."""
    p, n, uv, c, t = pile.whole()
    a = np.concatenate([p, n, uv, c], 1)
    for _ in range(5 if cut else 0):
        q = a[t]
        some = (np.linalg.norm(np.cross(q[:, 1, :3] - q[:, 0, :3], q[:, 2, :3] - q[:, 0, :3]), axis=1) / 2 > cut) & (t.min(1) >= first)
        if not some.any():
            break
        q = q[some]
        new = len(a) + np.arange(len(q))[:, None, None] * 6 + np.array([(0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)])
        a, t = np.concatenate([a, np.concatenate([q, (q + np.roll(q, -1, 1)) / 2], 1).reshape(-1, 12)]), np.concatenate([t[~some], new.reshape(-1, 3)])
    pile.p, pile.n, pile.uv, pile.c, pile.t, pile.count = [a[:, :3]], [a[:, 3:6]], [a[:, 6:8]], [a[:, 8:]], [t], len(a)


def _filmed(pile, first, coat, seed):
    """Dulls a pile's colours from the corner first on, in place, and lays the film over them in patches. Gives back its corners, the ways they look and its new triangles."""
    p, n, _, c, t = pile.whole()
    q, way, old = p[first:], n[first:], c[first:, :3]
    much = np.clip(coat * 1.8 * (.8 * noise(q, .9, seed) + .45 * noise(q, .3, seed + 1) + .2 * way[:, 2] - .1), 0, .95)[:, None]
    c[first:, :3] = np.clip((old * .7 + old.mean(1, keepdims=True) * .2) * (1 - much) + film(q, way, seed) * much, 0, 1)
    return p, n, t[t.min(1) >= first]

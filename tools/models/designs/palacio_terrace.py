"""The roofs of the Palacio del Sol's lower blocks, where its guests spend the day: pools with loungers, gardens in planters, tables under sunshades."""
import math

import numpy as np

from parts.furniture import umbrella
from parts.gardens import potted
from parts.mouldings import blocks
from parts.plants import bush
from parts.plants_more import palm
from parts.pools import raised_pool, stadium
from parts.street import wheelie_bin
from shop.solids import lathe

from .palacio_ground import load
from .palacio_house import deck
from .palacio_kit import CORAL, TOWELS, TURQUOISE, WHITE, kit, stamp
from .palacio_sea import dolphin, seahorse


def beds(m, spots, turn=0, pads=(WHITE, TURQUOISE, "#f0c04a", CORAL)):
    """Sunbeds, many at once: a frame, a mattress with its back up, on some a towel. 60 triangles each."""
    with m.at(turn=turn):
        k = kit("bed")
        blocks(k, "smooth", [(-.32, -.95, .26), (-.3, -.9, 0), (.24, -.9, 0), (-.3, .84, 0), (.24, .84, 0)], [(.32, .95, .32), (-.24, -.84, .26), (.3, -.84, .26), (-.24, .9, .26), (.3, .9, .26)], "klrftb", WHITE)
        pad = kit("pad")
        for a, b, z0, z1 in ((-.93, .25, .32, .32), (.25, .86, .32, .72)):
            p = np.array([[(x, a, z0 + .09), (x, b, z1 + .09)] for x in (-.3, .3)])
            pad.quads("canvas", [[p[0, 0], p[1, 0], p[1, 1], p[0, 1]], [(.3, a, z0), (.3, b, z1), p[1, 1], p[1, 0]], [(-.3, b, z1), (-.3, a, z0), p[0, 0], p[0, 1]], [(-.3, a, z0), (-.3, b, z1), (.3, b, z1), (.3, a, z0)],
                                 [(-.3, a, z0), (.3, a, z0), p[1, 0], p[0, 0]] if a < 0 else [(.3, b, z1), (-.3, b, z1), p[0, 1], p[1, 1]]], tint="clean")
        cloth = kit("cloth")
        cloth.quads("canvas", [[(-.24, -.7, 0.428), (.24, -.7, 0.428), (.24, .2, 0.428), (-.24, .2, 0.428)]], tint="clean")
        stamp(m, k, spots), stamp(m, pad, spots, paints=pads), stamp(m, cloth, [p for p in spots if m.chance(.4)], paints=TOWELS)


def clipped(m, a, b, high=.65, deep=.6):
    """A hedge cut square with the shears: 12 triangles for each two metres, where there are hundreds of metres of it."""
    long = math.dist(a, b)
    edge = np.array([(-.5, 0), (-.5, .8), (-.42, 1), (.42, 1), (.5, .8), (.5, 0)]) * (deep, high)
    xs, round_ = np.linspace(0, long, max(2, round(long / 2)) + 1), np.array([0, high * .8, high, high + deep, high * 1.2 + deep, high * 2 + deep])
    with m.along(a, b):
        p = np.stack([np.repeat(xs[None], 6, 0), np.repeat(edge[:, :1], len(xs), 1), np.repeat(edge[:, 1:], len(xs), 1)], -1)
        p = p + m.dice.normal(0, .02, p.shape) * (p[..., 2:] > .01)
        shade = np.repeat((.6 + .4 * np.clip(p[..., 2] / high, 0, 1)).reshape(-1, 1), 3, 1)
        m.grid("leaves", p, uv=np.stack(np.broadcast_arrays(xs[None], round_[:, None]), -1), tint=shade)
        for end, turn in ((p[:, 0], 1), (p[:, -1], -1)):
            m.put("leaves", end, [(0, j, j + 1)[::turn] for j in range(1, 5)], uv=end[:, 1:], tint=shade[:6])


def _ends(a, b):
    return min(a, b), max(a, b)


def bathers(m, a, b, y, z, s):
    """A pool with round ends, beds round it, sunshades, a hut for towels."""
    x0, x1 = _ends(a, b)
    mid, z = (x0 + x1) / 2, z + .02
    with m.at(mid, .6, z):
        raised_pool(m, stadium(x1 - x0 - 6.4, 4.4), .5, wall="stucco", paint=WHITE, plain=True)
    xs = np.linspace(x0 + 2.6, x1 - 3.6, 6)
    beds(m, [(x, 5.4, z) for x in xs] + [(x, 7.4, z) for x in xs[1:5]])
    beds(m, [(-x, 4.6, z) for x in xs[1:]], 180)
    for x in xs[::2] + .8:
        umbrella(m, x, 6.2, z, tints=("white", "teal"), plain=True)
    with m.at(mid - s * 3.5, -y + 2., z):
        blocks(m, "stucco", [(-1.6, -1., 0)], [(1.6, .4, 2.3)], "klrf", CORAL), blocks(m, "smooth", [(-2., -1.3, 2.3), (-1.7, .4, .95)], [(2., .9, 2.45), (1.7, .8, 1.05)], "klrftb", WHITE)
        blocks(m, "canvas", [(-1.4 + .55 * j, .5, 1.05) for j in range(5)], [(-1. + .55 * j, .75, 1.3) for j in range(5)], "klrft", "#f6f2e8")
    _pots(m, x0, x1, y, z)


def gardens(m, a, b, y, z, s):
    """Beds with white edges round a little lawn of hedges, palms in them, and benches in their shade."""
    x0, x1 = _ends(a, b)
    z += .02
    for cx, cy, w, d in ((x0 + 3.6, 3.4, 3.8, 6.), (x1 - 4.4, 3.4, 3.8, 6.), ((x0 + x1) / 2, -3.6, x1 - x0 - 5, 2.8)):
        blocks(m, "smooth", [(cx - w / 2, cy - d / 2, z), (cx + w / 2 - .25, cy - d / 2, z), (cx - w / 2 + .25, cy - d / 2, z), (cx - w / 2 + .25, cy + d / 2 - .25, z)],
               [(cx - w / 2 + .25, cy + d / 2, z + .55), (cx + w / 2, cy + d / 2, z + .55), (cx + w / 2 - .25, cy - d / 2 + .25, z + .55), (cx + w / 2 - .25, cy + d / 2, z + .55)], "klrft", WHITE)
        m.quads("smooth", [[(cx - w / 2, cy - d / 2, z + .45), (cx + w / 2, cy - d / 2, z + .45), (cx + w / 2, cy + d / 2, z + .45), (cx - w / 2, cy + d / 2, z + .45)]], tint="#6d7a45")
        for p in np.arange(cx - w / 2 + .8, cx + w / 2 - .3, 2.15):
            for q in np.arange(cy - d / 2 + .8, cy + d / 2 - .3, 2.1):
                with m.at(p, q, z + .45):
                    bush(m, m.pick(("ixora", "hibiscus", "croton", "croton")), 1.2, .9, plain=True)
    palm(m, 5.6, (.8 * s, .3), long=2.2, x=x0 + 3.6, y=4.2, z=z + .4, plain=True), palm(m, 4.8, (-.6, -.2), long=2.1, x=x1 - 4.4, y=3., z=z + .4, plain=True)
    palm(m, 5.2, (.5, .4), long=2.1, x=(x0 + x1) / 2, y=-3.6, z=z + .4, plain=True)
    mid = (x0 + x1) / 2
    for dy in (1.2, 5.6):
        blocks(m, "smooth", [(mid - 1., dy - .25, z), (mid + .8, dy - .25, z), (mid - 1.1, dy - .3, z + .42)], [(mid - .8, dy + .25, z + .42), (mid + 1., dy + .25, z + .42), (mid + 1.1, dy + .3, z + .5)], "klrftb", TURQUOISE)
    with m.at(0, 0, z):
        clipped(m, (x0 + 1., -y + 1.), (x1 - 1., -y + 1.), 1., .7)


def dining(m, a, b, y, z, s):
    """A dozen tables laid for lunch, and lamps on a wire for the evening."""
    x0, x1 = _ends(a, b)
    z += .02
    k = kit("table")
    lathe(k, "smooth", [(.3, 0), (.3, .04), (.05, .08), (.05, .72)], seg=6, limit=50, tint="#d8d0c2"), lathe(k, "canvas", [(.56, .5), (.52, .74), (.5, .76), (0, .76)], seg=10, limit=50, tint="#f7f3ea")
    for t in range(4):
        with k.at(turn=90 * t + 45):
            blocks(k, "smooth", [(.62, -.22, .38), (1.0, -.22, .45), (.65, -.19, 0), (1., -.19, 0)], [(1.06, .22, .45), (1.05, .22, .92), (.69, .19, .38), (1.04, .19, .38)], "klrft", "#3f9f9b")
    xs, ys = np.linspace(x0 + 2., x1 - 2.6, 4), (-4.6, -.9, 2.8, 6.)
    spots = [(x + m.rnd(-.15, .15), q, z) for x in xs for q in ys[:3]]
    stamp(m, k, spots)
    for x, q, _ in spots[::2]:
        umbrella(m, x, q, z, r=1.5, tints=("white", "coral"), foot=False, plain=True)
    lathe(m, "led", [(0, -.08), (.07, 0), (0, .08)], x0 + .6, 0, z + 2.6, 6, tint="#ffe3b0")
    _string(m, x0 + .5, x1 - .5, 5.6, z), _string(m, x0 + .5, x1 - .5, -6.4, z), _pots(m, x0, x1, y, z)


def promenade(m, s):
    """The terrace over the shops: beds and sunshades before the rooms of the first floor, pots between them."""
    z = 5.52
    for k, x in enumerate(np.linspace(37.5, 87.5, 9)):
        if k % 4 == 2:
            with m.at(s * x, 16.2, z):
                potted(m, "areca", high=.6, wide=.7, plain=True)
            continue
        beds(m, [(s * x - .9, 16.9, z), (s * x + .9, 16.9, z)])
        umbrella(m, s * x, 15.9, z, tints=("white", "coral" if k % 2 else "teal"), plain=True)


def _rail(m, points, z, high=.95):
    """A low balustrade of stout posts with a rail on them, along a line of points that runs parallel to x or y."""
    for p, q in zip(points, points[1:]):
        long = float(np.hypot(p[0] - q[0], p[1] - q[1]))
        n = max(2, round(long / 4.))
        with m.along(p, q, z):
            at = np.linspace(.3, long - .3, n + 1)
            blocks(m, "smooth", [(v - .28, -.28, -.6) for v in at], [(v + .28, .28, high + .12) for v in at], "klrft", WHITE)
            blocks(m, "smooth", [(0, -.2, high - .14), (0, -.2, -.6)], [(long, .2, high), (long, .2, .16)], "kftb", WHITE)
            slim = [v for a, b in zip(at, at[1:]) for v in np.linspace(a + .28, b - .28, 9)[1:-1]]
            blocks(m, "smooth", [(v - .07, -.07, .16) for v in slim], [(v + .07, .07, high - .14) for v in slim], "klrf", WHITE)


def parterre(m):
    """Behind the house a garden as in old France, but for the palms: clipped hedges round beds of flowers, a round basin with a gilded shell, a balustrade towards the town."""
    x0, x1, y0, y1, z = -60., 91., -27., -9.5, .12
    deck(m, x0, y0, x1, y1, z, tint="#ecd9c6", cut=6.)
    for a, b, up in (((x0, y0), (-5., y0), 0), ((5., y0), (x1, y0), 0), ((x1, y0 + .33), (x1, y1 + 1), .006)):
        _rail(m, [a, b], z + up)
    for k in range(2):                                           # steps to the lower lawn
        blocks(m, "smooth", [(-5., y0 - .35 * (k + 1), -.7)], [(5., y0 - .35 * k, z - .0 - .16 * (k + 1) + .1)], "klrt", WHITE)
    for s in (1, -1):
        with m.at(s * 5.7, y0 + .2, z):
            blocks(m, "smooth", [(-.75, -.75, 0), (-.85, -.85, 1.3)], [(.75, .75, 1.3), (.85, .85, 1.45)], "klrftb", WHITE)
            seahorse(m, z=1.4, high=3.2, turn=180 if s > 0 else 0, seg=8, fine=.9)
    lathe(m, "smooth", [(3.9, 0), (3.9, .5), (4.1, .55), (4.1, .68), (3.6, .68), (3.6, .1)], 0, -19.5, z, 28, limit=40, tint=WHITE)
    lathe(m, "water", [(3.6, .5), (0, .5)], 0, -19.5, z, 28, tint="#a9e2df"), lathe(m, "smooth", [(3.6, .12), (0, .12)], 0, -19.5, z, 28, tint="#4f9fa0")
    lathe(m, "smooth", [(.9, .1), (.5, .6), (.35, 1.3), (1.6, 1.9), (1.7, 2.02), (0, 1.9)], 0, -19.5, z, 18, limit=40, tint=WHITE), dolphin(m, .1, -19.5, 2.3, 30, -20, 1.9)
    for cx in (-46, -29.5, 16, 32.5, 49, 65.5, 80.5):
        _bed(m, cx, -20.2, z, 12.5 if cx < 80 else 10.5, 9.)


def _bed(m, x, y, z, w, d):
    a, b = w / 2, d / 2
    with m.at(x, y, z):
        for p, q in (((-a, -b), (a, -b)), ((-a, b), (a, b)), ((-a, -b + .6), (-a, b - .6)), ((a, -b + .6), (a, b - .6))):
            clipped(m, p, q)
        blocks(m, "smooth", [(-a + .3, -b + .3, 0)], [(a - .3, b - .3, .1)], "t", "#70803f")
        for k in range(6):
            t = np.radians(60 * k + 30)
            with m.at(a * .56 * np.cos(t), b * .52 * np.sin(t), .05):
                bush(m, "ixora" if k % 2 else "hibiscus", 1.1, .8, plain=True)
        palm(m, m.rnd(6.5, 8.5), (m.rnd(-.6, .6), m.rnd(-.3, .3)), long=2.3, plain=True)


def yard(m):
    """Where the lorries back in: a wall the guests don't look over, bins, pallets, and a striped kerb that many have met."""
    deck(m, -94, -27, -60.2, -7, .06, tint="#cbc4b8", cut=6.)
    blocks(m, "stucco", [(-60.45, -26.9, -.6), (-94, -27.2, -.6), (-69.4, -27.2, -.6)], [(-60.15, -12.5, 2.6), (-78, -26.9, 2.6), (-60.2, -26.9, 2.6)], "klrf", "#eeb5a2")
    blocks(m, "smooth", [(-60.52, -26.82, 2.6), (-94.05, -27.28, 2.6), (-69.5, -27.28, 2.6)], [(-60.08, -12.5, 2.74), (-77.9, -26.82, 2.74), (-60.1, -26.82, 2.74)], "klrftb", WHITE)
    for k, x in enumerate((-63.2, -64.1, -65., -65.9, -66.8)):
        wheelie_bin(m, x, -25.9, .06, 4 * (k % 3) - 4, ("#3b5a46", "#3b5a46", "#2f5b94", "#8a5a2a", "#3b5a46")[k], ajar=(4, 4, 35, 4, 4)[k])
    for x, y, tiers in ((-83.6, -11.6, 3), (-85.1, -11.9, 1), (-62.6, -15.2, 2)):
        load(m, x, y, .06, tiers)
    at = np.linspace(-80.5, -66.5, 15)
    blocks(m, "smooth", [(v, -10.2, .06) for v in at[:-1]], [(v + 1., -9.95, .24) for v in at[:-1]], "klrft", "#e2b640")


def _string(m, x0, x1, y, z):
    at = np.linspace(x0, x1, 15)
    sag = z + 2.9 - .55 * (1 - ((at - (x0 + x1) / 2) / (x1 - x0) * 2) ** 2)
    k = kit("bulb")
    lathe(k, "led", [(0, -.14), (.06, -.06), (.02, .0)], seg=5, tint="#ffe3b0")
    stamp(m, k, np.column_stack([at, np.full(15, y), sag]))
    m.both("steel", np.stack([np.column_stack([at, np.full(15, y), sag - .008]), np.column_stack([at, np.full(15, y), sag + .008])], 1), tint="charcoal")
    blocks(m, "steel", [(x - .03, y - .03, z) for x in (x0, x1)], [(x + .03, y + .03, z + 3.) for x in (x0, x1)], "klrft", WHITE)


def _pots(m, x0, x1, y, z):
    for x in (x0 + .9, x1 - 1.9):
        for q in (-y + 1.1, y - 3.6 if x < (x0 + x1) / 2 else 0.):
            with m.at(x, q, z):
                potted(m, "areca", high=.55, wide=.6, plain=True)


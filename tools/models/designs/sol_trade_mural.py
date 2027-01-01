"""The walls of the parade's shack: sheets of plywood inside, painted with whatever was left in the tins, and behind, on the side that only the neighbours see, the face
the front wore before this one. Also what lies half painted on trestles in the middle of the floor.
"""
import math

import numpy as np

from parts import signs_more
from shop.letters import flat
from shop.outline import clip
from shop.solids import beam, box, lathe, tube

FLOOR, TOP = .12, 3.5                                                 # the floor, and how high the sheets go
SUN, GOLD, ROSE, LAGOON, INK, CREAM = "#e08a4a", "#e6c25a", "#c9507e", "#3d9c9a", "#3d3560", "#efe4cc"          # thinned with water, all of them
OLD = (("#d9bd62", "#b7587f"), ("#5f9f9c", "#d9bd62"), ("#cf8a58", "#e6dcc4"), ("#b7587f", "#93ac62"), ("#8a79a8", "#cf8a58"))


def inside(m):
    """Sheets along the three walls: a sun going down into a sea of scallops, as on every second skirt here. The doors are left free."""
    _sheets(m, (14.4, -9.195), (-14.4, -9.195), ((3.9, 5.9, 2.3), (16.5, 20.6, 3.5)), 11.2)
    _sheets(m, (-14.55, -9.), (-14.55, 7.7), ((4.25, 5.6, 2.35),), 11.)
    _sheets(m, (14.55, 7.7), (14.55, -9.), ((11.5, 13.5, 2.66),), 7.)


def _sheets(m, a, b, holes, sun):
    """One wall from a to b, seen from the side on its right. holes are (from, to, how high), sun is where the sun stands along it."""
    long = math.dist(a, b)
    frame = [(0, FLOOR), (long, FLOOR), (long, TOP), (0, TOP)]
    rays = [(tone, [[np.array(q)] for q in wedges]) for tone, wedges in _wedges(frame, sun)]
    disc = [clip([(sun + r * math.cos(t), 1.25 + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]], frame) for r in (1.55, 1.2)]
    waves = [(tone, [[np.array(_scallops(long, z, k))]]) for k, (tone, z) in enumerate(((LAGOON, 1.35), (CREAM, 1.02), (INK, .92), (LAGOON, .55)))]
    gone = [("-", [[np.array([(x, FLOOR), (y, FLOOR), (y, min(z, TOP)), (x, min(z, TOP))])] for x, y, z in holes])] * bool(holes)
    seams = [[(x, FLOOR), (x, TOP)] for x in np.arange(1.22, long, 1.22)]
    with m.along(a, b):
        flat(m, "paint", [(GOLD, [[np.array(frame)]]), *rays, (ROSE, [[np.array(disc[0])]]), (CREAM, [[np.array(disc[1])]]), *waves, *gone], 0, seams, vary=.05)
        _battens(m, long, holes)


def _battens(m, long, holes):
    """Along the top of the sheets and down both sides of each opening."""
    for x, y in _between(long, holes):
        beam(m, "bare", (x, .04, TOP), (y, .04, TOP), .1, .05, bevel=0, cut=4, tint="#c9b08a")
    for a, b, high in holes:
        for x in (a, b):
            box(m, "bare", (x - .03, -.015, FLOOR), (x + .03, .14, min(high, TOP) + .03), bevel=0, cut=4, hide="b", tint="#c9b08a")


def _between(long, holes):
    """The stretches of the wall's top that no opening cuts."""
    at = 0
    for a, b, z in sorted(holes):
        if z >= TOP:
            yield at, a
            at = b
    yield at, long


def _wedges(frame, x):
    """Every second ray of the sun, in two paints."""
    out, edge = [], np.radians(np.linspace(0, 180, 20))
    for k, (a, b) in enumerate(zip(edge[::2], edge[1::2])):
        q = clip([(x, 1.2), (x + 40 * math.cos(a), 1.2 + 40 * math.sin(a)), (x + 40 * math.cos(b), 1.2 + 40 * math.sin(b))], frame)
        if len(q) > 2:
            out.append(((SUN, ROSE)[k % 2], [q]))
    return out


def _scallops(long, z, k):
    """A strip of sea up to z whose edge is a row of arcs."""
    count = round(long / 1.2)
    wide = long / count
    top = [((j + t) * wide, z - .2 + .2 * math.sin(math.pi * t) * (1 if 0 < t < 1 else 0)) for j in range(count) for t in (0, .25, .5, .75)]
    return [(0, FLOOR), (long, FLOOR), (long, z - .2), *top[::-1]]


def old_face(m, x, z, size, solid, feather):
    """The mask of ten years ago, hung up behind and bleached by the sun: a wheel of feathers, a round head, a grin with a tooth out. In a wall's frame.
    solid and feather are what the new one is sawn with."""
    with m.at(x, -.1, z, size=size):
        for k, t in enumerate(np.linspace(14, 166, 13)):
            far, half = 4.7 - .5 * (k % 2), .58
            leaf = [(-half * .5, 2.2), (half * .5, 2.2), (half, far - half * 2.2), (half * .92, far - half), (half * .5, far - .22 * half), (0, far), (-half * .5, far - .22 * half), (-half * .92, far - half), (-half, far - half * 2.2)]
            if k != 9:                                                                 # the wind took one
                with m.at(0, .05 * (k % 2), 0, lean=90 - t):
                    feather(m, leaf, OLD[k % 5], half, far)
        ring = lambda a, b, n=26: [(a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
        for r, tint, out in ((2.75, "#5a5270", .1), (2.55, "#c27a96", .15), (2.3, "#dcc06e", .2)):
            solid(m, ring(r, r), tint, out, .06)
        grin = [(-1.5, -.5), (-.8, -.95), (0, -1.08), (.8, -.95), (1.5, -.5), (1.1, -1.35), (0, -1.75), (-1.1, -1.35)][::-1]
        solid(m, grin, "#b04a42", .25, .05)
        for u in (-.9, -.45, .45, .9):
            solid(m, [(u - .19, -.98 + .1 * abs(u)), (u - .19, -1.3 + .12 * abs(u)), (u + .19, -1.3 + .12 * abs(u)), (u + .19, -.98 + .1 * abs(u))], CREAM, .28, .03)
        for s in (-1, 1):
            solid(m, [(s * .95 + a, .65 + b) for a, b in ring(.62, .5, 16)], CREAM, .26, .06), solid(m, [(s * .85 + a, .6 + b) for a, b in ring(.3, .34, 12)], "#3a3040", .3, .04)
        solid(m, [(-.35, -.45), (.35, -.45), (.12, .5), (-.12, .5)], "#cf8a58", .32, .12)


def notice(m, x, z, solid):
    """When they rehearse, on a board of its own, for the neighbours' sake."""
    solid(m, [(x - 2.5, z - .55), (x + 2.5, z - .55), (x + 2.5, z + .6), (x - 2.5, z + .6)], INK, .12, .05)
    m.under = "chips"
    signs_more.painted(m, "HOY SE ENSAYA", x, z + .18, .5, "retro", "#e6c25a", left=.97, y=-.124)
    signs_more.painted(m, "PERDÓN, VECINOS", x, z - .28, .26, "block", CREAM, left=.97, y=-.124)


def bench(m, x):
    """A plank on two tins, in the shade behind, where the drummers wait."""
    for s in (-.75, .75):
        lathe(m, "rust", [(.17, 0), (.17, .4), (0, .4)], x + s, -9.72, FLOOR, seg=10, limit=50)
    box(m, "ply", (x - 1.15, -9.89, FLOOR + .4), (x + 1.15, -9.55, FLOOR + .44), bevel=0, tint="#c8a878")


def half_done(m, solid, feather, fringe):
    """Next year's: three feathers with their first coat, an eye, and skirts on a rail to dry."""
    _trestles(m, -1.3, -1.2, 8, 3.2)
    with m.at(-1.3, -1.2, FLOOR + .85, turn=8):
        for k, (y, paints) in enumerate(((-.62, ("#d6246e", "#f6c21c")), (0, ("#e9dcc0", "#e9dcc0")), (.62, ("#0fa3a3", "#e9dcc0")))):
            leaf = [(-.13, 0), (.13, 0), (.27, 2.3), (.25, 2.7), (.13, 2.95), (0, 3.), (-.13, 2.95), (-.25, 2.7), (-.27, 2.3)]
            with m.at(-1.5, y, .04, turn=-90), m.at(tip=-90):
                feather(m, leaf, paints, .27, 3.)
    _trestles(m, 6.3, -3.3, -20, 2.2)
    with m.at(6.3, -3.3, FLOOR + .85, turn=-20), m.at(0, 0, .05, tip=-90):
        ring = lambda a, b, n=22: [(a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
        for a, b, tint, out in ((1.35, .85, "#2a1f4e", .0), (1.2, .7, "#f8f1df", .03), (.55, .55, "#f2741f", .06), (.27, .27, "#17131c", .08)):
            solid(m, ring(a, b), tint, out, .05)
    _rail(m, fringe)


def _trestles(m, x, y, turn, long):
    with m.at(x, y, FLOOR, turn=turn):
        for s in (-1, 1):
            u = s * (long / 2 - .45)
            beam(m, "bare", (u, -.95, .8), (u, .95, .8), .07, .09, bevel=0, tint="#c9b08a")
            for v in (-.8, .8):
                for w in (-.24, .24):
                    beam(m, "bare", (u + w, v * 1.08, 0), (u + w * .12, v, .78), .05, .05, bevel=0, tint="#b99f78")


def _rail(m, fringe):
    """Four skirts hung from a pole by their hoops."""
    with m.at(-10.9, -5.6, FLOOR, turn=28):
        tube(m, "bare", [(-2.1, 0, 2.2), (2.1, 0, 2.2)], .03, 6, tint="tan")
        for s in (-2., 2.):
            for w in (-.4, .4):
                beam(m, "bare", (s, w, 0), (s, w * .08, 2.25), .05, .05, bevel=0, tint="#c9b08a")
        for k, x in enumerate((-1.45, -.5, .45, 1.4)):
            low, paints = (1., .8, 1.1, .9)[k], [("#d6246e", "#f6c21c", "#0fa3a3"), ("#8cc63a", "#f8f1df", "#5b3fa0"), ("#f2741f", "#d3262f", "#f6c21c"), ("#0fa3a3", "#2a1f4e", "#f8f1df")][k]
            zs = np.linspace(low, 1.95, 6)
            fringe(m, [(.4 - .2 * j / 5, z) for j, z in enumerate(zs)], paints, 14, .05, x=x), fringe(m, [(.4 - .2 * j / 5 - .03, z) for j, z in enumerate(zs)][:2], paints, 14, 0, x=x)
            tube(m, "rubber", [(x - .2, 0, 1.95), (x, 0, 2.23), (x + .2, 0, 1.95)], .006, 3, end="none", tint="black")

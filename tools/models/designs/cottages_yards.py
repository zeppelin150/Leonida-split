"""Bigger things that stand in the yards of the cottages: a dinghy keel up, a cistern, washing on a line, a tarpaulin, a heap of sand, what children paint on a
wall. As in cottages_things.py, each is drawn about its own foot or, if it hangs on a wall, in the wall's frame."""
import math

import numpy as np

from parts import cloth, gardens, wear
from parts.fittings import hang
from shop.mesh import net_cells, net_normals
from shop.solids import beam, box, post, tube

UP = np.array([0, 0, 1.])


# boats and shells ---------------------------------------------------------------------------------------------

def dinghy(m, x, y, z=0., turn=0., long=2.7, wide=1.2, paint="white", bottom="oxblood", blocks=.19):
    """A rowing boat turned over on two blocks until the weather is better, her bow to +x. 300 triangles."""
    s = np.array([0, .22, .45, .68, .87, 1.])
    half, deep = np.array([.43, .485, .5, .42, .23, .02]) * wide, np.array([.4, .42, .42, .41, .38, .3])
    sheer = blocks + .1 * (1 - 1.9 * (s - .42) ** 2)          # her rail is highest at both ends, and so it is lowest there now
    rows = [(1, 0), (.9, .55), (.62, .9), (0, 1), (-.62, .9), (-.9, .55), (-1, 0)]
    net = np.array([[(s_ * long - long / 2, b * u, h + d * v) for u, v in rows] for s_, b, d, h in zip(s, half, deep, sheer)])
    with m.at(x, y, z, turn=turn):
        for cols, tint in ((slice(0, 3), paint), (slice(2, 5), bottom), (slice(4, 7), paint)):
            m.grid("paint", net[:, cols], None, tint=tint)
            fade = np.clip(.42 + .34 * m.dice.random(net[:, cols].shape[:2]) * (1 if cols.start == 2 else .8), 0, 1)
            m.grid("chips", net[:, cols] * (1, 1.004, 1) + (0, 0, .003), None, fade=fade.ravel(), tint="#c9b99c")
        inner = net * (.985, .97, 1) - (0, 0, .012)
        m.put("bare", inner, net_cells(inner)[:, ::-1], -net_normals(inner), tint="tan")          # cut along the same lines as the outside, or it comes out through it
        end = net[0]
        m.put("paint", end, [(0, k + 1, k) for k in range(1, len(rows) - 1)], uv=end[:, 1:], tint=paint)
        for side in (0, -1):
            tube(m, "gloss", net[:, side] + (0, 0, .01), .022, 5, end="flat", tint=bottom)
        for a, b in zip(net[:, 3], net[1:, 3]):
            lap = (b - a) * .006 / math.dist(a, b)          # each a little into the next, where the keel bends
            beam(m, "gloss", a + UP * .015 - lap, b + UP * .015 + lap, .035, .05, bevel=0, end="none", tint=bottom)
        x, _, h = net[0, 3] - (.0058, 0, 0)
        m.quads("gloss", [[(x, .0175, h - .01), (x, -.0175, h - .01), (x, -.0175, h + .04), (x, .0175, h + .04)]], tint=bottom)
        beam(m, "gloss", net[-1, 0], net[-1, 3] + UP * .03, .05, .05, up=(1, 0, 0), bevel=0, tint=bottom)
        for k in (-.3, .27):
            box(m, "cinder", (k * long - .1, -.2, 0), (k * long + .1, .2, blocks + .04), bevel=0)


def conch(m, x=0., y=0., z=0., turn=0., size=1.):
    """A queen conch 24 cm long along x, its knobbly crown to +x, lying on its back so that the pink of its mouth looks up and to the front. 180 triangles."""
    along, r = np.array([-.12, -.08, -.04, 0, .03, .05, .07, .095, .12]), np.array([.005, .02, .034, .05, .058, .034, .03, .012, .001])
    a, n = np.linspace(0, 2 * math.pi, 9), np.arange(9)
    knobs = (.016 * (n == 4) + .007 * (n == 6))[:, None] * (np.arange(9) % 2 * 2 - 1)
    knobs[:, -1] = knobs[:, 0]
    body = np.stack([along[:, None] + 0 * knobs, (r[:, None] + knobs) * np.cos(a), (r[:, None] + knobs) * np.sin(a)], -1)
    t, u = np.meshgrid(np.linspace(0, 1, 6), np.linspace(0, 1, 4), indexing="ij")
    wide = np.array([.35, .72, .95, 1.05, .85, .25])[:, None]          # the lip: a wing that grows from behind the mouth, leans back and curls at its edge
    lip = np.stack([-.11 + .16 * t, .022 + .05 * u * wide + .012 * u ** 3, .02 + .1 * u * wide - .03 * u ** 3 * wide], -1)
    with m.at(x, y, z + .05, turn=turn, size=size):
        m.grid("smooth", body, None, tint="#dfc39a", vary=.1), m.grid("smooth", lip[:, ::-1], None, tint="#ead8bc"), m.grid("plastic", lip, None, tint="#ffc4b6")
        m.quads("plastic", [[(-.1, .024, .016), (-.03, .03, .03), (-.03, -.03, .036), (-.1, -.016, .018)][::-1], [(-.03, .03, .03), (.045, .026, .036), (.03, -.034, .052), (-.03, -.03, .036)][::-1]],
                tint="#ffb6a6")


def conches(m, a, b, n=6, size=.95, turn=0.):
    """A row of shells along a rail or a step from a to b, no two lying alike. turn: which way their mouths look, 0 to the street."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    for t in (np.arange(n) + .5) / n:
        conch(m, *(a + (b - a) * (t + m.rnd(-.02, .02))), turn=turn + m.rnd(-35, 35), size=size * m.rnd(.8, 1.12))


def midden(m, x, y, wide=.9, high=.34, shells=6):
    """The heap of shells that have been emptied, bleached by the sun, with the last of them still whole on top. 340 triangles and 180 for every shell."""
    for k in range(34):
        r = wide / 2 * math.sqrt(m.rnd(.02, 1))
        a, lift = m.rnd(0, 2 * math.pi), high * max(0., 1 - (2 * r / wide) ** 1.6)
        gardens.stone(m, (x + r * math.cos(a), y + r * math.sin(a) * .8, lift * .8 + .02), m.rnd(.06, .1), "smooth", m.pick(("#efe6d2", "#e2cfb0", "#f0c9b8", "#d9d0bf")), plain=True)
    for k in range(shells):
        a, r = k * 2.4, wide * .11 * k ** .6
        conch(m, x + r * math.cos(a), y + r * math.sin(a) * .8, high * max(.1, .95 - (2 * r / wide) ** 1.6), turn=m.rnd(0, 360), size=.95)


# for washing and for water ------------------------------------------------------------------------------------

def clothesline(m, a, b, what, sag=.12, posts=(True, True)):
    """Washing pegged to a line from a to b, each piece as (kind, pattern, paint), as far apart as it takes to fill the line; and a T of old timber at either
    end. 70 to 200 triangles a piece, 60 a post."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    tube(m, "plastic", hang(a, b, sag, 10), .004, 3, end="none", tint="white")
    wide = np.array([cloth.WIDE[kind] for kind, *_ in what])
    free = (math.dist(a, b) - .3 - wide.sum()) / max(1, len(what) - 1)
    for k, (kind, pattern, tint) in enumerate(what):
        t = (.15 + wide[:k].sum() + free * k + wide[k] / 2) / math.dist(a, b)
        slope = (b[2] - a[2] - 4 * sag * (1 - 2 * t)) / math.dist(a, b)
        with m.at(*(a + (b - a) * t - UP * 4 * sag * t * (1 - t)), turn=way, lean=-math.degrees(math.atan(slope))):
            for peg in cloth.garment(m, kind, pattern, tint):
                beam(m, "plastic", (peg, 0, -.045), (peg, 0, .03), .012, .02, up=(0, 1, 0), bevel=0, tint=m.pick(("sand", "sky", "red", "yellow")))
    for p in (q for q, there in zip((a, b), posts) if there):
        with m.at(*p, turn=way):
            post(m, "dock", 0, 0, -p[2] - .5, .1, .09), beam(m, "dock", (0, -.45, 0), (0, .45, 0), .07, .07)


def cistern(m, x, y, wide=.95, high=.88, lid="green"):
    """A tank of coral rock that was here before there was water in pipes, plastered at the rim, with a lid of boards pushed half aside. 180 triangles."""
    w = wide / 2
    box(m, "coral", (x - w, y - w, -.5), (x + w, y + w, high - .09), bevel=.02, hide="b"), box(m, "cement", (x - w - .03, y - w - .03, high - .1), (x + w + .03, y + w + .03, high), bevel=.015)
    box(m, "dark", (x - w + .1, y - w + .1, high - .004), (x + w - .1, y + w - .1, high + .004), bevel=0, hide="b", tint="black")
    with m.at(x + .2, y - .05, high + .018, turn=7):
        for k in range(5):
            beam(m, "paint", (-.44 + .17 * k, -w, 0), (-.44 + .17 * k, w, 0), .162, .025, bevel=0, tint=lid, vary=.08)
        for s in (-.3, .3):
            beam(m, "paint", (-.5, s, .03), (.32, s, .03), .07, .03, bevel=0, tint=lid)
    wear.stain(m, "moss", x, high - .12, wide * .9, .5, .9, y=y - w - .002)


def tarpaulin(m, corners, sag=.1, tint="royal", n=6, ties=()):
    """A tarpaulin between four corners, given clockwise from above: its edges pulled in a little, folds running out of the corners, a hem with a rope in it,
    and ropes from corners to points on the ground, as (corner, point). 300 triangles. The knots of the one in parts.cloth are inside out."""
    c, t = np.asarray(corners, float), np.linspace(0, 1, n + 1)
    u, v = np.meshgrid(t, t)
    bow, middle = lambda w: 4 * w * (1 - w), c.mean(0)
    p = c[0] * ((1 - u) * (1 - v))[..., None] + c[1] * (u * (1 - v))[..., None] + c[2] * (u * v)[..., None] + c[3] * ((1 - u) * v)[..., None]
    pull = .05 * np.maximum(bow(u) * (1 - bow(v)), bow(v) * (1 - bow(u)))[..., None]
    p = p + (middle - p) * pull - UP * (sag * bow(u) * bow(v) + .022 * np.sin(7 * np.pi * u) * (1 - v) + .016 * np.sin(5 * np.pi * v + 1))[..., None]
    cloth.sheet(m, p, "tarp", tint, fold=.1)
    for edge in (p[0], p[:, -1], p[-1, ::-1], p[::-1, 0]):
        tube(m, "rope", edge - UP * .002, .008, 3, end="none", tint="white")
    for k, to in ties:
        tube(m, "rope", hang(c[k], to, .02, 4), .006, 3, end="none", tint="white")


# on the ground and on the wall --------------------------------------------------------------------------------

def sandheap(m, x, y, wide=1.5, high=.5, stuff="sand", tint=None):
    """Sand or gravel tipped off a lorry, trodden flat on one side. 110 triangles."""
    a, rings = np.linspace(0, 2 * math.pi, 12), np.array([1, .86, .6, .32, .12, 0])
    lump = 1 + .13 * np.sin(a * 2 + 1) + .07 * np.sin(a * 5)
    lump[-1] = lump[0]
    tall = np.array([-.04, .1, .42, .78, .97, 1.])[:, None] * (1 + .08 * np.sin(a * 3))
    tall[:, -1] = tall[:, 0]
    net = np.stack([x + wide / 2 * rings[:, None] * lump * np.cos(a) + .1 * tall, y + wide * .4 * rings[:, None] * lump * np.sin(a), high * tall], -1)
    m.grid(stuff, net, None, net[..., :2], tint=tint)


def _waves(m, x, z, wide, y):
    """Two rows of painted waves, the darker one in front."""
    u = np.linspace(0, wide, 15)
    for k, paint in enumerate(("#3f8fc4", "#2f6fb0")):
        top, out = .3 - .11 * k + .045 * np.sin(u * 8 + 2 * k), y - .001 * k
        m.quads("paint", [[(x + p, out, z), (x + q, out, z), (x + q, out, z + s), (x + p, out, z + r)] for p, q, r, s in zip(u, u[1:], top, top[1:])], tint=paint)


def mural(m, x=0., z=0., wide=3.4, y=-.0235):
    """What the children were allowed to paint along the foot of the wall: waves, two fishes, a boat and the sun. In a wall's frame. 110 triangles."""
    flat = lambda pts, tint, lift=0.: m.put("paint", [(x + u, y - lift, z + w) for u, w in pts], [(0, k, k + 1) for k in range(1, len(pts) - 1)], uv=np.array(pts), tint=tint)
    a = np.linspace(0, 2 * math.pi, 10)[:-1]
    ring = lambda u, w, r, high, turns=a: [(u + r * math.cos(b), w + high * math.sin(b)) for b in turns]
    _waves(m, x, z, wide, y)
    flat(ring(wide * .86, .78, .15, .16), "#f2c230")
    for b in a:
        c, s = math.cos(b), math.sin(b)
        flat([(wide * .86 + .2 * c - .018 * s, .78 + .2 * s + .018 * c), (wide * .86 + .2 * c + .018 * s, .78 + .2 * s - .018 * c), (wide * .86 + .32 * c, .78 + .32 * s)], "#f2c230")
    for at, up, paint in ((.55, .14, "#e2583e"), (2.3, .1, "#f0a830")):
        flat(ring(at, up, .17, .08), paint, .003), flat([(at + .13, up), (at + .28, up - .08), (at + .28, up + .08)], paint, .003)
        flat(ring(at - .1, up + .02, .02, .02, a[::2]), "white", .005)
    flat([(1.2, .44), (1.32, .3), (1.78, .3), (1.92, .44)], "#c23b33", .002), flat([(1.54, .44), (1.58, .44), (1.58, .94), (1.54, .94)], "#6b4a2c", .002)
    flat([(1.6, .5), (1.86, .5), (1.6, .92)], "#f4efe2", .002)
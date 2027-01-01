"""Masonry for the villas of Islas del Sol: arcades on square piers, solid stairs with tiled risers, garden walls, iron bars before windows, pergolas, big jars and what grows
in them."""
import math

import numpy as np

from parts import arcades, gardens, plants
from parts.mouldings import blocks
from shop.outline import arc
from shop.solids import beam, box, lathe, panel, sweep

from .villas_ground import GREEN
from .villas_shell import FLOOR, set_in
from .villas_timber import fret, laths

OCHRE = "#d8a04a"


def arcade(m, a, b, openings, high, spring, deep=.42, tint="white", trim=OCHRE, z=FLOOR, foot=.55, foot_tint=None, rise=None, steps=12, inside=None, band=.13, low=.002, age=.25):
    """An arcade from a to b (x, y), outside to the right: the wall on its arches up to high over z, square piers with a painted foot under it. low sinks the heads and the feet of the piers
    a little, for two arcades that meet at a corner. 330 triangles an arch."""
    long = math.dist(a, b)
    with m.along(a, b, z):
        arcades.arches(m, long, high, openings, spring, rise, deep, tint=tint, inside=inside, band_=(band, .03, "stucco", trim) if band else None, steps=steps, age=age)
        for p, q in arcades.between(long, openings):
            blocks(m, "stucco", [(p, 0, 0)], [(q, deep, spring)], "klrf", tint)
            if foot:
                blocks(m, "stucco", [(p - .025, -.025, 0)], [(q + .025, deep + .025, foot - low)], "klrft", foot_tint or trim)
            blocks(m, "stucco", [(p - .035, -.045, spring - .11 - low)], [(q + .035, deep + .035, spring - low)], "klrftb", trim)


def solid_stair(m, a, b, z0, z1, wide=1.15, tint="white", tread="saltillo", riser="azulejo", trim=OCHRE, high=.14, thick=.16, things=(), stuff="stucco", rail="black"):
    """A stair of masonry along a wall, climbing from a at z0 to b at z1 (x, y), seen from its outer side: painted tiles on the risers, a kerb that climbs with it
    and iron bars on that. things are set in the wall under it. 500 triangles."""
    long, tall = math.dist(a, b), z1 - z0
    count = round(tall / .19)
    going, up, k = long / count, tall / count, np.arange(count)
    x, y, z, o = k * going, (thick, wide), (k + 1) * up, np.ones(count)
    at = lambda *p: np.stack([np.stack(np.broadcast_arrays(*q), -1) for q in p], 1)
    with m.along(a, b, z0):
        m.quads(tread, at((x, y[0] * o, z), (x + going, y[0] * o, z), (x + going, y[1] * o, z), (x, y[1] * o, z)), vary=.05)
        m.quads(riser, at((x, y[1] * o, z - up), (x, y[0] * o, z - up), (x, y[0] * o, z), (x, y[1] * o, z)))
        panel(m, stuff, [(0, 0), (long, 0), (long, tall + high), (0, high)], [u.hole(p, v) for p, v, u in things], 0, 1.2, tint=tint), set_in(m, things)
        panel(m, stuff, [(0, 0), (long, tall), (long, tall + high), (0, high)], (), thick, 1.5, flip=True, tint=tint)
        m.quads(stuff, [[(long, 0, 0), (long, thick, 0), (long, thick, tall + high), (long, 0, tall + high)], [(long, thick, 0), (long, wide, 0), (long, wide, tall - .01), (long, thick, tall - .01)]], tint=tint)
        sweep(m, stuff, [(0, -.03), (.05, -.03), (.05, .06), (-thick - .05, .06), (-thick - .05, -.03), (-thick, -.03)], [(0, 0, high), (long, 0, tall + high)], ring_closed=False, caps="", cut=3., tint=trim)
        box(m, stuff, (-.34, -.08, 0), (.03, thick + .1, 1.12), bevel=.012, hide="b", tint=tint), box(m, stuff, (-.39, -.13, 1.12), (.08, thick + .15, 1.2), bevel=.012, tint=trim)
        xs = np.arange(.16, long, going / 2)
        laths(m, np.stack([xs, high + .05 + xs * tall / long, xs, high + .9 + xs * tall / long], -1), thick / 2 - .01, .017, .017, rail, "steel")
        beam(m, "steel", (0, thick / 2, high + .92), (long, thick / 2, tall + high + .92), .05, .025, bevel=0, cut=9., tint=rail)


def garden_wall(m, a, b, high=.95, thick=.22, z=FLOOR, tint="white", trim=OCHRE, stuff="stucco", tile=None):
    """A wall round a terrace with a coping, or with a row of tiles on its head. 30 triangles."""
    long = math.dist(a, b)
    with m.along(a, b, z):
        box(m, stuff, (0, 0, 0), (long, thick, high), bevel=0, cut=2., hide="bt", tint=tint)
        box(m, tile or stuff, (-.03, -.04, high), (long + .03, thick + .04, high + .07), bevel=.01 if not tile else 0, cut=3., tint=None if tile else trim)


def gatepost(m, x, y, high=1.15, w=.42, z=FLOOR, tint="white", trim=OCHRE, stuff="stucco", top=None):
    """A square pier in a railing, with a coping and whatever top(m) draws on it. 40 triangles."""
    with m.at(x, y, z):
        box(m, stuff, (-w / 2, -w / 2, 0), (w / 2, w / 2, high), bevel=.012, hide="bt", tint=tint), box(m, stuff, (-w / 2 - .05, -w / 2 - .05, high), (w / 2 + .05, w / 2 + .05, high + .08), bevel=.012, tint=trim)
        if top:
            with m.at(0, 0, high + .08):
                top(m)


def iron(m, a, b, z, high=.95, tint="black", gap=.135):
    """A plain railing of square iron bars. 60 triangles a metre."""
    fret(m, a, b, z + .08, z + high, "picket", gap, tint, frame=.03, wide=.017, cap=.05, stuff="steel", ends=True)


def barred(gap=.14, tint="black", out=.1):
    """Iron bars before a window: give it to a Window as extra=. 90 triangles."""
    def draw(m, u):
        w, h = u.w / 2 + .05, u.h
        xs = np.linspace(-w, w, max(3, round(2 * w / gap)) + 1)
        laths(m, [(x, -.06, x, h + .06) for x in xs], -out, .016, .016, tint, "steel", back=False)
        laths(m, [(-w - .02, z, w + .02, z) for z in (.02, h * .5, h - .02)], -out - .006, .012, .035, tint, "steel", tips=True)
        laths(m, [(x, z - .012, x, z + .012) for x in (-w, w) for z in (.02, h - .02)], -out, out + .01, .03, tint, "steel", back=False)
    return draw


def jar(m, x, y, plant=None, r=.32, high=.85, tint="#c8714a", size=1., z=FLOOR, full=False, stuff="stone"):
    """A big-bellied clay jar with something growing in it. 220 triangles and the plant, a small one 110."""
    line = [(.42, 0), (.5, .02), (.82, .2), (1, .46), (.9, .72), (.62, .88), (.6, .92), (.74, .96), (.74, 1), (.56, 1), (.5, .9), (0, .9)]
    line = line if r > .24 else [(.45, 0), (.84, .2), (1, .46), (.88, .72), (.6, .91), (.74, .97), (.6, 1), (0, .9)]
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        lathe(m, stuff, [(r * p, high * q) for p, q in line], seg=11 if r > .24 else 9, limit=50, tint=tint)
        with m.at(0, 0, high * .9):
            if plant == "geranium":
                gardens.tuft(m, plant, np.column_stack([m.dice.normal(0, r * .3, (5, 2)), np.zeros(5)]), .36 * size, 4)
            elif plant in GREEN:
                GREEN[plant](m, size, not full)
            elif plant:
                plants.bush(m, plant, .95 * size, .85 * size, plain=not full)


def lemon(m, x, y, z=FLOOR, size=1., r=.3, tint="#c8714a", fruit=9):
    """A lemon tree, clipped round, in a jar. 750 triangles."""
    jar(m, x, y, None, r, .62, tint, z=z)
    with m.at(x, y, z + .5):
        beam(m, "stucco", (0, 0, 0), (.03, .02, .85 * size), .05, .05, bevel=0, end="none", tint="#6d5a45")
        with m.at(0, 0, .72 * size):
            plants.bush(m, "ficus", .95 * size, .95 * size, wild=0, plain=True)
            for _ in range(fruit):
                a, h = m.rnd(0, 2 * math.pi), m.rnd(.2, .8)
                far = .47 * size * math.sin(math.pi * (.15 + .7 * h)) + .03
                lathe(m, "gloss", [(0, -.056), (.028, -.032), (.037, .004), (.026, .034), (0, .05)], far * math.cos(a), far * math.sin(a), h * .95 * size, 6, limit=100, tint="#eec63a")


def pergola(m, x0, y0, x1, y1, z=FLOOR, high=2.6, piers=((0, 0), (1, 0), (0, 1), (1, 1)), tint="white", wood="varnish", wood_tint=None, gap=.62, w=.34, trim=OCHRE, along="y", stuff="stucco"):
    """Beams on square piers, and rafters across them that reach out on both sides. piers are its corners as shares of x and y; leave those out where it leans on a
    house. 400 triangles."""
    for u, v in piers:
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
        box(m, stuff, (x - w / 2, y - w / 2, z), (x + w / 2, y + w / 2, z + high), bevel=.012, cut=1.4, hide="b", tint=tint)
        blocks(m, stuff, [(x - w / 2 - .03, y - w / 2 - .03, z)], [(x + w / 2 + .03, y + w / 2 + .03, z + .5)], "klrft", trim)
    top, look = z + high, dict(bevel=0, tint=wood_tint, vary=.06)
    if along == "y":
        for y in (y0, y1):
            beam(m, wood, (x0 - .3, y, top + .09), (x1 + .3, y, top + .09), .14, .18, cut=3., **look)
        for x in np.linspace(x0 - .1, x1 + .1, round((x1 - x0) / gap) + 1):
            beam(m, wood, (x, y0 - .35, top + .24), (x, y1 + .35, top + .24), .07, .13, cut=9., **look)
    else:
        for x in (x0, x1):
            beam(m, wood, (x, y0 - .3, top + .09), (x, y1 + .3, top + .09), .14, .18, cut=3., **look)
        for y in np.linspace(y0 - .1, y1 + .1, round((y1 - y0) / gap) + 1):
            beam(m, wood, (x0 - .35, y, top + .24), (x1 + .35, y, top + .24), .07, .13, cut=9., **look)


def quatrefoil(long, wide, r=.95, x=0., y=0., steps=8):
    """A pool as the Moors drew it: an oblong with a half round on every side."""
    a, b = long / 2 - r, wide / 2 - r
    p = [(a, -b), *arc(r, -90, 90, steps, a, 0), (a, b), *arc(r, 0, 180, steps, 0, b), (-a, b), *arc(r, 90, 270, steps, -a, 0), (-a, -b), *arc(r, 180, 360, steps, 0, -b)]
    return np.array(p, float) + (x, y)


def climbing_tiles(m, a, b, high=.31, y=-.004, edge=None):
    """A band of painted tiles that climbs beside a stair, in the wall's frame, from a to b (x, z), which are the ends of its lower edge. edge is the paint of the thin rows along it."""
    (x0, z0), (x1, z1) = a, b
    bands = [("azulejo", 0, high, y, None)] + [("gloss", v, v + .045, y - .004, edge) for v in (-.045, high)] * bool(edge)
    for stuff, low, top, at, tint in bands:
        m.put(stuff, [(x0, at, z0 + low), (x1, at, z1 + low), (x1, at, z1 + top), (x0, at, z0 + top)], [(0, 1, 2), (0, 2, 3)], uv=[(x0, low), (x1, low), (x1, top), (x0, top)], tint=tint)


def tiled(m, x0, z0, x1, z1, y=-.004, stuff="azulejo", tint=None, edge=None):
    """Painted tiles on a wall, in its frame. edge is the paint of a row of plain ones above and below them, which one can see from afar. 2 triangles, with edge 6."""
    m.quads(stuff, [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], tint=tint)
    if edge:
        m.quads("gloss", [[(x0, y - .004, z), (x1, y - .004, z), (x1, y - .004, z + .05), (x0, y - .004, z + .05)] for z in (z0, z1 - .05)], tint=edge)

"""Things that more than one of the three grand houses has: lanterns for a porch, a painted board, a picket fence, a tall palm."""
import math

import numpy as np

from parts import fittings, plants
from parts.mouldings import walk
from parts.porch import plate_cap
from parts.wear import patches
from shop import letters
from shop.mesh import Model, unit
from shop.outline import grow
from shop.solids import beam, box, floor, lathe, plate, post, rod, sweep, tube


def lettered(m, shape, lines, tint, rim=None, more=(), thick=.03, age=.35, back=False):
    """A board sawn to any shape with words painted on it, its back at y = 0. lines: (words, font, paint, x, z, wide, high), each as large as fits in there.
    rim is the paint of a line round its edge, more other drawings as (paint, loops). About 45 triangles a letter, 17 in lines lower than .12: no shadows, no frame."""
    shape = np.asarray(shape, float)
    plate(m, "paint", shape, thick, y=-thick, back=back, tint=tint)
    paint = [(ink, letters.moved(letters.lay(text, font, fit=(wide, high), fine=.05 if high < .12 else None), x, z)) for text, font, ink, x, z, wide, high in lines]
    if rim:
        paint.append((rim, [[grow(shape, -.02), grow(shape, -.04)[::-1]]]))
    letters.flat(m, "paint", [*more, *paint], -thick - .006)
    (x0, z0), (x1, z1) = shape.min(0) + .04, shape.max(0) - .04
    patches(m, "chips", x0, x1, z0, z1, age * .3, -thick - .009, cut=.3, low=age * .3)


def onion_lantern(m, x, y, z, drop=.4, size=1., tint="#2b2620", links=True):
    """A round glass lantern in a cage of wire, as ships carried them, so far under a ceiling at z on a chain, or on a rod. 420 triangles, 250 on a rod."""
    s = size
    lathe(m, "iron", [(0, -.035), (.05 * s, -.03), (.06 * s, 0)], x, y, z, 10, limit=50, tint=tint)
    if links:
        fittings.chain(m, (x, y, z - .03), (x, y, z - drop + .02), r=.0045, tint=tint)
    else:
        rod(m, "iron", (x, y, z - .03), (x, y, z - drop + .02), .008, 5, end="none", tint=tint)
    with m.at(x, y, z - drop - .34 * size, size=s):
        _onion(m, tint)


def _onion(m, tint):
    """The lantern itself, standing on 0, .36 high."""
    lathe(m, "iron", [(0, 0), (.085, 0), (.085, .012), (.06, .02), (.06, .07), (.066, .07), (.066, .08), (.05, .08)], 0, 0, 0, 12, limit=40, tint=tint)
    lathe(m, "lamp", [(.056, .08), (.1, .12), (.118, .16), (.112, .2), (.08, .24), (.058, .25)], 0, 0, 0, 12, limit=80)
    lathe(m, "iron", [(.07, .245), (.07, .262), (.05, .275), (.045, .31), (.05, .315), (.03, .35), (.012, .36), (0, .36)], 0, 0, 0, 12, limit=40, tint=tint)
    for a in np.arange(4) * math.pi / 2:
        line = [(r * math.cos(a), r * math.sin(a), h) for r, h in ((.068, .075), (.122, .115), (.136, .16), (.126, .21), (.07, .258))]
        tube(m, "iron", line, .0045, 4, end="none", tint=tint)
    ring = [(.137 * math.cos(a), .137 * math.sin(a), .16) for a in np.linspace(0, 2 * math.pi, 13)]
    tube(m, "iron", ring, .0045, 4, end="none", tint=tint)


def standing_lantern(m, x, y, z, size=1., tint="#2b2620"):
    """The same on a short neck, for the top of a gate post."""
    lathe(m, "iron", [(.07 * size, 0), (.07 * size, .015), (.03 * size, .03), (.03 * size, .1)], x, y, z, 10, limit=40, tint=tint)
    with m.at(x, y, z + .09, size=size):
        _onion(m, tint)


def wall_lantern(m, x, z, size=.85, out=.24, tint="#2b2620"):
    """The same on an iron arm that reaches out of a wall, in the wall's own frame."""
    box(m, "iron", (x - .035, -.014, z + .1), (x + .035, 0, z + .42), bevel=.004, hide="f", tint=tint)
    tube(m, "iron", [(x, 0, z + .2), (x, -out * .6, z + .3), (x, -out, z + .52), (x, -out, z + .36 * size - .004)], .01, 6, tint=tint)
    with m.at(x, -out, z, size=size):
        _onion(m, tint)


# wood in the garden ---------------------------------------------------------------------------------------------

def lattice(m, x0, z0, x1, z1, tint, y=.12, gap=.15, wide=.036, flat=False, behind=False):
    """Crossed laths between the piers of a porch, in a wall's frame, for where it is dark behind them. 6 triangles a lath, flat 2, and 8 if one sees them
    from behind as well."""
    w, h, step = x1 - x0, z1 - z0, gap * math.sqrt(2)
    for way in (0, 1):
        for c in np.arange(step / 2, w + h, step):
            p, q = (max(0, c - h), min(h, c)), (min(w, c), max(0, c - w))
            p, q = [(x0 + (w - u if way else u), y + .009 * way, z0 + v) for u, v in (p, q)]
            if flat:
                a, b = (p, q) if p[0] < q[0] else (q, p)
                up = unit(np.array([a[2] - b[2], 0, b[0] - a[0]])) * wide / 2
                m.quads("gloss", [[np.array(a) - up, np.array(b) - up, np.array(b) + up, np.array(a) + up]], tint=tint, vary=.06)
            else:
                beam(m, "gloss", p, q, wide, .008, up=(0, -1, 0), bevel=0, end="none", hide="" if behind else "b", tint=tint, vary=.06)



def _pales(high, wide, tint, count=6):
    """Kits of one pale each, no two the same height or quite straight: placed by the dozen along a fence."""
    kits = []
    for k in range(count):
        kit = Model(f"pale{k}", k + 5)
        h, w = high + kit.rnd(-.014, .014), wide / 2
        front = [(-w, 0), (w, 0), (w, h - w * 1.5), (0, h), (-w, h - w * 1.5)]
        for y, way in ((-.02, 1), (0., -1)):
            kit.put("gloss", [(x, y, z) for x, z in front], [(0, 1, 2), (0, 2, 4), (2, 3, 4)] if way > 0 else [(2, 1, 0), (4, 2, 0), (4, 3, 2)], tint=tint, vary=.05)
        edge = [(w, 0), (w, h - w * 1.5), (0, h), (-w, h - w * 1.5), (-w, 0)]
        kit.quads("gloss", [[(a[0], -.02, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], -.02, b[1])] for a, b in zip(edge, edge[1:])], tint="#dedcd2")
        kits.append(kit)
    return kits


def picket_fence(m, points, high=1.02, gap=.108, wide=.068, bay=2.2, tint="#ecebe3", low=.06, posts=True):
    """Pointed pales on two rails along points, as x, y: the outside is on the right hand as one walks them. 210 triangles a metre."""
    kits = _pales(high - low, wide, tint)
    for a, b in zip(points, points[1:]):
        long = math.dist(a, b)
        with m.along(a, b):
            for z in (low + .2, high - .26):
                beam(m, "gloss", (0, .022, z), (long, .022, z), .04, .075, bevel=0, tint=tint)
            count = max(1, round((long - .1) / gap))
            spots = [(.05 + (long - .1) * (k + .5) / count, 0, low + m.dice.normal(0, .004), 0) for k in range(count)]
            for k, kit in enumerate(kits):
                m.place(kit, spots[k::len(kits)], vary=.05)
            if posts:
                for x in np.linspace(0, long, max(1, round(long / bay)) + 1)[1:-1]:
                    post(m, "gloss", x, .085, -.3, high - .1, .085, bevel=.006, hide="", tint=tint)


def gate_post(m, x, y, high=1.25, w=.17, tint="#ecebe3", ball=True):
    """A boxed post with a cap and a ball, beside a gate or on the corner of a fence."""
    h = w / 2
    box(m, "gloss", (x - h, y - h, -.4), (x + h, y + h, high), bevel=.008, hide="b", tint=tint)
    box(m, "gloss", (x - h - .02, y - h - .02, .0), (x + h + .02, y + h + .02, .2), bevel=.008, hide="b", tint=tint)
    box(m, "gloss", (x - h - .035, y - h - .035, high - .03), (x + h + .035, y + h + .035, high + .02), bevel=.008, tint=tint)
    plate_cap(m, x, y, high + .02, w, tint, .06)
    if ball:
        lathe(m, "gloss", [(.03, 0), (.022, .03), (.055, .07), (.064, .11), (.05, .15), (0, .175)], x, y, high + .05, 10, limit=60, tint=tint)


def crate(m, x, y, z, turn=0., w=.62, d=.4, h=.34, tint="#d9c39c", lid=False):
    """A box of thin rough boards, open at the top or nailed shut. 190 triangles."""
    look = dict(bevel=0, vary=.1, tint=tint)
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            for q in (-1, 1):
                box(m, "bare", (s * (w / 2 - .03) - .015, q * (d / 2 - .03) - .015, .002), (s * (w / 2 - .03) + .015, q * (d / 2 - .03) + .015, h - .006), hide="b", **look)
        for k in range(3):
            a, b = h * (k + .04) / 3, h * (k + .93) / 3
            for s in (-1, 1):
                box(m, "bare", (-w / 2, s * (d / 2 - .007) - .007, a), (w / 2, s * (d / 2 - .007) + .007, b), **look)
                box(m, "bare", (s * (w / 2 - .007) - .006, -d / 2 + .0145, a), (s * (w / 2 - .007) + .006, d / 2 - .0145, b), hide="kf", **look)
        for k in range(3 if lid else 0):
            box(m, "bare", (-w / 2, -d / 2 + d * k / 3 + .004, h), (w / 2, -d / 2 + d * (k + 1) / 3 - .004, h + .014), **look)
        floor(m, "bare", [(-w / 2 + .01, -d / 2 + .01), (w / 2 - .01, -d / 2 + .01), (w / 2 - .01, d / 2 - .01), (-w / 2 + .01, d / 2 - .01)], .03, tint="#8a7a60")


def clipped(m, line, z=0., high=.5, deep=.42, kind="button", sprays=9):
    """A box hedge cut with shears along a line that may bend, with so many sprays a metre that have grown since Friday. 130 triangles a metre."""
    w, c = deep / 2, .05
    edge = [(w, 0), (w + .01, high * .5), (w, high - c), (w - c, high), (c - w, high), (-w, high - c), (-w - .01, high * .5), (-w, 0)]
    sweep(m, "leaves", edge, np.column_stack([line, np.full(len(line), z)]), ring_closed=False, caps="all", smooth=True, limit=50, cut=.9, tint=(.86, .86, .86))
    way = walk(line)
    count = int(way.long * sprays)
    s, side = np.sort(m.dice.uniform(.05, way.long - .05, count)), m.dice.uniform(-1, 1, count)
    turn = np.radians([way.turn(v) - 90 for v in s])
    out = np.stack([np.cos(turn), np.sin(turn), 0 * turn], -1) * np.sign(side)[:, None]
    top = np.abs(side) < .55
    at = way.at(s) + np.where(top[:, None], out * np.abs(side)[:, None] * w * 1.7, out * w * .97)
    at[:, 2] = z + np.where(top, high * .93, m.dice.uniform(.12, high * .95, count))
    grow = unit(out * .5 + (0, 0, 1) + m.dice.normal(0, .35, out.shape))
    plants.cards(m, kind, at, grow, np.where(top[:, None], (0, 0, 1.), out) + m.dice.normal(0, .5, out.shape), m.dice.uniform(.12, .2, count), fold=.3, tone=.9, rise=(.6, 1), part=(.42, 1))


# palms ----------------------------------------------------------------------------------------------------------

def tall_palm(m, high=7., lean=.6, fronds=17, long=1.9, r=.11, droop=1.15, shaft=True, nuts=0, tone="#bdb5a6", bark="palmbark"):
    """A feather palm on a bare ringed trunk that leans as it climbs, its crown of fronds from upright to hanging. shaft gives it the smooth green neck
    of a royal or a Christmas palm; nuts hangs so many coconuts under the crown. 1,700 triangles."""
    t = np.linspace(0, 1, 15)
    way = np.stack([lean * t ** 1.6, .12 * np.sin(t * 2.6), high * t], -1)
    thick = r * (1 - .3 * t) + r * .9 * np.exp(-t * high * 2.2)
    _ringed(m, way, thick, tone, bark)
    top = way[-1]
    if shaft:
        neck = [top - (0, 0, .07), top - (0, 0, .05), top + (lean * .02, 0, .3), top + (lean * .05, 0, .78)]      # drawn in below, round the trunk
        tube(m, "gloss", neck, [r * .62, r * .86, r * .95, r * .4], 9, end="none", tint="#7f9152")
        top = np.array(neck[-1]) - (0, 0, .1)
    low, w = (.05, r * .54) if shaft else (-.05, r * .85)
    spear = [top + (0, 0, low), top + (0, 0, .25), top + (lean * .05, 0, long * .42)]
    tube(m, "gloss", spear, [w, w * .6, .003], 6, end="none", tint="#93a35c")      # the frond that has not opened yet; it closes the top
    for k in range(fronds):
        around, up = k * 2.39996 + .3, 1 - 1.35 * (k + .5) / fronds
        out = np.array([math.cos(around) * math.cos(up * 1.25), math.sin(around) * math.cos(up * 1.25), math.sin(up * 1.25)])
        plants.frond(m, top + unit(out) * .07, out + (0, 0, .22), long * m.rnd(.86, 1.08), None, m.rnd(.85, 1.2) * droop, m.rnd(.72, 1.), dry=up < -.2 and m.chance(.35), plain=k % 3 == 2)
    for k in range(nuts):
        a = k * 1.9
        lathe(m, "gloss", [(0, -.13), (.08, -.08), (.105, 0), (.08, .08), (0, .13)], top[0] + .2 * math.cos(a), top[1] + .2 * math.sin(a), top[2] - .22 - .06 * (k % 2), 8, limit=80, tint=m.pick(("#8a9a4a", "#b08a3c", "#7d8f42")))


def _ringed(m, way, thick, tone, bark):
    """A trunk with the scars of its old leaves: thin and thick by turns."""
    from shop.mesh import net_normals
    from shop.colour import tint as light
    n, seg = len(way) * 3 - 2, 10
    s = np.linspace(0, len(way) - 1, n)
    line = np.stack([np.interp(s, np.arange(len(way)), way[:, k]) for k in range(3)], -1)
    r = np.interp(s, np.arange(len(way)), thick) * np.where(np.arange(n) % 3 == 0, 1.05, .985)
    a = np.linspace(0, 2 * np.pi, seg)
    p = line[:, None] + np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), np.zeros((n, seg))], -1)
    p[0, :, 2] -= .3
    dark = np.where(np.arange(n) % 3 == 0, .84, 1.)[:, None, None] * light(tone) * m.dice.uniform(.88, 1.08, (n, 1, 1))
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]) + m.slide()[0]
    m.grid(bark, p, net_normals(p), np.stack(np.broadcast_arrays(run[:, None], a * .85 / 2 / np.pi), -1), tint=np.broadcast_to(dark, p.shape).reshape(-1, 3))

"""What the shops of the rows put out against their walls, where nobody trips over it, and what hangs over it.

All in the frame of a shop's wall: x along, z up, outside is -y, the pavement at WALK. Each is made for a walk three metres wide: shapes rather than detail.
"""
import math

import numpy as np

from parts import signs_more
from parts.props import prop
from pictures.signs import place
from shop.outline import oblong
from shop.solids import beam, box, lathe, rod, tube

from .rows_house import WALK

FRUIT = ("orange", "lime", "#c8452c", "yellow", "#7f9c3a", "#d8a03a")


def put(what, *args, **how):
    """A thing and where it goes, for a look's lists: something that needs only the model, and doesn't care whose house it is."""
    return lambda m, h=None: what(m, *args, **how)


def thing(name, x, y=-.35, z=WALK, turn=180., **how):
    """One of the workshop's props, its front to the street."""
    return lambda m, h=None: prop(m, name, x, y, z, turn, light=True, **how)


def notices(x, z, *pieces, gap=.34, size=.26, hold=None, y=0.):
    """A few papers side by side on a wall."""
    return lambda m, h: [signs_more.notice(m, p, x + (k - (len(pieces) - 1) / 2) * gap, z + m.rnd(-.04, .04), size, hold, y=y) for k, p in enumerate(pieces)] and None


# made of boxes -----------------------------------------------------------------------------------------------------------

def crate(m, x, y, z=WALK, w=.52, d=.38, h=.26, turn=0., tint=None, tip=0., stuff="bare", slats=3):
    """An open crate of slats. 60 to 90 triangles."""
    with m.at(x, y, z, turn=turn, tip=tip):
        for s in (-1, 1):
            for k in range(slats):
                z0 = (k + .08) * h / slats
                box(m, stuff, (-w / 2, s * d / 2 - .008, z0), (w / 2, s * d / 2 + .008, z0 + h / slats * .78), bevel=0, hide="lr", tint=tint, vary=.08)
            box(m, stuff, (s * (w / 2 + .004) - .012, -d / 2 - .01, 0), (s * (w / 2 + .004) + .012, d / 2 + .01, h), bevel=0, tint=tint, vary=.08)
        m.quads(stuff, [[(-w / 2, -d / 2, .012), (w / 2, -d / 2, .012), (w / 2, d / 2, .012), (-w / 2, d / 2, .012)]], tint=tint)


def knobs(m, x, y, z, w, d, tint, size=.085, high=.05):
    """A heap of fruit, loaves or floats as one knobbly skin: a dome of bumps, each in its own shade. 2 triangles a quarter of a bump."""
    nx, ny = max(2, round(w / size)) * 2, max(2, round(d / size)) * 2
    u, v = np.meshgrid(np.arange(nx + 1), np.arange(ny + 1))
    bump = ((u % 2) * (v % 2)) * size * .5
    dome = high * (1 - (2 * u / nx - 1) ** 2) * (1 - (2 * v / ny - 1) ** 2)
    p = np.stack([x - w / 2 + w * u / nx, y - d / 2 + d * v / ny, z + bump + dome], -1)
    m.grid("foam", p, None, None, tint=tint, vary=.1)


def trays(m, x, y, tints=FRUIT[:3], w=.56, high=.62, z=WALK, deep=.5, stuff="bare", size=.085):
    """Crates tipped towards the street on a trestle, full of something round. 120 triangles each."""
    long = w * len(tints)
    for s in (-1, 1):
        beam(m, stuff, (x + s * (long / 2 - .06), y + deep * .4, z), (x + s * (long / 2 - .06), y + deep * .4, z + high + .12), .05, .05, bevel=0)
        beam(m, stuff, (x + s * (long / 2 - .06), y - deep * .4, z), (x + s * (long / 2 - .06), y - deep * .4, z + high - .1), .05, .05, bevel=0)
    for k, tint in enumerate(tints):
        with m.at(x - long / 2 + w * (k + .5), y, z + high, tip=16):
            crate(m, 0, 0, 0, w - .03, deep, .15, slats=1)
            knobs(m, 0, 0, .09, w - .07, deep - .04, tint, size)


def aboard(m, x, y=-.42, front="chalk_specials", back=None, w=.56, h=.95, z=WALK, turn=0., tint="varnish"):
    """A board on the pavement, hinged at its top, with a piece of the signs picture on both sides. 90 triangles."""
    with m.at(x, y, z + h * .97, turn=turn):
        for side, piece in ((0, front), (180, back or front)):
            u0, v0, u1, v1 = place(piece)[0]
            with m.at(turn=side), m.at(0, -.012, 0, tip=-12):
                box(m, tint, (-w / 2, -.012, -h), (w / 2, .012, 0), bevel=0)
                m.quads("atlas_signs", [[(-w / 2 + .04, -.0155, -h * .93), (w / 2 - .04, -.0155, -h * .93), (w / 2 - .04, -.0155, -.04), (-w / 2 + .04, -.0155, -.04)]],
                        [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def showcase(m, x, z, w=1.1, h=1.2, pieces=("poster_music",), tint="varnish", y=0., rows=1, lamp=False):
    """A flat glazed case on a wall with what is announced in it. 70 triangles and 2 a paper."""
    box(m, "smooth", (x - w / 2 + .01, y - .03, z - h / 2 + .01), (x + w / 2 - .01, y, z + h / 2 - .01), bevel=0, hide="f", tint="bone")
    for a, b, c, d in ((-w / 2, w / 2, h / 2 - .06, h / 2), (-w / 2, w / 2, -h / 2, -h / 2 + .06), (-w / 2, -w / 2 + .06, -h / 2 + .06, h / 2 - .06),
                       (w / 2 - .06, w / 2, -h / 2 + .06, h / 2 - .06)):
        box(m, tint, (x + a, y - .07, z + c), (x + b, y, z + d), bevel=.006, hide="f")
    cols = math.ceil(len(pieces) / rows)
    for k, piece in enumerate(pieces):
        (u0, v0, u1, v1), wide, tall, _ = place(piece)
        i, j = k % cols, k // cols
        s = min((w - .16) / cols / wide, (h - .16) / rows / tall) * .94
        cx, cz = x + (i - (cols - 1) / 2) * (w - .14) / cols, z - (j - (rows - 1) / 2) * (h - .14) / rows
        with m.at(cx, y - .034, cz, lean=m.rnd(-1.5, 1.5)):
            q = oblong(wide * s, tall * s)
            m.quads("atlas_signs", [[(a, 0, b) for a, b in q]], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    if lamp:
        box(m, "lamp", (x - w / 2 + .1, y - .14, z + h / 2 + .03), (x + w / 2 - .1, y - .05, z + h / 2 + .07), bevel=0, tint="white")


def machine(m, x, piece, w=.8, h=1.75, d=.62, tint="white", y=-.02, z=WALK):
    """A box with a picture for a face: an ice chest, a drinks machine, a telephone. 30 triangles."""
    (u0, v0, u1, v1) = place(piece)[0]
    box(m, "plastic", (x - w / 2, y - d, z + .05), (x + w / 2, y, z + h), bevel=.02, tint=tint)          # enamel: painted steel shows scratches as long as a hand
    m.quads("atlas_signs", [[(x - w / 2 + .02, y - d - .002, z + .07), (x + w / 2 - .02, y - d - .002, z + .07), (x + w / 2 - .02, y - d - .002, z + h - .02),
                             (x - w / 2 + .02, y - d - .002, z + h - .02)]], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def _far_sides(m, stuff, half, slats, tint, c=.004):
    """The sides of a bench's slats that look at the wall: who stands by its end looks down behind each of them. c is how far their edges are softened."""
    m.quads(stuff, [[(p, v, a + i), (q, v, a + j), (q, v, b - j), (p, v, b - i)] for v, a, b in slats for p, q, i, j in ((half, half - c, c, 0), (half - c, c - half, 0, 0), (c - half, -half, 0, c))], tint=tint)


def seat(m, x, y=-.34, long=1.6, tint="bottle", z=WALK, turn=0., stuff="paint", back=True):
    """A slatted bench against a wall. 130 triangles."""
    with m.at(x, y, z, turn=turn):
        for k in range(4):
            box(m, stuff, (-long / 2, -.2 + .1 * k, .42), (long / 2, -.115 + .1 * k, .45), bevel=.004, hide="f", tint=tint, vary=.05)
        for k in range(2 * back):
            box(m, stuff, (-long / 2, .22, .58 + .16 * k), (long / 2, .245, .68 + .16 * k), bevel=.004, hide="f", tint=tint, vary=.05)
        _far_sides(m, stuff, long / 2, [(-.119 + .1 * k, .42, .45) for k in range(4)] + [(.241, .58 + .16 * k, .68 + .16 * k) for k in range(2 * back)], tint)
        for s in (-1, 1):
            e = s * (long / 2 - .14)
            box(m, "iron", (e - .025, -.19, .385), (e + .025, .24, .42), bevel=0, tint="black")
            for y0, y1, top in ((-.18, -.15, .4), (.215, .24, .86 if back else .4)):
                box(m, "iron", (e - .02, y0, 0), (e + .02, y1, top), bevel=0, hide="b", tint="black")


def trunk(m, x, y, z=WALK, w=.8, d=.45, h=.4, tint="brown", turn=0., strap="tan"):
    """A suitcase or a trunk with two straps and a handle. 90 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "canvas", (-w / 2, -d / 2, 0), (w / 2, d / 2, h), bevel=.025, hide="b", tint=tint)
        for s in (-1, 1):
            box(m, "canvas", (s * w * .28 - .025, -d / 2 - .006, .01), (s * w * .28 + .025, d / 2 + .006, h + .006), bevel=0, hide="b", tint=strap)
        box(m, "brass", (-.04, -d / 2 - .012, h * .55), (.04, -d / 2, h * .7), bevel=0, hide="f", tint="gold")


# turned ----------------------------------------------------------------------------------------------------------------------

def coils(m, x, y=-.36, n=3, r=.27, z=WALK, tint="#e6cf9c", thick=.03):
    """Coils of rope in a pile, each a little out of line. 110 triangles each."""
    for k in range(n):
        R, high = r * m.rnd(.84, 1.), .11
        line = [(R, 0), (R + thick, high * .25), (R, high * .5), (R + thick, high * .75), (R - .01, high), (R - .12, high * .96), (R - .13, .02)]
        lathe(m, "rope", line, x + m.rnd(-.04, .04), y + m.rnd(-.04, .04), z + k * high * .97, 12, limit=50, tint=tint, vary=.1)


def sacks(m, x, y=-.34, n=3, gap=.46, z=WALK, fill=("#6b4527", "cream", "#b0762a")):
    """Open sacks with their tops rolled down, so that one sees what is sold. 110 triangles each."""
    for k in range(n):
        at, r, h = x + (k - (n - 1) / 2) * gap, .2, m.rnd(.42, .52)
        lathe(m, "canvas", [(r * .92, 0), (r * 1.06, h * .4), (r, h * .86), (r * 1.14, h * .94), (r * 1.1, h * 1.03), (r * .92, h)], at, y + m.rnd(-.03, .03), z, 9, limit=60,
              tint="#b39a6b", vary=.06)
        lathe(m, "foam", [(r * .95, h * .98), (r * .6, h * 1.08), (0, h * 1.13)], at, y, z, 9, limit=60, tint=fill[k % len(fill)])


def basket(m, x, y, z=WALK, r=.22, h=.24, full=None, seg=9):
    """A wicker basket, with a heap of something round in it if full names its paint. 60 to 150 triangles."""
    lathe(m, "wicker", [(r * .72, 0), (r * .95, h * .6), (r, h), (r * .9, h), (r * .86, h * .5), *([(0, h * .5)] if full else [(r * .6, .02), (0, .02)])], x, y, z, seg, limit=60)
    if full:
        knobs(m, x, y, z + h * .8, r * 1.35, r * 1.35, full, .09, .09)


def pots(m, x, y=-.3, n=2, gap=.5, plants=("aloe", "croton"), size=.8, z=WALK):
    """Plants in pots beside a door."""
    from parts.gardens import potted
    for k in range(n):
        with m.at(x + (k - (n - 1) / 2) * gap, y, z, m.rnd(0, 360), size=size * m.rnd(.9, 1.1)):
            potted(m, plants[k % len(plants)], plain=True)


def shiplamp(m, x, y, z, size=.34, tint="gold", glow="#ffb35a"):
    """A ship's lantern hanging by its ring from x, y, z. 130 triangles."""
    s, top = size, z - size * 1.28
    look = dict(seg=7, limit=40, tint=tint)
    lathe(m, "brass", [(0, 0), (.34 * s, 0), (.38 * s, .04 * s), (.36 * s, .14 * s), (.22 * s, .18 * s)], x, y, top, **look)
    lathe(m, "lamp", [(.24 * s, .18 * s), (.27 * s, .45 * s), (.24 * s, .72 * s)], x, y, top, 7, tint=glow)
    lathe(m, "brass", [(.2 * s, .71 * s), (.31 * s, .71 * s), (.33 * s, .76 * s), (.18 * s, .94 * s), (.2 * s, 1.02 * s), (0, 1.1 * s)], x, y, top, **look)
    tube(m, "brass", [(x - .2 * s, y, top + .95 * s), (x - .12 * s, y, top + 1.2 * s), (x, y, top + 1.28 * s), (x + .12 * s, y, top + 1.2 * s), (x + .2 * s, y, top + .95 * s)],
         .008, 4, end="none", tint=tint)


def strung(m, x0, x1, z, y, draw, n=5):
    """A pole on two hooks along a wall, and n things hanging from it. draw(m, x, y, z)."""
    for x in (x0, x1):
        beam(m, "iron", (x, 0, z + .03), (x, y - .03, z + .03), .02, .03, bevel=0, tint="black")
    rod(m, "iron", (x0 - .05, y, z), (x1 + .05, y, z), .012, 6, tint="black")
    for k in range(n):
        draw(m, x0 + (x1 - x0) * (k + .5) / n, y, z)


def floats(m, x, y, z, n=6, r=.085, tints=(("orange", "white"), ("lime", "navy"), ("red", "yellow"), ("white", "royal"))):
    """A bunch of trap floats on one line that hangs from x, y, z. 50 triangles each."""
    rod(m, "rope", (x, y, z), (x, y, z - .16 * n), .007, 4, end="none")
    for k in range(n):
        a, b = m.pick(tints)
        with m.at(x + m.rnd(-.05, .05), y + m.rnd(-.07, .02), z - .12 - .15 * k, tip=m.rnd(-20, 20), lean=m.rnd(-35, 35)):
            lathe(m, "plastic", [(0, -r * 1.5), (r * .3, -r * 1.5), (r * .9, -r * .9), (r, 0)], seg=7, limit=60, tint=a)
            lathe(m, "plastic", [(r, 0), (r * .9, r * .9), (r * .3, r * 1.5), (0, r * 1.5)], seg=7, limit=60, tint=b)


def brooms(m, x, y=-.12, n=4, z=WALK, tints=("#c9a75a", "#b58f45")):
    """Brooms with their heads up in a tub. 50 triangles each."""
    lathe(m, "zinc", [(.15, 0), (.19, .34), (.2, .36), (.17, .34), (.13, .03)], x, y - .16, z, 10, limit=60)
    for k in range(n):
        a = math.radians(-60 + 120 * k / max(n - 1, 1))
        foot, head = np.array([x, y - .16, z + .05]), np.array([x + .3 * math.sin(a), y - .16 - .1 * math.cos(a), z + 1.3 + m.rnd(-.08, .08)])
        rod(m, "varnish", foot, head, .012, 5, end="none"), beam(m, "foam", head, head + (head - foot) * .24, .09, .05, bevel=0, taper=2.1, end="flat", tint=m.pick(tints))


def shelf(m, x0, x1, z, deep=.26, stuff="dock", tint=None, y=0.):
    """A board on two iron brackets."""
    box(m, stuff, (x0, y - deep, z - .03), (x1, y, z), bevel=.004, tint=tint)
    for x in (x0 + .12, x1 - .12):
        beam(m, "iron", (x, y, z - .05), (x, y - deep * .9, z - .05), .02, .02, bevel=0, tint="black")
        beam(m, "iron", (x, y, z - .28), (x, y - deep * .8, z - .05), .02, .02, bevel=0, tint="black")

"""What every villa over the lagoon stands on: piles in the sea and the timbers they carry, boards, the plunge pool hung in the deck, the steps into the
water, a net slung over it, and the rails. Heights and places are those of the stand-in in kit_sol_town.py, for people walk here.

The deck's top is at 1.6. On the islands the sea stands .3 above 0, because the villas are sunk by so much, and in pictures at 0: SEA lies between.
"""
import math

import numpy as np

from parts import docks, fittings, furniture, porch
from shop.mesh import unit
from shop.outline import grow, oblong, rounded
from shop.solids import beam, box, floor, lathe, post, rod, tube

DECK, BACK, FRONT, HALF = 1.6, -3.9, 5.5, 3.8                  # the deck's top; the house's back and front walls, and half its width
WIDE, DEEP, SEA, LOW = 5., 6.5, .15, -5.5                      # half the lot each way; the water; the foot of the piles
POOL, STEPS = (-4.3, -6.06, -1.05, -4.46), (2.2, 3.6)          # the pool's water, and where the steps go down at the back
ROWS, COLS = (-6.28, -3.1, 0., 3.1, 6.25), (-4.72, 0., 4.72)   # where the piles stand
TUB = .12                                                      # how thick the pool's sides are
OUT = 1.42                                                     # how far a gangway goes beyond the deck: the boardwalk runs 1.4 m off


def stand(m, kind="timber", r=.16, tint=None, tall=(), timber="dock", stain=None, gone=(), plain=False):
    """Piles, the split caps bolted to them and the joists on those, up to the underside of the boards. tall: {(column, row): height} for piles that run on
    above the deck; gone: those somebody else draws, as (column, row)."""
    tall = dict(tall)
    for j, y in enumerate(ROWS):
        for i, x in enumerate(COLS):
            if (i, j) not in gone:
                docks.pile(m, x, y, LOW, tall.get((i, j), 1.44), r, kind, SEA, tint=tint, plain=plain or (i == 1 and 0 < j < 4))          # those under the house in a light form
        _caps(m, y, r, timber, stain, j == 0)
    x0, _, x1, y1 = POOL
    for x in np.linspace(-WIDE + .1, WIDE - .1, 11):
        foot = y1 + .24 if x0 - .22 < x < x1 + .22 else -DEEP + .04
        beam(m, timber, (x, foot, 1.482), (x, DEEP - .04, 1.482), .06, .15, bevel=0, cut=3.2, tint=stain, vary=.08)


def _caps(m, y, r, timber, stain, last):
    """The pair of timbers bolted to one row of piles. In the last row the inner one stops at the pool."""
    for s in (-1, 1):
        left = -.78 if last and s > 0 else -WIDE + .03
        beam(m, timber, (left, y + s * (r + .035), 1.3), (WIDE - .03, y + s * (r + .035), 1.3), .07, .21, cut=2.5, bevel=0, tint=stain, vary=.09)
    for x in COLS if last else ():                                          # bolt heads where one can see them, towards the sea
        docks.bolt(m, (x, y - r - .07, 1.3), (0, -1, 0), .018)


def edging(m, stuff="dock", tint=None, high=.19, front=True):
    """The board round the deck's edge, a little under its top."""
    look = dict(tint=tint, vary=.05, cut=2.4, bevel=.005)
    z, (x, y) = DECK - .038 - high / 2, (WIDE - .02, DEEP - .02)
    for a, b in (((-x, -y), (x, -y)), ((-x, -y), (-x, y)), ((x, -y), (x, y))) + ((((-x, y), (x, y)),) if front else ()):
        beam(m, stuff, (*a, z), (*b, z), .045, high, **look)


def boards(m, areas=None, stuff="dock", tint=None, wide=.185, age=.4, inner=1.2):
    """The boards of the deck, lying round the house like the sides of a picture frame. areas: (x0, y0, x1, y1, the way they run) instead of those."""
    x0, y0, x1, y1 = POOL[0] - .2, POOL[1] - .19, POOL[2] + .2, POOL[3] + .2
    usual = [(-WIDE, FRONT, WIDE, DEEP, "x"), (-WIDE, BACK, -WIDE + inner, FRONT, "y"), (WIDE - inner, BACK, WIDE, FRONT, "y"),
             (-WIDE, -DEEP, x0, BACK, "y"), (x0, -DEEP, x1, y0, "x"), (x0, y1, x1, BACK, "x"), (x1, -DEEP, WIDE, BACK, "x")]
    for a, b, c, d, run in areas or usual:
        porch.deck(m, a, b, c, d, DECK, run, stuff, tint, wide, joists=False, age=age)


def under(m, rect=(-HALF, BACK, HALF, FRONT), shape=None):
    """The dark underside of the house's own floor, seen from the water: a rectangle from corner to corner, or any shape."""
    x0, y0, x1, y1 = rect
    floor(m, "dark", list(shape or [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), 1.5, cut=3, flip=True, tint="grey")
    if not shape:                                       # from above too: part of it lies under a porch, and one looks down between the boards
        m.quads("dark", [[(x0, y0, 1.502), (x1, y0, 1.502), (x1, y1, 1.502), (x0, y1, 1.502)]], tint="grey")


def plunge(m, round_=.3, coping="stone", tint="cream", band="royal", inside="pooltiles", wet="aqua", shell="concrete", pale=None, level=.1, rim=.17, deep=1., dress=None):
    """The pool: a tub hung in the deck at the left of the back, its bottom a foot above the sea, with the joists' ends bolted to its sides. Whoever comes by
    boat looks straight at it: dress(m, outline, bottom) says what each villa has made of it, in a frame that stands on the deck in the pool's middle."""
    x0, y0, x1, y1 = POOL
    outline = rounded(x1 - x0, y1 - y0, round_, 3) if round_ else oblong(x1 - x0, y1 - y0)
    with m.at((x0 + x1) / 2, (y0 + y1) / 2, DECK):
        edge = furniture.pool(m, outline, deep, deep, level, rim, coping, tint, band, inside, wet)
        hull, low = grow(outline, TUB), -deep - TUB
        ring = np.concatenate([hull, hull[:1]])
        net = [np.column_stack([ring, np.full(len(ring), z)]) for z in (low, low / 2, -.05)]
        m.grid(shell, net, tint=pale)
        ring = np.concatenate([edge, edge[:1]]) * .994                          # behind the joints of the coping, which a boat sees from outside
        m.grid("concrete", [np.column_stack([ring, np.full(len(ring), z)]) for z in (-.03, .009)], tint="#8f8678")
        floor(m, shell, hull, low, cut=1.5, flip=True, tint=pale)
        slung(m, low)
        if dress:
            dress(m, hull, low)
    return edge


def slung(m, low):
    """The two timbers a tub rests on. Iron rods with a plate and a nut hang them from the caps behind it and the joists before it."""
    for s in (-1, 1):
        beam(m, "dock", (s * .9, -1.13, low - .08), (s * .9, 1.13, low - .08), .12, .16, bevel=.008)
        for y in (-1.045, 1.045):
            rod(m, "iron", (s * .9, y, low - .2), (s * .9, y, -.07), .014, 5, end="none", tint="rust")
            box(m, "iron", (s * .9 - .05, y - .05, low - .175), (s * .9 + .05, y + .05, low - .16), bevel=0, tint="rust")


def sides(hull):
    """The three sides of a tub that one sees from the water, each from left to right as seen from there."""
    (x0, y0), (x1, y1) = hull.min(0), hull.max(0)
    return ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))


def slatted(m, hull, low, tint=None, stuff="dock", wide=.16, gap=.03):
    """Upright boards with a finger's gap round a tub, no two cut off at quite the same height. None where only the house looks on. 8 triangles a board."""
    ring = [tuple(p) for p in grow(hull, .045)]
    spots = fittings.spaced(ring + ring[:1], wide + gap)
    for p, q in zip(spots, spots[1:]):
        if min(p[1], q[1]) < .6:
            with m.along(p, q):
                box(m, stuff, (gap / 2, -.018, low - m.rnd(.0, .09)), (math.dist(p, q) - gap / 2, .004, -.085), bevel=0, hide="t", cut=3, tint=tint, vary=.16)


def pad(m, edge, stuff="stone", tint="cream"):
    """A square field of stone round a pool with round corners, where boards can't follow it."""
    x0, y0, x1, y1 = POOL
    with m.at((x0 + x1) / 2, (y0 + y1) / 2, DECK):
        w, d = (x1 - x0) / 2 + .2, (y1 - y0) / 2 + .2
        furniture.surround(m, edge, -w, -d + .01, w, d, .004, stuff, tint)


def tread_at(k):
    """The back edge and the top of one of the six steps into the sea, as the stand-in has them."""
    return -DEEP - .28 * (k + 1) - .02, 1.4 - .36 * k


def steps(m, stuff="dock", tint=None, side=None, steel=False):
    """Six treads down into the sea between two strings, which stand on the bottom with a pair of thin piles."""
    x0, x1 = STEPS
    for k in range(6):
        y, z = tread_at(k)
        for c in (.075, .222):
            beam(m, stuff, (x0, y + c, z - .025), (x1, y + c, z - .025), .138, .05, bevel=.006 * (k < 4), tint=tint, vary=.08)
    for x in (x0 + .035, x1 - .035):
        look = dict(tint=side or tint, vary=.05)
        beam(m, "steel" if steel else stuff, (x, -DEEP + .1, 1.34), (x, tread_at(5)[0] - .1, -.72), .05, .24, bevel=.004, **look)
        rod(m, "steel" if steel else stuff, (x, -8.06, LOW), (x, -8.06, -.3), .06, 8, **look)


def banister(m, xs=STEPS, kind="rope", tint=None, high=.92):
    """A hand rail beside the steps: rope between two posts, a bent chrome tube, or a timber rail."""
    for x in xs:
        x += .06 * (1 if x < sum(STEPS) / 2 else -1)
        y, z = tread_at(3)
        if kind == "chrome":
            path = [(x, -DEEP + .25, DECK), (x, -DEEP + .25, DECK + high), (x, y + .25, z + high + .1), (x, y - .25, z + .1), (x, y - .25, -.7)]
            tube(m, "chrome", fittings.bend(path, .18, 4), .021, 8, tint="silver")
            continue
        post(m, "dock" if tint is None else "gloss", x, -DEEP + .09, DECK - .2, DECK + high, .08, tint=tint)
        post(m, "dock" if tint is None else "gloss", x, y + .1, z - .4, z + high, .08, tint=tint)
        a, b = (x, -DEEP + .09, DECK + high - .07), (x, y + .1, z + high - .07)
        if kind == "rope":
            fittings.rope(m, fittings.hang(a, b, .09, 7), .016, 6)
        else:
            beam(m, "gloss", (*a[:2], a[2] + .1), (*b[:2], b[2] + .1), .09, .04, bevel=.008, tint=tint)


# a net over the water ------------------------------------------------------------------------------------------------

def sea_net(m, x0=-.7, x1=1.86, out=1.5, tint="cream", stuff="dock", stain=None, posts=2.5, sag=.2, frame=None):
    """A net to lie in, slung over the water from the deck's edge to two piles standing out in the sea. Its frame is at the height of the deck. Rope laces it
    to the timbers all round. Nobody lies in it yet; cushions are for whoever calls this."""
    y0, y1 = -DEEP - out, -DEEP - .06
    look = dict(tint=stain, vary=.07)
    for x in (x0 - .06, x1 + .06):
        beam(m, stuff, (x, -DEEP + .7, DECK - .13), (x, y0 - .12, DECK - .08), .1, .16, bevel=.008, **look)
        docks.pile(m, x + math.copysign(.14, x - .6), y0 - .03, LOW, DECK + posts - 1.6, .09, "timber", SEA, tint=frame)
    beam(m, stuff, (x0 - .2, y0 - .02, DECK - .08), (x1 + .2, y0 - .02, DECK - .08), .1, .15, bevel=.008, **look)
    u, v = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 9))
    sunk = sag * (np.sin(math.pi * u) * np.sin(math.pi * v)) ** .6
    a, b, c, d = x0 + .07, x1 - .07, y0 + .12, y1 - .1
    p = np.stack([a + (b - a) * u, c + (d - c) * v, DECK - .05 - sunk], -1)
    m.grid("net", p, uv=np.stack([u * (b - a), v * (d - c)], -1) * .62, tint=tint)
    rim = np.array([(a, c), (b, c), (b, d), (a, d), (a, c)])
    fittings.rope(m, [(*q, DECK - .05) for q in fittings.spaced([tuple(q) for q in rim], .3)], .012, 5, tint=tint)
    _lace(m, rim, np.array([(x0, y0 + .03), (x1, y0 + .03), (x1, y1 + .02), (x0, y1 + .02), (x0, y0 + .03)]), tint)
    return lambda s, t: (a + (b - a) * s, c + (d - c) * t, DECK - .05 - sag * (math.sin(math.pi * s) * math.sin(math.pi * t)) ** .6)


def _lace(m, inner, outer, tint, gap=.17):
    """One cord that goes to and fro between a net's edge and its frame."""
    path = []
    for p, q, r, s in zip(inner, inner[1:], outer, outer[1:]):
        n = max(2, round(math.dist(p, q) / gap / 2) * 2)
        for k in range(n):
            a, b = (p, q) if k % 2 else (r, s)
            path.append((*(a + (b - a) * (k + .5) / n), DECK - .05 + .03 * (k % 2 == 0)))
    tube(m, "rope", path, .006, 4, end="none", tint=tint)


# rails ---------------------------------------------------------------------------------------------------------------

def rope_rail(m, runs, high=.92, r=.055, stuff="dock", tint=None, rope="cream", levels=(.84, .46), sag=.08, lamps=()):
    """Round posts with two ropes swagged from one to the next. runs: lines of (x, y). lamps: numbers of the posts, counted through, that carry a lantern."""
    count = 0
    for line in runs:
        for p, q in zip(line, [*line[1:], None]):
            top = DECK + high + m.rnd(-.02, .02)
            tube(m, stuff, [(*p, DECK - .18), (*p, top - .02), (*p, top + .012)], np.array([r, r, r * .62]), 7, tint=tint, vary=.08)
            for z in levels:
                lathe(m, "rope", [(r, -.03), (r + .018, 0), (r, .03)], *p, DECK + z, 5, limit=80, tint=rope)
                if q is not None:
                    fittings.rope(m, fittings.hang((*p, DECK + z), (*q, DECK + z), sag * m.rnd(.75, 1.25), 5), .013, 4, tint=rope)
            if count in lamps:
                with m.at(*p, top + .005):
                    lantern(m)
            count += 1


def net_rail(m, runs, high=1., tint="white", net="aqua", stuff="gloss"):
    """Square posts with a top rail and a fishing net stretched below it, so that small children stay on the deck."""
    for line in runs:
        for p in line:
            post(m, stuff, *p, DECK - .16, DECK + high, .08, tint=tint)
            box(m, stuff, (p[0] - .06, p[1] - .06, DECK + high), (p[0] + .06, p[1] + .06, DECK + high + .03), bevel=0, tint=tint)
        for p, q in zip(line, line[1:]):
            a, b = np.array([*p, DECK]), np.array([*q, DECK])
            way, long = unit(b - a), math.dist(p, q)
            for z, t, soft in ((high - .1, .05, .005), (.1, .035, 0)):
                beam(m, stuff, a + way * .04 + (0, 0, z), b - way * .04 + (0, 0, z), .045, t, bevel=soft, tint=tint)
            u, v = np.meshgrid(np.linspace(.04 / long, 1 - .04 / long, max(3, round(long / .5) + 1)), np.linspace(.115, high - .125, 3))
            bag = np.cross(way, (0, 0, 1)) * (np.sin(math.pi * u) * .03 * (v < high * .6))[..., None]
            m.grid("net", a + (b - a) * u[..., None] + np.array([0, 0, 1.]) * v[..., None] + bag, uv=np.stack([u * long, v], -1) * 1.1, tint=net)


def cable_rail(m, runs, high=.98, tint="charcoal", wires=7):
    """Flat steel posts, steel cables and a hardwood hand rail."""
    for line in runs:
        for p, q in zip(line, [*line[1:], None]):
            post(m, "steel", *p, DECK - .12, DECK + high - .03, .045, .045, bevel=.003, tint=tint)
            box(m, "steel", (p[0] - .05, p[1] - .05, DECK), (p[0] + .05, p[1] + .05, DECK + .012), bevel=.002, hide="b", tint=tint)
            if q is None:
                continue
            for z in np.linspace(.12, high - .16, wires):
                rod(m, "chrome", (*p, DECK + z), (*q, DECK + z), .0035, 4, end="none", tint="silver")
        for k, (p, q) in enumerate(zip(line, line[1:])):
            way, z = unit(np.subtract(q, p)) * .05, DECK + high + .0012 * (k % 2)          # where two lengths lap at a corner one lies a hair higher
            beam(m, "varnish", (*(p - way), z), (*(q + way), z), .1, .045, bevel=.01, tint="tan")


def lantern(m, size=1., tint="charcoal", plain=False):
    """A small storm lantern that stands on something: a tin foot, four wires, a lamp and a lid with a ring. 150 triangles."""
    with m.at(size=size, turn=m.rnd(0, 90)):
        lathe(m, "steel", [(.06, 0), (.06, .02), (.045, .03), (0, .03)], seg=6, limit=60, tint=tint)
        lathe(m, "lamp", [(.032, .035), (.036, .06), (.03, .13), (0, .15)], seg=6, limit=80)
        for a in (45, 135, 225, 315) if not plain else ():
            c, s = .048 * math.cos(math.radians(a)), .048 * math.sin(math.radians(a))
            rod(m, "steel", (c, s, .025), (c, s, .17), .004, 4, end="none", tint=tint)
        lathe(m, "steel", [(0, .165), (.066, .165), (.03, .205), (.014, .21), (.014, .225), (0, .23)], seg=6, limit=60, tint=tint)
        fittings.hoop(m, (0, 0, .24), (1, 0, 0), .025, .004, "iron", 7, tint)

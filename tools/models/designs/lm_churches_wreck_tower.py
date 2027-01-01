"""Stairs, rails and decks of grey timber, the open tower made of them, and the half-round bunting that has hung on it since some Fourth of July."""
import numpy as np

from parts import household_more, lamps, signs_more
from parts.mouldings import blocks
from shop.solids import beam, box

GREY, TREAD, DECK, STEP = "#eee8da", "#cdc4b4", 3.4, 2.45


# timber -------------------------------------------------------------------------------------------------------------------

def boards(m, x0, y0, x1, y1, z, tint=TREAD, wide=.145, thick=.04):
    """A deck of boards along the shorter way, none quite like the next, seen from above and from below."""
    along = x1 - x0 < y1 - y0
    a, b = (y0, y1) if along else (x0, x1)
    cuts = np.linspace(a, b, max(1, round((b - a) / wide)) + 1)
    drop = m.dice.uniform(0, .006, len(cuts) - 1)
    lo = [(x0, p + .004, z - thick - d) if along else (p + .004, y0, z - thick - d) for p, d in zip(cuts, drop)]
    hi = [(x1, q - .004, z - d) if along else (q - .004, y1, z - d) for q, d in zip(cuts[1:], drop)]
    blocks(m, "bare", lo, hi, "klrftb", tint, .08)


def felt(m, x0, y0, x1, y1, z):
    """Tarred felt close under a deck of boards, where one would look down through its joints and see the inside of a wall. It has two sides."""
    q = np.array([(x0, y0, z - .048), (x1, y0, z - .048), (x1, y1, z - .048), (x0, y1, z - .048)])
    m.quads("bare", [q, q[::-1] - (0, 0, .0015)], tint="#2e2a25")


def rail(m, points, high=1.02, gap=.165, posts=True, stuff="bare", tint=GREY):
    """A rail of square pickets along points, level or climbing, with a post at every corner."""
    p = [np.asarray(q, float) for q in points]
    for a, b in zip(p, p[1:]):
        long = float(np.hypot(*(b - a)[:2]))
        rise, turn = (b[2] - a[2]) / long, np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0]))
        with m.at(*a, turn=turn):
            x = np.arange(gap, long - .08, gap)
            blocks(m, stuff, [(v - .02, -.02, .1 + rise * v) for v in x], [(v + .02, .02, high - .018 + rise * v) for v in x], "klrf", tint, .08)
            for z, t, w in ((high, .05, .13), (.1, .07, .045), (high - .1, .07, .045)):
                beam(m, stuff, (0, 0, z), (long, 0, z + rise * long), w, t, up=(0, 0, 1), bevel=0, cut=3., tint=tint)
    for q in p if posts else ():
        h = m.rnd(.05, .058)                                                                  # where two rails share a corner, no two faces lie in one plane
        box(m, stuff, (q[0] - h, q[1] - h, q[2] - .15), (q[0] + h, q[1] + h, q[2] + high + .02 + 1.5 * h), bevel=.006, tint=tint)


def flight(m, a, b, wide=.95, sides=(1, -1), riser=.204):
    """A straight open stair from its foot a to its head b, with a rail on each of the sides named: 1 is the left hand of one who climbs."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, rise = float(np.hypot(*(b - a)[:2])), b[2] - a[2]
    n = round(rise / riser)
    going, step = long / (n - 1), rise / n
    with m.at(*a, turn=np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0]))):
        for s in (-1, 1):
            beam(m, "bare", (-.05, s * wide / 2, -.08), (long, s * wide / 2, rise - .14), .055, .27, up=(0, 0, 1), bevel=0, cut=3., tint=GREY)
        k = np.arange(1, n)
        blocks(m, "bare", [((v - 1) * going - .02, -wide / 2 + .03, v * step - .045) for v in k], [(v * going + .015, wide / 2 - .03, v * step) for v in k], "klrftb", TREAD, .09)
        for s in sides:
            rail(m, [(.02, s * wide / 2, step * .6), (long, s * wide / 2, rise + .0)], 1.0, posts=True)


# the tower ----------------------------------------------------------------------------------------------------------------

def tower(m, x, y, foot):
    """Four posts, four flights, three landings and a deck from which one sees the reef, and whoever else has seen it."""
    with m.at(x, y):
        top = foot + 4 * STEP
        _frame(m, foot, top)
        boards(m, -2.1, -2.1, 2.1, 2.1, foot), felt(m, -2.04, -2.04, 2.04, 2.04, foot)
        _base_rails(m, foot)
        for k in range(4):
            s, lane = (1, -1)[k % 2], (1, -1)[k % 2] * 1.38
            z = foot + k * STEP
            flight(m, (s * 1.3, lane, z), (-s * 1.3, lane, z + STEP), .95)
            lamps.bulb(m, -s * 1.6, -lane, z + STEP - .25, .04, .12, plain=True) if k in (0, 2) else None
            if k < 3:
                _landing(m, -s, z + STEP)
        _top(m, top)


def _frame(m, foot, top):
    for p in (-1, 1):
        for q in (-1, 1):
            box(m, "bare", (p * 1.98 - .13, q * 1.98 - .13, foot - 2.6), (p * 1.98 + .13, q * 1.98 + .13, top + 1.25), bevel=.014, hide="b", tint=GREY)
            for z in (foot + 3.0, foot + 7.4):                                                        # where the posts were scarfed, and tarred against the rain
                box(m, "dark", (p * 1.98 - .145, q * 1.98 - .145, z), (p * 1.98 + .145, q * 1.98 + .145, z + .75), bevel=.01, tint="#8a5648")
    for k in range(5):
        z = foot + k * STEP - .17
        for s in (-1, 1):
            beam(m, "bare", (-2.05, s * 1.98, z), (2.05, s * 1.98, z), .09, .24, bevel=.008, tint=GREY)
            beam(m, "bare", (s * 1.98, -2.05, z), (s * 1.98, 2.05, z), .09, .24, bevel=.008, tint=GREY)
    for k in (0, 2):
        z0, z1 = foot + k * STEP + .1, foot + (k + 2) * STEP - .3
        for s in (-1, 1):
            beam(m, "bare", (s * 2.1, -1.9, z0), (s * 2.1, 1.9, z1), .05, .17, bevel=.006, tint=GREY), beam(m, "bare", (s * 2.05, 1.9, z0), (s * 2.05, -1.9, z1), .05, .17, bevel=.006, tint=GREY)
            beam(m, "bare", (1.9 * (1 - k), s * 2.1, z0), (1.9 * (k - 1), s * 2.1, z1), .05, .17, bevel=.006, tint=GREY)


def _landing(m, s, z):
    x0, x1 = sorted((s * 1.25, s * 2.08))
    boards(m, x0, -1.86, x1, 1.86, z)
    beam(m, "bare", (s * 1.3, -1.9, z - .13), (s * 1.3, 1.9, z - .13), .07, .18, bevel=0, tint=GREY)
    rail(m, [(s * 1.28, 1.86, z), (s * 1.95, 1.86, z)], posts=False), rail(m, [(s * 1.95, 1.86, z), (s * 1.95, -1.86, z), (s * 1.28, -1.86, z)], posts=False)
    rail(m, [(s * 1.28, -.88, z), (s * 1.28, .88, z)])


def _base_rails(m, z):
    rail(m, [(1.95, 1.98, z), (-1.95, 1.98, z)], posts=False), rail(m, [(-1.95, 1.9, z), (-1.95, -1.98, z), (1.95, -1.98, z)], posts=False)
    rail(m, [(1.95, -1.9, z), (1.95, -1.05, z)], posts=False), rail(m, [(1.95, .28, z), (1.95, 1.9, z)], posts=False)


def _top(m, z):
    """Boards round the hole that the last flight comes up through, a rail, bunting, a spyglass and the flag."""
    boards(m, -2.25, -.86, 2.25, 2.25, z), boards(m, 1.25, -2.25, 2.25, -.86, z), boards(m, -2.25, -2.25, -1.32, -.86, z), boards(m, -1.32, -2.25, 1.25, -1.9, z)
    for x in np.arange(-1.6, 1.7, .8):
        beam(m, "bare", (x, -.8, z - .125), (x, 1.9, z - .125), .05, .155, bevel=0, tint=GREY)
    ring = [(2.02, 2.02, z), (-2.02, 2.02, z), (-2.02, -2.02, z), (2.02, -2.02, z), (2.02, 2.02, z)]
    rail(m, ring, 1.05, posts=False)
    rail(m, [(1.25, -.86, z), (-1.32, -.86, z), (-1.32, -1.9, z)], .95)
    for turn in (0, 90, 180, 270):
        with m.at(0, 0, 0, turn=turn):
            for x in (-1.3, 0, 1.3):
                swag(m, x, 2.13, z + 1.02, .6)
    with m.at(-1.55, 1.55, z):
        signs_more.flag(m, "flag_sol", 1.05, 0, 0, 0, 4.7, mast=True, wind=.4, plain=True)
    household_more.telescope(m, 1.1, 1.2, z, turn=-20)
    lamps.hurricane(m, 0, 1.98, z + 1.08)


def swag(m, x, y, z, r, turn=0., rows=(("#1f3a78", .34), ("#ece7da", .67), ("#b3262c", 1.)), n=12):
    """Half a rosette of pleated cloth, hung by its straight edge: blue, white and red. It faces +y."""
    far, a = np.array([0., *(s for _, s in rows)]), np.linspace(0, np.pi, n + 1)
    wave = np.array([.045 if k % 2 else .0 for k in range(n + 1)])
    p = np.array([[(r * f * np.cos(t), .012 + (w + .03 * np.sin(t)) * f, -r * f * np.sin(t) * .92) for t, w in zip(a, wave)] for f in far])
    with m.at(x, y, z, turn=turn):
        for k, (paint, _) in enumerate(rows):
            m.both("canvas", p[k:k + 2], None, p[k:k + 2][..., [0, 2]], tint=paint)

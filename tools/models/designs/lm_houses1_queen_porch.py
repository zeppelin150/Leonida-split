"""The plan of the Southernmost-ish house and its porches: two floors of them behind pairs of pink columns, and a round one about the foot of the tower.

Lines that go round the house run from its +x side over the front to its -x side, so that what stands out from them stands out into the garden.
"""
import math

import numpy as np

from parts import fittings, roofs
from parts.mouldings import moulding
from shop.outline import circle, clip
from shop.solids import beam, box, floor, lathe, panel, plate, sweep

from .lm_houses1_tin import Dress, gutter_ends, hipline, slope

X0, X1, FRONT, BACK = -7., 5., 1.5, -5.6                       # the walls of the house
FLOOR, UPPER, EAVE = .9, 4.95, 8.3                              # its two floors, and where the main roof starts
LOW, HIGH = 4.5, 3.6                                            # how far out the columns stand on the two floors
TX, TY, TOWER, ROUND = 5.5, 2.6, 1.5, 2.7                      # the middle of the tower, how far its faces are from it, and the columns of the round porch
DOOR, WIDE = -.2, 2.5                                           # the way in, and how wide it is between the columns
SKIRT, PITCH, LIP = 4.05, .62, .38                              # the roof between the floors: its eave, its slope, how far it hangs over

TEAL, CREAM, PINK, PEACH, BUFF = "#93bdb5", "#ebe5d6", "#dfbfb2", "#dfbda8", "#e9d8b3"
RED, OXBLOOD, HAINT, BOARDS = "#98503f", "#74342d", "#c4dfea", "#b5ad9f"
BRICK = "block"                                                 # painted brick: the picture of painted blocks, drawn smaller by fine_brick
TIN = Dress(RED, CREAM, TEAL, CREAM, HAINT, (BRICK, BUFF), step=.29, wide=.4)
REST = (1.1, -1.5, -4.4)                                       # where groups of columns stand in front, besides the two ends


def octagon(r):
    """Eight corners whose sides are r from the middle of the tower. The side that looks 45 k degrees round from +x runs from corner k - 1 to corner k."""
    return circle(r / math.cos(math.pi / 8), 8, TX, TY, first=22.5)


def lower_line(out=0.):
    """The line of the lower columns, or one so much further out."""
    c = octagon(ROUND + out)
    bend = TX - ((ROUND + out) * math.sqrt(2) - (LOW + out - TY))
    return [(X1, c[6][1]), *(tuple(c[k]) for k in (6, 7, 0, 1, 2)), (bend, LOW + out), (X0 + .1 - out, LOW + out), (X0 + .1 - out, FRONT)]


def fine_brick(m, long=.2133, high=.075):
    """Turns the picture of painted blocks, .33 by .133, into one of bricks. Called last: every wall of the house shares it."""
    pile = m.piles[BRICK]
    pile.uv = [uv * (.33 / long, .1333 / high) for uv in pile.uv]


def porches(m):
    floors(m)
    foot(m)
    lower(m)
    skirt_roof(m)
    upper(m)


# floors -------------------------------------------------------------------------------------------------------

def decking(m, outline, z, wide=.105, tint=BOARDS, flip=False, gap=.004):
    """Narrow painted boards along y over a convex outline, cut off at its edges, with dark gaps between them. flip: seen from below, as a ceiling."""
    q = np.asarray(outline, float)
    (x0, y0), (x1, y1) = q.min(0), q.max(0)
    for x in np.arange(x0, x1 - .02, wide):
        far = min(x + wide, x1) - gap
        p = clip(np.array([(x, y0 - 1), (far, y0 - 1), (far, y1 + 1), (x, y1 + 1)]), q)
        if len(p) > 2:
            t = np.array([(0, k, k + 1)[::-1 if flip else 1] for k in range(1, len(p) - 1)])
            high = np.full(len(p), z + m.dice.normal(0, .0012))
            m.put("paint", np.c_[p, high], t, np.repeat([[0, 0, -1. if flip else 1.]], len(p), 0), p[:, ::-1] + m.dice.uniform(0, 5, 2), tint=tint, vary=.05)
    floor(m, "paint", q, z + (.018 if flip else -.018), cut=3., flip=flip, tint="charcoal")


def floors(m):
    """Grey boards below and above, pale blue ones overhead to keep the wasps from building."""
    edge = lower_line(.1)
    bend, ring = edge[6][0], octagon(ROUND + .1)
    half = clip(ring, np.array([(bend, -9), (19, -9), (19, 19), (bend, 19)]))
    straight = [(X0, FRONT), (bend, FRONT), (bend, LOW + .1), (X0, LOW + .1)]
    for outline in (straight, half):
        decking(m, outline, FLOOR)
        decking(m, outline, 3.74, .14, HAINT, True)
    decking(m, [(X0 + .03, FRONT), (4.6, FRONT), (4.6, HIGH + .1), (X0 + .03, HIGH + .1)], UPPER)
    decking(m, [(X0 + .04, FRONT), (4.6, FRONT), (4.6, HIGH + .1), (X0 + .04, HIGH + .1)], 7.74, .14, HAINT, True)
    nose = [(0, -.2), (.02, -.2), (.02, -.045), (.05, -.035), (.05, 0), (0, -.006)]   # its inner edge dips under the boards
    sweep(m, "gloss", nose, [(*p, FLOOR) for p in lower_line(.09)], ring_closed=False, tint=TEAL)
    sweep(m, "gloss", nose, [(4.45, HIGH + .09, UPPER), (X0 + .04, HIGH + .09, UPPER), (X0 + .04, FRONT, UPPER)], ring_closed=False, tint=TEAL)
    for z in (FLOOR, UPPER):                                     # closes the end of the nosing where it stands past the corner of the house
        box(m, "gloss", (X0 - .055, FRONT - .03, z - .21), (X0 + .02, FRONT + .03, z + .005), bevel=.006, tint=TEAL)


def foot(m):
    """Painted brick under the lower floor, with an iron grating in every bay to let the air through."""
    line = lower_line(.03)
    for a, b in zip(line, line[1:]):
        long = math.dist(a, b)
        with m.along(a, b):
            panel(m, BRICK, [(0, -.6), (long, -.6), (long, FLOOR - .19), (0, FLOOR - .19)], tint=CREAM)
            for x in np.arange(1.1, long - .6, 5.) if long > 1.5 else ():
                fittings.vent(m, x, 0, .36, .46, .24, "grille", tint=TEAL)


# what stands on them --------------------------------------------------------------------------------------------

def group(m, x, y, z, top, count=2, turn=0., foot=.98, wide=.25):
    """Slender pink columns on one panelled pedestal: two or three in a row, or four as a corner (count=4 leaves one of them out)."""
    row = count < 4
    spots = [(k - (count - 1) / 2, 0) for k in range(count)] if row else [(-.5, .5), (.5, .5), (-.5, -.5)]
    w, d = (wide * count / 2, wide * .56) if row else (wide, wide)
    with m.at(x, y, z, turn=turn):
        _pedestal(m, w, d, foot, z > 2)
        for a, b in spots:
            column(m, a * wide, b * wide, foot, top - z, seg=10 if z < 2 else 8)
        box(m, "gloss", (-w, -d, top - z - .07), (w, d, top - z + .01), bevel=.008, tint=TEAL)


def _pedestal(m, w, d, foot, high_up):
    """A turquoise block with a base, a cream cap and a cream panel front and back. high_up: one can see it from below."""
    for out, a, b, paint in ((.0, .1, foot - .07, TEAL), (.03, 0, .13, TEAL), (.035, foot - .07, foot, CREAM)):
        box(m, "gloss", (-w - out, -d - out, a), (w + out, d + out, b), bevel=.009, hide="" if high_up or a > .5 else "b", tint=paint)
    for s in (-1, 1):
        box(m, "gloss", (-w + .05, s * d - .012, .2), (w - .05, s * d + .012, foot - .15), bevel=0, hide="f" if s < 0 else "k", tint=CREAM)


def column(m, x, y, z0, z1, r=.068, seg=10):
    """One turned column with a ring at its foot and its neck. 160 triangles."""
    h = z1 - z0 - .07
    lathe(m, "gloss", [(r * 1.4, 0), (r * 1.4, .035), (r * 1.08, .07), (r, .1), (r, h * .4), (r * .82, h - .17), (r * 1.12, h - .145), (r * .84, h - .12), (r * 1.25, h)],
          x, y, z0, seg, limit=46, tint=PINK, vary=.02)


def balusters(m, a, b, z, high=.9, gap=.195, tint=CREAM, lost=(), plain=False):
    """A rail on fat turned balusters from a to b, level at z. lost: which of them are gone. 400 triangles a metre, plain 250 for those nobody can touch."""
    a, b, h = np.array([*a, z]), np.array([*b, z]), high - .2
    for lift, wide, t in ((high - .02, .1, .045), (high - .07, .06, .05), (.095, .07, .055)):
        beam(m, "gloss", a + (0, 0, lift), b + (0, 0, lift), wide, t, bevel=.007, cut=2., end="none", tint=tint, vary=.02)
    shape = [(.03, 0), (.03, h * .1), (.017, h * .16), (.036, h * .36), (.019, h * .7), (.028, h * .78), (.017, h * .84), (.03, h * .9), (.03, h)]
    shape = [shape[k] for k in (0, 2, 3, 4, 5, 8)] if plain else shape
    n = max(1, round(float(np.linalg.norm(b - a)) / gap))
    for k in range(n):
        if k not in lost:
            p = a + (b - a) * (k + .5) / n
            lathe(m, "gloss", shape, p[0], p[1], z + .12, 6, limit=70, tint=tint, vary=.03)


def ball(m, x, y, z, r=.1, seg=9):
    """A ball of white glass with a lamp in it, its middle at z."""
    a = np.radians(np.linspace(-90, 90, 7 if seg < 10 else 9))
    lathe(m, "lamp", [(r * math.cos(t), r * math.sin(t)) for t in a], x, y, z, seg, limit=80, tint="#fff4e2")


def globe(m, x, y, z, drop=.16):
    """A ball of glass on a short brass stem under a ceiling at z. 130 triangles."""
    lathe(m, "brass", [(0, -drop - .02), (.045, -drop - .01), (.04, -drop + .02), (.014, -drop + .04), (.014, -.03), (.06, -.02), (.065, 0)], x, y, z, 9, limit=60, tint="gold")
    ball(m, x, y, z - drop - .1)


def sunburst(m, x, y, z, turn, r=.5):
    """A quarter of a sun in the corner between a column and the beam over it. turn is the way it reaches. 90 triangles."""
    a = np.radians(np.linspace(-90, 0, 11))
    edge = r * np.where(np.arange(11) % 2, 1., .9)
    with m.at(x, y, z, turn=turn):
        plate(m, "gloss", np.concatenate([[(0, 0)], np.stack([edge * np.cos(a), edge * np.sin(a)], -1)]), .04, y=-.02, limit=20, tint=TEAL)
        for t in a[1::2]:
            way = np.array([math.cos(t), 0, math.sin(t)])
            beam(m, "gloss", way * r * .2, way * r * .88, .02, .056, up=(0, -1, 0), bevel=0, taper=2.6, tint=CREAM)


def entablature(m, line, z, high, tint=TEAL):
    """The beam over the columns: a painted band with a bead at its foot and a step at its head."""
    shape = [(-.11, 0), (.11, 0), (.125, .02), (.11, .045), (.11, high * .62), (.135, high * .66), (.135, high * .8), (.11, high * .84), (.11, high), (-.11, high)]
    sweep(m, "gloss", shape, [(*p, z) for p in line], limit=50, cut=2.5, tint=tint)


def lower(m, top=3.62):
    """Ground floor: the straight porch and the one round the tower, open in front of the door."""
    line = lower_line()
    entablature(m, line, top, .56)
    bend, last = line[6], line[7]
    stands = [(line[1], 2, 45), (line[2], 2, 67.5), (line[3], 2, 112.5), (line[4], 2, 157.5), (line[5], 2, 22.5), (bend, 2, 0)]
    stands += [((x, LOW), 2, 0) for x in REST] + [((last[0] + .1, LOW - .12), 4, 0)]
    for (x, y), count, turn in stands:
        group(m, x, y, FLOOR, top, count, turn)
    runs = [(line[k], line[k + 1]) for k in range(1, 6)] + [(bend, (REST[0], LOW)), ((REST[1], LOW), (REST[2], LOW)), ((REST[2], LOW), (last[0], LOW)), (last, line[8])]
    _bays(m, runs, FLOOR, top)
    _bays(m, [((REST[0], LOW), (REST[1], LOW))], FLOOR, top, False)
    balusters(m, line[0], (line[1][0] - .16, line[1][1]), FLOOR)


def _bays(m, runs, z, top, rail=True, lost=()):
    """What is between one group of columns and the next: the balustrade, and a sunburst in each upper corner. The last run with a rail ends at the wall."""
    for k, (a, b) in enumerate(runs):
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = (b - a) / np.linalg.norm(b - a)
        turn = math.degrees(math.atan2(way[1], way[0]))
        last = rail and k == len(runs) - 1
        p, q = a + way * .27, b - way * (0 if last else .27)
        if rail:
            balusters(m, a + way * .18, b - way * (0 if last else .18), z, lost=dict(lost).get(k, ()), plain=z > 2)
        for (x, y), t in ((p, turn), (q, turn + 180)):
            sunburst(m, x, y, top, t, min(.44, math.dist(p, q) * .32))


def upper(m, top=7.42):
    """Upstairs: the same again under the main roof, its first column hard by the tower, one baluster missing and a towel over the rail."""
    entablature(m, [(4.5, HIGH), (X0 + .1, HIGH), (X0 + .1, FRONT)], top, .56)
    stands = [((3.62, HIGH), 2)] + [((x, HIGH), 2) for x in REST] + [((X0 + .2, HIGH - .12), 4)]
    for (x, y), count in stands:
        group(m, x, y, UPPER, top, count, foot=.95)
    at = [3.62, *REST, X0 + .1]
    _bays(m, [((a, HIGH), (b, HIGH)) for a, b in zip(at, at[1:])] + [((X0 + .1, HIGH), (X0 + .1, FRONT))], UPPER, top, lost=((1, (9,)),))


# the roof between ----------------------------------------------------------------------------------------------

def skirt_roof(m):
    """Red tin over the lower porch: a straight run in front, and slopes round the tower that end against its faces and the house."""
    v, t = octagon(ROUND + LIP), octagon(TOWER)
    eave, rise = LOW + LIP, PITCH * (ROUND + LIP - TOWER)
    low = lambda p: (p[0], p[1], SKIRT)
    top = lambda p: (p[0], p[1], SKIRT + rise)
    bend = TX - ((ROUND + LIP) * math.sqrt(2) - (eave - TY))
    deck = HIGH + .06
    valley = (bend + (eave - deck) * math.tan(math.pi / 8), deck, SKIRT + PITCH * (eave - deck))
    beside = TX - (TOWER * math.sqrt(2) - (deck - TY))
    sides = [[(X1, v[6][1], SKIRT), low(v[6]), top(t[6]), (X1, t[6][1], SKIRT + rise)]]
    sides += [[low(v[k - 1]), low(v[k]), top(t[k]), top(t[k - 1])] for k in (7, 0, 1, 2)]
    sides += [[low(v[2]), (bend, eave, SKIRT), valley, (beside, deck, SKIRT + rise), top(t[2])]]
    corner, head = (X0 - .42, eave, SKIRT), (X0 + .01, deck, valley[2])
    front = [(bend, eave, SKIRT), corner, head, valley]
    for p in sides + [front]:
        slope(m, TIN, p)
    for p in sides:
        roofs.fascia(m, p[0], p[1], .17, tint=TEAL)
    _return(m, corner, head, front)
    for k, (a, b) in zip((6, 7, 0, 1, 2), zip(sides, sides[1:])):
        hipline(m, TIN, low(v[k]), top(t[k]), a, b, .08)
    moulding(m, [tuple(p) for p in t], "string", SKIRT + rise - .02, .12, .06, True, stuff="gloss", tint=CREAM, steps=1)


def _return(m, corner, head, front):
    """Where the front slope turns the corner of the house: a steep short one that runs back to the wall, with a white hip between the two."""
    back = FRONT - .02
    side = [corner, (corner[0], back, SKIRT), (head[0], back, head[2]), head]
    slope(m, TIN, side, False)
    roofs.eaves(m, [front[0], *side[:2]], .17, tint=TEAL, gutter=TEAL, closed=False)
    gutter_ends(m, front[0], front[1], TEAL, (0,))
    gutter_ends(m, side[0], side[1], TEAL, (1,))
    hipline(m, TIN, corner, head, front, side, .08)
    floor(m, "paint", [(corner[0], back), (X0 + .1, back), (X0 + .1, LOW), (corner[0], LOW)], SKIRT - .05, cut=3., flip=True, tint=HAINT)
    up, far = PITCH * LIP - .045, LIP / (corner[1] - head[1])                    # where that ceiling ends under the front slope: a board up to it, and the
    fold, edge = corner[0] + far * (head[0] - corner[0]), corner[0] + .005       # corner of this slope seen from below
    with roofs.laid(m, [(edge, corner[1], SKIRT - .045), (edge, LOW, SKIRT - .045), (fold, LOW, SKIRT + up)]) as flat:
        floor(m, "paint", flat, 0, cut=3., flip=True, tint=HAINT)
    with m.along((X0 + .1, LOW), (corner[0], LOW)):
        panel(m, "paint", [(0, SKIRT - .05), (X0 + .1 - edge, SKIRT - .05), (X0 + .1 - fold, SKIRT + up), (0, SKIRT + up)], tint=HAINT)
    with m.along((corner[0], back), (X0 + .1, back)):                            # the small end that looks back along the house
        plate(m, "gloss", [(0, SKIRT - .17), (.43, SKIRT - .17), (.43, head[2] + .022), (0, SKIRT + .035)], .03, tint=TEAL)

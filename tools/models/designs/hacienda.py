"""Hacienda Tapia: three wings round a courtyard, two tall ones in front with an open hall between them.

This file has the walls and the big roofs. hacienda_hall.py has the hall and the front steps, hacienda_court.py the courtyard.
"""
import numpy as np

from parts import mouldings, roofs, roofs_more, stone
from shop.mesh import Model
from shop.order import model
from shop.outline import oblong
from shop.solids import beam, plate, sweep

from .hacienda_court import courtyard
from .hacienda_dressing import dressing
from .hacienda_hall import hall
from .hacienda_plan import BACK, DEEP, EAVE, EDGE, FACE, FAR, HALF, HIGH, INNER, MID, OVER, PALE, RISE, SIDE, WALL, WING, Louvred, outside, railed


@model("cayo_hacienda_01", dirt=.75)
def hacienda(m, n):
    apron(m)
    low_wings(m)
    low_roof(m)
    for s in (-1, 1):
        with m.at(mirror=s < 0):
            tall_wing(m)
    hall(m)
    courtyard(m)
    dressing(m)


# the lower wings ----------------------------------------------------------------------------------------------

def apron(m):
    """The stone the whole house stands on, a metre wider than its walls."""
    ring = [(HALF + 1, BACK - 1, 0), (HALF + 1, EDGE + .6, 0), (-HALF - 1, EDGE + .6, 0), (-HALF - 1, BACK - 1, 0)]
    sweep(m, "stone", [(-1.2, .12), (-1.2, -.4), (0, -.4), (0, .1), (-.02, .12)], ring, closed=True, tint=PALE)


def low_wings(m):
    """Plain walls with two rows of railed windows, over a foot of stone."""
    for a, b, first, gap, count in (((-HALF, INNER), (-HALF, BACK), 3.5, 5., 5), ((HALF, BACK), (HALF, INNER), 3.5, 5., 5), ((-HALF, BACK), (HALF, BACK), 3.2, 4.4, 10)):
        outside(m, a, b, WALL, [(first + gap * k, z, railed()) for k in range(count) for z in (1., 4.6)])
    way = [(-HALF, INNER), (-HALF, BACK), (HALF, BACK), (HALF, INNER)]
    mouldings.moulding(m, way, [(1, 0), (1, .88), (.7, 1), (0, 1)], -.05, .85, .12, tint=PALE, joint=1.9, steps=1)
    mouldings.moulding(m, way, "string", 3.9, .2, .09, tint=PALE)
    mouldings.moulding(m, way, "shelf", WALL - .32, .3, .16, tint=PALE)


def low_roof(m):
    """One roof in a U: hips at the outer corners, valleys at the inner ones."""
    k = RISE / (DEEP / 2)
    low, top = WALL + .1 - OVER * k, WALL + .1 + RISE
    ex, ix, rx = HALF + OVER, SIDE - OVER, HALF - DEEP / 2
    eb, ib, rb = BACK - OVER, BACK + DEEP + OVER, BACK + DEEP / 2
    planes = [[(-ex, INNER, low), (-ex, eb, low), (-rx, rb, top), (-rx, INNER, top)], [(-ex, eb, low), (ex, eb, low), (rx, rb, top), (-rx, rb, top)],
              [(ex, eb, low), (ex, INNER, low), (rx, INNER, top), (rx, rb, top)], [(-ix, ib, low), (-ix, INNER, low), (-rx, INNER, top), (-rx, rb, top)],
              [(ix, ib, low), (-ix, ib, low), (-rx, rb, top), (rx, rb, top)], [(ix, INNER, low), (ix, ib, low), (rx, rb, top), (rx, INNER, top)]]
    for j, p in enumerate(planes):
        FAR.lay(m, p)
        roofs.fascia(m, p[0], p[1], .16, tint=EAVE, **FAR.edge)
        roofs.tails(m, p[0], p[1], k, OVER, gap=.9, wide=.1, high=.13, tint=EAVE, hips=1 if j < 3 else None)          # the first three meet at hips
    with m.at(turn=90):
        for s in (-1, 1):                                            # the eave runs on past the tall wing's corner and shows its end
            roofs.barge(m, (INNER, s * ex, low), (INNER, s * HALF, low + OVER * k), FAR, 1, .16)
    w, b, e, iw, ib_, ie = (roofs.normal(p) for p in planes)
    for c, end, l, r in (((-ex, eb, low), (-rx, rb, top), w, b), ((ex, eb, low), (rx, rb, top), b, e), ((-rx, INNER, top), (-rx, rb, top), w, iw),
                         ((-rx, rb, top), (rx, rb, top), b, ib_), ((rx, rb, top), (rx, INNER, top), e, ie)):
        roofs.cap(m, "claytile", c, end, l, r)
    for s, side in ((-1, iw), (1, ie)):
        roofs_more.valley(m, (s * ix, ib, low), (s * rx, rb, top), *((side, ib_) if s < 0 else (ib_, side)), "claytile")


# the tall wings, drawn for the right-hand one ------------------------------------------------------------------

def tall_wing(m):
    x0, x1 = MID, HALF
    rows = ((1.5, 1.35, 2.7, False), (5.7, 1.2, 1.9, False), (9., 1.15, 1.35, True))
    for a, b, at, lit in (((x1, EDGE), (x0, EDGE), (WING * .27, WING * .73), ((0, 1), (1, 1), (1, 2))), ((x1, INNER), (x1, EDGE), (WING * .25, WING * .75), ((1, 1), (0, 2))),
                          ((x0, EDGE), (x0, FACE), (1.25, 3.75), ((1, 1),))):
        outside(m, a, b, HIGH, [(x, z, Louvred(w, h, plain, open_=(j, k) in lit)) for j, x in enumerate(at) for k, (z, w, h, plain) in enumerate(rows)])
    outside(m, (x0, INNER), (x1, INNER), HIGH, [(2., 5.7, railed(1., 1.7)), (2., 9., Louvred(1., 1.3, True))])
    outside(m, (x0, FACE), (x0, INNER), HIGH, [(2.2, 9., Louvred(1., 1.3, True)), (5.8, 9., Louvred(1., 1.3, True))], z=7.8)          # from just under the hall's roof
    bands(m, x0, x1)
    crown(m, x0, x1)
    corners(m, x0, x1)


def corners(m, x0, x1):
    """Long and short stones up the corners, and the family's arms between the windows in front."""
    rows = ((1., 4.9, .31), (5.14, 8.36, .385), (8.6, HIGH - .5, .47))
    for a, b in (((x1, EDGE), (x0, EDGE)), ((x1, INNER), (x1, EDGE))):
        with m.along(a, b):
            for z0, z1, _ in rows:
                stone.quoins(m, 0, z0, z1, 1, .82, .5, .46, .06, tint=PALE, plain=z0 > 5)          # where each wall starts; they wrap round its corner
    with m.along((x0, EDGE), (x0, FACE)):
        for z0, z1, near in rows:                                     # here the first window stands so close that they end in its frame, near along the wall
            count = round((z1 - z0) / .46)
            for k in range(count):
                at = [z0 + (z1 - z0) * j / count for j in (k, k + 1)]
                stone.quoins(m, 0, *at, 1, near, (.5, .82)[k % 2], .46, .06, tint=PALE, plain=z0 > 5)
    with m.along((x1, EDGE), (x0, EDGE)):
        stone.cartouche(m, WING / 2, 6.72, 1.7, "arms", tint=PALE)


def bands(m, x0, x1):
    """Plinth, string courses and the cornice under the eaves."""
    way = [(x1 - .05, INNER), (x1, INNER), (x1, EDGE), (x0, EDGE), (x0, FACE - .1)]
    ring = [(x1, INNER), (x1, EDGE), (x0, EDGE), (x0, INNER)]
    mouldings.moulding(m, way, [(1, 0), (1, .84), (.8, .86), (.75, .93, "round"), (.4, 1), (0, 1)], -.05, 1.05, .14, tint=PALE, joint=1.8)
    mouldings.moulding(m, way, "string", 4.9, .24, .12, tint=PALE)
    mouldings.moulding(m, ring, "string", 8.36, .24, .12, closed=True, tint=PALE)
    mouldings.moulding(m, ring, "band", HIGH - .5, .08, .05, closed=True, tint=PALE)
    mouldings.frieze(m, ring, "vine", HIGH - .42, HIGH - .12, .015, closed=True, tint=PALE)
    mouldings.moulding(m, ring, "shelf", HIGH - .12, .26, .16, closed=True, tint=PALE)


def crown(m, x0, x1, rise=2.9, over=1.3):
    """A hipped roof with deep eaves on carved brackets."""
    half, k = WING / 2, rise / (WING / 2)
    with m.at((x0 + x1) / 2, (INNER + EDGE) / 2):
        low, top, e = HIGH + .32 - over * k, HIGH + .32 + rise, half + over
        foot = [(e, e, low), (-e, e, low), (-e, -e, low), (e, -e, low)]
        planes = [[foot[j], foot[(j + 1) % 4], (0, 0, top)] for j in range(4)]
        ways = [roofs.normal(p) for p in planes]
        for j, p in enumerate(planes):
            FAR.lay(m, p)
            roofs.fascia(m, p[0], p[1], .16, tint=EAVE, **FAR.edge)
            roofs.cap(m, "claytile", foot[j], (0, 0, top), ways[j - 1], ways[j])
        roofs_more.finial(m, top - .02, "urn", size=1.9, stuff="stone", tint=PALE)
        brackets(m, half, HIGH + .32, k)


TAIL = [(0, -.5), (.1, -.5), (.2, -.43), (.26, -.33), (.4, -.27), (.58, -.3), (.7, -.37), (.84, -.36), (.9, -.28), (.96, -.24), (1.06, -.27), (1.14, -.24), (1.17, -.15), (1.17, -.04), (0, -.04)]    # a carved rafter end: out from the wall, and below the tiles


def brackets(m, half, z, k):
    """Rafter ends as thick as an arm, sawn to a double curve, one at each corner and eleven to a side."""
    kit = Model("bracket", 3)
    outline = np.array(TAIL)
    outline[:, 1] -= outline[:, 0] * k
    with kit.at(turn=-90):
        plate(kit, "varnish", outline, .16, y=-.08, limit=50, tint=EAVE)
    spots = [(-half + .55 + (half * 2 - 1.1) * j / 10, 0, 0) for j in range(11)]
    ring = oblong(half * 2, half * 2)
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        with m.along(a, b, z):
            m.place(kit, [(x + half, *s) for x, *s in spots], vary=.08)
            beam(m, "varnish", (0, 0, -.12), (-1.2, -1.2, -.12 - 1.2 * k), .14, .16, tint=EAVE)

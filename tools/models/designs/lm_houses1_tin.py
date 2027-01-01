"""Roofs of stamped tin shingles with painted hips, gables and dormers that carry teeth along their boards, and a pointed tower roof.

The two timber-age houses wear them. A gable or a dormer is drawn in a wall's own frame: x along with its middle at 0, z up, outside is -y. The slope it
grows out of passes through 0, 0, 0 and rises slope for each metre back.
"""
import math

import numpy as np

from parts import roofs, roofs_more, rooftop, tin, walls
from parts.mouldings import blocks, moulding
from shop.mesh import unit
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, panel, plate


class Dress:
    """What a roof wears: the paint of its shingles, of the caps over hips and ridges, of the boards along its edges, of the teeth under them, and what its
    gables are filled with, as (stuff, paint). lugs puts tin battlements on the ridges."""

    def __init__(self, roof, cap="white", trim="white", teeth="white", under="white", wall=("whitebrick", "peach"), lugs=True, age=.4, step=.26, wide=.34):
        self.roof, self.cap, self.trim, self.teeth, self.under, self.wall = roof, cap, trim, teeth, under, wall
        self.lugs, self.age, self.step, self.wide = lugs, age, step, wide

    def skin(self, m, outline, holes=(), y=0., age=.3):
        """A piece of the wall it is filled with."""
        with m.at(0, y, 0):
            if self.wall[0] == "boards":
                walls.siding(m, outline, holes, self.wall[1], .125, age=age)
            else:
                panel(m, self.wall[0], outline, holes, tint=self.wall[1])


# shingles -----------------------------------------------------------------------------------------------------

def slope(m, dress, corners, under=True):
    """One plane: shingles above, boards below. corners run as for roofs.cover, the eave first."""
    with roofs.laid(m, corners) as flat:
        tin.shingles(m, flat, dress.roof, dress.age, dress.step, dress.wide)
    if under:
        with roofs.laid(m, np.asarray(corners, float) - (0, 0, .045)) as flat:
            floor(m, "paint", flat, 0, cut=2.5, flip=True, tint=dress.under)


def hipline(m, dress, a, b, left, right, wide=.12):
    """The painted cap along a hip or a ridge, between two planes given by their corners."""
    roofs.cap(m, "pressed", a, b, roofs.normal(left), roofs.normal(right), dress.cap, wide)


def battlements(m, a, b, tint, gap=.37, high=.19, lift=.03):
    """Little tin crowns along a ridge from a to b. 36 triangles each."""
    shape = np.array([(-.07, 0), (.07, 0), (.055, .48), (.11, .6), (.11, .88), (.06, 1), (-.06, 1), (-.11, .88), (-.11, .6), (-.055, .48)]) * (1, high)
    a, b = np.asarray(a, float), np.asarray(b, float)
    long = float(np.linalg.norm(b - a))
    with m.along(a, b, a[2] + lift):
        for x in np.linspace(.14, long - .14, max(2, round(long / gap) + 1)):
            plate(m, "gloss", shape + (x, 0), .045, y=-.0225, limit=60, tint=tint, vary=.04)


def hipped(m, dress, lo, hi, z, run, rise):
    """Four slopes from the eaves between the corners lo and hi up to a flat top, run metres further in and rise higher. Gives back that top's corners."""
    c = [(hi[0], hi[1], z), (lo[0], hi[1], z), (lo[0], lo[1], z), (hi[0], lo[1], z)]
    t = [(x - run * np.sign(x - (lo[0] + hi[0]) / 2), y - run * np.sign(y - (lo[1] + hi[1]) / 2), z + rise) for x, y, _ in c]
    planes = [[c[j], c[(j + 1) % 4], t[(j + 1) % 4], t[j]] for j in range(4)]
    for j, p in enumerate(planes):
        slope(m, dress, p, False)
        hipline(m, dress, c[j], t[j], planes[j - 1], p)
    return t


# what hangs on a roof ------------------------------------------------------------------------------------------

def gutter_ends(m, a, b, tint, which=(0, 1)):
    """The plates that close a gutter along the eave from a to b, where it ends in the open. which: the one at a, at b, or both."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = unit(b - a)
    out, shape = unit(np.cross(way, (0, 0, 1.))), np.array([(.014, -.13), (.089, -.13), (.119, -.09), (.124, -.03), (.014, -.03)])
    for end, s in ((a, -1), (b, 1)):
        if (s + 1) // 2 in which:
            p = end + way * s * .001 + shape[:, :1] * out + shape[:, 1:] * (0, 0, 1.)
            fan = [(0, k, k + 1)[::-s] for k in range(1, 4)]
            m.put("seam", p, fan, np.repeat([way * s], 5, 0), shape, tint=tint)


def pipe(m, h, r, slope):
    """A plumbing vent on shingles. The boot of the shared one stands level, so on a steep roof it gets a collar below it, or one would see into it."""
    rooftop.vent(m, h, r, slope, "shingle", "silver")
    lathe(m, "rubber", [(r * 2.32, -.02 - r * 2.3 * math.tan(math.radians(slope))), (r * 2.32, .016), (r, .018)], seg=9, tint=(.5, .5, .5))


# gables -------------------------------------------------------------------------------------------------------

def gable(m, dress, half, rise, front, steep, low=0., over=.34, window=None, sill=.3, board=.2, crown=None):
    """A gable growing out of a slope: its eaves half to each side at low, its ridge rise above them, its boards front metres out and its wall over metres
    behind those. window is an opening for that wall, crown(m) draws something else there. About 2,000 triangles for five metres."""
    top, back = low + rise, lambda z: z / steep
    left = [(-half, back(low), low), (-half, -front, low), (0, -front, top), (0, back(top), top)]
    right = [(half, -front, low), (half, back(low), low), (0, back(top), top), (0, -front, top)]
    main = unit([0, -steep, 1])
    for p, foot in ((left, left[0]), (right, right[1])):
        slope(m, dress, p)
        roofs_more.valley(m, foot, (0, back(top), top), main, roofs.normal(p), "shingle", .11, dress.roof)
    hipline(m, dress, (0, -front - .03, top), (0, back(top), top), left, right)
    if dress.lugs:
        battlements(m, (0, -front + .1, top), (0, back(top) - .2, top), dress.cap)
    for s in (-1, 1):
        _rake(m, dress, (s * half, -front, low), (0, -front, top), s, over, board)
    for p in (left, right):
        roofs.fascia(m, p[0], p[1], board * .7, tint=dress.trim)
    if front > over:          # where it stands out past the eave, a board closes it from below
        floor(m, "gloss", [(.1 - half, over - front), (half - .1, over - front), (half - .1, .04), (.1 - half, .04)], low, flip=True, tint=dress.trim)
    with m.at(0, over - front, 0):
        _pediment(m, dress, half, low, rise, window, sill, crown)


def _rake(m, dress, a, b, side, over, board):
    """The boards up one edge of a gable: the outer one under its strip of tin, and the one on the wall with the teeth."""
    near = np.array([0, -.002 * (side > 0), 0])             # the boards of the two sides cross at the top, where they must not lie in one plane
    a, b = np.asarray(a, float) + near, np.asarray(b, float) + near
    way, drop = unit(b - a), np.array([0, 0, 1.])
    up = unit(drop - way * way[2])
    look = dict(up=up, bevel=.005, cut=1.5, tint=dress.trim, vary=.03)
    beam(m, "gloss", a - up * (board / 2 - .01) - way * .03, b - up * (board / 2 - .01), .045, board, **look)
    beam(m, "gloss", a - up * .01 - way * .04 - (0, .035, 0), b - up * .01 - (0, .035, 0), .04, .05, **look)
    beam(m, "seam", a + up * .026 - way * .05, b + up * .026, .17, .026, up=up, bevel=0, tint=dress.cap)
    inner = np.array([0, over, 0]) - up * .05
    beam(m, "gloss", a + inner - up * .11 + (0, -.02, 0), b + inner - up * .11 + (0, -.02, 0), .045, .2, **look)
    long = float(np.linalg.norm(b - a))
    with m.at(b[0], b[1], b[2], lean=side * math.degrees(math.atan2(b[2] - a[2], abs(a[0] - b[0]))), mirror=side < 0):
        x = np.arange(.16, long - .32, .125)
        blocks(m, "gloss", np.stack([x, 0 * x + over - .1, 0 * x - .2], -1), np.stack([x + .065, 0 * x + over - .04, 0 * x - .125], -1), tint=dress.teeth)


def _pediment(m, dress, half, low, rise, window, sill, crown):
    """What a gable is filled with: the wall, its window, and the moulding across its foot."""
    wide = half - .1
    high = rise * wide / half
    dress.skin(m, [(-wide, low), (wide, low), (0, low + high)], [window.hole(0, low + sill)] if window else ())
    if window:
        with m.at(0, 0, low + sill):
            window.draw(m)
    if crown:
        with m.at(0, 0, low):
            crown(m)
    moulding(m, [(-wide + .1, 0), (wide - .1, 0)], "string", low, .15, .12, stuff="gloss", tint=dress.trim, steps=1, ends=True)


# dormers ------------------------------------------------------------------------------------------------------

def dormer(m, dress, w, h, steep, windows, rise=.8, side=None, crown=None):
    """A window house standing out of a slope under its own gable: w wide, h to its eaves. windows lists (x, z, what); side is the stuff and paint of its
    cheeks, for which the shingles of the roof are usual. About 1,500 triangles and its windows."""
    far, half = h / steep, w / 2
    holes = [u.hole(x, z) for x, z, u in windows]
    panel(m, "gloss", [(-half, -.1), (half, -.1), (half, h), (-half, h)], holes, tint=dress.trim)
    for s in (-1, 1):
        box(m, "gloss", (s * (half - .07) - .08, -.035, 0), (s * (half - .07) + .08, .08, h - .12), bevel=.008, hide="tb", tint=dress.teeth)
    for a, b, tri in (((half, 0), (half, far), [(0, 0), (far, far * steep), (0, h)]), ((-half, far), (-half, 0), [(far, 0), (far, h), (0, far * steep)])):
        with m.along(a, b):
            panel(m, *(side or ("seam", dress.roof))[:1], tri, tint=(side or ("seam", dress.roof))[1])
        beam(m, "seam", (*a, a[1] * steep + .02), (*b, b[1] * steep + .02), .1, .05, up=(0, -steep, 1), bevel=0, tint=dress.cap)
    for x, z, u in windows:
        with m.at(x, 0, z):
            u.draw(m)
    box(m, "gloss", (-half - .07, -.09, -.1), (half + .07, .02, .03), bevel=.01, tint=dress.trim)
    moulding(m, [(-half, far * .3), (-half, 0), (half, 0), (half, far * .3)], "shelf", h - .2, .2, .13, stuff="gloss", tint=dress.trim, steps=1, joint=0)
    x = np.arange(-half - .03, half, .11)
    blocks(m, "gloss", np.stack([x, 0 * x - .064, 0 * x + h - .197], -1), np.stack([x + .055, 0 * x, 0 * x + h - .14], -1), tint=dress.teeth)
    gable(m, dress, half + .24, rise, .3, steep, h, .26, None, board=.15, crown=crown)


def sunrise(m, tint, r=.34, rays=7, z=.13):
    """Half a sun on a small pediment: a disc and its rays."""
    plate(m, "gloss", circle(r * .36, 16)[:9] + (0, z), .03, y=-.03, back=False, limit=50, tint=tint)
    for a in np.radians(np.linspace(0, 180, rays + 2)[1:-1]):
        way = np.array([math.cos(a), 0, math.sin(a)])
        high = r * (.62 + .38 * math.sin(a))
        beam(m, "gloss", way * r * .44 + (0, -.01, z), way * high + (0, -.01, z), .035, .02, up=(0, -1, 0), bevel=0, taper=1.7, hide="b", tint=tint)


# a tower's roof -----------------------------------------------------------------------------------------------

def spire(m, dress, r, rise, over=.42, flare=.5, sides=8, knob="spike"):
    """Eight slopes to a point over a tower whose faces are r from its middle and end at 0, swept out at the foot, with a painted cap down every edge."""
    wide = 1 / math.cos(math.pi / sides)
    ring = lambda far, z: np.c_[circle(far * wide, sides, first=180 / sides), np.full(sides, z)]
    foot, neck, tip = ring(r + over, 0.), ring(r * .74, rise * (.33 - .13 * flare)), (0, 0, rise)
    for j in range(sides):
        k, i = (j + 1) % sides, j - 1
        low, high = [foot[j], foot[k], neck[k], neck[j]], [neck[j], neck[k], tip]
        for p in (low, high):
            slope(m, dress, p, False)
        hipline(m, dress, foot[j], neck[j], [foot[i], foot[j], neck[j], neck[i]], low, .07)
        hipline(m, dress, neck[j], tip, [neck[i], neck[j], tip], high, .07)
    roofs_more.finial(m, rise - .02, knob, dress.cap, 1.25, "gloss")
    return foot

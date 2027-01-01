"""The roof of the Haggerty mansion: white tin shingles on a hill that flattens out towards its eaves, and two clapboard dormers as big as rooms.

A dormer is drawn in a wall's own frame: x along with its middle at 0, z up, outside is -y. The steep part of the roof passes through 0, 0, 0 and rises STEEP
for each metre back; where the eaves are flatter they cover the dormer's foot.
"""
import math

import numpy as np

from parts import roofs, roofs_more, rooftop, walls
from parts.wear import patches
from parts.windows import Window
from shop import letters
from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import grow
from shop.solids import beam, box, floor, plate, sweep

from .lm_houses1_haggerty_porch import AXIS, BACK, BOARDS, EAVE, LINE, OVER, SOFFIT, TIN, WHITE, X0, X1
from .lm_houses1_queen_porch import decking
from .lm_houses1_tin import Dress, gutter_ends, hipline, hipped, pipe, slope

LO, HI = (X0 - OVER, BACK - OVER), (X1 + OVER, LINE + .1 + OVER)       # the eaves
RUN, LIFT, STEEP = 1.25, .55, .84                              # the flat part at the foot, how high it climbs, and the slope above it
BAY, BUMP = (-4.3, -.7), .62                                    # the bay on the +x side: from where to where, and how far it stands out
TILES = Dress(TIN, "#e6e5de", WHITE, WHITE, WHITE, ("boards", BOARDS), lugs=False, age=.35, step=.27, wide=.38)
LAP = .128                                                      # how much of each board shows


def roof(m):
    hill(m)
    eaves(m)
    bay_roof(m)
    front = HI[1] - .87                                         # where the face of the big dormer stands
    with m.at(AXIS, front, EAVE + LIFT - (front - HI[1] + RUN) * STEEP, turn=180):
        dormer(m, 4.7, 1.52, 2.3, 2.88, [(-1.28, .55, pointed(1.3)), (0, .55, pointed(1.85)), (1.28, .55, pointed(1.3))], crown=gable_date)
    face = HI[0] - .3
    with m.at(face, sum(BAY) / 2, EAVE + LIFT - (face - HI[0] + RUN) * STEEP, turn=90):
        dormer(m, 3.2, 2.06, 1.4, 1.92, [(x, .92, pointed(1.2, .7)) for x in (-.95, 0, .95)], out=.42)
    on_top(m)


def pointed(h, w=.82):
    """A sash under a pointed white hood."""
    return Window(w, h, panes=(2, 1), trim=WHITE, hood="peak", room="blind", age=.1, extra=lintel)


def lintel(m, u):
    """Closes the finger's breadth between the head of a casing and the opening behind it, through which one sees into the wall from below, and the crack
    between the leaves of a door and the light over them."""
    a, z = u.w / 2, u.h - .002
    faces = [[(-a, .01, z), (a, .01, z), (a, -.012, z), (-a, -.012, z)]]
    if getattr(u, "transom", 0):
        y, z = u.deep * .55 + .03, u.tall
        faces.append([(-a, y, z - .04), (a, y, z - .04), (a, y, z + .03), (-a, y, z + .03)])
    m.quads("gloss", faces, tint=WHITE)


# slopes -------------------------------------------------------------------------------------------------------

def hill(m):
    """Four gentle slopes at the eaves, four steep ones up to a short ridge, broad white caps over every edge."""
    t = hipped(m, TILES, LO, HI, EAVE, RUN, LIFT)
    half = (HI[1] - LO[1]) / 2 - RUN
    y, top = (HI[1] + LO[1]) / 2, EAVE + LIFT + half * STEEP
    a, b = (HI[0] - RUN - half, y, top), (LO[0] + RUN + half, y, top)
    planes = [[t[0], t[1], b, a], [t[1], t[2], b], [t[2], t[3], a, b], [t[3], t[0], a]]
    for p in planes:
        slope(m, TILES, p, False)
    for k, tip in enumerate((a, b, b, a)):
        hipline(m, TILES, t[k], tip, planes[k - 1], planes[k], .13)
    hipline(m, TILES, a, b, planes[0], planes[2], .15)
    for k in range(4):                                          # a strip where the slope bends, as the tinsmith would fold it
        out = unit(np.cross(np.subtract(t[(k + 1) % 4], t[k]), (0, 0, 1.)))
        beam(m, "seam", np.array(t[k]) + (0, 0, .004), np.array(t[(k + 1) % 4]) + (0, 0, .004), .13, .022, up=(*(out[:2] * .55), 1.), bevel=0, end="none", tint=TIN)
    with roofs.laid(m, [(HI[0], HI[1], EAVE), (LO[0], HI[1], EAVE), (LO[0] + RUN, HI[1] - RUN, EAVE + LIFT), (HI[0] - RUN, HI[1] - RUN, EAVE + LIFT)]) as flat:
        rusty(m, flat, ((2., 1.7), (3.6, 1.1), (10.3, 1.3)))


def rusty(m, flat, spots):
    """Shingles whose paint the salt has eaten, and the spots it goes on from. spots: where along the eave, and how far to each side of it. The lowest course
    has suffered most. They lie on top of the sound ones."""
    (x0, y0), q, tone = flat.min(0), [], []
    for k in range(4):
        low = y0 + k * TILES.step
        for a in np.arange(x0 - TILES.wide * (.5 * (k % 2) + .01), flat[:, 0].max(), TILES.wide):
            much = max(1 - abs(a + TILES.wide / 2 - x) / reach for x, reach in spots) - .3 * k + m.rnd(-.3, .25)
            if much > 0 and a > low - y0 + x0 + .1:
                b, top = a + TILES.wide, low + TILES.step
                q.append([(a, low - .003, .0155), (b, low - .003, .0155), (b, top, .0045), (a, top, .0045)])
                tone.append(light("#dfd5c5") + (light("#b78a66") - light("#dfd5c5")) * min(1.15 * much, 1))
    q = np.array(q)
    m.quads("seam", q, q[..., :2], tint=np.repeat(tone, 4, 0), vary=.05)
    with m.at(0, 0, .018, tip=-90):
        for x, reach in spots:
            patches(m, "rustspots", x - reach * .8, x + reach * .8, .0, .5, .12, tint="#ead9c2", low=.75, cut=.3)


def seamed(m, corners, tint, under=False, gap=.42):
    """Cheap sheet metal for low roofs: one flat plane with its standing seams on it, and boards below if under."""
    with roofs.laid(m, corners) as flat:
        floor(m, "seam", flat, 0, cut=2., tint=tint)
        for x in np.arange(flat[:, 0].min() + gap / 2, flat[:, 0].max(), gap):
            low, top = roofs.upright(flat, x)
            if top - low > .05:
                box(m, "seam", (x - .011, low, 0), (x + .011, top, .034), bevel=0, hide="bf", tint=tint)
        if under:
            floor(m, "paint", flat, -.045, cut=2.5, flip=True, tint=WHITE)


def tent(m, dress, lo, hi, z, pitch, high=.2, cover=None):
    """Four slopes over something small, to a point or a short ridge, its eaves running between the corners lo and hi; the boards along them are high.
    cover(m, corners) lays something else than the shingles of dress."""
    c, mid = np.array([hi, (lo[0], hi[1]), lo, (hi[0], lo[1])], float), np.add(lo, hi) / 2
    half = np.subtract(hi, lo).min() / 2
    foot, tip = np.c_[c, np.full(4, z)], np.c_[c - half * np.sign(c - mid), np.full(4, z + half * pitch)]
    planes = []
    for k in range(4):
        j = (k + 1) % 4
        planes.append([foot[k], foot[j], tip[j]] + ([tip[k]] if math.dist(tip[k], tip[j]) > .01 else []))
        cover(m, planes[k]) if cover else slope(m, dress, planes[k], False)
        roofs.fascia(m, foot[k], foot[j], high, tint=dress.trim)
    for k in range(4):
        hipline(m, dress, foot[k], tip[k], planes[k - 1], planes[k], .09)
    for k in range(2):
        if math.dist(tip[k], tip[k + 1]) > .01:
            hipline(m, dress, tip[k], tip[k + 1], planes[k], planes[k + 2], .1)
    decking(m, c, z - high + .03, .155, dress.under, True)


def eaves(m):
    """A board and a box gutter in one run round the roof and its bay, and white boards below, back to the walls."""
    (x0, y0), (x1, y1) = LO, HI
    b0, b1, far = BAY[0] - .5, BAY[1] + .5, x1 + BUMP
    line = [(x, y, EAVE) for x, y in ((x1, y1), (x0, y1), (x0, y0), (x1, y0), (x1, b0), (far, b0), (far, b1), (x1, b1))]
    sweep(m, "gloss", [(-.014, SOFFIT - EAVE - .02), (.014, SOFFIT - EAVE - .02), (.014, .008), (-.014, .008)], line, closed=True, cut=2.5, tint=WHITE, vary=.02)
    trough = [(.014, -.13), (.089, -.13), (.119, -.09), (.124, -.03), (.114, -.03), (.109, -.085), (.084, -.12), (.014, -.12)]
    sweep(m, "seam", trough, line, closed=True, limit=25, cut=3., tint=WHITE, vary=.02)
    for a, b, c, d in ((x0, LINE - .1, x1, y1), (x0, y0, x1, BACK + .1), (x0, BACK + .1, X0 + .1, LINE - .1), (X1 - .1, BACK + .1, x1, LINE - .1)):
        floor(m, "gloss", [(a, b), (c, b), (c, d), (a, d)], SOFFIT, cut=2.4, flip=True, tint=WHITE)


def bay_roof(m):
    """The eaves step out round the bay: a wide flat slope and a small three-cornered one at each end of it."""
    b0, b1 = BAY[0] - .5, BAY[1] + .5
    x0, x1, z = HI[0], HI[0] + BUMP, EAVE
    inner = [(x0 - RUN, b0 + .7, z + LIFT), (x0 - RUN, b1 - .7, z + LIFT)]
    low, high, near, far = (x1, b0, z), (x1, b1, z), (x0, b0, z), (x0, b1, z)
    planes = [[low, high, inner[1], inner[0]], [high, far, inner[1]], [near, low, inner[0]]]
    for p in planes:
        slope(m, TILES, p, False)
    hipline(m, TILES, low, inner[0], planes[2], planes[0], .11)
    hipline(m, TILES, high, inner[1], planes[0], planes[1], .11)
    floor(m, "gloss", [(x0, b0), (x1, b0), (x1, b1), (x0, b1)], SOFFIT + .002, flip=True, tint=WHITE)


# dormers ------------------------------------------------------------------------------------------------------

def dormer(m, w, low, rise, half, windows, out=.55, crown=None):
    """A clapboard front w wide standing out of the slope, its eaves half to each side at low, its ridge rise above them, its boards out metres before it."""
    top, back, pitch = low + rise, lambda z: z / STEEP, rise / half
    left = [(-half, back(low), low), (-half, -out, low), (0, -out, top), (0, back(top), top)]
    right = [(half, -out, low), (half, back(low), low), (0, back(top), top), (0, -out, top)]
    for p, foot in ((left, left[0]), (right, right[1])):
        slope(m, TILES, p)
        roofs_more.valley(m, foot, (0, back(top), top), unit([0, -STEEP, 1]), roofs.normal(p), "shingle", .11, TIN)
        line = np.add(p[:2], (0, 0, .03))
        roofs.fascia(m, *line, .18, tint=WHITE, gutter=WHITE)
        gutter_ends(m, *line, WHITE, (int(p is left),))
    hipline(m, TILES, (0, -out - .03, top), (0, back(top), top), left, right, .13)
    for s in (-1, 1):
        _verge(m, (s * half, -out, low), (0, -out, top), out)
    h = low + (half - w / 2) * pitch - .05
    _front(m, w, h, top - .05, windows)
    deep, more = back(h), back(LAP)                            # the boards are cut in steps, which have to end below the slope
    for a, b, tri in (((w / 2, 0), (w / 2, deep), [(0, -LAP), (deep + more, h), (0, h)]), ((-w / 2, deep), (-w / 2, 0), [(deep, -LAP), (deep, h), (-more, h)])):
        with m.along(a, b):
            walls.siding(m, tri, (), BOARDS, LAP, age=.2, cut=2.)
            walls.corner(m, tri[0][0], 0, h, .12, .026, WHITE, .2, -1 if tri[0][0] else 1)
    if crown:
        crown(m, top)


def _verge(m, a, b, out):
    """The boards up one edge of a gable: a wide one outside with a strip of tin on it, and one on the wall behind."""
    near = np.array([0, -.002 * (a[0] > b[0]), 0])          # the boards of the two sides cross at the top, where they must not lie in one plane
    a, b = np.asarray(a, float) + near, np.asarray(b, float) + near
    way = unit(b - a)
    up = unit(np.array([0, 0, 1.]) - way * way[2])
    look = dict(up=up, bevel=.005, cut=1.8, tint=WHITE, vary=.02)
    beam(m, "gloss", a - up * .1 - way * .03, b - up * .1, .045, .2, **look)
    beam(m, "gloss", a - up * .02 - way * .04 - (0, .035, 0), b - up * .02 - (0, .035, 0), .035, .07, **look)
    beam(m, "seam", a + up * .026 - way * .05, b + up * .026, .17, .026, up=up, bevel=0, tint=TILES.cap)
    inner = np.array([0, out - .02, 0]) - up * .13
    beam(m, "gloss", a + inner + way * .4, b + inner, .05, .19, **look)


def _front(m, w, h, top, windows):
    """The face of a dormer: boards, corner boards, its windows and a white sill board along its foot."""
    edge = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, top), (-w / 2, h)]
    walls.siding(m, edge, [u.hole(x, z) for x, z, u in windows], BOARDS, LAP, age=.25, cut=1.5)
    for s in (-1, 1):
        walls.corner(m, s * w / 2, 0, h, .14, .03, WHITE, .2, -s)
    for x, z, u in windows:
        with m.at(x, 0, z):
            u.draw(m)


def gable_date(m, top, half=.74, high=.5):
    """A framed triangle of boards in the peak of the front gable, with the year on it."""
    z = top - .5 - high
    tri = np.array([(-half, z), (half, z), (0, z + high)])
    plate(m, "gloss", tri, .05, [grow(tri, -.07)], y=-.06, limit=20, tint=WHITE)
    words = letters.lay("1887", "slab", fit=(.5, .17), fine=.05)
    letters.raised(m, "gloss", [[q + (0, z + .175) for q in word] for word in words], .02, -.022, WHITE, soft=0)


# on top ---------------------------------------------------------------------------------------------------------

def on_top(m):
    """An old brick chimney on the far side, and the little pipes that every kitchen and bathroom sends through a roof."""
    angle = math.degrees(math.atan(STEEP))
    up = lambda far: EAVE + LIFT + (far - RUN) * STEEP          # how high the steep part is, so far in from the eaves
    with m.at(-4.6, -3.1, up(-4.6 - LO[0]), turn=90):
        rooftop.chimney(m, .56, .74, 2.15, angle, "shingle", "cap", "oldbrick")
    for x, y, h, turn in ((3.6, .55, .34, -90), (3.05, .3, .24, -90), (1.4, -4.6, .5, 180), (-.9, -4.2, .36, 180)):
        with m.at(x, y, up(HI[0] - x if turn == -90 else y - LO[1]), turn=turn):
            pipe(m, h, .045, angle)

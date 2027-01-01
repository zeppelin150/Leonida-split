"""The roof of the Millionaire's House: one broad hipped roof of copper that rounds the front corners in a fan and ends in a platform with a rail and a mast.

In front a gable stands on it with a window in three parts; at each side two dormers, behind them two chimneys.
"""
import math

import numpy as np

from parts import roofs, roofs_more, walls
from parts.mouldings import blocks, walk
from parts.wear import stain
from shop.mesh import unit
from shop.solids import beam, box, lathe, rod, sweep

from .lm_houses2_arched import Arched
from .lm_houses2_openings import Light
from .lm_houses2_rich_copper import aged
from .lm_houses2_rich import BACK, COPPER, EAVE, FRONT, HEAD, MID, RX, SOFFIT, TRIM, WHITE, WX
from .lm_houses2_rich_porch import LINE, LOOK, PARTS, baluster, level, newel, ring, run

OVER = 2.7                                                # how far the eaves stand out
DX, DF, DB, DECK = 2.2, 1.2, -2.6, 11.35                  # the platform: half its width, its front and back, where the roof meets it
KF = (DECK - EAVE) / (FRONT + OVER - DF)                  # how steep the roof is in front, at the sides and behind
KS = (DECK - EAVE) / (WX + OVER - DX)
KB = (DECK - EAVE) / (DB - (BACK + RX - WX - OVER))
SHEET = dict(tint=COPPER, age=.149)                       # any older and the sheets would rust, which copper does not


def height(x, y):
    """The height of the roof at x, y, away from its round corners."""
    return EAVE + min((FRONT + OVER - y) * KF, (WX + OVER - abs(x)) * KS, (y - ring(OVER)[0][1]) * KB)


def roof(m):
    slopes(m)
    cornice(m)
    gable(m)
    for y in (1.15, -2.6):                                  # far enough from both hips for their own little roofs to run into this slope, and no other
        for s in (1, -1):
            with m.at(s * 6.75, y, height(6.75, y), turn=90 * s):
                dormer(m, KS)
    platform(m)
    for x, w, d, high, pots in ((3.7, 1.22, .74, 2.8, 3), (-3.7, .96, .66, 2.5, 2)):       # the kitchen's is the stouter one
        with m.at(x, -5.35, height(x, -5.35)):
            chimney(m, KB, w, d, high, pots)


def chimney(m, k, w, d, high, pots):
    """Whitewashed brick: a broad foot for the fires of two rooms, a shoulder on one side, a slimmer shaft, courses that step out, and clay pots, with a
    hundred winters of soot at the top. The roof rises behind it by k. 700 triangles."""
    brick, foot, left, right = "#e6e1d4", high * .4, .03 - w / 2, .03 - w / 2 + w * .72
    box(m, "whitebrick", (-w / 2, -d / 2, -d / 2 * k - .15), (w / 2, d / 2, foot), bevel=.01, hide="bt", tint=brick)
    a = [(x * (w / 2 - .01), y * (d / 2 - .01)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]          # from the inside of the foot's soft edge
    b = [(left, .03 - d / 2), (right, .03 - d / 2), (right, d / 2 - .03), (left, d / 2 - .03)]
    m.quads("whitebrick", [[(*a[j], foot), (*a[j - 3], foot), (*b[j - 3], foot + .3), (*b[j], foot + .3)] for j in range(4)], tint="#cfc8b8")
    for out, z0, z1, tint in ((0, foot + .28, high - .2, brick), (.035, high - .3, high - .2, "#cbc4b6"), (.075, high - .2, high - .09, "#b3ab9d"), (.035, high - .09, high, "#938c80")):
        box(m, "whitebrick", (left - out, .03 - d / 2 - out, z0), (right + out, d / 2 - .03 + out, z1), bevel=.01, hide="bt" if not out else "", tint=tint)
    for p, q in zip(b, b[1:] + b[:1]):
        with m.along(p, q):
            long = math.dist(p, q)
            stain(m, "soot", long / 2, high - .62, long * .96, .8, m.rnd(.55, .85), .004)
    _pots(m, left, right, high, pots)
    _leads(m, k, w, d)
    mid = (left + right) / 2
    rod(m, "iron", (mid, d / 2 - .04, high * .74), (mid, d / 2 + 1.15, (d / 2 + 1.15) * k + .03), .012, 5, end="none", tint="charcoal")


def _pots(m, left, right, high, count):
    """Clay pots bedded in mortar, no two as high, black inside. The last one has a tin hat against the rain."""
    sweep(m, "cement", [(0, 0), (-.1, .07), (-.16, .07)], [(left, -.24, high), (right, -.24, high), (right, .24, high), (left, .24, high)], closed=True, ring_closed=False, tint="#8d877c")
    for k in range(count):
        x, tall = left + (right - left) * (k + .5) / count, m.rnd(.34, .5)
        lathe(m, "stucco", [(.11, .02), (.088, .1), (.078, tall - .07), (.1, tall - .04), (.1, tall), (.072, tall), (.066, tall - .12), (0, tall - .12)], x, 0, high, 10, limit=45, tint=m.pick(("terracotta", "#a9654a", "#8f5a46")))
        if k == count - 1:
            lathe(m, "seam", [(.15, tall + .1), (.12, tall + .14), (0, tall + .21)], x, 0, high, 9, limit=30, tint="#77756f")
            lathe(m, "seam", [(0, tall + .125), (.15, tall + .1)], x, 0, high, 9, limit=30, tint="#4a4844")
            for a in (0, 120, 240):
                c, s = .085 * math.cos(math.radians(a)), .085 * math.sin(math.radians(a))
                rod(m, "iron", (x + c, s, high + tall - .03), (x + c * 1.2, s * 1.2, high + tall + .12), .006, 4, end="none", tint="charcoal")


def _leads(m, k, w, d):
    """Copper turned up against the foot of a chimney, and an apron before and behind."""
    for s in (-1, 1):
        ends = [(s * (w / 2 + .008), y, y * k + .09) for y in (-d / 2 - .1, d / 2 + .1)]
        beam(m, "seam", *ends, .17, .014, up=(s, 0, 0), bevel=0, tint=COPPER)
    for y, deep in ((-d / 2, .26), (d / 2 + .2, .2)):
        with m.at(0, y, y * k, tip=math.degrees(math.atan(k))):
            box(m, "seam", (-w / 2 - .09, -deep, .0), (w / 2 + .09, .02, .044), bevel=.004, hide="b", tint=COPPER)


def slopes(m):
    """Three straight slopes, the two sides, and a fan of narrow ones over each round corner with a fold along every joint."""
    line = level(ring(OVER), EAVE)
    top = [(DX, DF, DECK), (-DX, DF, DECK), (-DX, DB, DECK), (DX, DB, DECK)]
    right, left = line[1:PARTS + 2], line[PARTS + 2:2 * PARTS + 3]
    planes = [[right[-1], left[0], top[1], top[0]], [line[0], right[0], top[0], top[3]], [left[-1], line[-1], top[2], top[1]], [line[-1], line[0], top[3], top[2]]]
    for p, storm in zip(planes, (None, (6.3, 5.6, 1.15), (3.4, 2.2, 1.1), (11.6, 4.3, 1.3))):
        roofs.cover(m, "seam", p, gap=.46, plain=p is planes[3], **SHEET)
        aged(m, p, storm=storm)
    for arc, tip in ((right, top[0]), (left, top[1])):
        for a, b in zip(arc, arc[1:]):
            roofs.cover(m, "seam", [a, b, np.array(tip)], m.pick((COPPER, COPPER, "#688d80", "#82a699")), gap=.9, plain=True, age=.149)
        for a in arc:
            fold(m, a, tip)
    behind, sides = roofs.normal(planes[3]), [roofs.normal(planes[k]) for k in (1, 2)]
    roofs.cap(m, "seam", line[0], top[3], behind, sides[0], COPPER, level=True)
    roofs.cap(m, "seam", line[-1], top[2], sides[1], behind, COPPER, level=True)


def fold(m, a, b, high=.036):
    """A standing seam along the joint of two sheets."""
    a, b = np.array(a, float), np.array(b, float)
    beam(m, "seam", a + (0, 0, high / 2), b + (0, 0, high / 2), .018, high, up=(0, 0, 1), bevel=0, cut=2.6, hide="b", tint=COPPER, vary=.02)


def cornice(m):
    """Under the eaves: a level soffit on blocks, a moulded edge in front of it, and a flat frieze on the walls behind, in one piece with the veranda's beam."""
    line = level(ring(OVER), EAVE)
    crown = [(-.07, SOFFIT - EAVE), (-.02, SOFFIT - EAVE), (-.02, -.2), (.0, -.185), (.0, -.165), (.02, -.12), (.055, -.07), (.07, -.045), (.07, -.006), (-.07, -.006)]
    sweep(m, "gloss", crown, line, closed=True, limit=35, cut=3., **LOOK)
    sweep(m, "seam", [(-.03, -.008), (.09, -.012), (.09, .004), (-.03, .012)], line, closed=True, cut=6., tint=COPPER)
    inner, outer = level(ring(RX - WX), SOFFIT + .004), level(ring(OVER - .04), SOFFIT + .004)
    pairs = list(zip(inner, outer, np.roll(inner, -1, 0), np.roll(outer, -1, 0)))
    m.quads("gloss", [[a, c, d, b] for a, b, c, d in pairs], tint=TRIM)
    way = walk(ring(LINE + .14), closed=True)
    for s in np.arange(.2, way.long - .1, .43):
        with m.at(*way.at(s)[:2], SOFFIT - .1, turn=way.turn(s)):
            blocks(m, "gloss", (-.055, -.3, .02), (.055, .02, .107), "klrb", TRIM)
            blocks(m, "gloss", (-.055, -.22, 0), (.055, .02, .021), "klrb", TRIM)
    board = [(-.015, HEAD - .1), (.03, HEAD - .1), (.03, HEAD + .04), (.045, HEAD + .04), (.07, HEAD + .1), (.045, HEAD + .12), (.045, SOFFIT + .004), (-.015, SOFFIT + .004)]
    sweep(m, "gloss", board, level([(-RX, MID - .03), (-RX, BACK), (RX, BACK), (RX, MID - .03)], 0), limit=35, cut=3., **LOOK)


# the gable ----------------------------------------------------------------------------------------------------------

def gable(m, y=5.3, half=2.35, slope=.5, peak=11.17, over=.3):
    """It stands over the steps: a wall with a window in three parts, a round-headed one between two lower ones, under a moulded gable."""
    foot, top = height(0, y), peak - (half + over) * slope
    reach = lambda z: FRONT + OVER - (z - EAVE) / KF       # where the big roof has climbed to z
    for s in (1, -1):
        e = s * (half + over)
        p = [(e, reach(top), top), (e, y + over, top), (0, y + over, peak), (0, reach(peak), peak)]
        p = p if s > 0 else [p[1], p[0], p[3], p[2]]
        roofs.cover(m, "seam", p, gap=.42, **SHEET)
        main, own = np.array((0, KF, 1.)) / math.hypot(1, KF), roofs.normal(p)
        ends = (e, reach(top), top), (0, reach(peak), peak)
        roofs_more.valley(m, *ends, *((main, own) if s > 0 else (own, main)), "seam", .15, COPPER)
        _cheek(m, s, half, y, foot, top + over * slope - .03, reach)
        _rake(m, s, half, over, y, peak, slope, reach(top))
    roofs.cap(m, "seam", (0, y + over, peak), (0, reach(peak), peak), *(unit(np.array((s * slope, 0, 1.))) for s in (-1, 1)), COPPER)
    _window_wall(m, y, half, foot, peak, slope)


def _window_wall(m, y, half, foot, peak, slope):
    with m.along((half, y), (-half, y), foot):
        mid, high = half, lambda x: peak - foot - .03 - abs(x - half) * slope
        middle = Arched(.92, 1.2, "glow", TRIM, .13, age=.05, fine=True)
        things = [(mid, .24, middle)] + [(mid + s * .96, .24, Light(.5, 1.2, None, "sheer", TRIM, (1, 1), .11, age=.05)) for s in (-1, 1)]
        gaps = [q for x, h, u in things for q in (u.holes(x, h) if hasattr(u, "holes") else [u.hole(x, h)])]
        walls.siding(m, [(0, 0), (2 * half, 0), (2 * half, high(0)), (half, high(half)), (0, high(0))], gaps, WHITE, .115, age=.1, cut=2.4)
        for x, h, u in things:
            with m.at(x, 0, h):
                u.draw(m)
        for x in (0, 2 * half):
            x0, x1 = (-.03, .2) if x == 0 else (x - .2, x + .03)
            box(m, "gloss", (x0, -.05, 0), (x1, .02, high(0) - .03), bevel=.006, hide="fb", **LOOK)
        box(m, "gloss", (.2, -.09, 0), (2 * half - .2, .02, .1), bevel=.01, hide="flr", **LOOK)
        for s in (-1, 1):
            x0, x1 = sorted((mid + s * (half + .2), mid + s * (half - .55)))       # the ledge turns the corner and stops
            box(m, "gloss", (x0, -.24, high(0) - .26), (x1, .0, high(0) - .12), bevel=.012, **LOOK)
            box(m, "seam", (x0 - .01, -.255, high(0) - .122), (x1 + .02, .0, high(0) - .106), bevel=0, tint=COPPER)
            box(m, "gloss", (x0 + .02, -.1, high(0) - .44), (x1 - .02, .0, high(0) - .26), bevel=.01, **LOOK)


def _cheek(m, s, half, y, foot, top, reach):
    """The gable's side wall, which runs back until the roof has risen over it."""
    a, b = (s * half, reach(top)), (s * half, y)
    with m.along(*((a, b) if s > 0 else (b, a)), foot):
        long, high = y - reach(top), top - foot
        shape = [(0, high), (long, 0), (long, high)] if s > 0 else [(0, 0), (long, high), (0, high)]
        walls.siding(m, shape, (), WHITE, .115, age=.1, cut=2.4)
        flashing(m, *shape[:2])


def flashing(m, a, b, wide=.14):
    """Copper turned up a wall that stands on a slope, over the ends of its boards. In the wall's own frame."""
    beam(m, "seam", (a[0], -.03, a[1] + wide * .45), (b[0], -.03, b[1] + wide * .45), wide, .012, up=(0, -1, 0), bevel=0, hide="b", tint=COPPER)


def _rake(m, s, half, over, y, peak, slope, back):
    """The boards along one edge of the gable: a broad one on the wall, a moulded one under the sheets, and the soffit between them."""
    far, top = half + over, peak - (half + over) * slope
    a, b, up = np.array((s * far, y, top)), np.array((0, y, peak)), (s * slope, 0, 1.)
    for out, drop, w, t in ((over - .015, .112, .05, .18), (over + .02, .053, .06, .07), (.03, .18, .05, .2)):
        out += .003 * (s > 0)                               # the two sides cross at the top
        beam(m, "gloss", a + (0, out, -drop), b + (0, out, -drop), w, t, up=up, bevel=.006, cut=2.5, **LOOK)
    q = [(s * far, y, top - .13), (s * far, y + over, top - .13), (0, y + over, peak - .13), (0, y, peak - .13)]
    m.quads("gloss", [q if s < 0 else q[::-1]], tint=TRIM)
    beam(m, "gloss", (s * (far - .02), back - .1, top - .1), (s * (far - .02), y + over - .03, top - .1), .04, .17, bevel=0, **LOOK)
    q = [(s * half, back - .1, top - .13), (s * far, back - .1, top - .13), (s * far, y + .24, top - .13), (s * half, y + .24, top - .13)]
    m.quads("gloss", [q if s < 0 else q[::-1]], tint=TRIM)


# dormers ------------------------------------------------------------------------------------------------------------

def dormer(m, k, w=1.5, high=1.36, over=.24, slope=.52):
    """A window with a hipped roof of its own. Its front looks to -y from 0, 0, 0, where the big roof passes, which climbs k for each metre behind it."""
    h, e = w / 2, w / 2 + over
    low = high - over * slope + .1
    peak = low + e * slope
    window = Light(.84, .98, None, m.pick(("sheer", "blind", "gap")), TRIM, (1, 1), .11, age=.1)
    walls.siding(m, walls.slab(w, high + .06) - (h, 0), [window.hole(0, .2)], WHITE, .115, age=.1, cut=3.)
    with m.at(0, 0, .2):
        window.draw(m)
    for s in (-1, 1):
        x0, x1 = sorted((s * (h + .02), s * (h - .13)))
        box(m, "gloss", (x0, -.035, 0), (x1, .02, high), bevel=.005, hide="fb", **LOOK)
        a, b = (s * h, 0), (s * h, high / k)
        with m.along(*((a, b) if s > 0 else (b, a))):
            shape = [(0, 0), (high / k, high), (0, high)] if s > 0 else [(0, high), (high / k, 0), (high / k, high)]
            walls.siding(m, shape, (), WHITE, .115, age=.1, cut=3.)
            flashing(m, *shape[:2])
    _little_roof(m, k, e, over, low, peak)


def _little_roof(m, k, e, over, low, peak):
    """Three slopes, a soffit under them, and folds where they meet each other and the big roof."""
    tip, far, end = (0, e - over, peak), low / k, (0, peak / k, peak)
    right, left = [(e, -over, low), (e, far, low), end, tip], [(-e, far, low), (-e, -over, low), tip, end]
    ahead = [(-e, -over, low), (e, -over, low), tip]
    for p in (right, left, ahead):
        roofs.cover(m, "seam", np.array(p, float), gap=.42, plain=True, **SHEET)
    ways = {name: roofs.normal(p) for name, p in (("r", right), ("l", left), ("f", ahead))}
    roofs.cap(m, "seam", (e, -over, low), tip, ways["f"], ways["r"], COPPER, .09, level=True)
    roofs.cap(m, "seam", (-e, -over, low), tip, ways["l"], ways["f"], COPPER, .09, level=True)
    roofs.cap(m, "seam", tip, end, ways["l"], ways["r"], COPPER, .09)
    main = unit(np.array((0, -k, 1.)))
    roofs_more.valley(m, (e, far, low), end, ways["r"], main, "seam", .12, COPPER)
    roofs_more.valley(m, (-e, far, low), end, main, ways["l"], "seam", .12, COPPER)
    line = [(-e, far, low), (-e, -over, low), (e, -over, low), (e, far, low)]
    sweep(m, "gloss", [(-.03, -.17), (0, -.17), (0, -.1), (.03, -.05), (.03, -.006), (-.03, -.006)], line, limit=40, cut=4., **LOOK)
    for x0, y0, x1, y1 in ((-e, -over, e, .02), (-e, .02, .01 - e + over, far), (e - over - .01, .02, e, far)):
        m.quads("gloss", [[(x0, y0, low - .15), (x0, y1, low - .15), (x1, y1, low - .15), (x1, y0, low - .15)]], tint=TRIM)


# the platform on top ------------------------------------------------------------------------------------------------

def platform(m, rise=.2):
    """Where wives are said to have looked out for ships: this one was built to be looked at. A moulded kerb, scrubbed boards, a rail, and a mast with a yard."""
    z = DECK + rise
    line = [(DX + .06, DB - .06), (DX + .06, DF + .06), (-DX - .06, DF + .06), (-DX - .06, DB - .06)]
    sweep(m, "gloss", [(-.1, -.3), (0, -.3), (0, rise - .1), (.03, rise - .07), (.05, rise - .03), (.05, rise), (-.1, rise)], level(line, DECK), closed=True, limit=35, cut=3., **LOOK)
    xs = np.linspace(-DX, DX, 33)
    m.quads("dock", [[(a + .004, DB, z - .01), (b - .004, DB, z - .01), (b - .004, DF, z - .01), (a + .004, DF, z - .01)] for a, b in zip(xs, xs[1:])], tint="#c9b594", vary=.07)
    m.quads("dark", [[(-DX, DB, z - .02), (DX, DB, z - .02), (DX, DF, z - .02), (-DX, DF, z - .02)]], tint="umber")
    posts = [(DX, DB), (DX, DF), (-DX, DF), (-DX, DB)]
    for x, y in posts:
        newel(m, x, y, z + .98, .16, z - .02)
    kit = baluster(.65, False)
    for a, b in zip(posts, posts[1:] + posts[:1]):
        way = walk([a, b])
        for p, q in ((.1, way.long / 2 - .05), (way.long / 2 + .05, way.long - .1)):
            run(m, way, p, q, z, kit, .17)
        x, y = way.at(way.long / 2)[:2]
        box(m, "gloss", (x - .05, y - .05, z), (x + .05, y + .05, z + .95), bevel=.006, hide="b", **LOOK)

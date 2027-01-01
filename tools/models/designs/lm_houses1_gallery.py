"""The writer's iron gallery: two floors of it round three sides of the house, on cast posts, under a skirt of ribbed tin.

Everything hangs on the plan below: the walls stand at WX, FRONT and BACK, the gallery reaches OUT beyond them, and its posts stand in LINE.
"""
import functools
import math

import numpy as np

from parts import fittings, roofs
from parts.mouldings import blocks
from parts.wear import patches
from shop.colour import mix
from shop.mesh import Model, unit
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, panel, sweep, tube

from .lm_houses1_tin import gutter_ends

WX, FRONT, BACK, OUT = 5.6, 3., -5.8, 1.9                          # half the house's width, its front and back walls, how deep the gallery is
TERRACE, DECK, HEAD, TIN, MEETS = .55, 4.35, 7.1, 7.24, 8.06       # floors; where the upper posts end; the tin at its edge, and where it meets the wall
X, Y, LINE = WX + OUT, FRONT + OUT, .11                            # the outer edge, and how far inside it the posts stand
ACROSS = (X - LINE, WX, 1.87, -1.87, -WX, LINE - X)                # the posts in front, the viewer's left first
DOWN = (Y - LINE, FRONT, .07, -2.87, BACK + .06)                   # and along each side, from the front back
HOLE = (6.38, -3.2, X - LINE - .06, -.3)                           # where the outside stair comes up through the floor: x0, y0, x1, y1
PITCH, SHEET = .145, .87                                       # the ribs of the tin, and how wide its sheets are: six ribs
IRON, GREEN, PLANK, TIN_GREEN = "#1f2623", "#3c5845", "#3a5644", "#2a3a2f"


def gallery(m):
    """Both floors, the roof over them, the lamps and the fans."""
    posts(m)
    frame_of(m)
    planking(m)
    rails(m)
    tin_roof(m)
    under_it(m)


def round_the_house(by=0.):
    """A line by metres outside the outer edge, from the back on the right round the front to the back on the left."""
    x, y = X + by, Y + by
    return [(x, BACK), (x, y), (-x, y), (-x, BACK)]


# iron ---------------------------------------------------------------------------------------------------------

def posts(m):
    """Slender cast columns, each pair joined by a bolted block where it passes the floor."""
    low, high = _post(DECK - .27 - TERRACE, True), _post(HEAD - DECK, False)
    spots = [(x, Y - LINE) for x in ACROSS] + [(s * (X - LINE), y) for s in (1, -1) for y in DOWN[1:]]
    m.place(low, [(x, y, TERRACE) for x, y in spots], vary=.03)
    m.place(high, [(x, y, DECK) for x, y in spots], vary=.03)


def _post(h, grand):
    """One column h high: a plate on the floor, a fluted foot on the lower ones, collars, and a cup of leaves for a capital."""
    kit, r = Model("post", 5), .048 if grand else .04
    look = dict(tint=IRON)
    box(kit, "iron", (-.105, -.105, 0), (.105, .105, .018), bevel=.003, hide="b" if grand else "", **look)          # at the back the upper ones stand out past the floor
    head = [(r * .84, h - .34), (r * 1.25, h - .335), (r * 1.25, h - .31), (r * .86, h - .305), (r * .95, h - .2), (r * 1.1, h - .12), (r * 1.85, h)]
    foot = [(r * 1.75, .018), (r * 1.75, .05), (r * 1.1, .1)]
    band = [(r, h * .3), (r * 1.35, h * .305), (r * 1.35, h * .318), (r * .95, h * .323)]
    lathe(kit, "iron", foot + band * grand + head, seg=8, limit=55, **look)
    if grand:
        for a in np.arange(8) * math.pi / 4:
            c, s = math.cos(a) * r * .99, math.sin(a) * r * .99
            beam(kit, "iron", (c, s, .13), (c, s, h * .3), .014, .014, up=(c, s, 0), bevel=0, hide="b", end="none", **look)
        box(kit, "iron", (-.1, -.1, h), (.1, .1, h + .275), bevel=.012, **look)
        for z in (h + .07, h + .205):
            blocks(kit, "iron", [(-.05, -.116, z - .016), (-.116, -.05, z - .016), (.1, -.05, z - .016), (-.05, .1, z - .016)],
                   [(.05, -.1, z + .016), (-.1, .05, z + .016), (.116, .05, z + .016), (.05, .116, z + .016)], "klrftb", IRON, 0)
    return kit


CHANNEL = [(0, 0), (.055, 0), (.055, .014), (.014, .014), (.014, .226), (.055, .226), (.055, .24), (0, .24)]


def frame_of(m):
    """What carries the floor: a channel along the edge, beams from the posts to the wall, and joists that run round with the house."""
    look, top = dict(tint=IRON, bevel=0), DECK - .035
    sweep(m, "iron", CHANNEL, [(x, y, top - .24) for x, y in round_the_house(-.05)], caps=True, tint=IRON)
    for s in (1, -1):
        beam(m, "gloss", (s * WX, BACK + .018, top - .07), (s * X, BACK + .018, top - .07), .04, .206, bevel=.004, tint=GREEN)
        beam(m, "iron", (s * WX, FRONT, top - .15), (s * (X - LINE), Y - LINE, top - .15), .07, .12, **look)
        for y in DOWN[1:-1]:
            beam(m, "iron", (s * WX, y, top - .15), (s * (X - LINE), y, top - .15), .07, .12, **look)
    for x in ACROSS[1:-1]:
        beam(m, "iron", (x, FRONT, top - .15), (x, Y - LINE, top - .15), .07, .12, **look)
    for d in np.arange(.28, OUT - .15, .3):
        joist = dict(hide="t", cut=4., **look)
        beam(m, "iron", (WX + d + .017, FRONT + d, top - .05), (-WX - d - .017, FRONT + d, top - .05), .035, .1, **joist)
        beam(m, "iron", (-WX - d, FRONT + d, top - .05), (-WX - d, BACK, top - .05), .035, .1, **joist)
        for y0, y1 in ((BACK, HOLE[1]), (HOLE[3], FRONT + d)) if WX + d > HOLE[0] else ((BACK, FRONT + d),):
            beam(m, "iron", (WX + d, y0, top - .05), (WX + d, y1, top - .05), .035, .1, **joist)
    _studs(m, top - .12)


def _studs(m, z):
    """The round heads of the bolts through the channel."""
    kit = Model("stud", 3)
    with kit.at(tip=90):
        lathe(kit, "iron", [(.05, 0), (.045, .012), (.026, .03), (0, .034)], seg=7, limit=80, tint=IRON)
    at = [(x + (b - x) * t, Y - .05 + .014, z, 180.) for x, b in zip(ACROSS, ACROSS[1:]) if x - b > 2 for t in (.2, .4, .6, .8)]
    at += [(s * (X - .05 + .014), y + (b - y) * t, z, 90. * s) for s in (1, -1) for y, b in zip(DOWN[1:], DOWN[2:]) for t in (.25, .5, .75)]
    m.place(kit, at)


def rails(m):
    """Iron rails from post to post, across both ends and round the stair."""
    for a, b in zip(ACROSS, ACROSS[1:]):
        iron_rail(m, (a - .05, Y - LINE), (b + .05, Y - LINE), DECK)
    for s in (1, -1):
        for a, b in zip(DOWN, DOWN[1:]):
            iron_rail(m, (s * (X - LINE), a - .05), (s * (X - LINE), b + .05), DECK)
        iron_rail(m, (s * (X - LINE - .05), DOWN[-1]), (s * (WX + .03), DOWN[-1]), DECK)
    x0, y0, x1, y1 = HOLE
    iron_rail(m, (x0 - .03, y1), (x0 - .03, y0 - .03), DECK)
    iron_rail(m, (x0 - .03, y0 - .03), (x1, y0 - .03), DECK)


def iron_rail(m, a, b, z, high=.96, period=.37, tint=IRON):
    """A bar bent to and fro between two rails like a row of Vs with round corners, and a little iron flower in every V, upside down and right way up.
    About 410 triangles a metre."""
    long = math.dist(a, b)
    n = max(1, round(long / period))
    p, look = long / n, dict(tint=tint, bevel=0)
    with m.along(a, b, z):
        beam(m, "iron", (0, 0, high), (long, 0, high), .044, .013, cut=3., **look)
        beam(m, "iron", (0, 0, .07), (long, 0, .07), .034, .011, cut=3., **look)
        for x in (.008, long - .008):
            beam(m, "iron", (x, 0, 0), (x, 0, high), .016, .022, up=(0, -1, 0), **look)
        m.place(_wave(round(p, 3), high, tint), [(p * (k + .5), 0, 0) for k in range(n)])
        flower = _flower(tint)
        m.place(flower, [(p * k, 0, .075) for k in range(1, n)])
        with m.at(0, 0, high - .006, lean=180):
            m.place(flower, [(-p * (k + .5), 0, 0) for k in range(n)])


@functools.lru_cache(None)
def _wave(p, high, tint):
    """One bend of the bar, about its lowest point."""
    kit, r, low, top = Model("wave", 4), .048, .076, high - .006
    t = np.radians(np.linspace(0, 90, 3))
    left = np.stack([r * np.sin(t) - p / 2, top - r + r * np.cos(t)], -1)
    foot = np.stack([-r * np.cos(2 * t), low + r - r * np.sin(2 * t)], -1)
    line = np.concatenate([left, foot, left[::-1] * (-1, 1)])
    sweep(kit, "iron", oblong(.012, .022), [(x, 0, z) for x, z in line], up=(0, -1, 0), smooth=True, caps=False, tint=tint)
    return kit


@functools.lru_cache(None)
def _flower(tint):
    """Two curls and a crooked spike, all of them drawn out to a point. Their open ends go into the rail they stand on."""
    kit, look = Model("flower", 4), dict(end="none", tint=tint)
    for s in (-1, 1):
        tube(kit, "iron", [(s * x, 0, z) for x, z in ((.046, 0), (.011, .045), (.04, .096), (.066, .07))], (.008, .0085, .008, 0), 3, **look)
    tube(kit, "iron", [(-.004, 0, 0), (.004, 0, .205)], (.011, 0), 3, **look)
    return kit


# floor --------------------------------------------------------------------------------------------------------

def planking(m):
    """Narrow boards painted green, laid from the wall outwards, and the dark side of them seen from below."""
    x0, y0, x1, y1 = HOLE
    fields = [(-X, FRONT, X, Y, "y", 1), (-X, BACK, -WX, FRONT, "x", 0), (WX, BACK, X, y0, "x", 1), (WX, y1, X, FRONT, "x", 1), (WX, y0, x0, y1, "x", 1)]
    for a, b, c, d, run, end in fields:
        boards(m, a, b, c, d, DECK, run, tint=PLANK, ends=(end,))
        floor(m, "paint", [(a, b), (c, b), (c, d), (a, d)], DECK - .034, flip=True, tint=mix(GREEN, "black", .3))
        m.quads("paint", [[(a, b, DECK - .019), (c, b, DECK - .019), (c, d, DECK - .019), (a, d, DECK - .019)]], tint=mix(GREEN, "black", .6))      # the dark in the grooves
    for p, q in (((X, FRONT), (X, Y)), ((-X, Y), (-X, FRONT))):             # the long edge of the last board at each corner
        with m.along(p, q, DECK):
            panel(m, "paint", [(0, -.034), (Y - FRONT, -.034), (Y - FRONT, -.016), (0, -.016)], tint=PLANK)
    for p, q in (((x0, y1), (x0, y0)), ((x0, y0), (X - .05, y0)), ((X - .05, y1), (x0, y1))):
        beam(m, "gloss", (*p, DECK - .09), (*q, DECK - .09), .03, .17, bevel=.003, tint=GREEN)


def boards(m, x0, y0, x1, y1, z, run="y", wide=.1, tint="white", stuff="paint", worn=.3, ends=(0, 1)):
    """A floor of narrow boards seen from above: rounded edges, no two quite one colour. ends: which of them show, 0 the near one and 1 the far one.
    6 triangles each and 4 more for every end."""
    a0, a1, b0, b1 = (x0, x1, y0, y1) if run == "y" else (y0, y1, x0, x1)
    n = max(1, round((a1 - a0) / wide))
    c, half, soft = a0 + (np.arange(n) + .5) * (a1 - a0) / n, (a1 - a0) / n / 2, .008
    lift = m.dice.normal(0, .0009, n)
    cross = [(-half, -.016), (soft - half, 0), (half - soft, 0), (half, -.016)]
    at = lambda u, v, h: np.stack([c + u, np.full(n, v), z + lift + h] if run == "y" else [np.full(n, v), c - u, z + lift + h], -1)
    strips = [np.stack([at(p, b0, h), at(q, b0, g), at(q, b1, g), at(p, b1, h)], 1) for (p, h), (q, g) in zip(cross, cross[1:])]
    tips = [_tip(at, s, e, [(half, -.037), (half, -.016), (half - soft, 0)]) for s, e in ((-1, b0), (1, b1))]
    tone = m._paint(1, tint, 0, 1)[0, :3] * (1 + m.dice.normal(0, .05, (n, 1))) * np.where(m.dice.random((n, 1)) < worn * .3, 1.14, 1.)
    for q in strips + [tip for k in ends for tip in tips[k]]:
        flat = q.reshape(-1, 3)
        along = flat[:, :2] if run == "x" else flat[:, 1::-1]
        m.quads(stuff, q, along + np.repeat(m.dice.uniform(0, 5, (n, 2)), 4, 0), tint=np.repeat(tone, 4, 0))


def _tip(at, s, e, rim):
    """The sawn ends of such boards at e, which narrow with their rounded edges."""
    return [np.stack([at(s * p, e, h), at(-s * p, e, h), at(-s * q, e, g), at(s * q, e, g)], 1) for (p, h), (q, g) in zip(rim, rim[1:])]


# roof ---------------------------------------------------------------------------------------------------------

def tin_roof(m, over=.13):
    """Ribbed tin on three sides, hipped at the front corners, its edge in a gutter."""
    k = (MEETS - TIN) / (OUT - LINE)
    ex, ey, low = X - LINE + over, Y - LINE + over, TIN - over * k
    b = BACK - .12
    planes = [[(ex, b, low), (ex, ey, low), (WX, FRONT, MEETS), (WX, b, MEETS)], [(ex, ey, low), (-ex, ey, low), (-WX, FRONT, MEETS), (WX, FRONT, MEETS)],
              [(-ex, ey, low), (-ex, b, low), (-WX, b, MEETS), (-WX, FRONT, MEETS)]]
    for p in planes:
        roofs.cover(m, "corrugated", p, TIN_GREEN, stuff="seam", pitch=PITCH, high=.014, sheet=SHEET, ragged=0, age=.1, under=mix(GREEN, "black", .1))
        rust(m, p)
        laps(m, p)
    eave = [(ex, b, low), (ex, ey, low), (-ex, ey, low), (-ex, b, low)]
    roofs.eaves(m, eave, .13, tint=GREEN, gutter=GREEN, closed=False)
    gutter_ends(m, *eave[:2], GREEN, (0,))
    gutter_ends(m, *eave[2:], GREEN, (1,))
    ways = [roofs.normal(p) for p in planes]
    for j, c in ((0, planes[0][1]), (1, planes[1][1])):
        hip(m, np.array(c), np.array(planes[j][2]), ways[j:j + 2])
    for s in (1, -1):          # the boards up the open ends at the back
        beam(m, "gloss", (s * ex, b, low - .045), (s * WX, b, MEETS - .045), .035, .13, tint=GREEN)
    timbers(m, k)


def hip(m, a, b, ways, wide=.15, lift=.033):
    """Covers the line from a up to b where two slopes meet. The shared cap's edges reach down between the ribs, where one would see them from the gallery:
    these end on the crests, and a bent strip below with turned-up edges keeps the daylight out."""
    way, top, dark = unit(b - a), unit(ways[0] + ways[1]), mix(GREEN, "black", .4)
    for n in ways:
        down = np.cross(n, way)
        down = down * np.sign(down @ (n - top * (n @ top)))

        def at(s, h):
            return [c + down * s + (n if s else top) * h for c in (a, b)]
        crown, edge, drop, lip, foot, mid = at(0, lift * 1.25), at(wide, lift), at(wide, lift - .007), at(wide - .04, lift - .002), at(wide - .04, -.012), at(0, -.012)
        for stuff, tint, (p, q), out in (("seam", TIN_GREEN, (crown, edge), n), ("seam", TIN_GREEN, (edge, drop), down), ("paint", dark, (lip, foot), down),
                                         ("paint", dark, (foot, mid), -n), ("seam", TIN_GREEN, ((crown[0], mid[0]), (edge[0], foot[0])), -way)):
            m.quads(stuff, [roofs.facing([p[0], p[1], q[1], q[0]], out)], tint=tint)


def laps(m, corners):
    """The cut edge of every other sheet, which lies a few millimetres over its neighbour: from a flat angle one would look in under it."""
    with roofs.laid(m, corners) as flat:
        for x in np.arange(flat[:, 0].min() + SHEET, flat[:, 0].max() - SHEET / 2, 2 * SHEET):
            low, top = roofs.upright(flat, x)
            edge = [(x - .001, top, .026), (x - .001, low, .026), (x - .001, low, .036), (x - .001, top, .036)]
            m.quads("seam", [edge, edge[::-1]], tint=TIN_GREEN)


def rust(m, corners):
    """Where the salt has come through the paint. The roof's own rust lies between the ribs, and one would see it from the gallery."""
    with roofs.laid(m, corners) as flat, m.at(tip=-90):
        patches(m, "rustspots", flat[3, 0], flat[2, 0], flat[0, 1] + .01, flat[2, 1] - .02, .16, -.032, cut=.55, low=.4)


def timbers(m, k):
    """Green ties from every post to the wall, a rafter over each, one purlin half way, and the beam along the heads of the posts."""
    look, line = dict(tint=GREEN, bevel=.004), (X - LINE, Y - LINE)
    spots = [((x, FRONT), (x, line[1])) for x in ACROSS[1:-1]] + [((s * WX, y), (s * line[0], y)) for s in (1, -1) for y in DOWN[1:]]
    spots += [((s * WX, FRONT), (s * line[0], line[1])) for s in (1, -1)]
    for a, b in spots:
        beam(m, "gloss", (*a, HEAD + .02), (*b, HEAD + .02), .055, .1, **look)
        beam(m, "gloss", (*a, MEETS - .1), (*b, TIN - .1), .05, .09, **look)
    ring = [(line[0], BACK), (line[0], line[1]), (-line[0], line[1]), (-line[0], BACK)]
    half = (OUT - LINE) / 2
    mid = [(WX + half, BACK), (WX + half, FRONT + half), (-WX - half, FRONT + half), (-WX - half, BACK)]
    for way, z, w, t in ((ring, HEAD + .045, .07, .09), (mid, (MEETS + TIN) / 2 - .05, .07, .05)):
        sweep(m, "gloss", oblong(w, t), [(x, y, z) for x, y in way], tint=GREEN, cut=3.)


def under_it(m):
    """Fans with wooden blades over the upper floor, small lamps under both."""
    for x, y in ((3.9, FRONT + .95), (-3.9, FRONT + .95), (-WX - .95, -1.4), (WX + .95, 1.5)):
        fittings.ceiling_fan(m, x, y, (MEETS + TIN) / 2 - .06, drop=.34, r=.66, tint="charcoal", wood="varnish", light=False)
    for x, y in ((4.4, FRONT + 1.), (.6, FRONT + 1.15), (-3.6, FRONT + 1.), (-WX - 1., 1.4), (-WX - 1., -3.2), (WX + .45, 1.2), (WX + .45, -4.4)):
        lathe(m, "iron", [(0, -.085), (.05, -.075), (.062, -.03), (.03, 0), (.03, .05)], x, y, DECK - .15, 9, limit=50, tint="bone")
        lathe(m, "lamp", [(0, -.11), (.035, -.1), (.045, -.075)], x, y, DECK - .15, 8, limit=90)

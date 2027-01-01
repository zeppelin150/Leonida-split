"""The second villa of Islas del Sol: a pink plantation house with galleries on two floors, dressed for a wedding."""
import math

import numpy as np

from parts import arcades, cloth, furniture, planting, plants, roofs_more
from parts.mouldings import blocks
from parts.roofs import Style
from parts.rooms import cell, pane
from parts.walls import reveals
from parts.windows import Window
from shop.mesh import unit
from shop.order import model
from shop.solids import beam, box, floor, lathe, rod, sweep, tube

from .villas_gardens import brick_up, cheeks, planted, trees
from .villas_ground import fig, grow, pool_in, pool_lamps, pot, retaining, rose, stadium
from .villas_shell import EAVE, EDGE, FLOOR, HALF, LOT, SEA, UPPER, Glazed, architrave, block, boarded, downpipe, frames, gather, lantern, lathe_knob, ledge, panelled, row, sides, words
from .villas_things import cake, chair, cooler, drum, gas, meters, ring, spread_cloth, strung, sunbed
from .villas_timber import flight, fret, gallery, garland, laths, pavilion, post, spike, tin

PINK, WHITE, GREEN, TIN, HAINT, BLUSH = "#fbbec2", "#f6f3ec", "#24533f", "#9cc0b2", "#bcdcec", "#f58d9f"
WEDDING = ("glossy 2 vine 1 oleander 1 hibiscus 1", "ti", "fern periwinkle grass")          # green for the most part, with white and pink in it
RIM = .28
OUT = [(6.7, 1.6), (8.65, 1.6), (8.65, 8.1), (9.7, 9.15), (9.7, 10.65), (8.65, 11.7), (7.15, 11.7), (6.1, 10.65), (-6.7, 10.65), (-6.7, 8.4)]    # the front galleries' edge
REAR = [(-6.7, 0.), (-6.7, -2.35), (6.7, -2.35), (6.7, 0.)]                                                                                  # and that of the back ones
SOFFIT, HEAD = 3.3, 6.05                                         # where the beams of the two floors begin


class GrandDoor(Window):
    """A front door of two panelled leaves, glass beside it and over it. 500 triangles."""

    def __init__(self, w=2.3, h=2.75, tint="bottle", trim="white", side=.42):
        super().__init__(w, h, case="band", wide=.16, deep=.16, trim=trim)
        self.tint, self.side = tint, side

    def draw(self, m):
        w, h, s, y, top = self.w / 2, self.h, self.side, self.deep, self.h - .5
        reveals(m, [(-w, 0, w, h)], y + .03, "stucco", self.trim), architrave(m, w, h, self.wide, self.trim, .05)
        pane(m, cell(m, "glow"), -w, 0, w, h, (-w, 0, w, h), y + .025, 1.)
        for a, b in ((-w, s - w), (w - s, w)):
            frames(m, a, 0, b, top, y, self.trim, 1, (2, 4), .5, .05)
        frames(m, -w, top, w, h, y - .005, self.trim, 1, (7, 1), 0., .06)
        m.quads("gloss", [[(s - w, y + .02, 0), (w - s, y + .02, 0), (w - s, y + .02, top), (s - w, y + .02, top)]], tint="#15201a")
        for a, b in ((s - w, 0), (0, w - s)):
            panelled(m, a, b, top, y - .02, self.tint, ((.14, .55), (.68, 1.5), (1.63, 2.1)))
        for x in (-.09, .09):
            lathe_knob(m, x, y - .05, 1.02)


@model("sol_villa_{:02d}", (2,), dirt=.55)
def plantation(m, n):
    """Sugar built it, a hotel nearly pulled it down, and now it is let for weddings: today's guests have not come yet, and the cake already stands under the gallery."""
    retaining(m, "whitebrick", "#efe9df", coping="#e9e2d2", age=.5, piers=6.2, pier="#efe9df", weeps=3.1, rust=True)
    fig(m, LOT[0], LOT[1], [(13.5, -2.9, 3.4, 2.7, .7)]), fig(m, LOT[3], LOT[0], [(2., -3, 4.2, 2.9, .75)])
    _walls(m)
    for z, head in ((FLOOR, SOFFIT), (UPPER, HEAD)):
        _front_gallery(m, z, head), _rear_gallery(m, z, head)
    _decks(m, OUT, ((-6.7, 8.396, 6.35, 10.6), (6.696, 1.65, 8.6, 9.4)), [*OUT[2:8], (6.1, 8.42), (6.42, 8.1)]), _decks(m, REAR, ((-6.65, -2.3, 6.65, .004),))          # a hair into the walls: every board begins 3 mm in
    _roofs(m), _entrance(m), _bay(m), _garden(m), _terrace(m), _feast(m), _service(m)
    gather(m, dark=("gloss", None), varnish=("gloss", None), chips=(None, None))


# the house ---------------------------------------------------------------------------------------------------------------

def _walls(m):
    """Pink clapboard, glass doors behind the galleries, green louvred shutters where there is room for them."""
    ring_ = block(-6.7, 0., 6.7, 8.4)
    front, left, back, right = sides(ring_)
    tall, small = Glazed(1., 2.25, panes=(2, 4), kick=.42, shut=GREEN, trim=WHITE), Glazed(1., 1.6, two=True, panes=(2, 4), shut=GREEN, trim=WHITE)
    plain, pair = Glazed(1., 1.6, two=True, panes=(2, 4), trim=WHITE), Glazed(1.5, 2.28, panes=(2, 4), kick=.42, trim=WHITE)
    across = (1.35, 3.65, 9.75, 12.05)
    boarded(m, *front, [(6.7, FLOOR, GrandDoor(2.3, 2.75, GREEN, WHITE))] + row(across, FLOOR, tall) + row(across, UPPER, tall) + [(6.7, UPPER, pair)], tint=PINK, rise=.2)
    boarded(m, *left, row((1.6, 4.2, 6.8), 4.4, small) + [(7.1, 1.1, plain)], tint=PINK, rise=.2, age=.35)
    boarded(m, *back, row((3.4, 6.7, 10.), (FLOOR, UPPER), pair) + row((1.3, 12.1), (FLOOR + .71, UPPER + .71), small), tint=PINK, rise=.2, age=.3)
    side_door = Glazed(.9, 2.15, leaves=1, panes=(2, 2), kick=1.05, trim=WHITE, sash=GREEN)
    boarded(m, *right, [(.86, FLOOR, side_door), (.86, 4.4, plain)] + row((3.1, 5.9), (FLOOR, UPPER), tall), tint=PINK, rise=.2)
    for x, y in ring_:                                           # a board up each corner, as wide on both sides of it
        (p, q), (r, s) = (sorted((c + .035 * u, c - .16 * u)) for c, u in ((x, math.copysign(1, x)), (y, math.copysign(1, y - 4.2))))
        blocks(m, "gloss", [(p, r, FLOOR)], [(q, s, EAVE)], "klrf", WHITE)
    for (a, b), x in ((left, 8.22), (right, .2)):
        with m.along(a, b):
            downpipe(m, x, FLOOR, EAVE - .1, .03, WHITE, reach=.35)


def _front_gallery(m, z, head):
    """The gallery along the front, its eight-sided corner room, and round to the east side. Upstairs the middle bay has a rail, below it is the way in."""
    low = z == FLOOR
    look = dict(rail="union", frieze="cross" if low else "diamond", tint=WHITE, sawn=1.5)
    gallery(m, OUT[7], OUT[8], z, head, (0, 1.9, 4.15, 8.05, 10.3, 12.72), open_=(2,) if low else (), turned=True, ends=(False, True), **look)
    for k in range(2, 7):
        gallery(m, OUT[k], OUT[k + 1], z, head, (0, math.dist(OUT[k], OUT[k + 1])), turned=True, ends=(True, k == 6), **look)
    gallery(m, OUT[1], OUT[2], z, head, (.07, 2.2, 4.35, 6.5), ends=(True, False), **look)
    for a, b, at in ((OUT[0], OUT[1], (-.065, .03)), (OUT[8], OUT[9], (-.03, .065))):       # from the corner post into the wall
        gallery(m, a, b, z, head, (at[0], math.dist(a, b) + at[1]), ends=(False, False), **look)


def _rear_gallery(m, z, head):
    """The gallery over the pool, a stair running down from it."""
    low = z == FLOOR
    look = dict(rail=None if low else "union", frieze="cross", tint=WHITE, kind="fan", sawn=1.3)
    gallery(m, REAR[1], REAR[2], z, head, (.07, 2.3, 4.5, 6.7, 8.9, 11.1, 13.33), open_=(1,), **look)
    for a, b, at in ((REAR[0], REAR[1], (-.065, .03)), (REAR[2], REAR[3], (-.03, .065))):
        gallery(m, a, b, z, head, (at[0], math.dist(a, b) + at[1]), ends=(False, False), **look)
    if not low:
        fret(m, (-3.32, -2.35), (-2.25, -2.35), UPPER + .1, UPPER + .95, "union", .55, WHITE, cap=.09, ends=True)


def _decks(m, line, rooms, corner=None):
    """The upper floor of a gallery with its beams, the ceilings over both floors, and the boards one walks on below."""
    edge = [(-.07, .2), (-.07, 0), (.07, 0), (.07, .26), (.13, .31), (.13, .39), (-.3, .39)]
    sweep(m, "gloss", edge, [(*p, SOFFIT) for p in line], ring_closed=False, caps="all", cut=3., limit=40, tint=WHITE)
    sweep(m, "gloss", [(-.07, .2), (-.07, 0), (.07, 0), (.07, .2)], [(*p, HEAD) for p in line], ring_closed=False, caps="all", cut=3., limit=40, tint=WHITE)
    sweep(m, "gloss", [(.02, -.25), (.06, -.25), (.06, .034), (-.2, .034)], [(*p, FLOOR) for p in line], ring_closed=False, caps="", cut=3., limit=40, tint=WHITE)
    for x0, y0, x1, y1 in rooms:
        run = "x" if x1 - x0 > y1 - y0 else "y"
        for z, up, paint in ((FLOOR + .02, True, "#8f9d92"), (UPPER, True, "#8f9d92"), (SOFFIT + .14, False, HAINT), (HEAD + .152, False, HAINT)):
            arcades.boarded(m, x0, y0, x1, y1, z, paint, .31, "gloss", run, up)
    if corner:
        for z, up, paint in ((FLOOR + .03, True, "#8f9d92"), (UPPER + .006, True, "#8f9d92"), (SOFFIT + .134, False, HAINT), (HEAD + .146, False, HAINT)):
            floor(m, "gloss", corner, z, cut=1.5, flip=not up, tint=paint)


def _roofs(m):
    """A hipped roof of seamed sheet over the house, lean-to ones over the galleries a little lower, a pointed one on the corner room and a lantern on the ridge."""
    k, over, low = 2.05 / 4.2, .45, 7.32
    x, y0, y1, z = 6.7 + over, -over, 8.4 + over, low - over * k
    c, tops = [(x, y0, z), (x, y1, z), (-x, y1, z), (-x, y0, z)], [(2.5, 4.2, low + 2.05), (-2.5, 4.2, low + 2.05)]
    look = dict(tint=TIN, under=WHITE, over=.6, age=.5)
    for q in ([c[1], c[2], tops[1], tops[0]], [c[3], c[0], tops[0], tops[1]], [c[0], c[1], tops[0]], [c[2], c[3], tops[1]]):
        tin(m, q, **look)
    for a, b in ((c[0], tops[0]), (c[1], tops[0]), (c[2], tops[1]), (c[3], tops[1]), (tops[0], tops[1])):
        _roll(m, a, b)
    hi, lo = 6.98, 6.27
    look["over"] = 3.
    tin(m, [(7.9, 11.05, lo), (-7.05, 11.05, lo), (-7.05, 8.38, hi), (7.9, 8.38, hi)], rakes="r", **look)
    tin(m, [(9.05, 1.25, lo), (9.05, 9.6, lo), (6.68, 9.6, hi), (6.68, 1.25, hi)], rakes="l", **look)
    tin(m, [(-7.05, -2.8, lo), (7.05, -2.8, lo), (7.05, .02, hi), (-7.05, .02, hi)], rakes="lr", **look)
    for a, b, c_ in (((-6.72, 11.2, 6.1), (-6.72, 8.4, 6.1), (-6.72, 8.4, hi)), ((6.7, 1.58, 6.1), (9.2, 1.58, 6.1), (6.7, 1.58, hi)), ((6.72, -2.9, 6.1), (6.72, 0., 6.1), (6.72, 0., hi)), ((-6.72, 0., 6.1), (-6.72, -2.9, 6.1), (-6.72, 0., hi))):
        p = np.array([a, b, c_], float)
        q = p - unit(np.cross(p[1] - p[0], p[2] - p[0])) * .02
        m.put("gloss", p, [[0, 1, 2]], tint=WHITE), m.put("gloss", q, [[0, 2, 1]], tint=WHITE), m.quads("gloss", [[p[0], q[0], q[1], p[1]]], tint=WHITE)
    spike(m, 7.9, 9.9, 8, 2.42, lo + .02, 9.7, TIN, WHITE, 1., 22.5, under=WHITE)
    with m.at(0, 4.2, low + 2.05 - .32):
        roofs_more.cupola(m, .95, .5, WHITE, Style("seam", TIN, open_=False), GREEN)


def _roll(m, a, b, tint=TIN):
    """The rolled sheet over a hip or a ridge. 10 triangles."""
    sweep(m, "steel", [(.1, -.03), (.03, .05), (-.03, .05), (-.1, -.03)], [a, b], ring_closed=False, caps="all", cut=9., tint=tint)


def _entrance(m):
    """Broad steps between two urns, and over the middle bay a gable with a rising sun sawn into it and the name of the house on its beam."""
    brick_up(m, 4.), cheeks(m, 4., long=1.42, stuff="whitebrick", tint="#efe9df", cap=WHITE)
    hi, lo, far, near = 7.72, 6.22, 7.3, 11.35
    tin(m, [(2.5, far, lo), (2.5, near, lo), (0, near, hi), (0, far, hi)], TIN, age=.4, under=WHITE, over=3.)
    tin(m, [(-2.5, near, lo), (-2.5, far, lo), (0, far, hi), (0, near, hi)], TIN, age=.4, under=WHITE, over=3.)
    _roll(m, (0, far, hi), (0, near, hi))
    _sunrise(m, lo, hi)
    for s in (1, -1):
        pot(m, 2.45 * s, 11.35, "white", 1.05, "bowl", .7, .62, "white")
    lantern(m, 0, 9.6, 2.5, 1.3, hung=.75), lantern(m, 7.9, 9.9, 2.5, 1.2, hung=.75)
    lantern(m, 0, 9.5, 5.4, 1.1, hung=.6)
    _garlands(m)
    plants.bougainvillea(m, [(2.1, 10.95, .35), (2.1, 10.95, 2.2), (1.9, 10.95, 3.3), (.5, 11., 3.5), (-1.5, 11., 3.45), (-2.1, 10.95, 2.6)], colour="white", thick=.26, hang=.5, plain=True)


def _sunrise(m, lo, hi):
    """The front of the gable: pink boards, a half sun of sawn rays over them, a hanging fringe, and under it the name."""
    with m.along((2.5, 11.), (-2.5, 11.)):
        m.put("gloss", [(.35, 0, 6.3), (4.65, 0, 6.3), (2.5, 0, 7.6)], [[0, 1, 2]], tint=PINK)
        rays = [(2.5 + .32 * math.cos(a), 6.42 + .32 * math.sin(a), 2.5 + r * math.cos(a), 6.42 + r * math.sin(a)) for a, r in zip(np.radians((8, 32, 61, 90, 119, 148, 172)), (1.6, 1.05, .98, 1.02, .98, 1.05, 1.6))]
        laths(m, rays, -.035, .03, .05, WHITE, back=False)
        ring_ = [(2.5 + .32 * math.cos(a), 6.42 + .32 * math.sin(a)) for a in np.radians(np.linspace(0, 180, 9))]
        laths(m, [(*p, *q) for p, q in zip(ring_, ring_[1:])] + [(.5, 6.39, 4.5, 6.39)], -.04, .04, .06, WHITE, back=False)
        for s in (-1, 1):
            a, b = (2.5 + s * 2.56, -.33, lo - .064), (2.5, -.33, hi - .034)
            beam(m, "gloss", a, b, .035, .2, up=(0, -1, 0), bevel=0, cut=9., tint=WHITE)
            drops = [(2.5 + s * 2.5 * t, lo - .1 + (hi - lo) * (1 - t)) for t in np.linspace(.06, .97, 14)]
            blocks(m, "gloss", [(x - .035, -.335, z - .15) for x, z in drops], [(x + .035, -.315, z) for x, z in drops], "kflrb", WHITE)
        box(m, "gloss", (1.45, -.13, 5.98), (3.55, -.09, 6.24), bevel=.008, hide="", tint=GREEN)
        words(m, "SUGAR APPLE", 2.5, 6.11, .13, "roman", "#f3e3b4", -.136)


def _garlands(m):
    """Flowers on strings from post to post, a double length over the steps, and on round the corner room."""
    for a, b in (((1.95, 10.85), (4.2, 10.85)), ((4.2, 10.85), (6.1, 10.85)), ((-4.2, 10.85), (-1.95, 10.85)), ((-6.5, 10.85), (-4.2, 10.85))):
        garland(m, (*b, 4.62), (*a, 4.62), tint=BLUSH)
    garland(m, (-1.95, 10.85, 4.62), (1.95, 10.85, 4.62), .34, .26, BLUSH)
    for k in range(2, 7):
        p, q = ((7.9 + (x - 7.9) * 1.07, 9.9 + (y - 9.9) * 1.07, 4.62) for x, y in OUT[k:k + 2])
        garland(m, p, q, .2, .18, BLUSH)


def _bay(m):
    """A bay window on the west side with a little tin roof, where the morning room is."""
    line = [(-6.7, 7.), (-7.75, 6.4), (-7.75, 4.4), (-6.7, 3.8)]
    wide, slim = Glazed(1.5, 1.6, panes=(2, 3), trim=WHITE, wide=.09, deep=.09), Glazed(.75, 1.6, leaves=1, panes=(2, 3), trim=WHITE, wide=.09, deep=.09)
    for a, b in zip(line, line[1:]):
        boarded(m, a, b, [(math.dist(a, b) / 2, 1.05, wide if math.dist(a, b) > 1.5 else slim)], z1=3.05, tint=PINK, age=.35)
    ledge(m, line, 2.95, .14, .08, WHITE, "gloss", closed=False)
    eave = [(-6.7, 7.28), (-7.95, 6.52), (-7.95, 4.28), (-6.7, 3.52)]
    left, right = (-6.7, 6.3, 3.62), (-6.7, 4.5, 3.62)
    for k, top in enumerate(((left,), (right, left), (right,))):
        tin(m, [(*eave[k], 3.05), (*eave[k + 1], 3.05), *top], TIN, .36, age=.4, under=WHITE)
    for x, y in line[1:3]:
        rod(m, "gloss", (x, y, FLOOR), (x, y, 2.96), .05, 6, end="none", tint=WHITE)


# the ground ---------------------------------------------------------------------------------------------------------------

def _garden(m):
    """What grows in front of the gallery and along the west side: beds run together, a traveller's palm at the corner, and coconut palms that were here before the house."""
    brick = "#e9c9b6"
    for x0, y0, x1, y1 in ((RIM - HALF, 10.6, HALF - RIM, EDGE - RIM), (RIM - HALF, 0., -6.66, 10.6), (8.6, 1.5, HALF - RIM, 10.6), (6.66, 0., HALF - RIM, 1.5)):
        floor(m, "brickfloor", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], FLOOR - .006, cut=2., tint=brick)
    look = dict(kerb="#ece5d6", rise=.2)
    planted(m, 2.95, 10.85, 6., EDGE - RIM, "yard", .9, "k", **look), planted(m, -6.5, 10.85, -2.95, EDGE - RIM, WEDDING, .9, "k", **look)
    planted(m, RIM - HALF, 7.7, -7.05, EDGE - RIM, WEDDING, 1., **look), planted(m, RIM - HALF, .4, -8.3, 7.1, "shade", 1.1, "l", **look)
    grow(m, ("traveller", -8.4, 9.4, 1.), z=FLOOR + .1)
    trees(m, ("coconut", -9., 2.6, 7.6, 60), ("coconut", 9.1, -7.6, 7.2, -100), ("coconut", -9., -4.9, 6.2, 300), ("frangipani", 8.6, -10.2, 2.9, 0))
    with m.at(0, 0, FLOOR):
        planting.carpet(m, [(9.3, 1.9), (9.7, 1.9), (9.7, 10.4), (9.3, 10.4)], "fern", 1.5, plain=True), planting.carpet(m, [(7.4, -11.6), (9.6, -11.6), (9.6, -9.4)], "periwinkle", plain=True)


def _terrace(m):
    """Red brick, a pool with round ends, a white rail on three sides, sun beds for the two who have paid for all this."""
    pool_in(m, stadium(10.2, 3.8, .5, -8.5), RIM - HALF, SEA + RIM, HALF - RIM, 0., "brickfloor", "#f0cdb8", tint="#f4efe4", band="royal", steps=(5.6, -8.5))
    pool_lamps(m, [(-2.4, -6.62, 180), (2.8, -6.62, 180)]), rose(m, .5, -8.5, 1.15, ("#fbe3e6", "#e0708c"), 10, .5)
    for k, (a, b) in enumerate((((-9.85, 7.4), (-9.85, -11.85)), ((-9.85, -11.85), (9.85, -11.85)), ((9.85, -11.85), (9.85, 1.5)))):
        long = math.dist(a, b)
        at = [*np.linspace(.0, long, round(long / 2.45) + 1)]
        gallery(m, a, b, FLOOR, 1.5, at, None, None, WHITE, w=.15, brackets=0, ends=(True, k == 2))
        p = [tuple(np.add(a, np.subtract(b, a) * t / long)) for t in at]
        for u, v in zip(p, p[1:]):
            fret(m, u, v, FLOOR + .1, FLOOR + .98, "cross", .82, WHITE, cap=.1, wide=.04)
    for x, y, t in ((-8.6, -6.9, 90), (-8.6, -8.2, 90), (-8.6, -10.2, 90)):
        sunbed(m, x, y, -t + m.rnd(-3, 3), "#f3a9ae", WHITE, "white" if y > -7 else None, pillow="white")
    furniture.umbrella(m, -9., -9.2, FLOOR, 1.35, 2.5, "round", ("#f2a0a8", "white"), plain=True), drum(m, -8.5, -9.2)
    ring(m, -2.6, -9.1, .28, .42, .12, "white", "#f58d9f", 20)
    _swan(m, 3.1, -7.9, .29)


def _swan(m, x, y, z):
    """The neck, the head and the wings of a blown-up swan on a swimming ring: the bridesmaids' idea. 300 triangles."""
    ring(m, x, y, z, .5, .17, "white", "white")
    with m.at(x, y, z, turn=-50):
        tube(m, "gloss", [(0, .5, .05), (0, .64, .33), (0, .5, .64), (0, .5, .84), (0, .66, .95), (0, .8, .88)], .075, 7, tint="white")
        beam(m, "gloss", (0, .8, .9), (0, .97, .78), .065, .06, bevel=0, tint="#e8822e"), beam(m, "gloss", (0, .77, .93), (0, .82, .89), .09, .07, bevel=0, tint="#2b2626")
        for s in (-1, 1):
            with m.at(s * .53, -.16, .17, tip=-20, size=np.array([.32, 2.1, 1.])):
                lathe(m, "gloss", [(0, -.17), (.13, -.13), (.19, 0), (.14, .16), (0, .22)], 0, 0, 0, 8, limit=70, tint="white")


def _feast(m):
    """White chairs in rows before the pavilion, a strip of cloth between them, the long table and the cake, and bulbs strung from the house to the pavilion."""
    pavilion(m, 7.7, -4.4, 1.75, FLOOR, 2.5, 8, TIN, WHITE, open_=(3,), turn=22.5, floor_tint="#e9e4d8")
    cloth.sheet(m, [[(x, -4.05, FLOOR + .006) for x in np.linspace(-1.2, 5.9, 7)], [(x, -4.75, FLOOR + .006) for x in np.linspace(-1.2, 5.9, 7)]], "plain", "white")
    for x in (4.6, 3.6, 2.6, 1.6):
        for y in (-5.75, -5.2, -3.6, -3.05):
            chair(m, x + m.rnd(-.05, .05), y, -90 + m.rnd(-4, 4), WHITE)
    for y in (-5., -3.8):
        pot(m, 5.45, y, "white", .6, "bowl", .34, .5, "white")
    spread_cloth(m, 3.4, -1.15, 3., .85, FLOOR), cake(m, 2.6, -1.15, FLOOR + .76, trim="#f2a0a8")
    for k in range(5):
        drum_glass = (3.5 + .22 * k, -1.15 + .1 * (k % 2))
        box(m, "gloss", (drum_glass[0] - .03, drum_glass[1] - .03, FLOOR + .755), (drum_glass[0] + .03, drum_glass[1] + .03, FLOOR + .93), bevel=0, hide="b", tint="#e8dfae")
    flight(m, (-9.2, -3.5), (-4.45, -3.5), FLOOR, UPPER, 1.1, WHITE, tread_tint="#8f9d92", tread="gloss")
    box(m, "gloss", (-4.48, -3.49, UPPER - .16), (-3.3, -2.3, UPPER - .003), bevel=0, cut=3., tint="#8f9d92")
    for x in (-4.42, -3.36):
        post(m, x, -3.42, FLOOR, UPPER - .16, .13, WHITE)
    fret(m, (-4.42, -3.45), (-3.28, -3.45), UPPER + .1, UPPER + .95, "union", .55, WHITE, cap=.09, ends=True), fret(m, (-3.3, -3.47), (-3.3, -2.38), UPPER + .1, UPPER + .95, "union", .52, WHITE, cap=.09, ends=True)
    strung(m, [(2.2, -2.4, 3.55), (7.7 - 1.7, -3.7, 3.1)]), strung(m, [(6.6, -2.4, 3.55), (7., -2.8, 3.1)]), strung(m, [(-2.2, -2.4, 3.55), (-.6, -6., 3.3), (6.1, -5.2, 3.1)])
    post(m, -.6, -6., FLOOR, 3.4, .08, WHITE)
    for x in (-2.2, 2.2):
        lantern(m, x, -1.2, 2.55, 1., hung=.7)


def _service(m):
    """Behind the corner room on the east side: the coolers, the gas and the meter, and a screen before them that leaves the way to the kitchen door free."""
    cooler(m, 8.55, .5), cooler(m, 8.55, -.6), gas(m, 8.3, 1.27, 2)
    with m.along((6.7, 0), (6.7, 8.4)):
        meters(m, 1.5, 1.3, 3.2)
    for a, b in (((9.1, -1.3), (9.1, 1.5)), ((7.9, -1.3), (9.1, -1.3))):
        fret(m, a, b, FLOOR, FLOOR + 1.35, "cross", .28, GREEN, .07, .03, ends=True)

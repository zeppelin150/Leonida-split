"""Two iron lighthouses on the reefs, each of which stands at two places in the sea.

The first is a red pyramid of eight sides round a white stair tube, with the keeper's eight-sided house; nobody has kept it since 1963 but a lobsterman whose
licence has run out, and the cormorants. The second is white, square and broad in the beam, with slats across its upper storeys to be seen by day; somebody began
to scrape it, and an osprey has built on the corner of its deck.

The sea stands between -.4 and .5 at the first and between .8 and 1.8 at the second, so their tide bands are broad and the second one's landing lies higher.
"""
import math

import numpy as np

from parts import bends, docks, fittings, porch_more, steel, wear
from shop.letters import flat, lay, moved
from shop.order import model
from shop.solids import beam, box, lathe, rod

from .reef_lights_birds import along, cormorant, fouled
from .reef_lights_house import eight_sided, mansard
from .reef_lights_iron import DECK, LOW, OCTAGON, SQUARE, TOP, Plan, brackets, gallery, growing, lantern, legs, rings, rusting, screws, solar, ties
from .reef_lights_things import daymark, nest, poacher, privy, scaffold, tanks

RED, WHITE, INK = "#a8473a", "#dedad0", "#2b2f31"


def polygon(ways, r):
    return [tuple(w * r) for w in np.array(ways, float)]


@model("cayo_reef_light_01", ground=None, tide=None, dirt=.9)
def overseas(m, n):
    plan = Plan(OCTAGON, [(-9, 8), (9, 5.76), (TOP, 1.7)])
    low, high = [LOW, -1.3, 1.7, 5.2, 9.], [9., 13.1, 17.2, 21.3, 25.4, 29.5, TOP]
    with rusting(m, .46, 4.5, joints=low + high):
        legs(m, plan, low, RED, (.2, .18))
        legs(m, plan, high, RED, (.15, .1), 2.1)
        rings(m, plan, low[2:4], RED, .08)
        rings(m, plan, high[1:-1], RED, .07, lambda z: float(np.interp(z, (13.9, TOP), (.9, .8))))
        ties(m, plan, low[2:], RED, .024, {(0, 2)})
        ties(m, plan, high, RED, .019, {(0, 1), (0, 5), (1, 5)})          # none across the two doors
        platform(m, plan, polygon(OCTAGON, 6.8), RED)
        gallery(m, polygon(OCTAGON, 2.6), RED)
        brackets(m, plan, .8, 2.45, RED, first=22.5)
        lantern(m, INK, "#8d3024")
    screws(m, plan, -1.35)
    growing(m, plan, .05, 1.1, .2)
    with rusting(m, .3, size=.6):
        stair_tube(m, [(13.9, .9), (TOP + .1, .8)], WHITE, [(180, 16.2), (180, 20.4), (180, 24.6), (180, 28.8), (0, 18.3), (0, 26.7)], high)
    eight_sided(m, WHITE, RED)
    rail(m, polygon(OCTAGON, 6.66), RED)
    landing(m, .8, 6.28, .05)
    privy(m, 6.28)
    tanks(m, RED)
    poacher(m)
    crane(m, -4.9, 4.45, 130, RED)
    solar(m, -1.55, 5.3, DECK, 0, cols=2)
    notice(m, -1, 6.34)
    birds(m, polygon(OCTAGON, 6.66), [1, 2], 2.5)


@model("cayo_reef_light_02", ground=None, tide=None, dirt=1.)
def sandy(m, n):
    plan = Plan(SQUARE, [(-9, 6.5), (9, 5.6), (TOP, 1.25)])
    low, high = [LOW, -1.3, 2.9, 9.], [9., 15.4, 20.6, 25.2, 29.4, TOP]
    with rusting(m, .5, 7., joints=low + high):
        legs(m, plan, low, WHITE, (.24, .2))
        legs(m, plan, high, WHITE, (.17, .1), 1.8)
        rings(m, plan, low[2:3], WHITE, .1)
        rings(m, plan, high[1:-1], WHITE, .08, lambda z: float(np.interp(z, (15., TOP), (1.02, .9))))
        ties(m, plan, low[1:], WHITE, .028, {(0, 3)})
        ties(m, plan, high[:3], WHITE, .022, {(1, 0)})
        platform(m, plan, polygon([(1, 1), (-1, 1), (-1, -1), (1, -1)], 6.5), WHITE)
        gallery(m, polygon([(1, 1), (-1, 1), (-1, -1), (1, -1)], 2.05), WHITE, bars=2)
        brackets(m, plan, .9, 2.0, WHITE, n=4)
        brackets(m, plan, .9, 2.8, WHITE, n=4, first=45)
        lantern(m, INK, INK, r=1.32, seg=14, pointed=False)
        daymark(m, plan, 20.8, 29.2, "#a5493a")
        stair_tube(m, [(15.0, 1.02), (TOP + .1, .9)], WHITE, [(180, 17.), (0, 17.), (90, 31.), (270, 31.)], high)
    screws(m, plan, -1.35)
    growing(m, plan, 1.35, 1.25, .24)
    mansard(m, "#a9bdb4", "#8a4a38")
    rail(m, polygon([(1, 1), (-1, 1), (-1, -1), (1, -1)], 6.36), WHITE)
    landing(m, 2.5, 6.45, 1.3)
    nest(m, 6.1, 6.1)
    scaffold(m, plan)
    solar(m, 5.3, -2.6, DECK, 90, cols=2)
    notice(m, 1, 6.42)
    birds(m, polygon([(1, 1), (-1, 1), (-1, -1), (1, -1)], 6.36), [1], 1.95)


# the deck -----------------------------------------------------------------------------------------------------

def platform(m, plan, outline, tint):
    """Boards on iron beams that run out from the middle; one looks up at them from the boat. A lone pile carries the stair."""
    porch_more.decking(m, outline, DECK, wide=.2, tint="#cbc4b4", rim=.0, long=4.2, vary=.1)
    q = np.array(outline)
    for a, b in zip(q, np.roll(q, -1, 0)):
        with m.along(a, b):
            long = math.dist(a, b)
            steel.bar(m, (0, .03, DECK - .126), (long, .03, DECK - .126), "u", .24, roll=180, end="none", tint=tint)
    n = len(plan.ways)
    for k in range(n):
        p, far = plan.at(k, 9.), plan.ways[k] / np.linalg.norm(plan.ways[k])
        reach = {True: 6.72, False: 9.1 if k % 2 == 0 else 6.45}[n == 8 and abs(plan.ways[0][0]) < 1]
        steel.bar(m, (*far * .2, DECK - .19), (*far * reach, DECK - .19), "i", .26, tint=tint, end="none")
        q2 = plan.at(k + 1, 9.)
        steel.bar(m, (*p[:2], DECK - .42), (*q2[:2], DECK - .42), "i", .22, tint=tint, end="none")
        for t in (.36, .68):
            a, b = plan.ways[k] * t, plan.ways[(k + 1) % n] * t
            steel.bar(m, (*a * plan.far(9.), DECK - .13), (*b * plan.far(9.), DECK - .13), "i", .14, tint=tint, end="none")
    rod(m, "steel", (0, 0, LOW), (0, 0, DECK - .08), .26, 10, 1.2, "none", tint=tint)
    docks.growth(m, 0, 0, .26, .6, 1.3)


def rail(m, outline, tint):
    """Pipes on posts right round, with a gap at the head of the ladder, which is at the back."""
    q = [(x, y, DECK) for x, y in outline]
    back = min(q, key=lambda p: (round(p[1], 4), -p[0]))
    k = q.index(back)
    y = back[1]
    with rusting(m, .45, size=.5):
        steel.guard(m, [(.36, y, DECK), *q[k:], *q[:k], (-.36, y, DECK)], 1.08, 3, 1.6, .024, tint, .12, False)


def stair_tube(m, profile, tint, windows, collars):
    """Plates riveted round the winding stair, band over band, with a small window where the stair passes. collars: heights where the struts hold it."""
    holes = [(turn, z, .34, .62) for turn, z in windows]
    bends.shaft(m, profile, holes, stuff="steel", tint=tint, deep=.1, cols=20, cut=1.1, jamb="#8a857a")
    zs, rs = np.array(profile).T
    for z in np.arange(zs[0] + 1.3, zs[1], 2.05):
        if all(abs(z - w - .3) > .5 for _, w in windows) and all(abs(z - c) > .3 for c in collars):
            r = float(np.interp(z, zs, rs))
            lathe(m, "steel", [(r, z - .07), (r + .016, z - .07), (r + .016, z + .07), (r, z + .07)], seg=20, limit=40, tint=tint)
    for turn, z in windows:
        r = float(np.interp(z, zs, rs))
        with m.at(0, 0, z, turn=turn):
            m.quads("glass", [[(-.2, -r + .1, 0), (.2, -r + .1, 0), (.2, -r + .1, .62), (-.2, -r + .1, .62)]], tint="#2b3a3c")
            m.quads("dark", [[(-.3, -r + .14, -.1), (.3, -r + .14, -.1), (.3, -r + .14, .7), (-.3, -r + .14, .7)]], tint="#222422")
            wear.stain(m, "rustrun", 0, -.02, .42, 1.5, .62, y=-r * math.cos(.2) - .012)
            box(m, "steel", (-.23, -r - .05, -.06), (.23, -r + .06, .008), bevel=0, tint=tint)
    bends.girdle(m, profile, "streaks", TOP - .1, 3., .7, cols=20)


def landing(m, z, edge, water):
    """Where a boat ties up at the back: planks on two pairs of piles, tyres against the swell, and the long way up inside hoops."""
    y0, y1 = -11., -edge + .35
    docks.planks(m, -.62, y0, .62, y1, z, joists=2, age=.9)
    for y in (-10.6, -8.5):
        for s in (-1, 1):
            docks.pile(m, s * .72, y, -5, z + (1.1 if y < -10 else .1), .11, "timber", water, plain=True)
        beam(m, "dock", (-.9, y + .13, z - .2), (.9, y + .13, z - .2), .09, .2, tint="#8d8678")
    for s in (-1, 1):
        fittings.rope(m, fittings.hang((s * .72, -10.6, z + .95), (s * .55, y1 - .1, z + 1.0), .22, 9), .016, 5)
        with m.at(s * .9, -9.6, z - .35, lean=90):
            lathe(m, "rubber", [(.17, -.09), (.3, -.1), (.34, 0), (.3, .1), (.17, .09), (.2, 0), (.17, -.09)], seg=12, limit=60, tint="#232324")
        rod(m, "iron", (s * .78, -9.6, z + .0), (s * .9, -9.6, z - .05), .012, 4, tint="#5a3424")
    with rusting(m, .5, z + 2, size=.4), m.at(0, -edge - .02, z):
        steel.caged(m, DECK - z, .46, .2, 2.3, 1.08, tint="#c7a33a", gap=.3, plain=False, tie=2.3)
    for s in (-1, 1):
        beam(m, "steel", (s * .23, -edge + .03, z - .3), (s * .23, -edge + .03, DECK - .1), .08, .09, (0, 1, 0), 0, 2.5, tint="#8c5a40")


def crane(m, x, y, turn, tint):
    """The davit that took stores and the keeper's boat up. Its hook swings free."""
    with m.at(x, y, DECK, turn=turn), rusting(m, .55, size=.4):
        lathe(m, "steel", [(0, .004), (.24, .004), (.24, .05), (.1, .1), (.085, 1.5), (.07, 2.1), (0, 2.1)], seg=8, limit=40, tint=tint)
        line = [(0, 0, 2.0), (.1, 0, 2.5), (.5, 0, 2.95), (1.2, 0, 3.15), (2.1, 0, 3.1)]
        for a, b in zip(np.array(line), np.array(line[1:])):
            on = (b - a) / math.dist(a, b) * .025          # a little past each bend, or it would gape on its outer side
            rod(m, "steel", a - on, b + on, .07, 7, end="flat", tint=tint)
        rod(m, "iron", (0, 0, 2.95), (1.9, 0, 3.12), .012, 4, tint=tint)
        rod(m, "iron", (0, 0, 2.0), (0, 0, 2.97), .05, 6, tint=tint)
        box(m, "iron", (-.16, -.14, .9), (.16, .14, 1.2), bevel=.02, tint="#4a4c4d")
        rod(m, "iron", (.0, -.2, 1.05), (0, .2, 1.05), .09, 8, tint="#6b3c28")
        fittings.rope(m, [(2.05, 0, 3.05), (2.06, .01, 1.7)], .011, 4)
        lathe(m, "iron", [(0, 0), (.06, .04), (.07, .12), (0, .17)], 2.06, .01, 1.56, 7, tint="#3a3d3f")
        fittings.rope(m, [(2.06, .01, 1.56), (2.07, .01, 1.46), (2.1, .01, 1.41), (2.14, .01, 1.45)], .014, 5)


def notice(m, side, y):
    """What the coast guard wants to say to people in boats."""
    with m.along((1.6, y), (-1.6, y), DECK):
        box(m, "gloss", (.35, -.05, .2), (2.85, -.02, 1.0), bevel=.005, tint="#e6e1d2")
        flat(m, "gloss", [("#a5342a", moved(lay("DANGER - KEEP OFF", "block", fit=(2.25, .28), fine=.05), 1.6, .74)), ("#2a3238", moved(lay("LIGHT STATION - UNMANNED", "block", fit=(2.2, .14), fine=.08), 1.6, .42))], -.054)
        wear.patches(m, "rustspots", .4, 2.8, .22, .98, .22, -.06)


def birds(m, outline, sides, out):
    """A colony on the rail, a few on the gallery and the hat, and all that is white below them."""
    for k in sides:
        a, b = outline[k - 1], outline[k % len(outline)]
        along(m, (*a, DECK + 1.1), (*b, DECK + 1.1), 3 if len(outline) == 8 else 5)
        fouled(m, [((a[0] + b[0]) / 2 * .86, (a[1] + b[1]) / 2 * .86, .95)], DECK, (.3, .9), 12)
    for turn, drying in ((200, True), (150, False), (320, False)):
        t = math.radians(turn)
        cormorant(m, out * math.cos(t) * .96, out * math.sin(t) * .96, TOP + 1.3, turn - 90, drying)
    fouled(m, [(out * .6, 0, .8), (-out * .6, -.5, .7)], TOP + .253, (.3, .7), 6)

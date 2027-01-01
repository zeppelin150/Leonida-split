"""The garden of the keeper's house: a marl path, pickets, a letter box in the shape of the tower, the cistern that the roof fills, and the fog bell."""
import math

import numpy as np

from parts import birds, fences, gardens, household, household_more, masonry, planting, plants_more, porch
from shop.outline import rounded
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .lm_houses3 import TRIM, ground, lettered

SIDE, NEAR, FAR = 7.3, 5.75, -5.85                                # the fence: half its length, its front, its back
GATE, LANE, CISTERN = -3.35, .75, (6.25, -3.0)                    # the gate to the street, the one to the lane behind
LIME = "#e4e2d9"


def grounds(m, mid, edge, reach, high, eave):
    ground(m, (-7.45, -5.95), (7.45, 5.95), .04, "lawn", "#dfe0bd")
    marl(m, edge)
    fence(m)
    letter_box(m, GATE - .9, NEAR + .02)
    cistern(m, *CISTERN)
    spout(m, mid + reach, eave)
    fog_bell(m, 5.55, 4.35)
    back_door(m, mid, high)
    beds(m, mid, edge, reach)


def marl(m, edge):
    """Crushed coral from the gate to the steps, kept in by whitewashed stones, and a trodden line to the bell."""
    x = GATE
    floor(m, "sand", [(x - .62, edge + 1.1), (x + .62, edge + 1.1), (x + .62, 5.94), (x - .62, 5.94)], .052, cut=.7, tint="#efe6d4")
    for s in (-1, 1):
        y = edge + 1.35
        while y < NEAR - .3:
            gardens.stone(m, (x + s * .7 + m.rnd(-.03, .03), y, .06), m.rnd(.08, .12), "coral", LIME, plain=True)
            y += m.rnd(.3, .38)


def fence(m):
    look = dict(tint=TRIM, age=.35)
    for line in ([(GATE + .67, NEAR), (SIDE, NEAR), (SIDE, FAR), (LANE + .62, FAR)], [(LANE - .62, FAR), (-SIDE, FAR), (-SIDE, NEAR), (GATE - .67, NEAR)]):
        fences.pickets(m, line, "point", .95, poor=.03, ends=False, **look)
    fences.gate(m, LANE, FAR, .04, 0, w=.9, high=.95, tint=TRIM, ajar=0, plain=True)
    fences.gate(m, GATE, NEAR, .04, 180, w=1.0, high=.95, tint=TRIM, ajar=38, plain=True)
    with m.at(GATE + 1.75, NEAR + .05, .62, turn=180):
        lettered(m, rounded(1.15, .34, .03), [("KEEPER'S HOUSE", "roman", "#21402f", 0, .05, 1., .12), ("the light is next door, he is not in it", "script", "#8d3a30", 0, -.085, .95, .085)], "#f0ecdf", rim="#21402f", age=.3, back=True)


def letter_box(m, x, y):
    """The tower again, a metre high, with a slot for letters where its door should be."""
    with m.at(x, y, 0, turn=180):
        beam(m, "gloss", (0, 0, -.4), (0, 0, .78), .1, .1, tint=TRIM)
        box(m, "gloss", (-.2, -.2, .76), (.2, .2, .81), bevel=.008, tint=TRIM)
        lathe(m, "gloss", [(.165, .81), (.115, 1.36), (.11, 1.5), (.135, 1.53), (.135, 1.55)], seg=18, limit=40, tint=LIME)
        lathe(m, "gloss", [(.15, 1.55), (.15, 1.57), (.095, 1.58), (.095, 1.64), (.07, 1.645), (.07, 1.73)], seg=18, limit=30, tint="#1d2022")
        lathe(m, "glass", [(.071, 1.645), (.071, 1.735)], seg=8, limit=30, tint="#e8c65a", fade=.8)
        lathe(m, "gloss", [(.068, 1.73), (.1, 1.73), (.1, 1.745), (.03, 1.8), (.022, 1.82), (.022, 1.84), (0, 1.86)], seg=12, limit=40, tint="#1d2022")
        for k in range(10):
            a = k * math.pi / 5
            p = np.array([.145 * math.cos(a), .145 * math.sin(a), 1.57])
            rod(m, "iron", p, p + (0, 0, .07), .004, 4, end="none", tint="black")
        lathe(m, "iron", [(.141, 1.636), (.149, 1.636), (.149, 1.644), (.141, 1.644), (.141, 1.636)], seg=16, limit=100, tint="black")
        for z, w, h, paint in ((.93, .12, .15, "#21402f"), (1.0, .09, .016, "black"), (1.22, .035, .05, "#1d2022")):
            r = np.interp(z, (.81, 1.36), (.165, .115))
            box(m, "gloss", (-w / 2, -r - .012, z - h / 2), (w / 2, -r + .06, z + h / 2), bevel=.003, hide="f", tint=paint)
        beam(m, "gloss", (.17, .0, 1.0), (.17, .0, 1.24), .012, .03, bevel=0, tint="red")
        beam(m, "gloss", (.17, -.05, 1.2), (.17, .05, 1.2), .012, .07, bevel=0, tint="red")


# water and fog ------------------------------------------------------------------------------------------------------

def cistern(m, x, y, r=.92, high=1.75):
    """A round tank of whitewashed brick with iron hoops: whoever drank from it drank off the roof."""
    with m.at(x, y):
        lathe(m, "whitebrick", [(r + .12, -.5), (r + .12, .18), (r, .22), (r, high - .16), (r + .07, high - .12), (r + .07, high)], seg=32, limit=35, tint=LIME)
        lathe(m, "bare", [(r - .02, high - .002), (r + .1, high - .002), (r + .1, high + .05), (.3, high + .36), (.3, high + .42), (0, high + .5)], seg=16, limit=20, tint="#a9a293")
        for z in (.55, 1.2):
            lathe(m, "rust", [(r - .004, z - .03), (r + .018, z - .03), (r + .018, z + .03), (r - .004, z + .03)], seg=32, limit=40)
        with m.at(0, 0, 0, turn=150):
            with m.at(0, -r - .0, .48):
                rod(m, "brass", (0, .05, 0), (0, -.14, 0), .022, 8, tint="#b98a3c")
                rod(m, "brass", (0, -.13, 0), (0, -.15, -.07), .018, 8, tint="#b98a3c")
                beam(m, "brass", (-.05, -.08, .05), (.05, -.08, .05), .016, .016, tint="#b98a3c")
            lathe(m, "zinc", [(0, .0), (.12, .0), (.155, .26), (.16, .27), (.148, .26), (.118, .03), (0, .03)], 0, -r - .33, .04, 14, limit=40)
        with m.at(0, 0, 0, turn=196), m.at(0, -r - .03, 1.42):
            lettered(m, rounded(.62, .24, .02), [("RAIN ONLY", "slab", "#21402f", 0, .035, .5, .085), ("no pennies", "script", "#8d3a30", 0, -.065, .36, .06)], "#efe9d8", rim="#21402f", thick=.016, age=.4, back=True)


def spout(m, x, eave):
    """The pipe from the gutter to the cistern, held up by a forked stick that stands on its lid."""
    a, b = np.array([x + .3, CISTERN[1] + .2, eave - .12]), np.array([CISTERN[0] - .1, CISTERN[1], 2.3])
    tube(m, "seam", [a + (0, 0, .03), a + (.02, 0, -.1), b + (-.1, 0, .3), b, b - (0, 0, .2)], .045, 10, tint="silver")
    top = np.array([5.76, -2.91, 2.84])
    rod(m, "bare", (5.72, -2.93, 1.84), top - (0, 0, .09), .028, 6, tint="#a9a293")
    for s in (-1, 1):
        rod(m, "bare", top - (0, 0, .1), top + (0, s * .085, .09), .02, 5, tint="#a9a293")


def fog_bell(m, x, y):
    """A bronze bell as high as a child, in a frame of white timbers, with a hammer on a rope and a board about who may use it."""
    with m.at(x, y, .04, turn=200):
        for s in (-1, 1):
            for k in (-1, 1):
                beam(m, "gloss", (s * .62, k * .42, -.3), (s * .5, k * .06, 1.62), .11, .11, tint=TRIM)
            beam(m, "gloss", (s * .59, -.3, .5), (s * .59, .3, .5), .07, .09, tint=TRIM)
        beam(m, "gloss", (-.72, 0, 1.66), (.72, 0, 1.66), .15, .15, tint=TRIM)
        with m.at(0, 0, .66):
            shape = [(.4, 0), (.395, .03), (.35, .09), (.3, .22), (.27, .42), (.25, .58), (.21, .68), (.1, .74), (0, .75)]
            lathe(m, "brass", shape, seg=24, limit=40, tint="#7d6a3f")
            lathe(m, "brass", [(0, .7), (.2, .64), (.25, .4), (.33, .09), (.4, 0)], seg=24, limit=40, tint="#4b4029")
            hug = lambda z: np.interp(z, [h for _, h in shape], [r for r, _ in shape]) - .004
            for z, r in ((.13, .355), (.5, .279)):
                lathe(m, "brass", [(hug(z - .016), z - .016), (r, z), (hug(z + .016), z + .016)], seg=24, limit=60, tint="#93804f")
            lathe(m, "iron", [(0, -.03), (.06, 0), (.065, .06), (.02, .11), (.012, .7), (0, .7)], .05, 0, 0, 10, limit=40, tint="black")
            rod(m, "iron", (-.05, 0, .72), (-.05, 0, .95), .03, 7, tint="black"), rod(m, "iron", (.05, 0, .72), (.05, 0, .95), .03, 7, tint="black")
        rod(m, "rope", (.05, 0, .66), (.12, -.05, .3), .012, 6, tint="#cbbf9f")
        with m.at(0, -.13, 1.66):
            lettered(m, rounded(1.02, .2, .02), [("FOG ONLY. NOT FOR LUNCH.", "plain", TRIM, 0, 0, .92, .08)], "#21402f", thick=.016, age=.3, back=True)


def back_door(m, mid, high):
    """A landing and steps along the wall, for there is no room to go straight down; a bench for the plants the keeper talks to, and shade for the rest."""
    x, back, out = mid - .8, -4.9, -5.66
    porch.deck(m, x - .6, out, x + .55, back - .03, high - .02, run="x", tint="#a5a297", age=.7)
    for px, py in ((x - .54, out + .06), (x + .49, out + .06), (x - .54, back - .1), (x + .49, back - .1)):
        beam(m, "gloss", (px, py, -.3), (px, py, high + (.95 if py < back - .2 else -.06)), .09, .09, tint=TRIM)
    for a, b in (((x - .54, out + .06), (x + .49, out + .06)), ((x - .54, out + .06), (x - .54, back - .05))):
        porch.rail(m, (*a, high - .02), (*b, high - .02), high=.9, tint=TRIM, plain=True)
    porch.steps(m, .7, high - .06, x + .55, (out + back) / 2, .04, -90, tint="#a5a297", going=.22, riser=.18)
    porch.skirt(m, (x - .48, out + .07), (x + .43, out + .07), .06, high - .2, "level", TRIM, age=.5)
    household_more.potting_bench(m, 2.45, -5.2, .04, 180, 1.5, ("aloe", "croton", "fern"), 3)
    household.pail(m, 1.45, -5.2, .04, 30, full="#3c3a33")
    with m.at(0, 0, .03):          # clear of the lawn
        planting.thicket(m, [(mid - 4.1, back - .05), (x - .75, back - .05), (x - .75, back - .6), (mid - 4.1, back - .6)], "shade", .6, (0,), .8, plain=True, rim=None)
    birds.hen(m, -.2, -5.55, .04, 60, "pecking", "white")
    birds.hen(m, 6.4, .9, .04, 200, "standing", "buff")


def beds(m, mid, edge, reach):
    """Flowers along the front piers, something taller at the corner, and a flame tree that was planted too near."""
    left = mid + reach
    mix = dict(plain=True, rim=None)
    planting.thicket(m, [(left, edge + .1), (GATE + 1.35, edge + .1), (GATE + 1.35, edge + .7), (left, edge + .85)], "show", .75, (0,), .9, **mix)
    planting.thicket(m, [(GATE - 1.3, edge + .1), (mid - reach, edge + .1), (mid - reach, edge + .8), (GATE - 1.3, edge + .7)], "show", .7, (0,), .9, **mix)
    masonry.edging(m, [(GATE + 1.33, edge + .74), (left, edge + .9)], "tooth"), masonry.edging(m, [(mid - reach, edge + .85), (GATE - 1.3, edge + .74)], "tooth")
    plants_more.tree(m, "poinciana", 4.7, 2.5, 2.6, 2.4, x=6.5, y=2.35, plain=True)
    with m.at(-6.6, 4.9, .04):
        gardens.spiky(m, "yucca", 1.2, .6, plain=True)

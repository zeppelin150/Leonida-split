"""The flat of the raid: two flats on the lower gallery made into one, x = -6 to 6, a way knocked through the wall between them. On the left they sit and pack, on
the right they sleep and keep the sacks.

Everybody who stands or runs here has a place of his own in the event, so the floor between the door at (0, 5.2) and those places stays free: things stand along
the walls, as in the stand-in. The floor lies at 3.72 and the ceiling at 7.38; the door itself, cayo_flat_door_01, is hung by the game.
"""
import math

import numpy as np

from parts import animals, cloth, furniture_light, games, household, household_more, kitchen, lamps, props, signs_more, site, wear
from parts.rooms import fan, row
from parts.windows import Window
from shop import letters as writing
from shop.letters import lay
from shop.solids import beam, box, floor, lathe, panel, rod, tube

from .neighbours import between

LOW, HIGH = 3.72, 7.38
LEFT, RIGHT, INNER, OUTER = -5.9, 5.9, -6.84, 5.14          # the room's four sides
SPLIT, THROUGH = (1.9, 2.), (-1.6, -.4)          # the wall between the two flats, and the way through it
WALLS = "#c9c3a4"


class Gap:
    """An opening in a wall with nothing in it but its lining: the way in, whose door the game hangs."""

    def __init__(self, w, h, trim, deep=.16):
        self.w, self.h, self.trim, self.deep = w, h, trim, deep

    def hole(self, x, z):
        return x - self.w / 2, z, x + self.w / 2, z + self.h

    def draw(self, m):
        w, h, d = self.w / 2, self.h, self.deep
        m.quads("steel", [[(-w, 0, 0), (-w, d, 0), (-w, d, h), (-w, 0, h)], [(w, 0, 0), (w, 0, h), (w, d, h), (w, d, 0)], [(-w, 0, h), (-w, d, h), (w, d, h), (w, 0, h)]], tint=self.trim)
        m.quads("concrete", [[(-w, 0, .004), (w, 0, .004), (w, d, .004), (-w, d, .004)]], tint="#a9a598")
        for a, b in ((-w - .07, -w), (w, w + .07)):
            box(m, "steel", (a, -.02, 0), (b, 0, h + .07), bevel=.004, hide="f", tint=self.trim)
        box(m, "steel", (-w, -.02, h), (w, 0, h + .07), bevel=.004, hide="lrf", tint=self.trim)


def openings(trim):
    """What is in the front wall of the flat: the way in at x = 0 and the two windows beside it, as things along a wall that begins at x = 18."""
    return [(18., .02, Gap(1.1, 2.15, "#8a8478")), (14.5, .9, seen_through(2.2, 1.3, trim)), (21.5, .9, seen_through(2.2, 1.3, trim))]


def back_openings(trim):
    """And in the back wall, along one that begins at x = -18: both nailed shut, with light in the cracks."""
    return [(18. + x, .9, seen_through(1.4, 1.2, trim, lambda m, u: site.boarded_up(m, 0, 0, u.w, u.h, -.05, kind="planks"))) for x in (-2.9, 2.9)]


def seen_through(w, h, trim, extra=None):
    return Window(w, h, "slider", panes=(1, 1), trim=trim, sash="#b9b6aa", case="band", wide=.08, through=True, age=.9, extra=extra)


# the shell ----------------------------------------------------------------------------------------------------

def rooms(m):
    """The flat with everything in it."""
    shell(m), overhead(m), ways_out(m), the_split(m), along_the_split(m), light(m)
    front_room(m), card_table(m), kitchenette(m), packing(m), back_room(m), on_the_walls(m)


def shell(m):
    """Floor, ceiling and the four walls from inside, with what years and a lodger with a hammer have done to them."""
    chequered(m)
    floor(m, "concrete", [(SPLIT[0], INNER), (RIGHT, INNER), (RIGHT, OUTER + .02), (SPLIT[0], OUTER + .02)], LOW, cut=1.5, tint="#9b9686")
    floor(m, "stucco", [(LEFT, INNER), (RIGHT, INNER), (RIGHT, OUTER), (LEFT, OUTER)], HIGH, flip=True, cut=2., tint="#cfcab4")
    for a, b, holes in (((LEFT, OUTER), (RIGHT, OUTER), [(5.35, 0, 6.45, 2.15), (1.3, .9, 3.5, 2.2), (8.3, .9, 10.5, 2.2)]), ((RIGHT, INNER), (LEFT, INNER), [(2.3, .9, 3.7, 2.1), (8.1, .9, 9.5, 2.1)]),
                        ((LEFT, INNER), (LEFT, OUTER), []), ((RIGHT, OUTER), (RIGHT, INNER), [])):
        with m.along(a, b):          # the room lies two centimetres above the gallery, its windows do not
            inside(m, math.dist(a, b), [(x0, LOW + z0 - .02 * (z0 > 0), x1, LOW + z1 - .02 * (z0 > 0)) for x0, z0, x1, z1 in holes])


def overhead(m):
    """The ceiling: strips over the joints of its sheets, brown rings where the bath above ran over, a sheet that came down, a fan, a pipe with the wires."""
    for x in np.arange(LEFT + 1.2, RIGHT - .3, 1.22):
        if abs(x - 1.95) > .2:
            box(m, "paint", (x - .022, INNER, HIGH - .009), (x + .022, OUTER, HIGH - .001), bevel=0, hide="t", cut=3., tint="#c2bca4")
    with m.at(0, 0, HIGH - .012, tip=180):          # seen from below, y runs the other way
        for x, y, w, d in ((-4.3, 3.3, 1.9, 1.5), (-3.6, 2.6, 1.3, 1.1), (.4, 5.4, 1.5, 1.2), (4.4, -1.6, 1.8, 1.4)):
            wear.stain(m, "blot", x, y, w, d, .8, flat=True, tint="#8a6a3c")
        m.quads("dark", [[(-4.9, 2.9, .002), (-3.7, 2.9, .002), (-3.74, 3.7, .002), (-4.8, 3.95, .002)]], tint="#2e2a24")
        for y in (3.05, 3.4):
            beam(m, "bare", (-4.85, y, .006), (-3.74, y, .006), .04, .012, bevel=0, tint="#9a8a6c")
    fan(m, -2.35, -1.3, HIGH - .75, .62, 18, .75, "paint", "#8a8478")
    with m.along((LEFT, OUTER), (RIGHT, OUTER)):
        box(m, "steel", (4.55, -.09, LOW + 1.45), (4.87, 0, LOW + 1.95), bevel=.006, hide="f", tint="#a9ada8"), box(m, "plastic", (5.05, -.012, LOW + 1.2), (5.13, 0, LOW + 1.32), bevel=.002, hide="f", tint="#e6e0cc")
        for x, z0 in ((4.64, 1.95), (4.78, 1.95)):
            rod(m, "zinc", (x, -.025, LOW + z0), (x, -.025, HIGH), .011, 6)


def ways_out(m):
    """Two doors inside: the bathroom's, and next door's, which has been screwed shut."""
    with m.along((LEFT, INNER), (LEFT, OUTER)):
        shut(m, .95, "#8fa39a")
    with m.along((RIGHT, OUTER), (RIGHT, INNER)):
        shut(m, 9.0, "#8a6a4a")
        for z, t in ((.7, 3), (1.5, -4)):
            beam(m, "bare", (8.5, -.06, LOW + z), (9.5, -.06, LOW + z + .01 * t), .11, .022, up=(0, 1, 0), bevel=0, tint="#b9a581")


def shut(m, x, tint, w=.82, h=2.03):
    """An inner door, closed, in the frame of its wall."""
    for a, b in ((-w / 2 - .08, -w / 2), (w / 2, w / 2 + .08)):
        box(m, "gloss", (x + a, -.03, LOW), (x + b, 0, LOW + h + .08), bevel=.004, hide="fb", tint="#c9c0a4")
    box(m, "gloss", (x - w / 2, -.03, LOW + h), (x + w / 2, 0, LOW + h + .08), bevel=.004, hide="flr", tint="#c9c0a4")
    box(m, "gloss", (x - w / 2, -.016, LOW + .012), (x + w / 2, 0, LOW + h), bevel=0, hide="fbtlr", cut=.8, tint=tint)
    for z0, z1 in ((.22, .95), (1.1, 1.85)):
        box(m, "gloss", (x - w / 2 + .13, -.026, LOW + z0), (x + w / 2 - .13, -.015, LOW + z1), bevel=.006, hide="f", tint=tint)
    with m.facing((x + w / 2 - .07, -.016, LOW + 1.), (1, 0, 0), (0, 0, 1)):
        lathe(m, "brass", [(.03, 0), (.011, .012), (.011, .035), (.027, .048), (0, .068)], seg=8, tint="gold")
    wear.stain(m, "blot", x + w / 2 - .1, LOW + 1.25, .3, .5, .7, y=-.027)


def chequered(m):
    """Squares of linoleum, brown and cream, a few of them gone: what the first tenants were given in 1961."""
    w, d = (SPLIT[0] - LEFT) / 26, (OUTER + .02 - INNER) / 40          # a foot square, as they come in the box
    for tint, odd in (("#cdc09e", 0), ("#80503d", 1)):
        spots = [(LEFT + w * i, INNER + d * j) for i in range(26) for j in range(40) if (i + j) % 2 == odd and not m.chance(.012)]
        m.quads("smooth", [[(x, y, LOW), (x + w, y, LOW), (x + w, y + d, LOW), (x, y + d, LOW)] for x, y in spots], tint=tint, vary=.08)
    floor(m, "concrete", [(LEFT - .05, INNER - .14), (RIGHT + .05, INNER - .14), (RIGHT + .05, OUTER), (LEFT - .05, OUTER)], LOW - .008, tint="#8f8a7c")


def inside(m, long, holes, dado="#6f9a94"):
    """A wall as one sees it from the room: paint that has gone yellow, darker below, a skirting board, and the sides of its windows."""
    for z0, z1, tint in ((LOW, LOW + 1.25, dado), (LOW + 1.25, HIGH, WALLS)):
        panel(m, "stucco", [(0, z0), (long, z0), (long, z1), (0, z1)], between(holes, z0, z1), tint=tint, cut=1.2)
    wear.band(m, "splash", 0, long, LOW, 1.1, .9, y=-.002, holes=holes), wear.band(m, "streaks", 0, long, HIGH, .8, .8, y=-.002, holes=holes)
    wear.patches(m, "spall", 0, long, LOW, HIGH, .22, y=-.002, holes=holes, cut=.5)
    reveals(m, [h for h in holes if h[1] > LOW])
    for a, b in wear.free(0, long, [(h[0], h[2]) for h in holes if h[1] <= LOW]):
        box(m, "paint", (a, -.014, LOW), (b, 0, LOW + .09), bevel=.002, cut=2., hide="f", tint="#8f8468")


def reveals(m, holes):
    """The sides of the windows, as far as their frames."""
    for x0, z0, x1, z1 in holes:
        m.quads("stucco", [[(x0, 0, z0), (x1, 0, z0), (x1, .03, z0), (x0, .03, z0)], [(x0, .03, z1), (x1, .03, z1), (x1, 0, z1), (x0, 0, z1)], [(x0, 0, z0), (x0, .03, z0), (x0, .03, z1), (x0, 0, z1)],
                           [(x1, .03, z0), (x1, 0, z0), (x1, 0, z1), (x1, .03, z1)]], tint=WALLS)


def the_split(m):
    """The wall between the two flats, and the hole they made in it with a hammer: broken block at its edges, rubble swept aside."""
    low, high = THROUGH
    for x, way in ((SPLIT[0], 1), (SPLIT[1], -1)):
        a, b = ((x, OUTER), (x, INNER)) if way > 0 else ((x, INNER), (x, OUTER))
        with m.along(a, b):
            long = OUTER - INNER
            hole = (OUTER - high, LOW, OUTER - low, LOW + 2.2) if way > 0 else (low - INNER, LOW, high - INNER, LOW + 2.2)
            inside(m, long, [hole], "#6f9a94" if way > 0 else "#b5796a")
            wear.patches(m, "spall", hole[0] - .5, hole[2] + .5, LOW, LOW + 2.7, .85, y=-.004, holes=[hole], cut=.2)
    for y in (low, high):
        box(m, "cinder", (SPLIT[0] - .005, y - .004, LOW), (SPLIT[1] + .005, y + .004, LOW + 2.2), bevel=0, tint="#a39f92")
    for k in range(9):
        y, z = (low, high)[k % 2], LOW + .24 * k + .05
        s = 1 if k % 2 == 0 else -1
        box(m, "cinder", (SPLIT[0] + .004, min(y, y + s * .05 * (1 + k % 3)), z), (SPLIT[1] - .004, max(y, y + s * .05 * (1 + k % 3)), z + .19), bevel=.006, tint="#a39f92")
    box(m, "cinder", (SPLIT[0], low, LOW + 2.19), (SPLIT[1], high, LOW + 2.21), bevel=0, tint="#a39f92")
    for k in range(7):
        x, y = SPLIT[1] + m.rnd(.08, .5), low - m.rnd(.05, .6)
        with m.at(x, y, LOW, turn=m.rnd(0, 90)):
            box(m, "cinder", (-.09, -.06, 0), (.09 * m.rnd(.5, 1.2), .06, m.rnd(.05, .14)), bevel=.008, tint="#a39f92")


def along_the_split(m):
    """What stands on both sides of that wall: a rack with what they sell things with, a weight bench nobody uses, an armchair."""
    with m.at(1.62, 1.1, LOW, turn=90):
        props.prop(m, "rack", 0, 0, 0, light=True), props.prop(m, "carton", -.2, 0, 1.9, 8, light=True)
    with m.at(1.66, .2, LOW):
        props.prop(m, "drum_plastic", 0, 0, 0, light=True)
    with m.along((SPLIT[1], INNER), (SPLIT[1], OUTER)):
        clothes(m, 8.0, 10.6, LOW + 2.1)


def clothes(m, a, b, z):
    """A rod of pipe on two hooks with what they own on hangers."""
    rod(m, "zinc", (a, -.34, z), (b, -.34, z), .014, 6)
    for x in (a + .1, b - .1):
        rod(m, "zinc", (x, -.34, z), (x, 0, z), .012, 5)
    cloth.washing(m, (a + .15, -.34, z - .03), (b - .15, -.34, z - .03), .0, ("shirt", "trousers", "shirt", "shirt", "dress"), .8, hangers=True)


def light(m):
    """A bare bulb over the table, a tube over the kitchen, a lamp on the floor in the other room, the blue of the television."""
    lamps.bulb(m, -3.6, 3.0, HIGH, cord=1.2, plain=True), lamps.tube_light(m, -.2, -5.6, HIGH, 1.2, plain=True), lamps.bulb(m, 4.1, -1., HIGH, cord=.5, plain=True)


# the left: where they sit, cook and pack ----------------------------------------------------------------------

def front_room(m):
    """A sofa that came off the street, a television far too large, a crate for a table."""
    furniture_light.sofa(m, -4.45, -.75, LOW, 2.1, 0, "#6f4a40", "varnish", "#4a3526", ("#c9a23a", "#8a8478"))
    cloth.dropped(m, -3.95, -.7, LOW + .47, .7, .5, "plain", "#5f7f7c", 30, .9)
    with m.at(-5.66, 1.75, LOW, turn=-90):
        box(m, "varnish", (-.95, -.2, 0), (.95, .2, .42), bevel=.008, tint="#4a3526")
        box(m, "gloss", (-.72, -.02, .5), (.72, .035, 1.34), bevel=.008, tint="#1b1b1d"), box(m, "led", (-.69, .0355, .53), (.69, .037, 1.31), bevel=0, tint="#3a5f8a"), box(m, "gloss", (-.25, -.1, .42), (.25, .1, .445), bevel=.004, tint="#1b1b1d")
        box(m, "gloss", (.45, -.1, .42), (.8, .12, .5), bevel=.006, tint="#2b2a2d"), box(m, "plastic", (-.85, -.05, .42), (-.55, .12, .47), bevel=.01, tint="#e9e6dc")
    props.prop(m, "crate_wood", -4.4, .55, LOW, 8, light=True), household.bottles(m, -4.4, .55, LOW + .35, 4, .5, .25, light=True), props.prop(m, "carton", -5.55, .35, LOW, 30, light=True)
    for x, y, r in ((-5.5, -1.5, 15), (-5.15, -2.1, 70)):
        props.prop(m, "binbag", x, y, LOW, r, light=True)
    cloth.dropped(m, -3.6, 1.2, LOW + .006, 2.6, 1.7, "plain", "#8a4a3f", 4, .04, "#d9bb7a", "ends")
    with m.at(-5.68, 1.15, LOW + .5):
        animals.iguana(m, -.02, .0, -.08, 200, size=.55)
    plates(m), household_more.sandals(m, -1.1, 4.75, LOW, 190, "#8f4a3f"), props.prop(m, "boots", 1.45, 4.7, LOW, 170, light=True)


def card_table(m):
    """Where whoever keeps watch sits: a table on one foot, a game broken off, a chair pushed back."""
    furniture_light.round_table(m, -2.75, -3.65, LOW, .46, .72, "#8a5a3a", top="varnish", things=3), games.dominoes(m, -2.75, -3.65, LOW + .725, 20, 7, 3, .26)
    for x, y, t, tint in ((-3.6, -3.75, -84, "#8a8478"), (-2.95, -4.5, 10, "#c9a23a"), (-2.3, -2.7, 205, "#8a8478")):
        furniture_light.chair(m, x, y, LOW, t, tint, "folding")
    props.prop(m, "crate_plastic", -5.5, -2.75, LOW, 6, tint="#c9a23a", light=True), props.prop(m, "tv", -5.5, -2.75, LOW + .26, 88, light=True)


def plates(m):
    """Boxes of last night's pizza on the floor by the sofa, one open."""
    for k, (x, y, t) in enumerate(((-3.05, -.95, 12), (-3.07, -.93, 20), (-3.1, -.96, -8))):
        with m.at(x, y, LOW + .045 * k, turn=t):
            box(m, "paint", (-.2, -.2, 0), (.2, .2, .04), bevel=.003, tint="#c9a676")
            m.quads("paint", [[(-.14, -.14, .0415), (.14, -.14, .0415), (.14, .14, .0415), (-.14, .14, .0415)]], tint="#b5342c")


def packing(m):
    """The table where it is weighed, packed and counted, close to the front wall under the window."""
    with m.at(-3.9, 4.25, LOW):
        furniture_light.table(m, 0, 0, 0, 2.2, .9, .76, 0, "#d9d3c0", legs="grey")
        digital_scale(m, -.15, .08, .76), counter(m, .78, .05, .76)
        for k in range(14):
            packet(m, -.95 + .15 * (k % 5) + m.rnd(-.01, .01), -.12 + .13 * (k // 5), .76, k)
        for k in range(9):
            money(m, .22 + .17 * (k % 3), -.28 + .085 * (k % 2), .76 + .018 * (k // 3), m.rnd(-6, 6))
        kitchen.basin(m, -.5, .28, .76, r=.15, h=.07, tint="#8fa3a8", full="#eeeae0", stuff="chrome")
        rod(m, "plastic", (.05, .34, .78), (.35, .36, .78), .03, 8, tint="#e9eef0")
        for x, y, t in ((-.7, -.78, 8), (.55, -.75, -14)):
            furniture_light.chair(m, x, y, 0, t, "#8a8478", "folding")
    props.prop(m, "crate_plastic", -5.55, 4.6, LOW, 4, tint="#3f5f8a", light=True), props.prop(m, "carton", -5.55, 4.6, LOW + .26, 20, light=True)


def digital_scale(m, x, y, z):
    """A scale for letters, and something on it that is no letter."""
    with m.at(x, y, z):
        box(m, "gloss", (-.1, -.1, 0), (.1, .1, .03), bevel=.006, tint="#2b2a2d"), box(m, "chrome", (-.08, -.055, .03), (.08, .085, .036), bevel=.002), box(m, "led", (-.045, -.092, .0305), (.045, -.066, .0315), bevel=0, tint="#8fd08a")
        packet(m, 0, .01, .036, 1)


def packet(m, x, y, z, k):
    """A small bag, folded over and taped."""
    with m.at(x, y, z, turn=m.rnd(-12, 12)):
        box(m, "plastic", (-.05, -.04, 0), (.05, .04, .032), bevel=.014, tint=("#efebe0", "#e6e9ea", "#d9c9a0")[k % 3]), box(m, "gloss", (-.012, -.041, .001), (.012, .041, .0335), bevel=0, tint="#3f5f8a")


def money(m, x, y, z, turn):
    """A bundle of notes in a band."""
    with m.at(x, y, z, turn=turn):
        box(m, "canvas", (-.078, -.033, 0), (.078, .033, .017), bevel=0, tint="#9fb08a"), box(m, "paint", (-.016, -.0335, -.0002), (.016, .0335, .0175), bevel=0, tint="#e9e2cf")


def counter(m, x, y, z):
    """The machine that counts for them, with a stack in its hopper."""
    with m.at(x, y, z, turn=-16):
        box(m, "gloss", (-.14, -.11, 0), (.14, .13, .12), bevel=.012, tint="#c9c9c4"), box(m, "gloss", (-.12, -.02, .12), (.12, .12, .21), bevel=.014, tint="#4c5358"), box(m, "led", (-.1, -.111, .07), (.0, -.1095, .1), bevel=0, tint="#c8502a")
        box(m, "canvas", (-.078, -.005, .205), (.078, .045, .26), bevel=0, tint="#9fb08a"), box(m, "canvas", (-.078, -.16, .012), (.078, -.1, .045), bevel=0, tint="#9fb08a")


def kitchenette(m):
    """Along the back wall: a counter with a sink full of dishes, a stove nobody cleans, a fridge, a shelf."""
    with m.at(0, INNER, LOW):
        box(m, "gloss", (-1.5, .02, .08), (.55, .56, .88), bevel=.006, cut=2., tint="#8fa39a"), box(m, "terrazzo", (-1.54, 0, .88), (.58, .6, .92), bevel=.006, tint="#b9b2a2")
        for k in range(4):
            box(m, "gloss", (-1.46 + .5 * k, .56, .12), (-1.02 + .5 * k, .575, .84), bevel=.004, tint=("#9db0a6", "#8fa39a")[k % 2]), rod(m, "chrome", (-1.1 + .5 * k, .59, .62), (-1.1 + .5 * k, .59, .74), .007, 5)
        box(m, "dark", (-.75, .14, .9205), (-.2, .48, .922), bevel=0), tube(m, "chrome", [(-.48, .06, .92), (-.48, .06, 1.16), (-.48, .14, 1.22), (-.48, .24, 1.17)], .012, 6)
        for k in range(5):
            lathe(m, "gloss", [(0, 0), (.06, .004), (.11, .022), (.105, .024), (0, .01)], -.55 + .16 * (k % 2), .3 + .01 * k, .925 + .022 * k, 12, tint=("#e9e6dc", "#c9a23a", "#8fb3b8")[k % 3])
        kitchen.pot(m, -1.2, .32, .92, r=.14, h=.15, soot=.8), stove(m, .62)
        household_more.fridge(m, 1.5, .42, 0, 0, "#d9d6ca", notes=4, rust=.6)
        box(m, "bare", (-1.5, 0, 1.62), (.5, .24, 1.65), bevel=.003, tint="#8a7a5c")
        row(m, -1.45, .45, .13, 1.65, ("jar", "carton", "bottle"), plain=True, seg=6)
    wear.stain(m, "blot", -.3, INNER + 1., 1.3, .6, .7, y=LOW + .003, flat=True), props.prop(m, "binbag", -1.95, INNER + .35, LOW, 40, light=True), household.pail(m, -2.5, INNER + .3, LOW, 0, tint="#8fa3a8")


def stove(m, x):
    """A gas stove with four rings and a pot boiled dry."""
    box(m, "gloss", (x, .03, 0), (x + .5, .58, .9), bevel=.01, tint="#dcd8cb"), box(m, "dark", (x + .06, .582, .22), (x + .44, .588, .6), bevel=0), rod(m, "chrome", (x + .06, .62, .66), (x + .44, .62, .66), .01, 6), box(m, "gloss", (x, .02, .9), (x + .5, .06, 1.08), bevel=.006, tint="#dcd8cb")
    for a in (.14, .36):
        for b in (.2, .42):
            lathe(m, "iron", [(.04, .0), (.08, .004), (.085, .014), (.04, .012)], x + a, b, .9, 10)
    for k in range(4):
        rod(m, "plastic", (x + .09 + .11 * k, .58, .76), (x + .09 + .11 * k, .605, .76), .018, 7, tint="#2b2a2d")
    kitchen.pot(m, x + .15, .2, .914, r=.1, h=.12, soot=1., seg=12)


# the right: where they sleep and keep it ----------------------------------------------------------------------

def back_room(m):
    """Two mattresses, a heap of clothes, sacks and cement bags that hold no cement, a generator of their own, a rack of pipes."""
    for x, y, turn, tint in ((4.1, -3.9, 2, "#c9bfa2"), (5.25, 2.6, 90, "#b9b8a8")):
        with m.at(x, y, LOW + .02, turn=turn):
            site.mattress(m, 0, 0, 0, tint=tint, lying=True)
            cloth.dropped(m, .25, .0, .17, 1.1, .8, "plain", m.pick(("#5f7f7c", "#8a4a3f")), 12, .8), box(m, "canvas", (-.85, -.25, .165), (-.45, .25, .27), bevel=.045, tint="#d9d3c0")
    for k in range(7):
        props.prop(m, "sack_cement", 5.45 - .68 * (k % 2), -6.45 + .05 * (k // 2), LOW + .176 * (k // 2), 90 + m.rnd(-2, 2), light=True)
    for k in range(5):
        cloth.sack(m, 3.78 + .1 * (k % 2), -6.45, LOW + .105 * k, .62, .4, .15, m.rnd(-8, 8), "#c9b98f", plain=True)
    props.prop(m, "crate_army", 2.5, -6.4, LOW, 4, light=True), props.prop(m, "crate_army", 2.5, -6.42, LOW + .3, -5, light=True), props.prop(m, "ammo_box", 2.5, -6.35, LOW + .6, 24, light=True)
    cloth.dropped(m, 2.9, 3.9, LOW + .01, .7, .6, "plain", "#3f5f8a", 20, 1.), cloth.dropped(m, 2.6, 4.4, LOW + .01, .6, .5, "plain", "#c9a23a", 70, 1.), cloth.dropped(m, 3.1, 4.5, LOW + .05, .6, .5, "plain", "#d9d3c0", 110, 1.)
    for k, (x, y, z, t) in enumerate(((5.45, -.6, 0, 4), (5.5, -1.15, 0, -6), (5.47, -.85, .36, 12))):          # boxes that came over the water
        props.prop(m, "carton", x, y, LOW + z, t, light=True)
    props.prop(m, "drum_plastic", 5.5, -1.85, LOW, 30, light=True), props.prop(m, "jerrycan", 5.0, -1.9, LOW, 70, light=True)
    furniture_light.stool(m, 2.4, 1.6, LOW, .5, tint="#8a8478"), household.bottles(m, 2.4, 1.6, LOW + .5, 2, .16, light=True)
    props.prop(m, "crate_chest", 5.5, 4.75, LOW, 180, light=True), props.prop(m, "radio", 5.5, 4.75, LOW + .475, 170, light=True)


def on_the_walls(m):
    """Curtains at the front windows, posters, words, a board with the week's numbers, holes of fists."""
    for x in (-3.5, 3.5):
        with m.along((x - 1.3, OUTER), (x + 1.3, OUTER)):
            rod(m, "iron", (.05, -.08, LOW + 2.34), (2.55, -.08, LOW + 2.34), .011, 6)
            hanging(m, .1, .62, LOW + .55, LOW + 2.33, "#8f4a3f"), hanging(m, 2.05, 2.5, LOW + .55, LOW + 2.33, "#8f4a3f")
    with m.along((LEFT, INNER), (LEFT, OUTER)):
        signs_more.posted(m, 4.1, LOW + 1.9, 1.3, 1., 3), words(m, "NO CREDIT", 8.35, LOW + 2.55, 2.1, "#2b2a28")
    with m.along((RIGHT, OUTER), (RIGHT, INNER)):
        words(m, "SLEEP WHEN|YOU'RE RICH", 3.4, LOW + 2.1, 1.9, "#8f3a30"), signs_more.notice(m, "map", 7.6, LOW + 1.7, 1.1, hold="paper", y=-.006)
    with m.along((SPLIT[0], OUTER), (SPLIT[0], INNER)):
        signs_more.chalkboard(m, (("MON 40", "chalk"), ("TUE 55", "chalk"), ("WED", "chalk"), ("NICO OWES", "butter")), 2.2, LOW + 1.65, .8, 1.)
        for x, z in ((4.1, 1.35), (8.6, 1.5), (8.9, 1.2)):
            fist_hole(m, x, LOW + z)


def fist_hole(m, x, z):
    """Where a fist went into the plaster."""
    t = np.linspace(0, 2 * math.pi, 10)[:-1]
    r = .07 * (1 + .25 * np.sin(3 * t + x))
    m.put("dark", [(x + a * math.cos(b), -.006, z + a * math.sin(b)) for a, b in zip(r, t)], [(0, j, j + 1) for j in range(1, 8)], [(0, -1., 0)] * 9, tint="#4a463c")


def words(m, text, x, z, wide, tint):
    with m.at(x, -.006, z):
        writing.flat(m, "paint", [(tint, lay(text, "marker", fit=(wide, .7), fine=.05))], y=0.)


def hanging(m, x0, x1, z0, z1, tint):
    """A curtain in folds that hangs before a wall, seen from both sides."""
    u = np.linspace(x0, x1, 13)
    m.both("canvas", [[(x, -.08 + .035 * (-1) ** j, z) for j, x in enumerate(u)] for z in (z0, (z0 + z1) / 2, z1)], tint=tint)

"""The mango stand on Cayo Hueso, at the edge of an old orchard. Nobody minds it: there is a tin roof on poles, more fruit than anyone can eat, and a box for the money.

From the road: seedlings in tins at the left end, the long table with its trays, the honesty box where one goes in, and the back of a pickup full of mangoes
at the right. Behind: a wall of boards that were other things once, a hammock, a ladder and a picking pole.
"""
import math

import numpy as np

from parts import furniture, gardens, props, roofs, yard_more
from shop.letters import flat, lay, moved, shapes
from shop.order import model
from shop.solids import beam, box, lathe, plate, rod, tube

from . import shacks_fruit as fruit
from . import shacks_things as things
from .shacks_base import boards, curve
from .shacks_trailer import trailer

LOW, EAVE, RIDGE, DEEP = -.5, 3.06, 4.02, 3.8           # how deep the poles go; the roof's edge, its ridge, and how far the eaves stand out from the middle
PINK, GREEN, CREAM, GOLD, WHITE = "#d8607c", "#1f5140", "#f4ead2", "#f6b42c", "#e9e4d6"


@model("cayo_mango_stand_01", dirt=1.1)
def mango_stand(m, n):
    _frame(m), _roof(m), _sign(m)
    _table(m), _money(m)
    trailer(m, -2.95, 2.15, 2.)
    _wall(m), _inside(m)
    _seedlings(m), _roadside(m), _behind(m), _windfall(m)


# what holds it up ---------------------------------------------------------------------------------------------

def _frame(m):
    """Six poles and one in the middle, whitewashed to the chest as orchard trees are, with plates, ties and braces bolted to them."""
    slope = (RIDGE - EAVE) / DEEP
    for x in (-4.3, 0, 4.3):
        for y in (-3.3, 3.3) + ((0,) if x == 0 else ()):
            _pole(m, x, y, RIDGE - .12 - abs(y) * slope)
        beam(m, "bare", (x, -3.5, EAVE + .02), (x, 3.5, EAVE + .02), .05, .14, bevel=0, cut=3, tint="tan", vary=.08)
        if x:
            beam(m, "bare", (x, 0, EAVE), (x, 0, RIDGE - .12), .09, .09, bevel=.006, tint="tan")
    for y, z in ((3.3, EAVE - .02), (-3.3, EAVE - .02), (0, RIDGE - .13)):
        beam(m, "bare", (-4.75, y, z + .05), (4.75, y, z + .05), .06, .13, bevel=0, cut=3, tint="tan", vary=.08)
    _rafters(m, slope)


def _rafters(m, slope):
    """Nine pairs of rafters and the battens the tin is nailed to."""
    for x in np.linspace(-4.7, 4.7, 9):
        for s in (-1, 1):
            beam(m, "bare", (x, s * .02, RIDGE - .055), (x, s * (DEEP - .03), EAVE - .05), .045, .08, bevel=0, cut=9, tint="tan", vary=.14)
    for s in (-1, 1):
        for y in (1.25, 2.5):
            beam(m, "bare", (-4.75, s * y, RIDGE - .042 - y * slope), (4.75, s * y, RIDGE - .042 - y * slope), .05, .025, bevel=0, cut=9, end="none", tint="tan", vary=.1)


def _pole(m, x, y, top):
    beam(m, "paint", (x, y, LOW), (x, y, 1.05), .147, .147, bevel=.014, cut=9, end="none", tint=WHITE, vary=.05)
    beam(m, "bare", (x, y, 1.05), (x + m.rnd(-.02, .02), y, top), .145, .145, bevel=.014, cut=9, tint="tan", vary=.1)
    for s in (-1, 1) if y else ():
        if abs(x + s * .5) < 4.4:
            beam(m, "bare", (x, y, top - .72), (x + s * .55, y, top - .15), .045, .09, bevel=0, cut=9, tint="tan", vary=.1)


def _roof(m):
    """Old tin, no two sheets alike, with what was lying about to hold it down."""
    mix = (("rust", None, .3), ("duct", "#8f8c84", .2), ("seam", "haint", .08), ("seam", "#a8553f", .08))
    for s in (1, -1):
        p = [(s * 4.85, s * DEEP, EAVE), (-s * 4.85, s * DEEP, EAVE), (-s * 4.85, 0, RIDGE), (s * 4.85, 0, RIDGE)]
        with roofs.laid(m, p) as net:
            roofs.corrugated(m, net, None, pitch=.22, high=.014, sheet=.81, long=2.1, mix=mix, ragged=.03, age=.6)
            if s < 0:
                for x, y, t in ((1.9, 1.5, 3), (6.9, 2.2, -5)):
                    with m.at(x, y, .032, turn=t):
                        roofs.corrugated(m, np.array([(-.45, -.55), (.45, -.55), (.45, .55), (-.45, .55)]), None, pitch=.16, high=.012, mix=mix, ragged=0, age=.6)
                for x, y in ((3.6, .8), (8.3, 1.2)):
                    yard_more.tyres(m, 1, x, y, .03, seg=10)
        m.quads("duct", [(np.array(p) + [(0, s * .024, -.03), (0, s * .024, -.03), (0, 0, -.022), (0, 0, -.022)])[::-1]], tint="#8d8a82")
        lip = [(s * 4.84, s * (DEEP - .09), EAVE + .006), (-s * 4.84, s * (DEEP - .09), EAVE + .006), (-s * 4.84, s * (DEEP + .03), EAVE - .022), (s * 4.84, s * (DEEP + .03), EAVE - .022)]
        m.quads("bare", [lip[::-1]], tint="tan")                                # the board one sees past the ragged end of the tin
        beam(m, "bare", (s * 4.84, s * (DEEP + .035), EAVE - .03), (-s * 4.84, s * (DEEP + .035), EAVE - .03), .022, .085, bevel=0, cut=2.5, tint="tan", vary=.1)
        for x in (-4.85, 4.85):
            beam(m, "bare", (x, s * (DEEP + .04), EAVE - .035), (x, 0, RIDGE - .01), .026, .13, bevel=.004, cut=2, tint="tan", vary=.08)
    a, b = np.subtract(roofs.normal([(4.85, DEEP, EAVE), (-4.85, DEEP, EAVE), (4.85, 0, RIDGE)]), 0), roofs.normal([(-4.85, -DEEP, EAVE), (4.85, -DEEP, EAVE), (-4.85, 0, RIDGE)])
    roofs.cap(m, "corrugated", (-4.9, 0, RIDGE + .02), (4.9, 0, RIDGE + .02), a, b, "silver")


def _mango(size):
    """A mango cut out of a board and painted: its outline, and its paint from the bottom layer up."""
    line = "36 91 58 92 79 80 92 57 89 33 75 14 58 7 48 14 34 20 17 35 7 56 13 78"
    edge = curve(np.array((line + " 36 91").split(), float).reshape(-1, 2), 31)[:-1]
    art = shapes(f"#f09a1c {line}; #cf3a2a 50 90 64 89 80 76 90 56 87 34 76 19 70 20 78 38 76 58 66 74 54 82; #e8622a 52 84 66 74 75 58 76 42 70 52 60 68 48 78;"
                 "#f8c340 12 60 18 44 32 29 44 24 34 38 27 54 24 70 18 74; #fbe28a 23 64 26 53 31 60 28 71; #7f9a3c 29 85 37 89 47 89 42 82 32 80")
    place = lambda p: (np.asarray(p, float) - 50) / 100 * size
    return place(edge)[::-1], [(paint, [[(np.asarray(q) - (0, .5)) * size for q in letter] for letter in letters]) for paint, letters in art]


def _sign(m):
    """The word one sees from a moving car: four long boards on the edge of the roof, and a mango as tall as a child."""
    with m.along((0, DEEP - .1), (-1, DEEP - .1)), m.at(.35, 0, 3.52, tip=-5):
        for k in range(4):
            box(m, "paint", (-2.75 - m.rnd(0, .09), -.03 - m.rnd(0, .004), -.43 + .215 * k), (2.75 + m.rnd(0, .09), 0, -.22 + .215 * k), bevel=.006, cut=1.4, tint=GREEN, vary=.07)
        words = lay("MANGOES", "slab", fit=(4.3, .62), fine=.014)
        words = moved(words, .32, 0)
        flat(m, "paint", [("#c2301f", moved(words, .035, -.03)), (GOLD, words)], -.0355)
        for x in (-2.2, -.7, .8, 2.2):
            beam(m, "bare", (x, .02, -.62), (x, .02, .4), .05, .04, up=(0, 1, 0), bevel=.003, tint="tan"), beam(m, "bare", (x, .04, .3), (x, 1.15, -.16), .04, .04, bevel=.003, tint="tan")
        edge, art = _mango(1.3)
        with m.at(-2.6, -.04, .18, lean=4):
            plate(m, "paint", edge, .03, y=-.035, tint="#f09a1c")
            flat(m, "paint", art[1:], -.0375)          # the board has the first coat
            leaf = curve([(-.1, .56), (.04, .78), (.32, .84), (.62, .7), (.38, .6), (.12, .54), (-.1, .56)], 17)[:-1]
            plate(m, "paint", leaf[::-1], .02, y=-.06, tint="#3f8a3c"), flat(m, "paint", [("#9cc25a", [[np.array([(-.04, .6), (.28, .71), (.58, .7), (.28, .685)])[::-1]]])], -.0625)
            tube(m, "bare", [(-.17, -.02, .5), (-.16, -.03, .62), (-.1, -.03, .72)], .02, 5, tint="#6a5436")


# what is for sale ---------------------------------------------------------------------------------------------

ROW = (("red", .9, "MANGO", "1"), ("gold", .9, "HONEY", "2"), ("lime", .42, "LIMES", "4 = 1"), ("passion", .42, "PASSION", "3 = 1"), ("avocado", .9, "AVOCADO", "2"),
       ("green", .9, "FOR PIE", "1"), ("papaya", .84, "PAPAYA", "3"))


def _table(m):
    """One long table, its trays leaning to the road, boards along its front with a word of thanks on them."""
    left, right = 4.04, 4.04 - sum(w + .02 for _, w, *_ in ROW)
    for x in np.linspace(left - .05, right + .05, 4):
        beam(m, "bare", (x, 2.06, -.3), (x, 2.06, 1.12), .09, .09, bevel=0, cut=9, tint="tan"), beam(m, "bare", (x, 2.94, -.3), (x, 2.94, .8), .09, .09, bevel=0, cut=9, tint="tan")
        beam(m, "bare", (x, 2.02, 1.07), (x, 3.0, .74), .05, .1, bevel=0, tint="tan")
    at = left
    for k, (kind, w, name, price) in enumerate(ROW):
        fruit.tray(m, at - w / 2, 2.48, .965, w, .98, kind, heap=.06 if w > .5 else .035, tint=("sand", "tan", "#b9c4b0")[k % 3])
        fruit.card(m, at - w / 2 + m.rnd(-.1, .1), 2.02, 1.34, name, price, turn=m.rnd(-6, 6), tint=(CREAM, GOLD, CREAM, "#bfe0d2")[k % 4])
        at -= w + .02
    wide = left - right
    with m.along((left, 3.0), (right, 3.0)):
        for k in range(3):
            box(m, "paint", (-m.rnd(0, .05), -.024 - m.rnd(0, .004), .13 + .2 * k), (wide + m.rnd(0, .05), 0, .32 + .2 * k), bevel=.005, cut=1.2, tint=PINK, vary=.06)
        flat(m, "paint", [(CREAM, moved(lay("dulces como tu", "lobster", fit=(2.9, .44), fine=.025), 1.95, .42))], -.0305, fade=.95)
    for x, t, kind in ((3.72, 4, "coconut"), (-.72, -6, None)):
        fruit.crate(m, x, 3.4, .02, t, .62, .42, .3, kind, tip=-6)
    for k in range(5):
        fruit.pineapple(m, -.94 + .11 * k, 3.33 + .1 * (k % 2), .06)


def _money(m):
    """The honesty box on its post, and the scale that hangs from the tie."""
    with m.along((-1.72, 3.22), (-2.72, 3.22)):
        beam(m, "paint", (0, .05, LOW), (0, .05, 2.0), .1, .1, bevel=.008, tint=WHITE)
        box(m, "steel", (-.17, -.24, .98), (.17, 0, 1.26), bevel=.012, tint="red"), box(m, "steel", (-.185, -.255, 1.255), (.185, .0, 1.29), bevel=.01, tint="red")
        box(m, "plastic", (-.07, -.256, 1.29), (.07, -.13, 1.292), bevel=0, tint="black")
        flat(m, "paint", [(CREAM, moved(lay("PAY HERE", "marker", fit=(.28, .09), fine=.03), 0, 1.15))], -.2435)
        with m.at(0, -.25, 1.06, tip=90):
            lathe(m, "brass", [(.03, 0), (.03, .02), (0, .022)], seg=8, limit=50, tint="gold")
        tube(m, "iron", [(-.02, -.258, 1.07), (-.02, -.262, 1.115), (.02, -.262, 1.115), (.02, -.258, 1.07)], .005, 4, end="none", tint="silver")
        things.poster(m, 0, 1.72, .78, .56, [("HONESTY", "heavy", .13, "red"), ("BOX", "heavy", .13, "red"), ("the trees can count", "marker", .07, "navy")], CREAM, -2, y=-.03, stuff="paint", back=True, fine=.045)
    _scale(m, -.8, 3.28, 3.0)
    fruit.plantains(m, 3.3, 3.22, 2.98, 3)


def _scale(m, x, y, z):
    """A dial, a hook and a pan on three wires."""
    rod(m, "rope", (x, y, z), (x, y, 2.3), .007, 4, end="none")
    with m.along((x, y), (x - 1, y)), m.at(0, 0, 2.14):
        for s, tip in ((1, 90), (-1, -90)):
            with m.at(0, s * -.045, 0, tip=tip):
                lathe(m, "gloss", [(.15, -.045), (.155, 0), (.15, .012), (.138, .012), (.138, .004)], seg=14, limit=50, tint="#2f7f86"), lathe(m, "smooth", [(.139, .006), (0, .006)], seg=14, tint="white")
        for k in range(10):
            a = math.pi * 2 * k / 12 - 2.3
            box(m, "smooth", (.115 * math.cos(a) - .006, -.054, .115 * math.sin(a) - .006), (.115 * math.cos(a) + .006, -.0525, .115 * math.sin(a) + .006), bevel=0, hide="fbtlr", tint="black")
        beam(m, "iron", (.02, -.056, -.03), (-.07, -.056, .08), .008, .002, up=(0, -1, 0), bevel=0, tint="red")
        rod(m, "chrome", (0, -.02, -.15), (0, -.02, -.24), .008, 5, tint="silver")
        for k in range(3):
            a = k * 2.1
            rod(m, "chrome", (0, -.02, -.23), (.17 * math.cos(a), -.02 + .17 * math.sin(a), -.5), .003, 3, end="none", tint="silver")
        lathe(m, "zinc", [(0, -.56), (.1, -.55), (.18, -.5), (.172, -.5), (.09, -.54), (0, -.548)], 0, -.02, 0, 12, limit=60, tint="silver")


# under the roof -----------------------------------------------------------------------------------------------

def _gaps(joints):
    """The joints between the boards behind the painted tree, as strips: nobody can paint a gap."""
    return [np.array([(x - .006, .3), (x + .006, .3), (x + .006, 2.3), (x - .006, 2.3)]) for x in joints if 5 < x < 7]


def _wall(m):
    """Boards that were a fence, a boat shed and somebody's sign, with a tree painted over them where people see it from the road."""
    paints = ("#cfc6ae", "#b9bfae", "#a9b8b2", "#d9d2bd", "#c9bda0", "#b9ad92", "#a8604e")
    with m.along((-4.3, -3.3), (4.3, -3.3)):
        joints = boards(m, [(0, 2.2), (2.1, 2.26), (4.3, 2.18), (6.6, 2.27), (8.6, 2.2)], .06, [], lambda x: ("bare", m.pick(("sand", "silver", "tan"))) if m.chance(.4) else m.pick(paints), .2, .8, .5, back=True)
        for z, a, b, stuff, paint in ((.45, 0, 8.6, "bare", "tan"), (1.7, 0, 1.78, "bare", "tan"), (1.7, 1.78, 3.39, "paint", "#3a7440"), (1.7, 3.39, 8.6, "bare", "tan")):          # whoever painted the tree went over the rail
            beam(m, stuff, (a, .035, z), (b, .035, z), .07, .1, up=(0, 1, 0), bevel=.005, cut=2.5, tint=paint)
    with m.along((4.3, -3.295), (-4.3, -3.295)):
        art = shapes("#8a6a48 47 0 53 0 53 34 62 52 57 54 50 42 42 55 37 52 47 34; #2f6b3a 20 50 8 62 14 80 30 84 42 96 58 97 70 86 86 82 92 66 82 50 66 52 50 44 34 52;"
                     "#4c8f45 24 62 18 72 30 78 42 88 56 88 66 78 80 74 84 64 72 60 56 64 42 58; " + "; ".join(f"#f09a1c/o {x} {z} 3.4 7" for x, z in ((24, 58), (38, 70), (50, 56), (62, 68), (74, 58), (48, 82), (30, 72), (80, 70))))
        flat(m, "paint", [(p, [[np.asarray(q) * (2.1, 1.75) + (6.0, .42) for q in letter] for letter in letters]) for p, letters in art] + [("-", [_gaps(8.6 - joints)])], .003, fade=.9)
        for k in range(2):
            box(m, "paint", (.95 - m.rnd(0, .08), -.1, 1.52 + .29 * k), (4.75 + m.rnd(0, .08), -.076, 1.8 + .29 * k), bevel=.004, cut=1.5, tint=CREAM, vary=.05)
        flat(m, "paint", [("#c2301f", moved(lay("EL MANGAL", "western", fit=(3.4, .4), fine=.03), 2.85, 1.8))], -.1035, fade=1.)
    with m.along((-4.3, -3.3), (4.3, -3.3)):
        flat(m, "paint", [("#efe7d2", moved(lay("PICK YOUR OWN", "heavy", fit=(2.9, .42), fine=.04), 2.3, 1.55))], -.0285, fade=.72)


def _inside(m):
    """A shelf of jars, a bench for sorting, the hammock, and the chair nobody sits in."""
    with m.along((4.3, -3.3), (-4.3, -3.3)):
        for x in (.8, 2.5, 4.1):
            beam(m, "bare", (x, 0, 1.12), (x, -.24, 1.24), .03, .05, bevel=.003, tint="tan")
        box(m, "bare", (.5, -.3, 1.26), (4.4, 0, 1.29), bevel=.004, cut=1.3, tint="sand")
        for k in range(11):
            x, fill = .7 + .33 * k + m.rnd(-.02, .02), ("#e08a1c", "#d9a53a", "#b9441f", "#e9b23a")[k % 4]
            lathe(m, "gloss", [(.05, 0), (.055, .02), (.055, .11), (.042, .135)], x, -.15, 1.291, 7, limit=60, tint=fill)
            lathe(m, "canvas", [(.066, .125), (.05, .15), (0, .155)], x, -.15, 1.291, 7, limit=60, tint=("red", CREAM, "royal")[k % 3])
    furniture.hammock(m, (-4.24, -2.9, 1.6), (-.08, -.5, 1.62), .55, 1.15, "#2f8f8a", CREAM, "plain", "coral")
    for x, y, t, kind in ((2.9, .9, 4, "red"), (2.2, .85, -7, None), (1.5, .95, 9, None)):
        fruit.crate(m, x, y, .0, t, .56, .4, .3, kind)
    things.plastic_chair(m, -.75, 1.0, 0, 160)
    with m.along((-.75, 1.42), (-1.75, 1.42)), m.at(0, 0, .0, tip=-7):
        things.chalk_menu(m, 0, .62, .46, .4, "GONE", (("PICKING", ""), ("back at 4", "")))
    things.party_lights(m, [(4.6, 3.62, 2.92), (0, 3.62, 2.95), (-4.6, 3.62, 2.92)], .14, ("#ffdf9e",), .62)


# round it -----------------------------------------------------------------------------------------------------

def _seedlings(m):
    """Three steps of young trees at the left end, for people who want to wait seven years."""
    for k, (x, z) in enumerate(((4.5, .74), (4.78, .46), (5.06, .18))):
        for y0, y1 in ((-2.5, -.52), (-.5, 1.7)):
            box(m, "bare", (x - .14, y0, z - .035), (x + .14, y1, z), bevel=.004, tint="tan", vary=.1)
        for y in (-2.3, -.5, 1.5):
            box(m, "cinder", (x - .1, y - .2, -.03), (x + .1, y + .2, z - .04), bevel=0, hide="b", tint=("silver", "grey")[k % 2])
        for y in np.arange(-2.3, 1.6, .46 + .05 * k):
            fruit.seedling(m, x + m.rnd(-.03, .03), y + m.rnd(-.05, .05), z, m.rnd(.42, .66), m.rnd(.15, .2))


def _roadside(m):
    """Pots at the corner and the board that stands in the grass."""
    for x, y, plant, kind, wide in ((4.62, 2.25, "croton", "barrel", .5), (5.02, 2.72, "agave", "concrete", .36), (4.5, 2.9, "bromeliad", "clay", .26)):
        with m.at(x, y):
            gardens.potted(m, plant, kind, wide, plain=True)
    with m.along((4.85, 3.7), (3.9, 3.95)), m.at(0, 0, 0, lean=-3, tip=-3):
        for s in (-.22, .22):
            beam(m, "bare", (s, .02, LOW), (s, .02, 1.18), .05, .03, up=(0, -1, 0), bevel=.003, tint="tan")
        things.poster(m, 0, .83, .74, .66, [("TREES", "slab", .12, "#1f5140"), ("15", "slab", .17, "#d3402a"), ("plant one, wait", "marker", .055, "navy")], "#bfe0d2", 0, y=-.0, stuff="paint", back=True, fine=.045)


def _windfall(m):
    """What falls in an orchard and is not swept up: long leaves, green, gold and brown, and the mangoes that rolled off the table."""
    spots = [m.dice.uniform((-4.7, 3.1), (4.9, 3.95), (45, 2)), m.dice.uniform((-4.7, -3.95), (4.7, -3.4), (45, 2)), m.dice.uniform((-3.9, -2.9), (4.1, 1.8), (20, 2))]
    things.scatter(m, np.concatenate(spots), ("#5c7a3a", "#a8903f", "#b0782f", "#7a5230", "#c9a84a", "#8a6a3a"), .17, .048)
    ready = fruit.kits(m, "red", 2)
    for x, y in ((1.35, 3.42), (1.62, 3.66), (2.9, 3.3), (-1.3, 3.75), (-2.3, 3.45)):
        m.place(m.pick(ready), [(x, y, 0, m.rnd(0, 360), m.rnd(.9, 1.05))], vary=.08)


def _behind(m):
    """What the orchard side shows: the ladder, the long pole with its basket, tins, a water drum and the sacks."""
    for s in (-1, 1):
        beam(m, "bare", (1.6 + s * .36, -4.05, -.1), (1.6 + s * .13, -3.2, 2.75), .05, .07, bevel=.005, tint="tan")
    for k in range(7):
        t = .1 + k * .125
        beam(m, "bare", (1.6 - .36 + .23 * t, -4.05 + .85 * t, -.1 + 2.85 * t), (1.6 + .36 - .23 * t, -4.05 + .85 * t, -.1 + 2.85 * t), .05, .03, bevel=0, tint="tan")
    rod(m, "bare", (.35, -3.95, 0), (.75, -3.17, 2.86), .018, 6, tint="sand")                          # both lean on the top of the wall
    with m.at(.75, -3.17, 2.82):
        lathe(m, "wicker", [(0, -.05), (.03, -.05), (.1, 0), (.12, .14), (.11, .14), (.08, .01), (0, 0)], seg=9, limit=50, tint="tan")
    yard_more.drum(m, -3.6, -3.75, 0, tint="#5b7355", plain=True), props.prop(m, "wateringcan", -3.0, -3.7, 0, turn=40, light=True)
    for k, (x, z, t) in enumerate(((-1.9, 0, 3), (-1.25, 0, -4), (-1.6, .31, 6))):
        fruit.crate(m, x, -3.66, z, t, .6, .4, .3, ends=("#b4564a", "#4f9f9c", WHITE)[k])
    with m.along((-4.3, -3.34), (4.3, -3.34)):
        with m.at(1., 0, 0):
            gardens.weeds(m, 7.2, .7, plain=True)

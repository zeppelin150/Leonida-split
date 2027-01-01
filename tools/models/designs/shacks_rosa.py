"""DE ROSA: what the last storm left of a pink house, mended with doors, road signs, tin and two tarpaulins, and never closed for a day.

One corner at the back is gone; she cooks outdoors there now. A tin rose as wide as a man is tall grows out through the roof.
"""
import math

import numpy as np

from parts import cloth, gardens, porch, props, roofs, yard_more
from parts.doors import Door
from parts.wear import stain
from shop.colour import shade
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, panel, plate, rod, tube

from . import shacks_kitchen as kitchen
from . import shacks_things as things
from .shacks_base import DOOR, FLOOR, FRONT, HATCH, MIDDLE, SILL, THING, boards, curve, cut, deck, sheet, step

LEFT, RIGHT, BACK, TURN, CORNER = 3.8, -3.75, -3.3, -1.5, -1.6      # the back wall stops at x CORNER and the right one at y TURN: between them is nothing
RIDGE, RISE = -1.05, 1.1
PINK, GREY = "#e06e96", ("bare", "#c9c2b4")
ODD = (PINK, PINK, "#eb9bb6", "#c9527e", GREY, GREY, PINK, "haint", GREY, "#e9d9b0", PINK)
TIN = (("rust", None, .26), ("duct", "#8f8c84", .2), ("seam", "#e0638f", .2), ("seam", "#4f9bb0", .08))
MENU = (("SANCOCHO", "8"), ("PARGO", "11"), ("YUCA", "3"), ("ARROZ", "3"), ("CAFE", "1"), ("CERVEZA", "4"))


def eave(x):
    """How high the front and back walls are at x: the house has sunk in the middle."""
    return float(np.interp(x, (RIGHT, 0, LEFT), (2.82, 2.66, 2.86)))


def odd(m):
    """Boards as they came, two or three of a kind: some of the old pink, some grey, some from other people's houses."""
    last = [PINK]

    def paint(x):
        if m.chance(.58):
            last[0] = m.pick(ODD)
        return last[0]
    return paint


def draw(m):
    deck(m, RIGHT, LEFT, BACK, age=.95, tint="silver")
    porch.deck(m, RIGHT - .02, BACK + .04, CORNER, TURN, FLOOR, "x", tint="silver", age=.95, joists=False, wide=.16)      # where the corner was
    step(m, -.9, 1.3)
    shell(m)
    front(m)
    roof(m)
    signs(m)
    with m.at(-2.55, .5, 3.2):
        rose(m)
    lean_to(m)
    on_the_deck(m)
    behind(m)


# walls and roof -----------------------------------------------------------------------------------------------

def shell(m):
    """Tin on one side, boards on the other as far as they go, and the two walls she put up where the corner was."""
    foot = FLOOR - .03
    with m.along((LEFT, BACK), (LEFT, FRONT)):
        ends = [(0, foot), (4.5, foot), (4.5, eave(LEFT)), (2.25, eave(LEFT) + RISE), (0, eave(LEFT))]
        panel(m, "dark", ends, [], .002, 9., upright=True, tint="charcoal")
        with m.at(tip=90):
            roofs.corrugated(m, np.array(ends), "#d8cfc2", pitch=.1, mix=TIN, ragged=.05, age=.9)
        _score(m, 2.5, 1.62)
    beam(m, "bare", (LEFT + .01, BACK - .01, foot), (LEFT + .01, BACK - .01, eave(LEFT) - .03), .1, .09, bevel=.006, tint="grey")       # over the ends of the tin
    beam(m, "bare", (LEFT + .02, FRONT + .004, foot), (LEFT + .02, FRONT + .004, eave(LEFT) - .03), .06, .06, bevel=.005, tint="silver")
    with m.along((RIGHT, FRONT), (RIGHT, BACK)), m.at(1.35, -.034, FLOOR + 1.62, lean=3):                     # the soup is round the back
        arrow = [(-.95, -.2), (.55, -.2), (.55, -.34), (.98, 0), (.55, .34), (.55, .2), (-.95, .2)]
        plate(m, "paint", arrow, .02, y=-.02, tint="#f3e4d0", vary=.05)
        flat(m, "wallpaint", [("red", moved(lay("SANCOCHO", "marker", fit=(1.4, .26), fine=.03), -.12, 0))], -.0215, fade=1.)
    pieces = [((RIGHT, FRONT), (RIGHT, TURN), [(0, eave(RIGHT)), (2.25, eave(RIGHT) + RISE), (2.7, eave(RIGHT) + RISE - .22)]),
              ((RIGHT, TURN), (CORNER, TURN), [(0, eave(RIGHT) + RISE - .5), (CORNER - RIGHT, eave(CORNER) + RISE - .5)]),
              ((CORNER, TURN), (CORNER, BACK), [(0, eave(CORNER) + RISE - .22), (TURN - BACK, eave(CORNER))])]
    for a, b, tops in pieces:
        with m.along(a, b):
            _ragged(m, tops)
    beam(m, "bare", (RIGHT - .012, TURN - .012, foot), (RIGHT - .012, TURN - .012, eave(RIGHT) + RISE - .3), .08, .08, bevel=.006, tint="grey")          # where she cut it off
    door = Door(.84, 2., "plank", "haint", trim="white")
    with m.along((CORNER, BACK), (LEFT, BACK)):
        tops = [(x - CORNER, eave(x)) for x in (CORNER, 0, LEFT)]
        _ragged(m, tops, [cut(door, 3.912, FLOOR)])
        with m.at(3.912, 0, FLOOR):
            door.draw(m)
        _patch(m, 1.6, FLOOR + 1.35, 1.5, 1.05, "ply", None, -2)
        for k, (text, z) in enumerate((("SEGUIMOS", .24), ("AQUI", -.2))):
            flat(m, "wallpaint", [("white", moved(lay(text, "marker", fit=(1.25, .36), fine=.03), 1.6 + .04 * k, FLOOR + 1.35 + z, 2))], -.0495, fade=1.)


def _ragged(m, tops, holes=()):
    """A wall of odd boards, and the dark behind it."""
    tops = np.asarray(tops, float)
    low = tops[:, 1].min() if len(tops) > 2 and tops[1, 1] < tops[0, 1] else 9.              # a line that sags would bend the panel inwards
    for y, flip in ((.002, False), (.006, True)):
        panel(m, "dark", [(tops[0, 0], FLOOR), (tops[-1, 0], FLOOR), *(np.minimum(tops[::-1], (99, low)) - (0, .008))], holes, y, 9., upright=True, flip=flip, tint="charcoal")
    boards(m, tops, FLOOR - .04, holes, odd(m), wide=.19, age=.85, loose=.6)


def _patch(m, x, z, w, h, stuff, tint, turn=0., out=.03):
    """Something flat nailed over a hole, with rust running from its nails. Its face is 1.6 cm further out than `out`."""
    with m.at(x, -out, z, lean=turn):
        box(m, stuff, (-w / 2, -.016, -h / 2), (w / 2, 0, h / 2), bevel=.003, hide="f", tint=tint)
        for s in (-1, 1):
            for t in (-1, 1):
                stain(m, "rustrun", s * (w / 2 - .05), t * (h / 2 - .05) + .01, .035, .2, .9, y=-.016)


def _score(m, x, z):
    """She keeps count."""
    _patch(m, x, z, 1.75, 1.3, "paint", "#f0e7d6", 1.5, .035)
    for text, side, high, at, paint in (("ROSA", -1, .3, .3, "red"), ("STORMS", -1, .22, -.2, "navy"), ("7", 1, .36, .3, "red"), ("0", 1, .32, -.2, "navy")):
        word = lay(text, "marker", fit=(1.05 if side < 0 else .3, high), fine=.03)
        flat(m, "wallpaint", [(paint, moved(word, x + (-.25 if side < 0 else .62), z + at, 2))], -.0535, fade=1.)
    for s in (-.5, .5):
        stain(m, "drip", x + s, z - .3, .3, .8, .6, y=-.0535)


def roof(m):
    """Tin from four other roofs over a ridge that has sunk, with a slope missing at the back."""
    slope, over = RISE / (FRONT - RIDGE), .36
    for a, b, side in ((LEFT + .28, 0, 1), (0, RIGHT - .28, 1), (0, LEFT + .28, -1), (CORNER - .12, 0, -1)):
        y = FRONT + over if side > 0 else 2 * RIDGE - FRONT - over
        za, zb = eave(a) + .1, eave(b) + .1
        p = [(a, y, za - slope * over), (b, y, zb - slope * over), (b, RIDGE, zb + RISE), (a, RIDGE, za + RISE)]
        with roofs.laid(m, p) as flat_:
            roofs.corrugated(m, flat_, "#cfc8ba", pitch=.1, high=.012, mix=TIN, ragged=.03, age=.8)
        under = [(min(max(x, RIGHT - .23), LEFT + .23), y_, z - .035) for x, y_, z in p]              # inside the boards up the gables
        with roofs.laid(m, under) as flat_:
            lining = [(*q, 0) for q in flat_]
            m.quads("bare", [lining[::-1], lining], tint="tan")                                       # from above it shows where a sheet of tin ends early
        beam(m, "bare", np.array(p[0]) + (0, side * .035, -.062), np.array(p[1]) + (0, side * .035, -.062), .05, .15, bevel=.004, tint=("tan", "silver")[side > 0], vary=.1)
        roofs.tails(m, p[0], p[1], slope, over, tint="grey")
    _ridge(m)
    for x in (LEFT + .26, RIGHT - .26):                                                            # boards up the gables
        for s, far in ((1, 2.6), (-1, 2.6 if x > 0 else .5)):
            z = eave(x) + RISE + .04
            at = x + .002 * s + math.copysign(.006, x)                                             # round the edge of the tin and up to its crests
            beam(m, "paint", (at, RIDGE + s * far, z - slope * far + .008), (at, RIDGE, z + .008), .042, .166, bevel=.004, tint=PINK, vary=.1)
    a, b, y = RIGHT - .28, CORNER - .12, RIDGE - .004                                               # over the missing corner one sees in under the tin
    za, zb = eave(a) + .1 + RISE, eave(b) + .1 + RISE
    m.quads("bare", [[(a, y, za - .06), (b, y, zb - .06), (b, y, zb + .03), (a, y, za + .03)]], tint="tan")
    loft = [(RIGHT + .02, y + .004, za - .6), (b, y + .004, zb - .6), (b, y + .004, zb - .05), (RIGHT + .02, y + .004, za - .05)]
    m.quads("dark", [loft, loft[::-1]], tint="charcoal")                                           # and over the tarpaulin into the loft; its back shows between the boards
    z = eave(CORNER) + .1 + RISE
    beam(m, "bare", (CORNER - .13, 2 * RIDGE - FRONT - over, z - .06 - slope * (FRONT + over - RIDGE)), (CORNER - .13, RIDGE, z - .06), .035, .14, bevel=.004, tint="tan")
    beam(m, "bare", (RIGHT - .2, RIDGE - .02, eave(RIGHT) + RISE + .17), (CORNER + .3, RIDGE - .02, z + .09), .09, .05, bevel=.005, tint="silver")      # a plank to hold the tarpaulin
    _weights(m, slope)


def _weights(m, slope):
    """What keeps it all from flying off."""
    for x, y in ((1.2, .2), (2.9, -.3), (-.4, .5)):
        with m.at(x, y, eave(x) + .13 + RISE - slope * abs(y - RIDGE), tip=-math.degrees(math.atan(slope))):
            if x > 2:
                yard_more.tyres(m, 1, 0, 0, 0)
            else:
                box(m, "block", (-.2, -.1, 0), (.2, .1, .19), bevel=.01, hide="b", tint="silver")


def _ridge(m):
    """Flat tin bent over the ridge in two lengths, each with its end closed."""
    for a, b in ((LEFT + .3, 0), (0, RIGHT - .3)):
        za, zb = eave(a) + .1 + RISE, eave(b) + .1 + RISE
        for s in (1, -1):
            q = [(a, RIDGE, za + .035), (b, RIDGE, zb + .035), (b, RIDGE + s * .2, zb - .06), (a, RIDGE + s * .2, za - .06)]
            low = [(x, y, z_ - .012 * (y == RIDGE)) for x, y, z_ in q]                                 # its two sides meet at the edge
            m.quads("seam", [q[::-s], low[::s]], tint="silver", vary=.1)
            far, end = (0, 3) if a > 0 else (1, 2), (a, za) if a else (b, zb)
            m.put("bare", np.array([q[far[0]], q[far[1]], (end[0], RIDGE, end[1] - .06)]), [(0, 1, 2), (2, 1, 0)], tint="tan")


# the front ----------------------------------------------------------------------------------------------------

def front(m):
    hx, dx = LEFT - MIDDLE, LEFT - DOOR
    w, h = HATCH
    u = THING(w, h, kitchen.hatch, back=[(kitchen.shelf, -2.5, -1.6, dict(rows=(kitchen.tins, kitchen.plates), stuff="bare", low=.3, high=1.1)), (brazier, -1.3, .5), (kitchen.pans, .75, 1.5, dict(z=1.05)), (kitchen.doorway, 1.75, 2.4, dict(paint=("haint", PINK)))],
              wall="#e8a9ae", dado="#8d7f78", trim="#f3e4d0", top=("bare", "sand"), legs="post", leg="grey", lamps=(kitchen.bare(-.5, .55, .95), kitchen.bare(1.3, .8, .88)), goods=(_counter,), flap=_flap, high=1.27)
    door = Door(1.08, 2.04, "panel", "#4f9bb0", trim="#f3e4d0")
    with m.along((LEFT, FRONT), (RIGHT, FRONT)):
        _ragged(m, [(LEFT - x, eave(x)) for x in (LEFT, 0, RIGHT)], [cut(u, hx, FLOOR + SILL), cut(door, dx, FLOOR)])
        with m.at(hx, 0, FLOOR + SILL):
            u.draw(m)
        with m.at(dx, 0, FLOOR):
            door.draw(m)
        for x, paint in ((.06, PINK), (7.49, "grey")):
            beam(m, "paint", (x, -.04, FLOOR - .03), (x + .03, -.05, 2.78), .12, .05, up=(0, -1, 0), bevel=.005, tint=paint)
        with m.at(1.79, -.034, FLOOR + 1.42, lean=45 + 4):                                         # a warning, and a patch
            box(m, "steel", (-.215, -.008, -.215), (.215, 0, .215), bevel=.003, hide="f", tint="#e9b41e")
            edge = np.array([(-.19, -.19), (.19, -.19), (.19, .19), (-.19, .19)])
            flat(m, "gloss", [("black", [[edge, edge[::-1] * .93]])], -.0095)
            flat(m, "gloss", [("black", moved(lay("BUMP", "block", fit=(.4, .1), fine=.03), 0, 0, 45))], -.0095)
        stain(m, "rustrun", 1.8, FLOOR + 1.14, .1, .5, .8, y=-.026)
        _fridge_door(m, 7.16, FLOOR + .01)
        for x in (1.72, 7.14):                                                                    # the lamps of the car whose seat is under the blue tarpaulin
            with m.at(x, -.03, 2.5, tip=64):
                lathe(m, "chrome", [(0, 0), (.06, .0), (.1, .05), (.115, .1), (.115, .125), (.1, .125)], seg=12, limit=50, tint="silver")
                lathe(m, "lamp", [(.1, .12), (.06, .135), (0, .14)], seg=12, limit=80, tint="#ffe9bd")
        _patch(m, 5.6, FLOOR + .42, .9, .55, "steel", "#4f9bb0", 3)
        _patch(m, 3.3, FLOOR + .38, .62, .5, "ply", None, -4)


def brazier(m, x0, x1):
    """Blocks, an oven shelf and a fire: the kitchen since the storm."""
    for x in (x0 + .2, x1 - .2):
        for z in (-1., -.8, -.6, -.4):
            box(m, "block", (x - .2 + m.rnd(-.01, .01), -.5, z), (x + .2, -.08, z + .19), bevel=0, hide="bf", tint="silver")
    box(m, "rust", (x0 + .02, -.54, -.2), (x1 - .02, -.05, -.18), bevel=0, hide="f")
    m.quads("lamp", [[(x0 + .42, -.45, -.5), (x1 - .42, -.45, -.5), (x1 - .42, -.1, -.5), (x0 + .42, -.1, -.5)]], tint="#ff6a1e")
    for x, r, h, stuff in ((x0 + .32, .19, .26, "iron"), (x0 + .82, .16, .12, "chrome"), (x1 - .32, .17, .2, "iron")):
        lathe(m, stuff, [(r * .9, -.18), (r, -.15), (r, h - .18), (r * .94, h - .18), (r * .9, h - .25), (0, h - .25)], x, -.3, 0, 12, limit=50, tint="charcoal" if stuff == "iron" else "silver")
    stain(m, "soot", (x0 + x1) / 2, .78, 2.2, 1.5, .95)


def _flap(m):
    """A sheet of somebody's roof, held up with a stick."""
    w, h = HATCH

    def tin(m):
        with m.at(tip=90):
            roofs.corrugated(m, np.array([(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)]), "#cfc8ba", pitch=.1, mix=TIN, ragged=.01, age=.9, under="foot")
        panel(m, "rust", [(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)], y=.003, flip=True, upright=True, tint="#b9a692")
        edge = [(-w / 2, .003, -h + .006), (w / 2, .003, -h + .006), (w / 2, -.026, -h + .006), (-w / 2, -.026, -h + .006)]
        m.quads("dark", [edge, edge[::-1]], tint="charcoal")                     # under the waves of its edge
        for z in (-h + .03, -.1):
            beam(m, "bare", (-w / 2, .016, z), (w / 2, .016, z), .07, .045, up=(0, 1, 0), bevel=.003, tint="tan")
        for x in (-w / 2 + .01, w / 2 - .01):
            beam(m, "bare", (x, .012, -h), (x, .012, 0), .045, .05, up=(0, 1, 0), bevel=.003, tint="tan")
    kitchen.raised(m, w, h, 74, tin, props="none")
    beam(m, "bare", (1.5, -.2, .0), (1.32, -1.2, .98), .035, .035, bevel=.003, tint="tan")
    beam(m, "bare", (-1.9, -.2, .0), (-1.84, -1.2, .98), .03, .04, bevel=.003, tint="silver")


def _counter(m):
    things.spread(m, [(-2., _roses), (-1.4, things.boat, dict(turn=-15, tint=PINK)), (-.9, things.sauces, dict(inks=("red", "#e0a92c", "#5f7a2a"))), (-.1, things.beer), (.1, things.beer, dict(tint="#23402a")), (.75, things.limes, dict(bowl="chalk")), (1.85, things.tips), (2.1, _roses)])


def _roses(m, x, y, r=.05, n=4):
    """Roses in a coffee tin."""
    lathe(m, "zinc", [(r, 0), (r, .13), (r * .9, .13), (0, .11)], x, y, .002, 9, limit=60, tint="clean")
    lathe(m, "smooth", [(r * 1.02, .03), (r * 1.02, .1)], x, y, .002, 9, limit=60, tint="red")
    for k in range(n):
        a = k * 2.4 + m.rnd(0, .5)
        tip = np.array([x + math.cos(a) * r * 1.3, y + math.sin(a) * r * 1.3, m.rnd(.22, .32)])
        rod(m, "smooth", (x, y, .1), tip, .004, 4, end="none", tint="#3f6b34")
        lathe(m, "smooth", [(0, -.012), (.022, 0), (.03, .022), (.02, .034), (.008, .024), (0, .034)], *tip, 7, limit=90, tint=m.pick(("#d3203f", "#ef5d93", "#d3203f")), vary=.1)
        leaf = np.array([(0, 0, 0), (.02, .012, .004), (.045, 0, -.004), (.02, -.012, .004)])
        with m.at(*(tip * .75 + np.array((x, y, .1)) * .25), turn=k * 130):
            m.quads("smooth", [leaf, leaf[::-1]], tint="#3f6b34")


def _fridge_door(m, x, z):
    """The menu is on the door of a fridge the sea took the rest of."""
    with m.at(x, -.09, z, tip=-3.5, lean=2):
        box(m, "gloss", (-.27, -.05, 0), (.27, .01, 1.42), bevel=.02, tint="#bfe0d2")
        rod(m, "chrome", (-.21, -.075, .5), (-.21, -.075, .78), .011, 6, tint="silver")
        things.written(m, MENU, .42, 1.34, .068, .165, "marker", "black", "red", y=-.0515, stuff="gloss")
        stain(m, "rustwide", 0, .3, .5, .3, .9, y=-.0505)


# two doors and a rose -----------------------------------------------------------------------------------------

def signs(m):
    """Her name on two house doors, laid on their sides along the edge of the roof."""
    for x, z, lean, paint, ink, text in ((-2.38, 3.42, 2.6, "#f3e4d0", "#d3203f", "DE"), (-.3, 3.46, -1.8, "#4f9bb0", "white", "ROSA")):
        with m.along((0, 1.42), (-1, 1.42)), m.at(x, 0, z, lean=lean, tip=-7):
            _door_on_its_side(m, paint)
            word = lay(text, "hand", fit=(1.62, .6), fine=.018)
            flat(m, "paint", [(shade(ink, .5), moved(word, .022, -.02)), (ink, word)], -.0348)
            stain(m, "drip", m.rnd(-.6, .6), .02, .3, .42, .5, y=-.0348)
    with m.along((0, 1.42), (-1, 1.42)):
        for x in (-3.1, -1.5, -1.1, .5):
            beam(m, "bare", (x, .03, 2.62), (x + m.rnd(-.06, .06), .1, 3.84), .07, .045, up=(0, -1, 0), bevel=.004, tint="tan", vary=.1)


def _door_on_its_side(m, paint, long=2.03, wide=.84):
    """A panelled door lying along x about its middle, its knob still on it."""
    a, b = long / 2, wide / 2
    box(m, "paint", (-a, -.024, -b), (a, .012, b), bevel=.004, tint=shade(paint, .86), vary=.04)
    for z in (-b + .055, b - .055):
        box(m, "paint", (-a, -.033, z - .055), (a, -.024, z + .055), bevel=.003, hide="f", tint=paint, vary=.05)
    for x in (-a + .09, -.16, a - .06):
        box(m, "paint", (x - .06, -.033, -b + .11), (x + .06, -.024, b - .11), bevel=.003, hide="ftb", tint=paint, vary=.05)
    with m.at(.08, -.033, -b + .055, tip=90):
        lathe(m, "brass", [(.03, 0), (.018, .012), (.018, .03), (.034, .045), (.026, .07), (0, .075)], seg=9, limit=60, tint="gold")
    m.quads("chips", [[(-a, -.0362, -b), (a, -.0362, -b), (a, -.0362, -b + .11), (-a, -.0362, -b + .11)]], np.array([(0, 0), (long, 0), (long, .11), (0, .11)]) + m.dice.uniform(0, 5, 2), fade=(.75, .6, .5, .6))


def rose(m):
    """A stem of pipe, leaves cut from a car's bonnet, and petals of roofing tin beaten over a knee."""
    stem = curve([(0, 0, -.3), (-.06, .02, .5), (.08, .05, 1.0), (-.02, .26, 1.5)], 11)
    tube(m, "gloss", stem, [.06, .06, .055, .055, .05, .05, .05, .045, .045, .045, .04], 7, tint="#2f6b3c")
    for k, (at, turn, size) in enumerate(((3, 25, .62), (5, 200, .7), (7, 330, .5))):
        with m.at(*stem[at], turn=turn, lean=-24):
            _leaf(m, size)
    for k in range(6):                                                        # thorns, made from nails as long as a hand
        p, a = stem[2 + k], k * 2.2
        rod(m, "steel", p, p + np.array([math.cos(a) * .15, math.sin(a) * .15, .05]), .016, 4, taper=.1, tint="#2f6b3c")
    with m.at(*stem[-1], tip=-62, lean=6):
        for n, base, far, high, wide, paint in ((6, .16, .74, .2, 1.25, "#f06a9a"), (5, .12, .56, .36, 1.35, "#e23c6b"), (4, .07, .36, .46, 1.5, "#cf1f4c"), (3, .03, .2, .5, 1.7, "#a8123b")):
            for k in range(n):
                with m.at(turn=360 * (k + .5 * (n % 2)) / n + m.rnd(-7, 7)):
                    _petal(m, base, far, high, 2 * math.pi / n * wide / 2, shade(paint, m.rnd(.86, 1.1)))
        lathe(m, "gloss", [(0, .3), (.06, .36), (.07, .46), (.03, .53), (0, .5)], seg=7, limit=80, tint="#8a0f30")
        for k in range(5):
            with m.at(turn=72 * k), m.at(.05, 0, -.03, turn=0, lean=18):
                _leaf(m, .5)


def _petal(m, base, far, high, half, paint, rows=4, cols=5):
    """One sheet of tin: narrow at its foot, hollow, its lip rolled outwards. Both sides, for it is seen from all round."""
    s, t = np.meshgrid(np.linspace(0, 1, rows + 1), np.linspace(-1, 1, cols + 1), indexing="ij")
    r = base + (far - base) * s ** .85 * (1 - .22 * t ** 2 * s)
    a = half * t * (.45 + .55 * np.sin(np.pi * np.minimum(s * .62 + .08, .5)))
    up = high * np.sin(np.pi * np.minimum(s * .7, .62)) - .16 * (s ** 4) * (1 + .4 * t ** 2) + .05 * t ** 2 * s + m.dice.normal(0, .008, s.shape)
    net = np.stack([r * np.cos(a), r * np.sin(a), up], -1)
    sheet(m, "steel", net[:, ::-1], paint, shade(paint, .7))


def _leaf(m, long):
    """A leaf of sheet steel, folded along its middle, its tip curling down."""
    t = np.linspace(0, 1, 6)
    half, drop = .27 * long * np.sin(np.pi * t ** .8), -.25 * long * t ** 2
    net = np.stack([np.stack([t * long, s * half, drop + .22 * half * abs(s)], -1) for s in (1, 0, -1)], 1)
    sheet(m, "steel", net, "#4c8a45", "#2f6b3c")


# outdoors -----------------------------------------------------------------------------------------------------

def pole(m, x, y, top, slip=(0., 0.), r=.045):
    tube(m, "bare", [(x, y, FLOOR - .05), (x + slip[0] * .4, y + slip[1] * .5, FLOOR + top * .45), (x + slip[0], y + slip[1], FLOOR + top)], (r, r * .92, r * .8), 7, tint="tan", vary=.12)


def lean_to(m):
    """One blue tarpaulin for the customers and an orange one for the cook."""
    pole(m, -3.72, 3.72, 2.2, (-.12, .05)), pole(m, -.42, 3.78, 2.32, (.1, -.06))
    cloth.tarp(m, [(-3.9, 3.8, 2.52), (-.28, 3.74, 2.64), (-.1, 1.5, 2.78), (-3.95, 1.5, 2.86)], .2, "royal", n=8, edge=7., ties=[(-3.98, 3.98, FLOOR), (-.1, 3.98, FLOOR), (-.05, 1.4, 2.8), (-3.95, 1.35, 2.86)])
    pole(m, -3.8, -3.72, 1.9, (.05, .04)), pole(m, CORNER + .1, -3.8, 2.0, (-.06, .05))
    cloth.tarp(m, [(-4.0, -.9, 3.98), (CORNER + .2, -.9, 3.9), (CORNER + .2, -3.85, 2.3), (-3.95, -3.85, 2.2)], .1, "orange", n=8, edge=9.)


def on_the_deck(m):
    for x, draw_ in ((-2.56, _tyre_stool), (-1.28, _crate_stool), (0, _block_stool), (1.28, _old_stool)):
        with m.at(x, 2.25 + m.rnd(-.07, .07), FLOOR, turn=m.rnd(-25, 25)):
            draw_(m)
    with m.at(-3.3, 3.05, FLOOR, turn=-82):
        _car_seat(m)
    with m.at(-2.45, 3.1, FLOOR, turn=8):
        _ironing_board(m)
    with m.at(0, 0, FLOOR):                                                   # the floor has been mended too
        box(m, "ply", (.9, 2.05, 0), (2.3, 3.1, .014), bevel=.003, hide="b", tint="sand")
        box(m, "steel", (1.9, 2.95, .014), (3.1, 3.62, .019), bevel=0, hide="b", tint="#2f7a55")
        with m.at(2.5, 3.285, .0205, tip=-90, lean=180):
            flat(m, "gloss", [("white", [*lay("PUNTA CARACOL", "small", fit=(1.05, .16), fine=.03), *moved(lay("2", "small", high=.15, fine=.03), 0, -.22)])], 0)
    for x, y in ((3.45, 1.55), (2.2, 1.48), (3.55, 3.6), (3.2, 3.75)):
        with m.at(x, y, FLOOR):
            gardens.potted(m, "geranium", m.pick(("tin", "bucket", "tin")), plain=True)
    _headboard(m, -3.85, -2.5, 3.9)
    beam(m, "paint", (-2.45, 3.9, FLOOR + .74), (-.5, 3.93, FLOOR + .42), .12, .03, up=(0, 1, 0), bevel=.004, tint="#4f9bb0"), beam(m, "bare", (-1.5, 3.88, FLOOR), (-1.47, 3.88, FLOOR + .72), .07, .07, bevel=.005, tint="tan")
    props.prop(m, "cat", 2.55, 1.75, FLOOR, turn=-35, light=True)


def _tyre_stool(m):
    yard_more.tyres(m, 3, 0, 0, 0, r=.29, wide=.19, loose=.03)
    lathe(m, "ply", [(0, .57), (.24, .57), (.24, .59), (0, .59)], seg=12, limit=50, tint="sand")
    lathe(m, "canvas", [(.2, .59), (.22, .62), (.2, .66), (0, .67)], seg=10, limit=60, tint="#4f9bb0")


def _crate_stool(m):
    things.crates(m, 0, 0, 0, 2, 4, ("red", "yellow"))
    box(m, "canvas", (-.2, -.15, .6), (.2, .15, .66), bevel=.02, hide="b", tint=PINK)


def _block_stool(m):
    for s in (-1, 1):
        box(m, "block", (s * .11 - .095, -.2, 0), (s * .11 + .095, .2, .4), bevel=.008, hide="b", tint="silver")
    box(m, "block", (-.2, -.1, .4), (.2, .1, .59), bevel=.008, tint="grey")
    box(m, "bare", (-.24, -.17, .59), (.24, .17, .63), bevel=.006, tint="tan")


def _old_stool(m):
    for a in range(4):
        x, y = (math.cos(a * math.pi / 2 + .785), math.sin(a * math.pi / 2 + .785))
        beam(m, "paint", (x * .24, y * .24, 0), (x * .15, y * .15, .66), .035, .035, bevel=.004, tint=PINK)
        u, v = (math.cos(a * math.pi / 2 + 2.356), math.sin(a * math.pi / 2 + 2.356))
        beam(m, "paint", (x * .215, y * .215, .2 + .1 * (a % 2)), (u * .215, v * .215, .2 + .1 * (a % 2)), .022, .03, bevel=0, end="none", tint=PINK)
    lathe(m, "paint", [(.16, .645), (.18, .66), (.18, .69), (0, .695)], seg=12, limit=50, tint="#f3e4d0")


def _car_seat(m, w=1.25):
    """The back seat of a car nobody is looking for."""
    for k in range(5):
        a, b = -w / 2 + w * k / 5, -w / 2 + w * (k + 1) / 5
        box(m, "gloss", (a, -.05, .16), (b, .5, .4), bevel=.03, hide="b", tint="#8b2f2a", vary=.05)
        with m.at(0, -.03, .36, tip=13):
            box(m, "gloss", (a, -.12, 0), (b, .04, .55), bevel=.03, hide="b", tint="#8b2f2a", vary=.05)
    box(m, "rust", (-w / 2 + .03, -.1, 0), (w / 2 - .03, .46, .16), bevel=.006, hide="b")
    box(m, "foam", (.18, .46, .3), (.36, .505, .395), bevel=.004, tint="mustard")


def _ironing_board(m):
    """It was the one table left."""
    line = [(-.62, -.17), (.3, -.17), (.52, -.1), (.63, 0), (.52, .1), (.3, .17), (-.62, .17)]
    for z, thick, stuff, paint in ((.8, .02, "steel", "silver"), (.82, .016, "canvas", "#4f9bb0")):
        m.quads(stuff, [[(line[0][0], line[0][1], z + thick), (*line[1], z + thick), (*line[5], z + thick), (*line[6], z + thick)], [(*line[1], z + thick), (*line[2], z + thick), (*line[4], z + thick), (*line[5], z + thick)]], tint=paint)
        m.quads(stuff, [[(*p, z), (*q, z), (*q, z + thick), (*p, z + thick)] for p, q in zip(line, line[1:] + line[:1])], tint=paint)
        m.put(stuff, np.array([(*line[2], z + thick), (*line[3], z + thick), (*line[4], z + thick)]), [(0, 1, 2)], tint=paint)
    m.quads("steel", [[(*line[k], .8) for k in q] for q in ((6, 5, 1, 0), (5, 4, 2, 1))], tint="grey")
    m.put("steel", [(*line[k], .8) for k in (4, 3, 2)], [(0, 1, 2)], tint="grey")
    for s in (-1, 1):
        tube(m, "chrome", [(-.45, s * .13, 0), (.35, s * .08, .8)], .011, 6, tint="silver"), tube(m, "chrome", [(.45, s * .13, 0), (-.4, s * .08, .8)], .011, 6, tint="silver")
    with m.at(z=.837):
        things.boat(m, -.35, 0, 20, PINK), things.beer(m, -.05, .05), things.beer(m, .1, -.06, "#23402a"), _roses(m, .34, 0)


def _headboard(m, x0, x1, y):
    """The head of an iron bed for a railing."""
    at, half = (x0 + x1) / 2, (x1 - x0) / 2
    arch = lambda x, top, rise: FLOOR + top + rise * math.sqrt(max(0, 1 - ((x - at) / half) ** 2))
    for x in (x0, x1):
        rod(m, "gloss", (x, y, FLOOR - .05), (x, y, FLOOR + .78), .022, 7, tint="white")
        lathe(m, "brass", [(0, 0), (.035, .02), (.03, .05), (0, .065)], x, y, FLOOR + .77, 8, limit=80, tint="gold")
    xs = np.linspace(x0, x1, 11)
    tube(m, "gloss", [(x, y, arch(x, .72, .26)) for x in xs], .018, 6, end="none", tint="white"), rod(m, "gloss", (x0, y, FLOOR + .2), (x1, y, FLOOR + .2), .014, 6, end="none", tint="white")
    for x in xs[1:-1]:
        rod(m, "gloss", (x, y, FLOOR + .2), (x, y, arch(x, .72, .26)), .009, 5, end="none", tint="white")


def behind(m):
    """The kitchen without walls: a fire in a ring of blocks with the soup on it, wood, water, and what the sea gave back."""
    with m.at(-2.65, -2.75, FLOOR):
        for k in range(6):
            with m.at(turn=60 * k + 8):
                box(m, "block", (.36, -.19, 0), (.52, .19, .19), bevel=.008, hide="b", tint=("silver", "grey")[k % 2])
        m.quads("tar", [[(-.45, -.45, .004), (.45, -.45, .004), (.45, .45, .004), (-.45, .45, .004)]], tint="charcoal")
        for k in range(4):
            with m.at(turn=45 * k + 10):
                rod(m, "bare", (-.4, 0, .06 + .02 * k), (.4, 0, .07 + .02 * k), .035, 6, tint="charcoal")
        m.quads("lamp", [[(-.2, -.2, .085), (.2, -.2, .085), (.2, .2, .085), (-.2, .2, .085)]], tint="#ff5a14")
        for s in (-1, 1):
            rod(m, "rust", (-.5, s * .14, .21), (.5, s * .14, .21), .012, 5)
        lathe(m, "iron", [(0, .22), (.2, .23), (.31, .36), (.32, .58), (.35, .6), (.35, .62), (.31, .62), (.29, .52), (0, .52)], seg=14, limit=50, tint="charcoal")
        lathe(m, "smooth", [(.29, .545), (0, .55)], seg=10, limit=50, tint="#c9702a")
        rod(m, "varnish", (.1, .05, .55), (.3, .24, .95), .012, 5, tint="tan")
    props.pile(m, ["chair_white", "tyre", "tub", "jerrycan", "bucket"], 1.0, -3.6, FLOOR, wide=1.5, deep=.4, lying=.6, wall=-3.25)
    for k, (x, y) in enumerate(((-3.55, -1.85), (-3.2, -1.8), (-3.4, -2.1))):
        props.prop(m, "jug", x, y, FLOOR, turn=k * 50, light=True)
    yard_more.drum(m, 3.45, -3.63, FLOOR, tint="royal", plain=True, fill="water")
    with m.along((CORNER, TURN), (CORNER, BACK)):
        kitchen.pans(m, .25, 1.45, 2.)
    with m.at(-3.72, -3.1, FLOOR, turn=82):
        for k in range(9):
            rod(m, "bare", (-.35 + m.rnd(-.04, .04), .11 * (k % 3) + .05 * (k // 3 % 2), .06 + .1 * (k // 3)), (.35, .11 * (k % 3) + .05 * (k // 3 % 2), .06 + .1 * (k // 3)), .055, 6, tint="tan", vary=.15)

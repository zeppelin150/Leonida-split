"""The Haggerty mansion: a grand clapboard house of 1887, two verandas one on top of the other and a dormer like a second house. For as long as anybody in
town can remember it has been a restaurant, and the garden belongs to the tables. Its plan and its verandas are in lm_houses1_haggerty_porch.py, the roof in
lm_houses1_haggerty_roof.py."""
import math

import numpy as np

from parts import walls
from parts.doors import Door
from parts.mouldings import blocks, moulding
from parts.windows import Window, casing
from parts.walls import reveals
from shop.order import model
from shop.solids import beam, box, panel, plate

from .lm_houses1_haggerty_bar import bar
from .lm_houses1_haggerty_garden import garden, upstairs
from .lm_houses1_haggerty_porch import BACK, BOARDS, FLOOR, FRONT, INK, MIDDLES, SOFFIT, UPPER, WHITE, X0, X1, scroll, verandas
from .lm_houses1_haggerty_roof import BAY, BUMP, LAP, lintel, roof
from .lm_houses1_haggerty_side import sides
from .lm_houses1_haggerty_street import street

FOOT, FRIEZE = FLOOR - .12, SOFFIT - .42                       # where the boards start, and where they stop under a white band
BLINDS = ("blind", "halfblind", "shade", "sheer")


@model("cayo_haggerty_mansion", dirt=.42, soil="#857a62")
def haggerty(m, n):
    """Kept by people who wash forty tables a night and paint when they have a week off."""
    body(m)
    roof(m)
    verandas(m)
    bar(m)
    street(m)
    garden(m)
    sides(m)
    upstairs(m)


# walls --------------------------------------------------------------------------------------------------------

def sash(m, h=1.85, w=.9, rooms=BLINDS, **look):
    """A tall window of four panes with wide boards round it and a flat white hood."""
    return Window(w, h, panes=(2, 1), trim=WHITE, wide=.12, hood=None, extra=hood, room=m.pick(rooms), age=.2, **look)


def hood(m, u):
    """A flat board over the head that widens upwards, and a ledge on top of it."""
    lintel(m, u)
    a, z = u.w / 2 + u.wide + .012, u.h + u.wide * 1.1
    plate(m, "gloss", [(-a + .02, z), (a - .02, z), (a + .07, z + .19), (-a - .07, z + .19)], .05, y=-.05, back=False, tint=WHITE, vary=.03)
    beam(m, "gloss", (-a - .11, -.05, z + .205), (a + .11, -.05, z + .205), .12, .035, bevel=.006, tint=WHITE, vary=.03)


class Folding:
    """An opening onto the veranda under a row of small lights, its glazed leaves folded back into the room."""
    trim, sash, wide, hood, through = WHITE, WHITE, .12, None, True

    def __init__(self, w=1.66, h=2.72, light=.42):
        self.w, self.h, self.light = w, h, light

    hole, glass = Window.hole, Window.glass

    def draw(self, m):
        half, bar = self.w / 2, self.h - self.light
        with m.at(0, -.025, 0):                                    # from in front of the boards, whose backs would show beside it
            reveals(m, [(.001 - half, 0, half - .001, self.h - .004)], .215, "gloss", WHITE, sides="lrt")
        casing(m, self, sill=False)
        box(m, "varnish", (-half, -.03, -.05), (half, .2, .014), bevel=.006, hide="b")
        hood(m, self)
        beam(m, "gloss", (-half, .07, bar + .02), (half, .07, bar + .02), .09, .07, up=(0, -1, 0), bevel=.006, tint=WHITE)
        self.lights(m, half, bar + .06)
        for s in (-1, 1):
            with m.at(s * (half - .05), .14, 0, turn=-90 * s):
                self.swung(m, 0 if s < 0 else -.74, bar - .03)

    def lights(self, m, half, foot, y=.05, deep=.034):
        """Four small panes over the leaves. One sees them from the room as well, so their bars have backs."""
        a, low, high = half - .04, foot + .04, self.h - .04
        x = np.linspace(-a, a, 5)[1:-1]
        blocks(m, "gloss", [(-half, y, foot), (a, y, foot)], [(-a, y + deep, self.h), (half, y + deep, self.h)], "klrf", WHITE, .02)
        blocks(m, "gloss", [(-a, y, foot), (-a, y, high)], [(a, y + deep, low), (a, y + deep, self.h)], "kftb", WHITE, .02)
        blocks(m, "gloss", [(c - .01, y + .005, low) for c in x], [(c + .01, y + deep - .005, high) for c in x], "klrf", WHITE, .02)
        self.glass(m, -a, low, a, high, y + deep / 2)

    def swung(self, m, x, top, w=.74):
        """A glazed leaf that one sees from both sides, two panes across and four up."""
        a, b, up = .07, w - .07, np.linspace(.23, top - .07, 5)[1:-1]
        blocks(m, "gloss", [(x, 0, .01), (x + b, 0, .01)], [(x + a, .034, top), (x + w, .034, top)], "klrft", WHITE, .02)
        blocks(m, "gloss", [(x + a, 0, .01), (x + a, 0, top - .07)], [(x + b, .034, .23), (x + b, .034, top)], "kftb", WHITE, .02)
        blocks(m, "gloss", [(x + w / 2 - .01, .006, .23)], [(x + w / 2 + .01, .028, top - .07)], "klrf", WHITE, .02)
        blocks(m, "gloss", [(x + a, .007, z - .01) for z in up], [(x + b, .027, z + .01) for z in up], "kftb", WHITE, .02)
        self.glass(m, x + a, .23, x + b, top - .07, .017)


def face(m, a, b, things=(), ends=(True, True), top=FRIEZE, cut=2.1):
    """One side of the house: old brick, lapped boards up to the white band, and what opens in them. ends: whether it has a corner board there."""
    long = math.dist(a, b)
    with m.along(a, b):
        panel(m, "oldbrick", [(0, -.6), (long, -.6), (long, FOOT), (0, FOOT)], cut=1.5)
        holes = [u.hole(x, z) for x, z, u in things]
        walls.siding(m, walls.slab(long, top - FOOT, FOOT), holes, BOARDS, LAP, age=.25, cut=cut)
        for x, side, there in ((0, 1, ends[0]), (long, -1, ends[1])):
            if there:
                walls.corner(m, x, FOOT, top + .02, .14, .03, WHITE, .3, side)
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)


def body(m):
    front(m)
    high = lambda *at: [(x, UPPER + .62, sash(m)) for x in at]
    low = lambda *at: [(x, FLOOR + .7, sash(m, 1.95, rooms=("dining", "dining", "halfblind"))) for x in at]
    face(m, (X0, FRONT), (X0, BACK), high(1.1, 2.9, 4.7, 6.45) + low(1.1, 2.9, 4.7))
    face(m, (X0, BACK), (X1, BACK), high(1.4, 3.7, 8.1, 10.6) + [(5.9, UPPER + 1.2, sash(m, 1.1, .6))] + low(10.6) + [(8.4, FLOOR, Door(.95, 2.15, "panel", tint=WHITE, transom=.35, trim=WHITE, room="kitchen", extra=lintel))])
    with m.along((X0, BACK), (X1, BACK)):                       # the worn sill of the back door
        box(m, "varnish", (7.9, -.05, FLOOR - .03), (8.9, .1, FLOOR + .032), bevel=.008, hide="b")
    (b0, b1), x = BAY, X1 + BUMP
    face(m, (X1, BACK), (X1, b0), high(1.05) + low(1.05), (True, False))
    face(m, (X1, b0), (x, b0), ends=(False, True))
    face(m, (x, b0), (x, b1), high(.95, 2.65) + low(.95, 2.65))
    face(m, (x, b1), (X1, b1), ends=(True, False))
    face(m, (X1, b1), (X1, FRONT), high(.8) + low(.8), (False, True))
    trim(m)


def front(m):
    """The wall behind the verandas: five openings below, a glazed door between four shuttered windows above."""
    middles = [X1 - x for x in MIDDLES]
    things = [(x, FLOOR, Folding()) for x in middles]
    things += [(x, UPPER + .18, sash(m, 2.2, .95, shutters="louvre", shade=INK, pitch=.11)) for k, x in enumerate(middles) if k != 2]
    things += [(middles[2], UPPER + .01, Door(1.25, 2.05, "glass", double=True, transom=.38, tint=WHITE, trim=WHITE, room="lamp", hood=None, extra=hood))]
    face(m, (X1, FRONT), (X0, FRONT), things, top=SOFFIT - .4, cut=1.3)


def trim(m):
    """The white band under the eaves, and scrolls that seem to carry them."""
    (b0, b1), x = BAY, X1 + BUMP
    line = [(X0, FRONT), (X0, BACK), (X1, BACK), (X1, b0), (x, b0), (x, b1), (X1, b1), (X1, FRONT)]
    for kind, z, high, out, face_ in (("band", FRIEZE, SOFFIT - FRIEZE, .035, 0), ("string", FRIEZE - .03, .08, .07, .0015), ("shelf", SOFFIT - .1, .11, .12, .0015)):
        moulding(m, line, kind, z, high, out, face=face_, stuff="gloss", tint=WHITE, steps=1, joint=0)          # not all with their backs in one plane
    for px, y, turn in [(X0 - .03, y, 180) for y in (-1.15, -2.95, -4.7, -6.4)] + [(px, BACK - .03, -90) for px in (-6.8, -4.5, -2., -.3, 2.4, 4.8)]:
        scroll(m, px, y, SOFFIT, turn, .86, turn > 0)
    for px, y in ((X1, -6.4), (X1, b0 - .2), (x, b0 + .15), (x, -2.7), (x, b1 - .15), (X1, b1 + .2)):
        scroll(m, px + .03, y, SOFFIT, 0, .86)

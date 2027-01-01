"""The Little Off-White House: quarters for two naval officers of 1890 under one long roof, louvred upstairs from end to end because nobody could sleep in the
heat. A gabled wing at one end, a sleeping porch round the corner at the other. The porch below is in lm_houses3_porch.py, the lawn in lm_houses3_lawn.py."""
import math

import numpy as np

from parts import cloth, fittings, furniture_light, porch, porch_more, roofs, roofs_small, rooftop, walls
from parts.doors import Door
from parts.wear import band
from parts.windows import Window, casing
from shop import letters
from shop.colour import tint as light
from shop.order import model
from shop.solids import beam, box, floor, panel

from .lm_houses3 import TRIM, face, put
from .lm_houses3_lawn import lawn
from .lm_houses3_porch import porch_below

OFF = "#eceade"                                                  # the white in question
X0, X1, WING, BLOCK = -14.6, 14.6, 9., -9.6                      # the ends of the house, where the gabled wing and the corner block begin
BACK, WALL, EDGE, FORE = -6.6, 1.8, 4.2, 4.7                     # the back, the wall behind the porch, the porch's edge, the front of the wing
FLOOR, UPPER, TOP = .55, 3.65, 6.7
GAP = (.2, 4.2)                                                  # the open balcony over the door
SHINGLES = "#b3babb"


@model("cayo_little_off_white_house", dirt=.25, soil=.35)
def little_off_white_house(m, n):
    """Every surface has been painted white eleven times, never the same white twice."""
    front(m)
    ends(m)
    back(m)
    balcony(m)
    footing(m)
    cover(m)
    porch_below(m, (BLOCK, WING), (WALL, EDGE), FLOOR, UPPER - .32, sum(GAP) / 2)
    lawn(m, EDGE, FORE, FLOOR, sum(GAP) / 2)


# louvres and bunting -----------------------------------------------------------------------------------------------

class Bank(Window):
    """An opening full of fixed slats in place of glass, divided by a post or two. open: how flat they lie, in degrees from upright."""

    def __init__(self, w=1.4, h=1.75, parts=2, pitch=.088, open_=48., **rest):
        super().__init__(w, h, **{"trim": TRIM, "plain": True, **rest})
        self.parts, self.pitch, self.open = parts, pitch, open_

    def draw(self, m):
        w, h, n = self.w, self.h, self.parts
        walls.reveals(m, [(-w / 2, 0, w / 2, h)], .14, "gloss", TRIM)
        casing(m, self)
        m.quads("dark", [[(-w / 2, .13, 0), (w / 2, .13, 0), (w / 2, .13, h), (-w / 2, .13, h)]], tint="#23241f")
        a = math.radians(self.open)
        for k in range(n):
            x0, x1 = -w / 2 + k * w / n + .025, -w / 2 + (k + 1) * w / n - .025
            for s in (x0, x1):
                beam(m, "gloss", (s, .03, 0), (s, .03, h), .05, .075, up=(0, -1, 0), bevel=0, end="none", tint=TRIM)
            count = round(h / self.pitch)
            odd = m.rnd(-4, 4)
            for j in range(count):
                z, t = h * (j + .5) / count, a + math.radians(odd + m.dice.normal(0, 1.5))
                beam(m, "gloss", (x0, .045, z), (x1, .045, z), .1, .011, up=(0, -math.cos(t), math.sin(t)), bevel=0, end="none", cut=3., tint=OFF, vary=.05)


def bunting(m, x, z, r=.62):
    """A half round fan of pleated cotton under a window: blue at its heart, white, and red along the hem. It went up for a visit in spring and nobody has a ladder."""
    a = np.linspace(2 * math.pi, math.pi, 33)
    rings = np.array([.06, .4, .4, .62, .62, .8, .8, .97, 1.]) * r
    sag = 1 + .03 * np.sin(a * 2 + m.rnd(0, 6))
    fold = np.where(np.arange(33) % 2, -.012, -.05)
    p = np.array([np.stack([q * np.cos(a) * sag, np.minimum(-.008, fold * (.3 + q / r)) - .05 * (q / r) * np.sin(-a), q * np.sin(a) * sag], -1) for q in rings])
    way = np.gradient(p[-1][:, 1])
    n = np.stack([np.tile(way * 9, (9, 1)), np.full((9, 33), -1.), np.zeros((9, 33))], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    uv = np.stack([np.tile(a * r, (9, 1)), np.repeat(rings[:, None], 33, 1)], -1)
    with m.at(x, 0, z):
        for k, paint in enumerate(("#3d5488", "#e9e5da", "#3d5488", "#b23a35")):
            m.grid("paint", p[2 * k:2 * k + 2], n[2 * k:2 * k + 2], uv[2 * k:2 * k + 2], tint=light(paint) * m.rnd(.92, 1.))
        m.grid("paint", p[7:9], n[7:9], uv[7:9], tint=light("#8f2c29"))
        hem, wall = p[-1], p[-1] * (1, 0, 1) - (0, .018, 0)          # from below one looks into the pleats: their open ends, as far back as the boards
        m.put("paint", [q for k in range(0, 32, 2) for q in (*hem[k:k + 3], wall[k + 2], wall[k])],
              [(j + a, j + b, j + c) for j in range(0, 80, 5) for a, b, c in ((0, 1, 4), (1, 2, 3), (1, 3, 4))], tint=light("#6f2422"))
        beam(m, "gloss", (-r, -.03, .0), (r, -.03, .0), .05, .03, bevel=0, tint=TRIM)


def pair(x, z, w=.82, h=1.75, **how):
    """Two tall sashes side by side with a post between them, which the whole house is lit by: two rows for the table of openings."""
    one = lambda: Window(w, h, **{"panes": (3, 2), "trim": TRIM, "age": .15, "room": "sheer", "plain": True, "wide": .085, **how})
    return [(x - w / 2 - .1, z, one()), (x + w / 2 + .1, z + .0015, one())]          # their sills meet: one a hair higher, or the two flicker


# the walls ---------------------------------------------------------------------------------------------------------

def front(m):
    """From the street: the wing with its gable, the long louvred storey with the balcony in it, and the corner block that is glass below and slats above."""
    look = dict(tint=OFF, rise=.152, age=.14)
    roof = [(0, FLOOR - .3), (X1 - WING, FLOOR - .3), (X1 - WING, TOP), ((X1 - WING) / 2, TOP + 1.98), (0, TOP)]
    mid, up = (X1 - WING) / 2, UPPER + .75
    face(m, (X1, FORE), (WING, FORE), [(1.5, up, Window(.9, 1.75, panes=(2, 2), trim=TRIM, room="blind")), (4.1, up, Window(.9, 1.75, panes=(2, 2), trim=TRIM, room="sheer")),
                                       (mid, TOP + .5, Window(.52, .66, panes=(2, 1), shutters="louvre", shade=TRIM, trim=TRIM, room="dark")),
                                       *pair(4.1, FLOOR + 1.25, .62, .95, panes=(2, 1), room="blind")], roof, foot=FLOOR - .3, high=TOP, **look)
    with m.along((X1, FORE), (WING, FORE)):
        bunting(m, 1.5, up - .05, .56), bunting(m, 4.1, up - .05, .56)
        whites(m, 1.6, FLOOR - .3, .152)
    z0, sill = UPPER - .32, UPPER + .82
    for a, b in ((WING, GAP[1]), (GAP[0], X0)):
        long = a - b
        n = round(long / 1.72)
        banks = [((k + .5) * long / n, sill, Bank(1.42, 1.8, 2, open_=38 if k % 4 == 2 else 50)) for k in range(n)]
        face(m, (a, EDGE), (b, EDGE), banks, foot=z0, high=TOP, corners=(a < 5, 1), **look)
    below = [*pair(1.35, FLOOR + .55, .8, 1.75, room="lamp"), *pair(3.6, FLOOR + .55, .8, 1.75, room="sheer")]
    face(m, (BLOCK, EDGE - .03), (X0 + .03, EDGE - .03), below, foot=.25, high=z0, **look)
    with m.along((BLOCK, EDGE - .03), (X0 + .03, EDGE - .03)):
        for x in (1.35, 3.6):
            swag(m, x, FLOOR + 2.25, 1.7)


def swag(m, x, z, w):
    """Two small fans hung from the head of a window."""
    for s in (-1, 1):
        with m.at(0, -.045, 0):
            bunting(m, x + s * w / 4, z, w / 4 - .01)


def ends(m):
    """The gable end of the wing by the lane, and the sleeping porch round the other corner, slats all the way."""
    look = dict(tint=OFF, rise=.152, age=.2)
    sill = UPPER + .82
    face(m, (X0, EDGE), (X0, BACK), [(1.05 + k * 1.72, sill, Bank(1.42, 1.8, 2)) for k in range(4)] + [*pair(8.6, sill, .72, 1.7)], foot=UPPER - .32, high=TOP, **look)
    face(m, (X0 + .03, EDGE - .03), (X0 + .03, BACK), [*pair(1.4, FLOOR + .55, .8, 1.75), *pair(3.7, FLOOR + .55, .8, 1.75, room="lamp"), (6.1, FLOOR, Door(.95, 2.1, "louvre", TRIM, trim=TRIM, age=.3)),
                                                 *pair(8.8, FLOOR + 1.1, .62, 1.15, panes=(2, 2), room="kitchen")], foot=.25, high=UPPER - .32, **look)
    with m.along((X0 + .03, EDGE - .03), (X0 + .03, BACK)):
        swag(m, 1.4, FLOOR + 2.25, 1.7), swag(m, 3.7, FLOOR + 2.25, 1.7)
        fittings.coach_lantern(m, 7.0, 0, FLOOR + 1.95, .32)
    deep = FORE - BACK
    face(m, (X1, BACK), (X1, FORE), [*pair(1.6, sill - .1, .72, 1.7), *pair(5.2, sill - .1, .72, 1.7), *pair(9.2, sill - .1, .72, 1.7), *pair(2., FLOOR + .6, .72, 1.7, room="drapes"),
                                     (5.4, FLOOR, Door(.95, 2.1, "louvre", TRIM, trim=TRIM, age=.3)), *pair(8.6, FLOOR + .6, .72, 1.7, room="lamp")], foot=.25, high=TOP, **look)
    with m.along((X1, BACK), (X1, FORE)):
        for x in (1.6, 9.2):
            bunting(m, x, sill - .15, .66)
        fittings.coach_lantern(m, 6.3, 0, FLOOR + 1.95, .32)
        fittings.downpipe(m, deep - .35, 0, .12, TOP - .06, out=.4, plain=True)
    for x, a, b in ((BLOCK, WALL, EDGE - .03), (WING, FORE, WALL)):          # the two walls that close the porch below, and the wing's edge beside the slats
        face(m, (x, a), (x, b), foot=FLOOR - .05, high=UPPER - .3, corners=(0, 0), **look)
    face(m, (WING, FORE), (WING, EDGE - .05), foot=UPPER - .3, high=TOP, corners=(0, 0), **look)


def back(m):
    """What the lane sees: pairs of sashes with their fans, a louvred door, pipes, and the iron box that runs the cooling."""
    sill, low = UPPER + .7, FLOOR + .6
    many = [*pair(1.9, sill), *pair(5.6, sill), *pair(9.4, sill, .7, 1.3), *((11.9 + k * 1.64, sill + .05, Bank(1.42, 1.8, 2, open_=(50, 50, 36, 50)[k])) for k in range(4)), *pair(21.4, sill), *pair(26.4, sill, .72, 1.7),
            (2., FLOOR, Door(.95, 2.1, "louvre", TRIM, trim=TRIM, age=.3)), *pair(4.6, low, .8, 1.7, room="blind"), (8.2, FLOOR, Door(.95, 2.1, "louvre", TRIM, trim=TRIM, transom=.34, age=.3)),
            *pair(11., low, .8, 1.7), *pair(15.4, low + .9, .6, .8, panes=(2, 1), room="blind"), *pair(19., low, .8, 1.7, room="kitchen"), (22.8, FLOOR, Door(.95, 2.1, "louvre", TRIM, trim=TRIM, age=.3)),
            *pair(26.4, low, .8, 1.7)]
    face(m, (X0, BACK), (X1, BACK), many, foot=.25, high=TOP, tint=OFF, rise=.152, age=.25)
    with m.along((X0, BACK), (X1, BACK)):
        for x in (1.9, 5.6, 21.4):
            bunting(m, x, sill - .05, .74)
        for x in (2.95, 9.15, 23.75):
            fittings.coach_lantern(m, x, 0, FLOOR + 1.95, .32)
        for x in (.3, 7.2, 23.55):
            fittings.downpipe(m, x, 0, .12, TOP - .06, out=.4, plain=True)
        fittings.conduit(m, [(20.3, 0, .5), (20.3, 0, 3.5), (18.9, 0, 3.5), (18.9, 0, UPPER + .7)], .014, "white", straps=1.2)          # to the cooling upstairs
        fittings.tap_and_hose(m, 13.2, 0, .55, plain=True)
        fittings.meter(m, 16.9, 0, FLOOR + .8, UPPER - .3, plain=True)
        band(m, "splash", .1, 29.1, .25, .35, .4, -.02, [(1.4, 0, 2.6, 3), (7.6, 0, 8.8, 3), (22.2, 0, 23.4, 3)])


def footing(m):
    """Whitewashed brick under the walls, a hand back from the boards, with iron grilles for the air."""
    for a, b in (((X1, FORE), (WING, FORE)), ((BLOCK, EDGE - .03), (X0 + .03, EDGE - .03)), ((X0 + .03, EDGE - .03), (X0 + .03, BACK)), ((X0, BACK), (X1, BACK)), ((X1, BACK), (X1, FORE))):
        with m.along(a, b):
            long = math.dist(a, b)
            panel(m, "whitebrick", [(0, -.6), (long, -.6), (long, .3), (0, .3)], y=-.004, tint="#d9d6cb")
            for k in range(int(long / 3.4)):
                x = (k + .5) * long / int(long / 3.4)
                box(m, "iron", (x - .16, -.02, .055), (x + .16, .0, .17), bevel=.004, hide="f", tint="#33383a")
    with walls.aside(m), m.along((WING, FORE), (WING, EDGE - .03)):          # the wing's short side, which stands out past the porch
        panel(m, "whitebrick", [(-.004, -.6), (FORE - EDGE + .03, -.6), (FORE - EDGE + .03, .3), (-.004, .3)], tint="#d9d6cb")


def whites(m, x, foot, rise):
    """Seven patches of seven whites, brushed on two boards each, with their names in pencil. The vote was held in 1911 and is not over. foot and rise are
    where the boards begin and how high each is: the paint lies on them, so that their shadows run on through it."""
    names = ("eggshell", "oyster", "bone", "old sail", "chalk", "gull", "the admiral's")
    paints = ("#f0dfb4", "#cdcdb9", "#e0c9a2", "#cbb993", "#fbfbf8", "#bcc9c9", "#eccdb4")
    for k, (name, paint) in enumerate(zip(names, paints)):
        col, row = k % 3, k // 3
        a = x - .78 + col * .6 + m.rnd(-.04, .04)
        for lap in (1, 0):
            low = foot + rise * (11 - row * 3 + lap)
            with m.at(a, -.0235, low, tip=-6):          # a board leans: its foot stands out over the next one's head
                stroke(m, .46, .0 if lap else .008, rise - .004, paint)
                if not lap:
                    letters.flat(m, "paint", [("#5b584f", put(name, "hand", .23, rise * .5, .34, .065))], -.002)


def stroke(m, wide, low, top, paint):
    """What a brush leaves on one board: four pulls of it, no two as long, and each thinner towards its end."""
    at = np.linspace(low, top, 5)
    for z0, z1 in zip(at, at[1:]):
        a, b = m.rnd(-.05, .01), wide + m.rnd(-.02, .07)
        m.quads("paint", [[(a, 0, z0), (b, 0, z0 + .004), (b - .01, 0, z1), (a + .008, 0, z1)]], tint=paint, vary=.02)


# upstairs -----------------------------------------------------------------------------------------------------------

def balcony(m):
    """The open bay over the door: a floor, a rail, two pairs of blinds to step out through, and a lamp."""
    a, b = GAP
    z = UPPER
    floor(m, "paint", [(a, WALL), (b, WALL), (b, EDGE - .01), (a, EDGE - .01)], z, cut=1.4, tint="#9a9d98")
    box(m, "gloss", (a, EDGE - .16, z - .32), (b, EDGE, z), bevel=.008, hide="lrt", tint=TRIM)
    look = dict(tint=OFF, rise=.152, age=.1, foot=z + .05, high=TOP, corners=(0, 0))
    face(m, (b, WALL), (a, WALL), [(1.05, z, Door(1.1, 2.15, "louvre", TRIM, double=True, trim=TRIM, age=.2)), (2.95, z, Door(1.1, 2.15, "glass", TRIM, double=True, trim=TRIM, age=.2, room="lamp"))], **look)
    face(m, (a, WALL), (a, EDGE), **look), face(m, (b, EDGE), (b, WALL), **look)
    porch_more.ceiling(m, (a, WALL, b, EDGE), TOP - .25, gap=.45, tint="haint")
    beam(m, "gloss", (a, EDGE - .08, TOP - .12), (b, EDGE - .08, TOP - .12), .16, .28, tint=TRIM)
    for x in (a + .11, (a + b) / 2, b - .11):
        porch.column(m, x, EDGE - .1, z, TOP - .25, "boxed", .2, tint=TRIM)
    for p, q in ((a + .21, (a + b) / 2 - .1), ((a + b) / 2 + .1, b - .21)):
        porch.rail(m, (p, EDGE - .1, z), (q, EDGE - .1, z), high=.95, tint=TRIM)
    furniture_light.rocker(m, a + .8, WALL + 1.1, z, 20, tint="#dedccf")
    with m.at((a + b) / 2, EDGE - .02, 0, turn=180):
        cloth.flag(m, 0, 0, z + .85, "sun", .85, 1.7)


def cover(m):
    """One long hip, and across its end the gable of the wing with sawn boards. Pale tin shingles, for the cisterns. Two chimneys, for the look of it."""
    deep = EDGE - BACK
    style = roofs_small.Worn("tin", SHINGLES, .6, .25, trim=TRIM, gutter="white", open_=False, age=.5, plain=True)
    with m.at(0, (EDGE + BACK) / 2, 0):
        slopes = roofs.hip(m, X1 - X0 - .02, deep, TOP, 1.98, style, .42)
    sawn = roofs_small.Worn("tin", SHINGLES, .6, .25, trim=TRIM, open_=False, age=.5, sawn="teeth", plain=True)
    with m.at((WING + X1) / 2, (FORE + BACK) / 2, 0, turn=90):
        roofs.gable(m, FORE - BACK, X1 - WING, TOP, 1.98, sawn, .32, .4)
    with m.along((X0 + 9 + 14.6, BACK), (X1, BACK)):
        walls.siding(m, [(0, TOP), (5.6, TOP), (2.8, TOP + 1.98)], tint=OFF, rise=.152, age=.3)
    slopes = [[(x, y + (EDGE + BACK) / 2, z) for x, y, z in p] for p in slopes]
    for k, x, back, thing in ((0, 3.4, 4.2, lambda s: rooftop.chimney(m, .8, .6, 1.25, s, on="tin", kind="cap", stuff="whitebrick", tint=OFF)), (2, 4.5, 3.4, lambda s: rooftop.chimney(m, .7, .55, 1.3, s, on="tin", kind="cap", stuff="whitebrick", tint=OFF)),
                              (0, -5.2, 2.6, lambda s: rooftop.vent(m, .42, slope=s, on="tin")), (2, -3.2, 2.2, lambda s: rooftop.vent(m, .4, slope=s, on="tin")), (0, 8.1, 3.1, lambda s: rooftop.vent(m, .3, slope=s, on="tin"))):
        with roofs.on(m, slopes[k], x, back) as steep, m.at(turn=180):
            thing(math.degrees(math.atan(steep)))

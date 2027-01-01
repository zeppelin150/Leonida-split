"""The Oldish House: a wrecker captain's house of 1829, or so the plate says. One steep tin roof comes down low over a porch, three dormers of three
sizes stand in it like a family for its portrait, and the captain had a ship's hatch let into the back of the roof, to sleep in a draught. The steps go
down sideways because the street came later. What stands behind it, the cookhouse above all, is in lm_houses3_old_yard.py."""
import math

import numpy as np

from parts import animals, cloth, fittings, gardens, porch, porch_more, roofs, roofs_small, rooftop, walls
from parts.doors import Door
from parts.furniture_light import bench, rocker
from parts.roofs_more import dormer
from parts.wear import band
from parts.windows import Window
from shop.order import model
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, panel, plate, rod

from .lm_houses3 import BLIND, TRIM, WHITE, Shut, brass, face, lettered, sash
from .lm_houses3_old_yard import anchor, hatch, yard

X0, X1 = -2.95, 4.05                                            # the ends of the house; the steps stand in front of the first
EDGE, FRONT, TOP, BACK = 6.05, 4.35, 1.5, -1.5                  # along y: the porch's edge, the front wall, the ridge, the back wall
FLOOR, EAVE, RIDGE, REAR = .88, 2.92, 6.02, 3.84                # heights: the porch floor, its beam, the walls' peak, the back wall's top
MID, WIDE, STEEP = (X0 + X1) / 2, X1 - X0, (RIDGE - EAVE) / (EDGE - .1 - TOP)
POSTS = np.linspace(X1 - .1, X0 + .1, 6)
PLINTH, TIN = "#8fa3b3", roofs_small.Worn("tin", "#adb5b7", .75, .5, trim=TRIM, cap="#c9ccc8", open_=False, age=.5)


@model("cayo_the_oldish_house", dirt=.5, soil=.5)
def oldish(m, n):
    """Kept by the old families of the town: limewashed every other year, and every board of it a little out of true."""
    shell(m)
    slopes = roof(m)
    dormers(m, slopes[0])
    hatch(m, slopes[1])
    on_the_tin(m, slopes)
    plinth(m)
    veranda(m)
    at_the_door(m)
    yard(m, (X0, X1, BACK, FLOOR))


# the house ----------------------------------------------------------------------------------------------------

def over(y):
    """How high the walls reach at y, under the roof."""
    return RIDGE - (y - TOP) * STEEP if y > TOP else RIDGE - (TOP - y) * (RIDGE - REAR) / (TOP - BACK)


def shell(m):
    """Four walls of lapped boards. Some of the blinds are open and some have stayed shut since the last hurricane."""
    foot, deep = FLOOR - .07, FRONT - BACK
    low = .62
    front = [(.98, FLOOR + low, sash(.78, 1.42, room="floral")), (2.5, FLOOR + low, Shut(.78, 1.42)), (3.62, FLOOR, front_door()), (4.72, FLOOR + low, Shut(.78, 1.42)),
             (6.08, FLOOR + low, sash(.78, 1.42, room="lamp"))]
    face(m, (X1, FRONT), (X0, FRONT), front, foot=FLOOR + .1, high=over(FRONT), corners=(0, 0))
    gable = lambda a, b: np.array([(0, foot), (deep, foot), (deep, over(b)), (abs(TOP - a), RIDGE), (0, over(a))])
    face(m, (X0, FRONT), (X0, BACK), [(1.1, FLOOR + low, sash(.72, 1.42, plain=True)), (3.1, FLOOR + low, Shut(.72, 1.42)), (4.75, FLOOR + .95, Window(.6, .8, trim=TRIM, room="kitchen", plain=True)),
                                      (2.85, FLOOR + 2.62, sash(.72, 1.25, plain=True))], gable(FRONT, BACK))
    face(m, (X1, BACK), (X1, FRONT), [(1.2, FLOOR + low, sash(.72, 1.42, plain=True)), (3.3, FLOOR + low, sash(.72, 1.42, plain=True)), (4.9, FLOOR + low, Shut(.72, 1.42)),
                                      (3., FLOOR + 2.62, Shut(.72, 1.25))], gable(BACK, FRONT))
    back = [(1.1, FLOOR + low + .1, sash(.72, 1.3, plain=True)), (3.1, FLOOR, Door(.86, 2., "plank", "#64818f", trim=TRIM, age=.5)), (5.5, FLOOR + low + .1, Shut(.72, 1.3))]
    face(m, (X0, BACK), (X1, BACK), back, foot=foot, high=REAR, age=.45)
    floor(m, "dark", [(X0 + .05, BACK + .05), (X1 - .05, BACK + .05), (X1 - .05, FRONT), (X0 + .05, FRONT)], FLOOR - .1, flip=True, cut=4.)


def front_door():
    """The one piece of colour the society has ever agreed on."""
    return Door(.94, 2.06, "panel", "#b8452f", trim=TRIM, transom=.26, room="lamp", age=.5, step=True)


def roof(m):
    """Tin shingles from the ridge down over the porch in one plane. The back slope is steeper and shorter."""
    with m.at(MID):
        slopes = roofs_small.folded(m, WIDE, [(EDGE - .1, EAVE), (TOP, RIDGE), (BACK, REAR)], TIN, rake=.1, over=.26)
    for s, x in ((1, X1), (-1, X0)):          # the white boards under the edge of the roof, where the porch has no wall
        a, b = (x, EDGE - .1, EAVE + .0), (x, FRONT, over(FRONT))
        q = [(a[1], EAVE - .02), (b[1], EAVE - .02), (b[1], b[2] + .04), (a[1], a[2] + .04)]
        with m.along((x, FRONT), (x, EDGE - .1)) if s > 0 else m.along((x, EDGE - .1), (x, FRONT)):
            long = EDGE - .1 - FRONT
            tri = [(0, EAVE - .08), (long, EAVE - .08), (long, EAVE + .03), (0, q[2][1])] if s > 0 else [(0, EAVE - .08), (long, EAVE - .08), (long, q[2][1]), (0, EAVE + .03)]
            walls.siding(m, np.array(tri), tint=WHITE, rise=.125, age=.2)
            with m.at(0, .03, 0):
                panel(m, "paint", tri, flip=True, tint=WHITE)
    drain(m, slopes)
    return [[(x + MID, y, z) for x, y, z in p] for p in slopes]


def drain(m, slopes):
    """A gutter under the front eave, and its pipe down the corner by the steps."""
    y, z = slopes[0][0][1], slopes[0][0][2]
    with m.along((X1 + .1, EDGE + .08), (X0 - .1, EDGE + .08)):
        roofs_small.drain(m, 0, WIDE + .2, z - .02, at=.2, over=y - EDGE - .08, foot=.1, tint="#d7d8d2")


def dormers(m, slope):
    """A big one with two windows that is nearly a room of its own, a middling one, and a small one: a daughter was born, and each time he sawed another hole."""
    dark = lambda w, h, n=1: Shut(w, h, n, pitch=.055, wide=.07, plain=False)
    for x, back, w, h, rise, windows in ((-2.15, .95, 2.02, 1.78, .6, [(-.44, .2, dark(.66, 1.4)), (.44, .2, dark(.66, 1.4))]),
                                         (.42, 2.16, 1.44, 1.08, .46, [(-.32, .16, dark(.5, .84)), (.32, .16, dark(.5, .84))]),
                                         (2.5, 2.3, .94, 1.06, .36, [(0, .16, dark(.54, .84))])):
        with roofs.on(m, slope, x, back) as k:
            dormer(m, "gable", w, h, k, TIN, tint=WHITE, rise=rise, windows=windows, age=.25, over=.12)
            if w > 2:
                with m.along((w / 2, 0), (w / 2, 2)):          # a window in its side, towards the harbour: it stands a hand out of the boards
                    with m.at(.78, -.1, 1.02):
                        box(m, "gloss", (-.3, -.004, -.02), (.3, .1, .68), bevel=0, hide="k", tint=TRIM)
                        Window(.48, .62, panes=(2, 1), trim=TRIM, deep=.05, wide=.07, room="sheer", plain=True).draw(m)


def on_the_tin(m, slopes):
    """A vent, a lightning rod and two sheets somebody replaced."""
    for k, x, back, thing in ((0, .2, .75, lambda s: rooftop.patch(m, "metal", .74, .5, s, "tin", "#76685a")), (0, 1.55, 1.9, lambda s: rooftop.vent(m, .34, slope=s, on="tin")),
                              (1, -2.1, .8, lambda s: rooftop.patch(m, "metal", .9, .6, s, "tin")), (1, -1.2, 2.1, lambda s: rooftop.vent(m, .42, slope=s, on="tin")),
                              (1, 3.1, 2.75, lambda s: rooftop.lightning(m, 1., s, "tin"))):
        with roofs.on(m, slopes[k], x, back) as steep, m.at(turn=180):
            thing(math.degrees(math.atan(steep)))


# the porch ----------------------------------------------------------------------------------------------------

def plinth(m, gap=.2):
    """Rendered masonry in the blue of old laundry, with slats where the air goes in under the floor."""
    z0, z1 = .12, FLOOR - .22
    for a, b, holes in (((X1, EDGE), (X0, EDGE), 5), ((X1, BACK), (X1, EDGE), 5), ((X0, EDGE), (X0, BACK), 5)):
        long = abs(a[0] - b[0]) + abs(a[1] - b[1])
        bays = [(k * (long - gap) / holes + gap, z0 + .1, (k + 1) * (long - gap) / holes, z1) for k in range(holes)]
        with m.along(a, b):
            walls.render(m, [(0, -.6), (long, -.6), (long, FLOOR - .1), (0, FLOOR - .1)], bays, tint=PLINTH, age=.25)
            walls.reveals(m, bays, .2, "stucco", PLINTH)
            band(m, "splash", 0, long, .05, .3, .5, -.003, bays)
            for x0, low, x1, top in bays:
                n = round((x1 - x0) / .105)
                for k in range(n):
                    x = x0 + (x1 - x0) * (k + .5) / n + m.rnd(-.006, .006)
                    beam(m, "gloss", (x, .07, low), (x, .07, top), .052, .024, up=(0, -1, 0), bevel=0, end="none", tint="#a9bac6", vary=.05)
                m.quads("dark", [[(x0, .2, low), (x1, .2, low), (x1, .2, top), (x0, .2, top)]], tint="black")
    with m.along((X0, BACK), (X1, BACK)):
        m.quads("stucco", [[(x, -.001, -.6), (x + .09, -.001, -.6), (x + .09, -.001, FLOOR - .1), (x, -.001, FLOOR - .1)] for x in (0, WIDE - .09)], tint=PLINTH)          # the ends of the walls at the sides
        porch.skirt(m, (0, 0), (WIDE, 0), -.6, FLOOR - .17, "boards", "#b9bdb8", age=.5)
        panel(m, "dark", [(.02, -.6), (WIDE - .02, -.6), (WIDE - .02, FLOOR - .15), (.02, FLOOR - .15)], y=.1, tint="black")


def veranda(m):
    """Six square posts under a boarded ceiling, a picket rail, and the steps off its end."""
    porch_more.decking(m, (X0, FRONT, X1, EDGE + .05), FLOOR, wide=.11, tint="#a9aca8", stuff="paint", soft=.006, rim=.14, bare=(0,))
    line = EDGE - .1
    for x in POSTS:
        porch.column(m, x, line, FLOOR, EAVE - .16, "square", .15, tint=TRIM)
    beam(m, "gloss", (X0 - .02, line, EAVE - .08), (X1 + .02, line, EAVE - .08), .16, .18, tint=TRIM)
    for s, x in ((-1, X0), (1, X1)):
        beam(m, "gloss", (x - s * .07, FRONT, EAVE - .08), (x - s * .07, line - .08, EAVE - .08), .14, .17, tint=TRIM)
    porch_more.ceiling(m, (X0 + .05, FRONT, X1 - .05, line), EAVE - .012, gap=.42, tint="#b4cfd6")
    for a, b in zip(POSTS, POSTS[1:]):
        porch.rail(m, (a - .075, line, FLOOR), (b + .075, line, FLOOR), high=.9, tint=TRIM)
    porch.rail(m, (X1 - .1, FRONT + .02, FLOOR), (X1 - .1, line - .08, FLOOR), high=.9, tint=TRIM)
    y = (FRONT + line) / 2 - .05
    porch.steps(m, 1.32, FLOOR - .03, X0 + .02, y, .0, 90, stuff="paint", tint="#9fa39f", going=.25, riser=.175, rails="picket", rail_tint=TRIM)
    box(m, "concrete", (X0 - 1.52, y - .75, -.5), (X0 - 1.02, y + .75, .03), bevel=.015, hide="b", tint="#b7b0a2")


def at_the_door(m):
    """What the ladies of the society have hung up over two hundred years, or so."""
    with m.along((X1, FRONT), (X0, FRONT)):
        brass(m, 6.78, FLOOR + 1.5, .3, .2, [("THE OLDISH HOUSE", "roman", .055, .25, .03), ("BUILT 1829", "roman", .01, .18, .03), ("OR THEREABOUTS", "roman", -.035, .2, .02), ("PLEASE DO NOT LEAN", "typed", -.07, .2, .016)], -.014)
        name_board(m, 3.62, FLOOR + 2.58 - .02)
        fittings.coach_lantern(m, 2.98 - .05, 0, FLOOR + 2.02, .3)
        fittings.door_mat(m, 3.62, -.42, FLOOR + .002, tint="#a08a63")
        bell(m, 4.3 - .03, FLOOR + 1.72)
    bench(m, 3.25, FRONT + .36, FLOOR, 1.15, 0, tint="#4d5b55")
    rocker(m, -1.35, FRONT + .62, FLOOR, 24, tint="#d9d6ca")
    rocker(m, -2.15, FRONT + .5, FLOOR, -14, tint="#d9d6ca", rock=3.)
    animals.cat(m, 3.5, FRONT + .36, FLOOR + .45, 15, "curled", "ginger")
    with m.at(POSTS[0] - .42, EDGE - .42, FLOOR):
        gardens.potted(m, "fern", "glazed", .3, .32, tint="royal")
    for k, (x, kind) in enumerate(((POSTS[2], "sun"), (POSTS[4], "#3f78a8"))):
        with m.at(x, EDGE - .02, 0, turn=180):
            cloth.flag(m, 0, 0, FLOOR + 1.22, kind, .6, 1.15)
    with m.along((X0, FRONT), (X0, BACK)):
        fittings.meter(m, 4.1, 0, FLOOR + .82, over(.25) - .3, plain=True)
        fittings.bulkhead(m, 5.45, 0, FLOOR + 2.1, cage=False, plain=True)
    shingle_sign(m, X1 - .42)
    anchor(m, X0 + .02, 6.34, .02)


def name_board(m, x, z):
    """The name board of a brig that did not see the reef. He kept it over the door; it paid for the house."""
    w, h = 1.5, .2
    with m.at(x, -.02, z):
        shape = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2 + .07, 0), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2 - .07, 0)]
        lettered(m, shape, [("CONSTANCIA", "roman", "#c9a24e", 0, 0, 1.3, .12)], "#2c3a4a", rim="#c9a24e", age=.9)


def bell(m, x, z):
    """A brass ship's bell on a bracket, its lanyard worn grey."""
    rod(m, "iron", (x, 0, z + .2), (x, -.2, z + .2), .012, 6, tint="black")
    lathe(m, "brass", [(.094, 0), (.105, 0), (.1, .012), (.078, .05), (.068, .12), (.05, .15), (0, .16)], x, -.16, z, 14, limit=50, tint="gold")
    floor(m, "dark", circle(.104, 14) + (x, -.16), z + .001, flip=True)
    rod(m, "rope", (x, -.16, z + .03), (x + .01, -.16, z - .24), .009, 5, tint="#b8ae98")
    lathe(m, "rope", [(0, 0), (.02, .015), (.014, .05), (0, .06)], x + .01, -.16, z - .29, 7, limit=80, tint="#b8ae98")


def shingle_sign(m, x):
    """An oval board hanging over the pavement, with a date on it that has been corrected once."""
    y = EDGE + .16
    rod(m, "iron", (x, EDGE - .1, EAVE - .1), (x, EDGE + .42, EAVE - .1), .012, 6, tint="black")
    for s in (-.17, .17):
        rod(m, "iron", (x, y + s, EAVE - .1), (x, y + s, EAVE - .3), .005, 4, end="none", tint="black")
    shape = circle(1, 22) * (.3, .2)
    for turn in (90, -90):
        with m.at(x, y, EAVE - .5, turn=turn):
            lettered(m, shape, [("THE OLDISH HOUSE", "roman", BLIND, 0, .075, .4, .045), ("1828", "roman", "#9a9a90", -.1, -.01, .12, .05), ("1829", "roman", BLIND, .07, -.01, .15, .065),
                                ("or so", "script", "#8d3a30", 0, -.1, .2, .06)], "#eceadf", rim=BLIND, thick=.014, age=0)
            plate(m, "paint", [(-.17, -.014), (-.035, -.008), (-.035, -.002), (-.17, -.008)], .001, y=-.0185, back=False, tint="#8d3a30")

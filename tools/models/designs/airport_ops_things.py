"""What the coast guard keeps behind its roller doors: an orange inflatable on a trailer, vests on hooks, buoys that broke loose and were brought back."""
import math

import numpy as np

from parts import marine_more, steel_more, walls, wheels
from parts.lamps import tube_light
from parts.marine import lifebuoy
from shop.solids import beam, box, lathe, panel, tube

from .airport_plan import words

WHITE, RED, ORANGE, GREY, SILVER = "#ebe7dc", "#c4452f", "#d9652b", "#5b6668", "#b4b9b5"
BACK = 6.2


def garage(m, doors):
    """In the front wall's frame. One door stands open on the boat, the other is down to the height of a man's knee."""
    (a, low, _, top), (_, _, d, _) = doors
    room(m, a - .3, d + .3, top + .25)
    for (x0, z0, x1, z1), up in zip(doors, (.95, .2)):
        walls.reveals(m, [(x0, z0, x1, z1)], .25, "stucco", WHITE, "lrt")
        steel_more.roller(m, (x0 + x1) / 2, z0, x1 - x0, z1 - z0, 0, open=up, tint=SILVER, age=.6)
    panel(m, "stucco", [(a - .3, 0), (d + .3, 0), (d + .3, top + .25), (a - .3, top + .25)], doors, .25, 3, flip=True, tint=WHITE)
    with m.at((doors[0][0] + doors[0][2]) / 2 + .1, 3.2, .03, turn=180):
        wheels.trailer(m, long=5.4, wide=1.9)
        with m.at(0, .15, .72):
            inflatable(m)
    shelves(m, 5.6, 8.6)
    for k, tint in enumerate((ORANGE, ORANGE, "#dcb33a", ORANGE, ORANGE)):
        vest(m, 5.5 + k * .55, tint)
    lifebuoy(m, 8.6, 2.3, BACK - .02, plain=True)
    for x, y, tint in ((9.6, -.48, RED), (9.5, -1.2, "#3f7a55")):
        buoy(m, x, y, tint, tint != RED, 0, "7")


def room(m, a, b, top):
    """Bare walls, a floor with an old stain, two tubes of light of which one is on."""
    for stuff, q, tint in (("smooth", [(a, BACK, 0), (b, BACK, 0), (b, BACK, top), (a, BACK, top)], "#cfcabd"), ("smooth", [(a, .01, 0), (a, BACK, 0), (a, BACK, top), (a, .01, top)], "#cfcabd"),
                           ("smooth", [(b, BACK, 0), (b, .01, 0), (b, .01, top), (b, BACK, top)], "#cfcabd"), ("smooth", [(a, .01, top), (a, BACK, top), (b, BACK, top), (b, .01, top)], "#d8d5ca"),
                           ("concrete", [(a, .0, .02), (b, .0, .02), (b, BACK, .02), (a, BACK, .02)], "#a9a598")):
        m.quads(stuff, [q], tint=tint)

    tube_light(m, a + 2.2, 2.4, top, 1.5), tube_light(m, b - 2.2, 2.4, top, 1.5, lights=False, plain=True)


def inflatable(m):
    """Five metres of rubber tube round a grey hull, her bow to +y, a console, two motors on a frame behind."""
    line = [(.92, -2.5, .42), (.93, -1.0, .42), (.92, .6, .44), (.74, 1.6, .5), (.36, 2.25, .58), (0, 2.45, .62)]
    line = line + [(-x, y, z) for x, y, z in line[-2::-1]]
    tube(m, "plastic", line, .24, 10, tint=ORANGE)
    for y, z in ((-1.6, .42), (-.4, .42), (.6, .44)):
        tube(m, "rubber", [(.92 + .245 * math.cos(u), y, z + .245 * math.sin(u)) for u in np.linspace(-1.2, 1.9, 6)], .03, 4, tint="#2f3233")
        tube(m, "rubber", [(-.92 - .245 * math.cos(u), y, z + .245 * math.sin(u)) for u in np.linspace(-1.2, 1.9, 6)], .03, 4, tint="#2f3233")
    sections = [(-2.45, .8, .0, .3), (-.5, .82, -.06, .3), (1.0, .7, .0, .34), (1.9, .38, .2, .42), (2.35, .03, .45, .5)]
    for s in (-1, 1):
        net = np.array([[(0, y, keel - .02), (s * half * .98, y, side)] for y, half, keel, side in sections])
        m.grid("gloss", net if s < 0 else net[::-1], tint="#aeb4b2")
    m.quads("gloss", [[(-.8, -2.45, .3), (.8, -2.45, .3), (.72, 1.0, .32), (-.72, 1.0, .32)], [(0, -2.45, -.02), (.8, -2.45, .3), (-.8, -2.45, .3), (-.4, -2.45, .14)]], tint="#8f9694")
    box(m, "gloss", (-.34, -.5, .3), (.34, .1, 1.15), bevel=.04, tint=WHITE)
    box(m, "glass", (-.3, .06, 1.15), (.3, .1, 1.5), bevel=0, tint="#8fb0aa", fade=.3)
    box(m, "rubber", (-.3, -1.4, .3), (.3, -.85, .8), bevel=.05, tint="#3a3d3e")
    box(m, "steel", (-.7, -2.55, .2), (.7, -2.4, .62), bevel=.02, tint=SILVER)
    for x in (-.32, .32):
        marine_more.outboard(m, x, -2.5, .62, big=True, tint="#2c2f31", tilt=28)


def shelves(m, a, b):
    """Steel shelves along the back wall with canisters, boxes and coils."""
    for x in (a, (a + b) / 2, b):
        for y in (BACK - .55, BACK - .05):
            beam(m, "steel", (x, y, 0), (x, y, 2.0), .04, .04, (0, 1, 0), 0, tint=GREY)
    for k, z in enumerate((.3, 1.0, 1.7)):
        box(m, "steel", (a, BACK - .58, z - .03), (b, BACK - .02, z), bevel=0, tint=GREY)
        x = a + .25
        while x < b - .4:
            wide = m.rnd(.3, .6)
            box(m, "plastic", (x, BACK - .5, z), (x + wide, BACK - .12, z + m.rnd(.2, .45)), bevel=.02, tint=m.pick((ORANGE, "#3d5f86", "#cfcabd", "#dcb33a", "#4c5557")))
            x += wide + m.rnd(.05, .2)


def vest(m, x, tint):
    """A life vest on its hook beside the shelves, flat against the side of the room."""
    with m.at(x, BACK - .1, 2.9):
        for s in (-1, 1):
            box(m, "canvas", (min(s * .03, s * .2), -.08, -.55), (max(s * .03, s * .2), 0, -.02), bevel=.03, tint=tint)
        box(m, "rubber", (-.2, -.09, -.38), (.2, -.01, -.34), bevel=0, tint="#2f3233")


def buoy(m, x, y, tint, can, turn, number):
    """A channel buoy of steel, back from the sea: a can is flat on top and green, a nun runs to a blunt point and is red. Weed has dried on the lower half."""
    with m.at(x, y, .0, turn=turn, lean=5 if can else -4):
        foot = [(0, .02), (.13, .02), (.16, .1), (.31, .2), (.32, .24), (.32, .62)]
        lathe(m, "steel", foot + ([(.335, .63), (.335, .67), (.32, .68), (.32, 1.16), (.29, 1.19), (0, 1.19)] if can else [(.335, .63), (.335, .67), (.31, .69), (.13, 1.32), (.1, 1.35), (0, 1.35)]), seg=14, limit=40, tint=tint)
        lathe(m, "paint", [(.168, .09), (.322, .19), (.327, .24), (.327, .3), (.325, .47)], seg=14, tint="#5d5a41")
        lathe(m, "plastic", [(.3235, .98), (.3235, 1.08)] if can else [(.256, .88), (.215, 1.03)], seg=14, tint="#dfe6de")
        top = 1.18 if can else 1.33
        tube(m, "steel", [(-.07, 0, top), (-.06, 0, top + .11), (.06, 0, top + .11), (.07, 0, top)], .014, 5, end="none", tint=GREY)
        if can:
            with m.at(0, -.3245, .83):
                words(m, number, "block", (.2, .2), 0, 0, WHITE, -.003)

"""The writer's house: a white block of rendered stone in a cage of iron galleries, with olive shutters, a garden gone wild behind an old brick wall, and
cats asleep wherever it is warm. Everything about the galleries is in lm_houses1_gallery.py, where the plan of the house is written down too, the
garden in lm_houses1_garden.py."""
import math

import numpy as np

from parts import animals, fittings, gardens, porch, props, roofs, rooftop, stone, walls
from parts.mouldings import moulding
from parts.wear import stain
from parts.windows import Window
from shop.order import model
from shop.solids import beam, box, lathe, panel, rod

from .lm_houses1_gallery import BACK, DECK, FRONT, GREEN, HOLE, MEETS, TERRACE, WX, X, Y, gallery
from .lm_houses1_garden import garden
from .lm_houses1_openings import Arched
from .lm_houses1_things import flags, rough_edge, step_rail

OLIVE, ROOF = "#c0b376", 8.36
WALL, TRIM = "#f5efdf", "#f8f4e9"
LOW, HIGH = TERRACE + .13, DECK + .12                          # where the sills are on the two floors
EDGE, NOSE = X + .2, Y + .28                                   # how far the terrace goes out at the sides and in front
SIDES = (1.6, 3.5, 5.7, 7.6)                                   # the windows of a side, from the front corner back: two pairs whose inner shutters meet


@model("cayo_writer_s_house", dirt=.2, soil=.36)
def writers_house(m, n):
    """Kept as a museum: clean paint, but the render is stained where the rain runs, and the writer's table stands as he left it."""
    shell(m)
    top(m)
    gallery(m)
    terrace(m)
    at_the_door(m)
    stair(m)
    behind(m)
    upstairs(m)
    garden(m)


# walls --------------------------------------------------------------------------------------------------------

def _tall(m, h, w, **how):
    how.setdefault("plain", h < 2.5)
    return Arched(w, h, "french", shade=OLIVE, rim=GREEN, room=m.pick(("sheer", "lamp", "gap", "shade", "sheer", "drapes")), pitch=.074 if h > 2.5 else .084, **how)


def _sash(m, w=1.05, h=1.75, **how):
    return Arched(w, h, "sash", rise=.34, shade=OLIVE, rim=GREEN, room=m.pick(("sheer", "halfblind", "gap")), pitch=.08, ajar=(6, 24), **how)


def shell(m):
    """The four walls, each with its table of openings: (how far along the wall, how high, what)."""
    door = Arched(1.5, 3.15, "door", rim=GREEN, sill=0, room="home", steps=19)
    over = Arched(.95, 2.44, "door", rim=GREEN, shade=OLIVE, sill=0, room="lamp", pitch=.084, plain=True)
    front = [(2.06, LOW, _tall(m, 2.72, 1.)), (5., TERRACE + .03, door), (7.2, LOW, _tall(m, 2.72, 1.)), (9.3, LOW, _tall(m, 2.72, 1.)),
             (2.2, HIGH, _tall(m, 2.3, .95)), (5., DECK + .015, over), (7.12, HIGH, _tall(m, 2.3, .95)), (9.22, HIGH, _tall(m, 2.3, .95))]
    left, right = ([(x, z, _tall(m, h, .9, plain=plain or h < 2.5)) for z, h in ((LOW, 2.66), (HIGH, 2.26)) for x in SIDES] for plain in (True, False))
    deep = FRONT - BACK
    right = [(deep - x, z, u) for x, z, u in right]
    back = [(2., TERRACE + .9, _sash(m)), (9.4, TERRACE + .9, _sash(m)), (6.1, .36, Arched(.95, 2.3, "french", rise=.3, rim=GREEN, sill=0, room="kitchen")),
            (2., DECK + .8, _sash(m)), (5.5, DECK + .8, _sash(m)), (9.4, DECK + .8, _sash(m))]
    for a, b, foot, things in (((WX, FRONT), (-WX, FRONT), .4, front), ((-WX, FRONT), (-WX, BACK), .4, left), ((WX, BACK), (WX, FRONT), .4, right),
                               ((-WX, BACK), (WX, BACK), -.6, back)):
        wall(m, a, b, foot, things)
    with m.along((WX, FRONT), (-WX, FRONT)):
        for x, side in ((0, 1), (2 * WX, -1)):
            for z0, z1 in ((TERRACE, DECK - .1), (DECK + .01, MEETS - .06)):
                quoins(m, x, z0, z1, side)


def quoins(m, x, z0, z1, side, high=.38, out=.035):
    """Corner blocks of plaster, long and short by turns, drawn for both walls that meet at x. 44 triangles each."""
    count = round((z1 - z0) / high)
    step = (z1 - z0) / count
    for k in range(count):
        a, b = (.66, .42) if k % 2 == 0 else (.42, .66)
        lo, hi = (x - out if side > 0 else x - a, -out, z0 + k * step + .006), (x + a if side > 0 else x + out, b, z0 + (k + 1) * step - .006)
        box(m, "stucco", lo, hi, bevel=.008, tint=TRIM, vary=.02)


def wall(m, a, b, foot, things):
    """One side of the house with what the weather has done to it: green at the foot, grey under the sills where nothing keeps the rain off."""
    long, low, holes = math.dist(a, b), TERRACE if foot > 0 else .06, [u.hole(x, z) for x, z, u in things]
    with m.along(a, b):
        walls.render(m, walls.slab(long, ROOF - foot, foot), holes, tint=WALL, age=.08)
        walls.band(m, "splash", 0, long, low, .55, .5, -.002, holes, "#8b8f62")
        for x, z, u in things if foot < 0 else ():
            for s in (-1, 1):
                stain(m, "drip", x + s * (u.w / 2 + .02), z - .1, m.rnd(.2, .34), m.rnd(.5, 1.1), .4, -.002)
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)


# roof ---------------------------------------------------------------------------------------------------------

def top(m):
    """A white roof behind a low parapet, with what stands on it: a squat chimney, the little house over the attic stair, the coolers."""
    mid, deep = (FRONT + BACK) / 2, FRONT - BACK
    for a, b in (((WX, FRONT), (-WX, FRONT)), ((-WX, FRONT), (-WX, BACK)), ((-WX, BACK), (WX, BACK)), ((WX, BACK), (WX, FRONT))):
        with m.along(a, b):
            walls.band(m, "streaks", .02, math.dist(a, b) - .02, ROOF + .24, .6, .4, -.002)
    with m.at(0, mid, 0):
        roofs.flat(m, 2 * WX, deep, ROOF, .46, .24, WALL, "#e3dfd2", finish="coated")
    moulding(m, [(WX, BACK), (WX, FRONT), (-WX, FRONT), (-WX, BACK)], "cornice", ROOF + .24, .22, .13, True, stuff="stucco", tint=TRIM, steps=1, joint=0)
    with m.at(0, 0, ROOF + .02):
        with m.at(.9, -1.3, 0):
            rooftop.chimney(m, .66, .52, 1.02, on="tar", kind="cap", stuff="oldbrick")
        with m.at(3.1, -3.9, 0):
            stair_house(m)
        with m.at(-2.2, -3.6, 0, turn=4):
            rooftop.condenser(m, on="tar")
        for x, y, h in ((-3.9, -.4, .5), (2.9, .9, .35)):
            with m.at(x, y, 0):
                rooftop.vent(m, h, on="tar")
        with m.at(-.9, 1.2, 0):
            rooftop.hatch(m, .8, .8, on="tar", tint="silver")
        for x, y, w, d in ((-3.2, 1.3, 1.7, 1.1), (1.8, -5., 1.3, .7), (-.6, -2.2, 1., .8)):
            rooftop.puddle(m, x, y, .004, w, d, wet=x < 0)


def stair_house(m, w=1.5, d=1.3, h=1.28):
    """Weathered clapboards, one window, a hipped hat of tin."""
    for k, (a, b) in enumerate((((w / 2, d / 2), (-w / 2, d / 2)), ((-w / 2, d / 2), (-w / 2, -d / 2)), ((-w / 2, -d / 2), (w / 2, -d / 2)), ((w / 2, -d / 2), (w / 2, d / 2)))):
        long = math.dist(a, b)
        with m.along(a, b):
            u = Window(.62, .5, "sash", (2, 1), shutters=None) if k in (0, 3) else None
            walls.siding(m, walls.slab(long, h, -.02), [(long / 2 - .31, .55, long / 2 + .31, 1.05)] if u else [], "#8f9694", .15, age=.5)
            for x, side in ((0, 1), (long, -1)):
                walls.corner(m, x, 0, h, .07, .022, "#b9bdb8", .4, side)
            if u:
                with m.at(long / 2, 0, .55):
                    u.draw(m)
    roofs.hip(m, w, d, h, .42, roofs.Style("seam", "#a9b0ad", trim="#b9bdb8", under="silver", gutter=None, thick=.06))


# what one walks on --------------------------------------------------------------------------------------------

def terrace(m):
    """Flagstones on three sides of the house over an edge of rough blocks, with steps in front and at the back end of the stair's side."""
    for s in (1, -1):
        x0, x1 = sorted((s * WX, s * EDGE))
        flags(m, x0, BACK - .2, x1, FRONT, TERRACE, across=True)
    flags(m, -EDGE, FRONT, EDGE, NOSE, TERRACE, deep=(.4, .66), long=(.5, 1.15))
    ring = [(EDGE - .04, BACK - .17), (EDGE - .04, NOSE - .04), (.04 - EDGE, NOSE - .04), (.04 - EDGE, BACK - .17)]
    for a, b in zip(ring, ring[1:]):
        rough_edge(m, a, b, 0., TERRACE - .01)
    for s in (1, -1):
        rough_edge(m, *[(s * x, BACK - .17) for x in ((WX, EDGE - .04) if s > 0 else (EDGE - .04, WX))], 0., TERRACE - .01)
        rough_edge(m, *[(s * WX, y) for y in ((BACK, BACK - .17) if s > 0 else (BACK - .17, BACK))], 0., TERRACE - .01)
    _ways_up(m)


def _ways_up(m):
    """Its two flights of stone steps, with an iron rail on either side."""
    for w, x, y, turn in ((2.9, .6, NOSE - .03, 180), (1.5, 6.55, BACK - .17, 0)):
        with m.at(x, y, .02, turn=turn):
            _flight(m, w, TERRACE - .03)
    for x in (.6 - 1.5, .6 + 1.5):
        step_rail(m, (x, NOSE - .1, TERRACE), (x, NOSE + .98, .02), run=.25)
    for x in (5.78, 7.32):
        step_rail(m, (x, BACK - .1, TERRACE), (x, BACK - 1.1, .02), run=.25)


def _flight(m, w, rise, going=.36, riser=.19, tint="#b3aca2"):
    """The shared steps, and the ends of their rounded lips, which those leave open because mostly a wall stands beside them."""
    stone.steps(m, w, rise, tint=tint, cheeks=None, going=going, riser=riser)
    count = round(rise / riser)
    for k in range(count):
        for s in (-1, 1):
            p = np.array([(s * w / 2, -going * (k + 1) - out, rise * (1 - k / count) + up) for out, up in stone.NOSE])
            m.put("stone", p, [(0, j, j + 1)[::-s] for j in range(1, len(p) - 1)], np.repeat([[s, 0., 0.]], len(p), 0), p[:, 1:], tint=tint)


def stair(m, w=.94):
    """The wooden stair that climbs inside the gallery from the back towards the front, and the chain that keeps visitors off it at night."""
    x, y, rise = (HOLE[0] + HOLE[2]) / 2, HOLE[3], DECK - TERRACE
    porch.steps(m, w, rise, x, y, TERRACE, turn=180, stuff="gloss", tint=GREEN, going=.25, riser=.19)
    run, high = .25 * (math.ceil(rise / .19 - 1e-6) - 1), rise / math.ceil(rise / .19 - 1e-6)
    for s in (-1, 1):
        a, b = np.array([x + s * (w / 2 + .01), y + .02, DECK]), np.array([x + s * (w / 2 + .01), y - run - .02, TERRACE + high])
        for p, h in ((a, 1.), (b - (0, 0, high), 1.12)):
            beam(m, "gloss", p, p + (0, 0, h), .075, .075, bevel=.006, tint=GREEN)
        for lift, wide, t in ((.9, .1, .035), (.45, .032, .07)):
            beam(m, "gloss", a + (0, 0, lift), b + (0, 0, lift), wide, t, bevel=.005, tint=GREEN)
        for t in (.25, .5, .75):
            p = a + (b - a) * t
            beam(m, "gloss", p - (0, 0, .1), p + (0, 0, .88), .05, .05, bevel=.004, tint=GREEN)
    fittings.chain(m, (x - w / 2, b[1], TERRACE + .85), (x + w / 2, b[1], TERRACE + .85), .12, .0085, tint="white")


# people -------------------------------------------------------------------------------------------------------

def at_the_door(m):
    """A yellow threshold, a lantern, two bronze plates that nobody reads, and the chair where the guide waits for the next lot of visitors."""
    with m.along((WX, FRONT), (-WX, FRONT)):
        box(m, "gloss", (4.2, -.16, TERRACE), (5.8, .1, TERRACE + .035), bevel=.01, hide="b", tint="mustard")
        fittings.coach_lantern(m, 3.62, 0, TERRACE + 2.15, high=.36)
        for x, z, w, h in ((3.62, TERRACE + 1.45, .42, .3), (6.0, TERRACE + 1.5, .36, .26)):
            plaque(m, x, z, w, h)
    with m.at(3.55, FRONT + .5, TERRACE, turn=8):
        props.prop(m, "chair_cafe", 0, 0, 0, turn=-12, light=True)
    with m.at(-4.4, FRONT + .42, TERRACE, turn=2):
        props.prop(m, "bench")


def plaque(m, x, z, w, h):
    """A cast plate with a raised edge and lines too worn to read."""
    box(m, "brass", (x - w / 2, -.018, z - h / 2), (x + w / 2, 0, z + h / 2), bevel=.006, hide="b", tint="#5d4a33")
    for k in range(6):
        wide, low = w * (.3 if k == 0 else m.rnd(.34, .42)), z + h * (.34 - .125 * k)
        box(m, "brass", (x - wide, -.0205, low), (x + wide, -.018, low + h * (.07 if k == 0 else .045)), bevel=0, hide="b", tint="#a58a58")


def behind(m):
    """The side nobody photographs: bare wall, the pipes, the meter, the cats' breakfast."""
    with m.along((-WX, BACK), (WX, BACK)):
        box(m, "concrete", (5.45, -.95, -.6), (6.75, .02, .36), bevel=.02, tint="#b5b0a4")
        box(m, "concrete", (5.3, -1.3, -.6), (6.9, -.95, .18), bevel=.02, tint="#aaa599")
        fittings.meter(m, 7.9, 0, 1.75, top=3.9)
        fittings.conduit(m, [(7.6, 0, 1.2), (7.6, 0, 3.55), (10.9, 0, 3.55)], tint="white", boxes=(0,))
        fittings.downpipe(m, 11., 0, .06, ROOF - .15, out=.02, tint="#e4e1d6")
        rod(m, "gloss", (.3, -.05, .06), (.3, -.05, ROOF - .1), .04, 8, tint="#e4e1d6")
        fittings.bulkhead(m, 5.2, 0, 2.45, tint="white")
        fittings.tap_and_hose(m, 3.5, 0, .62, side=.45)
        rooftop.split(m, 4.35, .02, tint="white", wall=False)
        _mended(m)
        for k, (wide, high) in enumerate(((3.1, 1.5), (1.44, 5.6), (1.34, 5.0))):           # the last one only fills what chance left open
            with m.at(.02, -.012 - .0019 * k, 0, size=1.25):           # a little larger, and a third of a layer apart: then no two leaves lie in one plane
                gardens.fig(m, wide / 1.25, high / 1.25, .85, plain=k == 2)
        props.prop(m, "bin", 1.1, -.75, .07, turn=170, tint="#5c7a68", light=True)
        props.prop(m, "stepladder", 3.0, -.4, .07, turn=84, light=True)
        for k, (x, paint) in enumerate(((5.62, "royal"), (5.84, "red"), (6.06, "mustard"), (5.72, "teal"), (5.96, "white"))):
            lathe(m, "gloss", [(.055, .36), (.078, .395), (.074, .4), (.05, .372), (0, .37)], x, -.78 if k < 3 else -.6, 0, 10, limit=50, tint=paint)
        animals.cat(m, 6.3, -.27, .36, 186, "stretched", "tabby")


def _mended(m):
    """Where the render has come off and been put back, a little whiter and smoother than the rest."""
    for x, z, w, h in ((7.1, 3.1, 1.3, .9), (4.1, 4.1, .9, 1.5), (8.35, 6.2, .7, 1.1), (3.6, 7.2, 1.5, .6), (10.5, 2.6, .8, 1.)):
        a = m.dice.uniform(0, .6, 9) + np.arange(9) * 2 * math.pi / 9
        panel(m, "smooth", np.stack([x + w / 2 * np.cos(a), z + h / 2 * np.sin(a)], -1), y=-.0035, cut=3., tint="#fbf7ec")


def upstairs(m):
    """The writer's table in the shade of the gallery: a typewriter, a pile of pages under a stone, a glass. And a cat in his chair."""
    with m.at(-2.9, FRONT + .62, DECK):
        table(m)
        props.prop(m, "rocker", 1.2, .25, 0, turn=205, light=True)
    props.prop(m, "chair_cafe", WX + .6, 1.9, DECK, turn=-80, light=True)


def table(m, w=1.15, d=.6, h=.74):
    look = dict(bevel=.006)
    box(m, "varnish", (-w / 2, -d / 2, h - .03), (w / 2, d / 2, h), tint="tan", **look)
    for x in (-w / 2 + .06, w / 2 - .06):
        for y in (-d / 2 + .06, d / 2 - .06):
            beam(m, "varnish", (x, y, 0), (x, y, h - .03), .05, .05, tint="tan", taper=.8, bevel=.004)
    box(m, "varnish", (-w / 2 + .05, -d / 2 + .05, h - .13), (w / 2 - .05, d / 2 - .05, h - .03), tint="brown", bevel=.004)
    with m.at(.05, .02, h, turn=8):
        typewriter(m)
    for k in range(5):
        with m.at(-.4, .02, h + .004 * k, turn=m.rnd(-7, 7)):
            box(m, "paint", (-.105, -.148, 0), (.105, .148, .004), bevel=0, tint="#ece7d8")
    lathe(m, "stone", [(.045, 0), (.05, .02), (.03, .04), (0, .045)], -.4, .04, h + .02, 8, tint="#8f8c86")
    lathe(m, "bottleglass", [(.036, 0), (.038, .004), (.038, .17), (.014, .21), (.013, .27), (.016, .272), (.016, .28), (0, .28)], .44, .12, h, 10, tint="#35240f")
    lathe(m, "bottleglass", [(.03, 0), (.036, .09), (.033, .09), (.028, .01), (0, .01)], .35, -.1, h, 10, tint="#d8ddd6")


def typewriter(m):
    """A black portable of the thirties: body, a bank of round keys, the roller with a page in it."""
    black = dict(tint="#1b1c1d")
    box(m, "gloss", (-.15, -.1, .012), (.15, .13, .05), bevel=.008, **black)
    box(m, "gloss", (-.14, -.1, .05), (.14, .0, .125), bevel=.012, **black)
    for s in (-1, 1):
        box(m, "gloss", (s * .145 - .012, -.1, .05), (s * .145 + .012, .05, .1), bevel=.006, **black)
    rod(m, "rubber", (-.15, -.055, .145), (.15, -.055, .145), .02, 9, tint="black")
    for s in (-1, 1):
        rod(m, "rubber", (s * .15, -.055, .145), (s * .18, -.055, .145), .015, 8, tint="black")
    box(m, "paint", (-.1, -.062, .15), (.1, -.06, .31), bevel=0, tint="#efeadb")
    for k in range(7):
        box(m, "paint", (-.082, -.0588, .288 - .016 * k), (.082 - (.06 if k == 6 else 0), -.0584, .291 - .016 * k), bevel=0, hide="lrktb", tint="#55524c")
    for row in range(4):
        y, z = .02 + .028 * row, .107 - .012 * row
        box(m, "gloss", (-.125, y - .004, .05), (.125, y + .004, z - .006), bevel=0, hide="b", **black)
        keys = [(-.113 + .0235 * k + .006 * row, y) for k in range(10)]
        m.quads("gloss", [[(x - .0085, y - .0085, z), (x + .0085, y - .0085, z), (x + .0085, y + .0085, z), (x - .0085, y + .0085, z)] for x, y in keys], tint="#d9d3c2")

"""The two-room cottages of Islas del Sol. The first is the example for everybody who makes houses: read it from `gabled` down.

Floor at .5, front wall 1.4 m behind the front of the lot, door a little left of the middle as you walk up to it, all as in kit_sol_town.py.
Nothing stands outside the lot of 7.5 by 9 m: the front steps are cut into the porch, the back ones stand in the corner beside the kitchen.
"""
import math

import numpy as np

from parts import cloth, fittings, gardens, marine_more, porch, props, rooftop, roofs, walls, windows
from parts.doors import Door
from parts.wear import free
from parts.windows import Window
from shop.order import model
from shop.outline import clip, span
from shop.solids import beam, floor, panel, plate

from .cottages_things import meter

FLOOR, FOOT, SILL, LOW = .5, .34, .2, -.7          # the floor; where the boards start; the timber under them; how far down the piers go
FRONT, EDGE, TOP = 3.1, 4.46, 3.                   # the front wall, the porch's edge, and where the walls end


@model("sol_clapboard_cottage_{:02d}", (1,), dirt=1.1)
def gabled(m, n):
    """Gable to the street, a porch across the front, and behind it a lean-to kitchen with the back door in its corner. A fisherman's."""
    half, back, kitchen = 3.5, -2.5, (-3.5, 1., -4.3)          # half the width; the main back wall; the kitchen's left, right and back
    look = dict(tint="butter", trim="white")
    shut = dict(shutters="bahama", shade="teal", pitch=.06, trim="white")
    tin = roofs.Style("crimp", tint="#d3d0c3", under="haint", age=.6)
    under(m, [(half, FRONT), (-half, FRONT), (-half, kitchen[2]), (kitchen[1], kitchen[2]), (kitchen[1], back), (half, back)])
    wall(m, (half, FRONT), (-half, FRONT), [(1.75, .72, Window(.95, 1.35, shutters="louvre", shade="teal", pitch=.06)), (4.4, 0, Door(.92, 2.06, "plank", "coral")),
                                            (6.15, .72, Window(.62, 1.35, shutters="louvre", shade="teal", pitch=.06))], rise=1.78, **look)
    wall(m, (-half, FRONT), (-half, back), [(1.5, .72, Window(.85, 1.3, **shut)), (4.1, .72, Window(.85, 1.3, **shut))], **look)
    wall(m, (half, back), (half, FRONT), [(1.5, .72, Window(.85, 1.3, **shut)), (4., .72, Window(.85, 1.3, extra=cooler))], **look)
    wall(m, (-half, back), (half, back), [(5.45, 0, Door(.82, 2., "panel", "teal"))], rise=1.78, gone=[(.05, FOOT, 4.45, 2.6)], **look)
    lean_to(m, kitchen, back, tin, look)
    with m.at(0, (FRONT + back) / 2, turn=90):
        slopes = roofs.gable(m, FRONT - back, 2 * half, TOP, 1.72, tin, over=.38, rake=.34)
        rooftop.spread(m, slopes[0], "crimp", ["vent", "patch", "mess"])
        rooftop.spread(m, slopes[1], "crimp", ["dish", "patch"], top=4.6)          # the dish where a ladder reaches
    veranda(m, half, roofs.Style("crimp", tint="#c9c7bd", under="haint", age=.85))
    on_the_porch(m, half)
    at_the_back(m, 1.95, back, kitchen)


# the house ----------------------------------------------------------------------------------------------------

def battened(m, shape, holes, tint, age, wide=.3, near=.045):
    """Upright boards with a batten over every joint. The boards have no sides, which nobody sees and which would stand out through a steep roof. They end
    beside the battens with a dark strip between: corners that lie under a batten would be taken for shaded, and the whole board with them."""
    shape = np.asarray(shape, float)
    low, high, long = shape[:, 1].min(), shape[:, 1].max(), shape[:, 0].max()
    stops = np.linspace(0, long, round(long / wide) + 1)
    piece = lambda a, b: clip(np.array([(a, low), (b, low), (b, high), (a, high)]), shape)
    for a, b in zip(stops, stops[1:]):
        panel(m, "paint", piece(a + near, b - near), holes, -.018, 1., upright=True, tint=tint, vary=.07)
        tall = m.rnd(.35, 1.3)
        if m.chance(age):
            _bared(m, a, b, low, tall, holes, age)
    for x in stops:
        panel(m, "paint", piece(max(x - near, 0), min(x + near, long)), holes, -.018, 1.6, upright=True, tint=tint)
    for x in np.clip(stops, .03, long - .03):
        for a, b in free(*span(shape[:, ::-1], x), [(h[1], h[3]) for h in holes if h[0] - .03 < x < h[2] + .03]):
            beam(m, "paint", (x, -.027, a), (x, -.027, b), .05, .02, up=(0, -1, 0), bevel=0, cut=1.6, end="none", hide="b", tint=tint, vary=.05)


def _bared(m, a, b, low, tall, holes, age):
    """An upright board that has lost its paint from the foot up, as far as tall. One that ends at a door or a window keeps it."""
    if any(h[0] < b and h[2] > a and h[1] < low + tall for h in holes):
        return
    fade = np.clip(.5 + age * m.dice.uniform(.1, .4, 2), 0, 1)
    m.quads("chips", [[(a, -.0195, low), (b, -.0195, low), (b, -.0195, low + tall), (a, -.0195, low + tall)]],
            np.array([(0, 0), (0, b - a), (tall, b - a), (tall, 0)]) + m.dice.uniform(0, 5, 2), fade=(fade[0], fade[1], .46, .46))


CLAD = dict(      # what a wall is covered with
    lap=walls.siding, wide=lambda m, shape, holes, tint, age: walls.siding(m, shape, holes, tint, .145, .024, age=age), batten=battened,
    block=lambda m, shape, holes, tint, age: walls.render(m, shape, holes, tint, "block", age))


def cooler(m, u):
    """The shared air conditioner with the ends of its louvres closed: one walks by at arm's length."""
    windows.cooler(m, u)
    a, f, k = min(.62, u.w - .08) / 2 - .03, -.433, -.419
    m.quads("plastic", [[(x, f, .058), (x, k, .058), (x, k, .406), (x, f, .406)][::way] for x in (-a, -.03, .03, a) for way in (1, -1)], tint="chalk")


def wall(m, a, b, things=(), tint="butter", trim="white", rise=0., high=TOP, end=None, gone=(), age=.55, kind="lap", peak=.5, weeds=.35, ends=(1, 1), crown=()):
    """Lapped boards from a to b, left to right from outside, up to high; end is its height on the right where the top slopes, rise what a gable adds.
    things are (along, up from the floor, window or door), gone the places that something else hides. kind is one of CLAD, peak where a gable's top
    is between 0 and 1, crown the corners of any other top edge from right to left, weeds how many grow at its foot, ends which of its two ends have
    a corner board."""
    wide, end = math.dist(a, b), high if end is None else end
    shape = walls.gable(wide, high - FOOT, rise, FOOT, peak) if rise else [(0, FOOT), (wide, FOOT), (wide, end), *crown, (0, high)]
    holes = [u.hole(x, FLOOR + up) for x, up, u in things]
    with m.along(a, b):
        CLAD[kind](m, shape, holes + list(gone), tint=tint, age=age)
        for x, up, u in things:
            with m.at(x, 0, FLOOR + up):
                u.draw(m)
        for x, side, z in ((0, 1, high), (wide, -1, end))[1 - ends[0]:1 + ends[1]]:
            walls.corner(m, x, FOOT - .02, z, .1, .024 if side > 0 else .021, trim, side=side)          # where two walls run on in one line both have one, in two planes
        beam(m, "bare", (0, .05, SILL + .07), (wide, .05, SILL + .07), .1, .16, bevel=.006, tint="grey")
        gardens.weeds(m, wide, weeds, plain=True)


def under(m, ring, rooms=((-3.5, -2.5, 3.5, 3.1), (-3.5, -4.3, 1., -2.5)), wide=.36, stuff="coral", tint=None, gap=2.6):
    """What the house stands on: piers of coral rock into the ground, and the dark between them. rooms are the floors over it, as x0, y0, x1, y1."""
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        long = math.dist((x0, y0), (x1, y1))
        n = max(1, round(long / gap))
        for k in range(n):
            x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            porch.pier(m, x - math.copysign(.19, x), y - math.copysign(.19, y), LOW, SILL, wide, stuff, tint, cap=False)
    for x0, y0, x1, y1 in rooms:
        floor(m, "dark", [(x1, y1), (x0, y1), (x0, y0), (x1, y0)], SILL + .1, flip=True)


def lean_to(m, plan, y, tin, look):
    """The kitchen and the bath under one low slope against the back wall."""
    (x0, x1, back), low, high = plan, 2.3, 2.78
    wall(m, (x0, back), (x1, back), [(1.15, 1.05, Window(.6, .7, "jalousie")), (3.2, .85, Window(1., .8, "slider"))], high=low, **look)
    wall(m, (x0, y), (x0, back), high=high, end=low, **look)
    wall(m, (x1, back), (x1, y), high=low, end=high, **look)
    with m.at((x0 + x1) / 2, (y + back) / 2, turn=180):
        roofs.shed(m, x1 - x0, y - back, low, high, tin, over=.28, side=.22)


def flight(m, wide, x, y, turn=0., rise=.86, tint=None, stuff="dock", going=.28, inset=.13):
    """Wooden steps from the floor's edge at x, y down towards +y and on into the ground, which may fall away. The strings are sawn to the shape of the
    treads, cut off plumb at the foot, and stand in from the ends of the treads to clear the piers on either side. 320 triangles."""
    n = math.ceil(rise / .18 - 1e-6)
    high, look = rise / n, dict(tint=tint, vary=.06)
    tops = [FLOOR - high * (k + 1) for k in range(n - 1)]
    saw = [(y_, top - .036) for k, top in enumerate(tops) for y_ in (k * going, (k + 1) * going)]
    with m.at(x, y, turn=turn):
        for k, top in enumerate(tops):
            for c in (.07, .212):
                beam(m, stuff, (-wide / 2, k * going + c, top - .018), (wide / 2, k * going + c, top - .018), .136, .036, bevel=.005, **look)
            beam(m, stuff, (-wide / 2 + .02, k * going, top + high / 2 - .036), (wide / 2 - .02, k * going, top + high / 2 - .036), .02, high - .02, bevel=0, **look)
        for s in (-1, 1):
            with m.at(s * (wide / 2 - inset), turn=90):
                plate(m, stuff, [(0, saw[0][1] - .26), (saw[-1][0], saw[-1][1] - .1)] + saw[::-1], .045, y=-.0225, tint=tint)


# the porch ----------------------------------------------------------------------------------------------------

def veranda(m, half, tin):
    """A deck on posts under a tin roof of its own, its ceiling in the blue that keeps the wasps away. The steps are cut into its edge."""
    line, stops = EDGE - .12, (-half + .12, -1.56, -.24, 1.6, half - .12)
    porch.deck(m, -half, FRONT, -1.5, EDGE, FLOOR, age=.7), porch.deck(m, -.3, FRONT, half, EDGE, FLOOR, age=.5), porch.deck(m, -1.5, FRONT, -.3, 3.9, FLOOR, age=.9)
    flight(m, 1.18, -.9, 3.9)
    for k, x in enumerate(stops):
        porch.pier(m, x, line, LOW, FLOOR - .17, .28, "block", "chalk")
        porch.column(m, x, line, FLOOR, 2.36, "chamfer", .1)
        for way in (-1, 1):
            if 0 <= k + way < len(stops):
                porch.bracket(m, x + way * .05, line, 2.36, (way, 0), .3, tint="teal")
    beam(m, "gloss", (-half, line, 2.45), (half, line, 2.45), .11, .18, tint="white")
    for x in (stops[0], stops[-1]):
        beam(m, "gloss", (x, FRONT, 2.45), (x, line, 2.45), .1, .17, tint="white")
        porch.rail(m, (x, FRONT + .02, FLOOR), (x, line - .05, FLOOR), top="teal")
    for a, b in ((0, 1), (2, 3), (3, 4)):
        porch.rail(m, (stops[a] + .05, line, FLOOR), (stops[b] - .05, line, FLOOR), top="teal")
    porch.skirt(m, (half, line), (-.24, line), -.2, FLOOR - .17), porch.skirt(m, (-1.56, line), (-half, line), -.2, FLOOR - .17)
    with m.at(0, (FRONT + line + .05) / 2):
        roofs.shed(m, 2 * half, line + .05 - FRONT, 2.5, 2.86, tin, over=.24, side=.2)


def on_the_porch(m, half):
    """Somebody sits here every evening: a rocker, a radio on a crate, what came off the boat."""
    props.prop(m, "rocker", 2.45, 3.68, FLOOR, turn=18, light=True)
    props.prop(m, "crate_wood", 1.72, 3.5, FLOOR, turn=4, light=True)
    props.prop(m, "radio", 1.72, 3.5, FLOOR + props.top("crate_wood"), turn=12, light=True)
    props.prop(m, "boots", -.1, 3.35, FLOOR, turn=-20, light=True)
    fittings.door_mat(m, -.9, 3.5, FLOOR)
    cloth.towel(m, .72, EDGE - .12, FLOOR + .95, turn=180, tint="coral")
    with m.at(-3., 4., FLOOR):
        gardens.potted(m, "croton", plain=True)
    with m.at(-2.45, 3.45, FLOOR):
        gardens.potted(m, "geranium", plain=True)
    with m.along((half, FRONT), (-half, FRONT)):
        fittings.bulkhead(m, 5.15, 0, FLOOR + 1.95, cage=False, age=.6)
        fittings.house_number(m, 3.62, 0, FLOOR + 1.62, "14", .11)
        fittings.vent(m, half, 0, 3.75, .62, .5)
        props.floats(m, 3.1, FLOOR + 1.75, 4, .5, light=True)
    fittings.string_lights(m, [(half - .1, EDGE - .2, 2.34), (1.6, EDGE - .2, 2.34), (-.24, EDGE - .2, 2.34)], sag=.1, plain=True)
    gardens.hanging_basket(m, -2.4, EDGE - .3, 2.36, plain=True)


def at_the_back(m, x, y, kitchen):
    """The kitchen door's own stoop, the gas, the tap, the traps waiting for the season, and the meter round the corner."""
    porch.deck(m, x - .6, y - .85, x + .6, y, FLOOR, run="x", age=.8)
    flight(m, 1.1, x, y - .85, 180)
    for dx in (-.5, .5):
        porch.column(m, x + dx, y - .78, LOW, FLOOR - .17, "square", .1, tint="grey")
    marine_more.traps(m, 3.02, -3.72, 0, across=1, along=1, up=3)
    with m.along((kitchen[1], kitchen[2]), (kitchen[1], y)):
        fittings.tap_and_hose(m, .45, 0, .62, side=.3)
    with m.along((-3.5, y), (3.5, y)):
        fittings.bulkhead(m, 6.1, 0, FLOOR + 1.95, age=.8)
        with m.at(6.6, -.3):
            fittings.gas_bottles(m, n=1, cage=False)
    with m.along((3.5, y), (3.5, FRONT)):
        meter(m, 2.75, 1.55, top=2.72)

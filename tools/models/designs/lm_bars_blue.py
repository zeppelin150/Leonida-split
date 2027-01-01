"""The Blue Purgatory from the street: a long clapboard house of two storeys, lilac once, with blue doors on everything that opens, a porch on two floors at the
end, and a neon sign that climbs the corner in steps. The yard is in lm_bars_blue_yard.py.
"""
import math

import numpy as np

from parts import fittings, lamps, plants_more, porch, roofs, rooftop, signs, signs_more, wheels
from parts.doors import Door
from parts.porch_more import ceiling
from parts.sheets import LEAD
from parts.walls import corner, siding, slab
from parts.wear import band
from parts.windows import Window
from shop import letters as writing
from shop.outline import grow
from shop.solids import beam, box, floor, plate, rod, sweep, tube

from . import lm_bars_bits as bits
from .lm_bars_bits import OUT, sized

X0, X1, PORCH, Y0, Y1, FLOOR, UP, EAVE, RISE, KERB = -8.6, .2, 2.0, 1.3, 7., .16, 2.86, 5.35, 1.62, 8.4
LILAC, BLUE, SALMON, DEEP = "#cfd1de", "#5c90cc", "#dc9272", "#3d6fae"
PAVE = .06


def house(m):
    """Four walls of clapboard, every window with its blue boards."""
    street_side(m), back_side(m), ends(m), porches(m), roof(m)
    for a, b in (((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0)), ((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1))):
        with m.along(a, b):
            box(m, "concrete", (-.02, -.03, -.6), (math.dist(a, b) + .02, .2, FLOOR), bevel=.01, hide="f", tint="#8f8d88")


def grille(m, u):
    """White iron before a window: bars, and two hearts of scrollwork where the bars are weakest."""
    w, h, y = u.w / 2, u.h, -.02
    for x in np.linspace(-w + .07, w - .07, 7):
        rod(m, "iron", (x, y, .03), (x, y, h - .03), .008, 5, end="none", tint="white")
    for z in (.1, h - .1):
        rod(m, "iron", (-w, y, z), (w, y, z), .01, 5, end="none", tint="white")
    t = np.linspace(0, 2 * np.pi, 15)
    for z in (h * .34, h * .66):
        for s in (-1, 1):
            tube(m, "iron", np.stack([s * .055 + .05 * np.cos(t), 0 * t + y - .012, z + .085 * np.sin(t)], -1), .007, 4, end="none", tint="white")


def propped(m, u):
    """A shutter of blue boards hung from the head of an upstairs window and propped open like an eyelid."""
    open_ = m.rnd(26, 38)
    with m.at(-u.w / 2 - .06, -.06, u.h + .04, tip=-open_):
        with m.at(0, 0, -u.h - .02):
            bits.boarded(m, u.w + .12, u.h + .02, BLUE, 6)
    reach = (u.h * .8) * math.sin(math.radians(open_))
    for s in (-1, 1):
        rod(m, "iron", (s * u.w * .42, -.02, .1), (s * u.w * .42, -.06 - reach, u.h - u.h * .8 * math.cos(math.radians(open_)) + .02), .008, 5, tint="black")


def low(w=.95, h=1.45):
    return Window(w, h, "sash", (3, 2), trim=SALMON, sash="white", shutters="board", shade=BLUE, room="cafe", hood=None, wide=.1, extra=grille, age=.3)


def high(w=.9, room="sheer"):
    return Window(w, 1.3, "sash", (2, 1), trim=SALMON, sash="white", room=room, hood=None, wide=.1, extra=propped, age=.3)


def draw(m, units):
    for x, z, u in units:
        with m.at(x, 0, z):
            u.draw(m)


def street_side(m):
    """Two barred windows, the front door nobody uses before four, and four propped shutters above."""
    long = X1 - X0
    door = Door(1.05, 2.15, "glass", "white", trim=SALMON, hood=None, room="bar", lining=.14)
    units = [(1.35, .78, low()), (3.25, .78, low()), (7.55, .78, low()), (5.5, FLOOR, door), (1.35, 3.25, high()), (3.25, 3.25, high(room="lamp")), (5.5, 3.25, high()), (7.55, 3.25, high(room="blind"))]
    with m.along((X1, Y1), (X0, Y1)):
        siding(m, slab(long, EAVE - FLOOR, FLOOR), [u.hole(x, z) for x, z, u in units], tint=LILAC, age=.35, spots=2)
        draw(m, units)
        for s in (-1, 1):                                            # the blue doors over the door
            with m.at(5.5 + s * .62, -.05, FLOOR + .05, turn=-s * 12 + (0 if s > 0 else 180)):
                bits.boarded(m, .52, 2.1, BLUE, 3)
        corner(m, 0, FLOOR, EAVE, .15, tint=BLUE), corner(m, long, FLOOR, EAVE, .15, tint=BLUE, side=-1)
        beam(m, "gloss", (0, -.03, EAVE - .14), (long, -.03, EAVE - .14), .28, .03, up=OUT, bevel=.004, tint=BLUE)
        with m.at(5.5, -.03, 2.72):
            signs.lettered(m, [("FULLY FORGIVEN", "marker", "white", 0, 0, 1.3, .17)], 1.5, .28, tint="#b8342a", age=.3)
        rooftop_box(m, 3.25)
        with m.at(.42, -.03, 1.72):
            signs.lettered(m, [("ENTRANCE", "hand", "#3a2a1c", -.04, 0, .44, .1)], shape=[(-.3, -.09), (.22, -.09), (.32, 0), (.22, .09), (-.3, .09)], tint="#e2b84a", age=.2)
        fittings.conduit(m, [(4.35, -.03, 5.0), (4.35, -.03, 2.74), (4.7, -.03, 2.74)], tint="white", boxes=(2,))
        band(m, "splash", 0, long, FLOOR, .5, .5, y=-.024, holes=[u.hole(x, z) for x, z, u in units]), band(m, "streaks", 0, long, 5.0, 1., .3, y=-.024, holes=[u.hole(x, z) for x, z, u in units])


def rooftop_box(m, x):
    """An old cooler that hums in the window under its shutter."""
    box(m, "plastic", (x - .32, -.34, 3.27), (x + .32, .0, 3.66), bevel=.015, tint="#d8d3c2")
    for z in np.arange(3.32, 3.62, .045):
        box(m, "smooth", (x - .28, -.346, z), (x + .28, -.34, z + .02), bevel=0, hide="f", tint="#3b3a36")


def back_side(m):
    """The yard sees plainer windows, the kitchen door, and everything that hums."""
    long = X1 - X0
    door, u, v = Door(.95, 2.1, "screen", BLUE, trim=SALMON, hood=None, lining=.14), Window(1.2, .9, "sash", (3, 1), trim=SALMON, room="kitchen", hood=None), high(room="dark")
    units = [(7.1, FLOOR, door), (4.9, 1.1, u), (2.2, 1.1, u), (1.5, 3.25, high()), (4.3, 3.25, v), (7.1, 3.25, high(room="lamp"))]
    with m.along((X0, Y0), (X1, Y0)):
        siding(m, slab(long, EAVE - FLOOR, FLOOR), [w.hole(x, z) for x, z, w in units], tint=LILAC, age=.55, spots=3)
        draw(m, units)
        corner(m, 0, FLOOR, EAVE, .15, tint=BLUE), corner(m, long, FLOOR, EAVE, .15, tint=BLUE, side=-1)
        beam(m, "gloss", (0, -.03, EAVE - .14), (long, -.03, EAVE - .14), .28, .03, up=OUT, bevel=.004, tint=BLUE)
        rooftop.split(m, 3.5, .5, tint="white"), fittings.vent(m, 3.55, -.03, 2.35, w=.5, h=.45, tint="silver")
        fittings.tap_and_hose(m, 6.2, -.02, .6), fittings.downpipe(m, .35, 0, .05, EAVE - .1)
        band(m, "drip", 3.3, 3.8, 2.15, 1.2, .8, y=-.024), band(m, "splash", 0, long, FLOOR, .6, .7, y=-.024, holes=[w.hole(x, z) for x, z, w in units])
        lamps.bulkhead(m, 7.9, -.025, 2.45, age=.5, lights=False)


def ends(m):
    """The neighbour's end, with a painted sun; and the end under the porch, with its glass doors on both floors."""
    deep = Y1 - Y0
    u = high(room="drapes")
    with m.along((X0, Y1), (X0, Y0)):
        siding(m, [(0, FLOOR), (deep, FLOOR), (deep, EAVE), (deep / 2, EAVE + RISE), (0, EAVE)], [u.hole(1.5, 3.25), u.hole(4.2, 3.25)], tint=LILAC, age=.5, spots=3)
        draw(m, [(1.5, 3.25, u), (4.2, 3.25, u)])
        corner(m, 0, FLOOR, EAVE, .15, tint=BLUE), corner(m, deep, FLOOR, EAVE, .15, tint=BLUE, side=-1)
        fittings.vent(m, deep / 2, -.02, 6.1, w=.5, h=.6, tint=BLUE), fittings.meter(m, 4.9, -.02, 1.5, 3.1)
        m.under = "chips"
        signs_more.painted(m, "BREAKFAST", 2.85, 2.35, .5, "western", "#3d6fae", left=.8, laps=(FLOOR, .115))
        signs_more.painted(m, "WITH ROOSTERS", 2.85, 1.72, .3, "western", "#b8342a", left=.8, laps=(FLOOR, .115))
        m.under = "spall"
        band(m, "splash", 0, deep, FLOOR, .6, .6, y=-.024)
    wide = Door(1.5, 2.2, "glass", "white", trim=SALMON, double=True, hood=None, room="cafe", lining=.14)
    door = Door(1.3, 2.1, "glass", "white", trim=SALMON, double=True, hood=None, room="lamp", lining=.14)
    w = low(.85)
    units = [(1.5, FLOOR, wide), (4.2, .78, w), (1.5, UP + .04, door), (4.2, 3.35, Window(.85, 1.3, "sash", (2, 2), trim=SALMON, sash="white", room="halfblind", hood=None, shutters="board", shade=BLUE))]
    with m.along((X1, Y0), (X1, Y1)):
        siding(m, slab(deep, EAVE - FLOOR, FLOOR), [v.hole(x, z) for x, z, v in units], tint=LILAC, age=.3, spots=1)
        draw(m, units)
        corner(m, 0, FLOOR, EAVE, .15, tint=BLUE), corner(m, deep, FLOOR, EAVE, .15, tint=BLUE, side=-1)
        signs_more.chalkboard(m, (("YOUR WIFE", "chalk"), ("IS NOT HERE", "chalk"), ("WE ASKED", "butter")), x=2.85, z=1.55, w=.62, h=.8, y=-.02)
        signs_more.notice(m, "bar_menu", 5.25, 1.6, .36)


def porches(m):
    """Salmon posts, a blue beam, white pickets, and a ceiling the colour of a sky that keeps wasps away."""
    deep, x = Y1 - Y0, PORCH - .12
    posts = (Y0 + .1, Y0 + deep / 2, Y1 - .1)
    for y in posts:
        for z0, z1 in ((PAVE, UP - .28), (UP, EAVE - .24)):
            beam(m, "gloss", (x, y, z0), (x, y, z1), .2, .2, bevel=.014, tint=SALMON)
            box(m, "gloss", (x - .13, y - .13, z1 - .09), (x + .13, y + .13, z1), bevel=.01, tint=BLUE)
        box(m, "gloss", (x - .13, y - .13, PAVE), (x + .13, y + .13, PAVE + .14), bevel=.01, tint=BLUE)
    porch.deck(m, X1, Y0, PORCH + .06, Y1, UP, run="x", stuff="paint", tint="#7f9fb8", joists=False)
    ceiling(m, (X1, Y0, PORCH, Y1), UP - .07, tint="haint"), ceiling(m, (X1, Y0, PORCH, Y1), EAVE - .06, tint="haint")
    for z, h in ((UP - .17, .26), (EAVE - .13, .26)):
        for a, b in (((x, Y0 + .0, z), (x, Y1, z)), ((X1, Y1 - .1, z), (x - .08, Y1 - .1, z)), ((X1, Y0 + .1, z), (x - .08, Y0 + .1, z))):
            beam(m, "gloss", a, b, .14, h - .012 * (a[0] != b[0]), bevel=.008, tint=BLUE)
    for a, b in (((x, posts[0] + .1), (x, posts[1] - .1)), ((x, posts[1] + .1), (x, posts[2] - .1)), ((x - .1, Y1 - .1), (X1 + .02, Y1 - .1)), ((X1 + .02, Y0 + .1), (x - .1, Y0 + .1))):
        porch.rail(m, (*a, UP), (*b, UP), "picket", .92, tint="white", top=BLUE)
    lamps.ceiling_fan(m, 1.1, 2.6, UP - .08, r=.5, tint=BLUE, light=False, plain=True)
    lamps.onion_lantern(m, 1.1, 5.5, UP - .1, tint="#2f4a6a")
    box(m, "varnish", (.3, 2.3, FLOOR + .38), (.72, 3.9, FLOOR + .44), bevel=.01, tint=SALMON)
    for y in (2.4, 3.8):
        box(m, "varnish", (.34, y - .04, .1), (.68, y + .04, FLOOR + .38), bevel=.006, tint=SALMON)
    m.still = True
    floor(m, "brickfloor", [(X1, Y0), (PORCH + .1, Y0), (PORCH + .1, Y1), (X1, Y1)], PAVE + .004, cut=.9, tint="#d3a999")
    m.still = False


def roof(m):
    """Pale blue tin in standing seams over house and porch alike, its gable closed by boards with a small window for the cat."""
    long, deep = PORCH + .1 - X0, Y1 - Y0
    style = roofs.Style("seam", "#a9bcc4", trim=BLUE, under="white", thick=.1, age=.6)
    with m.at((PORCH + .1 + X0) / 2, (Y0 + Y1) / 2, 0):
        roofs.gable(m, long, deep, EAVE, RISE, style, over=.4, rake=.32)
    u = Window(.6, .7, "fixed", (2, 2), trim=SALMON, room="glow", hood=None, wide=.08)
    with m.along((PORCH + .02, Y0), (PORCH + .02, Y1)):
        siding(m, [(0, EAVE - .1), (deep, EAVE - .1), (deep, EAVE + .1), (deep / 2, EAVE + RISE + .06), (0, EAVE + .1)], [u.hole(deep / 2, EAVE + .22)], tint=LILAC, age=.4)
        draw(m, [(deep / 2, EAVE + .22, u)])
        back, low = .004, EAVE - .105
        m.quads("paint", [[(deep, back, low), (0, back, low), (0, back, EAVE + .1), (deep, back, EAVE + .1)], [(0, back, low), (deep, back, low), (deep, -.021, low), (0, -.021, low)]], tint=LILAC)          # seen from the porch
        for z, h in ((low, .12), (EAVE + .015, .085)):          # the ends of its two lowest boards
            end = [(-.021, z), (back, z), (back, z + h), (.139 * h - .021, z + h)]
            m.quads("paint", [[(deep, *p) for p in end], [(0, *p) for p in end[::-1]]], tint=LILAC)
    with m.at(-6.3, (Y0 + Y1) / 2 - .2, EAVE + RISE + .05):
        rooftop.turbine(m, .2, slope=0.)
        ring = [(-.318, -.338), (.318, -.338), (.318, .474), (-.318, .474)]
        m.quads("seam", [[(*a, -.35), (*b, -.35), (*b, .004), (*a, .004)] for a, b in zip(ring, ring[1:] + ring[:1])], tint=LEAD)          # the box it stands on, astride the ridge


# the sign ------------------------------------------------------------------------------------------------------------------

def neon(m):
    """A steel sign in the shape of an L with steps, older than the house's last three sins: BLUE along its foot, PURGATORY down its tower, one letter tired."""
    x, y, z = PORCH + .52, Y1 - .12, 3.32
    w, h = 2.25, 3.55
    line = np.array([(0, 0), (w, 0), (w, h - .12), (w - .12, h), (w - .48, h), (w - .58, h - .08), (w - .58, 2.55), (w - .78, 2.5), (w - .78, 1.62), (w - .96, 1.56), (w - .96, .98), (.08, .98), (0, .9)])
    with m.at(x + w, y, z, turn=180):
        plate(m, "steel", line, .24, y=-.12, tint="#4a6489")
        for face in (0, 1):
            with m.at(w * face, 0, 0, turn=180 * face):
                own = line if not face else (line * (-1, 1) + (w, 0))[::-1]
                side(m, own, w, h, face)
    for v in (.3, 1.7):
        rod(m, "iron", (PORCH - .2, y, z + v), (x + .02, y, z + v), .03, 6, tint="black")
    for v, u in ((3.5, 1.9), (.95, .3)):
        rod(m, "iron", (x + w - u, y, z + v), (PORCH - .1, y - 1.9, z + 1.55), .006, 4, end="none", tint="black")


def side(m, line, w, h, face):
    """One face: a painted plate, white letters with a tube down the middle of each, rust where the rain gets in."""
    flip = (lambda x: w - x) if face else (lambda x: x)
    words = sized("BLUE", 1.05, .5, "block", flip(.64), .58) + sized("BAR · BEDS · BREAKFAST", 1.1, .09, "block", flip(.64), .17)
    for k, c in enumerate("PURGATORY"):
        words += sized(c, .34, .3, "heavy", flip(w - .29), h - .3 - k * .352)
    writing.flat(m, "gloss", [("#a9bbd2", [[grow(line, -.03), grow(line, -.055)[::-1]]]), ("#dfe6ea", words)], -.123)
    big = [q for q in words if np.ptp(np.concatenate(q)[:, 1]) > .2]
    for k, letter in enumerate(big):
        tubes = [grow(q, -.022 if j == 0 else .022) for j, q in enumerate(letter)]
        lamps.gas(m, tubes, "#4f9dff", -.155, .009, closed=True, seg=4, lights=k % 6 == 1 and not face)
    band(m, "streaks", .05, w - .05, .95, .9, .5, y=-.126)


# the street --------------------------------------------------------------------------------------------------------------------

def pavement(m):
    """Red brick and a yellow kerb, a lamp post just where one wants to take the photograph, and a cabbage palm for the cock."""
    m.still = True
    floor(m, "brickfloor", [(-8.9, Y1 - .02), (8.9, Y1 - .02), (8.9, KERB - .18), (-8.9, KERB - .18)], PAVE, cut=.9, tint="#d3a999")
    m.still = False
    sweep(m, "concrete", [(-.18, -.6), (0, -.6), (0, .05), (-.02, .075), (-.18, .075)], [(8.9, KERB, 0), (-8.9, KERB, 0)], tint="#e0b04a", cut=1.)
    bits.dropped(m, ("oil", "mud", "blot"), 18, -8.5, Y1 + .3, 8.5, KERB - .3, PAVE + .003, (.3, 1.))
    lamps.lamp_post(m, -.9, 8.0, PAVE)
    with m.at(0, 0, PAVE):
        wheels.bicycle(m, -2.15, Y1 + .28, 0, turn=180, tint="#b8342a", stand=False, lean=8, rust=.4, basket="wicker")
        signs_more.sandwich(m, x=-6.9, y=7.7, turn=188, lines=(("BREAKFAST", "butter"), ("UNTIL YOU", "chalk"), ("ARE SORRY", "chalk")))
    for kind, x, wide, high_ in (("croton", -8.1, .8, .8), ("hibiscus", 2.9, 1.3, 1.5), ("croton", 4.0, .8, .9)):
        plants_more.shrub(m, kind, wide, high_, .6, x=x, y=Y1 + .32, z=PAVE)

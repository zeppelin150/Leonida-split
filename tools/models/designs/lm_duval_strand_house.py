"""What stands behind the front of The Stranded: backs of walls nobody was meant to see, a long plain hall under old tin, and at its end the stage house, higher
than the rest, with a tank on it in case the curtain burnt. This file has the walls and the roofs; what hangs on them is in lm_duval_strand_yard.py.

In the frame of the lot: the street is at +y.
"""
import numpy as np

from parts import fittings, rooftop, roofs, roofs_more
from parts.walls import slab
from parts.wear import band, patches, stain
from shop import letters as writing
from shop.letters import lay, moved
from shop.solids import beam, box, floor, lathe, panel, plate, rod

from .lm_duval_bits import coat, slices, tall, walls
from .lm_duval_strand import APEX, FACE, HALF, LEDGE, MIDDLE, TOP, WHITE, Ring

SIDE, NEAR, REAR, END, STAGE = 7.05, 11.1, -9.4, -14.2, 5.6         # half the hall; where the front block, the hall and the stage house end; half of that
EAVE, RISE, LOFT, GROUND = 6.25, 1.35, 8.75, .05                    # the hall's walls, its roof, the stage house's walls, the alleys
RAW, PALE, TIN = "#d2ccbd", "#e7e2d4", "#a7aaa4"
ROOFS = 8.02, 9.72                                                  # of the wings, of the middle block
WAYS = 3.3, 8., 12.8                                                # doors on the west side, walled up since; how far each is from the front block


def house(m):
    """Walls, then roofs, then what has been put on them."""
    ground(m)
    block(m)
    hall(m)
    stage_house(m)
    cover(m)
    clutter(m)


def ground(m):
    """Concrete in the two narrow alleys and behind."""
    for corners in ([(SIDE - .1, END), (8., END), (8., FACE + .9), (SIDE - .1, FACE + .9)], [(-8., END), (.1 - SIDE, END), (.1 - SIDE, FACE + .9), (-8., FACE + .9)], [(-8., -16.), (8., -16.), (8., END), (-8., END)],
                    [(STAGE - .1, END), (SIDE - .1, END), (SIDE - .1, REAR + .1), (STAGE - .1, REAR + .1)], [(.1 - SIDE, END), (.1 - STAGE, END), (.1 - STAGE, REAR + .1), (.1 - SIDE, REAR + .1)]):
        floor(m, "concrete", corners, GROUND, cut=1.2, tint="#b3ada0")
    path = [(-8., FACE + .9), (-8., -16.), (8., -16.), (8., FACE + .9)]
    walls(m, path, [(-.6, GROUND, "concrete", "#a39d90")], 1.6)
    for _ in range(22):
        x, y = (m.pick((-1, 1)) * m.rnd(7.2, 7.8), m.rnd(-15, 14)) if m.chance(.6) else (m.rnd(-7.5, 7.5), m.rnd(-15.8, -14.4))
        stain(m, m.pick(("oil", "mud", "blot", "blot")), x, y, m.rnd(.4, 1.1), m.rnd(.4, 1.2), m.rnd(.4, .9), GROUND + .002, flat=True)


# walls ----------------------------------------------------------------------------------------------------------------------

def block(m):
    """The sides and the back of the front block, where the white paint was not thought worth while."""
    top = LEDGE + 1.06
    for path in ([(HALF, NEAR), (HALF, FACE + .14)], [(-HALF, FACE + .14), (-HALF, NEAR)]):
        walls(m, path, [(-.6, LEDGE - 4.02, "stucco", WHITE)])
        with m.along(*path):
            band(m, "splash", 0, 3.54, GROUND, .7, .8), band(m, "streaks", 0, 3.54, LEDGE, 2.6, .5, y=-.002)
            cables(m)
            tall(m, "TOWELS", 1.15, 3.1, 7.5, .62, "slab", "#8f3b34", .92), patches(m, "spall", .05, 3.3, .1, 2.9, .2, holes=[(1.5, 1.5, 3.1, 2.4)], cut=.5, big=1.)
    for a, b in ((-HALF, -SIDE), (SIDE, HALF)):
        walls(m, [(a, NEAR), (b, NEAR)], [(-.6, EAVE - .3, "stucco", PALE)])
    walls(m, [(.004 - HALF, NEAR), (HALF - .004, NEAR)], [(EAVE - .3, top, "stucco", RAW)], 1.1)
    with m.along((-HALF, NEAR), (HALF, NEAR)):
        box(m, "smooth", (0, -.04, top), (2 * HALF, .215, top + .09), bevel=.01, cut=1.4, tint=WHITE)
        for x in (.045, 2 * HALF - .045):
            box(m, "stucco", (x - .05, -.02, EAVE - .36), (x + .05, .06, top), bevel=.005, cut=1.4, hide="tf", tint=PALE)
        band(m, "streaks", 0, 2 * HALF, top, 1.6, .8)
        patches(m, "spall", .1, 2 * HALF - .1, EAVE + .9, top, .2, cut=.5, big=1.)
    y = FACE - 3.6
    walls(m, [(-MIDDLE, y), (MIDDLE, y)], [(EAVE, TOP + .1, "stucco", RAW)], 1.1)
    for s in (-1, 1):          # the middle stands out behind the wings: its two narrow sides below their roofs
        m.quads("stucco", [[(s * MIDDLE, y, EAVE), (s * MIDDLE, NEAR + .01, EAVE), (s * MIDDLE, NEAR + .01, LEDGE + .01), (s * MIDDLE, y, LEDGE + .01)][::s]], tint=RAW)
    for x0, x1, y0, y1 in ((-MIDDLE - .03, MIDDLE + .03, y - .04, y + .215), (-MIDDLE - .03, .215 - MIDDLE, y + .215, FACE), (MIDDLE - .215, MIDDLE + .03, y + .215, FACE)):
        box(m, "smooth", (x0, y0, TOP + .1), (x1, y1, TOP + .18), bevel=.01, cut=1.4, tint=WHITE)
    with m.along((-MIDDLE, y), (MIDDLE, y)):
        band(m, "streaks", 0, 2 * MIDDLE, TOP + .1, 2., .8)
    with m.at(0, FACE - .3, 0):
        plate(m, "stucco", [(.01 - MIDDLE, ROOFS[1] - .05), (MIDDLE - .01, ROOFS[1] - .05), (MIDDLE - .01, TOP + .4), (MIDDLE + .36, TOP + .4), (MIDDLE + .36, TOP + .46), (0, APEX), (-MIDDLE - .36, TOP + .46), (-MIDDLE - .36, TOP + .4), (.01 - MIDDLE, TOP + .4)], .2, tint=RAW)
        for x in (-2.3, 0., 2.3):
            high = APEX - .5 - abs(x) * .32
            beam(m, "rust", (x, -.02, high), (x, -2.1, ROOFS[1] + .02), .07, .07, bevel=0, tint="#8d6a55"), box(m, "concrete", (x - .16, -2.3, ROOFS[1]), (x + .16, -1.95, ROOFS[1] + .1), bevel=.01, hide="b")


def cables(m):
    """What the sign eats: a pipe up to the canopy with a box on it, an old bracket, and a hint about the parking."""
    fittings.conduit(m, [(2.9, 0, .5), (2.9, 0, 3.3), (3.3, 0, 3.3), (3.3, 0, 5.2)], tint="silver", boxes=(0, 1), straps=1.2)
    box(m, "smooth", (1.55, -.02, 1.55), (2.6, 0, 2.3), bevel=.004, hide="f", tint="#ece6d2")
    writing.flat(m, "smooth", [("#2c5186", moved(lay("PARKING", "block", fit=(.9, .2), fine=.05), 2.07, 2.12)), ("#2c5186", moved(lay("FOR BOTH", "block", fit=(.9, .15), fine=.05), 2.07, 1.9)), ("#9c3a33", moved(lay("CUSTOMERS", "block", fit=(.9, .15), fine=.05), 2.07, 1.7))], -.0215)
    for x in (1.6, 2.55):
        stain(m, "rustrun", x, 1.55, .1, .7, .8)


def way_out(x):
    """The arch of one of the doors on the west side through which the cheap seats used to leave."""
    return Ring(.725, 2., GROUND + .1, x, 10, .55)


def hall(m):
    """Two long walls with flat buttresses, and the two short ones at their ends."""
    for path, spots, arches in (([(SIDE, REAR), (SIDE, NEAR)], (.35, 4.55, 10.75), ()), ([(-SIDE, NEAR), (-SIDE, REAR)], (5.6, 10.4, 15.2, 20.1), [way_out(x) for x in WAYS])):
        with m.along(*path):
            long_wall(m, NEAR - REAR, arches, path[0][0] > 0)
            for x in spots:
                buttress(m, x)
    for a, b in ((-SIDE, -STAGE), (STAGE, SIDE)):
        k = RISE / SIDE
        with m.along((a, REAR), (b, REAR)):
            ends = [EAVE + (SIDE - abs(v)) * k for v in (a, b)]
            panel(m, "stucco", [(0, -.6), (b - a, -.6), (b - a, ends[1]), (0, ends[0])], cut=.9, tint=RAW)
            band(m, "splash", 0, b - a, GROUND, .8, .9), band(m, "streaks", 0, b - a, EAVE, 1.6, .7)


def long_wall(m, long, arches, right):
    """Raw cement under limewash, of which most is left towards the street, where people can see it: at the right end, or else at the left."""
    near = long - 9.6 if right else 9.6
    holes = [(u.x - u.r, u.foot, u.x + u.r, u.spring + u.r * u.flat) for u in arches]
    panel(m, "stucco", slab(long, EAVE + .6, -.6), holes, cut=.95, tint=RAW)
    for h, u in zip(holes, arches):
        writing.flat(m, "stucco", [(PALE, [[slab(h[2] - h[0], h[3] - h[1], h[1]) + (h[0], 0)]]), ("-", [[u.line(0.)[::-1]]])])
    for a, b, left in ((0, near, .7 if right else .9), (near, long, .9 if right else .7)):
        coat(m, slab(b - a, EAVE - GROUND, GROUND) + (a, 0), [slab(h[2] - h[0], h[3] - h[1], h[1]) + (h[0], 0) for h in holes if a < h[0] < b], left, PALE)
    dirt = slices(*arches)
    band(m, "splash", 0, long, GROUND, .8, .9, holes=dirt), band(m, "streaks", 0, long, EAVE, 2., .5)
    patches(m, "spall", 0, long, .05, 5.9, .2, holes=dirt, low=.5, cut=.55, big=1.)


def buttress(m, x, high=5.5):
    """A flat buttress with a sloping top, its foot dirtier than its shoulders. 60 triangles."""
    box(m, "stucco", (x - .26, -.2, -.6), (x + .26, 0, high), bevel=.015, cut=1.2, hide="fbt", tint="#c6c0b0")
    m.quads("concrete", [[(x - .29, -.24, high), (x + .29, -.24, high), (x + .29, 0, high + .34), (x - .29, 0, high + .34)]], tint="#aaa496")
    for s in (-1, 1):
        q = [(x + s * .29, -.24, high), (x + s * .29, 0, high), (x + s * .29, 0, high + .34)]
        m.put("concrete", np.array(q), [(0, 1, 2)] if s > 0 else [(0, 2, 1)], np.array([[s, 0, 0.]] * 3), tint="#aaa496")
    box(m, "concrete", (x - .29, -.24, high - .06), (x + .29, 0, high), bevel=0, hide="ft", tint="#aaa496")
    band(m, "splash", x - .26, x + .26, GROUND, .6, .8, y=-.203), band(m, "streaks", x - .26, x + .26, high - .06, 1.4, .6, y=-.203)


def stage_house(m):
    """A plain tall box. Its walls were never painted at all except for the name."""
    path = [(-STAGE, REAR), (-STAGE, END), (STAGE, END), (STAGE, REAR)]
    walls(m, path, [(-.6, LOFT, "block", "#cfc8b6")], 1.)
    walls(m, [(STAGE, REAR), (-STAGE, REAR)], [(EAVE, LOFT, "block", "#cfc8b6")], 1.2)
    for k, (a, b) in enumerate(zip(path, path[1:])):
        with m.along(a, b):
            long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            band(m, "splash", 0, long, GROUND, .9, .9), band(m, "streaks", 0, long, LOFT - .05, 2.6, .8)
            for z in (3.3, 6.1):
                beam(m, "concrete", (0, -.012, z + k % 2 * .004), (long, -.012, z + k % 2 * .004), .26, .05, up=(0, 0, 1), bevel=.008, cut=1.4, tint="#b9b2a2")
    with m.at(0, (END + REAR) / 2, 0):
        roofs_more.terrace(m, 2 * STAGE, REAR - END, LOFT, .55, tint="#cfc8b6", coping="#b9b2a2", scuppers=2, puddles=2, age=.9, stuff="stucco")


# roofs ------------------------------------------------------------------------------------------------------------------------

def cover(m):
    """Tin over the hall, felt over the front."""
    style = roofs.Style(finish="crimp", tint=TIN, trim="#b9b4a6", age=.72, open_=False, gutter="#8f928c", thick=.08, how=dict(sheet=.95))
    with m.at(0, (REAR + NEAR) / 2, 0, turn=90):
        roofs.gable(m, NEAR - REAR, 2 * SIDE, EAVE, RISE, style, over=.3, rake=-.02)
    for x0, x1, y0, y1, z in ((MIDDLE, HALF - .1, NEAR + .1, FACE + .0, ROOFS[0]), (.1 - HALF, -MIDDLE, NEAR + .1, FACE, ROOFS[0]), (-MIDDLE, MIDDLE, FACE - 3.5, FACE - .25, ROOFS[1])):
        roofs.cover(m, "tar", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], "#9a968c")
    for a, b, z0, z1 in (((-MIDDLE, FACE - 3.4), (MIDDLE, FACE - 3.4), ROOFS[1], TOP + .1), ((.1 - HALF, NEAR + .2), (-MIDDLE, NEAR + .2), ROOFS[0], LEDGE + 1.06), ((MIDDLE, NEAR + .2), (HALF - .1, NEAR + .2), ROOFS[0], LEDGE + 1.06)):
        with m.along(b, a):
            panel(m, "stucco", [(0, z0), (b[0] - a[0], z0), (b[0] - a[0], z1 + .03), (0, z1 + .03)], cut=1.4, tint=RAW)
    for s in (-1, 1):
        with m.at(s * (HALF - .137), 0, 0, turn=-90 * s):
            a, b = sorted((-s * (NEAR + .2), -s * (FACE - .5)))
            panel(m, "stucco", [(a, ROOFS[0]), (b, ROOFS[0]), (b, LEDGE + 1.06), (a, LEDGE + 1.06)], cut=1.4, tint=RAW)
        with m.at(s * (MIDDLE - .2), 0, 0, turn=-90 * s):
            a, b = sorted((-s * (FACE - 3.4), -s * (FACE - .3)))
            panel(m, "stucco", [(a, ROOFS[1]), (b, ROOFS[1]), (b, TOP + .1), (a, TOP + .1)], cut=1.4, tint=RAW)


def cowl(m, x, y, z, r=.42, tint="#a49c8d"):
    """A big ventilator from before there was cooling: a throat, a drum round it, a hat. 220 triangles."""
    lathe(m, "duct", [(r * .95, -.25), (r * .7, .05), (r * .62, .1), (r * .62, .55)], x, y, z, 12, tint=tint, vary=.06)
    lathe(m, "duct", [(r * .6, .52), (r * .9, .5), (r * 1.12, .55), (r * 1.12, .95), (r * .9, 1.)], x, y, z, 12, tint=tint, vary=.06)
    lathe(m, "duct", [(r * .85, .985), (r * 1.3, .96), (r * 1.32, .99), (r * .5, 1.24), (.07, 1.3), (.06, 1.38), (0, 1.4)], x, y, z, 12, tint=tint, vary=.06)
    for k in range(3):
        a = k * 2.1 + .4
        rod(m, "rust", (x + np.cos(a) * r * 1.13, y + np.sin(a) * r * 1.13, z + .8), (x + np.cos(a) * r * 1.9, y + np.sin(a) * r * 1.9, z - .12), .009, 4, end="none", tint="#8d6a55")


def clutter(m):
    """Coolers on a frame of bars, pipes, the big cowls along the ridge, mends in the tin, a tank on the stage."""
    ridge, k = EAVE + .08 + RISE, RISE / SIDE
    pitch = np.degrees(np.arctan(k))
    for y in (8.3, 3.6, -1.2, -6.1):
        cowl(m, 0, y, ridge + .14, m.rnd(.4, .46))
    for x, y, w, d, tint in ((3.4, 6.2, 1.3, 1.9, "silver"), (-4.1, 1.5, 1.2, 2.2, "#8fa3a8"), (4.6, -3.2, 1.2, 1.6, "#b07a5c"), (-2.6, -6.6, 1.2, 1.5, "silver")):
        with m.at(x, y, EAVE + .08 + RISE - abs(x) * k, turn=-90 if x > 0 else 90):
            rooftop.patch(m, "metal", d, w, slope=pitch, on="seam", tint=tint)
    for x, y in ((5.2, 1.), (-5.6, -4.4), (3.1, -7.6)):
        with m.at(x, y, EAVE + .08 + RISE - abs(x) * k, turn=-90 if x > 0 else 90):
            rooftop.mess(m, 1.5, 1.1, slope=pitch)
    with m.at(5.95, 12.75, ROOFS[0], turn=90):
        rooftop.packaged(m, 1.9, 1.15, 1.)
    box(m, "duct", (5.5, 10.2, ROOFS[0] + .25), (6.1, 12.1, ROOFS[0] + .75), bevel=.01, hide="f", tint="silver", vary=.05), box(m, "duct", (5.5, 10.2, EAVE + .2), (6.1, 10.7, ROOFS[0] + .25), bevel=.01, hide="bt", tint="silver", vary=.05)
    for x in (-6.7, -5.5):
        with m.at(x, 12.3, ROOFS[0], turn=m.rnd(-5, 5)):
            rooftop.condenser(m)
    with m.at(-5.2, 13.6, ROOFS[0]):
        rooftop.hatch(m, ajar=0)
    with m.at(2.6, 11.9, ROOFS[1]):
        rooftop.dish(m, .42, 160, on="tar")
    with m.at(-2.9, 12.3, ROOFS[1]):
        rooftop.vent(m, .5, on="tar")
    with m.at(-1., 12.1, ROOFS[1]):
        rooftop.puddle(m, 0, 0, 0, 1.7, .9)
    with m.at(-2.6, -11.9, LOFT + .02):
        rooftop.tank(m, "wood", .85, 1.5, .75)
        lathe(m, "dark", [(.8, 2.24), (.93, 2.24)], seg=18, tint="umber")
    with m.at(2.4, -11.6, LOFT + .02, turn=12):
        rooftop.hatch(m, ajar=0)
    with m.at(4.2, -12.9, LOFT + .02):
        rooftop.vent(m, .45, on="tar")
    with m.at(.9, -13.2, LOFT + .02):
        rooftop.mess(m, 1.6, .9, on="tar")

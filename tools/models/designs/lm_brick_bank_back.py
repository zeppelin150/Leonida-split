"""What the street doesn't see of the Second National Bank: its flat roof, and the long plain wall behind, which has been broken through and mended a good many times."""
import math

import numpy as np

from parts import rooftop
from parts.doors import Door
from parts.fittings import bulkhead, conduit, meter
from parts.mouldings import moulding
from parts.props import hang
from parts.signs_more import notice, painted
from parts.steel import stair
from parts.wear import band, stain
from shop import letters
from shop.outline import grow, span
from shop.solids import beam, box, floor, plate, tube

from .lm_brick_bank_plan import BACK, COPING, CORNICE, CREAM_STONE, FLOOR, IRON, LEFT, OCHRE, RED, RIGHT, WOOD, X, Y
from .lm_brick_bank_walls import banking, striped
from .lm_brick_work import COURSE, Clay, Round, dark, face, sashes, slab, up

LONG, ROOF = math.dist(*BACK), 7.72
CHALK, LIMED = Clay("#cfc7b2", CREAM_STONE, stuff="whitebrick", lumps=.2), 41 * 1.6 / 22          # limewash as high as a man on a ladder
EXIT = 12.4                                              # the upper door, at the head of the iron stair


# the long wall behind ----------------------------------------------------------------------------------------------------

def back_wall(m):
    """Plain red brick: barred windows below, sashes above, a steel door, and an iron stair to an upper door."""
    with m.along(*BACK):
        arch = lambda w, h, fill, rise=.14, clay=CHALK: Round(w, h, rise, ((.23, 0.),), None, .22, 8, fill, clay)
        low = [(2.2, 1.3, arch(1.1, 1.3, banking)), (8.2, .12, arch(1.15, 2.3, steel_door)), (15.2, 1.3, arch(1.1, 1.3, banking))]
        high = [(x, FLOOR + .5, arch(1., 1.75, sashes(1, OCHRE, WOOD, m.pick(("blind", "boxes", "halfblind")), light_=False, split=.5), .12, RED)) for x in (2.2, 5.3, 8.4, 15.4)]
        striped(m, LONG, [(-.6, LIMED, CHALK), (LIMED, CORNICE + up(4), RED)], low + high + [(EXIT, FLOOR, arch(1.05, 2.25, steel_door, clay=RED))])
        for x, z, u in low[::2] + high:
            box(m, "stone", (x - u.w / 2 - .08, -.06, z - .09), (x + u.w / 2 + .08, .2, z + .026), bevel=.01, hide="f", tint=CREAM_STONE)
            stain(m, "drip", x + m.rnd(-.4, .4), z - .1, .4, m.rnd(.5, 1.1), m.rnd(.4, .8))
        moulding(m, LONG, "cap", CORNICE + up(4), .14, .1, joint=1.2, tint=CREAM_STONE)
        band(m, "streaks", 0, LONG, CORNICE + up(4), 1.1, .6)
        band(m, "splash", 0, 7.62, 0, .7, .8), band(m, "splash", 8.78, LONG, 0, .7, .8)          # not across the door
        past(m), services(m), escape(m)


def steel_door(m, u):
    """A flush door of painted steel in a steel frame."""
    with m.at(0, u.deep - .1, .0):
        Door(u.w - .02, u.h - .2, "flush", "slate", step=False, case="none", trim="slate", deep=.1, knob="lever").draw(m)
        box(m, "steel", (-u.w / 2, -.03, u.h - .23), (u.w / 2, .1, u.h - .15), bevel=.008, hide="lr", tint="slate")
    dark(m, u)


def past(m):
    """The holes that were blown in the wall, closed in bricks of other kilns, each with its year: the thieves got better at it. Iron stars where rods tie the floors in,
    and an advertisement."""
    old, newer, blocks_ = (Clay(tint, CREAM_STONE, stuff, lumps=.2, scale=scale) for tint, stuff, scale in
                           (("#f3d9c6", "oldbrick", (1.125, 1.6875)), ("#e6b7a2", "brick", (1., 1.)), ("#d9d6cc", "cinder", (1., 1.))))
    for x, z, half, high, rough, clay, course, year in ((5.0, 1.3, 1.45, 1.3, .3, old, COURSE, "1898"), (11.5, 1.1, .72, 1.05, .16, newer, COURSE, "1926"),
                                                        (16.62, 1.5, .4, .4, 0., blocks_, .2, "1987"), (1., 1.1, .2, .2, 0., blocks_, .2, "2013")):
        hole(m, x, z, half, high, rough, clay, course)
        letters.flat(m, "wallpaint", [("cream" if rough else "oxblood", letters.moved(letters.lay(year, "block", .17), x, z if rough else z + high + .16))], -.011 if rough else -.004, fade=.97)
    stain(m, "soot", 5.0, 4., 2.9, 1.7, .6, -.008)
    for x in np.arange(1.2, LONG, 2.5):
        star(m, x, FLOOR - .2)
    painted(m, "YOUR SECOND CHOICE", 7.4, 7.24, .5, "slab", "cream", left=.84)


def hole(m, x, z, half, high, rough, clay, course):
    """A hole walled up with whatever was cheap that year, toothed into the old bricks, with mortar smeared round its edge. rough is how far it is from a neat square."""
    foot, rows = round((z - high) / course) * course, []
    bulge = lambda t, way: 1 + rough * (.5 * math.sin(t * 2.3 + way * 2 + x) + .5 * math.sin(t * 5.1 + way + 3 * x))
    for k in range(round(2 * high / course)):
        v = foot + k * course
        t = (v + course / 2 - z) / high
        wide = half * (math.sqrt(max(1 - abs(t) ** 2.6, .02)) if rough else 1.)
        tooth = (.05 if k % 2 else -.05) * (rough > 0)
        rows.append([x - wide * bulge(t, -1) + tooth, x + wide * bulge(t, 1) - tooth, v])
    flat = lambda more, y: np.array([[(a - more, y, v), (b + more, y, v), (b + more, y, v + course), (a - more, y, v + course)] for a, b, v in rows])
    smear, bricks = flat(.035, -.003), flat(0., -.007)
    m.quads("cement", smear, tint="#c2b9a6", vary=.05)
    m.quads(clay.stuff, bricks, clay.uv(bricks[..., (0, 2)]), tint=clay.tone(m, bricks))


def star(m, x, z, r=.17):
    a = np.radians(90 + 36 * np.arange(10))
    far = np.where(np.arange(10) % 2, r * .42, r)
    with m.at(x, 0, z):
        plate(m, "iron", np.stack([far * np.cos(a), far * np.sin(a)], -1), .03, y=-.035, back=False, tint=IRON)
        box(m, "iron", (-.03, -.06, -.03), (.03, -.03, .03), bevel=.006, hide="f", tint=IRON)
        stain(m, "rustrun", 0, -.06, .12, m.rnd(.3, .8), .7)


def services(m):
    """The meter, pipes, coolers on brackets, a bell box, lamps and a camera."""
    meter(m, 9.9, top=3.5)
    conduit(m, ((9.75, 0, 2.6), (9.75, 0, 3.1), (13.9, 0, 3.1), (13.9, 0, 2.2)), r=.014)
    for x in (13.6, 14.35):
        hang(m, "aircon", x, 2.55, light=True)
    bulkhead(m, 8.2, z=2.95, tint="white", cage=False), bulkhead(m, EXIT, z=FLOOR + 2.62, tint="white", cage=False)
    hang(m, "camera", 7., 3.3, light=True), hang(m, "fusebox", 10.5, 1.5, light=True)
    box(m, "gloss", (3.55, -.1, 3.45), (3.95, 0, 3.85), bevel=.02, hide="f", tint="red")
    box(m, "led", (3.7, -.15, 3.38), (3.8, -.06, 3.45), bevel=.01, hide="t", tint="sky")
    for x in (.35, LONG - .35):
        pipe(m, x)
    notice(m, "camera", 7.05, 1.9)


def pipe(m, x, tint="#cfc3a4", top=ROOF + .05):
    """A pipe that takes the rain down from the roof, out of a hopper."""
    box(m, "iron", (x - .14, -.2, top - .3), (x + .14, 0, top), bevel=.02, hide="f", tint=tint)
    tube(m, "iron", [(x, -.09, top - .28), (x, -.09, 1.), (x, -.09, .2), (x, -.2, .06)], .05, 8, tint=tint)
    for z in (1.2, 3.2, 5.4):
        box(m, "iron", (x - .09, -.11, z - .02), (x + .09, 0, z + .02), bevel=0, hide="f", tint=tint)


def escape(m):
    """An iron landing before the upper door, on two brackets, and a stair down along the wall."""
    x0, x1, z, out = EXIT - .75, EXIT + .7, FLOOR - .02, 1.05
    m.quads("grating", [[(x0, -out, z), (x1, -out, z), (x1, 0, z), (x0, 0, z)]], [(x0, 0), (x1, 0), (x1, out), (x0, out)], tint="charcoal")
    for a, b in (((x0, -out), (x1, -out)), ((x0, 0), (x0, -out)), ((x1, -out), (x1, 0))):
        beam(m, "iron", (*a, z - .07), (*b, z - .07), .06, .13, bevel=0, tint=IRON)
    for x in (x0 + .1, x1 - .1):
        beam(m, "iron", (x, -out + .05, z - .12), (x, -.02, z - .95), .05, .05, bevel=0, tint=IRON)
    for a, b in (((x1, 0), (x1, -out)), ((x1, -out), (x0, -out))):
        for h in (1., .5):
            tube(m, "iron", [(*a, z + h), (*b, z + h)], .02, 6, tint=IRON)
        for p in (a, b):
            beam(m, "iron", (*p, z), (*p, z + 1.02), .035, .035, bevel=0, tint=IRON)
    with m.at(x0 - 3.95, -out / 2, 0, turn=-90):
        stair(m, z, 3.95, .85, tint=IRON, rail=IRON, plain=True)


def felt(m, plan):
    """Strips of old felt with dark laps: roofs.tar would run its laps on beyond a slanting edge."""
    floor(m, "felt", plan, ROOF, cut=1.5, tint="#8a867c")
    (x0, y0), (x1, y1) = plan.min(0), plan.max(0)
    laps = [(span(plan, y + .03), y) for y in np.arange(y0 + .9, y1 - .1, .95)]
    m.quads("felt", [[(a, y, ROOF + .0035), (b, y, ROOF + .0035), (b, y + .06, ROOF + .0035), (a, y + .06, ROOF + .0035)] for (a, b), y in laps], tint="#4b4943")
    for _ in range(9):
        y = m.rnd(y0 + 1.5, y1 - 1.5)
        a, b = span(plan, y)
        if b - a > 3:
            stain(m, m.pick(("blot", "oil", "mud")), m.rnd(a + 1.2, b - 1.2), y, m.rnd(.8, 2.), m.rnd(.8, 2.), .6, ROOF + .0035, flat=True)


# the roof ----------------------------------------------------------------------------------------------------------------

def roof(m):
    """Tar behind a brick parapet, and the machines that stand on it."""
    plan = np.array([RIGHT[0], RIGHT[1], (X, 5.9), (6.7, Y), LEFT[0], LEFT[1], BACK[1]], float)
    inner = grow(plan, -.36)
    felt(m, inner)
    for a, b in zip(inner, np.roll(inner, -1, 0)):
        long = math.dist(a, b)
        with m.along(b, a):
            face(m, RED, slab(long, ROOF - .05, COPING - .06), cut=1.5)
            band(m, "splash", 0, long, ROOF, .4, .7)
    a, b = BACK
    with m.along(a, b):
        box(m, "stone", (.1, -.02, CORNICE + up(4) + .1), (LONG - .1, .38, CORNICE + up(4) + .16), bevel=.01, tint=CREAM_STONE)
    for x, y, draw, how in ((2.2, 3.4, rooftop.packaged, {}), (5.9, -1.2, rooftop.skylight, dict(w=1.1, d=1.7, on="tar")), (5.9, -5.6, rooftop.condenser, {}), (4.4, -4.6, rooftop.condenser, {}),
                            (-4.6, 5.2, rooftop.hatch, {}), (-2., 4.1, rooftop.vent, dict(on="tar")), (6.9, 1.2, rooftop.vent, dict(on="tar"))):
        with m.at(x, y, ROOF, turn=m.pick((0, 90))):
            draw(m, **how)
    with m.at(.2, 6.2, ROOF):
        rooftop.stack(m, "mushroom", .8, .16, on="tar")
    with m.at(-6.6, 5.6, ROOF):
        rooftop.dish(m, aim=30, on="tar")
    rooftop.puddle(m, 3.6, .4, ROOF + .02, 1.5, .9), rooftop.puddle(m, -4.5, 3.6, ROOF + .02, 1.2, .7)

"""The water tower: a riveted tank of 1926 on six laced legs, with a stair round its pipe, a ladder in a cage, and a walk from which one sees the whole chain of islands.

CAPITANA was painted on it once, by a man on a rope; the sun has taken half of it. The telephone company has bolted its masts to the rim, and somebody keeps pigeons by the pump house.
"""
import math

import numpy as np

from parts import birds, furniture_light, gardens, household, household_more, lamps, rooftop, signs_more, steel, steel_tanks, wear
from parts.doors import Door
from parts.stone import Louvre
from shop.colour import mix
from shop.solids import beam, box, lathe, rod, tube

from . import sol_state_things as things
from .sol_state_shell import PINK, WHITE, side, wall

WALK, LOW, TOP = 29.64, 25.4, 35.5          # the gallery, the landing under it, the top of the tank's side
R, FEET, SEG = 4.5, 5.0, 36
STEEL, FRESH, DARK = "#a9b8ad", "#d9dccf", "#6f7f78"          # grey-green paint, what was painted last, what never was
LEGS = [math.radians(60 * k) for k in range(6)]
HATCH = math.radians(-60 + 30)          # where the ladder comes up: between two legs, on the side away from the square


def draw(m):
    m.under = "spallbrick"
    _legs(m), _braces(m), _pipe(m), _bowl(m), _plates(m), _name(m), _roof(m), _landing(m), _gallery(m), _masts(m), _lights(m), _foot(m), _house(m), _life(m)


def at(a, r, z):
    return np.array((r * math.cos(a), r * math.sin(a), z))


def legline(a, z):
    """Where a leg is at a height: they lean inwards a little."""
    return at(a, FEET + (4.36 - FEET) * z / WALK, z)


# what carries it ----------------------------------------------------------------------------------------------------------------------

def _legs(m):
    """Each leg is two channels held together by flat bars laid to and fro, as they built before there was anything to weld with."""
    for a in LEGS:
        across = np.array((-math.sin(a), math.cos(a), 0))
        out = np.array((math.cos(a), math.sin(a), 0))
        lo, hi = legline(a, .1), legline(a, WALK + .6)
        for s in (-1, 1):
            steel.bar(m, lo + across * s * .2, hi + across * s * .2, "u", .26, .09, up=out, cut=6., tint=STEEL, roll=0 if s > 0 else 180)
        _laced(m, lo, hi, across, out)
        steel.foot(m, *lo[:2], .02, .62, .3, DARK)
        _joints(m, a, out)


def _laced(m, lo, hi, across, out):
    """The flat bars between two channels, on both faces of a leg."""
    n = 30
    for k in range(n):
        s = (-1) ** k
        p, q = (lo + (hi - lo) * t / n for t in (k, k + 1))
        for face in (-.125, .125):
            beam(m, "steel", p + across * .2 * s + out * face, q - across * .2 * s + out * face, .012, .06, tuple(across), 0, 99., "none", tint=STEEL)


def _joints(m, a, out):
    """Plates and bolts where struts and rods meet a leg, and the rust that starts there."""
    for z in (7.6, 14.6, 21.0):
        p = legline(a, z)
        for face in (-.15, .15):
            with m.at(*(p + out * face), turn=math.degrees(a) + 90):
                box(m, "steel", (-.34, -.008, -.34), (.34, .008, .34), 0, tint=STEEL)
                steel.nuts(m, [(x, -math.copysign(.01, -face), z_) for x in (-.27, .27) for z_ in (-.26, .26)], (0, math.copysign(1, face), 0), .022, DARK)
        with m.at(*(legline(a, z) + out * .16), turn=math.degrees(a) + 90 + 180):          # on the plate itself: between the lacing there is nothing for rust to sit on
            wear.stain(m, "rustrun", 0, .33, .5, .64, m.rnd(.5, .95)) if m.chance(.75) else None


def _braces(m):
    """Three rings of struts, and crossed rods with a tightener in every field."""
    floors = (.9, 7.6, 14.6, 21.0, 27.6)
    for a, b in zip(LEGS, LEGS[1:] + LEGS[:1]):
        for z in floors[1:4]:
            p, q = legline(a, z), legline(b, z)
            for h in (-.19, .19):
                steel.bar(m, p + (0, 0, h), q + (0, 0, h), "l", .09, cut=9., end="none", tint=STEEL)
            for k in range(6):
                u, v = (p + (q - p) * (.06 + .88 * t / 6) for t in (k, k + 1))
                beam(m, "steel", u + (0, 0, .19 * (-1) ** k), v - (0, 0, .19 * (-1) ** k), .01, .05, None, 0, 99., "none", tint=STEEL)
        for z0, z1 in zip(floors, floors[1:]):
            for one, two in ((a, b), (b, a)):
                p, q = legline(one, z0 + .3), legline(two, z1 - .3)
                rust = m.pick(("#7a5a45", "#8a8f86", "#8a8f86"))
                rod(m, "steel", p, q, .022, 5, end="none", tint=rust)
                mid = p + (q - p) * .42
                rod(m, "steel", mid, mid + (q - p) / np.linalg.norm(q - p) * .34, .045, 6, tint=DARK)


def _pipe(m):
    """The pipe the water goes up in, and a stair wound round it."""
    lathe(m, "plates", [(.62, 0), (.62, .5), (.5, .6), (.5, 27.3)], seg=16, limit=40, tint=STEEL)
    for z in (6.4, 12.8, 19.2, 25.):
        lathe(m, "steel", [(.5, z - .06), (.6, z - .06), (.6, z + .06), (.5, z + .06)], seg=16, limit=20, tint=DARK)
    with m.at(0, 0, 0):
        steel.spiral(m, LOW - .015, 1.42, turn=LOW / .2 * 18 - 4, tint=DARK, rail="#c9b45a", first=154., plain=True, landing=False)
    for z in np.arange(3.1, LOW, 3.1):          # arms that keep the stair from swinging
        for a in LEGS[::2]:
            tube(m, "steel", [at(a, .5, z), at(a, 1.0, z - .02)], .03, 5, tint=DARK)
    for k, a in enumerate(LEGS[1::2]):
        for z in (7.6, 14.6, 21.0):
            p, q = at(a, .5, z), legline(a, z)
            rod(m, "steel", p, q, .03, 5, end="none", tint=STEEL)


# the tank ------------------------------------------------------------------------------------------------------------------------------

def _bowl(m):
    t = np.linspace(0, math.pi / 2, 8)
    lathe(m, "plates", np.stack([R * np.sin(t), WALK - .15 - 2.55 * np.cos(t)], -1), seg=SEG, limit=50, tint=mix(STEEL, "#8a7a68", .25))
    lathe(m, "steel", [(R * .985, WALK - .32), (R + .14, WALK - .32), (R + .14, WALK - .02), (R * .985, WALK - .02)], seg=SEG, limit=20, tint=STEEL)          # the girder the legs hold
    for k in range(18):          # the seams of its petals
        a = math.radians(20 * k + 10)
        line = [at(a, (R + .012) * math.sin(v), WALK - .15 - 2.565 * math.cos(v)) for v in t[2:]]
        for p, q in zip(line, line[1:]):
            beam(m, "steel", p, q, .09, .02, tuple(at(a, 1, 0)), 0, 99., "none", tint=STEEL)
        steel.nuts(m, [tuple(p * .5 + q * .5) for p, q in zip(line[::2], line[1::2])], tuple(at(a, .6, -.8)), .03, DARK)


def _plates(m):
    """Three courses of plates, each lapped over the one below, with real rivets where people can touch them."""
    edges = (WALK - .15, 31.6, 33.55, TOP)
    for k, (lo, hi) in enumerate(zip(edges, edges[1:])):          # the middle one carries the name, so its joints are flat and its rivets filed down
        r, proud = R + .02 * (k % 2), .003 if k == 1 else .018
        lathe(m, "plates", [(r, lo), (r, hi)], seg=SEG, tint=(STEEL, mix(STEEL, FRESH, .25), STEEL)[k])
        for j in range(12):
            a = math.radians(30 * j + 15 * (k % 2) + 5)
            with m.at(*at(a, r * math.cos(math.pi / SEG), 0), turn=math.degrees(a) + 90):
                box(m, "steel", (-.11, -proud, lo + .03), (.11, .02, hi - .03), 0, hide="b", tint=STEEL)
                if k != 1:
                    steel.nuts(m, [(x, -.018, z) for x in (-.07, .07) for z in np.arange(lo + .16, hi - .05, .5)], (0, -1, 0), .018, mix(STEEL, DARK, .5))
    for z, count in ((WALK + .07, 48), (31.6, 46), (33.55, 0), (TOP - .1, 0)):
        lathe(m, "steel", [(R, z - .09), (R + .04, z - .08), (R + .04, z + .08), (R, z + .09)], seg=SEG, limit=30, tint=STEEL)
        for a in np.arange(count) / max(count, 1) * math.tau:
            steel.nuts(m, [tuple(at(a, R + .035, z))], tuple(at(a, 1, 0)), .02, DARK)
    with m.at(0, 0, WALK):
        steel_tanks._aged(m, R + .03, TOP - WALK, 0, .85, SEG)


def _name(m):
    """Eight letters as tall as a man. The ones that look south have gone first."""
    there = (.95, .85, .95, .7, .5, .66, .26, .48)
    for turn in (0, 180):
        for k, (letter, much) in enumerate(zip("CAPITANA", there)):
            steel_tanks.written(m, letter, R + .025, 32.55, 1.75, turn + (k - 3.5) * 18.5, mix(STEEL, "#23405f", much), off=.006, seg=SEG)
    for a, hi, long in ((20, 33.5, 1.3), (62, 33.5, .8), (118, 33.5, 1.6), (150, 31.5, .9), (230, 33.5, 1.1), (262, 31.5, 1.2), (292, 33.5, .9), (330, 31.5, 1.4)):          # it starts at the seams
        steel_tanks._round_mark(m, m.pick(steel_tanks.BLOOMS), R + .05, hi - long, hi, math.radians(a), long * m.rnd(.35, .6), m.rnd(.62, .85), 0., SEG)


def _roof(m):
    """A hat of sheets like a fisherman's, with a hatch, a vent, a red lamp and two lightning rods."""
    lathe(m, "seam", [(R + .2, TOP - .06), (R + .2, TOP), (2.3, TOP + 1.12), (.42, TOP + 2.02)], seg=24, limit=40, tint="#b9a58c")
    lathe(m, "steel", [(R - .02, TOP - .08), (R + .2, TOP - .06)], seg=24, tint=DARK)
    lathe(m, "steel", [(.42, TOP + 1.95), (.42, TOP + 2.2), (.56, TOP + 2.2), (.3, TOP + 2.38), (0, TOP + 2.44)], seg=12, limit=30, tint=STEEL)
    for k in range(24):
        a = math.radians(15 * k)
        beam(m, "steel", at(a, R + .2, TOP + .02), at(a, .42, TOP + 2.04), .03, .035, None, 0, 99., "none", tint="#a08c74")
    lathe(m, "neon", [(.07, TOP + 2.42), (.09, TOP + 2.5), (0, TOP + 2.6)], seg=8, limit=80, tint="red")


# places to stand ---------------------------------------------------------------------------------------------------------------------------

def _ring(m, r0, r1, z, a0, a1, n, tint="silver"):
    """A floor of grating round the middle, from one angle to another, with a plate edge."""
    a = np.linspace(a0, a1, n + 1)
    net = np.stack([np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], -1) for r in (r0, r1)])
    m.grid("grating", net[:, ::-1], np.broadcast_to((0, 0, 1.), net.shape), np.stack([np.broadcast_to(a * r1, (2, n + 1)), np.array([[0], [r1 - r0]]) * np.ones(n + 1)], -1)[:, ::-1], tint=tint)
    for p, q in zip(net[1], net[1][1:]):
        steel.bar(m, p - (0, 0, .102), q - (0, 0, .102), "u", .18, .05, cut=9., end="none", tint=STEEL)
    return net


def _landing(m):
    """Where the stair ends: a platform hung between the legs and a bridge to the ladder."""
    net = _ring(m, .52, 2.35, LOW, math.radians(20), math.radians(20 + 318), 14)
    way = HATCH % math.tau
    a = np.linspace(way + .22, way + math.tau - .22, 13)
    keep = [v for v in a if math.radians(20) <= v % math.tau <= math.radians(342) or v > math.tau]
    steel.guard(m, [tuple(at(v, 2.33, LOW)) for v in keep], 1.1, tint="#c9b45a", plain=True, feet=False, toe=.1, gap=1.6)
    for s in (-1, 1):
        steel.guard(m, [tuple(at(way, r, LOW) + np.array((-math.sin(way), math.cos(way), 0)) * s * .5) for r in (2.3, 4.75)], 1.1, tint="#c9b45a", plain=True, feet=False, toe=.1, gap=1.3)
    with m.at(0, 0, 0, turn=math.degrees(way) + 90):
        steel.grating(m, -.5, -5.2, .5, -2.28, LOW, plain=True, frame=False)
        for x in (-.5, .5):
            steel.bar(m, (x, -5.2, LOW - .102), (x, -1.9, LOW - .102), "u", .18, .05, cut=9., tint=STEEL)
        steel.bar(m, (-.52, -5.2, LOW - .102), (.52, -5.2, LOW - .102), "u", .18, .05, cut=9., tint=STEEL)
        steel.caged(m, WALK - LOW, .46, 0, 2.3, 1.15, 0, -5.02, LOW, "#c9b45a", tie=99.)
    for a in LEGS:
        rod(m, "steel", at(a, 2.3, LOW - .1), legline(a, LOW + 1.2), .03, 5, end="none", tint=STEEL)
        steel.bar(m, at(a, .5, LOW - .1), legline(a, LOW - .1), "u", .16, .06, cut=9., end="none", tint=STEEL)
    return net


def _gallery(m):
    """The walk round the tank, a yard wide. It leaves a gap for the ladder, with a chain across that nobody hooks in."""
    gap = .5 / 5.
    a0, a1 = HATCH + gap, HATCH + math.tau - gap
    _ring(m, R + .13, 5.44, WALK, a0, a1, 34)
    for s in (-1, 1):
        a = HATCH + s * gap
        steel.bar(m, at(a, R + .1, WALK - .102), at(a, 5.44, WALK - .102), "u", .18, .05, cut=9., end="none", tint=STEEL)
    for a in np.linspace(a0 + .06, a1 - .06, 24):
        beam(m, "steel", at(a, R * .93, WALK - .95), at(a, 5.38, WALK - .2), .07, .07, None, 0, 99., tint=STEEL)
    line = [tuple(at(a, 5.4, WALK)) for a in np.linspace(a0, a1, 31)]
    steel.guard(m, line, 1.12, rails=3, tint=STEEL, toe=.14, plain=True, gap=1.4, feet=False)
    with m.at(0, 0, 0, turn=math.degrees(HATCH) + 90 + 64):          # the ladder to the roof
        steel.caged(m, TOP - WALK + .1, .44, .2, 2.3, .9, 0, -R - .05, WALK, DARK, plain=True)


# what has been added ----------------------------------------------------------------------------------------------------------------------------

def _masts(m):
    """The telephone company's contribution: panels on pipes clamped to the rim, a drum that looks at the mainland, cables, and a box that hums at the foot of a leg."""
    for k, a in enumerate((78, 90, 102, 200, 213, 318, 331)):
        a = math.radians(a)
        lean = at(a, R + .34, 0)
        rod(m, "duct", lean + (0, 0, 34.1), lean + (0, 0, 37.3), .04, 7, tint="#c3c8c0")
        for z in (34.35, 35.3):
            beam(m, "duct", at(a, R, z), lean + (0, 0, z), .06, .06, None, 0, 9., "none", tint="silver")
        with m.at(*(lean + at(a, .16, 36.3)), turn=math.degrees(a) + 90 + m.rnd(-9, 9), tip=-4):
            box(m, "gloss", (-.14, -.11, -.85), (.14, 0, .85), .03, tint=("#e4e4dc", "#d8d6c8")[k % 2])
            box(m, "gloss", (-.13, 0, -.4), (.13, .07, -.15), 0, tint="#8d9193")
        tube(m, "gloss", [lean + (0, 0, 35.4), lean * .985 + (0, 0, 34.6), at(a, R + .07, 34.1), at(a, R + .07, 33.7)], .02, 4, end="none", tint="black")
    a = math.radians(146)
    with m.at(*at(a, R + .345, 36.3), turn=math.degrees(a) + 90):
        with m.at(tip=90):
            lathe(m, "gloss", [(0, .0), (.5, .0), (.52, .04), (.52, .34), (.44, .4), (0, .4)], seg=16, limit=40, tint="#dcdcd2")
    rod(m, "duct", at(a, R + .3, 34.1), at(a, R + .3, 37.1), .05, 7, tint="#c3c8c0")
    leg = LEGS[2]
    side_ = np.array((-math.sin(leg), math.cos(leg), 0)) * .31
    for d in (0, .045, .09):
        tube(m, "gloss", [legline(leg, z) + side_ + at(leg, d, 0) for z in (.5, 7, 14, 21, 29.3)] + [at(leg + .07, R + .09 + d, 30.), at(leg + .07, R + .09 + d, 34.0)], .018, 4, end="none", tint="black")
    x, y, _ = legline(leg, 0)
    with m.at(x - .95, y - .75, 0, turn=14):
        box(m, "gloss", (-.5, -.36, -.1), (.5, .36, 1.7), .02, hide="b", tint="#c9ccc2"), box(m, "gloss", (-.44, .36, .2), (.44, .375, 1.6), 0, tint="#b9bdb2")
        for k in range(5):
            box(m, "gloss", (-.34, .375, 1.24 + .06 * k), (.34, .385, 1.265 + .06 * k), 0, tint="#4d5350")


def _lights(m):
    """Red lamps for the aeroplanes, and two floodlights on the rail that somebody has to climb up and switch on: then the whole town sees the name."""
    for a in (30, 150, 270):
        p = at(math.radians(a), 5.42, WALK + 1.16)
        lathe(m, "neon", [(.05, 0), (.065, .07), (.04, .13), (0, .14)], *p, 8, limit=70, tint="red"), lathe(m, "iron", [(0, -.04), (.07, -.04), (.07, 0), (0, 0)], *p, 8, limit=40, tint=DARK)
    for a in (62, 117):
        with m.at(*at(math.radians(a), 5.42, WALK + .32), turn=a - 90):
            things.uplight(m, .3, -58, DARK)


def _foot(m):
    """Where the pipe comes out of the ground: a valve with a wheel, a dripping joint, the weeds that live off it, a board that says no."""
    steel_tanks.pipe_run(m, ((0, -.5, .45), (0, -2.1, .45), (0, -2.1, -.3)), .16, STEEL, valves=(.42,), stands=9, plain=True)
    lathe(m, "concrete", [(1.05, -.3), (1.05, .06), (.95, .1), (0, .1)], seg=16, limit=40, tint="#b9b2a2")
    rooftop.puddle(m, .2, -2.0, .012, 1.9, 1.3)
    with m.at(0, -2.05):
        gardens.tuft(m, "dock", ((-.5, .2, 0), (.5, -.3, 0), (.7, .25, 0), (-.3, -.5, 0), (.15, -.6, 0)), .42), gardens.tuft(m, "grass", ((-.8, -.2, 0), (.2, .5, 0), (.9, -.1, 0)), .32)
    for a in LEGS:
        x, y, _ = legline(a, 0)
        with m.at(x, y):
            gardens.tuft(m, m.pick(("weed", "straw", "grass")), [(m.rnd(-.6, .6), m.rnd(-.6, .6), 0) for _ in range(4)], .28)
    with m.at(*legline(LEGS[1], 0)[:2], 0, turn=math.degrees(LEGS[1]) + 90), m.at(0, -.17, 0):
        _board(m)


def _board(m):
    """The board on the front leg."""
    box(m, "gloss", (-.42, -.02, 1.72), (.42, 0, 2.36), .006, tint="#e9e4d2")
    with m.at(0, -.024, 0):
        signs_more.painted(m, "PROHIBIDO|SUBIR", 0, 2.14, .13, "block", "#a8352b", left=.95)
        signs_more.painted(m, "(menos los viernes)", 0, 1.83, .06, "marker", "#2b3f63", left=.95)


def _house(m):
    """The pump house in front: pink like everything the state owns, flat-roofed, its door to the square."""
    door = Door(1.0, 2.1, style="panel", tint="#1f4a3a", trim=WHITE, case="band", plain=True, room="dark")
    with side(m, "front", 3.5):
        wall(m, 1.6, .1, 2.75, [(0, .1, door)], PINK, .7)
    for which, at_, half in (("left", -1.6, .8), ("right", 1.6, .8)):
        with side(m, which, at_, 2.7):
            wall(m, half, .1, 2.75, [(0, 1.2, Louvre(.7, .7, "#1f4a3a", pitch=.1))], PINK, .9)
    with side(m, "back", 1.9):
        wall(m, 1.6, .1, 2.75, [], PINK, .9)
    box(m, "concrete", (-1.72, 1.78, -.3), (1.72, 3.62, .1), .02, hide="b", tint="#c9c2b0")
    box(m, "stone", (-1.78, 1.72, 2.75), (1.78, 3.68, 2.93), .025, tint=WHITE)
    with side(m, "front", 3.5):
        lamps.bulkhead(m, 0, 0, 2.48, .1, age=.7, plain=True)
        things.plates(m, 1.12, 1.65, (("AGUAS DEL ESTADO", "roman", .035, .03), ("1926", "roman", .05, -.06)), .46, .26)


def _life(m):
    """The pigeons' loft on the pump house, and on the walk the two chairs and the telescope of whoever it is that comes up on Fridays."""
    with m.at(.35, 2.7, 2.93):
        for x in (-.75, .75):
            for y in (-.35, .35):
                box(m, "paint", (x - .03, y - .03, 0), (x + .03, y + .03, .3), 0, hide="b", tint="#8a6a4a")
        box(m, "paint", (-.85, -.45, .28), (.85, .45, 1.15), .01, tint="#9cb7a8")
        with m.at(0, .01, 1.26, tip=-14.7):
            box(m, "seam", (-1., -.63, 0), (1., .63, .02), 0, tint="#a8683f")
        for j in range(2):
            for k in range(4):
                box(m, "smooth", (-.72 + .38 * k, .44, .42 + .36 * j), (-.5 + .38 * k, .458, .64 + .36 * j), 0, tint="#1c1a17")
            box(m, "paint", (-.85, .45, .36 + .36 * j), (.85, .62, .39 + .36 * j), 0, tint="#8a6a4a")
    a = math.radians(64)
    for da, kind, tint, turn in ((0, "folding", "#cf6a54", 200), (.2, "garden", "white", 170)):
        x, y, z = at(a + da, 4.98, WALK + .005)
        furniture_light.chair(m, x, y, z, math.degrees(a + da) - 90 + (turn - 185), tint, kind)
    x, y, z = at(a + .38, 5.0, WALK + .005)
    household_more.telescope(m, x, y, z, math.degrees(a + .38) - 90, aim=4., high=1.25)
    x, y, z = at(a - .17, 5.0, WALK + .005)
    household.crate(m, x, y, z, 30), household.bottles(m, x, y, z + .334, 2, .2)
    with m.at(x, y, z, turn=30):          # the crate is drawn without a bottom, and here one looks up at it through the grating
        box(m, "smooth", (-.335, -.18, .002), (.335, .18, .012), 0, tint="#2a2622")
    x, y, z = at(math.radians(165), 5.4, WALK + 1.14)
    birds.gull(m, x, y, z, 75)

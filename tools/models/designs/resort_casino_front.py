"""The casino's face: seven arches of gold with half a sun in each, glass one sees the tables through, fourteen gilt palms that hold the canopy up."""
import math

import numpy as np

from parts import arcades, lamps, smart, street
from parts.orders import pilaster
from parts.wear import band, stain
from shop.mesh import Model
from shop.solids import beam, box, lathe, panel, rod

from .resort_casino_canopy import canopy
from .resort_casino_plan import ARCADE, BAYS, COLUMN_Y, COLUMNS, CROWN, FACE, FRONT, GOLD, GROUND, OPEN, RISE, SOFFIT, SPRING, TEAL, TRIM, WET
from .resort_kit import along, bulbs, shell_arc

HIGH = CROWN - .01


def front(m):
    with m.along((ARCADE, FRONT), (-ARCADE, FRONT)):
        arches(m)
        for k, x in enumerate(BAYS):
            with m.at(ARCADE + x, .15, GROUND):
                bay(m, k)
    for s in (-1, 1):                                                   # the wall between the arches and the tower
        a, b = sorted((s * ARCADE, s * 33.9))
        with m.along((b, FRONT), (a, FRONT)):
            panel(m, "stucco", [(0, 0), (b - a, 0), (b - a, HIGH), (0, HIGH)], cut=2., tint=FACE)
            jamb = b - a if s > 0 else -1.9
            box(m, "stucco", (jamb, 0, GROUND - .03), (jamb + 1.9, .28, SPRING), bevel=0, hide="bt", cut=2., tint=FACE)
            bill(m, b - a + .2 if s > 0 else -.2, s)
            foot = (b - a + 1.62, 1.45)
            with m.at(0 if s > 0 else -1.62, 0, 0):                      # and its foot of wet sand, as far as the bulbs of the first arch
                panel(m, "coral", [(0, 0), (foot[0], 0), foot, (0, foot[1])], y=-.05, cut=2., tint=WET)
                box(m, "smooth", (0, -.14, foot[1] - .02), (foot[0], 0, foot[1] + .16), bevel=.03, hide="f", cut=3., tint=TRIM)
    canopy(m)
    kit = palm_post()
    m.place(kit, [(x, COLUMN_Y, GROUND, 360 * k / 2.6) for k, x in enumerate(COLUMNS)], vary=.03)
    for x in COLUMNS:
        stain(m, "rustwide", x + .1, COLUMN_Y + .3, 1.1, .9, .3, GROUND + .004, flat=True)


def bill(m, x, s):
    """Between the last arch and the tower: who sings tonight behind glass in a gilt frame, a lamp over it."""
    w, h, z = 1.5, 2.15, 1.95
    box(m, "brass", (x - w / 2 - .14, -.09, z - .14), (x + w / 2 + .14, 0, z + h + .14), bevel=.02, hide="f", tint=GOLD)
    with m.at(0, -.09, 0):
        street.poster_case(m, "poster_music", x, 0, z, w, h, roof=False, stuff="gloss", tint="#7d1620", lit=False)
    frame = along([(x - w / 2 - .07, z - .07), (x + w / 2 + .07, z - .07), (x + w / 2 + .07, z + h + .07), (x - w / 2 - .07, z + h + .07), (x - w / 2 - .07, z - .07)], .3)[:-1]
    bulbs(m, np.stack([frame[:, 0], np.full(len(frame), -.09), frame[:, 1]], -1), (0, -1, 0), .05, ("#ffe6ad", "#ffb44a"))
    lamps.gooseneck(m, x, 0, z + h + .75, .6, .2, GOLD, plain=True, lights=False)
    stain(m, "drip", x - .4, z - .14, .9, 1., .5)


def arches(m):
    """The wall on its arches: a gold band and a line of bulbs round each, piers with a foot of pink stone."""
    openings = [(ARCADE + x - OPEN / 2, ARCADE + x + OPEN / 2) for x in BAYS]
    arcades.arches(m, 2 * ARCADE, HIGH, openings, SPRING, rise=RISE, deep=.28, tint=FACE, inside=FACE, band_=(.26, .09, "brass", GOLD), age=.15, steps=20)
    for a, b in arcades.between(2 * ARCADE, openings)[1:-1]:
        arcades.pier(m, a, b, GROUND - .03, SPRING, .28, FACE, TRIM, foot=.9, age=.15)
        if b - a > 2:
            pilaster(m, (a + b) / 2, GROUND + .9, SOFFIT, .8, .14, tint=TRIM, stuff="smooth")
            box(m, "marble", ((a + b) / 2 - .5, -.24, GROUND - .03), ((a + b) / 2 + .5, 0, GROUND + .9), bevel=.02, hide="bf", tint="#c98b84")
            lamps.coach_lantern(m, (a + b) / 2, -.15, 3.1, .6, GOLD, plain=True, lights=False)
    for k, (a, b) in enumerate(openings):
        x, r = (a + b) / 2, OPEN / 2
        ring = shell_arc(x, SPRING, r + .13, 0, 180, 26)
        bulbs(m, np.stack([ring[:, 0], np.full(len(ring), -.095), ring[:, 1]], -1), (0, -1, 0), .06, ("#ffe6ad", "#ffb44a"), sides=7)
        for s in (-1, 1):
            zs = np.arange(GROUND + .5, SPRING, .31)
            x0, x1 = sorted((x + s * r, x + s * (r + .26)))
            box(m, "brass", (x0, -.09, GROUND), (x1, 0, SPRING), bevel=0, hide="bt", tint=GOLD)          # the band runs on to the ground, and the bulbs with it
            bulbs(m, [(x + s * (r + .13), -.095, z) for z in zs], (0, -1, 0), .06, ("#ffe6ad", "#ffb44a"), sides=7)
        lamps.gas(m, [shell_arc(x, SPRING, r + .42, 4, 176, 22)], "pink" if k % 2 else "aqua", -.05, .022, lights=False)
    band(m, "streaks", 0, 2 * ARCADE, CROWN - .65, .9, .4)


def bay(m, k):
    """What closes one arch: glass with a door in the three in the middle, and half a sun in the head."""
    w, h = OPEN, SPRING - GROUND
    gaps = {3: (1.4, 3.8), 2: (1.55, 3.65), 4: (1.55, 3.65)}
    with m.at(-w / 2, 0, 0):
        smart.glassfront(m, w, h, gaps.get(k), posts=None if k not in gaps else (0, *gaps[k], w), transom=2.6, metal="brass", tint=GOLD)
    if k == 3:
        smart.revolving(m, 0, 0, 0, 0, 1.16, 2.35, lights=False)
        box(m, "brass", (-1.2, -.06, 2.62), (1.2, .06, 2.6 + .1), bevel=0, tint=GOLD)
    elif k in gaps:
        smart.glassdoors(m, 0, 0, 0, w=2.0, h=2.55, ajar=0 if k == 2 else 12, metal="brass", tint=GOLD, pull="gold")
    sunrise(m, w / 2, h, k)


def sunrise(m, r, z, k):
    """Half a sun of gilt bars over the doors, clear glass between its rays."""
    a = np.radians(np.linspace(0, 180, 10))
    at = lambda v, far: (far * math.cos(v), 0, z + far * math.sin(v))
    for p, q in zip(a, a[1:]):
        mid = (p + q) / 2
        smart.sheet(m, [at(p, .9), at(p, r + .1), at(mid, r + .18), at(mid, .9)], fade=.2)
        smart.sheet(m, [at(mid, .9), at(mid, r + .18), at(q, r + .1), at(q, .9)], fade=.2)
    for v in a[1:-1]:
        beam(m, "brass", at(v, .85), at(v, r + .05), .09, .06, up=(0, 1, 0), bevel=0, end="none", tint=GOLD)
    for turn in (0, 180):                                               # the sun's face, on both sides of the glass
        with m.at(0, 0, 0, turn=turn):
            disc = [np.array([(.92 * math.cos(v), z + .92 * math.sin(v)) for v in a])]
            panel(m, "brass", np.concatenate(disc), y=-.05, cut=9., tint=GOLD)
            panel(m, "led", np.array([(.74 * math.cos(v), z + .05 + .74 * math.sin(v)) for v in a]), y=-.056, cut=9., tint="#ffcf6a")
    m.grid("brass", np.array([[(.92 * math.cos(v), y, z + .92 * math.sin(v)) for v in a] for y in (.05, -.05)]), tint=GOLD)          # as many corners as the faces have
    m.quads("brass", [[(-.92, .05, z), (.92, .05, z), (.92, -.05, z), (-.92, -.05, z)]], tint=GOLD)          # it stands over the glass: one looks up into it


def palm_post():
    """A palm of gilt iron: rings up its trunk, leaves of green enamel under the ceiling, and three coconuts that are lamps."""
    kit, top = Model("palm", 11), SOFFIT - GROUND
    lathe(kit, "marble", [(.52, 0), (.52, .1), (.46, .16), (.46, .5), (.3, .56)], seg=12, tint="#c98b84")
    rings = [(.4, .55), (.4, .62)]
    for z in np.linspace(.66, top - 1.75, 8):                          # the stubs of old leaves, each ring standing out over the one below
        r = .27 - .05 * z / top
        rings += [(r, z), (r + .075, z + .44)]
    lathe(kit, "chrome", rings + [(.24, top - 1.3), (.3, top - 1.2), (.2, top - 1.05)], seg=8, limit=20, tint="#f2b93f")
    for j in range(9):
        with kit.at(0, 0, top - 1.25, turn=40 * j):
            leaf(kit, 1.75 if j % 2 else 1.55, 1.12 if j % 2 else 1.18)
    for j in range(3):
        with kit.at(0, 0, 0, turn=120 * j + 20):
            lathe(kit, "led", [(0, -.15), (.1, -.11), (.15, 0), (.1, .11), (0, .15)], .36, 0, top - 1.42, 8, limit=70, tint="#ffe2a0")
            rod(kit, "brass", (.2, 0, top - 1.2), (.36, 0, top - 1.28), .03, 4, end="none", tint=GOLD)
    return kit


def leaf(m, long, rise):
    """One enamelled leaf: it climbs to the ceiling and bends over, with a gilt rib down its middle and teeth along its edge."""
    t = np.linspace(0, 1, 5)
    wide = .36 * np.sin(np.pi * (t * .86 + .1)) + .02
    x, z = .12 + long * t, rise * np.sin(t * 2.0) * .98
    net = np.array([[(a, -b * (1 + .22 * (k % 2)), c - .12 * b), (a, 0, c), (a, b * (1 + .22 * (k % 2)), c - .12 * b)] for k, (a, b, c) in enumerate(zip(x, wide, z))])
    m.both("gloss", net[:, ::-1], thick=.002, tint=TEAL, under="#237f79")
    line = [(a, 0, c) for a, c in zip(x, z)]
    for p, q in zip((line[0], line[2]), (line[2], line[4])):
        rod(m, "brass", (p[0], 0, p[2] - .02), (q[0], 0, q[2] - .02), .03, 3, end="none", tint=GOLD)

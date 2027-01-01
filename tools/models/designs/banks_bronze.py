"""Coral Fidelity, 1979: a box of bronze glass set on a foot of travertine, the way in cut deep into the stone.

The window cleaners went to lunch and their cradle still hangs over the door: the glass is clean as far as they got.
"""
import math

import numpy as np

from parts import fittings, gardens, modern, props, rooms, walls, wear
from shop.solids import box, lathe, panel, rod, sweep, tube

from .banks_back import barrier, binstore, garage, generator, keypad, louvres, service
from .banks_glass import BRONZE, Skin, corner, wall
from .banks_roof import cradle, davit, deck, plant
from .banks_shell import apron, cladding, downlight, flags, lifts, lobby, name, reception, reveal, settee, under
from .banks_street import COMPANIES, bollard, dome, front, intercom, mat, planter, plates, revolving

X, Y = 10., 9.                                         # the glass box
FX, FY, BY = 9.35, 8.35, -7.2                          # the stone foot: its sides, its front and its back
TOP, ROOF, HEAD = 4.7, 15.72, 4.05                     # where the box starts, its roof, and the ceiling of the way in
WAY = (9.5, 16.1)                                      # the way in, along the front from its left end
IN, DEEP = (FX - WAY[1], FX - WAY[0]), FY - 3.3        # the same in the building's own frame, and how far it goes back
FLOORS = [(TOP, 6.05, 8.0, 8.0), (8.0, 9.4, 11.35, 11.35), (11.35, 12.75, 14.7, 16.)]
METAL, OLD = "#665039", "#9a7f4e"                      # bronze gone dark, and brass that is rubbed now and then
SKIN = Skin(BRONZE, "#45362a", "brass", METAL, .2, .11, .03, .07, .4)
STONE, STRETCH = "#cdb591", (.28, 1.)                  # travertine is marble with its veins drawn out level


def bronze(m):
    """The whole building."""
    apron(m, X, Y, tint="#c9bda8")
    _foot(m)
    _way_in(m)
    _hall(m)
    _box(m)
    _roof(m)
    _yard(m)


def _foot(m):
    """The stone: blank to the street, plain render where only the staff see it."""
    hole = (WAY[0], 0, WAY[1], HEAD)
    with m.along((FX, FY), (-FX, FY)):
        cladding(m, 2 * FX, .05, TOP + .006, [hole], stuff="marble", tint=STONE, stretch=STRETCH)
        name(m, "CORAL FIDELITY", .6, 4.75, 3.42, "roman", tint="#7d5224", halo="neon_white")       # dark enough to be read on travertine
        wear.band(m, "streaks", .2, WAY[0] - .2, TOP, 1.1, .32, -.036)
        wear.stain(m, "drip", 8.2, 4.6, .5, 2.4, .5, -.037)
        dome(m, WAY[0] - .5, 3.75, -.035, tint="#57432f")
    planter(m, FX + .05, -3.2, X - .06, 7.7, .05, .34, "marble", STONE, "hedge")
    planter(m, FX - 8.9, FY + .08, FX - .5, FY + .68, .05, .42, "marble", STONE, None)
    _agaves(m, FX - 8.8, FX - .6, FY + .38, .37)
    long = FY - BY
    for a, b in (((FX, BY), (FX, FY)), ((-FX, FY), (-FX, BY))):
        with m.along(a, b):
            cladding(m, long, .05, TOP + .006, _slits(a[0] > 0), stuff="marble", tint=STONE, stretch=STRETCH, ends=(0, 1) if a[0] > 0 else (1, 0))
            for h in _slits(a[0] > 0):
                reveal(m, h, stuff="marble", tint=STONE)
                with m.at((h[0] + h[2]) / 2, .26, h[1]):
                    rooms.pane(m, rooms.cell(m, "dark"), -.2, 0, .2, h[3] - h[1], (-1.2, 0, 1.2, h[3] - h[1]))
            wear.band(m, "streaks", .3, long - .3, TOP, .9, .28, -.036)
    with m.along((-FX, FY), (-FX, BY)):
        _blank_side(m)
    with m.along((-FX, BY), (FX, BY)):
        holes = [(1.6, 0, 5.0, 2.7), (8.2, .7, 11.4, 2.7)]
        panel(m, "stucco", walls.slab(2 * FX, TOP - .044, .05), holes, tint="#bfa988")
        wear.band(m, "splash", 0, 2 * FX, .05, .8, .5, holes=holes)


def _agaves(m, x0, x1, y, z):
    """Eight agaves were planted in 1979. Three are as wide as the trough, one is brown, one is gone, and somebody has put a yucca in for another."""
    step = (x1 - x0) / 8
    for k, (kind, wide) in enumerate((("agave", 1.05), ("agave", .8), ("straw", .5), ("agave", 1.15), (None, 0), ("yucca", .8), ("agave", .55), ("agave", 1.1))):
        with m.at(x0 + step * (k + .5) + m.rnd(-.12, .12), y + m.rnd(-.06, .06), z, turn=m.rnd(0, 360)):
            if kind == "straw":
                gardens.tuft(m, "straw", ((0, 0, 0), (.1, .06, 0), (-.08, .05, 0)), wide, 6)
            elif kind:
                gardens.spiky(m, kind, wide)
            else:
                fittings.hoop(m, (0, 0, .03), (0, 0, 1), .17, .012, "plastic", 12, "black")           # the ring of the pot the next one should have come in


def _blank_side(m):
    """The side nobody looks at: an escape door clad to match, two grilles, a tap that drips, and a joint that has leaked for years."""
    service(m, 11.2, "#8d7a5d", "white", -.036)
    for x in (4.2, 5.6):
        louvres(m, x, .35, x + 1.0, .95, -.125, "#57432f")
    fittings.tap_and_hose(m, 7.7, -.036, .62)
    wear.stain(m, "drip", 2.4, TOP - .05, .9, 3.6, .75, -.037)
    wear.stain(m, "moss", 2.5, 1.1, .9, 1.05, .6, -.038)
    wear.band(m, "splash", .2, 15.3, .05, .7, .45, -.037)


def _slits(right):
    """Narrow windows, three at the front end of the right side and none on the left, where the stone has nothing to say."""
    return [(x, .9, x + .38, 3.7) for x in (10.2, 11.4, 12.6)] if right else []


def _way_in(m):
    """The cut in the stone: travertine cheeks, a dark floor, the glass at its back, brass on one side and a grille to speak into on the other."""
    x0, x1 = IN
    flags(m, x0, DEEP, x1, FY + .035, .062, .9, .6, "marble", "#7d7061")
    under(m, "brass", x0, DEEP, x1, FY - .02, HEAD, tint="#57432f")
    for a, b in (((x1, FY), (x1, DEEP)), ((x0, DEEP), (x0, FY))):
        with m.along(a, b):
            cladding(m, 3.3, .06, HEAD, stuff="marble", tint=STONE, stretch=STRETCH, out=.012)
    with m.along((x0, DEEP), (x0, FY)):
        plates(m, .75, 2.25, COMPANIES, 4, 6, skip=(9, 18), fine=6, y=-.013, tint=OLD)
    with m.along((x1, FY), (x1, DEEP)):
        intercom(m, 2.55, 1.4, -.012, "brass", OLD)
    with m.along((FX, FY), (-FX, FY)):
        reveal(m, (WAY[0], 0, WAY[1], HEAD), -.035, .02, "marble", STONE, "lrt")
    for x in np.linspace(x0 + 1, x1 - 1, 3):
        for y in (DEEP + .75, FY - .7):
            downlight(m, x, y, HEAD, lit=y > DEEP + 1 and x in (x0 + 1, x1 - 1))
    _front_glass(m)
    mid = (x0 + x1) / 2
    with m.at(mid, DEEP, .065):
        revolving(m, 1.12, 2.3, 31, tint=OLD)
    mat(m, mid, DEEP + 2.0, .068, 2.3, 1.2)
    for x in (x0 + .62, x1 - .62):
        lathe(m, "brass", [(.2, 0), (.24, .03), (.42, .5), (.45, .54), (.4, .54), (.38, .47)], x, DEEP + .75, .06, seg=18, tint=OLD)
        lathe(m, "soil", [(.385, .47), (0, .49)], x, DEEP + .75, .06, seg=12)
        with m.at(x, DEEP + .75, .52):
            gardens.spiky(m, "snake", .7)
    for x in (x0 + .9, x0 + 2.5, x1 - 2.5, x1 - .9):
        bollard(m, x, FY + .42, tint=OLD, stuff="brass")


def _front_glass(m):
    """The glass at the back of the way in, with a gap for the turning door and a plain door beside it for deliveries and wheelchairs."""
    with m.along((IN[1], DEEP), (IN[0], DEEP)):
        front(m, 6.6, HEAD, [0, 1.08, 2.12, 4.48, 5.52, 6.6], (2.12, 4.48), 2.72, "brass", METAL, (.72, .6, .45), .3)
        box(m, "brass", (4.7, -.11, 1.0), (5.3, -.06, 1.06), .004, 2., tint=OLD)


def _hall(m):
    """The lobby: a desk, a wall of dark wood with the firm's sea fan on it, a sofa, a palm, two lifts."""
    x0, x1, y0 = -8.3, 1.3, .5
    mid = sum(IN) / 2
    lobby(m, x0, x1, y0, DEEP, HEAD, "#cdb591", ("marble", "#b9a88e"), ("varnish", "#8a6a4a"), gap=IN)
    reception(m, mid, 2.1, 2.8, tint="#57432f")
    with m.along((x1, y0), (x0, y0)):
        seafan(m, x1 - mid, 1.75, 1.15, "brass", "gold", -.05)
        with m.at(7.9, -.02, .055):
            lifts(m, 1.35, tint="#8d8577")
    with m.at(x1 - 1.2, 3.1, .055, 90):
        settee(m, 2.0, "#7b4a33")
    for x, y in ((x1 - .6, 1.1), (x0 + .7, 4.2)):
        lathe(m, "coloured", [(.2, 0), (.3, .5), (.27, .52), (.25, .46), (0, .46)], x, y, .055, seg=12, tint="umber")
        with m.at(x, y, .5):
            gardens.leafy(m, "monstera", 1.1, 7, plain=True)


def seafan(m, x, z, r, stuff="brass", tint="gold", y=0., ways=9):
    """Coral Fidelity's sign, a sea fan: ribs out of one foot and the net between them, r high, its foot at x, z."""
    angles = np.radians(np.linspace(22, 158, ways))
    for k, a in enumerate(angles):
        far = r * (1 - .22 * abs(2 * k / (ways - 1) - 1) ** 2)
        line = [(x + math.cos(a + .1 * (s - .5) * math.cos(a)) * far * s, y, z + math.sin(a) * far * s) for s in np.linspace(.0, 1, 5)]
        tube(m, stuff, line, [.03, .026, .021, .016, .01], 5, tint=tint)
    for s in (.42, .62, .82):
        line = [(x + math.cos(a) * r * s, y, z + math.sin(a) * r * s * (1 - .07 * math.cos(a) ** 2)) for a in np.linspace(angles[0], angles[-1], 13)]
        tube(m, stuff, line, .011, 4, tint=tint)
    tube(m, stuff, [(x, y, z - r * .22), (x, y, z + .05)], [.05, .035], 6, tint=tint)


def _box(m):
    """The glass, and the dust on it: the cleaners came from the left and got as far as the door."""
    far = lambda i, k: (0. if i < 8 else float(k == 0) if i < 12 else 1.) + .08 * (2 - k)
    with m.along((X, Y), (-X, Y)):
        wall(m, 2 * X, 16, FLOORS, SKIN, haze=far, askew=(4, 1))
    for a, b, n in (((-X, Y), (-X, -Y), 14), ((-X, -Y), (X, -Y), 16), ((X, -Y), (X, Y), 14)):
        with m.along(a, b):
            wall(m, math.dist(a, b), n, FLOORS, SKIN, haze=lambda i, k: .55 - .15 * k)
    for x, y in ((X, Y), (-X, Y), (-X, -Y), (X, -Y)):
        corner(m, x, y, FLOORS, SKIN)
    under(m, "brass", -X, -Y, X, Y, TOP + .004, [(-FX, BY, FX, FY)], tint="#57432f")
    path = [(X, -Y, 16.), (X, Y, 16.), (-X, Y, 16.), (-X, -Y, 16.)]
    sweep(m, "brass", [(-.02, -.08), (.05, -.08), (.05, .05), (-.3, .05), (-.3, ROOF - 16.)], path, closed=True, ring_closed=False, tint=METAL)


def _roof(m):
    """A louvred screen round the plant, the davits and what hangs from them."""
    deck(m, -X + .28, -Y + .28, X - .28, Y - .28, ROOF, "cement", puddles=3)
    flags(m, -7.3, 2.9, -2.9, 3.7, ROOF + .05, .6, .8, "concrete", "stone", bond=0)
    flags(m, -3.7, -4.4, -2.95, 2.9, ROOF + .05, .75, .6, "concrete", "stone", bond=0)
    with m.at(1.6, -1.4):
        modern.screen(m, 9., 6., 1.85, ROOF, "#5b452f", .2)
    ropes = [davit(m, x, 8.55, ROOF, 1.1) for x in (-1.0, -3.9)]
    cradle(m, ropes[0], ropes[1], 8.75)
    plant(m, [("hatch", -6.6, 3.4, 0, dict(ajar=35)), ("vent", -7.4, -2.5, 0), ("vent", -6.7, -2.9, 0), ("stack", -6.2, -5.6, 0, dict(kind="mushroom", h=.7)),
              ("split", 7.6, 5.6, 90, dict(wall=False)), ("dish", 8.2, -6.9, 0, dict(r=.6, on="tar"))], ROOF)


def _yard(m):
    """Behind: the garage, the staff's door, the plant room's breath, and the generator with its flue going up the glass."""
    with m.along((-FX, BY), (FX, BY)):
        garage(m, 3.3, 3.4, 2.7, "#a08c6c", "stucco", "#bfa988")
        service(m, 6.6, "#5b452f", number="B1")
        louvres(m, 8.2, .7, 11.4, 2.7, tint="#5b452f")
        fittings.conduit(m, ((12.4, 0, 3.9), (12.4, 0, 1.5), (14.9, 0, 1.5), (14.9, 0, .2)), .016, boxes=(1,))
        props.hang(m, "powerbox", 12.4, .95, light=True)
        wear.stain(m, "drip", 10.0, .68, 1.6, .6, .6)
        wear.stain(m, "soot", 16.9, 3.1, 1.7, 1.9, .55)
    barrier(m, -8.55, -8.5, turn=0, long=4.1)
    keypad(m, -3.6, -8.45, turn=180)
    generator(m, 7.4, BY - .78, turn=180, stack=0)
    rod(m, "steel", (6.6, BY - .78, 1.5), (6.6, BY - .78, 3.9), .07, 10, tint="silver")
    flue = fittings.bend([(6.6, BY - .78, 3.8), (6.6, -9.42, 3.8), (6.6, -9.42, 16.9)], .2, 4)
    tube(m, "steel", flue, .09, 10, tint="silver")
    for z in (5.0, 8.4, 11.8, 15.2):
        box(m, "steel", (6.48, -9.36, z), (6.72, -9.2, z + .05), 0, 2., tint="charcoal")
    lathe(m, "steel", [(.16, 0), (.12, .09), (0, .13)], 6.6, -9.42, 16.98, seg=10, tint="silver")
    with m.at(2.6, BY - .02, .0, 180):
        binstore(m, 3)

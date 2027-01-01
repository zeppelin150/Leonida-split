"""The Senate: five arches under a long balcony between two pavilions, a flat roof behind urns.

The plaster sky of the chamber came down three years ago. Since then the twelve senators have met on the balcony, on whatever chairs there were, under a beach
umbrella. People bring lunch and listen from the square.
"""
import math

import numpy as np

from parts import crests, furniture, furniture_light, gardens, lamps, rooftop, signs_more, steel, wear
from parts.arched import Arched
from parts.barroom import mic, speaker
from parts.doors import Door
from parts.fountains import urn
from parts.mouldings import coping, moulding
from parts.orders import arcade, pediment, pilaster
from parts.porch_more import ceiling
from parts.roofs import Style, hip
from parts.smart import roundwindow
from parts.stone import rustic, surround
from parts.windows import Window
from shop.solids import box, floor, lathe, plate

from . import sol_state_things as things
from .sol_state_shell import IRON, PINK, STONE, WHITE, belt, box_of, corners, gilt, high, landing, low, plinth, railing, side, tablet, wall

NAVY, SHADE, WEST = "#2b3f63", "#ece8dc", "#eeaaa0"
RING = [(-13., -7.), (13., -7.), (13., 5.4), (7.5, 5.4), (7.5, 4.4), (-7.5, 4.4), (-7.5, 5.4), (-13., 5.4)]
EAVE, DECK = 8.62, 4.52


def draw(m):
    m.under = "spallbrick"
    _walls(m), _cheap_walls(m), _pavilions(m)
    plinth(m, RING)
    belt(m, RING, 7.7, [((7.5, 4.4), (-7.5, 4.4)), ((13., 5.4), (7.5, 5.4)), ((-7.5, 5.4), (-13., 5.4))])
    corners(m, (("front", 5.4, -13.), ("front", 5.4, 13.), ("back", -7., -13.), ("back", -7., 13.)), .5, 7.7)
    _arches(m), _parapet(m), _chamber(m), _session(m), _before(m), _behind(m)


def _walls(m):
    """Behind the arches a door and four windows, over them five glass doors to the balcony."""
    door = Arched(1.6, 3.1, kind="door", wall=("stucco", PINK), wide=.2, key=True, trim=WHITE, tint=NAVY, leaves=2, rays=7, room="lobby", deep=.2)
    french = lambda x: Arched(1.25, 2.6, kind="french", wall=("stucco", PINK), wide=.15, key=True, trim=WHITE, shutters="louvre", shade=SHADE, pitch=.12, room="dark" if x else "lobby", plain=abs(x) > 2)
    with side(m, "front", 4.4):
        spots = [(x, 1.2, low(shutters=None, room="office")) for x in (-6., -3., 3., 6.)] + [(0, .5, door)] + [(x, DECK + .02, french(x)) for x in (-5.8, -2.9, 0, 2.9, 5.8)]
        wall(m, 7.5, .5, 7.75, spots, age=.3)


def _cheap_walls(m):
    """The ends, and the back, where the money never got."""
    far = dict(plain=True, key=False, pitch=.2, shade=SHADE)
    for which, at, tint, age in (("left", -13., WEST, .5), ("right", 13., PINK, .35)):
        with side(m, which, at, -.8):
            row = [(x, 1.2, low(wall=tint, **far)) for x in (-3.9, 0, 3.9)] + [(x, 4.95, high(SHADE, None, plain=True, pitch=.2, shut="l" if x > 1 else "")) for x in (-3.9, 0, 3.9)]
            wall(m, 6.2, .5, 7.75, row, tint, age)
    with side(m, "back", -7.):
        row = [(x, 1.2, low(wall=WEST, **{**far, "shutters": None})) for x in (-10.8, -7.6, 2.4, 6.8)] + [(x, 4.95, high(SHADE, None, plain=True, pitch=.2)) for x in (-10.8, -7.6, 2.4, 6.8)]
        back = Door(1., 2.15, style="panel", tint=NAVY, trim=WHITE, case="band", step=False, plain=True, room="kitchen")
        escape = Door(.95, 2.1, style="flush", tint="#8f4a3a", trim=WHITE, case="band", step=False, plain=True, knob="lever")
        arch = Arched(2.2, 3.3, kind="light", wall=("stucco", WEST), case="band", trim=WHITE, panes=(4, 4), rays=5, room="lobby", plain=True)
        wall(m, 13., .5, 7.75, row + [(-3.9, .5, back), (-1.1, 3.1, arch), (11.0, 4.6, escape)], WEST, .8)


def _pavilions(m):
    """Two ends that stand a pace forward: blocks of stone below, above them a window in three parts under an arch."""
    for s in (-1, 1):
        with side(m, "front", 5.4, s * 10.25):
            rim = surround("plain", .14, .07, WHITE, sill=False)
            mid = Arched(1.2, 2.55, wall=("stucco", PINK), wide=.13, key=True, trim=WHITE, panes=(2, 2), room="gap", case="band")
            wings = [(x, 4.95, Window(.55, 1.78, case="none", trim=WHITE, panes=(1, 1), room="gap", extra=rim, age=.3)) for x in (-1.2, 1.2)]
            holes = wall(m, 2.75, .5, 7.75, [(0, 1.2, low(shutters=None, room="papered", w=1.25, h=2.35, wide=.2)), (0, 4.95, mid), *wings], age=.25)
            rustic(m, -2.75 + .8, 2.75 - .8, .5, 4.2, [(h[0] - .2, h[1] - .13, h[2] + .2, h[3] + .28) for h in holes[:1]], .46, 1.05, .05, .035, tint=WHITE, age=.5)
            moulding(m, (-2.75, 2.75), "string", 4.2, .26, .12, tint=WHITE)
            for x in (-1.72, -.79, .79, 1.72):
                pilaster(m, x, 4.95, 6.95, .2, .1, tint=WHITE)
            moulding(m, (-1.95, 1.95), "sill", 4.78, .17, .2, tint=WHITE)
        x = s * 7.5          # the short return beside the arches
        with m.along((7.5, 5.4), (7.5, 4.4)) if s > 0 else m.along((-7.5, 4.4), (-7.5, 5.4)):
            m.quads("stucco", [[(0, 0, .5), (1., 0, .5), (1., 0, 7.75), (0, 0, 7.75)]], tint=PINK)


def _arches(m):
    """Five arches on round columns, a floor of marble behind them, a ceiling of blue boards, and the balcony on top."""
    look = dict(spring=2.5, pier=.62, deep=.5, on="tuscan", r=.215, tint=PINK, stone=WHITE, band=(.2, .05))
    with side(m, "front", 7.), m.at(-7.5, 0, .5):
        arcade(m, 15., 4.02 - .22, 5, **look)
        moulding(m, (0, 15.), "shelf", 3.62, .3, .22, tint=WHITE)
        wear.band(m, "streaks", 0, 15, 3.6, .8, .5, holes=[h for k in range(5) for h in wear.arch(1.5 + 3 * k, 0, 2.5, 3.72)])
    for s in (-1, 1):
        with m.along((7.48, 5.4), (7.48, 6.95), .5) if s > 0 else m.along((-7.48, 6.95), (-7.48, 5.4), .5):
            arcade(m, 1.55, 3.8, 1, **{**look, "pier": .5, "on": "pier", "deep": .45, "plain": True, "band": (.14, .04)})
            moulding(m, (0, 1.55), "shelf", 3.62, .3, .22, tint=WHITE)
    ceiling(m, (-7.4, 4.4, 7.4, 6.5), 4.28, .7, .06, "haint", trim=WHITE)
    box(m, "stone", (-7.8, 4.38, 4.3), (7.8, 7.24, DECK), .02, cut=1.3, tint=WHITE), floor(m, "terracotta", [(-7.5, 4.4), (7.5, 4.4), (7.5, 6.8), (-7.5, 6.8)], DECK + .006, cut=1.5)
    railing(m, [(7.55, 5.45), (7.55, 6.98), (-7.55, 6.98), (-7.55, 5.45)], .92, .24, 3.05, DECK)
    box(m, "stone", (-7.5, 4.4, -.6), (-5.02, 7.02, .488), .02, hide="bk", cut=1.2, tint=STONE), box(m, "stone", (5.02, 4.4, -.6), (7.5, 7.02, .488), .02, hide="bk", cut=1.2, tint=STONE)
    for s in (-1, 1):
        floor(m, "checker", [(min(s * 4.68, s * 7.5), 4.4), (max(s * 4.68, s * 7.5), 4.4), (max(s * 4.68, s * 7.5), 7.), (min(s * 4.68, s * 7.5), 7.)], .501, cut=1.)
    landing(m, 5., 4.4, 7.4, stuff="checker")
    for x in (-3., 3.):
        lamps.spanish_lantern(m, x, 5.5, 4.28, .75, 1.1, plain=True)


# the top ---------------------------------------------------------------------------------------------------------------------------------

def _parapet(m):
    """A low wall round the flat roof, with urns on its corners; over the middle a block with the arms of the Senate under a round gable."""
    pts = RING
    for a, b in zip(pts, pts[1:] + pts[:1]):
        long = math.dist(a, b)
        p, q = (-.34 if a[1] == 4.4 else 0), long + (.34 if b[1] == 4.4 else 0)          # the inner face runs on round the two hollow corners
        with m.along(a, b, EAVE - .05):
            m.quads("stucco", [[(0, 0, 0), (long, 0, 0), (long, 0, .85), (0, 0, .85)], [(q, .34, 0), (p, .34, 0), (p, .34, .85), (q, .34, .85)]], tint=WHITE)
            wear.band(m, "streaks", 0, long, .85, .8, .6)
    inner = [(-12.83, -6.83), (12.83, -6.83), (12.83, 5.23), (7.67, 5.23), (7.67, 4.23), (-7.67, 4.23), (-7.67, 5.23), (-12.83, 5.23)]
    coping(m, inner, EAVE + .8, .5, .11, "flat", True, 1.2, tint=WHITE)
    for k, (x, y) in enumerate(((-12.83, 5.23), (-7.67, 5.23), (7.67, 5.23), (12.83, 5.23), (-12.83, -6.83), (12.83, -6.83))):
        box(m, "stone", (x - .26, y - .26, EAVE - .05), (x + .26, y + .26, EAVE + .98), .02, hide="b", tint=WHITE)
        if k != 2:          # this one came down in the same storm as the ceiling
            urn(m, x, y, EAVE + .98, .95, "lidded", plain=k not in (1, ), tint=WHITE)
    for x0, y0, x1, y1 in ((-12.83, -6.83, 12.83, 4.23), (-12.83, 4.23, -7.67, 5.23), (7.67, 4.23, 12.83, 5.23)):
        floor(m, "concrete", box_of(x0, y0, x1, y1), EAVE, cut=2.2, tint="#dcd8cc")
    with side(m, "front", 4.52):
        h = 1.55
        box(m, "stucco", (-2.63, 0, EAVE), (2.63, .6, EAVE + h), .015, hide="blr", tint=PINK)
        for x in (-2.86, 2.86):
            box(m, "stone", (x - .24, -.07, EAVE), (x + .24, .67, EAVE + h), .015, hide="b", tint=WHITE)
        pediment(m, 6.2, 1.25, EAVE + h, .3, .34, "round", None, tint=WHITE)
        _behind_gable(m, h), gilt(m, "18", .36, -.62, EAVE + h + .62, 0, NAVY), gilt(m, "47", .36, .62, EAVE + h + .62, 0, NAVY)
        crests.arms(m, 0, EAVE + .2, -.02, 1.36, (("#e9b347", "sun"), ("#2b4f7f", "turtle")), "oval", motto=None, tilt=3)
        for x in (-1.75, 1.75):
            crests.relief(m, "palm", x, EAVE + .8, .95, tint=WHITE, soft=0)
        wear.band(m, "streaks", -2.6, 2.6, EAVE + h, 1.1, .6)


def _behind_gable(m, h):
    """The back of the round gable: a plain wall of the same curve."""
    s = np.linspace(-1, 1, 13)
    line = [(x * 3.44, EAVE + h + .12 + 1.49 * (1 - abs(x) ** 2.5)) for x in s]
    plate(m, "stucco", np.array([(-3.44, EAVE + h), (3.44, EAVE + h), *line[::-1]]), .375, y=.005, tint=WHITE)


def _chamber(m):
    """What stands over the chamber: walls with round windows, one of them boarded up, a low roof of sheets, and a sail of tarpaulin where the sky came down."""
    w, d, h, y = 4.4, 2.5, 1.75, -2.2
    ring = box_of(-w, y - d, w, y + d)
    for which, at, half in (("front", y + d, w), ("back", y - d, w), ("left", -w, d), ("right", w, d)):
        with side(m, which, at, 0 if half == w else y):
            m.quads("stucco", [[(-half, 0, EAVE), (half, 0, EAVE), (half, 0, EAVE + h), (-half, 0, EAVE + h)]], tint=WEST)
            wear.band(m, "streaks", -half, half, EAVE + h, 1., .7), wear.band(m, "splash", -half, half, EAVE, .5, .7)
            for x in (-2.8, 0, 2.8) if half == w else (0,):
                roundwindow(m, x, EAVE + .95, .5, room="dark", tint=WHITE, stuff="stone", cross=1, wide=.14)
    moulding(m, ring, "shelf", EAVE + h - .16, .18, .2, True, tint=WHITE)
    with m.at(0, y):
        slopes = hip(m, 2 * w, 2 * d, EAVE + h, 1.05, Style("seam", "#c3cdc4", plain=True, age=.7), over=.4)
    return slopes


# what goes on there ------------------------------------------------------------------------------------------------------------------------

def _session(m):
    """A dozen seats, no two sets alike, a table with a flag for a cloth, the President's umbrella, and two loudspeakers that hum."""
    seats = [("garden", "white"), ("shell", "#e6e1d3"), ("slats", "#6e3b2c"), ("shell", "#4b7f8a"), ("folding", "#8d8f8c"), ("garden", "#e9b347"), ("shell", "#c9473c"), ("slats", "white"), ("deck", "#cf6a54"), ("folding", "#4f5f6b")]
    for k, (kind, tint) in enumerate(seats):
        s, place = (-1, 1)[k % 2], k // 2
        x, y = s * (1.9 + .92 * place), 5.35 + .55 * (1 - math.cos(.28 * place))
        furniture_light.chair(m, x + m.rnd(-.08, .08), y, DECK + .006, s * (12 + 8 * place) + m.rnd(-8, 8), tint, kind, pad="#cf6a54" if kind in ("deck", "garden") else None)
    furniture_light.table(m, 0, 5.75, DECK + .006, 1.5, .7, .76, tint=NAVY), furniture_light.chair(m, .0, 5.0, DECK + .006, 4, "#4a2b1e", "garden", pad="#7a2230")
    with m.at(-.45, 5.8, DECK + .77):
        lathe(m, "gloss", [(0, 0), (.055, 0), (.07, .1), (.05, .2), (.055, .22), (.045, .22), (0, .05)], seg=10, tint="#e8e4da")
    box(m, "gloss", (.15, 5.6, DECK + .766), (.45, 5.85, DECK + .8), .004, tint="#efe9da")
    furniture.umbrella(m, .95, 5.35, DECK + .006, 1.35, 2.35, tints=("#cf6a54", "#f4ecd8"), lean=6)
    mic(m, 0, 6.35, DECK + .006, 0, 1.25)
    for s in (-1, 1):
        speaker(m, s * 6.9, 6.35, DECK + .006, 180 - s * 14, tint=IRON)


def _before(m):
    """The way in: a red carpet gone brick, lamps, pots, flags."""
    with side(m, "front", 7.24):
        tablet(m, "SENADO", .33, 4.06, 4.56, NAVY, .06)
    box(m, "canvas", (-.95, 4.75, .503), (.95, 7.42, .512), 0, hide="b", cut=.8, tint="#9c3a3a")
    for i in range(3):
        y, z = 7.4 + .35 * i, .5 - .166 * (i + 1) + .012
        m.quads("canvas", [[(-.95, y + .0, z), (.95, y + .0, z), (.95, y + .36, z), (-.95, y + .36, z)], [(.95, y - .052, z), (-.95, y - .052, z), (-.95, y - .052, z + .17), (.95, y - .052, z + .17)][::-1]], tint="#a9473f")
    for x in (-5.75, 5.75):
        lamps.lamp_post(m, x, 8., high=3.3, tint="#2f4a63")
    for x, kind in ((-6.6, "palmetto"), (6.6, "croton")):
        with m.at(x, 7.55):
            gardens.potted(m, kind, "concrete", .7, .55, WHITE)
    with side(m, "front", 4.4):
        things.plates(m, -1.5, 1.75, (("SENADO", "roman", .07, .08), ("SESIONES EN EL BALCON", "roman", .035, -.05)))
        for s in (-1, 1):
            lamps.coach_lantern(m, s * 1.42, 0, 2.75, .5, plain=True, age=.3)
    for s, kind in ((-1, "flag_sol"), (1, "flag_sol")):
        with side(m, "front", 5.4, s * 10.25):
            signs_more.flag(m, kind, 1.0, 0, -.02, 4.35, 2.1)
    for s in (-1, 1):          # clipped bushes in white tubs, as the gardener's brother sells them
        for x in (8.2, 12.3)[s > 0:]:          # one of them has died
            with m.at(s * x, 5.95):
                gardens.potted(m, "croton" if x > 9 else "fern", "barrel", .6, .5, WHITE, plain=True)


def _behind(m):
    """A spiral stair off a broken-up ferry to the upper door, the kitchen's crates, a tank, the water heater, three tired coolers."""
    with m.at(11.0, -7.74):
        steel.spiral(m, 4.55, .7, tint="#c9c6bb", rail="#c9c6bb", first=100, plain=True)
    with side(m, "back", -7.):
        box(m, "concrete", (-4.9, -.95, -.5), (-2.9, 0, .485), .02, tint="#b8b2a2"), box(m, "concrete", (-2.9, -.95, -.5), (-2.5, 0, .25), .02, tint="#b8b2a2")
        things.service(m, -3.9, .5)
        for x, z in ((-9.2, 1.4), (4.6, 1.3), (8.6, 5.2)):
            things.cooler(m, x, z, drop=.9)
        for x in (-12.2, .9, 9.2):
            things.downpipe(m, x)
        lathe(m, "gloss", [(0, 0), (.27, 0), (.3, .05), (.3, 1.35), (.25, 1.45), (0, 1.47)], -6., -.34, .1, 14, limit=40, tint="#e6e2d6")
    with m.at(7.5, 1.9, EAVE):
        rooftop.tank(m, "poly", .62, 1.25, .45, "#2f4a63")
    with m.at(-8.4, -3.6, EAVE):
        rooftop.packaged(m, 2., 1.2, 1.)
    rooftop.puddle(m, -7.6, .6, EAVE + .004, 2.6, 1.3), rooftop.puddle(m, 8.8, -3.9, EAVE + .004, 1.9, 1.1)
    things.bins(m, -11.6, -7.5, 2)


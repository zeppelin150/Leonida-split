"""The Parliament: a portico two floors high, a white roof, and a tower with four clocks that have never agreed on anything either.

The front was painted for the holiday. The money ended at the corners, so the sides and the back still wear last year's pink.
"""
import math

from parts import crests, gardens, jars, lamps, rooftop, signs_more, tops, wear
from parts.arched import Arched
from parts.doors import Door
from parts.machines import generator
from parts.mouldings import cornice, moulding
from parts.porch_more import ceiling, stoop
from parts.roofs_more import dome
from parts.stone import surround
from parts.windows import Window, cooler as boxed
from shop.solids import box, lathe

from . import sol_state_things as things
from .sol_state_shell import BOTTLE, PINK, WHITE, belt, box_of, corners, gabled, high, landing, low, plinth, portico, side, tablet, wall

OLD = "#dfa594"          # last year's pink
RING = box_of(-13., -7., 13., 4.4)
SHIELD = (("#e9b347", "sun"), ("#2b4f7f", "ship"), ("#cf6a54", "conch"), ("#a9d2df", "marlin"))


def draw(m):
    m.under = "spallbrick"
    _walls(m), _cheap_walls(m)
    plinth(m, RING)
    front = [((13., 4.4), (-13., 4.4))]
    belt(m, RING, 7.7, front)
    corners(m, (("front", 4.4, -13.), ("front", 4.4, 13.), ("back", -7., -13.), ("back", -7., 13.)), .5, 7.7)
    with m.at(0, -1.3):
        tops.limewashed(m, 26., 11.4, 8.62, 2.55, .58, 8, WHITE, .7)
    _portico(m), _tower(m), _roof(m), _before(m), _behind(m), _cables(m)


def _walls(m):
    """Nine windows over eight and a door to the square, five over five at the back, three at each end."""
    fine = dict(room="work")
    wings = (-11.1, -8.75, -6.4, -2.6, 2.6, 6.4, 8.75, 11.1)
    door = Arched(1.6, 3.1, kind="door", wall=("stucco", PINK), wide=.2, key=True, trim=WHITE, tint=BOTTLE, leaves=2, style="panel", rays=7, room="lobby", deep=.2)
    up = lambda x: high(room="dark" if x == 8.75 else "work", extra=_cooled if x == 8.75 else surround("shelf" if abs(x) > 5 else "point", .15, .05, WHITE, field=None), shut="r" if x == -11.1 else "", plain=abs(x) > 5)
    spots = [(x, 1.2, low(shutters="louvre" if abs(x) > 5 else None, plain=abs(x) > 5, **fine)) for x in wings] + [(0, .5, door)] + [(x, 4.95, up(x)) for x in (*wings[:3], -2.38, 0, 2.38, *wings[5:])]
    with side(m, "front", 4.4):
        wall(m, 13., .5, 7.75, spots, age=.1)


def _cheap_walls(m):
    """The ends and the back."""
    far = dict(plain=True, key=False, pitch=.2)
    for which, at in (("left", -13.), ("right", 13.)):
        with side(m, which, at, -1.3):
            row = [(x, 1.2, low(wall=OLD, shutters=None, **far)) for x in (-3.5, 0, 3.5)] + [(x, 4.95, high(hood=None, plain=True, pitch=.2, shut=m.pick(("", "", "lr")))) for x in (-3.5, 0, 3.5)]
            wall(m, 5.7, .5, 7.75, row, OLD, .6)
    with side(m, "back", -7.):
        row = [(x, 1.2, low(wall=OLD, shutters=None, **far)) for x in (-10.6, -7., 3.6, 7.2, 10.8)] + [(x, 4.95, high(hood=None, plain=True, pitch=.2, shut="lr" if x == 7.2 else "", shutters=None if x in (-7., -3.4, 3.6) else "louvre")) for x in (-10.6, -7., -3.4, 3.6, 7.2, 10.8)]
        wall(m, 13., .5, 7.75, row + [(-3.4, .5, _service()), (.1, 3.2, Window(1.3, 2.6, case="band", trim=WHITE, panes=(3, 3), room="lamp", plain=True))], OLD, .75)


def _service():
    return Door(1.0, 2.15, style="louvre", tint=BOTTLE, trim=WHITE, case="band", transom=.35, step=False, plain=True, room="work")


def _cooled(m, u):
    """The Speaker's own window: the prettiest one of the front, and a cooler sticks out of it."""
    surround("shelf", .15, .05, WHITE, field=None)(m, u), boxed(m, u)


def _portico(m):
    """Four columns two floors high, the arms of the state over them, a coffered sky of blue boards, chequered marble underfoot."""
    def arms(m):
        crests.arms(m, 0, .2, -.03, .92, SHIELD, motto="TARDE PERO SEGURO", tilt=3)
        for s in (-1, 1):
            crests.leaves(m, [(s * (.95 + .42 * k), .32 + .05 * k - .05 * k * k / 2.2) for k in range(5)], -.02, .2, .2, "#c9a24a", "#b3262b")
    out, near = portico(m, (-4., -1.5, 1.5, 4.), 6.45, 4.4, .5, 7.5, r=.39, h=.95, rise=1.65, field=arms)
    gabled(m, out, .2, near + .4, 8.64, 1.72)
    ceiling(m, (-3.7, 4.4, 3.7, 6.15), 7.52, .58, .07, "haint", trim=WHITE)
    landing(m, 5., 4.4, 7.4)
    with side(m, "front", 6.45 + .33):
        tablet(m, "PARLAMENTO", .33, 7.53, 8.06, "#1f4a3a")
    for s in (-1, 1):          # they lean against the wall until somebody opens the session
        with side(m, "front", 4.4):
            lamps.coach_lantern(m, s * 1.42, 0, 2.95, .55, age=.3)
    with side(m, "front", 4.4):
        things.plates(m, -1.46, 1.85, (("PARLAMENTO", "roman", .07, .1), ("DE LAS ISLAS DEL SOL", "roman", .045, .0), ("PASE POR DETRAS", "roman", .035, -.1)))
    lamps.spanish_lantern(m, 0, 5.4, 7.5, 1.2, 1.5, plain=True)
    for x in (-4.45, 4.45):
        with m.at(x, 6.95, .5):
            jars.citrus(m, kind="orange", high=1.75, wide=.85, pot="box", tint=WHITE, plain=True)


# the tower ------------------------------------------------------------------------------------------------------------------------------

def _tower(m):
    """A square box with a clock on every side, an open drum of eight posts over it with the bell, a green dome, a spike. White paint over pitch pine, and it peels."""
    with m.at(0, -1.3):
        _clocks(m), _lantern(m)


def _clocks(m):
    h, z0, z1 = 1.55, 10.3, 13.05
    hours = dict(front=(10, 9, False), back=(4, 40, True), left=(10, 21, False), right=(9, 52, False))
    for which, (hour, minute, lost) in hours.items():
        with side(m, which, dict(front=h, back=-h, left=-h, right=h)[which]):
            m.quads("gloss", [[(-h, 0, z0), (h, 0, z0), (h, 0, z1), (-h, 0, z1)]], tint=WHITE)
            for x in (-h + .17, h - .17):
                box(m, "gloss", (x - .17, -.05, z0), (x + .17, 0, z1), .01, hide="f", tint=WHITE)
            box(m, "gloss", (-h + .34, -.03, z0 + .9), (h - .34, 0, z0 + 1.0), .008, hide="f", tint=WHITE)
            things.clock(m, 0, 12.1, .76, hour, minute, lost=lost)
            wear.band(m, "streaks", -h, h, z1, 1.3, .7), wear.patches(m, "chips", -h + .4, h - .4, z0 + .3, z1, .3, holes=[(-.9, 11.2, .9, 13)])
    ring = box_of(-h, -h, h, h)
    moulding(m, ring, "shelf", z0 + .5, .16, .16, True, tint=WHITE), cornice(m, ring, z1 - .1, .34, .32, "dentils", True, tint=WHITE, age=.6)
    box(m, "seam", (-h - .2, -h - .2, z1 + .2), (h + .2, h + .2, z1 + .27), 0, tint="#c9cdc8")


def _lantern(m):
    z = 13.3
    lathe(m, "gloss", [(1.32, 0), (1.32, .26), (1.22, .3), (1.22, .36), (0, .36)], 0, 0, z, 8, 22.5, 22.5, tint=WHITE)
    for k in range(8):
        with m.at(0, 0, z + .3, turn=45 * k):
            x, y = 1.14 * math.sin(math.pi / 8), -1.14 * math.cos(math.pi / 8)
            lathe(m, "gloss", [(.11, 0), (.11, .08), (.085, .11), (.075, 1.3), (.11, 1.34), (.11, 1.42)], x, y, 0, 6, limit=40, tint=WHITE)
            box(m, "gloss", (-x + .06, y - .02, .06), (x - .06, y + .02, .12), 0, tint=WHITE), box(m, "gloss", (-x + .06, y - .02, .52), (x - .06, y + .02, .58), 0, tint=WHITE)
            for p in (-.2, 0, .2):
                box(m, "gloss", (p - .016, y - .014, .12), (p + .016, y + .014, .52), 0, hide="tb", tint=WHITE)
    lathe(m, "gloss", [(1.1, 0), (1.3, 0), (1.3, .2), (1.46, .28), (1.46, .36), (1.2, .4)], 0, 0, z + 1.72, 8, 22.5, 22.5, tint=WHITE)
    lathe(m, "gloss", [(0, 0), (1.12, 0)], 0, 0, z + 1.725, 8, 22.5, 22.5, tint="haint")
    lathe(m, "brass", [(0, .3), (.28, .03), (.33, 0), (.25, .1), (.2, .42), (.09, .5), (.06, .6), (0, .62)], 0, 0, z + .95, 12, tint="#7d6a3e")
    with m.at(0, 0, z + 2.1):
        dome(m, 1.24, "half", "#5d9c80", ribs=8, seg=16, knob=None)
    with m.at(0, 0, z + 3.3):
        lathe(m, "gloss", [(.3, -.1), (.26, .1), (.14, .22), (.1, .5), (.16, .62), (.1, .74), (.03, .9), (.02, 1.75), (0, 1.76)], seg=10, limit=45, tint="#5d9c80")
        box(m, "brass", (-.34, -.012, 1.05), (.34, .012, 1.09), 0, tint="gold"), lathe(m, "brass", [(0, -.09), (.08, -.04), (.08, .04), (0, .09)], .38, 0, 1.07, 8, tint="gold")
    lamps.bulb(m, 0, 0, z + 1.72, .09, .2)


# what stands about -------------------------------------------------------------------------------------------------------------------------

def _roof(m):
    """A hatch left open by the man who winds the clocks, a rod against lightning, two vents, and what the gulls think of it all."""
    with m.at(7.5, -2.6, 10.4):
        rooftop.hatch(m, slope=24, ajar=50, on="seam")
    for x, y in ((-7.6, -3.8), (-9.4, -3.4)):
        with m.at(x, y, 9.75):
            lathe(m, "seam", [(.16, -.2), (.16, .5), (.3, .5), (.05, .72), (0, .72)], seg=10, limit=40, tint="#cfd2cb")


def _before(m):
    """Before the house: two boxes for sentries, two ships' guns, flags, lamps, royal palms."""
    things.sentry_box(m, -6.35, 5.55, left=lambda m: lathe(m, "plastic", [(0, .14), (.1, .14), (.1, .5), (.09, .52), (0, .52)], .2, .05, 0, 10, tint="#3f6f9a"))
    things.sentry_box(m, 6.35, 5.55)
    things.small_gun(m, -5.95, 7.3, 8), things.small_gun(m, 5.95, 7.3, -6, cup=True)
    things.avenue(m, ((-9.95, 5.9, 1.02), (9.95, 5.9, 1.1)))
    with side(m, "front", 4.4):
        for x, kind in ((-7.6, "flag_sol"), (7.6, "flag_sol")):
            signs_more.flag(m, kind, 1.0, x, 0, 4.55, 2.1)
        for x in (-11.1, -8.75, -6.4, 6.4, 11.1):          # the Speaker's office said it had no pins
            crests.fan(m, x, 4.79, .6, ("#2b3f63", "#f1ead9", "#cf6a54"), 0)


def _behind(m):
    """Behind: the door where deputies really go in, coolers, bins, the generator, chairs for those who smoke."""
    with side(m, "back", -7.):
        stoop(m, -3.4, -.19, .5, wide=1.5, deep=.95, tint=None)
        things.service(m, -3.4, .5)
        for x, z in ((-8.8, 3.35), (5.4, 1.3), (9., 5.1)):
            things.cooler(m, x, z, drop=.9)
        for x in (-12.2, 1.5, 12.2):
            things.downpipe(m, x)
        _slogan(m, 7.0, 4.28)
        with m.at(1.7, -.0, 0):
            gardens.weeds(m, 4., .3, plain=True)
    generator(m, 9.3, -7.62, 0, 180, w=2.2, d=.8, h=1.3, stack=0.)
    things.bins(m, -11.9, -7.75, 3), things.smokers(m, -1.9, -7.65, 170)


def _slogan(m, x, z):
    """What somebody wrote behind the house one night, and how far the pink went that was sent to cover it."""
    signs_more.painted(m, "MENOS DISCURSOS", x, z, .46, "block", "#2b3f63", left=.9)
    for a, b, lo, hi, tint in ((-1.95, -.55, -.36, .33, PINK), (-.7, -.28, -.3, .4, "#eda79d")):
        m.quads("stucco", [[(x + a, -.009 - .002 * (a > -.8), z + lo), (x + b, -.009 - .002 * (a > -.8), z + lo + .03), (x + b - .05, -.009 - .002 * (a > -.8), z + hi), (x + a + .04, -.009 - .002 * (a > -.8), z + hi - .04)]], tint=tint)


def _cables(m):
    """One wire for the lamps on the front, stapled along the finest moulding of the house."""
    with side(m, "front", 4.4):
        things.wires(m, [(12.3, -.075, 1.1), (12.3, -.075, 7.62), (5.2, -.075, 7.62)]), things.wires(m, [(-5.2, -.075, 7.62), (-10.2, -.075, 7.62), (-10.2, -.03, 4.9)])
        lamps.floodlight(m, 5.6, 0, 7.45, turn=-25, age=.4), lamps.floodlight(m, -5.6, 0, 7.45, turn=25, age=.4)

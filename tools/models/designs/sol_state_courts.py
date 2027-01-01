"""The Law Courts: two towers with pyramids for hats, a plain temple front between them with a wide gap in the middle, and Justice on the point of its gable.

The stern one of the three sisters. One pan of Justice's scales fell into a lawyer's car in 1998 and nobody has gone up since; a fig grows out of the left tower; the
files of the last forty years are on their way to somewhere drier, on a sack truck that has stood in the portico since spring.
"""
from parts import crests, furniture_light, lamps, plants, rooftop, signs_more, street, wear
from parts.doors import Door
from parts.fountains import finial
from parts.machines import sack_truck
from parts.mouldings import cornice, moulding
from parts.porch_more import ceiling
from parts.roofs import Style, hip
from parts.smart import roundwindow
from parts.steel_more import roller
from parts.stone import Louvre, quoins, rustic, surround
from parts.windows import Window
from shop.solids import box, lathe

from . import sol_state_things as things
from .sol_state_justice import justice
from .sol_state_shell import PINK, STONE, WHITE, belt, box_of, corners, gabled, high, landing, low, plinth, portico, side, tablet, wall

BLOOD, GREEN, OLD, LEAD = "#6b2a26", "#5d7f6c", "#e2a99c", "#b4c2b6"
RING = [(-13., -7.), (13., -7.), (13., 5.3), (9.2, 5.3), (9.2, 4.4), (-9.2, 4.4), (-9.2, 5.3), (-13., 5.3)]
TOWER = 10.15


def draw(m):
    m.under = "spallbrick"
    _front(m), _ends(m), _back(m)
    plinth(m, RING)
    belt(m, [(9.2, 4.4), (-9.2, 4.4)], 7.7, [((9.2, 4.4), (-9.2, 4.4))], closed=False)
    belt(m, [(-13., 1.55), (-13., -7.), (13., -7.), (13., 1.55)], 7.7, closed=False)
    corners(m, (("back", -7., -13.), ("back", -7., 13.)), .5, 7.7)
    _roofs(m), _towers(m), _temple(m), _before(m), _behind(m)


def _front(m):
    """Blocks of stone below, pink above; a door of oiled wood under a gable of its own and three round windows over it."""
    door = Door(1.6, 2.6, double=True, style="panel", tint=BLOOD, trim=WHITE, case="none", step=False, room="lobby", extra=surround("point", .24, .09, WHITE, sill=False, field="shell"), deep=.2)
    wings = (-8.1, -6.1, 6.1, 8.1)
    spots = [(0, .5, door)] + [(x, 1.2, low(GREEN, shutters=None, room="office", w=1.05, plain=abs(x) > 7)) for x in (*wings, -2.5, 2.5)]
    spots += [(x, 4.95, high(GREEN, "round" if abs(x) < 7 else "point", plain=abs(x) > 7, room="work", shut="l" if x == 8.1 else "", shutters="louvre" if abs(x) < 7 else None)) for x in wings]
    with side(m, "front", 4.4):
        holes = wall(m, 9.2, .5, 7.75, spots, age=.35)
        rim = [(a - .2, b - .14, c + .2, d + .26) for a, b, c, d in holes[:7]]
        rim[0] = (-1.35, .5, 1.35, 4.2)
        for a, b in ((-9.2, -5.25), (5.25, 9.2), (-4.55, 4.55)):
            rustic(m, a, b, .5, 4.2, rim, .46, 1.05, .05, .035, tint=WHITE, age=.5)
        moulding(m, (-9.2, 9.2), "string", 4.2, .24, .12, tint=WHITE)
        for x in (-2.6, 0, 2.6):
            roundwindow(m, x, 5.85, .62, room="dark", tint=WHITE, stuff="stone", cross=2, wide=.17, out=.12)


def _ends(m):
    far = dict(plain=True, key=False, pitch=.215)
    for which, at, tint, age in (("left", -13., PINK, .4), ("right", 13., OLD, .8)):
        with side(m, which, at, -2.75):
            s = 1 if which == "left" else -1          # in this frame the back lies to the right on the left end, and to the left on the right one
            row = [(s * x, 1.2, low(GREEN, tint, **far)) for x in (.1, 2.9)] + [(s * x, 4.95, high(GREEN, None, plain=True, pitch=.215, shut="lr" if x > 1 and s < 0 else "")) for x in (.1, 2.9)]
            wall(m, 4.25, .5, 7.75, row, tint, age)
            for z, h in ((1.2, 2.2), (4.95, 1.8)):
                _bricked(m, s * -2.75, z, 1.05, h, OLD if s > 0 else "#d9a08f")


def _bricked(m, x, z, w, h, tint):
    """A window that was walled up when they counted windows for the tax, or judges for the salaries: the sill and the frame are still there."""
    wear.band(m, "streaks", x - w / 2, x + w / 2, z - .16, .9, .6)
    m.quads("stucco", [[(x - w / 2, -.006, z), (x + w / 2, -.006, z), (x + w / 2, -.006, z + h), (x - w / 2, -.006, z + h)]], tint=tint)
    for lo, hi in (((x - w / 2 - .13, -.045, z), (x - w / 2, 0, z + h)), ((x + w / 2, -.045, z), (x + w / 2 + .13, 0, z + h)), ((x - w / 2 - .13, -.05, z + h), (x + w / 2 + .13, 0, z + h + .13)), ((x - w / 2 - .18, -.11, z - .12), (x + w / 2 + .18, 0, z))):
        box(m, "stucco", lo, hi, .006, hide="f", tint=WHITE)
    wear.patches(m, "spall", x - w / 2, x + w / 2, z, z + h, .5, -.007, big=.8)


def barred(w=.9, h=.62):
    """A cell's window: high up, small, and behind bars as thick as a thumb."""
    def iron(m, u):
        for k in range(6):
            box(m, "iron", (-w / 2 + .07 + k * (w - .14) / 5 - .013, -.05, -.02), (-w / 2 + .07 + k * (w - .14) / 5 + .013, -.024, h + .02), 0, hide="f", tint="#3a3532")
        for z in (.1, h - .1):
            box(m, "iron", (-w / 2 - .05, -.058, z - .018), (w / 2 + .05, .0, z + .018), 0, tint="#3a3532")
        wear.stain(m, "rustrun", 0, -.12, .5, 1., .6)
    return Window(w, h, case="band", trim=WHITE, panes=(1, 1), style="fixed", room="dark", plain=True, extra=iron, age=.9)


def _back(m):
    """Cells in a row, the gate the van backs up to, and above them the clerks."""
    clerk = Door(1., 2.15, style="panel", tint=GREEN, trim=WHITE, case="band", step=False, plain=True, room="office", transom=.3)
    with side(m, "back", -7.):
        row = [(x, 2.7, barred()) for x in (-11.6, -10.0, -8.4, -6.8, -5.2)] + [(-1.9, .5, clerk), (1.0, 1.2, low(GREEN, OLD, plain=True, key=False, shutters=None))]
        row += [(x, 4.95, high(GREEN, None, plain=True, pitch=.215)) for x in (-10.8, -7.6, -4.4, -1.2, 2.2, 6.4, 10.6)]
        wall(m, 13., .5, 7.75, row, OLD, .85)
        roller(m, 7.4, .02, 3.3, 3.35, -.06, 0., "#7c8a80", age=.9, plain=True)


# on top ----------------------------------------------------------------------------------------------------------------------------------

def _roofs(m):
    with m.at(0, -1.3):
        slopes = hip(m, 26., 11.4, 8.66, 2.2, Style("seam", LEAD, plain=True, age=.75, cap=LEAD), over=.5)
    for x, name, look in ((-3.4, "vent", {}), (4.6, "vent", {})):
        rooftop.stand(m, slopes[2], name, x, 2.2, "seam", **look)
    rooftop.stand(m, slopes[2], "patch", 1., 1.5, "seam")


def _towers(m):
    """Two of them, standing a pace forward: a window under a hood, a clock that was never bought, a louvre where there might have been a bell."""
    for s in (-1, 1):
        x0, x1 = (9.2, 13.) if s > 0 else (-13., -9.2)
        ring, half = box_of(x0, 1.5, x1, 5.3), 1.9
        for which, at, mid, tint in (("front", 5.3, (x0 + x1) / 2, PINK), ("left", x0, 3.4, PINK if s < 0 else OLD), ("right", x1, 3.4, OLD if s > 0 else PINK), ("back", 1.5, (x0 + x1) / 2, OLD)):
            outer = (which == "left") == (s < 0)
            with side(m, which, at, mid):
                _tower_wall(m, which, outer, half, s, tint)
        for which, at, x in (("front", 5.3, x0), ("front", 5.3, x1)):
            with side(m, which, at):
                quoins(m, -x, .5, TOWER - .1, 1 if x == x1 else -1, .74, .46, .42, .06, tint=WHITE, plain=abs(x) < 10, age=.7)
        moulding(m, ring, "string", 7.9, .26, .12, True, tint=WHITE)
        cornice(m, ring, TOWER - .1, .4, .4, None, True, tint=WHITE, age=.5)
        with m.at((x0 + x1) / 2, 3.4):
            hip(m, 3.8, 3.8, TOWER + .3, 1.95, Style("seam", LEAD, plain=True, age=.6, cap=LEAD), over=.34)
            finial(m, 0, 0, TOWER + 2.22, .42, "ball", tint=WHITE)


def _tower_wall(m, which, outer, half, s, tint):
    bell = Louvre(1.0, 1.35, GREEN, extra=surround("plain", .15, .05, WHITE), pitch=.11)
    if which == "back" or not outer and which != "front":
        m.quads("stucco", [[(-half, 0, .5 if which != "back" else 7.5), (half, 0, .5 if which != "back" else 7.5), (half, 0, TOWER), (-half, 0, TOWER)]], tint=tint)
        wear.band(m, "streaks", -half, half, TOWER - .1, 1.6, .7)
        return
    slit = low(GREEN, tint, w=.9, h=2.2, shutters=None, room="dark", plain=which != "front")
    spots = [(0, 1.2, slit), (0, 4.95, high(GREEN, "shelf" if which == "front" else None, plain=which != "front", shutters=None if which == "front" else "louvre", pitch=.215)), (0, 8.42, bell)]
    holes = wall(m, half, .5, TOWER, spots, tint, .5)
    if which == "front":
        h = holes[0]
        rustic(m, -half + .76, half - .76, .5, 4.2, [(h[0] - .2, h[1] - .14, h[2] + .2, h[3] + .26)], .46, .9, .05, .035, tint=WHITE, age=.5)
        moulding(m, (-half, half), "string", 4.2, .24, .12, tint=WHITE)


def _temple(m):
    """Four round columns without any ornament, two and two, so that the middle stays open; a bare gable with one round eye."""
    def eye(m):
        roundwindow(m, 0, .78, .4, -.03, "dark", WHITE, "stone", cross=1, wide=.15, out=.1)
        for s in (-1, 1):
            crests.leaves(m, [(s * (.72 + .36 * k), .3 - .02 * k) for k in range(6)], -.01, .18, .18, WHITE, None)
    out, near = portico(m, (-4.3, -3.15, 3.15, 4.3), 6.45, 4.4, .5, 7.5, "tuscan", r=.42, h=.95, rise=1.9, flutes=0, field=eye)
    gabled(m, out, .2, near + .4, 8.64, 1.98, tint="#e9e7dc")
    ceiling(m, (-4., 4.4, 4., 6.1), 7.52, .58, .07, "haint", trim=WHITE)
    landing(m, 5., 4.4, 7.4, stuff="paving")
    with side(m, "front", 6.45 + .42 * .84):
        tablet(m, "PALACIO DE JUSTICIA", .31, 7.53, 8.06, "#6b2a26")
    box(m, "stone", (-.5, 6.1, 10.1), (.5, 7.05, 10.78), .03, hide="b", tint=WHITE), box(m, "stone", (-.56, 6.04, 10.78), (.56, 7.11, 10.88), .02, tint=WHITE)
    with m.at(0, 6.5, 10.88, size=1.3):
        justice(m)


# round it --------------------------------------------------------------------------------------------------------------------------------------

def _before(m):
    """Benches for those who wait, a rope for those who push in, the day's hearings in two cases, forty years of files on a sack truck."""
    for x in (-4.1, 4.1):
        furniture_light.bench(m, x * .62, 4.98, .5, 1.9, 0, BLOOD)
    street.queue_rope(m, ((-1.35, 7.0, .5), (-1.3, 5.9, .5), (-1.35, 4.95, .5)))
    sack_truck(m, 3.75, 5.3, .5, 205, "#3f6f9a", 14, ("#b98f5e", "#a98353", "#c19a68", "#b98f5e"))
    for x, y, t in ((3.05, 5.55, 20), (3.1, 5.05, 80), (2.72, 5.35, -12)):
        with m.at(x + 1.5, y, .5, turn=t):
            box(m, "ply", (-.22, -.17, 0), (.22, .17, .3), .01, tint="#e9cfa6"), box(m, "smooth", (-.17, -.13, .26), (.17, .13, .335), .004, tint="#efe9da")
    with side(m, "front", 4.4):
        for s in (-1, 1):
            street.poster_case(m, "notice", s * 1.72, -.06, 1.25, .5, .8, roof=False, lit=False)
            lamps.globe(m, s * 1.62, -.05, 3.05, .16, .34)
    for x in (-6.9, 6.9):          # two lamps of iron on stone blocks
        box(m, "stone", (x - .42, 5.7, -.3), (x + .42, 6.54, .62), .03, hide="b", tint=STONE)
        lamps.lamp_post(m, x, 6.12, .62, high=3.1, tint="#22302a")
    with side(m, "front", 5.3, -11.1):
        signs_more.flag(m, "flag_sol", 1.05, 0, -.03, 4.5, 2.2)
    things.avenue(m, ((8.35, 6.0, .92),))
    with m.at(-12.72, 5.35, TOWER + .2):          # a seed in the gutter of the tower, twenty years ago
        plants.bush(m, "buttonwood", 1.15, .95, .8, wild=.9, plain=True)
    for x, y, turn in ((11.9, 5.95, 90), (10.3, 5.95, 90)):
        furniture_light.bench(m, x, y, 0, 1.3, 0, "white", back=False)


def _behind(m):
    """The van's yard: bollards, a yellow box on the ground, a camera; bins for shredded paper; coolers for the clerks."""
    with side(m, "back", -7.):
        for x in (5.45, 9.35):
            lathe(m, "concrete", [(.13, -.3), (.13, .85), (.1, .93), (0, .95)], x, -.45, 0, 10, tint="#d8b13a")
        street.camera(m, 5.4, 0, 3.9, "box", turn=-30), lamps.floodlight(m, 9.5, 0, 3.9, turn=15, age=.7)
        box(m, "concrete", (-2.9, -.95, -.5), (-.9, 0, .485), .02, tint="#b8b2a2"), box(m, "concrete", (-.9, -.95, -.5), (-.5, 0, .25), .02, tint="#b8b2a2")
        things.service(m, -1.9, .5)
        signs_more.painted(m, "TRASLADOS", 7.4, 4.34, .32, "block", "#7a3a32", left=.78)
        for x, z in ((3.3, 1.35), (4.3, 5.3), (-9.2, 4.2)):
            things.cooler(m, x, z, drop=.8)
        for x in (-12.2, -3.4, 12.2):
            things.downpipe(m, x)
        _ramp(m, 7.4, 1.72)
    things.bins(m, 1.9, -7.55, 3), things.smokers(m, -4.6, -7.6, 184)


def _ramp(m, x, half):
    """A slope of concrete up to the sill of the gate, black with tyres: the van comes in backwards."""
    far, top = -1.0, .49
    m.quads("concrete", [[(x - half, far, .01), (x + half, far, .01), (x + half, -.1, top), (x - half, -.1, top)],
                         [(x - half, -.1, -.3), (x - half, far, -.3), (x - half, far, .01), (x - half, -.1, top)], [(x + half, far, -.3), (x + half, -.1, -.3), (x + half, -.1, top), (x + half, far, .01)]], tint="#aaa596")

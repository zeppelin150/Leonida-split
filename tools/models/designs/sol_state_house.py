"""Government House: the governor lives in it, or at least his furniture does. A house on a terrace above the town, four columns two floors high, a wing of verandas to
the west where people sit, and to the east a glass house that the sea wind takes apart pane by pane.

The storm of 1979 broke the last column. What was put in its place came by barge from a cinema, and has no flutes.
"""
import math

import numpy as np

from parts import crests, gardens, lamps, porch, stone, street, tops, wear
from parts.arched import Arched
from parts.fountains import wallfountain
from parts.mouldings import moulding
from parts.porch_more import ceiling
from parts.roofs import Style, hip
from parts.stone import surround
from parts.windows import Window, cooler as boxed
from shop.solids import beam, box, floor

from . import sol_state_things as things
from .sol_state_shell import PINK, STONE, WHITE, belt, box_of, corners, gabled, high, low, portico, railing, side, tablet, wall

T = 2.2          # the top of the terrace
OLD, SHADE, LEAD = "#e2a99c", "#2f6f62", "#b9c6bc"
MAIN = box_of(-10.5, -11., 10.5, 5.)
GLASS = [(18.3, T + .55), (18.3, 4.75), (18.1, 5.3), (17.4, 5.85), (15.9, 6.35), (13.5, 6.7), (10.52, 6.9)]          # the glass house, as one sees it from the end


def house(m):
    m.under = "spallbrick"
    _terrace(m), _stairs(m), _main(m), _cheap_walls(m), _portico(m), _wing(m), _veranda(m), _glasshouse(m)


# the ground it stands on ------------------------------------------------------------------------------------------------------------

def _terrace(m):
    """Walls of cut stone with flat buttresses, a paved top, balusters along the front, and a low wall where nobody is looking."""
    ring = [(-20., -12.), (20., -12.), (20., 8.6), (-20., 8.6)]
    for k, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        long = math.dist(a, b)
        with m.along(a, b):
            m.still = True
            m.quads("ashlar", [[(0, 0, -2.5), (long, 0, -2.5), (long, 0, T - .1), (0, 0, T - .1)]], tint="#dcd1ba")
            m.still = False
            wear.band(m, "streaks", 0, long, T - .12, 1.5, .8), wear.band(m, "splash", 0, long, 0, .6, .8)
            n = round(long / 4)
            for x in np.linspace(.35, long - .35, n + 1):
                if k != 2 or abs(x - long / 2) > 7.8:
                    box(m, "stone", (x - .35, -.16, -.6), (x + .35, 0, T - .16), .02, hide="fb", cut=1.2, tint=STONE)
            if not k:          # the way into the cellars, for those who don't ring at the front
                _cellar(m, 25.9)
            if k != 2:          # a wall one can sit on
                box(m, "stone", ((0, .36, 0, .5)[k], 0, T), (long - (.5 if k == 1 else .36), .34, T + .42), .02, hide="b", cut=1.6, tint=STONE)
    moulding(m, ring, "string", T - .16, .18, .2, True, tint=STONE)
    _paving(m)


def _paving(m):
    """What one walks on up there, and the balusters that keep one from walking further."""
    for x0, y0, x1, y1, stuff in ((-20, 5, 20, 8.6, "paving"), (-20, 2.5, -10.5, 5, "checker"), (-20, -12, -17, 2.5, "paving"), (-17, -12, 20, -11, "paving"), (10.5, -11, 20, -5, "paving"), (10.5, -5, 20, 5, "checker"), (-17, -11, -10.5, -9, "paving")):
        floor(m, stuff, box_of(x0, y0, x1, y1), T + .004, cut=2.)
    for s in (-1, 1):
        path = [(s * 19.8, 8.42), (s * 3.0, 8.42)]
        railing(m, path[::s], .95, .295, 4.2, T)


def _cellar(m, x):
    """Doors in the wall of the terrace at the back, a lamp, a pipe that always drips, and the barrel under it."""
    street.cellar_doors(m, x, 0, 0, 1.5, 1.62, "#6b2a26", STONE)
    lamps.bulkhead(m, x - 1.25, -.02, 1.55, age=.6, plain=True)
    wear.stain(m, "moss", x + 1.35, .05, .8, .9, .8)
    things.downpipe(m, x + 1.35, 1.95, .85)
    things.barrel(m, x + 1.35, -.36)


def _stairs(m):
    """Two flights that part before the door and come down left and right, and a stone head that has spat water between them since there was pressure."""
    box(m, "stone", (-2.6, 8.55, -.6), (2.6, 10.8, T), .02, hide="b", cut=1.3, tint=STONE), floor(m, "checker", box_of(-2.575, 8.6, 2.575, 10.5), T + .006, cut=1.)          # as far as the stone is level
    stone.balustrade(m, [(2.62, 10.58), (-2.62, 10.58)], .95, .24, 2.7, z=T, tint=WHITE)
    for s in (-1, 1):
        for i in range(9):
            a, b, top = 2.6 + .55 * i, 2.6 + .55 * (i + 1) + .03, T - .24 * (i + 1) + .012
            box(m, "stone", (min(s * a, s * b), 8.56, -.6), (max(s * a, s * b), 10.62, top), .016, hide="b", cut=1.1, tint=STONE, vary=.05)
        foot, head = (s * 7.62, 10.68, .05), (s * 2.95, 10.68, T - .04)
        beam(m, "stone", foot, head, .34, .2, (0, 0, 1), .02, 1.4, tint=STONE)
        railing(m, [(s * 2.98, 10.68, T - .02), (s * 7.5, 10.68, .22)][::s], .88, .27, 4.9)
        box(m, "stone", (s * 2.98 - .23, 10.45, T + .86), (s * 2.98 + .23, 10.91, T + 1.02), .02, tint=WHITE)          # where the rail of the flight runs into its first pier
        with side(m, "front", 10.82):
            q = np.array([[(a, 0, -.6), (b, 0, -.6), (b, 0, d), (a, 0, c)][::s] for a, b, c, d in ((-s * 7.6, -s * 2.95, .06, T - .05), (-s * 2.95, -s * 2.6, T - .05, T - .05))])
            m.quads("stucco", q, tint=PINK)          # its top runs along the middle of the beam
            _under_stairs(m, -s)
        with side(m, "front", 10.53):          # the same wall from behind: one looks between the steps and the rail
            m.quads("stone", q[:, ::-1], tint=STONE)
        box(m, "stone", (s * 2.9 - .32, 10.44, T - .16), (s * 2.9 + .32, 10.93, T - .016), .012, tint=STONE)
        box(m, "stone", (s * 7.95 - .3, 10.38, -.5), (s * 7.95 + .3, 10.98, 1.25), .025, hide="b", tint=STONE)
    with side(m, "front", 10.8):
        box(m, "stucco", (-2.58, -.02, .0), (2.58, 0, T - .2), 0, hide="f", tint=PINK)
        wallfountain(m, 0, .02, 1.25, 1.95)
        wear.band(m, "streaks", -2.5, 2.5, T - .2, 1.3, .8)


def _under_stairs(m, s):
    """The wall under one flight, in its own frame: a frame of stone as high as the steps leave room for; in one a door to where the gardener keeps his things, over the
    other a creeping fig that he has given up cutting."""
    top = lambda x: T - .05 - (abs(x) - 2.6) * .42 - .3
    a, b = (2.95, 6.5) if s < 0 else (4.55, 6.5)
    line = [(a, .28), (b, .28), (b, top(b)), (a, top(a)), (a, .28)]
    for k, (p, q) in enumerate(zip(line, line[1:])):
        y = -.014 - .004 * (k % 2)
        beam(m, "stone", (s * p[0], y, p[1]), (s * q[0], y, q[1]), .09, .05, (0, 1, 0), .008, 9., tint=STONE)
    box(m, "stone", (s * 2.6 - .13, -.05, -.3), (s * 2.6 + .13, .05, T - .2), .012, hide="fbt", tint=STONE)
    if s > 0:
        street.cellar_doors(m, 3.6, 0, 0, .95, 1.12, "#1f4a3a", STONE, ramp=False)
    else:
        with m.at(-7.4, -.03, 0):
            gardens.fig(m, 3.4, .62, .8)


# the house -------------------------------------------------------------------------------------------------------------------------------------------

def _main(m):
    """Two floors under a white stepped roof; five windows across the front, tall ones below."""
    door = Arched(1.8, 3.0, kind="door", wall=("stucco", PINK), wide=.22, key=True, trim=WHITE, tint="#7a2f26", leaves=2, rays=9, room="lobby", deep=.2)
    tall = lambda x: Arched(1.25 if abs(x) > 5 else 1.08, 2.9, kind="french", wall=("stucco", PINK), wide=.16, key=True, trim=WHITE, shutters="louvre", shade=SHADE, pitch=.085, room="lamp" if x < 0 else "papered")
    up = lambda x: high(SHADE, "point" if x else "round", room="dark" if x == 3.65 else "lamp", w=1.15, h=1.95, **(dict(extra=_cooled) if x == 8. else {}))
    with side(m, "front", 5.):
        spots = [(x, T + .02, tall(x)) for x in (-8., -3.65, 3.65, 8.)] + [(0, T, door)] + [(x, 6.95, up(x)) for x in (-8., -3.65, 0, 3.65, 8.)]
        wall(m, 10.5, T, 10.75, spots, age=.25)
        for a, b in ((-10.5, -5.95), (-4.85, 4.85), (5.95, 10.5)):
            moulding(m, (a, b), "string", 6.1, .22, .1, tint=WHITE)
    belt(m, MAIN, 10.7, [((10.5, 5.), (-10.5, 5.))])
    _skirting(m)
    corners(m, (("front", 5., -10.5), ("front", 5., 10.5)), T, 10.7), corners(m, (("back", -11., -10.5), ("back", -11., 10.5)), T, 10.7, True)
    with m.at(0, -3.):
        tops.limewashed(m, 21., 16., 11.62, 3.3, .58, 12, WHITE, .7)


def _cheap_walls(m):
    """The ends and the back of the same house."""
    far = dict(plain=True, key=False, pitch=.1)
    with side(m, "right", 10.5, -3.):
        row = [(x, 6.98, high(SHADE, None, plain=True, pitch=.1, shut="lr" if x == 2.2 else "")) for x in (-6., -2., 2.2, 6.2)] + [(-6.1, 2.95, low(SHADE, **far))]
        wall(m, 8., T, 10.75, row + [(2.2, T, Arched(1.6, 2.7, kind="french", wall=("stucco", PINK), wide=.15, trim=WHITE, room="lobby", plain=True))], PINK, .6)
    with side(m, "left", -10.5, -3.):
        wall(m, 8., T, 10.75, [], OLD, .6)
    with side(m, "back", -11.):
        xs = (-8.6, -5.2, 1.6, 5., 8.4)
        row = [(x, 2.95, low(SHADE, OLD, **{**far, "shutters": None if x > 4 else "louvre"})) for x in xs] + [(x, 6.95, high(SHADE, None, plain=True, pitch=.1, shut="l" if x == 5. else "")) for x in xs]
        stairs = Arched(1.7, 4.4, kind="light", wall=("stucco", OLD), case="band", trim=WHITE, panes=(4, 6), rays=5, room="lobby", plain=True)
        wall(m, 10.5, T, 10.75, row + [(-1.8, 4.6, stairs)], OLD, .8)


def _cooled(m, u):
    """The ballroom's prettiest window, and the governor's own cooler in it."""
    surround("point", .15, .05, WHITE, field="shell")(m, u), boxed(m, u)


def _skirting(m):
    """A band of stone along the foot of the walls, broken at the doors."""
    with side(m, "front", 5.):
        for a, b in ((-10.4, -8.95), (-7.05, -4.6), (-2.7, -1.25), (1.25, 2.7), (4.6, 7.05), (8.95, 10.4)):
            box(m, "stone", (a, -.07, T), (b, 0, T + .36), .015, hide="fb", cut=1.2, tint=STONE)
    for which, at, half, mid in (("back", -11., 10.4, 0), ("right", 10.5, 5.9, -5.)):
        with side(m, which, at, mid):
            box(m, "stone", (-half + .1, -.07, T), (half if which == "back" else .2, 0, T + .36), .015, hide="fb", cut=1.4, tint=STONE)


def _portico(m):
    """Four columns, one of them not like the others, a balcony for waving between them, and the arms of the islands in the gable."""
    def arms(m):
        crests.arms(m, 0, .24, -.03, 1.15, (("#e9b347", "sun"), ("#2b4f7f", "ship"), ("#cf6a54", "conch"), ("#a9d2df", "turtle")), motto="TODO LLEGA", tilt=2)
        for s in (-1, 1):
            crests.leaves(m, [(s * (1.2 + .5 * k), .36 + .05 * k - .03 * k * k) for k in range(6)], -.02, .25, .24, WHITE, None)
    out, near = portico(m, (-5.4, -1.9, 1.9, 5.4), 7.6, 5., T, 10.45, "leafy", r=.52, h=1.17, rise=2.05, flutes=18, field=arms, tints={0: "#e3dccb"})
    gabled(m, out, -.6, near + .44, 11.64, 2.14)
    ceiling(m, (-5., 5., 5., 7.1), 10.47, .6, .07, "haint", trim=WHITE)
    with side(m, "front", 5.):
        stone.balcony(m, 3.0, 1.15, 6.6, "iron", 3, tint=WHITE)
    with side(m, "front", 7.6 + .45):
        tablet(m, "CASA DE GOBIERNO", .42, 10.49, 11.13, "#1f4a3a", .11)


# the wing with the verandas -------------------------------------------------------------------------------------------------------------------------------

def _wing(m):
    """Two lower floors to the west, behind verandas: this is where they really live."""
    french = lambda: Arched(1.15, 2.45, kind="french", wall=("stucco", PINK), wide=.13, trim=WHITE, shutters="louvre", shade=SHADE, pitch=.1, room="lamp", plain=True)
    with side(m, "front", 2.5, -13.75):
        wall(m, 3.25, T, 8.7, [(x, z, french()) for x in (-1.55, 1.55) for z in (T + .01, 5.42)], PINK, .3)
    with side(m, "left", -17., -3.25):
        row = [(x, 5.85, high(SHADE, None, plain=True, pitch=.1, shut="r" if x > 3 else "")) for x in (-3.8, 0, 3.8)] + [(x, 2.95, low(SHADE, OLD, plain=True, key=False, pitch=.1, h=2.0)) for x in (-3.8, 0)]
        wall(m, 5.75, T, 8.7, row, OLD, .7)
    with side(m, "back", -9., -13.75):
        wall(m, 3.25, T, 8.7, [(0, 5.85, Window(1.05, 1.5, case="band", trim=WHITE, room="lamp", plain=True))], OLD, .8)
    corners(m, (("back", -9., -17.), ("front", 2.5, 17.)), T, 8.6, True)
    with m.at(-13.75, -2.05):
        hip(m, 6.5, 13.9, 8.72, 1.75, Style("seam", LEAD, plain=True, age=.7, cap=LEAD), over=.5)


def _veranda(m):
    """Two floors of posts, sawn brackets and iron rails, deep in the shade."""
    xs, y = (-16.9, -14.85, -12.75, -10.68), 4.75
    for z0, z1 in ((T, 5.0), (5.42, 8.5)):
        for x in xs:
            porch.column(m, x, y, z0, z1, "chamfer", .17, WHITE)
        for a, b in zip(xs, xs[1:]):
            for x, s in ((a, 1), (b, -1)):
                porch.bracket(m, x + s * .085, y, z1, (s, 0), .42, "scroll", WHITE)
            porch.rail(m, (a + .09, y, z0), (b - .09, y, z0), "picket", .95, WHITE, plain=True) if z0 > 5 else None
        box(m, "gloss", (-17.02, y - .1, z1), (-10.5, y + .1, z1 + .28), .01, tint=WHITE), box(m, "gloss", (-17.0, 2.5, z1), (-16.8, y - .1, z1 + .28), .01, hide="fk", tint=WHITE)
    porch.rail(m, (-16.9, y - .09, 5.42), (-16.9, 2.55, 5.42), "picket", .95, WHITE, plain=True)
    box(m, "gloss", (-17.1, 2.5, 5.26), (-10.5, 4.95, 5.417), .01, tint=WHITE), floor(m, "dock", box_of(-17., 2.5, -10.5, 4.85), 5.42, cut=1.5)
    ceiling(m, (-16.8, 2.5, -10.5, 4.65), 5.24, .65, .05, "haint"), ceiling(m, (-16.8, 2.5, -10.5, 4.65), 8.66, .65, .05, "haint")


# the glass house --------------------------------------------------------------------------------------------------------------------------------------------

def _glasshouse(m):
    """Ribs of iron on a low wall, glass between them. Three panes are boards now, one is gone, and one was replaced with a window of a bus."""
    y0, y1, n = -4.9, 3.4, 10
    low_, ys = GLASS[0][1], np.linspace(y0, y1, n + 1)
    for (a, b) in (((18.42, y0 - .12), (18.42, y1 + .12)), ((18.17, y1 + .12), (14.95, y1 + .12)), ((13.45, y1 + .12), (10.5, y1 + .12)), ((10.5, y0 - .12), (18.17, y0 - .12))):
        with m.along(a, b):
            box(m, "stone", (0, 0, T), (math.dist(a, b), .24, low_), .02, hide="b", cut=1.4, tint=STONE)
    for y in ys:
        for p, q in zip(GLASS, GLASS[1:]):
            beam(m, "gloss", (p[0], y, p[1]), (q[0], y, q[1]), .045, .075, (0, 1, 0), 0, 99., "none", tint=WHITE)
    for x, z in GLASS[1:-1]:
        beam(m, "gloss", (x, y0, z), (x, y1, z), .05, .06, None, 0, 99., tint=WHITE)
    beam(m, "gloss", (18.3, y0, 3.7), (18.3, y1, 3.7), .04, .05, None, 0, 99., tint=WHITE)
    mended = {(2, 3): "ply", (6, 2): "ply", (3, 4): None, (7, 4): "seam"}
    for i in range(n):
        for j, (p, q) in enumerate(zip(GLASS, GLASS[1:])):
            _pane(m, [(p[0], ys[i], p[1]), (p[0], ys[i + 1], p[1]), (q[0], ys[i + 1], q[1]), (q[0], ys[i], q[1])], mended.get((i, j), "glass"))
    for y, s in ((y1, 1), (y0, -1)):
        _gable(m, y, s)


def _pane(m, q, what):
    """One pane, or what has been screwed down in its place."""
    if what is None:
        return
    q = np.array(q)
    look = dict(tint=(.62, .76, .72), fade=.3) if what == "glass" else dict(tint="#b08a5a" if what == "ply" else "#a9b4ae")
    m.quads(what, [q], **look), m.quads(what, [q[::-1] - (0, 0, 0 if what == "glass" else .012)], **look)


def _gable(m, y, s):
    """An end of the glass house: upright bars up to the curve, and in the front one a door that no longer shuts."""
    edge = np.array(GLASS)[1:][::-1]
    over = lambda x: float(np.interp(x, edge[:, 0], edge[:, 1]))
    xs = [10.55, 11.5, 12.5, 13.5, 14.9, 15.9, 17.0, 18.27]
    for a, b in zip(xs, xs[1:]):
        beam(m, "gloss", (a, y, T + .5), (a, y, over(a)), .05, .05, (1, 0, 0), 0, 99., "none", tint=WHITE)
        way_in = a == 13.5 and s > 0
        for z0, z1 in ((GLASS[0][1], 4.75), (4.75, None))[way_in:]:
            q = np.array([(a, y, z0), (b, y, z0), (b, y, z1 or over(b)), (a, y, z1 or over(a))])
            m.quads("glass", [q, q[::-1]], tint=(.62, .76, .72), fade=.3)
    beam(m, "gloss", (10.55, y, 4.75), (18.27, y, 4.75), .058, .07, None, 0, 99., tint=WHITE)
    for a, b in ((10.55, 13.5), (14.9, 18.27)) if s > 0 else ((10.55, 18.27),):
        beam(m, "gloss", (a, y, 3.7), (b, y, 3.7), .035, .04, None, 0, 99., tint=WHITE)
    if s > 0:
        _way_in(m, y)


def _way_in(m, y):
    """The posts of the door, its step, and the door itself pushed back against the glass."""
    for x in (13.5, 14.9):
        box(m, "gloss", (x - .05, y - .05, T), (x + .05, y + .14, 4.75), 0, hide="b", tint=WHITE)
    box(m, "stone", (13.42, y - .14, T), (14.98, y + .5, T + .05), .015, hide="b", tint=STONE)
    with m.at(14.86, y + .1, T + .07, turn=112):
        _leaf(m)


def _leaf(m):
    """The door of the glass house, which has dropped on its hinges and stands open for good."""
    w, h = 1.28, 2.42
    for a, b in (((.03, 0, 0), (.03, 0, h)), ((w - .03, 0, 0), (w - .03, 0, h)), ((0, 0, h - .04), (w, 0, h - .04)), ((0, 0, 1.0), (w, 0, 1.0))):
        beam(m, "gloss", a, b, .06 if a[0] == b[0] else .054, .04 if a[0] == b[0] else .034, (0, 1, 0), 0, 99., tint=WHITE)
    box(m, "gloss", (.06, -.014, 0), (w - .06, .014, .5), 0, tint=WHITE), box(m, "brass", (w - .05, -.06, 1.06), (w - .01, .06, 1.1), .004, tint="#a98a46")
    for z0, z1 in ((.5, .98), (1.02, h - .06)):
        q = np.array([(.05, 0, z0), (w - .05, 0, z0), (w - .05, 0, z1), (.05, 0, z1)])
        m.quads("glass", [q, q[::-1]], tint=(.62, .76, .72), fade=.3)


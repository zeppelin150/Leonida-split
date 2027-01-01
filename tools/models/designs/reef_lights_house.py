"""The keepers' houses: one of eight sides under a pointed tin roof, one square with rooms in its steep roof."""
import math

import numpy as np

from parts import fittings, lamps, roofs, walls, wear
from parts.doors import Door
from parts.windows import Window
from shop.solids import beam, box, floor, panel

from .reef_lights_birds import dripping, fouled
from .reef_lights_iron import DECK, OCTAGON


def planked_shut(m, u):
    """An opening that the service closed for good, with three boards of three colours."""
    for k, paint in enumerate(("#9a8f7d", "#7e8a86", "#a89a84")):
        z = u.h * (.16 + .33 * k)
        with m.at(0, -.06 - .004 * k, z, lean=m.rnd(-5, 5)):
            box(m, "dock", (-u.w / 2 - .14, -.03, -.13), (u.w / 2 + .14, 0, .13), bevel=.004, tint=paint)          # one looks behind them, for they stand off the wall
            for s in (-1, 1):
                fittings.bolts(m, [(s * (u.w / 2 + .08), -.031, e) for e in (-.07, .07)], tint="rust", plain=True)


def wall(m, long, high, units, tint, age, trim):
    holes = [u.hole(x, z) for x, z, u in units]
    walls.siding(m, walls.slab(long, high), holes, tint=tint, age=age, rise=.155, cut=1.7, spots=1)
    for x, z, u in units:
        with m.at(x, 0, z):
            u.draw(m)
    box(m, "gloss", (0, -.045, 0), (long, 0, .14), bevel=.006, hide="f", tint=trim)
    wear.band(m, "streaks", 0, long, high - .05, .9, .7, y=-.022, holes=holes)


def eight_sided(m, tint, trim, r=4., high=3.1):
    """Eight short walls: doors in front and behind, windows with shutters between, some of them boarded up."""
    q = [np.array(w) * r for w in OCTAGON]
    shut = dict(shutters="louvre", shade=trim, pitch=.07, plain=True)
    look = {1: Door(.9, 2.05, "plank", trim), 5: Door(.9, 2.05, "plank", trim), 0: Window(.85, 1.3, shut="lr", **shut), 2: Window(.85, 1.3, room="dark", extra=planked_shut),
            3: Window(.85, 1.3, room="boxes", **shut), 4: Window(.85, 1.3, shut="l", room="dark", **shut), 6: Window(.85, 1.3, room="lamp", **shut), 7: Window(.85, 1.3, room="dark", extra=planked_shut)}
    for k in range(8):
        a, b = q[k], q[(k + 1) % 8]
        with m.along(a, b, DECK):
            long = math.dist(a, b)
            wall(m, long, high, [(long / 2, .06 if k in (1, 5) else .8, look[k])], tint, (.5, .35, .8, .55, .7, .4, .45, .9)[k], trim)
            if k in (0, 2, 7):
                dripping(m, .2, long - .2, high, 1.6, 5, -.024)
        beam(m, "gloss", (*a * 1.006, DECK), (*a * 1.006, DECK + high), .15, .15, up=(*a, 0), bevel=.01, tint=trim)
    with m.along(q[5], q[6], DECK):
        lamps.bulkhead(m, .55, 0, 2.2, age=.6)
    cone(m, r, 4.84, DECK + high - .05, DECK + 4.95, .93, "#9c4a3b", trim)


def cone(m, wall_, r, z0, z1, top, tint, trim):
    """Eight slopes of tin up to the stair tube, a board under their edge, lead round the tube."""
    low, high = ([np.append(np.array(w) * f, z) for w in OCTAGON] for f, z in ((r, z0), (top, z1)))
    for k in range(8):
        j = (k + 1) % 8
        corners = [low[k], low[j], high[j], high[k]]
        roofs.cover(m, "patched" if k == 3 else "seam", corners, tint, **({} if k == 3 else dict(age=.7, plain=True)))
        beam(m, "seam", low[k] + (0, 0, .03), high[k] + (0, 0, .03), .16, .05, bevel=.01, cut=1.5, tint=tint)
        if k in (0, 1, 7):
            with roofs.laid(m, corners):
                fouled(m, [(1.8, 1.1, 1.2)], .05, (.3, .9), 5)
    roofs.eaves(m, [tuple(p) for p in low], .17, tint=trim)
    floor(m, "paint", [p[:2] for p in low], z0 - .1, flip=True, cut=1.6, tint="#b9c3bd")


def mansard(m, tint, roof, half=4.2, high=3.15):
    """Square, its upper room in a steep tin roof with a dormer on every side. Its doors stand off the middle, because a leg of the tower stands there."""
    q = [(half, half), (-half, half), (-half, -half), (half, -half)]
    shut = dict(shutters="board", shade="#8a4a38", plain=True)
    plain = dict(plain=True)
    sides = [[(1.65, .05, Door(.95, 2.1, "plank", "#8a4a38", transom=.28)), (4.35, .8, Window(.9, 1.35, room="dark", extra=planked_shut)), (6.75, .8, Window(.9, 1.35, shut="l", room="dark", **shut))],
             [(1.7, .8, Window(.9, 1.35, room="dark", **shut)), (4.2, .8, Window(.9, 1.35, room="dark", extra=planked_shut)), (6.7, .8, Window(.9, 1.35, shut="lr", **shut))],
             [(1.65, .8, Window(.9, 1.35, shut="lr", **shut)), (4.15, .8, Window(.9, 1.35, room="dark", **plain)), (6.75, .05, Door(.95, 2.1, "plank", "#8a4a38", transom=.28))],
             [(1.7, .8, Window(.9, 1.35, room="dark", extra=planked_shut)), (4.2, .8, Window(.9, 1.35, room="dark", **plain)), (6.7, .8, Window(.9, 1.35, room="dark", **shut))]]
    for k, units in enumerate(sides):
        with m.along(q[k], q[(k + 1) % 4], DECK):
            wall(m, 2 * half, high, units, tint, (.75, .9, .5, .7)[k], "#d9d5c9")
            if k < 2:
                dripping(m, .3, 2 * half - .3, high, 1.5, 9, -.024)
            walls.corner(m, 0, .1, high, .13, tint="#d9d5c9", side=1)
            walls.corner(m, 2 * half, .1, high, .13, tint="#d9d5c9", side=-1)
    with m.along(q[2], q[3], DECK):
        lamps.bulkhead(m, 5.75, 0, 2.3, age=.7)
    steep(m, half, DECK + high - .04, roof)


def steep(m, half, z, tint, eave=4.5, top=3.35, rise=2.35):
    low, high = ([np.array([x * f, y * f, h]) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for f, h in ((eave, z), (top, z + rise)))
    for k in range(4):
        j = (k + 1) % 4
        corners = [low[k], low[j], high[j], high[k]]
        roofs.cover(m, "crimp", corners, ("#8a4a38", "#8a4a38", "#9b5a45", "#7c4634")[k], age=(.9, .7, .8, .95)[k])
        beam(m, "seam", low[k] + (0, 0, .03), high[k] + (0, 0, .03), .17, .05, bevel=.01, cut=1.2, tint=tint)
        with m.along(low[k], low[j], z):
            dormer(m, eave, (eave - top) / rise, k)
    roofs.eaves(m, [tuple(p) for p in low], .18, tint="#d9d5c9", gutter=None)
    floor(m, "paint", [p[:2] for p in low], z - .1, flip=True, cut=1.6, tint="#b9c3bd")
    roofs.cover(m, "tar", [(-top, -top, z + rise), (top, -top, z + rise), (top, top, z + rise), (-top, top, z + rise)], "#8d877b")
    roofs.eaves(m, [tuple(p + (0, 0, .1)) for p in high], .16, .06, tint="#d9d5c9")
    fouled(m, [(2.2, 2.2, .9), (-2.2, 2.2, .9), (2.2, -2.2, .8)], z + rise + .012, (.4, 1.2), 10)


def dormer(m, x, lean, k, w=.95, sill=.55, h=1.0):
    """A window that stands upright in the steep slope, between two cheeks and under a lid of tin."""
    front, head = .13, sill + h + .1
    y = lambda z: z * lean
    for s in (-1, 1):
        a = x + s * (w / 2 + .12)
        cheek = [(a, front, sill - .25), (a, y(sill - .25), sill - .25), (a, y(head) + .03, head), (a, front, head)]
        m.quads("paint", [cheek if s > 0 else cheek[::-1]], tint="#c9cdc4")
    box(m, "gloss", (x - w / 2 - .2, front - .2, head), (x + w / 2 + .2, y(head) + .25, head + .07), bevel=.01, tint="#d9d5c9")
    box(m, "seam", (x - w / 2 - .22, front - .22, head + .07), (x + w / 2 + .22, y(head) + .27, head + .09), bevel=0, tint="#8a4a38")
    with m.at(x, front, sill):
        u = Window(w, h, room="dark" if k % 2 else "sheer", plain=True, age=.7, extra=planked_shut if k == 1 else None)
        panel(m, "paint", [(-w / 2 - .12, -.25), (w / 2 + .12, -.25), (w / 2 + .12, h + .1), (-w / 2 - .12, h + .1)], [u.hole(0, 0)], tint="#c9cdc4")
        u.draw(m)

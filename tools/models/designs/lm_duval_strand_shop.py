"""Inside The Stranded, as far as one sees through the doors: where the seats were there are rails of shirts, tables and shelves of towels; the screen gives the
prices; and the ceiling is still the night sky the architect put there, with stars on it."""
import numpy as np

from parts import fittings
from parts.rooms import tee
from parts.walls import slab
from shop import letters as writing
from shop.letters import lay, moved
from shop.solids import box, floor, lathe, panel, rod

from .lm_duval_bits import strip_light
from .lm_duval_joe_hall import folded, rail
from .lm_duval_strand_door import FLOOR, INNER, INSIDE, OUTER
from .lm_duval_things import ring, rolls, umbrella

WIDE, FAR, HIGH = 6.95, 5.6, 3.06                                    # half the room, its back wall, its ceiling
RED, GILT = "#8f3a36", "#cf9f3c"


def shop(m):
    """The whole room."""
    shell(m)
    screen(m)
    for s in (-1, 1):
        shelves(m, [(WIDE, FAR), (WIDE, OUTER + .2)] if s > 0 else [(-WIDE, OUTER + .2), (-WIDE, FAR)])
    with m.at(0, 0, FLOOR):
        stands(m)
    overhead(m)


def shell(m):
    """Walls, floor and the sky."""
    near = OUTER + .12
    for x0, x1, y0 in ((-WIDE, -2.95, near), (-2.95, 2.95, INNER + .1), (2.95, WIDE, near)):
        corners = [(x0, y0), (x1, y0), (x1, FAR), (x0, FAR)]
        floor(m, "checker", corners, FLOOR + .002, cut=1.6, tint="#c9bfa6"), floor(m, "smooth", corners, HIGH, cut=2., flip=True, tint="#2c5186")
    for a, b, tint in (((-WIDE, FAR), (WIDE, FAR), RED), ((WIDE, FAR), (WIDE, near), "#d8c8a4"), ((-WIDE, near), (-WIDE, FAR), "#d8c8a4")):
        with m.along(a, b):
            panel(m, "smooth", slab(float(np.hypot(b[0] - a[0], b[1] - a[1])), HIGH - FLOOR, FLOOR), cut=1.4, tint=tint)
    for a, b in ((-.8, .8), (2.85, 4.6), (-4.6, -2.85), (6.85, WIDE), (-WIDE, -6.85)):
        panel(m, "smooth", slab(b - a, HIGH - FLOOR, FLOOR) + (a, 0), y=INSIDE if abs(a) < 6 and abs(b) < 6 else OUTER + .2, cut=2., flip=True, tint="#d8c8a4")
    down = lambda q: (np.stack([q[:, 0], -q[:, 1], np.full(len(q), HIGH - .003)], -1), np.repeat([[0, 0, -1.]], len(q), 0))
    stars = [[_star(m.rnd(-6.9, 6.9), -m.rnd(1.3, 5.3), m.rnd(.07, .16), m.rnd(0, 6))] for _ in range(34)]
    writing.flat(m, "gloss", [("gold", stars)], over=down)
    for y in (2.3, 4.3):
        box(m, "smooth", (-WIDE, y - .11, HIGH - .16), (WIDE, y + .11, HIGH), bevel=.02, cut=2., hide="tlr", tint="#efe6cf")
        box(m, "gloss", (-WIDE, y - .13, HIGH - .12), (WIDE, y + .13, HIGH - .1), bevel=0, cut=3., hide="tlr", tint=GILT)


def _star(x, y, r, turn):
    a = np.linspace(0, 2 * np.pi, 11)[:-1] + turn
    return np.stack([x + np.cos(a) * r * np.where(np.arange(10) % 2, .42, 1), y + np.sin(a) * r * np.where(np.arange(10) % 2, .42, 1)], -1)


def screen(m):
    """The gilt frame of the stage, its curtain tied back, and the white screen, on which somebody has painted the prices."""
    half, top, y = 2.5, 2.82, FAR
    panel(m, "smooth", slab(2 * half, top - .7, .7) - (half, 0), y=y - .01, cut=9., tint="#f4f1e6")
    writing.flat(m, "smooth", [("black", moved(lay("EVERYTHING", "block", fit=(2.3, .32)), 0, 2.28)), ("red", moved(lay("3 FOR 10", "heavy", fit=(2.3, .5)), 0, 1.72)), ("black", moved(lay("EXCEPT WHAT IS 2 FOR 15", "block", fit=(2.3, .17)), 0, 1.25))], y - .0115)
    for s in (-1, 1):
        box(m, "gloss", (s * half - .14, y - .16, FLOOR), (s * half + .14, y, top + .08), bevel=.02, hide="bf", tint=GILT)
        a, b = sorted((s * (half - .1), s * (half - .68)))
        pleats(m, a, b, .72, top, y - .14)
    box(m, "gloss", (-half - .2, y - .18, top), (half + .2, y, top + .16), bevel=.02, hide="f", tint=GILT)
    box(m, "varnish", (-half - .1, y - .7, FLOOR), (half + .1, y, .72), bevel=.02, cut=1.4, hide="bf", tint="#6a3a26")
    pleats(m, -half, half, lambda x: top - .2 - .17 * np.abs(np.sin(x * np.pi / 1.67 + np.pi / 2)), top, y - .2, step=.06)
    for x in np.arange(-2.1, 2.2, .6):
        for k in range(2):
            folded(m, x + .14 * (k - .5) * 2, y - .42, .72, int(m.rnd(2, 6)))


def pleats(m, x0, x1, z0, z1, y, tint="#a12a30", step=.045):
    """A curtain hanging straight down in folds, seen from -y. z0 is its hem, or a function that gives it along x."""
    count = round((x1 - x0) / step)
    x, a = np.linspace(x0, x1, count + 1), np.arange(count + 1) * 2.1
    rows = [np.stack([x, y + .035 * np.sin(a) * k, 0 * x + z], -1) for z, k in ((z0(x) if callable(z0) else z0, 1.), (z1, .6))]
    m.grid("canvas", np.array(rows), None, None, tint=tint)


def shelves(m, line):
    """Towels folded, towels rolled, and hats, from the knee to as high as one can reach."""
    (x0, y0), (x1, y1) = line
    with m.along((x0, y0), (x1, y1)):
        long = abs(y1 - y0)
        for z in (.5, 1.02, 1.54, 2.06):
            box(m, "ply", (.06, -.4, z), (long - .06, 0, z + .025), bevel=0, cut=3., hide="f", tint="#d8c9a6")
        for u in np.arange(.06, long, 1.5):
            box(m, "ply", (u - .012, -.395, FLOOR), (u + .012, 0, 2.5), bevel=0, hide="bf", tint="#c9b992")
        for z in (.525, 1.045, 1.565, 2.085):
            for u in np.arange(.35, long - .3, .54):
                if m.chance(.45):
                    rolls(m, u, -.2, z, int(m.rnd(4, 7)), .4)
                elif m.chance(.85):
                    folded(m, u - .13, -.19, z, int(m.rnd(3, 7))), folded(m, u + .14, -.19, z, int(m.rnd(2, 6)))


def stands(m):
    """Rails of shirts where the rows of seats were, tables between them, a barrel of umbrellas by the door, and dummies who have seen it all."""
    for x, y, turn, long in ((2.2, 2.35, 4, 1.25), (5.4, 2.1, -5, 1.25), (-5.2, 2.5, 3, 1.25)):
        rail(m, x, y, turn, long)
    for x, y in ((.6, 3.3), (3.9, 3.3), (-3.3, 2.6)):
        box(m, "ply", (x - .62, y - .36, .7), (x + .62, y + .36, .74), bevel=.004, tint="#cdb98f"), box(m, "canvas", (x - .6, y - .345, .05), (x + .6, y + .345, .7), bevel=0, hide="tb", tint="#4f8f93")
        for k in range(8):
            folded(m, x - .44 + (k % 4) * .29, y - .17 + (k // 4) * .33, .74, int(m.rnd(2, 6)))
    for x, y, tint in ((-3.65, 1.75, "coral"), (-2.55, 3.3, "aqua"), (4.25, 1.8, "butter"), (1.05, 1.95, "orange")):
        tee(m, x, y, 1.36, tint, stand=1.36, turn=m.rnd(-25, 25))
    for x, y in ((-2.75, 1.78), (6.5, 1.5)):
        lathe(m, "varnish", [(.2, 0), (.25, .25), (.22, .52), (.19, .52), (.19, .2), (0, .2)], x, y, 0, 12, tint="#8d6238")
        for k in range(5):
            a = k * 1.26
            umbrella(m, (x + .06 * np.cos(a), y + .06 * np.sin(a), .22), (x + .2 * np.cos(a), y + .2 * np.sin(a), 1.5), (m.pick(("red", "royal", "green", "orange")), m.pick(("white", "yellow"))))


def overhead(m):
    """Swimming rings on strings, and tubes that hum."""
    for x, y, tint in ((-1.9, 1.95, "coral"), (-3.1, 2.1, "aqua"), (1.35, 1.9, "butter"), (2.6, 2.05, "conch"), (5.1, 1.7, "aqua"), (-5.9, 1.75, "orange"), (6.2, 2.3, "red")):
        z = m.rnd(2.28, 2.42)
        ring(m, x, y, z, m.rnd(.26, .32), tint, turn=m.rnd(-30, 30))
        rod(m, "rope", (x, y, z + .32), (x, y, HIGH), .004, 3, end="none", tint="white")
    for x, y in ((-1.9, 3.3), (1.9, 3.3), (-5.2, 3.3), (5.2, 3.3), (-1.9, 1.62), (1.9, 1.62)):
        (fittings.tube_light if abs(x) < 3 else strip_light)(m, x, y, HIGH - .001, 1.5)

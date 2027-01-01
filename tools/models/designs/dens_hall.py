"""Inside Banco Guardia: the banking hall behind the street front, the counter, the strong room with its round door, and the plain offices upstairs that one sees
only when the wall is gone.

The people of the heist stand on fixed spots between the street and the counter, so the middle of the hall stays open and its furniture keeps to the walls.
"""
import math

import numpy as np

from parts import furniture, furniture_light, gardens, mouldings, orders, rooms, street
from parts.lamps import glow
from parts.walls import reveals
from shop import letters
from shop.outline import circle
from shop.solids import box, floor, lathe, panel, rod

from . import dens_vault
from .dens_front import GOLD, GREEN

LOW, HIGH, HALF, FRONT, WALL = .2, 5., 8.65, 9.5, -6.3          # the hall: its floor, ceiling, half its width, the street end, the wall behind the counter
OXBLOOD, PALE, WOOD = "#7c2f2b", "#dfd3b4", "#4a2c1c"
OFFICE = (-6., LOW, -4.6, 2.6)          # the way to the back


def hall(m):
    shell(m), ceiling(m), counter(m), dens_vault.vault(m), behind(m), upstairs(m)
    for x in (-5.4, 5.4):
        for y in (-2, 4):
            orders.column(m, x, y, LOW, HIGH - .42, "leafy", .27, flutes=16, tint="#e4d9bd", plain=True)
    furniture_of(m)


def inner(m, x):
    """The frame of a side wall seen from inside: 0 is its end at the street or at the back, whichever lies to the left."""
    return m.along((x, FRONT), (x, WALL)) if x > 0 else m.along((x, WALL), (x, FRONT))


def shell(m):
    """Marble in two colours on the floor, walls with a dark foot, a rail and fields over it."""
    floor(m, "marble", [(-HALF, WALL), (HALF, WALL), (HALF, FRONT), (-HALF, FRONT)], LOW, cut=1.6, tint="#d9d2c4")
    for k in range(15):          # dark squares set in, corner to corner
        for j in range(13):
            if (k + j) % 2 == 0:
                x, y, s = -8.05 + 1.15 * k, -3. + .98 * j, .2
                m.quads("marble", [[(x - s, y, LOW + .003), (x, y - s, LOW + .003), (x + s, y, LOW + .003), (x, y + s, LOW + .003)]], tint="#5a4038")
    for x in (-HALF, HALF):
        with inner(m, x):
            long = FRONT - WALL
            dressed(m, 0, long)
            for a in np.linspace(.35, long - .35, 5):
                orders.pilaster(m, a, LOW, HIGH - .42, .42, .07, "tuscan", tint="#e4d9bd")
    m.quads("marble", [[(x + 1.73, FRONT, .1), (x, FRONT, .1), (x, FRONT, LOW), (x + 1.73, FRONT, LOW)] for x in np.arange(-HALF, HALF - .1, 1.73)], tint="#d9d2c4")


def dressed(m, a, b):
    """One wall: green marble to the rail, cream over it, a deep cornice."""
    for z0, z1, stuff, tint in ((LOW, 1.3, "marble", "#8a9a86"), (1.3, HIGH, "smooth", PALE)):
        panel(m, stuff, [(a, z0), (b, z0), (b, z1), (a, z1)], tint=tint, cut=1.4)
    for kind, z, h, out, stuff, tint in (("base", LOW, .2, .03, "marble", "#4f5d50"), ("shelf", 1.28, .09, .05, "varnish", WOOD), ("cornice", HIGH - .42, .42, .3, "smooth", "#efe6cf")):
        mouldings.moulding(m, [(a, 0), (b, 0)], kind, z, h, out, joint=0, stuff=stuff, tint=tint)


def ceiling(m):
    """Plaster between deep beams, two with a stain where the balcony's gutter leaks in, and globes on brass stems."""
    floor(m, "smooth", [(-HALF, -9.66), (HALF, -9.66), (HALF, FRONT), (-HALF, FRONT)], HIGH, cut=1.8, flip=True, tint="#e9e0c8")
    for y in (-2, 1, 4, 7):
        box(m, "smooth", (-HALF, y - .2, HIGH - .42), (HALF, y + .2, HIGH), bevel=.02, cut=1.5, hide="lrt", tint="#efe6cf")
    for x in (-5.4, -1.8, 1.8, 5.4):
        for a, b in ((-6.2, -2.2), (-1.8, .8), (1.2, 3.8), (4.2, 6.8), (7.2, 9.5)):
            box(m, "smooth", (x - .16, a, HIGH - .3), (x + .16, b, HIGH), bevel=.02, cut=1.5, hide="kt" if b > 9 else "fkt", tint="#efe6cf")
    for x, y, lit in ((0, 5.5, 1), (-3.6, 5.5, 0), (3.6, 5.5, 0), (0, -.5, 1), (-3.6, -.5, 1), (3.6, -.5, 1)):
        globe(m, x, y, bool(lit))


def globe(m, x, y, lights):
    """A bowl of milk glass with a brass ring on three chains."""
    stuff, paint = glow(lights, "#fbeecb")
    lathe(m, "brass", [(0, HIGH - .02), (.1, HIGH - .04), (.1, HIGH)], x, y, seg=12, tint=GOLD)
    for k in range(3):
        a = k * 2.0944
        rod(m, "brass", (x + .2 * math.cos(a), y + .2 * math.sin(a), 3.96), (x + .03 * math.cos(a), y + .03 * math.sin(a), HIGH - .03), .007, 5, end="none", tint=GOLD)
    lathe(m, stuff, [(0, 3.72), (.1, 3.735), (.19, 3.79), (.23, 3.88), (.235, 3.96), (.2, 3.98), (0, 3.97)], x, y, seg=18, limit=60, tint=paint)
    lathe(m, "brass", [(.236, 3.93), (.252, 3.95), (.236, 3.975)], x, y, seg=18, tint=GOLD), lathe(m, "brass", [(0, 3.68), (.02, 3.7), (.035, 3.725), (0, 3.73)], x, y, seg=8, tint=GOLD)


# the counter --------------------------------------------------------------------------------------------------

def counter(m, y=-3.6, long=12.):
    """Green marble in panels under a brass screen with five windows. The money goes through at 1.25 over the street."""
    with m.along((5., y), (-7., y)):
        box(m, "marble", (0, 0, LOW), (long, .8, 1.19), bevel=.01, cut=1.5, hide="tb", tint="#6f8272")
        box(m, "marble", (-.06, -.07, 1.19), (long + .06, .87, 1.25), bevel=.015, cut=1.5, tint="#e0d9c8")
        box(m, "marble", (-.02, -.03, LOW), (long + .02, 0, LOW + .16), bevel=.01, hide="fb", tint="#3f4d42")
        for k in range(5):
            with m.at(2.4 * k + 1.2):
                window(m, k)
        for k in range(6):
            x = min(max(2.4 * k, .07), long - .07)
            box(m, "varnish", (x - .07, -.045, LOW), (x + .07, .0, 1.19), bevel=.012, hide="fbt", tint=WOOD)
            box(m, "varnish", (x - .06, .28, 1.25), (x + .06, .4, 2.62), bevel=.012, hide="b", tint=WOOD)
        box(m, "varnish", (0, .24, 2.46), (long, .44, 2.58), bevel=.02, cut=2., tint=WOOD), box(m, "varnish", (0, .25, 2.55), (long, .435, 2.67), bevel=0, hide="b", tint=WOOD), mouldings.moulding(m, [(0, .24), (long, .24)], "cap", 2.58, .1, .07, joint=0, stuff="varnish", tint=WOOD)
        for k in range(5):
            work(m, 2.4 * k + 1.2, 1.25, k)
    gate(m)


def window(m, k):
    """One of the five windows: a panel under it, upright bars, an arch to speak through, its number on glass."""
    box(m, "marble", (-.95, -.025, .45), (.95, 0, 1.06), bevel=.012, hide="f", tint="#a9b5a2")
    box(m, "marble", (-.72, -.04, .56), (.72, -.025, .95), bevel=.008, hide="f", tint="#6f8272")
    look = dict(tint=GOLD)
    for a, b, z in ((-1.14, 1.14, 2.4), (-1.14, -.3, 1.9), (.3, 1.14, 1.9), (-1.14, -.3, 1.28), (.3, 1.14, 1.28)):
        box(m, "brass", (a, .325, z - .015), (b, .355, z + .015), bevel=0, hide="lr", **look)
    for x in np.linspace(-1.08, 1.08, 19):
        rod(m, "brass", (x, .34, 1.27 if abs(x) > .31 else 1.9), (x, .34, 2.44), .007, 5, end="none", **look)
    for s in (-1, 1):
        rod(m, "brass", (s * .3, .34, 1.25), (s * .3, .34, 1.92), .014, 6, end="none", **look)
    words = ("CAJA 1", "CAJA 2", "CAJA 3", "GIROS", "CAMBIO")[k]
    box(m, "varnish", (-.34, .25, 2.05), (.34, .3, 2.27), bevel=.008, tint="#2f1b12")
    letters.flat(m, "gloss", [("#e6c05e", letters.moved(letters.lay(words, "roman", fit=(.56, .11)), 0, 2.16))], .248)
    with m.at(.0, .12, 1.25):          # the hollow for the money
        box(m, "steel", (-.17, -.1, .002), (.17, .12, .008), bevel=0, hide="b", tint="#8d9294")


def work(m, x, z, k):
    """What a teller has before him: a screen, a stool, a stamp, the day's money when he left in a hurry."""
    box(m, "plastic", (x + .35, .55, z + .1), (x + .8, .6, z + .42), bevel=.01, tint="charcoal"), box(m, "plastic", (x + .52, .55, z), (x + .62, .7, z + .12), bevel=0, tint="charcoal")
    for j in range((2, 0, 4, 1, 3)[k]):
        dens_vault.bundle(m, x - .5 + .17 * j, .6, z, 90 + m.rnd(-14, 14), 1 + j % 3)
    rooms.stool(m, x, 1.35, .7, "wood")


def gate(m):
    """The low doors at the end of the counter, one pushed open."""
    with m.along((8.64, -4.), (5., -4.)):
        box(m, "varnish", (0, 0, LOW), (1.4, .07, 1.15), bevel=.012, tint=WOOD), box(m, "varnish", (3.5, -.02, LOW), (3.64, .12, 1.25), bevel=.012, tint=WOOD)
        for x0, x1 in ((.12, .66), (.76, 1.3)):
            box(m, "varnish", (x0, -.015, .4), (x1, 0, 1.), bevel=.012, hide="f", tint="#5d3925")
        with m.at(1.42, .035, 0, turn=68):
            box(m, "varnish", (0, -.025, .32), (1., .025, 1.13), bevel=.01, tint="#5d3925")


# behind it ----------------------------------------------------------------------------------------------------

def behind(m):
    """The oxblood wall that one sees from the street, with a clock, the bank's rates and the founder."""
    with m.along((HALF, WALL), (-HALF, WALL)):
        u = lambda x: HALF - x          # from the house's x to this wall's
        door = (u(OFFICE[2]), LOW, u(OFFICE[0]), OFFICE[3])
        x, z, r = dens_vault.HOLE
        ring = [(a + u(x), b + z) for a, b in circle(r + .02, 40, 0, 0)]
        square = (u(x) - 1.9, LOW, u(x) + 1.9, 3.5)
        panel(m, "smooth", [(0, 1.3), (17.3, 1.3), (17.3, HIGH), (0, HIGH)], [door, square], tint=OXBLOOD, cut=1.2)
        panel(m, "varnish", [(0, LOW), (17.3, LOW), (17.3, 1.3), (0, 1.3)], [door, square], tint=WOOD, cut=1.2)
        dens_vault.portal(m, u(x), square, ring)
        reveals(m, [door], .3, "varnish", WOOD, "lrt")
        for a, b in ((0, square[0]), (square[2], door[0] - .1), (door[2] + .1, 17.3)):
            mouldings.moulding(m, [(a, 0), (b, 0)], "shelf", 1.27, .09, .05, joint=0, stuff="varnish", tint="#5d3925")
            for p in np.linspace(a, b, max(2, round((b - a) / .9)) + 1)[:-1]:
                w = (b - a) / max(2, round((b - a) / .9))
                box(m, "varnish", (p + .1, -.02, .5), (p + w - .1, 0, 1.15), bevel=.015, hide="f", tint="#5d3925")
        mouldings.moulding(m, [(0, 0), (17.3, 0)], "cornice", HIGH - .42, .42, .3, joint=0, stuff="smooth", tint="#efe6cf")
        for a, b, c, d in ((door[0] - .12, door[0], LOW, 2.72), (door[2], door[2] + .12, LOW, 2.72), (door[0], door[2], 2.6, 2.72)):
            box(m, "varnish", (a, -.04, c), (b, 0, d), bevel=.012, hide="f", tint=WOOD)
        gold(m, "GERENCIA", (door[0] + door[2]) / 2, 2.95, .9, .16)
        gold(m, "BANCO GUARDIA", 9.5, 3.75, 3.6, .42)
        wall_clock(m, 9.5, 2.9), rates(m, 11.4, 2.45)
        for k, x in enumerate((15.35, 16.4)):
            rooms.frame(m, x, 2.5, .7, .9)
    office(m)


def gold(m, words, x, z, w, h):
    """Gilt letters on the wall, with their shadow painted under them."""
    drawn = letters.moved(letters.lay(words, "roman", fit=(w, h), fine=.05), x, z)
    letters.flat(m, "gloss", [("#3a1614", letters.moved(drawn, .012, -.014)), ("#e6c05e", drawn)], -.003)


def wall_clock(m, x, z):
    """The clock that every robber has looked at."""
    dial(m, x, z, .36)
    for a, long in ((62, .2), (-24, .28)):
        c, s = math.sin(math.radians(a)), math.cos(math.radians(a))
        rod(m, "plastic", (x, -.062, z), (x + c * long, -.062, z + s * long), .009, 4, end="none", tint="#1d1a18")


def dial(m, x, z, r):
    """A dial in a wooden ring with twelve marks."""
    with m.facing((x, 0, z), (1, 0, 0), (0, 0, 1)):
        lathe(m, "varnish", [(r + .05, 0), (r + .06, .05), (r, .07), (r, .05)], seg=24, tint=WOOD), lathe(m, "smooth", [(r, .052), (0, .052)], seg=24, tint="#f1ead8")
        for k in range(12):
            c, s = math.cos(k * math.pi / 6), math.sin(k * math.pi / 6)
            rod(m, "plastic", (r * .8 * c, r * .8 * s, .054), (r * .94 * c, r * .94 * s, .054), .008, 4, end="none", tint="#1d1a18")


def rates(m, x, z):
    """A board with the day's rates, in strips that somebody slides in by hand."""
    box(m, "varnish", (x - .6, -.04, z - .5), (x + .6, 0, z + .5), bevel=.012, hide="f", tint="#2f1b12")
    rows = [("CAMBIO DEL DIA", .36, .86), ("DOLAR   1,00", .2, .7), ("PESO   24,00", .05, .7), ("EURO    ,92", -.1, .7), ("LIBRA   ,79", -.25, .7)]
    for words, at, w in rows:
        letters.flat(m, "paint", [("#efe3c2", letters.moved(letters.lay(words, "block", fit=(w, .09), fine=.05), x, z + at))], -.042)


def office(m):
    """What shows through the doorway: the manager's desk, papers, a lamp, and a coat he will not come back for."""
    with m.along((-.9, WALL - .3), (-.9, -9.65)):
        panel(m, "smooth", [(0, LOW), (3.05, LOW), (3.05, HIGH), (0, HIGH)], tint="#a9b59a", cut=1.5)
    with m.along((-HALF, -9.65), (-HALF, WALL - .3)):
        panel(m, "smooth", [(0, LOW), (3.05, LOW), (3.05, HIGH), (0, HIGH)], tint="#a9b59a", cut=1.5)
    with m.along((-.9, -9.65), (-HALF, -9.65)):
        panel(m, "smooth", [(0, LOW), (7.75, LOW), (7.75, HIGH), (0, HIGH)], tint="#a9b59a", cut=1.5)
        rooms.frame(m, 3.2, 2.1, .8, .6), rooms.shelves(m, 4.6, 6.4, LOW, 2.3, -.29, (("book",), ("book", "carton"), ("book",), ("carton",)))
    m.quads("smooth", [[(-4.6, WALL - .3, LOW), (-.9, WALL - .3, LOW), (-.9, WALL - .3, HIGH), (-4.6, WALL - .3, HIGH)], [(-HALF, WALL - .3, LOW), (-6, WALL - .3, LOW), (-6, WALL - .3, HIGH), (-HALF, WALL - .3, HIGH)],
                          [(-6, WALL - .3, 2.6), (-4.6, WALL - .3, 2.6), (-4.6, WALL - .3, HIGH), (-6, WALL - .3, HIGH)]], tint="#a9b59a")
    floor(m, "terrazzo", [(-HALF, -9.65), (-.9, -9.65), (-.9, WALL), (-HALF, WALL)], LOW, cut=1.6, tint="#c9bda4")
    with m.at(0, 0, LOW):
        with m.at(-5.2, -8.4, turn=180):
            rooms.desk(m, 0, 0, 1.6), rooms.lamp(m, -.6, .1, .74, .4, GREEN)
        rooms.pendant(m, -5.2, -8., 2.6, 2., .17, GREEN)


# its furniture ------------------------------------------------------------------------------------------------

def furniture_of(m):
    """Desks along the walls, ropes for the queue, a table to write at, palms, a bench, and the reader's chair that is left of the factory."""
    with m.at(0, 0, LOW):
        for x, y, turn in ((-7.55, 2.4, -90), (7.55, 3.3, 90), (7.55, -.1, 90)):
            with m.at(x, y, turn=turn):
                rooms.desk(m, 0, 0, 1.6), rooms.lamp(m, -.62, .15, .74, .42, GREEN)
            s = math.copysign(1, x)
            furniture_light.chair(m, s * 6.55, y + .5, 0, 90 * -s + 180, "#4a2c1c", stuff="varnish")
        street.queue_rope(m, ((-4.6, -2.3, 0), (-3., -2.3, 0), (-1.4, -2.3, 0), (.2, -2.3, 0))), street.queue_rope(m, ((-4.6, -1.1, 0), (-3., -1.1, 0), (-1.4, -1.1, 0)))
        writing_table(m, 1.3, .6), lector(m, -7.85, 7.3)
        for x, y, kind in ((8.1, 8.9, "areca"), (8.1, 6.0, "areca"), (-8.1, 4.6, "areca"), (-8.1, -2.6, "fern")):
            with m.at(x, y):
                gardens.potted(m, kind, None, .46, .42)
        rooms.stool(m, 7.9, 7.5, .45)
    for x, z in ((3.5, 2.5), (10., 2.5)):
        with inner(m, -HALF):
            rooms.frame(m, x, z, 1.1, .8)
    with inner(m, HALF), m.at(8., 0, 2.5):
        box(m, "varnish", (-.7, -.03, -.45), (.7, 0, .45), bevel=.01, hide="f", tint=WOOD)
        letters.flat(m, "gloss", [("#e6c05e", letters.moved(letters.lay("PRESTAMOS", "roman", fit=(1.1, .16)), 0, .18)), ("#e6c05e", letters.moved(letters.lay("con paciencia", "script", fit=(.9, .2)), 0, -.15))], -.032)


def writing_table(m, x, y):
    """A round table of marble on a brass foot, with slips and two pens on chains."""
    lathe(m, "brass", [(0, 0), (.32, 0), (.32, .03), (.07, .08), (.05, .2), (.06, .85), (.16, .98), (0, .98)], x, y, seg=18, tint=GOLD)
    lathe(m, "marble", [(0, .98), (.6, .98), (.62, 1.), (.62, 1.02), (.6, 1.035), (0, 1.035)], x, y, seg=26, limit=40, tint="#e0d9c8")
    for k in range(9):
        a, r = m.rnd(0, 360), m.rnd(.1, .42)
        with m.at(x + r * math.cos(a), y + r * math.sin(a), 1.037 + .0008 * k, turn=a):
            m.quads("smooth", [[(-.05, -.09, 0), (.05, -.09, 0), (.05, .09, 0), (-.05, .09, 0)]], tint=m.pick(("#f3efe2", "#efe6c0", "#d8e2dc")))


def lector(m, x, y):
    """The platform from which a man read novels to two hundred cigar rollers. The bank kept it, with its chair and its rail, and ropes it off."""
    box(m, "varnish", (x - .75, y - .8, 0), (x + .75, y + .8, .42), bevel=.02, cut=.8, hide="bl", tint=WOOD)
    for px, py in ((.68, -.73), (.68, .73), (-.7, .73), (.68, 0)):
        rod(m, "varnish", (x + px, y + py, .42), (x + px, y + py, 1.3), .025, 7, tint="#5d3925")
    for a, b in (((.68, -.73), (.68, .73)), ((.68, .73), (-.7, .73))):
        box(m, "varnish", (x + min(a[0], b[0]) - .03, y + min(a[1], b[1]) - .03, 1.28), (x + max(a[0], b[0]) + .03, y + max(a[1], b[1]) + .03, 1.33), bevel=.012, tint="#5d3925")
    furniture_light.chair(m, x - .15, y, .42, 90, "#5d3925", stuff="varnish")
    with m.at(x + .69, y, 0, turn=90):
        box(m, "brass", (-.36, -.085, .1), (.36, -.07, .32), bevel=.003, tint=GOLD)
        letters.flat(m, "paint", [("#3a2410", letters.lay("LA TRIBUNA DEL LECTOR|1911", "roman", fit=(.64, .13), fine=.04))], -.088)


# upstairs -----------------------------------------------------------------------------------------------------

def upstairs(m, z0=5.3, z1=10.2, deep=4.):
    """Three offices over the street and the wall behind them. One sees them through the holes, lit by the sky."""
    m.quads("stucco", [[(HALF, FRONT, HIGH), (-HALF, FRONT, HIGH), (-HALF, FRONT, z0), (HALF, FRONT, z0)]], tint="#a59f8f")
    floor(m, "varnish", [(-HALF, deep), (HALF, deep), (HALF, FRONT), (-HALF, FRONT)], z0, cut=1.5, tint="#6b452d")
    floor(m, "smooth", [(-HALF, deep), (HALF, deep), (HALF, FRONT), (-HALF, FRONT)], z1, cut=1.5, flip=True, tint="#cfc6ae")
    tones = ("#b9a67c", "#93a79a", "#b98d78")
    for (x0, x1), tint in zip(((-HALF, -2.7), (-2.6, 2.6), (2.7, HALF)), tones):
        with m.along((x1, deep), (x0, deep)):
            w = x1 - x0
            panel(m, "smooth", [(0, z0), (w, z0), (w, z1), (0, z1)], tint=tint, cut=1.2)
            box(m, "varnish", (w / 2 - .5, -.04, z0), (w / 2 + .5, 0, z0 + 2.2), bevel=.012, hide="f", tint=WOOD)
            rooms.frame(m, w * .84, z0 + 1.7, .8, .6), mouldings.moulding(m, [(0, 0), (w, 0)], "base", z0, .18, .03, joint=0, stuff="varnish", tint=WOOD)
        for a, b in (((x0, deep), (x0, FRONT)), ((x1, FRONT), (x1, deep))):
            with m.along(a, b):
                panel(m, "smooth", [(0, z0), (5.5, z0), (5.5, z1), (0, z1)], tint=tint, cut=1.2)
    for s in (-1, 1):
        box(m, "smooth", (s * 2.65 - .05, FRONT - .01, z0), (s * 2.65 + .05, FRONT, z1), bevel=0, hide="klrtb", tint="#9a9384")
    with m.at(0, 0, z0):
        for x, y, t in ((-6.6, 6.7, -90), (-4.4, 5.6, 180), (.6, 6.6, 200), (6.4, 6.3, 90)):
            with m.at(x, y, turn=t):
                rooms.desk(m, 0, 0, 1.5), rooms.lamp(m, -.6, .1, .74, .4, GREEN)
        for x, tone in ((-7.9, "#6f7a6c"), (-7.3, "#6f7a6c"), (1.9, "#8a8475"), (7.9, "#6f7a6c"), (7.3, "#8a8475")):
            drawers(m, x, deep + .3, tone)
        furniture.shelving(m, -3.1, 7.4, 0, 1.8, 2., .36, 5, 90, goods=(("carton",), ("book",), ("book", "carton"), ("carton",)), plain=True)
        for x in (-5.6, 0, 5.6):
            rooms.pendant(m, x, 7., 2.9, 2., .2, GREEN, lights=False)


def drawers(m, x, y, tint):
    """A cabinet for files."""
    box(m, "paint", (x - .25, y - .28, 0), (x + .25, y + .28, 1.35), bevel=.01, hide="b", tint=tint)
    for k in range(4):
        box(m, "paint", (x - .22, y + .28, .06 + .32 * k), (x + .22, y + .295, .35 + .32 * k), bevel=.005, hide="k", tint=tint), box(m, "steel", (x - .06, y + .295, .25 + .32 * k), (x + .06, y + .315, .27 + .32 * k), bevel=0)

"""La Perleria: where the divers of Isla Rosa bring what they have found. Plaster the colour of the inside of a shell, navy round every opening because navy keeps the eye, and
on the parapet a scallop of plaster that holds a milk glass pearl. The pearl is lit when the office will buy after dark.

The body runs x -7 to 7 and y -5 to 3.2 on a plinth of coral stone, the porch from there to y 5. In the frame of the front wall x goes from 0 at the viewer's left to 14."""
import math

import numpy as np

from parts import cloth, doors, fittings, furniture, gardens, household, lamps, modern, porch, roofs, rooftop, rooms, screens, signs, signs_more, stone, walls, wear, wheels
from parts.beach import mask
from parts.household_more import telescope
from parts.shells import conch
from parts.windows import Window
from shop import letters
from shop.colour import mix
from shop.outline import arc, circle
from shop.solids import beam, box, floor, lathe, panel, plate, rod, sweep, tube

from .rosa_big_bits import limewash
from .rosa_big_shells import crown, midden
from .rosa_big_yard import shell_table, washing_line

HALF, BACK, FRONT, EDGE = 7., -5., 3.2, 5.          # the walls, and where the porch ends
LOW, FLAT, TOP = .35, 4.5, 4.92                     # the floor, the roof behind its parapet, the top of the parapet
NACRE, NAVY, GOLD, DADO = "#e6cdc6", "#2c3f5c", "#d2a545", "#5c8086"
COUNTER, WINDOW = (1.875, 1.2, 3.375, 2.4), (10.625, 1.2, 12.125, 2.4)          # where pearls are passed in, and the other window
DOOR = (6.4, LOW, 7.6, LOW + 2.2)
YARD = (9.97, LOW, 10.93, LOW + 2.1)                # the door to the yard, seen from the back
ROOM = (.9, -1., HALF - .32, FRONT - .32)           # the one room that is built: x0, y0, x1, y1

COPING = [(-.31, -.04), (-.02, -.05), (.06, .0), (.06, .07), (-.03, .12), (-.22, .12), (-.31, .06)]          # how the parapet's cap is moulded: out from the wall's face, and up


def office(m):
    m.under = "spallbrick"
    shell(m), plinth(m), roof(m)
    crown(m, 0, FRONT, TOP + .1)
    porch_roof(m)
    counter_window(m), other_window(m), entrance(m), name(m)
    inside(m)
    on_the_porch(m)
    left_end(m), right_end(m), behind(m), on_the_roof(m)


# walls --------------------------------------------------------------------------------------------------------

def shell(m):
    """Four rendered walls, a dado against dirty hands and wet sandals, streaks under the coping."""
    backs = [(x - .5, 1.3, x + .5, 2.4) for x in (1.75, 5.25, 8.3, 12.6)] + [YARD]
    for a, b, holes in (((HALF, FRONT), (-HALF, FRONT), [COUNTER, WINDOW, DOOR]), ((-HALF, FRONT), (-HALF, BACK), []), ((-HALF, BACK), (HALF, BACK), backs), ((HALF, BACK), (HALF, FRONT), [])):
        long = math.dist(a, b)
        with m.along(a, b):
            walls.render(m, walls.slab(long, TOP - LOW, LOW), holes, NACRE, "stucco", .7)
            around = [(h[0] - .16, h[2] + .16) for h in holes]
            for x0, x1 in wear.free(0, long, around):
                limewash(m, x0, x1, LOW, 1.28, DADO, .93)
                plate(m, "wallpaint", [(x0, 1.31), (x1, 1.31), (x1, 1.37), (x0, 1.37)], .004, y=-.004, tint=NAVY)
            for h in holes:
                if h[1] > LOW:
                    limewash(m, h[0] - .16, h[2] + .16, LOW, min(1.28, h[1] - .09), DADO, .93)
            wear.band(m, "streaks", 0, long, TOP - .02, 1.3, .75, holes=holes)
            wear.band(m, "splash", 0, long, LOW, .5, .7, holes=holes)
            stone.quoins(m, 0, LOW, 4.35, 1, .62, .36, .4, .045, plain=True, stuff="smooth", tint="white", age=.6)


def plinth(m):
    """Coral stone under walls and porch, a stone lip, and two steps where everybody walks."""
    for a, b in (((HALF + .1, EDGE), (-HALF - .1, EDGE)), ((-HALF - .1, EDGE), (-HALF - .1, BACK - .1)), ((-HALF - .1, BACK - .1), (HALF + .1, BACK - .1)), ((HALF + .1, BACK - .1), (HALF + .1, EDGE))):
        with m.along(a, b):
            m.still = True
            walls.render(m, walls.slab(math.dist(a, b), LOW + .95, -1), (), None, "coral", 0)
            m.still = False
            wear.band(m, "splash", 0, math.dist(a, b), 0, .3, .8)
    floor(m, "saltillo", [(-HALF - .1, FRONT - .02), (HALF + .1, FRONT - .02), (HALF + .1, EDGE - .24), (-HALF - .1, EDGE - .24)], LOW, cut=1.5)
    box(m, "stone", (-HALF - .13, EDGE - .26, LOW - .1), (HALF + .13, EDGE + .03, LOW + .012), bevel=.02, cut=2., tint="bone")
    for s, (x0, x1) in ((1, (HALF, HALF + .13)), (-1, (-HALF - .13, -HALF))):
        box(m, "stone", (x0, BACK - .13, LOW - .1), (x1, EDGE - .26, LOW + .012), bevel=.02, cut=2., tint="bone")
    box(m, "stone", (-HALF, BACK - .13, LOW - .1), (HALF, BACK, LOW + .012), bevel=.02, cut=2., tint="bone")
    for k, half in enumerate((1.25, 1.55)):
        box(m, "stone", (-half, EDGE, -.4 - .02 * k), (half, EDGE + .28 * (k + 1), LOW - .17 * k - .15), bevel=.025, cut=1.2, tint="bone", hide="b")


def roof(m):
    """Felt painted silver behind a parapet with a fat plaster coping."""
    floor(m, "membrane", [(-HALF + .25, BACK + .25), (HALF - .25, BACK + .25), (HALF - .25, FRONT - .25), (-HALF + .25, FRONT - .25)], FLAT, cut=2., tint="#cfcdc4")
    path = [(HALF, FRONT), (-HALF, FRONT), (-HALF, BACK), (HALF, BACK)]
    for a, b in zip(path, path[1:] + path[:1]):
        long = math.dist(a, b)
        with m.along(a, b):
            panel(m, "stucco", [(.25, FLAT), (long - .25, FLAT), (long - .25, TOP), (.25, TOP)], (), .25, 1.5, flip=True, tint="#d8c4bd")
    sweep(m, "smooth", COPING, [(x, y, TOP) for x, y in path], up=(0, 0, 1), closed=True, cut=2.5, tint="white")
    for x in (2.75, 11.6):          # spouts
        with m.along((-HALF, BACK), (HALF, BACK)):
            box(m, "terracotta", (x - .08, -.28, FLAT - .1), (x + .08, .02, FLAT), bevel=.01)
            wear.stain(m, "drip", x, FLAT - .1, .5, 2.6, .9), wear.stain(m, "moss", x, 1.2, .7, .9, .6)


# the porch ----------------------------------------------------------------------------------------------------

def porch_roof(m):
    """Tin the green of an oyster's outside on four painted posts, with sawn boards along its edge."""
    tin = roofs.Style("crimp", tint="#7f9d92", trim="white", under="haint", age=.75, plain=True, sawn="scallop")
    with m.at(0, (FRONT + EDGE) / 2, 0):
        roofs.shed(m, 2 * HALF + .1, EDGE - FRONT, 3.37, 3.77, tin, over=.16, side=.08)
    for x in (-6.8, -2.27, 2.27, 6.8):
        porch.column(m, x, 4.82, LOW, 3.12, "chamfer", .22, "white")
        for s in (-1, 1):
            if abs(x + s) < HALF:
                tube(m, "paint", [(x + s * .1, 4.82, 2.62), (x + s * .18, 4.82, 2.86), (x + s * .46, 4.82, 3.1)], .035, 5, tint=NAVY)
    beam(m, "paint", (-HALF, 4.82, 3.2), (HALF, 4.82, 3.2), .14, .18, cut=3., bevel=.006, tint="white")


def on_the_porch(m):
    """What waits there: the lookout's rocker with the long glass beside it, a bench for the queue, the bicycle, the oysters."""
    with m.at(5.8, 4.1, LOW, turn=18):
        furniture.rocking_chair(m, tint="#54786f", pad="mustard")
    telescope(m, 5.1, 4.45, LOW, -12, high=1.25)
    with m.at(4.95, 3.55, LOW):
        household.crate(m, 0, 0, 0, 8), lamps.hurricane(m, .1, .02, .34, tint=NAVY, lights=False)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        bench(m, 9.9, 12.9)
        for x in (4.05, 9.1):
            lamps.bulkhead(m, x, 0, 2.75, tint="bottle", age=.5)
        for k, (x, tone) in enumerate(((8.35, "aqua"), (8.75, "#2b2f33"), (9.2, "coral"))):
            fittings.hook(m, x, 0, 1.95 - .04 * (k == 1)), mask(m, x, 1.9 - .04 * (k == 1), -.03, tint=tone)
        belt(m, 9.55, 1.95)
    for x, y, turn, much in ((1.45, 3.65, 10, 1.), (1.95, 3.62, -14, .7), (1.7, 4.05, 30, .4)):
        oysters(m, x, y, turn, much)
    wheels.bicycle(m, -6.1, 4.45, LOW, 4, "#a5473c", basket="wicker", rust=.6, lean=8, plain=True)
    lamps.globe(m, 0, 4.1, 3.5, .12, drop=.12, tint="gold")
    with m.at(-2.27, 4.62, LOW):
        gardens.potted(m, "fern", wide=.34)
    with m.at(3.05, 4.66, LOW):
        gardens.potted(m, "aloe", wide=.3)


def bench(m, x0, x1):
    """A bench built with the wall, its seat in tiles that came from a wreck."""
    box(m, "stucco", (x0, -.46, LOW), (x1, 0, LOW + .4), bevel=.02, cut=1., hide="fb", tint=NACRE)
    box(m, "azulejo", (x0 - .03, -.49, LOW + .4), (x1 + .03, 0, LOW + .46), bevel=.01, cut=1., hide="f")


def belt(m, x, z):
    """Lead weights on a strap."""
    tube(m, "rubber", [(x - .05, -.02, z), (x - .09, -.04, z - .35), (x, -.05, z - .62), (x + .09, -.04, z - .35), (x + .05, -.02, z)], .018, 5, tint="black")
    for dx, dz in ((-.09, .3), (-.07, .46), (.02, .6), (.085, .42)):
        box(m, "iron", (x + dx - .045, -.1, z - dz - .05), (x + dx + .045, -.03, z - dz + .05), bevel=.014, tint="#70757a")


def oysters(m, x, y, turn, much):
    """A splint basket of shell, rough side and bright side."""
    with m.at(x, y, LOW, turn=turn):
        lathe(m, "wicker", [(.17, 0), (.24, .3), (.255, .31), (.235, .31), (.155 + .055 * much, .24 * much), (0, .24 * much + .03)], seg=12, limit=50, tint="tan")
        for k in range(int(16 * much)):
            a, d = m.rnd(0, math.tau), .19 * m.rnd() ** .5
            valve(m, d * math.cos(a), d * math.sin(a), .26 * much + (.2 - d) * .35, .07)


def valve(m, x, y, z, r):
    """Half an oyster, its inside up as often as not."""
    bright = m.chance(.55)
    with m.at(x, y, z, turn=m.rnd(0, 360), tip=m.rnd(-35, 35), lean=m.rnd(-25, 25) + 180 * (not bright)):
        ring = circle(1, 7) * (r * 1.2, r * .85) * np.array([[m.rnd(.85, 1.15)] for _ in range(7)])
        p = np.concatenate([[(0, 0, -.012)], np.c_[ring, np.zeros(7)]])
        fan = [(0, 1 + k, 1 + (k + 1) % 7) for k in range(7)]
        m.put("smooth" if bright else "stone", p, fan, np.tile((0, 0, 1.), (8, 1)), None, tint=m.pick(("#eadfe2", "#d9d6e2", "#f0e4dc")) if bright else "#8c8478")
        m.put("stone", np.concatenate([p[:1] - (0, 0, .012), p[1:]]), [f[::-1] for f in fan], np.tile((0, 0, -1.), (8, 1)), None, tint="#857d72")


# openings -----------------------------------------------------------------------------------------------------

def counter_window(m):
    """The window where pearls are passed in: a marble sill a hand deep, bars with a slot under them, and a pair of shutters with the office's mark."""
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        x0, z0, x1, z1 = COUNTER
        walls.reveals(m, [COUNTER], .33, "stucco", NACRE, sides="lrt")
        with m.at((x0 + x1) / 2, 0, z0):
            doors.around(m, doors.Door(x1 - x0, z1 - z0, trim=NAVY, case="band", wide=.13, through=True), sill=False)
            box(m, "marble", (-.95, -.42, -.07), (.95, .36, .012), bevel=.014, tint="#ece7e2")
            for s in (-.72, .72):
                plate(m, "stone", [(s - .05, -.4), (s + .05, -.4), (s + .05, -.07), (s - .05, -.07)], .3, y=-.3, tint="white")
            for x in np.linspace(-.66, .66, 11):
                rod(m, "iron", (x, .09, .24 if abs(x) < .45 else 0), (x, .09, 1.2), .0095, 6, end="none", tint="black")
            for z, half in ((.24, .75), (.95, .75)):
                beam(m, "iron", (-half, .09, z), (half, .09, z), .034, .012, up=(0, 0, 1), bevel=0, tint="black")
            for k in range(5):
                x = -.528 + k * .264
                tube(m, "iron", np.c_[arc(.1, -60, 240, 8, x, 1.07)[:, :1], np.full(9, .085), arc(.1, -60, 240, 8, x, 1.07)[:, 1:]], .006, 4, tint="black")
            velvet(m)
        for s, hinge in ((-1, x0 - .13), (1, x1 + .13)):          # shutters folded back on the wall
            leaf(m, hinge, s, z0, .74, z1 - z0)
        tariff(m, 5.36, 1.8)


def velvet(m):
    """The tray, with this morning's: two good ones and a dozen that will be buttons."""
    box(m, "varnish", (-.3, -.33, .012), (.06, -.07, .035), bevel=.004), box(m, "canvas", (-.28, -.31, .035), (.04, -.09, .038), bevel=0, tint="#3b2346")
    for k in range(11):
        r = .012 if k < 2 else m.rnd(.005, .008)
        lathe(m, "gloss", [(0, -r), (r * .8, -r * .6), (r, 0), (r * .8, r * .6), (0, r)], m.rnd(-.26, .02), m.rnd(-.29, -.11), .04 + r, 6, limit=179, tint=m.pick(("#f6efe9", "#eadbe0", "#cfd3dd")))


def leaf(m, hinge, s, z, w, h):
    """A board shutter open against the wall, half the mark on each."""
    with m.at(hinge + s * (w / 2 + .01), -.03, z):
        for k in range(4):
            x = -w / 2 + (k + .5) * w / 4
            beam(m, "paint", (x, 0, 0), (x, 0, h), w / 4 - .004, .03, up=(0, -1, 0), bevel=.004, tint=NAVY, vary=.08)
        for at in (.16, h - .16):
            beam(m, "paint", (-w / 2 + .02, -.028, at), (w / 2 - .02, -.028, at), .1, .026, up=(0, -1, 0), bevel=.003, tint=NAVY)
        letters.flat(m, "paint", [("#e9d9cf", [[circle(.13, 14, 0, h / 2)]]), (NAVY, [[circle(.1, 14, 0, h / 2)]]), (GOLD, [[circle(.05, 10, 0, h / 2)]])], -.018)


def tariff(m, x, z):
    """What he pays, in chalk, so that it can be changed."""
    signs_more.chalkboard(m, (("SE COMPRA PERLA", "butter"), ("redonda | 90", "chalk"), ("botón | 35", "chalk"), ("barroca | 12", "chalk"), ("concha | 4", "aqua")), x, z, .86, 1.02)


def other_window(m):
    """The bookkeeper's, which is never opened, behind iron that swells."""
    with m.along((HALF, FRONT), (-HALF, FRONT)), m.at((WINDOW[0] + WINDOW[2]) / 2, 0, WINDOW[1]):
        Window(1.5, 1.2, "casement", panes=(1, 2), trim=NAVY, sash="white", case="band", wide=.13, deep=.16, room="office", shutters=None, extra=screens.grille(.16, "scrolls", .15)).draw(m)


def entrance(m):
    """Two leaves of planks under studs, and a hole to look through before anybody is let in."""
    with m.along((HALF, FRONT), (-HALF, FRONT)), m.at(7., 0, LOW):
        doors.Door(1.2, 2.2, "panel", NAVY, double=True, trim="white", case="band", wide=.16, deep=.24, step=False, knob="brass").draw(m)
        for s in (-1, 1):
            for z in (.35, .62, 1.55, 1.82):
                for k in range(3):
                    rod(m, "brass", (s * (.16 + k * .14), .128, z), (s * (.16 + k * .14), .108, z), .016, 6, tint=GOLD)
        box(m, "brass", (-.36, .1, 1.34), (-.2, .13, 1.44), bevel=.006, tint=GOLD)
        with m.at(1.06, 0, 1.45):
            signs.lettered(m, (("ABIERTO", "roman", NAVY, 0, .06, .3, .07), ("hasta que baje el sol", "hand", "#9d3b31", 0, -.05, .34, .07)), .42, .26, rim=NAVY, thick=.02)


def name(m):
    """A navy field in the plaster over the porch, and brass letters polished by the wind."""
    with m.along((HALF, FRONT), (-HALF, FRONT)), m.at(7., 0, 4.37):
        shape = np.array([(-3.35, -.27), (3.35, -.27), (3.52, 0), (3.35, .27), (-3.35, .27), (-3.52, 0)])
        plate(m, "smooth", shape * (1.02, 1.16), .03, y=-.03, tint="white"), plate(m, "wallpaint", shape, .012, y=-.042, tint=NAVY)
        with m.at(0, -.042, 0):
            signs.raised(m, "LA PERLERÍA", .36, 0, 0, "roman", tint=GOLD, deep=.03, off=.012, rust=0)
            for s in (-1, 1):
                letters.flat(m, "paint", [(GOLD, [[circle(.07, 12, s * 3.1, 0)]]), ("#f1e6de", [[circle(.05, 12, s * 3.1, 0)]])], -.004)
        wear.patches(m, "chips", -3.3, 3.3, -.25, .25, .25, -.044, big=.5)


# the room -----------------------------------------------------------------------------------------------------

def inside(m):
    """What one sees between the bars: the desk with the balance, the old safe with its door open, ledgers, a fan."""
    x0, y0, x1, y1 = ROOM
    floor(m, "checker", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], LOW, cut=2.), floor(m, "smooth", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 3.5, flip=True, tint="white")
    for a, b, holes in (((x0, y0), (x1, y0), ()), ((x0, y1), (x0, y0), ()), ((x1, y0), (x1, y1), ()), ((x1, y1), (x0, y1), [(x1 - HALF + COUNTER[0] + .0008, 1.2, x1 - HALF + COUNTER[2] - .0008, 2.4)])):
        with m.along(b, a) if not holes else m.along(a, b):
            long = math.dist(a, b)
            for z0, z1, tint in ((LOW, 1.45, DADO), (1.45, 3.5, "#ecdccb")):
                hole = [(h[0], max(h[1], z0), h[2], min(h[3], z1)) for h in holes]
                panel(m, "smooth", walls.slab(long, z1 - z0, z0), hole, 0, 1.5, flip=bool(holes), tint=tint)
    with m.at(4.55, y0 + .42, LOW):
        safe(m)
    desk(m)
    with m.at(2.4, y0 + .3, 0, turn=180):
        rooms.shelves(m, -.75, .75, LOW, 2.6, 0, (("crock", "pile"), ("binder",), ("book",), ("jar", "bottle")), .28, plain=True)
    lamps.ceiling_fan(m, 3.7, 1.1, 3.5, tint="gold", wood="varnish", plain=True, lights=True)
    with m.at(5.75, y0 + .01, 2.2, turn=180):
        signs_more.notice(m, "map", 0, 0, .8)


def desk(m):
    """Under the window on his side: the balance, its box of weights, a loupe lamp, the book."""
    top = 1.1
    box(m, "varnish", (3.4, FRONT - .98, top - .05), (5.5, FRONT - .36, top), bevel=.01)
    for x in (3.5, 5.2):
        box(m, "varnish", (x, FRONT - .9, LOW), (x + .2, FRONT - .42, top - .05), bevel=.008)
    with m.at(4.5, FRONT - .58, top + .11):
        balance(m)
    box(m, "varnish", (4.32, FRONT - .7, top), (4.68, FRONT - .46, top + .11), bevel=.008)
    with m.at(3.85, FRONT - .66, top, turn=8):
        box(m, "canvas", (-.19, -.14, .002), (.19, .14, .034), bevel=.004, tint="#a53f37"), box(m, "smooth", (-.18, -.13, .037), (.18, .13, .047), bevel=0, tint="#f1ead9")
    rooms.lamp(m, 5.2, FRONT - .68, top, .42, NAVY, .13)
    with m.at(4.5, 1.55, LOW):
        rooms.chair(m, turn=180)


def balance(m, high=.42):
    """Brass beam scales, one pan lower because somebody's pearl is in it."""
    lathe(m, "brass", [(.09, 0), (.085, .015), (.03, .03), (.012, .06), (.01, high), (.018, high + .02), (0, high + .045)], seg=10, limit=50, tint=GOLD)
    a, b = np.array((-.2, 0, high - .022)), np.array((.2, 0, high + .022))
    beam(m, "brass", a, b, .016, .01, bevel=0, tint=GOLD)
    for end in (a, b):
        pan = end - (0, 0, .27)
        for t in (90, 210, 330):
            rim = pan + np.array((math.cos(math.radians(t)), math.sin(math.radians(t)), 0)) * .07
            rod(m, "brass", end, rim, .0022, 3, end="none", tint=GOLD)
        lathe(m, "brass", [(0, -.02), (.05, -.012), (.074, 0), (.07, .003), (.045, -.007), (0, -.014)], *pan, 10, limit=60, tint=GOLD)
    lathe(m, "gloss", [(0, 0), (.014, .014), (0, .028)], *(a - (0, 0, .283)), 6, limit=179, tint="#f6efe9")


def safe(m, w=.96, d=.72, h=1.45):
    """An old safe with its door open, the gold lines still on it. Inside: drawers, bank notes, two velvet rolls."""
    look = dict(tint="#2f3f3a")
    for s in (-1, 1):
        box(m, "steel", (s * w / 2 - (.09 if s > 0 else 0), -d / 2, .1), (s * w / 2 + (.09 if s < 0 else 0), d / 2, h), bevel=.012, **look)
        lathe(m, "iron", [(0, 0), (.05, 0), (.05, .1), (0, .1)], s * .38, .22, 0, 8, tint="black"), lathe(m, "iron", [(0, 0), (.05, 0), (.05, .1), (0, .1)], s * .38, -.22, 0, 8, tint="black")
    box(m, "steel", (-w / 2, -d / 2, .1), (w / 2, d / 2, .19), bevel=.01, **look), box(m, "steel", (-w / 2 - .02, -d / 2, h - .09), (w / 2 + .02, d / 2 + .02, h + .02), bevel=.014, **look)
    box(m, "steel", (-w / 2 + .05, -d / 2 + .02, .15), (w / 2 - .05, -d / 2 + .06, h - .05), bevel=0, tint="#8f5a3a")
    for z in (.5, .82):
        box(m, "varnish", (-.4, -.3, z), (.4, .28, z + .025), bevel=0)
    for k in range(4):
        x = -.3 + k * .2
        box(m, "varnish", (x - .09, .12, .22), (x + .09, .27, .48), bevel=.006, tint="#9a5a34"), rod(m, "brass", (x, .27, .35), (x, .295, .35), .014, 6, tint=GOLD)
    for k in range(5):
        box(m, "smooth", (-.33 + k * .13, .02, .525), (-.22 + k * .13, .22, .56 + .02 * (k % 3)), bevel=0, tint="#8fa583", vary=.08)
    for x in (-.2, .15):
        rod(m, "canvas", (x - .13, .12, .9), (x + .13, .12, .9), .05, 8, tint="#5b2f5e")
    with m.at(-w / 2, d / 2 + .01, 0, turn=112):
        safe_door(m, w, h, look)


def safe_door(m, w, h, look):
    """A hand thick, with a wheel and three bolts that are out."""
    box(m, "steel", (0, 0, .2), (w - .04, .1, h - .1), bevel=.012, **look), box(m, "steel", (.07, -.05, .27), (w - .11, 0, h - .17), bevel=.01, tint="#8a8f8c")
    for a, b in (((.06, .104, .26), (w - .1, .104, .26)), ((.06, .104, h - .16), (w - .1, .104, h - .16)), ((.06, .104, .26), (.06, .104, h - .16)), ((w - .1, .104, .26), (w - .1, .104, h - .16))):
        beam(m, "brass", a, b, .012, .004, up=(0, 1, 0), bevel=0, tint=GOLD)
    for t in (0, 60, 120):
        c, s = math.cos(math.radians(t)) * .12, math.sin(math.radians(t)) * .12
        rod(m, "brass", (.45 - c, .15, .8 - s), (.45 + c, .15, .8 + s), .011, 5, tint=GOLD)
    for z in (.45, .8, 1.1):
        rod(m, "chrome", (w - .1, -.02, z), (w - .03, -.02, z), .02, 6)


# the other sides ----------------------------------------------------------------------------------------------

def left_end(m):
    """An advertisement that was painted the year the pearl came back, as large as the wall, and has been fading since."""
    with m.along((HALF, BACK), (HALF, FRONT)):
        with m.at(4.1, 0, 2.72):
            field = np.array([(-3.3, -1.2), (3.3, -1.2), (3.3, 1.35), (-3.3, 1.35)])
            letters.flat(m, "wallpaint", [(NAVY, [[field]]), ("#dccfc2", [[field * .965 + (0, .003)]]), (mix(NAVY, "#7fa6ad", .55), [[field * .945 + (0, .004)]])], -.004, fade=.95)
            advert(m)
        for z0, z1 in ((1.42, 1.66), (3.72, 4.15)):          # it scales off along its edges, where nobody wrote
            wear.patches(m, "chips", .7, 7.5, z0, z1, .5, -.01, big=.7)
        wear.patches(m, "spall", .85, 1.7, 1.45, 2.3, .9, -.012, big=.8)
        wear.band(m, "streaks", .6, 7.6, 4.1, 1.5, .6, -.014)
        rooftop.runs(m, ((.35, 0, LOW), (.35, 0, 3.), (.35, 0, TOP - .1)), 2)
    midden(m, 7.1, -3.9, .62, 52), midden(m, 7.1, -3.1, .55, 40)


def advert(m):
    """A hand, a shell, a pearl, and what he says about his scales."""
    shell = [(.0, -.62)] + [(math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r - .28) for a in range(-28, 210, 7) for r in [.78 + .035 * math.cos(math.radians(a) * 20)]]
    ribs = [np.array([(0 - .012, -.55), (.012, -.55), (math.cos(a) * .7 + .02, math.sin(a) * .7 - .28), (math.cos(a) * .7 - .02, math.sin(a) * .7 - .28)]) for a in np.radians(np.arange(8, 180, 20.5))]
    with m.at(-2.1, 0, .1):
        letters.flat(m, "wallpaint", [("#efd9cf", [[np.array(shell)]]), ("#c98f8b", [[q] for q in ribs]), ("#fbf4ec", [[circle(.25, 18, 0, -.1)]]), ("#ffffff", [[circle(.07, 9, -.08, -.02)]])], -.008, fade=.96)
    lines = (("COMPRAMOS", "slab", "#f2e3c9", .85, .78, 3.7, .48), ("PERLA Y CONCHA", "slab", "#e9bd62", .85, .2, 3.9, .36), ("el peso exacto de toda la isla", "hand", "#f2e3c9", .85, -.33, 3.6, .36), ("DESDE 1934", "roman", "#e7b9ae", .85, -.82, 2., .24))
    for text, font, paint, x, z, wide, high in lines:
        letters.flat(m, "wallpaint", [(paint, letters.moved(letters.lay(text, font, high, fit=wide, fine=.03), x, z))], -.009, fade=.995 if font in ("hand", "roman") else .975)


def right_end(m):
    """The side for the boats' gear: lines and a net bag on hooks, what the divers wear hung up to dry, conchs on a shelf of the plinth."""
    with m.along((-HALF, FRONT), (-HALF, BACK)):
        modern.aircon(m, 5.9, 2.5)
        fittings.meter(m, 7.4, 0, 1.6, TOP - .2, plain=True, head=False)
        for x, z, size, turns, tint in ((1.15, 2.5, 1., 4, "#c9b48a"), (1.72, 2.25, .62, 2, "#c5683f"), (2.1, 2.5, .8, 3, "#9bb0ae")):
            fittings.hook(m, x, 0, z + .05, age=.8), loops(m, x, z, tint, size, turns)
        washing_line(m, 2.75, 5.2, 2.72)
        signs_more.painted(m, "LA PERLERÍA", 4.1, 3.75, .5, "roman", NAVY, left=.93)
        gardens.weeds(m, 7.8, .4, plain=True)
    for k in range(3):
        conch(m, -7.35, 1.2 - .5 * k, 0, m.rnd(0, 360), .26, 0)


def loops(m, x, z, tint, size=1., turns=3):
    """A diver's line, coiled over a hook."""
    for k in range(turns):
        a = np.radians(np.linspace(90, 450, 13))
        r = size * (.2 - .016 * k)
        tube(m, "rope", np.stack([x + np.cos(a) * r * .55, np.full(13, -.05 - .018 * k), z - r * 1.5 + np.sin(a) * r * 1.5], -1), .011, 4, tint=tint)


def behind(m):
    """The door to the yard, four barred windows, two with their boards shut, and the table where shell is sorted for the button makers."""
    with m.along((-HALF, BACK), (HALF, BACK)):
        for k, x in enumerate((1.75, 5.25, 8.3, 12.6)):
            with m.at(x, 0, 1.3):
                if k in (1, 2):
                    Window(1., 1.1, "jalousie", trim="white", case="band", wide=.1, deep=.14, room="boxes", plain=True, extra=screens.grille(0, "plain", .14)).draw(m)
                else:
                    Window(1., 1.1, "casement", trim="white", case="band", wide=.1, deep=.14, shutters="board", shade=NAVY, shut="lr", plain=True).draw(m)
        rooftop.split(m, 3.5, 2.85)
        yard_door(m), shell_table(m, 5.25)
        with m.at(6.85, 0, LOW):
            rooftop.ladder(m, TOP - LOW, kind="steel", over=.8, tint="#8d9290")
        fittings.downpipe(m, 13.72, 0, .1, 4.2, out=.14, plain=True)
        gardens.weeds(m, 14., .5, plain=True)
        for k, (x, tint) in enumerate(((2.9, "#9aa39b"), (3.55, "#8d5a3a"))):
            lathe(m, "steel", [(0, 0), (.29, 0), (.29, .28), (.3, .3), (.29, .32), (.29, .58), (.3, .6), (.29, .62), (.29, .88), (0, .87)], x, -.34, 0, 14, limit=40, tint=tint)


def yard_door(m):
    """Where the divers bring the sacks in: planks behind an iron strap, a lamp over it, a landing with a step at its side."""
    mid = (YARD[0] + YARD[2]) / 2
    with m.at(mid, 0, LOW):
        doors.Door(YARD[2] - YARD[0], YARD[3] - YARD[1], "plank", NAVY, trim="white", case="band", wide=.12, deep=.2, step=False, plain=True).draw(m)
    box(m, "stone", (mid - .7, -.68, -.3), (mid + .7, -.1, LOW - .005), bevel=.02, cut=1., tint="bone", hide="b")
    box(m, "stone", (mid - 1.05, -.66, -.3), (mid - .68, -.13, LOW - .18), bevel=.02, cut=1., tint="bone", hide="br")
    lamps.bulkhead(m, mid, 0, 2.85, tint="bottle", age=.7)
    signs_more.painted(m, "ENTREGA DE CONCHA", mid, 3.25, .17, "block", NAVY, left=.97)
    for k in range(3):
        cloth.sack(m, mid + 1.15 + .2 * k - .25 * (k == 2), -.34 - .12 * (k == 1), .18 * k, .6, .34, .2, 8 - 9 * k, "#d8cdb4", "burlap", plain=True)


def on_the_roof(m):
    """Where the lookout sits at night: a chair, an umbrella off the beach, a tank, a dish."""
    with m.at(4.3, 1.1, FLAT):
        furniture.umbrella(m, 0, 0, 0, 1.1, 1.95, tints=(NAVY, "#e8d7c8"), plain=True, lean=6)
        household.crate(m, -.55, .3, 0, 12)
        rooms.chair(m, .1, .35, 180, "gloss", "coral")
    with m.at(-4.2, -2.6, FLAT):
        rooftop.tank(m, "poly", .62, 1.1, .35, tint="#4a5a66")
    with m.at(-1.2, -3.2, FLAT):
        rooftop.dish(m, aim=150, on="tar")
    with m.at(2.5, -2.5, FLAT):
        rooftop.hatch(m)

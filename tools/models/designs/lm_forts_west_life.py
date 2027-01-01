"""Who keeps Fort West Martini: the garden club. Its board and flag on the street, orchids on staging in the first gun room, hives on the bank, a wedding's chairs."""
import math

import numpy as np

from parts import animals, fittings, furniture_light, gardens, household_more, lamps, military_more, signs, signs_more, wheels
from parts.doors import Door
from parts.props import prop
from parts.windows import Window
from shop.solids import beam, box, lathe, post, rod, tube

from .lm_forts_brick import Arch

IRON = "#22252a"
RED = "#8f3a33"


def iron(m, points, high=1.6, gap=.14, tint=IRON, posts=2.2, low=.12):
    """A plain iron fence along points (x, y, z): square bars between two rails. 60 triangles a metre."""
    for a, b in zip(points, points[1:]):
        a, b = (np.asarray(p, float) for p in (a, b))
        long = float(np.linalg.norm(b - a))
        n = max(1, round(long / gap))
        for j in range(n + 1):
            p, stout = a + (b - a) * j / n, j % max(1, round(posts / gap)) == 0 or j == n
            w, end = (.04, "flat") if stout else (.018, "none")
            beam(m, "iron", p + (0, 0, 0 if stout else low - .05), p + (0, 0, high + .06 * stout), w, w, bevel=0, cut=9, end=end, tint=tint, vary=0)
            if not stout:                                                                      # the thin ones are closed at their upper end only
                m.quads("iron", p + np.array([(-w / 2, -w / 2, high), (w / 2, -w / 2, high), (w / 2, w / 2, high), (-w / 2, w / 2, high)]), tint=tint)
        for z in (low, high - .14):
            beam(m, "iron", a + (0, 0, z), b + (0, 0, z), .035, .014, bevel=0, cut=9, end="none", tint=tint, vary=0)


def street(m):
    """The red kerb, white posts, the fence and the club's board."""
    for x0, x1 in ((1.7, 17.6), (-17.6, -1.7)):
        box(m, "concrete", (x0, 13.72, -.6), (x1, 13.95, .24), .02, hide="b", tint=RED, cut=.8)
        box(m, "soil", (x0, 12.05, -.3), (x1, 13.72, .1), 0, hide="bfklr")
    for x in (1.7, -1.7):
        box(m, "concrete", (x - .17, 13.5, -.6), (x + .17, 13.98, .95), .02, hide="b", tint="white")
        box(m, "concrete", (x - .11, 12.05, -.6), (x + .11, 13.5, .24), .02, hide="b", tint=RED)
    iron(m, [(1.75, 13.62, .2), (17.45, 13.62, .2)], 1.35), iron(m, [(-5.2, 13.62, .2), (-17.45, 13.62, .2)], 1.35)
    iron(m, [(17.45, 13.62, .2), (17.45, 12.1, .2)], 1.35), iron(m, [(-17.45, 13.62, .2), (-17.45, 12.1, .2)], 1.35)
    box(m, "concrete", (-1.6, 12.0, -.3), (1.6, 13.96, .05), .01, hide="b", tint="#b9b3a5")
    board(m)
    military_more.flagpole(m, 8.4, "flag_hueso", 1.3, x=-5.6, y=13.05, z=.1, stones=False)
    with m.along((17.5, 12.), (-17.5, 12.)):
        for x in (15.3, 19.72):
            lamps.coach_lantern(m, x, 0, 2.15, .34, age=.4, plain=x > 16)
    gate(m)


def board(m):
    """The club's white board between two posts."""
    with m.at(-3.5, 13.2, 0, turn=180):
        for x in (-.95, .95):
            post(m, "paint", x, .05, -.3, 2.05, .11, tint="white")
        with m.at(0, 0, 1.25):
            signs.lettered(m, [("FORT WEST MARTINI", "roman", "bottle", 0, .33, 1.5, .17), ("GARDEN CLUB", "script", "bottle", 0, .05, 1.2, .24), ("ORCHIDS . BEES . WEDDINGS", "block", RED, 0, -.2, 1.4, .09),
                               ("COME IN, IT IS FREE", "block", "charcoal", 0, -.37, 1.2, .08)], 1.78, 1.05, rim="bottle", tint="white", age=.4, back=True)


def gate(m):
    """Two iron leaves folded back in the way in, and a box for coins on the wall."""
    for s in (-1, 1):
        iron(m, [(s * 1.72, 11.3, .06), (s * 1.66, 9.75, .06)], 2.1)
    with m.at(-1.68, 8.9, 0, turn=-90):
        box(m, "steel", (-.16, -.2, .95), (.16, .0, 1.35), .01, tint="bottle")
        with m.at(0, -.2, 1.2):
            signs.lettered(m, [("FOR THE ROOF", "block", "white", 0, 0, .24, .05)], .28, .09, tint="bottle", thick=.006)


def orchid(m, colour, size=1., plain=False):
    """An orchid in bloom: strap leaves, one or two arching stems, flat flowers along them with a dark lip."""
    gardens.tuft(m, "arrow", ((0, 0, 0),), .26 * size, 3)
    for _ in range(1 if plain else 2):
        a, far = m.rnd(0, 6.3), m.rnd(.14, .24) * size
        pts = [(far * f ** 1.6 * math.cos(a), far * f ** 1.6 * math.sin(a), size * (.5 * math.sin(f * 2.1))) for f in np.linspace(0, 1, 6)]
        tube(m, "gloss", pts, .004, 3, end="none", tint="#6f7a45")
        for p in pts[2:]:
            flower(m, p, a + m.rnd(-.8, .8), .05 * size * m.rnd(.8, 1.15), colour)


def flower(m, at, a, r, colour):
    """Five petals and a lip: 16 triangles, seen from both sides."""
    with m.at(*at, turn=math.degrees(a) + 90, tip=m.rnd(-25, 10)):
        p, t = [(0, -.004, 0)], []
        for k in range(5):
            b = math.pi / 2 + k * 2 * math.pi / 5
            p += [(r * .62 * math.cos(b + d), -.006, r * .62 * math.sin(b + d)) for d in (-.48, .48)] + [(r * 1.1 * math.cos(b), .006, r * 1.1 * math.sin(b))]
            n = 1 + 3 * k
            t += [(0, n, n + 2), (0, n + 2, n + 1)]
        m.put("gloss", p, t + [x[::-1] for x in t], None, tint=colour, vary=.06)
        m.put("gloss", [(-r * .22, -.014, 0), (r * .22, -.014, 0), (0, -.02, -r * .5)], [(0, 2, 1), (0, 1, 2)], tint="#7a2346")


COLOURS = ("#d9a3c6", "#efe6ee", "#b0539a", "#e8c552", "#e6b8a0", "#f2eef0")


def orchid_room(m):
    """Staging of slatted wood along both walls of the first room, pots on every step, baskets from a rail across the arch, a sink."""
    with m.at(15., 9.4, .06):
        for s in (-1, 1):
            for j, (out, z) in enumerate(((1.25, .45), (1.65, .85))):
                for k in range(3):
                    beam(m, "bare", (s * (out + .13 * (k - 1)), -1.5, z), (s * (out + .13 * (k - 1)), 1.5, z), .1, .025, bevel=0, tint="#b9ac98")
                for y in (-1.4, 0, 1.4):
                    post(m, "bare", s * (out + .1), y, 0, z, .05, bevel=0, tint="#a39682")
                for y in np.arange(-1.3, 1.35, .44):
                    pot(m, s * out + m.rnd(-.06, .06), y + m.rnd(-.08, .08), z + .012, m.pick(COLOURS))
        rod(m, "iron", (-1.95, 2.0, 2.25), (1.95, 2.0, 2.25), .016, 6, tint=IRON), rod(m, "iron", (-1.95, -1.6, 2.25), (1.95, -1.6, 2.25), .016, 6, tint=IRON)
        for x, y in ((-1.1, 2.), (-.35, 2.), (.5, 2.), (1.2, 2.), (-.8, -1.6), (.4, -1.6)):
            basket(m, x, y, 2.25, m.rnd(.35, .6), m.pick(COLOURS))
        lamps.bulb(m, 0, .2, 3.05, .035, .5)
    with m.at(15, 11.3, 0, turn=180):
        iron(m, [(-1.74, 0, .06), (-.6, 0, .06)], 1.9), iron(m, [(.6, 0, .06), (1.74, 0, .06)], 1.9)
    with m.along((17.5, 12.), (12.5, 12.)), m.at(.42, 0, 1.6):
        signs.lettered(m, [("ORCHID", "roman", "white", 0, .07, .5, .1), ("ROOM", "roman", "white", 0, -.08, .4, .1)], .62, .36, tint="bottle", rim="white", age=.3)


def pot(m, x, y, z, colour):
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        r = m.rnd(.055, .08)
        lathe(m, "terracotta", [(r * .7, 0), (r, r * 1.5), (r * 1.12, r * 1.5), (r * 1.12, r * 1.85), (r * .9, r * 1.85), (0, r * 1.6)], seg=7, limit=50, vary=.15)
        with m.at(0, 0, r * 1.6):
            orchid(m, colour, m.rnd(.75, 1.05), plain=True)


def basket(m, x, y, z, drop, colour):
    """A slatted basket on a wire."""
    with m.at(x, y, z - drop, turn=m.rnd(0, 90)):
        rod(m, "iron", (0, 0, .1), (0, 0, drop), .004, 3, end="none", tint=IRON)
        for j in range(3):
            for s in (-1, 1):
                a, b = ((-.13, s * .1, j * .03), (.13, s * .1, j * .03)) if j % 2 else ((s * .1, -.13, j * .03), (s * .1, .13, j * .03))
                beam(m, "varnish", a, b, .024, .024, bevel=0)
        orchid(m, colour, 1.1), gardens.tuft(m, "fern", ((0, 0, -.02),), .3, 3)


def club(m):
    """The club's own room: a green door and a window in the walled-up arch, a bench beside them."""
    with m.along((17.5, 12.), (-7.5, 12.)):
        with m.at(23.03, .16, 0):
            Door(1.0, 2.1, "plank", "#3f6b52", knob="lever", step=False).draw(m)
        with m.at(21.475, .16, .9):
            Window(.9, 1.05, trim="#3f6b52", room="lamp").draw(m)
        signs_more.notice(m, "notice", 20.25, 1.5, .26)
    boarded(m, -5.53, .05, 1.2, 2.16, "#3f6b52"), boarded(m, -3.975, .84, 1.08, 1.24, "#a39682")
    furniture_light.bench(m, -4.1, 12.45, .1, 1.4, 180, "#3f6b52")
    furniture_light.table(m, -5., 9.3, .06, 1.9, .8, tint="#8d5f48")
    for x, y, turn in ((-5.5, 10.1, 184), (-4.5, 10.1, 170), (-5.4, 8.5, 8), (-3.6, 9.3, 92)):
        furniture_light.chair(m, x, y, .06, turn, "white", "folding")
    with m.at(-5.1, 9.3, .81):
        pot(m, -.2, 0, 0, COLOURS[2]), pot(m, .25, .05, 0, COLOURS[3])
    lamps.bulb(m, -5, 9.3, 3.15, .035, .5)


def boarded(m, x, z, w, h, tint):
    """The inner side of a door or shutter: boards, two ledges and a brace across them, hung on the wall to the street."""
    n = max(4, round(w / .17))
    with m.at(x, 11.59, z):
        for j in range(n):
            box(m, "paint", (-w / 2 + w * j / n + .002, -.05, 0), (-w / 2 + w * (j + 1) / n - .002, 0, h), 0, hide="b", tint=tint, vary=.08)
        for up in (.16, .8):
            beam(m, "paint", (-w / 2 + .05, -.065, h * up), (w / 2 - .05, -.065, h * up), .03, .12, bevel=0, tint=tint)
        beam(m, "paint", (-w / 2 + .1, -.063, h * .2), (w / 2 - .1, -.063, h * .76), .026, .1, bevel=0, tint=tint)
        for up in (.16, .8):
            beam(m, "iron", (-w / 2 + .0, -.083, h * up), (w * .1, -.083, h * up), .006, .04, bevel=0, tint=IRON)


def yard(m):
    """What the gardeners left standing: a barrow, the potting bench in the third room, hives on the bank, chairs for a wedding, the gun that became a seat."""
    household_more.potting_bench(m, 5.9, 10.2, .06, -90)
    wheels.wheelbarrow(m, 9.6, 5.6, .05, 150, "#5b7f63")
    for x, y, c in ((7.9, -8.1, "#e6e1cf"), (7.95, -9.1, "#9fc3c4"), (7.9, -10.2, "#e4c668")):
        hive(m, x, y, 1.75, c)
    for row in range(3):
        for s in (-1.45, -.9, .45, 1.):
            furniture_light.chair(m, 3.7 + row * .95, -9.5 + s * .95, 1.76, 90 + m.rnd(-7, 7), "white", "folding")
    gun(m, 9.8, .9)
    furniture_light.bench(m, -6.2, 4.75, .05, 1.5, 180, "#4f6b57")
    animals.cat(m, -5.8, 4.72, .5, 200)
    fence = [(-10.8, -12.05, 1.75), (8.8, -12.05, 1.75)]
    iron(m, fence, 1.5, .15, "#4a3a33")
    for x, y in ((-2., 1.2), (4.3, -2.4), (-10.6, -1.3)):
        lamps.path_light(m, x, y, .03)


def hive(m, x, y, z, tint):
    """A bee hive: three boxes, one pushed askew, a tin lid and a stone on it."""
    with m.at(x, y, z, turn=-90 + m.rnd(-6, 6)):
        for s in (-1, 1):
            for e in (-1, 1):
                post(m, "bare", s * .17, e * .2, 0, .25, .05, bevel=0)
        top = .25
        for k, h in enumerate((.25, .25, .16)):
            with m.at(0, 0, top, turn=m.rnd(-3, 3)):
                box(m, "paint", (-.21, -.25, 0), (.21, .25, h - .006), .005, tint=tint, vary=.06)
                box(m, "dark", (-.06, -.262, h * .6), (.06, -.249, h * .6 + .025), 0)
            top += h
        box(m, "dark", (-.12, -.255, .262), (.12, -.25, .28), 0), box(m, "zinc", (-.24, -.28, top), (.24, .28, top + .06), .004)
        gardens.stone(m, (.04, .05, top + .09), .08, plain=True)


def gun(m, x, y):
    """An old barrel on two lumps of stone, polished by sixty years of children."""
    with m.at(x, y, 0, turn=24):
        for s in (-.55, .75):
            box(m, "stone", (s - .14, -.24, -.1), (s + .14, .24, .24), .02, hide="b", tint="#b5ad9b")
        with m.at(0, 0, .42, lean=90):
            lathe(m, "iron", [(0, -1.36), (.06, -1.35), (.075, -1.28), (.04, -1.2), (.12, -1.16), (.2, -1.08), (.2, -.95), (.19, -.3), (.185, -.28), (.17, .1), (.13, 1.0), (.155, 1.1), (.15, 1.18), (.075, 1.19), (.07, .8), (0, .8)], seg=14, limit=35, tint="#3a3b3a")
        for s in (-1, 1):
            rod(m, "iron", (0, s * .15, .42), (0, s * .3, .42), .05, 7, tint="#3a3b3a")


def graffiti(m):
    """What the young have written on the beach side, each over somebody else's."""
    for text, x, z, high, ink, second, font in (("KONCH", 11.4, .72, .52, "#3d7a4c", "#dfe3dc", "heavy"), ("LOLO", 3.2, .7, .42, "#4aa3a8", "#23324a", "marker"), ("MAR Y SOL", 27.6, .6, .3, "#c9c6e0", None, "hand"),
                                                ("PUFF", 23.6, 1.2, .34, "#c2578a", None, "marker"), ("J + R", 5.9, 1.35, .2, "#dedbd2", None, "hand")):
        signs_more.painted(m, text, x, z, high, font, ink, edge=second, left=.9, y=-.006)

"""What one sees through the casino's arches: a carpet nobody can look at for long, machines along the far wall, tables under lamps, and behind the revolving door the sun in mosaic."""
import math

import numpy as np

from parts import gardens, smart
from parts.furniture_light import stool
from shop import letters as writing
from shop.mesh import Model
from shop.solids import box, floor, lathe, panel, rod

from .resort_casino_plan import ARCADE, BAYS, FRONT, GOLD, GROUND
from .resort_kit import along, bulbs, shell_arc

DEEP, HIGH = 11.6, 6.9                                                  # the far wall, and the ceiling
LOOKS = (("#5a1030", "#ff5f8a", "#ffe08a"), ("#123a6a", "#6fd0ff", "#ffd36a"), ("#0f5548", "#8affb0", "#ffe9a0"), ("#5b3a0e", "#ffc24a", "#ff7a5a"))


def hall(m):
    shell(m)
    carpet(m)
    kits = [machine(k) for k in range(len(LOOKS))]
    spots = [[] for _ in kits]
    for s in (-1, 1):
        line_up(m, s, spots)
    for kit, where in zip(kits, spots):
        m.place(kit, where)
    for s in (-1, 1):
        roulette(m, s * 8.9, 14.9)
        cards(m, s * 24.4, 15.3, 0), cards(m, s * 13.2, 14.6, 0)
    welcome(m)


def line_up(m, s, spots):
    """One half of the machines: a row along the wall and an island of them, back to back, near the glass."""
    for k in range(19):
        x = s * (5.4 + k * 1.1 + .5 * (k // 5))
        if x * s < 25.8:
            spots[(k // 2 + (s > 0)) % len(spots)].append((x, DEEP + .5, GROUND + .01, m.rnd(-2, 2)))
    for k in range(6):
        spots[(k + 2) % len(spots)].append((s * (18.2 + .9 * (k % 3)), 15.4 + .42 * (1 if k < 3 else -1), GROUND + .01, 0 if k < 3 else 180))


def shell(m):
    """Walls the colour of wine with gilt panels, and a dark ceiling full of small lamps."""
    with m.along((ARCADE, DEEP), (-ARCADE, DEEP)):
        panel(m, "stucco", [(0, 0), (2 * ARCADE, 0), (2 * ARCADE, HIGH + .2), (0, HIGH + .2)], cut=3., tint="#8c2433")
        panel(m, "stucco", [(0, 0), (2 * ARCADE, 0), (2 * ARCADE, 4.), (0, 4.)], y=.03, cut=9., flip=True, tint="#8a7f72")
        for x in (-26.25, -18.75, -11.25, -4.1, 4.1, 11.25, 18.75, 26.25):
            box(m, "gloss", (ARCADE + x - .16, -.12, 0), (ARCADE + x + .16, 0, HIGH), bevel=0, hide="fbt", tint=GOLD)
        for x, word, tint in zip(reversed(BAYS), ("SUERTE", "777", "ORO", "", "LUCK", "MONTE", "ORO"), ("#8f4418", "#14586a", "#7a2350", "", "#14586a", "#8f4418", "#7a2350")):
            if word:                                                    # one behind every arch, so that none is cut by a pier
                m.quads("led", [[(ARCADE - x - 2.5, -.03, 2.6), (ARCADE - x + 2.5, -.03, 2.6), (ARCADE - x + 2.5, -.03, 4.9), (ARCADE - x - 2.5, -.03, 4.9)]], tint=tint)
                writing.flat(m, "led", [("#ffe7a6", writing.moved(writing.lay(word, "motel", fit=(4.2, 1.4), fine=.05), ARCADE - x, 3.75))], -.036)
    for s in (-1, 1):
        with m.along(*(((s * ARCADE, FRONT - .01), (s * ARCADE, DEEP))[::s])):
            panel(m, "stucco", [(0, 0), (FRONT - .01 - DEEP, 0), (FRONT - .01 - DEEP, HIGH + .2), (0, HIGH + .2)], cut=3., tint="#8c2433")
    smart.coffers(m, -ARCADE, DEEP, ARCADE, FRONT - .018, HIGH, 2.95, .25, .3, "gloss", "#6a3a20", "#2b1720", lamps=1, lights=False)
    for x in (-22.5, -8, 8, 22.5):
        lathe(m, "led", [(0, -1.5), (.5, -1.42), (.95, -1.1), (1., -.8), (.96, -.78)], x, 14.9, HIGH, 14, limit=70, tint="#ffdf9a")
        lathe(m, "brass", [(.94, -.95), (1.02, -.95), (1.06, -.8), (.9, -.7), (.1, -.3), (.05, 0)], x, 14.9, HIGH, 14, limit=70, tint=GOLD)
    for x in (-15, 15):                                                 # two that really throw light on the floor and out through the glass
        lathe(m, "lamp", [(0, -.3), (.18, -.2), (.2, 0)], x, 15.4, HIGH - .02, 8, limit=70, tint="#ffd9a0")


def carpet(m):
    """Suns, chips and waves on a red ground, as a casino's carpet has to be: so loud that nobody looks at a clock."""
    over = lambda q: (np.stack([q[:, 0], q[:, 1], np.full(len(q), GROUND + .012)], -1), np.repeat([[0, 0, 1.]], len(q), 0))
    a = np.linspace(0, math.tau, 17)[:-1]
    disc = lambda x, y, r: [[np.column_stack([x + r * np.cos(a), y + r * np.sin(a)])]]
    star = lambda x, y, r: [[np.column_stack([x + r * np.where(np.arange(16) % 2, .5, 1.) * np.cos(a), y + r * np.where(np.arange(16) % 2, .5, 1.) * np.sin(a)])]]
    y0, y1 = DEEP, FRONT - .3
    orders = [("#7c1426", [[np.array([(-ARCADE, y0), (ARCADE, y0), (ARCADE, y1), (-ARCADE, y1)])]])]
    for i, x in enumerate(np.arange(-25.9, 26.5, 2.35)):
        for j, y in enumerate((13.9, 16.1)):
            kind = (i + j) % 3
            orders += [("#d99a2b", star(x, y, .95)), ("#7c1426", disc(x, y, .4))] if kind == 0 else [("#1f5f78", disc(x, y, .75)), ("#e9d7a8", disc(x, y, .55)), ("#1f5f78", disc(x, y, .3))] if kind == 1 else [("#b8481f", disc(x, y, .42))]
    cuts = [[(x, y0 - 1), (x, y1 + 1)] for x in np.arange(-24, 25, 4.)]
    writing.flat(m, "canvas", orders, cuts=cuts, over=over)


def machine(k):
    """A machine that takes coins, its front to +y, with its stool. 190 triangles."""
    kit, (body, glow, warm) = Model("slot", 40 + k), LOOKS[k]
    box(kit, "gloss", (-.34, -.34, 0), (.34, .26, .78), bevel=.02, hide="b", tint=body)
    side = [(.26, .78), (.02, 1.34), (.06, 1.62), (-.34, 1.62), (-.34, .78)]
    kit.quads("gloss", [[(-.34, -.34, .78), (.34, -.34, .78), (.34, -.34, 1.62), (-.34, -.34, 1.62)]], tint=body)
    for x, way in ((-.34, -1), (.34, 1)):
        p = [(x, y, z) for y, z in side]
        kit.put("gloss", p, [(4, j, j + 1)[::way] for j in range(3)], tint=body)
    face = lambda a, b, by, tint, stuff: kit.quads(stuff, [[(.34 - by, a[0], a[1]), (by - .34, a[0], a[1]), (by - .34, b[0], b[1]), (.34 - by, b[0], b[1])]], tint=tint)
    face(side[0], side[1], 0, GOLD, "brass"), face(side[1], side[2], 0, GOLD, "brass"), face(side[2], side[3], 0, body, "gloss")
    lift = lambda p, t: (p[0] * (1 - t) + side[1][0] * t + .006, p[1] * (1 - t) + side[1][1] * t + .004)
    face(lift(side[0], .3), lift(side[0], .92), .06, glow, "led")
    for j in range(3):                                                  # three drums, and never the same on all of them
        x = -.17 + .17 * j
        a, b = lift(side[0], .42), lift(side[0], .8)
        kit.quads("led", [[(x + .07, a[0] + .004, a[1] + .002), (x - .07, a[0] + .004, a[1] + .002), (x - .07, b[0] + .004, b[1] + .002), (x + .07, b[0] + .004, b[1] + .002)]], tint=("#fff4d8", "#ffd75a", "#fff4d8")[j])
    face((.265, .2), (.265, .66), .05, warm, "led")
    box(kit, "brass", (-.3, -.1, 1.62), (.3, .06, 1.68), bevel=0, tint=GOLD)
    lit_arch(kit, body, warm)
    rod(kit, "chrome", (-.37, .0, .95), (-.37, .05, 1.25), .014, 4)
    lathe(kit, "gloss", [(0, 1.21), (.035, 1.25), (0, 1.29)], -.37, .05, 0, 6, limit=70, tint="red")
    lathe(kit, "chrome", [(.2, 0), (.2, .03), (.03, .05), (.03, .58)], 0, .72, 0, 6), lathe(kit, "gloss", [(.17, .58), (.18, .68), (0, .69)], 0, .72, 0, 8, limit=60, tint="oxblood")
    return kit


def lit_arch(kit, body, warm):
    """The half moon on top of a machine, lit in front, shut behind."""
    with kit.at(0, .02, 1.66):
        arc = shell_arc(0, 0, .3, 0, 180, 8)
        kit.put("led", [(0, .06, 0)] + [(x, .06, z) for x, z in arc], [(0, j + 2, j + 1) for j in range(len(arc) - 1)], tint=warm)
        kit.put("gloss", [(0, -.1, 0)] + [(x, -.1, z) for x, z in arc], [(0, j + 1, j + 2) for j in range(len(arc) - 1)], tint=body)
        kit.grid("brass", np.array([[(x, y, z) for x, z in arc] for y in (.06, -.1)]), tint=GOLD)
        kit.quads("brass", [[(-.3, .06, 0), (.3, .06, 0), (.3, .03, 0), (-.3, .03, 0)]], tint=GOLD)          # it hangs 2 cm out over its foot, just above one's eyes


def roulette(m, x, y):
    """The long table with its wheel."""
    with m.at(x, y, GROUND + .01):
        box(m, "varnish", (-1.5, -.65, .72), (1.5, .65, .86), bevel=.04, tint="#a8713c"), floor(m, "canvas", [(-1.38, -.53), (1.38, -.53), (1.38, .53), (-1.38, .53)], .866, tint="#1c7a52")
        for s in (-1, 1):
            lathe(m, "varnish", [(.34, 0), (.3, .06), (.14, .2), (.2, .5), (.3, .72)], s * .9, 0, 0, 10, tint="#8a5a34")
        lathe(m, "varnish", [(.46, .86), (.48, .96), (.42, .97), (.3, .9), (.1, .92), (.05, 1.06), (0, 1.1)], -.85, 0, 0, 16, tint="#a8713c")
        for k in range(18):
            a = math.radians(20 * k)
            m.quads("gloss", [[(-.85 + r * math.cos(v), r * math.sin(v), .9 + .07 * (r - .3) / .12 + .004) for r, v in ((.3, a), (.41, a), (.41, a + .33), (.3, a + .33))]], tint="red" if k % 2 else "black")
        for k in range(10):
            lathe(m, "plastic", [(.035, 0), (.035, .02 * (1 + k % 4)), (0, .02 * (1 + k % 4))], m.rnd(-.2, 1.25), m.rnd(-.4, .4), .867, 6, tint=m.pick(("red", "royal", "white", "black", "gold")))
        for k in (-1, 0, 1):
            stool(m, .5 + k * .7, 1., 0, .74, tint="oxblood", legs=GOLD)


def cards(m, x, y, turn):
    """A half round table for seven, green cloth, the cards still lying."""
    with m.at(x, y, GROUND + .01, turn=turn):
        arc = np.vstack([shell_arc(0, 0, 1.05, 0, 180, 12)])
        floor(m, "canvas", arc, .861, tint="#1c7a52", cut=9.)                     # a hair over the rim, which has no inner side
        m.grid("varnish", np.array([[(px, py, z) for px, py in arc] for z in (.72, .86)]), tint="#8a5a34")
        box(m, "varnish", (-1.05, -.05, .72), (1.05, 0, .86), bevel=0, tint="#8a5a34")
        lathe(m, "varnish", [(.4, 0), (.34, .07), (.16, .2), (.2, .5), (.3, .72)], 0, .4, 0, 10, tint="#8a5a34")
        for k in range(5):
            a = math.radians(25 + 32 * k)
            stool(m, 1.45 * math.cos(a), 1.45 * math.sin(a), 0, .7, tint="oxblood", legs=GOLD)
            with m.at(.75 * math.cos(a), .75 * math.sin(a), .864, turn=math.degrees(a) - 90):
                m.quads("plastic", [[(-.07, -.05, 0), (0, -.05, 0), (0, .05, 0), (-.07, .05, 0)], [(-.02, -.04, .002), (.05, -.04, .002), (.05, .06, .002), (-.02, .06, .002)]], tint="white")


def welcome(m):
    """Behind the revolving door: a sun of gilt tiles on a sea of blue ones, palms in pots, and a rope."""
    with m.along((4, DEEP), (-4, DEEP)):
        panel(m, "pooltiles", [(.2, .3), (7.8, .3), (7.8, HIGH - .2), (.2, HIGH - .2)], y=-.05, cut=3., tint="#3a98ad")
        with m.at(4, 0, 2.5):
            a = np.linspace(0, math.tau, 65)[:-1]
            r = np.where(np.arange(64) % 4 < 2, 2.1, 1.45) * np.where(np.arange(64) % 8 < 2, 1.15, 1)
            writing.flat(m, "led", [("#c98a26", [[np.column_stack([r * np.cos(a), .9 + r * np.sin(a)])]])], -.056)
            writing.flat(m, "led", [("#ffcf66", [[np.column_stack([1.15 * np.cos(a), .9 + 1.15 * np.sin(a)])]]), ("#7d3b10", writing.moved(writing.lay("Monte|Sol", "tubescript", fit=(1.7, 1.1), fine=.04), 0, .9))], -.062)
        points = along([(.2, .3), (.2, HIGH - .2), (7.8, HIGH - .2), (7.8, .3)], .4)
        bulbs(m, np.stack([points[:, 0], np.full(len(points), -.06), points[:, 1]], -1), (0, -1, 0), .06, ("#ffe6ad", "#ffb44a"))
    for s in (-1, 1):
        with m.at(s * 3.6, DEEP + .9, GROUND + .01):
            gardens.potted(m, "areca", "glazed", tint="#1f5f78", plain=True)

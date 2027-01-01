"""Inside the pickpockets' trailer: dark panelling, a table where the day's catch is sorted, a street map with pins and thread, and fairy lights, because it is home.
The heap of wallets in the middle of the table is a model of its own; the table keeps a place free for it."""
import math

import numpy as np

from parts import cloth, furniture, furniture_light, lamps, props, rooms, signs_more
from parts.household import coolbox
from parts.resort import beach_bag, hat_box, suitcase
from shop import letters
from shop.solids import box, floor, lathe, panel, rod, tube

from .dens_loot import CARDS, Heap, card, phone, wallet, watch

FLOOR, TOP, IN, END, SKIN = .75, 3.2, 1.68, 6.88, .12
WOOD, LINO = "#8b6d54", "#b9a888"


def den(m):
    shell(m), lights(m), street_map(m), faces(m), marks_board(m), jackets(m)
    with m.at(0, 0, FLOOR):
        sorting_table(m), sofa_end(m), bed_end(m), stock(m)


def shell(m):
    """Boards printed to look like walnut, a floor of worn squares, a ceiling with a stain."""
    floor(m, "checker", [(-IN, -END), (IN, -END), (IN, END), (-IN, END)], FLOOR, cut=1.2, tint=LINO)
    floor(m, "smooth", [(-IN, -END), (IN, -END), (IN, END), (-IN, END)], TOP - .03, cut=1.2, flip=True, tint="#cfc6ae")
    for a, b, holes in (((-IN, -END), (-IN, END), [(2.48, 1.55, 3.68, 2.55), (8.88, 1.55, 10.08, 2.55)]), ((IN, END), (IN, -END), [(END - .5, FLOOR, END + .5, 2.8)]), ((IN, -END), (-IN, -END), []), ((-IN, END), (IN, END), [])):
        with m.along(a, b):
            long = math.dist(a, b)
            door = [h for h in holes if h[1] <= FLOOR]
            boards(m, long, door)
            for h in [h for h in holes if h not in door]:
                curtained(m, (h[0] + h[2]) / 2, h[1])
    with m.along((IN, END), (IN, -END)):
        curtained(m, END - 3.6, 1.55), curtained(m, END + 3.8, 1.55)
        for x in (END - .56, END + .56):
            box(m, "varnish", (x - .05, -.015, FLOOR), (x + .05, .0, 2.85), bevel=.004, tint="#5d3f28")


def boards(m, long, door):
    """One wall of panelling with its grooves."""
    panel(m, "freshply", [(0, FLOOR), (long, FLOOR), (long, TOP), (0, TOP)], door, tint=WOOD, upright=True, cut=1.)
    for x in np.arange(.2, long, .4):
        if not any(h[0] - .02 < x < h[2] + .02 for h in door):
            box(m, "varnish", (x - .006, -.004, FLOOR), (x + .006, 0, TOP), bevel=0, hide="ftb", tint="#4a3020")


def curtained(m, x, z, w=1.3, h=1.05):
    """A window with a bedspread nailed over it."""
    rows = [[(x + w * (u - .5), -.03 - .02 * math.sin(u * 22 + v), z + h * v - .05 * math.sin(math.pi * u) * v) for u in np.linspace(0, 1, 19)] for v in np.linspace(0, 1, 5)]
    m.grid("canvas", rows, tint=m.pick(("#8a4a3a", "#5d6a4a", "#7a6a8a")))


def lights(m):
    """Coloured bulbs all round under the ceiling, and a real lamp over the table."""
    z = TOP - .16
    lamps.party_lights(m, ((-1.6, -4.6, z), (-1.6, -2., z), (-1.6, .6, z), (-1.6, 3.4, z), (-1.6, 6.6, z), (1.6, 6.6, z), (1.6, 3.2, z), (1.6, .8, z)), .14, .5, lights=False)
    rooms.pendant(m, -.5, -.2, FLOOR + 1.62, .8, .19, "#a33a30")
    lamps.bulb(m, .3, -4.2, TOP - .3, cord=.28)


def street_map(m):
    """Duval Street drawn by hand on the back of wallpaper: blocks on both sides, pins where the crowd stands, red thread, and where the patrol comes round."""
    with m.along((-IN, -END), (-IN, END)), m.at(END + .05, -.012, FLOOR + 1.52):
        w, h = 2.3, 1.02
        box(m, "smooth", (-w / 2, -.004, -h / 2), (w / 2, .004, h / 2), bevel=0, hide="f", tint="#e6d8b4")
        ink = []
        block = lambda x, z, a, b: [np.array([(x - a / 2, z - b / 2), (x + a / 2, z - b / 2), (x + a / 2, z + b / 2), (x - a / 2, z + b / 2)])]
        for k in range(8):
            for z, tall in ((.19, .2), (-.19, .2), (.4, .12)):
                ink.append((("#a9b59a", "#c9a98a", "#a9b6bd", "#d2b98a")[(k * 3 + int(z * 10)) % 4], [block(-.97 + .277 * k, z, .2 + .02 * (k % 2), tall)]))
        ink.append(("#7b3f35", letters.moved(letters.lay("CALLE DUVAL", "marker", fit=(1.3, .1)), 0, .0)))
        ink.append(("#2f4a5a", letters.moved(letters.lay("policia 22.00", "marker", fit=(.5, .07)), .72, -.4))), ink.append(("#a33a30", letters.moved(letters.lay("barcos 10.30", "marker", fit=(.5, .07)), -.75, -.4)))
        letters.flat(m, "paint", ink, -.006)
        pins = [(-.9, .08), (-.55, -.07), (-.2, .09), (.05, -.3), (.35, .07), (.62, .28), (.95, -.06)]
        for (a, b), (c, d) in zip(pins, pins[1:]):
            rod(m, "canvas", (a, -.03, b), (c, -.03, d), .0025, 3, end="none", tint="#b3261e")
        for k, (x, z) in enumerate(pins):
            rod(m, "steel", (x, 0, z), (x, -.032, z), .002, 3, end="none"), box(m, "gloss", (x - .01, -.045, z - .01), (x + .01, -.028, z + .01), bevel=.003, tint=("#b3261e", "#d9b23c", "#2f6f8f")[k % 3])


def sorting_table(m):
    """The table, a place free in the middle, and round it what has been sorted already: phones in rows, watches on a bottle, cards by colour, a tin of cash."""
    furniture_light.table(m, -.5, -.2, 0, 1.3, .9, .76, 0, "#7a5638", stuff="varnish")
    top = .762
    for k in range(10):          # the first ones in rows, the rest as they came out of the pockets
        with m.at(.05, -.55 + .085 * (k % 5), top + .0105 * (k // 5), turn=90 + m.rnd(-4, 4)):
            phone(m, k)
    with m.at(-.01, .02, top):
        heap = Heap(m, 0., .1)
        for k in range(14):
            heap.lay(.074, .154, .0095, .11, lambda: phone(m, k))
    for k in range(6):
        with m.at(-1.06, -.52 + .1 * k, top + .002, turn=m.rnd(-5, 5)):
            wallet(m, k == 2)
    for k in range(14):
        with m.at(-1.02 + .012 * (k % 3), .12 + .02 * (k % 4), top + .0012 * k, turn=m.rnd(-14, 14)):
            card(m, k)
    lathe(m, "gloss", [(0, 0), (.036, 0), (.037, .15), (.014, .2), (.013, .27), (0, .27)], -.84, -.59, top, 10, tint="#3f6a4a")
    for k in range(3):
        with m.at(-.84, -.59, top + .035 + .045 * k, turn=50 * k):
            watch(m, k)
    for x, y, t in ((-.5, -1.02, 8), (-.45, .68, 176)):
        furniture_light.chair(m, x, y, 0, t, "#a9745a" if y < 0 else "#6f8f8a", "slats")
    thrown_away(m)


def thrown_away(m):
    """Empty wallets and cards that are no use, on the floor round the table."""
    for k in range(9):
        a = m.rnd(0, 6.28)
        with m.at(-.5 + m.rnd(.4, .85) * math.cos(a), -.2 + .75 * math.sin(a), .003, turn=m.rnd(0, 360)):
            wallet(m, k % 3 == 0) if k % 2 else card(m, k)


def sofa_end(m):
    """The street end: a sofa with a crocheted blanket, the set that shows the cameras of a hotel nobody knows is filmed, hats on hooks."""
    rooms.sofa(m, -1.2, 2.4, 2., "#9a5a3a", 90), furniture.rug(m, -.1, 2.5, .002, 1.9, 1.3, 90, "kilim")
    rows = [[(-1.55 + .75 * u, 1.75 + .62 * v, .5 + .33 * max(0, .36 - u) / .36 + .012 * math.sin(v * 30)) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 9)]
    m.both("canvas", rows, tint="#c9a23a")
    box(m, "varnish", (1.05, 4.5, 0), (1.62, 5.8, .5), bevel=.015, tint="#5d3f28"), box(m, "plastic", (1.14, 4.72, .52), (1.6, 5.6, 1.2), bevel=.05, tint="#2b2a2a")
    with m.along((1.14, 5.6), (1.14, 4.72)):
        box(m, "led", (.07, -.012, .6), (.66, -.002, 1.12), bevel=.02, tint="#4f7f8a")
        for k in range(3):
            knob(m, .77, .7 + .12 * k)
    with m.along((-IN, END), (IN, END)):
        for k, tint in enumerate(("straw", "#d8cdb4", "straw", "#8a5f3c")):
            with m.facing((.5 + .5 * k, -.015, 1.95 + .1 * (k % 2)), (1, 0, 0), (0, 0, 1)):
                lathe(m, "wicker", [(.2, 0), (.19, .012), (.1, .02), (.09, .1), (.05, .125), (0, .125)], seg=14, tint=tint)
        signs_more.notice(m, "poster_regatta", 2.75, 1.6, .5)
    rooms.stool(m, -1.38, 3.8, .45, "wood"), rooms.lamp(m, -1.38, 3.8, .45, .5, "#d8b26a", glow="lamp")
    hat_box(m, -1.3, 5.2, 0, 0), hat_box(m, -1.3, 5.2, .18, 30, tint="#a9b6bd"), coolbox(m, -1.2, 6.2, 0, 90, "#3f6f8f")
    lathe(m, "chrome", [(.03, 0), (.033, .01), (.033, .11), (.026, .122), (0, .12)], 1.3, 4.6, .5, 8, tint="#c9a23a")


def faces(m):
    """Snapshots of people on the pavement, pinned up on both sides of the map: who carries what, and in which pocket. A ring round the pocket, a thread to the corner."""
    with m.along((-IN, -END), (-IN, END)), m.at(END + .05, -.006, FLOOR + 1.52):
        for k in range(13):
            side = -1 if k < 5 else 1
            x, z = (side * (1.33 + .17 * (k % 2) + m.rnd(-.02, .02)), .42 - .2 * (k % 5) + m.rnd(-.03, .03)) if k < 10 else (-.6 + .55 * (k - 10), -.66)
            with m.at(x, -.0006 * k, z, lean=m.rnd(-9, 9)):
                snapshot(m, k)


def snapshot(m, k):
    """One of them: a white edge, a wall, a head and a pair of shoulders, and a mark in red."""
    flat = lambda a, c, b, d, y: [(a, y, c), (b, y, c), (b, y, d), (a, y, d)]
    m.quads("smooth", [flat(-.055, -.07, .055, .06, 0)], tint="#ece8dc")
    m.quads("smooth", [flat(-.047, -.045, .047, .052, -.0012)], tint=("#8fb0b8", "#c9b48c", "#a9b59a", "#c99a86")[k % 4])
    m.quads("smooth", [flat(-.03, -.045, .03, -.008, -.002)], tint=("#a33a30", "#2f5f8a", "#d8d4c8", "#3f6a4a", "#d9b23c")[k % 5])
    m.quads("smooth", [flat(-.013, -.008, .013, .026, -.002)], tint=("#d9b08c", "#8a5f46", "#c99a76")[k % 3])
    m.quads("gloss", [flat(-.006, .05, .006, .062, -.004)], tint="#b3261e")


def marks_board(m):
    """Beside the door the school's marks in chalk: who got the wallet, and who made the bells ring. Under it a shelf with cameras and sunglasses."""
    with m.along((IN, END), (IN, -END)), m.at(END - 1.75, 0, FLOOR + 1.28):
        box(m, "varnish", (-.55, -.03, -.42), (.55, 0, .42), bevel=.006, hide="f", tint="#5d3f28"), box(m, "paint", (-.5, -.034, -.37), (.5, -.03, .37), bevel=0, hide="f", tint="#2f3a36")
        rows = [("CAMPANAS", "block", 0, .28, .62, .09)] + [v for k, (who, score) in enumerate((("Flaca", "0"), ("Chucho", "II"), ("Nena", "IIII"), ("Bizco", "IIIII II")))
                                                           for v in ((who, "marker", -.25, .12 - .13 * k, .36, .09), (score, "marker", .2, .12 - .13 * k, .05 * len(score) + .02, .08))]
        ink = [("#e6e2d2", letters.moved(letters.lay(words, font, fit=(w, h)), x, z)) for words, font, x, z, w, h in rows]
        letters.flat(m, "paint", ink, -.036)
        box(m, "varnish", (-.6, -.24, -.64), (.6, 0, -.615), bevel=.005, tint="#6b4a30")
        for s in (-.45, .45):
            box(m, "iron", (s - .012, -.2, -.66), (s + .012, 0, -.64), bevel=0, tint="#2b2b2b"), rod(m, "iron", (s, -.18, -.65), (s, 0, -.85), .008, 5, tint="#2b2b2b")
        for k in range(4):
            camera(m, -.45 + .24 * k, -.13, -.615, k)
        for k in range(3):          # sunglasses, folded
            box(m, "gloss", (.4 + .03 * (k % 2), -.2 + .06 * k, -.615), (.54 + .03 * (k % 2), -.165 + .06 * k, -.575), bevel=.008, tint=("#1c1c1e", "#7a4e2e", "#a33a4a")[k])


def camera(m, x, y, z, k):
    """Somebody's holiday, still in it."""
    w = .075 if k % 2 else .06
    box(m, "plastic", (x - w, y - .03, z), (x + w, y + .03, z + .085), bevel=.008, tint=("#2b2c2e", "#a8adb0", "#2b2c2e", "#a33a30")[k]), box(m, "plastic", (x - .025, y - .02, z + .085), (x + .025, y + .02, z + .108), bevel=.005, tint="#1c1c1e")
    with m.facing((x, y - .03, z + .042), (1, 0, 0), (0, 0, 1)):
        lathe(m, "plastic", [(.034, 0), (.036, .035), (.028, .04), (0, .03)], seg=12, tint="#1c1c1e")


def jackets(m, a=3.95, b=5.6, z=2.72):
    """Over the suitcases a rail of jackets that were left on the backs of chairs."""
    with m.along((-IN, -END), (-IN, END)):
        rod(m, "zinc", (a - .08, -.2, z), (b + .08, -.2, z), .012, 6)
        for x in (a, b):
            rod(m, "zinc", (x, -.2, z), (x, 0, z + .12), .008, 5, end="none")
        for k, tint in enumerate(("#3b4657", "#b8a888", "#6b3f3a", "#4f5c4a", "#c9a06a")):
            with m.at(a + .2 + .31 * k, -.2 + .02 * (k % 2), z, turn=m.rnd(18, 42)):
                jacket(m, tint, m.rnd(.68, .84), k)


def jacket(m, tint, long, k):
    """A jacket on a hanger: a body with its folds, two sleeves that hang down, a collar."""
    rod(m, "zinc", (0, 0, .02), (0, 0, -.07), .004, 4, end="none")
    around = np.linspace(0, 2 * math.pi, 15)
    body = [[(w * math.cos(t), deep * math.sin(t) * (1 + .18 * math.sin(4 * t + k)), -d) for t in around] for w, deep, d in ((.05, .03, .06), (.2, .05, .11), (.23, .075, .2), (.215, .08, .45), (.23, .09, long))]
    m.grid("canvas", body[::-1], tint=tint), m.grid("dark", [[(0, 0, -long + .05)] * 15, [(x * .98, y * .98, z + .004) for x, y, z in body[-1]]])
    for s in (-1, 1):
        tube(m, "canvas", [(s * .17, 0, -.12), (s * .25, -.01, -.24), (s * .27, -.03, -.45), (s * .255, -.05, -.66)], np.array([.05, .058, .052, .045]), 8, tint=tint)
    tube(m, "canvas", [(-.07, .035, -.06), (-.06, -.05, -.1), (0, -.075, -.2), (.06, -.05, -.1), (.07, .035, -.06)], .016, 5, tint=tint)


def knob(m, x, z):
    with m.facing((x, 0, z), (1, 0, 0), (0, 0, 1)):
        lathe(m, "chrome", [(.025, 0), (.022, .02), (0, .02)], seg=10, tint="#c9c5b8")


def bed_end(m):
    """The far end behind half a curtain: a mattress, a sleeping bag, a bulb."""
    cloth.cushion(m, -.4, -5.9, 0, 1.9, 1.35, .22, tint="#cfc8b8", plain=True), cloth.cushion(m, -1.1, -5.9, .2, .4, .6, .13, tint="#a9b6bd", plain=True)
    rows = [[(-.5 + 1. * u, -6.4 + .95 * v, .25 + .05 * math.sin(u * 8 + v * 5) * math.cos(v * 7)) for u in np.linspace(0, 1, 12)] for v in np.linspace(0, 1, 10)]
    m.both("canvas", rows, tint="#3f5f4a")
    rod(m, "zinc", (-IN, -4.75, 2.25), (IN, -4.75, 2.25), .012, 5)
    rows = [[(-IN + .9 * u, -4.75 + .05 * math.sin(u * 26), 2.25 - 1.95 * v) for u in np.linspace(0, 1, 23)] for v in np.linspace(0, 1, 4)]
    m.both("canvas", rows, tint="#8a4a5a")


def stock(m):
    """Along both walls between the table and the bed: suitcases on top of one another, bags on hooks, crates with phones, a rail of stolen jackets."""
    for x, y, z, t, tint in ((-1.35, -4.2, 0, 95, "#3f6f8f"), (-1.35, -3.65, 0, 84, "#c2506a"), (-1.35, -3.1, 0, 92, "#c9a23a"), (-1.3, -2.55, 0, 88, "#3b3d42")):
        suitcase(m, x, y, z, t, tint=tint)
    for x, y, t, tint in ((-1.64, -3.95, 90, "#8a3f3a"), (-1.6, -3.2, 86, "#5d6a4a")):
        with m.at(x, y, .73, turn=t, tip=90):
            suitcase(m, 0, 0, 0, 0, .5, .62, .22, tint)
    for k, (x, y) in enumerate(((1.3, -4.1), (1.3, -3.5), (1.3, -2.9))):
        props.prop(m, "crate_plastic", x, y, 0, 90 + m.rnd(-5, 5), tint=("#3f6f8f", "#a33a30", "#3f6f8f")[k])
        for j in range(8):
            with m.at(x + m.rnd(-.12, .12), y + m.rnd(-.15, .15), .2 + .012 * j, turn=m.rnd(0, 360), tip=m.rnd(-20, 20)):
                phone(m, j) if k < 2 else wallet(m)
    beach_bag(m, 1.3, -2.2, 0, 70, "#d8d4c6"), beach_bag(m, 1.35, -1.75, 0, 110, "#c9a23a", "white")
    with m.along((IN, END), (IN, -END)):
        for k in range(6):
            bag(m, END + 1.35 + .33 * k, 1.62 - .07 * (k % 2), k)


def bag(m, x, z, k):
    """A handbag on a nail, by its strap."""
    tint = ("#8a3f3a", "#2b2c2e", "#c9a06a", "#3f6f8f", "#d8d4c6", "#7a4e2e")[k]
    tube(m, "canvas", [(x - .1, -.05, z - .36), (x - .05, -.04, z - .1), (x, -.02, z), (x + .05, -.04, z - .1), (x + .1, -.05, z - .36)], .008, 4, tint=tint)
    box(m, "canvas", (x - .14, -.11, z - .6), (x + .14, -.01, z - .36), bevel=.025, tint=tint), box(m, "gloss", (x - .02, -.118, z - .46), (x + .02, -.108, z - .43), bevel=0, tint="#d9b44a")

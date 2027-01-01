"""What belongs to every toll post of Isla Rosa, however its keeper lives: the pole and its weight, a price list, a saint, a table with the cards on it, a
battery for the lamps."""
import numpy as np

from parts import cloth, fittings, lamps, props
from parts.wear import patches
from shop.letters import flat, lay, moved
from shop.outline import circle, rounded
from shop.solids import beam, box, lathe, plate, rod, tube

from . import fights_round as rounds

HINGE = (3.05, 1.32)
GOLD = "#c9a23a"


def pole(m, tints=("red", "white"), up=80., weight="block", words="ALTO", sign="disc", long=2.62):
    """The pole stands open, on its hinge at HINGE, to shut the lane on its right. Its weight is whatever was heavy; a rope hangs down to pull it by.
    sign is what makes drivers see it: a disc, an octagon, a red lantern or rags."""
    x, y = HINGE
    barrier(m, x, y, long, up, tints, weight == "block"), seen(m, sign, x, y, long, np.radians(up))
    a = np.radians(up)
    end = np.array([x - .78 * np.cos(a), y, 1.02 - .78 * np.sin(a)])
    with m.at(*end):
        if weight == "wheel":
            rod(m, "iron", (0, -.26, 0), (0, .26, 0), .03, 8, tint="#4a443c")
            for s in (-1, 1):
                with m.at(0, s * .2, 0, tip=90):
                    lathe(m, "iron", [(0, -.03), (.2, -.03), (.2, .03), (.15, .035), (.13, .01), (.05, .01), (.05, .04), (0, .04)], seg=16, limit=40, tint="#5b4b40")
        elif weight == "sack":
            rounds.bags(m, [(0, -.2, -.02), (0, .2, -.05)], turn=90)
        elif weight == "cans":
            beam(m, "canvas", (0, -.3, .05), (0, .3, .05), .05, .012, None, 0, tint="#a33a2c")
            for s in (-1, 1):
                props.prop(m, "jerrycan", 0, s * .24, -.2, 90, light=True, tint="#8a9aa0")
    tip = np.array([x + (long - .3) * np.cos(a), y, 1.02 + (long - .3) * np.sin(a)])
    line = fittings.hang(tip, (x + .22, y - .32, 1.05), .1, 9)
    tube(m, "rope", line, .007, 4), tube(m, "rope", [(x + .22, y - .32, 1.05), (x + .2, y - .33, .6), (x + .24, y - .3, .35)], .007, 4)
    with m.at(x, y + .17, .62, turn=180):
        if words:
            plate(m, "steel", rounded(.62, .3, .03, 2), .01, tint="#e0d9c6", back=True), flat(m, "gloss", [("#a8332b", lay(words, "marker", fit=(.5, .2)))], -.0015)


def barrier(m, x, y, long, up, tints, block):
    """The pole between its two cheeks of steel: pipe painted in lengths by hand, thinner towards the tip, a lump of concrete cast on its short end if block."""
    with m.at(x, y, 0):
        for s in (-1, 1):
            beam(m, "steel", (0, s * .09, -.1), (0, s * .09, 1.12), .12, .05, (0, 1, 0), .004, tint="#3b3d3c")
            with m.at(0, s * .116, 1.02, tip=-90 * s):
                lathe(m, "iron", [(.045, 0), (.04, .022), (0, .024)], seg=6, limit=30, tint="#6e6a60")
        box(m, "concrete", (-.28, -.25, -.1), (.28, .25, .12), .02, tint="#a7a196")
        with m.at(0, 0, 1.02, lean=-up):
            ends = np.linspace(-.9, long, 7) + np.array([0, *m.dice.uniform(-.05, .05, 5), 0])
            for k, (a, b) in enumerate(zip(ends, ends[1:])):
                tube(m, "steel", [(a, 0, 0), (b, 0, 0)], [.046 - .018 * max(0, e) / long for e in (a, b)], 10, tint=tints[k % 2])
            if block:
                box(m, "concrete", (-.95, -.15, -.24), (-.6, .15, .16), .025, tint="#a7a196")
            else:
                box(m, "iron", (-.9, -.065, -.06), (-.66, .065, .06), .006, tint="#4a443c")


def seen(m, sign, x, y, long, a):
    """What hangs from the pole so that nobody drives into it."""
    def spot(far):
        return x + far * np.cos(a), y, 1.02 + far * np.sin(a)

    if sign == "lantern":
        for far, tint in ((1.15, "red"), (2.05, "#c9a23a")):
            u, v, w = spot(far)
            lamps.hurricane(m, u, v - .12, w, 20, tint, hung=True), rod(m, "iron", (u, v, w), (u, v - .13, w), .006, 5)
    elif sign == "rags":
        for k, far in enumerate((.7, 1.25, 1.8, 2.3)):
            u, v, w = spot(far)
            fittings.hoop(m, (u, v, w), (np.cos(a), 0, np.sin(a)), .045, .012, "canvas", 8, "#8f2a22")
            s, t = np.meshgrid(np.linspace(0, 1, 4), np.linspace(1, 0, 5))
            drop = .34 - .05 * k
            net = np.stack([u + .04 + s * (.05 + .1 * t) + .05 * t * np.sin(3 * t + k), v - .045 + .03 * np.sin(5 * t + 4 * s + k), w - drop * t - .05 * s * t * (-1) ** k], -1)
            m.both("canvas", net, tint=("#a8332b", "#dcd3bd")[k % 2])
    else:
        with m.at(x, y, 1.02, lean=-np.degrees(a)), m.at(long * .5, 0, -.26):
            plate(m, "steel", circle(.24, 8, first=22.5) if sign == "octagon" else circle(.23, 24), .008, y=-.004, tint="#b0362c", back=True)
            for s in (1, -1):
                with m.at(0, -s * .0045, 0, turn=90 - 90 * s):
                    flat(m, "gloss", [("#e6dfca", lay("PARE", "block", fit=(.34, .13)) if sign == "octagon" else [[np.array([(-.165, -.042), (.165, -.042), (.165, .042), (-.165, .042)])]])], -.001)
            for s in (-1, 1):
                beam(m, "iron", (s * .07, 0, .2), (s * .07, 0, .27), .02, .012, (0, 1, 0), 0, tint="#4a443c")


def prices(m, rows, head="PEAJE", w=.95, h=1.1, tint="#e3dcc6", ink="#2f4a5c", red="#a8332b", font="block"):
    """What it costs to pass, in a wall's frame: rows are (what, how much), the last of them in red."""
    box(m, "paint", (-w / 2, -.025, 0), (w / 2, 0, h), .004, tint=tint)
    box(m, "paint", (-w / 2, -.03, h * .78), (w / 2, -.024, h), 0, tint=ink)
    patches(m, "chips", -w / 2 + .01, w / 2 - .01, .01, h * .76, .2, y=-.0285, cut=.15, low=.8)
    step = h * .7 / len(rows)
    layers = [(tint, moved(lay(head, "heavy", fit=(w * .8, h * .14)), 0, h * .89))]
    for k, (what, much) in enumerate(rows):
        z, paint = h * .7 - step * (k + .35), red if k == len(rows) - 1 else ink
        size = min(step * .52, .11)
        left, right = lay(what, font, size), lay(str(much), font, size)
        reach = lambda q: np.concatenate([p for word in q for p in word])[:, 0]
        layers += [(paint, moved(left, -w * .44 - reach(left).min(), z)), (paint, moved(right, w * .44 - reach(right).max(), z))]
    flat(m, "gloss", layers, -.0315)


def cards(m, x, y, z, n=9, size=.3):
    """A game that was broken off: cards, some on their face, coins, a glass."""
    for k in range(n):
        with m.at(x + m.rnd(-size, size), y + m.rnd(-size, size) * .8, z + .001 + .0006 * k, turn=m.rnd(0, 180)):
            box(m, "plastic", (-.031, -.044, 0), (.031, .044, .0015), 0, tint="#e9e4d6" if k % 3 else "#a33a2c")
    for k in range(8):
        lathe(m, "chrome", [(.013, 0), (.013, .004), (0, .004)], x + m.rnd(-size, size) * .8, y + m.rnd(-size, size) * .7, z, seg=8, limit=40, tint=GOLD)


def dominoes(m, x, y, z):
    """A line of dominoes that turns at a double."""
    for k in range(11):
        a, b = (x - .22 + .056 * k, y) if k < 7 else (x + .17, y - .056 * (k - 6))
        with m.at(a, b, z, turn=90 if k < 7 else 0):
            box(m, "plastic", (-.013, -.026, 0), (.013, .026, .009), 0, tint="#ece6d6"), box(m, "plastic", (-.012, -.001, .009), (.012, .001, .0095), 0, tint="#2b2724")


def battery(m, x, y, z=0., turn=0.):
    """A lorry's battery with two clips, one red, one black. Gives back where its cable starts."""
    with m.at(x, y, z, turn=turn):
        box(m, "plastic", (-.2, -.1, 0), (.2, .1, .19), .008, tint="#272522"), box(m, "plastic", (-.2, -.1, .19), (.2, .1, .22), .006, tint="#3f6f96")
        for s, tint in ((-1, "#a33a2c"), (1, "#1f1d1b")):
            rod(m, "iron", (s * .14, .05, .21), (s * .14, .05, .25), .012, 6), box(m, "plastic", (s * .14 - .012, .02, .235), (s * .14 + .012, .11, .26), .003, tint=tint)
            tube(m, "rubber", [(s * .14, .1, .25), (s * .12, .2, .18), (s * .05, .26, .06), (0, .34, .015)], .006, 5, tint=tint)


def shrine(m, name="SANTA CALMA", tint="#4f8a9a"):
    """A little house for a saint, in a wall's frame, standing on z = 0: a figure in a green cloak with a gold disc on his breast, candles, paper flowers, a coin dish."""
    box(m, "paint", (-.34, -.3, 0), (.34, 0, .05), .004, tint=tint), box(m, "paint", (-.34, -.02, .05), (.34, 0, .8), 0, tint="#8fc0c4")
    for s in (-1, 1):
        box(m, "paint", (min(s * .31, s * .34), -.28, .05), (max(s * .31, s * .34), -.02, .74), .004, tint=tint)
    with m.at(0, -.15, .74):
        for s in (-1, 1):
            beam(m, "paint", (0, 0, .2), (s * .42, 0, -.03), .34, .025, None, .003, tint="#c9544a")
    with m.at(0, -.13, .05):
        lathe(m, "gloss", [(.085, 0), (.095, .02), (.07, .2), (.075, .3), (.05, .38), (.02, .4), (0, .4)], seg=12, limit=60, tint="#e6dfca")
        lathe(m, "gloss", [(.0, .385), (.03, .39), (.042, .43), (.03, .475), (0, .485)], seg=10, limit=70, tint="#a87a5c")
        for s in (-1, 1):
            m.quads("tin", [[(s * .0, -.082, .33), (s * .09, -.06, .3), (s * .11, -.05, .03), (s * .05, -.1, .03)][::-s]], tint="#3f7a5a")
        rod(m, "gloss", (0, -.1, .25), (0, -.085, .25), .028, 10, tint=GOLD), rod(m, "led", (0, 0, .485), (0, -.01, .53), .014, 6, taper=0.14, tint="#ff9a3a")
    for k, x in enumerate((-.24, -.17, .16, .25)):
        high = (.13, .08, .11, .05)[k]
        rod(m, "plastic", (x, -.22, .05), (x, -.22, .05 + high), .02, 8, tint=("#d9d2c0", "#a33a2c", "#e6dfca", "#a33a2c")[k]), rod(m, "led", (x, -.22, .05 + high), (x, -.22, .085 + high), .008, 5, taper=0.12, tint="#ffb04a")
    for k in range(9):
        x, z = -.3 + .075 * k, .72 + .03 * (k % 2) - .004 * (k - 4) ** 2
        lathe(m, "gloss", [(0, -.02), (.03, 0), (.02, .02), (0, .01)], x, -.3, z, seg=6, limit=20, tint=("#d9618a", "#e0b040", "#e6dfca")[k % 3])
    flat(m, "gloss", [("#e6dfca", moved(lay(name, "western", fit=(.5, .035)), 0, .025))], -.3015)


def floor(m, x0, x1, y0, y1, z, stuff="dock", tint=None, wide=.16):
    """Boards on bearers to live on, over the mud."""
    for k in range(round((x1 - x0) / wide)):
        x = x0 + wide * (k + .5)
        beam(m, stuff, (x, y0 + m.rnd(-.03, .03), z - .02), (x, y1 + m.rnd(-.03, .03), z - .02), wide - .008, .04, None, 0, tint=tint, vary=.1)
    for y in (y0 + .2, (y0 + y1) / 2, y1 - .2):
        beam(m, "dock", (x0, y, (z - .04) / 2), (x1, y, (z - .04) / 2), .08, max(z - .04, .02), None, 0)


def wires(m, points, battery_=None, gap=.42, sag=.2):
    """A string of small lamps along points, and the cable that feeds them from the battery."""
    fittings.string_lights(m, points, sag, gap, plain=True)
    if battery_ is not None:
        tube(m, "rubber", [(*battery_[:2], .02), (battery_[0], battery_[1] + .25, .02), (points[0][0], points[0][1] - .03, .3), points[0]], .006, 4, tint="#1f1d1b")


def bunk(m, x, y, z, long=1.9, turn=0., tint="#7a6a58"):
    """A shelf to sleep on, with a blanket that stays as it was left."""
    with m.at(x, y, z, turn=turn):
        box(m, "ply", (-long / 2, -.3, .4), (long / 2, .3, .43), 0), cloth.cushion(m, 0, 0, .435, long - .06, .56, .09, what="plain", tint="#c9c0aa"), cloth.cushion(m, -long / 2 + .22, 0, .52, .4, .3, .1, what="plain", tint=tint)
        for a in (-long / 2 + .05, long / 2 - .05):
            beam(m, "dock", (a, .25, 0), (a, .25, .4), .06, .06, (0, 1, 0), 0), beam(m, "dock", (a, -.25, 0), (a, -.25, .4), .06, .06, (0, 1, 0), 0)

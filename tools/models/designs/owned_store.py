"""The Dry Storage Company: a brick store from the sponge years that has kept other people's things ever since. Oxblood bricks between flat piers, iron windows with
half their panes painted over, a stepped front, and along the side the ghost of the firm that built it.

Here is the building; what is kept in it is in owned_store_goods.py, the office in owned_store_office.py, the lift in owned_lift.py.
"""
import math

import numpy as np

from parts import fittings, gardens, household, lamps, old_walls, planting, rooftop, signs, signs_more, smart, steel, steel_more, street as road, wear, wheels, yard_more
from parts.modern import bars
from parts.walls import render
from shop.solids import box, floor, lathe, panel, rod

from . import owned_rooms as own, owned_store_goods, owned_store_office
from .owned_lift import lift
from .owned_rooms import Shell

SHELL = Shell(-13., 13., -10., 10., .3)
FLOOR, EAVES, TOP = .1, 7.2, 7.75
BRICK, INSIDE, IRON, STONE, GREEN = "#a9b0b0", "#e6e0d2", "#2f3b38", "#c9bea8", "#3f6a5c"
ROLL, DOOR = (-8.5, -3.5, FLOOR, 4.4), (5., 6.2, FLOOR, 2.5)
# the windows: from and to along the house's own x or y, and their heights
WINDOWS = dict(front=[(8., 11., 1.3, 2.8), (7.9, 11.1, 4.4, 6.2)], left=[(c - 1.6, c + 1.6, 3.7, 6.1) for c in (-7.5, -2.5, 2.5, 7.5)],
               right=[(c - 1.6, c + 1.6, 3.7, 6.1) for c in (-7.5, -2.5, 2.5, 7.5)] + [(5.7, 8.7, 1.25, 2.6)], back=[(c - 1.5, c + 1.5, 3.7, 6.1) for c in (-4.9, 0., 4.9, 9.8)])
PIERS = dict(front=[-12.65, -9.1, -2.9, 4.6, 6.6, 12.65], left=[-9.65, 9.65], right=[-9.65, -5., 0., 5., 9.65], back=[-12.65, -7.3, -2.45, 2.45, 7.35, 12.65])
# loading doors that were bricked up when the lorries came; behind them the wall is white like the rest
BLIND = dict(front=[(-.9, 2.6, FLOOR, 3.2)], back=[(-5.9, -3.3, FLOOR, 2.9), (4.9, 7.3, FLOOR, 2.9)])
# painted on the white walls inside, in the frame of each as one sees it from the floor
LETTERS = dict(back=[("NO FUMAR", 16.2, 2.35, .62), ("3", 7.5, 2.4, 1.1)], left=[("1", 9.7, 4.9, 1.1)], right=[("2", 12.9, 2.6, 1.1)])
LAMPS = ((-6., 0., 5.9), (2., 5., 5.9), (9., -3., 5.9))


def house(m):
    for side in WINDOWS:
        outside(m, side), inside(m, side)
    openings(m), slab(m), roof(m), trusses(m), signboard(m), services(m), street(m)
    with m.at(0, 0, FLOOR):
        lift(m, -9., -6., 3.4), owned_store_goods.goods(m), owned_store_office.office(m)


# walls --------------------------------------------------------------------------------------------------------

def holes(side, inner=False):
    """The openings of a wall in its own frame, windows first, then doors."""
    way = (ROLL, DOOR) if side == "front" else ()
    return [(*sorted(SHELL.spot(side, u, inner) for u in (a, b)), low, high) for a, b, low, high in (*WINDOWS[side], *way)]


def rects(cuts):
    return [(a, low, b, high) for a, b, low, high in cuts]


def crown(side, long):
    """The upper edge of a wall: straight, but in front it climbs in steps to the middle."""
    if side != "front":
        return [(long, TOP), (0, TOP)]
    a, b = 15.9, 8.1          # the middle step, over the sign
    return [(long, TOP), (a + 3, TOP), (a + 3, TOP + .3), (a, TOP + .3), (a, TOP + .65), (b, TOP + .65), (b, TOP + .3), (b - 3, TOP + .3), (b - 3, TOP), (0, TOP)]


def outside(m, side):
    a, b = SHELL.line(side)
    long, cuts = math.dist(a, b), rects(holes(side))
    shut = [(*sorted(SHELL.spot(side, u) for u in (p, q)), low, high) for p, q, low, high in BLIND.get(side, ())]
    every = cuts + rects(shut)
    with m.along(a, b):
        for hole in rects(shut):
            bricked(m, hole)
        render(m, [(0, -.5), (long, -.5), (long, TOP), (0, TOP)], every, BRICK, "redbrick", .55)
        steps(m, side, long)
        for hole in cuts:
            own.jambs(m, hole, 0, .15, BRICK, "lr", "redbrick"), own.jambs(m, hole, .15, .3, INSIDE, "lr", "stucco"), own.jambs(m, hole, .0, .3, INSIDE, "t", "stucco"), stones(m, hole)
            if hole[1] > FLOOR + .1:
                own.jambs(m, hole, .1, .3, INSIDE, "b", "stucco")
        bands(m, side, long)
        wear.band(m, "streaks", 0, long, 7.0, 1.5, .5, 0, every), wear.band(m, "splash", 0, long, .0, .8, .6, 0, every)


def bricked(m, hole, deep=.11):
    """An opening closed with other bricks, a hand's breadth back from the wall, lime and damp on them."""
    a, low, b, high = hole
    own.jambs(m, hole, 0, deep, BRICK, "lrt", "redbrick"), box(m, "concrete", (a - .2, -.03, high - .008), (b + .2, .05, high + .24), bevel=.008, hide="f", tint=STONE)
    box(m, "concrete", (a - .03, -.06, low - .35), (b + .03, deep, low), bevel=.01, hide="f", tint="#a09b90")
    with m.at(0, deep, 0):
        panel(m, "tanbrick", [(a, low), (b, low), (b, high), (a, high)], cut=1., tint="#b9a594")
        wear.band(m, "splash", a, b, low, .9, .8, 0), wear.band(m, "streaks", a, b, high, 1.4, .8, 0), old_walls.salted(m, (a + b) / 2, low, b - a, 1.6, .8, "tanbrick", "#b9a594")


def steps(m, side, long):
    """What the front has above the other walls."""
    line = crown(side, long)
    for (p, z), (q, _) in zip(line[::2], line[1::2]):
        if z > TOP:
            m.quads("redbrick", [[(q, 0, TOP), (p, 0, TOP), (p, 0, z), (q, 0, z)]], tint=BRICK)


def stones(m, hole):
    """A lintel of cast stone over an opening and a sill under it, with what has run off both."""
    a, low, b, high = hole
    box(m, "concrete", (a - .2, -.03, high - .008), (b + .2, .05, high + .24), bevel=.008, hide="f", tint=STONE)
    if low > FLOOR + .1:
        box(m, "concrete", (a - .12, -.07, low - .1), (b + .12, .12, low + .004), bevel=.01, hide="f", tint=STONE), wear.stain(m, "drip", a + .25, low - .1, .35, 1.1, .7), wear.stain(m, "drip", b - .3, low - .1, .4, .9, .7)


def bands(m, side, long):
    """Flat piers, a foot two bricks thick, and under the top three rows that step out."""
    spots = [SHELL.spot(side, u) for u in PIERS[side]]
    for x in spots:
        x = min(max(x, .35), long - .35)
        box(m, "redbrick", (x - .35, -.12, -.5), (x + .35, .0, 6.72), bevel=0, hide="bf", tint=BRICK, vary=.03)
        box(m, "concrete", (x - .4, -.16, 6.72), (x + .4, 0, 6.84), bevel=.01, hide="f", tint=STONE)
    past = side in ("front", "back")          # those go round the corner, the others stop at it
    for z, out in ((6.84, .05), (6.94, .1), (7.04, .15)):
        box(m, "redbrick", (-out * past, -out, z), (long + out * past, 0, z + .1), bevel=0, hide="f", tint=BRICK)
    box(m, "concrete", (-.2 * past, -.2, 7.14), (long + .2 * past, 0, 7.24), bevel=.015, hide="f", tint=STONE)


def inside(m, side):
    """White paint on the bricks, grey up to the height of a hand."""
    a, b = SHELL.line(side, True)
    long, cuts = math.dist(a, b), rects(holes(side, True))
    with m.along(a, b):
        panel(m, "whitebrick", [(0, FLOOR), (long, FLOOR), (long, EAVES), (0, EAVES)], cuts, cut=1.4, tint=INSIDE)
        own.strips(m, own.between(0, long, [(p, r) for p, low, r, _ in cuts if low < 1.2]), .006, FLOOR, 1.15, "#5f7f78")
        wear.band(m, "splash", 0, long, .1, 1.1, .5, -.0065, cuts)
        for text, x, z, high in LETTERS.get(side, ()):
            signs_more.painted(m, text, x, z, high, "block", "#a8412f", left=1.)


def openings(m):
    """Iron windows all round, the roller door that is never down, and the small door that stands open."""
    for side, cuts in WINDOWS.items():
        with m.along(*SHELL.line(side)):
            for a, b, low, high in holes(side)[:len(cuts)]:
                iron(m, a, low, b, high)
    with m.along(*SHELL.line("front")):
        a, b = sorted(SHELL.spot("front", v) for v in ROLL[:2])
        steel_more.roller(m, (a + b) / 2, FLOOR, b - a, ROLL[3] - FLOOR, 0, .92, "#8fa39b", age=.4)
        low = FLOOR + .92 * (ROLL[3] - FLOOR - .16)
        box(m, "steel", (a - .07, -.07, low - .014), (b + .07, -.016, low + .004), bevel=0, tint="#6f7a76")          # closes the curtain from below
        c = SHELL.spot("front", DOOR[0])
        with m.at(c - .06, .12, FLOOR, turn=-76):
            leaf(m)
    for x in (ROLL[0] - .28, ROLL[1] + .28):
        with m.at(x, 10.35):
            rod(m, "steel", (0, 0, 0), (0, 0, .95), .085, 14, tint="#d9a521"), rod(m, "steel", (0, 0, .5), (0, 0, .66), .087, 14, tint="#1d1e1f")


def iron(m, x0, z0, x1, z1):
    """An iron window of small panes. Some are painted over from inside, some have been mended with board, one light in the middle tips open."""
    nx, nz = round((x1 - x0) / .46), max(2, round((z1 - z0) / .5))
    xs, zs = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1)
    bars(m, "iron", [(x - .016, z0, x + .016, z1) for x in xs[1:-1]] + [(x0, z - .016, x1, z + .016) for z in zs[1:-1]] + [(x0, z0, x0 + .05, z1), (x1 - .05, z0, x1, z1), (x0, z0, x1, z0 + .05), (x0, z1 - .05, x1, z1)], .13, .17, back=True, tint=IRON)
    clear, blind = [], []
    for p, q in zip(xs, xs[1:]):
        for r, s in zip(zs, zs[1:]):
            (clear if m.chance(.78) else blind).append([(p, .15, r), (q, .15, r), (q, .15, s), (p, .15, s)])
    smart.sheet(m, clear, "#a9c4bd", .4)
    for q in blind:
        m.both("gloss", [q[:2], q[3:1:-1]], tint=m.pick(("#c9cdbf", "#b9c4b4", "#8fa39b", "#d9d3bd")))


def leaf(m):
    """The small door, of sheet iron, green on both sides."""
    box(m, "paint", (0, -.025, .01), (1.12, .025, 2.36), bevel=.004, tint=GREEN)
    for y in (-.05, .025):
        for z in (.12, 1.1, 2.1):
            box(m, "paint", (.05, y, z), (1.07, y + .025, z + .14), bevel=.004, tint="#345a4e")
    for y in (-.07, .07):
        rod(m, "steel", (1.02, y, .98), (1.02, y, 1.12), .012, 7)


def slab(m):
    """A floor of worn concrete, painted lines on it, and the sill the lorries have rounded."""
    floor(m, "concrete", [(-12.7, -9.7), (12.7, -9.7), (12.7, 9.7), (-12.7, 9.7)], FLOOR, cut=1.6, tint="#a9a59b")
    for a, b, _, _ in (ROLL, DOOR):
        m.quads("concrete", [[(a, 9.7, FLOOR), (b, 9.7, FLOOR), (b, 10.3, FLOOR), (a, 10.3, FLOOR)], [(a, 10.3, FLOOR), (b, 10.3, FLOOR), (b, 10.9, 0), (a, 10.9, 0)]], tint="#a09b90")
        m.quads("concrete", [[(a, 10.3, 0), (a, 10.9, 0), (a, 10.89, .002), (a, 10.3, FLOOR)][::-1], [(b, 10.3, 0), (b, 10.9, 0), (b, 10.89, .002), (b, 10.3, FLOOR)]], tint="#a09b90")
    z = FLOOR + .004
    for p, q in (((-8.2, 9.4), (-8.2, -4.2)), ((-3., 9.4), (-3., -8.6)), ((-8.2, -4.2), (-7.2, -4.2))):
        yard_more.line(m, p, q, .1, z, "#d9a521", .6, "#a9a59b")
    for k in range(6):          # keep clear: the lift opens here
        yard_more.line(m, (-7.1 + .42 * k, -4.9), (-6.7 + .42 * k, -6.9), .1, z, "#d9a521", .7, "#a9a59b")
    for x, y, s in ((-5.6, 5.8, 1.3), (-6.4, 2.9, .8), (9.3, -2., 1.2), (-10.3, 5.2, 1.)):
        yard_more.oil(m, x, y, z, s, .7)


# roof ---------------------------------------------------------------------------------------------------------

SKY = [(x, y) for x in (-6., 1., 8.) for y in (-4.6, 4.6)]


def roof(m):
    """Boards on purlins, tarred felt over them, six skylights, tanks and the back of the parapet."""
    lights = [(x - 1., y - 1.3, x + 1., y + 1.3) for x, y in SKY]
    square = [(-12.7, -9.7), (12.7, -9.7), (12.7, 9.7), (-12.7, 9.7)]
    floor(m, "teak", square, EAVES, lights, cut=3.5, flip=True, tint="#8f8578"), floor(m, "membrane", square, EAVES + .2, lights, cut=2.5, tint="#a9a69b")
    for x0, y0, x1, y1 in lights:
        for k, (p, q) in enumerate((((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0)))):
            with m.along(p, q):
                long = math.dist(p, q)
                m.quads("gloss", [[(0, 0, EAVES), (long, 0, EAVES), (long, 0, EAVES + .42), (0, 0, EAVES + .42)]], tint="#dcd8cc"), box(m, "seam", (-.05 * (k % 2), .006, EAVES + .2), (long + .05 * (k % 2), .05, EAVES + .44 + .004 * (k % 2)), bevel=0, hide="b", tint="#9aa19d")
        m.quads("plastic", [[(x0 - .01, y0 - .01, EAVES + .438), (x1 + .01, y0 - .01, EAVES + .438), (x1 + .01, y1 + .01, EAVES + .438), (x0 - .01, y1 + .01, EAVES + .438)]], tint="#cfe0dc"), m.quads("led", [[(x0, y1, EAVES + .41), (x1, y1, EAVES + .41), (x1, y0, EAVES + .41), (x0, y0, EAVES + .41)]], tint="#8fa9ab")
    parapet(m)
    with m.at(9.5, -6.9, EAVES + .2):
        rooftop.tank(m, "wood", .8, 1.2, .25)
    with m.at(-9.6, -.3, EAVES + .2):
        rooftop.turbine(m)
    with m.at(4.5, .2, EAVES + .2):
        rooftop.turbine(m)
    with m.at(0, 0, EAVES + .2):
        mended(m)


def mended(m):
    """What sixty rainy seasons have left on the roof: smears of tar, water that stays, gulls, a hatch over the ladder and a loft for pigeons that come home."""
    for x, y, w, d in ((-9.8, 5.2, 2.6, 1.4), (4.4, 7.9, 3.4, .9), (-2.4, -7.9, 1.8, 1.6), (11., 2.1, 1.2, 2.6), (-2.3, 4., .9, 2.2)):
        with m.at(x, y, 0):
            rooftop.patch(m, "tar", w, d, on="membrane")
    rooftop.puddle(m, 5., -2.4, .004, 2.6, 1.5), rooftop.puddle(m, -10.4, -5.6, .004, 1.7, 2.2)
    with m.at(-9., -8.6):
        rooftop.hatch(m, on="membrane")
    for k in range(7):          # boards to walk on, from the hatch to the loft
        box(m, "dock", (-7.9 + 1.02 * k, -8.85 + .03 * (k % 3), .0), (-6.92 + 1.02 * k, -8.35 + .03 * (k % 3), .05), bevel=0, hide="b", tint="#b5aea0")
    with m.at(1.2, -8.2):
        loft(m)


def loft(m):
    """A pigeon loft of old boards, blue once, wire in front, a shelf to land on."""
    for lo, hi, paint in (((-1.3, -.6, .3), (1.3, -.55, 1.8), "#6f93a0"), ((-1.295, -.55, .302), (-1.25, .595, 1.796), "#6f93a0"), ((1.25, -.55, .302), (1.295, .595, 1.796), "#6f93a0"), ((-.1, .55, .3), (1.25, .6, 1.8), "#7d9fa8"), ((-1.3, .55, .3), (-.1, .6, .55), "#6f93a0"), ((-1.25, -.55, .3), (1.25, .55, .34), "#a59a88")):
        box(m, "paint", lo, hi, bevel=0, tint=paint)
    for x in (-1.2, 1.2):
        for y in (-.5, .5):
            box(m, "bare", (x - .05, y - .05, 0), (x + .05, y + .05, .3), bevel=0, hide="tb", tint="#a59a88")
    m.both("mesh", [[(-1.25, .58, .55), (-.1, .58, .55)], [(-1.25, .58, 1.8), (-.1, .58, 1.8)]], tint="#c9cdc9")
    with m.at(0, 0, 1.86, tip=-7):
        box(m, "zinc", (-1.5, -.8, 0), (1.5, .95, .03), bevel=0, tint="#b5b9b5")
    box(m, "bare", (-1.2, .6, .5), (-.15, .95, .53), bevel=0, tint="#b5a58e"), rod(m, "bare", (-1.25, 0, 1.1), (-.1, 0, 1.1), .018, 5, tint="#b5a58e")
    rooftop.mess(m, 2.6, 1.6, on="membrane")


def parapet(m):
    """The back of the low wall round the roof, its steps, and the stones that cover it."""
    for side in WINDOWS:
        a, b = SHELL.line(side, True)
        with m.along(a, b):
            m.quads("stucco", [[(0, 0, EAVES + .2), (math.dist(a, b), 0, EAVES + .2), (math.dist(a, b), 0, TOP), (0, 0, TOP)]], tint="#b9ad98")
        line = crown(side, math.dist(*SHELL.line(side)))
        with m.along(*SHELL.line(side)):
            for (p, z), (q, w) in zip(line, line[1:]):
                if z == w:
                    box(m, "concrete", (min(p, q) - .05, -.06, z - .004 * (side in ("left", "right"))), (max(p, q) + .05, .36, z + .09 + .006 * (side in ("left", "right"))), bevel=.012, tint=STONE)
                    continue
                low, high = sorted((z, w))
                m.quads("redbrick", [[(p, 0, low), (p, .3, low), (p, .3, high), (p, 0, high)][::1 if w > z else -1]], tint=BRICK)
            for (p, z), (q, _) in zip(line[::2], line[1::2]):
                if z > TOP:
                    m.quads("stucco", [[(p, .3, TOP), (q, .3, TOP), (q, .3, z), (p, .3, z)]], tint="#b9ad98")


def trusses(m):
    """Seven trusses of riveted angles, green once, on brackets in the walls; purlins and the pipes for the wires between them."""
    for x in np.linspace(-11., 11., 6):
        steel.truss(m, (x, -9.69, EAVES - .16), (x, 9.69, EAVES - .16), .62, 10, tint=GREEN, plates=False)
        for s in (-1, 1):
            box(m, "concrete", (x - .16, min(9.7 * s, 9.35 * s), EAVES - 1.0), (x + .16, max(9.7 * s, 9.35 * s), EAVES - .8), bevel=.01, tint=STONE)
    for y in np.linspace(-8.4, 8.4, 7):
        box(m, "teak", (-12.7, y - .05, EAVES - .15), (12.7, y + .05, EAVES), bevel=0, hide="lrt", tint="#9a8f80")
    for x, y, z in LAMPS:
        shade(m, x, y, z)
    for x, y in ((-6., -6.8), (-6., 6.), (1., -2.5), (1., -8.), (9., -8.), (-10.8, 3.), (5.7, 1.)):
        shade(m, x, y, 5.6)


def shade(m, x, y, z):
    """A wide enamel lamp on a pipe."""
    shape = [(.33, 0), (.31, .06), (.19, .17), (.07, .22), (.07, .34)]
    lathe(m, "gloss", shape, x, y, z, 18, tint="#2f5f52"), lathe(m, "gloss", [(0, .212)] + [(r * .97, h - .008 * (h > 0)) for r, h in shape[:4]][::-1] + [(.33, 0)], x, y, z, 18, tint="#f1ecdd")
    lathe(m, "lamp", [(0, -.02), (.06, .0), (.075, .07), (.04, .15), (0, .17)], x, y, z, 10, tint="#ffe3b0"), rod(m, "steel", (x, y, z + .33), (x, y, EAVES), .012, 6, end="none")


# signs and the street -----------------------------------------------------------------------------------------

def signboard(m):
    with m.along(*SHELL.line("front")):
        with m.at(12.1, 0, 0):
            signs.board(m, "DRY STORAGE CO.", 6.6, 1.25, "BOATS  ·  TRUNKS  ·  NO QUESTIONS", "slab", "#f1e3bd", "#23463f", "frame", "#c98a2b", "#e0b45a", side="#c98a2b", hold="wall", lift=4.58, age=.5)
        for x in (9.5, 12.1, 14.7):
            lamps.gooseneck(m, x, 0, 6.62, .6, .17, "#23463f", age=.4, lights=x == 12.1)
        signs_more.painted(m, "1911", 12., 7.72, .46, "slab", "#efe2c4", left=.97)
        signs_more.notice(m, "no_parking", 22.9, 1.9, .5, "plate")
        with m.at(0, .108, 0):
            signs_more.posted(m, 11.9, 1.75, 2.2, 1.2, 6)
        own.tin_hood(m, SHELL.spot("front", 5.6), 2.95, 2.1), lamps.bulkhead(m, SHELL.spot("front", 4.75), 0, 2.3, .12, lights=False)
    with m.along(*SHELL.line("left")):          # the firm that built the place, almost gone
        signs_more.painted(m, "KEY LENTO", 10., 3.1, .44, "slab", "#efe6d0", left=.96, y=-.006), signs_more.painted(m, "SPONGE & TWINE", 10., 1.72, .95, "block", "#efe6d0", fit=10.5, left=.82, field="#3a5f6b")
        signs_more.painted(m, "best wool  ·  glove  ·  velvet", 10., .48, .34, "script", "#efe6d0", left=.97, y=-.006)


def services(m):
    """Meters, pipes and a fire stair's worth of things on the back, gutters that have rusted through, a cold air box."""
    with m.along(*SHELL.line("back")):          # x = x + 13
        steel_more.steel_door(m, 13.1, .1, 1., 2.1, 0, "#3f6a5c"), lamps.bulkhead(m, 13.1, 0, 2.7, .12, lights=False), box(m, "concrete", (12.3, -1.1, -.3), (13.9, 0, .1), bevel=.02, hide="bf", tint="#a09b90")
        fittings.meter(m, 21.2, 0, 1.6, top=6.6), fittings.tap_and_hose(m, 17., 0, .8, age=.7)
        for x in (5.7, 20.35):
            fittings.downpipe(m, x + .62, 0, .06, 7.1, .05, tint="#6f5a4b")
        rooftop.split(m, 10.4, 2.3, drop=.8)
        with m.at(2.6, -.62):
            yard_more.pallets(m, 5, 0, 0, 0, 90)
        with m.at(23.6, -.4):
            yard_more.drums(m, 3, 0, 0, 0, 3)
        with m.at(8.3, -.65):
            household.trap(m, 0, 0, 0, 10), household.trap(m, .1, 0, .42, 4)
        own.tin_hood(m, 13.1, 2.75, 2.4), road.wheelie_bin(m, 14.9, -.5, 0, 4, "#3b5a46"), road.wheelie_bin(m, 15.65, -.52, 0, -7, "#2f5f86", ajar=14)
        with m.at(4.3, 0):
            rooftop.ladder(m, 7.3)
        fittings.conduit(m, [(13.5, -.02, 2.72), (14.85, -.02, 2.72), (14.85, -.02, 1.4)], .014, boxes=(2,))


def street(m):
    """Weeds along the walls, a bench for the man at the door, pots that somebody waters."""
    for x0, x1 in ((-12.8, -9.3), (-2.4, 4.6)):
        planting.thicket(m, [(x1, 10.05), (x1, 10.5), (x0, 10.5), (x0, 10.05)], "wild", .55, back=(3,), dense=.5)
    planting.thicket(m, [(-13.05, -9.8), (-13.05, 9.6), (-13.6, 9.6), (-13.6, -9.8)], "wild", .5, back=(0,), dense=.4, standing=.25)
    planting.thicket(m, [(13.6, -9.8), (13.6, 9.6), (13.05, 9.6), (13.05, -9.8)], "wild", .6, back=(2,), dense=.5)
    wheels.moped(m, 3.3, 10.65, 0, 8, "#e0b45a")
    for x, kind, pot in ((7.25, "snake", "#7a8f6a"), (11.9, "croton", "#b9674c")):
        with m.at(x, 10.5):
            gardens.potted(m, kind, "glazed", .5, tint=pot)
    with m.at(9.5, 10.5):
        box(m, "teak", (-1., -.2, .42), (1., .2, .48), bevel=.008, tint="#9a7a58")
        for s in (-.8, .8):
            box(m, "iron", (s - .03, -.18, 0), (s + .03, .18, .42), bevel=0, hide="tb", tint=IRON)

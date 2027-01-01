"""The quiet pool of the Palacio del Sol: no children, no music before five, a long edge over which the water seems to run away into the sea. White tents, bowls of fire, one
old tree on an island, and a grand piano under its sheet since the pianist left."""
import math

import numpy as np

from parts.fountains import urn
from parts.furniture import lounger, umbrella
from parts.furniture_light import round_table
from parts.mouldings import blocks
from parts.plants import bush
from parts.plants_more import bismarck, tree
from parts.pools import pool_ladder
from parts.resort import daybed
from shop.colour import tint as light
from shop.letters import lay, moved, raised
from shop.order import model
from shop.solids import lathe, rod

from .palacio_kit import GOLD, WHITE
from .palacio_lagoon import BAR, ISLE, _bottles
from .palacio_sea import scallop, seahorse
from .palacio_water import DECK, FLOOR, STONE, WATER, Lagoon, basin, deck, hedges, level, outward, planter, stones, under_water

SAGE, MILK, SHADE, NIGHT = "#a9b8a0", "#f4efe4", "#6f8577", "#2d4a50"
LONG = (19.2, 27.6)                                        # where the water runs over its edge


@model("sol_lagoon_pool_02", dirt=.3, rays=20)
def cove(m, n):
    pool = Lagoon(6)
    basin(m, pool, lambda x, y: np.clip(.55 - y / 24, 0, 1), "#b9e4dc", "#17566e", "#3f9fa8")
    stones(m, pool, gaps=(LONG,), paint="#f3efe6", band=SHADE, stuff="smooth"), deck(m, pool, paints=("#b9c7b0", "#fbf7ee", "#fbf7ee", "#a9bba4", "#fbf7ee"), skirt="#c9d0c2")
    under_water(m, pool, [t for t in range(0, 30, 2) if not LONG[0] < t < LONG[1]]), long_edge(m, pool), island(m), bar(m), shelf(m, pool), wall_of_shells(m, pool)
    tents(m, pool), piano(m, pool), beds(m, pool), greens(m, pool), by_the_sea(m, pool), hedges(m, pool, ((.9, 2.05), (2.75, 3.75), (4.45, 5.1), (5.9, 6.8), (11.7, 12.8), (27.9, 28.8)))


def long_edge(m, pool):
    """The far side: a lip of dark stone level with the water, which slips over it into a bed of pebbles. Bowls of fire stand in a row behind."""
    t, p = pool.edge(180)
    use = (t >= LONG[0] - .18) & (t <= LONG[1] + .18)
    p, out = p[use], outward(p)[use]
    net = lambda *line: np.stack([level(p + out * far, z) for far, z in line])[:, ::-1]
    m.grid("smooth", net((0, FLOOR), (0, WATER - .012), (.34, WATER - .012), (.40, DECK + .02)), tint=NIGHT)
    m.grid("water", net((-.02, WATER), (.33, WATER + .002), (.42, DECK + .035)), tint="#7fd0d4", fade=.45)
    m.grid("grit", net((.38, DECK + .025), (1.25, DECK + .025)), tint="#dfe2da")
    m.grid("smooth", net((1.22, DECK), (1.22, DECK + .1), (1.36, DECK + .1), (1.36, DECK)), tint=MILK)
    for end in (0, -1):
        x, y = p[end] + out[end] * .68
        lathe(m, "smooth", [(.74, 0), (.74, .62), (.82, .66), (.82, .78), (0, .78)], x, y, 0, 20, limit=45, tint=MILK), _fire(m, x, y, .78, .52, True)
    for k, at in enumerate((20.9, 22.6, 24.2, 25.9)):
        x, y, turn = pool.at(at, .82)
        with m.at(x, y, DECK, turn=turn):
            blocks(m, "smooth", [(-.24, -.24, 0)], [(.24, .24, .62)], "klrft", MILK), _fire(m, 0, 0, .62, .40, True)


def _fire(m, x, y, z, r, lights):
    """A bowl of dark bronze with flames in it."""
    lathe(m, "smooth", [(r * .3, z), (r * .75, z + r * .18), (r, z + r * .52), (r * 1.04, z + r * .56), (r * .9, z + r * .5), (0, z + r * .42)], x, y, 0, 16, limit=45, tint="#4a4038")
    lathe(m, "stone", [(r * .88, z + r * .44), (r * .5, z + r * .56), (0, z + r * .6)], x, y, 0, 11, limit=80, tint="#3a302a")
    lathe(m, "lamp" if lights else "led", [(r * .34, z + r * .56), (r * .2, z + r * .68), (0, z + r * .72)], x, y, 0, 8, limit=80, tint="#ffab45")
    for k in range(9):
        a, far = math.radians(40 * k + m.rnd(-12, 12)), r * (0 if k == 0 else .5 if k % 2 else .27)
        _tongue(m, x + far * math.cos(a), y + far * math.sin(a), z + r * .5, r * (1.9 if k == 0 else m.rnd(.7, 1.05) if k % 2 else m.rnd(1.1, 1.5)), math.degrees(a))


def _tongue(m, x, y, z, high, turn):
    """One flame: two thin blades through one another that bend as they rise, pale at the foot and red at the tip."""
    wide, up = (.10, .25, .30, .19, .09, .008), (0, .14, .34, .58, .8, 1.)
    bend = np.array([0, .02, -.03, .05, .10, .02]) * high * m.pick((-1, 1)) * m.rnd(.7, 1.3)
    paint = np.repeat(np.array([light(v) for v in ("#ffe2a0", "#ffc65a", "#ff9a2c", "#f26a18", "#cc3f12", "#8a2410")]), 2, 0)
    for spin in (0, 90):
        c, s = math.cos(math.radians(turn + spin)), math.sin(math.radians(turn + spin))
        rows = [[(x + (side * w * high + b) * c, y + (side * w * high + b) * s, z + v * high) for side in (-.5, .5)] for w, v, b in zip(wide, up, bend)]
        m.both("led", rows, tint=paint, thick=.0006)


def island(m):
    """Round and low, with a bench of stone about its edge, an old flame tree, and mattresses in its shade. Round stones lead over from the tents."""
    x, y = ISLE
    lathe(m, "smooth", [(3.95, FLOOR), (3.95, .62), (4.05, .64), (4.05, .74), (3.35, .74), (3.35, .56)], x, y, 0, 40, limit=40, tint=MILK)
    lathe(m, "grit", [(3.4, .6), (1.5, .6)], x, y, 0, 40, tint="#e6e2d5"), lathe(m, "smooth", [(1.5, .55), (1.5, .84), (1.25, .84), (1.25, .7)], x, y, 0, 28, limit=40, tint=SAGE)
    lathe(m, "soil", [(1.3, .78), (0, .84)], x, y, 0, 20)
    tree(m, "poinciana", 4.75, 7.6, clear=2.4, r=.2, x=x, y=y, z=.72)
    for k in range(5):
        a = math.radians(72 * k + 18)
        daybed(m, x + 2.35 * math.cos(a), y + 2.35 * math.sin(a), .6, math.degrees(a) - 90, 1.5, 1.15, tint="#c9b48e", cushions=(SAGE, "white"))
    for k in range(8):                                           # lanterns in its branches
        a, far = math.radians(45 * k + 10), 1.7 + .9 * (k % 2)
        _lantern(m, x + far * math.cos(a), y + far * math.sin(a), 2.3 + .2 * (k % 3), 3.9)
    for k, v in enumerate(np.arange(4.75, 16.4, 1.02)):
        lathe(m, "smooth", [(.46, FLOOR), (.46, .33), (.43, .36), (0, .36)], x + .34 * math.sin(k * 1.1), y + v, 0, 16, limit=45, tint=m.pick((MILK, "#e6e3d8")))


def _lantern(m, x, y, z, top=None, lights=False):
    """A lantern of white wire with a candle, hanging from top or standing."""
    blocks(m, "lamp" if lights else "led", [(x - .05, y - .05, z + .04)], [(x + .05, y + .05, z + .17)], "klrft", "#ffd28a")
    blocks(m, "gloss", [(x - .11, y - .11, z), (x - .11, y - .11, z + .34), *[(x + a * .1 - .012, y + b * .1 - .012, z) for a in (-1, 1) for b in (-1, 1)]], [(x + .11, y + .11, z + .03), (x + .11, y + .11, z + .38), *[(x + a * .1 + .012, y + b * .1 + .012, z + .35) for a in (-1, 1) for b in (-1, 1)]], "klrftb", WHITE)
    if top:
        rod(m, "steel", (x, y, z + .38), (x, y, top), .006, 3, end="none", tint="charcoal")


def bar(m):
    """The bar is called Silence. White posts, a roof of laths with a sail laid over half of it, a counter of pale stone, seats in the water."""
    x, y = BAR
    with m.at(x, y, 0):
        blocks(m, "smooth", [(-4.4, -2.3, FLOOR)], [(4.4, 2.3, .20)], "klrft", "#a7cfc8"), blocks(m, "smooth", [(-3.3, -1.5, .2)], [(3.3, 1.5, .42)], "klrft", MILK)
        posts = [(a, b) for a in (-4.1, -1.4, 1.4, 4.1) for b in (-2.1, 2.1)]
        blocks(m, "smooth", [(a - .09, b - .09, .2) for a, b in posts], [(a + .09, b + .09, 3.0) for a, b in posts], "klrf", WHITE)
        blocks(m, "smooth", [(-4.7, b - .07, 2.9) for b in (-2.1, 2.1)], [(4.7, b + .07, 3.14) for b in (-2.1, 2.1)], "klrftb", WHITE)
        at = np.arange(-4.6, 4.7, .31)
        blocks(m, "smooth", [(v, -2.6, 3.14) for v in at], [(v + .07, 2.6, 3.28) for v in at], "klrftb", WHITE)
        u, v = np.meshgrid(np.linspace(-3.6, 3.2, 9), np.linspace(-2.5, 1.2, 5))
        m.both("canvas", np.dstack([u, v, 3.34 + .05 * np.cos(u * 10.) * 0 + .06 * np.sin(u * 2.1 + v)]), tint=SAGE)
        _counter(m, 0), _counter(m, 180), _bottles(m)
        _lantern(m, -2.6, 0, 2.2, 3.1, True), _lantern(m, 0, 0, 2.2, 3.1, True), _lantern(m, 2.6, 0, 2.2, 3.1, True)


def _counter(m, turn):
    """One long side of the bar: pale stone lit from under its top, five seats, the name."""
    with m.at(turn=turn):
        blocks(m, "smooth", [(-3.2, -1.35, .42)], [(3.2, -1.0, 1.28)], "klrf", "#dfe4da"), blocks(m, "marble", [(-3.42, -1.62, 1.28)], [(3.42, -.9, 1.35)], "klrftb", "white")
        blocks(m, "led", [(-3.15, -1.37, .5)], [(3.15, -1.35, .53)], "klrtb", "#c8f2e6")
        for a in np.linspace(-2.7, 2.7, 5):
            _seat(m, a, -2.05)
        blocks(m, "smooth", [(-1.35, -2.24, 2.55)], [(1.35, -2.19, 2.88)], "klrftb", NIGHT), raised(m, "gloss", moved(lay("SILENCIO", "roman", .24), 0, 2.715), .025, -2.24, "#ffe2a0", soft=0)


def _seat(m, x, y):
    lathe(m, "smooth", [(.17, .2), (.05, .26), (.045, .74), (.19, .80), (.2, .86), (0, .88)], x, y, 0, 11, limit=50, tint=WHITE), lathe(m, "canvas", [(.2, .86), (.17, .93), (0, .94)], x, y, 0, 11, limit=50, tint=SAGE)


def shelf(m, pool):
    """A shallow step along the west side, where beds stand with their feet in the water."""
    t = np.linspace(12.1, 17.3, 41)
    p = pool.line(t, pool.w * .42, pool.d * .40, .10)
    way = np.gradient(p, axis=0)
    way /= np.hypot(*way.T)[:, None]
    out, far = np.column_stack([way[:, 1], -way[:, 0]]), 3.1 * np.clip(np.minimum(t - 12.1, 17.3 - t) / .7, 0, 1) ** .5
    net = np.stack([level((p - out * f[:, None])[::-1], z) for f, z in ((far + .02, FLOOR - .02), (far, .19), (far * .5, .195), (far * 0 + .01, .2))])
    m.grid("pooltiles", net, tint="#e2f6f0")
    for k, at in enumerate((12.9, 13.9, 14.9, 15.9, 16.6)):
        x, y, turn = pool.at(at, -1.45)
        lounger(m, x, y, .2, turn, "white", ("white", SAGE)[k % 2], up=(24, 40, 30, 52, 24)[k], plain=True)
        if k in (1, 3):
            x, y, turn = pool.at(at + .5, -1.5)
            lathe(m, "smooth", [(.2, .2), (.16, .5), (.24, .54), (.24, .58), (0, .58)], x, y, 0, 10, limit=50, tint=WHITE), lathe(m, "glass", [(.03, .58), (.05, .74), (.045, .74), (0, .6)], x + .05, y, 0, 7, limit=50, tint="#e9d9a0", fade=.6)


def wall_of_shells(m, pool):
    """Opposite the long edge a low wall of pale stone with three gilded shells, a sheet of water from each, between two sea horses."""
    x, y, turn = pool.at(8.6, .2)
    with m.at(x, y, 0, turn=turn):
        blocks(m, "smooth", [(-3.5, .0, FLOOR), (-3.65, -.1, 1.5)], [(3.5, .5, 1.5), (3.65, .6, 1.64)], "klrftb", MILK)
        blocks(m, "azulejo", [(-3.3, -.012, .5)], [(3.3, 0, 1.38)], "klrtb", "#dfeee6")
        for a in (-2.1, 0, 2.1):
            scallop(m, a, .74, .56, -.02, .42, 9, GOLD, None, "brass", rows=4)
            t = np.linspace(0, 1, 7)
            line = np.column_stack([-.22 - .55 * t, .86 - (.86 - WATER) * t ** 1.9])
            m.both("glass", np.array([[(a - .26 + .022 * j, q[0], q[1]), (a + .26 - .022 * j, q[0], q[1])] for j, q in enumerate(line)]), tint="#eefafa", fade=.6)
        for s in (-1, 1):
            with m.at(s * 3.1, .25, 1.64):
                seahorse(m, high=1.7, turn=(0 if s < 0 else 180) + s * 15, seg=8, tint=MILK)
        for a in np.linspace(-2, 2, 5):
            _lantern(m, a, .25, 1.64)
        with m.at(0, .5, 0, turn=180):                           # its other side, towards the house
            blocks(m, "azulejo", [(-3.3, -.012, .36)], [(3.3, 0, .66)], "klrtb", "#dfeee6")
            raised(m, "brass", moved(lay("CALA DEL SILENCIO", "roman", .34, fit=(5.6, .36)), 0, 1.06), .035, 0, GOLD, soft=0)


def tents(m, pool):
    """Five white tents with a bed in each, one with its curtains drawn."""
    for k, t in enumerate((2.4, 4.1, 5.5, 11.3, 29.2)):
        deep = 2.3 if k < 2 else 2.7
        x, y, turn = pool.spot(t, 2.45, deep / 2 + .1)
        with m.at(x, y, DECK, turn=turn + 180):
            tent(m, deep=deep, drawn=k == 2)
            daybed(m, 0, 0, 0, 180, 1.8, 1.6, tint="#c9b48e", cushions=(SAGE, "white", "#d9a07c"))
            blocks(m, "gloss", [(1.4, .6, 0)], [(1.75, .95, .4)], "klrft", WHITE), _lantern(m, 1.57, .77, .4)


def tent(m, wide=2.5, deep=2.7, high=2.35, drawn=False):
    """Four white posts, a cloth that bellies down between them, curtains tied back at the corners or, for those who want to be alone, drawn in front."""
    a, b = wide / 2, deep / 2
    corners = [(s, t) for s in (-1, 1) for t in (-1, 1)]
    blocks(m, "gloss", [(s * a - .045, t * b - .045, 0) for s, t in corners], [(s * a + .045, t * b + .045, high) for s, t in corners], "klrf", WHITE)
    top, c, d = high + .12, a - .06, b - .06
    blocks(m, "gloss", [(-a - .06, d, high), (-a - .06, -b - .06, high), (c, -d, high), (-a - .06, -d, high)], [(a + .06, b + .06, top), (a + .06, -d, top), (a + .06, d, top), (-c, d, top)], "klrftb", WHITE)
    u, v = np.meshgrid(np.linspace(-1, 1, 17), np.linspace(-1, 1, 7))
    belly = top + .035 - .17 * np.sin((u + 1) * math.tau) ** 2 * (1 - v ** 4)
    m.both("canvas", np.dstack([u * (a + .1), v * (b + .1), belly]), tint="#fbf8f0", thick=.012)
    for x in (-.5, 0, .5):                                       # the rods it lies over, and its hem that hangs down all round
        rod(m, "gloss", (x * (a + .1), -b, top), (x * (a + .1), b, top), .014, 5, tint=WHITE)
    hem = np.array([(-a - .1, -b - .1), (a + .1, -b - .1), (a + .1, b + .1), (-a - .1, b + .1), (-a - .1, -b - .1)])
    for p, q in zip(hem, hem[1:]):
        line = p + (q - p) * np.linspace(0, 1, 13)[:, None]
        m.both("canvas", np.stack([level(line, top + .04), level(line, top - .13 - .035 * (np.arange(13) % 2))]), tint=MILK)
    for s, side in corners:
        _curtain(m, s, side, a, b, high, drawn)


def _curtain(m, s, side, a, b, high, drawn):
    """A curtain: gathered at the rail, drawn in by its cord, loose below; or hanging shut."""
    t, shut = np.linspace(0, 1, 17), drawn and side > 0
    line = lambda far, z: np.column_stack([s * (a - .06 - far * t), side * b + .055 * np.sin(t * 31 + s), np.full(17, z)])
    hang = ((a - .06, high), (a - .05, 1.2), (a - .04, .06)) if shut else ((.62, high), (.5, 1.7), (.16, 1.1), (.24, .6), (.32, .06))
    m.both("canvas", np.stack([line(far, z) for far, z in hang]), tint=SAGE if s * side > 0 and not drawn else "#fbf8f0", thick=.012)


def piano(m, pool):
    """A concert grand under a white sheet, its stool before it, an empty glass on top."""
    x, y, turn = pool.at(18.2, 2.5)
    line = np.array([(-.76, 0), (.76, 0), (.76, .55), (.62, 1.1), (.28, 1.55), (-.1, 1.95), (-.5, 2.02), (-.74, 1.75), (-.76, 0)])
    many = np.array([np.interp(np.linspace(0, 8, 49), range(9), line[:, j]) for j in (0, 1)]).T
    mid = np.array([-.05, .85])
    fold = 1 + .05 * np.sin(np.linspace(0, 2 * np.pi * 12, 49))
    with m.at(x, y, DECK, turn=turn + 205):
        rows = [(1.06, .34, fold), (1.04, .62, 1 + (fold - 1) * .6), (1.015, .96, 1.), (.985, 1.01, 1.), (.5, 1.05, 1.), (.0, 1.06, 1.)]
        m.grid("canvas", np.stack([level(mid + (many - mid) * s * np.broadcast_to(f, 49)[:, None], z) for s, z, f in rows]), tint="#f3efe6")
        m.put("dark", level(line[:-1][::-1] * .97, .55), [(0, j, j + 1) for j in range(1, 7)], tint="black")
        for a, b in ((-.62, .25), (.62, .25), (-.4, 1.7)):
            lathe(m, "gloss", [(.05, 0), (.04, .08), (.07, .56)], a, b, 0, 9, limit=50, tint="#17181a")
        blocks(m, "gloss", [(-.35, -.75, .44), (-.32, -.72, 0), (.26, -.72, 0), (-.32, -.43, 0), (.26, -.43, 0)], [(.35, -.37, .52), (-.26, -.66, .44), (.32, -.66, .44), (-.26, -.37, .44), (.32, -.37, .44)], "klrftb", "#17181a")
        lathe(m, "glass", [(.035, 1.05), (.01, 1.07), (.01, 1.14), (.05, 1.24), (.045, 1.24), (0, 1.15)], .4, .5, 0, 9, limit=50, tint="#f0f4f0", fade=.5)
        _lantern(m, -1.25, .2, 0)


def beds(m, pool):
    """Pairs of beds far apart, white and sage, a low table between, all of them towards the long edge."""
    for k, t in enumerate((.6, 7., 10.1)):
        x, y, turn = pool.at(t, 2.2)
        with m.at(x, y, DECK, turn=turn):
            for s in (-.95, .95):
                lounger(m, s, 0, 0, m.rnd(-3, 3), "white", (SAGE, "white")[k % 2], up=m.pick((22, 36)), plain=True)
            round_table(m, 0, .2, 0, .24, .44, things=1)


def greens(m, pool):
    """Silver palms in beds of sage green, white jars on the deck."""
    for t, out, rx, ry, flowers in ((3.25, 2.9, 1.25, 1., ("ixora", "buttonwood")), (12.2, 3.1, 1.2, 1., ("buttonwood", "ixora")), (1.5, 3.1, 1.2, 1., ("buttonwood", "croton")), (28.3, 3.0, 1.1, 1., ("buttonwood",))):
        x, y, turn = pool.spot(t, out, ry + .07)
        planter(m, x, y, rx, ry, .62, SAGE, flowers, turn=turn, ring=.75)
        bismarck(m, 2.3, .7, x=x, y=y, z=DECK + .5, plain=True)
    for t in (4.8, 10.9, 19.5, 27.3, 14.2, 17.5):
        x, y, turn = pool.spot(t, 3.4 if 11 < t < 18 else 2.7, .5)
        with m.at(x, y, DECK):
            urn(m, h=1.15, plain=True, stuff="smooth", tint=MILK)
            with m.at(z=1.0):
                bush(m, "ixora" if t < 12 else "buttonwood", .75, .6, plain=True)
    for t in (11.8, 29.9):
        x, y, turn = pool.at(t, .05)
        pool_ladder(m, x, y, STONE, turn + 180, deep=.3, steps=1)


def by_the_sea(m, pool):
    """Behind the fires: beds that look out to sea, and between them benches of pale stone with a lantern at each end."""
    for t in (20.1, 23.4, 26.7):
        x, y, turn = pool.at(t, 3.0)
        with m.at(x, y, DECK, turn=turn + 180):
            for s in (-.85, .85):
                lounger(m, s, .2, 0, m.rnd(-3, 3), "white", "white" if s < 0 else SAGE, up=m.pick((22, 36)), towel=m.pick((None, "white")), plain=True)
            umbrella(m, 0, .2, 0, 1.5, tints=("white", "white"), plain=True)
    for t in (21.75, 25.05):
        x, y, turn = pool.at(t, 3.1)
        with m.at(x, y, DECK, turn=turn):
            blocks(m, "smooth", [(-1.3, -.2, 0), (.95, -.2, 0), (-1.45, -.26, .4)], [(-.95, .2, .4), (1.3, .2, .4), (1.45, .26, .5)], "klrftb", MILK), blocks(m, "canvas", [(-.85, -.24, .5)], [(.85, .24, .57)], "klrft", SAGE)
            _lantern(m, -1.18, 0, .5), _lantern(m, 1.18, 0, .5)



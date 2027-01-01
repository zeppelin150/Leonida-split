"""La Concha, the second beach club: one great palm roof on trunks the sea has washed up, a bar of bamboo with swings to sit on, sand underfoot, nets, torches,
and a pink conch as long as a man over the way in."""
import math

import numpy as np

from parts import animals, cloth, docks, fittings, furniture, gardens, marine_more, plants, props, roofs_more, rooftop, rooms, shopfront, signs, signs_more, walls
from parts.doors import Door
from parts.porch import deck as boards
from parts.windows import Window
from shop import letters
from shop.order import model
from shop.solids import beam, box, floor, lathe, panel, plate, rod, tube

from . import lagoon_club as club
from . import lagoon_craft as craft
from . import lagoon_drift as drift
from . import lagoon_roofs as tops
from . import lagoon_things as things
from .lagoon_club import BAR, BLOCK, D, FEET, FLOOR, LIE, LONG, POSTS, SHADE, SPOTS, TOP, W
from .lagoon_drift import CANE, PALE

PLASTER, CORAL, SEA = "#ecd0a2", "#f08f86", "#3fa79c"
MID, ENDS, ROOF, RIDGE = 1.8, 5.6, ((4.75, 3.57), (2.9, 5.02), (.05, 8.3)), 5.9     # the big roof: its middle across, the middles of its round ends, its eave,
                                                                          # knee and top, and half the length of its ridge


@model("sol_beach_club_{:02d}", (2,), dirt=.9)
def la_concha(m, n):
    """Driftwood, bamboo, rope, palm leaf; coral and sea green for paint."""
    ground(m), kitchen(m), palapa(m), bar(m), gate(m), beach(m), corners(m), roof(m), yard(m)


def under(x, y):
    """The underside of the big roof over a spot."""
    far = math.hypot(y - MID, max(0, abs(x) - ENDS))
    (r0, z0), (r1, z1), _ = ROOF
    return z0 + (r0 - far) * (z1 - z0) / (r0 - r1) - .12


def ground(m):
    """Sand held by logs, a path of boards to the bar and along it, clay tiles where the barmen walk."""
    x, y = W - .02, D - .02
    floor(m, "sand", [(-x, -y), (x, -y), (x, y), (-x, y)], FLOOR, cut=1.7, tint="#fdf3df")
    for a, b in (((W, D), (-W, D)), ((-W, D), (-W, -D)), ((-W, -D), (W, -D)), ((W, -D), (W, D))):
        with m.along(a, b):
            panel(m, "rubble", [(0, -1.), (math.dist(a, b), -1.), (math.dist(a, b), .1), (0, .1)], cut=1.5, tint="#d9cbb0")
    drift.logs(m)
    look = dict(stuff="dock", tint=PALE, wide=.24, thick=.05, joists=False, age=.8)
    boards(m, -7.3, 2.15, 7.3, 4.3, FLOOR + .03, "y", **look), boards(m, -1.15, 4.32, 1.15, D - .3, FLOOR + .03, "x", **look)
    floor(m, "concrete", [(-7.4, -2.4), (7.4, -2.4), (7.4, 1.4), (-7.4, 1.4)], FLOOR + .006, cut=2., tint="#ead9b6")
    floor(m, "concrete", [(-11.9, -D + .35), (11.9, -D + .35), (11.9, -8.4), (-11.9, -8.4)], FLOOR + .006, cut=2., tint="#cfc4ae")
    for k, (a, b) in enumerate(((D + .02, D + .36), (D + .36, D + .7))):
        box(m, "bare", (-1.15, a, -.4), (1.15, b, FLOOR - .11 * (k + 1)), bevel=.012, hide="b", tint=PALE)
    for k in range(5):                                                      # behind, planks for the barrels
        x = 4.04 + .2 * k
        beam(m, "bare", (x, -D + .35, FLOOR + .1), (x + m.rnd(-.02, .02), -D - 1.05, .03), .185, .05, bevel=.005, cut=1.6, tint=PALE, vary=.12)
    for x, y, wide, deep in ((-7.3, 3.1, .6, 1.7), (7.25, 3.4, .55, 1.3), (1.12, 7.6, .45, 1.9), (-1.1, 5.6, .4, 1.7)):
        club.blown(m, x, y, wide, deep, .06)


class Beaded:
    """A doorway without a door: strings of beads, and the kitchen behind them."""
    w, h = 1., 2.1

    def hole(self, x, z):
        return (x - self.w / 2, z, x + self.w / 2, z + self.h)

    def draw(self, m):
        frame = (-self.w / 2, 0, self.w / 2, self.h)
        walls.reveals(m, [frame], .16, "bare", PALE, sides="lrt")
        rooms.pane(m, rooms.glimpse(m, "kitchen", self.w, self.h), *frame, frame, .15, .8)
        drift.beads(m, self.w, self.h)
        for a, b in (((-.56, 0), (-.56, 2.2)), ((.56, 0), (.56, 2.2)), ((-.68, 2.17), (.68, 2.17))):
            beam(m, "bare", (a[0], -.03 - .003 * (a[1] > 1), a[1]), (b[0], -.03 - .003 * (a[1] > 1), b[1]), .13, .06, up=(0, -1, 0), bevel=.01, tint=PALE, vary=.1)          # the lintel a hair before the posts


# the kitchen ---------------------------------------------------------------------------------------------------------

def kitchen(m):
    """Lime plaster over coral stone with round corners. A hatch with a shutter of cane, two doors with curtains of beads, shelves of driftwood."""
    hatch = shopfront.Opening(2.5, 1.15, shopfront.hatch, deep=.8, tint=SEA, trim=PALE, inside="butter", top="varnish", lamps=2)
    wc = lambda tint: Door(.9, 2.05, "plank", tint, trim="tan", hood=None, room="dark", knob="lever", step=False)
    club.wall(m, *club.side("front"), [(1.5, 0, wc(CORAL)), (2.9, 0, wc(SEA)), (5.55, 1.0, hatch), (17.1, 0, Beaded()), (20.3, 1.0, Window(1.7, 1.1, "casement", (3, 2), trim="tan", hood=None, room="bar", shutters="board", shade=CORAL))],
              tint=PLASTER, age=.55)
    for name in ("left", "right"):
        club.wall(m, *club.side(name), [(3.0, 1.0, Window(1.0, 1.1, "casement", (2, 2), trim="tan", hood=None, room="drapes", shutters="board", shade=SEA))] if name == "left" else (), tint=PLASTER, age=.6)
    for name, gaps in (("front", ((.45, 1.0), (2.0, 2.4), (3.4, 16.5), (17.7, LONG - .45))), ("left", ((.4, 5.6),)), ("right", ((.4, 5.6),))):
        with m.along(*club.side(name)):
            for p, q in gaps:
                box(m, "rubble", (p, -.11, FLOOR), (q, 0, FLOOR + .62), bevel=.03, cut=1.2, hide="fb", tint="#efe3c9")
    for x in (BLOCK[0], BLOCK[2]):
        for y in (BLOCK[1], BLOCK[3]):
            lathe(m, "rubble", [(.52, -.05), (.44, 1.2), (.4, 3.15), (.5, 3.22), (.5, 3.42), (0, 3.5)], x, y, FLOOR - .05, 11, limit=60, tint="#efe3c9")
    with m.along(*club.side("front")):
        shelves(m)
    with m.along(*club.side("right")):
        signs_more.mural(m, "crab", 4.0, 2.12, 2.1, .95)
    with m.along(*club.side("front")):
        for x, text, paint in ((1.5, "Sirenas", CORAL), (2.9, "Piratas", SEA)):
            things.nameplate(m, text, .74, .24, x, FLOOR + 2.34, tint="cream", ink=paint, stuff="gloss")


def shelves(m):
    """The wall behind the bar: bottles on driftwood, a board with the prices, a net with floats, two small lamps."""
    panel(m, "wicker", [(7.1, 1.36), (16.3, 1.36), (16.3, 3.3), (7.1, 3.3)], y=-.006, cut=1.5, tint="#e7cf9f")
    for a in (7.4, 13.1):
        club.case(m, a, a + 2.9, 1.6, 2.9, 3, PALE, "#d9bd8b", stuff="bare", behind_="wicker")
    club.cabinets(m, 7.1, 16.3, "#c9a678", ("bare", "#e3bd88"), 10, handle="gold")
    signs.cutout(m, "lobster", 11.75, 2.72, 1.05)
    for x, piece in ((10.95, "chalk_happy"), (12.55, "bar_menu")):
        signs_more.notice(m, piece, x, 1.86, .62, "frame")
    for s in (-1, 1):
        lathe(m, "lamp", [(0, 0), (.05, .03), (.05, .09), (0, .12)], 11.75 + s * 1.1, -.12, 2.55, 7, limit=80)


# the big roof --------------------------------------------------------------------------------------------------------

def palapa(m):
    """Palm leaf over everything, with two patches of new leaf, and bulbs strung from the gate to its front."""
    with m.at(0, MID, 0, turn=90):
        tops.bell(m, -ENDS, ENDS, ROOF, longer=RIDGE - ENDS, gaps=(.72, .95), sticks=0, ridge=.42, horns=False)
    ridge(m), trunks(m), hangings(m)
    for x0, x1, low, high in ((3.0, 6.0, -.02, .5), (-4.5, -2.2, .3, .68)):          # where a storm took the leaf
        tops.mended(m, upper_slope, x0, x1, low, high, math.dist(*ROOF[1:]))
    for s in (-1, 1):
        club.bulbs(m, ((s * 1.35, 9.3, 3.7), (s * 4.0, FEET + .55, 3.72), (s * 8.6, FEET + .4, 3.6)))


def trunks(m):
    """What holds the big roof: washed-up trunks, the three in front where the posts always stood, and a ring of thinner ones laid on their heads."""
    front, ends = [(x, FEET) for x in POSTS], [(s * (ENDS + 3.55), MID) for s in (-1, 1)]
    for x, y in front + ends + [(s * 7.2, -1.95) for s in (-1, 1)]:
        drift.driftwood(m, (x, y, FLOOR - .1), (x + m.rnd(-.08, .08), y, under(x, y) - .03), .16, .1, 1)
    sides = [[(s * 7.84, FEET), (s * 9.0, 3.9), (s * (ENDS + 3.55), MID), (s * 8.7, -.5), (s * 7.2, -1.95)] for s in (-1, 1)]
    for ring in [[(-7.84, FEET), (-3.9, 5.75), (0, FEET), (3.9, 5.75), (7.84, FEET)]] + sides:
        tube(m, "bare", [(x, y, under(x, y) - .03) for x, y in ring], .085, 7, tint=PALE, vary=.08)
    for x, y in front:
        docks.lashing(m, x, y, under(x, y) - .05, .17, 4, tint="cream")


def hangings(m):
    """Lamps under baskets over the bar, two nets with glass floats, strings of shells along the eave."""
    for x, y, z in ((-4.3, .9, 3.35), (0, 1.0, 3.55), (4.3, .9, 3.35)):
        drift.pendant(m, x, y, z, under(x, y) - .05, .3)
    drift.hung_net(m, (-9.6, 5.1, 3.55), (-8.3, FEET + .5, 3.6), .8, .1, n=4)
    drift.hung_net(m, (3.1, FEET + .25, under(3.1, FEET) - .1), (7.5, FEET + .25, under(7.5, FEET) - .1), .75, .3, n=8)
    angles = [-.5 + k * .33 for k in range(5)]
    for x, y in [(-ENDS - 4.55 * math.cos(a), MID + 4.55 * math.sin(a)) for a in angles] + [(-5.3 + 1.55 * k, MID + 4.62) for k in range(8)]:
        drift.shells(m, x, y, under(x, y) + .05, m.rnd(.5, .9), 4)


def slope(x, u, side=1, lift=0.):
    """A spot on the steep part of the big roof, a share u of the way from the knee to the ridge, on the beach's side or behind."""
    (r0, z0), (r1, z1) = ROOF[1:]
    way = np.array([0, side * (z1 - z0), r0 - r1]) / math.hypot(z1 - z0, r0 - r1)
    return np.array([x, MID + side * (r0 + (r1 - r0) * u), z0 + (z1 - z0) * u]) + way * lift


def upper_slope(x, u, off):
    """The same for a row of spots on the beach's side, with the way the roof faces there."""
    row = np.array([slope(c, u, 1, off) for c in x])
    return row, np.subtract(slope(0, u, 1, 1.), slope(0, u))


def ridge(m):
    """Along the top a trunk in the forks of crossed poles, and at each end a small gable that lets the smoke out."""
    top = ROOF[2][1]
    for x in np.linspace(-RIDGE + .5, RIDGE - .5, 8):
        for s in (-1, 1):
            a, b = np.array([x + .07 * s, MID + s * .62, top - .42]), np.array([x + .07 * s, MID - s * .3, top + .62])
            rod(m, "bare", a, b + m.dice.uniform(-.05, .05, 3), .045, 6, tint=PALE, vary=.12)
    drift.driftwood(m, (-RIDGE + .1, MID, top + .31), (RIDGE - .1, MID, top + .33), .075, .03, 0)
    smoke_hole(m, -1, top), smoke_hole(m, 1, top)


def smoke_hole(m, s, top, wide=.8, drop=1.):
    """The small gable at one end of the ridge: two slopes of leaf, a plate of wicker in it, crossed poles in front."""
    a, b = s * (RIDGE - .5), s * (RIDGE + 1.15)
    for side in (-1, 1):
        low, high = np.array([(x, MID + side * (wide + .07), top + .108 - drop) for x in np.linspace(a, b, 4)]), np.array([(x, MID + side * .03, top + .168) for x in np.linspace(a, b, 4)])
        tops.courses(m, low[::-side * s], high[::-side * s], frame=False)        # rafters would hang into the big roof
        drift.driftwood(m, (b, MID + side * (wide + .12), top - drop - .05), (b + s * .05, MID - side * .28, top + .62), .05, .02, 0)
    with m.at(s * (RIDGE + .82), MID, 0, turn=90 * s):
        foot = [(-wide, 1.33), (-.4, 1.08), (0, .98), (.4, 1.08), (wide, 1.33)]     # it stands on the round end of the big roof
        plate(m, "wicker", [(y, top - down) for y, down in foot] + [(wide, top - 1.2), (0, top + .05), (-wide, top - 1.2)], .03, tint="#8a6a48")


def bar(m):
    """Bamboo below, one long plank above, nine swings hung from a trunk, cocktails, coconuts, fruit."""
    x0, y0, x1, y1 = BAR
    with m.at(0, 0, FLOOR):
        shopfront.counter(m, ((x1, y1), (x0, y1)), 1.1, .7, "bamboo", "#e6cc92", "bare", "tan", rail=False, stock=False)
    box(m, "bare", (x0, y0, FLOOR), (x1, y0 + .55, FLOOR + .86), bevel=0, hide="bt", tint="#c9a678")
    box(m, "bare", (x0 - .02, y0 - .02, FLOOR + .86), (x1 + .02, y0 + .57, FLOOR + .9), bevel=.005, tint="#e3bd88")
    hang = 3.72
    drift.driftwood(m, (-7.3, 2.72, hang), (7.3, 2.72, hang + .04), .13, .06, 2)
    for x in (-6.9, -2.3, 2.3, 6.9):
        rod(m, "rope", (x, 2.72, hang), (x, 2.72, under(x, 2.72) - .02), .03, 6, end="none", tint="cream")
    for k in range(9):
        drift.swing(m, -5.2 + 1.3 * k, 2.72, hang - .05, tint=PALE if k % 3 else CORAL)
    for x in (-3.6, 3.0):
        club.taps(m, x, y1 - .4, FLOOR + 1.1, (CORAL, SEA, "cream"))
    club.fruit(m, -1.9, 1.62, FLOOR + 1.1, "orange", bowl="#c9a678", r=.19), club.fruit(m, 5.2, 1.62, FLOOR + 1.1, "lime", bowl="#c9a678")
    coconuts(m, .55, 1.6, FLOOR + 1.1)
    club.drinks(m, [(x, y1 + .05 + .04 * (k % 2)) for k, x in enumerate((-5.3, -5.1, -4.0, -2.6, -.9, -.7, 1.7, 2.0, 4.4, 5.9))], FLOOR + 1.1, ("coral", "yellow", "orange", "lime"))
    club.spirits(m, -5.8, -2.2, y0 + .22, FLOOR + .9, .3, .15, round_=True)
    tub(m, 3.9, y0 + .3, FLOOR + .9)


def coconuts(m, x, y, z):
    """Green coconuts in a heap, three cut open with a straw in them."""
    for k, (a, b, c) in enumerate(((-.2, 0, 0), (.02, .1, 0), (.03, -.12, 0), (.24, .02, 0), (-.05, .0, .15), (.5, .05, 0), (.72, -.05, 0))):
        cut = k > 4
        lathe(m, "gloss", [(0, 0), (.07, .012), (.105, .08), (.09, .15 if cut else .16), (.03, .152 if cut else .2), (0, .152 if cut else .205)], x + a, y + b, z + c, 9, limit=70, tint="#7fa64a" if k % 3 else "#a8b45c")
        if cut:
            lathe(m, "gloss", [(.0, .0), (.045, 0), (.045, .004), (0, .005)], x + a, y + b, z + .152, 9, limit=50, tint="white")
            rod(m, "plastic", (x + a, y + b, z + .14), (x + a + .04, y + b + .03, z + .28), .005, 5, tint="coral")


def tub(m, x, y, z):
    """A zinc tub with ice and the day's catch on the barmen's table."""
    lathe(m, "steel", [(.2, 0), (.25, .2), (.26, .205), (.24, .2), (.2, .12), (0, .12)], x, y, z, 12, limit=50)
    for k in range(3):
        things.caught(m, x - .05 + .06 * k, y - .08 + .08 * k, z + .17 + .02 * k, 30 * k - 20, .34, ("#9fb4b8", "#c8786a", "#b9a07e")[k])


# the way in ----------------------------------------------------------------------------------------------------------

def gate(m):
    """Two trunks and a beam at the top of the steps, the name hanging from it in letters cut from wood, and the conch on top."""
    y, high = 9.35, 3.75
    for s in (-1, 1):
        drift.driftwood(m, (s * 1.42, y, FLOOR - .2), (s * 1.3, y, high + .12), .18, .07, 1)
    drift.driftwood(m, (-2.15, y, high), (2.15, y, high + .05), .12, .05, 1)
    for s in (-1, 1):
        docks.lashing(m, s * 1.31, y, high, .2, 4, tint="cream")
    with m.at(0, y, high + .06, turn=180, lean=9):
        drift.conch(m, 2.35)
    with m.at(0, y, 0, turn=180):
        box(m, "bare", (-1.12, -.03, high - .92), (1.12, .03, high - .36), bevel=.012, cut=.6, tint="#d9c4a0")
        for turn in (0, 180):
            with m.at(turn=turn):
                letters.raised(m, "gloss", letters.moved(letters.lay("La Concha", "carved", fit=(1.95, .42)), 0, high - .64), .035, -.03, "white", CORAL, soft=0)
        for s in (-1, 1):
            rod(m, "rope", (s * .92, 0, high - .38), (s * .92, 0, high), .016, 6, end="none", tint="cream")
    for s in (-1, 1):
        drift.pendant(m, s * 1.98, y, high - .6, high + .02, .19)                # for the name and the conch at night
        with m.at(s * 1.75, y - .25, FLOOR):
            gardens.potted(m, "bromeliad", "clay", .42)


# the beach side ------------------------------------------------------------------------------------------------------

def beach(m):
    """Six beds of driftwood planks with thick pads, each under a palm umbrella, no two with the same cushions; torches between them."""
    sets = ((CORAL, "cream"), (SEA, CORAL, "cream"), ("mustard", "cream"), ("cream", SEA), (CORAL, "mustard", SEA), (SEA, "mustard"))
    for i, x in enumerate(SPOTS):
        drift.palm_umbrella(m, x, SHADE, FLOOR)
        craft.daybed(m, x, LIE, FLOOR, 0, 1.6, 2.0, ("bare", "#e2cfae"), "#e9dcc0", sets[i], .26)
        if i % 2:
            cloth.towel(m, x + .5, LIE + .98, FLOOR + .44, 0, .55, .28, .7, tint=(CORAL, SEA)[i // 2 % 2], second="cream", stripes="across")
        club.drinks(m, [(x - 1.02, LIE - .5)], FLOOR + .4, (("coral", "yellow")[i % 2],)), drift.stump(m, x - 1.02, LIE - .5, .15, .4)
    for k, (x, y) in enumerate(((-13.3, 9.3), (-9.41, 9.3), (-4.7, 9.3), (4.7, 9.3), (9.41, 9.3), (13.3, 9.3), (13.3, 2.4), (-13.3, 2.4))):
        drift.torch(m, x, y, m.rnd(2.1, 2.35), lights=k in (1, 4, 6, 7))
    rooms.hat(m, SPOTS[4] + .2, LIE + .2, FLOOR + .52, "straw"), club.sandals(m, SPOTS[4] + 1.1, LIE + .6, FLOOR, 30, SEA)
    club.bag(m, SPOTS[1] + 1.05, LIE - .2, FLOOR, 60, "#e6c58f", CORAL)
    animals.iguana(m, 3.55, 9.0, FLOOR + .01, -62)                            # the only guest who never pays


def corners(m):
    """Under the round ends: hammocks, tables cut from trunks, an old canoe full of ice; palms and dune grass in the corners; a shower among canes."""
    for s in (-1, 1):
        furniture.hammock(m, (s * 7.9, FEET - .15, 2.15), (s * 9.05, MID + .2, 2.1), FLOOR + .55, 1.1, CORAL if s > 0 else SEA, "cream", "plain", "mustard")
    drift.dugout(m, 11.5, 2.3, FLOOR, 82)
    for x, y, n in ((11.4, -1.0, 3), (-11.6, 3.1, 4), (-11.3, .1, 3)):
        drift.slab(m, x, y), club.drinks(m, [(x + .15, y), (x - .1, y + .18)], FLOOR + .72, ("coral", "lime"))
        for k in range(n):
            a = k * 2 * math.pi / n + x
            drift.stump(m, x + .85 * math.cos(a), y + .85 * math.sin(a))
    drift.guitar(m, -10.15, -1.98, FLOOR, 180)
    for x, y, draw in ((12.95, -3.4, lambda: plants.fanpalm(m, 1.9)), (-12.9, -2.6, lambda: plants.banana(m, 3.1)), (12.9, -7.6, lambda: plants.areca(m, 2.4, plain=True))):
        with m.at(x, y, FLOOR):
            draw()
    grass = [(x + m.rnd(-.25, .25), y + m.rnd(-.25, .25), FLOOR) for x, y in ((13.4, 4.9), (13.5, 5.3), (-13.4, 5.6), (-13.5, 5.1), (-13.4, -.9), (13.4, .4), (13.5, -5.2), (-13.3, -6.1), (2.1, 9.6), (-2.2, 9.6), (7.0, 9.65), (-7.1, 9.65))]
    with m.at(0, 0, FLOOR):
        for x0, y0, x1, y1 in ((11.9, -8.4, 13.7, -2.2), (-13.7, -4.4, -12., 1.2)):
            gardens.litter(m, x0, y0, x1, y1, .35, "fallen fallen needles", plain=True)
    gardens.tuft(m, "oats", grass, .75, 4, .3), gardens.tuft(m, "grass", [(x + .2, y - .2, z) for x, y, z in grass], .4, 4)
    shower(m)


def shower(m):
    """On the right of the house: a trunk with a pipe up it and a shell to spread the water, canes on two sides."""
    x, y = 12.75, -5.5
    drift.driftwood(m, (x - .75, y, FLOOR - .1), (x - .7, y, 3.15), .11, .05, 1)
    tube(m, "chrome", fittings.bend([(x - .62, y, FLOOR + .2), (x - .6, y, 2.85), (x - .1, y, 2.85), (x - .1, y, 2.72)], .12, 3), .018, 7, tint="gold")
    with m.at(x - .1, y, 2.62, lean=90):
        lathe(m, "gloss", [(0, -.1), (.05, -.08), (.16, .03), (.15, .03), (.03, -.05), (0, -.05)], seg=12, limit=60, tint=CORAL)
    floor(m, "rubble", [(x - .6, y - .55), (x + .5, y - .55), (x + .5, y + .55), (x - .6, y + .55)], FLOOR + .01, cut=3, tint="white")
    for k in range(13):
        a = math.radians(-100 + 14 * k)
        c = (x - .05 + 1.0 * math.cos(a), y + .95 * math.sin(a))
        rod(m, "varnish", (*c, FLOOR - .1), (c[0] + m.rnd(-.03, .03), c[1], FLOOR + m.rnd(1.75, 2.1)), .035, 6, tint=CANE, vary=.15)


# above and behind ----------------------------------------------------------------------------------------------------

def roof(m):
    """Plaster and tar, a wooden tank, pots and crates nobody has fetched, the kitchen's flue, a pelican."""
    with m.at(0, (BLOCK[1] + BLOCK[3]) / 2, 0):
        roofs_more.terrace(m, LONG, BLOCK[3] - BLOCK[1], TOP, .3, PLASTER, age=.8, scuppers=2, puddles=0, coping="stone")
        z = TOP + .01
        with m.at(9.6, -1.0, z):
            rooftop.tank(m, "wood", .75, 1.5, .5)
        for x, y, kind in ((5.2, -1.2, "drum"), (6.3, -1.3, "mushroom")):
            with m.at(x, y, z):
                rooftop.stack(m, kind, .95)
        with m.at(-3.2, -1.3, z):
            rooftop.packaged(m, 1.8, 1.1, .9)
        screen(m, -4.6, -2.25, z)
        for k, (x, y, up) in enumerate(((-8.6, -1.5, 0), (-8.5, -1.05, 0), (-8.55, -1.28, .33), (-8.7, -.62, 0))):
            bundle(m, (x - .85, y - .05 * k, z + .2 + up), (x + .85, y + .06 * k, z + .2 + up))
        rooftop.mess(m, 2.4, 1.6, 0, "tar")
    animals.pelican(m, BLOCK[0], BLOCK[1], FLOOR + 3.42, 150)


def bundle(m, a, b, r=.17):
    """Palm leaf tied up for the next repair. 70 triangles."""
    a, b = np.array(a), np.array(b)
    tube(m, "thatch", a + (b - a) * np.array([0, .1, .45, .8, 1])[:, None], r * np.array([.75, 1.05, .78, 1.1, 1.25]), 8, tint="#fff0c0")
    fittings.hoop(m, tuple(a + (b - a) * .45), tuple(b - a), r * .8, .014, "rope", 9, "cream")


def screen(m, x0, y, z):
    """Canes in front of the cooling unit, so that nobody at the back has to look at it."""
    for k in range(24):
        rod(m, "varnish", (x0 + k * .12, y, z), (x0 + k * .12, y, z + 1.15 + m.rnd(-.06, .06)), .026, 5, tint=CANE, vary=.15)


def yard(m):
    """Behind: a lean-to of palm leaf over the staff's door and their table, a net hung up to be mended, oars, gas, empties, traps."""
    club.behind(m, PLASTER, SEA, "tan", at=16.2, slits=((2.6, 1.3), (11.1, 1.3)), gas=(13.6, "orange"), meter=21.9, pipes=20.6, age=.75)
    for x in (3.3, 7.95):
        drift.driftwood(m, (x, -9.55, FLOOR - .1), (x, -9.55, 2.65), .08, .06, 0)
    low, high = ([(x, y, z + m.rnd(-.04, .04)) for x in np.linspace(3.0, 8.3, 5)] for y, z in ((-9.86, 2.54), (-8.42, 3.1)))
    tops.courses(m, low, high)
    for x in (3.02, 8.28):                                          # a pole along each side, which the laths end on
        rod(m, "varnish", (x, -9.95, 2.407), (x, -8.4, 3.003), .042, 6, tint=CANE)
    drift.slab(m, 6.5, -9.15, .42), drift.stump(m, 5.65, -9.2), drift.stump(m, 7.35, -9.1)
    with m.along(*club.side("back")):
        for x in (4.5, 6.9, 9.2):
            rod(m, "iron", (x, 0, 3.0), (x, -.16, 3.04), .012, 5, tint="rust")
        drift.hung_net(m, (4.5, -.13, 3.02), (6.9, -.13, 3.02), 1.5, .3, n=4), drift.hung_net(m, (6.9, -.13, 3.02), (9.2, -.13, 3.02), 1.15, .35, n=3)
        for x, y, lean, paint in ((9.65, -.1, -2, SEA), (10.05, -.22, -5, CORAL)):
            with m.at(x, y, FLOOR, lean=lean):
                marine_more.oar(m, (0, -.1, 0), (0, .05, 2.3), "sand", paint)
    club.empties(m, .15, -8.85), club.empties(m, .8, -8.84, 2)
    for x in (10.3, 11.0):
        props.prop(m, "drum_rust", x, -8.9, FLOOR + .01, 40 * x, light=True)
    marine_more.trap(m, -10.4, -9.0, FLOOR, turn=8), marine_more.trap(m, -10.35, -8.95, FLOOR + .43, turn=-6)

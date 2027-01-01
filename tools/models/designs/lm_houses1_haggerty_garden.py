"""The front garden of the Haggerty mansion, which is the dining room: brick underfoot, blue sails and umbrellas overhead, strings of bulbs, palms, and the
hens that nobody owns and everybody feeds."""
import math

import numpy as np

from parts import cloth, fittings, gardens, plants, plants_more, rooms, signs_more
from parts import birds as fowl
from parts.wear import stain
from shop import letters
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .lm_houses1_haggerty_bar import table
from .lm_houses1_haggerty_porch import AXIS, BACK, BEAM, FLOOR, LINE, MIDDLES, POSTS, UPPER, WHITE, X0, X1
from .lm_houses1_haggerty_street import GATE, HIGH, REAR, SIDE, STREET, WEST
from .lm_houses1_trees import palm

GROUND = .05
ROYAL, NAVY, LEAF, LIME = "#1f74dc", "#2c449c", "#5b8f58", "#a9b366"
EARTH = "#8f7a68"


def garden(m):
    ground(m)
    sails(m)
    tables(m)
    lights(m)
    planting(m)
    veranda(m)
    birds(m)


def ground(m):
    """Brick before the house and beside it, earth along the far side, held in by a low edge of concrete that stands on the street's uneven land."""
    edge = [(WEST, REAR), (SIDE, REAR), (SIDE, STREET), (WEST, STREET)]
    for a, b in zip(edge, edge[1:] + edge[:1]):
        with m.along(a, b):
            box(m, "concrete", (.004, .012, -.6), (math.dist(a, b) - .004, .1, GROUND + .03), bevel=.012, cut=2., hide="b", tint="#b3aea2")
    floor(m, "brickfloor", [(-7.6, LINE - .2), (SIDE - .1, LINE - .2), (SIDE - .1, STREET - .1), (-7.6, STREET - .1)], GROUND, cut=3.)
    floor(m, "brickfloor", [(WEST + .1, LINE + .6), (-7.6, LINE + .6), (-7.6, STREET - .1), (WEST + .1, STREET - .1)], GROUND, cut=3.)
    floor(m, "brickfloor", [(X1, REAR + .1), (SIDE - .1, REAR + .1), (SIDE - .1, LINE - .2), (X1, LINE - .2)], GROUND, cut=3.)
    floor(m, "soil", [(WEST + .1, BACK), (X0, BACK), (X0, LINE + .6), (WEST + .1, LINE + .6)], GROUND + .005, cut=3., tint=EARTH)
    for a, b in ((POSTS[0] + .1, AXIS + 1.2), (AXIS - 1.2, POSTS[5])):       # beds along the foot of the veranda
        box(m, "oldbrick", (b, LINE + .78, GROUND - .03), (a, LINE + .86, GROUND + .1), bevel=.008, hide="b")
        floor(m, "soil", [(b, LINE), (a, LINE), (a, LINE + .8), (b, LINE + .8)], GROUND + .05, tint=EARTH)
    for kind, x, y, size, much in (("blot", -4.9, 6.2, 1.3, .3), ("oil", -1.2, 7.6, .8, .2), ("blot", 2.2, 5.3, 1.1, .32), ("blot", 4.6, 6.4, 1.5, .28), ("mud", 7.2, 7.4, 1.2, .4),
                                   ("blot", -8.2, 6.2, 1.4, .3), ("oil", 8.3, -6.2, 1.1, .3), ("mud", 6.1, -.9, 1.3, .4), ("blot", 9.2, -3.2, 1.2, .3)):
        stain(m, kind, x, y, size, size, much, GROUND, flat=True)       # sauce, rain and a thousand lunches


# shade --------------------------------------------------------------------------------------------------------

def sails(m):
    """A navy sail between steel poles, the post of the sign and the veranda on one side, a peaked blue canopy on the other."""
    poles = [(-10.2, 8.2, 3.5), (-10.1, 3.9, 4.2), (2.05, 8.3, 3.15)]
    for x, y, z in poles:
        rod(m, "steel", (x, y, -.6), (x, y, z), .045, 8, tint="#b9bdbd")
        lathe(m, "steel", [(.04, 0), (.055, 0), (.055, .03), (0, .05)], x, y, z - .004, 8, limit=60, tint="#b9bdbd")
        box(m, "steel", (x - .11, y - .11, GROUND), (x + .11, y + .11, GROUND + .015), bevel=.003, hide="b", tint="#b9bdbd")
    top = lambda k: (poles[k][0], poles[k][1], poles[k][2] - .06)
    cloth.tarp(m, ((-8.75, 7.75, 3.15), (-4.15, 7.9, 2.95), (-4.5, 4.2, 3.55), (-8.7, 4.3, 3.9)), .34, NAVY, "plain", 8, 2.5,
               (top(0), (GATE[1] - 1.75, STREET - .42, 3.25), (POSTS[4], LINE + .12, 3.45), top(1)), "white")
    canopy(m, (2.75, 4.05), (7.85, 7.95), 2.62, 4.2, ROYAL)


def canopy(m, lo, hi, low, peak, tint, hem=.2):
    """Blue cloth drawn up to a point over a middle pole and out to four corner poles, hollow in between as cloth is that somebody pulls on, with a straight
    valance. 420 triangles."""
    (x0, y0), (x1, y1) = lo, hi
    mid, s = np.array([(x0 + x1) / 2, (y0 + y1) / 2]), np.linspace(0, 1, 5)[:-1, None]
    c = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    edge = np.concatenate([p + (q - p) * s for p, q in zip(c, np.roll(c, -1, 0))] + [c[:1]])
    bow = np.tile(1 - (2 * s[:, 0] - 1) ** 2, 4)
    bow = np.append(bow, 0.)
    t = np.array([.02, .1, .24, .44, .7, 1.])[:, None]
    flat = mid + (edge - mid) * (t * (1 - .07 * bow * t))[..., None]
    z = low + (peak - low) * (1 - t) ** 1.4 - .07 * bow * np.sin(math.pi * t) + .05 * bow * t ** 3
    net = np.concatenate([flat, z[..., None]], -1)
    cloth.sheet(m, net, "plain", tint, fold=.06)
    rim = net[-1] + np.c_[(edge - mid) * .004, 0 * bow]
    cloth.sheet(m, np.stack([rim, rim - (0, 0, hem)]), "plain", tint, fold=.05)
    for x, y in c + np.sign(mid - c) * .03:
        rod(m, "steel", (x, y, -.3), (x, y, low + .05), .036, 8, tint=WHITE)
    rod(m, "steel", (*mid, -.3), (*mid, peak - .03), .045, 8, tint=WHITE)
    lathe(m, "gloss", [(.04, -.04), (.15, -.04), (.13, .02), (.035, .07), (.05, .12), (0, .17)], *mid, peak - .02, 8, limit=60, tint=WHITE)


def parasol(m, x, y, tint, r=1.32, high=2.58, turn=0., lean=0.):
    """A market umbrella: eight gores that sink a little between their ribs, a straight valance, a cap to let the wind out, a round foot. 330 triangles."""
    a, mid = np.radians(22.5 * np.arange(17) + turn), np.arange(17) % 2
    far, t = r * np.where(mid, math.cos(math.radians(22.5)) * .985, 1.), np.array([.1, .4, .72, 1.])[:, None]
    ring = np.stack([far * np.cos(a), far * np.sin(a)], -1)
    with m.at(x, y, GROUND, lean=lean):
        net = np.concatenate([ring * t[..., None], (high - r * (.42 * t ** 1.12 + .03 * mid * t))[..., None]], -1)
        cloth.sheet(m, net, "plain", tint, fold=.05)
        cloth.sheet(m, np.stack([net[-1], net[-1] * (1.006, 1.006, 1) - (0, 0, .115)]), "plain", tint, fold=.05)
        cap = np.array([.02, .24])[:, None]
        cloth.sheet(m, np.concatenate([ring * cap[..., None], np.broadcast_to(high + .06 - .36 * r * cap, (2, 17))[..., None]], -1), "plain", tint, fold=0)
        rod(m, "varnish", (0, 0, .05), (0, 0, high + .04), .021, 8, tint="#c9a26e")
        lathe(m, "varnish", [(.012, 0), (.03, .03), (.018, .06), (0, .08)], 0, 0, high + .03, 7, limit=70, tint="#c9a26e")
        lathe(m, "concrete", [(.25, 0), (.25, .05), (.21, .085), (.045, .09), (.045, .3), (0, .3)], seg=12)
        for k in range(0, 16, 2):
            way = np.array([math.cos(a[k]), math.sin(a[k]), 0])
            beam(m, "varnish", way * .03 + (0, 0, high - .05), way * r * .97 + (0, 0, high - .42 * r - .02), .012, .018, bevel=0, end="none", tint="#c9a26e")


def tables(m):
    """Tables under the sails and the umbrellas, as the lunch crowd left them."""
    for x, y, way in ((-5.5, 5.6, (30, 200, 300)), (-7.7, 7.1, (100, 250)), (-8.6, 4.9, (10, 130, 240)), (3.7, 5.3, (60, 190, 310)), (6.3, 5.1, (150, 340)), (5., 7.2, (20, 140, 260))):
        table(m, x, y, GROUND, way)
    for x, y, paint, way in ((1.45, 6.9, LEAF, (200, 320)), (-2.95, 6.5, LIME, (150, 300)), (8.9, 2.6, ROYAL, (40, 220)), (8.1, -.3, "#7fb0d8", (100, 250))):
        parasol(m, x, y, paint, turn=m.rnd(0, 45), lean=m.rnd(-2, 2))
        table(m, x, y, GROUND, way)


def lights(m):
    """Bulbs on black cable from the veranda out to the fence, two strings on each side of the way in, and two lamps over the tables under the canopy."""
    for k, x, y, z in ((2, GATE[0] + .06, STREET - .14, 1.95), (3, GATE[1] - .06, STREET - .14, 1.95), (1, 2.05, 8.3, 3.05), (5, -10.1, 3.9, 4.05)):
        bulbs(m, (POSTS[k], LINE + .13, 3.45), (x, y, z))
    for x, y, drop in ((4.35, 5.65, .84), (6.15, 5.75, .91)):
        rooms.pendant(m, x, y, 2.35, drop, .16, WHITE, seg=10)


def bulbs(m, a, b, gap=.46, sag=.3, r=.024):
    """A string of bulbs that glow and light nothing: the walkthrough has forty lights for everything near, and real ones took six of them."""
    long = math.dist(a, b)
    line, n = fittings.hang(a, b, sag * (long / 4) ** 1.5, max(6, int(long * 3))), max(1, round(long / gap))
    tube(m, "rubber", line, .005, 4, end="none", tint="black")
    for t in (np.arange(n) + .5) / n * (len(line) - 1):
        x, y, z = line[int(t)] + (line[int(t) + 1] - line[int(t)]) * (t % 1)
        lathe(m, "plastic", [(0, -r * 1.6), (.016, -r * 1.6), (.018, -.008), (0, 0)], x, y, z, 5, limit=60, tint="black")
        lathe(m, "led", [(0, -r * 3.9), (r * .8, -r * 3.4), (r, -r * 2.7), (r * .35, -r * 1.5)], x, y, z, 6, limit=100, tint="#ffeac4")


# what grows ---------------------------------------------------------------------------------------------------

def planting(m):
    """Tall palms, clumps of areca at the corners, and a hedge towards the neighbour."""
    for x, y, high, lean, leaves in ((9.4, .9, 8.4, (-.3, .5), 18), (-9.2, -3.7, 8., (-.3, -.5), 13)):
        with m.at(x, y, GROUND):
            palm(m, high, lean, leaves, long=2.95)
    for x, y, high, leaves, turn in ((-9.55, 6.75, 10.4, 34, 0), (-9.7, 5.1, 8.5, 30, 150)):
        plants_more.cabbage(m, high, (.25, .05), leaves, 1.5, .165, x=x, y=y, z=GROUND, turn=turn)
    for x, y, plant, kind, size, paint in ((GATE[0] + 1.3, 8.08, "croton", "glazed", .46, "royal"), (GATE[1] - .95, 7.85, "areca", "glazed", .5, "royal"), (6.9, 8.1, "ixora", "clay", .46, "#b0694a")):
        with m.at(x, y, GROUND):
            gardens.potted(m, plant, kind, size, size, paint, plain=True)
    for x, y, z, way in ((-9.7, 7.6, .07, (.9, .35, .02)), (9.9, -.9, .07, (-.2, -1., .02))):       # what the last wind brought down
        plants.frond(m, (x, y, z), way, 1.9, .65, .12, .9, dry=True)
    plants.hedge(m, (WEST + .55, -6.3), (WEST + .55, 3.3), 1.5, .7, plain=True)
    for x, y, high in ((-8.2, 2.2, 2.7), (-8.4, -1.2, 2.3), (5.9, .2, 2.5), (6.4, 3.3, 1.9)):
        with m.at(x, y, GROUND):
            plants.areca(m, high, plain=True)
    for x, kind, wide, high in ((4.3, "croton", .9, .7), (3.2, "ixora", .8, .55), (1.9, "croton", .9, .65), (.85, "ixora", .7, .5), (-3., "ixora", .8, .55), (-4.2, "croton", .9, .7), (-5.4, "ixora", .8, .5), (-6.5, "croton", .9, .7)):
        with m.at(x, LINE + .42, GROUND + .05):
            plants.bush(m, kind, wide, high, plain=True)


def birds(m):
    """The owner of the garden on his fence, and his family seeing to the crumbs."""
    fowl.cock(m, 3.35, STREET - .045, HIGH - .004, 78, "crowing")
    for x, y, turn, kind, pose in ((-1.75, 5.5, 200, "brown", "pecking"), (2.5, 6.15, 115, "buff", "standing"), (4.5, 4.5, -40, "barred", "pecking")):
        fowl.hen(m, x, y, GROUND, turn, pose, kind, m.rnd(.92, 1.05))


# on the veranda -------------------------------------------------------------------------------------------------

def veranda(m):
    """Where guests wait to be seated, and where the lucky ones sit."""
    with m.at(AXIS + 1.55, LINE - .55, FLOOR, turn=150):
        desk(m)
    signs_more.sandwich(m, "chalk_specials", "chalk_happy", x=AXIS - 1.5, y=LINE + 1.35, turn=8)
    with m.at(-2.85, 1.7, FLOOR, turn=-8):
        singer(m)
    for x, y, z, way in ((-5.6, 2., FLOOR, (40, 200)), (3.7, 2., FLOOR, (150, 330)), (-3.4, 2.2, UPPER, (20, 170))):
        table(m, x, y, z, way, laid=z < 1)
    for x, z in ((-4.6, 3.57), (2.5, 3.57), (-1., 6.81)):
        fittings.ceiling_fan(m, x, 1.95, z, .3, .58, tint=WHITE, wood="gloss")
    for k in (1, 3, 4):
        gardens.hanging_basket(m, POSTS[k] - 1.18, LINE - .04, 3.34, "fern", .32, .36, plain=True)


def upstairs(m):
    """Where the staff take their break and no guest comes: a table, bar towels drying over the rail, and ferns in the outer bays."""
    table(m, 3.55, 2.15, UPPER, (35, 160), laid=False)
    for k in (0, 1, 3, 4):
        gardens.hanging_basket(m, MIDDLES[k], LINE - .04, BEAM, "fern", .32, .34, plain=True)
    for x, tint, second, w, front in ((MIDDLES[1] + .52, "white", NAVY, .46, .44), (MIDDLES[1] - .02, "#e9e2cf", "#b04a3a", .44, .5), (MIDDLES[1] - .5, "white", NAVY, .46, .38)):
        p = cloth.over(m, w, front, .4, .07)
        p[..., 2] = np.where(p[..., 2] > 0, p[..., 2] * .1, p[..., 2])              # the rail is flat on top
        with m.at(x, LINE, UPPER + .954):
            cloth.sheet(m, p[::-1], "plain", tint, second, "ends")


def singer(m):
    """His stool, his box and his guitar. He himself is late. Drawn with the stool at 0, looking to +y."""
    rooms.stool(m, 0, 0, .7, "wood")
    for a, b, r in (((.05, .48, .02), (.05, .48, 1.22), .009), ((.05, .5, 1.2), (.02, .2, 1.36), .007)):
        rod(m, "steel", a, b, r, 6, tint="charcoal")
    rod(m, "chrome", (.022, .22, 1.35), (.012, .1, 1.415), .019, 7, taper=1.3, tint="#5a5d5f")
    lathe(m, "steel", [(.13, 0), (.13, .012), (.02, .03), (0, .05)], .05, .48, 0, 10, limit=50, tint="charcoal")
    with m.at(-.62, .1, 0, turn=12):
        box(m, "paint", (-.26, -.14, .02), (.26, .14, .46), bevel=.014, tint="charcoal")
        box(m, "canvas", (-.235, .14, .05), (.235, .146, .36), bevel=0, hide="k", tint="#8b7a5c")
        box(m, "steel", (-.235, .14, .38), (.235, .147, .435), bevel=0, hide="k", tint="silver")
        for x in (-.18, -.1, -.02, .06):
            rod(m, "rubber", (x, .146, .407), (x, .162, .407), .011, 6, tint="black")
    with m.at(-.3, .33, .02, turn=-14, tip=16):
        guitar(m)
    tube(m, "rubber", [(-.5, .25, .4), (-.42, .42, .1), (-.2, .62, .008), (-.05, .7, .008), (-.16, .5, .008), (-.28, .36, .12)], .005, 4, tint="black")
    with m.at(.42, .78, 0):
        lathe(m, "steel", [(.1, 0), (.135, .24), (.142, .245), (.13, .245), (.1, .05), (0, .05)], seg=11, limit=50, tint="#a9adad")
        m.quads("canvas", [[(.1, .137, .07), (-.1, .137, .07), (-.1, .15, .17), (.1, .15, .17)]], tint="#efe8d4")
        with m.at(0, .1445, .12, turn=180, tip=6):
            letters.flat(m, "paint", [("black", letters.lay("TIPS", "marker", fit=(.15, .07), fine=.1))], -.003)


def guitar(m):
    """An old flat-top that has been to sea, its belly to +y, standing on its end."""
    half = np.array([(.06, 0), (.13, .022), (.178, .07), (.19, .13), (.172, .19), (.132, .245), (.125, .29), (.143, .35), (.136, .41), (.09, .46), (.03, .475)])
    body = np.concatenate([half, half[::-1] * (-1, 1)])
    with m.at(turn=180):
        plate(m, "gloss", body, .095, y=-.048, limit=50, tint="#b9824a")
        for y, size, paint in ((-.0495, .047, "#3a2a20"), (-.0505, .04, "black")):       # the rose, and the dark in it
            spot = lambda t: (size * math.cos(t), y, .31 + size * math.sin(t))
            m.quads("paint", [[(0, y, .31), spot(t), spot(t + math.pi / 4), spot(t + math.pi / 2)] for t in np.arange(4) * math.pi / 2], tint=paint)
        box(m, "varnish", (-.06, -.058, .17), (.06, -.048, .19), bevel=0, hide="f")
        box(m, "varnish", (-.024, -.06, .36), (.024, -.03, .82), bevel=.004)
        box(m, "varnish", (-.033, -.052, .82), (.033, -.03, .96), bevel=.004)
        for z in (.85, .89, .93):
            rod(m, "chrome", (-.05, -.041, z), (.05, -.041, z), .006, 4, tint="silver")


def desk(m):
    """A lectern with the book of tables on it, a lamp, and a hook for the pagers that stopped working."""
    box(m, "varnish", (-.24, -.18, 0), (.24, .18, .06), bevel=.008, hide="b")
    box(m, "varnish", (-.2, -.14, .06), (.2, .14, .96), bevel=.006, hide="b")
    with m.at(0, 0, .99, tip=-16):
        box(m, "varnish", (-.29, -.22, -.02), (.29, .22, .015), bevel=.006)
        box(m, "paint", (-.2, -.13, .015), (-.004, .14, .035), bevel=0, hide="b", tint="#efe8d6")
        box(m, "paint", (.004, -.13, .015), (.2, .14, .032), bevel=0, hide="b", tint="#e9e2cf")
    rod(m, "brass", (.24, .1, .96), (.24, .1, 1.3), .008, 6, tint="gold")
    lathe(m, "brass", [(.1, 0), (.06, .09), (0, .095)], .24, .1, 1.24, 9, limit=50, tint="#47685a")
    lathe(m, "paint", [(0, .085), (.098, .001)], .24, .1, 1.24, 9, limit=50, tint="#f2e3b6")
    lathe(m, "led", [(0, 0), (.05, .01), (.05, .03)], .24, .1, 1.225, 8, tint="#f2e3b6")

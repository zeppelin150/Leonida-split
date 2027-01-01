"""The garden of the Millionaire's House: lawns cut to the blade, silver palms, white flowers, croquet; behind the house what a big house needs."""
import math

import numpy as np

from parts import fittings, gardens, plants
from parts.mouldings import blocks
from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import rounded
from shop.solids import beam, box, floor, lathe, post, rod, tube

from .lm_houses2_rich import BACK, COPPER, EAVE, FLOOR, NAVY, RX, TRIM, UPPER, flat
from .lm_houses2_rich_boat import boat
from .lm_houses2_rich_fence import END, GATE, fence
from .lm_houses2_rich_porch import FOOT, bend
from .lm_houses2_rich_stair import stair
from .lm_houses2_rich_things import GOLD, tub
from .lm_houses2_things import clipped, crate, lattice, lettered, tall_palm

W, GRASS, BRICK = 9.82, .035, .06                         # half the lot; how high the lawn and the bricks lie


def garden(m):
    ground(m)
    fence(m)
    sign(m)
    for y, lean in ((3.0, 9), (4.75, 7)):
        with m.at(9.62, y, BRICK, turn=90 + m.rnd(-3, 3), tip=-lean):
            bicycle(m)
    beds(m)
    croquet(m)
    service(m)


def ground(m):
    """Lawn in front, a bed of ferns in the shade, brick from the gate to the steps and along the sunny side to the kitchen, crushed coral behind."""
    for x0, y0, x1, y1 in ((1.9, 5.2, 8.95, GATE + .05), (-W - .06, 5.2, -1.9, GATE + .05), (-W - .06, 1.5, -RX + .1, 5.2)):
        floor(m, "lawn", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], GRASS, cut=1.1)
    floor(m, "soil", [(-W - .06, BACK + .1), (-RX + .1, BACK + .1), (-RX + .1, 1.5), (-W - .06, 1.5)], GRASS + .01, cut=1.6, tint="#b5a48c")
    for x0, y0, x1, y1 in ((-1.9, 7.5, 1.9, GATE + .32), (8.95, -2.2, W + .06, GATE + .05)):
        floor(m, "brickfloor", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], BRICK, cut=1.)
    floor(m, "sand", [(-W - .06, BACK - 1.55), (W + .06, BACK - 1.55), (W + .06, BACK + .1), (-W - .06, BACK + .1)], GRASS, cut=1.6, tint="#e0d8c6")
    floor(m, "sand", [(RX, BACK + .1), (W + .06, BACK + .1), (W + .06, -2.2), (RX, -2.2)], GRASS, cut=1.6, tint="#e0d8c6")
    for a, b in (((8.95, -2.2), (8.95, GATE)), ((1.9, GATE), (1.9, 7.4)), ((-1.9, 7.4), (-1.9, GATE))):
        edging(m, a, b)
    with m.at(0, 0, BRICK - .086):                            # the same bricks across the way in, level with the path
        edging(m, (1.9, GATE + .28), (-1.9, GATE + .28))
    line = [(-W - .12, END - .02), (-W - .12, BACK - 1.6), (W + .12, BACK - 1.6), (W + .12, END - .02)]
    for a, b in zip(line, line[1:]):
        with m.along(a, b):                                  # a kerb where there is no fence; the next piece begins with the corner
            box(m, "stone", (0, 0, -.25), (math.dist(a, b) - .12 * (b[1] < 0), .12, .09), bevel=.014, hide="b", cut=1.6, tint="#ded8ca")


def edging(m, a, b):
    """Bricks set on end along a path."""
    long = math.dist(a, b)
    count = round(long / .215)
    with m.along(a, b):
        x = (np.arange(count) + .5) * long / count
        blocks(m, "oldbrick", np.stack([x - .1, 0 * x - .05, 0 * x - .05], -1), np.stack([x + .1, 0 * x + .05, .1 + m.dice.normal(0, .005, count)], -1), "klrft", None, .1)


def sign(m):
    """What he would have hated most: his house has opening hours."""
    with m.at(-5.75, GATE - .42, GRASS, turn=180):
        for s in (-1, 1):
            post(m, "gloss", s * .93, .0, -.3, 2.0, .1, bevel=.008, tint=TRIM)
            lathe(m, "gloss", [(.03, 0), (.06, .04), (.065, .08), (.04, .12), (0, .135)], s * .93, 0, 2.0, 9, limit=70, tint=TRIM)
        arch = [(.78 * math.cos(t), 1.72 + .28 * math.sin(t)) for t in np.linspace(0, math.pi, 13)]
        shape = np.array([(-.87, .9), (.87, .9), (.87, 1.72), *arch, (-.87, 1.72)])
        with m.at(0, .016, 0):
            lettered(m, shape, [("THE", "roman", GOLD, 0, 1.905, .2, .06), ("MILLIONAIRE'S", "roman", GOLD, 0, 1.75, 1.36, .16), ("HOUSE", "roman", GOLD, 0, 1.545, .8, .16),
                                ("built by his own shipyard, 1905", "tubescript", "#f4f1e8", 0, 1.375, 1.3, .1), ("HOUSE TOURS 10 to 4", "small", "#f4f1e8", 0, 1.165, 1.4, .11),
                                ("ROOMS · LIME PIE", "small", "#f4f1e8", 0, 1.02, 1.1, .09)], NAVY, GOLD, age=.05, back=True)
            box(m, "gloss", (-.6, -.034, 1.272), (.6, -.03, 1.28), bevel=0, hide="f", tint=GOLD)


def bicycle(m, paint="#f2efe6", r=.33):
    """One of two that the guests may borrow, white, with a basket in front. It stands along x and steers to -x. 620 triangles."""
    for x in (-.52, .52):
        with m.at(x, 0, r, tip=90):
            lathe(m, "rubber", [(r - .03, -.016), (r, -.008), (r, .008), (r - .03, .016), (r - .03, -.016)], seg=18, limit=70, tint="charcoal")
            lathe(m, "chrome", [(0, -.03), (.028, -.03), (.028, .03), (0, .03)], seg=6, limit=40)
            for a in np.radians(np.arange(0, 180, 30)):
                c, s = (r - .03) * math.cos(a), (r - .03) * math.sin(a)
                rod(m, "chrome", (c, s, 0), (-c, -s, 0), .003, 3, end="none")
    head, saddle, crank, back, front = np.array([(-.34, 0, .84), (.2, 0, .72), (.06, 0, .28), (.52, 0, r), (-.52, 0, r)], float)
    for a, b, w in ((head, front, .016), (saddle, crank, .016), (head - (-.02, 0, .08), crank, .018), (head - (-.01, 0, .02), saddle - (.01, 0, .04), .018), (back, crank, .01), (back, saddle - (.01, 0, .1), .01)):
        rod(m, "gloss", a, b, w, 6, end="none", tint=paint)
    tube(m, "chrome", [(-.12, -.27, 1.02), (-.27, -.24, 1.04), (-.37, -.06, .99), (-.35, 0, .96), (-.37, .06, .99), (-.27, .24, 1.04), (-.12, .27, 1.02)], .012, 6)
    rod(m, "chrome", head, (-.355, 0, .97), .013, 6, end="none")
    lathe(m, "rubber", [(.0, -.03), (.06, -.025), (.09, .0), (.07, .03), (0, .035)], .22, 0, .78, 8, limit=70, tint="#5b3a26")
    rod(m, "chrome", saddle, (.22, 0, .77), .012, 6, end="none")
    lathe(m, "wicker", [(0, 0), (.1, 0), (.15, .2), (.155, .21), (.14, .2), (.095, .01), (0, .012)], -.56, 0, .78, 10, limit=50, tint="#f1ede2")


def beds(m):
    """Clipped box along the foot of the veranda, white flowers before it, two silver palms at the steps and two tall ones at the corners of the lot."""
    line = bend(FOOT + .42, y=.2, n=6)
    half = len(line) // 2
    clipped(m, np.concatenate([line[:half], [(2.3, line[half][1])]]), GRASS), clipped(m, np.concatenate([[(-2.3, line[half][1])], line[half:]]), GRASS)
    for s in (1, -1):
        with m.at(s * 3.35, 7.5, GRASS, turn=s * 40):
            silver_palm(m, 1.1 if s > 0 else .8)
        for x, y, size in ((2.35, 7.05, .7), (6.0, 6.95, .8), (8.0, 6.55, .8)):
            with m.at(s * x, y, GRASS, turn=m.rnd(0, 360)):
                plants.bush(m, "jasmine" if x > 7 else "white", size, size * .8, plain=x > 5)
    with m.at(-9.15, 7.75, GRASS, turn=200):
        tall_palm(m, 9.3, .35, 21, 2.3, .21, tone="#dcd8ce")
    with m.at(9.35, -8.25, GRASS, turn=60):
        tall_palm(m, 8.7, .3, 18, 2.1, .2, tone="#dcd8ce")
    for k, y in enumerate((.95, .1, -.75, -1.65, -2.5, -3.3, -4.2, -5.05, -5.8, -6.6)):
        with m.at(-9.3 + m.rnd(-.1, .1), y, GRASS, turn=m.rnd(0, 360)):
            if k % 4 == 1:
                plants.bush(m, "white", .85, m.rnd(.75, 1.05), plain=True)
            elif k % 4 == 3:
                gardens.leafy(m, "monstera", .75, 9, .44, plain=True)
            else:
                gardens.fern(m, m.rnd(.85, 1.15), 22, plain=True)


def silver_palm(m, trunk=1., leaves=15, r=.72, tint="#a3b9b4"):
    """A Bismarck palm: stiff blue-grey fans as wide as a door is high, on long stalks out of a stout trunk with the stumps of older ones. 1,300 triangles."""
    lathe(m, "palmbark", [(.2, -.2), (.17, .1), (.15, trunk * .6), (.17, trunk), (.1, trunk + .1), (0, trunk + .14)], seg=10, limit=60, upright=True, tint="#b4aca0")
    for k in range(12):                                    # the boots of leaves long cut
        a, z = k * 2.4, .12 + (trunk - .1) * k / 12
        out = np.array((math.cos(a), math.sin(a), 0))
        beam(m, "bare", out * .13 + (0, 0, z), out * .23 + (0, 0, z + .16), .08, .03, bevel=0, tint="#b9b1a0")
    for k in range(leaves):
        a, up = k * 2.39996 + .5, 1.25 - 1.5 * (k + .5) / leaves
        way = np.array((math.cos(a) * math.cos(up), math.sin(a) * math.cos(up), math.sin(up)))
        root, long = np.array((0, 0, trunk + .05)) + way * (.1, .1, 0), m.rnd(.62, .85)
        knee, end = root + way * long * .6, root + way * long - (0, 0, .06)
        tube(m, "gloss", [root, knee, end], [.03, .022, .016], 5, end="flat", tint="#8fa08c")
        _blade(m, end, (end - knee) / np.linalg.norm(end - knee), r * m.rnd(.86, 1.08), tint, m.rnd(.82, 1.))


def _blade(m, at, way, r, tint, tone, ribs=13):
    """One fan, folded along its ribs, its tips split and bending down. A game draws canvas from both sides."""
    side = unit(np.cross((0, 0, 1.), way) + 1e-9)
    top = np.cross(way, side)
    a = np.radians(np.linspace(-142, 142, 2 * ribs + 1))
    at_ = lambda s, t, h: at + s * np.cos(t)[:, None] * way + s * np.sin(t)[:, None] * side + np.asarray(h)[..., None] * top - (0, 0, .22 * s * s / r)
    ring = at_(.64 * r, a, np.where(np.arange(len(a)) % 2, .034, -.02) * r)
    tips = at_(r, a[1::2], np.full(ribs, -.01))
    hub = np.repeat(np.array(at, float)[None], 2 * ribs, 0)
    faces = np.concatenate([np.stack([hub, ring[:-1], ring[1:]], 1), np.stack([ring[:-2:2], tips, ring[1::2]], 1), np.stack([ring[1::2], tips, ring[2::2]], 1)])
    shade = np.concatenate([np.repeat([[.55, .9, .9]], 2 * ribs, 0), np.repeat([[.9, 1., 1.]], ribs, 0), np.repeat([[1., 1., .9]], ribs, 0)]) * tone
    q = faces.reshape(-1, 3)
    n = np.repeat(unit(np.cross(q[1::3] - q[::3], q[2::3] - q[::3])), 3, 0)
    m.put("canvas", q, np.arange(len(q)).reshape(-1, 3), n, q[:, :2] * 2, tint=shade.reshape(-1, 1) * light(tint))


def croquet(m):
    """A game that stopped in the middle, on the lawn to the left of the path."""
    for x, y, turn in ((2.9, 8.05, 20), (5.9, 7.75, -35), (7.3, 8.05, 70), (8.3, 7.2, 10)):
        with m.at(x, y, GRASS, turn=turn):
            tube(m, "gloss", [(-.07, 0, 0), (-.07, 0, .26), (-.05, 0, .3), (.05, 0, .3), (.07, 0, .26), (.07, 0, 0)], .009, 5, end="none", tint="white")
    rod(m, "gloss", (6.6, 7.35, 0), (6.6, 7.35, .55), .02, 7, tint="white")
    for k, paint in enumerate(("#2c5aa0", "#b8322c", "#26262a", "#e0b23a")):
        rod(m, "gloss", (6.6, 7.35, .5 - k * .06), (6.6, 7.35, .54 - k * .06), .0215, 7, tint=paint)
        x, y = ((2.65, 8.2), (5.55, 7.95), (7.5, 7.75), (6.9, 7.2))[k]
        lathe(m, "gloss", [(0, -.046), (.033, -.033), (.046, 0), (.033, .033), (0, .046)], x, y, GRASS + .05, 9, limit=90, tint=paint)
    for (x, y, turn, tip), paint in zip(((5.35, 8.1, 30, 88), (7.75, 7.5, 200, 88)), ("#b8322c", "#26262a")):
        with m.at(x, y, GRASS + .05, turn=turn, tip=tip):
            rod(m, "varnish", (0, 0, 0), (0, 0, .85), .012, 6, tint="#c79a5c"), rod(m, "varnish", (-.11, 0, 0), (.11, 0, 0), .035, 9, tint="#a8713c")
            rod(m, "gloss", (-.07, 0, 0), (-.05, 0, 0), .0362, 9, tint=paint)


# behind and beside the house ------------------------------------------------------------------------------------------

def service(m):
    """The back door and its steps, the machines that cool the house behind a lattice, the bins in their box, and the lime tree that started it all."""
    with m.along((-RX, BACK), (RX, BACK)):
        x = RX - 2.5
        box(m, "stone", (x - .62, -.72, -.3), (x + .62, .02, FLOOR - .03), bevel=.014, hide="bf", tint="#d9d4c8")
        for k in range(1, 5):                              # down along the wall
            box(m, "stone", (x - .62 - .3 * k, -.72, -.3), (x - .62 - .3 * (k - 1), .02, FLOOR - .03 - .175 * k), bevel=.014, hide="bfr", tint="#d9d4c8")
        machines(m, RX + 5.2)
        bins(m, RX + 3.02)
        fittings.meter(m, RX + 3.36, 0, 1.7, 3.6)
        stair(m, RX + 1.42, UPPER - .05, RX + 3.12, GRASS)
        fittings.bulkhead(m, x + .85, 0, 2.75, .1, TRIM, cage=False)
        for a in (.35, 17.05):
            roundpipe(m, a)
        climbing(m, RX - 1.45, 1.25, 2.9)
    with m.at(-9.76, -8.08, GRASS, turn=90):                 # at the end of the yard, where one sees it from the back door
        boat(m)
    with m.at(9.35, -1.2, GRASS):
        tub(m, 0, 0, 0, lambda: lime_tree(m), .5, .48)
    crate(m, 9.32, -.45, BRICK, 84, .55, .36, .26, "#d9c39c")
    for k in range(9):
        lime(m, 9.2 + .12 * (k % 3), -.6 + .13 * (k // 3), BRICK + .2 + .01 * (k % 2))
    with m.at(9.55, -2.05, GRASS, turn=180):
        kitchen_board(m)


def climbing(m, x, wide, high):
    """White jasmine on a trellis, the best place in the garden at night."""
    with m.at(x, -.05, GRASS):
        lattice(m, 0, .25, wide, high, TRIM, 0, .22, .03)
        for a in (0, wide):
            beam(m, "gloss", (a, -.005, 0), (a, -.005, high + .08), .045, .03, up=(0, -1, 0), bevel=0, tint=TRIM)
        beam(m, "gloss", (-.05, -.005, high), (wide + .05, -.005, high), .045, .035, up=(0, -1, 0), bevel=0, tint=TRIM)
        for _ in range(3):
            plants.climber(m, wide, high, "ivy", .85, .14, plain=True)
        x_, z = m.dice.uniform(.08, wide - .08, 46), high * .78 * m.dice.uniform(.05, 1, 46) ** .8
        out = np.stack([m.dice.normal(0, .4, 46), -np.ones(46), m.dice.uniform(0, .5, 46)], -1)
        plants.blooms(m, "whitehead", np.stack([x_, np.full(46, -.13), z], -1), out, m.dice.uniform(.035, .06, 46))


def roundpipe(m, x):
    """A white downpipe from under the eaves, in two pieces with a hopper between."""
    rod(m, "gloss", (x, -.1, .1), (x, -.1, EAVE - .7), .045, 8, end="none", tint=TRIM)
    for z in (1.4, 3.6, 5.8):
        box(m, "gloss", (x - .07, -.15, z), (x + .07, 0, z + .03), bevel=0, hide="f", tint=TRIM)
    tube(m, "gloss", [(x, -.1, .14), (x, -.12, .08), (x, -.26, .05)], .045, 8, tint=TRIM)
    lathe(m, "gloss", [(.05, -.1), (.1, .0), (.11, .14), (.095, .14)], x, -.1, EAVE - .7, 8, limit=50, tint=TRIM)


def machines(m, x):
    """Two condensers on a slab behind a white lattice as high as they are."""
    box(m, "cement", (x - 1.1, -1.05, -.1), (x + 1.1, -.12, .12), bevel=.015, hide="bf", tint="#c4c0b6")
    for k in (-.52, .52):
        box(m, "gloss", (x + k - .4, -.95, .14), (x + k + .4, -.22, .98), bevel=.02, hide="b", tint="#d9d8d2")
        lathe(m, "iron", [(.3, .985), (.3, 1.0), (.27, 1.0), (.27, .99), (0, .99)], x + k, -.58, 0, 14, limit=50, tint="charcoal")
        for z in np.arange(.24, .92, .085):
            m.quads("dark", [[(x + k - .36, -.9515, z), (x + k + .36, -.9515, z), (x + k + .36, -.9515, z + .03), (x + k - .36, -.9515, z + .03)]], tint="charcoal")
    with m.at(0, -1.2, 0):
        lattice(m, x - 1.25, .08, x + 1.25, 1.12, TRIM, 0, .14, .035, behind=True)
        for a in (x - 1.25, x, x + 1.25):
            post(m, "gloss", a, .03, -.2, 1.22, .09, bevel=.006, tint=TRIM)
        box(m, "gloss", (x - 1.3, -.05, 1.12), (x + 1.3, .09, 1.17), bevel=.008, tint=TRIM)


def bins(m, x):
    """Even the bins have a house."""
    box(m, "gloss", (x - .85, -.82, .05), (x + .85, -.02, 1.05), bevel=.01, hide="bf", tint=TRIM)
    with m.at(0, -.42, 1.05):
        flat(m, "seam", [(x - .92, -.47, .03), (x + .92, -.47, .03), (x + .92, .42, .2), (x - .92, .42, .2)], tint=COPPER)
        box(m, "gloss", (x - .9, -.46, -.03), (x + .9, -.43, .025), bevel=0, tint=TRIM)
    for s in (-1, 1):
        x0, x1 = sorted((x + s * .03, x + s * .8))
        box(m, "gloss", (x0, -.85, .14), (x1, -.815, .96), bevel=.006, hide="f", tint=NAVY)
        box(m, "brass", (x + s * .09 - .02, -.87, .5), (x + s * .09 + .02, -.845, .62), bevel=0, hide="f", tint=GOLD)


def lime_tree(m):
    rod(m, "bare", (0, 0, 0), (.02, .01, .62), .028, 7, tint="#8d8068")
    with m.at(0, 0, .45):
        plants.bush(m, "ficus", 1.0, 1.0, .95, plain=True)
    for k in range(13):
        a, h = k * 2.4, .62 + .055 * k
        r = .5 * math.sin(math.acos(min(.95, abs(h - .95) / .52)))
        lime(m, r * math.cos(a), r * math.sin(a), h)


def lime(m, x, y, z, r=.036):
    lathe(m, "gloss", [(0, -r), (r * .8, -r * .55), (r, 0), (r * .75, r * .6), (0, r * 1.1)], x, y, z, 6, limit=90, tint=m.pick(("#9fb83e", "#86a837", "#b5bf4a")))


def kitchen_board(m):
    """It stands at the foot of the kitchen steps and looks up the brick path."""
    for s in (-1, 1):
        post(m, "gloss", s * .3, .02, -.3, 1.3, .05, bevel=.004, tint=TRIM)
    with m.at(0, 0, 0):
        lettered(m, rounded(.74, .62, .04, 3, 0, 1.0), [("THE FIRST", "slab", NAVY, 0, 1.215, .5, .07), ("LIME PIE", "slab", "#4f7d2e", 0, 1.075, .62, .15), ("was baked in this kitchen, 1908", "small", NAVY, 0, .935, .62, .055),
                                                        ("so the cook always said", "tubescript", NAVY, 0, .815, .5, .07)], "#f7f2e0", "#4f7d2e", age=.1, back=True)

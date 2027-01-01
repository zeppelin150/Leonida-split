"""The yard of the Blue Purgatory: sand under two big trees, a stage made of sheds that fell down elsewhere, a bar with a tin lid, and a gate that says where you are."""
import math

import numpy as np

from parts import barroom, fittings, lamps, plants, plants_more, props, roofs, signs_more
from parts.fences import boarded as fence
from parts.furniture_light import chair
from parts.shopfront import counter
from shop import letters as writing
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from . import lm_bars_blue_things as things
from . import lm_bars_bits as bits
from .lm_bars_bits import sized
from .lm_bars_blue import BLUE, PAVE, PORCH, SALMON, X0, X1, Y0, Y1

Z = .05                                                         # the sand
RIGHT, BACK, FENCE = 8.8, -7.9, 6.75
GREY = ("#ece5d8", "#d6cfc1", "#f6f1e7")


def yard(m):
    """All of it."""
    ground(m), fences(m), gate(m), stage(m), bar(m), trees(m), tables(m), lights(m)
    things.tower(m, 7.5, 1.0, Z), things.graves(m, 8.3, 4.6, Z, turn=-92), things.horse(m, 3.55, 3.0, Z, turn=62), things.flock(m, Z)
    things.pingpong(m, 1.45, -1.15, Z, turn=82)


def ground(m):
    """Sand trodden hard, with leaves in the corners and bricks where the puddles were."""
    floor(m, "sand", [(X1 - .1, BACK), (RIGHT, BACK), (RIGHT, Y1), (X1 - .1, Y1)], Z, cut=.9, tint="#cbbda2")
    floor(m, "sand", [(X0 - .2, BACK), (X1 - .1, BACK), (X1 - .1, Y0), (X0 - .2, Y0)], Z, cut=.9, tint="#cbbda2")
    bits.dropped(m, ("mud", "blot"), 46, X0 + .5, BACK + .5, RIGHT - .4, Y0 - .2, Z + .003, (.5, 2.2), (.25, .6))
    bits.dropped(m, ("mud", "blot"), 16, PORCH + .4, 1.5, RIGHT - .4, FENCE - .3, Z + .003, (.5, 1.8), (.25, .6))


def fences(m):
    """Grey boards to the street and the back; low ones along the lane, so that the roosters can see who comes."""
    z = dict(kind="dog", tint="#f2ece0")
    fence(m, ((PORCH + .15, FENCE), (4.7, FENCE)), high=1.65, **z), fence(m, ((6.6, FENCE), (RIGHT, FENCE)), high=1.65, **z)
    fence(m, ((RIGHT, FENCE), (RIGHT, BACK)), high=1.05, plain=True, **z), fence(m, ((RIGHT, BACK), (X0, BACK)), high=1.8, plain=True, **z), fence(m, ((X0, BACK), (X0, Y0 - .1)), high=1.8, plain=True, **z)
    lane(m)
    with m.along((4.7, FENCE), (PORCH + .15, FENCE)):
        with m.at(0, -.06, 0):
            plate(m, "paint", oblong(.34, .95, 1.0, 1.05), .02, y=-.03, tint=BLUE)
            for k, c in enumerate("GOOD"):
                writing.flat(m, "paint", [("#e8c13a", sized(c, .2, .17, "marker", 1.0, 1.38 - k * .215))], -.033)
    with m.along((PORCH + .15, FENCE - .05), (4.7, FENCE - .05)):
        props.hang(m, "lifering", 1.1, 1.1, -.09)


def lane(m):
    """The fence from behind, where the eggs come in: a blue door to knock at, a board of advice, a climber nobody planted, and what the bar threw out."""
    with m.along((X0, BACK - .09), (RIGHT, BACK - .09)):
        x = 4.0
        for s in (-.56, .56):
            beam(m, "bare", (x + s, -.02, -.3), (x + s, -.02, 2.12), .13, .12, up=(0, -1, 0), bevel=.01, tint="#d9d2c4")
        beam(m, "bare", (x - .75, -.02, 2.17), (x + .75, -.02, 2.17), .14, .14, up=(0, -1, 0), bevel=.01, tint="#e6dfd1")
        with m.at(x - .48, -.03, .08):
            bits.boarded(m, .96, 1.98, BLUE, 5)
        writing.flat(m, "paint", [("#efe6cc", sized("EGGS", .6, .17, "marker", x, 1.48) + sized("KNOCK SOFTLY", .74, .09, "marker", x, 1.3))], -.056)
        lamps.bulkhead(m, x, -.1, 2.0, age=.6, lights=False)
        with m.at(8.9, -.07, 1.3, lean=2):
            plate(m, "paint", oblong(2.5, .5), .03, y=-.03, tint="#e0b04a")
            writing.flat(m, "paint", [("#8f2a20", sized("ROOSTERS HAVE RIGHT OF WAY", 2.2, .17, "marker", 0, .08) + sized("SO DID THE LAST ONE", 1.5, .1, "marker", 0, -.14))], -.034)
        with m.at(13.2, -.05, 0):
            plants.climber(m, 2.9, 2.0, "vine", cover=.6, plain=True)
    with m.at(0, 0, .0):
        props.prop(m, "crate_wood", -3.0, BACK - .45, 0, turn=8), props.prop(m, "crate_plastic", -2.95, BACK - .45, .36, tint="yellow", turn=-10), props.prop(m, "barrel", 2.0, BACK - .45, 0)


def gate(m):
    """A ship's timber across the way in, split by the sun, with the name cut in it and filled with broken plates."""
    a, b = 4.35, 7.6
    for x in (4.75, 6.55):
        tube(m, "bare", [(x, FENCE, -.3), (x + .05, FENCE, 1.5), (x - .02, FENCE, 3.0)], [.13, .11, .1], 9, tint="#d9d2c4")
    with m.at((a + b) / 2, FENCE, 2.9, lean=3):
        half = (b - a) / 2 + .35
        x = np.linspace(-half, half, 15)
        edge = lambda v, s: np.stack([x, v + .035 * np.sin(x * 2.3 + s) + .02 * np.sin(x * 7 + s)], -1)
        shape = np.concatenate([edge(-.3, 0), edge(.3, 2)[::-1]])
        plate(m, "bare", shape, .15, y=-.075, tint="#c9beac")
        for s in (0, 180):
            with m.at(turn=s):
                words = sized("BLUE PURGATORY", 2 * half - 1.0, .4, "marker")
                writing.flat(m, "gloss", [("#efe6cc", writing.grown(words, .022)), ("#2a2622", words)], -.078)
                chips(m, words, -.082)
        for u in (-.9, .9):
            fittings.hoop(m, (u, 0, -.1), (1, 0, 0), .2, .018, "rope", 8, None)
    for x in (4.75, 6.55):
        props.prop(m, "lantern", x, FENCE - .25, Z)


def chips(m, words, y):
    """Bits of plate pressed into the letters, wherever their middle falls inside one."""
    spots, every = [], np.concatenate([q for w in words for q in w])
    (x0, z0), (x1, z1) = every.min(0), every.max(0)
    grid = np.stack(np.meshgrid(np.arange(x0, x1, .055), np.arange(z0, z1, .055)), -1).reshape(-1, 2)
    grid = grid + m.dice.uniform(-.012, .012, grid.shape)
    for letter in words:
        spots.append(grid[writing.inside(grid, letter)])
    spots = np.concatenate(spots)
    a, r = m.dice.uniform(0, 1.6, len(spots)), m.dice.uniform(.018, .027, len(spots))
    ring = np.stack([np.stack([spots[:, 0] + r * np.cos(a + k * 1.57), 0 * a + y, spots[:, 1] + r * np.sin(a + k * 1.57)], -1) for k in range(4)], 1)
    for k, tint in enumerate(("yellow", "royal", "red", "aqua", "orange")):
        m.quads("gloss", ring[k::5], tint=tint, vary=.15)


def lid(m, x0, y0, x1, y1, front, back, tint="#e0d9cb"):
    """A roof of old tin on bare rafters, its high edge at y1. 900 triangles for twenty square metres."""
    k = (front - back) / (y1 - y0)
    z = lambda y: back + (y - y0) * k
    roofs.cover(m, "corrugated", [(x0 - .2, y0 - .25, z(y0 - .25)), (x1 + .2, y0 - .25, z(y0 - .25)), (x1 + .2, y1 + .3, z(y1 + .3)), (x0 - .2, y1 + .3, z(y1 + .3))], age=.75, under=True)
    for x in np.linspace(x0, x1, max(3, round((x1 - x0) / .7) + 1)):
        beam(m, "bare", (x, y0 - .2, z(y0 - .2) - .1), (x, y1 + .26, z(y1 + .26) - .1), .05, .12, bevel=0, cut=3., tint=m.pick(GREY))
    for y in (y0, y1):
        beam(m, "bare", (x0 - .15, y, z(y) - .23), (x1 + .15, y, z(y) - .23), .1, .14, bevel=.005, tint=tint)


def stage(m):
    """Planks a foot high, a wall of doors and shutters, two amplifiers, and a row of blue bottles along the eave."""
    x0, x1, y0, y1, z = 2.9, 7.3, -7.4, -4.4, Z + .32
    box(m, "dark", (x0, y0, Z - .1), (x1, y1, z - .035), bevel=.01, tint="#6d6354")
    for k, x in enumerate(np.arange(x0, x1 - .1, .2)):
        box(m, "bare", (x + .004, y0, z - .035), (x + .196, y1 + .05, z), bevel=0, cut=1.6, tint=m.pick(GREY), hide="b")
    for x in (x0 + .1, x1 - .1):
        beam(m, "bare", (x, y1 - .1, z), (x, y1 - .1, 3.0), .16, .16, bevel=.014, tint="#e6dfd1"), beam(m, "bare", (x, y0 + .1, z), (x, y0 + .1, 2.3), .14, .14, bevel=.01, tint="#d8d1c3")
    lid(m, x0, y0, x1, y1, 3.35, 2.6)
    box(m, "bare", (x0 - .25, y1 + .3, 3.36), (x1 + .25, y1 + .42, 3.42), bevel=.006, tint="#e6dfd1")
    things.bottles(m, (x0 - .15, y1 + .36, 3.42), (x1 + .15, y1 + .36, 3.42))
    with m.along((x1, y0 + .15), (x0, y0 + .15)):
        for k in range(16):
            u = k * .275
            box(m, "paint" if k in (3, 4, 5, 10, 11) else "bare", (u + .005, -.03, z), (u + .27, 0, 2.45 + .1 * (k % 2)), bevel=0, cut=1.2, tint={3: BLUE, 4: BLUE, 5: BLUE, 10: "#4f7d57", 11: "#4f7d57"}.get(k, m.pick(GREY)))
        with m.at(2.15, -.05, 2.12):
            plate(m, "bare", oblong(2.3, .34), .03, tint="#f2ece0")
            writing.flat(m, "paint", [("#2f5b94", sized("THE LATE SHOW", 2.0, .22, "marker"))], -.034)
        props.hang(m, "lifering", 3.7, 1.55, -.04)
        signs_more.mural(m, "sun", 1.1, 1.3, .7, left=1., y=-.035)
    with m.at(0, 0, z):
        barroom.amp(m, x0 + .7, y0 + .7, 0, turn=10), barroom.amp(m, x1 - .8, y0 + .7, 0, turn=-12), barroom.mic(m, 5.1, y1 - .55, 0), barroom.speaker(m, x1 - .45, y1 - .5, 0, turn=-15)
        barroom.steel_pan(m, 6.0, y1 - 1.0, 0, tint="royal"), bits.perch(m, 4.5, y1 - 1.1, 0, None, high=.7)
        goose(m, 3.6, y1 - .5)


def goose(m, x, y):
    """A cement goose as tall as a child. It was here first, and it gets the applause."""
    with m.at(x, y, 0, turn=60):
        bits.body(m, "gloss", [(-.34, .42, .03, .03), (-.26, .4, .1, .09), (-.05, .36, .19, .15), (.14, .38, .17, .14), (.26, .46, .1, .09)], lambda t, up, _: np.array([.8, .76, .62]) * (1 if up > -.3 else .8), 12)
        tube(m, "gloss", [(.16, 0, .44), (.25, 0, .62), (.24, 0, .82), (.27, 0, .94), (.33, 0, .97)], [.1, .06, .05, .06, .045], 9, tint="#e9e2cc")
        tube(m, "gloss", [(.33, 0, .97), (.42, 0, .95), (.48, 0, .94)], [.04, .03, .01], 7, tint="#d98a2c")
        for s in (-1, 1):
            rod(m, "gloss", (0, s * .07, .0), (0, s * .06, .22), .016, 6, tint="#d98a2c"), box(m, "gloss", (-.05, s * .07 - .045, 0), (.1, s * .07 + .045, .015), bevel=0, tint="#d98a2c")


def bar(m):
    """The bar behind the house: a counter of tiles under a tin lid, as long as the patience of the man behind it."""
    x0, x1, y0, y1 = -5.2, -.4, -6.9, -4.3
    lid(m, x0, y0, x1, y1, 3.0, 2.45)
    for x in (x0 + .1, (x0 + x1) / 2, x1 - .1):
        beam(m, "bare", (x, y1 - .05, Z - .2), (x, y1 - .05, 2.8), .14, .14, bevel=.012, tint="#e6dfd1"), beam(m, "bare", (x, y0 + .05, Z - .2), (x, y0 + .05, 2.25), .13, .13, bevel=.01, tint="#d8d1c3")
    with m.at(0, 0, Z):
        counter(m, ((x1 - .1, y0 + .4), (x1 - .1, y1 - .35), (x0 + .25, y1 - .35)), 1.06, .55, "tiles", "aqua", "varnish", trim=SALMON)
        beam(m, "gloss", (x1 - .12, y1 - .37, .1), (x1 - .12, y1 - .37, 1.0), .07, .07, bevel=.008, tint=SALMON)
        barroom.taps(m, -2.2, y1 - .62, .96, tints=("royal", "yellow", "red")), barroom.slush(m, -3.9, y1 - .66, .96)
        barroom.drinks(m, [(-1.2, y1 - .45), (-2.9, y1 - .5), (-4.6, y1 - .48)], .96)
        for k, tint in enumerate(("red", "yellow", "aqua", "lilac", "orange", "lime")):
            bits.perch(m, x1 - .6 - k * .72, y1 + .18, 0, None, high=.74) if k % 2 else painted_stool(m, x1 - .6 - k * .72, y1 + .18, tint)
    with m.along((x1 - .1, y0 + .1), (x0 + .1, y0 + .1)):
        for k in range(17):
            box(m, "bare", (k * .27 + .004, -.025, .05), (k * .27 + .266, 0, 2.25), bevel=0, cut=1.2, tint=m.pick(GREY))
        barroom.back_bar(m, .5, 3.1, 1.1, 2.0, y=-.03, rows=2, lit=True)
        signs_more.plank_menu(m, (("RUM", "5"), ("MORE RUM", "9"), ("REGRET", "0")), x=3.9, z=1.55, w=.8, y=-.03)
    lamps.party_lights(m, ((x1 + .1, y1 + .32, 2.72), ((x0 + x1) / 2, y1 + .32, 2.78), (x0 - .1, y1 + .32, 2.72)), sag=.12, lights=False)


def painted_stool(m, x, y, tint):
    lathe(m, "gloss", [(0, .7), (.16, .7), (.18, .72), (.17, .75), (0, .755)], x, y, 0, 12, tint=tint)
    for k in range(4):
        a = k * 1.571 + .6
        rod(m, "gloss", (x + .22 * math.cos(a), y + .22 * math.sin(a), 0), (x + .11 * math.cos(a), y + .11 * math.sin(a), .71), .017, 5, end="none", tint=tint)
    a = np.linspace(0, 2 * np.pi, 11)
    fittings.loop(m, "gloss", np.stack([x + .18 * np.cos(a), y + .18 * np.sin(a), 0 * a + .24], -1), .011, 4, tint=tint)


def trees(m):
    """The two that make the shade: grey trunks like elephants' legs, one of them with a rope and a board to sit on."""
    for x, y, high, wide, r in ((4.0, -1.5, 7.3, 5.7, .29), (-1.6, -2.6, 7.3, 6., .26)):
        with m.at(x, y, Z):
            low, bark = 3.3, "#a69a88"
            heaps = plants_more._heads(m, wide, wide * .95, low, high, 11)
            plants_more._limbs(m, heaps, plants_more._stems(m, low, 2, r, bark, False), r, bark, False)
            plants_more._leaves(m, "glossy", heaps, .62, low, None, 0, False)
            for k in range(6):
                a = k * 1.05 + .3
                tube(m, "bark", [(r * .6 * math.cos(a), r * .6 * math.sin(a), .5), (r * 1.7 * math.cos(a), r * 1.7 * math.sin(a), .12), (r * 3. * math.cos(a), r * 3. * math.sin(a), -.06)], [.12, .09, .03], 6, tint=bark)
    for s in (-.22, .22):
        rod(m, "rope", (5.5 + s, -.7, .55), (5.3 + s * .7, -.8, 4.2), .012, 5, end="none")
    box(m, "varnish", (5.22, -.8, .53), (5.78, -.6, .56), bevel=.006, tint=BLUE)


def tables(m):
    """Breakfast, lunch, and the two violet chairs that are always taken."""
    for k, (x, y, rim, seats, turn) in enumerate(((3.0, 5.0, "bottle", "#5c90cc", 30), (6.2, 3.4, "#b8342a", "#4f9a6a", 75), (4.6, -3.5, "royal", "#e0a63a", 10), (-5.6, -1.4, "bottle", "#cf6a8a", 40), (-3.4, -.6, "#b8342a", "#4f9a6a", -20))):
        things.mosaic(m, x, y, Z, rim=rim), things.laid(m, x, y, Z)
        for j in range(3 if k < 3 else 2):
            a = math.radians(turn + j * (120 if k < 3 else 180) + m.rnd(-10, 10))
            chair(m, x + .82 * math.cos(a), y + .82 * math.sin(a), Z, math.degrees(a) + 90, tint=seats, kind="garden")
    for x, y, t in ((6.5, -3.0, 160), (7.4, -3.2, 190)):
        chair(m, x, y, Z, t, tint="#7a4a9c", kind="adirondack")
    with m.at(0, 0, Z):
        props.prop(m, "barrel", 2.55, -4.7, 0), props.prop(m, "planter", 2.5, 6.1, 0)
        props.prop(m, "bin", 8.3, -2.0, 0), props.bins(m, -7.6, -7.1, 0), props.prop(m, "crate_plastic", -6.1, -7.2, 0, tint="red"), props.prop(m, "gas", -6.9, -5.6, 0)


def lights(m):
    """Bulbs from the porch to the tree, to the tower, to the stage."""
    hub, eye = (4.0, -1.5, 3.5), (6.7, .5, 3.5)
    lamps.string_lights(m, ((PORCH - .1, 4.1, 2.75), hub, eye), plain=True, lights=False), lamps.string_lights(m, ((4.75, FENCE, 2.95), hub, (3.0, -4.3, 3.1)), plain=True, lights=False)
    lamps.string_lights(m, ((X1, Y0, 2.9), (-1.6, -2.6, 3.3), (-3.0, -4.3, 2.75)), plain=True, lights=False)
    for x, y, z in ((3.2, 3.6, 2.6), (4.2, -2.6, 2.7), (-2.2, -3.5, 2.6), (5.1, -5.4, 2.7), (-2.6, -5.2, 2.3)):
        lamps.bulb(m, x, y, z, .045, cord=.25)

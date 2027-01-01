"""The old ice house behind Captain Terry's: walls of coral rock two feet thick under yellow plaster, a rusty roof with a tree coming out of it, the doors where
ice came in and customers of the other trade went out, and the yard with the kegs."""
import math

import numpy as np

from parts import fittings, household, lamps, masonry, plants_more, props, roofs, rooftop, signs, signs_more
from parts.doors import Door
from parts.walls import slab
from parts.wear import band, patches, stain
from parts.windows import Window
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, panel, rod

from . import lm_bars_bits as bits
from .lm_bars_bits import OUT
from .lm_bars_terry import BACK, BLACK, CREST, EAVE, FRONT, LEFT, PALE, RIDGE, TRIM, WING, YELLOW
from .lm_bars_terry_hall import TREE

END = -9.5                                                       # the y of the back wall
LIME, ROCK = "#d6c084", ("#b3a588", "#a39578", "#c2b596", "#94876d", "#aea285")


def behind(m):
    """Walls, roof, tree and yard."""
    lane(m), west(m), rear(m), cover(m), crown(m), yard(m)


def plastered(m, long, high, holes, foot=.85, seed=.5):
    """Rock below, plaster above that has let go in big pieces, lime over all of it."""
    panel(m, "stucco", slab(long, high - foot, foot), [h for h in holes if h[3] > foot], cut=.8, tint=LIME)
    masonry.rubble(m, long, foot + .6, -.6, [(a, b + .6, c, d + .6) for a, b, c, d in holes], paints=ROCK, size=(.5, .29), plain=False)
    patches(m, "spall", 0, long, foot, high, seed, -.004, holes=holes, cut=.45, low=.8, big=.8)
    stops = [0.] + [v for h in sorted(holes) if h[1] < foot for v in (h[0] - .08, h[2] + .08)] + [long]
    for a, b in zip(stops[::2], stops[1::2]):
        beam(m, "stucco", (a, -.02, foot), (b, -.02, foot), .05, .06, up=OUT, bevel=.015, cut=1., hide="f", tint=LIME)
    band(m, "splash", 0, long, .02, .8, .8, -.034, holes), band(m, "streaks", 0, long, high, 1.5, .8, -.01, holes)


def lane(m):
    """The long side on the lane: a doorway walled up, a hatch for ice, the words the painter was told to cover and didn't."""
    long = BACK - END
    shut, hatch = (3.1, .0, 4.3, 2.1), (8.55, .95, 9.75, 1.95)
    with m.along((LEFT, END), (LEFT, BACK)):
        plastered(m, long, EAVE, [shut, hatch])
        with m.at(3.1, .1, 0):
            masonry.bricks(m, 1.2, 2.1, 0., paint=None, gone=.02)
        for x in (3.1, 4.3):
            box(m, "stone", (x - .11, -.05, -.02), (x + .11, .12, 2.1), bevel=.02, hide="f", tint="#b8ac92")
        box(m, "stone", (2.9, -.06, 2.1), (4.5, .12, 2.36), bevel=.02, hide="f", tint="#c0b499")
        signs_more.painted(m, "CITY MORGUE", 6.3, 2.4, .44, "slab", "#54483a", left=.86, y=-.008)
        signs_more.painted(m, "KNOCK. WE HAVE TIME.", 6.3, 1.98, .17, "slab", "#54483a", left=.86, y=-.008)
        ice_hatch(m, hatch)
        fittings.downpipe(m, 12.6, 0, .05, EAVE - .1)
        fittings.meter(m, 1.5, 0, 1.5, EAVE - .1, age=.7)
        lamps.bulkhead(m, 3.7, -.06, 2.62, age=.6, lights=False)
        for x in (7.6, 11.4):
            fittings.vent(m, x, 0, .3, tint="#7b6f58")
        signs_more.notice(m, "no_parking", 10.6, 1.65)
        rooftop.split(m, 11.2, 2.1, tint="chalk")


def ice_hatch(m, h):
    """Where the blocks went out on a chute: a small door of thick planks, its iron worn bright."""
    x0, z0, x1, z1 = h
    for x in (x0 - .05, x1 + .05):
        beam(m, "bare", (x, -.05, z0 - .1), (x, -.05, z1 + .1), .13, .1, up=OUT, bevel=.008, tint="#8d7c61")
    for z in (z0 - .05, z1 + .05):
        beam(m, "bare", (x0 - .2, -.055, z), (x1 + .2, -.055, z), .13, .11, up=OUT, bevel=.008, tint="#8d7c61")
    m.quads("smooth", [[(x0 - .01, -.015, z0 - .01), (x1 + .01, -.015, z0 - .01), (x1 + .01, -.015, z1 + .01), (x0 - .01, -.015, z1 + .01)]], tint="#0e0d0c")          # behind its joints
    with m.at(x0 + .01, -.02, z0 + .01):
        bits.boarded(m, x1 - x0 - .02, z1 - z0 - .02, "#3d5a55", 6, back=False)
    box(m, "iron", (x1 - .3, -.1, 1.38), (x1 - .02, -.06, 1.46), bevel=.004, tint="black")
    box(m, "zinc", (x0 + .1, -.34, z0 - .16), (x1 - .1, -.03, z0 - .13), bevel=.003, tint="grey")
    signs_more.painted(m, "ICE", (x0 + x1) / 2, 2.4, .34, "slab", "#3f6a80", left=.85, y=-.008)
    stain(m, "drip", (x0 + x1) / 2, z0 - .15, .9, .9, .8, -.036)


def west(m):
    """The side towards the neighbour, where nothing was ever meant to be looked at."""
    long = BACK - 1 - END
    with m.along((WING, BACK - 1), (WING, END)):
        u, v = Window(.7, .6, "fixed", (2, 1), trim="#8d7c61", room="dark", hood=None, wide=.08), Window(.9, .9, "sash", (2, 1), trim="#8d7c61", room="dark", hood=None, wide=.08)
        plastered(m, long, EAVE, [u.hole(2.6, 1.7), v.hole(7.9, 1.2)], seed=.6)
        for x, z, w in ((2.6, 1.7, u), (7.9, 1.2, v)):
            with m.at(x, 0, z):
                w.draw(m)
        for k in range(5):
            rod(m, "rust", (7.55 + k * .175, -.05, 1.15), (7.55 + k * .175, -.05, 2.15), .011, 5, end="none")
        rooftop.split(m, 6.1, 2.2, tint="#a9a494"), mayor(m, 4.62, 1.95)
        household.gas_bottles(m, 10.2, -.42, .02, n=2)
        fittings.conduit(m, [(3.35, -.03, 2.7), (3.35, -.03, 1.2), (4.6, -.03, 1.2)], boxes=(1,))


def mayor(m, x, z):
    """What is left of the campaign: he lost by nine votes, all of them cast by people who knew him."""
    with m.at(x, -.02, z, lean=-4):
        words = [("ELECT", "heavy", "#2c4a78", -.72, .27, .42, .12), ("CAPT. TERRY", "heavy", "#2c4a78", 0, .07, 1.75, .25), ("MAYOR", "heavy", "#b8342a", .42, -.24, .95, .24), ("COLD BUT FAIR", "marker", "#2a2622", -.52, -.25, .72, .1)]
        signs.lettered(m, words, 2.0, .86, tint="#e4dfd0", age=.75)
    for s in (-.9, .9):
        stain(m, "rustrun", x + s, z + .3 - s * .06, .14, .5, .6, -.046)


def rear(m):
    """Two doors wide enough for a cart, a gable of boards, a lamp, and the sign that tells the draymen what they already know."""
    long, mid = LEFT - WING, RIDGE - WING
    with m.along((WING, END), (LEFT, END)):
        door, small = (mid - 1.1, .0, mid + 1.1, 2.35), Door(.9, 2.05, "plank", "#4d5f58", trim="#8d7c61", hood=None)
        plastered(m, long, EAVE, [door, small.hole(9.6, .04)], seed=.6)
        panel(m, "bare", [(-.05, EAVE), (long + .05, EAVE), (mid, CREST + .02)], y=-.02, cut=1., upright=True, tint="#a39883")
        for x in np.arange(.5, long, .42):
            top = EAVE + (CREST - EAVE) * (1 - abs(x - mid) / mid)
            if top > EAVE + .1:
                bits.capped(m, "bare", (x, -.03, EAVE), (x, -.03, top), .05, .02, up=OUT, tint="#8f846f")
        fittings.vent(m, mid, -.03, 3.58, w=.8, h=.55, tint="#8a7d66")
        cart_doors(m, door)
        with m.at(9.6, 0, .04):
            small.draw(m)
        lamps.gooseneck(m, mid, -.03, 3.12, reach=.5, tint="bottle", age=.6)
        with m.at(mid, -.03, 2.83):
            signs.lettered(m, [("DELIVERIES", "heavy", "cream", 0, .075, 1.5, .14), ("THE LIVE ONES GO ROUND THE FRONT", "heavy", "butter", 0, -.09, 1.7, .08)], 1.9, .36, tint="#6e2a26", rim="cream", age=.4)
        signs_more.notice(m, "private", 8.5, 1.6)
        fittings.downpipe(m, .3, 0, .05, EAVE - .1)


def cart_doors(m, d):
    """Big boarded leaves, one of them open a hand's breadth on the dark."""
    x0, _, x1, z1 = d
    half = (x1 - x0) / 2
    for x in (x0 - .07, x1 + .07):
        beam(m, "bare", (x, -.05, -.05), (x, -.05, z1), .15, .1, up=OUT, bevel=.008, tint="#7d6f58")
    beam(m, "bare", (x0 - .3, -.06, z1 + .09), (x1 + .3, -.06, z1 + .09), .2, .13, up=OUT, bevel=.01, tint="#7d6f58")
    a, b = x0 - .02, x1 + .02                                     # the dark inside is a box, or one would look past its edge through the gap
    m.quads("smooth", [[(a, .5, 0), (b, .5, 0), (b, .5, z1), (a, .5, z1)], [(b, .5, 0), (b, 0, 0), (b, 0, z1), (b, .5, z1)], [(a, 0, 0), (a, .5, 0), (a, .5, z1), (a, 0, z1)],
                       [(a, .5, z1), (b, .5, z1), (b, 0, z1), (a, 0, z1)], [(a, 0, .03), (b, 0, .03), (b, .5, .03), (a, .5, .03)]], tint="#0e0d0c")
    box(m, "concrete", (x0 - .1, -.25, -.6), (x1 + .1, .22, .035), bevel=.015, hide="b", tint="#9a9284")
    with m.at(x0 + .01, .0, .05):
        bits.boarded(m, half - .015, z1 - .07, "#56695f", 6, back=False, brace=True)
    with m.at(x1 - .01, .0, .05, turn=14, mirror=True):
        bits.boarded(m, half - .015, z1 - .07, "#56695f", 6, brace=True)
    patches(m, "chips", x0, x0 + half, .05, 1.2, .5, -.03, tint="#8d8068", cut=.3, low=.7)


def cover(m):
    """Old rippled tin from the ridge down both sides and over the wing, and where it stops a lid of tar round the tree."""
    style = roofs.Style("corrugated", None, trim="#7f715a", under="#8d7c61", thick=.08, age=.6, how=dict(under="foot"))
    long, wide = BACK - END, LEFT - WING
    with m.at(RIDGE, (BACK + END) / 2, 0, turn=90):
        roofs.gable(m, long, wide, EAVE, CREST - EAVE, style, over=.38, rake=.22)
    k = (CREST - EAVE) / (wide / 2)
    x0, x1, y0, y1, z0 = WING - .38, -3.68, BACK, FRONT - .35 + .28, EAVE + .08 - .38 * k
    z1 = z0 + k * (x1 - x0)
    roofs.cover(m, "corrugated", [(x0, y1, z0), (x0, y0, z0), (x1, y0, z1), (x1, y1, z1)], age=.55, under=True)
    roofs.fascia(m, (x0, y1, z0), (x0, y0, z0), .13, tint="#7f715a")
    beam(m, "gloss", (x0, y1 - .02, z0 - .07), (x1, y1 - .02, z1 - .07), .03, .13, bevel=.003, tint=TRIM)
    z = CREST + .1 - k * (TREE[0] - RIDGE)
    with m.at(TREE[0] + .1, TREE[1] + .05, z, lean=0, tip=0):
        with m.at(lean=math.degrees(math.atan(k))):
            ring = np.linspace(0, 2 * np.pi, 15)[:-1]
            floor(m, "felt", np.stack([.6 * np.cos(ring), .7 * np.sin(ring)], -1), .035, cut=.5, tint="#3a3836")
            fittings.loop(m, "felt", np.stack([.37 * np.cos(ring), .37 * np.sin(ring), .04 + 0 * ring], -1), .06, 6, tint="#2c2a29")


def crown(m):
    """What came of it: a wide dark head of leaves over the whole house, on grey limbs as thick as a man."""
    bark, low, high, r = "#a3927c", .72, 2.85, .24
    with m.at(TREE[0] - .1, TREE[1], 4.1):
        heaps = plants_more._heads(m, 7., 6.4, low, high, 10)
        plants_more._limbs(m, heaps, plants_more._stems(m, low, 4, r, bark, False), r, bark, False)
        plants_more._leaves(m, "glossy", heaps, .58, low, None, 0, False)


def yard(m):
    """A strip of old concrete, kegs, crates and the bins."""
    m.still = True
    floor(m, "concrete", [(WING - .3, END - 1.0), (LEFT + .9, END - 1.0), (LEFT + .9, END), (WING - .3, END)], .025, cut=1.2, tint="#a9a294")
    m.still = False
    bits.kits(m, keg, *[(x, y, z, t) for x, y, z, t in ((1.3, END - .42, .03, 0), (1.78, END - .4, .03, 40), (2.25, END - .45, .03, 90), (1.55, END - .42, .62, 20), (2.0, END - .43, .62, 70))])
    with m.at(0, 0, .03):
        props.bins(m, -4.2, END - .5, 0, turn=180)
        props.prop(m, "crate_plastic", -5.6, END - .45, 0, tint="red"), props.prop(m, "crate_plastic", -5.58, END - .45, .27, turn=8, tint="yellow")
        props.prop(m, "crate_wood", 4.4, END - .45, 0, turn=12)
        props.prop(m, "binbag", -2.5, END - .4, 0)
        props.prop(m, "cat", 2.0, END - .43, 1.19, turn=200)
    for x in (LEFT + .35,):
        for y in (2.8, -1.1, -6.):
            plants_more.palmetto(m, .9, .7, x=x, y=y, plain=True)


def keg(m):
    """A steel keg. 220 triangles."""
    lathe(m, "steel", [(0, .03), (.17, .03), (.19, 0), (.2, .02), (.195, .07), (.2, .18), (.21, .2), (.2, .22), (.2, .36), (.21, .38), (.2, .4), (.195, .51), (.2, .57), (.185, .585), (.175, .52), (0, .5)], seg=12, limit=50, tint="#85888a")

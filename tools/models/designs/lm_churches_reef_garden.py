"""The garden of Our Lady of the Reef: the grotto that Sister Gabriela had the school children pile up in 1922, so that no storm should ever come over the island
again, its candles, a walk, a tree and the low wall towards the lane. Everything in the lot's own frame."""
import numpy as np

from parts import furniture_light, gardens, household, lamps, masonry, plants, plants_more, planting, props, rooftop, screens, signs, street, wheels
from parts.mouldings import coping
from shop.solids import beam, box, floor, panel

from .lm_churches import KNEELS, cross, robed, votives

ROCK = ("#b3bac6", "#ccd0d6", "#9aa2b0", "#dbdcda", "#bcb9b2", "#a4acba")       # colder than they look: the picture under them is brown
LANE, CHURCH = -9.85, -4.55                    # the wall along the lane, the foot of the nave


def garden(m):
    floor(m, "lawn", [(-10, -20.2), (CHURCH, -20.2), (CHURCH, 16.6), (-10, 16.6)], .03, cut=2., tint="#d6dcc0")
    floor(m, "lawn", [(-10, 16.6), (-6, 16.6), (-6, 22), (-10, 22)], .034, cut=2.)
    masonry.crazy(m, (-8.35, 10.9, -7.05, 17.2), .05, .46, plain=True)
    masonry.crazy(m, (-9.6, 8.3, -5.3, 10.9), .05, .5, plain=True)
    lane_wall(m)
    with m.at(-7.45, 7.9, 0, turn=180):
        grotto(m)
    planted(m)
    friday(m)
    far_side(m)


def lane_wall(m):
    """Blocks of rock up to the knee and a coping, and an iron gate that stands open all day."""
    for a, b in ((-19.9, 3.2), (4.9, 16.5)):
        for p, q in (((LANE - .13, b), (LANE - .13, a)), ((LANE + .13, a), (LANE + .13, b))):
            with m.along(p, q):
                masonry.rubble(m, b - a, .84, -.1, plain=True)
        box(m, "stone", (LANE - .12, a, -.5), (LANE + .12, b, .74), bevel=0, hide="bt", tint="#8d8472")
        coping(m, [(LANE, a), (LANE, b)], .74, .36, .09, tint="#c9bfa6", stone=1.9)
    for y in (3.2, 4.9, 16.65, -19.95):
        _gatepost(m, LANE, y)
    _gatepost(m, -6.2, 16.65), _gatepost(m, -8.5, 16.65)
    with m.at(-7.35, 16.65, .04):
        screens.gate(m, 1.9, 1.7, .25, ajar=78, turn=180)
    for a, b in (((-9.6, 16.65), (-8.75, 16.65)),):
        screens.railing(m, [a, b], 1.05, .05, "plain", .14)
    with m.along((LANE, 4.9), (LANE, 3.2)):
        screens.railing(m, [(.25, 0), (1.45, 0)], 1.0, .05, "plain", .14)


def _gatepost(m, x, y, high=1.35):
    box(m, "stone", (x - .24, y - .24, -.5), (x + .24, y + .24, high), bevel=.015, hide="b", tint="#cdbf98")
    box(m, "stone", (x - .3, y - .3, high), (x + .3, y + .3, high + .1), bevel=.015, tint="#d9cda8")
    m.put("stone", [(x - .28, y - .28, high + .1), (x + .28, y - .28, high + .1), (x + .28, y + .28, high + .1), (x - .28, y + .28, high + .1), (x, y, high + .3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], tint="#d9cda8")


# the grotto --------------------------------------------------------------------------------------------------------------

TOP = np.array([(-2.35, 2.2), (-1.9, 2.55), (-1.2, 2.75), (-.45, 2.7), (-.2, 3.5), (.1, 4.15), (.55, 4.3), (.95, 4.95), (1.35, 4.4), (1.75, 4.25), (2.05, 3.3), (2.35, 2.6)])
CAVE, NICHE, DEEP = (-1.95, .05, -.35, 1.85), (.5, 2.5, 1.4, 4.0), 1.75
LINTEL = (-2.15, 1.83, -.15, 2.13)


def grotto(m):
    """A heap of reef rock with two holes: a low one full of candles and a tall one for her. Its front is at y = 0 and looks to -y."""
    _core(m)
    _rocks(m)
    _cave(m)
    with m.at((NICHE[0] + NICHE[2]) / 2, .42, NICHE[1] + .1):
        robed(m, 1.36, robe="#e6e1d4", mantle="#7ba3bf", skin="#d9b79c")
    for x, y, r in ((.75, .1, .2), (1.2, .08, .17), (.95, -.05, .15)):
        gardens.stone(m, (x, y, NICHE[1] + .02), r, tint="#b9b09b")
    with m.at(.95, .55, 4.75):
        cross(m, 1.15, .07, .6, .66, "paint", "#efece2")
    for x, y, z, r in ((1.2, -1.15, .1, .34), (1.5, -1.0, .1, .28), (1.0, -1.35, .08, .25), (1.25, -1.1, .28, .3)):
        gardens.stone(m, (x, y, z), r, tint=m.pick(ROCK))
    with m.at(1.22, -1.15, .46, turn=-14):
        box(m, "marble", (-.3, -.34, -.02), (.3, .36, .06))
        with m.at(0, 0, .06):
            robed(m, 1.15, KNEELS, robe="#eeebe2")
    with m.at(-.05, -.22, 1.2):
        signs.lettered(m, [("WHILE THIS GROTTO STANDS", "slab", "#3d3a30", 0, .12, .5, .05), ("NO HURRICANE SHALL", "slab", "#3d3a30", 0, .03, .46, .05), ("CROSS THIS ISLAND", "slab", "#3d3a30", 0, -.06, .44, .05),
                           ("SO FAR SO GOOD. 1922", "slab", "#3d3a30", 0, -.15, .36, .04)], .62, .42, tint="#b08d4a", rim="#5f4a24", thick=.03, back=True, stuff="brass")
    for x in (-.25, .15):
        beam(m, "bare", (x, -.16, 0), (x, -.2, 1.0), .05, .03)


def _top(x):
    return np.interp(x, *TOP.T)


def _core(m):
    """What lies behind the stones: dark rock, with the two holes and their insides."""
    xs = np.linspace(-2.25, 2.25, 19)
    look = dict(tint="#959ba6")
    for a, b in zip(xs, xs[1:]):
        za, zb = _top(a) - .1, _top(b) - .1
        holes = [h for h in (CAVE, NICHE) if h[0] < b and h[2] > a]
        panel(m, "coral", [(a, -.3), (b, -.3), (b, zb), (a, za)], holes, .014, cut=3., **look)
        m.quads("coral", [[(b, DEEP, -.3), (a, DEEP, -.3), (a, DEEP, za), (b, DEEP, zb)], [(a, .014, za), (b, .014, zb), (b, DEEP, zb), (a, DEEP, za)]], **look)
    for x, s in ((xs[0], 1), (xs[-1], -1)):
        z = _top(x) - .1
        q = [(x, DEEP, -.3), (x, .014, -.3), (x, .014, z), (x, DEEP, z)][::s]
        m.quads("coral", [q], **look)
    for (x0, z0, x1, z1), far in ((CAVE, 1.3), (NICHE, .85)):
        m.quads("coral", [[(x0, .014, z0), (x1, .014, z0), (x1, far, z0), (x0, far, z0)], [(x0, far, z1), (x1, far, z1), (x1, .014, z1), (x0, .014, z1)],
                          [(x0, far, z0), (x1, far, z0), (x1, far, z1), (x0, far, z1)], [(x0, .014, z0), (x0, far, z0), (x0, far, z1), (x0, .014, z1)],
                          [(x1, far, z0), (x1, .014, z0), (x1, .014, z1), (x1, far, z1)]], tint="#7f8590")


def _in(x, z, h, by=.06):
    return h[0] - by < x < h[2] + by and h[1] - by < z < h[3] + by


def _rocks(m):
    """Lumps in rough courses over every face, the big ones below, and a ring of them round the niche that closes to a point."""
    put = lambda x, y, z, r, plain=False: gardens.stone(m, (x, y, z), r, tint=m.pick(ROCK), plain=plain)
    _face(m)
    for z in np.arange(.1, 5., .25):
        for y in np.arange(.25, DEEP + .1, .33):
            for s in (-1, 1):
                if z < _top(s * 2.3) - .05:
                    put(s * (2.27 + m.rnd(-.03, .06)), y + m.rnd(-.06, .06), z, m.rnd(.2, .27), s < 0)          # that side is an arm's length from the nave
    _behind(m, put)
    _crest(m, put)


def _behind(m, put):
    for k, z in enumerate(np.arange(.15, 5., .5)):
        for x in np.arange(-2.2, 2.3, .55) + .25 * (k % 2):
            if z < _top(x) - .05:
                put(min(x, 2.2), DEEP - .03, z, m.rnd(.25, .32))


def _crest(m, put):
    """Along the top, and the ring over her head."""
    for x in np.arange(-2.2, 2.3, .24):
        for y in (.25, .65, 1.1, 1.5):
            put(x + m.rnd(-.05, .05), y, _top(x) - .06 - .12 * (y > 1), m.rnd(.17, .25), y == .65)
    mid = (NICHE[0] + NICHE[2]) / 2
    for t in np.linspace(-.1, np.pi + .1, 11):
        put(mid + .55 * np.cos(t), -.02, NICHE[3] - .28 + .48 * np.sin(t) ** .8 if 0 < t < np.pi else NICHE[3] - .34, m.rnd(.14, .18))
    for k in range(9):
        put(m.rnd(-2.6, 2.5), m.rnd(-.35, -.18), .04, m.rnd(.12, .2), k % 2 == 0)


def _face(m):
    """The front: big and small lumps as the children brought them, each put where it just touches those already there."""
    seen = np.zeros((0, 3))
    for low, high, tries, plain in ((.21, .28, 260, False), (.13, .19, 700, False), (.07, .11, 800, True)):
        for _ in range(tries):
            x, z, r = m.rnd(-2.3, 2.3), m.rnd(.05, 4.9), m.rnd(low, high)
            near = np.hypot(seen[:, 0] - x, (seen[:, 1] - z) * 1.25) < (seen[:, 2] + r) * .7
            if near.any() or z > _top(x) + .04 or _in(x, z, CAVE, r * .7) or _in(x, z, NICHE, r * .6) or _in(x, z, LINTEL, r * .6):
                continue
            seen = np.vstack([seen, (x, z, r)])
            gardens.stone(m, (x, m.rnd(-.02, .06), z), r * 1.14, tint=m.pick(ROCK), plain=plain)


def _cave(m):
    """The low hole: a lintel set with pebbles, an iron stand in three steps, and some sixty candles."""
    x0, _, x1, z1 = CAVE
    box(m, "concrete", (x0 - .2, -.09, z1 - .02), (x1 + .2, .5, z1 + .28), tint="#9f9786")
    for x in np.arange(x0 - .14, x1 + .18, .088):
        for z in (.05, .13, .21):
            gardens.stone(m, (x + m.rnd(-.02, .02), -.088, z1 + z - .01), .042, "stone", m.pick(ROCK), plain=True)
    lamps.bulb(m, (x0 + x1) / 2, .5, z1 - .02, .035, .12)
    lamps.bulb(m, NICHE[0] + .2, .35, NICHE[3] - .02, .04, .05)
    for k, (y, z) in enumerate(((.25, .62), (.5, .8), (.75, .98))):
        box(m, "iron", (x0 + .12, y - .11, z - .03), (x1 - .12, y + .11, z), bevel=0, tint="#2c2a28")
        votives(m, x0 + .2, x1 - .16, y - .05, z, .105, .6), votives(m, x0 + .24, x1 - .16, y + .05, z, .12, .4, big=k == 2)
    for x in (x0 + .14, x1 - .14):
        for y, z in ((.16, .6), (.84, .96)):
            beam(m, "iron", (x, y, .05), (x, y, z), .03, .03, bevel=0, tint="#2c2a28")
    votives(m, x0 + .15, x0 + .75, .12, .06, .12, .5, .2, big=True)
    with m.at(x1 - .35, .15, .05):
        gardens.pot(m, "clay", plain=True)


# what grows, and what people do there --------------------------------------------------------------------------------------

def planted(m):
    """Ixora and hibiscus at the grotto's sides, clipped pyramids along the nave, a flame tree over the grass behind."""
    planting.thicket(m, [(-9.6, 4.6), (-5.0, 4.6), (-5.0, 6.0), (-9.6, 6.0)], "yard", 1.5, back=(2,), plain=True)
    with m.at(-9.35, 8.9, .03):
        plants_more.shrub(m, "ixora", 1., .9)
    with m.at(-4.95, 8.8, .03):
        gardens.spiky(m, "bromeliad", .8), plants_more.shrub(m, "hibiscus", 1., 1.2, x=.1, y=.9)
    for y in (11.1, 1.4, -1.8, -5., -8.2):
        _pyramid(m, -5.1, y, m.rnd(1.35, 1.75))
    plants_more.tree(m, "poinciana", 6.4, 5.4, x=-7.3, y=-4.6, clear=2.5)
    planting.carpet(m, [(-9.6, 11.2), (-8.6, 11.2), (-8.6, 15.9), (-9.6, 15.9)], "fern", plain=True)
    furniture_light.bench(m, -9.25, 10., .05, 1.5, turn=-90, tint="#6f6a5c")
    furniture_light.bench(m, -7.9, -1.5, .03, 1.5, turn=160, tint="bottle")
    for y in (12.6, 15.2):
        lamps.path_light(m, -6.75, y, .03, .7)


def _pyramid(m, x, y, high):
    """A bush clipped to four sides and a point."""
    with m.at(x, y, .03):
        for k, (w, z) in enumerate(((1.1, .0), (.84, .4), (.58, .78))):
            s = high / 1.5
            with m.at(0, 0, z * s, turn=k * 9):
                plants.hedge(m, (-w / 2 * s, 0), (w / 2 * s, 0), .5 * s, w * s, plain=True)


def friday(m):
    """Behind the sacristy, where the fish is fried: long tables, chairs put away, a cooker on its gas bottle."""
    with m.at(-7.6, -12.2, .03, turn=8):
        props.prop(m, "picnic", light=True)
    with m.at(-7.5, -15.6, .03, turn=-5):
        props.prop(m, "picnic", light=True)
    props.prop(m, "gas", -5.1, -14.2, .03, light=True), props.prop(m, "tub", -5.3, -13.5, .55, light=True)
    box(m, "steel", (-5.62, -13.85, .03), (-4.98, -13.15, .55), bevel=.01, tint="#3a3836")
    household.coolbox(m, -5.2, -12.3, .03, 84), household.coolbox(m, -5.15, -11.55, .03, 97, "red")
    wheels.bicycle(m, -9.35, 6.6, .03, turn=86, tint="#3d6f74")
    furniture_light.chair(m, -6., -17.9, .03, 20, "#8f9a9c", "folding"), furniture_light.chair(m, -8.9, -14.2, .03, -60, "#8f9a9c", "folding")


def far_side(m):
    """The narrow strip on the other side and the back: coolers on slabs, bins, a hedge that hides them from the street."""
    floor(m, "lawn", [(8.1, -20.2), (10.05, -20.2), (10.05, 16.6), (8.1, 16.6)], .03, cut=2.5, tint="#dfe0c4")
    floor(m, "concrete", [(CHURCH, -20.6), (8.1, -20.6), (8.1, -18.85), (CHURCH, -18.85)], .032, cut=2., tint="#aaa392")
    plants.hedge(m, (9.35, 13.5), (9.35, 16.4), 1.5, .9, plain=True)
    for k, y in enumerate((6.7, 3.5, .3, -6.1, -9.3)):                                     # in front of the buttresses
        plants_more.shrub(m, ("oleander", "croton")[k % 2], 1.25, 1.9 - .5 * (k % 2), x=8.85, y=y, z=.03, turn=40 * k, plain=True)
    for y in (9.9, 8.6, -3.):
        box(m, "concrete", (8.75, y - .55, 0), (9.45, y + .55, .12), hide="b", tint="#9d978a")
        with m.along((8.72, y - .5), (8.72, y + .5)):
            rooftop.split(m, .45, .18, wall=False, tint="#d6d3c8")
    for k, x in enumerate((6.9, 7.6)):
        street.wheelie_bin(m, x, -19.45, .03, turn=180 + 6 * k, ajar=14 * k)
    for k in range(3):                                                                            # the priest's steps
        box(m, "concrete", (2.5 - .03 * k, -18.9 - .32 * (k + 1) - .3, -.3), (3.9 + .03 * k, -18.8, .48 - .16 * k), bevel=.012, hide="b", tint="#b3ab99")
    with m.along((-4.4, -18.9), (8.2, -18.9)):
        furniture_light.folded_chairs(m, 2.6, .03)

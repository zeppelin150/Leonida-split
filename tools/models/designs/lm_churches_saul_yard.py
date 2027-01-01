"""Round St. Saul's: the low porch over its red doors, the white wall with iron on it, and the graves of captains, cooks and one horse."""
import numpy as np

from parts import fittings, furniture_light, gardens, lamps, masonry, plants, plants_more, porch_more, signs, signs_more, street, wear, wheels
from parts.doors import Door
from parts.mouldings import blocks, moulding
from shop.solids import beam, box, floor, lathe, plate

from .lm_churches import Folded, arcade, cross, robed
from .lm_churches_saul_towers import WHITE, post, rail

FLOOR, FAR, LEFT, RIGHT, HIGH = .75, 13.3, 4.6, -4.7, 3.35
RED, STREET, LOT = "#c4191f", 16.75, 9.85


# the porch ----------------------------------------------------------------------------------------------------------------

def porch(m, back):
    way = lambda w, h: Folded(w, h, .42, kind="open", wall=("smooth", WHITE), case=None, through=True, deep=.42)
    wide = LEFT - RIGHT
    look = dict(stuff="smooth", foot="#d9d5c9", dirt=.35)
    arcade(m, (LEFT, FAR), (RIGHT, FAR), FLOOR, [(1.65, way(1.8, 2.75)), (wide / 2, way(2.7, 2.85)), (wide - 1.65, way(1.8, 2.75))], HIGH, WHITE, **look)
    arcade(m, (RIGHT, FAR), (RIGHT, back), FLOOR, [(1.25, way(1.35, 2.7))], HIGH, WHITE, **look)
    arcade(m, (LEFT, 12.0), (LEFT, FAR), FLOOR, [], HIGH, WHITE, **look)
    m.quads("smooth", [[(LEFT - .42, 12., FLOOR), (LEFT + .01, 12., FLOOR), (LEFT + .01, 12., FLOOR + HIGH), (LEFT - .42, 12., FLOOR + HIGH)]], tint=WHITE)          # the end of it, beside the tower
    with m.along((LEFT, FAR), (RIGHT, FAR), FLOOR):
        for x in (.38, 2.93, wide - 2.93, wide - .38):
            box(m, "smooth", (x - .36, -.07, 0), (x + .36, .1, .3), bevel=.01, hide="f", tint="#dedbd0")
            box(m, "smooth", (x - .37, -.08, 2.2), (x + .37, .1, 2.32), bevel=.01, hide="f", tint=WHITE)
    _porch_roof(m, back)
    _under(m, back)
    steps(m)


def _porch_roof(m, back):
    top, ring = FLOOR + HIGH, [(RIGHT, back), (RIGHT, FAR), (LEFT, FAR), (LEFT, 12.0)][::-1]
    moulding(m, ring, "cornice", top - .1, .26, .26, stuff="smooth", tint=WHITE, joint=0)
    floor(m, "membrane", [(RIGHT - .2, back), (LEFT + .2, back), (LEFT + .2, FAR + .2), (RIGHT - .2, FAR + .2)], top + .14, tint="#bdbdb6")
    with m.along((LEFT, FAR), (RIGHT, FAR)):
        for a, b in ((.5, 2.7), (3.4, 5.9), (6.6, 8.8)):
            rail(m, a, b, top + .18, .34, .16, .24)
        for x in (.28, 3.05, 6.25, 9.0):
            post(m, x, .16, top + .1, top + .78, .42, .1)


def _under(m, back):
    """Brick underfoot, white boards overhead, the red doors, and what hangs beside them."""
    floor(m, "brickfloor", [(RIGHT + .02, back), (LEFT - .02, back), (LEFT - .02, FAR - .02), (RIGHT + .02, FAR - .02)], FLOOR + .004)
    porch_more.ceiling(m, (RIGHT + .1, back, LEFT - .1, FAR - .1), FLOOR + HIGH - .04, .7, tint="#ffffff")
    z = FLOOR + HIGH - .038                                          # on to the tower, which stands further out than the wall
    m.quads("paint", [[(LEFT - .11, back, z), (LEFT - .11, 12.1, z), (LEFT + .08, 12.1, z), (LEFT + .08, back, z)]], tint="#ffffff")
    with m.along((2.6, back + .35), (-2.6, back + .35), FLOOR):
        with m.at(2.6):
            Door(1.9, 2.55, "panel", RED, double=True, knob="pull", trim="#efece4", step=False, wide=.13).draw(m)
        for x in (.62, 4.58):
            with m.at(x, -.34):
                gardens.potted(m, "areca", plain=True)
        with m.at(1.1, 0, 1.62):
            signs.lettered(m, [("HYMNS", "slab", "cream", 0, .37, .3, .08), *((t, "slab", "cream", 0, .2 - .15 * k, .3, .1) for k, t in enumerate(("112", "47", "208", "REST")))], .46, .95, tint="#4a2a22", rim="gold")
        signs_more.posted(m, 3.75, 1.15, .6, .8, 2, ("notice", "lost_parrot"))
        lamps.coach_lantern(m, 1.42, 0, 2.35, .34), lamps.coach_lantern(m, 3.78, 0, 2.35, .34)
    furniture_light.bench(m, -3.7, back + .45, FLOOR, 1.5, turn=0, tint="#5a3a2a")
    lamps.spanish_lantern(m, 0, back + 1.6, FLOOR + HIGH - .04, .5, 1.05, plain=True)


def steps(m):
    """Five of brick between two sloping walls, with rails that somebody paints black every spring."""
    masonry.bricksteps(m, 4.4, 5, 0, FAR, .02, 0, rise=.146, going=.34, plain=True)
    for s in (-1, 1):
        x = s * 2.42
        with m.at(x, FAR, 0, turn=90):
            plate(m, "smooth", [(0, -.5), (2.1, -.5), (2.1, .3), (1.75, .3), (.25, .98), (0, .98)], .3, y=-.15, tint=WHITE)
            for a, b in (((-.0, .98), (.27, .98)), ((.25, .985), (1.77, .305)), ((1.74, .3), (2.14, .3))):
                beam(m, "smooth", (a[0], 0, a[1] + .03), (b[0], 0, b[1] + .03), .4, .07, up=(0, 0, 1), bevel=.01, tint=WHITE)
        fittings.pipe_rail(m, [(x - s * .55, FAR - .05, FLOOR), (x - s * .55, FAR + .1, FLOOR), (x - s * .55, FAR + 1.72, .05)], .9, 1, .022, .9, "#262626")


# the yard -----------------------------------------------------------------------------------------------------------------

def yard(m):
    floor(m, "lawn", [(-LOT, 10.5), (-2.2, 10.5), (-2.2, STREET), (-LOT, STREET)], .03, cut=2.4), floor(m, "lawn", [(2.2, 12), (LOT, 12), (LOT, STREET), (2.2, STREET)], .03, cut=2.4)
    for x0, x1 in ((-LOT, -5), (5, LOT)):
        floor(m, "lawn", [(x0, -16.6), (x1, -16.6), (x1, 10.5 if x0 < 0 else 12), (x0, 10.5 if x0 < 0 else 12)], .03, cut=2.4, tint="#e2e2c6")
    masonry.brickwalk(m, (-1.5, FAR + 1.75, 1.5, 17.3), .05, "herringbone", plain=True)
    floor(m, "concrete", [(-5, -18.9), (5, -18.9), (5, -16), (-5, -16)], .034, cut=2., tint="#b0ab9f")
    street_wall(m)
    name_sign(m)
    green(m)
    graves(m)
    behind(m)


def street_wall(m):
    """White and knee high, iron on top, a gate in the middle that has not been shut since the Armistice."""
    for s in (-1, 1):
        a, b = s * LOT, s * 1.75
        box(m, "smooth", (min(a, b), STREET - .17, -.5), (max(a, b), STREET + .17, .72), bevel=0, hide="b", tint=WHITE)
        box(m, "smooth", (min(a, b), STREET - .23, .72), (max(a, b), STREET + .23, .82), bevel=.012, tint="#e6e3d9")
        for x in (s * 1.78, s * 5.8, s * LOT):
            post(m, x, STREET, -.5, 1.95, .52, .16)
        iron(m, (min(a, b), STREET), (max(a, b), STREET), .82, .88)
        with m.along((max(a, b), STREET + .17), (min(a, b), STREET + .17)):
            wear.band(m, "splash", .3, abs(a - b) - .3, .0, .5, .6, y=-.004)
        for y0, y1 in ((-16.4, -5.5), (-5.5, 5.6), (5.6, STREET)):
            box(m, "smooth", (s * LOT - .15, y0, -.5), (s * LOT + .15, y1, .6), bevel=0, hide="b", tint=WHITE)
            box(m, "smooth", (s * LOT - .2, y0, .6), (s * LOT + .2, y1, .69), bevel=.01, tint="#e6e3d9")
            post(m, s * LOT, y0, -.5, 1.35, .44, .13)
        _ball(m, s * 1.78, STREET, 1.95)
        with m.at(s * 1.5, STREET, .06, turn=90 + s * 14):
            _leaf(m)
    iron(m, (-LOT, 5.6), (-LOT, STREET), .69, .8)


def _ball(m, x, y, z, r=.15):
    """A glass ball on an iron cup, for the gate."""
    stuff, paint = lamps.glow(True)
    lathe(m, "iron", [(.09, 0), (.05, .03), (.05, .07), (.09, .1), (.09, .12), (0, .12)], x, y, z, 8, tint="#232323")
    lathe(m, stuff, [(r * np.sin(t), .1 + r - r * np.cos(t)) for t in np.linspace(.5, np.pi, 7)], x, y, z, 10, tint=paint)


def iron(m, a, b, z, high, gap=.145):
    """A plain fence of square bars with points, a flat rail above and below."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long = float(np.linalg.norm(b - a))
    with m.at(*a, z, turn=np.degrees(np.arctan2(*(b - a)[::-1]))):
        xs = np.arange(gap, long - gap / 2, gap)
        blocks(m, "iron", [(x - .009, -.009, 0) for x in xs], [(x + .009, .009, high) for x in xs], "klrft", "#232323")
        r = .016
        foot = np.array([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0), (0, 0, .1)])
        for x in xs:                                                                          # four sides up to a point
            m.put("iron", foot + (x, 0, high - .004), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], tint="#232323")
        for h in (.1, high - .1):
            beam(m, "iron", (0, 0, h), (long, 0, h), .03, .035, bevel=0, cut=4., tint="#232323")


def _leaf(m, w=1.35, high=1.35):
    for x in (0, w):
        beam(m, "iron", (x, 0, 0), (x, 0, high + .12), .035, .035, bevel=0, tint="#232323")
    iron(m, (0, 0), (w, 0), .03, high)
    beam(m, "iron", (0, 0, .14), (w, 0, high - .1), .014, .03, bevel=0, tint="#232323")


def name_sign(m):
    with m.at(6.9, 15.2, .8, turn=186):                                                        # high enough to be read over the fence
        for x in (-1.12, 1.12):
            post(m, x, 0, -1.2, 1.95, .2, .1)
        shape = [(-.98, .5), (.98, .5), (.98, 1.5), (.52, 1.72), (0, 1.86), (-.52, 1.72), (-.98, 1.5)]
        with m.at(0, .02):
            signs.lettered(m, [("ST. SAUL'S", "slab", "cream", 0, 1.48, 1.5, .24), ("ALL WELCOME, MORE OR LESS", "slab", "gold", 0, 1.25, 1.3, .08), ("THE FOURTH CHURCH ON THIS SPOT", "slab", "cream", 0, 1.1, 1.6, .07),
                               ("SUNDAY 8 AND 10:30", "slab", "cream", 0, .92, 1.4, .1), ("ORGAN AT NOON ON THURSDAYS", "slab", "cream", 0, .77, 1.6, .07), ("DOGS WELCOME, PARROTS BY ARRANGEMENT", "slab", "gold", 0, .62, 1.75, .06)],
                           shape=shape, tint=RED, rim="gold", thick=.05, back=True)
    signs_more.flag(m, "flag_sol", .95, 3.6, 15.3, 0, 9.2, mast=True, wind=.3, plain=True)


def green(m):
    plants_more.cabbage(m, 5.6, x=8.6, y=13.6), plants_more.cabbage(m, 4.6, x=5.1, y=14.3, lean=(-.2, .3), plain=True)
    plants_more.palm(m, 7.2, x=-7.8, y=13.9, lean=(.1, .8), nuts=4)
    plants.hedge(m, (2.9, 13.95), (4.5, 13.95), .8, .8, plain=True), plants.hedge(m, (-4.6, 13.95), (-2.9, 13.95), .8, .8, plain=True)
    plants_more.tree(m, "gumbo", 6.2, 5., x=-8.0, y=5.3, clear=2.6)
    plants_more.tree(m, "frangipani", 3.0, 2.8, x=7.3, y=5.2)
    plants_more.palmetto(m, 1.7, 1.2, x=6.9, y=-.5), plants_more.palm(m, 6.4, x=7.9, y=-3.2, lean=(.5, .3), plain=True)
    for y in (2.2, 7.1):
        with m.at(6.2, y, .03):
            plants_more.shrub(m, "hibiscus", 1.1, 1.3, plain=True)
    for x, y in ((7.0, 13.2), (-6.4, 12.4), (3.0, 15.9)):
        lamps.path_light(m, x, y, .03, .42)
    lamps.lamp_post(m, -2.6, 16.1, 0, high=3.3)
    furniture_light.bench(m, 8.9, 1.2, .03, 1.5, turn=90, tint="bottle")
    wheels.bicycle(m, -6.5, 17.15, 0, turn=4, tint="#b5482f", basket="wicker", plain=True)


# the dead -----------------------------------------------------------------------------------------------------------------

WORDS = (("CAPT. E. PELL", "1831  1899", "LOST AT DOMINOES"), ("ROSALIA VEGA", "1864  1951", "SHE WARNED YOU"), ("OUR COOK", "1888", "WE MISS THE CHOWDER"),
         ("J. T. ALBURY", "1840  1912", "GONE FISHING, MEANT IT"), ("MARIGOLD", "A GOOD HORSE", "1907"), ("UNKNOWN SAILOR", "WASHED IN 1846", "STAYED"))


def graves(m):
    """Along the lane, all looking east: box tombs over the water table, stones that lean, an iron kerb, and an angel whom nobody ordered."""
    spots = ((-8.8, 2.6), (-7.3, 2.9), (-8.6, .2), (-6.9, .1), (-8.9, -2.6), (-7.2, -2.9))
    for k, ((x, y), words) in enumerate(zip(spots, WORDS)):
        with m.at(x, y, .03, turn=m.rnd(-4, 4)):
            (_box if k in (0, 3, 5) else _stone)(m, words)
    with m.at(-6.4, 4.7, .0, turn=-12):
        _angel(m)
    for x, y in ((-5.9, 1.4), (-6.0, -1.7)):
        with m.at(x, y, .03, lean=m.rnd(-5, 5), tip=m.rnd(-4, 4)):
            cross(m, .95, .11, .6, .66, "stone", "#c9c5b8", flare=.03)
    gardens.tuft(m, "periwinkle", [(-8.8, 1.3, .03), (-7.2, 1.6, .03), (-6.9, -.9, .03), (-8.3, -1.6, .03)], .28)
    for x, y in ((-8.15, 2.0), (-6.3, -2.2)):
        with m.at(x, y, .03):
            gardens.potted(m, "geranium", plain=True)


def _carved(m, words, z, y, wide):
    for k, (text, high) in enumerate(zip(words, (.085, .065, .055))):
        with m.at(0, y, z - .12 * k):
            signs.lettered(m, [(text, "slab", "#4b473d", 0, 0, wide, high)], wide + .02, high + .02, tint="#d6d2c4", thick=.004, stuff="stone")


def _box(m, words):
    """A tomb above the ground, plastered and limewashed, a marble plate at its foot end."""
    box(m, "smooth", (-.52, -1.1, -.2), (.52, 1.1, .1), bevel=.015, hide="b", tint="#cfcbbd")
    box(m, "smooth", (-.43, -1., .1), (.43, 1., .62), bevel=.01, hide="b", tint=m.pick(("#e9e6da", "#dfe3dc", "#e6dccb")))
    box(m, "marble", (-.5, -1.08, .62), (.5, 1.08, .71), bevel=.014, tint="#d8d5ca")
    with m.at(0, 1., turn=180):
        _carved(m, words, .48, 0, .74)
    with m.at(0, -1.):
        wear.band(m, "splash", -.43, .43, .1, .3, .5, y=-.004)


def _stone(m, words):
    """A headstone with a round head, out of true, and its kerb."""
    with m.at(0, -.8, 0, tip=m.rnd(-5, 3), lean=m.rnd(-4, 4), turn=180):
        line = [(-.34, -.25), (.34, -.25), (.34, .78), *((.34 * np.cos(t), .78 + .26 * np.sin(t)) for t in np.linspace(.25, np.pi - .25, 7)), (-.34, .78)]
        plate(m, "stone", line, .12, y=-.06, tint="#cfcabb")
        _carved(m, words, .74, -.06, .56)
        wear.patches(m, "spall", -.3, .3, .05, .9, .3, -.066)
    for x in (-.42, .42):
        box(m, "stone", (x - .05, -.75, -.1), (x + .05, 1.1, .14), bevel=.01, hide="b", tint="#b9b4a4")
    box(m, "stone", (-.47, 1.1, -.1), (.47, 1.2, .14), bevel=.01, hide="b", tint="#b9b4a4")
    floor(m, "sand", [(-.37, -.7), (.37, -.7), (.37, 1.1), (-.37, 1.1)], .05, cut=3., tint="#d8d2c4")


def _angel(m):
    for k, (w, h) in enumerate(((1.0, .25), (.78, .5), (.6, .95))):
        z = (0, .25, .5)[k]
        box(m, "stone", (-w / 2, -w / 2, z - (.3 if k == 0 else 0)), (w / 2, w / 2, (.25, .5, .95)[k]), bevel=.015, hide="b", tint="#d6d1c2")
    with m.at(0, 0, .95):
        robed(m, 1.45, robe="#e4e0d3", stuff="stone")
        for s in (-1, 1):
            for k in range(3):                                                             # three rows of feathers, each over the last
                with m.at(s * .07, .17 - .03 * k, 0, turn=-s * 20, mirror=s < 0):
                    plate(m, "stone", _wing(1 - .27 * k), .035, tint=("#cfcabb", "#dad6c8", "#e4e0d3")[k])
    with m.at(0, -.31, .74):
        signs.lettered(m, [("FOR THOSE", "slab", "#4b473d", 0, .07, .36, .05), ("STILL OUT", "slab", "#4b473d", 0, -.01, .36, .05), ("1846", "slab", "#4b473d", 0, -.09, .2, .05)], .46, .28, tint="#d6d2c4", thick=.01, stuff="stone")


def _wing(long, n=6):
    """One row of a wing's feathers: up from the shoulder, and then tip by tip down to the hip."""
    line = [(0, .7), (.05, 1.15), (.2, 1.42), (.34, 1.5)]
    for k in range(n):
        t = (k + .5) / n
        way = np.radians(38 - 112 * t)
        root, far = np.array([.3 - .22 * t, 1.38 - .55 * t]), (.34 + .22 * np.sin(np.pi * min(1, t * 1.25))) * long + .04
        for turn, share in ((.13, .86), (0., 1.), (-.13, .86), (-.17, .7)):
            line.append(tuple(root + far * share * np.array([np.cos(way + turn), np.sin(way + turn)])))
    return line


def behind(m):
    """At the vestry door."""
    street.wheelie_bin(m, 4.4, -17.3, .03, turn=92), street.wheelie_bin(m, 4.45, -16.55, .03, turn=88, tint="#39546b", ajar=18)
    with m.along((-5, -16), (-3.6, -16)):
        fittings.tap_and_hose(m, .6)
    furniture_light.chair(m, -2.3, -18.75, .03, 200, "#f0eee6", "folding")
    with m.at(1.6, -18.62, .03):
        gardens.potted(m, "fern", plain=True)
    wheels.bicycle(m, -4.2, -17.9, .03, turn=80, tint="#31414f", plain=True)

"""The outdoor kitchens of Isla Rosa's yards. Three families, three ways to keep a fire.

    shed            roof                                  fire                                    what one remembers
    1 grandmother   tin falling to the front, a hole      a clay oven and a clay hearth           the white dome, the woodpile, the big mortar, a hen
    2 the landing   two slopes that don't meet            a block stove with three mouths         seven flats, seven pans on numbered nails; the long red table
    3 Sundays       fibreglass and zinc falling sideways  half an oil drum, and a pot on a tripod  a wall made of other people's front doors, a cable drum for a table
"""
import math

import numpy as np

from parts import animals, cloth, props
from parts.military import cracks
from parts.wear import band, patches, stain
from parts.yard_more import drum, reel
from shop.colour import shade
from shop.order import model
from shop.solids import beam, box, lathe, plate, rod, tube

from . import rosa_street_bits as bits
from . import rosa_street_goods as goods
from . import rosa_street_roofs as tops

LOW = -.4
CLAY = "#b58d68"


@model("sol_cook_shed_{:02d}", range(1, 4), dirt=1.1)
def cook_shed(m, n):
    """One of three kitchens."""
    (grandmother, landing, sundays)[n - 1](m)


# fire --------------------------------------------------------------------------------------------------------------

def embers(m, x, y, z, w=.34, d=.26, n=9, glow=.5):
    """Ash, charred ends and what still glows between them. 12 triangles a piece."""
    box(m, "foam", (x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + .018), bevel=0, hide="b", tint="#8e8880")
    for k in range(n):
        a, far = k * 2.4, .42 * math.sqrt(k / n)
        with m.at(x + w * far * math.cos(a), y + d * far * math.sin(a), z + .022, turn=m.rnd(0, 180), tip=m.rnd(-15, 15)):
            hot = k < n * glow
            box(m, "led" if hot else "foam", (-.045, -.018, 0), (.045, .02, .036), bevel=0, hide="b", tint=m.pick(("#ff6a1c", "#e8430f", "#ff8a2a")) if hot else bits.SOOT)


def logs(m, x, y, z, turn, n=2, long=.6, r=.035, spread=10.):
    """Firewood pushed into a mouth, its inner ends burnt."""
    for k in range(n):
        with m.at(x, y, z + r + .012 * k, turn=turn + (k - (n - 1) / 2) * spread, lean=m.rnd(-3, 3)):
            rod(m, "bare", (.1, 0, 0), (long, 0, .0), r * m.rnd(.85, 1.1), 6, tint="tan", vary=.15), rod(m, "foam", (0, 0, 0), (.12, 0, 0), r * .9, 6, tint=bits.SOOT)


def mouth(m, x, z, w, h, deep=.2, lintel="cinder"):
    """A black hole to feed a fire, in a wall's frame, with the bar over it."""
    m.quads("foam", [[(x - w / 2, -.004, z), (x + w / 2, -.004, z), (x + w / 2, -.004, z + h), (x - w / 2, -.004, z + h)]], tint="#15110f")
    stain(m, "soot", x, z + h + .34, w * 1.5, .46, .9, -.006)


def firewood(m, x0, x1, y0, y1, high, r=.068):
    """Split logs stacked between two stakes, their ends towards +x and -x. 24 triangles a log."""
    z, row = r, 0
    while z < high:
        y = y0 + r + (row % 2) * r
        while y < y1 - r:
            thick = r * m.rnd(.8, 1.08)
            rod(m, "bare", (x0 + m.rnd(0, .1), y, z), (x1 - m.rnd(0, .1), y + m.rnd(-.02, .02), z), thick, 5, tint=m.pick(("tan", "sand", "#8f7355", "#b59a78")), vary=.12)
            y += 2.02 * r
        z, row = z + r * 1.72, row + 1


# 1: the grandmother ----------------------------------------------------------------------------------------------------

def grandmother(m):
    """Everything she built with her own hands, from the clay of the bank behind the house; only the roof is bought."""
    top = lambda y: 2.6 - .1 * (y + 1.6)
    spots = ((-2.1, -1.55), (.1, -1.6), (2.1, -1.5), (-2.05, 1.55), (.5, 1.62), (2.12, 1.5))
    for k, (x, y) in enumerate(spots):
        bits.pole(m, (x + m.rnd(-.05, .05), y, LOW), (x, y, top(y) - .03), .06, .07, ("tan", "sand", "#9a8468")[k % 3], knots=3, taper=.8)
    tops.rafters(m, (-2.2, 1.56, top(1.56)), (2.2, 1.56, top(1.56)), (-2.2, -1.56, top(-1.56)), (2.2, -1.56, top(-1.56)), 5)
    slope = [(-2.45, 1.95, top(1.95) + .09), (2.45, 1.95, top(1.95) + .09), (2.45, -1.9, top(-1.9) + .09), (-2.45, -1.9, top(-1.9) + .09)][::-1]
    slope = [slope[2], slope[3], slope[0], slope[1]]
    tops.tin(m, slope, (3.2, 2.5, 4.1, 3.3), mix=(("rust", None, .5), ("duct", "#8f8c84", .2), ("seam", "#b8ab86", .2)), age=.75)
    tops.loads(m, slope, (("tyre", 1.0, 1.1), ("block", 4.4, .5), ("board", 2.1, 3.2)))
    _chimney(m, slope)
    _oven(m, -1.25, -.82), _hearth(m)
    _under_her_roof(m)


def _chimney(m, slope):
    """A hood of bent tin on four sticks over the smoke hole."""
    x, y, z = -1.2, -.95, 2.66
    for a in (-.38, .38):
        for b in (-.34, .34):
            rod(m, "bare", (x + a, y + b, z - .05), (x + a, y + b, z + .24 - .1 * b), .016, 5, tint="tan")
    tops.tin(m, [(x + .58, y - .55, z + .25), (x - .58, y - .55, z + .25), (x - .58, y + .52, z + .2), (x + .58, y + .52, z + .2)], mix=(("rust", None, 1.),), ragged=.02, pitch=.12)


def _oven(m, x, y):
    """A dome of clay, whitewashed each Easter, on a foot of rough stones. Its mouth looks to the front."""
    box(m, "rubble", (x - .78, y - .72, LOW), (x + .78, y + .76, .62), bevel=.03, hide="b", tint="#cfc6b2")
    box(m, "smooth", (x - .82, y - .76, .6), (x + .82, y + .8, .7), bevel=.03, cut=.3, tint=CLAY)
    a = np.linspace(0, math.pi / 2, 8)
    lathe(m, "smooth", [(.68 * math.cos(t) * (1 + .03 * math.sin(5 * t)) + .0, .7 + .62 * math.sin(t)) for t in a[:-1]] + [(0, 1.325)], x, y - .03, 0, 16, limit=70, tint="#e2dccb")
    lathe(m, "smooth", [(.72, .69), (.72, .74), (.66, .84)], x, y - .03, 0, 16, limit=70, tint=CLAY)
    with m.along((x + 1, y + .74), (x - 1, y + .74)), m.at(1, 0, 0):
        t = np.linspace(0, math.pi, 9)
        inner = np.stack([-.2 * np.cos(t), .7 + .34 * np.sin(t)], -1)
        outer = np.stack([-.31 * np.cos(t), .7 + .46 * np.sin(t)], -1)
        ring = lambda p, y: np.insert(p, 1, y, 1)
        m.grid("smooth", np.stack([ring(inner, -.03), ring(outer, -.02)]), tint=CLAY)
        m.grid("smooth", np.stack([ring(outer, -.02), ring(outer, .32)]), tint="#d8d0bd")
        m.grid("foam", np.stack([ring(inner, .12), ring(inner, -.03)]), tint="#15110f")
        m.put("foam", ring(np.concatenate([inner, [(0, .7)]]), .12), [(9, k + 1, k) for k in range(8)], np.repeat([[0., -1, 0]], 10, 0), tint="#100d0c")
        with m.at(0, .1, 1.12, tip=-38):
            stain(m, "soot", 0, .24, .3, .22, .95, -.01)
        cracks(m, .42, .95, .5, .1, 1, .6)
    embers(m, x, y + .68, .702, .3, .12, 6, .7)
    with m.along((x + 1, y + .76), (x - 1, y + .76)):
        cracks(m, .35, .3, .55, -.006, 1, .7)
    rod(m, "varnish", (x + .5, y + .84, .02), (x + .68, y + .62, 1.72), .014, 5, tint="tan")                      # the long shovel for bread
    with m.at(x + .68, y + .62, 1.72, tip=-7, lean=5):
        plate(m, "bare", [(-.1, 0), (.1, 0), (.12, .2), (.07, .32), (-.07, .32), (-.12, .2)], .016, tint="sand")


def _hearth(m):
    """A bench of clay with two horseshoes on it, each with its pot, and the wood that feeds them from the front."""
    box(m, "smooth", (-.38, -1.45, LOW), (1.28, -.8, .74), bevel=.05, cut=.3, hide="b", tint=CLAY)
    box(m, "smooth", (-.42, -1.5, .72), (1.32, -.76, .8), bevel=.035, cut=.3, tint=shade(CLAY, 1.1))
    with m.along((1.28, -.8), (-.38, -.8)):
        for x in (.45, 1.2):
            mouth(m, x, .12, .34, .3)
        cracks(m, .82, .3, .5, -.006, 1, .8), stain(m, "drip", 1.5, .7, .25, .5, .7, -.006)
    for k, x in enumerate((.08, .83)):
        logs(m, x, -.86, .1, 82 + 14 * k, 2, .62, .036)
        embers(m, x, -1.12, .8, .36, .32, 8, .6)
        t = np.linspace(-.4, math.pi + .4, 11)
        tube(m, "smooth", np.stack([x + .2 * np.cos(t + math.pi), -1.12 - .2 * np.sin(t) * 1. + 0 * t, .85 + 0 * t], -1), .06, 6, tint=shade(CLAY, .8))
    bits.pot(m, .08, -1.12, .9, .25, .27, soot=.95, lid=False, full="#6d3b22"), bits.ladle(m, .14, -1.1, 1.06, 150, .4, 28)
    bits.pot(m, .83, -1.12, .9, .2, .17, soot=.9, lid=True)


def _under_her_roof(m):
    """Wood for the week along the right side, the mortar, the water, a plank to eat at, and what hangs from the poles."""
    firewood(m, 1.5, 2.08, -1.3, .45, .98)
    for y in (-1.36, .5):
        bits.pole(m, (1.8, y, LOW), (1.82, y, 1.2), .03, .02, "tan", knots=1)
    for x in (-.72, 1.25):                                          # the table: one plank of a boat on two sawn stumps
        lathe(m, "bare", [(.19, LOW), (.18, .1), (.165, .4), (.17, .69), (0, .69)], x, .72, 0, 9, limit=60, tint="tan")
    beam(m, "dock", (-1.08, .66, .715), (1.6, .68, .715), .27, .05, bevel=.008, cut=.5), beam(m, "dock", (-1.0, .93, .715), (1.52, .94, .715), .25, .05, bevel=.008, cut=.5)
    bits.pole(m, (-.85, 1.42, .4), (1.62, 1.4, .41), .1, .02, "sand", knots=0, taper=.95)
    for x in (-.55, 1.3):
        bits.pole(m, (x - .13, 1.3, LOW * .4), (x + .05, 1.45, .35), .035, .01, "tan", knots=0), bits.pole(m, (x + .13, 1.55, LOW * .4), (x - .05, 1.38, .35), .035, .01, "tan", knots=0)
    lathe(m, "varnish", [(.2, 0), (.19, .05), (.1, .22), (.12, .3), (.21, .5), (.22, .62), (.18, .62), (.1, .42), (0, .4)], -1.62, .55, 0, 11, limit=50, upright=True, tint="tan")    # the mortar
    lathe(m, "varnish", [(0, .0), (.055, .02), (.05, .3), (.022, .36), (.022, .62), (.05, .68), (.055, .95), (0, .97)], -1.6, .58, .41, 7, limit=50, upright=True, tint="sand")
    drum(m, -1.75, 1.18, 0, "#2f6a9e", fill="water", plain=True), bits.basin(m, -1.72, 1.2, .8, .13, .07, "#d9a53a", tip=3)
    goods.bananas(m, .35, 1.55, 2.28, 3)
    for k, (x, r) in enumerate(((-.5, .13), (-.15, .1), (.85, .15), (1.2, .11))):                                  # pans on the back plate
        with m.at(x, -1.5, 1.92 - .06 * (k % 2), tip=84):
            lathe(m, "steel", [(0, 0), (r * .8, .0), (r, .05), (r * .97, .05), (r * .76, .008), (0, .008)], seg=10, limit=40, tint=(bits.SOOT, "silver", "#a5563c", bits.SOOT)[k])
        rod(m, "steel", (x, -1.5, 1.92 - .06 * (k % 2) + r), (x, -1.53, 2.42), .006, 4, tint="black")
    bits.basin(m, .1, .8, .74, .17, .08, "#e9e4d6", "#d9a441"), bits.pot(m, .62, .82, .74, .11, .1, "#4f86a6", 0, lid=True)
    with m.at(1.12, .81, 0):                                         # bread out of the oven, under a cloth against the flies
        cloth.tablecloth(m, .62, .5, .745, .17, "gingham")
        for k in range(5):
            lathe(m, "smooth", [(.075, 0), (.085, .03), (.06, .075), (0, .09)], -.18 + .17 * (k % 3), -.08 + .15 * (k // 3), .754, 8, limit=80, tint="#b87a3c", vary=.1)
    for k in range(4):
        fruit_ = ("#e0a53a", "#7f9a3c")[k % 2]
        lathe(m, "smooth", [(0, 0), (.05, .03), (.045, .08), (0, .1)], -.35 + .1 * (k % 2), .78 + .09 * (k // 2), .74, 7, limit=80, tint=fruit_)
    animals.hen(m, .1, 1.95, 0, 200, "pecking", "brown")
    tops.hurricane(m, .35, .2, 2.25)
    stain(m, "blot", -.1, -.35, 2.6, 1.2, .5, .006, tint="#4a4038", flat=True)


def landing(m):
    """One stove for the seven flats on the stair. Every family has its pan, its nail and its number, and there is a list of who washes up."""
    paint = "#3f9f95"
    for x in (-2.08, 2.08):
        for y in (-1.5, 1.5):
            beam(m, "cinder", (x, y, LOW), (x, y, .3), .2, .2, bevel=.006)
            beam(m, "paint", (x, y, .3), (x, y, 2.04), .1, .1, bevel=.008, cut=.5, tint=paint)
            beam(m, "paint", (x, y * .68, 2.02), (x, y, 1.64), .045, .07, bevel=0, tint=paint)
        beam(m, "paint", (x, -1.62, 2.04), (x, 1.62, 2.04), .07, .1, bevel=.006, tint=paint), beam(m, "bare", (x, 0, 2.08), (x, 0, 2.46), .07, .07, bevel=0, tint="tan")
    for y, z in ((-1.5, 2.135), (1.5, 2.135), (.16, 2.465), (-.16, 2.4)):
        beam(m, "bare", (-2.25, y, z), (2.25, y, z), .05, .09, bevel=0, cut=.8, tint="tan")
    mix = (("seam", "#c9684a", .4), ("seam", "#8fb0a6", .2), ("rust", None, .15))
    front, back = [(2.4, 1.95, 2.14), (-2.4, 1.95, 2.14), (-2.4, -.3, 2.76), (2.4, -.3, 2.76)], [(-2.4, -1.95, 2.14), (2.4, -1.95, 2.14), (2.4, .1, 2.62), (-2.4, .1, 2.62)]
    tops.tin(m, front, mix=mix), tops.tin(m, back, mix=mix)                                       # the front slope reaches over the back one: the smoke goes out between them
    tops.loads(m, back, (("block", 1.2, .9), ("board", 3.4, .6)))
    for x in np.linspace(-1.9, 1.9, 5):
        beam(m, "bare", (x, 1.9, 2.115), (x, -.24, 2.705), .04, .06, bevel=0, tint="tan"), beam(m, "bare", (x, -1.9, 2.113), (x, .05, 2.568), .04, .06, bevel=0, tint="tan")
    _stove(m), _pans(m), _long_table(m), _sink(m), _supper(m)


def _stove(m):
    """Three fires in a row in a block bench with a concrete top, black as far as the smoke reaches."""
    m.still = True
    box(m, "cinder", (-2.0, -1.45, LOW), (.62, -.78, .8), bevel=.004, hide="b")
    box(m, "cinder", (-2.0, -1.62, LOW), (.62, -1.46, 1.62), bevel=.004, hide="b")
    m.still = False
    box(m, "concrete", (-2.05, -1.455, .8), (.67, -.72, .88), bevel=.01, cut=.3, tint="#8f8a80")
    with m.along((.62, -.78), (-2.0, -.78)):
        for k in range(3):
            mouth(m, .44 + .87 * k, .14, .42, .34)
            box(m, "concrete", (.44 + .87 * k - .3, -.012, .48), (.44 + .87 * k + .3, .01, .56), bevel=.004, tint="#9a958a")
    with m.along((.62, -1.46), (-2.0, -1.46)):
        for x in (.5, 1.35, 2.2):
            stain(m, "soot", x, 1.6, 1.0, .75, .95, -.004), stain(m, "soot", x + .03, 1.5, .6, .62, .95, -.006)
    for k, x in enumerate((.18, -.69, -1.56)):
        logs(m, x, -.9, .02, 84 + 6 * k, 2, .62, .04), embers(m, x, -1.1, .88, .36, .3, 7, .6)
        for s in (-1, 1):
            beam(m, "iron", (x - .26, -1.1 + s * .12, .955), (x + .26, -1.1 + s * .12, .955), .03, .012, bevel=0, tint="charcoal")
            box(m, "cinder", (x + s * .26 - .05, -1.3, .88), (x + s * .26 + .05, -.9, .95), bevel=0, hide="b", tint="#6d6862")
    bits.pot(m, .18, -1.1, .965, .27, .26, soot=.95, full="#e6dcc0"), bits.ladle(m, .22, -1.05, 1.16, 200, .42, 30)
    bits.pot(m, -.69, -1.1, .965, .22, .2, "#8f3a2c", .6, lid=True)
    lathe(m, "steel", [(0, 0), (.2, .0), (.25, .05), (.245, .05), (.19, .012), (0, .012)], -1.56, -1.1, .965, 11, limit=45, tint=bits.SOOT)
    rod(m, "varnish", (-1.33, -1.0, 1.0), (-1.1, -.84, 1.05), .013, 5, tint="brown")
    for k in range(4):                                                                                      # fish frying
        fritter(m, -1.62 + .09 * (k % 2), -1.16 + .11 * (k // 2), .985)


def fritter(m, x, y, z, tint="#c98a3a"):
    """A piece of fish, or of something, in batter."""
    lathe(m, "smooth", [(.05, 0), (.05, .012), (.03, .03), (0, .032)], x, y, z, 7, limit=80, tint=tint, vary=.12)


def _pans(m):
    """The board with the nails: a pan for each flat, no two alike, and the number of its door."""
    flats = (("1A", "#c8443a", .13), ("1B", "silver", .15), ("2A", "#3f7fb5", .12), ("2B", bits.SOOT, .14), ("3A", "#e0b040", .12), ("3B", "silver", .13), ("4A", "#4f8a5a", .11))
    with m.along((.66, -1.46), (-2.04, -1.46)), m.at(0, 0, 1.56):
        beam(m, "paint", (.02, -.03, .32), (2.66, -.03, .32), .17, .03, up=(0, -1, 0), bevel=.003, cut=.8, tint="#e9dcb8")
        for s in (.1, 2.56):
            beam(m, "bare", (s, 0, 0), (s, 0, .42), .06, .05, bevel=0, tint="tan")
        for k, (door, paint, r) in enumerate(flats):
            x = .24 + .365 * k
            bits.words(m, door, x, .345, .16, .085, "navy", "marker", -.0485)
            rod(m, "iron", (x, -.04, .27), (x, -.1, .285), .005, 4, tint="black")
            if k == 4:
                continue                                                             # 3A is cooking
            with m.at(x, -.075, .24 - r - .02, tip=90, lean=m.rnd(-4, 4)):
                lathe(m, "steel", [(0, .0), (r * .82, .0), (r, .06), (r * .95, .06), (r * .78, .01), (0, .01)], seg=11, limit=45, tint=paint)
            rod(m, "steel", (x, -.09, .24 - r * 1.0), (x, -.085, .28), .007, 4, tint=paint)
    with m.along((-2.0, -1.622), (.62, -1.622)):                       # the back is the children's goal
        for a, b, c, d in ((.22, .0, .3, 1.5), (2.32, .0, 2.4, 1.5), (.3, 1.42, 2.32, 1.5)):
            m.quads("wallpaint", [[(a, -.003, b), (c, -.003, b), (c, -.003, d), (a, -.003, d)]], tint="clean", fade=.82)
        for x, z, r in ((.62, 1.1, .2), (1.5, .5, .24), (2.05, 1.16, .17), (1.2, .95, .2), (1.85, .3, .22)):
            stain(m, "blot", x, z + r / 2, r, r, .8, -.005, "tan")
        props.prop(m, "ball", 1.9, -.5, 0, tint="#e8e0d2", light=True)


def _long_table(m):
    """The table they all sit at, under oilcloth, with the dominoes where they were left."""
    from parts.furniture_light import chair
    w = 2.5
    for x in (-1.15, 1.25):
        for s in (-1, 1):
            beam(m, "bare", (x + s * .04, .5 if s < 0 else 1.02, LOW * .3), (x - s * .03, 1.0 if s < 0 else .52, .7), .07, .06, bevel=0, tint="tan")
    box(m, "ply", (.05 - w / 2, .44, .69), (.05 + w / 2, 1.08, .72), bevel=0)
    with m.at(.05, .76, 0):
        cloth.tablecloth(m, w, .64, .725, .2, "gingham")
    beam(m, "bare", (-1.15, 1.44, .42), (1.3, 1.46, .42), .24, .045, bevel=.006, cut=.6, tint="sand")
    for x in (-.85, 1.0):
        box(m, "cinder", (x - .1, 1.34, LOW * .3), (x + .1, 1.56, .395), bevel=.004)
    chair(m, .2, .02, 0, 8, "white", "garden", stuff="plastic")
    for k, (a, b, t) in enumerate(((.1, .78, 0), (.15, .78, 0), (.2, .78, 0), (.235, .795, 90), (.235, .85, 90), (.02, .78, 90), (.02, .73, 90))):                # dominoes
        with m.at(a, b, .7315, turn=t + 90):
            box(m, "smooth", (-.022, -.011, 0), (.022, .011, .009), bevel=0, hide="b", tint="clean")
    for x, y, paint in ((-.5, .7, "#3f7fb5"), (-.15, .95, "#c8443a"), (.75, .65, "#e0b040")):
        bits.basin(m, x, y, .731, .085, .05, paint, seg=9)
    bits.basin(m, .82, .9, .731, .17, .08, "#e9e4d6", "#d9c08a")
    tops.bulb(m, .05, .16, 2.42, .42, to=(-2.0, -1.5, 2.12))


def _sink(m):
    """Where the plates are washed: half a wall of block on the right, a stone sink with its tap, charcoal in sacks, and whose turn it is."""
    m.still = True
    box(m, "block", (1.95, -1.4, LOW), (2.1, .42, 1.12), bevel=.006, hide="b", cut=.4, tint="#cfd8c8")
    m.still = False
    box(m, "paint", (1.9, -1.45, 1.12), (2.15, .47, 1.16), bevel=.006, tint="#3f9f95")
    box(m, "concrete", (1.35, -1.35, .72), (1.95, -.45, .78), bevel=.008, tint="#a39e92")
    for a, b in (((1.35, -1.35, .78), (1.41, -.45, .94)), ((1.89, -1.35, .78), (1.95, -.45, .94)), ((1.41, -1.35, .78), (1.89, -1.29, .94)), ((1.41, -.51, .78), (1.89, -.45, .94))):
        box(m, "concrete", a, b, bevel=.008, tint="#b5b0a4")
    m.quads("smooth", [[(1.41, -1.29, .88), (1.89, -1.29, .88), (1.89, -.51, .88), (1.41, -.51, .88)]], tint="#8fa5a6")
    for y in (-1.25, -.58):
        box(m, "cinder", (1.4, y, LOW), (1.9, y + .14, .72), bevel=.004)
    tube(m, "zinc", [(2.02, -.9, 1.1), (1.98, -.9, 1.3), (1.86, -.9, 1.34), (1.74, -.9, 1.3), (1.72, -.9, 1.22)], .013, 6), rod(m, "gloss", (1.93, -.93, 1.37), (1.93, -.87, 1.37), .012, 5, tint="red")
    for k, paint in enumerate(("white", "#8fb6c9", "white")):
        with m.at(1.66, -.66 - .05 * k, .9, tip=70):
            lathe(m, "gloss", [(0, 0), (.08, .0), (.125, .02), (.12, .024), (0, .01)], seg=10, limit=40, tint=paint)
    for x, y, h in ((1.58, -.12, .62), (1.66, .32, .5)):
        bits.sack(m, x, y, 0, .44, h, "#3a3632" if y < 0 else "#6a6258", spill=bits.SOOT if y > 0 else None, turn=m.rnd(0, 90))
    with m.along((2.1, -1.4), (2.1, .42)):
        bits.words(m, "HOY FRIEGA 2B", .92, .78, 1.45, .2, "#b3372c", "marker", -.006, "wallpaint", -1)


def _supper(m):
    """What came out of the third pan, on an enamel plate at the free end of the long table, and the sauce for it."""
    lathe(m, "gloss", [(.09, 0), (.15, .018), (.143, .021), (.09, .007), (0, .007)], -.84, .8, .731, 10, limit=45, tint="#8fb6c9")
    for x, y, z in ((-.89, .77, .738), (-.8, .78, .738), (-.85, .87, .738), (-.85, .8, .757)):
        lathe(m, "smooth", [(.05, 0), (.038, .02), (0, .026)], x, y, z, 6, limit=80, tint="#c98a3a", vary=.12)
    goods.bottle(m, -.6, .94, .731, .19, .027, "#8a2a18", "green", "clean")


def sundays(m):
    """Half an oil drum, a pot on three irons, and friends. Nobody here has bought a plank in years: the wall is doors, the table held cable, the bench is out of a taxi."""
    high, low = 2.55, 2.2
    for y in (-1.55, 1.5):
        for x, z in ((-2.08, low), (2.08, high)):
            rod(m, "zinc", (x, y, LOW), (x, y, z - .02), .032, 8)
            lathe(m, "concrete", [(.14, -.1), (.13, .03), (.03, .07)], x, y, 0, 9, limit=60, tint="#a39e92")
        rod(m, "zinc", (-2.3, y, low - .05), (2.3, y, high - .01), .026, 8)
    for x in (-2.0, 0, 2.0):
        beam(m, "bare", (x, -1.85, 2.4 + .084 * x), (x, 1.8, 2.4 + .084 * x), .05, .07, bevel=0, cut=.8, tint="tan")
    mix = (("milky", "#cfe3c8", .5), ("seam", "#4f7f9a", .2), ("rust", None, .12))
    slope = [(-2.45, 1.95, 2.25), (-2.45, -1.95, 2.25), (2.45, -1.95, 2.665), (2.45, 1.95, 2.665)]
    tops.tin(m, slope, mix=mix, pitch=.16, ragged=.07, age=.5)
    tops.loads(m, slope, (("tyre", 1.9, 4.2), ("tyre", 3.1, .7), ("block", .5, 2.4)))
    _doors(m), _grill(m), _cauldron(m), _company(m)


def old_door(m, x, w, h, tint, number=None, panels=2, lean=0., glass=False):
    """A door without a house, in a wall's frame, both sides seen. 120 triangles."""
    with m.at(x, 0, 0, lean=lean):
        box(m, "gloss", (-w / 2, -.02, 0), (w / 2, .02, h), bevel=.004, cut=.5, tint=tint)
        for k in range(panels):
            z0, z1 = .12 + (h - .16) * k / panels, .02 + (h - .16) * (k + 1) / panels
            for s in (-1, 1):
                lit = glass and k == panels - 1
                box(m, "bottleglass" if lit else "gloss", (-w / 2 + .12, s * .024 - .006, z0), (w / 2 - .12, s * .024 + .006, z1), bevel=0 if lit else .004, tint="#2f3b3e" if lit else shade(tint, .86))
        for s in (-1, 1):
            box(m, "brass", (w / 2 - .1, s * .04 - .02, .98), (w / 2 - .05, s * .04 + .02, 1.03), bevel=.008, tint="gold")
        if number:
            bits.words(m, number, 0, h - .1, .2, .11, "cream", "slab", -.0235)
        _door_wear(m, w, h)


def _door_wear(m, w, h):
    """Paint gone from both sides, more from the back, and the hinges that were never taken off."""
    for turn, high in ((0, .6), (180, .85)):
        with m.at(turn=turn):
            patches(m, "chips", -w / 2 + .01, w / 2 - .01, .01, h * high, .5, -.021, low=.9)
    for z in (.3, h - .3):
        box(m, "iron", (w / 2 - .01, .012, z - .05), (w / 2 + .012, .032, z + .05), bevel=0, tint="charcoal")


def _doors(m):
    """Three doors and a shutter nailed to two rails against the wind. Each belonged to somebody."""
    with m.along((1.3, -1.6), (-2.0, -1.6)):
        for z in (.35, 1.75):
            beam(m, "bare", (0, .05, z), (3.3, .05, z), .05, .08, up=(0, 1, 0), bevel=0, cut=.8, tint="tan")
        old_door(m, .43, .84, 1.98, "#b8452f", "17", 3), old_door(m, 1.31, .86, 2.05, "#4f8f86", None, 2, .8, True), old_door(m, 2.16, .8, 1.93, "#d9b24a", "4", 4, -.7)
        box(m, "gloss", (2.6, -.02, .3), (3.28, .02, 1.9), bevel=.004, cut=.5, tint="#3f5f94")
        for z in np.arange(.42, 1.8, .085):
            beam(m, "gloss", (2.68, -.028, z), (3.2, -.028, z), .016, .07, up=(0, -.55, 1), bevel=0, tint="#4a6ca3")
        stain(m, "soot", .55, 1.97, .9, .9, .85, -.032)
    with m.along((-2.0, -1.62), (1.3, -1.62)):                            # their backs, to the yard: who lived behind them, and a horseshoe
        bits.words(m, "SE VENDE HIELO", 1.14, .98, .62, .1, "navy", "stencil", -.0265, "wallpaint", fade=.8), bits.words(m, "no toque", 2.9, 1.28, .5, .11, "cream", "marker", -.0265, turn=4)
        band(m, "splash", .72, 3.25, .02, .42, .8, -.027)
        patches(m, "chips", .04, .68, .32, 1.86, .6, -.0205, low=.6)
        beam(m, "gloss", (.1, -.03, .42), (.62, -.03, 1.5), .07, .02, up=(0, -1, 0), bevel=0, tint="#3f5f94")


def _half_drum(m, long=.44):
    """An oil drum cut along its length, open at the top, rust outside and soot inside."""
    t = np.linspace(-math.pi, 0, 9)
    half = lambda r, x: np.stack([0 * t + x, r * np.cos(t), r * np.sin(t)], -1)
    for r, x, stuff, tint, way in ((.3, long, "rust", "#a89080", 1), (.29, long - .005, "foam", "#1d1917", -1)):
        m.grid(stuff, np.stack([half(r, -x), half(r, x)])[:, ::way], tint=tint)
        for s in (-1, 1):
            m.put(stuff, np.concatenate([half(r, s * x), [(s * x, 0, 0)]]), [(9, k, k + 1)[::s * way] for k in range(8)], np.repeat([[float(s * way), 0, 0]], 10, 0), tint=tint)


    for s in (-1, 1):                                                   # the cut edge, turned over so that nobody is cut by it
        box(m, "rust", (-long - .004, s * .295 - .008, -.006), (long + .004, s * .295 + .008, .003), bevel=0, tint="#8a7468"), box(m, "rust", (s * (long - .002) - .007, -.287, -.006), (s * (long - .002) + .007, .287, .003), bevel=0, tint="#8a7468")


def _grill(m):
    """The drum: one half is the fire, the other its lid, thrown back."""
    with m.at(.95, -1.0, .86):
        _half_drum(m)
        with m.at(0, -.3, .02, tip=-112), m.at(0, .3, 0, tip=180):
            _half_drum(m)
        for x in (-.36, .36):
            for s in (-1, 1):
                beam(m, "iron", (x, s * .2, -.2), (x * 1.06, s * .3, -1.15), .035, .012, bevel=0, tint="charcoal")
            beam(m, "iron", (x * 1.05, -.27, -.62), (x * 1.05, .27, -.62), .03, .012, bevel=0, tint="charcoal")
        m.quads("grating", [[(-.43, -.285, .005), (.43, -.285, .005), (.43, .285, .005), (-.43, .285, .005)]], [(0, 0), (.86, 0), (.86, .57), (0, .57)])
        embers(m, 0, 0, -.1, .8, .42, 16, .6)
        rod(m, "varnish", (.3, .34, .0), (-.3, .34, .0), .012, 5)
        for k, (x, y) in enumerate(((-.3, -.12), (-.1, -.14), (-.28, .1), (-.06, .1))):
            goods.chicken(m, x, y, .008, 40 * k)
        m.place(goods.fishkit(m, "snapper"), [(.22, -.08, .005, 86, .9), (.33, .02, .005, 95, .85)], vary=.1)
    box(m, "ply", (.5, -1.25, .2), (1.42, -.78, .225), bevel=0, tint="tan")
    bits.sack(m, .75, -1.02, .22, .34, .3, "#3a3632", spill=bits.SOOT), bits.sack(m, 1.15, -1.0, .0, .4, .52, "#3a3632")
    goods.strung_fish(m, (1.7, -1.5, 2.28), (1.72, .6, 2.28), 8)


def _cauldron(m):
    """The big pot of the sancocho on three stones, and the wood."""
    x, y = -1.05, -.85
    for k in range(3):
        a = k * 2.094 + .5
        with m.at(x + .3 * math.cos(a), y + .3 * math.sin(a), 0, turn=m.rnd(0, 90)):
            box(m, "stone", (-.12, -.1, -.1), (.12, .1, .24), bevel=.05, hide="b", tint="#7d766c")
    bits.pot(m, x, y, .24, .36, .4, soot=.97, full="#b8742f", seg=14)
    for k in range(7):
        a, far = k * 2.4, .1 * math.sqrt(k)
        box(m, "smooth", (x + far * math.cos(a) - .035, y + far * math.sin(a) - .025, .535), (x + far * math.cos(a) + .035, y + far * math.sin(a) + .025, .565), bevel=.008, hide="b", tint=("#e0b84a", "#f0e6c8", "#d98a3a")[k % 3])
    rod(m, "varnish", (x + .1, y + .05, .5), (x + .36, y + .22, 1.15), .016, 5, tint="sand")
    embers(m, x, y, .0, .5, .5, 12, .6)
    for k in range(3):
        logs(m, x + .26 * math.cos(1. + 2.094 * k), y + .26 * math.sin(1. + 2.094 * k), 0, math.degrees(1. + 2.094 * k), 2, .55, .04)
    stain(m, "soot", x, y - .1, 1.7, 1.6, .7, .005, flat=True)
    for k in range(9):
        with m.at(-1.82, -1.3 + .07 * (k % 4) + .03 * (k // 4), .05 + .085 * (k // 4), turn=90 + m.rnd(-9, 9)):
            rod(m, "bare", (-.3, 0, 0), (.3, 0, 0), .042, 6, tint=m.pick(("tan", "sand", "#8f7355")), vary=.1)


def _taxi_seat(m, x, y):
    """The back seat of a taxi on four blocks, looking in at the table."""
    with m.at(x, y, 0, turn=180):
        for s in (-1, 1):
            box(m, "cinder", (s * .42 - .1, -.18, -.06), (s * .42 + .1, .22, .17), bevel=.004)
        box(m, "gloss", (-.64, -.22, .17), (.64, .26, .38), bevel=.05, tint="#7a2f28")
        with m.at(0, -.2, .3, tip=12):
            box(m, "gloss", (-.64, -.09, 0), (.64, .07, .46), bevel=.05, tint="#7a2f28")
        for a in (-.32, 0, .32):
            box(m, "gloss", (a - .006, -.2, .378), (a + .006, .24, .384), bevel=0, tint="#e0cfa8")


def _company(m):
    """Cards on the cable drum, the seat from a taxi, crates to sit on, a water drum and a board that says when."""
    reel(m, .15, .72, 0, .56, .7, lying=True, cable=None, tint="tan", plain=True)
    for k in range(7):
        with m.at(.15 + m.rnd(-.3, .3), .72 + m.rnd(-.28, .28), .703 + .0015 * k, turn=m.rnd(0, 180)):
            m.quads("smooth", [[(-.03, -.045, 0), (.03, -.045, 0), (.03, .045, 0), (-.03, .045, 0)]], tint=("clean", "#b3372c")[k % 3 == 0])
    for x, y in ((-.18, .55), (.45, .95), (.3, .42)):
        goods.bottle(m, x, y, .7, .23, .031, label=("cream", "yellow")[x > 0])
    _taxi_seat(m, .1, 1.52)
    for x, y, t, c in ((-.85, .78, 80, "#c8443a"), (-.85, .78, 80, None), (1.05, .5, 100, "#e0b040"), (1.05, .5, 100, None)):
        goods.crate(m, x, y, 0 if c else .255, t + 6 * (c is None), c or "#c8443a", c is None and x < 0)
    drum(m, -1.72, 1.2, 0, "#5f7f76", fill="water", plain=True, rusty=.8), bits.basin(m, -1.5, .72, 0, .2, .1, "#3f7fb5", tip=0)
    with m.along((2.14, 1.44), (1.34, 1.62)), m.at(.4, 0, .0):
        bits.placard(m, 0, .46, .62, .78, (("DOMINGO", .12, "#b3372c", "slab"), ("pollo 5", .12, "navy", "marker"), ("pescado 6", .12, "navy", "marker"), ("fiao: no", .1, "#b3372c", "hand")), lean=3)
        for s in (-.2, .2):
            beam(m, "bare", (s, .03, LOW * .3), (s, .03, .7), .035, .025, bevel=0, tint="tan")
    tops.bulb(m, .2, .1, 2.39, .4, "#ffd9a0", (2.05, -1.5, 2.5))

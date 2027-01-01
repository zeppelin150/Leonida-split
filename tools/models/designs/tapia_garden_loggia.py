"""The sunset pavilion of Hacienda Tapia: arches on twisted columns under a hipped roof of old tiles, down by the beach, open to the west where the sun goes into the sea."""
import numpy as np

from parts import cloth, gardens, jars, lamps, mouldings, orders, plants, resort, roofs, roofs_more, wear
from parts.household_more import sandals, telescope
from parts.kitchen import candles
from shop.order import model
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, plate

from .hacienda_party import glasses, wine
from .hacienda_plan import BLUE, EAVE, FAR, GOLD, IRON, NEAR, PALE, PLASTER

X, Y, FLOOR, TOP = 5., 2.5, .1, 4.                           # half the pavilion, its floor and where its walls end
DEEP, OVER, RIDGE = .4, .6, 5.4                              # how thick the walls are, how far the roof stands out, how high it goes


@model("cayo_hacienda_loggia_01", dirt=.9)
def loggia(m, n):
    base(m)
    arches(m)
    collars(m)
    roof(m)
    ceiling(m)
    furnish(m)
    curtains(m)


def rect(m, stuff, x0, y0, x1, y1, z, **look):
    floor(m, stuff, oblong(x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2), z, **look)


def base(m):
    """A floor of clay tiles in a border of stone, on a plinth, with broad steps down to the sand in front and two to the path behind."""
    ring = oblong(2 * X + .6, 2 * Y + .6)
    mouldings.moulding(m, ring, [(0, 0), (0, .8), (.55, .86, "round"), (.8, .93), (0, 1)], -1., 1. + FLOOR, .05, closed=True, tint=PALE, joint=.9)
    i, j = X - .62, Y - .62
    rect(m, "saltillo", -i, -j, i, j, FLOOR)
    for x0, y0, x1, y1 in ((-X - .3, -Y - .3, X + .3, -j), (-X - .3, j, X + .3, Y + .3), (-X - .3, -j, -i, j), (i, -j, X + .3, j)):
        rect(m, "stone", x0, y0, x1, y1, FLOOR, tint=PALE, cut=1.1)
    for (x0, y0), (x1, y1) in zip([(-i, -j), (i, -j), (i, j), (-i, j)], [(i, -j), (i, j), (-i, j), (-i, -j)]):        # a row of painted tiles between the two
        with m.along((x0, y0), (x1, y1)):
            long = abs(x1 - x0) + abs(y1 - y0)
            m.quads("azulejoband", [[(0, 0, FLOOR + .004), (long, 0, FLOOR + .004), (long - .15, .15, FLOOR + .004), (.15, .15, FLOOR + .004)]], uv=[(0, 0), (long, 0), (long - .15, .15), (.15, .15)])
    flight(m, Y + .3, 1, 4.6, 6), flight(m, -Y - .3, -1, 3., 3)
    for x, y in ((-2.6, 3.06), (2.6, 3.06), (-1.8, -3.06), (1.8, -3.06)):                       # a block at each side of them, with a tree on it
        mouldings.moulding(m, oblong(.58, .5, x, y), [(0, 0), (0, .8), (.55, .86, "round"), (.8, .93), (0, 1)], -1., 1. + FLOOR + .03, .035, closed=True, tint=PALE, joint=0)
        rect(m, "stone", x - .29, y - .25, x + .29, y + .25, FLOOR + .03, tint=PALE)


def flight(m, y, s, w, count, rise=.17, going=.34):
    """Steps of solid stone down from y, their fronts set with painted tiles."""
    for k in range(1, count + 1):
        z, far = FLOOR - rise * k, going * k
        a, b = sorted((y - s * .02, y + s * far))
        box(m, "stone", (-w / 2 - .0 * k, a, z - rise), (w / 2, b, z), bevel=.02, hide="bk" if s > 0 else "bf", tint=PALE, vary=.05, cut=1.)
    for k in range(count):
        z, far = FLOOR - rise * k, going * k
        ends = ((w / 2 - .06, y + s * (far + .004)), (-w / 2 + .06, y + s * (far + .004)))
        if k:
            with m.along(*(ends if s > 0 else ends[::-1])):
                m.quads("azulejoband", [[(0, 0, z - rise + .012), (w - .12, 0, z - rise + .012), (w - .12, 0, z - .03), (0, 0, z - .03)]], uv=[(0, .02), (w - .12, .02), (w - .12, .15), (0, .15)])


def arches(m):
    """Three arches to the sea and three to the garden, one at each end."""
    look = dict(spring=2.1, pier=.6, deep=DEEP, on="twisted", wall="stucco", tint=PLASTER, stone="stone")
    x, y, i = X + DEEP / 2, Y + DEEP / 2, Y - DEEP / 2
    for a, b, bays in (((x, y), (-x, y), 3), ((-x, i), (-x, -i), 1), ((-x, -y), (x, -y), 3), ((x, -i), (x, i), 1)):        # the ends stand between the long sides
        wide = abs(b[0] - a[0]) + abs(b[1] - a[1])
        with m.along(a, b, FLOOR):
            orders.arcade(m, wide, TOP - FLOOR, bays, rise=1.42, **look)
            medallions(m, wide, bays)


def collars(m):
    """A stone ring where each twisted shaft meets its foot, over the seam that opens there."""
    for x in (-1, 1):
        for y in (-Y, Y):
            lathe(m, "stone", [(.05, -.03), (.16, -.03), (.185, -.015), (.185, .015), (.16, .03), (.05, .03)], x * (2 * X + DEEP) / 6, y, FLOOR + .158, 14, limit=40, tint=PALE)


def medallions(m, wide, bays):
    """Round blue tiles with a gilded rose between the heads of the arches, and what the rain has drawn on the plaster."""
    step = wide / bays
    for k in range(bays + 1):
        x = np.clip(k * step, .3, wide - .3)
        if 0 < k < bays:
            with m.at(x, 0, 3.12, tip=90):
                lathe(m, "gloss", [(.2, 0), (.2, .02), (.175, .032), (0, .034)], seg=18, limit=40, tint=BLUE)
            mouldings.carved(m, "rose", x, 3.12, .3, y=-.036, bulge=.02, tint=GOLD)
    wear.band(m, "drip", .05, wide - .05, TOP - FLOOR - .12, .7, .32, -.006, holes=[h for k in range(bays) for h in wear.arch(step * (k + .5), 0, step - .5, 3.5)])


def roof(m):
    """Barrel tiles on four slopes, rafters showing under the eaves, an urn of glazed clay on each end of the ridge."""
    x, y, low = X + DEEP / 2 + OVER, Y + DEEP / 2 + OVER, TOP - .02
    ridge = x - y
    foot = [(x, y, low), (-x, y, low), (-x, -y, low), (x, -y, low)]
    a, b = (-ridge, 0, RIDGE - .1), (ridge, 0, RIDGE - .1)
    planes = [[foot[0], foot[1], a, b], [foot[1], foot[2], a], [foot[2], foot[3], b, a], [foot[3], foot[0], b]]
    ways = [roofs.normal(p) for p in planes]
    for k, p in enumerate(planes):
        style = FAR if k == 2 else NEAR                                                # the one over the garden path is seen from farther below
        style.lay(m, p)
        roofs.fascia(m, p[0], p[1], .1, tint=EAVE, **style.edge)
    for k, top in enumerate((b, a, a, b)):
        roofs.cap(m, "claytile", foot[k], top, ways[k - 1], ways[k])
    roofs.cap(m, "claytile", a, b, ways[0], ways[2])
    for p in (a, b):
        with m.at(p[0], 0, 0):
            roofs_more.finial(m, p[2], "urn", size=1., stuff="gloss", tint=BLUE)
    k = (RIDGE - .1 - low) / y
    for s in (-1, 1):
        for u in np.linspace(-x + .35, x - .35, 15):
            cut = max(0., abs(u) - (x - OVER - .3))
            beam(m, "varnish", (u, s * (y - .05), low - .09), (u, s * (y - OVER - .1), low - .09 + k * (OVER + .05)), .08, .13, bevel=.006, hide="t", tint=EAVE)
        for u in np.linspace(-y + .35, y - .35, 7):
            beam(m, "varnish", (s * (x - .05), u, low - .09), (s * (x - OVER - .1), u, low - .09 + k * (OVER + .05)), .08, .13, bevel=.006, hide="t", tint=EAVE)


def ceiling(m):
    """Boards between dark beams."""
    i, j, z = X - DEEP / 2, Y - DEEP / 2, TOP - .05
    m.quads("bare", [[(-i, j, z), (i, j, z), (i, -j, z), (-i, -j, z)]], tint="#e6c79a")
    for x in np.linspace(-i + .55, i - .55, 9):
        beam(m, "bare", (x, -j, z - .09), (x, j, z - .09), .13, .18, bevel=.01, hide="t", tint="#a87e54")


# what is in it -------------------------------------------------------------------------------------------------------

def furnish(m):
    """Three tiled benches that look out to sea, a low tiled table, lanterns, a telescope, a bottle and what was left beside it."""
    for k, x in enumerate((-3.33, 0, 3.33)):
        with m.at(x, -1.3, FLOOR):
            bench(m, k)
    table(m)
    for x, drop in ((-3.33, .62), (0, .5), (3.33, .62)):
        lamps.spanish_lantern(m, x, 0, TOP - .22, drop, 1.05, plain=x != 0, tint=IRON)
    with m.at(3.9, 1.35, FLOOR):
        telescope(m, turn=-14, aim=6)
    greenery(m)


def bench(m, k, w=1.1, d=.5):
    """A bench of masonry, tiles on its front and its curved back, a stone seat and cushions in the house's colours."""
    mouldings.moulding(m, oblong(2 * w, 2 * d), [(0, 0), (.9, 0), (.9, .7), (0, 1)], 0, .09, .03, closed=True, tint=PALE, joint=0)
    box(m, "stucco", (-w, -d, .08), (w, d, .4), bevel=0, hide="tb", tint=PLASTER)
    for a, b in (((w, d), (-w, d)), ((w, -d), (w, d)), ((-w, d), (-w, -d))):
        with m.along(a, b):
            long = abs(a[0] - b[0]) + abs(a[1] - b[1])
            m.quads("azulejoband", [[(.06, -.006, .15), (long - .06, -.006, .15), (long - .06, -.006, .345), (.06, -.006, .345)]], uv=[(0, .005), (long - .12, .005), (long - .12, .2), (0, .2)])
    box(m, "stone", (-w - .03, -d + .2, .4), (w + .03, d + .04, .46), bevel=.018, hide="", tint=PALE, cut=.8)
    t = np.linspace(-1, 1, 15)
    top = .78 + .17 * np.cos(t * np.pi / 2) ** .8
    back = [(-w, .402), (w, .402), *np.column_stack([t[::-1] * w, top[::-1]])]
    with m.at(0, -d, 0):
        plate(m, "stucco", back, .24, y=0, tint=PLASTER)
    inner = [(-w + .09, .47), (w - .09, .47), *np.column_stack([t[::-1] * (w - .09), top[::-1] - .08])]
    with m.at(0, -d + .245, 0, turn=180):
        plate(m, "azulejo", inner, .012, y=-.012, back=False)
    with m.at(0, -d - .005, 0):
        plate(m, "azulejo", inner, .012, y=-.01, back=False)
    for s in (-1, 1):
        cloth.cushion(m, s * (w / 2 - .02), .12, .455, w - .07, 2 * d - .3, .17, tint="#fff8ea", soft=.24, pinch=.01)
    for x, tint, what, turn in (((-.78, "#1f4f9c", "plain", 12), (-.38, "#d9a441", "plain", -8), (.75, "#b8402f", "plain", -14)), ((-.8, "#b8402f", "plain", 8), (.45, "#efe6d2", "plain", 15), (.82, "#1f4f9c", "plain", -10)), ((-.7, "#d9a441", "plain", 16), (.7, "#b8402f", "plain", -6), (.3, "#1f4f9c", "plain", 30)))[k]:
        cloth.cushion(m, x, -.14 + m.rnd(0, .06), .62, .44, .44, .15, what, tint, turn=turn, tip=66)


def table(m):
    """A low table with a tiled top: wine, candles, a bowl of limes."""
    with m.at(0, .5, FLOOR):
        box(m, "azulejo", (-.62, -.32, .37), (.62, .32, .4), bevel=0, hide="bflrk")
        for a, b in (((-.7, -.4, .34), (.7, -.32, .415)), ((-.7, .32, .34), (.7, .4, .415)), ((-.7, -.32, .34), (-.62, .32, .415)), ((.62, -.32, .34), (.7, .32, .415))):
            box(m, "varnish", a, b, bevel=.01, tint=EAVE)
        for x in (-.6, .6):
            for y in (-.3, .3):
                with m.at(x, y):
                    lathe(m, "varnish", [(.03, 0), (.045, .03), (.03, .06), (.05, .15), (.035, .22), (.05, .3), (.05, .35)], seg=8, limit=50, tint=EAVE)
        resort.wine_cooler(m, -.3, .05, .4, 20, glasses=0), glasses(m, [(.1, -.16), (-.02, .17), (.27, -.2)], .4)
        resort.fruit_bowl(m, .42, .08, .4, "lime", 7, .15)
        wine(m, .17, .1, .4)
        candles(m, [(-.53, -.22, .4), (.02, -.02, .4), (.55, -.24, .4)], ("cream", "royal"))


def curtains(m):
    """White linen on iron poles in the arches to the sea and at the ends, tied back; the breeze has got one loose."""
    for k in (-1, 0, 1):
        with m.at(k * (2 * X + DEEP) / 3, Y - .28, FLOOR, turn=180):
            pair(m, 1.38, k > 0)
    for s in (-1, 1):
        with m.at(s * (X - .28), 0, FLOOR, turn=90 * s):
            pair(m, 1.9)


def pair(m, half, loose=False):
    """Two curtains on a pole that reaches half to either side; loose lets the left one blow."""
    pole(m, half)
    for s in (-1, 1):
        free = loose and s < 0
        with m.at(s * (half - .28), 0, 0):
            cloth.drape(m, .8 if free else .52, 2.98, 1.35, tied=0 if free else .42, side=s, tint="#f4efe2", cord=GOLD, blow=.5 if free else .04, plain=True)


def pole(m, half):
    """An iron pole with a ball on each end, on two hooks."""
    beam(m, "iron", (-half, 0, 3.), (half, 0, 3.), .026, .026, tint=IRON)
    for s in (-1, 1):
        lathe(m, "brass", [(0, -.035), (.03, -.02), (.035, 0), (.03, .02), (0, .035)], s * half, 0, 3., 8, limit=60, tint=GOLD)
        beam(m, "iron", (s * (half - .1), -.1, 3.), (s * (half - .1), 0, 3.), .02, .02, tint=IRON)


def greenery(m):
    """Lemon and orange trees beside the steps, two pots in the corners, and bougainvillea up one of them."""
    for x, y, kind in ((-2.6, 3.06, "lemon"), (2.6, 3.06, "lemon"), (-1.8, -3.06, "orange"), (1.8, -3.06, "orange")):
        jars.jar(m, x, y, FLOOR + .025, r=.24, high=.5, tint="#b9683f", glaze=BLUE, plain=y < 0)
        jars.citrus(m, x, y, FLOOR + .43, 0, kind, 1.15, .72, pot=None, plain=True)
    for x, y, plant, wide, high in ((-4.35, 1.75, "agave", .46, .42), (-4.3, -1.7, "monstera", .5, .5)):
        with m.at(x, y, FLOOR, turn=m.rnd(0, 360)):
            gardens.potted(m, plant, "glazed", wide, high, "royal")
    corner = [(5.34, -2.9, -1.), (5.42, -2.86, 1.2), (5.36, -2.9, 2.7), (5.05, -3.05, 3.55), (3.9, -3.1, 3.72), (2.5, -3.06, 3.5)]
    plants.bougainvillea(m, corner, thick=.3, hang=.9)
    sandals(m, .9, 2.62, FLOOR, 160, tint="coral", n=1)
    cloth.dropped(m, 3.5, -1.15, .6, .5, .9, tint="#f4efe2", stripes="ends", second="#1f4f9c", crumpled=.25, turn=12)

"""Strip 03, from before the road was paved: four wooden shops shoulder to shoulder, each with a false front and a paint of its own, one tin porch over all of them.
On the bait shop stands a float taller than a man, striped, which skippers use as a mark."""
from types import SimpleNamespace

import numpy as np

from parts import beach, furniture_light, gardens, household, props, roofs, rooftop, signs, signs_more, street, trades, walls, wear, wheels
from parts.fittings import bulkhead
from parts.porch import bracket, column, deck
from shop.order import model
from shop.solids import beam, box, lathe, rod

from .services_bits import ball, ground_strip
from .services_strip import BAY, EDGE, HALF, SHOPS, TALL, WALK, WALL, WIDE, along_back, along_front, back_wall, fronts, sides

REAR, CREST, FOOT, LIFT = 3.3, 4.35, .12, .115          # the walls at the back and behind the false fronts; where the boards begin and how high each is
LOOK = SimpleNamespace(back="#cfd8cf", age=.75, ink="#3f6f78", doors=("#d98a7a", "#3f7f8a", "#c9a23a", "#5d8f8a"), names=("HOOKED", "THE SCOOP", "SPOKES", "SECOND TIDE"))
# the paint of each front, its trim, the field and the letters of its board, its name, the small line, how the name is written, and the shape of its top from the left foot round
SHAPES = dict(square=((0, 4.78), (1, 4.78)), gable=((0, 4.3), (.5, 5.45), (1, 4.3)), steps=((0, 4.3), (.2, 4.3), (.2, 4.75), (.36, 4.75), (.36, 5.15), (.64, 5.15), (.64, 4.75), (.8, 4.75), (.8, 4.3), (1, 4.3)),
              round=((0, 4.25), (.12, 4.25)) + tuple((.5 - .38 * np.cos(a), 4.25 + .98 * np.sin(a)) for a in np.linspace(.0, np.pi, 11)) + ((.88, 4.25), (1, 4.25)))
SHOPS_ = (("#4f97a0", "#f2ead6", "#c63a2c", "#fbf3df", "HOOKED", "bait, tackle, ice, advice", "heavy", "square"), ("#f0b7b4", "#fff6e6", "#fff6e6", "#c2407a", "THE SCOOP", "ice cream", "script", "round"),
          ("#ecc55a", "#2f5d68", "#2f5d68", "#f7e7b0", "SPOKES", "bicycles by the hour", "slab", "steps"), ("#9cc7a4", "#c9573f", "#f3ead2", "#2c6a63", "SECOND TIDE", "what the last tenants left", "marker", "gable"))


@model("cayo_strip_shops_{:02d}", (3,), dirt=1.15)
def conch(m, n):
    """Bait and tackle, ice cream, bicycles, and a shop that sells what others have left behind."""
    with along_front(m):
        for k, x in enumerate(SHOPS):
            with m.at(x, 0, 0):
                false_front(m, *SHOPS_[k])
        fronts(m, (dict(room="dive", goods=("jar", "book", "carton"), trim="#f2ead6", riser=.7, base="panel", tint="#35707a"), dict(room="icecream", trim="#fff6e6", riser=.5, base="tiles", tint="#f0b7b4"),
                   dict(room="workshop", trim="#2f5d68", riser=.45, base="panel", tint="#2f5d68"), dict(room="shop", goods=("tee", "hat", "record"), trim="#c9573f", riser=.4, base="panel", tint="#9cc7a4")))
    with along_back(m):
        back_wall(m, LOOK, REAR, ("boxes", "wash", "coolers", "kitchen"), walls.siding, turned=(1, 0, 1, 0))
    for side in sides(m):
        end_wall(m, side)
    tin(m)
    porch_roof(m)
    walk(m)
    with m.at(9.375, 5.1, 4.78):
        float_(m)
    with m.at(.55, 7.05, 3.28):
        cone(m)
    life(m)
    for x in (-BAY, 0, BAY):          # a batten behind the gap between two fronts
        box(m, "bare", (x - .07, WALL - .05, WALK), (x + .07, WALL - .012, 4.1), 0, hide="kb", cut=2., tint="#6a6258")


def false_front(m, paint, trim, field, ink, name, small, font, shape):
    """Boards up to a top that promises more house than there is, with a name as wide as they allow."""
    half, gap = BAY / 2 - .01, WIDE / 2 + .004
    top = [(half * (2 * u - 1), z) for u, z in SHAPES[shape]]
    walls.siding(m, [(-half, FOOT), (half, FOOT), *top[::-1]], [(-gap, WALK - .01, gap, WALK + TALL + .004)], paint, LIFT, age=.45, spots=3)
    m.quads("concrete", [[(-BAY / 2, 0, -.4), (BAY / 2, 0, -.4), (BAY / 2, 0, FOOT), (-BAY / 2, 0, FOOT)]], tint="#a8a296")
    with m.at(0, -.022, 0):
        walls.reveals(m, [(-gap, WALK, gap, WALK + TALL + .004)], .165, "gloss", trim)
    for s in (-1, 1):
        box(m, "gloss", (s * (half - .06) - .06, -.045, WALK), (s * (half - .06) + .06, .0, top[0][1]), .006, hide="fb", cut=2., tint=trim)
        box(m, "bare", (s * half - .012, .0, 3.3), (s * half + .012, .098, top[0][1] + .01), 0, hide="b", tint="#8d8272")          # the edge of the false front, where it stands above its neighbour
        box(m, "gloss", (s * (gap + .057) - .053, -.05, WALK), (s * (gap + .057) + .053, .0, WALK + TALL + .11), .006, hide="fb", cut=2., tint=trim)
    box(m, "gloss", (-gap, -.048, WALK + TALL + .008), (gap, .0, WALK + TALL + .11), .006, hide="f", cut=2., tint=trim)
    for (a, za), (b, zb) in zip(top, top[1:]):
        if abs(a - b) + abs(za - zb) > .02:
            beam(m, "gloss", (a, .06, za + .02), (b, .06, zb + .02), .34, .07, up=(0, 0, 1) if abs(a - b) > .02 else (1, 0, 0), bevel=.008, tint=trim)
    m.quads("bare", [[(a, .1, za), (b, .1, zb), (b, .1, 3.6), (a, .1, 3.6)] for (a, za), (b, zb) in zip(top, top[1:]) if b - a > .01], tint="#a79c8a")          # bare boards behind
    z, long = {"square": (4.28, 4.9), "round": (4.52, 3.7), "steps": (4.47, 3.5), "gable": (4.4, 3.5)}[shape]
    with m.at(0, -.022, z):
        signs.lettered(m, [(name, font, ink, 0, .07, long * .9, .42), (small, "script", ink, 0, -.22, long * .6, .13)], long, .68, tint=field, rim=ink, age=.3)
    wear.band(m, "streaks", -half, half, min(z for _, z in top), .7, .7, -.024)


def end_wall(m, side):
    """Boards, a boarded window, and what anglers have nailed up: the board of who caught what at one end, old buoys at the other."""
    slope = [(0, FOOT), (2 * WALL, FOOT), (2 * WALL, CREST), (0, REAR)] if side > 0 else [(0, FOOT), (2 * WALL, FOOT), (2 * WALL, REAR), (0, CREST)]
    paint, trim = (SHOPS_[0] if side > 0 else SHOPS_[3])[:2]
    walls.siding(m, slope, [], paint, LIFT, age=.7, spots=0 if side > 0 else 4)
    m.quads("concrete", [[(0, 0, -.4), (2 * WALL, 0, -.4), (2 * WALL, 0, FOOT), (0, 0, FOOT)]], tint="#a8a296")
    for x, z in ((.06, slope[3][1]), (2 * WALL - .06, slope[2][1])):
        box(m, "gloss", (x - .06, -.045, 0), (x + .06, 0, z - .02), .006, hide="fb", cut=2., tint=trim)
    x, s = (2 * WALL, 1) if side > 0 else (0, -1)          # the post in the corner that both walls are nailed to
    box(m, "gloss", (x - .05, -.046, 0), (x + .05, .06, CREST + .1), .006, hide="b", tint=trim)
    box(m, "gloss", (2 * WALL - x - .045, -.046, 0), (2 * WALL - x + .045, .06, REAR), .006, hide="b", tint=trim)
    wear.band(m, "splash", 0, 2 * WALL, .1, .8, .9, -.024), wear.band(m, "streaks", 0, 2 * WALL, REAR - .1, .9, .6, -.024)
    gardens.weeds(m, 2 * WALL, .6, plain=True)
    if side > 0:
        signs_more.painted(m, "LIVE BAIT", WALL + .4, 2.3, .9, "heavy", trim, fit=(6.4, 1.), left=.9, laps=(FOOT, LIFT))
        signs_more.chalkboard(m, (("BIGGEST THIS WEEK", "butter"), ("TARPON | 142", "chalk"), ("GROUPER | 61", "chalk"), ("BOOT | 2", "coral")), 9.5, 1.4, .8, .95, y=-.03)
        household.floats(m, 1.3, 2.9, 7, 1.2, -.03, light=True)
    else:
        signs_more.posted(m, 2.4, 1.6, 2.2, 1.2, 5, y=-.026)
        rooftop.split(m, 5.2, 1.9, drop=.7)
        bulkhead(m, 7.4, -.03, 2.5, plain=True, lights=False), furniture_light.chair(m, 8.4, -.5, 0, 168, "#c9573f", "folding")


# roofs ---------------------------------------------------------------------------------------------------------------------------

def tin(m):
    """One slope of old tin behind the false fronts, falling to the back, patched as often as it has been paid for."""
    style = roofs.Style("crimp", tint="#b9b3a4", under="white", age=.9, trim="#e6dfcd", plain=True)
    deep = 2 * WALL - .44
    with m.at(0, -.22, 0, turn=180):
        slope = roofs.shed(m, 2 * HALF, deep, REAR, CREST, style, over=.38, side=.12)
    for x, back, w, tint in ((-6.3, 3.1, 1.6, "#8a6a50"), (2.2, 5.2, 2.1, "#d9d6cc"), (8.1, 2.2, 1.3, "#6f8f94")):
        rooftop.stand(m, turned(slope), rooftop.patch, x, back, "crimp", w=w, h=1.1, tint=tint)
    for x, back in ((-9., 4.), (-2.5, 2.6), (5.4, 6.1)):
        rooftop.stand(m, turned(slope), rooftop.vent, x, back, "crimp", h=.35)
    rooftop.stand(m, turned(slope), rooftop.turbine, -4.2, 6.6, "crimp", plain=True)


def turned(slope):
    """The corners that shed gives lie in the frame it was drawn in, which was turned about."""
    first = slope if np.ndim(slope) == 2 else slope[0]
    return [(-x, -y - .22, z) for x, y, z in first]


def porch_roof(m):
    """Waved tin over the walk on sawn posts, a sheet of it blue, one milky; the brackets are the only thing anybody ever painted twice."""
    hi, lo, out = 3.52, 2.98, EDGE + .12
    cuts = (-HALF - .15, -7.4, -4.1, 1.2, 4.6, HALF + .15)
    for a, b, tint in zip(cuts, cuts[1:], ("#c4bdac", "#7fa3ad", "#b3a893", "#d8d4c6", "#b98a66")):
        roofs.cover(m, "corrugated", [(b, out - .014, lo + .003), (a, out - .014, lo + .003), (a, WALL, hi), (b, WALL, hi)], tint, plain=True)          # ends within the board before it
    xs = np.linspace(-HALF - .15, HALF + .15, 9)
    m.quads("paint", [[(b, WALL, hi - .05), (a, WALL, hi - .05), (a, out, lo - .05), (b, out, lo - .05)] for a, b in zip(xs, xs[1:])], tint="haint")
    beam(m, "gloss", (-HALF - .15, out - .01, lo), (HALF + .15, out - .01, lo), .03, .24, cut=2., tint="#f2ead6")
    beam(m, "gloss", (-HALF, EDGE - .2, lo - .05), (HALF, EDGE - .2, lo - .05), .12, .18, cut=2., tint="#f2ead6")
    for k, x in enumerate(np.linspace(-HALF + .15, HALF - .15, 5)):
        column(m, x, EDGE - .2, WALK, lo - .13, "chamfer", .15, "#f2ead6")
        box(m, "gloss", (x - .1, EDGE - .3, WALK), (x + .1, EDGE - .1, WALK + .3), .01, hide="b", tint=SHOPS_[min(k, 3)][0])
        for s in (-1, 1):
            if abs(x + s * .5) < HALF:
                bracket(m, x + s * .075, EDGE - .2, lo - .14, (s, 0), .5, "curve", SHOPS_[min(k, 3)][0], .045)
    for s in (-1, 1):
        beam(m, "gloss", (s * (HALF + .14), WALL, hi - .03), (s * (HALF + .14), out, lo - .03), .03, .16, up=(1, 0, 0), tint="#f2ead6")
        beam(m, "gloss", (s * (HALF - .1), WALL, hi - .2), (s * (HALF - .1), EDGE - .2, lo - .04), .1, .12, up=(1, 0, 0), tint="#f2ead6")


# what one sees from the bridge ------------------------------------------------------------------------------------------------------

def float_(m):
    """A fishing float of sheet iron, pear-shaped, 2.1 m with its stem, on a cradle of pipe. It leans as if something had taken the hook."""
    for x, y in ((-.5, .3), (.5, .3), (-.5, -.5), (.5, -.5)):
        rod(m, "steel", (x, y, -.4), (x * .6, y * .6, .32), .035, 6, tint="charcoal")
    with m.at(0, 0, .9, tip=6, lean=-14):
        r, tall = .62, 1.5          # a pear, as the old cork ones were, in four paints
        edge = lambda u: (max(r * float(np.sin(np.pi * u ** .82)), .05), (u - .42) * tall)
        for a, b, tint in ((0, .3, "#d9532f"), (.3, .46, "#f6f1e4"), (.46, .58, "#3f7f8a"), (.58, 1, "#e8b33b")):
            lathe(m, "gloss", [edge(u) for u in np.linspace(a, b, 2 + round((b - a) * 11))], seg=20, tint=tint)
        rod(m, "gloss", (0, 0, .54 * tall), (0, 0, .9 * tall), .045, 9, taper=.7, tint="#f6f1e4"), rod(m, "gloss", (0, 0, -.41 * tall), (0, 0, -.52 * tall), .05, 8, tint="charcoal")
        for k in range(5):
            with m.at(turn=72 * k), m.at(0, -r * .9 - .004, -r * .42, tip=-25):
                wear.stain(m, "rustrun", 0, .1, .2, .45, .7, -.02)


def cone(m):
    """Two scoops in a wafer, a yard high, that a boy from the sign school made for his examination."""
    lathe(m, "gloss", [(.02, .0), (.25, .72), (.28, .74), (.28, .8), (.2, .81)], seg=12, tint="#d79a4c")
    for k in range(6):
        with m.at(turn=60 * k):
            beam(m, "gloss", (.03, 0, .04), (.255, .08, .7), .012, .012, tint="#a86f2f"), beam(m, "gloss", (.03, 0, .04), (.255, -.08, .7), .012, .012, tint="#a86f2f")
    ball(m, "gloss", (0, 0, .97), .29, 6, 12, tint="#f08fa0"), ball(m, "gloss", (.03, 0, 1.3), .24, 6, 12, tint="#f6ead0"), ball(m, "gloss", (.05, 0, 1.56), .06, 4, 7, tint="#cf3426")
    rod(m, "steel", (0, -.0, -.25), (0, 0, .1), .03, 6, tint="charcoal")


# the walk -----------------------------------------------------------------------------------------------------------------------------

def walk(m):
    deck(m, -HALF, WALL, HALF, EDGE, WALK, "y", "dock", None, .19, .035, .008, True, False, .7)
    with m.along((HALF, EDGE - .06), (-HALF, EDGE - .06)):
        m.quads("soil", [[(a, y, -.35), (b, y, -.35), (b, y, WALK - .04), (a, y, WALK - .04)] for a, b, y in ((0, 2 * HALF, 0), (2 * HALF, 0, .0003))], tint="#6d6252")          # its back shows between the boards
    with m.at(0, -WALL - .55, 0, turn=180):
        ground_strip(m, HALF, -.55, .5, .8, .03)


def life(m):
    """Every shop has put half of itself outside."""
    with along_front(m):
        trades.freezer(m, 1.2, -.42, WALK, 180, piece="bait_ad", tint="white"), household.trap(m, 5.9, -.4, WALK, 176, light=True), household.trap(m, 5.92, -.42, WALK + .4, 184, light=True)
        for k, tint in enumerate(("#c9573f", "#2f5d68", "#9cc7a4", "#4b4f55")):
            wheels.bicycle(m, 14.1 - .42 * k, -.75, WALK, 90 + m.rnd(-4, 4), tint, rust=.15, plain=True)
        furniture_light.bench(m, 7.3, -.35, WALK, 1.25, 180, SHOPS_[1][0])
        trades.clothes_rail(m, 20.2, -.5, WALK, 180), trades.record_bins(m, 23.7, -.55, WALK, 180)
        props.prop(m, "stool_white", 11.6, -.5, WALK, light=True), street.paper_box(m, 18.7, -.3, WALK, 180, "#c9573f", "ISLAND SUN")
    beach.surfboard(m, -11.9, 5.62, WALK, 180, 2.0, "aqua", "white", "dipped", rise=80)
    for x in (-HALF + .15, 0):
        with m.at(x + .45, 7.25, WALK):
            gardens.potted(m, "geranium", "bucket", plain=True)

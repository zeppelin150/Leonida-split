"""The cottages under gables of one kind or another. Pieces they share with the others are in cottages_frame.py and cottages_roofs.py, their walls in
cottages.py."""
from parts import cloth, fittings, porch, props, rooftop, roofs, roofs_more
from parts.doors import Door
from parts.windows import Window
from shop.order import model
from shop.solids import beam, box, plate, sweep, tube

from .cottages import FLOOR, FOOT, FRONT, cooler, flight, under, wall
from .cottages_frame import boards, fence, gallery, ramp, stoop, strew
from .cottages_green import climbing, growing, tyre_bed
from .cottages_roofs import Worn, bullnose, drain, fitted, folded, nested, rafters, ridge, scales, sunburst
from .cottages_things import bicycle, cat_flap, condenser, fridge, fridge_door, fridge_tub, gas, hoop_board, measured, meter, oars, painted_board, swing, tap, tried, washer
from .cottages_yards import clothesline, conches, dinghy, midden, mural

RUST = (("rust", "#ead6c4", .3), ("rust", "#cfae98", .24), ("rust", "#b99883", .1), ("duct", "#b9a998", .07))          # the sheets that differ from the rest
RUSTY = tuple(roofs.Style("corrugated", tint="#dcc3ae", under="haint", age=.5, how=dict(pitch=.12, long=long, stuff="rust", mix=RUST)) for long in (2., 3.4))          # two lengths up either slope


@model("sol_clapboard_cottage_{:02d}", (3,), dirt=1.)
def saltbox(m, n):
    """One roof folded over everything, steep to the street and long to the back. The porch is cut out of one corner, and the front room beside it stands
    out to the edge. Two brothers who fish, with one bicycle between them."""
    half, edge, back, room = 3.5, 4.2, -3., .7                     # room: where the front room's side wall stands
    line, look = [(edge, 2.74), (1.9, 4.5), (back, 2.74)], dict(tint="#93d3c8", kind="batten")
    gold = dict(shutters="louvre", shade="yellow", pitch=.07)
    under(m, [(half, edge), (room + .38, edge), (room, FRONT), (-half, FRONT), (-half, back), (half, back)], rooms=((-half, back, half, FRONT), (room, FRONT, half, edge)), stuff="block", tint="chalk")
    wall(m, (half, edge), (room, edge), [(1.4, .7, Window(1.25, 1.3, "casement", **gold))], high=2.8, age=.7, **look)
    wall(m, (room, edge), (room, FRONT), ends=(1, 0), weeds=0, **fitted(line, edge, FRONT), **look)
    wall(m, (room, FRONT), (-half, FRONT), [(1.6, 0, Door(.92, 2.06, "panel", "yellow")), (3.2, .72, Window(.85, 1.3, **gold))], ends=(0, 1), weeds=0, high=fitted(line, FRONT, 0)["high"], age=.3, **look)
    wall(m, (-half, FRONT), (-half, back), [(1.6, .8, Window(.8, 1.2)), (4.4, .8, Window(.8, 1.2))], **fitted(line, FRONT, back), age=.9, **look)
    wall(m, (-half, back), (half, back), [(1.3, 1.1, Window(.6, .7, "jalousie")), (3., 0, Door(.82, 2., "plank", "white")), (5.2, .9, Window(1.1, 1., "slider", extra=cooler))], high=2.8, **look)
    wall(m, (half, back), (half, edge), [(1.7, .8, Window(.8, 1.25)), (5.2, .8, Window(.8, 1.25, shutters="bahama", shade="yellow", pitch=.07))], **fitted(line, back, edge), **look)
    slopes = folded(m, half, line, RUSTY, over=.3, ridge="#8d6450")
    rooftop.spread(m, slopes[0], "seam", ["patch"]), rooftop.spread(m, slopes[1], "seam", ["vent", "patch"])
    brothers(m, half, edge, room, line)
    behind(m, half, back)


def brothers(m, half, edge, room, line):
    """The porch under the slope of the roof: the net on the rail, floats on a post, and on the wall the name board of a boat that is gone."""
    post = edge - .1
    boards(m, -half, room, edge + .06, gap=(-1.5, -.3, 3.62), age=.7), flight(m, 1.16, -.9, 3.62)
    gallery(m, [(room, post), (-.22, post), (-1.58, post), (-half + .1, post), (-half + .1, FRONT)], 2.5, steps=(1,), ends=(0, 4), post="square", wide=.12, rail="plank", bracket="brace",
            size=.34, bright="yellow", pier=(.3, "block", "chalk"), skirt="lattice")
    low, high = (edge, line[0][1] + .05), (FRONT, fitted(line, FRONT, 0)["high"])
    rafters(m, room - .1, -half + .15, low, high)
    with m.along((-half + .1, post), (-half + .1, FRONT)):          # the end of the porch is boarded up under the rafters
        plate(m, "paint", [(0, 2.66), (1., 2.66), (1., high[1] - .02), (0, low[1] - .02)], .02, tint="#93d3c8")
    cloth.netting(m, (-1.74, post, FLOOR + .97), (-3.25, post, FLOOR + .97), front=.62, back=.3)
    with m.along((half, edge), (-half, edge)):
        painted_board(m, "LA PACIENCIA", 1.9, .23, 1.4, FLOOR + .3, -.03, tint="white", ink="navy", font="slab"), props.floats(m, 5.1, FLOOR + 1.45, 3, .12, y=-.02, light=True)
    with m.along((room, FRONT), (-half, FRONT)):
        fittings.bulkhead(m, 2.25, 0, FLOOR + 2.2, cage=False, age=.6)
    with m.along((room, edge), (room, FRONT)):
        fittings.letter_box(m, .55, 0, tint="yellow"), fittings.house_number(m, .55, -.02, FLOOR + 1.75, "31", .12, kind="bare", tint="navy")
    strew(m, ("boots", -.2, 3.3, -25), ("crate_plastic", -3.05, 3.4, 8), ("bucket", -2.2, 3.35, 30))
    fittings.door_mat(m, -.9, 3.4, FLOOR)


def behind(m, half, back):
    """The washing machine lives out here, the rain is caught in a drum, and the dinghy lies keel up until the wind drops."""
    stoop(m, -.5, back, wide=1.1, deep=.95, side=1)
    washer(m, -2.42, back - .4, 0, turn=180), dinghy(m, 1.75, back - 1.32, turn=184, paint="white", bottom="#b5532f")
    with m.along((-half, back), (half, back)):
        drain(m, -.3, 2 * half + .3, 2.72, .45, over=.3, butt="drum_plastic"), tap(m, 4., hose="royal"), cat_flap(m, 2.2, FLOOR + .08), gas(m, 6.35)
    with m.along((half, back), (half, 4.2)):
        meter(m, 3.4, 1.55, top=3.2), oars(m, 4.68, 3.36)
    bicycle(m, half + .22, 1.1, 0, turn=90, tint="red")
    growing(m, ("seagrape", -half - .3, -1.7, 1.5, 1.4, .6), ("wild", -half - .3, 1.9, 1., .7, .6), ("agave", half + .2, -3.5, 1., .7))


@model("sol_clapboard_cottage_{:02d}", (4,), dirt=1.)
def shotgun(m, n):
    """Two rooms one behind the other with the narrow end to the street, so that half of the lot is left for a yard. A conch diver's: he sells them at the
    fence, and keeps the best shells on the rail."""
    x0, x1, back, top, rise = -3.3, 1.1, -3., 3.2, 1.46
    mid, look, red = (x0 + x1) / 2, dict(tint="#cbe9cf", high=top + .06), dict(shutters="louvre", shade="red", pitch=.07)
    tin = Worn("crimp", "#97604f", streaks=.9, rust=.35, peel=("#a8a69d", .34), gap=.61, under="haint")
    under(m, [(x1, FRONT), (x0, FRONT), (x0, -4.24), (-1.48, -4.24), (-1.1, back), (x1, back)], rooms=((x0, back, x1, FRONT), (x0, -4.24, -1.1, back)))
    wall(m, (x1, FRONT), (x0, FRONT), [(.84, .72, Window(.62, 1.5, **red)), (2., 0, Door(.92, 2.06, "louvre", "red", transom=.3)), (3.5, .72, Window(.62, 1.5, **red))], age=.3, **look)
    wall(m, (x0, FRONT), (x0, back), [(1.2, .8, Window(.75, 1.25)), (3.2, .8, Window(.75, 1.25)), (5., .8, Window(.75, 1.25))], age=.9, **look)
    wall(m, (x0, back), (x1, back), [(3.3, .9, Window(.9, 1., "slider"))], rise=rise, gone=[(.05, .34, 2.15, 2.6)], **look)
    wall(m, (x1, back), (x1, FRONT), [(1.2, 0, Door(.82, 2., "glass", "red")), (2.9, .8, Window(.75, 1.25)), (4.8, .8, Window(.75, 1.25, shutters="bahama", shade="red", pitch=.07))], **look)
    with m.along((x1, FRONT), (x0, FRONT)):
        scales(m, [(0, top + .05), (x1 - x0, top + .05), ((x1 - x0) / 2, top + .06 + rise)], "white", holes=[(1.97, 3.53, 2.43, 3.99)])
        beam(m, "gloss", (.1, -.03, top + .02), (x1 - x0 - .1, -.03, top + .02), .2, .03, up=(0, -1, 0), tint="white"), fittings.vent(m, (x1 - x0) / 2, 0, 3.76, .46, .46)
    with m.at(mid, (FRONT + back) / 2, turn=90):
        slopes = roofs.gable(m, FRONT - back, x1 - x0, top, rise, tin, over=.3, rake=.3)
        rooftop.spread(m, slopes[0], "crimp", ["vent", "patch", "mess"]), rooftop.spread(m, slopes[1], "crimp", ["patch", "mess"])
    bath(m, x0, -1.1, back, look)
    divers_porch(m, x0, x1, mid)
    yard(m, x1, back)


def bath(m, x0, x1, y, look, low=2.3, high=2.75, back=-4.25):
    """A lean-to for the bath, put on when the water came."""
    with_out = {**look, "high": low}
    wall(m, (x0, back), (x1, back), [((x1 - x0) / 2, 1.05, Window(.6, .55, "jalousie"))], **with_out)
    wall(m, (x0, y), (x0, back), **{**look, "high": high}, end=low), wall(m, (x1, back), (x1, y), end=high, **with_out)
    with m.at((x0 + x1) / 2, (y + back) / 2, turn=180):
        roofs.shed(m, x1 - x0, y - back, low, high, roofs.Style("crimp", tint="#b9a294", under="haint", age=1.), over=.22, side=.2)


def divers_porch(m, x0, x1, mid, line=4.28):
    """Just wide enough to sit on, under a curved tin roof, with the shells he would not sell along the rail."""
    boards(m, x0, x1, line + .1, gap=(-1.5, -.3, 3.66), age=.6), flight(m, 1.18, -.9, 3.66)
    gallery(m, [(x1 - .1, FRONT), (x1 - .1, line), (-.28, line), (-1.52, line), (x0 + .1, line), (x0 + .1, FRONT)], 2.36, steps=(2,), ends=(0, 5), post="chamfer", wide=.1, rail="cross",
            bracket="scroll", bright="red", pier=(.28, "coral", None), skirt="slats")
    with m.at(mid, FRONT):
        bullnose(m, x1 - x0 + .5, line - FRONT + .28, 2.98, 2.52, "#b8503c")
    conches(m, (x0 + .2, line, FLOOR + .95), (-1.66, line, FLOOR + .95), 5), conches(m, (.3, line, FLOOR + .95), (.5, line, FLOOR + .95), 1)
    strew(m, ("chair_blue", -2.6, 3.55, 20), ("tub", .45, 3.5, 0))
    fittings.door_mat(m, -.9, 3.4, FLOOR)
    with m.along((x1, FRONT), (x0, FRONT)):
        fittings.house_number(m, 2.7, -.02, FLOOR + 1.66, "8", .13, kind="bare", tint="red"), fittings.bulkhead(m, 2.7, 0, FLOOR + 2.02, .1, cage=False, age=.7)


def yard(m, x1, back):
    """Beside the house: the fence with his board on it, the shells that are empty, the line, the kitchen steps, and the tank that the roof fills."""
    fence(m, [(3.62, 1.2), (3.62, 4.1), (x1 + .1, 4.1)], tint="white")
    with m.along((3.62, 4.1), (x1, 4.1)):
        painted_board(m, "LAMBÍ|FRESCO", 1.05, .56, 1.3, .62, -.045, tint="yellow", ink="navy", font="marker", lean=-3)
    midden(m, 1.75, 3.55, shells=3)
    stoop(m, x1, back + 1.2, out=(1, 0), wide=1.05, deep=.75, rise=.68)
    clothesline(m, (2.55, .1, 1.95), (2.55, 3.2, 1.95), (("shirt", "aloha", "royal"), ("sheet", "roses", None), ("shorts", "bluecheck", None)))
    with m.at(2.75, -3.45, 0, turn=10):
        rooftop.tank(m, "poly", r=.52, h=1.05, stand=.75, tint="#5d8ea8")
    with m.along((x1, back), (x1, FRONT)):
        drain(m, -.3, 6.35, 3.12, None, over=.3), tap(m, 2.05), meter(m, 3.85, 1.55, top=3.)
    tube(m, "steel", [(x1 + .37, back + .05, 3.), (x1 + .37, back + .05, 2.86), (2.5, -3.3, 2.1), (2.5, -3.3, 1.78)], .034, 6, tint="white")
    with m.along((-3.3, back), (x1, back)):
        gas(m, 3.95), fittings.vent(m, 2.2, 0, 3.85, .46, .46)
    growing(m, ("banana", 2.75, -.85, 1., 2.3), ("wild", -3.62, 1.7, 1.3, .9, .7), ("areca", -3.55, -1.6, .8, 1.25))


@model("sol_clapboard_cottage_{:02d}", (5,), dirt=1.)
def dormers(m, n):
    """A steep shingled roof that flattens over the porch, and two dormers in it where the children sleep. There are four of them, by the look of the porch."""
    half, line, back, mango = 3.45, [(4.3, 2.62), (FRONT, 2.98), (.1, 4.8), (-2.9, 2.98)], -2.9, "#e0892f"
    look, shut = dict(tint="#dccdec", high=3.04), dict(shutters="louvre", shade=mango, pitch=.07)
    felt = roofs.Style("shingle", tint="#fff0dc", under="white", age=.6)          # the picture is so dark that only a tint next to white makes it light
    under(m, [(half, FRONT), (-half, FRONT), (-half, back), (-.6, back), (-.6, -4.3), (half, -4.3)], rooms=((-half, back, half, FRONT), (-.6, -4.3, half, back)), stuff="block", tint="chalk")
    wall(m, (half, FRONT), (-half, FRONT), [(1.45, .72, Window(.9, 1.3, **shut)), (4.35, 0, Door(.92, 2.06, "panel", mango)), (5.95, .72, Window(.72, 1.3, **shut))], age=.35, **look)
    wall(m, (-half, FRONT), (-half, back), [(1.4, .8, Window(.8, 1.25)), (4.2, .8, Window(.8, 1.25))], rise=1.82, weeds=.15, **look)
    wall(m, (-half, back), (half, back), [(1.3, 0, Door(.82, 2., "panel", "white"))], gone=[(2.9, .34, 6.85, 2.6)], **look)
    wall(m, (half, back), (half, FRONT), [(1.5, .8, Window(.8, 1.25)), (4.5, .8, Window(.8, 1.25, extra=cooler))], rise=1.82, age=.9, weeds=.2, **look)
    slopes = folded(m, half, line, felt, over=.3)
    for x in (1.72, -1.72):
        with m.at(x, 2.35, 3.08 + .75 * .607, turn=180):
            roofs_more.dormer(m, "shed", 1.3, .9, .607, roofs.Style("shingle", tint="#fff0dc", age=.6), "#dccdec", Window(.76, .52, "slider", wide=.07))
    rooftop.spread(m, slopes[2], "shingle", ["patch", "vent", "patch"], avoid=((3.1, 1.2, .8, .8),))
    with m.at(-.4, -1.5, 3.93, turn=180):
        rooftop.aerial(m, 1.8, slope=31.3)
    kitchen(m, -.6, half, back, look)
    family(m, half, mango)
    with m.along((half, back), (half, FRONT)):
        hoop_board(m, 2.9, 2.95)
    with m.along((-half, FRONT), (-half, back)):
        mural(m, 1.25, FOOT + .03, 2.5)
    for y, paint, plant in ((2.72, "yellow", "croton"), (-1.35, "coral", "geranium"), (-2.25, "sky", "aloe")):
        tyre_bed(m, -half - .46, y, paint, plant)


def kitchen(m, x0, x1, y, look, low=2.34, high=2.84, back=-4.3):
    """The kitchen under a tin lean-to, and the yard door beside it."""
    wall(m, (x0, back), (x1, back), [(1., 1., Window(.7, .65, "jalousie")), (2.9, .85, Window(1.1, .8, "slider"))], **{**look, "high": low})
    wall(m, (x0, y), (x0, back), **{**look, "high": high}, end=low), wall(m, (x1, back), (x1, y), **{**look, "high": low}, end=high)
    with m.at((x0 + x1) / 2, (y + back) / 2, turn=180):
        slope, = roofs.shed(m, x1 - x0, y - back, low, high, Worn("crimp", "#93a69c", streaks=1., rust=.9, under="haint"), over=.2, side=.18)
        rooftop.spread(m, slope, "crimp", ["vent", "mess"])
    stoop(m, -2.15, y, wide=1.15, deep=.7, rise=.68)
    with m.along((x0, back), (x1, back)):
        tap(m, 1.95, hose=None), gas(m, .32, n=2, tall=False, tint="sky")
        box(m, "duct", (1.9, -.15, 1.8), (2.14, 0, 2.02), bevel=.01, tint="silver")          # the cowl over the stove
    with m.along((-x1, y), (x0, y)):
        drain(m, -.3, 2.7, 2.99, .3, over=.3, butt="drum_rust")


def family(m, half, bright):
    """The porch of a house with children: a swing, a ball, a set that is watched from the yard, and every rail hung with washing."""
    post = 4.2
    boards(m, -half, half, post + .14, gap=(-1.5, -.3, 3.64), age=.6), flight(m, 1.16, -.9, 3.64)
    gallery(m, [(half - .1, FRONT), (half - .1, post), (1.58, post), (-.22, post), (-1.58, post), (-half + .1, post), (-half + .1, FRONT)], 2.47, steps=(3,), ends=(0, 6), post="square", wide=.11,
            bracket="curve", size=.3, bright=bright, pier=(.3, "block", "chalk"))
    rafters(m, half - .2, -half + .2, (4.28, 2.7), (FRONT, 3.05), tint="white")
    swing(m, -2.45, 3.62, 2.84, seat=1.0, turn=8)
    strew(m, ("stool_white", 2.7, 3.55, 200), ("chair_school", .55, 3.55, 150)), strew(m, ("ball", -.5, 4.06, 0), z=.156)
    props.prop(m, "crate_chest", 1.66, 3.4, FLOOR + .006, size=.8, light=True), props.prop(m, "tv", 1.66, 3.38, FLOOR + .8 * props.top("crate_chest"), turn=12, light=True)
    fittings.door_mat(m, -.9, 3.4, FLOOR)
    cloth.towel(m, .95, post, FLOOR + .95, turn=180, tint="royal"), cloth.towel(m, 2.5, post, FLOOR + .95, turn=180, what="aloha", tint="coral", stripes=None)
    with m.along((half, FRONT), (-half, FRONT)):
        fittings.bulkhead(m, 3.55, 0, FLOOR + 2.05, cage=False, age=.6), fittings.house_number(m, 3.55, -.014, FLOOR + 1.68, "112", .1)
        measured(m, 3.1, (("NENA", FLOOR + 1.38, "magenta"), ("TITO", FLOOR + 1.17, "royal"), ("BETO", FLOOR + .9, "green")))
    growing(m, ("hibiscus", half + .4, 2.95, 1.2, 1.2, .85), ("fern", half + .34, -3.3, .8, .5))


CANDY = ("#efb3c0", "#a9d8c9", "#f0d988", "#b7d3ea")          # the paints that fridges came in
SUNNY = ("#6f9fdc", "white")
TIN = roofs.Style("corrugated", tint=None, trim="white", under="haint", age=.35, how=dict(pitch=.135, long=2.2, mix=(("duct", "#c3bfb4", .3), ("rust", None, .08))))


@model("sol_clapboard_cottage_{:02d}", (9,), dirt=1.)
def mender(m, n):
    """Two gables that cross, each with a sun coming up in it. He mends fridges: they stand on his porch, along his wall and under the sheets of tin that he
    painted with what was left in the gun."""
    x0, x1, back, top, slope, room = -3.5, 2.8, -2.3, 3.2, .574, -1.6          # room: the side wall of the front room, which stands out beside the door
    mid, deep, look, blue = (x0 + x1) / 2, FRONT - back, dict(tint="#f3f1e8", trim="royal"), dict(shutters="louvre", shade="royal", pitch=.07)
    high, rise, edge = dict(high=top + .03), slope * deep / 2, 4.3          # a little lower than usual: the hollows of the tin come down to the corner boards
    under(m, [(x1, FRONT), (room, FRONT), (room - .38, edge), (x0, edge), (x0, -3.9), (x1, -3.9)], rooms=((x0, back, x1, FRONT), (x0, FRONT, room, edge), (x0, -3.9, x1, back)), stuff="block", tint="chalk")
    wall(m, (x1, FRONT), (room, FRONT), [(1.65, .72, Window(1.25, 1.3, "casement", **blue)), (x1 + .9, 0, Door(.92, 2.06, "panel", "royal"))], ends=(1, 0), weeds=0, age=.35, **high, **look)
    wall(m, (room, FRONT), (room, edge), ends=(0, 1), weeds=0, **high, **look)
    wall(m, (room, edge), (x0, edge), [(.62, .75, Window(.7, 1.3, shutters="bahama", shade="royal", pitch=.07))], rise=slope * .95, **high, **look)
    wall(m, (x0, edge), (x0, FRONT), ends=(1, 0), weeds=0, **high, **look)
    wall(m, (x0, FRONT), (x0, back), [(1.3, .8, Window(.8, 1.25)), (3.9, .8, Window(.8, 1.25))], rise=rise, ends=(0, 0), age=.4, **high, **look)
    wall(m, (x1, back), (x1, FRONT), [(1.4, .8, Window(.8, 1.25, extra=cooler)), (4., .8, Window(.8, 1.25, **blue))], rise=rise, age=.85, **high, **look)
    wall(m, (x0, back), (x1, back), gone=[(.05, FOOT, x1 - x0 - .05, 2.8)], ends=(0, 0), weeds=0, **high, **look)          # the strip between the two roofs
    with m.at(mid, (FRONT + back) / 2):
        slopes = roofs.gable(m, x1 - x0, deep, top, rise, TIN, over=.35)
        with m.at((x0 + room) / 2 - mid, deep / 2 + .35, top + TIN.thick - .35 * slope, turn=90):
            nested(m, (room - x0) / 2 + .35, edge - FRONT, slope, TIN, .35)
        rooftop.spread(m, slopes[1], "corrugated", ["vent", "patch", "mess"])
        ridge(m, (x1 - x0) / 2 + .374, (0, top + TIN.thick + rise), *(roofs.normal(p) for p in slopes), TIN.finish, wide=.15)          # over the cap that is there
    corner_box(m, x0 - .35, FRONT + .35, top + TIN.thick - .35 * slope, slope)
    with m.along((room, edge), (x0, edge)):
        sunburst(m, 1.9, slope * .95, 0, top + .06, SUNNY, n=9), fridge_door(m, "SE|REPARAN|NEVERAS", 1.47, FLOOR + 1.45)
    with m.along((x1, back), (x1, FRONT)):
        sunburst(m, deep, rise, 0, top + .06, SUNNY)
    with m.along((x0, FRONT), (x0, back)):
        fittings.vent(m, deep / 2, 0, top + .75, .5, .5)
    catslide(m, x0, x1, back, look)
    workshop(m, room, x1, edge)
    waiting(m, x0, x1, back)


def corner_box(m, x, y, z, slope):
    """Where the front room's eave runs in under the gable of the big roof, at x, y, z: its board goes on round the corner and ends in a box, on
    which the last of its tin lies."""
    for near, far, up in ((.014, .4, -.012), (.4, .83, .016)):          # below the waves where one looks down on them, up between them where the big roof hides that
        sweep(m, "gloss", [(0, z - .194), (.37, z - .194), (.37, z + .35 * slope + up), (0, z + up * .4)], [(x - .014, y - far, 0), (x - .014, y - near, 0)], tint="white", vary=0)


def catslide(m, x0, x1, y, look, low=2.3, high=2.86, back=-3.9):
    """Kitchen and bath under one long low slope, with the kitchen door in its end."""
    wall(m, (x0, back), (x1, back), [(1.2, 1.05, Window(.6, .55, "jalousie")), (3.9, .85, Window(1.2, .8, "slider"))], high=low, **look)
    wall(m, (x0, y), (x0, back), high=high, end=low, ends=(0, 1), **look)
    wall(m, (x1, back), (x1, y), [(1.04, 0, Door(.76, 1.86, "panel", "white"))], high=low, end=high, ends=(1, 0), **look)          # as far up the slope as it will go
    with m.at((x0 + x1) / 2, (y + back) / 2, turn=180):
        slope, = roofs.shed(m, x1 - x0, y - back, low, high, roofs.Style("crimp", tint="#c9bda9", under="haint", age=.9), over=.24, side=.3)
        rooftop.spread(m, slope, "crimp", ["vent", "patch", "mess"])
    stoop(m, x1, back + 1.04, out=(1, 0), wide=1., deep=.78, rise=.68, side=1)
    with m.along((x0, back), (x1, back)):
        drain(m, -.3, x1 - x0 + .3, 2.32, .35, over=.24, foot=.56), tap(m, 2.1, hose="royal"), cat_flap(m, 5.1, FLOOR + .05), gas(m, 5.72, tint="#b9c2c4")
        condenser(m, 2.75), tried(m, 1.72, 1.6, CANDY)
    fridge_tub(m, x0 + .8, back - .36)


def workshop(m, x0, x1, edge, high=3.02, low=2.68):
    """The porch without a rail, a ramp cut into its corner for the hand truck, and overhead a sheet of every colour. No floor reaches the post beside the
    ramp, so that its pier comes up to the floor's height."""
    line, paints = edge - .05, roofs.Style("corrugated", tint="#f3f1e8", trim="royal", under="white", age=.3, how=dict(pitch=.12, long=2., stuff="seam", mix=tuple(("seam", c, .22) for c in CANDY)))
    for a, b, y in ((x0, -1.5, edge + .08), (-1.5, -.3, 3.64), (-.3, 1.62, edge + .08), (1.62, x1, 3.42)):
        porch.deck(m, a, FRONT, b, y, FLOOR, age=.9)
    flight(m, 1.18, -.9, 3.64), ramp(m, 1.73, x1 - .25, 3.42, 4.62)
    gallery(m, [(x1 - .08, FRONT), (x1 - .08, line), (1.56, line), (-.18, line), (x0, line)], 2.48, steps=(0, 1, 3), free=(2,), ends=(0, 4), bare=(1,), post="pipe", wide=.09, white="royal",
            bracket=None, pier=(.28, "block", "chalk"), skirt="slats", stuff="gloss")
    out, foot, head = x1 + .24, edge + .3, (high - low) / (edge + .3 - FRONT)
    p = [(out, foot, low), (x0, foot, low), (x0, FRONT, high), (out, FRONT, high)]
    paints.lay(m, p), roofs.fascia(m, p[0], p[1], .14, tint="royal", **paints.edge), roofs.barge(m, p[0], p[3], paints, 1, .14), roofs.barge(m, p[1], p[2], paints, -1, .14), roofs.tails(m, p[0], p[1], head, .3, tint="white")
    m.both("gloss", [[(x1 - .02, FRONT - .001, z), (out, FRONT - .001, z)] for z in (high - .12, high + .022)], tint="royal")          # its upper end, where it runs past the house
    fridge(m, .95, 3.5, FLOOR, tint=CANDY[0]), fridge(m, .2, 3.46, FLOOR, turn=-6, tint=CANDY[2])
    strew(m, ("handtruck", 2.25, 3.24, 0), ("toolbox", .12, 4.08, 30)), props.prop(m, "carton", 2.25, 3.39, FLOOR + .03, turn=90, size=.75, light=True)
    with m.along((x1, FRONT), (x0, FRONT)):
        fittings.tube_light(m, 1.65, -.1, 2.75, .9), fittings.house_number(m, x1 + .9, .038, FLOOR + 2.01, "63", .09, kind="bare", tint="white")


def waiting(m, x0, x1, back):
    """What waits along the sunny wall, the meter that turns faster than any other in the street, and what grows on the other side."""
    for y, paint, turn in ((.28, CANDY[1], -92), (-.44, "white", -88)):
        fridge(m, x1 + .36, y, 0, turn=turn, tint=paint)
    washer(m, x1 + .37, 1.35, 0, turn=-90), strew(m, ("tyre", x1 + .42, 2.35, 0), ("chair_blue", x1 + .5, 2.95, -70), z=0)
    with m.along((x1, back), (x1, FRONT)):
        meter(m, .42, 1.6, top=3.2)
    with m.along((x0, FRONT), (x0, back)), m.at(1.9):
        climbing(m, 1.35, 2.7, "pink", .45)
    growing(m, ("wild", x0 - .34, -2.6, 1.5, 1.1, .75))
    for k, paint in enumerate(("#e9e4d6", CANDY[0], CANDY[1])):          # doors that he may need one day
        with m.at(-.2 + .2 * k, -4.26 - .07 * k, .02, tip=16, turn=m.rnd(-4, 4)):
            box(m, "steel", (-.31, -.06, 0), (.31, 0, .96), bevel=.022, tint=paint)

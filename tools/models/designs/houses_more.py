"""More clapboard houses of Islas del Sol, the fifth to the eighth: one with rooms under its roof, and three with the gable to the street."""
from parts import cloth, fittings, furniture, plants, porch, props, rooftop, roofs, signs, signs_more, walls
from shop.order import model
from shop.solids import beam, box, lathe

from .cottages import cooler
from .houses_life import bicycle, cabinet, conga, fan, garden, gas, guitar, hose_reel, kennel, lie, pots, rag_line, sandals, service, trestle, washing_post, water_tank
from .houses_light import boards, rafters
from .houses_openings import bare_bulb, barn_lamp, bay, behind, eyebrow, lantern
from .houses_porch import Veranda, hood, outside_stair, painted_steps, screened, stoop, truss
from .houses_roofs import broken, clipped, dormer, gabled, gutter, lean_to, on_slope, rained, reshingled, round_porch, stove_pipe, strew
from .houses_seats import domino_table, folded_chairs, kitchen_chair
from .houses_shell import EDGE, FLOOR, FRONT, Look, ceiling, piers, plinth, skirt, solid, strip, wall
from .houses_yard import offcuts, oil_drum, timber, towels, travellers_palm, tyre

LINE = EDGE - .14                                                        # where the porch posts stand


@model("sol_clapboard_house_{:02d}", (5,), dirt=.9)
def upstairs(m, n):
    """Rooms under the roof with a dormer each and a stair of their own up the side, and a roof that runs on over the porch. Nine people live here, and
    every one of them owns a towel and a pair of sandals. Nothing grows where nine people walk."""
    look = Look("#ffddb6", shade="#4c7d5b", door="#b23a30", age=.55, rise=.16, high=4., pitch=.085, wind=(1, -.5), frames="#4c7d5b")
    ring = [(5.5, FRONT), (-5.5, FRONT), (-5.5, -4.2), (5.5, -4.2)]
    solid(m, ring, "rubble", "bone", 3.7)
    shut, tall, plain = look.far(.95, 1.65, "bahama"), look.win(.9, 1.85, None), look.far(.95, 1.6)
    wall(m, look, ring[0], ring[1], [(1.3, .5, tall), (3.5, .5, tall), (5.5, 0, look.way_in(1., 2.2, "louvre")), (7.5, .5, tall), (9.7, .5, tall)], high=3.95)
    wall(m, look, ring[1], ring[2], [(1.5, .6, shut), (4., .6, plain), (6.5, .6, shut), (4., 3.75, look.far(.85, 1.15))], rise=2.62)
    wall(m, look, ring[2], ring[3], [(1.4, .8, look.far(.8, 1.2)), (3.9, 0, look.out_back()), (7.9, .9, look.far(1.3, 1.15, style="slider")), (9.9, 1.2, look.far(.65, .85, panes=(1, 1)))])
    wall(m, look, ring[3], ring[0], [(1.5, .6, plain), (4., .6, plain), (4., ATTIC - FLOOR, look.out_back(.8, 1.9, "plank"))], rise=2.62)
    tin = roofs.Style("seam", tint="#b3c7b6", under="white", open_=False, age=.5, how=dict(gap=.66))
    slopes = broken(m, tin, 5.5, FRONT, -4.2, 4., 2.7, (6.26, 3.2))
    rafters(m, slopes[1:], .4, hips=False)
    for x in (-2.75, 2.75):
        with m.at(x, 3.05, 4.1 + .75 * .675):
            dormer(m, tin, look, look.far(.8, .92), .675)
    rained(m, slopes, .6), strew(m, slopes[1], "seam", ["heater", "vent", "vent"])
    gutter(m, slopes[1], [(5.05, -4.67, 3.74), (5.05, -4.67, 1.6)])
    _under_the_long_slope(m, look)
    _nine_people(m)
    _their_own_stair(m)
    _their_back_porch(m, look, tin)


ATTIC = 3.95                                                             # the floor under that roof


def _under_the_long_slope(m, look):
    """Posts cut to eight sides, pickets in pairs, and the boarded triangles where the porch roof meets the walls."""
    Veranda([(5.34, FRONT), (5.34, LINE), (3.15, LINE), (1.05, LINE), (-1.05, LINE), (-3.15, LINE), (-5.34, LINE), (-5.34, FRONT)], 3.03, "chamfer", .14, "pairs", bracket="curve", size=.46,
            gaps=(3,), skirt="slats", pier=("rubble", "bone"), accent=look.shade, top_rail=look.shade, age=look.age).draw(m)
    ceiling(m, -5.4, FRONT, 5.4, LINE, 3.235, "cream")
    for s in (1, -1):
        with m.along(*((s * 5.36, y) for y in (FRONT, LINE)[::s])):
            walls.siding(m, [(0, 3.22), (2.06, 3.22), (0 if s > 0 else 2.06, 3.97)], tint=look.body, rise=look.rise, age=0)
    boards(m, -5.5, FRONT, 5.5, EDGE, FLOOR, tint="#b98a6f", worn=(.75, 5.))
    painted_steps(m, 1.9, 0, EDGE, "#b98a6f")


def _nine_people(m):
    """Nine towels over the rail after the beach, their sandals by the steps, and chairs for whoever comes by."""
    sun = ("#d9483b", "#f0b429", "#2f8f9d", "#f3e6c8", "#3b5ba5", "#e07a3f", "#c84b7a", "#7fb069", "#f2f0e6")
    for a, b, some in ((5.3, 3.2, sun[:3]), (3.1, 1.15, sun[3:5]), (-1.15, -3.1, sun[5:7]), (-3.2, -5.3, sun[7:])):
        towels(m, (a, LINE), (b, LINE), FLOOR + .98, some, .55)
    sandals(m, [(.98, 5.72, FLOOR), (.66, 5.8, FLOOR), (-.97, 5.78, FLOOR), (-.66, 5.6, FLOOR), (.66, 6.14, .525), (-.68, 6.13, .525), (.62, 6.42, .35), (-.66, 6.41, .35), (.6, 6.7, .175)], sun)
    fan(m, -3.2, 4.85, 3.23)
    for x in (2.1, -2.1):
        bare_bulb(m, x, 4.8, 3.23, .22, .05)
    domino_table(m, -3.2, 4.72, 8, "#4d8a80")
    for x, y, turn, tint in ((-4.05, 4.68, -82, "#c9523c"), (-2.35, 4.8, 97, "#3b6ea5"), (-3.15, 5.5, 184, "#d9a441"), (4.5, 4.9, 160, "#3b6ea5")):
        kitchen_chair(m, x, y, turn, tint)
    lie(m, "bench", 3.3, 4.2, tint=None)
    with m.along((5.5, FRONT), (-5.5, FRONT)):
        fittings.house_number(m, 4.6, 0, FLOOR + 1.6, "114", .11), props.hang(m, "dartboard", 8.6, FLOOR + 1.6, light=True)
    bicycle(m, -3.4, 6.45, 0, turn=176, tint="#3f7fa6", tip=8, basket=False), lie(m, "ball", 2.3, 6.5, 0)
    garden(m, [("banana", -5.6, 5.3, 1.2), ("weed", -5.9, 3.2, .4), ("grass", 3.7, 6.25, .35), ("weed", -1.5, 6.3, .3)])


def _their_own_stair(m):
    """So that whoever comes in late need not wake the others."""
    with m.along((5.5, -4.2), (5.5, FRONT)):
        outside_stair(m, 4., ATTIC, "white", "#a88f7c")
        fittings.bulkhead(m, 4.75, 0, ATTIC + 1.75, cage=False)
        service(m, 2.6, 1.8, 3.9), lie(m, "crate_plastic", 5.3, -.4, 0, 10)
        props.coil(m, 2.2, -.32, 0, .24)


def _their_back_porch(m, look, tin):
    """A roof over half the back wall, the long line of washing and the rain tank."""
    with m.at(-2.35, -5.1, turn=180):
        rafters(m, roofs.shed(m, 6.3, 1.8, 3.04, 3.6, tin, over=.26, side=.16), .26, hips=False)
    Veranda([(-5.34, -4.2), (-5.34, -5.86), (-3.25, -5.86), (-1.3, -5.86), (.64, -5.86), (.64, -4.2)], 2.88, "square", .11, "planks", bracket="brace", size=.35, gaps=(2,), skirt="slats",
            pier=("rubble", "bone"), age=look.age).draw(m)
    boards(m, -5.5, -6., .8, -4.2, FLOOR, tint="#b98a6f", worn=(.8, 9))
    porch.steps(m, 1.5, FLOOR, -2.27, -6., turn=180, tint="#b98a6f", stuff="paint")
    washing_post(m, 5.4, -5.9)
    rag_line(m, (.72, -5.86, 2.5), (5.4, -5.9, 1.95), ("sheet", "towel", "dress", "towel"), .14)
    water_tank(m, 4.75, -4.95, .5, "#8fa59a", .55)
    with m.along((-5.5, -4.2), (5.5, -4.2)):
        gas(m, 6.85, 2, tint="#d3a13c", tall=False)
    lie(m, "tub", -.3, -5., turn=10), lie(m, "crate_plastic", 2.7, -4.7, 0, 15), garden(m, [("heart", -5.8, -5.6, .8), ("weed", 1.8, -6.3, .4)])


@model("sol_clapboard_house_{:02d}", (6,), dirt=.9)
def carpenters(m, n):
    """A narrow house with its gable to the street, and beside it, further back, a workshop behind an open deck. He leaves his timber bare and oiled."""
    look = Look("#fff0cc", shade="#2f6ea3", age=.45, rise=.15, high=4.1, wind=(-1, .3), frames="#a07a52")
    ring = [(1.7, FRONT), (-5.5, FRONT), (-5.5, -6.), (1.7, -6.), (1.7, -4.5), (5.5, -4.5), (5.5, 1.4), (1.7, 1.4)]
    piers(m, ring, "block", "chalk")
    for a, b in ((ring[1], ring[2]), (ring[2], ring[3]), (ring[4], ring[5]), (ring[5], ring[6])):
        skirt(m, a, b, "boards", "#fff0cc")
    tall, plain, small = look.win(.95, 1.85, None, panes=(2, 1)), look.far(.95, 1.6), look.far(.65, .85, panes=(1, 1))
    wall(m, look, ring[0], ring[1], [(1.7, 0, look.way_in(1.05, 2.2, "panel", tint="#a5683a")), (3.9, .5, tall), (5.95, .5, tall), (3.6, 4.05, look.far(.8, .95, panes=(2, 2)))], rise=2.58)
    wall(m, look, ring[1], ring[2], [(1.6, .6, plain), (4.9, .6, plain), (8.2, .6, plain)])
    wall(m, look, ring[2], ring[3], [(1.4, .9, look.far(1.2, 1.15, style="slider")), (3.9, 0, look.out_back()), (5.8, 1.2, small), (3.6, 4.1, small)], rise=2.58)
    wall(m, look, ring[3], ring[4]), strip(m, look, (1.7, -4.5), (1.7, 1.4), 2.9, 4.1)
    wall(m, look, ring[7], ring[0], [(1.25, .6, look.far(.8, 1.6))])
    tin = roofs.Style("crimp", tint="#949da0", under="white", open_=False, age=.6)
    with m.at(-1.9):
        slopes = gabled(m, tin, 3.6, FRONT, -6., 4.1, 2.58, rake=.55)
        rafters(m, slopes, .45, hips=False)
        rained(m, slopes, .65), rooftop.spread(m, slopes[0], "crimp", ["skylight", "vent"], avoid=[(4, 0, 9, .9)]), rooftop.spread(m, slopes[1], "crimp", ["vent", "mess"])
        gutter(m, slopes[0], [(4.12, -5.75, 3.8), (4.12, -5.75, 3.6), (3.67, -5.75, 3.25), (3.67, -5.75, 2.1), (5., -5.5, 1.92), (5., -5.5, 1.6)])
        with m.at(0, FRONT + .5):
            truss(m, 5.9, 6.76, 2.58 / 3.6, "#a07a52")
    _workshop(m, look, tin)
    _front_of_the_narrow_house(m, look, tin)
    _carpenter(m)
    _carpenters_yard(m)


def _workshop(m, look, tin):
    """The lower wing, in boards that were never painted: broad blue doors on the deck, blue flaps over its side windows, and its sign under its own lamp."""
    low = Look("#c49a68", trim="#a07a52", shade=look.shade, age=.1, rise=.15, high=2.95)
    broad = low.way_in(2.1, 2.1, "plank", double=True)
    wall(m, low, (5.5, 1.4), (1.7, 1.4), [(1.9, 0, broad)], rise=1.2)
    wall(m, low, (5.5, -4.5), (5.5, 1.4), [(1.6, .7, low.far(1.15, 1.25, "flap")), (4.3, .7, low.far(1.15, 1.25, "flap"))])
    wall(m, low, (1.7, -4.5), (5.5, -4.5), [(1.9, 1., low.far(1.1, 1.05, style="slider"))], rise=1.2)
    with m.along((5.5, 1.4), (1.7, 1.4)):
        signs.planks(m, ("MUEBLES",), 2., .36, 1.9, 3.2, (look.shade,), ("slab",), ("cream",), age=.35), barn_lamp(m, 1.9, 3.62, .62, "black")
    stove_pipe(m, 4.55, -2.1, 3.3, 1.5)
    with m.at(3.6):
        slopes = gabled(m, tin, 1.9, 1.4, -4.5, 2.95, 1.2, over=.3, rake=.4)
        rafters(m, slopes[:1], .3, hips=False)


def _front_of_the_narrow_house(m, look, tin):
    """Square posts of bare oiled timber with braces, rails of crossed bars, and the deck that goes on in front of the workshop."""
    wood = dict(tint="#a98560", beam_tint="#a98560", accent="#a98560")
    Veranda([(1.56, FRONT), (1.56, LINE), (-1.05, LINE), (-3.2, LINE), (-5.34, LINE), (-5.34, FRONT)], 3.0, "square", .14, "cross", bracket="brace", size=.5, gaps=(0, 1), skirt="boards",
            bare=(0,), **wood, age=look.age).draw(m)
    with m.at(-1.9, (FRONT + EDGE) / 2):
        rafters(m, roofs.shed(m, 7.1, EDGE - FRONT, 3.16, 3.72, tin, over=.28, side=.22), 2.6, "#a98560", 1., hips=False, short=0)
    Veranda([(5.34, 1.4), (5.34, 3.55), (5.34, LINE), (3.5, LINE), (1.7, LINE)], FLOOR + 1.02, "square", .11, "cross", bracket=None, skirt="boards", high=0., tint="#a98560", age=look.age).draw(m)
    boards(m, -5.5, FRONT, 1.7, EDGE, FLOOR, tint="#c4a585"), boards(m, 1.7, 1.4, 5.5, EDGE, FLOOR, "x", "#c4a585")
    porch.steps(m, 1.9, FLOOR, .2, EDGE, tint="#c4a585")


def _carpenter(m):
    """The bench he works at, what he is making, and the finished chairs put out for whoever wants to buy one."""
    trestle(m, 3.9, 4., FLOOR, 4, 1.9), lie(m, "toolbox", 3.2, 3.95, FLOOR + .81, 8), cabinet(m, 4.93, 1.48, turn=-4)
    for k, (x, y, turn) in enumerate(((2.3, 5.4, 200), (3.1, 5.3, 165), (-2.1, 4.35, 10), (-2.9, 4.4, -12))):
        kitchen_chair(m, x, y, turn, ("#a9652f", "#c08344", "#3f857e", "#d9a02f")[k])
    for k in range(5):
        beam(m, "bare", (2. + .036 * (k % 2), 1.62 + .1 * k, FLOOR), (1.84 + .036 * (k % 2), 1.7 + .1 * k, FLOOR + m.rnd(1.9, 2.6)), .16, .03, up=(1, 0, 0), bevel=0, cut=3, vary=.12)
    with m.along((1.7, FRONT), (-5.5, FRONT)):
        fittings.house_number(m, .85, 0, FLOOR + 1.6, "31", .19, "#7d4f2c", "bare")
    bare_bulb(m, -1.2, 4.7, 3.57, .52, .05)
    furniture.bench(m, -4.5, 4.25, FLOOR, 1.5, tint="#a98560", stuff="paint"), fittings.door_mat(m, 0, 4.15, FLOOR, tint="straw", edge="tan")
    pots(m, [("croton", -1.35, 5.55, "barrel")])
    timber(m, -3.55, 6.75, 2.9, 3, 4, 4), timber(m, 3.6, 6.7, 2.3, -4, 2, 3)
    for k in range(4):
        beam(m, "bare", (-5.1 + .19 * k, 6.42 + m.rnd(-.04, .04), .0), (-5.12 + .19 * k + m.rnd(-.03, .03), 6.05, m.rnd(2., 2.7)), .17, .03, up=(0, 1, 0), bevel=0, cut=3, vary=.15)
    garden(m, [("grass", 5.9, 2.6, .5), ("weed", 5.95, .2, .4), ("grass", -1.6, 6.3, .4)])


def _carpenters_yard(m):
    """Timber drying on bearers against the back wall, the tank, the dog, and the scraps for the stove."""
    stoop(m, -1.6, -6., 1.3, 1., turn=90., tint="#c4a585"), hood(m, roofs.Style("crimp", tint="#949da0", open_=False, age=.6), -1.6, -6., 3.45)
    water_tank(m, 3.2, -5.35, .5, "#35424a")
    with m.along((-5.5, FRONT), (-5.5, -6.)):
        service(m, 3.3, 1.8, 3.8)
    offcuts(m, .55, -6.24)
    with m.along((1.7, -6.), (1.7, -4.5)):
        props.hang(m, "hose", .8, 1.3, light=True)
    for k in range(7):
        row = k // 3
        beam(m, "bare", (4.95 + .17 * (k % 3), -4.75 + m.rnd(-.1, .1), .14 + row * .07), (4.95 + .17 * (k % 3), -6.5 + m.rnd(-.2, .2), .14 + row * .07), .16, .05, up=(0, 0, 1), bevel=0, cut=3, vary=.15)
    for y in (-5., -6.2):
        beam(m, "dock", (4.7, y, .05), (5.6, y, .05), .1, .1, bevel=0)
    garden(m, [("grass", -5.2, -6.25, .45)]), kennel(m, -3.9, -6.5, 104, "#c49a68")


@model("sol_clapboard_house_{:02d}", (7,), dirt=.8)
def sleeps_by_day(m, n):
    """One broad gable over the house and both its porches, and half the front porch behind mosquito mesh: the night nurse sleeps there until four."""
    look = Look("#d6cbe4", shade="#74486c", door="#2a9d9a", age=.4, rise=.149, high=3.78, wind=(-1, .2))
    ring = [(5.5, FRONT), (-5.5, FRONT), (-5.5, -4.4), (5.5, -4.4)]
    solid(m, ring, "coral", None, 3.9, (0, 2)), solid(m, ring, "coral", None, 99, (1, 3))                     # no vents where lattice stands before them
    tall, shut, plain = look.win(.9, 1.85), look.far(.95, 1.6, "louvre"), look.far(.95, 1.6)
    wall(m, look, ring[0], ring[1], [(1.35, .5, tall), (3.55, .5, tall), (5.5, 0, look.way_in(1., 2.2, "panel")), (7.45, .5, tall), (9.65, .5, tall)])
    wall(m, look, ring[1], ring[2], [(1.5, .6, shut), (4.1, .6, look.far(.95, 1.5, extra=cooler)), (6.7, .6, shut)])
    wall(m, look, ring[2], ring[3], [(1.5, .9, look.far(1.2, 1.15, style="slider")), (4.9, 0, look.out_back()), (7., .7, plain), (9.4, 1.2, look.far(.65, .85, panes=(1, 1)))])
    wall(m, look, ring[3], ring[0], [(1.25, .6, plain), (7., .6, plain)], gone=[behind(4.1)])
    tiles = roofs.Style("shingle", tint="#c9c7c0", under="white", open_=False, age=.45, how=dict(step=.29))
    with m.along(ring[3], ring[0]):
        bay(m, look, tiles, 4.1)
    slopes = gabled(m, tiles, 5.5, EDGE - .1, -5.9, look.high, 2.5, rake=.36)
    rafters(m, slopes, .45, hips=False)
    rained(m, slopes, .85, joints=(.97,), lies=.0125), rooftop.spread(m, slopes[0], "shingle", ["vent"], avoid=[(6.1, 3.2, 5.6, 2.8)]), rooftop.spread(m, slopes[1], "shingle", ["dish", "vent"], avoid=[(8.8, 4.4, 3.2, 1.8)])
    reshingled(m, slopes[1], 7.3, 3.7, 3., 5, "#8f8b86")
    with on_slope(m, slopes[0], 6.1, 3.2) as steep:
        rooftop.solar(m, 3, 2, steep, "shingle")
    _pediment(m, look, (5.5, LINE), (-5.5, LINE)), _pediment(m, look, (-5.5, -5.86), (5.5, -5.86))
    _half_in_mesh(m, look)
    _night_nurse(m)
    _her_back_porch(m, look)


def _pediment(m, look, a, b):
    """The boarded triangle over a porch, with a row of three attic windows."""
    with m.along(a, b):
        attic = look.far(.62, .9, panes=(2, 2), wide=.085)
        walls.siding(m, [(0, 3.56), (11, 3.56), (11, 3.83), (5.5, 6.34), (0, 3.83)], [attic.hole(x, 4.15) for x in (4.6, 5.5, 6.4)], tint=look.body, rise=look.rise, age=0, cut=1.6)
        for x in (4.6, 5.5, 6.4):
            with m.at(x, 0, 4.15):
                attic.draw(m)
        beam(m, "paint", (0, -.022, 3.62), (11, -.022, 3.62), .04, .16, bevel=.005, cut=3, tint=look.trim)
        m.quads("paint", [[(x + .15, .002, 3.56), (x, .002, 3.56), (x, .002, 3.83 + e), (x + .15, .002, 3.9 - e)] for x, e in ((0, 0), (10.85, .07))], tint=look.body)          # seen from beside the porch
        m.both("paint", [[(x, .002, 3.56), (x, -.02, 3.56), (x, -.02, 3.83), (x, .002, 3.83)] for x in (0, 11)], tint=look.body)
        for x in (.95, 3.1, 5.5, 7.9, 10.05) if a[1] > 0 else ():
            _knee(m, x, 6.25 - .456 * abs(x - 5.5), look.shade)
    for s in (1, -1):                                                    # what closes the porch's ends between their beam and the eaves
        beam(m, "paint", (s * 5.36, a[1], 3.732), (s * 5.36, FRONT if a[1] > 0 else -4.4, 3.732), .05, .325, bevel=.005, cut=3, tint=look.trim)


def _knee(m, x, z, tint, out=.33, low=.46):
    """A bracket of three timbers that carries a gable's overhang, its top at z on a wall in the wall's own frame: 30 triangles."""
    for a, b, hide in (((-.02, -low), (-.02, 0), "t"), ((-out, -.045), (-.05, -.045), ""), ((-.05, -low + .09), (-out + .05, -.09), "")):
        beam(m, "gloss", (x, a[0], z + a[1]), (x, b[0], z + b[1]), .09, .08, up=(0, 1, 0) if hide else (0, 0, 1), bevel=0, hide=hide, tint=tint, vary=.03)


def _half_in_mesh(m, look):
    """Square posts on coral piers: an open porch on one side of the door, a room of mesh on the other."""
    mesh = dict.fromkeys((4, 5, 6), lambda m, wide: screened(m, wide, 2.68, look.trim))
    Veranda([(5.34, FRONT), (5.34, LINE), (3.15, LINE), (.97, LINE), (-.97, LINE), (-3.15, LINE), (-5.34, LINE), (-5.34, FRONT)], 3.38, "square", .17, "planks", bracket=None, gaps=(3,),
            knee=.94, pier=("coral", None), fill=mesh, accent="chalk", beam_tint=look.shade, age=look.age).draw(m)
    with m.along((-.97, FRONT), (-.97, LINE - .08), FLOOR):
        screened(m, 1.98, 2.68, look.trim, door=look.shade)
    ceiling(m, -5.4, FRONT, 5.4, LINE, 3.575, "#e6dfee")
    boards(m, -5.5, FRONT, 5.5, EDGE, FLOOR, tint="#a29dac", worn=(.5, .9))
    porch.steps(m, 1.8, FLOOR, 0, EDGE, solid=True, stuff="coral")


def _night_nurse(m):
    """The bed behind the mesh, a fan over it, chimes at the corner, and a word to whoever comes knocking."""
    with m.at(-4.05, 4.2, FLOOR + 1.1, turn=180):
        cloth.sheet(m, cloth.over(m, 1.25, .5, .2, .06, 4, 6), "quilt")
    lie(m, "daybed", -3.9, 4.55, turn=0), fan(m, -3.5, 4.85, 3.57), lie(m, "stool_white", -2.5, 4.3), lie(m, "radio", -2.5, 4.3, FLOOR + props.top("stool_white"), turn=20)
    furniture.adirondack(m, 2.2, 4.75, FLOOR, 12, tint="#74486c"), lie(m, "cat", 3.3, 5.1, turn=60)
    fittings.wind_chime(m, 4.25, LINE - .2, 3.5)
    with m.along((5.5, FRONT), (-5.5, FRONT)):
        lantern(m, 4.66, FLOOR + 1.95, "#74486c")
        with m.at(0, .045):
            signs.planks(m, ("DUERMO", "DE DIA"), .52, .13, 5.5, FLOOR + 1.62, ("cream", "cream"), ("hand", "hand"), ("#74486c",), age=.2)
    fittings.door_mat(m, 0, 4.15, FLOOR, tint="#b9a9c2", edge="#74486c"), pots(m, [("periwinkle", 1.35, 5.45, "clay"), ("fern", 4.6, 4.2, "glazed", "plum"), ("snake", .95, 4.1)])
    garden(m, [("jasmine", 6., -3.2, .9), ("fern", 5.95, 2.9, .5), ("white", -6., -2.2, .8)])
    for s in (1, -1):                                                                                                   # a low hedge with a block at either end
        for a, b, high, deep in ((1.95, 4.8, .6, .5), (4.78, 5.5, 1.02, .7), (1.3, 1.97, .92, .64)):
            plants.hedge(m, *((x, 6.48) for x in sorted((s * a, s * b))), high, deep, plain=True)


def _her_back_porch(m, look):
    """Uniforms on the line under the gable, and the washtub."""
    Veranda([(-5.34, -4.4), (-5.34, -5.76), (-1.55, -5.76), (.3, -5.76), (5.34, -5.76), (5.34, -4.4)], 3.38, "square", .14, "planks", bracket="brace", size=.4, gaps=(2,), pier=("coral", None),
            beam_tint=look.shade, age=look.age).draw(m)
    ceiling(m, -5.4, -5.8, 5.4, -4.4, 3.575, "#e6dfee")
    boards(m, -5.5, -5.9, 5.5, -4.4, FLOOR, tint="#a29dac", worn=(.5, 2.)), porch.steps(m, 1.4, FLOOR, -.62, -5.9, turn=180, tint="#a29dac", stuff="paint")
    rag_line(m, (.6, -5.45, 2.85), (5.1, -5.45, 2.85), ("shirt", "trousers", "shirt", "sheet"), .1)
    with m.along((-5.5, FRONT), (-5.5, -4.4)):
        service(m, 2.8, 1.8, 3.55)
    lie(m, "tub", -2.6, -5.1, turn=8), hose_reel(m, 1.3, -6.35), garden(m, [("fern", 4.6, -6.3, .6)])


@model("sol_clapboard_house_{:02d}", (8,), dirt=.9)
def saturday_band(m, n):
    """A gable with its point cut off, and a porch roof hipped at both ends. Half the street's Saturdays happen on this porch."""
    look = Look("#a5dad3", trim="cream", shade="#c9662f", door="#e0ab2b", age=.55, rise=.16, high=4.08, pitch=.085, wind=(1, .2), frames="#c9662f")
    ring = [(5.5, FRONT), (-5.5, FRONT), (-5.5, -4.6), (5.5, -4.6)]
    solid(m, ring[:2] + [(-5.5, -6.), (-.35, -6.), (-.35, -4.6)] + ring[3:], "oldbrick", "clean", 3.9)
    pair, shut, plain, small = look.win(1.5, 1.7, None, panes=(4, 1)), look.far(.95, 1.65, "bahama"), look.far(.95, 1.6), look.far(.65, .85, panes=(1, 1))
    beside = look.far(.3, 1.6, style="slider", panes=(1, 1), trim="cream", sash=look.door)                       # a narrow light on either side of the door
    wall(m, look, ring[0], ring[1], [(1.9, .6, pair), (4.59, .6, beside), (5.5, 0, look.way_in(1.05, 2.2, "glass")), (6.41, .6, beside), (9.1, .6, pair), (4.75, 3.72, look.far(.8, 1.05)), (6.25, 3.72, look.far(.8, 1.05))],
         rise=2.45, clip=.38)
    wall(m, look, ring[1], ring[2], [(1.5, .6, shut), (4.2, .6, shut), (6.9, .6, plain)])
    wall(m, look, ring[2], ring[3], [(7., 0, look.out_back()), (8.9, .8, look.far(1.1, 1.3)), (5.5, 3.7, look.far(.8, 1.05))], rise=2.45, clip=.38, gone=[(.05, .5, 5.15, 3.4)])
    brow = look.far(.95, 1.65, extra=eyebrow)
    wall(m, look, ring[3], ring[0], [(1.5, .6, brow), (4.2, .6, look.far(.95, 1.6, extra=cooler)), (6.9, .6, brow)])
    tiles = roofs.Style("shingle", tint="#d9c19a", trim="cream", under="cream", open_=False, age=.5, how=dict(step=.29))
    slopes = clipped(m, tiles, 5.5, FRONT, -4.6, look.high, 2.5, clip=.38, rake=.5)
    rafters(m, slopes[:2], .45, "cream", hips=False)
    rained(m, slopes, .85, .3, (.97,), .0125), rooftop.spread(m, slopes[0], "shingle", ["vent"], avoid=[(3.6, 2.7, 3.4, 2.)]), rooftop.spread(m, slopes[1], "shingle", ["stack", "vent"])
    reshingled(m, slopes[0], 2., 1.9, 3.2, 6, "#a8875c")
    for s in (1, -1):
        signs_more.bunting(m, (0, 4.42, 6.2), (s * 5.75, 6.2, 3.5), .4)
    tin = roofs.Style("crimp", tint="#c3c2b6", trim="cream", under="cream", open_=False, age=.6)                 # the kitchen was built on later
    lean_to(m, look, tin, (-5.5, -.35, -4.6, -6.), 2.95, 3.5, ([(.7, 1., small)], [(1.4, 1., small), (3.6, .85, look.far(1.4, 1.15, style="slider"))], ()))
    _band_stand(m, look, tiles)
    _musicians(m)
    _after_the_party(m)


def _band_stand(m, look, tiles):
    """Boxed posts on brick, a hipped roof over them, and lights strung from end to end."""
    low = round_porch(m, tiles, [(5.8, FRONT), (5.8, 6.28), (-5.8, 6.28), (-5.8, FRONT)], [(3.32, FRONT), (3.32, FRONT), (-3.32, FRONT), (-3.32, FRONT)], 3.2, 3.8, closed=(True, True))
    for x in (5.47, -5.47):                                  # the roof's ends, where they reach past the corners of the house
        beam(m, "paint", (x, FRONT - .012, 3.225), (x * 1.0585, FRONT - .012, 3.15), .024, .11, up=(0, 0, 1), bevel=0, tint="cream")
    rafters(m, low, .35, "cream", .9)
    Veranda([(5.34, FRONT), (5.34, LINE), (1.45, LINE), (-1.45, LINE), (-5.34, LINE), (-5.34, FRONT)], 3.0, "boxed", .2, "picket", bracket=None, gaps=(2,), knee=.92, skirt=None,
            pier=("oldbrick", "clean"), tint="cream", accent="cream", beam_tint="cream", top_rail=look.shade, age=look.age).draw(m)
    plinth(m, "oldbrick", "clean")
    ceiling(m, -5.4, FRONT, 5.4, LINE, 3.19, "#f0dba4")
    boards(m, -5.5, FRONT, 5.5, EDGE, FLOOR, tint="#bd8a73", worn=(.7, 3.))
    porch.steps(m, 2.3, FLOOR, 0, EDGE, solid=True, stuff="oldbrick")
    fittings.string_lights(m, [(5.3, LINE - .12, 2.96), (1.45, LINE - .12, 2.96), (-1.45, LINE - .12, 2.96), (-5.3, LINE - .12, 2.96)], sag=.16, gap=.5, plain=True)


def _musicians(m):
    """Two drums, a guitar against the sofa, the speaker from the hall, and last night's bottles."""
    furniture.bench(m, 3.4, 4.2, FLOOR, 1.7, tint="#c9662f", stuff="paint")
    conga(m, 2.1, 4.7), conga(m, 2.5, 4.95, r=.165, tint="mustard"), guitar(m, 3.75, 4.55, FLOOR, 4, 16)
    box(m, "plastic", (4.55, 4.1, FLOOR), (5.05, 4.5, FLOOR + .95), bevel=.015, tint="charcoal")
    for z, r in ((.33, .17), (.72, .1)):
        with m.at(4.8, 4.51, FLOOR + z, tip=-90):
            lathe(m, "rubber", [(r, 0), (r * .9, .012), (r * .3, -.02), (0, -.01)], seg=14, limit=50, tint="black")
    lie(m, "chair_cafe", 1.55, 5.2, turn=-40), lie(m, "table_cafe", -3.3, 4.7), props.bottles(m, -3.3, 4.7, FLOOR + props.top("table_cafe"), 4, .35, light=True)
    lie(m, "chair_cafe", -2.6, 4.9, turn=-80), lie(m, "chair_cafe", -4.1, 4.6, turn=95), props.coolbox(m, -4.9, 5.2, FLOOR, 90, tint="royal")
    with m.at(0, LINE + .065, turn=180):                                 # its number is on the beam over the steps
        fittings.house_number(m, 0, 0, 3.1, "7", .17, "#c9662f", "bare")
    for k, (x, tint, what, size) in enumerate(((1.75, "#e0ab2b", "ti", .7), (3.15, "#d2533a", "croton", .6), (4.6, "#3f86b5", "ti", .9), (-1.75, "#3f86b5", "geranium", .5), (-3.2, "#e0ab2b", "ti", .8),
                                                (-4.7, "#d2533a", "agave", .6))):
        tyre(m, x, 6.55 + .1 * (k % 2), tint, what, size)
    travellers_palm(m, 5.95, 4.75), garden(m, [("banana", -5.8, -1.3, .98)])


def _after_the_party(m):
    """The barbecue, the rubbish, the crates of empties behind the kitchen, and the chairs that come out when the whole street is there."""
    with m.at(1.55, -4.6):
        boards(m, -1.4, -1.15, 1.9, 0, FLOOR, "x", "#bd8a73", worn=(.7, 9))
    porch.steps(m, 1.3, FLOOR, 2.1, -5.75, turn=180, tint="#bd8a73", stuff="paint")
    for x in (.3, 3.35):
        porch.column(m, x, -5.62, -.8, FLOOR - .03, "square", .1, tint="grey")
    oil_drum(m, 4.5, -5.5, 160), lie(m, "bin", .2, -6.15, 0, 10), lie(m, "crate_plastic", .75, -5.05, FLOOR, 8), lie(m, "crate_plastic", .78, -5.03, FLOOR + .28, -6, tint="red")
    with m.along((-5.5, -6.), (-.35, -6.)):
        gas(m, 4.5, tint="#aeb6b4"), folded_chairs(m, .95, ("#8d9aa0", "#8d9aa0", "#b5483a", "#8d9aa0", "#8d9aa0"))
    with m.along((5.5, -4.6), (5.5, FRONT)):
        service(m, 2.9, 1.8, 3.9)
    garden(m, [("heart", -2.6, -6.3, .6)])

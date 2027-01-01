"""The fuel farm: everything that burns on two islands comes out of these five tanks. Round tanks inside a bund, pipes to a loading rack by the gate, red foam lines to every
roof, a marlin eight metres long on the middle tank. Places and sizes as in fuel_farm of kit_services.py; the lot is 46 by 34."""
import numpy as np

from parts import gardens, household, rooftop, signs, signs_more, site, steel, steel_tanks, wear, yard_more
from parts.drawings import drawing
from parts.fittings import tube_light
from parts.machines import wind_sock
from shop import letters
from shop.order import model
from shop.solids import beam, box, lathe, rod, tube

from .services_bits import stripe
from .services_ground import TOP, ground
from .services_yard import fence, lamp

ORANGE, SILVER, GREEN, RED, CREAM, NAVY = "#d8622a", "#a9adab", "#3f7f54", "#b3262a", "#efe8d6", "#1d4c74"
WEST, EAST, SOUTH, NORTH, WALL = -21.5, 21.5, -15.5, 7.3, 1.2          # the bund
HEADER = 8.1                                                              # where the pipes run, and their heights
PIPES = ((.7, ORANGE), (1.1, SILVER), (1.5, GREEN))
#        x       y      r    h     paint      band     name       stair from, hand   the pipe it feeds
TANKS = ((-14.72, -7.48, 5.4, 11., CREAM, ORANGE, "GASPARD", 110., 1, 0),
         (-.92, -7.48, 5.4, 11., "#bfe0df", None, None, 190., 1, 1),
         (12.42, -8.5, 4.6, 8.8, "#d9dcd6", GREEN, "3", 70., -1, 2),
         (-7.82, .68, 3., 6.6, "#e5dcc4", ORANGE, "4", 125., 1, 0),
         (5.98, .68, 3., 6.6, "#c9cfcc", GREEN, "5", 55., -1, 2))


@model("cayo_fuel_farm_{:02d}", (1,), dirt=1.1)
def fuel_farm(m, n):
    ground(m, 23., 17., .14, "#a09b90", 3.5)
    fence(m, 23., 17., 155)
    bund(m)
    for k, tank in enumerate(TANKS):
        storage(m, k, *tank)
    marlin(m, *TANKS[1][:4])
    with m.at(0, 0, TOP):
        header(m), foam(m), rack(m), yard(m)
    lamp(m, -21.6, 15.4, 130, 7.5), lamp(m, 21.6, 15.4, -130 + 360, 7.5)
    for x in (-20., 20.):
        yard_more.mast(m, 7.5, 2, x=x, y=-16.2, z=TOP, turn=180, plain=True)


# the tanks ---------------------------------------------------------------------------------------------------------------

def storage(m, k, x, y, r, h, tint, band, name, first, hand, feeds):
    """One tank with its stairs, a foot of valves in front, and its pipe through the bund to the header."""
    with m.at(x, y, TOP):
        steel_tanks.tank(m, r, h - .6, tint, band, name, first=first, hand=hand, age=(.8, .55, .7, 1., .75)[k], seg=36 if r > 4 else 28, rail="yellow", ink=NAVY)
        steel_tanks.nozzle(m, r, .7, 90)
    z, paint = PIPES[feeds]
    turn_up = [(x, NORTH - .9, .7), (x, NORTH - .9, z)] if z > .8 else []
    with m.at(0, 0, TOP):
        steel_tanks.pipe_run(m, [(x, y + r + .4, .7), *turn_up, (x, HEADER, z)], .08, paint, 0., valves=(.3,), gap=9., wheel="red", plain=True)
        box(m, "concrete", (x - .3, NORTH - .34, .4), (x + .3, NORTH + .04, z + .3 if z < .9 else 1.25), .02, hide="b", tint="#b9b2a4")
        for a in np.linspace(y + r + 1.2, NORTH - 1.4, 2 if r > 4 else 1):
            steel_tanks.pipe_stand(m, x, a, .62, plain=True)
        rooftop.puddle(m, x + .8, y + r + 1.3, .012, 1.9, 1.1), yard_more.oil(m, x - .2, y + r + .9, .01, 1.1)


def marlin(m, x, y, r, h):
    """What the painter was paid in diesel for: a sun going down behind a marlin, all the way across the middle tank."""
    with m.at(x, y, TOP):
        for z0, z1, tint in ((.3, 2.2, "#1d5670"), (2.2, 3.15, "#2f7f93"), (3.15, 3.75, "#6fb3b5")):
            lathe(m, "seam", [(r + .004, z0), (r + .004, z1)], seg=36, tint=tint)
        a = np.linspace(0, 2 * np.pi, 41)[:-1]
        bent(m, [("#f2b04a", [[np.stack([3. * np.cos(a), 3. * np.sin(a)], 1)]])], r, 6.75, .005)
        for k in range(4):          # haze across the foot of the sun
            half, z = 3.3 - .1 * k, 4.45 + .5 * k
            tall = .15 - .03 * k
            bent(m, [("#bfe0df", [[np.array([(-half, z - tall), (half, z - tall), (half, z + tall), (-half, z + tall)])]])], r, 0, .008)
        bent(m, [(p, letters.moved(q, 0, -3.5, size=7.2)) for p, q in drawing("marlin")], r, 7.3, .012)
        steel_tanks.written(m, "GASPARD FUEL", r, 2.55, 1.1, tint=CREAM, off=.012, seg=36)


def bent(m, layers, r, z, off, seg=36):
    """Flat drawings laid round a tank of radius r, their middle facing the front."""
    edge = np.radians(360 / seg)
    face = lambda a: r * np.cos(edge / 2) / np.cos((a % edge) - edge / 2)

    def over(q):
        a = np.pi / 2 + q[:, 0] / r
        n = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
        return n * (face(a) + off)[:, None] + np.stack([0 * a, 0 * a, z + q[:, 1]], -1), n
    lines = [np.array([((k * edge - np.pi / 2) * r, -9.), ((k * edge - np.pi / 2) * r, 9.)]) for k in range(1, seg // 2)]
    letters.flat(m, "steel", layers, cuts=lines, over=over)


def bund(m):
    """The wall that holds it all if a tank gives way: concrete with a cap, its joints weeping, yellow where people hit their shins."""
    for a, b in (((EAST, NORTH), (WEST, NORTH)), ((WEST, NORTH), (WEST, SOUTH)), ((WEST, SOUTH), (EAST, SOUTH)), ((EAST, SOUTH), (EAST, NORTH))):
        with m.along(a, b):
            long = float(np.hypot(a[0] - b[0], a[1] - b[1]))
            box(m, "concrete", (.0, 0, 0), (long - .3, .3, TOP + WALL), .03, hide="br", cut=1.6, tint="#b6afa1")
            stripe(m, .0, TOP + WALL - .2, long - .01, TOP + WALL - .05, "#d9a62b", -.004)
            for x in np.arange(3.6, long - 1, 3.6):
                box(m, "dark", (x - .012, -.006, TOP), (x + .012, .05, TOP + WALL), 0, hide="b", tint="charcoal")
            wear.band(m, "streaks", 0, long, TOP + WALL - .2, .9, .8, -.01)
            for x in np.arange(2.2, long, 5.4):
                wear.stain(m, m.pick(("drip", "rustrun", "moss")), x, .75, m.rnd(.4, .9), .9, .6, -.016)
    for x in (-11.3, 9.9):          # stiles over the wall
        with m.at(x, NORTH + 1.55, TOP, turn=180):
            steel.stair(m, 1.3, 1.25, .8, (-1, 1), plain=True)
        with m.at(x, NORTH - 1.85, TOP):
            steel.stair(m, 1.3, 1.25, .8, (-1, 1), plain=True)
        box(m, "grating", (x - .4, NORTH - .62, TOP + 1.27), (x + .4, NORTH + .32, TOP + 1.31), 0, tint="silver")


# the pipes -----------------------------------------------------------------------------------------------------------------

def header(m):
    """Three pipes one over another along the bund, a colour for each fuel, on frames of channel, with a valve at each end and risers to the rack."""
    for z, paint in PIPES:
        steel_tanks.pipe_run(m, [(-18.4, HEADER, z), (18.4, HEADER, z)], .09, paint, 0., valves=(.03, .975), gap=6., wheel=("red", "yellow", "red")[int(z * 2) - 1], plain=True)
        for s in (-1, 1):
            rod(m, "steel", (s * 18.4, HEADER, z), (s * 18.52, HEADER, z), .15, 10, tint=paint)
    for x in np.arange(-17.2, 17.3, 4.3):
        for y in (HEADER - .2, HEADER + .2):
            beam(m, "steel", (x, y, 0), (x, y, 1.75), .07, .07, tint="#4a4f52")
        for z, _ in PIPES:
            beam(m, "steel", (x, HEADER - .24, z - .13), (x, HEADER + .24, z - .13), .07, .06, tint="#4a4f52")
        box(m, "concrete", (x - .25, HEADER - .4, -.02), (x + .25, HEADER + .4, .08), .01, hide="b", tint="#b9b2a4")
    for k, (z, paint) in enumerate(PIPES):          # up to the rack and along its roof
        x = (-3.3, 0., 3.3)[k]
        steel_tanks.pipe_run(m, [(x, HEADER, z), (x, HEADER + .55, z), (x, HEADER + .55, 4.2), (x, 13.2, 4.2)], .08, paint, 0., gap=9., plain=True)


def foam(m):
    """The red line that one hopes never to use: round the foot of the bund and up every tank to a pourer under its roof, and two monitors by the gate side."""
    y = NORTH - 1.25
    steel_tanks.pipe_run(m, [(-20.4, y, .35), (19.6, y, .35)], .07, RED, 2.2, gap=8., plain=True)
    for x, ty, r, h, turn in ((-14.72, -7.48, 5.4, 11., 42), (-.92, -7.48, 5.4, 11., 30), (12.42, -8.5, 4.6, 8.8, 120), (-7.82, .68, 3., 6.6, 15), (5.98, .68, 3., 6.6, 165)):
        a = np.radians(turn)
        out = lambda far: (x + np.cos(a) * (r + far), ty + np.sin(a) * (r + far))
        foot, at = (*out(.62), .35), out(.2)
        steel_tanks.pipe_run(m, [(foot[0], y, .35), foot, (foot[0], foot[1], h - 1.1), (*at, h - 1.1)], .05, RED, 0., gap=30., plain=True)
        rod(m, "steel", (foot[0], foot[1], h - 1.3), (foot[0], foot[1], h - .7), .13, 9, tint=RED)
    for x, turn in ((-18.6, -160), (18.2, 160)):
        with m.at(x, 9.6, 0, turn=turn):
            monitor(m)


def monitor(m):
    """A foam cannon on its pillar."""
    rod(m, "steel", (0, 0, 0), (0, 0, 1.0), .08, 10, tint=RED), rod(m, "steel", (0, 0, 0), (0, 0, .04), .2, 12, tint=RED), rod(m, "steel", (0, 0, .62), (0, 0, .67), .14, 10, tint=RED)
    tube(m, "steel", [(0, 0, 1.), (0, .2, 1.1), (0, .2, 1.32), (0, 0, 1.42), (0, -.3, 1.52)], .06, 8, tint=RED)
    barrel(m, (0, -.3, 1.52), (0, -1.15, 1.82)), rod(m, "steel", (-.2, .3, 1.15), (.2, .3, 1.15), .014, 5, tint="charcoal")


def barrel(m, a, b):
    """The barrel of a cannon and its brass mouth."""
    rod(m, "steel", a, b, .05, 9, tint="charcoal")
    rod(m, "brass", b, tuple(np.add(b, np.subtract(b, a) * .16)), .07, 9)


# by the gate -----------------------------------------------------------------------------------------------------------------

def rack(m):
    """Where the tankers stand: a roof on four posts, two islands with pumps and meters, a gangway over each of them and an arm that reaches down into the truck."""
    for x in (-5.6, 5.6):
        for y in (9.4, 14.6):
            box(m, "concrete", (x - .3, y - .3, -.02), (x + .3, y + .3, .55), .03, hide="b", tint="#d9a62b"), beam(m, "steel", (x, y, .5), (x, y, 4.55), .2, .2, tint="#e6e4dc")
    for y in (9.4, 14.6):
        beam(m, "steel", (-6.2, y, 4.55), (6.2, y, 4.55), .14, .26, cut=4., tint="#e6e4dc")
    for x in np.linspace(-5.6, 5.6, 5):
        beam(m, "steel", (x, 8.9, 4.72), (x, 15.1, 4.72), .1, .12, cut=4., tint="#e6e4dc")
    box(m, "seam", (-6.3, 8.8, 4.79), (6.3, 15.2, 4.84), 0, cut=3., tint="#c9cfcc")
    for a, b in (((6.34, 15.24), (-6.34, 15.24)), ((-6.34, 15.24), (-6.34, 8.76)), ((-6.34, 8.76), (6.34, 8.76)), ((6.34, 8.76), (6.34, 15.24))):
        with m.along(a, b):
            long = abs(a[0] - b[0]) + abs(a[1] - b[1])
            box(m, "enamel", (0, 0, 4.5), (long, .05, 5.15), .01, cut=2.5, tint=CREAM), stripe(m, 0, 4.56, long, 4.72, ORANGE, -.003, "enamel"), stripe(m, 0, 4.72, long, 4.8, NAVY, -.003, "enamel")
            wear.band(m, "streaks", 0, long, 5.15, .6, .7, -.006)
    with m.along((6.34, 15.24), (-6.34, 15.24)):
        with m.at(9.7, .1, 5.68):
            letters.raised(m, "enamel", letters.lay("GASPARD", "heavy", .95), .12, 0, RED, soft=0, back=True)
        for x in np.linspace(8.2, 11.2, 4):
            beam(m, "steel", (x, .13, 5.1), (x, .13, 6.0), .05, .05, tint="charcoal")
        beam(m, "steel", (8., .13, 5.25), (11.4, .13, 5.25), .05, .05, tint="charcoal")
    for s in (-1, 1):
        island(m, 2.5 * s, s)
        tube_light(m, 3.9 * s, 12., 4.62, 1.4, plain=True, lights=True)
    wind_sock(m, 5.9, 9.2, 4.8, high=1.7)


def island(m, x, s):
    with m.at(x, 12., 0):
        box(m, "concrete", (-.6, -2.5, -.02), (.6, 2.3, .18), .03, hide="b", cut=1.6, tint="#b9b2a4")
        for a in np.arange(-2.5, 2.3, .6):
            box(m, "paint", (-.604, a, .03), (.604, a + .3, .183), 0, hide="bfk", tint="#d9a62b")
        box(m, "gloss", (-.3, -.6, .18), (.3, .6, 1.9), .03, tint=ORANGE), box(m, "gloss", (-.33, -.63, 1.5), (.33, .63, 1.62), .01, tint=CREAM)
        for side in (-1, 1):
            with m.along((.3 * side, -.6 * side), (.3 * side, .6 * side)):
                box(m, "dark", (.14, -.02, 1.02), (1.06, .0, 1.42), .008, hide="f", tint="#16191b"), stripe(m, .2, 1.22, 1., 1.37, "#e8e2cf", -.023), stripe(m, .2, 1.07, .7, 1.17, "#e8e2cf", -.023)
                signs_more.painted(m, ("GASOLINE", "DIESEL")[s > 0], .6, .8, .17, "heavy", CREAM, left=.97, y=-.006)
                wear.patches(m, "rustspots", .05, 1.15, .2, .7, .6, -.008)
        for y in (-1.1, 1.05):          # meters, with the pipe down to them
            rod(m, "steel", (0, y, .18), (0, y, .8), .06, 8, tint=SILVER), rod(m, "steel", (0, y, .8), (0, y, 1.15), .19, 12, tint="#4f6a7a"), rod(m, "steel", (0, y, 1.0), (.24, y, 1.0), .12, 10, tint=CREAM)
        tube(m, "rubber", [(s * .3, .3, .7), (s * .5, .36, .5), (s * .52, .5, .26), (s * .45, .9, .22), (s * .3, 1.3, .22), (s * .28, 1.6, .5), (s * .2, 1.7, .95)], .035, 6, tint="black")
        beam(m, "steel", (.2, 1.7, .15), (.2, 1.7, 1.3), .06, .06, tint="#4a4f52")
        with m.at(mirror=s < 0):
            gangway(m)


def gangway(m):
    """From the steps at the street end to the height of a tanker's hatches, with the arm folded up beside it."""
    steel.walkway(m, (0, -2.4, 2.62), (0, .9, 2.62), .9, (-1, 1), 0., "#4a4f52", "yellow", (0,), plain=True)
    for y in (-2.1, .7):
        for a in (-.4, .4):
            beam(m, "steel", (a, y, .15), (a, y, 2.5), .07, .07, tint="#4a4f52")
    with m.at(0, 3.75, .0, turn=180):
        steel.stair(m, 2.62, 2.85, .8, (-1, 1), "#4a4f52", "yellow", plain=True)
    rod(m, "steel", (-.62, -1.3, 1.1), (-.62, -1.3, 4.2), .06, 8, tint=SILVER), rod(m, "steel", (-.62, -1.3, 3.1), (-.62, -1.3, 3.3), .1, 10, tint="charcoal")
    tube(m, "steel", [(-.62, -1.3, 3.2), (-.9, -.6, 3.45), (-1.0, .1, 3.35), (-1.02, .32, 3.1), (-1.02, .34, 2.5)], .05, 8, tint=SILVER), rod(m, "rubber", (-1.02, .34, 1.9), (-1.02, .34, 2.5), .065, 8, tint="black")


def yard(m):
    """Both sides of the rack: the keeper's cabin, the foam in drums, a skip of old hoses, sand in buckets, and weeds where the sweeper does not reach."""
    yard_more.cabin(m, 5., 2.6, 2.6, 16.4, 13.3, 0, 180, CREAM, NAVY, age=.6, plain=True)
    for k in range(6):
        yard_more.drum(m, -20.6 + .7 * (k % 3), 12.9 + .7 * (k // 3), 0, RED if k != 4 else ORANGE, plain=True)
    with m.at(-15.2, 12.9, 0):          # the shed for foam and blankets
        box(m, "gloss", (-1.5, -.7, .1), (1.5, .7, 2.0), .02, cut=1.5, tint=RED), beam(m, "seam", (0, -.9, 2.02), (0, .95, 2.2), 3.3, .04, up=(0, 0, 1), bevel=0, tint="#c9cfcc")
        with m.along((1.5, .7), (-1.5, .7)):
            box(m, "gloss", (.1, -.02, .2), (1.46, 0, 1.9), .005, hide="f", tint="#c33a35"), box(m, "gloss", (1.54, -.02, .2), (2.9, 0, 1.9), .005, hide="f", tint="#c33a35")
            signs_more.painted(m, "FOAM", 1.5, 1.35, .5, "heavy", "white", left=.97, y=-.024), box(m, "chrome", (1.56, -.07, .95), (1.6, -.02, 1.15), 0, tint="silver")
    for k in range(4):
        x = -12.9 + .42 * k
        lathe(m, "gloss", [(.1, 0), (.14, .28), (.15, .29), (.13, .24), (0, .24)], x, 12.4, 0, seg=10, tint=RED)
    for x, y in ((-7.4, 15.9), (7.4, 15.9), (-7.4, 8.9), (7.4, 8.9)):
        rod(m, "paint", (x, y, 0), (x, y, 1.), .1, 10, tint="yellow"), rod(m, "paint", (x, y, .6), (x, y, .75), .103, 10, end="none", tint="black")
    for a, b in (((-4.6, 9.), (-4.6, 16.4)), ((4.6, 9.), (4.6, 16.4))):
        yard_more.line(m, a, b, .12, .008, "yellow", .5)
    for x, y, size in ((0, 12.5, 2.2), (-.8, 10.2, 1.5), (3.9, 13., 1.3), (-4., 11.8, 1.2), (9., 11.4, 1.4)):
        yard_more.oil(m, x, y, .01, size)
    for x, y, w in ((-9.4, 11.3, 2.8), (10.6, 14.5, 2.2), (17.4, 2.2, 3.)):
        rooftop.puddle(m, x, y, .012, w, w * .6)
    site.cones(m, ((-5.2, 16.2, 0), (5.3, 16., 0), (1.2, 9.1, 0)), fallen=(2,)), household.coil(m, -11.2, 12.4, .02, .34)
    with m.along((11.4, 16.97), (6.2, 16.97)), m.at(2.6, 0, 1.45):
        signs.lettered(m, [("DEEP BREATHS ELSEWHERE", "heavy", "white", 0, .2, 4.6, .36), ("no flame, no phone, no flip-flops", "block", "white", 0, -.22, 4.4, .17)], 5., 1., tint=RED, rim="white", age=.5, back=True)
    for x, y in ((-20.8, 9.2), (20.9, 9.4), (20.6, 11.), (-22.4, -12.), (22.3, -3.), (-22.3, 2.)):
        with m.at(x, y, 0):
            gardens.tuft(m, "grass", [(0, 0, 0), (.4, .3, 0)], .4, 3)

"""What stands on the porches, on the roofs and round the back of the two barracks."""
import math

import numpy as np

from parts import animals, birds, cloth, fittings, furniture_light, gardens, household, household_more, lamps, military, props, rooftop, steel, wear
from parts.wear import stain
from shop.colour import tint as light
from shop.letters import flat, lay, moved
from shop.mesh import unit
from shop.solids import beam, box, lathe, plate, rod, tube

from . import fights_round as rounds
from . import fortress_walls as w

HALF, FRONT, BACK, EDGE, FLOOR, CEIL, ROOF = 7.5, 2.4, -4.2, 4.2, .1, 3.2, 3.45
TANK = (-3.75, -2.1, .8)          # where the water stands, and how wide


def rust_round(m, r, h, much):
    rounds._rust(m, r, h, much, 18)


def grime_round(m, r, h):
    """Dust and rain on a drum, from its top rim down."""
    wear.wrap(m, "streaks", [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.tau, 19)[:-1]], h - .03, h * .8, .6, closed=True)


def front():
    """The porch's back wall as a frame: x from the left end as one looks at it."""
    return (HALF, FRONT), (-HALF, FRONT)


def tank(m, paint):
    """The water tank on its ring of blocks; paint is what it looks like, as heights and colours from below."""
    x, y, r = TANK
    with m.at(x, y, ROOF):
        for k in range(8):
            a = math.tau * k / 8
            with m.at(.6 * math.cos(a), .6 * math.sin(a), 0, turn=math.degrees(a)):
                box(m, "cinder", (-.1, -.2, 0), (.1, .2, .12), .006)
        for z0, z1, tint in paint:
            lathe(m, "plastic", [(r, z0), (r, z1)], seg=26, tint=tint)
        top = paint[-1][1]
        lathe(m, "plastic", [(r, top), (r - .03, top + .03), (.3, top + .09), (.3, top + .13), (.27, top + .15), (0, top + .16)], seg=26, limit=40, tint=paint[-1][2])
        lathe(m, "plastic", [(0, .12), (r, .12)], seg=26, tint=paint[0][2])
        tube(m, "steel", fittings.bend([(r - .02, 0, .2), (r + .2, 0, .2), (r + .2, 0, .05), (r + .2, -1.9, .05), (r + .2, -2.47, .05), (r + .2, -2.47, -.5)], .07), .024, 7, tint="#8f938c")
        wrap_stains(m, r, top)


def wrap_stains(m, r, top):
    ring = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.tau, 27)[:-1]]
    wear.wrap(m, "streaks", ring, top, .7, .5, closed=True)


# north --------------------------------------------------------------------------------------------------------

def north(m):
    tank(m, [(.12, .98, "#4d5a46")])
    net(m)
    north_porch(m)
    north_back(m)
    with m.along((-HALF, FRONT), (-HALF, BACK)):
        w.stencil(m, "NORTE", 3.3, 2.15, (3.4, .8), w.BLACK, fade=.9), silhouettes(m)
    with m.along((HALF, BACK), (HALF, FRONT)):
        w.stencil(m, "B-1", 1.6, 2.2, (1.5, .75), w.BLACK, fade=.9)
        gardens.weeds(m, 6.4, .3, plain=True)


def silhouettes(m):
    """Three men painted on the end wall, and what practice has done to the middle one."""
    for k, x in enumerate((1.3, 3.3, 5.3)):
        body = np.array([(-.3, 0), (.3, 0), (.34, .5), (.3, .62), (.1, .68), (.13, .78), (.12, .92), (0, 1.), (-.12, .92), (-.13, .78), (-.1, .68), (-.3, .62), (-.34, .5)]) + (x, .5)
        flat(m, "wallpaint", [("#26292a", [[body]]), ("#d9d2bd", [[_ring(x, .95, .13)]]), (w.RED, [[_ring(x, .95, .05)]])], -.0095, fade=.94)
        w.marks(m, [(x + m.dice.normal(0, .16), .95 + m.dice.normal(0, .16)) for _ in range((3, 7, 2)[k])], 0, .14, "render")


def _ring(x, z, r):
    a = np.linspace(0, math.tau, 13)[:-1]
    return np.stack([x + r * np.cos(a), z + r * np.sin(a)], -1)


def net(m):
    """A net over tank and roof, pulled down over the front edge, so that from the air there is only a hill with a porch."""
    xs = np.concatenate([[-8., -7.93], np.linspace(-7.84, 7.84, 46), [7.93, 8.]])
    run = np.array([-4.75, -3.9, -3.1, -2.1, -1.1, -.2, .8, 1.8, 2.8, 3.7, 4.34, 4.46, 4.5])
    u, v = np.meshgrid(xs, run)
    z = np.full(u.shape, ROOF + .16)
    for x, y, high, slope in ((TANK[0], TANK[1], 1.38, .95), (3.8, -2.3, 1.2, .62), (4.4, .9, .9, .5), (-4.2, 1.9, .8, .5), (0, .2, .95, .5)):
        far = np.maximum(np.hypot(u - x, v - y) - .8 * (high > 1.3), 0)
        z = np.maximum(z, ROOF + high - slope * far)
    drop = .2 + .16 * np.sin(u[0] * 1.72 + .6) + .1 * np.sin(u[0] * 4.3) + m.dice.uniform(-.07, .1, len(xs))
    z[-3] = ROOF + .03
    z[-2], z[-1] = ROOF - .12 - drop * .4, ROOF - .16 - np.maximum(drop, .04)
    z -= np.clip(np.abs(u) - 7.84, 0, .1) * 2.4 * (1 + .5 * np.sin(v * 2.3)) + np.clip(np.abs(u) - 7.93, 0, 1) * 3 * (1 + .5 * np.sin(v * 3.1))
    p = np.stack([u, v + .05 * np.sin(u * 2.1), z + .03 * np.sin(u * 3.3 + v * 2.1)], -1)
    blotch = np.sin(u * 1.1 + 2) + np.sin(v * 1.6) + .8 * np.sin((u + v) * 1.9)
    paint = np.array([light(c) for c in ("#6f7044", "#a08f63", "#4b5433")])[np.digitize(blotch, (-.7, .8))].reshape(-1, 3) * 1.2
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[:, 12], axis=0), axis=1))])
    m.grid("camonet", p[::-1], uv=(np.stack([u, np.broadcast_to(far[:, None], u.shape)], -1) * 1.08)[::-1], tint=paint.reshape(*u.shape, 3)[::-1].reshape(-1, 3))
    tube(m, "rope", p[-1], .008, 4, end="none", tint="#8f8a66")
    for x, y, high in ((3.8, -2.3, 1.2), (4.4, .9, .9), (-4.2, 1.9, .8), (0, .2, .95)):
        rod(m, "bare", (x, y, ROOF), (x, y, ROOF + high - .02), .025, 7)


def north_porch(m):
    """Coats, helmets and boots in a row, the duty list, the board for fires, a bench where one waits to be shouted at."""
    with m.along(*front()):
        box(m, "paint", (9.7, -.03, 1.35), (11.9, -.002, 2.35), .004, tint="#d9cfae"), duty(m, 10.8, 1.85)
        for k in range(5):
            x = 9.75 + .48 * k
            helmet(m, x + .12, 2.5)
        beam(m, "bare", (9.5, -.03, 2.46), (12.1, -.03, 2.46), .12, .03, (0, -1, 0), .004)
        fire_board(m, 4.1, 1.5)
        w.lamp(m, 5.9, 2.72), w.lamp(m, 11.9, 2.84)
        w.cable(m, [(5.9, -.02, 3.0), (5.9, -.02, 3.1), (11.9, -.02, 3.1), (11.9, -.02, 3.1)])
    for k in range(5):
        props.prop(m, "boots", -4.55 + .46 * k, 2.62, FLOOR, 2, light=True)
    furniture_light.bench(m, 3.6, 2.75, FLOOR, 1.7, 0, "#66735e", back=False)
    military.crates(m, 1, 1, 2, 7.0, 3.05, FLOOR, 90, open=False, tins=1)
    for x in np.linspace(-7.3, 7.3, 21):          # whitewashed stones, a hand apart
        if min(abs(x + 5.75), abs(x - 5.45)) > .7:
            gardens.stone(m, (x, EDGE + .16, .05), .1, "stone", "#efece2", plain=True)
    props.prop(m, "bucket", 5.95 + .95, 3.9, FLOOR, 0, light=True, tint=w.RED)
    flat_mats(m)


def flat_mats(m):
    for x in (-5.75, 5.45):
        household.door_mat(m, x, 2.9, FLOOR, .95, .55, "#6d6a52", "#3b3d33")


def helmet(m, x, z):
    """A steel helmet on its peg."""
    with m.at(x, -.13, z, tip=18):
        lathe(m, "steel", [(.155, -.01), (.15, .03), (.135, .09), (.09, .14), (0, .16)], seg=12, limit=50, tint="#5b6650", vary=.08), lathe(m, "iron", [(0, .1), (.12, .05), (.15, -.01), (.156, -.01)], seg=12, tint="#2f332d")


def duty(m, x, z):
    """The duty list, ruled by hand. One name does most of the nights."""
    flat(m, "gloss", [("#28323a", moved(lay("TURNOS DE NOCHE", "plain", .1, fine=.1), x, z + .38))], -.0315)
    with m.at(0, -.0305, 0):
        rows = (("LUN", "CHUCHO"), ("MAR", "CHUCHO"), ("MIE", "EL FLACO"), ("JUE", "CHUCHO"), ("VIE", "CHUCHO"), ("SAB", "CHUCHO"), ("DOM", "NADIE"))
        for k, (day, who) in enumerate(rows):
            at = z + .22 - .095 * k
            flat(m, "gloss", [("#28323a", moved(lay(day, "plain", .05, fine=.15), x - .75, at)), (w.RED if who == "NADIE" else "#3f5f8a", moved(lay(who, "marker", .062, fine=.12), x - .2, at))], -.001)
        box(m, "plastic", (x + .35, -.004, z - .3), (x + .8, 0, z + .28), 0, tint="#e6e1d2"), flat(m, "gloss", [("#a8332b", moved(lay("SE|BUSCA|GATO", "heavy", fit=(.36, .4), fine=.08), x + .575, z + .02))], -.0055)


def fire_board(m, x, z):
    """Red board, with what one needs for a fire: an axe, a spade, a hook for the bucket that is a flower pot now."""
    box(m, "paint", (x - .62, -.03, z - .6), (x + .62, 0, z + .5), .004, tint=w.RED), flat(m, "gloss", [(w.CREAM, moved(lay("FUEGO", "block", fit=(.8, .14)), x, z + .38))], -.0315)
    with m.at(x - .38, -.05, z - .5):
        rod(m, "varnish", (0, 0, 0), (0, 0, .78), .016, 7), plate(m, "steel", [(-.03, .66), (.03, .66), (.03, .78), (-.03, .78), (-.16, .84), (-.16, .6)], .025, y=-.012, tint="#8d938e")
    props.hang(m, "spade", x, z - .08, -.03, light=True, size=.8)
    household.extinguisher(m, x + .38, -.03, z - .12)


def north_back(m):
    """A trough of taps under a shelf of mirrors, towels on their hooks, a slatted floor; the ladder to the roof."""
    with m.along((-HALF, BACK), (HALF, BACK)):
        box(m, "cement", (2.2, -.62, .62), (6.0, -.5, .95), .012, tint="#c6bfb0"), box(m, "cement", (2.2, -.5, .62), (6.0, 0, .7), .012, hide="f", tint="#a9a296")
        for x in (2.19, 5.89):
            box(m, "cement", (x, -.63, -.2), (x + .12, 0, .96), .012, hide="fb", tint="#c6bfb0")
        tube(m, "steel", [(2.1, -.06, 1.16), (6.1, -.06, 1.16)], .018, 7, tint="#8f938c")
        for x in np.linspace(2.6, 5.6, 5):
            tube(m, "brass", fittings.bend([(x, -.06, 1.16), (x, -.2, 1.16), (x, -.2, 1.06)], .03), .013, 6, tint="#a98c4a"), stain(m, "drip", x, 1.1, .2, .4, .6)
        pallets = np.arange(2.1, 6.2, .14)
        for x in pallets:
            beam(m, "dock", (x, -1.05, .09), (x, -.65, .09), .1, .03, None, 0, vary=.12)
        for y in (-.72, -.98):
            beam(m, "dock", (2.05, y, .04), (6.2, y, .04), .08, .08, None, 0)
        for k, x in enumerate((2.8, 3.24, 3.68)):
            cloth.towel(m, x, -.14, 2.06, w=.34, front=m.rnd(.5, .66), back=.4, tint=("#d9d2bf", "#8fa39a", "#d9d2bf")[k], stripes=None)
        tube(m, "steel", fittings.bend([(2.54, 0, 2.06), (2.54, -.14, 2.06), (3.94, -.14, 2.06), (3.94, 0, 2.06)], .04), .012, 6, tint="#8f938c")
        steel.caged(m, ROOF, .42, .36, 9, .75, 14.5, 0, 0, "#8f8049", cage=False, plain=True)
        gardens.weeds(m, 2., .3, plain=True)
        household.gas_bottles(m, 12.1, 0, 0, 2, plain=True)


# south --------------------------------------------------------------------------------------------------------

def south(m):
    tank(m, [(.12, .3, "#c9a23a"), (.3, .9, "#a8332b"), (.9, 1.06, "#e2dac4")])
    label(m)
    south_porch(m)
    sunbathing(m)
    south_back(m)
    with m.along((-HALF, FRONT), (-HALF, BACK)):
        w.stencil(m, "SUR", 1.75, 2.4, (1.8, .8), w.BLACK, fade=.9), w.stencil(m, "aqui se duerme mejor", 4.35, 2.86, (2.3, .34), w.CREAM, font="marker", fade=.96, turn=4)
        gardens.weeds(m, 6.5, .8, plain=True)
        hoop(m, 4.6)
    with m.along((HALF, BACK), (HALF, FRONT)):
        gardens.weeds(m, 6.5, .7, plain=True)
        w.stencil(m, "B-2", 1.2, 2.5, (1.2, .6), w.BLACK, fade=.85)


def label(m):
    """FRIA: cold. The tank is the best-kept thing on the roof."""
    x, y, r = TANK
    letters = lay("FRIA", "western", fit=(1.5, .42))

    def over(q):
        a = math.pi / 2 - q[:, 0] / r
        n = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
        return n * (r + .008) + np.stack([0 * a, 0 * a, q[:, 1]], -1), n
    for turn in (0, 170):
        with m.at(x, y, ROOF + .6, turn=turn, mirror=False):
            flat(m, "gloss", [("#ecdfb8", [[line[:, ::1] * (1, 1) for line in word] for word in letters])], over=lambda q: over(q * (-1, 1)))


def south_porch(m):
    """A sofa out of a van, a television, a punch bag, weights cast in paint tins, half a drum with yesterday's fish on it."""
    with m.along(*front()):
        w.lamp(m, 5.9, 2.75, tint="#b8622f"), w.cable(m, [(5.9, -.02, 3.0), (5.9, -.02, 3.1), (11.9, -.02, 3.1), (11.9, -.02, 2.6)])
        props.hang(m, "dartboard", 11.9, 1.75, light=True)
        for k in range(14):
            w.marks(m, [(11.9 + m.dice.normal(0, .3), 1.75 + m.dice.normal(0, .25))], 0, .035, "render")
        stain(m, "soot", .6, 2.6, 1.3, 1.5, .8), stain(m, "soot", .5, 3.15, 1., .9, .7)
    fittings_line = [(-7.2, 3.9, 2.75), (-3.65, 3.9, 2.6), (0., 3.9, 2.75), (3.65, 3.9, 2.6), (7.2, 3.9, 2.75)]
    lamps.party_lights(m, fittings_line, .2, .55)
    van_seat(m, -3.1, 2.95)
    props.prop(m, "crate_wood", -2.2, 3.85, FLOOR, 185, light=True), props.prop(m, "tv", -2.2, 3.85, FLOOR + props.top("crate_wood"), 188, light=True)
    punch_bag(m, 1.9, 3.3), weights(m, 3.55, 3.15), grill(m, 6.85, 3.05)
    household.coolbox(m, -4.35, 2.8, FLOOR, 8, "#3f7a9a"), household.bottles(m, -4.0, 3.2, FLOOR, 5, .35, light=True)
    animals.dog(m, .45, 3.35, FLOOR, 200, "side", "tan")
    household_more.sandals(m, -5.0, 2.75, FLOOR, 30, "#3f7a9a"), props.prop(m, "boots", -6.9, 2.7, FLOOR, 50, light=True)


def van_seat(m, x, y):
    """The rear seat of a van, its stuffing out at one corner."""
    with m.at(x, y, FLOOR, turn=4):
        for s in (-.7, .7):
            box(m, "cinder", (s - .1, -.2, 0), (s + .1, .2, .19), .006)
        box(m, "plastic", (-.95, -.28, .19), (.95, .3, .4), .06, tint="#7c5a44"), box(m, "plastic", (-.9, -.2, .36), (-.02, .32, .5), .05, tint="#8a6650"), box(m, "plastic", (.02, -.2, .36), (.9, .32, .5), .05, tint="#8a6650")
        with m.at(0, -.24, .4, tip=14):
            box(m, "plastic", (-.93, -.1, 0), (-.01, .08, .58), .05, tint="#8a6650"), box(m, "plastic", (.01, -.1, 0), (.93, .08, .58), .05, tint="#7c5a44")
            for k in range(8):
                box(m, "plastic", (-.8 + .22 * k, .078, .08), (-.79 + .22 * k, .085, .5), 0, tint="#4f382b")
        cloth.dropped(m, .6, .05, .5, .5, .4, tint="#d9cfae", turn=20, n=6)


def punch_bag(m, x, y):
    """A sack filled with sand and bound with tape, on a chain from the slab. Somebody gave it a face."""
    fittings.chain(m, (x, y, CEIL), (x, y, 2.3), 0, .008, "iron", "#77786f")
    with m.at(x, y, .95, lean=2):
        lathe(m, "canvas", [(0, -.02), (.16, 0), (.19, .08), (.195, .5), (.185, .95), (.165, 1.08), (.06, 1.16), (0, 1.17)], seg=14, limit=50, tint="#8b4a36")
        for z, tint in ((.3, "#c9c3b2"), (.36, "#c9c3b2"), (.62, "#c9c3b2"), (.99, "#3a3a38")):
            lathe(m, "plastic", [(.1965, z), (.1975, z + .05)], seg=14, tint=tint)
        for k in range(4):
            a = math.tau * k / 4
            tube(m, "iron", [(.165 * math.cos(a), .165 * math.sin(a), 1.06), (0, 0, 1.36)], .005, 4, tint="#77786f")
        for s in (-1, 1):
            with m.at(s * .065, .188, .84, tip=-90):
                lathe(m, "gloss", [(.026, 0), (.026, .008), (0, .009)], seg=8, tint=w.CREAM)
        box(m, "gloss", (-.06, .186, .735), (.06, .197, .752), 0, tint=w.CREAM)


def weights(m, x, y):
    """A bench of planks and a bar with a paint tin of concrete cast on each end."""
    with m.at(x, y, FLOOR, turn=8):
        beam(m, "dock", (0, -.6, .43), (0, .55, .43), .3, .05, None, .006), beam(m, "canvas", (0, -.58, .465), (0, .53, .465), .28, .035, None, .015, tint="#3f4f6a")
        for b in (-.48, .42):
            box(m, "cinder", (-.1, b - .1, 0), (.1, b + .1, .4), .006)
        for s in (-.42, .42):
            beam(m, "iron", (s, -.5, 0), (s, -.5, .92), .05, .05, (0, 1, 0), 0, tint="#5a4a3f"), beam(m, "iron", (s, -.5, .92), (s, -.42, .99), .05, .04, None, 0, tint="#5a4a3f"), beam(m, "iron", (s, -.75, .02), (s, -.2, .02), .05, .04, None, 0, tint="#5a4a3f")
        rod(m, "iron", (-.85, -.47, .97), (.85, -.47, .97), .015, 8, tint="#8b857a")
        for s in (-1, 1):
            tin(m, (s * .62, -.47, .97), ("#c9b27a", "#4f7f9a")[s > 0], s)
    for k, (a, b) in enumerate(((.75, .45), (.95, .1))):
        with m.at(x + a, y + b, FLOOR + .085, turn=40 + 50 * k):
            rod(m, "iron", (-.16, 0, 0), (.16, 0, 0), .014, 7, tint="#8b857a"), tin(m, (.13, 0, 0), "#a8463a", 1, .085), tin(m, (-.13, 0, 0), "#a8463a", -1, .085)


def tin(m, at, tint, s, r=.125):
    """A paint tin full of concrete, its axis along x."""
    with m.at(*at, lean=90 * s):
        lathe(m, "steel", [(0, 0), (r, 0), (r + .003, .008), (r, .016), (r, r * 1.5), (r - .008, r * 1.5)], seg=14, limit=40, tint=tint), lathe(m, "cement", [(r - .002, r * 1.49), (0, r * 1.5)], seg=14, limit=70)


def grill(m, x, y):
    """Half an oil drum on a frame of bars, a grate from a fridge, embers, fish heads for the cat."""
    with m.at(x, y, FLOOR, turn=90):
        for a in (-.36, .36):
            for s in (-1, 1):
                beam(m, "rust", (a, s * .3, 0), (a, s * .24, .72), .035, .035, (0, 1, 0), 0)
        q = np.linspace(0, math.pi, 12)
        for r, flip in ((.29, 1), (.28, -1)):
            ring = np.stack([0 * q, -r * np.cos(q), .74 - r * np.sin(q)], -1)
            m.grid("rust", np.stack([ring + (-.44, 0, 0), ring + (.44, 0, 0)])[::flip], tint="#8a7264")
        for s in (-1, 1):
            shape = [(r_ * np.cos(t), .74 - .29 * np.sin(t)) for r_, t in zip([.29] * 9, np.linspace(0, math.pi, 9))]
            with m.at(s * .44, 0, 0, turn=90):
                plate(m, "rust", shape[::-1], .012, y=-.006, tint="#8a7264")
            m.quads("rust", [[(-.44, s * .29, .74), (-.44, s * .28, .74), (.44, s * .28, .74), (.44, s * .29, .74)][::s]], tint="#8a7264")          # how thick the steel is
        m.quads("led", [[(-.4, -.2, .6), (.4, -.2, .6), (.4, .2, .6), (-.4, .2, .6)]], tint="#7a2410")
        for k in range(18):
            box(m, "rubber", lo := (m.rnd(-.4, .34), m.rnd(-.2, .14), .595), np.add(lo, (.07, .06, .04)), .008, tint="#4a4542")
        for b in np.linspace(-.25, .25, 9):
            rod(m, "iron", (-.45, b, .755), (.45, b, .755), .005, 4, tint="#4c463f")
        for k in range(3):
            fish(m, -.25 + .24 * k, .0, .77)
        cloth.towel(m, .2, -.27, .74, w=.3, front=.25, back=.2, tint="#d9cfae")


def fish(m, x, y, z):
    with m.at(x, y, z, turn=m.rnd(70, 110)):
        outline = [(-.17, 0), (-.1, .035), (0, .045), (.1, .03), (.15, .0), (.1, -.03), (0, -.045), (-.1, -.035)]
        p = np.array([(a, b, 0.) for a, b in outline] + [(0, 0, .03)])
        n = unit(np.array([(a * 2, b * 6, .4) for a, b in outline] + [(0, 0, 1.)]))
        m.put("gloss", p, [((k + 1) % 8, k, 8) for k in range(8)], n, tint="#9a6a42")


def sunbathing(m):
    """Two cots carried up for the sun, a parasol folded, a dish that gets one channel, a bucket of ice gone warm."""
    for k, (x, turn, tint) in enumerate(((2.2, 8, "#c9a24a"), (3.6, -6, "#3f8f96"))):
        furniture_light.sunbed(m, x, 1.6, ROOF + .01, turn, pad=tint, tint="#4c5350", up=34, towel=("#d9618a", "#e2dac4")[k])
    household.pail(m, 2.95, 2.1, ROOF + .01, 20, "#d8d2c2", full="#8fb0b4"), household.bottles(m, 3.0, 1.5, ROOF + .01, 3, .2, light=True)
    with m.at(5.9, -2.7, ROOF):
        rooftop.dish(m, .46, on="tar")
    props.prop(m, "fan", -1.2, .4, ROOF + .01, 30, light=True)
    for k, (x, y) in enumerate(((-6.4, 2.9), (-5.9, 3.2), (-6.2, 3.35))):
        props.prop(m, "tyre", x, y, ROOF + .01, 40 * k, light=True)


def hoop(m, x):
    """The ring of a barrel for a basket."""
    box(m, "paint", (x - .5, -.05, 2.0), (x + .5, -.02, 2.7), .004, tint="#d8c8a8"), fittings.loop(m, "rust", [(x + .23 * math.cos(t), -.3 + .23 * math.sin(t), 2.2) for t in np.linspace(0, math.tau, 17)[:-1]], .012, 6)


def south_back(m):
    """A goal painted on the wall, the marks of ten thousand shots, bins nobody empties, hens in a cage of bed springs, trousers on a line."""
    with m.along((-HALF, BACK), (HALF, BACK)):
        bars = [(6.3, .38, 6.42, 2.5), (.5, .38, .62, 2.5), (.5, 2.5, 6.42, 2.62)]
        flat(m, "wallpaint", [(w.CREAM, [[np.array([(a, b), (c, b), (c, d), (a, d)])] for a, b, c, d in bars])], -.0095, fade=.94)
        for _ in range(22):
            x, z = m.rnd(.9, 6.1), m.rnd(.9, 2.45)
            if z < 1.15 or z > 2.45 or not (1.1 < x < 2.7 or 3.9 < x < 5.5):                # none on the glass of the two windows
                stain(m, "blot", x, z, .24, .24, .55)
        props.prop(m, "ball", 5.2, -1.3, .0, 0, light=True)
        steel.caged(m, ROOF, .42, .36, 9, .75, 14.5, 0, 0, "#8a5a3c", cage=False, plain=True)
    for k, (x, y, turn) in enumerate(((3.9, BACK - .45, 170), (4.6, BACK - .5, 190))):
        props.prop(m, "bin_rusty", x, y, 0, turn, light=True)
    props.pile(m, ["binbag", "binbag", "carton", "crate_plastic", "binbag"], 5.6, BACK - .55, 0, 1.3, .8, light=True)
    birds.hen(m, 2.3, BACK - .6, 0, 40, "pecking"), birds.cock(m, 3.1, BACK - .75, 0, 200, "crowing")

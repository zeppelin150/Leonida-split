"""What people have put in and round the Old Costume House: the dancers, banners, signs, lamps and green in front, and benches in the porch."""
import numpy as np

from parts import gardens, plants, props
from parts.signs_more import flag, notice
from shop.solids import beam, floor, lathe, rod, tube

from .lm_brick_guard_palms import coconut
from .lm_brick_house_banners import banner, easel, fan, hat, name
from .lm_brick_house_dolls import dancers
from .lm_brick_house_yard import back, hat_boxes, storeroom
from .lm_brick_plan import BB, BF, BX, FLOOR, GRANITE, LANDING, PF, PX, VF, VX
from .lm_brick_work import plate, streetlamp, up

IRON = "#23262a"


def life(m):
    front(m)
    lawn(m, 1), lawn(m, -1)
    flank(m, 1, ("areca", "croton", "hibiscus"))
    flank(m, -1, ("fanpalm", "seagrape", "croton"))
    for x, y, high, lean, reach in ((15., 7.35, 10.2, (-.5, .4), 3.7), (-16.42, -7.9, 8.6, (-.4, .3), 2.6)):          # one before the porch's corner and one behind it, both clear of its eaves
        with m.at(x, y):
            coconut(m, high, lean, 20, reach)
    loggia(m)
    back(m)
    storeroom(m)


# in front -------------------------------------------------------------------------------------------------------------------

def front(m):
    """Two long banners between the tall windows, the globe over the middle arch, rails down the steps, and palms in pots on the blocks."""
    with m.along((VX, VF), (-VX, VF)):
        banner(m, VX - 2.175, up(171), "#2c5a8c", "cream", "HATS OF|THE GULF", "ALL OF THEM", hat())
        banner(m, VX + 2.175, up(171), "#ead9a8", "#7a2a22", "SILK|AND SALT", "TILL IT RAINS", fan())
        globe(m, VX, up(87.5))
    for x in (-1.2, 1.2):
        handrail(m, x)
    for s in (-1, 1):
        with m.at(s * (VX - .28), VF + .32, FLOOR + .3 - .02):
            gardens.potted(m, "areca" if s > 0 else "fern", "clay", .5, .46)
    with m.at(4.1, 11.3, 0, turn=180 - 14):
        easel(m)


def globe(m, x, z):
    """A milk-glass globe on a bent iron arm."""
    with m.at(x, 0, z, tip=90):
        lathe(m, "iron", [(.1, 0), (.1, .02), (.04, .05), (0, .05)], seg=12, tint=IRON)
    tube(m, "iron", [(x, -.03, z), (x, -.25, z + .1), (x, -.45, z + .12), (x, -.52, z + .05), (x, -.52, z - .0)], .02, 7, tint=IRON)
    lathe(m, "iron", [(.06, -.03), (.085, 0), (.085, .03), (.03, .07), (.02, .12)], x, -.52, z - .02, 12, tint=IRON)
    lathe(m, "lamp", [(.0, -.37), (.1, -.35), (.17, -.28), (.19, -.19), (.17, -.1), (.08, -.02)], x, -.52, z, 16, tint="white")


def handrail(m, x):
    """An iron rail down the grand steps, worn bright where hands slide."""
    top, foot = np.array([x, VF + .25, FLOOR]), np.array([x, VF + 2.95, LANDING])
    way = foot - top
    rod(m, "iron", top + (0, -.1, .92), foot + (0, .12, .92), .022, 7, tint=IRON)
    rod(m, "iron", top + (0, 0, .5), foot + (0, 0, .5), .014, 6, tint=IRON)
    for t in (0, .5, 1):
        p = top + way * t
        rod(m, "iron", p - (0, 0, .2), p + (0, 0, .92), .02, 7, tint=IRON)
        lathe(m, "iron", [(.05, 0), (.05, .015), (.02, .03)], p[0], p[1], p[2], 8, tint=IRON)


def border(m, x0, x1, y0, y1):
    """A bed of dark earth with an edging of bricks laid on their sides."""
    floor(m, "soil", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .09, cut=1.3)
    for a, b in (((x1 + .11, y1), (x0 - .11, y1)), ((x0, y1 - .115), (x0, y0)), ((x1, y0), (x1, y1 - .115))):
        beam(m, "brick", (*a, .04), (*b, .04), .22, .2, bevel=.015, cut=2., tint="#e08a72")


def grass(m, x0, x1, y0, y1):
    """Grass as far as the pavement, with a low kerb of granite round it."""
    floor(m, "lawn", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .06, cut=1.7)
    for a, b in (((x0 - .06, y0), (x0 - .06, y1 + .12)), ((x0, y1 + .06), (x1, y1 + .06)), ((x1 + .06, y1 + .12), (x1 + .06, y0))):
        beam(m, "stone", (*a, 0), (*b, 0), .12, .2, bevel=.015, cut=2.4, tint=GRANITE, vary=.04)


def lawn(m, s):
    """The ground before one side of the porch: a clipped hedge in its bed, and then the dancers on one side, the name of the house and the flag on the other."""
    border(m, *sorted((s * (VX + .65), s * (PX + .05))), PF + .12, PF + (1.6 if s > 0 else 3.6))
    grass(m, *sorted((s * (VX + .55), s * (PX + .15))), PF + (1.72 if s > 0 else 3.72), 11.72)
    near = PX - 2.6 if s > 0 else VX + 1.                                    # none behind the dancers; a simple one behind the sign
    plants.hedge(m, (s * near, PF + .95), (s * (PX - .3), PF + .95), 1.15, .9, "glossy", plain=s < 0)
    if s > 0:
        with m.at(VX + 1.45, PF + .95, .08, turn=40):
            plants.areca(m, 2.7, 6, plain=True)
        with m.at(11.1, 9.75, 0, turn=180):
            dancers(m)
        with m.at(11.1, 11.43, .14, turn=180):
            plate(m, "SATURDAY NIGHT, 1901", 1.9, .2, ink="#3a2a10", tint="gold", stuff="brass")
        return
    with m.at(-9.9, 10.5, 0, turn=180 + 6):
        name(m)
    flag(m, "flag_hueso", 1.25, -14.1, 10.4, 0, 9., True)
    with m.at(-9.9, 9.15, .08):
        for x, kind, wide in ((-4.6, "ixora", .8), (-3.3, "croton", .8), (-.9, "ixora", .8), (.6, "croton", 1.), (1.8, "hibiscus", .9)):
            with m.at(x, m.rnd(-.15, .15)):
                plants.bush(m, kind, wide, wide * .95, plain=x < 1)          # all but the one by the flag stand behind the sign or the lamp
    with m.at(-12., 9.1, .08):
        plants.fanpalm(m, 1.8, 22, trunk=.9, plain=True)
    with m.at(-8.75, 9.05):
        coconut(m, 11.4)
    streetlamp(m, -7.3, 11.2, tint="#50565a")


def flank(m, s, kinds):
    """Beds along one side of the house, before and behind its stairs, planted between the cellar's openings so that these keep their light."""
    tall, *low = kinds
    with m.at(turn=-90 * s):
        for y0, y1 in ((-.3, 6.2), (-10.2, -3.6)):
            border(m, *sorted((-s * y0, -s * y1)), PX + .12, PX + 1.2)
    for k, y in enumerate((-9.7, -7., -4.3, .4, 3.1, 5.9)):
        with m.at(s * (PX + .68), y + m.rnd(-.15, .15), .08, turn=m.rnd(0, 360)):
            if k == 0:
                plants.banana(m, 3.4, plain=True)
            elif k not in (1, 4):
                plants.bush(m, low[k % 2], m.rnd(1.15, 1.45), m.rnd(1.1, 1.5), plain=True)
            elif tall == "areca":
                plants.areca(m, 2.9, 6, plain=True)
            else:
                plants.fanpalm(m, 2., 22, trunk=m.rnd(.6, 1.), plain=True)


# in the porch -------------------------------------------------------------------------------------------------------------------

def loggia(m):
    """Benches, pots, pictures in frames and lamps."""
    for x in (-4.6, 4.6):
        props.prop(m, "bench", x, BF + .45, FLOOR + .006, turn=0, size=1.25, tint="#8f8272")
    hat_boxes(m, 5.45, BF + .5, FLOOR, ("coral", "seafoam", "butter"))
    for s in (-1, 1):
        with m.at(s * 1.72, BF + .42, FLOOR):
            gardens.potted(m, "snake", "concrete", .46, .5)
        with m.at(s * (BX - 1.1), BF + .5, FLOOR):
            gardens.potted(m, m.pick(("monstera", "fern")), "clay", .5, .46)
    for a, b, spots in (((BX, BF), (-BX, BF), ((5.95, "poster_regatta"), (2 * BX - 6.1, "poster_music"))), ((BX, BB), (BX, BF), ((6.9, "poster_domino"),))):
        with m.along(a, b, FLOOR):
            for x, piece in spots:
                notice(m, piece, x, 1.75, .62, "frame")
    chairs(m)
    for x, y in ((0, 5.7), (-9.2, 4.9), (9.2, 4.9), (-13.6, -1.8), (13.6, -1.8), (-7.6, -8.4), (7.6, -8.4)):
        porch_lamp(m, x, y, up(93) - (.16 if abs(x) > 1 else 0))


def chairs(m):
    """The same chair stands by both side doors, but only one of them belongs to the museum."""
    left, right = ((BX, BB), (BX, BF)), ((-BX, BF), (-BX, BB))
    for s, wall, at, y, text, small in ((1, left, 3.15, BB + 3.15, "EXHIBIT 14", "A CHAIR"), (-1, right, 3.05, BF - 3.05, "NOT AN EXHIBIT", "PLEASE SIT")):
        props.prop(m, "chair_cafe", s * (BX + .62), y, FLOOR, turn=-s * 84, light=True)
        with m.along(*wall, FLOOR), m.at(at, 0, 1.66):
            plate(m, text, .6, .3, "block", "oxblood", "cream", small)


def porch_lamp(m, x, y, z):
    """An opal bowl under the porch's ceiling."""
    lathe(m, "brass", [(.09, -.0), (.09, -.03), (.03, -.05), (.03, -.13)][::-1], x, y, z, 8, tint="gold")
    lathe(m, "lamp", [(.0, -.3), (.1, -.285), (.17, -.19), (.15, -.13), (.03, -.12)], x, y, z, 12, tint="cream")

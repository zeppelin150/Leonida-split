"""Raised shop 01, Sunny Side: swimwear, souvenirs, boards to hire. Yellow boards under a turquoise roof, a striped awning, and a pair of sunglasses for a giant."""
import numpy as np

from parts import beach, fittings, gardens, household, roofs, signs, signs_more, trades, walls, wear
from parts.rooftop import split
from parts.shopfront import display, front
from parts.steel_more import steel_door
from parts.windows import Window, awning
from shop.order import model
from shop.solids import beam, box, lathe, plate, rod

from .services_bits import carton
from .services_raised import BACK, FLOOR, FRONT, SIDE, base, store
from .services_strip import lath, seams

YELLOW, AQUA, CORAL, WHITE = "#f0c64f", "#3fa7a3", "#e8644c", "#fbf5e6"
EAVES, RISE, FOOT = 6.38, 1.72, FLOOR - .05


@model("cayo_raised_shop_{:02d}", (1,), dirt=.95)
def swim(m, n):
    """Everything a visitor forgot to pack."""
    base(m, WHITE, "#8fb9b6", WHITE, "cross")
    street_side(m)
    flanks(m)
    rear(m)
    with m.at(0, (FRONT + BACK) / 2, 0, turn=90):
        roofs.gable(m, FRONT - BACK, 2 * SIDE, EAVES, RISE, roofs.Style("crimp", tint="#58b3ae", under="white", age=.45, trim=WHITE, plain=True), over=.45, rake=.5)
    glasses(m)
    goods(m)
    below(m)


def street_side(m):
    """A shop front between two show windows, the awning, and the name across the gable."""
    with m.along((SIDE, FRONT), (-SIDE, FRONT)):
        mid = SIDE
        holes = [(mid - 2.604, FLOOR, mid + 2.604, FLOOR + 2.404), (.55, FLOOR + .5, 2.95, FLOOR + 2.3), (2 * SIDE - 2.95, FLOOR + .5, 2 * SIDE - .55, FLOOR + 2.3)]
        walls.siding(m, walls.gable(2 * SIDE, EAVES - FOOT, RISE - .02, FOOT), holes, YELLOW, age=.35, spots=3)
        with m.at(0, -.022, 0):
            walls.reveals(m, holes[:1], .165, "gloss", AQUA)
        with m.at(mid, 0, FLOOR):
            front(m, 5.2, 2.4, goods=("tee", "sunhat", "shoes"), room="shop", trim=AQUA, riser=.45, tint=AQUA, cards=("open",)), seams(m, 5.2, 2.4, AQUA, False)
            for s in (-1, 1):
                box(m, "gloss", (s * 2.66 - .055, -.048, 0), (s * 2.66 + .055, 0, 2.51), .006, hide="fb", cut=2., tint=WHITE)
            box(m, "gloss", (-2.6, -.046, 2.4), (2.6, 0, 2.51), .006, hide="f", cut=2., tint=WHITE)
        for x, things in ((1.75, ("sunhat", "necklace")), (2 * SIDE - 1.75, ("tee", "sunhat"))):
            with m.at(x, 0, FLOOR + .5):
                with m.at(0, -.022, 0):
                    walls.reveals(m, [(-1.2, 0, 1.2, 1.8)], .022, "gloss", AQUA)          # up to the trim; the window brings the rest
                display(m, 2.4, 1.8, "shop", AQUA, .08, goods=things, lights=False), lath(m, 2.4, 1.8, AQUA)
            for s in (-1, 1):
                box(m, "gloss", (x + s * 1.25 - .05, -.04, FLOOR + .42), (x + s * 1.25 + .05, 0, FLOOR + 2.38), .006, hide="f", tint=WHITE)
        for x in (.06, 2 * SIDE - .06):
            box(m, "gloss", (x - .06, -.045, FOOT), (x + .06, 0, EAVES), .006, hide="fb", cut=2., tint=WHITE)
        awning(m, 2 * SIDE - .3, 1.5, .5, CORAL, WHITE, .31, .2, .03, mid, FLOOR + 2.93, -.03)
        with m.at(mid, -.03, 6.96):
            signs.lettered(m, [("SUNNY SIDE", "heavy", WHITE, 0, .1, 4.5, .5), ("swimwear - souvenirs - boards", "script", "#ffe08a", 0, -.25, 3.9, .17)], 5.1, .86, tint=AQUA, rim=WHITE, age=.15)
        for s in (-1, 1):
            fittings.gooseneck(m, mid + 1.6 * s, -.03, 7.5, plain=True, tint="white", lights=s > 0)
        wear.band(m, "streaks", .2, 2 * SIDE - .2, EAVES + .2, .6, .5, -.024)


def glasses(m):
    """Sunglasses three metres wide on the tip of the gable: dark lenses, a coral frame, arms that run back along the ridge. Gulls like the bridge."""
    with m.along((1.7, FRONT + .62), (-1.7, FRONT + .62)), m.at(1.7, 0, 8.32, tip=4):
        for s in (-1, 1):
            turn = np.linspace(0, 2 * np.pi, 25)
            ring = np.stack([.72 * np.sign(np.cos(turn)) * np.abs(np.cos(turn)) ** .8, .50 * np.sign(np.sin(turn)) * np.abs(np.sin(turn)) ** .8 - .04 * np.cos(2 * turn)], -1)
            outer = [(s * .78 + 1.0 * p, q) for p, q in ring[:-1]]
            inner = [(s * .78 + .8 * p, .78 * q) for p, q in ring[:-1]]
            rims(m, outer, inner)
            with m.at(s * 1.5, .06, .16):
                beam(m, "gloss", (0, 0, 0), (s * .02, 1.5, -.02), .07, .13, tint=CORAL), beam(m, "gloss", (s * .02, 1.5, -.02), (-s * .12, 2.1, -.3), .07, .12, tint=CORAL)
        beam(m, "gloss", (-.2, .0, .16), (.2, .0, .16), .14, .12, up=(0, -1, 0), tint=CORAL)
        for x in (-.78, .78):
            beam(m, "steel", (x, .1, -.45), (x * .6, .5, -.9), .05, .05, tint="charcoal")


def rims(m, outer, inner):
    """One lens: a thick rim between two outlines, dark glass in it that holds the sky."""
    plate(m, "gloss", outer, .14, [inner[::-1]], y=-.07, tint=CORAL)
    plate(m, "gloss", inner, .03, y=-.015, tint="#1d3a46")
    x = float(np.mean([p[0] for p in inner]))
    for k, w in ((-.16, .07), (-.02, .03)):          # a painted gleam
        m.quads("gloss", [[(x + k - .16, -.018, -.16), (x + k - .16 + w, -.018, -.16), (x + k + .1 + w, -.018, .2), (x + k + .1, -.018, .2)]], tint="#9fd3d6")


def flanks(m):
    """Both long sides: louvred windows, and towards the town a wave with a turtle in it."""
    long = FRONT - BACK
    for s, a, b in ((1, (SIDE, BACK), (SIDE, FRONT)), (-1, (-SIDE, FRONT), (-SIDE, BACK))):
        with m.along(a, b):
            things = [(x, Window(.9, 1.2, "jalousie", trim=WHITE, plain=True, room="shade")) for x in ((1.6, 8.8) if s > 0 else (1.6, 5., 8.6))]
            walls.siding(m, [(0, FOOT), (long, FOOT), (long, EAVES), (0, EAVES)], [u.hole(x, FLOOR + .9) for x, u in things], YELLOW, age=.55, spots=3)
            for x, u in things:
                with m.at(x, 0, FLOOR + .9):
                    u.draw(m)
            for x in (.06, long - .06):
                box(m, "gloss", (x - .06, -.045, FOOT), (x + .06, 0, EAVES), .006, hide="fb", cut=2., tint=WHITE)
            if s > 0:
                with m.at(0, -.002, 0):          # clear of the flakes of the boards' own paint
                    signs_more.mural(m, "turtle", 5.2, FLOOR + 1.4, 2.7, .95, laps=(FOOT, .115))
            else:
                fittings.meter(m, long - .7, 0, FLOOR + 1.3, top=EAVES, foot=FLOOR - .25, plain=True, head=False)


def rear(m):
    """A loading door with nothing under it, and the arm that hoists the cartons up to it."""
    wide = 2 * SIDE
    with m.along((-SIDE, BACK), (SIDE, BACK)):
        wall = Window(1., .7, "slider", trim=WHITE, plain=True, room="boxes")
        walls.siding(m, walls.gable(wide, EAVES - FOOT, RISE - .02, FOOT), [wall.hole(2.4, FLOOR + 1.3)], "#e3bd55", age=.7, spots=4)
        with m.at(2.4, 0, FLOOR + 1.3):
            wall.draw(m)
        for x in (.06, wide - .06):
            box(m, "gloss", (x - .06, -.045, FOOT), (x + .06, 0, EAVES), .006, hide="fb", cut=2., tint=WHITE)
        with m.at(SIDE, -.02, 0):
            steel_door(m, 0, FLOOR, 1.25, 2.1, tint=CORAL, sign=False)
            beam(m, "steel", (0, .02, 7.1), (0, -.85, 7.1), .1, .14, tint="charcoal"), beam(m, "steel", (0, 0, 6.5), (0, -.6, 7.05), .06, .06, tint="charcoal")
            rod(m, "steel", (0, -.72, 6.72), (0, -.72, 7.04), .07, 8, tint="rust"), rod(m, "rope", (0, -.72, 2.5), (0, -.72, 6.75), .012, 5)
            with m.at(0, -.72, 1.75, turn=12):
                carton(m, -.35, -.25, .0, .35, .25, .5, hung=True), carton(m, -.27, -.2, .503, .2, .2, .82)
                for t in (0, 90):
                    with m.at(turn=t):
                        beam(m, "rope", (-.2, 0, .8), (0, 0, 1.0), .02, .01), beam(m, "rope", (.2, 0, .8), (0, 0, 1.), .02, .01)
        for x in (9.3, 10.4):
            split(m, x, FLOOR + .5, drop=.7)
        wear.band(m, "streaks", 0, wide, EAVES, 1.1, .7, -.024)


def goods(m):
    """The deck is the best shelf they have."""
    z = FLOOR
    trades.clothes_rail(m, 3.3, 4.75, z, 0, 1.3, "dress"), trades.clothes_rail(m, -3.6, 4.75, z, 0, 1.3, "shirt", ("coral", "aqua", "butter", "white"))
    beach.inflatable(m, -5.2, 6.15, z, 25, "duck", size=1.05)
    for k, (x, tints) in enumerate(((-2.2, ("coral", "white")), (-.2, ("aqua", "white")), (1.9, ("yellow", "royal")))):
        beach.swim_ring(m, x, 6.98 + .02 * k, z + .62, 0, .36, .1, tints, tip=90)
    beach.beach_ball(m, 4.3, 6.35, z), beach.surfboard(m, -6.02, 4.3, z, 180, 2., "cream", CORAL, rise=82)
    with m.at(-1.65, 4.5, z):
        for k in range(3):
            box(m, "gloss", (-.35, -.18 + .1 * k, .0), (.35, -.08 + .1 * k, .9 - .22 * k), 0, hide="b", tint=(AQUA, WHITE, AQUA)[k])
    with m.at(.95, 4.55, z):
        gardens.potted(m, "hibiscus", "glazed", .42, tint="teal", plain=True)


def below(m):
    """Boards to hire beside the stair, kayaks hung up under the beams, the store."""
    with m.at(3.3, 6.95, 0):
        beach.board_rack(m, 0, -.35, 0, 0, tint=WHITE, looks=(("cream", "coral", "stripe"), ("aqua", "white", "dipped"), ("yellow", "#a8713c", "line")))
    beach.kayak(m, -4.2, .0, 2.35, 90, tint="yellow", second="orange")
    for y in (-.9, .9):
        with m.at(-4.2, y, 0):
            for s in (-1, 1):
                rod(m, "rope", (s * .42, 0, 2.38), (s * .42, 0, 3.2), .01, 4)
            beam(m, "rope", (-.42, 0, 2.36), (.42, 0, 2.36), .04, .01)
    x0, x1, y0, y1 = store(m, walls.battened, "#63b0ab", WHITE)
    with m.along((x1, y1), (x0, y1)), m.at(1.2, -.045):
        steel_door(m, 0, 0, .9, 2.05, tint=CORAL)
        signs_more.notice(m, "no_parking", 1.5, 1.7, .34)
    with m.along((-4.9, 6.84), (-7.3, 6.84)):
        signs.planks(m, ("SWIMWEAR", "SHELLS", "ICE WATER"), 1.0, .2, 1.2, 2.2, ("coral", "aqua", "yellow"))
    fittings.tube_light(m, 0, -2.5, 3.22, 1.2, plain=True), fittings.tube_light(m, 3.9, 3.2, 3.22, 1.2, plain=True)
    household.gas_bottles(m, -1.7, -6.1, 0, 2, plain=True, cage=False)
    lathe_bin(m, 4.6, 6.4)


def lathe_bin(m, x, y):
    """A bin made of a drum, painted by a child."""
    lathe(m, "gloss", [(.28, 0), (.285, .3), (.3, .31), (.285, .33), (.285, .6), (.3, .61), (.285, .63), (.285, .88), (.26, .88), (.26, .6)], x, y, 0, seg=12, tint=AQUA)

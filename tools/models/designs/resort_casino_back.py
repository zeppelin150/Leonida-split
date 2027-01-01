"""Behind the casino, where no carpet lies: the deliveries, the coolers, the cooks' chairs, the window that buys watches, and the door marked for those who have finished, with a
bench for the bus in front of it."""
import numpy as np

from parts import fittings, furniture_light, household, lamps, machines, props, rooftop, signs, signs_more, steel
from parts.steel_more import roller, steel_door
from parts.walls import reveals
from parts.wear import stain
from parts.windows import Window
from shop.solids import box, panel, rod

from .resort_casino_side import half_bucket
from .resort_casino_plan import BACK, CROWN, GROUND, RED, SAND, WET, WIDE
from .resort_casino_wall import wall

LONG = 2 * WIDE
DOCK, LOSERS, PAWN, STAFF = 17., 44.5, 51., 29.


def back(m):
    holes = [(DOCK - 1.9, GROUND, DOCK + 1.9, 3.9), (DOCK + 3.1, GROUND, DOCK + 6.9, 3.9), (LOSERS - .9, GROUND, LOSERS + .9, 2.75), (PAWN - .9, 1.1, PAWN + .9, 2.3), (STAFF - .5, GROUND, STAFF + .5, 2.35)]
    with m.along((-WIDE, BACK), (WIDE, BACK)):
        wall(m, LONG, holes)
        reveals(m, holes[:2], .9, "stucco", "#57504a", "lrt")
        reveals(m, [holes[2], holes[4]], .028, "stucco", SAND, "lrt"), reveals(m, [holes[3]], .13, "stucco", SAND, "lrt")          # the doors' frames and the hatch stand so deep in the wall
        with m.at(0, -.05, 0):                                          # and the wet sand before it is 5 cm thick
            reveals(m, [(x0, z0, x1, 1.4) for x0, z0, x1, _ in holes[2:]], .05, "coral", WET, "lr")
        for x in (DOCK, DOCK + 5):
            roller(m, x, GROUND, 3.8, 3.75, .1, open=0 if x > DOCK else .28, tint="#b9b4a6", plain=x > DOCK)
        panel(m, "stucco", [(DOCK - 1.9, GROUND), (DOCK + 1.9, GROUND), (DOCK + 1.9, 3.9), (DOCK - 1.9, 3.9)], y=.9, cut=9., tint="#2e2a27")
        canopy(m)
        losers(m)
        pawn(m)
        staff(m)
        plant(m), climb(m)
        for x in (12.3, 26., 41.3, 55.3):
            half_bucket(m, x)
        signs_more.painted(m, "MONTE SOL", 34, 7.3, 1.5, "motel", "#c9896a", fit=(13, 1.5), left=.8)
        for x in (7, 24.85, 56.5):
            fittings.downpipe(m, x, 0, GROUND, CROWN - .9, .07, .7, "#c9bfa6", plain=True)
            stain(m, "drip", x + .2, CROWN - 1., .8, 3.5, .6)


def canopy(m):
    """Tin over the dock, and the yellow lines nobody parks by."""
    box(m, "seam", (DOCK - 2.6, -2., 4.35), (DOCK + 7.6, .0, 4.45), bevel=0, cut=2., tint="#9a9c97")
    box(m, "steel", (DOCK - 2.6, -2.04, 4.25), (DOCK + 7.6, -1.98, 4.5), bevel=0, tint=RED)
    for x in np.linspace(DOCK - 2.3, DOCK + 7.3, 5):
        rod(m, "iron", (x, -1.9, 4.45), (x, 0, 5.6), .025, 5, tint="charcoal")
    lamps.tube_light(m, DOCK + 2.5, -1., 4.34, 1.5, plain=True, lights=False)
    for x in (DOCK - 2.15, DOCK + 2.5, DOCK + 7.15):
        box(m, "rubber", (x - .18, -.16, .5), (x + .18, -.005, 1.), bevel=.02)
        fittings.bollard(m, x, -.75, GROUND)
    props.cargo(m, DOCK + 4.6, -.95, GROUND, light=True)          # before the gate that stays shut; further along stands a half pail
    household.pallet(m, DOCK - 3.1, -1., GROUND)
    for k in range(4):
        household.crate(m, DOCK - 3.42 + .74 * (k % 2), -1.1, GROUND + .155 + .34 * (k // 2))


def losers(m):
    """The other door. The bench is the company's gift."""
    with m.at(LOSERS, 0, GROUND):
        for s in (-1, 1):
            steel_door(m, s * .45, 0, .9, 2.6, y=.1, tint="#5b6a70", sign=False, hand=s)
        signs.board(m, "THANK YOU, COME AGAIN", 3.1, .5, "salida de los que ya terminaron", "block", "white", "#35515c", lift=3.05, plain=True, solid=False)
        lamps.gooseneck(m, 0, 0, 4.25, .6, .2, RED, plain=True)
        furniture_light.bench(m, 2.55, -1.1, 0, 1.7, 180, tint="#35515c")
        with m.at(-1.75, -1.55, 0):
            rod(m, "steel", (0, 0, 0), (0, 0, 2.5), .035, 7, tint="silver")
            with m.at(0, -.04, 2.25):
                signs.lettered(m, (("BUS", "block", "white", 0, .1, .4, .2), ("TO THE PORT, 5:40 AM", "plain", "white", 0, -.1, .44, .07)), .5, .46, tint="royal", thick=.02, back=True)
        props.bins(m, -11.1, -.6, 0, light=True)          # beside the bin store, clear of the half pail
        stain(m, "mud", .2, -1.2, 2.2, 1.4, .6, .003, flat=True)


def pawn(m):
    """A hatch with a grille: gold, watches, cars with their papers."""
    with m.at(PAWN, 0, 1.1):
        with m.at(0, .12, 0):
            Window(1.8, 1.2, "fixed", panes=(1, 1), case="none", room="jewels", trim="bottle", sash="bottle").draw(m)
        for x in np.linspace(-.8, .8, 11):
            rod(m, "iron", (x, .03, 0), (x, .03, 1.2), .011, 4, end="none", tint="charcoal")
        box(m, "varnish", (-1.05, -.34, -.08), (1.05, .05, 0), bevel=.01, tint="#8a5a34")
        box(m, "gloss", (-1.05, -.07, 1.2), (1.05, 0, 1.32), bevel=.01, tint="#1f5a44")
    with m.at(PAWN, -.005, 0):
        signs.neon(m, "COMPRO ORO", .34, "yellow", "tube", 0, 2.95, None, panel="box", tint="#1f3a30", dead=(4,))
    signs_more.plank_menu(m, (("RINGS", "60"), ("WATCHES", "90"), ("TEETH", "ASK")), PAWN + 1.75, 2.2, .85, .2)
    stain(m, "drip", PAWN, 1., 1.8, .9, .7, -.06)


def staff(m):
    """The cooks' door with its step, two chairs, an upturned crate and the tin for the ends of cigarettes."""
    with m.at(STAFF, 0, GROUND):
        steel_door(m, 0, 0, 1., 2.2, y=.1, tint="#7d8a80")
        box(m, "concrete", (-.9, -.9, -.2), (.9, 0, .12), bevel=.02, hide="bf")
        lamps.bulkhead(m, 0, 0, 2.75, .13, "white")
        for x, t, paint in ((-1.75, 150, "white"), (1.9, 205, "#3f7fa0")):
            furniture_light.chair(m, x, -1., 0, t, paint, "shell")
        household.plastic_crate(m, -2.35, -1.5, 0), household.pail(m, 1.15, -.5, 0)


def climb(m):
    """A caged ladder to the roof, and the kitchen's breath in a tin duct that has dripped down the wall for thirty years."""
    steel.caged(m, CROWN - GROUND, start=2.6, over=1., x=42.62, z=GROUND, tint="#b9a24a", plain=True)
    with m.at(48.5, 0, 0):
        box(m, "seam", (-.42, -.62, 3.5), (.42, -.08, CROWN + 1.5), bevel=.01, cut=2., tint="#9fa19b")
        box(m, "seam", (-.36, -.56, 3.1), (.36, 0, 3.52), bevel=.01, tint="#8c8e88")
        for z in (4.4, 6.3, 8.2, 10.05):
            box(m, "steel", (-.47, -.66, z), (.47, 0, z + .07), bevel=0, hide="f", tint="#7d7f7a")
        box(m, "steel", (-.6, -.8, CROWN + 1.62), (.6, .1, CROWN + 1.7), bevel=0, tint="#8c8e88")
        for x, y in ((-.38, -.58), (.38, -.58), (-.38, -.12), (.38, -.12)):
            rod(m, "steel", (x, y, CROWN + 1.48), (x, y, CROWN + 1.64), .015, 4, end="none", tint="charcoal")
        stain(m, "rustrun", -.2, 3.1, .8, 1.5, .8), stain(m, "drip", .15, 3.1, 1.1, 1.7, .8)


def plant(m):
    """What keeps nine hundred machines cool and lit."""
    machines.transformer(m, 5., -1.2, GROUND, 180), machines.generator(m, 9.6, -1.15, GROUND, 180, stack=6.)
    machines.bin_store(m, 37.5, -.15, GROUND, 180, 4, tint="#d8c9a4", cap="stone", gates=True)
    for x, z, drop in ((57.3, 3., .8), (58.65, 3., .8), (60., 3.1, .9), (58.65, 4.2, .3)):
        rooftop.split(m, x, z, drop=drop)
    machines.louvres(m, 28, 4.6, 31.5, 6.2, -.02, "#8c8e86")
    machines.louvres(m, 58, 5.6, 61.5, 7.2, -.02, "#8c8e86")
    with m.at(5.6, 0, 2.):
        rooftop.runs(m, ((0, 0, 0), (0, 0, 3.2), (22.2, 0, 3.2)), 2)
    for _ in range(9):
        stain(m, m.pick(("oil", "mud", "blot")), m.rnd(4, 62), m.rnd(-1.7, -.6), m.rnd(1, 2.4), m.rnd(.6, 1.2), .6, GROUND + .004, flat=True)

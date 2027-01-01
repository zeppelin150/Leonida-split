"""Yards of packed ground behind chain-link, as in container_yard and truck_yard of kit_services.py: sea containers in stacks (01, a freight line; 02, a woman who sends
barrels home to the islands), and a yard for delivery trucks. Lots are 30 by 22 and 30 by 20, the gate 7 m wide in the middle of the street side; the lane from it stays free."""
import numpy as np

from parts import animals, fittings, furniture_light, games, gardens, household, household_more, props, rooftop, signs, signs_more, site, steel, street, trades, wear, wheels, yard_more
from parts.lamps import bulkhead, floodlight
from parts.steel_more import roller, steel_door
from parts.windows import Window
from parts.yard import container
from parts.yard_fences import chainlink, gate, hoarding
from shop.letters import flat, lay
from shop.order import model
from shop.solids import beam, box, lathe, rod

from .services_bits import box_heap, carton, stripe
from .services_ground import TOP, asphalt, ground
from .services_lift import forklift

HIGH = 2.593          # one container


@model("cayo_container_yard_{:02d}", (1, 2), dirt=1.2)
def container_yard(m, n):
    """01: three rows, tidy, a forklift at work and one box open for the customs man. 02: fewer boxes, a two-storey office made of four, barrels, beds and bicycles to be sent home."""
    half, deep = 15., 11.
    ground(m, half, deep, .1 if n == 1 else .28, "#a19c91" if n == 1 else "#968f84")
    (freight if n == 1 else send_home)(m, half, deep)


# what yards share -------------------------------------------------------------------------------------------------------

def fence(m, half, deep, open_=78, signs_=0.):
    """Chain-link round the lot with barbed wire over it, the gates pushed back against it."""
    x, y = half - .08, deep - .08
    chainlink(m, ((3.5, y), (x, y), (x, -y), (-x, -y), (-x, y), (-3.5, y)), plain=True, signs=signs_, bent=.2)
    gate(m, (3.5, y), (-3.5, y), open=-open_, plain=True) if open_ else None


def lamp(m, x, y, turn, high=6.4):
    """A lamp on a pole, with the two drums that keep trucks off it."""
    yard_more.mast(m, high, 2, x=x, y=y, z=TOP, turn=turn, plain=True)
    for s in (-1, 1):
        with m.at(x, y, TOP, turn=turn):
            yard_more.drum(m, s * .5, .45, 0, "yellow", plain=True, fill="concrete")


# 01 ---------------------------------------------------------------------------------------------------------------------------

ROWS = (                    # x, y, how many, and the firm (see parts.yard) or paint of each from the ground up
    (-10.6, -9.2, (0, 3, 5)), (-3.7, -9.2, (1, "#979b9a")), (3.2, -9.2, (7, 0, 2)), (10.1, -9.2, (6,)),
    (-10.6, -6.3, (4, 2)), (-3.7, -6.3, (3, 7, 1)), (3.2, -6.3, (5, "#b25a3e")))


def pile(m, x, y, tiers):
    """Boxes one on another, the lowest of the front row drawn to be stood beside."""
    for k, what in enumerate(tiers):
        look = dict(firm=what) if isinstance(what, int) else dict(tint=what, firm=8)
        near = k == 0 and y > -7
        container(m, x + m.rnd(-.1, .1), y + m.rnd(-.05, .05), TOP + HIGH * k, m.rnd(-.6, .6) + 180 * (k == 1), plain=not near, age=.75, dents=.8, **look)


def freight(m, half, deep):
    """Gullet Freight: everything on the island that did not come by road."""
    fence(m, half, deep)
    for x, y, tiers in ROWS:
        pile(m, x, y, tiers)
    container(m, -10.4, .2, TOP, 2, firm=1, age=.8, dents=.9, open=(168, 105))
    with m.at(-7.5, .35, TOP + .16, turn=92):
        box_heap(m, -1., .9, 1., 5.2, 1.9, 0)
    container(m, 10.4, -3.2, TOP, 90, firm=3, age=.6), container(m, 10.4, -3.2, TOP + HIGH, 90, tint="#56636c", firm=8, plain=True)
    forklift(m, 1.6, -1.6, TOP, 205, load=bales)
    cabin_office(m)
    for x, y, k, turn in ((-13.6, 4.4, 9, 3), (-12.1, 4.5, 6, -8), (-13.5, 6.1, 4, 12)):
        yard_more.pallets(m, k, x, y, TOP, turn, plain=True)
    for k in range(3):
        trades.bale(m, -5.6 + .9 * k, 2.5, TOP + .006, 90 + m.rnd(-6, 6), mark=str(41 + k))
    yard_more.reel(m, -13.2, 8.4, TOP, turn=20, plain=True), yard_more.reel(m, 13., 2.2, TOP, r=.7, turn=80, cable=None, plain=True)
    for a, b in (((-6.6, -4.2), (-6.6, 9.)), ((7.4, -4.2), (7.4, 5.5))):
        yard_more.line(m, a, b, .12, TOP + .006, "yellow", .7)
    for x, y, w in ((-2.6, 4.4, 2.6), (4.6, 1.2, 1.9), (-9.5, 8.6, 2.2)):
        rooftop.puddle(m, x, y, TOP + .012, w, w * .62)
    for x, y, size in ((.8, -1.2, 1.6), (-.5, 7.4, 1.3), (5.6, 8.4, 1.)):
        yard_more.oil(m, x, y, TOP + .01, size)
    lamp(m, -14.3, 10.2, 145), lamp(m, 14.2, -4.9, 70)
    site.cones(m, ((-3.1, 9.6, TOP), (3.1, 9.5, TOP), (2.6, 8.9, TOP)), fallen=(2,))
    for x, z in ((-3.7, 2 * HIGH), (3.2, 2 * HIGH)):          # lamps on the second row, which light the lane where the forklift works
        with m.along((x + 1, -5.08), (x - 1, -5.08)):
            floodlight(m, 1., 0, TOP + z - .25, .3, 42)
    with m.along((8.5, 6.57), (14., 6.57)):
        bulkhead(m, 1.45, 0, TOP + 2.5, plain=True)
    board_on_fence(m, 9.2, deep, "GULLET FREIGHT", "to the islands twice a week", "#1d4c74", "#f2ead6")


def bales(m):
    """What the forklift carries: a pallet of coffee sewn into sacking."""
    yard_more.pallets(m, 1, plain=True, turn=90)
    for k, (x, y, z) in enumerate(((-.3, -.27, .15), (-.3, .27, .15), (.3, -.27, .15), (.3, .27, .15), (0, 0, .6))):
        trades.bale(m, x, y, z, 90 * (k % 2), .58, .5)


def board_on_fence(m, x, y, name, small, field, ink):
    """A board with the firm's name wired to the chain-link beside the gate."""
    with m.along((x + 2.6, y + .02), (x - 2.6, y + .02)), m.at(2.6, 0, 1.45):
        signs.lettered(m, [(name, "heavy", ink, 0, .12, 4.6, .5), (small, "script", ink, 0, -.27, 3.4, .2)], 5., .95, tint=field, rim=ink, age=.5, back=True)


def cabin_office(m):
    """The office: a cabin on blocks, a bench, the coffee, the dog's bowl, and a number for lost boxes."""
    yard_more.cabin(m, 5.5, 2.8, 2.55, 11.25, 8., TOP, 180, "#e6e0cf", "#1d4c74", age=.7, plain=True)
    furniture_light.bench(m, 12.7, 6.25, TOP, 1.2, 180, "#1d4c74"), props.prop(m, "bin", 10.4, 6.22, TOP + .008, 170, light=True)
    with m.at(13.6, 6.3, TOP):
        gardens.potted(m, "snake", "tyre", plain=True)


# 02 ------------------------------------------------------------------------------------------------------------------------------

def send_home(m, half, deep):
    """Send It Home: barrels by the dozen, a fridge for a mother, a bicycle for a nephew, two beds, all with names on them."""
    fence(m, half, deep, 62)
    for x, y, turn, look in ((-10.9, -9.1, 0, dict(firm=6)), (-4.2, -9., 1, dict(firm=4)), (2.6, -9.1, 0, dict(firm=2)), (-10.8, -6.1, -1, dict(firm=7)), (11.9, -6.4, 91, dict(tint="#3f7c9b", firm=8))):
        container(m, x, y, TOP, turn, plain=y < -7, age=.9, dents=.9, **look)
    for x, y, look in ((-4.2, -9., dict(tint="#e3e1d8", firm=8)), (-10.9, -9.1, dict(firm=0))):
        container(m, x, y, TOP + HIGH, 180, plain=True, **look)
    container(m, -2.6, -5.6, TOP, -12, cooler=True, age=.8)
    container(m, -10.2, .1, TOP, 4, tint="#c8553a", firm=8, open=(200, 172), age=.7, dents=.6)
    with m.at(-7.3, .3, TOP + .16, turn=94):
        box_heap(m, -1., 1.1, 1., 5.2, 2.1, 0)
    office(m)
    barrels(m), to_be_sent(m)
    for x, y, w in ((1.4, 3.1, 2.4), (-5.2, 8.1, 2.9), (6.9, -5.6, 2.)):
        rooftop.puddle(m, x, y, TOP + .012, w, w * .6)
    lamp(m, -14.2, 10.1, 150)
    board_on_fence(m, -9.2, deep, "BARRELS  BEDS  FRIDGES", "ship day is thursday", "#d9482f", "#fff3d6")
    with m.along((-half + .25, 2.), (-half + .25, deep - .3)):
        for k, tint in enumerate(("#d9b36a", "#7fb0a8", "silver", "#b5573f", "sky")):
            hoarding(m, ((.3 + 1.5 * k, .35), (1.8 + 1.5 * k, .35)), 2.3, tints=(tint,))
    site.cones(m, ((3.2, 9.7, TOP),))


def office(m):
    """Two boxes on two boxes: the store below, the office above, with real windows cut by a brother-in-law, an outside stair, a parasol of tin, a flag."""
    for z, tint in ((0, "#2f8f8a"), (HIGH, "#f0c64f")):
        container(m, 11.2, 8.9, TOP + z, 180, tint=tint, firm=8, plain=True, age=.7), container(m, 11.2, 6.4, TOP + z, 180, tint=tint, firm=8, plain=True, age=.7)
    with m.along((8.17, 5.17), (14.23, 5.17)):
        for x, u in ((1.5, Window(1.3, 1.1, "slider", trim="white", plain=True, room="office")), (4.6, Window(1.3, 1.1, "slider", trim="white", plain=True, room="lamp"))):
            with m.at(x, -.17, TOP + HIGH + .95):
                for a, b in (((-.7, -.05), (-.7, 1.15)), ((.7, -.05), (.7, 1.15)), ((-.7, -.05), (.7, -.05)), ((-.7, 1.15), (.7, 1.15))):
                    beam(m, "gloss", (a[0], .11, a[1]), (b[0], .09, b[1]), .12, .19, up=(0, -1, 0), tint="white")
                u.draw(m)
        signs_more.painted(m, "WE PACK, YOU CRY", 3., 1.6, .5, "marker", "#fff3d6", fit=(5.2, .6), left=.97, y=-.034)
        rooftop.split(m, 5.5, TOP + HIGH + .2, drop=.16)
    with m.along((8.15, 10.2), (8.15, 5.1)):          # the side to the gate: a counter in the lower box, the door of the office over it, the stair
        hatch(m)
        bulkhead(m, 2.95, -.02, TOP + HIGH + 2.38, plain=True), floodlight(m, 4.6, -.02, TOP + 2 * HIGH - .3, .3, 40)
    with m.along((14.23, 10.13), (8.17, 10.13)):          # what the street sees of it
        signs_more.painted(m, "SEND IT HOME", 3.03, TOP + HIGH + 1.3, .9, "heavy", "#d9482f", fit=(5.4, 1.), left=.97, y=-.036), floodlight(m, 4.9, -.02, TOP + 2 * HIGH - .22, .26, 50)
        signs_more.mural(m, "sail", 1.1, TOP + 1.35, 1.9, y=-.03), signs_more.painted(m, "barrels, beds, love", 4., TOP + 1.3, .4, "marker", "#fff3d6", fit=(3.5, .5), left=.97, y=-.03)
    stair(m)
    with m.at(8.4, 9.9, TOP + 2 * HIGH):
        signs_more.flag(m, "flag_sol", 1., 0, 0, 0, 1.9, mast=True, plain=True)


def hatch(m):
    """The counter between the two posts of the landing: a frame welded on, its shutter propped up with two rods, a shelf to sign papers on."""
    with m.at(1.9, -.17, TOP + 1.):
        for a, b in (((-.8, -.05), (-.8, 1.13)), ((.8, -.05), (.8, 1.13)), ((-.86, -.05), (.86, -.05)), ((-.86, 1.13), (.86, 1.13))):
            beam(m, "gloss", (a[0], .09, a[1]), (b[0], .09, b[1]), .12, .19, up=(0, -1, 0), tint="white")
        Window(1.5, 1.08, "fixed", (2, 1), trim="white", plain=True, room="office").draw(m)
        box(m, "varnish", (-.88, -.34, -.12), (.88, .0, -.07), .01, tint="tan")
        beam(m, "steel", (0, -.03, 1.2), (0, -.68, 1.42), 1.76, .025, up=(0, 0, 1), tint="#d9482f")
        for s in (-1, 1):
            rod(m, "steel", (s * .8, -.03, .55), (s * .8, -.6, 1.38), .01, 5, tint="silver")
        household.bottles(m, -.6, -.2, -.068, 2, .25, light=True)


def stair(m):
    """The stair up the front of the office to a landing in front of its door."""
    with m.at(7.6, 4.1, TOP):
        steel.stair(m, HIGH + .12, 2.9, .9, (-1, 1), "#3a3d40", "yellow", plain=True)
    z = TOP + HIGH + .12
    steel.walkway(m, (7.6, 7., z), (7.6, 9.6, z), .95, (1,), 0., "#3a3d40", "yellow", (1,), plain=True)
    for y in (7.3, 9.3):
        beam(m, "steel", (7.2, y, TOP), (7.2, y, z - .1), .08, .08, tint="#3a3d40"), beam(m, "steel", (7.2, y, z - .9), (8., y, z - .15), .05, .05, tint="#3a3d40")
    with m.along((8.15, 10.2), (8.15, 5.1)):
        steel_door(m, 1.9, z, 1., 2.05, -.02, "#d9482f", "white", sign=False)


BARRELS = ("#2f5b94", "#2f5b94", "#2f6fa8", "#244b7c", "#e9e5d8", "#2f5b94")


def barrels(m):
    """Blue plastic barrels in rows, each with a name in marker, four to a pallet, some already strapped."""
    for i, j in np.ndindex(3, 4):
        x, y = -13.2 + 1.45 * j, 5.3 + 1.5 * i
        if (i, j) == (0, 3):
            continue
        yard_more.pallets(m, 1, x, y, TOP, m.rnd(-4, 4), plain=True)
        for a, b in ((-.3, -.3), (.3, -.3), (-.3, .3), (.3, .3)):
            if m.chance(.88):
                keg(m, x + a, y + b, TOP + .145)
    for x, y in ((-7.1, 5.2), (-6.9, 6.1)):
        keg(m, x, y, TOP)


def keg(m, x, y, z):
    """A barrel of blue plastic with its lid clamped on and a label. 110 triangles."""
    with m.at(x, y, z, turn=m.rnd(-30, 30)):
        lathe(m, "plastic", [(.26, 0), (.285, .06), (.285, .28), (.3, .3), (.285, .32), (.285, .74), (.3, .78), (.3, .84), (.27, .86), (0, .86)], seg=10, limit=28, tint=m.pick(BARRELS), vary=.05)
        m.quads("paint", [[(.08, .2745, .42), (-.08, .2745, .42), (-.08, .2745, .6), (.08, .2745, .6)], *([(x, a, .42), (x, b, .42), (x, b, .6), (x, a, .6)] for x, a, b in ((.08, .27, .2745), (-.08, .2745, .27)))], tint="white")


def to_be_sent(m):
    """What does not go into a barrel."""
    household_more.fridge(m, 5.2, -6.6, TOP, 10), household_more.fridge(m, 6.2, -6.7, TOP, -6, "white")
    for k, tint in enumerate(("red", "#2f8f8a", "#e0a526")):
        wheels.bicycle(m, 4.3 + .1 * k, -4.4 + .42 * k, TOP, 4, tint, plain=True)
    with m.at(0, 0, TOP):
        with m.at(-5.4, 2.1, 0):
            yard_more.pallets(m, 1, plain=True)
            for k in range(3):
                carton(m, -.5, -.4 + .02 * k, .15 + .42 * k, .45, .4, .55 + .42 * k)
        with m.at(7.2, -9.4, 0):
            site.mattress(m, 0, 0, 0, 1.9, 1.3, lean=9, plain=True), site.mattress(m, .25, 0, -.28, 1.9, 1., lean=10, plain=True, tint="#c9d3d6")
    forklift(m, .9, -2.2, TOP, 160, "#c8553a")
    with m.at(3.9, 6.9, TOP):
        street.name_board(m, ("BARREL  60", "BED  90", "FRIDGE  140", "GRANDMA  ASK"), "RATES", turn=-20, tint="#f3ead2", post="red", ink="navy")
    furniture_light.chair(m, 5.4, 7.6, TOP, 30, "#d9482f", "folding"), household.coolbox(m, 6.2, 7.9, TOP, 12)


# the yard for delivery trucks ---------------------------------------------------------------------------------------------------------

@model("cayo_truck_yard_01", dirt=1.25)
def truck_yard(m, n=1):
    """Eight places for trucks, which the game parks itself, and round them what a yard collects in thirty years."""
    half, deep = 15., 10.
    asphalt(m, half, deep)
    fence(m, half, deep, 70, .2)
    with m.at(0, 0, TOP):
        for k in range(9):
            yard_more.line(m, (-13.6 + 3.4 * k, -9.4), (-13.6 + 3.4 * k, -2.), .11, .008, "#e4dcc0", .75)
        for k in range(8):
            x = -11.9 + 3.4 * k
            with m.at(x, -9.5, 0):
                box(m, "concrete", (-1., -.09, -.02), (1., .09, .13), .02, hide="b", tint="#b5ada0")
                box(m, "paint", (-.5, -.095, .02), (.5, .095, .134), 0, hide="b", tint="yellow") if k % 3 == 0 else None
            yard_more.oil(m, x + m.rnd(-.3, .3), -3.9 + m.rnd(-.4, .4), .01, m.rnd(.7, 1.5)), number(m, x, str(k + 1))
        tyre_corner(m), dispatch(m), leftovers(m), body(m)
    lamp(m, -14.2, 1.2, 125, 3.7), lamp(m, 14.3, -.6, -128, 3.7)
    board_on_fence(m, -9.4, deep, "PELICAN HAULAGE", "late is not lost", "#e0a526", "#2a2622")


def number(m, x, text):
    """The number of a place, on the ground at its mouth."""
    with m.at(x, -1.75, .012, turn=180), m.at(tip=-90):
        flat(m, "paint", [("#e4dcc0", lay(text, "block", .8))], y=0)


def tyre_corner(m):
    """Tyres beside the gate: three stacks, a heap that gave up being one, and a pair painted white by somebody with plans."""
    for x, y, k in ((-13.9, 9.1, 7), (-13.1, 9.2, 5), (-12.3, 9.05, 6), (-13.8, 8.3, 4)):
        yard_more.tyres(m, k, x, y, 0, seg=10)
    for x, y, z, tip, turn in ((-12.6, 7.9, .1, 0, 0), (-11.9, 8.3, .3, 62, 20), (-13.1, 7.2, .33, 84, 70), (-11.5, 7.6, .0, 0, 0)):
        with m.at(x, y, z, turn=turn, tip=tip):
            yard_more.tyres(m, 1, seg=10)


def dispatch(m):
    """The office in a trailer, a table under a lid of tin where the drivers wait and lose at dominoes, a basket for those who cannot sit."""
    yard_more.cabin(m, 5., 2.9, 2.6, 11.5, 7.9, 0, 180, "#dcd6c4", "#b5452c", age=.85, plain=True)
    with m.along((9., 6.42), (14., 6.42)):
        bulkhead(m, 1.45, 0, 2.5, plain=True)
    with m.at(6.9, 8.1, 0):
        for x, y in ((-1.3, -1.1), (1.3, -1.1), (-1.3, 1.1), (1.3, 1.1)):
            rod(m, "duct", (x, y, 0), (x, y, 2.35 - .12 * y), .03, 6, tint="silver")
        for a, tint in ((-1.55, "#8fa9ad"), (-.5, "#b9a58c"), (.55, "#8fa9ad")):
            box_slope(m, a, a + 1.02, tint)
        fittings.bulb(m, 0, 0, 2.3, cord=.35, plain=True)
        yard_more.reel(m, 0, 0, 0, .55, .7, lying=True, cable=None, plain=True), games.dominoes(m, 0, 0, .705)
        for k, tint in enumerate(("#d9d6cc", "#3f7c9b", "#d9d6cc")):
            a = np.radians(100 + 118 * k)
            props.prop(m, "chair_plastic", 1.0 * np.cos(a), 1.0 * np.sin(a), 0, np.degrees(a) + 90, light=True, tint=tint)
        household.coolbox(m, 1.1, .75, 0, 30, "red")
    with m.at(13.6, 3.2, 0, turn=90):
        games.hoop_board(m, 0, 3.05, 0, post=True)
    props.prop(m, "gas", 8.5, 6.6, 0, light=True), street.wheelie_bin(m, 10.85, 5.98, 0, 10, ajar=14)


def leftovers(m):
    """Pallets, a smoker made of a drum, a gearbox on blocks, the stands of a trailer that was sold without them, a gas bowser long dry."""
    for x, y, k in ((-9.9, 9.1, 8), (-8.6, 9.0, 5)):
        yard_more.pallets(m, k, x, y, 0, m.rnd(-8, 8), plain=True)
    yard_more.drums(m, 5, -11., 1.75, 0, 3, plain=True)
    for x in (-11.2, -10.1):          # landing gear
        for s in (-1, 1):
            with m.at(x, 6.6 + .55 * s, 0):
                beam(m, "steel", (0, 0, .03), (0, 0, .95), .11, .11, tint="#6a6e70"), box(m, "steel", (-.17, -.13, 0), (.17, .13, .03), 0, tint="rust")
        beam(m, "steel", (x, 6.05, .6), (x, 7.15, .6), .06, .06, tint="rust")
    with m.at(4.6, 9.05, 0, turn=180):          # the smoker
        rod(m, "rust", (-.45, 0, .85), (.45, 0, .85), .3, 12, tint="#6a4534"), rod(m, "iron", (.32, 0, 1.1), (.32, 0, 1.65), .05, 7, tint="charcoal")
        for x in (-.33, .33):
            beam(m, "steel", (x, -.22, 0), (x, -.1, .6), .04, .04, tint="charcoal"), beam(m, "steel", (x, .22, 0), (x, .1, .6), .04, .04, tint="charcoal")
        rod(m, "varnish", (-.18, .31, .98), (.18, .31, .98), .016, 5)
    with m.at(-14., -.4, 0):
        kennel(m)
    for x, y, w in ((-4.1, 4.4, 2.8), (2.2, 2., 1.9), (9.6, 1.9, 2.4)):
        rooftop.puddle(m, x, y, .012, w, w * .6)
    site.cones(m, ((-3.2, 8.9, 0), (3.1, 8.7, 0)), fallen=(1,)), fittings_hose(m)


def fittings_hose(m):
    """A tap on a post with the hose the trucks are washed with, and the green that grows round it."""
    with m.at(-14.3, 2.6, 0):
        beam(m, "bare", (0, 0, -.1), (0, 0, 1.), .1, .1), household.coil(m, .0, .32, .02, .26)
        gardens.tuft(m, "grass", [(.3, .2, 0), (.1, -.4, 0)], .34, 3)


def box_slope(m, a, b, tint):
    """One sheet of the lid over the table, thick enough to have edges."""
    beam(m, "seam", ((a + b) / 2, -1.4, 2.53), ((a + b) / 2, 1.4, 2.2), b - a, .03, up=(0, 0, 1), bevel=0, tint=tint)


def body(m):
    """The box of a truck whose engine died in the bridge traffic: it is the tool store now, and still the best sign the firm has."""
    with m.at(-9.9, 3.9, 0, turn=-3):
        for x in (-2.2, 0, 2.2):
            box(m, "bare", (x - .12, -1.2, 0), (x + .12, 1.2, .24), 0, hide="b", tint="#8f8472")
        box(m, "gloss", (-2.9, -1.15, .24), (2.9, 1.15, 2.72), .03, cut=1.2, tint="#ded9cb")
        for x in (-2.88, 2.88):
            for y in (-1.13, 1.13):
                beam(m, "steel", (x, y, .24), (x, y, 2.705), .09, .09, tint="silver")
        for a, b in (((2.9, 1.155), (-2.9, 1.155)), ((-2.9, -1.155), (2.9, -1.155))):
            with m.along(a, b):
                stripe(m, .05, .5, 5.75, .72, "#e0a526", -.002), stripe(m, .05, .72, 2.12, 2.6, "#3f7c8f", -.002), signs_more.mural(m, "pelican", 1.1, 1.66, 1.55, .98, y=-.004)
                signs_more.painted(m, "PELICAN", 3.75, 1.9, .6, "heavy", "#2a4a63", fit=(3.1, .62), left=.97, y=-.004), signs_more.painted(m, "HAULAGE", 3.75, 1.2, .4, "heavy", "#2a4a63", fit=(3.1, .36), left=.97, y=-.004)
                wear.patches(m, "rustspots", .1, 5.7, .26, 1., .4, -.01, low=.8), wear.band(m, "streaks", 0, 5.8, 2.7, 1.1, .8, -.012)
        with m.along((2.905, -1.15), (2.905, 1.15)), m.at(1.15, 0, .3):
            roller(m, 0, 0, 1.95, 2.25, tint="#a9aca6", hood=False, plain=True, open=0), bulkhead(m, .8, -.02, 2.33, plain=True)


def kennel(m):
    """A house for a dog that is not afraid of trucks: doors of a kitchen, a roof of number plates."""
    for s in (-1, 1):
        box(m, "ply", (-.45, s * .36 - .012, 0), (.45, s * .36 + .012, .62), 0, tint="#7fa3a0")
    box(m, "ply", (-.45, -.36, 0), (-.43, .36, .62), 0, tint="#c9b28a")
    m.both("seam", np.array([[(-.5, -.5, .58), (.55, -.5, .58)], [(-.5, 0, .84), (.55, 0, .84)]]), tint="#b9a58c"), m.both("seam", np.array([[(-.5, 0, .84), (.55, 0, .84)], [(-.5, .5, .58), (.55, .5, .58)]]), tint="#8fa9ad")
    animals.dog(m, 1.1, .1, 0, -20, "side", "brown")


"""The mess hall of Merryweather's base: a metal shed on a belt of painted block, a porch where the queue waits, and behind it everything a kitchen for two
hundred pushes out of its back door."""
import numpy as np

from parts import barroom, cloth, fittings, games, household, kitchen, lamps, machines, props, rooftop, roofs, steel, steel_tanks, street, yard_more
from parts.signs_more import chalkboard
from parts.steel_more import flashing, sheeting, steel_door
from parts.walls import render
from parts.wear import stain
from parts.windows import Window
from shop.letters import lay, moved
from shop.order import model
from shop.solids import beam, box, lathe, rod, tube

from . import base_bits as bits
from .base_bits import BUFF, DULL, FIRE, GREY, PALE, STEEL, WARN

W, D, FOOT, WALL, TOP, BELT = 13., 6.5, .2, 4.32, 6., 1.1          # half its length and depth; slab, eaves, ridge, and the block below the sheets
SPOTS = [-12.6 + 2.52 * (k + .5) for k in range(10)]
DOORS, KITCHEN = (2, 8), 5.04          # bays with a door in front; the back door, between two windows
SHEET, BLOCK, ROOF = "#b9bdb4", BUFF, "#828b74"


@model("cayo_mw_mess_hall_01", dirt=.9)
def mess_hall(m, n):
    """Two doors in front, in by the left and out by the right; the kitchen behind the right half."""
    box(m, "concrete", (-W - .3, -D - .3, -.5), (W + .3, D + .3, FOOT), .012, 2., hide="b", tint=GREY)
    front(m), back(m), end(m, 1), end(m, -1)
    roof(m), vent_house(m), on_the_roof(m)
    porch(m), queue(m), washing_up(m)
    kitchen_yard(m), gas_tank(m), left_end(m), right_end(m)


# the building -------------------------------------------------------------------------------------------------

def skin(m, long, holes, rise=0., age=.14, plain=False):
    """Painted block up to the sills, ribbed sheets above it, a drip of bent metal between the two."""
    m.still = True
    render(m, [(0, FOOT), (long, FOOT), (long, BELT), (0, BELT)], [(h[0], h[1], h[2], min(h[3], BELT)) for h in holes if h[1] < BELT], BLOCK, "block", .2)
    m.still = False
    top = [(0, WALL), (long / 2, WALL + rise), (long, WALL)] if rise else WALL
    sheeting(m, 0, long, BELT, top, "rib", holes, .0, SHEET, age=age, dents=.3, odd=("#c3c0b0",), back=None, plain=plain)
    last = 0.
    for a, b in sorted((h[0], h[2]) for h in holes if h[1] < BELT - .05) + [(long, long)]:
        if a - last > .05:
            box(m, "seam", (last, -.06, BELT - .02), (a, 0, BELT + .03), 0, 2., hide="f", tint=PALE)
        last = b
    for x in (.06, long - .06):
        flashing(m, [(x, BELT), (x, WALL)], .13, PALE, .05)
    bits.salt(m, 0, long, FOOT, .5, .2, holes)


def openings(m, units):
    for x, z, u in units:
        with m.at(x, -.01, z):
            u.draw(m)
        stain(m, "drip", x + m.rnd(-.3, .3), z - .1, .7, .7, .5)


def glazed(m, room, **how):
    return Window(1.1, 1., "slider", trim=PALE, sash="#7f8784", case="band", stuff="gloss", wide=.06, room=room, age=.4, plain=True, **how)


def swing(m, x, sign, tint=DULL):
    """A steel door with a round eye in it, as kitchens and ships have them, and a push plate that two hundred hands a day keep bright."""
    steel_door(m, x, FOOT, 1.03, 2.04, .05, tint, PALE, sign=False, louvre=False, age=.3)
    for s in (-1, 1):
        box(m, "steel", (x + s * .55 - .012, -.045, FOOT), (x + s * .55 + .012, .09, FOOT + 2.1), 0, hide="f", tint=PALE)
        box(m, "steel", (x + s * .53 - .006, -.02, FOOT), (x + s * .53 + .006, .06, FOOT + 2.08), 0, hide="f", tint=PALE)
    box(m, "steel", (x - .56, -.045, FOOT + 2.07), (x + .56, .09, FOOT + 2.1), 0, hide="f", tint=PALE)
    with m.at(x, .035, FOOT + 1.55, tip=90):
        lathe(m, "steel", [(.19, 0), (.19, .02), (.15, .02), (.15, .004)], seg=16, limit=50, tint=STEEL)
        lathe(m, "gloss", [(.15, .006), (0, .006)], seg=16, limit=50, tint="#1e2426")
    bits.placard(m, [(sign, "army", PALE, 0, 0, .84, .15)], x, 2.56, 1.04, .28, "#4b523f", y=-.055)


def front(m):
    with m.along((W, D), (-W, D)):
        rooms = ["halfblind", "shade", "", "dark", "shade", "halfblind", "shade", "blind", "", "halfblind"]
        units = [(W - x, 1.1, glazed(m, rooms[k])) for k, x in enumerate(SPOTS) if k not in DOORS]
        doors = [W - SPOTS[k] for k in DOORS]
        skin(m, 2 * W, [u.hole(x, z) for x, z, u in units] + [(x - .55, FOOT, x + .55, FOOT + 2.1) for x in doors])
        openings(m, units)
        swing(m, doors[0], "IN"), swing(m, doors[1], "OUT")
        for x in doors:
            lamps.bulkhead(m, x, 0, 2.95, .11, STEEL, age=.5)
            box(m, "concrete", (x - .8, -.62, -.4), (x + .8, -.3, .1), .01, hide="bf", tint=GREY)


def back(m):
    with m.along((-W, -D), (W, -D)):
        rooms = ["shade", "halfblind", "shade", "blind", "boxes", "blind", "kitchen", "kitchen", "dark", "kitchen"]
        units = [(W + x, 1.1, glazed(m, rooms[k])) for k, x in enumerate(SPOTS)]
        door = W + KITCHEN
        skin(m, 2 * W, [u.hole(x, z) for x, z, u in units] + [(door - .5, FOOT, door + .5, FOOT + 2.1)], plain=True)
        openings(m, units)
        steel_door(m, door, FOOT, .95, 2.05, .05, "#8d968b", PALE, sign=False, louvre=True, age=.55)
        box(m, "steel", (door - .5, -.03, FOOT + 2.07), (door + .5, .05, FOOT + 2.1), 0, hide="f", tint=PALE)
        bits.lettered(m, "DELIVERIES", door, 1.92, (.66, .08), FIRE, y=-.004), lamps.bulkhead(m, door, 0, 2.6, .11, STEEL, age=.6)
        for x in (.25, 2 * W - .25):
            fittings.downpipe(m, x, 0, .1, 4.05, tint=PALE, out=.5, plain=True)


def end(m, s):
    """A gable of sheets with a fan as large as a man in it, which has blown the kitchen's breath down the wall for years."""
    with m.along((W * s, -D * s), (W * s, D * s)):
        skin(m, 2 * D, [], TOP - WALL, plain=s < 0)
        with m.at(D, -.03, 0):
            machines.louvres(m, -.75, 4.05, .75, 5.15, .0, "#7c827c", .12, .1, back=True)
            for a, b in (((-.8, 4.02), (.8, 4.02)), ((-.8, 5.18), (.8, 5.18)), ((-.78, 4.), (-.78, 5.2)), ((.78, 4.), (.78, 5.2))):
                beam(m, "seam", (a[0], -.05, a[1]), (b[0], -.05, b[1]), .1, .06, (0, -1, 0), 0, tint=PALE)
            stain(m, "drip", 0, 4., 1.3, 2.4, .9, .0)


def roof(m):
    style = roofs.Style("seam", tint=ROOF, trim=PALE, under="#c9c8ba", gutter="white", age=.55, plain=True)
    m.slopes = bits.long_roof(m, style, W + .5, D, WALL + .1, TOP + .1, D + .5, D + .5)


def vent_house(m):
    """The metal box over the ranges: louvres on all four sides, a lid, and the grease of ten thousand breakfasts running down the roof."""
    x0, y0, x1, y1, low, top = 6.5, -3.25, 7.9, -1.85, 4.9, 6.62
    box(m, "seam", (x0, y0, low), (x1, y1, top), 0, 2., hide="b", tint="#a9ada4")
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        with m.along(a, b):
            machines.louvres(m, .14, 5.72, 1.26, 6.5, -.106, "#8b908a", .11, .08)
            box(m, "seam", (.1, -.03, 5.66), (1.3, 0, 5.715), 0, hide="f", tint=PALE), stain(m, "drip", .7, 5.7, 1., .9, .9)
    box(m, "seam", (x0 - .16, y0 - .16, top), (x1 + .16, y1 + .16, top + .07), .01, 2., tint="#c0c3b9")
    with m.at(7.2, -2.55, top + .07):
        lathe(m, "seam", [(.3, 0), (.3, .1), (.36, .1), (.36, .2), (0, .22)], seg=14, limit=40, tint="#a9ada4")
    for x in (6.7, 7.2, 7.7):
        rooftop.stand(m, m.slopes[1], rooftop.mess, -x, 2.4)


def on_the_roof(m):
    """Two spun fans, a few sheets that let light into the hall, a sheet that came new, an aerial for the television."""
    front_, back_ = m.slopes
    for k in (9, 20, 41, 52):
        bits.pan(m, front_, k, 2, 1.1, 6.1, "#dfe3d2")
    for x in (-10., -2.5):
        rooftop.stand(m, back_, rooftop.turbine, x, 5.9, plain=True)
    rooftop.stand(m, back_, rooftop.stack, -4.9, 4.4, kind="mushroom", h=.8, r=.17), rooftop.stand(m, back_, rooftop.stack, -9.6, 3.4, kind="cowl", h=1.1, r=.13)
    bits.pan(m, back_, 46, 2, .25, 3.9, "#6d7660"), rooftop.stand(m, front_, rooftop.mess, 11., 4.5)


# in front -----------------------------------------------------------------------------------------------------

def porch(m):
    """A tin roof on four posts with the firm's sign across it, and two tables in its shade. The way to the path stays free between them."""
    box(m, "concrete", (-4.1, D + .3, -.5), (4.1, 8.5, .05), .012, 2., hide="bk", tint="#b3aea1")
    style = roofs.Style("seam", tint="#b6b9a8", trim=PALE, under="#c9c8ba", gutter=None, age=.5, plain=True)
    back_, front_, high, low = D + .03, 8.5, 2.95, 2.66
    roofs.dress(m, style, [(4.1, front_, low), (-4.1, front_, low), (-4.1, back_, high), (4.1, back_, high)], (high - low) / (front_ - back_), .4)
    for x in (4.1, -4.1):
        roofs.rim(m, (x, front_, low), (x, back_, high), style, np.sign(x))
    for x in (-3.8, -1.27, 1.27, 3.8):
        bits.steel_post(m, x, 8.37, .05, low - .08)
        beam(m, "steel", (x, 8.37, low - .1), (x, D, high - .1), .08, .1, (0, 0, 1), 0, tint=DULL)
    beam(m, "steel", (-4.05, 8.37, low - .12), (4.05, 8.37, low - .12), .08, .12, (0, 0, 1), .004, tint=DULL)
    table(m, 2.535, 7.56, .05, 0, 1.14), table(m, -2.28, 7.41, .05, 0, .95)          # the left one leaves a corner of the porch to the guard who stands there
    clutter(m)
    with m.at(0, 8.46, 3.18, turn=180):
        bits.unit_board(m, "MERRYWEATHER", "DINING SERVICES   EAT WHAT YOU ARE GIVEN", 5.6, .96)
        for x in (-2.2, 0, 2.2):
            beam(m, "steel", (x, .03, -.52), (x, .03, .4), .05, .05, (0, 1, 0), 0, tint=STEEL), beam(m, "steel", (x, .04, .3), (x, .95, -.33), .04, .04, None, 0, tint=STEEL)
    for x in (-2.3, 2.3):
        lamps.tube_light(m, x, 7.6, 2.72)


def table(m, x, y, z, turn, half=1.35):
    """A mess table with its two benches in one: grey boards bleached by salt and elbows, on a frame of welded pipe, so that nobody can carry it off."""
    with m.at(x, y, z, turn=turn):
        for k in range(5):
            box(m, "bare", (-half, -.37 + .15 * k, .71), (half, -.235 + .15 * k, .75), .006, 2., tint=m.pick(("#c9c0aa", "#bdb5a1", "#d2c9b2")))
        for s in (-1, 1):
            for k in range(2):
                box(m, "bare", (-half, s * .72 - .14 + .145 * k, .42), (half, s * .72 - .01 + .145 * k, .46), .006, 2., tint=m.pick(("#c9c0aa", "#bdb5a1")))
            tube(m, "steel", [(s * (half - .4), -.84, .0), (s * (half - .4), -.72, .4), (s * (half - .4), .72, .4), (s * (half - .4), .84, 0)], .024, 6, tint=DULL)
            tube(m, "steel", [(s * (half - .4), -.5, .4), (s * (half - .4), -.28, .69), (s * (half - .4), .28, .69), (s * (half - .4), .5, .4)], .024, 6, tint=DULL)
        rod(m, "steel", (.4 - half, 0, .4), (half - .4, 0, .4), .02, 6, end="none", tint=DULL)


def clutter(m):
    """What lunch has left on the tables."""
    for x, y, turn in ((-2.78, 7.55, 10), (-1.7, 7.45, 80), (2.7, 7.5, -8)):
        box(m, "plastic", (x - .2, y - .14, .79), (x + .2, y + .14, .805), .004, tint="#8b9a8c")
        kitchen.basin(m, x - .07, y, .805, r=.085, h=.04, tint="white"), lathe(m, "plastic", [(0, 0), (.03, 0), (.038, .09), (.033, .09), (.028, .01)], x + .12, y + .03, .805, 8, tint=WARN)
    household.bottles(m, 1.9, 7.62, .79, 2, .12, light=True)


def queue(m):
    """At the way in: a rail for the queue, the menu, a bell, the days since the last bad lunch."""
    with m.along((W, D), (-W, D)):
        door = W - SPOTS[2]
        chalkboard(m, (("TODAY", "butter"), ("BEEF (ALLEGED)", "chalk"), ("TOMORROW", "butter"), ("BEEF (REPEATED)", "chalk"), ("FISH ON FRIDAY", "chalk"), ("IF CAUGHT", "#d98d7c")), door + 1.28, 1.92, .96, 1.22, -.065)
        bits.placard(m, [("DAYS SINCE", "army", "#33372f", -.16, .13, .62, .1), ("LAST FOOD POISONING", "army", "#33372f", -.16, -.0, .62, .07), ("SEE MEDIC, BLDG 4", "plain", "#33372f", -.16, -.13, .62, .07)], door - 1.27, 2.0, 1.06, .44, y=-.065)
        bits.placard(m, [("2", "marker", FIRE, 0, 0, .2, .24)], door - .9, 2., .25, .3, "#efece0", y=-.082)
        barroom.bell(m, door - .74, 2.62, -.03)
        bits.drift(m, .3, 2.6, .17, .5, -.3, -.02), bits.drift(m, 21., 25.6, .2, .55, -.3, -.02)
    look = dict(tint=WARN)
    tube(m, "steel", [(-7.15, D + .95, 0), (-7.15, D + .95, .95), (-10.9, D + .95, .95), (-10.9, D + .95, 0)], .024, 7, **look)
    tube(m, "steel", [(-7.15, D + .95, .5), (-10.9, D + .95, .5)], .018, 6, end="none", **look)
    rod(m, "steel", (-9.02, D + .95, 0), (-9.02, D + .95, .95), .022, 7, **look)
    for x in (-7.15, -9.02, -10.9):
        box(m, "steel", (x - .07, D + .88, 0), (x + .07, D + 1.02, .014), 0, hide="b", **look)


def washing_up(m):
    """By the way out: a zinc trough with taps, a bin for what nobody finished, a broom."""
    x0, x1, y = 4.55, 6.95, D + .42
    with m.at((x0 + x1) / 2, y, 0):
        half = (x1 - x0) / 2
        m.both("seam", [[(-half, .2, .9), (half, .2, .9)], [(-half, .16, .68), (half, .16, .68)], [(-half, -.16, .68), (half, -.16, .68)], [(-half, -.2, .9), (half, -.2, .9)]], tint="#b4b8b0", thick=.006)
        for s in (-1, 1):
            box(m, "seam", (s * half - .012, -.2, .66), (s * half + .012, .2, .92), 0, tint="#b4b8b0")
            for y_ in (-.16, .16):
                beam(m, "steel", (s * (half - .12), y_, 0), (s * (half - .12), y_, .69), .04, .04, (0, 1, 0), 0, tint=STEEL)
        tube(m, "iron", [(-half, .0, 1.16), (half, .0, 1.16)], .016, 6, tint="#8f948e"), rod(m, "iron", (half - .05, 0, .3), (half - .05, 0, 1.16), .016, 6, tint="#8f948e")
        for x in np.linspace(-half + .25, half - .25, 5):
            tube(m, "brass", [(x, 0, 1.16), (x, .05, 1.16), (x, .05, 1.08)], .012, 6), rod(m, "brass", (x - .03, 0, 1.19), (x + .03, 0, 1.19), .006, 4)
    with m.along((W, D), (-W, D)):
        bits.placard(m, [("WASH HANDS", "army", "#33372f", 0, .05, .7, .1), ("BOTH OF THEM", "army", FIRE, 0, -.08, .7, .07)], W - 5.04, 1.75, .84, .34, y=-.065)
    props.prop(m, "drum", 7.42, D + .55, 0, tint=DULL), household.broom(m, 3.62, D + .1, FOOT, turn=180, tip=-9)


# behind -------------------------------------------------------------------------------------------------------

def kitchen_yard(m):
    """Round the back door: the step, crates, sacks, bins, a mop, the chair on which the cook smokes."""
    box(m, "concrete", (KITCHEN - 1.1, -D - .74, -.5), (KITCHEN + 1.1, -D - .3, .1), .01, hide="bf", tint="#b3aea1")
    with m.along((-W, -D), (W, -D)):
        stain(m, "drip", W + KITCHEN + 1.7, 1., 2., .8, .9), bits.drift(m, 1., 11., .22, .55, -.3, -.02)
        rooftop.split(m, 11.72, 2.62, drop=.3), rooftop.split(m, 21.82, 2.62, drop=.3)
        bits.on_ribs(m, [("#3f4636", moved(lay("MESS", "stencil", .95), 6.65, 2.95))], 6.65, 2.95, 3.4, 1.2)
        fittings.meter(m, W - 2.52, 0, 1.6, 4.2, age=.5, plain=True, head=False)
    for k in range(4):
        household.plastic_crate(m, KITCHEN + 1.36, -D - .55, .02 + .255 * k, m.rnd(-6, 6), ("#7d8a5e", "#a93a2b", "#7d8a5e", "#45688a")[k])
    for k in range(2):
        household.plastic_crate(m, KITCHEN + 1.9, -D - .56, .02 + .255 * k, m.rnd(-9, 9), ("#45688a", "#7d8a5e")[k])
    for k in range(3):
        street.wheelie_bin(m, 8.75 + .68 * k, -D - .7, 0, 180 + m.rnd(-8, 8), "#59624f" if k else "#7a3a30", ajar=(14, 2, 6)[k], number=("SLOP", "M2", "M3")[k])
    household.pallet(m, 2.2, -D - .78, 0, 3)
    for x, y, z, turn in ((1.9, -.62, .145, 0), (2.5, -.6, .145, 9), (1.95, -.98, .145, 176), (2.5, -.97, .145, -5), (2.2, -.8, .28, 90)):
        cloth.sack(m, x, -D + y, z, .54, .34, .15, turn, tint="#b79f74", plain=True)
    household.pail(m, KITCHEN - .85, -D - .48, .1, tint=WARN), household.broom(m, KITCHEN - .95, -D - .1, FOOT, tip=8)
    props.prop(m, "chair_plastic", KITCHEN - 1.55, -D - .65, 0, 20, tint="#9aa08f", light=True)
    yard_more.drum(m, 7.95, -D - .68, 0, "#4d5a5e", fill=None, rusty=.4)


def gas_tank(m):
    """The tank for the ranges on its two saddles, its pipe into the wall, and posts because of the day the milk lorry came too close."""
    with m.at(-9.2, -D - .74, 0):
        steel_tanks.lying(m, .45, 2.7, "#d6d5c8", .38, gear=False, sign=True, ladder=False, seg=20)
        tube(m, "iron", [(-.88, 0, 1.24), (-.88, .0, 1.42), (-.88, .74, 1.42)], .018, 6, tint=WARN), rod(m, "iron", (-.88, 0, 1.2), (-.88, 0, 1.34), .045, 8, tint="#8f948e")
    for x in (-11., -7.4):
        fittings.bollard(m, x, -D - .96, 0, high=.95, tint=WARN, r=.07)


def left_end(m):
    """The one blank wall with room in front of it: a hoop."""
    with m.along((-W, D), (-W, -D)):
        games.hoop_board(m, D, 3.05, -.04, tint="white", net=True)
        bits.on_ribs(m, [("#3f4636", moved(lay("2", "stencil", 1.5), 2.3, 2.5))], 2.3, 2.5, 1.4, 1.8)
        bits.drift(m, 7.5, 12.6, .2, .55, -.3, -.02)


def right_end(m):
    with m.along((W, -D), (W, D)):
        bits.on_ribs(m, bits.sleeve(10.3, 2.9, 1.5, "#6f7763"), 10.3, 3.4, 1.7, 1.6), bits.hose_cabinet(m, 2.2, 1.55), bits.drift(m, 3.4, 9.4, .24, .6, -.3, -.02)
        lamps.floodlight(m, 1., 0, 3.9, tint=STEEL, age=.5)

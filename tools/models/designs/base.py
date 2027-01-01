"""Merryweather's base on its key, and the Coast Guard's, which the firm also runs: the barracks. Mess hall, armory, range and assault course are in the files
beside this one. Openings, floors and stairs lie where the walkthrough's stand-ins have them (kit_base.py)."""
import numpy as np

from parts import cloth, fittings, lamps, props, rooftop, roofs, steel, street, wheels
from parts.steel_more import steel_door
from parts.walls import corner, gable, render
from parts.wear import stain
from parts.windows import Window
from shop.order import model
from shop.solids import box, floor, lathe, post, rod

from . import base_bits as bits
from .base_bits import BUFF, DULL, FIRE, GREY, PALE, STEEL, WARN

W, D, FOOT, WALL, MID, TOP = 15., 5.5, .2, 5.04, 2.52, 7.          # half its length and depth; the slab, the walls' top, the upper floor, the ridge
SPOTS = [-14.6 + 29.2 / 12 * (k + .5) for k in range(12)]          # the middles of its twelve bays
DOORS = (2, 6, 10)          # bays with a door in place of a window
EAVE, EDGE = 6.6, 6.5          # how far the front slope comes down over the gallery, and the gallery's own edge
PITCH = (TOP - WALL) / D


@model("cayo_mw_barracks_01", dirt=.9)
def barracks(m, n):
    """Quarters for forty-eight: two floors of block, a gallery along the front under the same roof, a steel stair at each end."""
    slab(m)
    front(m), back(m)
    for s in (-1, 1):
        end(m, s)
    roof(m)
    gallery(m)
    stairs(m, 1), stairs(m, -1)
    on_the_roof(m)
    downstairs(m), upstairs(m), gym(m), behind(m)


# the building -------------------------------------------------------------------------------------------------

def slab(m):
    """The slab it stands on, its edge showing all round as a step, and the walk under the gallery."""
    box(m, "concrete", (-W - .3, -D - .3, -.5), (W + .3, D + .3, FOOT), .012, 2., hide="b", tint=GREY)
    for x in (-W, W):
        for y in (-D, D):
            post(m, "gloss", x, y, FOOT, WALL - .1, .034, tint=PALE, end="none", bevel=.005)
    box(m, "concrete", (-W - .3, D + .3, -.5), (W + .3, EDGE + .12, .06), .01, 2., hide="bk", tint="#b3aea1")


def skin(m, long, holes, rise=0., upper=BUFF):
    """Painted block: the dull green of the corridors up to the sills, buff above, the edge of the upper floor between."""
    m.still = True
    render(m, [(0, FOOT), (long, FOOT), (long, 1.), (0, 1.)], holes, DULL, "block", .2)
    shape = gable(long, WALL - 1., rise, 1.) if rise else [(0, 1.), (long, 1.), (long, WALL), (0, WALL)]
    render(m, shape, holes, upper, "block", .15)
    m.still = False
    box(m, "gloss", (0, -.008, .985), (long, 0, 1.02), 0, hide="f", tint=PALE)
    bits.salt(m, 0, long, FOOT, .5, .16, holes)


def openings(m, units):
    for x, z, u in units:
        with m.at(x, 0, z):
            u.draw(m)


def glazed(m, **how):
    """A sliding window of the cheapest kind, in a raised surround."""
    return Window(1.1, 1., "slider", trim=PALE, sash="#8e938f", case="band", wide=.07, room=m.pick(("blind", "halfblind", "gap", "dark", "blind", "lamp")), age=.4, **how)


def front(m):
    with m.along((W, D), (-W, D)):
        bays = np.delete(SPOTS, DOORS)
        units = [(W - x, f * MID + 1.1, glazed(m, plain=f == 1)) for f in (0, 1) for x in bays]
        doors = [(W - SPOTS[k], f) for f in (0, 1) for k in DOORS]
        feet = (FOOT, MID)
        holes = [u.hole(x, z) for x, z, u in units] + [(x - .55, feet[f], x + .55, feet[f] + 2.1) for x, f in doors]
        skin(m, 2 * W, holes), openings(m, units)
        for (x, f), number in zip(doors, (3, 2, 1, 6, 5, 4)):
            quarters(m, x, feet[f], number)
        corner(m, 0, FOOT, WALL, .07, .012, PALE, side=1), corner(m, 2 * W, FOOT, WALL, .07, .012, PALE, side=-1)


def quarters(m, x, z, number):
    """One steel door with its number, its lamp and its bell."""
    box(m, "steel", (x - .55, -.01, z + 2.04), (x + .55, .02, z + 2.1), 0, hide="f", tint=STEEL)
    steel_door(m, x, z, 1.02, 2.03, .05, "#5d6a63", STEEL, sign=False, louvre=number % 2 == 0, hand=1 if number % 2 else -1)
    box(m, "steel", (x - .55, .052, z), (x + .55, .075, z + 2.1), 0, hide="f", tint=STEEL)          # behind the leaf, or daylight shows round it
    for s in (-1, 1):
        box(m, "concrete", (x + s * .55 - .01, 0, z), (x + s * .55 + .01, .08, z + 2.1), 0, hide="f", tint=BUFF)
    bits.lettered(m, str(number), x, z + 1.62, (.3, .26), PALE, "stencil", -.005)
    if number < 4 or number == 5:
        lamps.bulkhead(m, x, 0, z + 2.28, .1, STEEL, age=.5)


def back(m):
    """The side nobody salutes: coolers, pipes, the shutters that are only let down for storms."""
    with m.along((-W, -D), (W, -D)):
        storm = (1, 2, 5, 8, 9)
        units = [(W + x, f * MID + 1.1, glazed(m, plain=True, **(dict(shutters="bahama", shade=DULL, pitch=.09) if f and k in storm else {}))) for f in (0, 1) for k, x in enumerate(SPOTS)]
        holes = [u.hole(x, z) for x, z, u in units] + [(W - .48, FOOT, W + .48, FOOT + 2.05)]
        skin(m, 2 * W, holes), openings(m, units)
        steel_door(m, W, FOOT, .9, 2.02, .03, "#5d6a63", STEEL, louvre=True)
        box(m, "concrete", (0, -.03, MID - .1), (2 * W, 0, MID + .02), .006, 2., hide="f", tint=PALE)


def end(m, s):
    """A gable: blank block, a vent at the top, a door to the stair on the upper floor."""
    a, b = (W * s, -D * s), (W * s, D * s)
    with m.along(a, b):
        skin(m, 2 * D, [(D - .5, MID, D + .5, MID + 2.)], TOP - WALL)
        steel_door(m, D, MID, .92, 1.95, .04, FIRE, STEEL, sign=False, louvre=False)
        lamps.bulkhead(m, D, 0, MID + 2.2, .1, STEEL, age=.6)
        fittings.vent(m, D, 0, 6.25, .7, .5, "louvre", PALE)
        for x, side in ((0, 1), (2 * D, -1)):
            corner(m, x, FOOT, WALL, .07, .0135, PALE, side=side)
        at = 8.3 if s < 0 else 2.6          # on the half of the wall that the stair leaves free
        bits.chevrons(m, at, 2.75, 1.5, DULL), bits.stencil(m, "QUARTERS", at, 2.2, .42, "#666c57")
        bits.drift(m, .4, 2 * D - .8, .17, .5, -.3)


def roof(m):
    """One long roof of pale green sheets whose front slope runs on over the gallery."""
    style = roofs.Style("seam", tint="#a3aa98", trim=PALE, under="#c9c8ba", gutter="white", age=.45, plain=True)
    m.slopes = bits.long_roof(m, style, W + .5, D, WALL + .1, TOP + .1, EAVE, D + .5)


def on_the_roof(m):
    """Three water heaters in a row, turning vents along the ridge, one sheet that came new after the last storm, and the gulls."""
    front_, back_ = m.slopes
    for x in (-9.3, -6.9, -4.5):
        rooftop.stand(m, front_, rooftop.heater, x, 2.6)
    for x in (-11., -3.6, 3.6, 11.):
        rooftop.stand(m, back_, rooftop.turbine, x, 5.1, plain=True)
    for x in (2.2, 9.7):
        rooftop.stand(m, front_, rooftop.vent, x, 3.2)
    bits.pan(m, front_, 52, 3, .3, 6.7, "#c6cbb9"), bits.pan(m, back_, 50, 2, .2, 2.9, "#8f9784")
    rooftop.stand(m, front_, rooftop.mess, 12.6, 5.4)


# the gallery and the stairs -----------------------------------------------------------------------------------

POSTS = (-14.85, -12.17, -7.3, -2.43, 2.43, 7.3, 12.17, 14.85)


def gallery(m):
    """A slab on steel posts that carry the eave as well."""
    box(m, "concrete", (-W, D, MID - .15), (W, EDGE, MID), .008, 2.4, hide="k", tint="#b3aea1")
    for x in POSTS:
        bits.steel_post(m, x, EDGE - .08, .06, MID - .15), bits.steel_post(m, x, EDGE - .08, MID, 4.66, .08, foot=False, band=False)
    box(m, "steel", (-W, EDGE - .13, 4.56), (W, EDGE - .03, 4.68), .004, 2.4, tint=DULL)
    steel.guard(m, [(W - .05, EDGE - .08, MID), (-W, EDGE - .08, MID)], 1.05, 3, 2.43, tint=PALE, toe=.1, plain=True)
    steel.guard(m, [(-W + .03, EDGE - .1, MID), (-W + .03, D, MID)], 1.05, 3, tint=PALE, plain=True)
    with m.along((W, EDGE), (-W, EDGE)):
        for x in np.arange(1.7, 29, 3.1):
            stain(m, m.pick(("drip", "rustrun")), x + m.rnd(-.6, .6), MID - .02, .3, .13, .6)


def stairs(m, s):
    """A landing outside the upper door and a flight down towards the front, where the stand-in has it. On the right a walk goes on round the corner to the gallery."""
    x0, x1, grate = W * s, (W + 1.3) * s, dict(along="y", tint="silver", plain=True)
    lo, hi = sorted((x0, x1))
    steel.grating(m, lo, -1, hi, 1, MID, **grate)
    for y in (-1., 1.):
        steel.bar(m, (lo, y, MID - .1), (hi, y, MID - .1), "u", .18, .06, tint=STEEL)
    for y in (-.95, .95):
        steel.bar(m, (x0, y, MID - 1.1), (x1, y, MID - .2), "l", .07, tint=STEEL)
    with m.at(s * (W + .67), 4.15, 0, turn=180):
        steel.stair(m, MID, 3.15, 1.12, tint=STEEL, rail=WARN, riser=.195, plain=True)
    box(m, "concrete", (s * (W + .67) - .8, 3.75, -.5), (s * (W + .67) + .8, 4.9, .035), .01, hide="b", tint="#b3aea1")
    if s > 0:
        round_the_corner(m)
    else:
        steel.guard(m, [(x0, -.97, MID), (x1, -.97, MID), (x1, 1., MID)], 1.05, 2, tint=WARN, plain=True)


def round_the_corner(m):
    """Grating from the landing past the head of the flight and back to the gallery, hung outside the stair."""
    a, b = W + 1.34, W + 2.2
    steel.grating(m, W + 1.3, -1, b, EDGE - .05, MID, along="y", tint="silver", plain=True)
    steel.grating(m, W, D + .02, W + 1.3, EDGE - .05, MID, along="x", tint="silver", plain=True)
    for p, q in (((b, -1), (b, EDGE)), ((a, 1), (a, D)), ((W, EDGE - .03), (b, EDGE - .03)), ((W, D), (a, D)), ((a, -1), (b, -1))):
        steel.bar(m, (*p, MID - .1), (*q, MID - .1), "u", .18, .06, tint=STEEL)
    for x, y in ((b - .04, -.9), (b - .04, 2.8), (b - .04, EDGE - .1), (a + .02, 4.9)):
        bits.steel_post(m, x, y, .0, MID - .19, .09)
        box(m, "concrete", (x - .2, y - .2, -.5), (x + .2, y + .2, .0), .01, hide="b", tint="#b3aea1")
    steel.guard(m, [(W, -.97, MID), (b - .03, -.97, MID), (b - .03, EDGE - .08, MID), (W + .06, EDGE - .08, MID)], 1.05, 2, tint=WARN, plain=True)
    steel.guard(m, [(a, 1.05, MID), (a, D + .02, MID), (W + .02, D + .02, MID)], 1.05, 2, tint=WARN, plain=True)


# what stands about --------------------------------------------------------------------------------------------

def downstairs(m):
    """Under the gallery: boots on their mats, the hose, orders on the board, somebody's bicycle."""
    with m.along((W, D), (-W, D)):
        gap = 29.2 / 12
        place = lambda k: W + 14.6 - gap * k          # the pier of wall left of bay k
        bits.hose_cabinet(m, place(7), 1.2), bits.papers(m, place(6) - .02, 1.66), bits.papers(m, place(2), 1.66, .9, .7, 6)
        fittings.extinguisher(m, place(11), 0, 1.35)
        bits.placard(m, [("QUIET HOURS", "army", FIRE, 0, .1, .6, .1), ("2200 TO 0500", "army", "#33372f", 0, -.01, .6, .08), ("SCREAMING IN Q5 ONLY", "plain", "#33372f", 0, -.12, .6, .07)], place(10), 1.75, .74, .42)
        bits.drift(m, 1., 9., .1, .3, -.3, .06), bits.drift(m, 21., 29., .13, .35, -.3, .06)
    for k in DOORS:
        fittings.door_mat(m, SPOTS[k], D + .52, .06, turn=180)
        props.prop(m, "boots", SPOTS[k] + .78, D + .14, FOOT, turn=m.rnd(-15, 15), light=True)
    props.prop(m, "boots", SPOTS[6] + 1.08, D + .14, FOOT, turn=-25, light=True)
    with m.at(-4.9, D + .55, .06, turn=90, lean=0):
        wheels.bicycle(m, tint="#566159")
    props.prop(m, "crate_army", 6.1, D + .62, .06, 6, light=True), props.prop(m, "crate_army", 6.1, D + .62, .36, -4, light=True)


def upstairs(m):
    """On the gallery: the firm's name on the rail, working clothes drying, a chair where one may smoke."""
    with m.at(0, EDGE + .0, MID + .58, turn=180):
        bits.unit_board(m, "MERRYWEATHER", "QUARTERS 1 TO 6   RENT IS DEDUCTED")
    olive = [("shirt", "plain", "#7c8062"), ("trousers", "plain", "#8a8266"), ("shirt", "plain", "#5f6650"), ("towel", "plain", "#b9b29b"), ("shirt", "plain", "#7c8062"), ("trousers", "plain", "#6c6a55")]
    cloth.washing(m, (7.35, EDGE - .16, 4.36), (12.1, EDGE - .16, 4.36), .08, olive, .9, order=True)
    props.prop(m, "chair_plastic", -5.1, D + .42, MID, 200, tint="#9aa08f", light=True), props.prop(m, "bucket", -4.5, D + .3, MID, light=True)
    props.prop(m, "boots", SPOTS[10] - .8, D + .15, MID, 10, light=True), props.prop(m, "boots", SPOTS[2] + .8, D + .15, MID, -12, light=True)
    props.prop(m, "crate_army", -11.9, D + .3, MID, 2, light=True)


def gym(m):
    """In the shade of the left landing: a bench, a bar with its plates, more plates against the wall."""
    with m.at(-W - .86, -.15, 0):
        floor(m, "canvas", [(-.75, -1.5), (.72, -1.5), (.72, 1.2), (-.75, 1.2)], .02, tint="#55534d")
        box(m, "canvas", (-.15, -.95, .42), (.15, .25, .49), .02, tint="#3f443c")
        for y in (-.8, .1):
            box(m, "steel", (-.2, y - .03, 0), (.2, y + .03, .05), .004, tint=WARN), rod(m, "steel", (0, y, .05), (0, y, .42), .03, 6, tint=WARN)
        for s in (-1, 1):
            rod(m, "steel", (s * .42, .22, 0), (s * .42, .22, 1.02), .028, 6, tint=WARN), box(m, "steel", (s * .42 - .2, .19, 0), (s * .42 + .2, .25, .04), 0, tint=WARN)
            box(m, "steel", (s * .42 - .03, .17, .98), (s * .42 + .03, .27, 1.05), .004, tint=STEEL)
        rod(m, "chrome", (-.72, .22, 1.07), (.72, .22, 1.07), .014, 7)
        for s in (-1, 1):
            for k, r in enumerate((.21, .21, .15)):
                disc(m, s * (.52 + k * .045), .22, 1.07, r)
        for k in range(3):
            disc(m, .55, -1.1 + k * .07, .2, .2, lean=8)


def disc(m, x, y, z, r, lean=0.):
    """A cast-iron plate standing on its edge, its axis along x."""
    with m.at(x, y, z, lean=90 + lean):
        lathe(m, "iron", [(0, -.016), (r * .55, -.012), (r * .8, -.012), (r * .82, -.02), (r, -.018), (r, .018), (r * .82, .02), (r * .8, .012), (r * .55, .012), (0, .016)], seg=14, limit=50, tint="#3b3d3b")


def behind(m):
    """At the back: coolers on brackets and what has run down from them, the meter, a hose, bins."""
    with m.along((-W, -D), (W, -D)):
        place = lambda k: .4 + 29.2 / 12 * k
        for k, z in ((1, 2.95), (3, .5), (7, 2.95), (9, 2.95), (10, .5), (11, 2.95)):
            rooftop.split(m, place(k), z, drop=.3)
            stain(m, "rustrun", place(k) + .2, z - .15, .5, min(1.5, z - .25), .5)
        fittings.meter(m, place(9), 0, 1.55, 2.35, age=.5, plain=True, head=False)
        fittings.tap_and_hose(m, place(2) + .1, 0, .75, "bottle", plain=True)
        bits.hose_cabinet(m, place(5), 1.15)
        for x in (.25, place(4), place(8), 29.75):
            fittings.downpipe(m, x, 0, .1, 4.72, tint=PALE, out=.5, plain=True)
        lamps.floodlight(m, W, 0, 4.45, tint=STEEL, age=.5)
        bits.stencil(m, "Q 1-6", 25.9, 3.15, .3, "#4c523f")
        bits.drift(m, 3., 13.6, .2, .6, -.3), bits.drift(m, 17., 28., .16, .5, -.3)
    for k, x in enumerate((-4.3, -3.6)):
        bin_(m, x, k)
    box(m, "concrete", (-.75, -D - 1.15, -.5), (.75, -D - .3, .1), .01, hide="bf", tint="#b3aea1")


def bin_(m, x, k):
    street.wheelie_bin(m, x, -D - .72, 0, 180 + m.rnd(-8, 8), "#59624f", ajar=4 + 9 * k, number=f"Q{k + 1}")

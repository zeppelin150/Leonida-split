"""The Green Parakeet from the street: a broad white gable with its name on an arc of green letters, a shed roof round the corner with a fringe of tinsel, and under
it a bar without walls: openings from hip to head, their shutters hooked up under the eave. The side street lies along +x.
"""
import math

import numpy as np

from parts import fittings, lamps, plants_more, props, roofs, rooftop, signs, signs_more, wheels
from parts.doors import Door
from parts.fences import boarded as fence
from parts.walls import corner, reveals, siding, slab
from parts.wear import band
from parts.windows import Window
from shop import letters as writing
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, plate, rod, sweep, tube

from . import lm_bars_bits as bits
from .lm_bars_bits import OUT, sized
from .lm_bars_parakeet_things import GREEN_BIRD, along_arc, hoop_bird, seaside, tinsel

W, FRONT, BACK, EAVE, RISE, FLOOR, KERB = 6.2, 6., -3.6, 3.25, 3.05, .14, 8.55
GREEN, WHITE, TRIM = "#2f7d4b", "#eceae0", "#2b6e44"
TIN, LEDGE, HEAD = "#aeb4b3", .98, 2.34
# openings, as (from, to, kind) along each wall seen from outside, left to right
SIDE = ((.3, 3.5, "mural"), (4.1, 5.5, "door"), (6.0, 9.1, "bar"))
FACE = ((.5, 3.7, "bar"), (4.25, 6.15, "door"), (6.7, 9.6, "bar"))


def walls(m):
    """Clapboard on all four sides, open where the town comes in."""
    gable = lambda long: [(0, FLOOR), (long, FLOOR), (long, EAVE), (long / 2, EAVE + RISE), (0, EAVE)]
    with m.along((W, FRONT), (-W, FRONT)):
        holes = [hole(a, b, k) for a, b, k in FACE]
        siding(m, gable(2 * W), holes, tint=WHITE, age=.45, spots=2)
        for a, b, kind in FACE:
            opening(m, a, b, kind, ("COLD BEER", "FREE AIR")[a > 5])
        corner(m, 0, FLOOR, EAVE, .14, tint=TRIM), corner(m, 2 * W, FLOOR, EAVE, .14, tint=TRIM, side=-1)
        gable_end(m), posters(m), attic(m)
    with m.along((W, BACK), (W, FRONT)):
        long = FRONT - BACK
        siding(m, slab(long, EAVE - FLOOR, FLOOR), [hole(a, b, k) for a, b, k in SIDE if k != "mural"], tint=WHITE, age=.45, spots=1)
        for a, b, kind in SIDE[1:]:
            opening(m, a, b, kind, "HAPPY HOUR 4 TO 4")
        corner(m, 0, FLOOR, EAVE, .14, tint=TRIM), corner(m, long, FLOOR, EAVE, .14, tint=TRIM, side=-1)
        with m.at(1.95, -.02, .55):
            seaside(m, 3.2, 1.85)
        band(m, "splash", 0, long, FLOOR, .5, .5, y=-.024, holes=[hole(a, b, k) for a, b, k in SIDE if k != "mural"])
    with m.along((-W, FRONT), (-W, BACK)):
        blind(m, FRONT - BACK)
    with m.along((-W, BACK), (W, BACK)):
        siding(m, gable(2 * W), [(7.6, FLOOR, 8.8, 2.3)], tint=WHITE, age=.7, spots=3)
        corner(m, 0, FLOOR, EAVE, .14, tint=TRIM), corner(m, 2 * W, FLOOR, EAVE, .14, tint=TRIM, side=-1)
        fittings.vent(m, W, -.03, EAVE + 1.5, w=.6, h=.8, tint="#6a5a48")
        back_door(m, 8.2), attic(m)
    for a, b in (((W, FRONT), (-W, FRONT)), ((W, BACK), (W, FRONT)), ((-W, FRONT), (-W, BACK)), ((-W, BACK), (W, BACK))):
        with m.along(a, b):
            box(m, "concrete", (-.03, -.035, -.6), (np.hypot(a[0] - b[0], a[1] - b[1]) + .03, .2, FLOOR), bevel=.01, hide="f", tint="#8f8b80")


def attic(m, low=3.05):
    """The dark inner side of a gable, which one sees past the edge of the parachute."""
    m.quads("bare", [[(x, .012, low), (x, .012, EAVE + RISE * (x > 0)), (x + W, .012, EAVE + RISE * (x == 0)), (x + W, .012, low)] for x in (0, W)], tint="#4a4036")


def hole(a, b, kind):
    return (a, FLOOR if kind == "door" else LEDGE, b, HEAD)


def opening(m, a, b, kind, words):
    """A hole in the wall: a green frame, a ledge to lean on, and the shutter that closes it, hooked up flat under the roof with its message to those who look up."""
    foot = FLOOR if kind == "door" else LEDGE
    with m.at(0, -.02, 0):                                        # from behind the casing, or light shows between the two
        reveals(m, [(a + .002, foot, b - .002, HEAD - .002)], .224, "gloss", TRIM, sides="lrt")
    for x in (a - .047, b + .047):                                # over the edge of those sheets
        beam(m, "gloss", (x, -.03, foot - .02), (x, -.03, HEAD + .1), .1, .064, up=OUT, bevel=.005, tint=TRIM)
    beam(m, "gloss", (a, -.03, HEAD + .047), (b, -.03, HEAD + .047), .1, .064, up=OUT, bevel=.005, tint=TRIM)
    if kind == "door":
        box(m, "concrete", (a, -.3, -.6), (b, .21, FLOOR + .006), bevel=.012, hide="b", tint="#9a958a")
        for s, x in ((1, a), (-1, b)):
            with m.at(x, .2, FLOOR + .02, turn=s * 104, mirror=s < 0):
                bits.boarded(m, (b - a) / 2 - .02, HEAD - FLOOR - .05, GREEN, 5, brace=True)
        return
    box(m, "varnish", (a - .12, -.3, LEDGE - .05), (b + .12, .3, LEDGE), bevel=.012, tint="#a8693a")
    for x in np.linspace(a + .2, b - .2, 3):
        beam(m, "gloss", (x, -.02, LEDGE - .32), (x, -.24, LEDGE - .05), .06, .05, bevel=.004, tint=TRIM)
    with m.at(a + .02, -.07, HEAD + .02, tip=80):
        w, h = b - a - .04, HEAD - LEDGE - .04
        bits.boarded(m, w, h, GREEN, max(5, round(w / .2)), brace=False)
        writing.flat(m, "gloss", [("#f0ead2", writing.moved(sized(words, w * .8, h * .3, "heavy", 0, 0), w / 2, h * .5))], -.026)
    for x in (a + .25, b - .25):
        rod(m, "iron", (x, -1.2, HEAD + .22), (x, -1.16, HEAD + .55), .006, 4, end="none", tint="black")


def gable_end(m):
    """The vent, the name on its arc, and the house rule."""
    vent, high = (W - .36, 4.35, W + .36, 5.5), EAVE + 1.92
    fittings.vent(m, W, -.03, (vent[1] + vent[3]) / 2, w=.72, h=1.15, tint="#6e5b47")
    letters = writing.moved(along_arc(("THE GREEN", "PARAKEET"), 1.05, 5.6, .375), W, high - .22)
    writing.raised(m, "gloss", letters, .035, -.026, GREEN, "#1d4f30")
    writing.raised(m, "gloss", sized("BAR", 1.0, .3, "slab", W, 4.08), .03, -.026, GREEN, "#1d4f30")
    with m.at(W, -.03, 3.72):
        signs.lettered(m, [("NO SQUAWKING BEFORE NOON", "slab", "cream", 0, 0, 2.5, .15)], 2.8, .25, tint=TRIM, rim="cream", age=.4)
    lamps.floodlight(m, W, -.05, EAVE + RISE - .5, heads=2, tint="grey")
    for x in (W - 2.1, W + 2.1):
        lamps.gooseneck(m, x, -.02, 4.62, reach=.5, tint=TRIM, age=.4)
    band(m, "streaks", 1.5, 2 * W - 1.5, 4.4, .9, .4, y=-.026)


def posters(m):
    """The solid end of the front: who played, who will, who owes."""
    signs_more.posted(m, 11.1, 1.75, 1.9, 1.3, 6, y=-.022)
    signs_more.notice(m, "no_parking", 10.05, 2.05, .3)
    lamps.bulkhead(m, 11.1, -.025, 2.6, age=.5, lights=False)
    with m.at(3.975, -.065, 1.3):
        signs.lettered(m, [("BEER", "slab", GREEN, 0, .2, .3, .12), ("3", "slab", "red", 0, 0, .3, .17), ("CASH", "slab", GREEN, 0, -.2, .3, .1)], .4, .66, tint="#f0ead2", rim=GREEN, age=.3)


def blind(m, long):
    """The side on the neighbour's fence, with an old advertisement that two coats have not hidden."""
    u = Window(.9, 1.0, "sash", (2, 1), trim=TRIM, room="bar", hood=None)
    siding(m, slab(long, EAVE - FLOOR, FLOOR), [u.hole(7.9, 1.3)], tint=WHITE, age=.7, spots=3)
    with m.at(7.9, 0, 1.3):
        u.draw(m)
    corner(m, 0, FLOOR, EAVE, .14, tint=TRIM), corner(m, long, FLOOR, EAVE, .14, tint=TRIM, side=-1)
    m.under = "chips"
    signs_more.painted(m, "WARM WELCOME", 3.3, 2.5, .42, "western", "#3e6f8a", left=.72, laps=(FLOOR, .115))
    signs_more.painted(m, "COLD BEER", 3.3, 1.75, .66, "western", "#a8453a", left=.72, laps=(FLOOR, .115))
    m.under = "spall"
    rooftop.split(m, 6.3, 1.9, tint="white"), fittings.meter(m, 9.1, -.02, 1.5, EAVE - .1)
    band(m, "splash", 0, long, FLOOR, .6, .7, y=-.024), band(m, "streaks", 0, long, EAVE, 1.2, .5, y=-.024)


def back_door(m, x):
    """To the yard: a green leaf that never shuts."""
    with m.at(0, -.02, 0):
        reveals(m, [(x - .598, FLOOR, x + .598, 2.298)], .174, "gloss", TRIM, sides="lrt")
    for s in (-1, 1):
        beam(m, "gloss", (x + s * .65, -.03, FLOOR), (x + s * .65, -.03, 2.4), .1, .064, up=OUT, bevel=.005, tint=TRIM)
    beam(m, "gloss", (x - .6, -.03, 2.35), (x + .6, -.03, 2.35), .1, .064, up=OUT, bevel=.005, tint=TRIM)
    with m.at(x + .6, -.07, FLOOR + .02, turn=160, mirror=True):
        bits.boarded(m, 1.15, 2.1, GREEN, 6, brace=True)


# roofs ------------------------------------------------------------------------------------------------------------------

def roof(m):
    """Stamped tin on the gable and round the corner, white boards under it, and the fringe."""
    style = roofs.Style("tin", TIN, trim=TRIM, under="white", thick=.09, age=.55)
    with m.at(0, (FRONT + BACK) / 2, 0, turn=90):
        slopes = roofs.gable(m, FRONT - BACK, 2 * W, EAVE, RISE, style, over=.14, rake=.32)
        on_roof(m, slopes)
    x1, y1, low, high = W + 1.18, FRONT + 1.62, 2.74, 3.34
    x0 = -W - .35
    for q in ([(x1, y1, low), (x0, y1, low), (x0, FRONT, high), (W, FRONT, high)], [(x1, BACK - .2, low), (x1, y1, low), (W, FRONT, high), (W, BACK - .2, high)]):
        roofs.cover(m, "tin", q, TIN, age=.5)
        m.quads("paint", [np.array([q[1], q[0], q[3], q[2]]) - (0, 0, .034)], tint="#e6e3d8")
    m.quads("paint", [[(x0, FRONT, high - .036), (-W - .1, FRONT, high - .036), (-W - .1, FRONT, high + .004), (x0, FRONT, high + .004)]], tint="#e6e3d8")          # its thickness, where it runs out past the gable
    roofs.cap(m, "tin", (x1, y1, low + .01), (W, FRONT, high + .01), np.array([0, .35, .937]), np.array([.46, 0, .888]), TIN)
    roofs.fascia(m, (x1, y1, low), (x0, y1, low), .13, tint="white"), roofs.fascia(m, (x1, BACK - .2, low), (x1, y1, low), .13, tint="white")
    beam(m, "gloss", (x0 - .01, y1, low - .06), (x0 - .01, FRONT, high - .06), .03, .13, tint="white"), beam(m, "gloss", (x1, BACK - .21, low - .06), (W, BACK - .21, high - .06), .03, .13, tint="white")
    tinsel(m, (x1 + .02, y1 + .035), (x0, y1 + .035), low - .1), tinsel(m, (x1 + .035, BACK), (x1 + .035, y1), low - .1)
    rafters(m, x0, x1, y1, low, high)


def on_roof(m, slopes):
    """A whirlybird for the smoke, a tin patch or two, and the aerial that brought in the fights before there was cable."""
    for slope, things in ((slopes[0], (("turbine", 1.9, 4.4), ("patch", -1.6, 2.3))), (slopes[1], (("patch", 2.2, 3.6), ("aerial", -2.4, 5.2)))):
        for what, x, back in things:
            with roofs.on(m, slope, x, back) as k, m.at(turn=180):
                how = dict(slope=math.degrees(math.atan(k)), on="seam")
                if what == "patch":
                    rooftop.patch(m, "metal", 1.1, .8, tint="#8d8f8a", **how)
                elif what == "aerial":
                    rooftop.aerial(m, 1.9, **how)
                else:
                    rooftop.turbine(m, .19, **how)


def rafters(m, x0, x1, y1, low, high):
    """What holds the shed roof up: a rafter every metre, and white knees wherever there is wall enough. Three bulbs under it light the pavement."""
    for x, y in ((3.3, FRONT + .8), (-2.0, FRONT + .8), (W + .6, 1.5)):
        lamps.bulb(m, x, y, 2.66, .05, cord=.2)
    drop = np.array([0, 0, .08])
    for x in np.arange(x0 + .3, W, 1.02):
        bits.capped(m, "paint", np.array((x, FRONT, high)) - drop, np.array((x, y1 - .03, low)) - drop, .05, .09, hide="t", tint="white")
    for y in np.arange(BACK, FRONT, 1.02):
        bits.capped(m, "paint", np.array((W, y, high)) - drop, np.array((x1 - .03, y, low)) - drop, .05, .09, hide="t", tint="white")
    for u in (-W + .1, W - .25, W - 4., W - 6.45, W - 9.9):
        beam(m, "gloss", (u, FRONT + .03, 2.1), (u, FRONT + 1.15, 2.84), .08, .08, bevel=.006, tint="white")
    for v in (FRONT - .25, FRONT - 3.85, FRONT - 5.8, BACK + .1):
        beam(m, "gloss", (W + .03, v, 2.1), (W + .9, v, 2.84), .08, .08, bevel=.006, tint="white")


def corner_sign(m):
    """A white mast on the corner with an arm that reaches out over the crossing: a black board below it, and on top the bird himself, who may not be fed."""
    x, y, c, s = W - .62, FRONT + .18, math.cos(.3), math.sin(.3)
    beam(m, "gloss", (x, y, 3.2), (x, y, 5.3), .16, .16, bevel=.01, tint="white")
    beam(m, "gloss", (x - .5 * c, y - .5 * s, 5.08), (x + 2.0 * c, y + 2.0 * s, 5.08), .12, .16, bevel=.01, tint="white")
    beam(m, "gloss", (x, y, 4.45), (x + .62 * c, y + .62 * s, 5.02), .09, .09, bevel=.008, tint="white")
    with m.at(x + 1.27 * c, y + 1.27 * s, 0, turn=17.2):
        for u in (-.5, .5):
            fittings.chain(m, (u, 0, 5.0), (u, 0, 4.84))
        plate(m, "paint", oblong(1.3, .98, 0, 4.35), .06, y=-.03, tint="#20242a")
        for way in (0, 180):
            with m.at(turn=way):
                words = [(GREEN, [[oblong(1.24, .92, 0, 4.35), oblong(1.2, .88, 0, 4.35)[::-1]]]), ("#57b04a", sized("The Green", .66, .2, "lobster", .22, 4.6)), ("#57b04a", sized("Parakeet", .68, .22, "lobster", .22, 4.36)), ("#d9b64a", sized("EST. 1890 OR SO", .66, .09, "slab", .22, 4.12))]
                writing.flat(m, "gloss", words, -.034)
                signs_more.mural(m, "parrot", -.38, 4.36, .66, left=.97, y=-.032, swap=GREEN_BIRD)
    hoop_bird(m, x + 1.0 * c, y + 1.0 * s, 5.17, turn=17.2)


# the street and the yard ------------------------------------------------------------------------------------------------

def pavement(m):
    """Concrete with a green kerb on two sides, a bicycle, a can for ends, and the barrels people stand at."""
    m.still = True
    floor(m, "paving", [(-7.3, FRONT - .05), (7.5, FRONT - .05), (7.5, KERB - .18), (-7.3, KERB - .18)], .06, cut=1.1, tint="#c9c2b2")
    floor(m, "paving", [(W - .05, BACK - 4.6), (7.5, BACK - 4.6), (7.5, FRONT - .05), (W - .05, FRONT - .05)], .06, cut=1.1, tint="#c9c2b2")
    m.still = False
    sweep(m, "concrete", [(-.18, -.6), (0, -.6), (0, .05), (-.02, .075), (-.18, .075)], [(7.5, BACK - 4.6, 0), (7.5, KERB, 0), (-7.3, KERB, 0)], tint="#86a98c", cut=1.)
    bits.dropped(m, ("oil", "mud", "blot"), 18, -6.5, FRONT + .3, 7., KERB - .3, .063, (.3, 1.))
    wheels.bicycle(m, -4.9, FRONT + .32, .06, turn=180, tint="coral", stand=False, lean=8)
    street_things(m)


def street_things(m):
    bits.kits(m, stand_up, (1.9, 7.05, .06, 0), (-3.35, 7.1, .06, 50), (6.9, .9, .06, 20))
    for x, y in ((4.9, 6.75), (4.1, 6.72), (3.3, 6.78), (-.6, 6.74), (-1.5, 6.72), (-2.4, 6.78)):
        bits.perch(m, x, y, .06, None, high=.72)
    for y in (2.9, 3.7, 4.6):
        bits.perch(m, 6.95, y, .06, None, high=.72)
    props.prop(m, "bin", -6.7, 7.5, .06)
    with m.at(0, 0, .06):
        signs_more.sandwich(m, x=.15, y=7.85, turn=170, lines=(("TONIGHT", "butter"), ("THE LOOSE TIDES", "chalk"), ("TOMORROW", "butter"), ("SAME, LOUDER", "aqua")))


def stand_up(m):
    """A barrel with a round top to put a glass on. 120 triangles."""
    lathe(m, "varnish", [(.24, 0), (.3, .25), (.31, .45), (.28, .75), (.24, .92), (0, .92)], seg=12, upright=True, limit=60, tint="#8a5a35")
    for z, r in ((.14, .284), (.66, .298), (.3, .311)):
        lathe(m, "iron", [(r + .004, z + .004), (r + .002, z + .045), (r - .022, z + .046)], seg=12, limit=60, tint="grey")
    lathe(m, "gloss", [(0, .92), (.36, .92), (.38, .935), (.37, .955), (0, .955)], seg=16, tint=GREEN)


def kitchen(m):
    """A lean-to for the fryer, older than any permit, with its fan, its bins and its grease."""
    x0, x1, y0, low, high = -5.9, .6, -6.9, 2.3, 2.95
    door = Door(.9, 2.0, "screen", GREEN, trim=TRIM, hood=None)
    u = Window(1.1, .7, "fixed", (2, 1), trim=TRIM, room="kitchen", hood=None, wide=.08)
    with m.along((x0, y0), (x1, y0)):
        siding(m, slab(x1 - x0, low - FLOOR, FLOOR), [door.hole(4.9, FLOOR), u.hole(2.3, 1.15)], tint="#dfe3d2", age=.7, spots=2)
        for x, z, w in ((4.9, FLOOR, door), (2.3, 1.15, u)):
            with m.at(x, 0, z):
                w.draw(m)
        corner(m, 0, FLOOR, low, .11, tint=TRIM), corner(m, x1 - x0, FLOOR, low, .11, tint=TRIM, side=-1)
        fittings.vent(m, .8, -.02, 1.9, w=.4, h=.4, tint="silver"), band(m, "drip", .5, 1.1, 1.7, 1.2, .9, y=-.024)
        fittings.tap_and_hose(m, 3.9, -.02, .6)
    for a, b in (((x1, y0), (x1, BACK)), ((x0, BACK), (x0, y0))):
        with m.along(a, b):
            k = [(0, low), (BACK - y0, high)] if a[0] == x1 else [(0, high), (BACK - y0, low)]
            siding(m, [(0, FLOOR), (BACK - y0, FLOOR), (BACK - y0, k[1][1]), (0, k[0][1])], tint="#dfe3d2", age=.7, spots=1)
    with m.at((x0 + x1) / 2, (y0 + BACK) / 2, 0, turn=180):
        roofs.shed(m, x1 - x0, BACK - y0, low, high, roofs.Style("corrugated", None, trim=TRIM, thick=.07, age=.6, how=dict(under="foot")), over=.3, side=.2)
    with m.at(-3.6, -5.2, low + .07 + (-5.2 - y0) * (high - low) / (BACK - y0), turn=180):          # what stands on a roof falls away to its own front
        rooftop.stack(m, "cowl", 1.1, .16, slope=math.degrees(math.atan2(high - low, BACK - y0)), on="corrugated")
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, BACK)), ((x0, BACK), (x0, y0))):
        with m.along(a, b):
            box(m, "concrete", (-.02, -.03, -.6), (np.hypot(a[0] - b[0], a[1] - b[1]) + .02, .1, FLOOR), bevel=.01, hide="f", tint="#8f8b80")


def yard(m):
    """Behind the corner: a painted fence, a tree that flowers in June, a grill made of an oil drum, and the benches where smokers are sent."""
    x0, x1, y0 = .6, W - .1, -8.1
    m.still = True
    floor(m, "brickfloor", [(x0, y0), (x1, y0), (x1, BACK), (x0, BACK)], .05, cut=1., tint="#c3b6a4"), floor(m, "concrete", [(-6., y0), (x0, y0), (x0, -6.9), (-6., -6.9)], .045, cut=1., tint="#a39e92")
    m.still = False
    fence(m, ((x1, y0), (x1, BACK)), "dog", 1.75, tint="#5d9a72", stuff="paint"), fence(m, ((-6., y0), (2.6, y0)), "dog", 1.75, tint="#5d9a72", stuff="paint"), fence(m, ((4.0, y0), (x1, y0)), "dog", 1.75, tint="#5d9a72", stuff="paint")
    fence(m, ((-6., -6.9), (-6., y0)), "dog", 1.75, tint="#5d9a72", stuff="paint")
    plants_more.tree(m, "poinciana", 4.9, 4.8, clear=2.3, r=.14, x=4.9, y=-6.7)
    lamps.party_lights(m, ((1.2, BACK - .1, 2.9), (4.9, -6.7, 2.5), (x0, y0 + 1.3, 2.4)), lights=False)
    grill(m, 1.4, -4.6)
    bits.kits(m, stand_up, (3.4, -5.1, .05, 0))
    for x, y, t in ((2.7, -5.2, -80), (4.1, -5.0, 100), (3.4, -5.85, 0)):
        bits.perch(m, x, y, .05, None, high=.72)
    with m.at(0, 0, .05):
        props.bins(m, -4.6, -7.5, 0, turn=180), props.prop(m, "crate_plastic", -1.7, -7.5, 0, tint="green"), props.prop(m, "crate_plastic", -1.15, -7.45, 0, tint="red"), props.prop(m, "crate_plastic", -1.4, -7.5, .27, tint="yellow", turn=14)
        props.prop(m, "gas", -2.7, -7.1, 0)
    with m.along((x1 + .03, y0), (x1 + .03, BACK)):
        signs_more.mural(m, "pineapple", 1.0, 1.0, 1.1, left=.9, y=-.02)


def grill(m, x, y):
    """Half an oil drum on legs, its lid thrown back."""
    with m.at(x, y, .05, turn=20):
        for u in (-.38, .38):
            for v in (-.2, .2):
                rod(m, "iron", (u, v * 1.3, 0), (u, v, .62), .018, 5, tint="black")
        a = np.linspace(np.pi, 2 * np.pi, 9)
        net = np.array([[(u, .29 * np.cos(t), .86 + .29 * np.sin(t)) for t in a] for u in (-.45, .45)])
        m.both("rust", net, thick=.0022, under="#3a302a")
        for u, s in ((-.45, -1), (.45, 1)):
            plate_ = [(u, .29 * np.cos(t), .86 + .29 * np.sin(t)) for t in a]
            p = np.array(plate_)
            m.put("rust", p, [(0, k, k + 1)[::s] for k in range(1, 8)], np.repeat([[float(s), 0, 0]], 9, 0), p[:, 1:])
        box(m, "iron", (-.4505, -.2885, .8585), (.4505, .2885, .872), bevel=0, tint="black")
        c, s, t = math.cos(1.85), math.sin(1.85), np.linspace(0, np.pi, 9)
        y, z = .29 * np.cos(t) + .29, .29 * np.sin(t)
        lid = np.stack([np.stack([0 * y + u, c * y - s * z - .3, s * y + c * z + .88], -1) for u in (.45, -.45)])
        m.both("rust", lid, thick=.0022, under="#3a302a")
        tube(m, "iron", [(-.3, .3, .76), (-.3, .37, .76), (.3, .37, .76), (.3, .3, .76)], .012, 5, tint="black")


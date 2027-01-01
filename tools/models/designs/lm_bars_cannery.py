"""The Turtle Cannery: a shed with its gable to the street and a tin porch before it, a longer one across the back, both of boards that were painted once under
another president, and between them and the street a deck of planks round two pens of sea water. The pens are fenced with stakes, as the word wants it.

The ground cannot be dug out, so the deck stands on piles .9 above it and the water lies .5 below the deck: one looks down into the pens, and they end at the ground.
"""
import math

import numpy as np

from parts import birds, docks, fittings, household_more, lamps, props, roofs, rooftop, signs, signs_more
from parts.walls import corner, reveals, siding
from parts.wear import band
from parts.windows import Window
from shop import letters as writing
from shop.outline import oblong
from shop.solids import beam, box, panel, plate, rod, tube

from . import lm_bars_bits as bits
from . import lm_bars_cannery_things as things
from .lm_bars_bits import OUT, sized

DECK, WATER, LOW = .9, .42, .05
HALL = (4.1, -7.5, 12.3, 4.4)                                    # the shed with its gable to the street: x0, y0, x1, y1
LONG = (-12.7, -7.5, 1.3, -2.5)                                  # the one across the back
PENS = ((-11.9, -.9, -6.7, 4.0), (-5.1, -.9, .1, 4.0))
EDGE, PORCH = 5.5, 6.6                                           # where the deck ends towards the street, and the porch
WALL = (1.08, 1.12, 1.17)                                       # the boards' own brown, bleached by the sun
SILVER, DARK, WHITE, GREEN = (1.16, 1.17, 1.18), "#c9c3b8", "#e6e3da", "#2f6b4a"
TIN = dict(pitch=.16, under="foot")


def style(age=.6, trim="#d5cfc4"):
    return roofs.Style("corrugated", None, trim=trim, under="#8d8478", thick=.09, age=age, how=TIN)


# boards --------------------------------------------------------------------------------------------------------------------

def boards(m, outline, holes=()):
    """Silver clapboard, wide in the lap, every board its own grey."""
    siding(m, outline, holes, tint=WALL, stuff="bare", rise=.15, age=0., vary=.08)


def sash(w=.95, h=1.4, room="boxes", hood=False):
    """A white window, the only paint left on the place; some with a lid of tin."""
    return Window(w, h, "sash", (3, 2), trim=WHITE, room=room, hood=None, wide=.1, age=.7, extra=lid if hood else None)


def lid(m, u):
    """A bit of rippled tin on two sticks over a window."""
    w = u.w / 2 + .25
    roofs.cover(m, "corrugated", [(-w, -.55, u.h + .1), (w, -.55, u.h + .1), (w, -.01, u.h + .36), (-w, -.01, u.h + .36)], age=.9, under=True, pitch=.1)
    for s in (-1, 1):
        rod(m, "bare", (s * (w - .1), -.03, u.h - .25), (s * (w - .1), -.5, u.h + .09), .016, 5, tint=DARK)


def slider(m, x, w, h, ajar, n=7):
    """A door of upright planks hanging from a rail under a long board, drawn aside by so much. Its opening is x - w / 2 to x + w / 2 and h high."""
    y = -.06
    box(m, "bare", (x - w / 2 - .15, -.2, DECK + h + .02), (x + w * 1.5 + .1, .0, DECK + h + .05), bevel=.003, tint=DARK), box(m, "bare", (x - w / 2 - .14, -.196, DECK + h - .16), (x + w * 1.5 + .09, -.17, DECK + h + .03), bevel=.003, tint=DARK)
    rod(m, "rust", (x - w / 2 - .1, y - .05, DECK + h - .02), (x + w * 1.5 + .05, y - .05, DECK + h - .02), .022, 6)
    for s in (-1, 1):
        beam(m, "bare", (x + s * (w / 2 + .05), -.024, DECK), (x + s * (w / 2 + .05), -.024, DECK + h), .1, .058, up=OUT, bevel=.004, tint=DARK)
    low = DECK + h - .001          # the boards over the opening, seen from below
    m.quads("bare", [[(x - w / 2, -.034, low), (x - w / 2, .003, low), (x + w / 2, .003, low), (x + w / 2, -.034, low)]], tint=DARK)
    with m.at(x - w / 2 - .04 + ajar, y - .012, DECK + .03):
        plank_door(m, w + .1, h - .06, n)
        for u in (.25, w - .15):
            box(m, "rust", (u - .03, -.06, h - .35), (u + .03, -.04, h - .02), bevel=.004)
        tube(m, "rust", [(w - .02, -.03, 1.0), (w - .02, -.09, 1.02), (w - .02, -.09, 1.28), (w - .02, -.03, 1.3)], .014, 5)


def plank_door(m, w, h, n):
    """Bare planks, two ledges and the long brace across them."""
    step = w / n
    for k in range(n):
        box(m, "bare", (k * step + .003, -.022, 0), ((k + 1) * step - .003, .012, h), bevel=0, cut=1.1, tint=SILVER, vary=.08)
    for z in (.16, h - .2):
        beam(m, "bare", (.01, -.034, z), (w - .01, -.034, z), .15, .026, up=OUT, bevel=.004, tint=DARK)
    beam(m, "bare", (.1, -.033, h - .28), (w - .1, -.033, .25), .15, .024, up=OUT, bevel=.004, tint=DARK)


def under(m, x0, y0, x1, y1):
    """What a shed stands on: piles with the tide's mark, and dark behind them."""
    for a, b in (((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))):
        long = math.dist(a, b)
        with m.along(a, b):
            panel(m, "dark", [(0, -.6), (long, -.6), (long, DECK), (0, DECK)], y=.16, cut=1.4, upright=True, tint="#8b8071")
            beam(m, "bare", (0, .0, DECK - .128), (long, .0, DECK - .128), .24, .08, up=OUT, bevel=.006, cut=2., tint=DARK)
            for x in np.linspace(.15, long - .15, max(2, round(long / 2.2) + 1)):
                docks.pile(m, x, .06, -.6, DECK - .2, .13, water=.05, plain=True)


# the sheds -----------------------------------------------------------------------------------------------------------------------

def hall(m):
    """The one with its face to the street, where the soup was made and the tickets are sold."""
    x0, y0, x1, y1 = HALL
    w, d, eave, rise = x1 - x0, y1 - y0, DECK + 2.75, 1.75
    gable = [(0, DECK), (w, DECK), (w, eave), (w / 2, eave + rise), (0, eave)]
    with m.along((x1, y1), (x0, y1)):
        shop = Window(1.5, 1.15, "fixed", (3, 2), trim=WHITE, room="shop", hood=None, wide=.1)
        holes = [(2.9, DECK, 5.3, DECK + 2.3), shop.hole(1.35, DECK + .85), shop.hole(6.9, DECK + .85)]
        boards(m, gable, holes)
        for x in (1.35, 6.9):
            with m.at(x, 0, DECK + .85):
                shop.draw(m)
        reveals(m, [(2.9, DECK, 5.3, DECK + 2.3)], .16, "bare", DARK, sides="lrt"), slider(m, 4.1, 2.4, 2.3, 1.5)
        corner(m, 0, DECK, eave, .15, tint=DARK), corner(m, w, DECK, eave, .15, tint=DARK, side=-1)
        writing.raised(m, "gloss", sized("TURTLE CANNERY", 4.7, .46, "slab", w / 2, eave + .5), .05, -.03, "white", "#8d7f62")
        for x in (w / 2 - 1.7, w / 2 + 1.7):
            lamps.gooseneck(m, x, -.03, eave + .78, reach=.45, tint=GREEN, age=.5)
        big_turtle(m, w / 2, eave + rise + .26)
    with m.along((x1, y0), (x1, y1)):
        side = [(1.2, DECK + .75, sash(hood=True)), (3.25, DECK + .75, sash()), (10.2, DECK + .75, sash(hood=True))]
        boards(m, [(0, DECK), (d, DECK), (d, eave), (0, eave)], [u.hole(x, z) for x, z, u in side])
        for x, z, u in side:
            with m.at(x, 0, z):
                u.draw(m)
        slider(m, 7.0, 1.7, 2.2, 0.)
        corner(m, 0, DECK, eave, .15, tint=DARK), corner(m, d, DECK, eave, .15, tint=DARK, side=-1)
        herd(m, 4.95)
    with m.along((x0, y1), (x0, y0)):
        boards(m, [(0, DECK), (d, DECK), (d, eave), (0, eave)]), corner(m, 0, DECK, eave, .15, tint=DARK), corner(m, d, DECK, eave, .15, tint=DARK, side=-1)
    with m.along((x0, y0), (x1, y0)):
        u = sash()
        boards(m, gable, [u.hole(2.0, DECK + .75), u.hole(6.2, DECK + .75)])
        for x in (2.0, 6.2):
            with m.at(x, 0, DECK + .75):
                u.draw(m)
        fittings.vent(m, w / 2, -.03, eave + .8, w=.9, h=.7, tint=DARK), fittings.downpipe(m, .3, 0, .1, eave - .1, tint="grey")
        corner(m, 0, DECK, eave, .15, tint=DARK), corner(m, w, DECK, eave, .15, tint=DARK, side=-1)
        signs_more.painted(m, "SOUP", w / 2 + .1, DECK + 1.9, .8, "slab", "#7a3b30", left=.72, y=-.03)
    with m.at((x0 + x1) / 2, (y0 + y1) / 2, 0, turn=90):
        roofs.gable(m, d, w, eave, rise, style(), over=.35, rake=.3)
    under(m, *HALL)


def herd(m, x):
    """The board that brought the cars off the road in 1958, and the one that had to be added."""
    with m.at(x, -.03, DECK + 1.8):
        signs.lettered(m, [("SEE HORACE", "slab", "#3a2a1c", 0, .24, 1.7, .24), ("400 LBS · BRING YOUR CAMERA", "slab", "#3a2a1c", 0, .0, 1.8, .11), ("HE IS NOT SOUP", "marker", "#b8342a", 0, -.24, 1.6, .2)], 1.96, .8, tint="#dcc274", age=.5)


def big_turtle(m, x, z):
    """The turtle on the gable, cement over chicken wire, seen from every boat that comes in."""
    beam(m, "bare", (x, -.1, z - 1.), (x, -.1, z + .1), .14, .1, bevel=.006, tint=DARK)
    with m.at(x, -.3, z + .12, lean=-8):
        with m.at(tip=72, size=1.8):
            things.turtle(m, shell="#8f8a4a", seam="#3a3b22", skin="#a3a468", seg=32, stroke=(84., 62.))


def porch(m):
    """A tin lid on five posts before the door, a painted board along it, and the two views of the deep in frames of rope."""
    x0, _, x1, y = HALL
    a, b, low, high = x0 - .25, x1 + .25, DECK + 2.3, DECK + 2.72
    roofs.cover(m, "corrugated", [(b, PORCH + .25, low), (a, PORCH + .25, low), (a, y, high), (b, y, high)], age=.7, under=True, pitch=.1)
    for x in np.linspace(a + .1, b - .1, 10):
        bits.capped(m, "bare", (x, y, high - .07), (x, PORCH + .2, low - .05), .05, .1, tint=DARK)
    beam(m, "bare", (a, PORCH, low - .2), (b, PORCH, low - .2), .1, .18, bevel=.006, tint=DARK)
    for x in (x0 + .05, x0 + 2.9, x0 + 5.3, x1 - .05):
        beam(m, "bare", (x, PORCH, DECK), (x, PORCH, low - .28), .14, .14, bevel=.012, tint=SILVER)
    for x in (x0 + 1.4, x1 - 1.4):
        lamps.bulb(m, x, PORCH - .5, low - .1, .05, cord=.18)
    with m.along((b, PORCH + .3), (a, PORCH + .3)):
        box(m, "paint", (0, -.01, low - .28), (b - a, .02, low + .0), bevel=.004, tint=GREEN)
        writing.flat(m, "paint", [("#ece2c0", sized("AQUARIUM  ·  THE ISLAND'S ONLY TURTLES WHO STAYED ON PURPOSE", b - a - .6, .17, "slab", (b - a) / 2, low - .14))], -.013)
        band(m, "streaks", 0, b - a, low, .26, .5, y=-.016)
    with m.along((x1, PORCH + .08), (x0, PORCH + .08)):
        for x in (2.9, 5.3):
            plate(m, "paint", oblong(.26, 1.7, x, DECK + 1.1), .025, y=-.025, tint="#e6dcb8")
            for k, c in enumerate("ENTRANCE"):
                writing.flat(m, "paint", [("#2a2622", sized(c, .17, .14, "slab", x, DECK + 1.82 - k * .205))], -.028)
    for x, turn, pic in ((x0 + .5, 0, 0), (x1 - .5, 0, 1)):
        with m.at(x, PORCH + .45, low + .4, turn=180 + turn, tip=-6):
            view(m, pic)


def view(m, which, w=1.95, h=.8):
    """A painting of the sea floor by the cannery's bookkeeper, framed in ship's rope."""
    plate(m, "paint", oblong(w, h), .03, y=-.03, tint="#173f44")
    deep = [("#1f5a58", swell(w, h, -.05)), ("#2f6f5f", swell(w, h, -.25, 2.)), ("#8f8a5a", swell(w, h, -.38, 4.))]
    writing.flat(m, "paint", deep, -.033)
    for name, x, z, s in (((("marlin", -.28, .07, .8), ("fish", .6, .0, .34), ("fish", .42, .22, .24)), (("turtle", .3, .07, .6), ("lobster", -.6, -.1, .36), ("manatee", -.3, .17, .42)))[which]):
        signs_more.mural(m, name, x, z, s, left=.97, y=-.032)
    for (p, q), (r, s) in zip(oblong(w + .06, h + .06), np.roll(oblong(w + .06, h + .06), -1, 0)):
        tube(m, "rope", [(p, -.035, q), (r, -.035, s)], .042, 7)
    for s in (-1, 1):
        rod(m, "bare", (s * w * .4, .02, -h / 2), (s * w * .4, .12, -h / 2 - .35), .03, 5, tint=DARK)


def swell(w, h, z, turn=0.):
    """A swell of rock or weed from edge to edge of a painting."""
    x = np.linspace(-w / 2 + .01, w / 2 - .01, 22)
    top = np.clip(z + .06 * np.sin(x * 4 + turn) + .04 * np.sin(x * 11 + turn), -h / 2 + .02, h / 2)
    return [[np.concatenate([[(x[0], -h / 2 + .01), (x[-1], -h / 2 + .01)], np.stack([x, top], -1)[::-1]])]]


def long_shed(m):
    """The fish house across the back: two doors wide enough for a cart, four windows, one of them lit by nobody, pelicans on the ridge."""
    x0, y0, x1, y1 = LONG
    w, d, eave, rise = x1 - x0, y1 - y0, DECK + 2.5, 1.35
    with m.along((x1, y1), (x0, y1)):
        units = [(1.5, DECK + .7, sash()), (6.1, DECK + .7, sash(1.5, 1.4, "boxes", True)), (8.7, DECK + .7, sash())]
        door = (2.75, DECK, 4.55, DECK + 2.15)
        boards(m, [(0, DECK), (w, DECK), (w, eave), (0, eave)], [u.hole(x, z) for x, z, u in units] + [door])
        for x, z, u in units:
            with m.at(x, 0, z):
                u.draw(m)
        reveals(m, [door], .16, "bare", DARK, sides="lrt"), slider(m, 3.65, 1.8, 2.15, 1.15)
        slider(m, 11.1, 1.8, 2.15, 0.)
        corner(m, 0, DECK, eave, .15, tint=DARK), corner(m, w, DECK, eave, .15, tint=DARK, side=-1)
        museum(m, 7.6), signs_more.notice(m, "no_diving", 9.75, DECK + 1.6), lamps.bulkhead(m, 11.1, -.03, eave - .05, age=.7)
        band(m, "streaks", 0, w, eave, .9, .4, y=-.03, holes=[u.hole(x, z) for x, z, u in units] + [door])
    with m.along((x0, y0), (x1, y0)):
        units = [(2.2, DECK + .7, sash()), (9.9, DECK + .7, sash())]
        boards(m, [(0, DECK), (w, DECK), (w, eave), (0, eave)], [u.hole(x, z) for x, z, u in units])
        for x, z, u in units:
            with m.at(x, 0, z):
                u.draw(m)
        slider(m, 5.2, 1.8, 2.15, 0.)
        corner(m, 0, DECK, eave, .15, tint=DARK), corner(m, w, DECK, eave, .15, tint=DARK, side=-1)
        harbour_side(m)
    gable = [(0, DECK), (d, DECK), (d, eave), (d / 2, eave + rise), (0, eave)]
    for a, b in (((x0, y1), (x0, y0)), ((x1, y0), (x1, y1))):
        with m.along(a, b):
            u = sash()
            boards(m, gable, [u.hole(d / 2, DECK + .7)])
            with m.at(d / 2, 0, DECK + .7):
                u.draw(m)
            fittings.vent(m, d / 2, -.03, eave + .45, w=.5, h=.5, tint=DARK), corner(m, 0, DECK, eave, .15, tint=DARK), corner(m, d, DECK, eave, .15, tint=DARK, side=-1)
    with m.at((x0 + x1) / 2, (y0 + y1) / 2, 0):
        slopes = roofs.gable(m, w, d, eave, rise, style(.75), over=.4, rake=.3)
        with roofs.on(m, slopes[0], -1.6, 1.3) as k:
            with m.at(turn=180):
                rooftop.skylight(m, .9, 1.1, slope=math.degrees(math.atan(k)), on="corrugated")
    for x, t, big in ((-10.6, 160, 1), (-8.9, 200, 0), (-3.1, 150, 1), (-.4, 210, 0)):
        (birds.pelican if big else birds.gull)(m, x, (y0 + y1) / 2, eave + rise + .09, t)
    under(m, *LONG)


def harbour_side(m):
    """The side the boats saw: what was sold here in letters as long as an arm, a walk for visitors, the owner's oars, and a ring for the clumsy."""
    m.under = "chips"
    signs_more.painted(m, "FISH", 12.0, DECK + 1.75, .72, "slab", "#e2ddcf", left=.8, laps=(DECK, .15))
    signs_more.painted(m, "ICE · BAIT", 12.0, DECK + 1.05, .34, "slab", "#e2ddcf", left=.8, laps=(DECK, .15))
    m.under = "spall"
    household_more.oars(m, 3.45, DECK + 1.25, 1.9, 20, tip="#4f9a90")
    with m.at(7.55, -.03, DECK + 1.35):
        arrow = [(-.95, -.15), (.75, -.15), (.95, 0), (.75, .15), (-.95, .15)]
        signs.lettered(m, [("HARBOR WALK", "slab", "#b8342a", -.1, 0, 1.45, .17)], shape=arrow, tint="#e4dfd0", age=.6)
    lamps.bulkhead(m, 5.2, -.03, DECK + 2.36, age=.7, lights=False)
    props.hang(m, "lifering", 8.95, 2.3, -.04, tint="#d98a4a")


def museum(m, x):
    """A blue board of 1984 with a turtle on it, and the hours."""
    with m.at(x, -.03, DECK + 1.55):
        plate(m, "gloss", oblong(.95, 1.5), .03, y=-.03, tint="#2f6fb0")
        words = [("white", sized("TURTLE", .8, .2, "heavy", 0, .55) + sized("MUSEUM", .8, .17, "heavy", 0, .32)), ("#f0d25a", sized("OPEN WHEN|SOMEBODY IS IN", .75, .2, "heavy", 0, -.56)), ("white", [[oblong(.89, 1.44), oblong(.86, 1.41)[::-1]]])]
        writing.flat(m, "gloss", words, -.033)
        signs_more.mural(m, "turtle", 0, -.1, .62, left=.98, y=-.032)


# roofs over nothing ------------------------------------------------------------------------------------------------------------

def engine_room(m):
    """Between the sheds, under a lid of rust: the boiler, two cookers and the wheel that turned the belts."""
    x0, x1, y0, y1 = 1.45, 3.95, -2.9, 3.3
    low, high = DECK + 2.2, DECK + 2.65
    roofs.cover(m, "corrugated", [(x0 - .2, y1 + .3, low), (x0 - .2, y0, low), (x1 + .12, y0, high), (x1 + .12, y1 + .3, high)], age=.78, under=True, pitch=.14)
    for y in np.linspace(y0 + .1, y1, 5):
        beam(m, "bare", (x0 - .1, y, low - .07), (x1 + .1, y, high - .08), .06, .1, bevel=0, tint=DARK)
    for y in (y1 - .1, .3, y0 + .2):
        beam(m, "bare", (x0 + .05, y, DECK), (x0 + .05, y, low - .1), .14, .14, bevel=.012, tint=DARK)
    beam(m, "bare", (x0 + .05, y0, low - .16), (x0 + .05, y1 + .1, low - .16), .1, .14, bevel=.006, tint=DARK)
    things.boiler(m, 3.0, -1.1, DECK, turn=92, top=6.7)
    things.retort(m, 2.35, 1.35, DECK, turn=160, ajar=62), things.retort(m, 3.35, 2.35, DECK, turn=185)
    things.flywheel(m, 2.0, -2.3, DECK, turn=90, r=.62)
    with m.at(0, 0, DECK):
        props.prop(m, "drum_rust", 3.6, .55, 0), props.prop(m, "crate_wood", 2.1, 2.75, 0, turn=12), props.prop(m, "toolbox", 2.1, 2.75, .36, turn=12)
    with m.at(2.45, y1 + .32, low + .05, turn=180):
        signs.lettered(m, [("STAND CLEAR OF THE PAST", "stencil", "#e7b93c", 0, 0, 1.9, .14)], 2.2, .26, tint="#2f2a26", rim="#e7b93c", age=.5, back=True)
    rod(m, "iron", (3.05, -1.85, 6.0), (4.9, -3.0, 4.6), .005, 4, end="none", tint="black"), rod(m, "iron", (3.05, -1.85, 6.0), (.9, -3.4, 4.3), .005, 4, end="none", tint="black")


def lines(m):
    """Flags from the corner of the front shed to the lamp between the pens, and on to the fish house, as on the day it opened. None before the name."""
    mast = (-7.15, EDGE - .45, DECK + 3.1)
    signs_more.bunting(m, (HALL[0] - .2, HALL[3] + .3, DECK + 2.72), mast, .5), signs_more.bunting(m, mast, (LONG[0] - .2, LONG[3] + .35, DECK + 2.5), .45)

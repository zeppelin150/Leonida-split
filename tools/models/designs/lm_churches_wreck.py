"""Wreckers' Lookout: where the salvors of Cayo Hueso kept what the reef brought them, and the timber tower from which they saw it coming. This file has the hall with its
curly false front, the open wing beside it and the roofs; stairs and tower are in lm_churches_wreck_tower.py, the yard in lm_churches_wreck_yard.py.

One can walk up: from the yard to the deck on the wing, from there to the hall's roof and round and round to the top.
"""
import numpy as np

from parts import fittings, lamps, modern, rooftop, roofs, signs, signs_more, walls, wear
from parts.doors import Door
from parts.windows import Window, slats
from shop import letters as writing
from shop.colour import shade
from shop.order import model
from shop.outline import arc
from shop.solids import beam, box, lathe, panel, plate, rod

from .lm_churches import mended, weathering
from .lm_churches_wreck_tower import DECK, GREY, boards, felt, flight, rail, swag, tower
from .lm_churches_wreck_yard import yard

OLD, DARK, TRIM, LOW = "#f1eadc", "#a89f90", "#c9bfac", -.6
LEFT, RIGHT, FRONT, BACK = 4.4, -9.4, 3.4, -7.6                     # the hall, as the viewer in the street has it
EDGE, OPEN, TAIL = 8.2, -.6, -6.                                  # the wing: its outer side, where its open porch ends, its back
HIGH, FALL, TOP = 5.85, .112, 7.2
LANDING = (-2.2, -1.0)


def over(y):
    """How high the hall's roof lies at y."""
    return HIGH + (y - 3.3) * FALL


@model("cayo_wreckers_lookout", dirt=.7, soil="#857a66")
def wreckers_lookout(m, n):
    """First up the stairs with a spyglass owned the wreck; the second owned the rope."""
    false_front(m)
    hall(m)
    corners(m)
    hall_roof(m)
    wing(m)
    climb(m)
    tower(m, 2.3, -2.3, TOP)
    yard(m)


def wall(m, a, b, outline, things=(), tint=OLD, age=0.):
    """Lapped boards that have not seen paint since the Maine."""
    with m.along(a, b):
        with weathering(m, 0, min(z for _, z in outline[2:])):
            walls.siding(m, outline, [u.hole(x, z) for x, z, u in things], tint, stuff="bare", age=age, vary=.09)
        mended(m, outline[1][0], LOW, min(z for _, z in outline[2:]), [u.hole(x, z) for x, z, u in things], int(outline[1][0] * 2.2))
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)


def window(w=.9, h=1.1, room="boxes", **how):
    return Window(w, h, panes=(3, 2), plain=True, room=room, trim=TRIM, case="wood", hood=None, **how)


# the front ----------------------------------------------------------------------------------------------------------------

def false_front(m):
    """Boards higher than there is any house behind them, in steps and then in a curl, with the name on them in white."""
    wide, mid = LEFT - RIGHT, (LEFT - RIGHT) / 2
    low = [(mid + 2.95, 6.79), (mid + 2.65, 7.05), (mid - 2.65, 7.05), (mid - 2.95, 6.79)]
    curl = [(mid + 2.3 * np.cos(t), 7.05 + 1.08 * np.sin(t)) for t in np.linspace(0, np.pi, 11)]
    door = (mid - 1.45, LOW, mid + 1.45, 3.1)
    with m.along((LEFT, FRONT), (RIGHT, FRONT)):
        with weathering(m, 0, 6.6):
            walls.siding(m, [(0, LOW), (wide, LOW), (wide, 6.3), (0, 6.3)], [door], OLD, stuff="bare", age=0, vary=.1)
            for outline in ([(1.9, 6.3), (wide - 1.9, 6.3), (wide - 1.9, 6.79), (1.9, 6.79)], low[2:] + low[:2], curl):
                walls.siding(m, outline, (), OLD, stuff="bare", age=0, vary=.1)
        mended(m, wide, LOW, 6.3, [door, (mid - 2.9, 4., mid + 2.9, 6.1), (mid - 1.9, 0, mid + 1.9, 4)], 46)
        _capping(m, wide, mid, curl)
        with m.at(mid):
            _big_door(m)
        _name(m, mid)
        for x in (1.9, wide - 1.9):
            _batwing(m, x, 4.05)
            _hatch(m, x + .4 * (x > 5) - .3, .95)
        _mine(m, 2.55, 6.0)
    with m.along((RIGHT, FRONT - .1), (LEFT, FRONT - .1)):                                     # what the false front looks like from the roof
        for outline in ([(0, 5.3), (wide, 5.3), (wide, 6.3), (0, 6.3)], [(1.9, 6.3), (wide - 1.9, 6.3), (wide - 1.9, 6.79), (1.9, 6.79)], [(wide - x, z) for x, z in low[2:] + low[:2]][::-1], [(wide - x, z) for x, z in curl][::-1]):
            panel(m, "bare", outline, tint=DARK)


def _capping(m, wide, mid, curl):
    """A board laid over the top edge, up the steps and round the curl, and one down either end."""
    line = [(-.1, 6.32), (1.88, 6.32), (1.88, 6.81), (mid - 2.95, 6.81), (mid - 2.65, 7.07), *curl[::-1], (mid + 2.65, 7.07), (mid + 2.95, 6.81), (wide - 1.88, 6.81), (wide - 1.88, 6.32), (wide + .1, 6.32)]
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        if np.hypot(x1 - x0, z1 - z0) > .05:
            beam(m, "bare", (x0, .04, z0), (x1, .04, z1), .3, .05, up=(1, 0, 0) if abs(x1 - x0) < .01 else (0, 0, 1), tint=DARK)
    for x in (.06, wide - .06):
        box(m, "bare", (x - .07, -.045, LOW), (x + .07, .05, 6.3), bevel=.006, hide="fb", tint=TRIM)


def _name(m, mid):
    """The firm, its year, and two lamps to read them by."""
    signs_more.painted(m, "WRECKERS'", mid, 5.3, .84, "carved", "chalk", fit=(5.3, .84), arch=.35, left=.93, laps=(LOW, .115), shadow="#3a342c")
    signs_more.painted(m, "LOOKOUT", mid, 4.42, .5, "carved", "chalk", fit=(3.7, .5), left=.93, laps=(LOW, .115))
    signs_more.painted(m, "1838", mid, 7.3, .36, "carved", "chalk", left=1, laps=(LOW, .115))
    for x in (mid - 1.5, mid + 1.5):
        lamps.gooseneck(m, x, -.03, 6.35, .55, plain=True)


def _jambs(m, head, half, spring):
    """The boards beside and above the round head, and the posts the arch stands on."""
    for s in (-1, 1):                                                                           # what the square hole leaves open beside the curve
        part = [p for p in head if s * p[0] >= -.01]
        part = part if s > 0 else part[::-1]
        for (x0, z0), (x1, z1) in zip(part, part[1:]):
            m.quads("bare", [[(x0, -.012, z0), (x0 + s * .35, -.012, z0), (x1 + s * .35, -.012, 3.2), (x1, -.012, z1)][::s]], tint=DARK)
        box(m, "bare", (min(s * (half - .006), s * 1.72), -.09, LOW), (max(s * (half - .006), s * 1.72), .03, spring), bevel=.01, hide="f", tint=TRIM)
        box(m, "bare", (min(s * (half - .05), s * 1.8), -.13, spring - .02), (max(s * (half - .05), s * 1.8), .03, spring + .1), bevel=.01, hide="f", tint=TRIM)


def _leaf(m, s, half, spring):
    """Five planks cut to the curve, two straps, a pull worn bright."""
    for k in range(5):
        a, b = .02 + k * .255, .265 + k * .255
        top = lambda x: spring + np.sqrt(max(half * half - x * x, 0.))
        pts = [(a, -.1), (b, -.1), (b, top(b)), ((a + b) / 2, top((a + b) / 2)), (a, top(a))]
        plate(m, "bare", [(s * x, z) for x, z in pts], .05, y=.03 + m.rnd(0, .008), back=False, tint=shade("#c6bcaa", m.rnd(.85, 1.1)))
    for z in (.35, 1.75):
        box(m, "iron", (min(s * .1, s * 1.24), .012, z), (max(s * .1, s * 1.24), .03, z + .09), bevel=0, hide="f", tint="#3a322b")
    box(m, "iron", (s * .14 - .02, -.04, .95), (s * .14 + .02, .03, 1.3), bevel=.004, tint="#2c2724")


def _big_door(m, half=1.3, spring=1.95):
    """Two leaves of heavy plank under a round head, and round them a wooden arch with the firm's words cut into it."""
    head = arc(half, 0, 180, 12) + (0, spring)
    line = np.concatenate([[(half, LOW)], head, [(-half, LOW)]])
    for s in (-1, 1):
        _leaf(m, s, half, spring)
    m.quads("dark", [[(-half, .09, LOW), (half, .09, LOW), (half, .09, spring + half), (-half, .09, spring + half)]], tint="#1d1a17")
    _jambs(m, head, half, spring)
    m.quads("bare", [[(-.95, .034, 3.0995), (.95, .034, 3.0995), (.95, -.0215, 3.0995), (-.95, -.0215, 3.0995)]], tint=DARK)          # under the boards that show in the top of the arch
    out, inner = arc(1.74, 0, 180, 16) + (0, spring + .1), arc(half, 0, 180, 16) + (0, spring + .1)
    plate(m, "bare", np.concatenate([out, inner[::-1]]), .1, y=-.08, back=False, tint=TRIM)
    words = writing.bowed(writing.lay("SALVAGE & STORES", "slab", .24, space=.16), 1.42)
    writing.flat(m, "paint", [("chalk", writing.moved(words, 0, spring + .1 + 1.42))], y=-.084)
    m.quads("bare", [[(x0, deep, z0) for (x0, z0), deep in ((line[k], -.02), (line[k + 1], -.02), (line[k + 1], .09), (line[k], .09))] for k in range(len(line) - 1)], tint=DARK)


def _batwing(m, x, z, w=2.9, h=1.5):
    """A long shutter hung from above and propped off the wall, and the dark of the loft behind it."""
    m.quads("dark", [[(x - w / 2 + .1, -.03, z), (x + w / 2 - .1, -.03, z), (x + w / 2 - .1, -.03, z + h - .1), (x - w / 2 + .1, -.03, z + h - .1)]], tint="#15130f")
    box(m, "bare", (x - w / 2 - .08, -.09, z + h), (x + w / 2 + .08, 0, z + h + .1), bevel=.008, hide="f", tint=TRIM)
    with m.at(x, -.07, z + h, tip=-24):
        for k in range(7):
            p = -w / 2 + k * w / 6
            box(m, "bare", (p - .045, -.045, -h), (p + .045, .035, 0), bevel=0, tint=("#a9a064", TRIM)[k % 3 > 0])
        for v in (-.05, -h / 2, -h + .05):
            box(m, "bare", (-w / 2, -.052, v - .045), (w / 2, .041, v + .045), bevel=0, hide="lr", tint=TRIM)
        for a, b in ((-h + .09, -h / 2 - .04), (-h / 2 + .04, -.09)):
            slats(m, -w / 2, w / 2, a, b, "#857e70", .11, -.01, .04, back=True, stuff="bare")
    for p in (x - w / 2 + .3, x + w / 2 - .3):
        rod(m, "iron", (p, -.02, z + .1), (p, -.07 - h * .38, z + h * .12), .012, 5, tint="#2c2724")


def _hatch(m, x, z, w=1.35, h=1.3):
    """A closed shutter, boarded and braced like a stable door."""
    for k in range(6):
        a = x - w / 2 + k * w / 6
        box(m, "bare", (a + .004, -.05, z), (a + w / 6 - .004, 0, z + h), bevel=0, hide="f", tint=shade("#a89c7e", m.rnd(.85, 1.12)))
    for v in (z + .12, z + h - .12):
        box(m, "bare", (x - w / 2, -.078, v - .06), (x + w / 2, -.05, v + .06), bevel=.005, hide="f", tint="#a59a62")
    beam(m, "bare", (x - w / 2 + .1, -.064, z + .18), (x + w / 2 - .1, -.064, z + h - .18), .11, .026, up=(0, -1, 0), bevel=0, tint="#a59a62")
    for a, b, c, d in ((-.07, -.08, w + .07, 0), (-.07, h, w + .07, h + .08), (-.07, 0, 0, h), (w, 0, w + .07, h)):
        box(m, "bare", (x - w / 2 + a, -.06, z + b), (x - w / 2 + c, 0, z + d), bevel=.005, hide="f", tint=TRIM)


def _mine(m, x, z, r=.62):
    """The red dish of a ship's fog signal, off the Ana Bolena, hung over the door to the deck."""
    with m.at(x, -.06, z, tip=90):
        lathe(m, "rust", [(0, 0), (r * .9, .02), (r, .1), (r * .97, .13), (r * .6, .06), (.1, .04), (.1, .2), (0, .22)], seg=20, tint="#b8452f")


# the hall ------------------------------------------------------------------------------------------------------------------

def hall(m):
    deep = FRONT - BACK
    sash = window()
    wall(m, (RIGHT, FRONT), (RIGHT, BACK), [(0, LOW), (deep, LOW), (deep, over(BACK)), (0, over(FRONT))], [(2.2, 1.1, sash), (8.6, 1.1, sash), (3.4, 3.35, window(1.3, .8)), (7.4, 3.2, window(1.3, .8))])
    with m.along((RIGHT, FRONT), (RIGHT, BACK)):
        with m.at(5.4, -.03, 2.55):
            signs.lettered(m, [("WRECKS BOUGHT, SOLD", "carved", "chalk", 0, .17, 3.2, .26), ("AND OCCASIONALLY ARRANGED", "carved", "chalk", 0, -.2, 3.2, .17)], 3.5, .85, tint="#4b4338", age=.3, thick=.05)
        fittings.downpipe(m, 10.6, -.03, .1, over(BACK) - .1, out=.15, tint="#8a8378", plain=True)
        lamps.gooseneck(m, 5.4, -.03, 3.15, plain=True)
        wear.band(m, "splash", 0, deep, .02, .7, .7, y=-.03)
    wall(m, (LEFT, BACK), (LEFT, FRONT), [(0, LOW), (deep, LOW), (deep, over(FRONT)), (0, over(BACK))], [(8.9, 3.75, window(1.5, .95)), (9.4, .25, Door(1., 2.1, "plank", "#6b5f4d", trim=TRIM, step=False))])
    back(m, LEFT - RIGHT)


def corners(m):
    """Boards over the ends of the boards, at every corner of hall and wing, and the two narrow ends of the false front."""
    for x, y, sx, sy, top in ((RIGHT, BACK, -1, -1, over(BACK)), (LEFT, BACK, 1, -1, over(BACK)), (EDGE, OPEN, 1, 1, DECK - .2), (EDGE, TAIL, 1, -1, DECK - .2)):
        box(m, "bare", (min(x + sx * .045, x - sx * .1), min(y, y + sy * .045), LOW), (max(x + sx * .045, x - sx * .1), max(y, y + sy * .045), top), bevel=.005, hide="b", tint=TRIM)
        box(m, "bare", (min(x, x + sx * .045), min(y, y - sy * .1), LOW), (max(x, x + sx * .045), max(y, y - sy * .1), top), bevel=.005, hide="b", tint=TRIM)
    for x, out in ((RIGHT, -.045), (LEFT, .045)):
        box(m, "bare", (min(x, x + out), FRONT - .14, LOW), (max(x, x + out), FRONT + .045, 6.3), bevel=.005, hide="b", tint=TRIM)


def back(m, wide):
    """Where the real work went on: a loading door, a meter, a cold shower for the divers."""
    w = window(.8, .9)
    doors = [(10.6, .2, Door(1., 2.1, "plank", "#5f6e66", trim=TRIM, step=False)), (3.2, .2, Door(2.2, 2.3, "plank", "#8c8272", double=True, trim=TRIM, step=False))]
    wall(m, (RIGHT, BACK), (LEFT, BACK), [(0, LOW), (wide, LOW), (wide, over(BACK)), (0, over(BACK))], doors + [(6.2, 1.5, w), (8.4, 1.5, w), (12.5, 1.5, w)])
    with m.along((RIGHT, BACK), (LEFT, BACK)):
        box(m, "concrete", (9.9, -.9, -.4), (11.3, 0, .17), bevel=.015, hide="bf", tint="#a59d8c"), box(m, "dock", (1.9, -1.1, .05), (4.5, 0, .17), bevel=.01, hide="bf")
        fittings.meter(m, 11.7, -.03, 1.5, top=3.9, tint="silver", plain=True)
        lamps.bulkhead(m, 9.75, -.03, 2.3, plain=True), lamps.bulkhead(m, 4.65, -.03, 2.6, plain=True)
        modern.aircon(m, 8.4, 2.75, -.03)
        wear.band(m, "splash", 0, wide, .02, .7, .7, y=-.03, holes=[(x - 1.2, 0, x + 1.2, 3) for x in (3.2, 10.6)])


def hall_roof(m):
    """One long low slope of old sheets towards the back, cut round the foot of the tower."""
    a, b, y0, y1 = RIGHT - .3, LEFT + .25, BACK - .35, FRONT - .06
    q = [(a, y0, over(y0) + .1), (b, y0, over(y0) + .1), (b, y1, over(y1) + .1), (a, y1, over(y1) + .1)]
    roofs.cover(m, "corrugated", q, "#a8a196", plain=True, mix=(("rust", "#a86a48", .2), ("duct", "#7f8b86", .12)))
    under = [(x, y, z - .05) for x, y, z in q[::-1]]
    m.quads("bare", [under], tint=DARK)
    for p, r in (((a, y0), (b, y0)), ((a, y1), (a, y0)), ((b, y0), (b, y1))):
        beam(m, "bare", (*p, over(p[1]) + .055), (*r, over(r[1]) + .055), .05, .19, up=(0, 0, 1), bevel=0, tint=TRIM)
    for x0, x1 in ((a - .025, RIGHT), (LEFT, b + .025)):                                # the two ends that look past the false front
        box(m, "bare", (x0, y1 - .04, over(y1) - .06), (x1, y1 + .02, over(y1) + .14), bevel=0, tint=TRIM)
    for x in np.arange(a + .5, b, 1.1):
        beam(m, "bare", (x, BACK, over(BACK) - .0), (x, y0 + .03, over(y0) - .01), .06, .1, bevel=0, tint=DARK)
    rooftop.spread(m, q, "corrugated", ["vent", "patch", "patch"], avoid=[(9.3, 2.5, 5.2, 5.5)])
    with m.at(2.3, -2.3, 0):                                                             # the boarded foot of the tower
        for p, r in (((2.05, -2.05), (2.05, 2.05)), ((2.05, 2.05), (-2.05, 2.05)), ((-2.05, 2.05), (-2.05, -2.05)), ((-2.05, -2.05), (2.05, -2.05))):
            with m.along(p, r):
                walls.siding(m, [(0, 4.6), (4.1, 4.6), (4.1, TOP - .18), (0, TOP - .18)], (), "#c0ab7f", stuff="bare", age=0, vary=.1)


# the wing -------------------------------------------------------------------------------------------------------------------

def wing(m):
    """Open below at the front, where things are weighed and haggled over; stores behind; a deck on top of it all."""
    shop = window(1.4, 1.1)
    wall(m, (EDGE, OPEN), (LEFT, OPEN), [(0, LOW), (3.8, LOW), (3.8, DECK - .2), (0, DECK - .2)], [(1.0, 1.0, shop), (2.8, .25, Door(1., 2.1, "plank", "#35505c", trim=TRIM, step=False))])
    wall(m, (EDGE, TAIL), (EDGE, OPEN), [(0, LOW), (5.4, LOW), (5.4, DECK - .2), (0, DECK - .2)], [(1.4, 1.1, window())])
    wall(m, (LEFT, TAIL), (EDGE, TAIL), [(0, LOW), (3.8, LOW), (3.8, DECK - .2), (0, DECK - .2)], [(1.9, 1.2, window())])
    boards(m, LEFT, TAIL - .15, EDGE + .1, FRONT - .1, DECK, "#bdb4a4"), felt(m, LEFT + .01, TAIL + .01, EDGE - .01, OPEN - .01, DECK)
    for x in np.arange(LEFT + .15, EDGE, .6):
        beam(m, "bare", (x, TAIL - .1, DECK - .12), (x, FRONT - .15, DECK - .12), .06, .16, bevel=0, cut=9., tint=DARK)
    beam(m, "bare", (LEFT, 3.1, DECK - .3), (EDGE + .1, 3.1, DECK - .3), .16, .2, tint=GREY), beam(m, "bare", (EDGE, 3.2, DECK - .3), (EDGE, OPEN, DECK - .3), .156, .196, tint=GREY)
    for x, y in ((EDGE, 3.1), (6.3, 3.1), (4.55, 3.1), (EDGE, 1.2)):
        box(m, "bare", (x - .1, y - .1, -.5), (x + .1, y + .1, DECK - .398), bevel=.012, hide="b", tint=GREY)
        for dx, dy in ((.5, 0), (-.5, 0)) if y > 2 else ():
            beam(m, "bare", (x, y, DECK - .95), (x + dx, y, DECK - .42), .08, .1, bevel=0, tint=GREY)
    boards(m, LEFT, OPEN, EDGE + .05, 3.2, .22, "#8f8778")
    box(m, "dock", (LEFT + .1, 3.2, -.4), (EDGE, 3.5, .1), bevel=.01, hide="b")
    with m.along((EDGE, 3.22), (LEFT, 3.22)):
        with m.at(1.9, 0, DECK - .48):
            signs.lettered(m, [("OPEN UNTIL THE NEXT WRECK", "carved", "chalk", 0, 0, 3.1, .2)], 3.3, .34, tint="#4b4338", age=.3, back=True)
    rail(m, [(EDGE + .05, LANDING[1], DECK), (EDGE + .05, FRONT - .2, DECK), (LEFT + .1, FRONT - .2, DECK)])
    rail(m, [(LEFT + .1, TAIL - .1, DECK), (EDGE + .05, TAIL - .1, DECK), (EDGE + .05, LANDING[0], DECK)])
    for k, x in enumerate((7.45, 6.25, 5.05)):
        swag(m, x, FRONT - .14, DECK + 1.02, .55)
    swag(m, EDGE + .11, 1.3, DECK + 1.02, .55, turn=-90)
    lamps.onion_lantern(m, 6.3, 1.4, DECK - .2, .35, 1.1, plain=True)


def climb(m):
    """The stair from the yard up to the deck, and the one from the deck to the roof."""
    x = EDGE + .68
    flight(m, (x, 3.24, 0), (x, LANDING[1], DECK), 1.0, sides=(1, -1))
    boards(m, EDGE + .1, LANDING[0], EDGE + 1.22, LANDING[1], DECK, "#bdb4a4")
    for px, py in ((EDGE + 1.15, LANDING[0] + .07), (EDGE + 1.15, LANDING[1] - .07)):
        box(m, "bare", (px - .07, py - .07, -.5), (px + .07, py + .07, DECK - .05), bevel=.008, hide="b", tint=GREY)
    rail(m, [(EDGE + .0515, LANDING[0] + .0015, DECK), (EDGE + 1.17, LANDING[0], DECK), (EDGE + 1.17, LANDING[1], DECK)])          # a hair off the post that stands there already
    flight(m, (5.02, 2.2, DECK), (5.02, -2.1, TOP), 1.0, sides=(1, -1))
    boards(m, LEFT, -3.3, 5.56, -2.1, TOP, "#bdb4a4")
    rail(m, [(5.5, -2.1, TOP), (5.5, -3.25, TOP), (LEFT, -3.25, TOP)])
    for y in (-2.17, -3.2):
        box(m, "bare", (5.42, y - .07, DECK), (5.56, y + .07, TOP - .05), bevel=.008, hide="b", tint=GREY)
    beam(m, "bare", (5.49, -2.17, 4.2), (5.49, -3.2, 6.6), .07, .1, bevel=0, tint=GREY)

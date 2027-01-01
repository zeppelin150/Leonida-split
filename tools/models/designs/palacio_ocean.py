"""The ocean wing of the Palacio del Sol: seven storeys of white balconies that run along the house like waves, each a little further on than the one below, between two round
towers under turquoise domes. On its roof someone is about to be married; two floors down the rooms have stood boarded up since the last storm."""
import math

import numpy as np

from parts.beach import board_rack
from parts.furniture import bar_stool, umbrella
from parts.furniture_light import chair, sunbed
from parts.gardens import potted, tuft
from parts.mouldings import blocks
from parts.plants import bush, hedge
from parts.plants_more import palm, royal
from parts.pools import raised_pool, stadium
from parts.rooftop import condenser, packaged
from parts.wear import band
from parts.wheels import bicycle
from shop.letters import lay, moved, raised
from shop.order import model
from shop.solids import lathe

from .palacio_ground import backdoor, bay, front, grille, service
from .palacio_house import Rooms, deck, end, plain
from .palacio_kit import DEEP, TURQUOISE, WHITE, bars, belt, handrail, kit, parapet, ribbon, room, stamp, strip, towel
from .palacio_sea import dome, seahorse, sun

WALL, PALE, BASE = "#f6ddd0", "#f4ece0", "#e9c3b2"
HALF, DEEPY, LOW, HIGH = 28.56, 10.5, 4.4, 3.1
TOP, END, WIDE, SIDE = LOW + 7 * HIGH, LOW + 5 * HIGH, 42., 9.5
SHAFT = (-13.2, -8.2, 12.95, 30.6)                        # the lift tower: from x to x, how far out, how high
DRUM = (35.3, 3.6, 6.7)                                   # a round tower: its middle and its radius


@model("sol_resort_wing_02", dirt=.45, rays=16)
def wing(m, n):
    rooms = Rooms(accent=TURQUOISE, out=1.0, leaf="vine")
    waves(m, rooms), shaft(m), galleries(m, rooms)
    for s in (1, -1):
        drum(m, rooms, s), rear(m, rooms, s)
    foot(m), behind(m), garden(m)
    deck(m, -HALF, -DEEPY, HALF, DEEPY, TOP + .02, tint="#e8ddca")
    parapet(m, [(HALF, DEEPY), (-HALF, DEEPY), (-HALF, -DEEPY), (HALF, -DEEPY)], TOP, 1., paint=PALE)
    wedding(m, -20.6), roof_pool(m, 15.2), plant_room(m)


# the walls -----------------------------------------------------------------------------------------------------------------------

def swell(f, s):
    """How far the balcony of floor f stands out, at s metres along the front."""
    if f == 0:                                                   # the lowest covers the heads of the columns
        return 2.02 + .25 * np.sin(s * 2 * math.pi / 14.3)
    return 1.55 + .62 * np.sin(s * 2 * math.pi / 14.3 - f * .62) + .14 * np.sin(s * 2 * math.pi / 5.1 + f)


def waves(m, rooms):
    """Thirteen rooms a floor and one long balcony before them all."""
    with m.along((HALF, DEEPY), (-HALF, DEEPY)):
        for x0, n, w in ((0, 9, (HALF - SHAFT[1]) / 9), (HALF - SHAFT[0], 4, (HALF + SHAFT[0]) / 4)):
            rooms.draw(m, [["bare"] * n] * 7, w, HIGH, WALL, x0, LOW, 0)
            k = kit("screen")
            blocks(k, "stucco", [(-.07, -.85, 0)], [(.07, 0, HIGH - .24)], "klr", "clean")
            stamp(m, k, [(x0 + w * c, 0, LOW + HIGH * f) for f in range(7) for c in range(n + 1) if 0 < x0 + w * c < 2 * HALF], WHITE)
            _things(m, rooms, x0, n, w)
        s = np.linspace(0, 2 * HALF, 65)
        for f in range(8):
            with m.at(0, 0, LOW + HIGH * f):
                ribbon(m, np.column_stack([s, -swell(f, s)]), "solid" if f < 7 else "none", WHITE, thick=.26 if f < 7 else .5, accent=TURQUOISE if f % 7 else WHITE, paint=WHITE)
        _boards(m)


def _boards(m):
    """Four rooms that have been boarded up since the storm."""
    for c, f in ((6, 5), (7, 5), (8, 5), (7, 4)):
        x = (HALF - SHAFT[1]) / 9 * (c + .5)
        with m.at(x, -.03, LOW + HIGH * f, turn=m.rnd(-.4, .4)):
            blocks(m, "freshply", [(-1.5, -.02, .02), (-.28, -.02, .04), (.94, -.02, .02)], [(-.29, 0, 2.42), (.93, 0, 2.45), (1.5, 0, 2.42)], "klrt", "#e9d3a8")
            blocks(m, "bare", [(-1.6, -.06, .6), (-1.6, -.06, 1.8)], [(1.6, -.02, .69), (1.6, -.02, 1.89)], "klrtb", "#c8a878")


def _things(m, rooms, x0, n, w):
    """Chairs, towels and green on the waves, each where that floor's edge runs."""
    rooms.things()
    shut = {(5, 6), (5, 7), (5, 8)} if n > 4 else set()
    at = np.array([(x0 + w * (c + .5) + m.rnd(-.3, .3), swell(f, x0 + w * (c + .5)), LOW + HIGH * f) for f in range(7) for c in range(n) if (f, c) not in shut])
    some = lambda share: m.dice.random(len(at)) < share
    stamp(m, rooms.known["chairs"], at[some(.85) & (at[:, 1] > 1.25)] * (1, 0, 1) + (0, .1, 0), paints=None)
    cloth = towel(0, 1.05, True)
    piece = 2 * HALF / 64
    for (x, _, z), die in zip(at, m.dice.random(len(at))):       # over the top of the wave, each in the middle of one straight piece and turned with it
        f = round((z - LOW) / HIGH)
        if die > .3:
            continue
        x = piece * math.floor(x / piece)
        a, b = swell(f, x), swell(f, x + piece)
        with m.at(x + piece / 2, -(a + b) / 2, z, turn=math.degrees(math.atan((a - b) / piece))):
            stamp(m, cloth, [(0, 0, 0)], paints=rooms.towels) if die < .17 else stamp(m, rooms.known["box"][int(die * 100) % 4], [(0, .1, 1.055)])


def shaft(m):
    """The lift tower in deep coral with the wing's name down its front and half a sun on its head."""
    x0, x1, y, top = SHAFT
    mid = (x0 + x1) / 2
    with m.along((x1, y), (x0, y)):
        plain(m, x1 - x0, 3.2, top, DEEP), band(m, "streaks", 0, x1 - x0, top, 2.5, .3)
        for k, letter in enumerate("OCÉANO"):
            raised(m, "led", moved(lay(letter, "motel", 2.3), (x1 - x0) / 2, 23.9 - k * 3.45), .22, 0, "#fff3dc", edge="#d9cdb8", soft=0)
        for x in (.12, x1 - x0 - .42):
            blocks(m, "smooth", [(x, -.14, 3.2)], [(x + .3, 0, top)], "klrb", WHITE)
    for a, b in (((x0, y), (x0, DEEPY)), ((x1, DEEPY), (x1, y)), ((x0, DEEPY), (x0, 5)), ((x1, 5), (x1, DEEPY))):
        with m.along(a, b):
            plain(m, abs(a[1] - b[1]), 3.2 if y in (a[1], b[1]) else TOP, top, DEEP)
    with m.along((x0, 5), (x1, 5)):
        plain(m, x1 - x0, TOP, top, DEEP)
    with m.along((x0 + 1.6, 5), (x1 - .8, 5), TOP):
        backdoor(m, 1.4)
    m.quads("stucco", [[(x0, 5, top), (x1, 5, top), (x1, y, top), (x0, y, top)], [(x0, y, 3.2), (x1, y, 3.2), (x1, DEEPY, 3.2), (x0, DEEPY, 3.2)]], tint=PALE)
    belt(m, [(x1, y), (x0, y), (x0, 5), (x1, 5)], top - .55, .55, .4, "cornice", closed=True)
    sun(m, mid, y - .7, top + .7, 1.45, 14, 2.75)


def drum(m, rooms, s):
    """A round tower of five floors with a balcony round each, and its dome."""
    (x, y, r), n = (DRUM[0] * s, DRUM[1], DRUM[2]), 7
    a = np.linspace(0, math.pi, n + 1)
    at = np.column_stack([x + r * np.cos(a), y + r * np.sin(a)])
    step = float(np.hypot(*(at[1] - at[0])))
    for p, q in zip(at, at[1:]):
        with m.along(p, q):
            rooms.draw(m, [["bare"]] * 5, step, HIGH, PALE, 0, LOW, 0)
            stamp(m, rooms.known["chairs"], [(step / 2 + m.rnd(-.2, .2), -.1, LOW + HIGH * f) for f in range(5) if m.chance(.5)])
    _rings(m, x, y, r)
    lathe(m, "stucco", [(r - .25, END), (r - .25, END + 1.5)], x, y, 0, 32, limit=60, tint=PALE)
    lathe(m, "smooth", [(r - .25, END + 1.2), (r + .1, END + 1.35), (r + .1, END + 1.6), (r - .4, END + 1.6)], x, y, 0, 32, limit=40, tint=WHITE)
    dome(m, x, y, END + 1.6, r - .55, 5.1, tip=2.6, seg=28, ribs=14, rows=8)


def _rings(m, x, y, r):
    """The balconies that run round a drum, and what closes them at the wall."""
    ring, edge = np.linspace(0, math.pi, 29), r + 1.35
    with m.along((x + edge, y), (x - edge, y)):
        for f in range(6):
            with m.at(0, 0, LOW + HIGH * f - .012):
                ribbon(m, np.column_stack([edge - edge * np.cos(ring), -edge * np.sin(ring)]), "glass" if f < 5 else "none", WHITE, .26 if f < 5 else .6, accent=TURQUOISE if f else WHITE)
    for side in (1, -1):
        blocks(m, "stucco", [(x + side * r - (1.45 if side < 0 else 0), y - .16, LOW - .276)], [(x + side * r + (1.45 if side > 0 else 0), y, END + .02)], "klrftb", WALL)


def rear(m, rooms, s):
    """Behind a round tower: a square block with a flat roof, and the painted sea on the bare wall over it."""
    x0, x1 = sorted((s * HALF, s * WIDE))
    a, b = ((s * WIDE, -SIDE), (s * WIDE, DRUM[1]))
    with m.along(*((a, b) if s > 0 else (b, a))):
        long = SIDE + DRUM[1]
        end(m, rooms, long, LOW, 5, HIGH, PALE, 2, 3.2), front(m, long, LOW, [(3.4, 2.6, 2.8, "gallery", False), (long - 3.4, 2.6, 2.8, "dining", False)], BASE), belt(m, [(0, 0), (long, 0)], LOW - .33, .3, .25, "shelf")
    deck(m, x0, -SIDE, x1, DRUM[1] + 1, END + .01, tint="#d8cbb6")
    parapet(m, [(x0, -SIDE), (x1, -SIDE), (x1, DRUM[1])] if s > 0 else [(x0, DRUM[1]), (x0, -SIDE), (x1, -SIDE)], END, .9, paint=PALE, closed=False)
    with m.along((s * HALF, -DEEPY * s), (s * HALF, DEEPY * s)):
        plain(m, 2 * DEEPY, -.8, TOP, WALL), _mural(m, 2 * DEEPY, s)
    for k, (dx, dy) in enumerate(((4, -6.4), (7.2, -6.6), (10.3, -6.2))):
        with m.at(s * (HALF + dx), dy, END + .02, turn=90 * k):
            (packaged if k == 1 else condenser)(m)


def _mural(m, long, s):
    """Three rows of waves and a low sun, painted on the wall."""
    x = np.linspace(.0, long, 29)
    a = np.linspace(0, math.pi, 17)
    mid = long * .5
    m.put("stucco", [(mid, -.008, END + 2.6), *np.column_stack([mid + 2.9 * np.cos(a), np.full(17, -.008), END + 2.6 + 2.9 * np.sin(a)])], [(0, j, j + 1) for j in range(1, 17)], np.repeat([(0, -1., 0)], 18, 0), tint="#eec06a")
    for k, (z, paint) in enumerate(((2.9, "#8fcac4"), (2.0, TURQUOISE), (1.0, "#2b7f8c"))):
        z = END + z + .5 * np.abs(np.sin(x * .55 + k * 1.1)) ** .7
        m.grid("stucco", np.stack([np.column_stack([x, np.full(29, -.014 - .006 * k), np.full(29, END)]), np.column_stack([x, np.full(29, -.014 - .006 * k), z])]), tint=paint)


def _gallery(w, h):
    """A bay of the back: a door, a window beside it, a lamp, all along an open gallery. 90 triangles."""
    k = room(w, h, "window", side=1)
    with k.at(-w * .36, 0, 0):
        blocks(k, "smooth", [(-.5, -.03, .02)], [(.5, 0, 2.12)], "klrt", WHITE)
        blocks(k, "steel", [(-.43, -.05, .04)], [(.43, -.03, 2.05)], "k", "#3f9f9b"), blocks(k, "steel", [(.28, -.1, .95)], [(.36, -.05, 1.1)], "klrtb", "#d8c58a")
    blocks(k, "led", [(w * .5 - .5, -.09, 2.0)], [(w * .5 - .36, 0, 2.25)], "klrtb", "#ffe3b0")
    return k


def galleries(m, rooms):
    """Behind, one walks to one's door along open galleries, from two stair towers with round windows."""
    k = _gallery(HALF / 7, HIGH)
    with m.along((-HALF, -DEEPY), (HALF, -DEEPY)):
        stamp(m, k, [(HALF / 7 * (c + .5), 0, LOW + HIGH * f) for f in range(7) for c in range(14)], WALL)
        stamp(m, towel(-1.4), _rails(m), paints=rooms.towels)
        for a, b in ((0, 9.1), (12.5, 44.6), (48., 2 * HALF)):
            _shelves(m, a, b, 7, TURQUOISE)
        _across(m, .05), _across(m, 2 * HALF - .05)
    for s in (1, -1):
        _short(m, s)
    for x in (-17.8, 17.8):
        _stairs(m, rooms, x)


def _rails(m):
    """Where wet towels hang on the galleries: not before the stair towers."""
    rail = [(HALF / 7 * (c + .5) + m.rnd(-.6, .6), 0, LOW + HIGH * f) for f in range(7) for c in range(14) if c not in (2, 3, 11, 12)]
    return [p for p in rail if m.chance(.16)]


def _across(m, x):
    """The rail across the end of every gallery, so that nobody walks off it."""
    for f in range(7):
        with m.at(x, 0, LOW + HIGH * f, turn=90):
            bars(m, [(-1.38, 0), (0, 0)], 1.05), handrail(m, [(-1.38, 0), (0, 0)], 1.05)


def _shelves(m, a, b, floors, last=None):
    """The floors one walks on from a to b, each with its bars, and the lid over the last of them."""
    line = np.column_stack([np.linspace(a, b, max(2, round((b - a) / 4))), np.full(max(2, round((b - a) / 4)), -1.45)])
    for f in range(floors + 1):
        with m.at(0, 0, LOW + HIGH * f):
            ribbon(m, line, "bars" if f < floors else "none", WHITE, .24, accent=None if f < floors else last)


def _short(m, s):
    """The galleries behind the low wing at one end."""
    x0, x1 = sorted((s * HALF, s * WIDE))
    with m.along((x0, -SIDE), (x1, -SIDE)):
        stamp(m, _gallery((x1 - x0) / 3, HIGH), [((x1 - x0) / 3 * (c + .5), 0, LOW + HIGH * f) for f in range(5) for c in range(3)], PALE)
        _shelves(m, 0, x1 - x0, 5)
        for x in (.1, x1 - x0 - .1):
            blocks(m, "stucco", [(x - .08, -1.5, LOW - .236)], [(x + .08, 0, END)], "klrb", WALL)


def _stairs(m, rooms, x):
    w, y = 1.75, -13.05
    with m.along((x - w, y), (x + w, y)):
        rooms.draw(m, [["porthole"]] * 8, 2 * w, HIGH, DEEP, 0, LOW - .8, 0), plain(m, 2 * w, -.8, LOW - .8, DEEP), backdoor(m, w, step=.3)
        belt(m, [(-.02, 0), (2 * w + .02, 0)], TOP + 1.9, .4, .3, "cornice")
    for a, b in (((x - w, -9.5), (x - w, y)), ((x + w, y), (x + w, -9.5))):
        with m.along(a, b):
            plain(m, y * -1 - 9.5, -.8, LOW - .8 + 8 * HIGH, DEEP)
    with m.along((x + w, -9.5), (x - w, -9.5), TOP):
        plain(m, 2 * w, 0, 8 * HIGH + LOW - .8 - TOP, DEEP), backdoor(m, w)
    z = LOW - .8 + 8 * HIGH
    m.quads("stucco", [[(x - w, y, z), (x + w, y, z), (x + w, -9.5, z), (x - w, -9.5, z)]], tint=PALE)


# at its foot ---------------------------------------------------------------------------------------------------------------------

def foot(m):
    """Columns that open like mushrooms under the first wave, and behind them glass from end to end: the gymnasium, the surf shop, the breakfast room, the nursery."""
    names = ["cafe", "cafe", "counter", "gallery", "living", "gallery", "dining", "dining", "dining", None, "living", "club", "club", "jewels"]
    w, door = 2 * HALF / 14, HALF - sum(SHAFT[:2]) / 2            # the door of the house is under the lift tower, and its neighbour makes room for it
    with m.along((HALF, DEEPY), (-HALF, DEEPY)):
        front(m, 2 * HALF, LOW, [(w * (k + .5) + .15 * (k == 10), 3.2 if k == 10 else 3.5, 3.3, r, k in (1, 3, 7, 11)) for k, r in enumerate(names) if r] + [(door, 3.3, 2.95, "lobby", True)], BASE)
        for k in range(14):
            x = w * k + .02
            if k and abs(HALF - x - sum(SHAFT[:2]) / 2) > 3:
                lathe(m, "smooth", [(.42, .12), (.42, .32), (.27, .42), (.24, 2.7), (.32, 3.25), (.5, 3.8), (.74, LOW - .25)], x, -1.05, 0, 14, limit=70, tint=WHITE)
    _portal(m)
    deck(m, -HALF, DEEPY, HALF, 13.3, .12), strip(m, "smooth", [(HALF, 13.3), (-HALF, 13.3)], -.8, .12, WHITE)
    _round(m, 1, ("cafe", "icecream", "dining")), _round(m, -1, ("gallery", "club", "suite"))
    for k, x in enumerate((4.6, 5.3, 6.1, 7.4)):
        bicycle(m, x, 12.6, .12, 90 + 4 * k, ("teal", "coral", "yellow", "teal")[k], plain=True)
    board_rack(m, 20.2, 11.6, .12)


def _portal(m):
    """The way in under the lift tower: its frame, two lamps, the two legs of the tower and the sea horses beside them."""
    mid = sum(SHAFT[:2]) / 2
    with m.along((mid + 2.3, DEEPY + .02), (mid - 2.3, DEEPY + .02)):
        blocks(m, "smooth", [(.36, -.3, 0), (4.06, -.3, 0), (.36, -.3, 3.0)], [(.54, .1, 3.0), (4.24, .1, 3.0), (4.24, .1, 3.2)], "klrb", WHITE)
    for x in (mid - 1.1, mid + 1.1):
        lathe(m, "lamp", [(0, 2.86), (.13, 2.92), (.18, 3.06), (.1, 3.2)], x, 11.9, 0, 12, tint="#ffe2ad")
    for x in (SHAFT[0] + .3, SHAFT[1] - .3):
        lathe(m, "stucco", [(.3, .1), (.3, 3.2)], x, SHAFT[2] - .35, 0, 12, tint=DEEP)
    for side in (1, -1):                                         # two sea horses keep the door
        with m.at(mid + side * 3.7, 12.55, .12, turn=90 - side * 35):
            blocks(m, "smooth", [(-.42, -.42, 0), (-.5, -.5, .8)], [(.42, .42, .8), (.5, .5, .92)], "klrft", PALE), seahorse(m, z=.9, high=2.5, seg=9, fine=.9)


def _round(m, s, goods):
    """The foot of a drum: seven tall windows, a door in the middle one."""
    x, y, r = DRUM[0] * s, DRUM[1], DRUM[2]
    a = np.linspace(0, math.pi, 8)
    at = np.column_stack([x + r * np.cos(a), y + r * np.sin(a)])
    for k, (p, q) in enumerate(zip(at, at[1:])):
        with m.along(p, q):
            step = float(np.hypot(*(q - p)))
            front(m, step, LOW, [(step / 2, 2.2, 3.1, goods[k % 3], k == 3)], BASE)


def behind(m):
    """Kitchen and laundry doors under the galleries."""
    with m.along((-HALF, -DEEPY), (HALF, -DEEPY)):
        front(m, 2 * HALF, LOW, [(x, 2.4, 2.7, r, False) for x, r in ((3., "gallery"), (6.9, "gallery"), (16.5, "club"), (20.5, "club"), (24.5, "club"), (37.5, "dining"), (41.5, "dining"), (52., "suite"))], BASE)
        for x in (28.8, 33.2):
            backdoor(m, x)
        for x, w in ((31., 1.6), (54.6, 1.2)):
            grille(m, x, 1.3, w, 1.5)
    with m.along((HALF, -SIDE), (WIDE, -SIDE)):
        plain(m, WIDE - HALF, -.8, LOW, BASE, holes=[(7.5, 0, 10.9, 3.2)]), service(m, 9.2, 3.4, 3.2, shut=.3), bay(m, 9.2, 3.4, 3.2), backdoor(m, 3.), grille(m, 5.3, 1.5, 1.8, 1.4)
    with m.along((-WIDE, -SIDE), (-HALF, -SIDE)):
        front(m, WIDE - HALF, LOW, [(2.3, 2.6, 2.7, "suite", False), (6.7, 2.6, 2.7, "living", True), (11.2, 2.6, 2.7, "suite", False)], BASE)


def garden(m):
    for s in (1, -1):
        for x, y, high in ((31., 11.4, 8.6), (42.3, 11.2, 7.2)):
            royal(m, high, x=s * x, y=y, plain=True, turn=70 * x)
        for a in (28, 52, 76, 100, 124, 150):
            with m.at(s * DRUM[0] + 8.1 * math.cos(math.radians(a)), DRUM[1] + 8.1 * math.sin(math.radians(a)), 0):
                bush(m, m.pick(("ixora", "croton", "hibiscus")), .8, .75, plain=True)
    for a, b in ((-27.6, -20.4), (-15., -9.4), (-7.2, .1), (7., 15.2), (20.4, 27.4)):
        hedge(m, (a, -11.1), (b, -11.1), .8, .6, plain=True)
    palm(m, 2.2, (.3, .0), long=1.4, x=-25.4, y=-11.5, plain=True), palm(m, 2.4, (-.3, .0), long=1.4, x=2.3, y=-11.5, plain=True)        # low ones, under the galleries


# on its roof ---------------------------------------------------------------------------------------------------------------------

def wedding(m, x):
    """White chairs in two blocks, an aisle strewn with petals, and an arch of driftwood with flowers that looks to the sea."""
    z, y = TOP + .03, -7.
    for row in range(5):
        for c in range(4):
            for s in (-1, 1):
                chair(m, x + s * (1.1 + c * .62), y + 5. + row * 1.15, z, 180 + m.rnd(-5, 5), "white")
    _bower(m, x, y, z)


def _bower(m, x, y, z):
    """The aisle and the arch."""
    m.quads("canvas", [[(x - .7, y + 1.2, z + .005), (x + .7, y + 1.2, z + .005), (x + .7, y + 11, z + .005), (x - .7, y + 11, z + .005)]], tint="#f6efe4")
    blocks(m, "bare", [(x - 1.7, y - .1, z), (x + 1.55, y - .1, z), (x - 2.1, y - .08, z + 2.7)], [(x - 1.55, y + .05, z + 2.9), (x + 1.7, y + .05, z + 2.9), (x + 2.1, y + .04, z + 2.84)], "klrftb", "#dfd3c0")
    flowers = [(x + a, y + m.rnd(-.1, .1), z + 2.72 + m.rnd(0, .1)) for a in np.linspace(-1.9, 1.9, 13)] + [(x + s * (1.6 + m.rnd(-.1, .1)), y, z + h) for s in (-1, 1) for h in (.1, .5, 2., 2.4)]
    tuft(m, "geranium", flowers, .5, 4, .8)
    tuft(m, "geranium", [(x + s * .82, y + 4.9 + row * 1.15, z + .55) for s in (-1, 1) for row in range(5)], .32, 3, .7)
    for s in (-1, 1):
        for k in range(3):
            with m.at(x + s * 5.6, y + 3.5 + k * 3.8, z):
                potted(m, "areca", high=.55, wide=.6, plain=True)


def roof_pool(m, x):
    """A long pool with round ends in a deck of its own, loungers on both sides, and a bar under a white sail."""
    z = TOP + .02
    with m.at(x, .5, z):
        raised_pool(m, stadium(13.5, 4.6), .5, wall="stucco", paint=PALE, plain=True)
    for k in range(6):
        sunbed(m, x - 6.2 + k * 2.2, 6.3, z, m.rnd(-4, 4), "white", "#3f9f9b" if k % 2 else "coral", towel=m.pick((None, "yellow", TURQUOISE)))
    for k in (0, 2, 4):
        umbrella(m, x - 5.1 + k * 2.2, 6.5, z, tints=("white", "teal"), plain=True)
    _sail_bar(m, x, z)


def _sail_bar(m, x, z):
    """Three shelves of bottles, a counter with stools, and four posts of different heights that hold the sail."""
    with m.at(x + 2.5, -6.6, z):
        blocks(m, "smooth", [(-3.2, -.45, 0), (-3.4, -.6, 1.05)], [(3.2, .35, 1.05), (3.4, .6, 1.13)], "klrftb", "#3f9f9b"), blocks(m, "bare", [(-3.4, -2.7, 0)], [(3.4, -2.4, 2.1)], "klrft", "#c9a679")
        for paint, first in (("#5d8a5f", 0), ("#c98a3a", 1), ("#dfe6df", 2)):
            spots = [(a, h) for h in (.9, 1.3, 1.7) for a in np.linspace(-2.8, 2.6, 12)][first::3]
            blocks(m, "gloss", [(a, -2.36, h) for a, h in spots], [(a + .1, -2.27, h + .27) for a, h in spots], "flrt", paint)
        blocks(m, "bare", np.array([(-3., -2.4, .86), (-3., -2.4, 1.26), (-3., -2.4, 1.66)]), np.array([(3., -2.24, .9), (3., -2.24, 1.3), (3., -2.24, 1.7)]), "klrtbf", "#a9835a")
        for a in np.linspace(-2.7, 2.7, 6):
            bar_stool(m, a, 1.1, 0, .76, 180, "white", legs="steel")
        q = np.array([[(-4., 1.9, 2.5), (-1.3, 2.05, 2.75), (1.3, 2.05, 2.9), (4., 1.9, 3.4)], [(-3.8, -.6, 2.8), (-1.3, -.6, 2.7), (1.3, -.6, 2.75), (3.8, -.6, 2.9)], [(-4., -2.9, 3.4), (-1.3, -3.05, 2.9), (1.3, -3.05, 2.7), (4., -2.9, 2.5)]])[::-1]
        m.both("canvas", q, tint="white")
        post = np.array([(-4, 1.9, 2.52), (4, 1.9, 3.42), (-4, -2.9, 3.42), (4, -2.9, 2.52)])
        blocks(m, "steel", post * (1, 1, 0) - (.04, .04, 0), post + (.04, .04, 0), "klrft", "silver")


def plant_room(m):
    """Between the two: cold air for two hundred rooms, behind a screen."""
    with m.at(-3.6, -5.6, TOP + .02):
        for k in range(3):
            with m.at(-3. + 2.7 * k, 0, 0, turn=90 * (k % 2)):
                (packaged if k == 1 else condenser)(m)
        for a, b in (((-5, 2.2), (4, 2.2)), ((4, 2.2), (4, -2.6)), ((-5, -2.6), (-5, 2.2))):
            long = math.dist(a, b)
            at = np.arange(.05, long, .24)
            with m.along(a, b):
                blocks(m, "bare", [(v, 0, .1) for v in at], [(v + .14, .03, 1.9) for v in at], "kflr", WHITE)

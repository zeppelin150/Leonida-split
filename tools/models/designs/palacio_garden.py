"""The garden wing of the Palacio del Sol: apricot walls under a turquoise roof, and green hanging from every second balcony. On one low end stands the old orangery, where the
cook keeps his lemons and his herbs, on the other a chessboard with men as high as a child, its game left off in the middle."""
import numpy as np

from parts.fountains import urn
from parts.furniture import umbrella
from parts.furniture_light import chair, round_table, sunbed
from parts.gardens import potted
from parts.jars import citrus
from parts.lamps import spanish_lantern
from parts.mouldings import blocks
from parts.plants import bougainvillea, bush, hedge
from parts.plants_more import palm, royal
from parts.rooftop import condenser, packaged
from parts.roofs import Style, hip
from parts.street import wheelie_bin
from parts.wear import band
from shop.letters import lay, moved, raised
from shop.order import model
from shop.solids import lathe

from .palacio_ground import awning, backdoor, bay, front, grille, service
from .palacio_house import Rooms, arcade, deck, end, pier, plain
from .palacio_kit import DEEP, GLASS, GOLD, TURQUOISE, WHITE, belt, parapet, strip
from .palacio_sea import dome, scallop, seahorse

WALL, PALE, BASE = "#f2c9a0", "#f7dfc4", "#eccaa8"
HALF, DEEPY, LOW, HIGH = 28.56, 10.5, 4.4, 3.1          # half its middle part, from its middle to its walls, its first floor, one floor
TOP, END, WIDE, SIDE = LOW + 7 * HIGH, LOW + 5 * HIGH, 42., 9.5
MID, OUT = 8.4, 11.6                                    # the pavilion in the middle of the front: half its width, and how far out it stands
STEP = (HALF - MID) / 5


@model("sol_resort_wing_01", dirt=.45, rays=16)
def wing(m, n):
    rooms = Rooms(accent="#9fc8bc", leaf="ivy")
    fronts(m, rooms), pavilion(m, rooms), behind(m, rooms), ends(m, rooms)
    foot(m), service_side(m)
    hip(m, 2 * HALF, 2 * DEEPY, TOP + .42, 4.3, Style("seam", TURQUOISE, WHITE, plain=True, age=.25, how=dict(gap=.8), cap="#2f8f8c"), over=.95, ridge=2 * HALF - 16)
    belt(m, [(HALF, DEEPY), (-HALF, DEEPY), (-HALF, -DEEPY), (HALF, -DEEPY)], TOP - .1, .55, .45, "cornice", closed=True)
    crown(m), orangery(m, -35.3), chess(m, 35.3), garden(m)


# the walls -----------------------------------------------------------------------------------------------------------------------

def fronts(m, rooms):
    """Five rows of rooms either side of the pavilion, the fourth with round balconies between two piers."""
    plan = [["flat/glass", "flat/glass", "flat/glass", "bow/bars", "flat/glass"]] * 6 + [["arch", "arch", "arch", "bow/bars", "arch"]]
    for s in (1, -1):
        a, b = ((HALF, DEEPY), (MID, DEEPY)) if s > 0 else ((-MID, DEEPY), (-HALF, DEEPY))
        with m.along(a, b):
            rooms.draw(m, [p[::-s] for p in plan], STEP, HIGH, WALL, 0, LOW, 1.)
            col = 1 if s > 0 else 3
            for x in (col * STEP, (col + 1) * STEP):
                pier(m, x, LOW, TOP - .5, 1.75, .5, PALE)
            belt(m, [(0, 0), (5 * STEP, 0)], LOW + 6 * HIGH - .22, .24, .12, "string")


def pavilion(m, rooms):
    """Four rows of rooms that stand forward, two and two between coral piers, and over them a wall with a scallop as high as a storey."""
    paint = PALE
    with m.along((MID, OUT), (-MID, OUT)):
        plan = [["bow/solid", "flat/solid", "flat/solid", "bow/solid"]] * 5 + [["arch"] * 4] * 2
        rooms.draw(m, plan, 2 * MID / 4, HIGH, paint, 0, LOW, .8)
        for x in (.0, MID, 2 * MID):
            pier(m, x if 0 < x < 2 * MID else abs(x - .3), LOW, LOW + 5 * HIGH - .3 if x == MID else TOP + .2, 1.6, .62, DEEP)
        belt(m, [(-.1, -.06), (2 * MID + .1, -.06)], LOW + 5 * HIGH - .25, .3, .3, "shelf")
        plain(m, 2 * MID, TOP, TOP + 2.56, paint)
        belt(m, [(0, 4.), (0, 0), (2 * MID, 0), (2 * MID, 4.)], TOP + 1.96, .55, .5, "cornice")
        scallop(m, MID, TOP + 2.5, 3.1, -.45, .30, 13, WHITE, GOLD, rows=7, back=True)
        raised(m, "brass", moved(lay("JARDÍN DEL SOL", "roman", .95), MID, TOP + 1.05), .12, 0, GOLD, soft=0)
        for x in (1.1, 2 * MID - 1.1):
            with m.at(x, .9, TOP + 2.5):
                urn(m, h=1.5, plain=True, stuff="smooth", tint=WHITE)
    for x, way in ((MID, 1), (-MID, -1)):
        a, b = (x, DEEPY), (x, OUT)
        with m.along(a, b) if way > 0 else m.along(b, a):
            plain(m, OUT - DEEPY, LOW - .1, TOP + 2.56, paint)          # from between the arcade's ceiling and the terrace on it
    deck(m, -MID, 5, MID, OUT, TOP + 2.56, tint="#e0d2bf")
    for x, turn in ((-4.6, 0), (4.4, 90)):
        with m.at(x, 7.2, TOP + 2.57, turn=turn):
            condenser(m)
    with m.along((-MID, 5), (MID, 5)):
        plain(m, 2 * MID, TOP, TOP + 2.56, paint)
    for x, a, b in ((MID, 5, DEEPY), (-MID, DEEPY, 5)):
        with m.along((x, a), (x, b)):
            plain(m, DEEPY - 5, TOP, TOP + 2.56, paint)


def behind(m, rooms):
    """The back looks on the gardens: balconies again, and two stair towers with one window over the other."""
    n = 14
    row = ["flat/solid"] * n
    for k in (3, 10):
        row[k] = "window"
    with m.along((-HALF, -DEEPY), (HALF, -DEEPY)):
        rooms.draw(m, [row] * 6 + [["flat/solid" if c in (0, 1, 12, 13) else "window" if c in (3, 10) else "arch" for c in range(n)]], 2 * HALF / n, HIGH, WALL, 0, LOW, .8)
        for k in (3, 10):
            for x in (k, k + 1):
                pier(m, x * 2 * HALF / n, LOW, TOP - .5, .5, .5, PALE)
        belt(m, [(0, 0), (2 * HALF, 0)], LOW - .33, .3, .25, "shelf")


def ends(m, rooms):
    """The two low blocks, three rooms wide, and what shows of the middle part over them."""
    for s in (1, -1):
        x0, x1 = sorted((s * HALF, s * WIDE))
        step, rooms.drawn = (x1 - x0) / 3, rooms.drawn + (s < 0)          # a count more, or the undersides here lie level with the middle's
        with m.along((x1, SIDE), (x0, SIDE)):
            rooms.draw(m, [["flat/glass", "bow/bars", "flat/glass"]] * 4 + [["arch"] * 3], step, HIGH, PALE, 0, LOW, 1.)
            belt(m, [(-.05, 0), (x1 - x0 + .05, 0)], LOW - .33, .3, .25, "shelf")
        with m.along((x0, -SIDE), (x1, -SIDE)):
            rooms.draw(m, [["flat/solid"] * 3] * 5, step, HIGH, PALE, 0, LOW, .8)
            belt(m, [(-.05, 0), (x1 - x0 + .05, 0)], LOW - .33, .3, .25, "shelf")
        a, b = ((s * WIDE, -s * SIDE), (s * WIDE, s * SIDE))
        with m.along(a, b):
            end(m, rooms, 2 * SIDE, LOW, 5, HIGH, PALE), front(m, 2 * SIDE, LOW, [(4., 2.6, 2.9, "suite", False), (SIDE, 2.8, 2.9, "living", True), (2 * SIDE - 4., 2.6, 2.9, "dining", False)], BASE)
            awning(m, SIDE, 3.45, 3.2, 1.4, paints=(TURQUOISE if s > 0 else DEEP, WHITE)), blocks(m, "smooth", [(SIDE - 1.7, -1.1, -.6)], [(SIDE + 1.7, 0, .1)], "klrt", "#efe2cc")
            scallop(m, SIDE, END + .55, 1.5, -.05, .25, 11, WHITE, GOLD, back=True)
        with m.along((s * HALF, -DEEPY * s), (s * HALF, DEEPY * s)):
            plain(m, 2 * DEEPY, -.8, TOP, WALL), band(m, "streaks", 0, 2 * DEEPY, TOP, 2.5, .3)
            seahorse_relief(m, DEEPY, END + 1.2, 4.6)
        path = [(x1, SIDE), (x0, SIDE), (x0, -SIDE), (x1, -SIDE)]
        parapet(m, path, END, .95, paint=PALE), belt(m, path, END - .35, .35, .25, "shelf", closed=True)


def seahorse_relief(m, x, z, high):
    """A sea horse in white on a turquoise field, on the bare wall over the low roof."""
    field(m, x, z + high * .5, high * .62)
    with m.at(x - .1 * high, -.16, z):
        seahorse(m, high=high, seg=8, fine=.8)


def field(m, x, z, r):
    """A round field of turquoise in a gilded ring, on a wall."""
    a = np.linspace(0, 2 * np.pi, 33)
    for p, q, y0, y1, stuff, paint in ((0, r, -.05, -.05, "stucco", TURQUOISE), (r, r * 1.05, -.05, -.14, "brass", GOLD), (r * 1.05, r * 1.12, -.14, 0, "brass", GOLD)):
        net = np.array([[(x + d * np.cos(t), y, z + d * np.sin(t)) for t in a] for d, y in ((q, y1), (p, y0))])
        m.grid(stuff, net, tint=paint)


def crown(m):
    """A little dome on the ridge and the machines behind it, where only birds and helicopters see them."""
    with m.at(0, 0, TOP + 3.4):
        blocks(m, "stucco", [(-1.7, -1.7, -1.)], [(1.7, 1.7, 1.5)], "klrft", PALE)
        for t in range(4):
            with m.at(turn=90 * t):
                blocks(m, "smooth", [(-.75, -1.76, .1)], [(.75, -1.7, 1.25)], "klrtb", "#7d9a96")
    dome(m, 0, 0, TOP + 4.9, 1.75, 1.7, tip=1.3, seg=20, ribs=10)


# at its foot ---------------------------------------------------------------------------------------------------------------------

def foot(m):
    """The walk under fourteen arches: the breakfast room in the middle, a shop, the library, the spa. Over it a terrace for the first floor, with bougainvillea on its rail."""
    n, y = 14, 12.4
    step = 2 * HALF / n
    names = ["gallery", None, "living", "living", None, "cafe", "lobby", "lobby", "cafe", None, "dining", "dining", None, "jewels"]
    with m.along((HALF, DEEPY), (-HALF, DEEPY)):
        front(m, 2 * HALF, LOW, [(step * (k + .5), 3., 3.05, r, k in (1, 6, 7, 11)) for k, r in enumerate(names) if r], BASE)
        for k in (1, 4, 9, 12):
            with m.at(step * (k + .5), -.35, .12):
                potted(m, "areca", high=.5, wide=.6, plain=True) if k % 2 else urn(m, h=1.5, plain=True, stuff="smooth")
    with m.along((HALF, y), (-HALF, y)):
        arcade(m, 2 * HALF, LOW - .1, n, .5, paint=PALE)
        belt(m, [(0, 0), (2 * HALF, 0)], LOW - .12, .34, .28, "shelf")
        _terrace_rail(m, 2 * HALF, n, step)
    for a, b in (((HALF, DEEPY), (HALF, y)), ((-HALF, y), (-HALF, DEEPY))):       # the two ends of the terrace's floor
        with m.along(a, b):
            strip(m, "stucco", [(0, -.01), (y - DEEPY + .2, -.01)], LOW - .16, LOW + .3, PALE)
    deck(m, -HALF, DEEPY, HALF, y, LOW + .01), deck(m, -HALF - .3, DEEPY, HALF + .3, y + 1.3, .12)
    strip(m, "smooth", [(HALF + .3, DEEPY), (HALF + .3, y + 1.3), (-HALF - .3, y + 1.3), (-HALF - .3, DEEPY)], -.8, .12, WHITE)
    m.quads("smooth", [[(-HALF, DEEPY, LOW - .12), (-HALF, y, LOW - .12), (HALF, y, LOW - .12), (HALF, DEEPY, LOW - .12)]], tint="#f5ead8")
    for x in np.linspace(-HALF + step * 1.5, HALF - step * 1.5, 5):
        spanish_lantern(m, x, (DEEPY + y) / 2, LOW - .12, drop=.35, size=1.1, plain=True)
    for x, t in ((-15.5, 20), (-12.2, -40), (-8.6, 90), (9.4, 15), (12.6, 170), (16.2, 60)):
        round_table(m, x, 11.5, .12, things=2), chair(m, x + .6, 11.45, .12, 80, TURQUOISE, pad=WHITE), chair(m, x - .6, 11.5, .12, -100, TURQUOISE, pad=WHITE)


def _terrace_rail(m, long, n, step):
    """A balustrade of bars between piers over the arches, flowers hanging over it in some of its bays."""
    from .palacio_kit import bars, handrail
    for k in range(n):
        a, b = step * k + .3, step * (k + 1) - .3
        with m.at(0, .12, LOW + .1):
            bars(m, [(a, 0), (b, 0)], 1.), handrail(m, [(a, 0), (b, 0)], 1.)
    blocks(m, "smooth", [(max(0, step * k - .3), -.05, LOW + .1) for k in range(n + 1)], [(min(long, step * k + .3), .45, LOW + 1.25) for k in range(n + 1)], "klrftb", WHITE)
    for k, paint in ((0, "magenta"), (3, "orange"), (4, "magenta"), (9, "magenta"), (13, "orange")):
        bougainvillea(m, [(step * k + .2, -.05, LOW + 1.1), (step * (k + .5), -.1, LOW + 1.25), (step * (k + 1) - .2, -.05, LOW + 1.1)], colour=paint, foot=False, plain=True, hang=1.5)


def service_side(m):
    """Behind it: the kitchens, the laundry and the gardeners' door."""
    with m.along((-WIDE, -SIDE), (-HALF, -SIDE)):
        long = WIDE - HALF
        plain(m, long, -.8, LOW, BASE, holes=[(2.4, 0, 5.6, 3.2)]), service(m, 4, 3.2, 3.2, shut=.45), bay(m, 4, 3.2, 3.2)
        backdoor(m, 7.6), grille(m, 10.6, 1.6, 2.2, 1.5), band(m, "splash", 0, long, 0, .8, .7, holes=[(2.4, 0, 5.6, 3)])
    for k, x in enumerate((-32.9, -32.2, -31.4, -30.7)):
        wheelie_bin(m, x, -SIDE - .5, 0, 180 + 8 * (k % 3 - 1), ("#3b5a46", "#3b5a46", "#2f5b94", "#8a5a2a")[k], ajar=(4, 30, 4, 4)[k])
    with m.along((-HALF, -DEEPY), (HALF, -DEEPY)):
        step = 2 * HALF / 14
        front(m, 2 * HALF, LOW, [(step * (k + .5), 2.6, 2.9, r, k in (4, 9)) for k, r in ((1, "dining"), (2, "dining"), (4, "cafe"), (5, "cafe"), (6, "suite"), (7, "living"), (8, "living"), (9, "living"), (11, "gallery"), (12, "clinic"))], BASE)
        for k in (4, 9):
            awning(m, step * (k + .5), 3.45, 3.1, 1.5, paints=(DEEP, WHITE))
        backdoor(m, step * 3.5), backdoor(m, step * 10.5), grille(m, step * .5, 1.4, 1.8, 1.6), grille(m, step * 13.5, 2.0, 1.6, 1.2)
    with m.along((HALF, -SIDE), (WIDE, -SIDE)):
        front(m, WIDE - HALF, LOW, [(2.3, 2.6, 2.9, "suite", False), (6.7, 2.6, 2.9, "living", True), (11.2, 2.6, 2.9, "suite", False)], BASE)
    for s in (1, -1):
        a, b = sorted((s * HALF, s * WIDE))
        with m.along((b, SIDE), (a, SIDE)):
            front(m, b - a, LOW, [(2.3, 2.6, 2.9, "suite", False), (6.7, 2.6, 2.9, "living", True), (11.2, 2.6, 2.9, "suite", False)], BASE)
            awning(m, 6.7, 3.4, 3.1, 1.3, paints=(TURQUOISE, WHITE))


def garden(m):
    """Beds and palms before the low ends, hedges under the back rooms."""
    for s in (1, -1):
        for x, high in ((31.5, 9.5), (40.2, 7.6)):
            royal(m, high, x=s * x, y=11.4, plain=True, turn=40 * x)
        for a, b in ((29.6, 33.4), (37.1, 41.2)):
            hedge(m, (s * a, 10.7), (s * b, 10.7), .9, .7, plain=True)
        for x in (30.4, 32.7, 38.2, 40.6):
            with m.at(s * x, 11.5, 0):
                bush(m, m.pick(("hibiscus", "croton", "ixora")), 1.3, 1.0, plain=True)
    for x in (-24, -14.5, -2, 2.2, 14.6, 24.1):
        with m.at(x, -DEEPY - .8, 0):
            bush(m, m.pick(("hibiscus", "croton", "ixora")), 1.7, 1.2, plain=True)
    palm(m, 2.3, (.3, -.3), long=1.5, x=-18.5, y=-11.5, plain=True), palm(m, 2.0, (-.2, -.3), long=1.5, x=18.2, y=-11.5, plain=True)        # low ones, under the first balconies


# on its low roofs ----------------------------------------------------------------------------------------------------------------

def orangery(m, x):
    """A glass house among beds of herbs: a white frame, a hipped glass roof, lemon trees inside."""
    z, w, d, h = END + .02, 7.2, 5., 2.5
    deck(m, x - 6.7, -SIDE, x + 6.7, SIDE, z, tint="#dcbf9d")
    with m.at(x + .3, -1., z):
        _glasshouse(m, w, d, h)
        for a, b in ((-2.4, .9), (-.7, -1.1), (1.2, .9), (2.6, -.9)):
            citrus(m, a, b, high=1.9, kind=m.pick(("lemon", "orange")), pot="box", tint=WHITE, plain=True)
    for y0, rows in ((3.6, 4), (6.3, 3)):
        for k in range(rows):
            _bed(m, x - 4.9 + k * (3.1 if rows == 4 else 4.2), y0, z, 2.4)
    for k in range(3):
        _bed(m, x - 4.6 + k * 4.2, -6.9, z, 3.2)
    with m.at(x - 5.5, -3.4, z):
        packaged(m)


def _bed(m, x, y, z, w, d=1.3):
    """A raised bed of herbs in rows."""
    blocks(m, "smooth", [(x - w / 2, y - d / 2, z)], [(x + w / 2, y + d / 2, z + .42)], "klrf", "#b98a5e")
    m.quads("soil", [[(x - w / 2, y - d / 2, z + .42), (x + w / 2, y - d / 2, z + .42), (x + w / 2, y + d / 2, z + .42), (x - w / 2, y + d / 2, z + .42)]])
    kind = m.pick(("ixora", "croton", "glossy", "periwinkle"))
    from parts.gardens import tuft
    spots = [(x + a, y + b, z + .4) for a in np.linspace(-w / 2 + .25, w / 2 - .25, round(w / .45)) for b in (-.33, .33)]
    tuft(m, {"ixora": "tuft", "croton": "crotonleaf", "glossy": "weed", "periwinkle": "geranium"}[kind], spots, .55, 3, .3)


def _glasshouse(m, w, d, h):
    a, b, rise, r = w / 2, d / 2, 1.5, w / 2 - d / 2
    ring = [(a, b), (-a, b), (-a, -b), (a, -b)]
    for k, (p, q) in enumerate(zip(ring, ring[1:] + ring[:1])):
        with m.along(p, q, .003 * (k % 2)):          # where two meet their sills would lie in one plane
            long = float(np.hypot(p[0] - q[0], p[1] - q[1]))
            n = round(long / .9)
            at = np.linspace(0, long, n + 1)
            blocks(m, "smooth", [(v - .03, .006, .5) for v in at], [(v + .03, .064, h - .05) for v in at], "klrf", WHITE, .01)
            blocks(m, "smooth", [(0, 0, 0), (-.02, -.02, h - .05), (0, 0, 1.6)], [(long, .12, .5), (long + .02, .1, h + .08), (long, .06, 1.66)], "kftb", WHITE, .01)          # the upper ones meet at the corners
            pane = np.array([(0, .03, .5), (long, .03, .5), (long, .03, h), (0, .03, h)])
            m.quads("glass", [pane, pane[::-1]], tint=GLASS, fade=.2)
    roof = [[(a, b, h), (-a, b, h), (-r, 0, h + rise), (r, 0, h + rise)], [(-a, -b, h), (a, -b, h), (r, 0, h + rise), (-r, 0, h + rise)]]
    for q in roof:
        q = np.array(q, float)
        m.quads("glass", [q, q[::-1]], tint=GLASS, fade=.25)
        for t in np.linspace(0, 1, 9):
            from shop.solids import beam
            beam(m, "smooth", q[0] + (q[1] - q[0]) * t, q[3] + (q[2] - q[3]) * t, .05, .06, bevel=0, cut=9, tint=WHITE)
    for s in (1, -1):
        q = np.array([(s * a, -s * b, h), (s * a, s * b, h), (s * r, 0, h + rise)])
        m.put("glass", q, [(0, 1, 2)], tint=GLASS, fade=.25)
    blocks(m, "brass", [(-r, -.06, h + rise)], [(r, .06, h + rise + .12)], "klrftb", GOLD)


MEN = dict(pawn=[(.20, 0), (.20, .10), (.10, .2), (.07, .42), (.13, .5), (.13, .6), (0, .68)], rook=[(.22, 0), (.22, .12), (.13, .25), (.12, .6), (.2, .7), (.2, .9), (0, .9)],
           bishop=[(.22, 0), (.22, .12), (.11, .25), (.08, .7), (.15, .85), (.10, 1.05), (.03, 1.12), (.04, 1.18), (0, 1.2)],
           king=[(.25, 0), (.25, .14), (.13, .3), (.10, .85), (.2, .95), (.13, 1.05), (.2, 1.25), (.05, 1.3), (.06, 1.42), (0, 1.45)])


def chess(m, x):
    """Eight by eight squares of .8 m, white against turquoise, and what is left on them after an hour's play. Two sunshades, and the beds of those who only look on."""
    z, s = END + .02, .8
    deck(m, x - 6.7, -SIDE, x + 6.7, SIDE, z)
    for odd, paint in ((0, "#f3eee2"), (1, "#3f9f9b")):
        m.quads("smooth", [[(x + (i - 4) * s, (j - 4) * s, z + .012), (x + (i - 3) * s, (j - 4) * s, z + .012), (x + (i - 3) * s, (j - 3) * s, z + .012), (x + (i - 4) * s, (j - 3) * s, z + .012)]
                           for i in range(8) for j in range((i + odd) % 2, 8, 2)], tint=paint)
    board = "pawn 0 1,pawn 1 2,pawn 3 3,pawn 5 1,pawn 7 2,rook 0 0,rook 5 0,king 6 0,bishop 2 3;pawn 0 6,pawn 2 5,pawn 4 4,pawn 6 6,pawn 7 5,rook 3 7,king 1 7,bishop 5 5,rook 7 7"
    for paint, side in zip(("#efe7d6", "#2f6f72"), board.split(";")):
        for man in side.split(","):
            kind, i, j = man.split()
            lathe(m, "smooth", MEN[kind], x + (int(i) - 3.5) * s, (int(j) - 3.5) * s, z, 9, limit=50, tint=paint)
    for man, a, b in (("pawn", 4.2, 1.1), ("pawn", 4.3, .4), ("bishop", 4.25, -.5), ("pawn", -4.2, 2.)):          # taken
        lathe(m, "smooth", MEN[man], x + a, b, z, 9, limit=50, tint="#2f6f72" if a > 0 else "#efe7d6")
    _onlookers(m, x, z)


def _onlookers(m, x, z):
    for a, b, t in ((-4.6, 7.2, 10), (-2.6, 7.3, 0), (2.4, 7.2, -8), (4.5, 7.2, 0), (-4, -7.2, 180), (-2, -7.2, 176), (3.6, -7.1, 190)):
        sunbed(m, x + a, b, z, t, WHITE, "#d9a07c", towel=m.pick((None, TURQUOISE, "yellow")))
    for a, b in ((-3.6, 6.6), (3.4, 6.6), (-3, -6.5)):
        umbrella(m, x + a, b, z)
    for a, b in ((-6, 8.7), (6, 8.7), (-6, -8.7), (6, -8.7)):
        with m.at(x + a, b, z):
            potted(m, "palmetto", plain=True)
    with m.at(x + 5.4, -4.6, z):
        condenser(m, w=1.3, d=1.3, h=1.1)


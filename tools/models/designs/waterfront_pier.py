"""Mile End Pier: 158 m of boards over the water, an arch of neon at the beach, stalls down one side, people with rods down the other, and at the end room for a
compass. Whoever walks out walks back past everything once more, and buys it then.

In the pier's own measure y runs from the beach (0) to the far rail (158); the model's middle is at 79. The deck is at 2, 16 m wide, the octagon at its end 30.
Free for the walkthrough, which puts tables at x = -5.7, -2 and 1.7, walkers at 5.3 and benches round the rose: all of the deck but a strip along either rail.
"""
import math

import numpy as np

from parts import birds, docks, fittings, furniture_light, household, marine, marine_more, props
from parts.porch_more import decking
from shop.letters import flat, lay, moved, raised
from shop.order import model
from shop.outline import oblong
from shop.solids import beam, box, lathe, plate, rod, tube

from .waterfront import ENDS, words
from .waterfront_stalls import stalls

DECK, WIDE, HEAD, LONG = 2.0, 16.0, 30.0, 158.0
CUT = HEAD * .293
JOIN = LONG - HEAD + (WIDE / 2 - (HEAD / 2 - CUT))
LANDING, ROSE = (61.5, 64.0), LONG - HEAD / 2
TEAL, CAP, LIME, CORAL, CREAM, GOLD, NIGHT = "#2c8a8c", "#8d4630", "#b7d433", "#d9654a", "#efe4c6", "#e6a936", "#16333c"


@model("cayo_mile_end_pier_01", ground=None, tide=.35, dirt=1.)
def mile_pier(m, n):
    with m.at(0, -LONG / 2):
        _deck(m)
        _edges(m)
        _bents(m)
        _fenders(m)
        _rails(m)
        _poles(m)
        _gateway(m)
        _landing(m)
        _quiet_side(m)
        _far_end(m)
        stalls(m, DECK)


def head():
    """The corners of the octagon from where the deck meets it on the right round to the left."""
    h, c = HEAD / 2, HEAD / 2 - CUT
    return [(WIDE / 2, JOIN), (h, LONG - HEAD + CUT), (h, LONG - CUT), (c, LONG), (-c, LONG), (-h, LONG - CUT), (-h, LONG - HEAD + CUT), (-WIDE / 2, JOIN)]


def half_width(y):
    return WIDE / 2 if y <= JOIN else min(HEAD / 2, WIDE / 2 + y - JOIN, HEAD / 2 - (y - (LONG - CUT)))


def _deck(m):
    """Boards across the pier, in lengths laid by other gangs in other years, each length weathered its own way, and the ramp up from the sand."""
    half, years = WIDE / 2 - .105, (0, 24, 42, 78, 102, JOIN)
    for a, b, paint in zip(years, years[1:], ("#cdb59a", "#b0a28e", "#dac19c", "#b3a897", "#d6b487")):
        decking(m, (-half, a, half, b), DECK, .24, 90, paint, "dock", rim=0, long=5.4, vary=.21)
    decking(m, [(x * .993, ROSE + (y - ROSE) * .993) for x, y in head()], DECK, .24, 90, "#c6b196", "dock", rim=0, long=5.4, vary=.21)
    joint = np.array([(-half, JOIN - .02, DECK - .008), (half, JOIN - .02, DECK - .008), (half, JOIN + .12, DECK - .008), (-half, JOIN + .12, DECK - .008)])
    m.quads("dock", [joint, joint[::-1] - (0, 0, .03)], tint="#a8977f")          # a board in the joint between the pier and its head
    _mended(m, half)
    ramp = lambda y: 1.2 + (y + 7) / 7 * (DECK - 1.2)
    m.grid("cement", [[(x, y, ramp(y)) for x in np.linspace(-half, half, 7)] for y in np.linspace(-7, .02, 4)], tint="#b3ab9a")
    m.quads("cement", [[(-half, -7, 0), (half, -7, 0), (half, -7, 1.2), (-half, -7, 1.2)], [(half, 0, 0), (-half, 0, 0), (-half, 0, DECK - .05), (half, 0, DECK - .05)]], tint="#9a9384")
    for s in ENDS:
        q = [(s * half, -7, 0), (s * half, 0, 0), (s * half, 0, DECK), (s * half, -7, 1.2)]
        m.quads("cement", [q[::s]], tint="#9a9384")
        beam(m, "dock", (s * (half - .06), -7, 1.25), (s * (half - .06), 0, DECK + .05), .12, .12, bevel=.01)


def _mended(m, half):
    """Boards put in since, singly and in threes, some still yellow, some off an older pier; how far one has come, painted on the boards; squares to hop on."""
    for k in range(34):
        row, x, long = 5 + int(k * (JOIN / .24 - 24) / 34 + m.rnd(0, 11)), m.rnd(-half, half - 3.4), m.rnd(1.6, 3.4)
        paint = m.pick(("#f2cf94", "#ecd6ae", "#8f877c", "#a8a094", "#7d6a55"))
        for j in range(m.pick((1, 1, 2, 3))):
            box(m, "dock", (x, (row + j) * .24 + .008, DECK - .01), (x + long, (row + j + 1) * .24 - .008, DECK + .008), bevel=0, hide="b", tint=paint, vary=.06)
    with m.at(0, 0, DECK + .014, tip=-90):
        for y, text in ((22, "1/4"), (48, "1/2"), (99, "3/4")):
            flat(m, "wallpaint", [(CREAM, moved(lay(text, "slab", fit=(1.5, .8), fine=.04), 0, y)), (CORAL, [[oblong(1.9, .07, 0, y - .6)], [oblong(1.9, .07, 0, y + .6)]])], 0, fade=.8)
        squares = [(0, 0), (0, .5), (-.25, 1.0), (.25, 1.0), (0, 1.5), (-.25, 2.0), (.25, 2.0), (0, 2.5)]
        flat(m, "wallpaint", [(CREAM, [[oblong(.47, .47, -4.6 + x, 33 + y)] for x, y in squares]), ("-", [[oblong(.4, .4, -4.6 + x, 33 + y)] for x, y in squares]),
                              (CREAM, [q for k, (x, y) in enumerate(squares) for q in moved(lay(str(k + 1), "marker", fit=(.2, .24), fine=.1), -4.6 + x, 33 + y)])], 0, fade=.85)


def _edges(m):
    """The beam round the deck, and boards hung over it on the side the weather comes from."""
    edge = [(WIDE / 2, 0), *head(), (-WIDE / 2, 0)]
    for a, b in zip(edge, edge[1:]):
        with m.along(a, b):
            long = math.dist(a, b)
            beam(m, "dock", (0, .05, DECK - .216), (long, .05, DECK - .216), .12, .43, bevel=.012, cut=6)
            if a[1] > JOIN - 1:
                _ragged(m, long)
    beam(m, "dock", (-WIDE / 2 + .15, .06, DECK - .28), (WIDE / 2 - .15, .06, DECK - .28), .12, .5, bevel=.012)
    for x in (-7.2, -4.8, -2.4, 0, 2.4, 4.8, 7.2):
        beam(m, "bare", (x, 0, DECK - .2), (x, JOIN + 20, DECK - .2), .14, .24, bevel=0, cut=12, hide="t")


def _bents(m):
    """Every six metres a beam on four piles: concrete outside, where the boats and the sea are, timber within, and every other one braced."""
    for k in range(int(LONG / 6)):
        y = 3 + k * 6
        reach = half_width(y) - 1.2
        beam(m, "cement", (-reach - .4, y, DECK - .42), (reach + .4, y, DECK - .42), .42, .3, bevel=0, cut=8, tint="#a39d8e")
        for s in ENDS:
            docks.pile(m, s * reach, y, -11, DECK - .5, .27, "concrete", plain=True, tint="#aba594"), rod(m, "dock", (s * reach / 3, y, -11), (s * reach / 3, y, DECK - .5), .19, 7, end="none", tint="#8f8068")
            if k % 2:
                beam(m, "bare", (s * reach, y + .2, -.9), (s * reach / 3, y + .2, DECK - .5), .08, .2, bevel=0)


def _fenders(m):
    """Old piles standing clear of the deck for boats to lean on, with a bird on some."""
    for s in ENDS:
        for k in range(23):
            y = 18 + k * 4.8
            if s < 0 or not 58 < y < 102:
                high = 3.0 + (k * 3 + s) % 4 * .18
                docks.pile(m, s * (WIDE / 2 + 1.2), y, -11, high, .2, "timber", cap="cone" if k % 3 else None, plain=True)
                if (k * 2 + s) % 9 == 0:
                    birds.pelican(m, s * (WIDE / 2 + 1.2), y, high, 90 * s + m.rnd(-40, 40)) if k % 2 else birds.gull(m, s * (WIDE / 2 + 1.2), y, high, m.rnd(0, 360))


def _ragged(m, long):
    """Boards hung over the edge, sawn off by nobody, rotted off by the spray."""
    x = .04
    while x < long - .2:
        w = m.rnd(.28, .44)
        box(m, "dock", (x, -.045, DECK - m.rnd(.5, .95)), (min(x + w, long) - .012, 0, DECK - .04), bevel=0, tint=m.pick(("#cdb59a", "#a8977f", "#dcc8ab", "#97866f")), vary=.1)
        x += w


# the rails ------------------------------------------------------------------------------------------------------

def _rails(m):
    x = WIDE / 2 - .1
    ring = [(a * .993, ROSE + (b - ROSE) * .993) for a, b in head()]
    _rail(m, (-x, JOIN), (-x, .6)), _rail(m, (x, .6), (x, LANDING[0])), _rail(m, (x, LANDING[1]), (x, JOIN))
    for a, b in zip(ring, ring[1:]):
        _rail(m, a, b)
    for s, y0, y1 in ((-1, 6, JOIN - 2), (1, 6, LANDING[0] - 1), (1, 104, JOIN - 2)):
        out = WIDE / 2 + .22
        beam(m, "varnish", (s * out, y0, DECK + .96), (s * out, y1, DECK + .96), .42, .05, bevel=.01, cut=5, tint="#a8764a")
        for y in np.arange(y0 + .6, y1, 4.8):
            beam(m, "iron", (s * (out + .12), y, DECK + .93), (s * (WIDE / 2 - .04), y, DECK + .5), .04, .04, bevel=0, tint="charcoal")


def _rail(m, a, b):
    """Posts, three boards and a cap wide enough for elbows. Now and then a board is newer than its neighbours, or cream instead of teal."""
    long = math.dist(a, b)
    n = max(1, round(long / 2.4))
    with m.along(a, b, DECK):
        for k in range(n + 1):
            x = long * k / n
            box(m, "gloss", (x - .07, -.07, -.3), (x + .07, .07, 1.0), bevel=.012, hide="tb", tint=CREAM if k % 4 == 0 else TEAL, vary=.06)
        for k in range(n):
            x0, x1 = long * k / n + .06, long * (k + 1) / n - .06
            for z in (.14, .42, .70):
                if m.chance(.985):
                    box(m, "paint", (x0, -.022, z + m.rnd(-.006, .006)), (x1, .022, z + .19), bevel=0, hide="lr", tint=m.pick((TEAL,) * 7 + ("#4fa09c", "#22757a", "#7fb5ac", CREAM)), vary=.08)
        beam(m, "varnish", (-.03, 0, 1.035), (long + .03, 0, 1.035), .24, .07, bevel=.014, cut=4.8, tint=CAP)


# lights ---------------------------------------------------------------------------------------------------------

def _poles(m):
    """Poles with a collar of paint, a lamp under a tin hat on every other, speakers on the rest, and bulbs on sagging wires along and across the deck."""
    side = [5 + 9 * k for k in range(14)]
    left, right = ([(s * (WIDE / 2 - .25), y) for y in side] for s in ENDS)
    ring = [(x * .975, ROSE + (y - ROSE) * .975) for x, y in head()]
    for line in (left, right, ring):
        _line(m, line)
    for k in range(13):
        a, b = (left[k], right[k + 1]) if k % 2 else (right[k], left[k + 1])
        _bulbs(m, (*a, DECK + 4.34), (*b, DECK + 4.34), .8)


def _line(m, line):
    for k, (x, y) in enumerate(line):
        with m.at(x, y, DECK, turn=_inward(x, y)):
            _pole(m, k)
    for a, b in zip(line, line[1:]):
        _bulbs(m, (*a, DECK + 4.3), (*b, DECK + 4.3), .5)


def _inward(x, y):
    """How far to turn a thing at the rail so that it looks in over the deck."""
    if y > JOIN:
        return math.degrees(math.atan2(x, ROSE - y))
    return -90 if x < 0 else 90


def _pole(m, k):
    """One pole; +y points in over the deck."""
    lathe(m, "gloss", [(.12, 0), (.115, 1.2), (.11, 1.21), (.085, 4.5), (0, 4.56)], seg=7, limit=55, tint=CREAM)
    lathe(m, "gloss", [(.124, .9), (.13, .91), (.13, 1.2), (.114, 1.22)], seg=7, limit=55, tint=(CORAL, TEAL, GOLD)[k % 3])
    if k % 2:
        box(m, "plastic", (-.2, .13, 3.0), (.2, .46, 3.62), bevel=.02, tint="charcoal")
        for z, r in ((3.17, .12), (3.44, .07)):
            with m.at(0, .462, z, tip=-90):
                lathe(m, "rubber", [(r, 0), (r * .9, .012), (r * .3, .002), (0, .006)], seg=10, limit=50, tint="#55565a")
    else:
        tube(m, "gloss", [(0, 0, 3.7), (0, .3, 3.95), (0, .62, 3.86), (0, .68, 3.72)], .022, 5, tint="charcoal")
        lathe(m, "gloss", [(.26, 3.5), (.24, 3.53), (.08, 3.66), (.05, 3.74), (0, 3.75)], 0, .68, 0, 10, limit=50, tint=TEAL)
        lathe(m, "gloss", [(0, 3.64), (.07, 3.64), (.25, 3.505), (.26, 3.5)], 0, .68, 0, 10, limit=50, tint="white")
        lathe(m, "led", [(0, 3.47), (.05, 3.49), (.06, 3.54), (.03, 3.62)], 0, .68, 0, 7, limit=70, tint="#ffcf8a")


def _bulbs(m, a, b, sag):
    a, b = np.array(a), np.array(b)
    t = np.linspace(0, 1, 9)[:, None]
    line = a + (b - a) * t - (0, 0, 1.) * (sag * 4 * t * (1 - t))
    tube(m, "rubber", line, .009, 3, end="none", tint="black")
    n = round(np.linalg.norm(b - a) / 1.05)
    for k in range(1, n):
        s = k / n
        x, y, z = a + (b - a) * s - np.array((0, 0, sag * 4 * s * (1 - s)))
        lathe(m, "rubber", [(.022, -.05), (.008, .01)], x, y, z, 3, limit=60, tint="black")
        lathe(m, "led", [(0, -.15), (.04, -.12), (.042, -.09), (.02, -.045)], x, y, z, 4, limit=80, tint=m.pick(("#ffcf8a", "#ffcf8a", "#e2572f", "#2f8f8c", "#d99a1f")))


# the way in -----------------------------------------------------------------------------------------------------

def _gateway(m):
    """Two towers of painted boards with the sun on them, and between them a bridge of letters seen from the whole beach."""
    for s in ENDS:
        with m.at(s * 7.55, 1.0, DECK):
            _tower(m, s)
    _arch_board(m)
    for turn, y in ((0, .84), (180, 1.16)):
        with (m.along((0, y), (1, y)) if not turn else m.along((1, y), (0, y))), m.at(0 if not turn else 1, 0, 0):
            _letters(m, "MILE END PIER")
    _sun(m)


def _letters(m, text):
    """The name letter by letter, each standing square to the curve."""
    step = 13.3 / len(text)
    for k, letter in enumerate(text):
        x = (k - (len(text) - 1) / 2) * step
        if letter != " ":
            shape = moved(lay(letter, "slab", fit=(1.06, .84), fine=.02), x, _rise(x), -math.degrees(math.atan(_rise(x - .5) - _rise(x + .5))))
            raised(m, "led", shape, .09, -.01, tint="#7f9c12", edge="#31400a", back=False, soft=0)


def _rise(x):
    """The middle line of the arch over x."""
    return DECK + 4.72 + 1.0 * math.cos(x / 7.4 * math.pi / 2)


def _arch_board(m):
    xs = np.linspace(-7.3, 7.3, 21)
    for x0, x1 in zip(xs, xs[1:]):
        a, b = _rise(x0), _rise(x1)
        for y, face in ((.86, 1), (1.14, -1)):
            m.quads("gloss", [[(x0, y, a - .64), (x1, y, b - .64), (x1, y, b + .64), (x0, y, a + .64)][::face]], tint=NIGHT)
        for off in (.68, -.68):
            beam(m, "gloss", (x0, 1, a + off), (x1, 1, b + off), .4, .12, bevel=0, tint=CORAL)
    for s in ENDS:
        q = [(s * 7.3, .86, _rise(7.3) - .64), (s * 7.3, 1.14, _rise(7.3) - .64), (s * 7.3, 1.14, _rise(7.3) + .64), (s * 7.3, .86, _rise(7.3) + .64)]
        m.quads("gloss", [q[::s]], tint=NIGHT)
    _arch_lights(m, xs)


def _arch_lights(m, xs):
    """A tube of neon above and below the name, and bulbs along the top; they glow and cost no lamp."""
    for y in (.82, 1.18):
        for off in (.56, -.56):
            tube(m, "led", [(x, y, _rise(x) + off) for x in xs], .018, 5, tint="#c2185b" if off > 0 else "#0f8f8c")
        for k, x in enumerate(np.linspace(-7.1, 7.1, 48)):
            lathe(m, "led", [(0, -.03), (.035, 0), (0, .03)], x, y - .02 * (1 if y < 1 else -1), _rise(x) + .68, 5, limit=80, tint="#ffcf8a")
    for s in ENDS:
        for k in range(4):
            x0, x1 = s * (7.0 - 1.5 * k), s * (5.5 - 1.5 * k)
            beam(m, "iron", (x0, 1, _rise(x0) - .8), (x1, 1, _rise(x1) - .8), .05, .05, bevel=0, tint="charcoal")


def _tower(m, s):
    """A tower 90 cm square, boarded to the chest, a lattice above, a lamp on top."""
    for a in ENDS:
        for b in ENDS:
            beam(m, "gloss", (a * .36, b * .36, -.3), (a * .3, b * .3, 5.3), .12, .12, up=(0, 1, 0), bevel=.012, cut=3, tint=CREAM)
    for k, side in enumerate((((-.42, -.42), (.42, -.42)), ((.42, -.42), (.42, .42)), ((.42, .42), (-.42, .42)), ((-.42, .42), (-.42, -.42)))):
        with m.along(*side):
            for j in range(4):
                box(m, "paint", (.02 + j * .2, -.02, .02), (.21 + j * .2, .01, 1.5), bevel=.003, tint=(TEAL, CREAM, CORAL, GOLD)[j], vary=.06)
            box(m, "gloss", (-.05, -.05, 1.5), (.89, .05, 1.58), bevel=.01, tint=CAP)
            for z in (1.7, 2.75, 3.8):
                beam(m, "gloss", (.05, .03, z), (.79, .05, z + .95), .05, .05, bevel=0, tint=TEAL), beam(m, "gloss", (.79, .03, z), (.05, .05, z + .95), .05, .04, bevel=0, tint=TEAL)
            words(m, ("1949", "MILE END", "1949", "MILE END")[k], "slab", (.52, .18), .42, 1.25, NIGHT, -.0225)
    box(m, "gloss", (-.45, -.45, 5.25), (.45, .45, 5.36), bevel=.015, tint=CAP)
    lathe(m, "led", [(0, 5.36), (.2, 5.4), (.27, 5.56), (.2, 5.74), (0, 5.8)], seg=12, limit=70, tint="#d99a1f")
    for k in range(4):
        with m.at(turn=45 + 90 * k):
            tube(m, "iron", [(.3, 0, 5.36), (.33, 0, 5.56), (.2, 0, 5.8), (0, 0, 5.88)], .014, 4, tint="charcoal")


def _sun(m):
    """Half a sun over the middle of the arch, its rays of tin, with a pelican that isn't tin."""
    with m.at(0, 1, _rise(0) + .74):
        t = np.linspace(0, math.pi, 15)
        plate(m, "gloss", np.stack([.62 * np.cos(t), .62 * np.sin(t)], -1), .08, y=-.04, tint=GOLD)
        for k in range(9):
            a = math.pi * (k + .5) / 9
            c, s_ = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
            plate(m, "gloss", [c * .68 - s_ * .09, c * (1.02 if k % 2 else 1.2), c * .68 + s_ * .09], .03, y=-.015, tint=CORAL if k % 2 else GOLD)
        birds.pelican(m, 2.6, 0, _rise(2.6) - _rise(0) - .0, 200)


# the water taxi -------------------------------------------------------------------------------------------------

def _landing(m):
    """A gate in the rail, a flight down the outside, and a float that goes up and down with everybody on it."""
    x0, x1, top = WIDE / 2, WIDE / 2 + 2.4, LANDING[1]
    decking(m, (x0, LANDING[0], x1, top), DECK, .2, 90, "#c3ad92", "dock", long=3, bare=(3,))
    for s in (x0 + .1, x1 - .08):
        beam(m, "dock", (s, top, DECK - .16), (s, top + 11, .34), .09, .3, bevel=.01, cut=4)
    for k in range(16):
        y, z = top + (k + .5) * 11 / 16, DECK - (k + 1) * 1.5 / 16.5
        box(m, "dock", (x0 + .14, y - .32, z - .05), (x1 - .12, y + .34, z), bevel=.008, vary=.1)
    with m.along((x1 - .05, LANDING[0]), (x1 - .05, top + 11)):
        fittings.pipe_rail(m, ((0, 0, DECK), (2.5, 0, DECK), (13.5, 0, .5)), .98, gap=1.8, tint=CREAM, seg=6)
    with m.along((x0, LANDING[0]), (x1, LANDING[0])):
        fittings.pipe_rail(m, ((.1, 0, DECK), (2.3, 0, DECK)), .98, gap=1.1, tint=CREAM, seg=6)
    for x, y in ((x1 - .2, LANDING[0] + .2), (x1 - .2, top + 5.5), (x0 + .4, top + 5.5), (x1 - .2, top)):
        docks.pile(m, x, y, -11, DECK - .3 if y < top + 1 else 1.1, .16, "timber", plain=True)
    _float(m, x0 + .3, x0 + 4.4, top + 11, top + 30)
    _taxi_sign(m, x0, x0 + .3, top + 30)


def _float(m, a, b, c, d):
    """The float between its piles, on tanks, with cleats and tyres on the side the boat comes to."""
    decking(m, (a, c, b, d), .5, .2, 90, "#d2bd9f", "dock", rim=.22, long=4.2)
    for y in np.arange(c + .7, d, 1.55):
        box(m, "plastic", (a + .15, y - .6, -.35), (b - .15, y + .6, .28), bevel=.08, hide="t", tint=("#2f5f7c", "#31383c")[int(y) % 2], cut=2)
    for x in (a - .05, b + .05):
        for y in (c + 1, c + 10, d - 1):
            docks.pile(m, x + .2 * (1 if x > 10 else -1), y, -11, 2.2, .17, "timber", cap="cone")
            fittings.hoop(m, (x + .2 * (1 if x > 10 else -1), y, .55), (0, 0, 1), .21, .02, "iron", 8, "charcoal")
    for y in (c + 2.5, c + 7, c + 12, c + 16.5):
        fittings.cleat(m, b - .2, y, .5, .36, 90)
        with m.along((b + .02, y + 1.6), (b + .02, y + 2.6)):
            marine_more.fender(m, (.5, 0, .5), .06, "tyre", .27, plain=True)


def _taxi_sign(m, x0, a, d):
    """The boat's times on a post that leans, a ladder of steps into the sea at the far end, a box of life jackets."""
    for k in range(7):
        box(m, "dock", (x0 + .8, d + .03 + k * 1.0, .32 - k * .36), (x0 + 3.9, d + .9 + k * 1.0, .38 - k * .36), bevel=.01, tint="#9fb09a" if k > 1 else None)
    for x in (x0 + .78, x0 + 3.92):
        beam(m, "dock", (x, d, .28), (x, d + 7, -2.2), .08, .22, bevel=0, cut=4)
    with m.at(x0 + .55, LANDING[0] - .55, DECK):
        for s in ENDS:
            rod(m, "iron", (.0, s * .5, -.3), (.0, s * .5, 2.9), .03, 6, tint="charcoal")
    for a_, b_ in (((x0 + .5, LANDING[0] - .05), (x0 + .5, LANDING[0] - 1.05)), ((x0 + .6, LANDING[0] - 1.05), (x0 + .6, LANDING[0] - .05))):
        with m.along(a_, b_, DECK):
            box(m, "gloss", (0, -.01, 1.9), (1.0, .04, 2.85), bevel=.008, tint=GOLD)
            words(m, "TAXI", "block", (.8, .3), .5, 2.6, NIGHT, -.0125), words(m, "DEL MAR", "block", (.8, .18), .5, 2.33, NIGHT, -.0125), words(m, "8  10  12  14  16  18", "typed", (.84, .1), .5, 2.07, NIGHT, -.0125)
    box(m, "gloss", (a + .2, d - 3.2, .5), (a + .75, d - 1.8, 1.05), bevel=.03, tint="#d9622a")
    with m.along((a + .76, d - 3.2), (a + .76, d - 1.8)):
        words(m, "CHALECOS", "stencil", (1.1, .2), .7, .78, "white", -.003)


# along the rails ------------------------------------------------------------------------------------------------

def _quiet_side(m):
    """The side without stalls: benches with their backs to the sea, places to gut a fish, rods, a box for the line one doesn't throw in the water."""
    edge = -WIDE / 2 + .18
    for k in range(13):
        mid = 9.5 + 9 * k
        if k % 3 == 0:
            _gutting(m, edge, mid)
        elif k % 3 == 1:
            furniture_light.bench(m, edge + .32, mid - 1.6, DECK, 1.9, -90, CORAL), furniture_light.bench(m, edge + .32, mid + 1.6, DECK, 1.9, -90, CORAL)
            _bin(m, edge + .3, mid, (TEAL, GOLD)[k % 2])
        else:
            _tub(m, edge + .34, mid - 1.2), _tub(m, edge + .34, mid + 1.2)
            with m.along((edge - .04, mid + .5), (edge - .04, mid - .5), DECK):
                marine.lifebuoy(m, .5, .58, -.07, .34, plain=True)
        for u in (-3.4, 3.2):
            _rod(m, edge - .1, mid + u, 90)
    for k in (1, 4, 7, 10, 12):
        _banner(m, -WIDE / 2 + .25, 5 + 9 * k, k)


def _gutting(m, x, y):
    """A table with a tap, a board grey with knives, a scale, buckets, and a gull that knows the hours."""
    with m.at(x + .36, y, DECK, turn=-90):
        for a in ENDS:
            for b in ENDS:
                box(m, "dock", (a * .8 - .05, b * .24 - .05, 0), (a * .8 + .05, b * .24 + .05, .88), bevel=0, hide="tb")
        box(m, "teak", (-.95, -.34, .88), (.95, .34, .94), bevel=.008), box(m, "smooth", (-.6, -.22, .94), (.15, .2, .965), bevel=.006, tint="#dcd8cc")
        box(m, "steel", (.28, -.24, .945), (.8, .22, .95), bevel=0, tint="silver")
        tube(m, "chrome", [(.54, -.3, .94), (.54, -.3, 1.3), (.54, -.2, 1.38), (.54, -.1, 1.3)], .014, 6, tint="silver")
        box(m, "gloss", (-.95, -.38, 1.1), (.1, -.34, 1.4), bevel=.006, tint=CREAM)
    with m.along((x + .022, y - 1.0), (x + .022, y + 1.0), DECK):
        words(m, "LIMPIE AQUI", "stencil", (.85, .16), 1.42, 1.26, NIGHT, -.002)
    props.prop(m, "bucket", x + .45, y + 1.3, DECK, 30, tint=None, light=True)
    if m.chance(.5):
        household.coolbox(m, x + .45, y - 1.45, DECK, -80, m.pick(("red", "#2f6fa8", "aqua")))
    birds.gull(m, x + .1, y + 1.0 + m.rnd(0, .8), DECK + 1.07, m.rnd(0, 360))


def _bin(m, x, y, tint):
    lathe(m, "gloss", [(.24, 0), (.27, .8), (.29, .82), (.29, .86), (.2, .9), (.19, .84), (0, .83)], x, y, DECK, 12, limit=45, tint=tint)


def _tub(m, x, y):
    """Half a barrel with a bush that stands salt."""
    lathe(m, "varnish", [(.27, 0), (.33, .22), (.31, .44), (.28, .44), (.27, .36)], x, y, DECK, 12, limit=40)
    lathe(m, "soil", [(.28, .38), (0, .4)], x, y, DECK, 12, limit=40)
    for z in (.1, .34):
        lathe(m, "iron", [(.3 + .1 * (z > .2) * .2, z), (.325, z + .002), (.33, z + .03), (.3, z + .032)], x, y, DECK, 12, limit=50, tint="charcoal")
    for k in range(9):
        a, r = k * 2.4, .1 + .02 * k
        q = np.array((x + r * math.cos(a), y + r * math.sin(a), DECK + .38))
        tip = q + (.28 * math.cos(a), .22 * math.sin(a), .55 - .03 * k)
        w = np.array((-math.sin(a), math.cos(a), 0)) * .05
        mid = (q + tip) / 2 + (0, 0, .09)
        m.both("smooth", [[q - w * .6, q + w * .6], [mid - w, mid + w], [tip - w * .05, tip + w * .05]], tint=m.pick(("#5f8a45", "#7fa04f", "#4b7a4a")), under="#3f6338")


def _rod(m, x, y, turn):
    """A rod in a holder on the rail, its line gone straight down. turn is where it points."""
    with m.at(x, y, DECK, turn=turn):
        rod(m, "plastic", (0, 0, .62), (0, .16, 1.2), .028, 6, tint="white")
        t = np.linspace(0, 1, 8)
        tube(m, "plastic", np.stack([0 * t, .04 + .5 * t + .96 * t ** 3, .8 + 3.1 * t - .6 * t ** 3], -1), .014 - .011 * t, 4, tint=m.pick(("black", "#a33227", "#2f5f7c")))
        with m.at(0, .1, 1.3, lean=90):
            lathe(m, "chrome", [(0, -.04), (.045, -.035), (.045, .035), (0, .04)], seg=8, limit=50, tint="silver")
        rod(m, "plastic", (0, 1.5, 3.3), (0, 1.62, -2.1), .002, 3, end="none", tint="white")


def _banner(m, x, y, k):
    """A long flag on two arms from the pole, out over the water."""
    look = ((CORAL, "REGATA"), (TEAL, "MUSICA"), (GOLD, "PESCA"), ("#b5356e", "FIESTA"), ("#2f5f9e", "OLAS"))[k % 5]
    for a, b in (((x - .15, y), (x - .75, y)), ((x - .75, y), (x - .15, y))):
        with m.along(b, a, DECK):
            face = [(0, 1.9), (.6, 1.9), (.6, 4.0), (0, 4.0)]
            m.quads("canvas", [[(u, -.004, z) for u, z in face]], tint=look[0])
            words(m, look[1], "block", (1.8, .42), .3, 2.95, CREAM, -.008, "wallpaint", turn=90)
    for z in (1.9, 4.0):
        rod(m, "iron", (x, y, DECK + z), (x - .8, y, DECK + z), .012, 5, tint="charcoal")


def _far_end(m):
    """Two telescopes, rods at the rail, what people come for: the last rail, and a plate that says how far everything is."""
    for a in (-67, 67, 14):
        r = 14.3
        with m.at(r * math.sin(math.radians(a)), ROSE + r * math.cos(math.radians(a)), DECK, turn=-a):
            _viewer(m)
    for a in (-100, -80, -52, -30, -12, 20, 33, 55, 79, 101):
        t = math.radians(a)
        reach = min(14.85 / max(abs(math.sin(t)), abs(math.cos(t)), (abs(math.sin(t)) + abs(math.cos(t))) * .7071), 30)
        _rod(m, reach * math.sin(t), ROSE + reach * math.cos(t), -a)
    with m.along((-1.3, LONG - .22), (1.3, LONG - .22), DECK):
        box(m, "gloss", (0, -.04, 1.1), (2.6, 0, 1.52), bevel=.01, tint=NIGHT)
        words(m, "FIN DE LA MILLA", "slab", (2.3, .24), 1.3, 1.31, CREAM, -.0425)


def _viewer(m):
    """A pay telescope on its post, the kind with a face."""
    lathe(m, "gloss", [(.2, 0), (.2, .03), (.06, .08), (.05, 1.15), (.09, 1.18), (.09, 1.22), (0, 1.23)], seg=10, limit=45, tint=TEAL)
    with m.at(0, 0, 1.36, tip=6):
        box(m, "chrome", (-.17, -.16, -.12), (.17, .14, .14), bevel=.05, tint="silver")
        for s in ENDS:
            rod(m, "chrome", (s * .08, .12, .02), (s * .08, .34, .02), .06, 10, tint="silver"), rod(m, "rubber", (s * .08, .33, .02), (s * .08, .345, .02), .05, 10, tint="black")
            rod(m, "rubber", (s * .07, -.14, .02), (s * .07, -.23, .02), .03, 8, tint="black")

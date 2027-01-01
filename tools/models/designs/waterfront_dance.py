"""The dance floor on the plaza: 256 panes of glass with lamps under them, which together draw a sun going down over the sea, and over it a square of truss with a ring
in the middle that carries the ball.

64 people dance within 6.6 m of the middle at z = .21, so everything else stands outside 7.2 m or hangs above 2.4.
"""
import math

import numpy as np

from parts import barroom, fittings, furniture_light, lamps, steel
from shop.letters import flat, lay, moved
from shop.order import model
from shop.solids import beam, box, lathe, rod, sweep, tube

from .waterfront import ENDS, road_case, solid_words

TOP, HALF, REACH, HIGH = .2, 7.0, 7.68, 4.55          # the glass, half the floor, where the towers stand, the middle of the truss
PAINTS = dict(p="#43155c", m="#8f1a63", r="#b82a3e", o="#c9501c", y="#d8891a", s="#dba93a", t="#0b5c66", d="#0f3566", a="#239088", k="#1a1838")
SUNSET = """
kkpkkkkkkkkkpkkk
kkkkpkkkkkkkkkkp
pppppppppppppppp
ppppppssssppppkp
pppppssssssppppp
mmmmssssssssmmmm
mmmyyyyyyyyyymmm
mmmmmmmmmmmmmmmm
rryyyyyyyyyyyyrr
rrrrrrrrrrrrrrrr
ooyyyyyyyyyyyyoo
ddddddayyaddtddd
dtaddtdyyddddatt
ddddtayyyyaddddd
dattdddyydddttdd
ddddddtaydtddddt
""".split()
DEAD = {(2, 13), (9, 1), (13, 12)}          # panes whose lamp has gone, by row and place


@model("cayo_dance_floor_01", dirt=.6)
def dance_floor(m, n):
    _glass(m)
    _rim(m)
    _towers(m)
    _ring(m)
    _ribbons(m)
    _bulbs(m)
    _edge(m)


def _glass(m):
    """Each pane a little pillow of its own in a frame of steel, and here and there one whose lamp has gone. The sun sets towards the sea, at +y."""
    size = 2 * HALF / 16
    r, z = HALF + .06, TOP - .012
    m.quads("iron", [[(r, -r, z), (r, r, z), (-r, r, z), (-r, -r, z)]], tint="#2b2b30")
    for j, row in enumerate(SUNSET):
        for i, code in enumerate(row):
            x, y = HALF - size * (i + .5), HALF - size * (j + .5)
            if (j, i) in DEAD:
                _pane(m, x, y, size, "plastic", "#39333f")
            else:
                _pane(m, x, y, size, "led", PAINTS[code])


def _pane(m, x, y, size, stuff, paint):
    a, b = size / 2 - .012, size / 2 - .04
    low, high = [(x + sx * a, y + sy * a, TOP - .012) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(x + sx * b, y + sy * b, TOP) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.quads(stuff, [high], tint=paint, vary=.05)
    m.quads("plastic", [[low[k], low[(k + 1) % 4], high[(k + 1) % 4], high[k]] for k in range(4)], tint=paint)


def _rim(m):
    """A kerb of chequered plate one can walk up, with a line of light in it."""
    square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ring = lambda r, z: [(a * r, b * r, z) for a, b in square]
    rows = [(HALF, TOP - .04), (HALF, TOP), (HALF + .1, TOP + .004), (HALF + .1, TOP - .004), (HALF + .42, .015), (HALF + .42, -.3)]
    for (r0, z0), (r1, z1), stuff, paint in zip(rows, rows[1:], ("steel", "steel", "steel", "tread", "steel"), ("silver",) * 5):
        inner, outer = ring(r0, z0), ring(r1, z1)
        m.quads(stuff, [[outer[k], outer[(k + 1) % 4], inner[(k + 1) % 4], inner[k]] for k in range(4)], tint=paint)
    for a, b in zip(square, square[1:] + square[:1]):
        r = HALF + .05
        beam(m, "led", (a[0] * r, a[1] * r, TOP + .004), (b[0] * r, b[1] * r, TOP + .004), .03, .014, bevel=0, cut=8, tint="#ff6ab0")


def _towers(m):
    """Four legs on plates weighted with water, the square of truss on them, a loudspeaker hung in every corner."""
    for a in ENDS:
        for b in ENDS:
            x, y = a * REACH, b * REACH
            steel.box_truss(m, (x, y, .08), (x, y, HIGH + .2), .38, 8, .022, up=(0, 1, 0))
            box(m, "steel", (x - .34, y - .34, 0), (x + .34, y + .34, .05), bevel=.006, tint="charcoal")
            for k, paint in enumerate(("#43155c", "#8f1a63", "#c43a4e", "#e0793a", "#f0b53c", "#f6dc8c")):          # a sleeve of cloth over its foot, in the colours of the floor
                box(m, "canvas", (x - .225, y - .225, .1 + k * .33), (x + .225, y + .225, .43 + k * .33), bevel=.03, hide="tb", tint=paint)
            turn = math.degrees(math.atan2(a, -b))
            with m.at(x - a * .42, y - b * .42, 2.75, turn=turn, tip=0):
                barroom.speaker(m, 0, 0, 0, 0, .62, 1.05, .5)
            rod(m, "iron", (x - a * .42, y - b * .42, 3.8), (x - a * .42, y - b * .42, HIGH - .16), .02, 6, tint="silver")
    r = REACH - .19
    for a, b in (((-r, REACH), (r, REACH)), ((-r, -REACH), (r, -REACH)), ((REACH, -r), (REACH, r)), ((-REACH, -r), (-REACH, r))):
        steel.box_truss(m, (*a, HIGH), (*b, HIGH), .38, 16, .022)
    for s in ENDS:
        with m.along((s, s * (REACH + .2)), (-s, s * (REACH + .2)), HIGH):
            for k, (c, paint) in enumerate(zip("BAILA", ("#e0455a", "#f0793a", "#f9b93c", "#3fc0b8", "#b8307e"))):
                solid_words(m, c, "heavy", (1.3, 1.15), 1 + (k - 2) * 1.2, .78, "#fff0d2", paint, .16, 0, soft=.01)
                flat(m, "led", [("#d9a860", moved(lay(c, "heavy", fit=(1.18, 1.03), fine=.03), 1 + (k - 2) * 1.2, .78))], -.163)
            for x in (-1.5, 1, 3.5):
                beam(m, "iron", (x, .09, .18), (x, .09, 1.2), .04, .04, bevel=0, tint="charcoal")
            beam(m, "iron", (-1.9, .09, .35), (3.9, .09, .35), .04, .04, bevel=0, tint="charcoal"), beam(m, "iron", (-1.9, .09, 1.1), (3.9, .09, 1.1), .04, .04, bevel=0, tint="charcoal")


def _ring(m):
    """The ring: truss bent round, slung from the corners on steel rope, lamps along it, and the ball."""
    spots = [(2.3 * math.cos(a), 2.3 * math.sin(a), HIGH) for a in np.linspace(0, math.tau, 13)]
    for p, q in zip(spots, spots[1:]):
        steel.box_truss(m, p, q, .3, 2, .018)
    for a in ENDS:
        for b in ENDS:
            fittings.cable(m, (a * (REACH - .2), b * (REACH - .2), HIGH + .1), (a * 1.66, b * 1.66, HIGH + .1), .12, .012, "silver", n=6)
            fittings.cable(m, (a * 1.66, b * 1.66, HIGH + .1), (a * .04, b * .04, HIGH + .35), .0, .009, "silver", n=3)
    lathe(m, "iron", [(0, -.06), (.1, -.05), (.1, .05), (0, .06)], 0, 0, HIGH + .35, 10, tint="charcoal")
    _ball(m, 3.55, .52)
    for k, paint in enumerate(("pink", "orange", "aqua", "yellow", "magenta", "royal", "orange", "aqua")):
        a = (k + .5) * math.tau / 8
        x, y = 2.3 * math.cos(a), 2.3 * math.sin(a)
        barroom.spotlight(m, x, y, HIGH - .15, 90 + math.degrees(a) + 180, paint, 40, lights=k % 2 == 0)


def _ball(m, z, r):
    """The ball: twenty mirrors round and twelve high, no two of them showing the same bit of sky."""
    a, b = np.linspace(0, math.tau, 21), np.linspace(-math.pi / 2, math.pi / 2, 13)
    p = np.stack([np.stack([r * math.cos(t) * np.cos(a), r * math.cos(t) * np.sin(a), np.full(21, z + r * math.sin(t))], -1) for t in b])
    glass = np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]], 2).reshape(-1, 4, 3)
    shows = m.dice.integers(0, 6, len(glass))
    for k, tint in enumerate(("#ffffff", "#dfe6ec", "#b4c0ca", "#87939f", "#59636e", "#d9a9b8")):
        m.quads("chrome", glass[shows == k], tint=tint)
    rod(m, "steel", (0, 0, z + r - .01), (0, 0, HIGH + .32), .008, 4, end="none", tint="charcoal"), lathe(m, "iron", [(.09, z + r - .02), (.09, z + r + .05), (0, z + r + .06)], seg=10, limit=45, tint="charcoal")


def _ribbons(m):
    """Strips of sailcloth from the ring out to the truss, dark over the one end and pale over the other, as the sky is at that hour."""
    out = REACH - .2
    sky = ("#4b2f78", "#8f2a6d", "#c9405a", "#e0763a", "#efb04a", "#f4dc9a")
    for k in range(24):
        a = (k + .5) * math.tau / 24
        c, s = math.cos(a), math.sin(a)
        if abs(abs(c) - abs(s)) < .3:                                  # the corners belong to the loudspeakers and the ropes
            continue
        reach = out / max(abs(c), abs(s))
        t = np.linspace(0, 1, 8)
        r, z = 2.42 + (reach - 2.42) * t, HIGH + .02 - .62 * np.sin(math.pi * t) * (1 + .12 * (k % 3))
        wide = .17 + .07 * t
        rows = [[(ri * c + w * s, ri * s - w * c, zi) for w in (-wi, wi)] for ri, zi, wi in zip(r, z, wide)]
        paint = sky[min(5, int((1 + s) * 3))]
        m.both("canvas", rows, tint=paint, under=paint)


def _bulbs(m):
    """Two rounds of bulbs inside the truss, and spokes to the ring."""
    r = REACH - .25
    corners = [(-r, -r), (r, -r), (r, r), (-r, r), (-r, -r)]
    for a, b in zip(corners, corners[1:]):
        mid = tuple((p + q) / 2 for p, q in zip(a, b))
        lamps.string_lights(m, [(*a, HIGH - .2), (*mid, HIGH - .2), (*b, HIGH - .2)], sag=.55, gap=.62, plain=True, lights=False)
        lamps.party_lights(m, [(*mid, HIGH - .2), (mid[0] * .3, mid[1] * .3, HIGH - .15)], sag=.5, gap=.6, lights=False)


def _edge(m):
    """Tables of oil drums to put a glass on, what was left on them, and under one a pair of shoes that somebody danced out of."""
    for k, (x, y, paint) in enumerate(((7.62, 2.6, "#e0793a"), (7.62, -3.2, "#2c8f92"), (-7.62, 3.1, "#b8307e"), (-7.62, -2.4, "#f0b53c"))):
        barroom.drum_table(m, x, y, 0, 20 * k, paint, r=.4, plain=True)
        barroom.drinks(m, [(x + m.rnd(-.2, .2), y + d) for d in (-.17, .15)], 1.03)
        furniture_light.stool(m, x - .0, y + (.85 if k % 2 else -.85), .0, .74, 0, ("coral", "aqua", "yellow", "pink")[k])
    for dx, turn in ((0, 10), (.14, -25)):
        with m.at(7.72 + dx, -4.62 + dx, .0, turn=turn):
            box(m, "gloss", (-.035, -.1, .012), (.035, .1, .03), bevel=.01, tint="#e0455a"), rod(m, "gloss", (0, .08, 0), (0, .09, .08), .012, 5, tint="#e0455a")
            sweep(m, "gloss", [(0, -.03), (.006, 0), (0, .03), (-.002, 0)], [(-.036, -.05, .03), (-.02, -.05, .06), (.02, -.05, .06), (.036, -.05, .03)], tint="#e0455a")
    with m.at(-7.6, 5.2, 0, turn=90):
        road_case(m, 0, 0, 0, 1.1, .64, .56)
    tube(m, "rubber", [(-7.55, 4.6, .02), (-7.6, 3.9, .012), (-7.75, .4, .012), (-7.6, -4.0, .012), (-7.68, -7.3, .02)], .014, 4)

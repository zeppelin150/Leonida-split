"""Marks for a channel in shallow water: can and nun buoys, big ones with a tower and a lamp, and boards with a number on a pile, as they stand by the hundred between the islands.

The sea is at z = 0 unless z says otherwise; a thing's front, which shows its number, looks to -y, and its back shows it too. Going in from the sea, red ones with even numbers
lie to the right and green ones with odd numbers to the left.
"""
import math

import numpy as np

from shop import letters
from shop.mesh import unit
from shop.solids import box, lathe, plate, tube

from .docks import pile, weedy
from .lamps import beacon
from .ships import sticks
from .steel_sheets import BLOOMS
from .steel_tanks import round_mark
from .wear import stain

RED, GREEN, WARN = "#c0392b", "#2f8052", "#e8702a"
# what a can and a nun have in common, and how each ends: (radius, height); and from where to where a bright band goes round it
FOOT = [(.4, -.42), (.42, -.36), (.42, .26), (.442, .27), (.442, .33), (.42, .34)]
HEADS = dict(can=[(.42, .98), (.39, 1.03), (0, 1.03)], nun=[(.17, 1.2), (.13, 1.25), (0, 1.25)])
BAND = dict(can=(.86, .95), nun=(.98, 1.08))
# boards on a pile: their paint, their rim, how much of them is inside it, the lamp's colour, the ink, and how far under the middle a number stands
BOARDS = dict(red=(RED, "#e9e4d8", .9, "red", "white", .1), green=(GREEN, "#e9e4d8", .9, "green", "white", 0.), warn=("white", WARN, .88, "yellow", "black", 0.))


def buoy(m, x=0., y=0., z=0., turn=0., kind="can", number=None, tint=None, ink="white", lean=4., size=1., ashore=False, age=.6, lights=True, plain=False):
    """A steel buoy afloat on the sea at height z, weed round it at the water: kind can (flat on top, green unless told otherwise), nun (a blunt cone, red), each 1 m high, or lit:
    a drum 2 m wide with an open tower, boards on its four sides and a lamp, 3 m high, red. number: a word or figure on two sides of it. ashore: it stands on the ground at z
    instead, for a buoy yard or a beach. 550 triangles, half of them for the weed, lit 980; plain 210 and 540."""
    tint, deep = tint or (GREEN if kind == "can" else RED), 1.3 if kind == "lit" else .75
    with m.at(x, y, z + ashore * deep * size * .99, turn=turn, lean=lean, size=size):
        with weedy(m, float(m.moved[2]), .2 * size, .85 if ashore else 1.):
            (_drum if kind == "lit" else _float)(m, kind, tint, plain)
        _weight(m, *((.24, -1.3, .82, -.5) if kind == "lit" else (.14, -.75, .4, -.42)), plain)
        if kind == "lit":
            _tower(m, tint, _word(number, .5), ink, lights, plain)
        else:
            _dressed(m, kind, _word(number, .26), ink, age, plain)


def _float(m, kind, tint, plain):
    """The body of a can or a nun with its bright band, which a lamp finds at night."""
    rows, (low, high) = np.array((FOOT[::5] if plain else FOOT) + HEADS[kind][plain:]), BAND[kind]
    cut = np.column_stack([np.interp((low, high), rows[:, 1], rows[:, 0]), (low, high)])
    for stuff, part, paint in (("steel", [*rows[rows[:, 1] < low], cut[0]], tint), ("plastic", cut, "#e6ebe2"), ("steel", [cut[1], *rows[rows[:, 1] > high]], tint)):
        lathe(m, stuff, part, seg=9 if plain else 16, limit=40, tint=paint)


def _drum(m, kind, tint, plain):
    """The float of a big buoy: a drum with a belt of rubber."""
    seg = 10 if plain else 18
    lathe(m, "steel", [(.82, -.5), (.98, -.36), (1., -.3), (1., .2), (.97, .4), (.94, .44), (0, .46)], seg=seg, limit=40, tint=tint)
    if not plain:
        lathe(m, "rubber", [(.99, .1), (1.05, .13), (1.05, .25), (.985, .28)], seg=seg, limit=60, tint="#26292a")


def _weight(m, r, foot, wide, top, plain):
    """The iron under the float that keeps it upright, a stump of pipe and the cone above it."""
    lathe(m, "rust", [(0, foot), (r, foot), (r, top - .15), (wide, top)], seg=9 if plain else 16, limit=40, tint="#8a6a58")


def _word(text, high, up=0.):
    """A figure or a word as flat letters so high, their middle up over nothing; nothing at all without a text."""
    return [[q + (0, up) for q in word] for word in letters.lay(str(text), "block", high, fine=high / 5)] if text not in (None, "") else []


def _dressed(m, kind, number, ink, age, plain):
    """What a can or a nun carries: a ring to lift it by, its number, and rust that runs down from its collar."""
    top, shape = HEADS[kind][-1][1], np.array((FOOT[-1], *HEADS[kind][:1]))
    wide = lambda up: np.interp(up, shape[:, 1], shape[:, 0])
    tube(m, "steel", [(-.08, 0, top - .01), (-.07, 0, top + .11), (.07, 0, top + .11), (.08, 0, top - .01)], .016, 3 if plain else 5, end="none", tint="#5a5f60")
    for side in (-1, 1) if number else ():
        letters.flat(m, "paint", [(ink, number)], over=_round(wide, .6, side))
    for a in () if plain else m.dice.uniform(0, 2 * math.pi, round(6 * age)):
        round_mark(m, m.pick(BLOOMS), .424, -.02, .26, a, m.rnd(.2, .5), m.rnd(.5, .9), .3, 16)


def _round(wide, mid, side):
    """Where flat letters go on a round body, as letters.flat asks for it: their middle at height mid, in front (-1) or behind (1). wide: its radius at any height."""
    def over(q):
        up = mid + q[:, 1]
        a, r = side * math.pi / 2 + q[:, 0] / wide(mid), wide(up) + .006
        slope = (wide(up - .05) - wide(up + .05)) / .1
        return np.stack([r * np.cos(a), r * np.sin(a), up], -1), unit(np.stack([np.cos(a), np.sin(a), slope], -1))
    return over


def _tower(m, tint, number, ink, lights, plain):
    """Four legs with boards between them, the lamp on a plate at the top, and little panels that catch the sun for it."""
    corners = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float)
    at = lambda up, out=1.: np.column_stack([corners * np.interp(up, (.42, 2.5), (.56, .27)) * out, np.full(4, up)])
    sticks(m, "steel", at(.42), at(2.5), .035, tint, 4)
    for up in (1.05, 2.42) if plain else (1.05, 1.7, 2.42):
        sticks(m, "steel", at(up), np.roll(at(up), -1, 0), .025, tint, 4)
    low, high = at(1.14, 1.05), at(2.3, 1.07)
    for k in range(4):
        a, b, c, d = low[k], low[(k + 1) % 4], high[(k + 1) % 4], high[k]
        m.both("steel", np.array([[a, b], [d, c]]), tint=tint)
        if k % 2 == 0 and number:
            with m.facing((a + b + c + d) / 4, b - a, np.cross(d + c - a - b, b - a)):
                letters.flat(m, "paint", [(ink, number)], y=-.006)
    box(m, "steel", (-.3, -.3, 2.48), (.3, .3, 2.52), 0 if plain else .006, tint="#8d9492")
    sticks(m, "steel", [(0, 0, 2.52)], [(0, 0, 2.72)], .05, "#8d9492", 5), beacon(m, 0, 0, 2.72, .1, "green" if tint == GREEN else "red", lights)
    _panels(m, 0, 2.52, .24, 2 if plain else 4)


def _panels(m, turn, z, out, count):
    """Little solar panels round a lamp, tipped up to the sky."""
    for k in range(count):
        with m.at(0, 0, z, turn=turn + 360 / count * k):
            with m.at(0, -out, .13, tip=-38):
                box(m, "gloss", (-.13, -.1, -.012), (.13, .1, .012), 0, tint="#1d2b45")
            sticks(m, "steel", [(0, -out, 0)], [(0, -out, .12)], .012, "#8d9492")


def marker(m, x=0., y=0., z=0., turn=0., kind="red", number="2", high=2.7, low=-2.6, post="timber", tint=None, lamp=False, age=.6, lights=True, plain=False):
    """A pile in the shallows with a board on two sides of it: kind red (a triangle) or green (a square) with a number, or warn, white with an orange rim, for a word or several
    lines of them in a list: ["SLOW", "NO WAKE"]. high and low: its top and its foot, from the sea at height z. post: timber, concrete, square or steel, see docks.pile. lamp: one
    that flashes stands on top, with a panel for it. 450 triangles, 100 more with a lamp, plain 250 and 350; 50 more for each letter of a word."""
    paint, rim, inner, flash, ink, down = BOARDS[kind]
    words = _stacked([number] if isinstance(number, str) else number) if kind == "warn" else _word(number, .34, -down)
    with m.at(x, y, z, turn=turn):
        pile(m, 0, 0, low, high, .13, post, cap=None if plain or lamp else "cone", plain=plain)
        for back in (0, 180):
            with m.at(0, 0, high - .62, turn=back):
                _board(m, kind == "red", [(rim, .985), (tint or paint, inner)], words, ink, age * (not plain))
        if lamp:
            _lamp(m, high, flash, lights, plain)


def _lamp(m, z, tint, lights, plain):
    """The lamp on a pile: its battery in a box, the light, and one panel."""
    box(m, "steel", (-.1, -.1, z), (.1, .1, z + .16), 0 if plain else .01, tint="#8d9492")
    beacon(m, 0, 0, z + .16, .075, tint, lights), _panels(m, 20, z + .03, .2, 1)


def _stacked(lines):
    """The words of a warning, one line under the other round its middle, all as wide as they can be."""
    gap, out = .7 / max(1, len(lines)), []
    for k, line in enumerate(lines):
        out += [[q + (0, ((len(lines) - 1) / 2 - k) * gap) for q in word] for word in letters.lay(str(line), "block", fit=(.68, min(.22, gap * .7)), fine=.05)]
    return out


def _board(m, pointed, paints, words, ink, age):
    """One board in front of the pile: the sheet on two battens, its rim and its field, and what is written on it."""
    shape = np.array([(-.56, -.36), (.56, -.36), (0, .61)] if pointed else [(-.45, -.45), (.45, -.45), (.45, .45), (-.45, .45)])
    mid = (0, -.04) if pointed else (0, 0)
    plate(m, "steel", shape, .012, y=-.2, tint="#c9ccc6")
    for up, half in ((-.26, .4), (.2, .16 if pointed else .4)):
        box(m, "dock", (-half, -.187, up - .04), (half, -.125, up + .04), 0, hide="k", tint="#8d8678")
    letters.flat(m, "paint", [(paint, [[(shape - mid) * k + mid]]) for paint, k in paints] + [(ink, words)], y=-.202)
    for s in (-1, 1) if age else ():
        stain(m, "rustrun", s * .1, .2 if pointed else .22, .07, .3, age, -.204)

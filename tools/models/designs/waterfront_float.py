"""La Deriva: a bar on drums that swings round its anchor off the beach. Four friends built a side each and never agreed on anything, so there are boards on one
side, tin on the next, bamboo on the third and, on the fourth, every surfboard they have broken.

The sea is at 0, the deck at .4. The counter, its top at 1.45 and its outer edge 2 m from the middle, and the four posts are where kit_waterfront.py has them.
"""
import math

import numpy as np

from parts import barroom, beach, birds, docks, fittings, household, lamps, marine, marine_more, roofs_more, rooms, shells, signs_more, steel_more, walls
from parts.docks import planks
from shop.letters import flat, lay, moved
from shop.order import model
from shop.solids import beam, box, lathe, plate, rod, tube

from .waterfront import ENDS, street, words

DECK, TOP, REACH, HALF = .4, 1.45, 2.0, 3.35
CORAL, TEAL, GOLD, CREAM = "#d9694f", "#2b8a8c", "#e6a936", "#efe3c2"


@model("cayo_float_bar_01", ground=None, tide=.12, dirt=1.)
def float_bar(m, n):
    _raft(m)
    _posts(m)
    roofs_more.thatch(m, 6.1, 6.1, 2.85, 1.72, "hip", .5, tint="#f0e6d0", ridge=.25)
    _counter(m)
    _middle(m)
    _seats(m)
    _dollars(m)
    _shipping(m)
    _sign(m)


def _raft(m):
    """Drums lashed under two courses of timber, some new, some long past it, and boards on top."""
    for x in (-3.08, -.95, .95, 3.08):
        for k, y in enumerate((-2.9, -1.95, -1.0, -.05, .9, 1.85, 2.8)):
            paint = m.pick(("#2f6fa8", "#2f6fa8", "#c9682d", "#3b6f5a", "#d9d2bf"))
            with m.at(x + m.rnd(-.04, .04), y, -.1, tip=90):
                lathe(m, "plastic", [(0, -.44), (.25, -.44), (.285, -.4), (.285, -.14), (.3, -.13), (.3, .13), (.285, .14), (.285, .4), (.25, .44), (0, .44)], seg=12, limit=40, tint=paint, vary=.06)
    for x in (-3.2, -1.85, 0, 1.85, 3.2):
        beam(m, "dock", (x, -HALF, .2), (x, HALF, .2), .12, .16, bevel=.008)
    for y in (-3.2, 0, 3.2):
        beam(m, "dock", (-HALF, y, .1), (HALF, y, .1), .1, .1, bevel=.006)
    planks(m, -HALF, -HALF, HALF, HALF, DECK, wide=.17)
    for a, b in (((HALF, HALF), (-HALF, HALF)), ((-HALF, HALF), (-HALF, -HALF)), ((-HALF, -HALF), (HALF, -HALF)), ((HALF, -HALF), (HALF, HALF))):
        with m.along(a, b):
            beam(m, "dock", (0, -.03, .3), (2 * HALF, -.03, .3), .06, .18, bevel=.008)
            for x in (.75, 2 * HALF - .75):
                _tyre(m, x)


def _tyre(m, x):
    """A tyre off a small car hung flat against the side on two turns of rope, half in the water."""
    with m.at(x, -.155, .1, tip=90):
        lathe(m, "rubber", [(.27, -.085), (.3, -.05), (.3, .05), (.27, .085), (.2, .085), (.17, .05), (.17, -.05)], seg=16, limit=50, tint="#2b2b2d")
    for s in ENDS:
        tube(m, "rope", [(x + s * .05, -.17, .37), (x + s * .04, -.08, .405), (x + s * .03, .12, .41)], .012, 4)


def _posts(m):
    """Mangrove trunks, no two straight, with braces nailed to them, and a light for the boats."""
    for a in ENDS:
        for b in ENDS:
            tube(m, "bare", [(a * 3.05, b * 3.05, -.1), (a * 3.0, b * 3.08, 1.3), (a * 3.06, b * 3.04, 2.3), (a * 3.05, b * 3.05, 2.9)], np.array([.1, .09, .085, .08]), 8, tint="#a58c6a")
            for dx, dy in ((-a, 0), (0, -b)):
                tube(m, "bare", [(a * 3.05, b * 3.05, 2.1), (a * 3.05 + dx * .35, b * 3.05 + dy * .35, 2.5), (a * 3.05 + dx * .6, b * 3.05 + dy * .6, 2.84)], .045, 6, tint="#a58c6a")
            docks.lashing(m, a * 3.05, b * 3.05, 2.62, .085, 4)
    for s in ENDS:
        for p, q in (((-3.25, s * 3.05), (3.25, s * 3.05)), ((s * 3.05, -3.25), (s * 3.05, 3.25))):
            tube(m, "bare", [(*p, 2.86), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 2.9), (*q, 2.86)], .07, 7, tint="#a58c6a")


def _counter(m):
    """Four sides by four hands, and one board over all of it, cut by knives and ringed by glasses."""
    r = REACH - .14
    corners = [(r, r), (-r, r), (-r, -r), (r, -r)]
    long = 2 * r
    for k, side in enumerate((_surfboards, _tin, _boards, _bamboo)):
        a, b = corners[k], corners[(k + 1) % 4]
        with m.along(a, b, DECK):
            side(m, long)
            box(m, "ply", (0 if k != 2 else .9, .1, 0), (long, .13, 1.0), bevel=0, hide="tb")
        with m.along(b, a, DECK):
            box(m, "bare", (.17 + .02 * k, -.42, .45 - .002 * k), (long - .15 - (.8 if k == 2 else 0), .1, .48 - .002 * k), bevel=.004)
            rooms.row(m, .3, 2.5, -.2, .48, (("bottle",), ("jar", "bottle"), ("cups",), ("crock", "bottle"))[k], .28, 6, plain=True)
    for k in range(4):
        half = 2.02 if k % 2 == 0 else 1.43
        with m.at(turn=90 * k):
            for j in range(3):
                y = 1.44 + .19 * j
                box(m, "teak", (-half - m.rnd(0, .03) * (k % 2 == 0), y, TOP - .05), (half, y + .184, TOP - .002 * j), bevel=.007, cut=.9, vary=.06)
    for x, y in corners:
        beam(m, "bare", (x, y, DECK), (x, y, TOP - .05), .14, .14, up=(0, 1, 0), bevel=.01)


def _surfboards(m, long):
    """Halves of boards side by side, nose up and tail up in turn, the broken edge hidden by the sand of the deck."""
    paints = ((CREAM, CORAL, "band"), (TEAL, CREAM, "bands"), (GOLD, "#a33227", "band"), (CREAM, "#2f6fa8", "bands"), ("#e39a8a", CREAM, "band"), (TEAL, GOLD, "bands"), (CREAM, TEAL, "band"))
    box(m, "ply", (0, .05, 0), (long, .09, 1.0), bevel=0, hide="tb", tint="#8a6a48")
    for k, (paint, second, _) in enumerate(paints):
        x, w, up = .28 + k * (long - .56) / 6, .25, k % 2 == 0
        t = np.linspace(0, 1, 9)
        half = w * np.sqrt(np.clip(1 - t ** 2.6, 0, 1)) * (.92 + .08 * np.cos(t * 2))
        z = .03 + t * .95 if up else .98 - t * .95
        shape = np.concatenate([np.stack([half, z], -1), np.stack([-half, z], -1)[::-1][1:]])
        plate(m, "gelcoat", shape + (x, 0), .045, y=-.02 - .012 * (k % 2), back=False, tint=paint)
        cut = lambda a, b: np.array([(-np.interp(a, t, half), a), (np.interp(a, t, half), a), (np.interp(b, t, half), b), (-np.interp(b, t, half), b)])
        for a, b in ((.3, .36), (.4, .43)):
            q = cut(a, b) * (1, .95) + (0, .03) if up else cut(a, b) * (1, -.95) + (0, .98)
            flat(m, "gloss", [(second, [[q * (.985, 1) + (x, 0)]])], -.0215 - .012 * (k % 2))
        box(m, "gloss", (x - .004, -.0225 - .012 * (k % 2), .05), (x + .004, -.02 - .012 * (k % 2), .9), bevel=0, hide="f", tint="#6b4a30")


def _tin(m, long):
    steel_more.sheeting(m, 0, long, 0, .99, "wave", tint="#c8beaa", age=.4, dents=.7, odd=(CORAL, "#7fb0a8"))
    m.quads("ply", [[(0, .004, .97), (long, .004, .97), (long, .004, 1.001), (0, .004, 1.001)]], tint="#8a6a48")          # one sits lower than the board and looks in between it and the sheet
    words(m, "NO HAY WIFI", "marker", (1.7, .28), 1.85, .62, "#a33227", -.045, "wallpaint")
    words(m, "HAY RON", "marker", (1.1, .24), 1.9, .26, "#1f4f63", -.045, "wallpaint")


def _boards(m, long):
    """Boards off boats and fences, each in its own paint; behind them the way in, a flap to lift."""
    x = .9
    for k, w in enumerate((.3, .22, .34, .26, .3, .2, .32, .28, .32, .28)):
        box(m, "paint", (x, -.02 - .008 * (k % 2), .01 + m.rnd(0, .02)), (min(x + w, long) - .006, .03, .99), bevel=.004, hide="f", tint=(TEAL, CREAM, CORAL, "#3b6f9a", GOLD, "#8fb8a8", CREAM, "#b9503a", TEAL, "#e0c48a")[k], vary=.08)
        x += w
    beam(m, "bare", (.9, 0, 0), (.9, 0, .99), .09, .09, up=(0, 1, 0), bevel=.006)
    words(m, "SALVAVIDAS", "stencil", (1.5, .2), 2.2, .55, "#2b3b45", -.0295, "wallpaint")


def _bamboo(m, long):
    for k in range(37):
        x = .05 + k * (long - .1) / 36
        rod(m, "paint", (x, .02 - .006 * (k % 2), .01), (x + m.rnd(-.008, .008), .02, .985), .047, 5, tint=m.pick(("#cdb277", "#c0a265", "#d8c189", "#b59a62")), end="none")
    for z in (.2, .78):
        beam(m, "bare", (0, -.045, z), (long, -.045, z), .03, .05, bevel=.006, tint="#a98a55")
        for x in np.arange(.3, long, .62):
            fittings.hoop(m, (x, -.05, z), (1, 0, 0), .034, .006, "rope", 5, None)


def _middle(m):
    """Round the middle trunk, a ladder of shelves, ice, the taps, and a lamp made of a lobster float."""
    tube(m, "bare", [(0, 0, DECK), (.02, .01, 2.0), (0, 0, 4.1)], np.array([.11, .1, .08]), 8, tint="#a58c6a")
    for z, r in ((1.0, .42), (1.45, .38), (1.9, .34)):
        lathe(m, "varnish", [(.1, z - .035), (r, z - .035), (r, z), (.1, z)], seg=14, limit=45)
        for k in range(round(r * 32)):
            a = k * math.tau / round(r * 32)
            with m.at((r - .06) * math.cos(a), (r - .06) * math.sin(a), z):
                h = m.rnd(.2, .3)
                lathe(m, "bottleglass", [(.03, 0), (.033, h * .55), (.012, h * .75), (.012, h)], seg=6, limit=60, tint=m.pick(("#6a3c18", "#2f5a34", "#c9a765", "#dfe6dd", "#7d2420", "#2d5f7c")))
                lathe(m, "gloss", [(.014, h - .03), (.014, h + .006), (0, h + .008)], seg=5, limit=60, tint="#d9b04a")
    household.coolbox(m, .95, -.9, DECK, 40, "red"), household.coolbox(m, -.95, -.95, DECK, -35, "#2f6fa8")
    barroom.taps(m, -1.2, 1.6, TOP, 0, (TEAL, CREAM, GOLD)), barroom.drinks(m, [(.5, 1.78), (.92, 1.7), (-1.8, .3), (-1.72, -.6), (1.8, -.5), (1.7, .9), (-.3, -1.8)], TOP)
    shells.conches(m, (1.1, 1.62, TOP), (1.8, 1.62, TOP), 2, .22, 0, 0)
    for s in ENDS:
        lamps.hurricane(m, s * 1.72, -s * 1.3, TOP, 20, "red", lights=s > 0)
    lamps.bulb(m, .5, .5, 2.62, .05, .5)
    lamps.party_lights(m, [(a * 3.3, b * 3.3, 2.7) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1), (1, 1))], .2, .8, lights=False)
    with street(m, -REACH + .1):
        barroom.bell(m, -1.86, 2.35, -.12, 1.1)


def _seats(m):
    """Stools made of drums' lids and galvanised pipe, no pad the same."""
    for k, (x, y) in enumerate(((-1.4, 2.58), (-.5, 2.62), (.45, 2.58), (1.35, 2.6), (2.6, 1.0), (2.58, .05), (2.6, -.95), (-2.6, .9), (-2.58, -.1), (-2.62, -1.05), (.1, -2.6), (1.1, -2.58))):
        with m.at(x, y, DECK, turn=m.rnd(0, 90)):
            for a in range(3):
                c, s = math.cos(a * 2.094), math.sin(a * 2.094)
                rod(m, "steel", (.2 * c, .2 * s, 0), (.06 * c, .06 * s, .7), .013, 5, tint="silver")
            lathe(m, "steel", [(.15, .25), (.16, .262), (.15, .274), (.14, .262), (.15, .25)], seg=10, limit=90, tint="silver")
            lathe(m, "gloss", [(.0, .69), (.17, .69), (.185, .7), (.185, .735), (.16, .75), (0, .745)], seg=12, limit=45, tint=(CORAL, TEAL, GOLD, CREAM, "#3b6f9a", "#b9503a")[k % 6])


def _dollars(m):
    """Bills with names on them, stapled wherever there was wood: everybody who drinks here leaves one."""
    for s in ENDS:
        for k in range(14):
            side, z = 1 if k % 2 else -1, 2.84 + m.rnd(-.04, .02)
            _bill(m, (m.rnd(-2.7, 2.7), s * (3.05 + .078 * side), z), (-s * side, 0, 0))
            _bill(m, (s * (3.05 + .078 * side), m.rnd(-2.7, 2.7), z), (0, s * side, 0))
    for _ in range(40):
        z, a = m.rnd(2.1, 3.5), m.rnd(0, math.tau)
        _bill(m, (.108 * math.cos(a), .108 * math.sin(a), z), (-math.sin(a), math.cos(a), 0))


def _bill(m, at, way):
    """One bill at a place, its long side along way and its face to the right of it, tilted a little and curling at one end."""
    way, up, tilt = np.array(way, float), np.array((0, 0, 1.)), m.rnd(-.35, .35)
    way, up = way * math.cos(tilt) + up * math.sin(tilt), up * math.cos(tilt) - way * math.sin(tilt)
    out, w, h, c = np.cross(way, up), way * .078, up * .033, np.array(at, float)
    curl = out * m.rnd(.006, .025)
    q = [c - w - h + curl, c + w - h + out * .003, c + w + h + out * .003, c - w + h + curl]
    m.quads("smooth", [q, [q[k] - out * .0003 for k in (0, 3, 2, 1)]], tint=m.pick(("#9fb18b", "#b5bf9c", "#8ea27c", "#c3c7a8")))


def _shipping(m):
    """How one gets on and how it stays where it is: a ladder, cleats, the anchor rope, a ring, a flag, and somebody who was here first."""
    with street(m, HALF + .06):
        docks.ladder(m, 2.3, 0, DECK, -.9, .46)
    with m.along((-HALF - .06, HALF), (-HALF - .06, -HALF)):
        docks.ladder(m, 5.6, 0, DECK, -.9, .46)
    for x, y, turn in ((3.0, -3.1, 45), (-3.0, 3.1, 45)):
        fittings.cleat(m, x, y, DECK, .34, turn)
    tube(m, "rope", [(3.05, -3.15, DECK + .05), (3.3, -3.4, .36), (3.5, -3.55, -.1), (3.9, -3.95, -1.4)], .02, 5)
    marine_more.coil(m, 2.55, -2.95, DECK, .22, 3, 1)
    with m.along((-3.05, 3.05), (-3.05, -3.05)):
        marine.lifebuoy(m, .0, 1.75, -.12, .33, plain=True)
    birds.gull(m, 2.4, -3.1, DECK, 200)
    signs_more.flag(m, "flag_hueso", .55, -3.05, -3.2, DECK, pole=3.2, mast=True, plain=True)
    for k, (z, paint) in enumerate(((2.3, CORAL), (2.05, CREAM), (1.82, TEAL), (1.6, GOLD))):
        lathe(m, "foam", [(0, -.1), (.05, -.08), (.07, 0), (.05, .08), (0, .1)], 3.05 + .12, 3.05 + .02 * k, z, 8, limit=70, tint=paint)
    rod(m, "rope", (3.17, 3.07, 1.5), (3.17, 3.07, 2.5), .006, 4)


def _sign(m):
    with street(m, 3.74), m.at(0, 0, -.1):
        for x in (-.85, .85):
            fittings.chain(m, (x, 0, 2.84), (x, 0, 2.72))
        p = np.array([(-1.3, 2.3), (1.22, 2.26), (1.42, 2.5), (1.25, 2.73), (-1.25, 2.7), (-1.12, 2.5)])
        plate(m, "varnish", p, .035, tint="#9a6a3a")
        words(m, "La Deriva", "lobster", (1.75, .36), .05, 2.495, CREAM, -.003)

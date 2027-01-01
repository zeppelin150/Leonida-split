"""The house on a ship of 40 to 250 metres: cabins in storeys, weathertight doors and bolted windows, the bridge with its slanted front, funnel, radar mast, lifeboats in davits.

Doors and windows stand in a steel wall's own frame (m.along): x along it, z up, outside is -y; they need no hole. Everything else has its foot at z and looks to the bow, +y.
cabins() gives back the height of its roof, so that a bridge can be set on it, and so does bridge(), for the mast. Stairs come from steel.stair, rafts from marine_more.raft,
life rings, domes and whips from marine.py, and everything that lies on deck from ships.py.
"""
import math

import numpy as np

from shop.mesh import net_normals, unit
from shop.outline import circle, grow, oblong, rounded
from shop.solids import box, lathe, panel, plate, tube

from . import marine, rooms, wear
from .dice import aside
from .lamps import glow
from .machines import louvres
from .ships import blocks, rail, sticks

DECK, GLASS, TRIM = "#6b7d76", "#18222a", "#3f7f8c"


# doors and windows --------------------------------------------------------------------------------------------

def door(m, x=0., z=0., y=0., w=.74, h=1.68, sill=.28, tint="white", leaf=None, ajar=0., rust=.5, plain=False):
    """A weathertight door in a steel wall: a rim to step over, sill high, a leaf with round corners, six dogs, a round light, hinges and the rust under them. ajar turns it
    open by so many degrees, to the left, and shows the dark behind. 290 triangles, plain 80."""
    steps = 1 if plain else 2
    with m.at(x, y, z + sill + h / 2):
        plate(m, "steel", rounded(w + .16, h + .16, .2, steps), .05, [] if plain else [rounded(w - .04, h - .04, .13, steps)], y=-.05, back=False, tint=tint)
        if ajar:
            m.quads("rubber", [[(-w / 2, -.006, -h / 2), (w / 2, -.006, -h / 2), (w / 2, -.006, h / 2), (-w / 2, -.006, h / 2)]], tint="#101416")
        with m.at(-w / 2, -.05, turn=-ajar), m.at(w / 2, 0, 0):
            _leaf(m, w, h, tint, leaf or tint, ajar > 0, plain)
        if m.chance(rust) and not ajar:
            wear.stain(m, "rustrun", -w / 2 + .04, -h * .3, .16, .5, .7, -.06), wear.stain(m, "rustwide", m.rnd(-.2, .2), -h / 2 - .09, w * .7, sill * .9 + .2, .6)


def _leaf(m, w, h, tint, leaf, back, plain):
    """A door's leaf about its own middle, its inner face at y 0, with the round light and the dogs."""
    steps, seg = (1, 6) if plain else (2, 10)
    plate(m, "steel", rounded(w, h, .15, steps), .035, y=-.035, back=back, tint=leaf)
    with m.at(0, -.035, h * .24, tip=90):
        lathe(m, "steel", [(.14, 0), (.13, .02), (.1, .02)], seg=seg, tint=tint), lathe(m, "gloss", [(.11, .014), (0, .014)], seg=seg, tint=GLASS)
    if not plain:
        _dogs(m, w, h)


def _dogs(m, w, h):
    """The levers that press a door into its rim, their hinges, and the long handle that works them all."""
    spots = np.array([(s * (w / 2 - .03), v * h) for s in (-1, 1) for v in (-.36, .02, .36)])
    at = lambda dx, y, dz: np.column_stack([spots[:, 0] - np.sign(spots[:, 0]) * dx, np.full(6, y), spots[:, 1] + dz])
    sticks(m, "steel", at(-.05, -.05, 0), at(.13, -.055, .03), .022, "#8b918c", 4, "ab")
    sticks(m, "steel", [(-w / 2 - .02, -.03, v - .09) for v in (-h * .24, h * .2)], [(-w / 2 - .02, -.03, v + .09) for v in (-h * .24, h * .2)], .03, "#8b918c", 5, "ab")
    sticks(m, "chrome", [(w * .2, -.035, -.1), (w * .2, -.09, -.1)], [(w * .2, -.1, -.1), (-w * .16, -.09, -.02)], .016, "silver", 5, "b")


def window(m, x=0., z=1.05, w=.6, h=.78, y=0., rim="white", room=None, rust=.4, plain=False):
    """A cabin's window bolted to a steel wall, its foot at z: a raised frame with round corners, a room behind the glass, a dirty streak under it. 50 triangles, plain 14.
    room: a name from rooms.py, such as home, sheer or lamp; for a round one: marine.porthole."""
    with m.at(x, y, z + h / 2):
        place = rooms.glimpse(m, room or m.pick(("home", "work", "sheer", "blind", "home", "halfblind", "lamp")), w, h)
        if plain:
            box(m, "steel", (-w / 2 - .07, -.03, -h / 2 - .07), (w / 2 + .07, 0, h / 2 + .07), 0, hide="f", tint=rim)
        else:
            plate(m, "steel", rounded(w + .16, h + .16, .17, 1), .045, [rounded(w, h, .11, 1)], y=-.045, back=False, tint=rim)
        rooms.pane(m, place, -w / 2, -h / 2, w / 2, h / 2, (-w / 2, -h / 2, w / 2, h / 2), y=-.036 if plain else -.008)
        if m.chance(rust):
            wear.stain(m, m.pick(("drip", "rustrun", "rustwide")), m.rnd(-.3, .3) * w, -h / 2 - .07, w * m.rnd(.3, .8), m.rnd(.4, 1.1), m.rnd(.5, .8))


def cabins(m, x=0., y=0., z=0., turn=0., wide=9., deep=6., floors=2, storey=2.6, tint="white", deck=DECK, every=1.9, doors=True, age=.6, lid=True, plain=False):
    """The crew's quarters: a steel block of so many storeys with a ledge at every deck, windows all round and a door aft on each of them. For ships of 40 metres (one or two
    storeys) to 250 (nine). Gives back the height of its roof. 9 by 6 metres with two storeys 1,700 triangles, 54 more a window; plain 540."""
    with m.at(x, y, z, turn=turn):
        q = oblong(wide, deep)
        for k, (a, b) in enumerate(zip(q, np.roll(q, -1, 0))):
            with m.along(a, b):
                _storeys(m, float(np.linalg.norm(b - a)), floors, storey, doors and k == 0, k % 2 == 0, tint, every, age, plain)
        if lid:
            marine.slab(m, "steel", grow(q, .1), floors * storey + .08, .1, .02, tint=deck)
    return z + floors * storey + .08


def _storeys(m, long, floors, storey, door_, past, tint, every, age, plain):
    """One side of the cabins, in its wall's frame: plates, ledges, windows, the doors aft. past: its ledges run on round the corners."""
    high, n = floors * storey, max(1, int((long - 1.2) / every))
    panel(m, "steel", [(0, 0), (long, 0), (long, high), (0, high)], cut=4., tint=tint)
    spots = [v for v in long / 2 + (np.arange(n) - (n - 1) / 2) * every if not door_ or abs(v - long / 2) > 1.]
    for foot in np.arange(1, floors) * storey:
        box(m, "steel", (-.055 * past, -.055, foot - .05), (long + .055 * past, 0, foot + .05), 0, 30., ("flr", "f")[past], tint=tint)
    for foot in np.arange(floors) * storey:
        wear.band(m, "streaks", .04, long - .04, foot + storey - .06, storey * m.rnd(.4, .8), age * .8)     # it runs down behind the windows, whose frames stand out from the wall
        for v in spots:
            window(m, v, foot + 1.05, rim=tint, rust=age * .6, plain=plain)
        if door_:
            door(m, long / 2, foot + .05 * (foot > 0), tint=tint, rust=age, plain=plain)


# the bridge ---------------------------------------------------------------------------------------------------

def bridge(m, x=0., y=0., z=0., turn=0., wide=8., deep=4.2, high=2.45, rake=.3, panes=7, wings=0., tint="white", trim=TRIM, deck=DECK, age=.5, lights=True, plain=False):
    """A ship's bridge: windows all round, those in front leaning out over the bow, a brow over them, wipers, a door aft, and inside a desk of screens, the wheel, two chairs and
    a chart table. wings is how far the open wings reach out on either side, each with its breast-high wall and her side light. For ships of 40 to 250 metres: 7 m wide for the
    first, as wide as the ship for a tanker. Gives back the height of its roof. 4,300 triangles, 470 more with wings; plain 360 and 390, dark glass and nothing inside."""
    a, d, cut = wide / 2, deep / 2, min(1., wide * .12)
    outline = [(-a, -d), (a, -d), (a, d - cut), (a - cut, d), (cut - a, d), (-a, d - cut)]
    row, aft = (1.02, 2.02), 1.3 / wide
    side, corner = [(*row, .05, .97, 3)], [(*row, .05, .95, 1)]
    walls = {0: [(*row, .05, .5 - aft, 1), (*row, .5 + aft, .95, 1)], 1: side, 2: corner, 3: [(*row, .015, .985, panes)], 4: corner, 5: side}
    lean = {1: -rake * .2, 2: -rake * .7, 3: -rake, 4: -rake * .7, 5: -rake * .2}
    with m.at(x, y, z, turn=turn):
        marine.slab(m, "steel", grow(outline, .06), .004, .12, 0. if plain else .012, tint=deck)
        if plain:
            _blind(m, outline, high, lean, walls, tint)
        else:
            head = marine.house(m, outline, 0, high, lean, walls, tint, "steel", "glass", "charcoal", .06, 0., .05, floor=("tread", "charcoal"))
            marine.roof(m, head, high, .16, .2, .12, .03, tint, trim, "steel", age)
        with m.along((-a, -d), (a, -d)):
            door(m, a, 0, tint=tint, sill=.16, plain=plain)
            with aside(m):
                for _, _, start, stop, _ in walls[0]:                                     # under each of the two windows
                    wear.band(m, "streaks", start * wide, stop * wide, 1., .95, age)
            m.rnd()                                                                       # the throw of one band, as it was at first: what a model draws after it stays as it was
        for s in (-1, 1) if wings else ():
            _wing(m, s, a, wings, d - cut - 2.4, d - cut - .05, tint, trim, deck, lights, plain)
        if not plain:
            _conned(m, a, d, lights), _wipers(m, np.linspace(cut - a, a - cut, panes + 1)[:-1], d, rake)
    return z + high + .15


def _blind(m, outline, high, lean, walls, tint):
    """The bridge in its light form: single plates, dark strips for windows with bars between the panes, a flat roof."""
    low, top, _ = marine._shape(outline, lean, 0.)
    for k, row in walls.items():
        a, b = (np.array([(*p[k], up), (*p[(k + 1) % len(p)], up)]) for p, up in ((low, 0), (top, high)))
        out, at = unit(np.cross(a[1] - a[0], b[0] - a[0])), lambda u, h: (a[0] * (1 - u) + a[1] * u) * (1 - h / high) + (b[0] * (1 - u) + b[1] * u) * h / high
        m.quads("steel", [[a[0], a[1], b[1], b[0]]], tint=tint)
        for foot, head, start, stop, count in row:
            m.quads("gloss", [[at(u, h) + out * .01 for u, h in ((start, foot), (stop, foot), (stop, head), (start, head))]], tint=GLASS)
            bars = np.linspace(start, stop, count + 1)
            sticks(m, "steel", [at(u, foot - .03) for u in bars], [at(u, head + .03) for u in bars], .035, tint, ends="ab")
    roof = grow(top, .16)
    marine.slab(m, "steel", roof + np.outer(roof[:, 1] > 0, (0, .2)), high + .12, .12, 0., .03, tint=tint)


def _wipers(m, xs, d, rake):
    """One on each pane of the front, parked aslant."""
    sticks(m, "steel", [(v + .3, d + rake * .39 + .03, .96) for v in xs], [(v + .55, d + rake * .76 + .03, 1.86) for v in xs], .013, "black", ends="ab")


def _conned(m, a, d, lights):
    """What one sees through a bridge's windows: a desk of screens along the front, a wheel no bigger than a plate, chairs, a chart table, a locker, a lamp."""
    box(m, "gloss", (-a * .66, d - 1., 0), (a * .66, d - .45, .92), .03, hide="b", tint="#5b666b")
    for k, tint in enumerate(("#1d5f78", "#2c7a4a", "#1d5f78", "#8a6a1e", "#1d5f78")):
        with m.at(a * .52 * (k - 2) / 2, d - .78, .92, tip=20):
            box(m, "gloss", (-.27, 0, 0), (.27, .05, .34), 0, tint="charcoal")
            m.quads("led", [[(-.24, -.004, .04), (.24, -.004, .04), (.24, -.004, .3), (-.24, -.004, .3)]], tint=tint)
    with m.at(0, d - 1.06, .86, tip=70):
        lathe(m, "gloss", [(.16, 0), (.145, .012), (.13, 0), (.145, -.012), (.16, 0)], seg=12, limit=100, tint="charcoal")
        sticks(m, "gloss", [(-.14, 0, 0), (0, 0, -.14)], [(.14, 0, 0), (0, 0, 0)], .014, "charcoal")
    for s in (-1, 1):
        with m.at(s * a * .3, d - 1.75):
            lathe(m, "chrome", [(.2, 0), (.05, .04), (.05, .5)], seg=7, tint="silver")
            box(m, "canvas", (-.24, -.22, .5), (.24, .24, .6), .03, tint="#2b3a4a"), box(m, "canvas", (-.24, -.3, .56), (.24, -.2, 1.15), .03, tint="#2b3a4a")
    box(m, "gloss", (-a + .12, -d + .7, 0), (-a + .85, d - 1.9, .92), .02, hide="b", tint="#8a6844")
    m.quads("canvas", [[(u, v, .93) for u, v in oblong(.6, .9, -a + .5, -.35 * d)]], tint="#dfe6d8")
    box(m, "gloss", (a - 1., -d + .1, 0), (a - .15, -d + .6, 1.75), .02, hide="b", tint="#5b666b")
    stuff, tint = glow(lights, "#ffd9b0")
    m.quads(stuff, [[(-.3, -.1, 2.3), (-.3, .1, 2.3), (.3, .1, 2.3), (.3, -.1, 2.3)]], tint=tint)
    box(m, "gloss", (-.33, -.13, 2.304), (.33, .13, 2.45), 0, hide="t", tint="white")


def _wing(m, s, a, out, y0, y1, tint, trim, deck, lights, plain):
    """An open wing of the bridge: a deck, a breast-high wall round its front and its end, a rail aft, her side light before its board."""
    x0, x1, lo = s * a, s * (a + out), min(s * (a - .05), s * (a + out))
    box(m, "steel", (lo, y0 + .012, -.14), (lo + out + .05, y1, .008), 0 if plain else .01, 9., tint=deck)
    edge = np.array([(x0, y1, 0), (x1, y1, 0), (x1, y0, 0)])[::-s]
    marine.trim(m, "steel", [(.01, -.16), (.01, 1.08), (-.05, 1.08), (-.05, -.0)], edge, tint=tint)
    marine.trim(m, "steel", [(-.1, 1.06), (.05, 1.06), (.05, 1.12), (-.1, 1.12)], edge, tint=trim)
    rail(m, [(x1 - s * .03, y0 + .03, 0), (x0, y0 + .03, 0)], tint=tint, plain=plain)
    sidelight(m, s, s * (a + out + .01), y1 - .9, .55, lights)


def sidelight(m, side, x=0., y=0., z=0., lights=True):
    """A ship's side light in front of its board, out to the side of x: green to starboard (side=1), red to port (-1). 100 triangles."""
    tint, lo = "#0c9a4a" if side > 0 else "#d5141b", min(x, x + side * .42)
    box(m, "gloss", (lo, y - .5, z), (lo + .42, y - .46, z + .44), 0, tint=tint), box(m, "gloss", (lo, y - .5, z - .04), (lo + .42, y + .22, z), 0, tint="black")
    lathe(m, "neon" if lights else "led", [(.09, 0), (.11, .1), (.09, .24)], x + side * .21, y - .14, z, 8, limit=70, tint=tint)
    lathe(m, "steel", [(.08, .236), (.115, .236), (.09, .29), (0, .3)], x + side * .21, y - .14, z, 8, tint="charcoal")


# mast and funnel ----------------------------------------------------------------------------------------------

def mast(m, x=0., y=0., z=0., turn=0., high=7., foot=1.1, top=.36, radars=2, yard=2.2, tint="white", lights=True, plain=False):
    """A ship's radar mast, for the roof of her bridge: four legs laced together, platforms with turning bars, a yard with its lamps, a dome, aerials, a horn. 7 m suits a ship of
    60 metres, 12 one of 200. 1,900 triangles with two radars, plain 520."""
    with m.at(x, y, z, turn=turn):
        k = np.linspace(0, 1, max(3, round(high / (2. if plain else 1.2))) + 1)
        half = (foot + (top - foot) * k) / 2
        ring = np.array([[(sx * r, sy * r, high * v) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, v in zip(half, k)])
        sticks(m, "steel", ring[0] - (0, 0, .04), ring[-1], .075, tint, 4, "b")                # a roof is a little lower at its edges
        sticks(m, "steel", ring[:-1], np.roll(ring[1:], -1, 1), .035, tint), sticks(m, "steel", ring[1:], np.roll(ring[1:], -1, 1), .04, tint)
        box(m, "steel", (-top / 2 - .1, -top / 2 - .1, high - .03), (top / 2 + .1, top / 2 + .1, high + .03), 0, tint=tint)
        for n in range(radars):
            share = .34 + .3 * n
            r = (foot + (top - foot) * share) / 2
            _radar(m, r, high * share, (2.4, 1.7, 1.3)[min(n, 2)], tint, plain)
        up, r = high * .8, (foot + (top - foot) * .8) / 2
        sticks(m, "steel", [(-yard / 2, 0, up), (-yard / 2, 0, up), (yard / 2, 0, up)], [(yard / 2, 0, up), (-r, 0, up + .5), (r, 0, up + .5)], .045, tint, 4, "ab")
        marine.light(m, 0, top / 2, high + .03, lights=lights)
        for s in () if plain else (-1, 1):
            marine.light(m, s * yard * .42, 0, up + .03, "red" if s > 0 else "white", lights=lights)
            marine.whip(m, s * yard * .5, 0, up, 1.8 + .3 * s, 3 * s)
        if not plain:
            _mast_gear(m, foot, top, high, up, yard, tint)


def _radar(m, r, up, wide, tint, plain):
    """A platform before a mast with a rail and a turning bar on it; r is how far the mast's own front is from its middle there."""
    box(m, "steel", (-.65, -r, up - .06), (.65, r + 1.1, up), 0, tint=tint)
    sticks(m, "steel", [(-.5, r + .9, up - .05), (.5, r + .9, up - .05)], [(-r, r, up - .8), (r, r, up - .8)], .04, tint, ends="b")
    if plain:
        box(m, "gelcoat", (-.14, r + .35, up), (.14, r + .65, up + .32), 0, hide="b", tint=tint)
        box(m, "gelcoat", (-wide / 2, r + .44, up + .3), (wide / 2, r + .56, up + .42), 0, tint="#e9e6dc")
        return
    rail(m, [(-.6, r, up), (-.6, r + 1.05, up), (.6, r + 1.05, up), (.6, r, up)], .55, 1., 2, tint, .018)
    marine.radar(m, 0, r + .5, up, wide, m.rnd(-60, 60), "#e9e6dc")


def _mast_gear(m, foot, top, high, up, yard, tint):
    """Rungs up the after side, a dome on an arm, the ship's horn, a stay with nothing on it today."""
    k = np.arange(.06, .78, .3 / high)[:, None]
    mid = np.hstack([0 * k, -(foot + (top - foot) * k) / 2 - .03, high * k])
    sticks(m, "steel", mid - (.19, 0, 0), mid + (.19, 0, 0), .012, tint)
    sticks(m, "steel", [mid[0] - (.19, 0, .2), mid[0] + (.19, 0, -.2)], [mid[-1] - (.19, 0, 0), mid[-1] + (.19, 0, 0)], .018, tint, ends="b")
    r = (foot + (top - foot) * .5) / 2
    sticks(m, "steel", [(-r, 0, high * .5), (-r, 0, high * .42)], [(-r - .7, 0, high * .5), (-r - .6, 0, high * .5 - .02)], .04, tint, 4, "ab")
    marine.dome(m, -r - .62, 0, high * .5, .3)
    with m.at(r + .05, r * .5, high * .47, tip=-90):
        lathe(m, "steel", [(0, -.1), (.07, -.08), (.06, .1), (.09, .3), (.2, .52), (.19, .52), (.06, .25), (0, .2)], seg=10, tint="#b03a2c")
    marine.line(m, (yard * .46, 0, up), (foot / 2 + .5, -.9, 0), .006, .05, "rope", "white", 3)


def funnel(m, x=0., y=0., z=0., turn=0., wide=2.2, long=3.2, high=3.8, rake=.12, tint="#c9573a", band="charcoal", pipes=4, badge=None, age=.6, plain=False):
    """A funnel: a shaft with round corners that leans aft by rake metres a metre, a dark band at its head, the engines' pipes standing out of it, louvres at the foot, a ladder.
    badge(m) draws the line's sign on both sides: in that side's own frame, its middle two thirds of the way up at 0, 0, outside at -y. 2.2 by 3.2 by 3.8 m suits a ship of 60
    metres, 5 by 6 by 9 one of 200. 910 triangles, plain 450."""
    head, seg = high * .78, 16 if plain else 28
    ring = lambda up, out=0.: (up, wide / 2 + out - .03 * up, long / 2 + out - .025 * up, -rake * up, 7.)
    with m.at(x, y, z, turn=turn):
        marine.pod(m, "steel", [ring(0), ring(head)], seg, lids=False, tint=tint)
        rim = ((head, -.02), (head, .012), (head + .03, .012), (high, .012), (high + .02, -.07), (high - .2, -.09))
        marine.pod(m, "steel", [ring(*one) for one in rim], seg, lids=False, tint=band)
        _, a, b, mid, _ = ring(high - .2, -.06)
        marine.slab(m, "steel", rounded(2 * a, 2 * b, .3, 2, 0, mid), high - .15, .02, 0., under=False, tint="#1a1b1c")
        for k in range(pipes):
            r = (.2, .2, .11, .14)[k % 4] * wide / 2.2
            with m.at((-.24, .24, -.2, .22)[k % 4] * wide, mid + (-.12, -.12, .22, .2)[k % 4] * long, high - .2, tip=8 * (k < 2)):
                lathe(m, "rust", [(r, 0), (r, .75 - .1 * k), (r * .8, .75 - .1 * k), (r * .8, .3), (0, .3)], seg=7 if plain else 10, tint="#4b4039")
        for s in (-1, 1):
            with m.facing((s * (wide / 2 + .004), 0, 0), (0, s, 0), (-s, 0, -.03)):
                _flank(m, s, long, head, rake, tint, badge, age, plain)
        if not plain:
            _rungs(m, [(0, -long / 2 - .1, .1), (0, -long / 2 - .1 - (rake - .025) * high, high + .5)], tint)


def _flank(m, s, long, head, rake, tint, badge, age, plain):
    """One side of a funnel in its own frame, x running aft to port and forward to starboard: louvres, streaks from the band, the badge."""
    at = lambda up: -s * rake * up
    wear.band(m, "streaks", at(head) - long * .33, at(head) + long * .33, head - .02, head * .4, age, y=-.012)
    if not plain:
        louvres(m, at(.5) - long * .22, .25, at(.5) + long * .22, .8, -.1, tint)
    if badge:
        with m.at(at(head * .66), -.006, head * .66):
            badge(m)


def _rungs(m, line, tint, wide=.36):
    """A ladder up a steel wall: two sides and their rungs."""
    a, b = np.asarray(line, float)
    k, half = np.arange(.15, 1, .3 / np.linalg.norm(b - a))[:, None], np.array([wide / 2, 0, 0])
    sticks(m, "steel", [a - half, a + half], [b - half, b + half], .022, tint, ends="b"), sticks(m, "steel", a + (b - a) * k - half, a + (b - a) * k + half, .013, tint)


# boats --------------------------------------------------------------------------------------------------------

def lifeboat(m, x=0., y=0., z=0., turn=0., side=1, long=6.5, tint="#d8602a", hull=None, davits=True, plain=False):
    """A closed lifeboat, her keel at z and her bow to +y, in the arms of two davits that will swing her out over the sea at side (1 for +x, -1 for -x). 6.5 m takes thirty people
    off a ship of 60 metres, 8.5 m seventy. The davits stand on a deck .55 below her keel. 1,300 triangles, 750 without davits; plain 690 and 430."""
    half, high = long * .165, long * .175
    skin = _skin(long, half, high, 9 if plain else 13)
    with m.at(x, y, z, turn=turn):
        _moulded(m, skin, hull or tint, tint, plain)
        _ports(m, skin, tint), _cox(m, long, high, tint, plain)
        for y in (-.34 * long, .34 * long) if davits else ():
            _davit(m, y, side, half, 2 * high, max(np.interp(y, skin[row, :, 1], skin[row, :, 2]) for row in (1, 2)), plain)


def _skin(long, half, high, cols):
    """A closed boat's skin as 17 rows, which run round her from the keel over starboard and the top to port and back, by cols from stern to stem, closer together at the ends."""
    v, a = np.sin(np.linspace(-math.pi / 2, math.pi / 2, cols))[None], np.radians(np.linspace(-90, 270, 17))[:, None]
    full, c, s = np.sqrt(np.clip(1 - np.abs(v) ** 3.2, .0005, 1)), np.cos(a), np.sin(a)
    wide, tall = np.sign(c) * np.abs(c) ** .75, np.sign(s) * np.abs(s) ** .85
    return np.stack([half * full * wide, np.broadcast_to(long / 2 * v, (17, cols)), high + high * (.2 + .8 * full) * tall + .12 * v * v], -1)


def _moulded(m, skin, hull, tint, plain):
    """Her hull and her cover, each with its half of the plates at her ends, and the strake where they meet."""
    n, fan = net_normals(skin), np.array([(0, k, k + 1) for k in range(1, 8)])
    for paint, rows in ((hull, np.arange(-4, 5) % 16), (tint, np.arange(4, 13))):
        m.grid("gelcoat", skin[rows], n[rows], tint=paint)
        m.put("gelcoat", skin[rows, 0], fan, tint=paint), m.put("gelcoat", skin[rows, -1], fan[:, ::-1], tint=paint)
    for row in (4, 12):
        tube(m, "gelcoat", skin[row], .05, 3 if plain else 5, tint="white")


def _ports(m, skin, tint):
    """Small dark windows in the plates of her cover, and amidships the door on each side."""
    for row in (5, 10):
        for col in range(skin.shape[1] // 4, skin.shape[1] - 1 - skin.shape[1] // 4):
            a, b, c, d = skin[row, col], skin[row, col + 1], skin[row + 1, col + 1], skin[row + 1, col]
            at = lambda u, w: a * (1 - u) * (1 - w) + b * u * (1 - w) + c * u * w + d * (1 - u) * w
            out, middle = unit(np.cross(c - a, d - b)), col == skin.shape[1] // 2
            shape = [(.1, .04), (.9, .04), (.9, .96), (.1, .96)] if middle else [(.2, .25), (.8, .25), (.8, .8), (.2, .8)]
            m.quads("gloss", [[at(*p) + out * .004 for p in shape]], tint="#7d3a1e" if middle else GLASS)
            if middle:
                m.quads("gelcoat", [[at(*p) + out * .008 for p in ((.16, .1), (.84, .1), (.84, .9), (.16, .9))]], tint=tint)


def _cox(m, long, high, tint, plain):
    """The turret from which she is steered, glass on four sides, and her rudder."""
    y0, y1, z0 = -long * .34, -long * .17, 2 * high - .18
    box(m, "gelcoat", (-.44, y0, z0), (.44, y1, z0 + .62), 0 if plain else .08, hide="b", tint=tint)
    lo, hi, d = z0 + .3, z0 + .52, .004
    m.quads("gloss", [[(-.34, y0 - d, lo), (.34, y0 - d, lo), (.34, y0 - d, hi), (-.34, y0 - d, hi)], [(.34, y1 + d, lo), (-.34, y1 + d, lo), (-.34, y1 + d, hi), (.34, y1 + d, hi)],
                      [(.44 + d, y0 + .1, lo), (.44 + d, y1 - .1, lo), (.44 + d, y1 - .1, hi), (.44 + d, y0 + .1, hi)],
                      [(-.44 - d, y1 - .1, lo), (-.44 - d, y0 + .1, lo), (-.44 - d, y0 + .1, hi), (-.44 - d, y1 - .1, hi)]], tint=GLASS)
    box(m, "gelcoat", (-.03, -long / 2 - .18, high * .35), (.03, -long / 2 + .2, high * .95), 0, tint="charcoal")


def _davit(m, y, side, half, tall, skin, plain):
    """One of the two arms she hangs from, its fall with the hook's block, the cradle she sits in, and on its foot the drum for the fall. skin: how high her side is over the pads."""
    inner, outer = -side * (half + .42), side * half * .8
    q = np.array([(inner, y, -.55), (inner, y, tall + .55), (-side * .5, y, tall + .95), (side * .2, y, tall + .8)])
    sticks(m, "steel", q[:-1], q[1:], .13, "white", 4, "ab"), sticks(m, "steel", [(side * .08, y, tall + .8)], [(side * .08, y, tall - .2)], .035, "charcoal", 4)
    for knee in q[1:3]:
        box(m, "steel", knee - .105, knee + .105, 0, tint="white")
    box(m, "steel", (-.1 + side * .08, y - .12, tall + .2), (.1 + side * .08, y + .12, tall + .5), 0 if plain else .03, tint="#d9a521")
    box(m, "steel", (min(inner, outer), y - .07, -.42), (max(inner, outer), y + .07, -.28), 0, tint="white")
    box(m, "steel", (outer - .06, y - .06, -.55), (outer + .06, y + .06, -.35), 0, hide="b", tint="white")
    blocks(m, "rubber", [(s * half * .5, y, -.3) for s in (-1, 1)], (.34, .2, skin + .32), "#1c1f20")
    if not plain:
        blocks(m, "steel", [(inner, y, -.55)], (.42, .42, .05), "white")
        with m.at(inner - side * .16, y, .5, lean=90):
            lathe(m, "steel", [(0, -.12), (.14, -.12), (.14, -.09), (.09, -.08), (.09, .08), (.14, .09), (.14, .12), (0, .12)], seg=9, tint="#d9a521")

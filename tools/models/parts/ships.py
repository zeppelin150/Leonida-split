"""Deck gear for ships of 40 to 250 metres: rails along a curved edge, hatch covers, a windlass, bitts and leads for the ropes, ventilators, a breakwater, ports in her side.

Boats up to 40 metres take theirs from marine.py and marine_more.py. A ship, too, has her mooring winches from there (marine_more.winch with wide=3.4, r=.5), her rafts
(marine_more.raft), and her anchors, draught marks and name from hulls_more.py. Everything stands with its foot at z on the deck and looks to the bow, +y. Her house with the
bridge, the funnel, the mast and the boats is in ships_house.py.
"""
import math

import numpy as np

from shop.mesh import cross, unit
from shop.outline import oblong
from shop.solids import box, lathe, plate, tube

from . import marine, marine_more, wear
from .dice import aside, spend

HEMP, GREEN = "#c9b98e", "#5f7a5c"


# thin bars ----------------------------------------------------------------------------------------------------

def sticks(m, stuff, a, b, r=.025, tint="white", sides=3, ends="", **look):
    """Thin straight bars by the hundred, from every a to every b: 2 triangles a side, and a few for each end that ends names (a, b). Four-sided ones have hard edges."""
    a, b = (np.reshape(np.asarray(v, float), (-1, 3)) for v in (a, b))
    if not len(a):
        return
    way = unit(b - a)
    side = unit(cross(way, np.where(np.abs(way[:, 2:]) > .9, (1., 0, 0), (0., 0, 1))))
    turn, after = np.radians((45 if sides == 4 else 90) + np.arange(sides) * 360 / sides), np.roll(np.arange(sides), -1)
    n = np.cos(turn)[None, :, None] * side[:, None] + np.sin(turn)[None, :, None] * cross(way, side)[:, None]
    low, high, round_ = a[:, None] + n * r, b[:, None] + n * r, np.stack([n, n[:, after], n[:, after], n], 2).reshape(-1, 4, 3)
    m.quads(stuff, np.stack([low, low[:, after], high[:, after], high], 2).reshape(-1, 4, 3), n=None if sides == 4 else round_, tint=tint, **look)
    fan = np.array([(0, k, k + 1) for k in range(1, sides - 1)])
    for name, ring, out, t in (("a", low, -way, fan[:, ::-1]), ("b", high, way, fan)):
        if name in ends:
            m.put(stuff, ring.reshape(-1, 3), (np.arange(len(a))[:, None, None] * sides + t).reshape(-1, 3), np.repeat(out, sides, 0), tint=tint, **look)


def _along(m, stuff, q, r, tint, closed):
    """One bar along a path, its two ends shut."""
    last = len(q) - 2
    ends = ["" if closed else "a" * (k == 0) + "b" * (k == last) for k in range(last + 1)]
    for kind in sorted(set(ends)):
        pick = [k for k, e in enumerate(ends) if e == kind]
        sticks(m, stuff, q[:-1][pick], q[1:][pick], r, tint, ends=kind)


def rail(m, path, high=1.05, every=1.6, rows=3, tint="white", r=.026, closed=False, stuff="steel", plain=False):
    """A ship's rail along points on a deck, as many of them as the curve needs: stanchions, a hand rail, bars under it. 7 triangles a stanchion and 18 for each leg of the path;
    plain has one bar and half the stanchions. closed runs on to where it began."""
    q = np.asarray(path, float)
    q = np.concatenate([q, q[:1]]) if closed else q
    way, far = unit(np.diff(q, axis=0)), np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    bends = far[1:-1][(way[1:] * way[:-1]).sum(1) < .94]                                  # a stanchion in every corner, the others evenly between
    rows, every, marks = 2 if plain else rows, every * (2 if plain else 1), np.r_[0, bends, far[-1]]
    at = np.unique(np.concatenate([np.linspace(a, b, max(1, round((b - a) / every)) + 1) for a, b in zip(marks, marks[1:])]))
    foot = np.stack([np.interp(at[:-1] if closed else at, far, q[:, k]) for k in range(3)], -1)
    sticks(m, stuff, foot, foot + (0, 0, high), r, tint, ends="b")
    for k in range(rows):
        _along(m, stuff, q + (0, 0, high * (1 - k / rows)), r * (1.25 if k == 0 else .75), tint, closed)


def deck_rail(m, h, y0, y1, sides="ps", inset=.14, gaps=(), deck=False, **how):
    """rail() along the edge of a hull's deck from y0 to y1, following her own curve; h is what hulls.hull gives back. gaps=((from y, to y, "p" or "s"), ...) leave room for a
    gangway or a boat. It stands on top of her kerb or bulwark, or on her deck inside it with deck=True. how: what rail() takes. Right round her bow or her stern:
    rail(m, hulls.loop(h, inset=.14), closed=True)."""
    for side in sides:
        cuts = [y0, *sorted(v for a, b, s in gaps if s == side for v in (a, b)), y1]
        for a, b in zip(cuts[::2], cuts[1::2]):
            rail(m, _edge(h, a, b, inset, deck) * (1 if side == "s" else -1, 1, 1), **how)


def _edge(h, a, b, inset, deck):
    """Points along her starboard rail from a to b, one wherever her plates have a corner."""
    top = h.net[-1]
    ys = np.r_[a, top[(top[:, 1] > a + .3) & (top[:, 1] < b - .3), 1], b]
    x, z = np.transpose([h.rail(y) for y in ys])
    x = np.maximum(x - inset, .03)
    return np.stack([x, ys, [h.deck(v, u) for u, v in zip(x, ys)] if deck else z], -1)


def blocks(m, stuff, at, size, tint="white"):
    """Many small blocks of one size at once, each standing on its point, without bevels: cleats, pads, hinges. 10 triangles each, no undersides."""
    at, (a, b, c) = np.reshape(np.asarray(at, float), (-1, 1, 3)), np.multiply(size, (.5, .5, 1))
    p = np.array([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, c), (a, -b, c), (a, b, c), (-a, b, c)])
    m.quads(stuff, np.concatenate([at + p[list(k)] for k in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))]), tint=tint)


# hatches ------------------------------------------------------------------------------------------------------

def hatch(m, x=0., y=0., z=0., turn=0., wide=8., long=11., high=1.1, lids=3, tint=GREEN, cover=None, rust=.5, plain=False):
    """A cargo hatch, shut: a coaming with its brackets, and steel covers that fold up, one behind the other along y, with cleats, wheels, hinges and the rams that lift them.
    For ships of 50 to 200 metres: coasters have one or two of 8 by 20, a bulk carrier seven of 18 by 20. 1,100 triangles with three lids, plain 90."""
    cover, top = cover or tint, high + .36
    with m.at(x, y, z, turn=turn):
        q = oblong(wide, long)
        for a, b in zip(q, np.roll(q, -1, 0)):
            with m.along(a, b):
                _coaming(m, float(np.linalg.norm(b - a)), high, tint, rust, plain)
        m.quads("rubber", [np.insert(q, 2, high, 1)], tint="#1b1e1c")                     # what shows between the covers
        edges = np.linspace(-long / 2 - .1, long / 2 + .1, lids + 1)
        for a, b in zip(edges, edges[1:]):
            box(m, "steel", (-wide / 2 - .1, a + .02, high - .04), (wide / 2 + .1, b - .02, top), 0 if plain else .03, 6., tint=cover)
        if not plain:
            marine.trim(m, "steel", [(0, -.24), (.16, -.24), (.16, -.17), (0, -.17)], np.insert(q, 2, high, 1), closed=True, tint=tint)
            _hatch_gear(m, wide, long, high, edges, tint, cover)
        for e in edges.repeat(2):                                                         # rust where water stands: along the joints, and a few puddles of it
            v = np.clip(e + m.rnd(-1., 1.), -long / 2 + .7, long / 2 - .7)
            m.pick("ab")                                                                  # it used to choose between two kinds: what a model draws after it stays as it was
            wear.stain(m, "blot", m.rnd(-.4, .4) * wide, v, m.rnd(.8, 2.4), m.rnd(.6, 1.3), rust, top, flat=True)


def _coaming(m, long, high, tint, rust, plain):
    """One side of a hatch's coaming, in its wall's frame."""
    m.quads("steel", [[(0, 0, 0), (long, 0, 0), (long, 0, high), (0, 0, high)]], tint=tint)
    wear.band(m, "streaks", .02, long - .02, high - .04, high * .8, rust)
    if plain:
        return
    _brackets(m, np.linspace(.5, long - .5, max(2, round(long / 1.4))), (0, -.3), (0, -.07), high - .2, tint)


def _hatch_gear(m, wide, long, high, edges, tint, cover):
    """Cleats along both sides, hinges over every other joint, a wheel at each corner of a lid, lifting pads, and the two rams at the after end."""
    far, top, ends = wide / 2 + .1, high + .36, np.r_[edges[:-1] + .35, edges[1:] - .35]
    mirrored = lambda x, ys, z: [(s * x, v, z) for s in (-1, 1) for v in ys]
    blocks(m, "steel", mirrored(far + .035, np.arange(-long / 2 + .6, long / 2 - .3, 1.3), high - .14), (.07, .1, .26), "#8a8d86")
    blocks(m, "steel", mirrored(wide * .18, edges[1:-1:2], top - .01) + mirrored(wide * .42, edges[1:-1:2], top - .01), (.3, .34, .09), tint)
    blocks(m, "steel", mirrored(far - .35, ends, top - .01), (.26, .2, .05), cover)
    for x, y, z in mirrored(far - .01, ends, high + .05):
        with m.at(x, y, z, lean=90 if x > 0 else -90):
            lathe(m, "steel", [(.13, 0), (.13, .09), (0, .1)], seg=7, tint="#6d6f69")
    foot, head = (np.array(mirrored(far + .22, [v], z)) for v, z in ((-long / 2 - .25, .32), (-long / 2 + 1.5, high + .1)))
    joint = foot + (head - foot) * .6
    sticks(m, "steel", foot, joint, .075, tint, 6, "ab"), sticks(m, "chrome", joint - (head - foot) * .02, head, .04, "silver", 5, "b")
    blocks(m, "steel", foot * (1, 1, 0), (.2, .26, .42), tint), blocks(m, "steel", mirrored(far + .13, [head[0, 1]], high), (.26, .18, .2), tint)


# ropes and chains ----------------------------------------------------------------------------------------------

def bitts(m, x=0., y=0., z=0., turn=0., r=.19, high=.72, tint="charcoal", rope=HEMP, turns=3, lead=None, plain=False):
    """Mooring bitts: two posts on one bed, for ships of 50 metres; r=.25 suits one of 200, and marine_more.bitts are a boat's. A rope is belayed round them in figures of eight,
    unless rope=None; lead is the place, from their own middle, that it comes from: a winch, a lead in the ship's side. 740 triangles, 260 bare; plain 180 and 100."""
    d, seg = r * 2.4, 8 if plain else 12
    with m.at(x, y, z, turn=turn):
        box(m, "steel", (-d - r * 1.8, -r * 1.8, 0), (d + r * 1.8, r * 1.8, .06), 0 if plain else .012, hide="b", tint=tint)
        for s in (-1, 1):
            rim = [(r, high * .9), (r * 1.22, high * .92), (r * 1.22, high * .985), (r * 1.1, high)]
            lathe(m, "steel", [(r, .05), *(rim[2:] if plain else rim), (0, high + .008)], s * d, 0, 0, seg, tint=tint)
        if rope and plain:
            for s in (-1, 1):
                lathe(m, "rope", [(r, .13), (r + .05, .17), (r + .05, .15 + .08 * turns), (r, .19 + .08 * turns)], s * d, 0, 0, 7, limit=80, tint=rope)
        elif rope:
            tube(m, "rope", _eights(r + .028, d, turns, lead), .028, 5, tint=rope)


def _eights(r, d, turns, lead):
    """The way of a rope round two posts in figures of eight: in from lead, or up from the deck, and at the end down to the deck again."""
    beta, rise, side = math.acos(min(r / d, .95)), .038, 1
    around = lambda a: np.column_stack([d + r * np.cos(a), r * np.sin(a)])
    right = around(np.linspace(beta - math.pi, math.pi - beta, 7))                          # leaving the post where the straight piece to the other begins
    q = [np.column_stack([part, .15 + rise * (2 * k + half + np.linspace(0, .6, 7))]) for k in range(turns) for half, part in enumerate((right, right * (-1, 1)))]
    start = [(d * .6, -r * 3.2, .03), (d * .1, -r * 2.2, .05)]
    if lead is not None:                                                                    # straight to the side of the nearer post, and on round it
        side = 1 if lead[0] >= 0 else -1
        x, y, full = lead[0] * side - d, lead[1], 2 * math.pi
        first = math.atan2(y, x) + math.acos(min(r / math.hypot(x, y), 1.))
        a = np.arange(first, math.pi - beta + full * math.ceil((first - math.pi + beta) / full) + .2, .55)
        start, q[0] = [(lead[0] * side, *lead[1:])], np.column_stack([around(a), .15 + rise * np.linspace(0, .6, len(a))])
    end = q[-1][-1] + [(.06, -.09, .02), (.1, -r * 1.6, -.1), (.12, -r * 2.1, .03 - q[-1][-1, 2]), (-.25, -r * 2.9, .03 - q[-1][-1, 2])]
    return np.concatenate([start, *q, end]) * (side, 1, 1)


def roller(m, x=0., y=0., z=0., turn=0., wide=.9, tint="charcoal", plain=False):
    """A roller lead at the ship's edge, through which a mooring rope runs out along y: two waisted rollers on pins over a bed, a guard over them. 250 triangles, plain 130."""
    with m.at(x, y, z, turn=turn):
        box(m, "steel", (-wide * .78, -.2, 0), (wide * .78, .2, .1), 0 if plain else .01, hide="b", tint=tint)
        for s in (-1, 1):
            lathe(m, "steel", [(.15, .1), (.11, .3), (.15, .52), (.055, .54), (.055, .59)], s * wide * .42, 0, 0, 6 if plain else 9, tint="#8f918b")
        sticks(m, "steel", [(-wide * .74, 0, .1), (wide * .74, 0, .1)], [(-wide * .74, 0, .66), (wide * .74, 0, .66)], .05, tint, 4)
        box(m, "steel", (-wide * .78, -.07, .58), (wide * .78, .07, .67), 0 if plain else .01, tint=tint)


def windlass(m, x=0., y=0., z=0., turn=0., size=1., chain=2.6, tint=GREEN, rope=HEMP, plain=False):
    """An anchor's windlass: on one shaft the wheel for the chain with its brake, a drum of rope and a warping head, then the gear case and the motor; the chain runs forward over
    a stopper to its pipe in the deck, chain metres ahead. size 1 is for ships of 60 to 100 metres, 1.6 for 200; two stand side by side, one of them with mirror in m.at.
    2,200 triangles, 800 of them the chain; plain 630."""
    with m.at(x, y, z, turn=turn, size=size):
        seg, up = 8 if plain else 18, .8
        box(m, "steel", (-1.3, -.6, 0), (1.15, .6, .1), 0 if plain else .015, 3., "b", tint=tint)
        with m.at(0, 0, up, lean=90):
            lathe(m, "steel", [(0, -1.8), (.2, -1.8), (.2, -1.72), (.13, -1.64), (.13, -1.5), (.2, -1.4), (.2, -1.34), (.07, -1.33), (.07, -1.2)], seg=seg, tint="#9a9c95")
            for disc in ([(.1, -1.14), (.48, -1.14), (.48, -1.09), (.3, -1.08)], [(.3, -.45), (.48, -.44), (.48, -.39), (.1, -.38)]):
                lathe(m, "steel", disc, seg=seg, tint=tint)
            lathe(m, "rope", [(.33, -1.09), (.35, -.76), (.33, -.43)], seg=seg, limit=80, tint=rope)
            lathe(m, "steel", [(.1, -.2), (.5, -.2), (.5, -.13), (.3, -.05), (.3, .14), (.5, .22), (.5, .29), (.46, .3), (.46, .44), (.1, .45)], seg=seg, tint=tint)
        sticks(m, "steel", [(-1.2, 0, up)], [(.6, 0, up)], .105, "#9a9c95", 6)
        for s in (-1.16, -.3, .5):
            with m.at(s, 0, 0, turn=90):
                plate(m, "steel", [(-.42, .1), (.42, .1), (.15, up + .17), (-.15, up + .17)], .07, tint=tint)
        box(m, "steel", (.58, -.42, .1), (1.08, .46, up + .34), 0 if plain else .05, hide="b", tint=tint)
        with m.at(.83, -.4, .52, tip=90):
            lathe(m, "steel", [(.23, -.1), (.23, .62), (.19, .68), (0, .68)], seg=seg, tint="#55605c")
        _chained(m, .05, up, chain, tint, plain)


def _chained(m, x, up, chain, tint, plain):
    """A windlass's chain from the top of its wheel to the pipe, the stopper half way, and the wheel that works the brake."""
    start, mid, end = np.array([x, .05, up + .36]), np.array([x, chain * .56, .5]), np.array([x, chain, .2])
    if plain:
        sticks(m, "rust", [start, mid], [mid, end], .07, "#7c5a48", 4, "ab")
    else:
        with aside(m):
            marine_more.chain(m, [(x, -.4, .1), (x, -.4, up), start - (0, .3, .08), start, mid, end - (0, .02, .1)], .24)
        spend(m, marine_more.chain, [start - (0, .25, .05), start, mid, end - (0, .02, .1)], .24)          # it used to begin behind the wheel
        with m.at(x + .28, -.82, .98, tip=70):
            lathe(m, "steel", [(.2, 0), (.185, .012), (.17, 0), (.185, -.012), (.2, 0)], seg=14, limit=100, tint="red")
            sticks(m, "steel", [(-.18, 0, 0), (0, -.18, 0)], [(.18, 0, 0), (0, .18, 0)], .012, "red", 3, "ab")
            sticks(m, "steel", [(0, 0, -.55)], [(0, 0, .04)], .022, "#9a9c95", 5, "b")
    blocks(m, "steel", [(x - .2, mid[1], 0), (x + .2, mid[1], 0)], (.1, .4, .62), tint)
    sticks(m, "steel", [(x - .262, mid[1], .58)], [(x + .262, mid[1], .58)], .035, "#9a9c95", 4 if plain else 6, "ab")
    lathe(m, "steel", [(.36, 0), (.36, .2), (.3, .26), (.22, .22), (.2, .03), (0, .03)], x, end[1], 0, 8 if plain else 14, tint=tint)


# on deck ------------------------------------------------------------------------------------------------------

def vent(m, x=0., y=0., z=0., turn=0., kind="mushroom", r=.2, high=1., tint="white", inside="#a8402c", plain=False):
    """A ventilator; r is its pipe's radius. Kinds: mushroom (a lid over the pipe, 180 triangles, plain 60), goose (a bent pipe that looks down to +y, 350, plain 130), cowl (the
    old trumpet, its red mouth to +y, 380, plain 150: on anything built before 1970)."""
    seg = 7 if plain else 14
    with m.at(x, y, z, turn=turn):
        if kind == "mushroom":
            lid = [(r, high * .82), (r * 1.7, high * .8), (r * 1.7, high * .86), (r * 1.1, high * .96), (0, high)]
            lathe(m, "steel", [(r, 0), *lid] if plain else [(r * 1.25, 0), (r * 1.25, .05), (r, .06), *lid], seg=seg, tint=tint)
        else:
            (_goose if kind == "goose" else _cowl)(m, r, high, seg, tint, inside)


def _goose(m, r, high, seg, tint, inside):
    b, a = r * 1.7, np.linspace(math.pi, 0, 4 if seg < 9 else 7)
    bend = np.column_stack([0 * a, b + b * np.cos(a), high - b + b * np.sin(a)])
    tube(m, "steel", np.concatenate([[(0, 0, 0)], bend, [(0, 2 * b, high - b - r * .6)]]), r, seg, "none", tint=tint)
    low = high - b - r * 1.6
    lathe(m, "steel", [(r * 1.2, low), (r * 1.35, low), (r * 1.35, low + r * .8), (r, low + r * 1.1)], 0, 2 * b, 0, seg, tint=tint)
    lathe(m, "steel", [(r * 1.2, low + r * .4), (r * 1.2, low)], 0, 2 * b, 0, seg, tint=tint)
    lathe(m, "rubber", [(0, low + r * .35), (r * 1.22, low + r * .35)], 0, 2 * b, 0, seg, tint="#15181a")


def _cowl(m, r, high, seg, tint, inside):
    """The trumpet: rings along a bend, wider and wider, and the red lining as deep as one can look."""
    a, n = np.linspace(0, 2 * math.pi, seg + 1), 4 if seg < 9 else 7
    bend, b = np.linspace(0, math.radians(88), n), r * 1.5
    rows = np.array([(0, 0, 0, r), *zip(b - b * np.cos(bend), high - 2.2 * r - b + b * np.sin(bend), bend, r * np.linspace(1, 1.35, n) ** 1.6)])
    y, z, t, _ = rows[-1]
    rows = np.concatenate([rows, [(y + r * .5, z + r * .03, t, r * 1.95), (y + r * .9, z + r * .05, t, r * 2.25)]])

    def rings(rows, less=0.):
        y, z, t, w = np.transpose(rows)[:, :, None]
        return np.stack([(w - less) * np.cos(a), y + (w - less) * np.sin(a) * np.cos(t), z - (w - less) * np.sin(a) * np.sin(t)], -1)
    skin, lining = rings(rows), rings([(y - .4 * r, z, t, 1.25 * r), (y, z, t, 1.42 * r), *rows[-2:]], .012)              # narrower than the bend, which would cut through it
    m.grid("steel", skin, tint=tint), m.grid("steel", lining[:, ::-1], tint=inside), m.grid("steel", np.stack([skin[-1], lining[-1]]), tint=tint)
    m.put("rubber", lining[0, :-1], [(0, k, k + 1) for k in range(1, seg)][:seg - 2], tint="#15181a")


def breakwater(m, x=0., y=0., z=0., turn=0., wide=10., high=1.6, sweep=1.8, tint="white", age=.6, plain=False):
    """A plate wall across the foredeck, its point forward and its ends swept back by sweep, that throws green seas overboard; brackets hold it from behind. For ships of 60
    metres and more. 160 triangles for ten metres, plain 60."""
    with m.at(x, y, z, turn=turn):
        line = [(wide / 2, -sweep), (0, 0), (-wide / 2, -sweep)]
        for a, b in zip(line, line[1:]):
            long = float(np.hypot(*np.subtract(b, a)))
            with m.along(a, b):
                box(m, "steel", (0, 0, 0), (long, .05, high), 0, 3., "b", tint=tint)
                box(m, "steel", (-.02, -.07, high - .02), (long + .02, .12, high + .05), 0 if plain else .015, 6., tint=tint)
                wear.band(m, "streaks", .05, long - .05, high - .04, high * .7, age)
                if not plain:
                    _brackets(m, np.linspace(.5, long - .4, max(2, round(long / 1.6))), (.05, 1.), (.05, .11), high - .015, tint)


def _brackets(m, xs, foot, head, high, tint, t=.018):
    """Upright plates across a wall, in its frame, at each of xs: how far they reach at the foot and at the head, as (from, to). 6 triangles each."""
    at = lambda x, *q: np.stack([np.stack([x, np.full(len(x), b), np.full(len(x), c)], -1) for b, c in q], 1)
    shape = (foot[0], 0), (foot[1], 0), (head[1], high), (head[0], high)
    shape = shape if foot[1] < foot[0] else shape[::-1]
    left, right = at(xs - t, *shape), at(xs + t, *shape[::-1])
    out = [k for k, (y, _) in enumerate(shape) if y in (foot[1], head[1])]
    edge = np.stack([left[:, out[0]], right[:, 3 - out[0]], right[:, 3 - out[1]], left[:, out[1]]], 1)
    m.quads("steel", np.concatenate([left, right, edge]), tint=tint)


def ports(m, h, ys, drop=1.3, r=.19, sides="ps", rim="silver", rust=.5, plain=False):
    """Round ports along her side, one at each of ys, their middles drop metres under her rail and flat on her plates; h is what hulls.hull gives back. 190 triangles each,
    plain 30. For a square window on a house: ships_house.window."""
    for side in sides:
        left = side == "p"
        for y in ys:
            up = h.rail(y)[1] - drop
            with h.on(m, y, up, left):
                _port(m, r, rim) if plain else marine.porthole(m, 0, 0, r, rim, "steel" if rim == "white" else None)
            if m.chance(rust):
                with h.sheet(m, left) as s:
                    wear.stain(s, "rustrun", -y if left else y, up - r * 1.05, r * m.rnd(1., 1.7), m.rnd(.4, 1.1), .7)


def _port(m, r, rim):
    with m.at(tip=90):
        lathe(m, "steel", [(r * 1.18, .002), (r * 1.1, .02), (r * .88, .02)], seg=7, limit=80, tint=rim), lathe(m, "gloss", [(r * .9, .016), (0, .016)], seg=7, tint="#18222a")

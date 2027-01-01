"""Walls of the villas over the lagoon, the glass towards the sea and the room one sees through it: a made bed, lamps, a rug, curtains.

Walls stand on the deck at 1.6 and are drawn from left to right as seen from outside, like those in parts/walls.py. Real glass is only on the sea side; other
windows have a picture of a room behind them, which the walkthrough lights at night.
"""
import math

import numpy as np

from parts import cloth, furniture, rooms, walls
from parts.signs_more import notice
from parts.wear import free
from shop.outline import clip
from shop.solids import beam, box, floor, lathe, panel, post, rod, tube

from .lagoon_deck import BACK, DECK, HALF

CLEAR = dict(tint=(.55, .68, .68), fade=.17)               # clean window glass
WOOD = "#c08a5a"                                           # oiled hardwood


def holes_of(things):
    """Openings for windows and doors given as (along, up from the deck, unit)."""
    return [u.hole(x, DECK + up) for x, up, u in things]


def fit(m, things):
    """Draws the windows and doors of a wall in its frame, a hair in front and lower, so that no face lies in the plane of a board's end."""
    for x, up, u in things:
        with m.at(x, -.003, DECK + up - .003):
            u.draw(m)


def outline(wide, high, crown=(), low=DECK):
    """A wall from the deck up to high, with the points of its top edge from right to left if that isn't level."""
    return np.array([(0, low), (wide, low), *(crown or ((wide, DECK + high), (0, DECK + high)))], float)


# woven walls ---------------------------------------------------------------------------------------------------------

def woven(m, a, b, things=(), high=2.75, crown=(), cane="#efe2c4", wood=WOOD, boards="teal", dado=.78, gap=1.2, age=.4, into=0.):
    """Split bamboo matting between dark timbers, over a breast of painted boards. into: how far the matting goes on up into a thatch. 300 triangles for three
    metres without its windows."""
    wide, holes = math.dist(a, b), holes_of(things)
    shape, look = outline(wide, high, crown), dict(up=(0, -1, 0), hide="b", tint=wood, vary=.06)
    whole = shape + np.array([(0, 0)] * 2 + [(0, into)] * (len(shape) - 2))
    above = clip(np.array([(0, DECK + dado), (wide, DECK + dado), (wide, 99), (0, 99)]), whole)
    with m.along(a, b):
        panel(m, "wicker", above, holes, .012, .9, tint=cane)
        panel(m, "dark", whole, holes, .03, 9, tint="charcoal")
        walls.planks(m, walls.slab(wide, dado, DECK), holes, tint=boards, wide=.15, age=age, cut=1.2)
        for z, t in ((DECK + .075, .14), (DECK + dado, .09), (float(min(shape[2][1], shape[-1][1])) - .12, .12)):
            for p, q in free(0, wide, [(h[0], h[2]) for h in holes if h[1] < z < h[3]]):
                beam(m, "varnish", (p, -.02, z), (q, -.02, z), t, .065, bevel=.006, end="none", **look)
        for x in _studs(wide, gap, holes):
            top = np.interp(x, *np.array(shape[2:])[::-1].T)
            beam(m, "varnish", (x, -.012, DECK + dado + .04), (x, -.012, top), .07, .05, bevel=.005, end="none", **look)
        fit(m, things)


def _studs(wide, gap, holes):
    """Where a wall's uprights stand: even spaces between its ends and its openings."""
    out = []
    for p, q in free(0, wide, [(h[0] - .06, h[2] + .06) for h in holes]):
        n = max(1, round((q - p) / gap))
        out += [x for x in np.linspace(p, q, n + 1) if .12 < x < wide - .12]
    return out


def flap(wood=WOOD, cane="#efe2c4", out=46., stuff="wicker"):
    """For a window's extra: a leaf of matting in a frame, hung from the head and propped open with two sticks. 190 triangles."""
    def draw(m, u):
        w, h = u.w + .1, u.h + .04
        look = dict(tint=wood, vary=.05, bevel=.004)
        with m.at(0, -.05, u.h + .09, tip=-out):
            flat = [(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)]
            panel(m, stuff, flat, y=-.012, cut=1., tint=cane), panel(m, stuff, flat, y=.012, cut=1., flip=True, tint=cane)
            for x in (-w / 2, 0, w / 2):
                beam(m, "varnish", (x, 0, -h), (x, 0, 0), .05, .045, up=(0, -1, 0), **look)
            for z in (-h, 0):
                beam(m, "varnish", (-w / 2 - .03, 0, z), (w / 2 + .03, 0, z), .05, .05, up=(0, -1, 0), **look)
        a = math.radians(out)
        for x in (-w / 2 + .06, w / 2 - .06):
            rod(m, "bare", (x, -.03, .05), (x, -.05 - math.sin(a) * h * .8, u.h + .09 - math.cos(a) * h * .8), .013, 6, tint=wood)
    return draw


def blind(wood=WOOD, cane="#efe2c4", stuff="wicker"):
    """For a window's extra: a mat of split cane on two cords, rolled up as far as somebody felt like it. It keeps close to the wall, for windows by a narrow
    walk. 70 triangles."""
    def draw(m, u):
        w, top, low = u.w / 2 + .1, u.h + .12, u.h * m.rnd(.42, .74)
        box(m, "varnish", (-w - .03, -.1, top - .025), (w + .03, 0, top + .025), bevel=0, hide="f", tint=wood)
        for y, flip in ((-.066, False), (-.0658, True)):
            panel(m, stuff, [(-w, low), (w, low), (w, top), (-w, top)], y=y, cut=9, flip=flip, tint=cane)
        rod(m, stuff, (-w - .02, -.07, low), (w + .02, -.07, low), .052, 8, tint=cane)
        for x in (-w * .62, w * .62):
            for y in (-.126, -.015):
                rod(m, "rope", (x, y, low), (x, y, top - .02), .005, 3, end="none", tint="cream")
    return draw


# boarded walls -------------------------------------------------------------------------------------------------------

def side_of(box_, side):
    """Where a wall of a house (x0, y0, x1, y1) begins and ends, left to right from outside."""
    x0, y0, x1, y1 = box_
    return dict(front=((x1, y1), (x0, y1)), left=((x0, y1), (x0, y0)), back=((x0, y0), (x1, y0)), right=((x1, y0), (x1, y1)))[side]


def boarded(m, a, b, things=(), high=2.75, tint="white", trim="white", lap=False, wide=.17, batten=0., age=.35, ends="both", crown=(), foot=.14, stuff="paint", cut=1.3, spots=0):
    """Painted boards, upright or lapped, between corner posts, over a plinth board, with a dark back so that nobody sees through the joints. ends: which of
    its corners get a board: both, left, right or none. spots: as in walls.siding."""
    long, holes = math.dist(a, b), holes_of(things)
    shape = outline(long, high, crown)
    with m.along(a, b):
        panel(m, "dark", shape, holes, .025, 9, tint="charcoal")
        if lap:
            walls.siding(m, shape, holes, tint, rise=.14, age=age, spots=spots)
        else:
            walls.planks(m, shape, holes, tint=tint, wide=wide, batten=batten, age=age, cut=cut, stuff=stuff, spots=spots)
        if foot:
            _plinth(m, long, holes, foot, trim, ends)
        tops = (crown[-1][1], crown[0][1]) if len(crown) else (DECK + high, DECK + high)
        for x, s, name, top in ((0, 1, "left", tops[0]), (long, -1, "right", tops[1])):
            if ends in ("both", name):
                walls.corner(m, x, DECK, float(top), .13, tint=trim, age=age, side=s)
        fit(m, things)


def _plinth(m, long, holes, foot, trim, ends):
    """The board along the foot of a wall, left out where there are doors. At a corner it runs on to meet the next one."""
    for p, q in free(0, long, [(h[0], h[2]) for h in holes if h[1] < DECK + foot]):
        p, q = p - .04 * (p < .01 and ends in ("both", "left")), q + .04 * (q > long - .01 and ends in ("both", "right"))
        beam(m, "paint", (p, -.02, DECK + foot / 2), (q, -.02, DECK + foot / 2), foot, .045, up=(0, -1, 0), bevel=.005, hide="b", tint=trim)


# glass towards the sea -----------------------------------------------------------------------------------------------

def glazing(m, a, b, low=DECK + .02, high=4.05, leaves=4, slid=None, wood="varnish", tint=WOOD, stile=.075, bars=(), head=.12, clear=None):
    """Tall glass doors in two tracks from a to b. slid: {leaf: by how many widths it has been pushed aside}; bars: heights of glazing bars, as shares of a leaf."""
    wide, slid, look = math.dist(a, b), slid or {}, dict(up=(0, -1, 0), vary=.04, tint=tint)
    with m.along(a, b):
        beam(m, wood, (-.03, .04, high + head / 2), (wide + .03, .04, high + head / 2), head, .15, bevel=.006, **look)          # out to the jambs' far sides
        box(m, wood, (-.03, -.05, low - .03), (wide + .03, .13, low), bevel=.005, hide="b", tint=tint)
        for x in (0, wide):
            beam(m, wood, (x, .05, low), (x, .05, high), .06, .14, bevel=0, end="none", **look)
        step = (wide - .06) / leaves
        for k in range(leaves):
            x, y = .03 + step * (k + slid.get(k, 0)), .015 + .055 * (k % 2)
            _leaf(m, x, x + step, low, high, y, wood, look, stile, bars, clear or CLEAR)


def high_glass(m, a, b, low, top, n=5, wood="steel", tint="charcoal", wide=.05, clear=None, solid=None):
    """Fixed panes over a wall from low up to top(x, y), the underside of a roof that may slope. solid: a stuff nobody sees through, where there is no room."""
    long = math.dist(a, b)
    at = lambda s: (long * s, top(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s))
    look = dict(bevel=0, cut=9, tint=tint)
    with m.along(a, b):
        stops = [at(s) for s in np.linspace(0, 1, n + 1)]
        for (x, z), s in zip(stops, np.linspace(0, 1, n + 1)):
            inset = wide / 2 * (1 - 2 * s)
            beam(m, wood, (x + inset, .03, low), (x + inset, .03, z), wide, .07, up=(0, -1, 0), end="none", **look)
        for (x0, z0), (x1, z1) in zip(stops, stops[1:]):
            q = [(x0, .03, low), (x1, .03, low), (x1, .03, z1), (x0, .03, z0)]
            m.quads(solid or "glass", [q], **(dict(tint="#39444a") if solid else clear or CLEAR))
        beam(m, wood, (0, .03, low), (long, .03, low), wide, .07, up=(0, -1, 0), **look)


def _leaf(m, x0, x1, z0, z1, y, wood, look, stile, bars, clear):
    """One glazed leaf: two stiles, two rails, bars, a sheet of glass."""
    mid, look = y + .02, dict(look, bevel=0)
    for x in (x0 + stile / 2, x1 - stile / 2):
        beam(m, wood, (x, mid, z0), (x, mid, z1), stile, .04, end="none", cut=9, **look)
    for z, t in ((z0 + .07, .14), (z1 - .045, .09)):
        beam(m, wood, (x0 + stile, mid, z), (x1 - stile, mid, z), t, .038, end="none", cut=9, **look)
    for share in bars:
        z = z0 + .14 + (z1 - z0 - .23) * share
        beam(m, wood, (x0 + stile, mid, z), (x1 - stile, mid, z), .03, .03, end="none", cut=9, **look)
    m.quads("glass", [[(x0 + stile, mid, z0 + .14), (x1 - stile, mid, z0 + .14), (x1 - stile, mid, z1 - .09), (x0 + stile, mid, z1 - .09)]], **clear)


# the bedroom ---------------------------------------------------------------------------------------------------------

def chamber(m, x0=-HALF, x1=HALF, y0=BACK, y1=-.35, high=2.75, wall=("smooth", "cream"), head=None, boards="varnish", tint=None, roof=("paint", "white"), sides=True):
    """The inside of the room behind the glass: floor, side walls, the wall behind the bed (head may give it a stuff and a paint of its own) and a ceiling
    if roof names one."""
    z0, z1 = DECK, DECK + high
    floor(m, boards, [(x0 - .05, y0), (x1 + .05, y0), (x1 + .05, y1 + .06), (x0 - .05, y1 + .06)], z0 - .012, cut=1.5, tint=tint)
    back = head or wall
    with m.along((x0, y1), (x1, y1)):
        panel(m, back[0], walls.slab(x1 - x0, high + .03, z0 - .03), cut=1.3, tint=back[1])          # down past the floor: from a boat one sees in at its level
        beam(m, "gloss", (0, -.01, z0 + .07), (x1 - x0, -.01, z0 + .07), .13, .02, up=(0, -1, 0), bevel=0, hide="b", tint="white")
    for a, b in (((x0, y0), (x0, y1)), ((x1, y1), (x1, y0))) if sides else ():
        with m.along(a, b):
            panel(m, wall[0], walls.slab(y1 - y0, high + .03, z0 - .03), cut=1.3, tint=wall[1])
    if roof:
        floor(m, roof[0], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z1, cut=1.8, flip=True, tint=roof[1])


def plain_wall(m, a, b, high, stuff="smooth", tint="cream"):
    """One bare inner wall from a to b, left to right as seen from the room."""
    with m.along(a, b):
        panel(m, stuff, walls.slab(math.dist(a, b), high, DECK), cut=1.3, tint=tint)


def flanks(m, wide, part, stuff="smooth", tint="cream"):
    """The inner side of the boards to the left and right of a glass wall, in that wall's frame. part is how wide each is."""
    for x in (0, wide - part):
        panel(m, stuff, [(x, DECK), (x + part, DECK), (x + part, 4.3), (x, 4.3)], y=.06, cut=2, flip=True, tint=tint)
        m.quads(stuff, [[(x, .058, 4.1), (x + part, .058, 4.1), (x + part, .058, 4.3), (x, .058, 4.3)]], tint=tint)          # its back, where one looks over the boards from below
        m.quads("dark", [[(x, .058, DECK), (x + part, .058, DECK), (x + part, .058, 4.1), (x, .058, 4.1)]], tint="charcoal")          # and in the joint beside the glass


def sleeping(m, x=0., y=-.35, wide=1.7, cover=("plain", "white"), sheets="white", throw=None, lamps="teal", stand=("varnish", WOOD), rug=("kilim", None), pillows=("teal", "coral"), nets=False):
    """A made bed with its head against a wall at y and its foot to the sea, a table with a lamp on either side, a rug before it. 2,300 triangles, with a
    mosquito net on four posts 4,000."""
    with m.at(x, y - 1.08, DECK, turn=180):
        furniture.bed(m, w=wide, cover=cover[0], tint=cover[1], sheets=sheets)
        if throw:
            _throw(m, wide, throw)
        for s, paint in zip((-1, 1), pillows or ()):
            cloth.cushion(m, s * wide * .2, -.42, .56, .42, .42, .14, tint=paint, turn=m.rnd(-9, 9), tip=32)
        for s in (-1, 1):
            _stand(m, s * (wide / 2 + .38), -.84, stand, lamps)
        if nets:
            _four_poster(m, wide + .12, stand)
    if rug:
        furniture.rug(m, x, y - 2.72, DECK, wide + .7, 1.2, what=rug[0], tint=rug[1], fringe=None)


def _throw(m, wide, tint):
    """A folded blanket across the foot of a bed."""
    across = [(-wide / 2 - .045, .24), (-wide / 2 - .04, .45), (-wide / 2, .552), (-wide / 4, .566), (wide / 4, .566), (wide / 2, .552), (wide / 2 + .04, .45), (wide / 2 + .045, .24)]
    cloth.sheet(m, [[(a, y, z) for a, z in across][::-1] for y in (.84, .68, .52, .36)], "plain", tint)


def _stand(m, x, y, wood, lamp):
    """A night table with a lamp that burns, and a book."""
    stuff, tint = wood
    box(m, stuff, (x - .22, y - .2, .1), (x + .22, y + .2, .5), bevel=.01, tint=tint)
    for sx in (-1, 1):
        rod(m, stuff, (x + sx * .17, y + .12, 0), (x + sx * .17, y + .12, .1), .016, 6, tint=tint)
    box(m, "gloss", (x - .19, y + .2, .3), (x + .19, y + .212, .46), bevel=.004, hide="k", tint="cream")
    with m.at(x + .02, y - .02, .5):
        rooms.lamp(m, high=.5, tint=lamp, r=.15, glow="lamp", seg=8)
        rim = [[(r * math.cos(a), r * math.sin(a), z) for a in np.arange(9) * math.pi / 4] for r, z in ((.0993, .499), (.095, .495))]          # the shade is open round its top
        m.quads("lamp", [[rim[0][k], rim[0][k + 1], rim[1][k + 1], rim[1][k]] for k in range(8)], tint="cream")
    box(m, "canvas", (x - .18, y + .02, .5), (x - .04, y + .18, .53), bevel=.004, hide="b", tint=m.pick(("coral", "navy", "mustard", "bone")))


def _four_poster(m, wide, wood, high=2.15):
    """Four posts, a frame and a mosquito net gathered at each of them."""
    stuff, look = wood[0], dict(bevel=0, tint=wood[1])
    for sx in (-1, 1):
        for sy in (-1.05, 1.03):
            post(m, stuff, sx * wide / 2, sy, 0, high, .055, **look)
            with m.at(sx * (wide / 2 - .1), sy * .985, 0, turn=0 if sy > 0 else 180):
                cloth.drape(m, .3, high - .04, .7, tied=.45, side=sx if sy < 0 else -sx, tint="white", cord="white", rows=7, plain=True)
        beam(m, stuff, (sx * wide / 2, -1.05, high), (sx * wide / 2, 1.03, high), .05, .05, **look)
    for sy in (-1.05, 1.03):
        beam(m, stuff, (-wide / 2, sy, high), (wide / 2, sy, high), .05, .05, **look)
    u, v = np.meshgrid(np.linspace(0, 1, 7), np.linspace(1, 0, 6))
    cloth.sheet(m, np.stack([(u - .5) * wide, -1.05 + 2.08 * v, high + .03 - .12 * (np.sin(u * math.pi) * np.abs(np.sin(v * 2 * math.pi)))], -1), "plain", "white")


def framed(m, x, z, w, h, picture="sheer", wood="varnish", y=-.02):
    """A picture on the wall behind a bed, in the wall's frame."""
    notice(m, picture, x, z, w, "frame", wood, y=y)


def hangings(m, spots, high=2.4, tint="white", wide=.55, cloth_=1.3, blow=.0, **look):
    """Curtains drawn back beside the glass: (x, y, turn) each, from a rail at high."""
    for k, (x, y, turn) in enumerate(spots):
        with m.at(x, y, DECK, turn=turn):
            cloth.drape(m, wide, high, cloth_, tint=tint, blow=blow * (k % 2), rows=6, plain=True, **look)


def paper_lamp(m, x, y, z, r=.24, drop=.8, tint="#f4e7c8"):
    """A round lamp of paper or cane on a cord, alight."""
    rod(m, "plastic", (x, y, z + r), (x, y, z + r + drop), .005, 5, end="none", tint="charcoal")
    a = np.linspace(-math.pi / 2, math.pi / 2, 7)
    lathe(m, "lamp", [(r * math.cos(t) + .004, r * .82 * math.sin(t)) for t in a], x, y, z, 12, limit=80)
    for t in a[1:-1:2]:                                                     # hoops, both their edges in the paper
        rib = [((r + out) * math.cos(t + d) + .004, (r + out) * .82 * math.sin(t + d)) for d, out in ((-.035, -.005), (0, .004), (.035, -.005))]
        lathe(m, "varnish", rib, x, y, z, 12, tint="tan")


def trunks(m, spots, top, r=.095, stuff="varnish", tint=WOOD, low=DECK):
    """Round posts at the corners of a house. top may be one height or one for each."""
    tops = np.broadcast_to(top, len(spots))
    for (x, y), z in zip(spots, tops):
        tube(m, stuff, [(x, y, low), (x + m.rnd(-.008, .008), y + m.rnd(-.008, .008), (low + z) / 2), (x, y, z)], np.array([r * 1.04, r, r * .93]), 9, tint=tint, vary=.05)

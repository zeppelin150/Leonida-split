"""What shops, bars, shacks and offices have at street level: shop windows, glass doors, shutters, gates, serving hatches, canopies, counters, stools.

Openings are drawn about the middle of their foot: x along, z up, outside is -y. Opening(3.2, 2.5, display, trim="coral") puts any of them in a list
of openings beside windows and doors. Display windows and glass doors drawn with the same h, transom and trim line up; front puts them together.
"""
import math
from types import SimpleNamespace

import numpy as np

from shop.colour import shade as darker
from shop.solids import beam, box, lathe, panel, rod, sweep, tube

from .doors import field
from .hatches import hatch, padlock  # noqa: F401 (the hatch is one of the openings here, its kitchens are in hatches.py)
from .lamps import glow
from .modern import bars
from .rooms import hat, menu, one_room, pane, pendant, row, seen, shelves, slice_of, stool, tee  # noqa: F401 (stool is for whoever draws a bar)
from .signs_more import notice
from .walls import planks, reveals, slab
from .wear import band, patches, stain
from .windows import Window


class Opening:
    """Anything here as an opening in a wall: a size, which function draws it, and that function's own words."""

    def __init__(self, w, h, what, **how):
        self.w, self.h, self.what, self.how = w, h, what, how

    hole = Window.hole

    def draw(self, m):
        self.what(m, self.w, self.h, **self.how)


# shop windows and glass doors ---------------------------------------------------------------------------------

LINE = .05                                             # how far back from the wall the middle of every frame stands
OLDBRASS = "#8b7a5e"                                    # a rail many shoes have been on


def bar(m, look, a, b, wide, thick=.08, proud=0., **how):
    """One member of a shopfront's frame, from a to b as (x, z)."""
    beam(m, look[0], (a[0], LINE - proud, a[1]), (b[0], LINE - proud, b[1]), wide, thick, up=(0, -1, 0), tint=look[1], **{**dict(bevel=.005, cut=2.5, hide="b", vary=.02), **how})


def display(m, w=3.2, h=2.5, room="shop", trim="teal", riser=.5, base="panel", tint="cream", bays=None, transom=.42, goods=None, metal=False, part=None, glass=None,
            deep=.13, age=.4, lights=True):
    """A shop window: a foot of panels, tiles or brick, plate glass between mullions, a row of small lights above, a wide room behind.

    goods puts a real display half a metre deep behind clear glass: any of tee, hat, and what rooms.row knows: shirts, bottle, jar, carton, cups, book, bread,
    cake, magazine, record, shoes, sunhat, necklace and more. metal makes the frame aluminium. part is the share of a wide room seen from here, as (.0, .4), for a front of several windows; by default a narrow one sees a share to suit it.
    glass says it outright: the room's place, its tone, and the frame it fills. 400 to 700 triangles, with goods 1,500 to 4,000, and then a lamp over them;
    with lights=False it only glows.
    """
    half, wide, look = w / 2, .05 if metal else .07, ("steel" if metal else "gloss", trim)
    n, low = bays or max(1, round(w / 1.6)), riser + .03
    place, tone, whole = glass or (seen(m, room, w, part), m.rnd(.85, 1.), (-half, low, half, h))
    stall(m, w, riser, base, tint, age)
    with m.at(0, -.012, riser, tip=7):
        beam(m, look[0], (-half, 0, 0), (half, 0, 0), .19, .05, bevel=.012, cut=2.5, tint=trim)
    xs = np.linspace(-half + wide / 2, half - wide / 2, n + 1)
    with one_room(m, whole):
        top = framing(m, w, h, xs, low, wide, transom, look, deep, (place, tone, whole))
        if goods:
            return stage(m, xs[0], xs[-1], low, top, goods, slice_of(place, *((x - whole[0]) / (whole[2] - whole[0]) for x in (-half, half))), tone, xs, wide, lights=lights)
        for a, b in zip(xs + wide / 2, xs[1:] - wide / 2):
            pane(m, place, a, low, b, top, whole, LINE, tone)
    return None


def framing(m, w, h, xs, foot, wide, transom, look, deep, glass):
    """What shop windows and glass doors share, so that they line up: jambs, uprights at xs, head, transom bar, lights. 230 triangles with three
    uprights. Returns the height of the big glass."""
    half, bar_ = w / 2, h - transom if transom else h
    reveals(m, [(-half, 0, half, h)], deep, *look, sides="lrt")
    for x in xs:
        bar(m, look, (x, foot), (x, h), wide, .09)
    bar(m, look, (-half, h - wide / 2), (half, h - wide / 2), wide, .08, .001)
    if transom:
        bar(m, look, (-half, bar_), (half, bar_), wide, .1, .012)
        for a, b in zip(xs, xs[1:]):
            lights(m, look, *glass, a + wide / 2, bar_ + wide / 2, b - wide / 2, h - wide)
    return bar_ - wide / 2 if transom else h - wide


def lights(m, look, place, tone, whole, x0, z0, x1, z1, size=.45):
    """A row of small panes above a shop window or a door. 25 triangles a metre."""
    xs = np.linspace(x0, x1, max(1, round((x1 - x0) / size)) + 1)
    for a, b in zip(xs, xs[1:]):
        pane(m, place, a, z0, b, z1, whole, LINE, tone * m.rnd(.75, .95))
    for x in xs[1:-1]:
        bar(m, look, (x, z0), (x, z1), .028, .06, end="none")


def stall(m, w, high, base, tint, age=.4):
    """The wall under a shop window, with what rain and feet have left on it. 90 triangles a metre in panels, 10 in tiles or brick, and 20 more."""
    half, xs = w / 2, np.linspace(-w / 2, w / 2, max(1, round(w / .8)) + 1)
    band(m, "splash", -half, half, .1, high * .6, age, .02), band(m, "streaks", -half, half, high - .03, high * .5, age * .8, .02)
    bar(m, ("gloss" if base == "panel" else "stone", darker(tint, .75)), (-half, .05), (half, .05), .1, .1, .02)
    if base != "panel":
        return panel(m, dict(brick="whitebrick").get(base, base), [(-half, .08), (half, .08), (half, high), (-half, high)], y=.03, cut=.6, tint=tint)
    for z in (.14, high - .06):
        bar(m, ("gloss", tint), (-half, z), (half, z), .08, .05, -.005)
    for x in np.clip(xs, -half + .035, half - .035):
        bar(m, ("gloss", tint), (x, .18), (x, high - .1), .07, .048, -.005, end="none")
    for a, b in zip(xs, xs[1:]):
        with m.at(0, LINE + .006, 0):
            field(m, SimpleNamespace(tint=tint), a + .03, .17, b - .03, high - .09)
    for z in (.1, high - .1):
        patches(m, "chips", -half, half, z, z + .08, .15 + age * .6, .03, cut=.25)
    return None


def stage(m, x0, x1, low, top, goods, place, tone, xs, wide, deep=.6, lights=True):
    """A display floor behind clear glass between mullions at xs, a strip light over it, and the shop beyond. 40 triangles and its goods."""
    for a, b in zip(xs + wide / 2, xs[1:] - wide / 2):
        m.quads("glass", [[(a, LINE, low), (b, LINE, low), (b, LINE, top), (a, LINE, top)]], tint=(.55, .68, .68), fade=.2)
    y, back, z, roof = LINE + .01, LINE + deep, low + .02, top + .003
    a, b, c, d = ((x0, y), (x1, y), (x1, back), (x0, back))
    m.quads("smooth", [[(*a, z), (*b, z), (*c, z), (*d, z)], [(*a, low - .03), (*b, low - .03), (*b, z), (*a, z)], [(*d, z), (*c, z), (*c, z + .3), (*d, z + .3)],
                       [(*a, z), (*d, z), (*d, roof), (*a, roof)], [(*c, z), (*b, z), (*b, roof), (*c, roof)], [(*a, roof), (*d, roof), (*c, roof), (*b, roof)]], tint="chalk")
    pane(m, place, x0, z + .3, x1, roof, (x0, z - .6, x1, top), back, tone)
    stuff, paint = glow(lights, "white")
    box(m, stuff, (x0 + .1, y + .03, top - .05), (x1 - .1, y + .08, top - .01), bevel=0, tint=paint)
    with m.at(0, y, z):
        dress(m, x0, x1, top - z, goods)


def dress(m, x0, x1, tall, goods):
    """Things to sell on a display floor from x0 to x1: shirts on dummies, hats on stands, the rest in groups along the front. 150
    triangles a metre with hats, 450 to 650 with the others."""
    high, flat = min(tall - .5, 1.), [g for g in goods if g not in ("tee", "hat")]
    for x in np.arange(x0 + .5, x1 - .3, .95) if "tee" in goods else ():
        up = high * m.rnd(.86, 1)
        tee(m, x + m.rnd(-.06, .06), .34, up, m.pick(("aqua", "coral", "butter", "white", "seafoam", "navy")), up)
    for k, x in enumerate(np.arange(x0 + .95, x1 - .2, .95) if "hat" in goods else ()):
        hat(m, x, .28, .26 + .22 * (k % 2), stuff="canvas")
    at = x0 + .08
    while flat and at < x1 - .4:
        long = m.rnd(.35, .7)
        row(m, at, min(at + long, x1 - .05), .17, 0, (m.pick(flat),), .24)
        at += long + m.rnd(.08, .25)


def glassdoor(m, w=.95, h=2.5, double=False, room="shop", trim="teal", transom=.42, metal=False, part=None, glass=None, ajar=0., kick=.24, deep=.13, riser=.5, cards=None):
    """A glass door, or a pair, with push bars, kick plates, a closer and a light above, framed to stand beside display windows.

    part and glass are as in display. ajar opens it inwards by so many degrees. cards lists what is stuck to the glass, pieces of the signs picture as in
    signs_more.notice; painted doors have a couple anyway, () leaves them off. 490 triangles, a pair 830.
    """
    half, wide, look = w / 2, .05 if metal else .07, ("steel" if metal else "gloss", trim)
    place, tone, whole = glass or (seen(m, room, w, part), m.rnd(.85, 1.), (-half, riser + .03, half, h))
    box(m, "chrome", (-half, -.03, -.03), (half, deep, .012), bevel=.005, hide="b", tint="silver")
    span, hands = (half - wide, (-1, 1)) if double else (w - 2 * wide, (1 if m.chance(.5) else -1,))
    with one_room(m, whole):
        top = framing(m, w, h, np.array([wide / 2 - half, half - wide / 2]), 0, wide, transom, look, deep, (place, tone, whole))
        for s in hands:
            hinge = half - wide
            with m.at(s * hinge, LINE, .015, turn=-s * ajar, mirror=s > 0):
                _leaf(m, look, place, tone, span - .004, top - .02, kick, (hinge - s * whole[0], whole[1] - .015, hinge - s * whole[2], whole[3] - .015))
                _behind_gaps(m, span, top - .02, s == hands[0], ajar)
    with m.at(hands[0] * (half - wide), LINE, 0, turn=-hands[0] * ajar):
        _stick(m, ("open", "notice")[:0 if metal else 2] if cards is None else cards, -hands[0] * span / 2)


def _behind_gaps(m, w, h, both, ajar):
    """Dark strips behind the gaps round a closed leaf: houses are hollow, and through 2 mm one sees a line of sky at the back. 2 triangles each."""
    if ajar:
        return
    strips = [(-.02, 0, .02, h - .02), (-.02, h - .02, w, h + .02)] + [(w - .02, 0, w + .02, h - .02)] * both
    m.quads("dark", [[(a, .03, c), (b, .03, c), (b, .03, d), (a, .03, d)] for a, c, b, d in strips])


def _stick(m, cards, mid):
    """Cards on the glass of a door: the first at the height of the eyes, one below it, the rest small and down by the kick plate."""
    for piece, (x, z, size) in zip(cards, ((0, 1.55, .3), (.05, 1.27, .17), (-.17, .4, .1), (.15, .42, .1), (-.02, .38, .1))):
        notice(m, piece, mid + x, z, size, hold="stuck")


def front(m, w=5.6, h=2.55, door=.5, double=False, wide=None, room="shop", goods=None, ajar=0., cards=None, **how):
    """A whole shop front in one opening: a door with a window on each side, all looking into one room.

    door is where the door stands, 0 at the left end to 1 at the right; wide its width. The rest is as in display and glassdoor. 1,400 triangles, with goods up to 6,700.
    Behind a door that stands ajar there is nothing: draw a room there, or something dark.
    """
    wide = wide or (1.7 if double else .95)
    x, low, view = (door - .5) * (w - wide), how.get("riser", .5) + .03, (seen(m, room, w, None, 4.5), m.rnd(.85, 1.))
    glass = lambda at: (*view, (-w / 2 - at, low, w / 2 - at, h))
    with one_room(m, (-w / 2, low, w / 2, h)):
        for a, b in ((-w / 2, x - wide / 2), (x + wide / 2, w / 2)):
            if b - a > .3:
                with m.at((a + b) / 2, 0, 0):
                    display(m, b - a, h, goods=goods, glass=glass((a + b) / 2), **how)
        with m.at(x, 0, 0):
            glassdoor(m, wide, h, double, ajar=ajar, cards=cards, glass=glass(x), **{k: v for k, v in how.items() if k in ("trim", "transom", "metal", "deep", "riser")})


def _leaf(m, look, place, tone, w, h, kick, whole):
    """One glass leaf, hinged at x = 0. whole is where the room's picture lies, seen from there: as high as in the windows beside it, and mirrored below
    its foot, which gives more floor.
    """
    s, member = .07, lambda a, b, wide: beam(m, look[0], a, b, wide, .045, up=(0, -1, 0), bevel=.005, cut=2.5, tint=look[1], vary=.02)
    member((s / 2, 0, 0), (s / 2, 0, h), s), member((w - s / 2, 0, 0), (w - s / 2, 0, h), s)
    member((s, 0, .06), (w - s, 0, .06), .12), member((s, 0, h - s / 2), (w - s, 0, h - s / 2), s)
    low = max(.12, whole[1])
    pane(m, place, s, low, w - s, h - s, whole, 0., tone)
    if low > .12:
        pane(m, place, s, .12, w - s, low, (whole[0], low, whole[2], 2 * low - whole[3]), 0., tone)
    box(m, "chrome", (.012, -.028, .012), (w - .012, -.0225, kick), bevel=0, hide="f", tint="silver")
    box(m, "chrome", (s + .02, -.055, h - s + .005), (s + .27, -.02, h - .01), bevel=.006, hide="f", tint="silver")       # the closer
    rod(m, "chrome", (s * .5, -.075, 1.03), (w - s * .5, -.075, 1.03), .014, 8, tint="silver")
    for x in (s * .5, w - s * .5):
        box(m, "chrome", (x - .016, -.08, .99), (x + .016, -.02, 1.07), bevel=.004, hide="f", tint="silver")
    for z in (.25, h - .25):
        rod(m, "chrome", (-.003, -.026, z - .06), (-.003, -.026, z + .06), .009, 6, tint="silver")


# shutters, bars and gates -------------------------------------------------------------------------------------

def shutter(m, w=2.8, h=2.5, drop=1., tint="silver", hood=.32, out=0., age=.5, lock=True):
    """A roller shutter over an opening: bowed slats in side rails, a box on top, a bar with handles and a padlock at the foot.

    drop is how far down it is, 0 to 1; draw a window or a door in the same opening first if it isn't all the way. out moves the slats off the wall,
    past whatever sticks out of it: .12 clears the sill of a display window. 1,100 triangles for a wide one.
    """
    pitch, half, foot = .078, w / 2 + .035, h * (1 - drop)
    xs = np.linspace(-half, half, max(3, round(w / .8) + 1))
    knocks = [(m.rnd(-half, half), m.rnd(.2, 1.1), m.rnd(.01, .035) * age * 2) for _ in range(3)]
    dent = lambda x, z: np.minimum(sum(d * np.exp(-((x - a) / .4) ** 2 - ((z - b) / .22) ** 2) for a, b, d in knocks), out + .028)          # no deeper than the wall behind
    line = np.array([(0, 0), (-.012, .016), (-.012, .06), (0, pitch)])
    way = np.array([(0, -.5, -.86), (0, -.96, -.28), (0, -.96, .28), (0, -.5, .86)])
    for k in range(int(np.ceil((h + .03 - foot - .07) / pitch))):
        z = foot + .07 + k * pitch
        net = np.stack([np.stack([xs, y - out - .032 + dent(xs, z + pitch * (up == pitch)), np.full(len(xs), z + up)], -1) for y, up in line])          # the upper edge lies in the next one's dent
        m.grid("steel", net, np.repeat(way[:, None], len(xs), 1), net[..., (0, 2)], tint=tint, vary=.03 + .06 * age)
    for s in (-1, 1):
        rail, cheek = sorted((s * (half - .012), s * (half + .05))), sorted((s * (half + .04), s * (half + .062)))
        box(m, "steel", (rail[0], -out - .07, 0), (rail[1], 0, h), bevel=.005, hide="ftb", tint=darker(tint, .8))
        box(m, "steel", (cheek[0], -out - .375, h - .015), (cheek[1], 0, h + hood + .012), bevel=.003, hide="f", tint=darker(tint, .8))
        stain(m, "rustrun", s * (half + .1), h - .02, .12, m.rnd(.5, 1.2), .8 * age)
    box(m, "steel", (-half - .05, -out - .36, h), (half + .05, 0, h + hood), bevel=.025, hide="lrf", cut=1., tint=tint, vary=.04)
    if drop > .05:
        band(m, "streaks", -half, half, h, min(1.3, h - foot), .3 + .5 * age, -out - .046)
    m.quads("steel", [[(half + .04, 0, foot), (-half - .04, 0, foot), (-half - .04, 0, h + hood - .03), (half + .04, 0, h + hood - .03)]], tint=darker(tint, .6))          # for whoever stands inside
    _pull(m, half, -out, foot, tint)
    if lock:
        padlock(m, half - .16, -out - .075, foot + .06)


def _pull(m, half, y, foot, tint):
    """The bar at the foot of a shutter, a strip of rubber under it, and two handles."""
    beam(m, "steel", (-half, y - .038, foot + .035), (half, y - .038, foot + .035), .075, .05, up=(0, -1, 0), bevel=.008, hide="b", tint=darker(tint, .85))
    beam(m, "steel", (-half, y - .036, foot - .005), (half, y - .036, foot - .005), .016, .03, up=(0, -1, 0), bevel=0, hide="b", tint="charcoal")
    for x in (-half * .44, half * .44):
        tube(m, "steel", [(x + a, y - b, foot + c) for a, b, c in ((-.06, .06, .04), (-.055, .09, .045), (.055, .09, .045), (.06, .06, .04))], .006, 6, tint="charcoal")


def grille(m, w=1.2, h=1.4, tint="white", gap=.115, rings=True, out=.07, age=.5):
    """Security bars standing off a window: square bars through flat rails, a band of rings, feet let into the wall. 910 triangles, 160 without rings."""
    half, y, mid = w / 2 + .05, -out, h * .66
    xs = np.linspace(-half, half, max(2, round(2 * half / gap)) + 1)
    r = (xs[1] - xs[0]) / 2
    levels, runs = [h / 2], [(-.03, h + .03)]
    if rings:
        levels, runs = [mid - r, mid + r], [(-.03, mid - r), (mid + r, h + .03)]
        for x in xs[:-1] + r:
            ring(m, x, y, mid, r - .004, tint)
    for z in (-.03, h + .03, *levels):
        beam(m, "steel", (-half - .01, y, z), (half + .01, y, z), .03, .009, up=(0, -1, 0), bevel=0, cut=2, tint=tint)
    bars(m, "steel", [(x - .0065, a, x + .0065, b) for x in xs for a, b in runs], y - .0065, y + .0065, "tb", tint=tint)
    for x, z in ((x, z) for x in (-half, half) for z in (.1, h - .1)):
        beam(m, "steel", (x, y, z), (x, .002, z), .03, .009, bevel=0, tint=tint)
        stain(m, "rustrun", x, z, .07, m.rnd(.2, .5), .9 * age)


def ring(m, x, y, z, r, tint, wide=.012, seg=10):
    """A hoop of flat iron standing in a wall's plane, left open behind. 60 triangles."""
    a = np.linspace(0, 2 * np.pi, seg + 1)
    way = np.stack([np.cos(a), 0 * a, np.sin(a)], -1)
    for q0, q1, out in (((r, wide), (r, -wide), 1), ((r - .008, -wide), (r - .008, wide), -1), ((r, -wide), (r - .008, -wide), 0)):
        net = np.stack([way * q[0] + (x, y + q[1] / 2, z) for q in (q0, q1)])
        m.grid("steel", net, np.stack([way * out if out else 0 * way - (0, 1, 0)] * 2), tint=tint)


def gate(m, w=2.8, h=2.4, open_=0., tint="charcoal", side=1, lock=True):
    """A folding scissor gate across an opening, in a track. open_ is how far it is pushed back, 0 to 1. 1,100 triangles for 2.8 m."""
    n, strap, left = max(4, round(w / .15)), .24, w * (1 - .8 * open_)
    step, x0, y = left / n, side * w / 2, -.02
    rise = math.sqrt(max(strap ** 2 - step ** 2, 1e-4)) / 2
    flat = dict(tint=tint, vary=.05, bevel=0, end="none", cut=9)
    for z, t in ((h - .025, .05), (.008, .016)):
        beam(m, "steel", (-w / 2, y, z), (w / 2, y, z), t, .05, up=(0, -1, 0), bevel=.003, tint=tint)
    for k in range(n + 1):
        x = x0 - side * k * step
        for dy in (-.011, .011):
            beam(m, "steel", (x, y + dy, .02), (x, y + dy, h - .05), .018, .006, up=(0, -1, 0), **flat)
        if k < n:
            for z in (.35, h * .5, h - .4):
                for dy, s in ((-.004, 1), (.004, -1)):                                    # a strap is a flat card, seen from both sides
                    (ax, az), (bx, bz) = (x, z - s * rise), (x - side * step, z + s * rise)
                    e, f = -.008 * (bz - az) / strap, .008 * (bx - ax) / strap
                    card = [(ax - e, y + dy, az - f), (bx - e, y + dy, bz - f), (bx + e, y + dy, bz + f), (ax + e, y + dy, az + f)]
                    m.quads("steel", [card, card[::-1]], tint=tint, vary=.05)
    end = x0 - side * left
    box(m, "steel", (end - .025, y - .025, .02), (end + .025, y + .025, h - .05), bevel=.005, tint=tint)
    if lock:
        padlock(m, end, y - .04, 1.05)


# canopies -----------------------------------------------------------------------------------------------------

def canopy(m, w=4., out=1.5, thick=.2, tint="white", edge="teal", rods=None, lift=1.1, lamps=None, lights=True):
    """A flat canopy on a wall at y = 0, its underside at z = 0: a moulded edge, a boarded ceiling with lamps let in, hung on rods from above.

    rods and lamps are how many of each; the rods meet the wall at lift over the canopy. lights=False: the lamps only glow. 1,100 triangles for 4 m.
    """
    half, n, (stuff, paint) = w / 2, rods or max(2, round(w / 2.2) + 1), glow(lights, "white")
    way = [(-half, 0, 0), (-half, -out, 0), (half, -out, 0), (half, 0, 0)]
    sweep(m, "gloss", [(-.06, .0), (.03, .0), (.03, .05), (.015, .06), (.015, thick * .62), (.045, thick * .7), (.045, thick + .02), (.03, thick + .035), (-.06, thick + .035)], way, tint=edge, cut=1.2, vary=.02)
    boards = np.linspace(-out + .05, 0, max(3, round(out / .14)) + 1)
    for a, b in zip(boards, boards[1:]):
        beam(m, "gloss", (-half + .04, (a + b) / 2, .035), (half - .04, (a + b) / 2, .035), b - a - .006, .02, bevel=.004, cut=2., end="none", hide="t", tint=tint, vary=.03)
    m.quads("steel", [[(-half + .05, -out + .05, thick - .01), (half - .05, -out + .05, thick - .01), (half - .05, .0, thick + .01), (-half + .05, .0, thick + .01)]], tint="slate")
    for x in np.linspace(-half, half, (lamps if lamps is not None else max(1, round(w / 1.8))) + 2)[1:-1]:
        lathe(m, "chrome", [(.065, .018), (.085, .016), (.085, .026)], x, -out * .5, 0, 14, tint="silver"), lathe(m, stuff, [(.07, .0235), (0, .0235)], x, -out * .5, 0, 14, tint=paint)
    for x in np.linspace(-half + .25, half - .25, n):
        _hanger(m, x, out, thick, lift)


def _hanger(m, x, out, thick, lift):
    """A rod from the wall down to a canopy's edge, with its plates and a turnbuckle."""
    a, b = np.array([x, -.03, thick + lift]), np.array([x, -out * .84, thick + .05])
    rod(m, "steel", a, b, .01, 6, end="none", tint="charcoal"), rod(m, "steel", a + (b - a) * .44, a + (b - a) * .54, .019, 6, tint="charcoal")
    with m.at(x, 0, thick + lift, tip=90):
        lathe(m, "steel", [(.07, 0), (.07, .012), (.03, .03), (0, .035)], seg=12, tint="charcoal")
    box(m, "steel", (x - .05, b[1] - .07, thick - .006), (x + .05, b[1] + .07, thick + .016), bevel=.003, hide="b", tint="charcoal")
    box(m, "steel", (x - .008, b[1] - .035, thick), (x + .008, b[1] + .035, thick + .075), bevel=.003, hide="b", tint="charcoal")


# bars you can walk up to --------------------------------------------------------------------------------------

def beside(path, d, closed=False):
    """A path of x and y moved d metres to its right, corners kept sharp."""
    p = np.asarray(path, float)[:, :2]
    legs = np.roll(p, -1, 0) - p if closed else np.diff(p, axis=0)
    way = legs / np.linalg.norm(legs, axis=1, keepdims=True)
    right = np.stack([way[:, 1], -way[:, 0]], -1)
    one, two = (np.roll(right, 1, 0), right) if closed else (np.concatenate([right[:1], right]), np.concatenate([right, right[-1:]]))
    return p + d * (one + two) / (1 + (one * two).sum(1, keepdims=True))


def counter(m, path=((-1.6, 0), (1.6, 0)), high=1.06, deep=.6, front="boards", tint="teal", top="dark", trim=None, rail=True, closed=False, stock=True, over=.22):
    """A bar you can sit at. path runs left to right as customers see it, the front on its right hand; closed makes a ring of it.

    front: boards, panel, tiles, bamboo, iron (rippled sheet, bare with tint="zinc"). A rounded top reaches over by so much (top="varnish" shines, and turns blue under an open sky), a brass rail for feet stands below it, and the
    barman has shelves with a few things on them. 100 (tiles) to 350 (bamboo) triangles a metre and 800 more, 650 a corner.
    """
    line, body, paint = np.asarray(path, float), high - .055, dict(zinc="silver").get(tint, tint)
    way, legs = [(x, y, 0) for x, y in line], list(zip(line, [*line[1:], line[0]] if closed else line[1:]))
    nose = [(over - .012, body), (over, body + .012), (over, high - .018), (over - .006, high - .006), (over - .018, high), (-deep + .012, high), (-deep, high - .012), (-deep, body)]
    sweep(m, top, nose, way, closed=closed, cut=.8, limit=50, vary=.02)
    sweep(m, "gloss", [(-.03, .0), (.022, .0), (.022, .1), (.012, .112), (-.03, .112)], way, closed=closed, tint=darker(trim or paint, .7))
    sweep(m, "gloss", [(-.03, body - .07), (.03, body - .07), (.05, body - .03), (.05, body - .002), (-.03, body - .002)], way, closed=closed, tint=trim or paint)
    bends = _bends(line, closed)
    for k, (a, b) in enumerate(legs):
        long = math.dist(a, b)
        with m.along(a, b, 0):
            FRONTS[front](m, long, .11, body - .07, {"iron": tint}.get(front, paint))
            _behind(m, long, body, deep, stock, bends[k], bends[(k + 1) % len(line)], paint, .004 * k)
    if front in EDGES:
        _edges(m, front, line, bends, closed, .11, body - .07, paint)
    if rail:
        footrail(m, beside(line, .2, closed), closed)


def _bends(line, closed):
    """How far a path turns at each of its points, in radians: above 0 where its front has an outer corner, below 0 at an inner one, STOPS at an open end."""
    way = np.roll(line, -1, 0) - line
    turn = np.diff(np.unwrap(np.arctan2(*np.concatenate([way[-1:], way]).T[::-1])))
    turn = (turn + math.pi) % math.tau - math.pi
    return turn if closed else np.concatenate([[STOPS], turn[1:-1], [STOPS]])


def _edges(m, front, line, bends, closed, z0, z1, tint):
    """What closes the outer corners of a front: a post between two panels, the edge of a tile, a thicker cane."""
    wide, tips, way = EDGES[front], beside(line, EDGES[front], closed), np.roll(line, -1, 0) - line
    out = wide * np.stack([way[:, 1], -way[:, 0]], -1) / np.linalg.norm(way, axis=1, keepdims=True)
    for k in np.flatnonzero(bends > .02):
        if front == "bamboo":
            rod(m, "plastic", (*tips[k], z0), (*tips[k], z1 + .036), .027, 8, end="none", tint="#94805a", vary=.08)
        else:
            a, b, tip = line[k] + out[k - 1], line[k] + out[k], tips[k]
            soft = min(.4, .004 / math.dist(a, tip))                                                                # its edge is broken, like that of any post
            ring = [line[k], a, tip + (a - tip) * soft, tip + (b - tip) * soft, b]
            m.quads("gloss", [[(*a, z0), (*b, z0), (*b, z1), (*a, z1)] for a, b in zip(ring, ring[1:] + ring[:1])], tint=tint)


def footrail(m, line, closed=False, z=.17, back=.19):
    """A brass rail for feet along a path of (x, y), on bent brackets that reach back to the bar, which stands on the left of the path and back away from it.
    60 triangles a metre and 90 more, 36 a corner."""
    line = np.asarray(line, float)[:, :2]
    legs, knob = list(zip(line, [*line[1:], line[0]] if closed else line[1:])), [(0, -.03), (.034, -.016), (.034, .016), (0, .03)]
    for k, (a, b) in enumerate(legs):
        long, corners = math.dist(a, b), (closed or k > 0, closed or k < len(legs) - 1)
        start, end = (min(.5, (back + .06) / long) if c else .04 for c in corners)                                  # round a corner the bar begins later than its rail
        rod(m, "brass", (*a, z), (*b, z), .021, 9, tint=OLDBRASS)
        if corners[0]:
            lathe(m, "brass", knob, *a, z, 9, tint=OLDBRASS)
        for t in np.linspace(0, 1, max(2, round(long / 1.1) + 1))[int(corners[0]):]:
            c = a + (b - a) * np.clip(t, start, 1 - end)
            wall = c - back * np.array([(b - a)[1], -(b - a)[0]]) / long
            lathe(m, "brass", knob, *c, z, 9, tint=OLDBRASS)
            tube(m, "brass", [(*c, z), (*(c * .6 + wall * .4), z - .02), (*wall, z - .07)], .012, 6, end="none", tint=OLDBRASS)


def _sharp(bend):
    """How far from a sharp corner a shelf begins, for each metre of its depth, or it would come out of the next front."""
    return max(0., -1 / math.tan(bend)) if bend > 1.58 else 0.


def _behind(m, long, body, deep, stock, first, last, tint, low):
    """The barman's side: the back of the front, two shelves a little lower than those round the corner, and a closed end wherever the bar stops or turns away from him."""
    panel(m, "ply", slab(long, body), y=.033, cut=1.2, flip=True)
    x0, x1 = ((deep - .1) * _sharp(bend) for bend in (first, last))
    for z in (.1, .55):
        box(m, "ply", (min(x0, long / 2), .03, z - .02 - low), (max(long - x1, long / 2), deep - .1, z - low), bevel=0, cut=3, hide="lrk")
    for x0, x1, bend in ((0, .03, first), (long - .03, long, last)):
        if bend < 0:
            box(m, "gloss", (x0, .0, 0), (x1, deep - .05, body), bevel=.004 if bend == STOPS else 0, hide="t", tint=tint)
    if stock and long > 1.2:
        at = m.rnd(.3, max(.3, long - 1.1))
        row(m, at, at + .8, deep * .45, .55, ("bottle", "cups", "jar"), .3, 6, .2)


def _boards(m, w, z0, z1, tint):
    planks(m, slab(w, z1 - z0, z0), tint=tint, wide=.115, thick=.016, gap=.005, age=.35, cut=2)
    m.quads("dark", [[(0, .012, z0), (w, .012, z0), (w, .012, z1), (0, .012, z1)]], tint=(.1, .1, .1))           # what shows in the gaps


def _fields(m, w, z0, z1, tint):
    """Raised panels between stiles."""
    n, look = max(1, round(w / .62)), dict(tint=tint, vary=.02, up=(0, -1, 0), bevel=.004, cut=2.5, hide="b")
    xs = np.linspace(0, w, n + 1)
    for z, high in ((z0 + .035, .07), (z1 - .035, .07)):
        beam(m, "gloss", (0, -.012, z), (w, -.012, z), high, .026, **look)
    for x in xs:
        beam(m, "gloss", (np.clip(x, .04, w - .04), -.011, z0 + .064), (np.clip(x, .04, w - .04), -.011, z1 - .064), .08, .024, end="none", **look)
    for a, b in zip(xs, xs[1:]):
        field(m, SimpleNamespace(tint=tint), a + .03, z0 + .06, b - .03, z1 - .06)


def _tiled(m, w, z0, z1, tint):
    panel(m, "tiles", slab(w, z1 - z0, z0), y=-.012, cut=.5, tint=tint)
    m.quads("gloss", [[(x, a, z0), (x, b, z0), (x, b, z1), (x, a, z1)] for x, a, b in ((0, .006, -.012), (w, -.012, .006))], tint=tint)                       # their edge, where a bar stops


def _canes(m, w, z0, z1, tint):
    """Split bamboo with two bindings."""
    panel(m, "ply", slab(w, z1 - z0, z0), y=.0, cut=2, tint="brown")
    n = max(2, round(w / .047))
    for k in range(n):
        rod(m, "plastic", ((k + .5) * w / n, -.018, z0), ((k + .5) * w / n, -.018, z1 + .036), .0232, 6, end="none", tint=m.pick(("#b5a06f", "#a28a5a", "#c3b183", "#94805a")), vary=.08)
    for z in (z0 + .12, z1 - .12):
        beam(m, "rope", (0, -.045, z), (w, -.045, z), .035, .012, up=(0, -1, 0), bevel=.004, hide="b")


def _ripples(m, w, z0, z1, tint):
    """Rippled iron, nailed on, its cut ends turned in so that nobody sees the back of it."""
    xs, stuff, paint = np.linspace(0, w, max(4, round(w / .076) * 4) + 1), "zinc" if tint == "zinc" else "seam", None if tint == "zinc" else tint
    net = np.array([[(x, -.012 - .009 * math.sin(x / .076 * 2 * math.pi), z) for x in xs] for z in (z0, (z0 + z1) / 2, z1)])
    m.grid(stuff, net, None, net[..., (0, 2)] * (1 if paint else 3.2), tint=paint)
    m.quads(stuff, [[(x, b * net[0, k, 1], z) for b, z in ((k != 0, z0), (k == 0, z0), (k == 0, z1), (k != 0, z1))] for x, k in ((0, 0), (w, -1))], tint=paint)


FRONTS = dict(boards=_boards, panel=_fields, tiles=_tiled, bamboo=_canes, iron=_ripples)
STOPS = -9.
EDGES = dict(panel=.03, tiles=.0125, bamboo=.02)                         # how far what closes their outer corners comes forward; boards and iron close themselves

"""The shops of the rows: the wall under the arcade, and the doors, windows and hatches in it that are more than a part from the workshop.

What a house sells stands in its look (rows_looks): shop lists the openings in its wall as (x, z, unit), goods the things before it. Everything is in the frame of
rows_house.street, at WALL.
"""
from types import SimpleNamespace

import numpy as np

from parts import shopfront, trades, walls
from parts.doors import Arch, Door
from parts.rooms import one_room, pane, row, slice_of
from parts.shopfront import LINE, Opening
from parts import windows
from parts.windows import Window
from parts.wear import stain
from shop.colour import shade
from shop.colour import tint as light
from shop.solids import beam, box, panel, rod

from .rows_fronts import both, framing, head
from .rows_house import CEILING, WALL, den, ground, part, sight, street
from .rows_wear import band


def shop(m, h):
    with street(m, WALL):
        with one_room(m, (-h.half, 0, h.half, 3.)):          # a shop is lit at night, or it is not
            ground(m, h, -h.half, h.half, h.shop, top=h.shoptop or CEILING + .01, tint=h.inside, ends=False)
        for what in h.goods:
            what(m, h)


# doors ----------------------------------------------------------------------------------------------------------------

class Snug(Door):
    """A door with a strip behind the crack over its leaf, through which one would see daylight from across the street. The shared one has that only under a transom."""

    def _stops(self, m, tint):
        super()._stops(m, tint)
        if not self.transom:
            a, h, y = self.w / 2, self.tall, self.deep * .55 + .0235
            m.quads("gloss", [[(-a, y, h - .03), (a, y, h - .03), (a, y, h + .01), (-a, y, h + .01)]], tint=shade(tint, .7))


def wideopen(w=1.5, h=2.45, tint="oxblood", trim="white", room="bar", walls_="tan", deep=1.3, turn=78, kind="boards", case=True):
    """A doorway whose leaves stand folded back into the room that one sees behind them. 250 triangles, openly has 1,250."""
    def draw(m, w, h):
        if case:
            framing(trim, .1, .04)(m, Window(w, h))
        walls.reveals(m, [(-w / 2, 0, w / 2, h)], .14, "gloss", trim)
        den(room, deep, walls_)(m, SimpleNamespace(w=w, h=h, deep=.12))
        long = w / 2 - .01
        for s in (-1, 1):
            with m.at(s * (w / 2 - .01), .13, 0, turn=-s * turn):
                x0, x1 = sorted((0, -s * long))
                box(m, "paint", (x0, -.022, .01), (x1, .022, h - .01), bevel=0, hide="b", tint=tint, vary=.04)
                _leaf(m, x0, x1, h, tint, kind)
    return Opening(w, h, draw)


def alcove(w=5., h=2.5, deep=2.2, tint="white", trim="white", stuff="tiles", floor_="checker", things=(), back=None):
    """A shop that is open to the walk all day: a room with real things in it, no picture. things are functions (m, where its back wall is). 20 triangles."""
    def draw(m, w, h):
        framing(trim, .1, .04)(m, Window(w, h)), walls.reveals(m, [(-w / 2, 0, w / 2, h)], .16, "gloss", trim)
        half, y0, y1, top = w / 2 + .3, .16, deep, h + .25
        a, b, c, d = (-half, y0), (half, y0), (half, y1), (-half, y1)
        for p, q in ((a, d), (d, c), (c, b)):
            m.quads(stuff, [[(*p, 0), (*q, 0), (*q, 1.3), (*p, 1.3)]], tint=back or tint), m.quads("smooth", [[(*p, 1.3), (*q, 1.3), (*q, top), (*p, top)]], tint=tint)
        m.quads(floor_, [[(*a, .003), (*b, .003), (*c, .003), (*d, .003)]]), m.quads("smooth", [[(*a, top), (*d, top), (*c, top), (*b, top)]], tint=tint)
        m.quads("smooth", [[(x1, y0, 0), (x0, y0, 0), (x0, y0, top), (x1, y0, top)] for x0, x1 in ((-half, -w / 2), (w / 2, half))] + [[(w / 2, y0, h), (-w / 2, y0, h),
            (-w / 2, y0, top), (w / 2, y0, top)]], tint=tint)
        with m.at(0, y1):
            for what in things:
                what(m)
    return Opening(w, h, draw)


def _leaf(m, x0, x1, h, tint, kind):
    """What one sees of a door's leaf on both its sides: straps, or sunk fields, or slats."""
    fields, a, b = ((.14, h * .42), (h * .47, h - .12)), x0 + .09, x1 - .09
    slats_ = [(z, z + .06) for f in fields for z in np.arange(f[0] + .03, f[1] - .03, .1)]
    drawn = dict(boards=(("iron", "black", x0, x1, [(z - .03, z + .03) for z in (h * .18, h * .82)]),
                         *(("dark", None, x - .004, x + .004, [(.02, h - .02)]) for x in np.linspace(x0, x1, 5)[1:-1])),
                 panel=(("paint", shade(tint, .62), a, b, fields),), louvre=(("dark", None, a, b, fields), ("paint", tint, a, b, slats_)))[kind]
    for k, (stuff, paint, p, q, rows) in enumerate(drawn):
        for way in (-1, 1):
            y = way * (.026 + .003 * (k > 0))
            m.quads(stuff, [[(p, y, c), (q, y, c), (q, y, d), (p, y, d)][::-way] for c, d in rows], tint=paint, vary=.04)


def slatted(w=1.2, h=2.2, tint="bottle", trim="white", leaves=2, pitch=.1, case=True):
    """A pair of louvred doors that are shut, as every house here has on its veranda. 220 triangles."""
    def draw(m, w, h):
        if case:
            framing(trim, .1, .04)(m, Window(w, h))
        walls.reveals(m, [(-w / 2, 0, w / 2, h)], .07, "gloss", trim)
        m.quads("dark", [[(-w / 2, .075, 0), (w / 2, .075, 0), (w / 2, .075, h), (-w / 2, .075, h)]])
        long = w / leaves
        for k in range(leaves):
            a, b = -w / 2 + long * k + .008, -w / 2 + long * (k + 1) - .008
            for p, q, r, t in ((a, a + .08, .01, h), (b - .08, b, .01, h), (a + .08, b - .08, .01, .17), (a + .08, b - .08, h - .1, h), (a + .08, b - .08, h * .42, h * .42 + .1)):
                box(m, "gloss", (p, .03, r), (q, .07, t), bevel=0, hide="fb", tint=tint)
            for z0, z1 in ((.17, h * .42), (h * .42 + .1, h - .1)):
                windows.slats(m, a + .08, b - .08, z0, z1, tint, pitch, .05, .03)
        box(m, "brass", (-.05, .005, h * .46), (-.02, .03, h * .46 + .12), bevel=0, hide="f", tint="gold")
    return Opening(w, h, draw)


def vent(w=.8, h=.8, tint="white", trim="white"):
    """A louvred opening in a gable, in a frame of boards. 90 triangles."""
    def draw(m, w, h):
        framing(trim, .08, .035)(m, Window(w, h)), walls.reveals(m, [(-w / 2, 0, w / 2, h)], .09, "gloss", trim)
        m.quads("dark", [[(-w / 2, .085, 0), (w / 2, .085, 0), (w / 2, .085, h), (-w / 2, .085, h)]]), windows.slats(m, -w / 2, w / 2, .02, h - .01, tint, .11, .04, .04)
    return Opening(w, h, draw)


def archwindow(w=1.1, h=2., body="cream", trim="white", sash="white", room="drapes", panes=(2, 3), rise=None, sill=True, extra=None, band_=(.13, .035), deep=.16, shut=None):
    """A window with a round head, a raised band round it and a fan of bars over the lights. 260 triangles. shut names the paint of slats that fill it."""
    def fill(m, u):
        line = [(-w / 2, 0), (w / 2, 0), *u.line()]
        look = dict(up=(0, -1, 0), bevel=0, hide="b", tint=sash)
        if shut:
            windows.slats(m, -w / 2, w / 2, .04, h, shut, .09, deep - .03, .05), m.quads("dark", [[(-w / 2, deep, 0), (w / 2, deep, 0), (w / 2, deep, h), (-w / 2, deep, h)]])
        else:
            pane(m, sight(m, room, w, h), -w / 2, 0, w / 2, h, (-w / 2, 0, w / 2, h), deep, 1.)
        for k, (p, q) in enumerate(zip(line, [*line[1:], line[0]])):
            y = deep - .03 - .003 * (k == 0)
            beam(m, "gloss", (p[0], y, p[1]), (q[0], y, q[1]), .12, .05, end="none", **look)
        beam(m, "gloss", (-w / 2, deep - .035, u.spring), (w / 2, deep - .035, u.spring), .07, .06, **look)
        beam(m, "gloss", (0, deep - .038, 0), (0, deep - .038, u.spring), .08, .06, end="none", **look)
        top = h - u.spring
        for a in (45, 90, 135) if not shut else ():
            beam(m, "gloss", (0, deep - .02, u.spring), (w / 2 * np.cos(np.radians(a)), deep - .02, u.spring + top * np.sin(np.radians(a))), .03, .025, end="none", **look)
        for k in range(1, panes[1]) if not shut else ():
            beam(m, "gloss", (-w / 2, deep - .02, u.spring * k / panes[1]), (w / 2, deep - .02, u.spring * k / panes[1]), .03, .025, end="none", **look)
        if sill:
            box(m, "stone", (-w / 2 - .14, -.1, -.1), (w / 2 + .14, deep, 0), bevel=.01, tint=trim)
        if extra:
            extra(m, u)
    return Arch(w, h, h - (rise or w / 2), "stucco", body, deep, (*band_, "stone", trim) if band_ else None, 10, fill)


def portal(w=1.7, h=2.9, tint="bottle", trim="white", kind="point", transom=.55, style="panel", **how):
    """The door of a house that wants to be taken seriously."""
    stop = lambda m, u: box(m, "gloss", (-w / 2, -.014, h - .035), (w / 2, .045, h + .012), bevel=0, hide="lrf", tint=trim)          # over the crack between leaf and glass
    return Snug(w, h, style, tint=tint, double=w > 1.2, transom=transom, case="band", trim=trim, extra=both(head(kind, trim, .06), stop), **how)


def backdoor(w=.9, h=2.1, tint="green", style="plank", trim="white", hood=True, **how):
    return Snug(w, h, style, tint=tint, case="band", trim=trim, wide=.09, extra=head("shelf", trim) if hood else None, **how)


# windows -----------------------------------------------------------------------------------------------------------------

def bars(tint="black", gap=.13, out=.05):
    """Iron bars before a window, as its extra. 130 triangles."""
    return lambda m, u: shopfront.grille(m, u.w, u.h, tint, gap, rings=False, out=out)


def barred(w=1.3, h=2., tint="black", trim="white", sash="white", kind="shelf", panes=(2, 3), style="casement", room="blind", **how):
    room = room if isinstance(room, str) else part(room, w, h)
    return Window(w, h, style, panes=panes, trim=trim, sash=sash, case="band", room=room, extra=both(bars(tint), head(kind, trim)), **how)


def boarded(w=1.3, h=2.2, tint="oxblood", trim="chalk", leaves=2, straps=2):
    """A door of boards with iron straps, for a loft, a yard or a cellar. 250 triangles, a Door of planks has 700."""
    def draw(m, w, h):
        framing(trim, .1, .04)(m, Window(w, h))
        walls.reveals(m, [(-w / 2, 0, w / 2, h)], .08, "gloss", trim)
        n = max(3, round(w / leaves / .17)) * leaves
        m.quads("dark", [[(-w / 2, .075, 0), (w / 2, .075, 0), (w / 2, .075, h), (-w / 2, .075, h)]])
        for k in range(n):
            box(m, "paint", (-w / 2 + w * k / n + .003, .04, .01), (-w / 2 + w * (k + 1) / n - .003, .07, h), bevel=0, hide="fb", tint=tint, vary=.06)
        for side in range(leaves):
            a = -w / 2 + .01 + w / leaves * side
            b = a + w / leaves - .03
            for z in np.linspace(h * .14, h * .86, straps):
                box(m, "iron", (a, .03, z - .03), (b, .042, z + .03), bevel=0, hide="f", tint="black")
            x = b - .05 if side == 0 else a + .07
            box(m, "iron", (x - .02, .005, h * .45), (x + .02, .04, h * .45 + .14), bevel=0, hide="f", tint="black")
    return Opening(w, h, draw)


def rearwindow(w=1.1, h=1.3, tint="white", trim="white", room="blind", iron="black", **how):
    """A window on a yard, with bars if iron names their paint. 280 triangles and 150."""
    return Window(w, h, "sash", panes=(1, 1), trim=trim, sash=tint, case="band", room=room, extra=bars(iron, .17) if iron else None, **how)


def lookin(w=3.2, h=2.5, room="shop", riser=.5, **how):
    """A shop window. With a foot of panels it wants a riser of .36 or more: in a lower one the panels are less than twice as high as their lips are wide and
    turn inside out."""
    if not isinstance(room, str):
        how["glass"] = part(room, w, h - riser), .95, (-w / 2, riser + .03, w / 2, h)
    return Opening(w, h, shopfront.display, room=room, riser=riser, **how)


def stocked(w=2.5, h=1.85, room=("counter", .5), rows=((("carton",), .28, .1),), trim="white", tint="cream", cloth="oxblood", riser=.36, extra=None, **how):
    """A shop window with real goods on steps of cloth behind its glass, and a strip of light over them: in the shade of an arcade a picture of a room goes dark
    by day, this doesn't. rows: the steps as in trades.tiers, from the front up. 400 triangles and the goods. shopfront.display with goods= has the ceiling of its
    case in one plane with the underside of the transom, where the two flicker."""
    def draw(m, w, h):
        _stock(m, w, h, part(room, w, h - riser), (-w / 2, riser + .03, w / 2, h), rows, trim, tint, cloth, riser, **how)
        if extra:
            extra(m, SimpleNamespace(w=w, h=h))
    return Opening(w, h, draw)


def _stock(m, w, h, place, whole, rows, trim, tint, cloth, riser, base="panel", back="chalk"):
    """One such window. whole is the frame that the picture of the room fills."""
    half, low = w / 2, riser + .03
    xs = np.linspace(-half + .035, half - .035, max(1, round(w / 1.6)) + 1)
    shopfront.stall(m, w, riser, base, tint)
    with m.at(0, -.012, riser, tip=7):
        beam(m, "gloss", (-half, 0, 0), (half, 0, 0), .19, .05, bevel=.012, cut=2.5, tint=trim)
    with one_room(m, whole):
        top = shopfront.framing(m, w, h, xs, low, .07, .42, ("gloss", trim), .13, (place, .95, whole))
        _case(m, xs, low, top, slice_of(place, *((x - whole[0]) / (whole[2] - whole[0]) for x in (-half, half))), back, .16 + .13 * len(rows))
    with m.at(0, LINE + .01, low + .02):
        trades.tiers(m, xs[0] + .02, xs[-1] - .02, 0, rows, .1, cloth)


def stockedfront(w=4.4, h=2.5, door=.72, room=("dive", .5), rows=((("carton",), .28, .1),), trim="white", tint="cream", cloth="oxblood", riser=.5, wide=.95):
    """A whole shop front like shopfront.front, its windows stocked."""
    def draw(m, w, h):
        x, place = (door - .5) * (w - wide), part(room, w, h - riser)
        with one_room(m, (-w / 2, riser + .03, w / 2, h)):
            _cheeks(m, x, wide, h, trim)
            for a, b in ((-w / 2, x - wide / 2), (x + wide / 2, w / 2)):
                at = (a + b) / 2
                with m.at(at):
                    _stock(m, b - a, h, place, (-w / 2 - at, riser + .03, w / 2 - at, h), rows, trim, tint, cloth, riser)
            with m.at(x):
                shopfront.glassdoor(m, wide, h, trim=trim, riser=riser, glass=(place, .95, (-w / 2 - x, riser + .03, w / 2 - x, h)))
                box(m, "gloss", (-wide / 2, LINE + .026, h - .49), (wide / 2, LINE + .04, h - .43), bevel=0, hide="lr", tint=trim)          # behind the crack over its leaf
    return Opening(w, h, draw)


def _case(m, xs, low, top, place, tint, high, deep=.62):
    """The clear glass between the uprights at xs, and the box behind it: floor, sides, ceiling, a back as high as high, and over that the shop's picture."""
    for a, b in zip(xs + .035, xs[1:] - .035):
        m.quads("glass", [[(a, LINE, low), (b, LINE, low), (b, LINE, top), (a, LINE, top)]], tint=(.55, .68, .68), fade=.2)
    y0, y1, z, wall, high, (x0, x1) = LINE + .01, LINE + deep, low + .02, low + high, top + .006, xs[[0, -1]]
    a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
    m.quads("smooth", [[(*a, z), (*b, z), (*c, z), (*d, z)], [(*a, low - .03), (*b, low - .03), (*b, z), (*a, z)], [(*d, z), (*c, z), (*c, wall), (*d, wall)],
                       [(*a, z), (*d, z), (*d, high), (*a, high)], [(*c, z), (*b, z), (*b, high), (*c, high)], [(*a, high), (*d, high), (*c, high), (*b, high)]], tint=tint)
    pane(m, place, x0, wall, x1, high, (x0, z - .5, x1, high), y1, .95)
    box(m, "led", (x0 + .1, y0 + .03, top - .05), (x1 - .1, y0 + .08, top - .01), bevel=0, tint="#fff1d6")


def frontage(w=5.6, h=2.55, **how):
    return Opening(w, h, _shopfront, **how)


def _shopfront(m, w, h, door=.5, double=False, wide=None, trim="white", **how):
    wide = wide or (1.7 if double else .95)
    shopfront.front(m, w, h, door=door, double=double, wide=wide, trim=trim, **how)
    _cheeks(m, (door - .5) * (w - wide), wide, h, trim)


def _cheeks(m, x, wide, h, trim):
    """A thin board on each side of the doorway in a shop front: there the cheeks of the door and of the pane beside it lie in one plane, back to back."""
    for s in (-1, 1):
        at = x + s * wide / 2
        box(m, "gloss", (at - .003, -.002, 0), (at + .003, .13, h), bevel=0, hide="fbt", tint=trim)


def _folds(m, w, h, tint, bent, up, pitch):
    """The sheet of a roller shutter, from the box over it down to where it stopped."""
    n, xs = max(2, round((h - .3 - up) / pitch)) * 2, np.linspace(-1, 1, 5 if bent else 2) * (w / 2 - .05)
    push = lambda x, z: bent * max(0., x / w + .5 - .35) * max(0., 1 - (z - up) / (h * .5)) ** 1.5
    net = np.array([[(x, .1 - .02 * (k % 2) - push(x, z) * 1.4, z + push(x, z) * .55) for x in xs] for k, z in enumerate(np.linspace(h - .28, up + .05, n + 1))])[::-1]
    for a, b in zip(net, net[1:]):
        m.quads("gloss", [[a[j], a[j + 1], b[j + 1], b[j]] for j in range(len(xs) - 1)], tint=tint, vary=.04)


def rolled(w=2.8, h=2.5, tint="grey", trim="grey", bent=0., up=0., pitch=.095, room="boxes"):
    """A roller shutter that is down, or stopped at the height up with a dark store behind it, its slats as folds in one sheet. bent: how far somebody has forced a
    lower corner. 200 triangles."""
    def draw(m, w, h):
        walls.reveals(m, [(-w / 2, 0, w / 2, h)], .16, "stucco", trim)
        _folds(m, w, h, tint, bent, up, pitch)
        if up:
            pane(m, sight(m, room, w, h), -w / 2, 0, w / 2, h, (-w / 2, 0, w / 2, h), .17, .5)
        elif bent:
            m.quads("dark", [[(-w / 2, .17, 0), (w / 2, .17, 0), (w / 2, .17, h), (-w / 2, .17, h)]])
        box(m, "steel", (-w / 2 - .04, -.1, h - .3), (w / 2 + .04, .12, h + .02), bevel=.02, cut=1.4, hide="f", tint=trim)
        for s in (-1, 1):
            box(m, "steel", (*sorted((s * w / 2, s * (w / 2 - .07)))[:1], .02, 0), (sorted((s * w / 2, s * (w / 2 - .07)))[1], .14, h - .3), bevel=0, hide="bt", tint=trim)
        for x, y, z in [] if bent else [(s * w * .28, .07, up + .05) for s in (-1, 1)]:
            box(m, "brass", (x - .035, y - .03, z - .02), (x + .035, y, z + .06), bevel=.008)
        stain(m, "rustrun", m.rnd(-.2, .2) * w, h * .62, w * .6, h * .3 if bent else h * .5, .6, .08)
        if not bent:
            band(m, "splash", -w / 2 + .1, w / 2 - .1, up + .06, .6, .6, .081)
    return Opening(w, h, draw)


def servery(w=1.7, h=1.15, **how):
    """A hatch with a board to lean on. Its foot is the board's top."""
    return Opening(w, h, _servery, **how)


def _servery(m, w, h, tint="teal", trim="white", room="kitchen", flap=100., goods=("jar", "bottle"), out=.36, top="dark", deep=1.1):
    """An opening with a flap that is held up by two hooks, a counter on brackets, and a room with somebody's kettle in it. 400 triangles and the goods."""
    framing(trim, .09)(m, Window(w, h))
    walls.reveals(m, [(-w / 2, 0, w / 2, h)], .145, "gloss", trim)
    half = w / 2 + .25
    a, b, c, d = (-half, .14), (half, .14), (half, deep), (-half, deep)
    m.quads("smooth", [[(*a, -.3), (*d, -.3), (*d, h + .15), (*a, h + .15)], [(*c, -.3), (*b, -.3), (*b, h + .15), (*c, h + .15)],
                       [(*a, h + .15), (*d, h + .15), (*c, h + .15), (*b, h + .15)]], tint="tan")
    m.quads("smooth", [[(*a, -.3), (*b, -.3), (*c, -.3), (*d, -.3)]], tint="brown")
    m.quads("smooth", [[(q, .14, v0), (p, .14, v0), (p, .14, v1), (q, .14, v1)] for p, q, v0, v1 in (          # the inside of the shop's wall, all round the hatch
        (-half, -w / 2, -.3, h + .15), (w / 2, half, -.3, h + .15), (-w / 2, w / 2, h, h + .15), (-w / 2, w / 2, -.3, 0))], tint="tan")
    pane(m, sight(m, room, 2 * half, h + .45), -half, -.3, half, h + .15, (-half, -.3, half, h + .15), deep, .9)
    box(m, top, (-w / 2 - .1, -out, -.044), (w / 2 + .1, .3, .006), bevel=.01, cut=1.2)
    for x in (-w * .36, w * .36):
        beam(m, "gloss", (x, -.03, -.06), (x, -.03, -.06 - out), .05, .05, bevel=0, tint=trim)
        beam(m, "gloss", (x, -.03, -.05 - out * .8), (x, -out * .82, -.07), .045, .045, bevel=0, tint=trim)
    if goods:
        row(m, -w * .42, w * .42, .18, .004, goods, .25, 6, .3)
    if flap:
        with m.at(0, -.05, h + .1, tip=-flap):
            walls.planks(m, [(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)], tint=tint, wide=.18, thick=.02, age=.4)
            panel(m, "gloss", [(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)], y=.001, flip=True, upright=True, tint=trim)
            m.quads("gloss", [[(-w / 2, -.021, 0), (w / 2, -.021, 0), (w / 2, .001, 0), (-w / 2, .001, 0)], [(-w / 2, .001, -h), (w / 2, .001, -h), (w / 2, -.021, -h),
                              (-w / 2, -.021, -h)]], tint=tint)
            for z in (-.1, -h + .1):
                beam(m, "gloss", (-w / 2 + .05, .016, z), (w / 2 - .05, .016, z), .08, .024, up=(0, 1, 0), bevel=0, tint=trim)


def ticket(w=.72, h=.9, tint="#5b3a26", room=("counter", .3), trim="gold"):
    """A little window to buy something at, a grille over it and a shelf before it."""
    def draw(m, w, h):
        framing(tint, .08, .035)(m, Window(w, h))
        walls.reveals(m, [(-w / 2, 0, w / 2, h)], .1, "gloss", tint)
        pane(m, sight(m, room, w, h + .3), -w / 2, 0, w / 2, h, (-w / 2, -.2, w / 2, h + .1), .1, 1.)
        for x in np.linspace(-w / 2, w / 2, 7)[1:-1]:
            rod(m, "brass", (x, .03, .2), (x, .03, h), .007, 5, end="none", tint=trim)
        box(m, "brass", (-w / 2, .02, .18), (w / 2, .04, .21), bevel=0, tint=trim), box(m, "dark", (-w / 2 - .06, -.2, -.045), (w / 2 + .06, .08, .006), bevel=.008)
    return Opening(w, h, draw)


def breezeblocks(m, x0, x1, z0, z1, tint="white", size=.3, deep=.12, y=0., kind="diamond", back="dark", gap=.06):
    """A screen of pierced blocks, each of them a square with an opening that one sees the thickness of, and mortar between them. 32 triangles a block:
    screens.breeze has 260. kind: diamond, square or flat. What the rain has left is in the colour of the blocks, since a picture of it would hang before the holes."""
    nx, nz = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size))
    a, b = (x1 - x0) / nx, (z1 - z0) / nz
    hole = HOLES[kind]
    spots = np.array([(x0 + a * (i + .5), z0 + b * (k + .5)) for k in range(nz) for i in range(nx)])
    edge = np.array([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]) * (a - .008, b - .008)
    inner = np.array(hole) * (a, b)
    face, side, rim = _pierced(spots, edge, inner, deep)
    swap = lambda q: np.array(q)[..., [0, 2, 1]] + (0, y, 0)
    wet = m.dice.uniform(0, .34, nx)
    for ring in (swap(face), swap(side)):
        col = np.clip((ring[..., 0].mean(1) - x0) // a, 0, nx - 1).astype(int)[:, None]
        dirt = wet[col] * np.clip(1 - (z1 - ring[..., 2]) / 1.9, 0, 1) + np.repeat(m.dice.uniform(0, .07, nx * nz), 4)[:, None]
        m.quads("concrete", ring, tint=(light(tint) * (1 - dirt[..., None])).reshape(-1, 3))
    m.quads("concrete", swap(rim), tint=light(tint) * .8)
    lines = [(x0 + a * i - .016, x0 + a * i + .016, z0, z1) for i in range(1, nx)] + [(x0, x1, z0 + b * k - .016, z0 + b * k + .016) for k in range(1, nz)]
    m.quads("cement", [[(p, y + .006, u), (q, y + .006, u), (q, y + .006, v), (p, y + .006, v)] for p, q, u, v in lines], tint="#8f8b80")
    if back:
        m.quads(back, [[(x0, y + deep + gap, z0), (x1, y + deep + gap, z0), (x1, y + deep + gap, z1), (x0, y + deep + gap, z1)]])


def _pierced(spots, edge, inner, deep):
    """The fronts of such blocks, each a frame of four pieces that fall a little towards the hole, the four sides of each hole, and the edges round each block, which
    go down past the mortar."""
    face, side, rim = [], [], []
    for c in spots:
        o, i = edge + c, inner + c
        face += [[(*o[(k + 1) % 4], 0), (*i[(k + 1) % 4], .012), (*i[k], .012), (*o[k], 0)] for k in range(4)]
        side += [[(*i[k], .012), (*i[(k + 1) % 4], .012), (*i[(k + 1) % 4], deep), (*i[k], deep)] for k in range(4)]
        rim += [[(*o[(k + 1) % 4], 0), (*o[k], 0), (*o[k], .008), (*o[(k + 1) % 4], .008)] for k in range(4)]
    return face, side, rim


HOLES = dict(diamond=[(0, -.43), (.43, 0), (0, .43), (-.43, 0)], square=[(-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3)], flat=[(-.38, -.2), (.38, -.2), (.38, .2), (-.38, .2)])

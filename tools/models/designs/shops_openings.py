"""The windows, shutters and blocked doorways of the arcaded shops, all used like the workshop's own Window.

Those of the upper floors have frames with square edges, and shutters of plain boards here and there: from the street nobody sees the difference, and what
is saved stands in the shop windows, where one does look.
"""
import numpy as np

from parts import gardens
from parts.mouldings import face
from parts.rooms import cell, pane
from parts.shopfront import LINE, display
from parts.stone import Louvre
from parts.walls import planks, reveals
from parts.wear import band, stain
from parts.windows import Window, side_shutters, slats, surround
from shop.solids import beam, box, panel, plate

from .shops_wares import tiers


class Plain(Window):
    """A window for the upper floors, casement or sash, in a band of render or in whatever extra draws. A casement has 180 triangles, windows.Window 370."""

    skirt = 0.

    def draw(self, m):
        half, h = self.w / 2, self.h
        reveals(m, [(-half, 0, half, h)], self.deep + .02, "stucco", self.trim)
        self.place, self.tone = cell(m, self.room), m.rnd(.75, 1.)
        if self.case == "band":
            surround(m, self)
        if self.style == "sash":          # the upper one right behind the band: a crack between the two would show the house hollow
            self._leaf(m, -half, h * .5 - .02, half, h, .019), self._leaf(m, -half, 0, half, h * .5 + .02, .057)
        else:
            self._leaf(m, -half, 0, 0, h, .04), self._leaf(m, 0, 0, half, h, .04)
            box(m, "gloss", (-.025, .026, 0), (.025, .045, h), bevel=0, hide="ftb", tint=self.sash)
        if self.shutters:
            side_shutters(m, self)
        if self.extra:
            self.extra(m, self)
        for side in (-1, 1):
            if m.chance(self.age):
                stain(m, "drip", side * (half + self.wide * .7), -.06, .16, m.rnd(.4, .9), .5 * self.age)

    def _leaf(self, m, x0, z0, x1, z1, y, stile=.045, thick=.034):
        look = dict(bevel=0, tint=self.sash, vary=.02)
        a, b, c, d = x0 + stile, z0 + (self.skirt or .065), x1 - stile, z1 - .05
        upright = [(x0, a, y), (c, x1, y)] + [(x - .01, x + .01, y + .004) for x in np.linspace(a, c, self.panes[0] + 1)[1:-1]]
        across = [(z0, b, y), (d, z1, y)] + [(z - .01, z + .01, y + .005) for z in np.linspace(b, d, self.panes[1] + 1)[1:-1]]
        for p, q, out in upright:          # between the rails, which run the whole width: from below one sees the undersides of those, and no open ends
            box(m, "gloss", (p, out, b), (q, y + thick, d), hide="ftb", **look)
        for p, q, out in across:
            left, right = (x0, x1) if out == y else (a, c)
            box(m, "gloss", (left, out, p), (right, y + thick, q), hide="flr", **look)
        if self.skirt:
            box(m, "gloss", (a + .05, y - .012, z0 + .1), (c - .05, y, b - .05), hide="f", **look)
        self.glass(m, a, b, c, d, y + thick / 2 + .004)


class French(Plain):
    """A window down to the floor, through which one steps out: panes above, and below them a panel of wood, skirt high. 190 triangles."""

    def __init__(self, w=1.1, h=2.3, skirt=.5, panes=(1, 3), **how):
        super().__init__(w, h, "casement", panes, **{"case": "band", "wide": .13, "hood": None, "room": "hotel", **how})
        self.skirt = skirt


def lying(h, each=.52):
    """How a casement is divided: each of its leaves into panes that lie on top of one another, about so high. An upright down the middle of each leaf would
    make three bars beside each other, which look like those of a cell."""
    return 1, max(2, round(h / each))


def louvred(w=1., h=1.75, shade="bottle", kind="louvre", trim="white", panes=None, **how):
    """A window with open shutters. 630 triangles: for the front, and one or two of the others."""
    return Plain(w, h, "casement", panes or lying(h), trim, case="band", wide=.13, hood=None, shutters=kind, shade=shade, pitch=.07, **how)


class Slatted(Louvre):
    """A Louvre of timber whose slats stay between its stiles. Where they are far apart, its own stand out before and behind them, and from the side one looks in
    past their ends."""

    def _leaf(self, m, x, wide):
        c, t, mid = .075, .045, self.deep + .0225
        look = dict(up=(0, -1, 0), tint=self.tint, vary=.03, hide="b")
        for p in (x + c / 2, x + wide - c / 2):
            beam(m, "gloss", (p, mid, 0), (p, mid, self.h), c - .004, t, bevel=.006, **look)
        rails = [.06, self.h * .46, self.h - .05] if self.h > 1.3 else [.05, self.h - .05]
        for z in rails:
            beam(m, "gloss", (x + c - .012, mid, z), (x + wide - c + .012, mid, z), .1, t, bevel=.006, end="none", **look)
        for a, b in zip(rails, rails[1:]):
            slats(m, x + c - .006, x + wide - c + .006, a + .05, b - .05, self.tint, self.pitch, mid, t - .008, stuff="gloss")


def closed(w=1., h=1.7, shade="bottle", leaves=2, pitch=.1, **how):
    """The same with its shutters closed against the sun. 370 triangles."""
    return Slatted(w, h, shade, leaves=leaves, pitch=pitch, deep=.05, liner="white", **how)


def bare(w=1., h=1.7, trim="white", style="casement", panes=None, **how):
    """A window without shutters. 180 triangles."""
    return Plain(w, h, style, panes or (lying(h) if style == "casement" else (2, 1)), trim, case="band", wide=.13, hood=None, **how)


def sash(w=.95, h=1.4, panes=(2, 2), trim="white", **how):
    """One of the ground floor, where a player stands before it. 280 triangles."""
    return Window(w, h, "sash", panes, trim, case="band", wide=.12, hood=None, **how)


def boxed(w=.9, h=1.45, trim="white", **how):
    """A window in a frame of boards, for walls of boards. 120 triangles."""
    return Plain(w, h, "sash", (1, 1), trim, case="none", hood=None, extra=framing(trim), **how)


def brow(m, a, b, top, tint):
    """A strip under the bar over goods on show: the ceiling of such a window lies in the underside of that bar, and the two would flicker. And a sheet of light in
    that ceiling: with nothing but the tube behind the bar the lamp would hang right there after dark, and burn the frame white."""
    m.quads("gloss", [[(a, LINE + .004, top - .003), (a, LINE + .06, top - .003), (b, LINE + .06, top - .003), (b, LINE + .004, top - .003)]], tint=tint)
    m.quads("lamp", [[(a + .3, LINE + .36, top - .008), (a + .3, LINE + .54, top - .008), (b - .3, LINE + .54, top - .008), (b - .3, LINE + .36, top - .008)]], tint="white")


def showcase(m, w, h, transom=.42, metal=False, trim="teal", rows=(), cloth="oxblood", drape=None, **how):
    """shopfront.display with that strip, and with more goods on steps behind the first: rows as for shops_goods.tiers."""
    display(m, w, h, transom=transom, metal=metal, trim=trim, **how)
    wide = .05 if metal else .07
    if how.get("goods"):
        brow(m, .03 - w / 2, w / 2 - .03, h - transom - wide / 2 if transom else h - wide, trim)
    if rows:
        tiers(m, .1 - w / 2, w / 2 - .1, how.get("riser", .5) + .051, rows, cloth, drape)


def framing(tint, wide=.1, out=.03):
    """Boards round an opening, as a window's extra: sides, a head with its drip cap, a sill. 60 triangles, windows.casing has 240."""
    def draw(m, u):
        half = u.w / 2
        for x0, x1, z0, z1, y in ((-half - wide, -half, 0, u.h, out), (half, half + wide, 0, u.h, out), (-half - wide - .01, half + wide + .01, u.h, u.h + wide * 1.1, out + .006),
                                  (-half - wide - .03, half + wide + .03, u.h + wide * 1.1, u.h + wide * 1.1 + .022, .07), (-half - wide - .03, half + wide + .03, -.05, 0, .09), (-half - wide, half + wide, -.13, -.05, .024)):
            box(m, "gloss", (x0, -y, z0), (x1, 0, z1), bevel=0, hide="f", tint=tint, vary=.03)
    return draw


def head(kind="shelf", tint="white"):
    """A shelf of stone over a window, or a small gable on it, as the window's extra. 60 to 110 triangles."""
    def draw(m, u):
        half, z = u.w / 2 + u.wide + .05, u.h + u.wide
        for z0, z1, out, more in ((0, .06, .07, -.03), (.06, .1, .13, .02)):
            box(m, "stone", (-half - more, -out, z + z0), (half + more, 0, z + z1), bevel=.008, hide="f", tint=tint)
        if kind == "peak":
            z, a, rise = z + .1, half + .02, .2 * u.w - .02
            plate(m, "stone", [(-half, z), (half, z), (0, z + rise)], .05, y=-.05, back=False, tint=tint)
            plate(m, "stone", [(-a, z), (.17 - a, z), (0, z + rise * (1 - .17 / a)), (a - .17, z), (a, z), (a, z + .05), (0, z + .05 + rise), (-a, z + .05)], .12, y=-.12, back=False, tint=tint)
    return draw


def planted(tint="bottle", flowers="geranium"):
    """A box of flowers under a window, as its extra. 170 triangles."""
    def draw(m, u):
        with m.at(0, -.02, -.04):
            gardens.window_box(m, u.w * .95, flowers, tint, plain=True)
    return draw


def both(*extras):
    """Several extras for one opening."""
    def draw(m, u):
        for e in extras:
            e(m, u)
    return draw


class Boarded:
    """An opening closed with two leaves of boards on battens, as on a warehouse. 100 triangles, stone.Louvre has 370."""

    hole = Window.hole

    def __init__(self, w=1., h=1.7, tint="bottle", leaves=2, deep=.05):
        self.w, self.h, self.tint, self.leaves, self.deep = w, h, tint, leaves, deep

    def draw(self, m):
        half, y, wide = self.w / 2, self.deep, self.w / self.leaves
        reveals(m, [(-half, 0, half, self.h)], y + .04, "stone", "white"), face(m, "dark", -half, 0, half, self.h, y + .035, tint="black")
        for k in range(self.leaves):
            x0, x1 = -half + k * wide + .006, -half + (k + 1) * wide - .006
            stops = np.linspace(x0, x1, 4) + (0, m.rnd(-.02, .02), m.rnd(-.02, .02), 0)
            for a, b in zip(stops, stops[1:]):
                box(m, "gloss", (a + .003, y + m.rnd(0, .004), .01), (b - .003, y + .03, self.h - .01), bevel=0, hide="tbf", cut=1.2, tint=self.tint, vary=.07)
            for z in (.2, self.h - .3):
                box(m, "gloss", (x0 + .03, y - .024, z), (x1 - .03, y, z + .1), bevel=0, hide="f", tint=self.tint, vary=.05)
            box(m, "iron", (x1 - .1 if k == 0 else x0 + .04, y - .03, self.h * .5), (x1 - .04 if k == 0 else x0 + .1, y, self.h * .5 + .1), bevel=0, hide="f", tint="charcoal")


def jalousie(w, h, room="poor", trim="silver", **how):
    """Glass slats in a metal frame, cranked open. windows.Window has them too, but without undersides, and from the street those are what one sees."""
    return Window(w, h, "fixed", (1, 1), trim=trim, room=room, extra=_slats, **{"case": "none", "hood": None, **how})


def _slats(m, u):
    w, out, up = u.w / 2 - .045, .05, m.rnd(.075, .1)
    for z in np.arange(.05, u.h - .1, .1):
        pane(m, u.place, -w, z, w, z + up, (-u.w / 2, 0, u.w / 2, u.h), -.012, u.tone * m.rnd(.85, 1.15), out)
        m.quads("plastic", [[(-w, -.012, z - .002), (-w, out - .012, z + up - .002), (w, out - .012, z + up - .002), (w, -.012, z - .002)]], tint="#26332f")
        m.quads("plastic", [[(-w, -.012, z - .002), (w, -.012, z - .002), (w, -.012, z + .005), (-w, -.012, z + .005)]], tint="#86a79b")


def gates(tint="bottle"):
    """Two leaves of planks strapped with iron and barred from outside, as the fillin of an Arch: where a merchant's barrels go in. 500 triangles."""
    def draw(m, u):
        half = u.w / 2
        outline = [(half, .03), *u.line(), (-half, .03)]
        with m.at(0, u.deep):
            panel(m, "dark", outline, y=-.002, cut=2., tint="black")
            planks(m, outline, tint=tint, wide=.2, thick=.035, stuff="paint", age=.55, cut=1.3)
            box(m, "gloss", (-.045, -.056, .03), (.045, -.034, u.h - .03), bevel=0, hide="fb", cut=1.2, tint=tint)
            for s in (-1, 1):
                for z in (.38, u.spring):
                    beam(m, "iron", (s * (half - .02), -.041, z), (s * half * .2, -.041, z), .07, .01, up=(0, -1, 0), bevel=0, hide="b", tint="charcoal")
                box(m, "iron", *np.sort([(s * half * .52, -.1, 1.1), (s * half * .6, -.036, 1.3)], 0), bevel=0, hide="f", tint="charcoal")
            beam(m, "varnish", (-half * .72, -.07, 1.2), (half * .72, -.07, 1.2), .05, .11, bevel=.006, tint="umber")
            box(m, "stone", (-half - .1, -u.deep - .1, -.2), (half + .1, 0, .035), bevel=.014, hide="bf", tint="stone")
        band(m, "splash", -half, half, .04, .7, .7, u.deep - .04)
    return draw


def walled(behind="oldbrick", tone="#c8a48c"):
    """What a doorway has been walled up with, as the fillin of an Arch."""
    def draw(m, u):
        half = u.w / 2
        panel(m, behind, [(half, 0), *u.line(), (-half, 0)], y=u.deep, cut=.6, tint=tone)
        band(m, "splash", -half, half, 0, .8, .8, u.deep), band(m, "streaks", -half * .8, half * .8, u.h - .2, 1.2, .6, u.deep), stain(m, "moss", -half * .5, .5, .9, 1., .7, u.deep)
    return draw


def blind(tone, unit=None, z=1.1, paint=None):
    """The fillin of an Arch that never was open, in render: with a window in it, or with something painted on it."""
    def draw(m, u):
        half = u.w / 2
        panel(m, "stucco", [(half, 0), *u.line(), (-half, 0)], [unit.hole(0, z)] if unit else [], y=u.deep, cut=1., tint=tone)
        band(m, "splash", -half, half, 0, .9, .6, u.deep), band(m, "streaks", -half * .8, half * .8, u.h - .25, 1.1, .3, u.deep)
        if unit:
            with m.at(0, u.deep, z):
                unit.draw(m)
        if paint:
            with m.at(0, u.deep, 0):
                paint(m, u)
    return draw

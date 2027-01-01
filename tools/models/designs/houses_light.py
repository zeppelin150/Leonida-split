"""Lighter forms of shared parts, for houses that stand on the islands by the hundred: fewer edges where nobody comes near enough to miss them."""
import math

import numpy as np

from parts import porch, roofs
from parts.doors import Door
from parts.rooms import cell, pane
from parts.walls import reveals
from parts.windows import Window, slats
from shop.mesh import unit
from shop.solids import beam, box, lathe, plate, post, rod

from . import houses_worn as worn


class Light(Window):
    """The shared window in a lighter form: 110 triangles, 330 with a propped shutter, 390 with a pair of louvred ones. soft rounds the edges of its
    boards a little, for windows that people walk past. shutters: louvre, board or panel for a pair, bahama (louvred) or flap (boards) for one leaf hung
    from the head."""

    def __init__(self, w, h, soft=0., **rest):
        super().__init__(w, h, **rest)
        self.soft = soft

    def draw(self, m):
        w, h, c = self.w / 2, self.h, self.wide
        reveals(m, [(-w, 0, w, h)], .09, "gloss", self.trim)
        self.place, self.tone = cell(m, self.room), m.rnd(.75, 1.)
        self.glass(m, -w, 0, w, h, .07)
        trim = dict(tint=self.trim, vary=.04, bevel=self.soft)
        for s in (-1, 1):
            _stick(m, (s * (w + c / 2 - .008), 0), (s * (w + c / 2 - .008), h), c, -.018, .036, **trim)
        _stick(m, (-w - c - .01, h + c * .55 - .008), (w + c + .01, h + c * .55 - .008), c * 1.1, -.022, .044, **trim)            # over the lining's edge, like the sides
        _stick(m, (-w - c - .04, -.024), (w + c + .04, -.024), .055, -.045, .11, **trim)
        worn.window(m, w, c, self.age, self.shutters not in ("louvre", "board", "panel"))
        (_slatted if self.style == "jalousie" else _sashed)(m, self, w, h)
        if self.shutters:
            (_propped if self.shutters in ("bahama", "flap") else _folded)(m, self)
        if self.extra:
            self.extra(m, self)


def _sashed(m, u, w, h):
    """The frames in a window: two sashes, one over the other, or sliding leaves side by side."""
    sash, two = dict(tint=u.sash, vary=.03), u.style == "sash"
    for s in (-1, 1):
        _stick(m, (s * (w - .025), 0), (s * (w - .025), h), .05, .05, .04, **sash)
    for z, high in ((.04, .08), (h * .5, .05), (h - .025, .05)) if two else ((.025, .05), (h - .025, .05)):
        _stick(m, (-w + .05, z), (w - .05, z), high, .05, .038, **sash)
    for k in range(1, u.panes[0]):
        x = w * (2 * k / u.panes[0] - 1)
        _stick(m, (x, .05), (x, h - .05), .022 if two else .05, .052, .03, **sash)


def _slatted(m, u, w, h):
    """Glass slats cranked open in a metal frame, as in the kitchens and bathrooms here."""
    for s in (-1, 1):
        _stick(m, (s * (w - .015), 0), (s * (w - .015), h), .03, .04, .05, tint="silver")
    count, tip = round(h / .125), math.radians(m.rnd(20, 38))
    out, up = .125 * math.sin(tip), .125 * math.cos(tip)
    for k in range(count):
        z = .012 + k * (h - .02) / count
        pane(m, u.place, -w + .03, z, w - .03, min(z + up, h), (-w, 0, w, h), .03 - out / 2, u.tone * m.rnd(.85, 1.1), out)
        m.quads("plastic", [[(-w + .03, .037 - out / 2, z), (w - .03, .037 - out / 2, z), (w - .03, .03 - out / 2, z), (-w + .03, .03 - out / 2, z)]], tint="haint")


class Kitchen(Door):
    """A back door in a light form, 180 triangles where the shared ones take 600: glass above and a panel below, or boards on ledges."""

    def draw(self, m):
        w, h, c = self.w / 2, self.h, self.wide
        reveals(m, [(-w, 0, w, h)], .1, "gloss", self.trim, sides="lrt")
        self.place, self.tone = cell(m, self.room), m.rnd(.75, 1.)
        for s in (-1, 1):
            _stick(m, (s * (w + c / 2 - .008), -.05), (s * (w + c / 2 - .008), h), c, -.018, .036, tint=self.trim, vary=.04)
        _stick(m, (-w - c - .01, h + c * .55), (w + c + .01, h + c * .55), c * 1.1, -.022, .044, tint=self.trim, vary=.04)
        beam(m, "dock", (-w - .04, .015, -.012), (w + .04, .015, -.012), .17, .05, up=(0, 0, 1), bevel=0, hide="b")
        look = dict(tint=self.tint, vary=.05)
        (self._boarded if self.kind == "plank" else self._glazed)(m, w, h, look)
        with m.at(w - .07, .02, 1., tip=90):
            lathe(m, "brass", [(.026, 0), (.012, .01), (.012, .035), (.028, .05), (0, .068)], seg=7, limit=60, tint="gold")

    def _glazed(self, m, w, h, look):
        for s in (-1, 1):
            _stick(m, (s * (w - .055), .02), (s * (w - .055), h - .005), .11, .045, .05, **look)
        for z, high in ((.12, .2), (.95, .14), (h - .065, .12)):
            _stick(m, (-w + .11, z), (w - .11, z), high, .046, .048, **look)
        m.quads("gloss", [[(-w + .1, .058, .2), (w - .1, .058, .2), (w - .1, .058, .9), (-w + .1, .058, .9)]], tint=self.tint)
        self.glass(m, -w + .1, 1., w - .1, h - .1, .06)
        _stick(m, (0, 1.), (0, h - .1), .028, .05, .03, **look)
        _stick(m, (-w + .1, 1.52), (w - .1, 1.52), .028, .05, .03, **look)

    def _boarded(self, m, w, h, look):
        m.quads("dark", [[(-w, .088, 0), (w, .088, 0), (w, .088, h), (-w, .088, h)]], tint="charcoal")       # what one sees between the boards
        count = max(4, round(2 * w / .17))
        for k in range(count):
            x = w * (2 * (k + .5) / count - 1)
            _stick(m, (x, .02), (x, h - .008), 2 * w / count - .006, .05 + m.rnd(0, .003), .03, **look)
        for z in (.3, h - .35):
            _stick(m, (-w + .03, z), (w - .03, z), .13, .026, .026, **look)
            _stick(m, (-w + .02, z + .01), (-w + .5, z + .01), .035, .01, .01, tint="charcoal")


def seal(m, u):
    """For a front door's extra: the dark behind the cracks round its leaves, and a strip over the gap under the light above them."""
    w, y = u.w / 2, u.deep + .012
    m.quads("dark", [[(-w, y, 0), (w, y, 0), (w, y, u.tall), (-w, y, u.tall)]], tint="black")
    if u.transom:
        beam(m, "gloss", (-w, .02, u.tall - .002), (w, .02, u.tall - .002), .03, .03, up=(0, -1, 0), bevel=0, hide="b", tint=u.trim)


def _stick(m, a, b, wide, y, deep, bevel=0., **look):
    """A flat board in a window's own frame, from a to b (x, z), without its back."""
    beam(m, "gloss", (a[0], y, a[1]), (b[0], y, b[1]), wide, deep, up=(0, -1, 0), bevel=bevel, cut=3, hide="b", **look)


def _heads(m, w, h, tint):
    """The heads of a leaf's two uprights, which one sees where it leans somewhere."""
    m.quads("gloss", [[(x, -.032, h), (x + .05, -.032, h), (x + .05, 0, h), (x, 0, h)] for x in (0, w - .05)], tint=tint)


def _shut(m, w, h, tint):
    """A leaf closed at the back, for whoever looks at it from the end of the porch."""
    back, inner = (0, w, .008, h - .004, 0), (w - .02, .02, .02, h - .02, -.004)
    m.quads("gloss", [[(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)] for x0, x1, z0, z1, y in (back, inner)], tint=tint)


def leaf(m, w, h, tint, pitch, both):
    """A louvred leaf on its foot, its left edge at 0."""
    look = dict(up=(0, -1, 0), bevel=0, cut=3, hide="" if both else "b", tint=tint, vary=.05)
    for x in (.025, w - .025):
        beam(m, "gloss", (x, -.016, 0), (x, -.016, h), .05, .032, **look)
    rails = (.04, h * .55, h - .03)
    for z in rails:
        beam(m, "gloss", (.05, -.016, z), (w - .05, -.016, z), .07, .029, end="none", **look)
    for a, b in zip(rails, rails[1:]):
        slats(m, .05, w - .05, a + .035, b - .035, tint, pitch, y=-.0135, deep=.038, back=both, stop=None if both else -.0045)
    (_heads if both else _shut)(m, w, h, tint)


def boarded(m, w, h, tint, *_):
    """A leaf of upright boards on two ledges, with a brace between them: 70 triangles for one of a pair."""
    count, look = max(2, round(w / .155)), dict(up=(0, -1, 0), bevel=0, cut=3, tint=tint)
    for k in range(count):
        x = w * (k + .5) / count
        beam(m, "paint", (x, -.011, 0), (x, -.011, h), w / count - .005, .022, vary=.08, **look)
    for a, b, wide, deep in (((.02, .15), (w - .02, .15), .1, .02), ((.02, .85), (w - .02, .85), .1, .02), ((.05, .2), (w - .05, .8), .085, .013)):
        beam(m, "paint", (a[0], -.022 - deep / 2, h * a[1]), (b[0], -.022 - deep / 2, h * b[1]), wide, deep, hide="b", vary=.05, **look)


def panelled(m, w, h, tint, *_):
    """A leaf with two sunk panels and a raised field in each, as the smarter houses have: 90 triangles."""
    look = dict(up=(0, -1, 0), bevel=0, cut=3, tint=tint, vary=.04)
    for x in (.035, w - .035):
        beam(m, "gloss", (x, -.016, 0), (x, -.016, h), .07, .032, **look)
    for z, high in ((.06, .12), (h * .42, .1), (h - .045, .09)):
        beam(m, "gloss", (.07, -.016, z), (w - .07, -.016, z), high, .029, end="none", **look)
    for a, b in ((.12, h * .42 - .05), (h * .42 + .05, h - .09)):
        m.quads("gloss", [[(x1, y, a), (x0, y, a), (x0, y, b), (x1, y, b)][::way] for x0, x1, y, way in ((.07, w - .07, -.004, 1), (.07, w - .07, -.012, -1))], tint=tint)
        box(m, "gloss", (.105, -.024, a + .035), (w - .105, -.012, b - .035), bevel=.004, hide="f", tint=tint)


LEAVES = dict(louvre=leaf, bahama=leaf, board=boarded, flap=boarded, panel=panelled)


def _propped(m, u):
    w, h, out = u.w + .16, u.h + .02, m.rnd(28, 42)
    with m.at(-w / 2, -.05, u.h + .05, tip=-out), m.at(0, 0, -h):
        LEAVES[u.shutters](m, w, h, u.shade, u.pitch * 1.3, True)
    a = math.radians(out)
    for x in (-w / 2 + .08, w / 2 - .08):
        beam(m, "steel", (x, -.03, .06), (x, -.06 - math.sin(a) * h * .9, u.h + .05 - math.cos(a) * h * .9), .014, .014, bevel=0, tint="silver")


def _folded(m, u):
    for s in (-1, 1):
        with m.at(s * (u.w / 2 + u.wide - .01), -.045, .01, turn=-m.rnd(1, 9) * s, lean=m.dice.normal(0, .6) * u.age, mirror=s < 0):
            LEAVES[u.shutters](m, u.w / 2 + .01, u.h - .02, u.shade, u.pitch * 1.2, False)


def turned(m, x, y, z0, z1, w, tint):
    """A turned post between two square blocks, in 190 triangles."""
    r, low, top = w / 2, z0 + 1.02, z1 - .4
    for a, b in ((z0, low), (top, z1)):
        post(m, "gloss", x, y, a, b, w, bevel=.005, tint=tint)
    h = top - low
    shape = [(r, 0), (r * .7, .03), (r * .97, .07), (r * .6, .12), (r * .92, h * .36), (r * .62, h - .17), (r * .95, h - .12), (r * .62, h - .07), (r, h)]
    lathe(m, "gloss", shape, x, y, low, 8, limit=60, tint=tint)


def scroll(m, x, y, z, out, size=.4, tint="white"):
    """A sawn bracket with one bite out of its bow, in 64 triangles."""
    s = size
    shape = [(0, 0), (0, -s), (s * .12, -s * 1.03), (s * .2, -s * .86), (s * .25, -s * .62), (s * .4, -s * .6), (s * .47, -s * .47), (s * .6, -s * .4), (s * .62, -s * .25),
             (s * .86, -s * .2), (s * 1.03, -s * .12), (s, 0)]
    with m.at(x, y, z, turn=math.degrees(math.atan2(out[1], out[0]))):
        plate(m, "gloss", np.array(shape), .04, y=-.02, limit=30, tint=tint, vary=.02)


def rafters(m, planes, over=.45, tint="white", gap=.8, hips=True, short=.1):
    """Rafter ends under the eaves of slopes that were laid with open_=False. Each is as long as over, or ends short of the ridge, hip or wall it runs up to."""
    for p in planes:
        a, b, n = np.asarray(p[0], float), np.asarray(p[1], float), roofs.normal(p)
        long, slope, edge = math.dist(a, b), math.hypot(*n[:2]) / n[2], .35 if hips else .1
        way = (b - a) / long
        back = np.array([-way[1], way[0], 0])
        for s in np.linspace(edge, long - edge, max(2, round(long / gap) + 1)):
            foot = a + way * s - (0, 0, .085)
            far = min(over + .06, _reach(p, foot, back) - short)
            beam(m, "paint", foot + back * .035 + (0, 0, .035 * slope), foot + back * far + (0, 0, far * slope), .05, .1, bevel=0, tint=tint, vary=.05)


def _reach(plane, foot, way):
    """How far it is from foot, which lies on a slope's eave, to where the slope ends in the direction way, seen from above."""
    ends = np.asarray(plane, float)[:, :2]
    a, side = ends - foot[:2], np.roll(ends, -1, 0) - ends
    across = way[0] * side[:, 1] - way[1] * side[:, 0]
    far = (a[:, 0] * side[:, 1] - a[:, 1] * side[:, 0]) / np.where(np.abs(across) < 1e-6, np.inf, across)
    return far[far > .01].min()


def boards(m, x0, y0, x1, y1, z, run="y", tint=None, wide=.17, age=.5, worn=None):
    """Floor boards with real gaps between them, their tops at z and nothing under them. run is the way they lie. worn makes it a painted floor, as most
    porches have, and tells where people walk: (share of the boards that show bare wood, how far from the middle)."""
    lay = run == "y"
    a0, a1, b0, b1 = (x0, x1, y0, y1) if lay else (y0, y1, x0, x1)
    count = max(1, round((a1 - a0) / wide))
    step = (a1 - a0) / count
    for k in range(count):
        c, lift = a0 + (k + .5) * step, z - .018 + m.dice.normal(0, .0015) - m.rnd(0, .007) * m.chance(age * .25)
        ends = [(c, v + m.rnd(-.006, .004), lift) if lay else (v, c, lift) for v in (b0, b1)]
        beam(m, "paint" if worn else "dock", *ends, step - .007, .036, up=(0, 0, 1), bevel=0, cut=2.3, hide="s", tint=tint, vary=.09)
        if worn and abs(c) < worn[1] and m.chance(worn[0]):
            walked_on(m, *ends, step - .007, .018)


def walked_on(m, a, b, wide, lift):
    """Somewhere between its ends a and b the paint has gone from a board that people step on. lift is how far its top is above them. 6 triangles."""
    a, b, much = np.array(a), np.array(b), m.dice.uniform(.56, .84, (2, 2))
    side, (p, q) = unit(np.cross(b - a, (0, 0, 1))) * (wide / 2 - .004), sorted(m.dice.uniform(.04, .96, 2))
    line = a + (b - a) * np.array([[p], [.72 * p + .28 * q], [.28 * p + .72 * q], [q]]) + (0, 0, lift + .003)
    far = np.linalg.norm(line - line[0], axis=1)
    uv = np.stack(np.broadcast_arrays(far, [[0], [wide]]), -1) + m.dice.uniform(0, 5, 2)
    m.grid("chips", np.array([line + side, line - side]), uv=uv, fade=np.pad(much, ((0, 0), (1, 1)), constant_values=.4).ravel())


# rails --------------------------------------------------------------------------------------------------------

def rail(m, a, b, style="picket", tint="white", top=None, z=.7, high=.95, lost=()):
    """A railing between two posts at a and b (x, y), on a floor at z. style: picket, pairs, fiddle (sawn boards), cross, chinese, rays or planks.
    ship is three pipes. top paints the handrail, and lost are the numbers of the uprights that have gone."""
    a, b = np.array([*a, z], float), np.array([*b, z], float)
    low, up = .13, high - .05
    beam(m, "gloss", a + (0, 0, high - .025), b + (0, 0, high - .025), .1, .05, bevel=.008, cut=3, tint=top or tint, vary=.03)
    beam(m, "gloss", a + (0, 0, low - .03), b + (0, 0, low - .03), .045, .06, bevel=0, cut=3, tint=tint)
    RAILS[style](m, a + (0, 0, low), b + (0, 0, low), up - low, tint, lost)


def _bar(m, p, q, tint, wide=.034, deep=.034, way=None):
    beam(m, "gloss", p, q, wide, deep, up=way, bevel=0, end="none", cut=3, tint=tint, vary=.05)


def _pickets(gap, pair=0.):
    """Square uprights so far apart, or two by two with pair between the two."""
    def draw(m, a, b, h, tint, lost):
        long = math.dist(a, b)
        way, count = (b - a) / long, max(1, round(long / gap))
        for k in range(count):
            for off in (-pair / 2, pair / 2) if pair else (0,):
                p = a + (b - a) * (k + .5) / count + way * off
                if k not in lost:
                    _bar(m, p, p + (0, 0, h), tint, way=way)
    return draw


def _fiddle(m, a, b, h, tint, lost):
    """Flat boards sawn to the outline of a fiddle, as on the old Conch houses."""
    long, turn = math.dist(a, b), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    count = max(1, round(long / .18))
    half = [(.077, 0), (.034, h * .24), (.074, h * .45), (.03, h * .7), (.077, h * .9), (.077, h)]
    shape = np.array(half + [(-x, z) for x, z in half[::-1]])
    for k in range(count):
        with m.at(*(a + (b - a) * (k + .5) / count), turn=turn):
            plate(m, "gloss", shape, .02, y=-.01, tint=tint, vary=.04)


def _panels(shape, wide):
    """Panels about so wide with a figure of bars in each; shape lists the bars as x0, z0, x1, z1 from 0 to 1 and then how much thinner than the
    thickest a bar is, in steps of 3 mm a side, because bars that cross in one plane flicker."""
    def draw(m, a, b, h, tint, lost):
        count = max(1, round(math.dist(a, b) / wide))
        for k in range(count):
            p, way = a + (b - a) * k / count, (b - a) / count
            out = np.cross(way, (0, 0, 1.)) / math.hypot(*way[:2])
            for x0, z0, x1, z1, thin in shape + ([(0, 0, 0, 1, -1)] if k else []):
                _bar(m, p + way * x0 + (0, 0, h * z0), p + way * x1 + (0, 0, h * z1), tint, .034, .038 - .006 * thin, out)
    return draw


def _planks(m, a, b, h, tint, lost):
    for k in range(4):
        beam(m, "paint", a + (0, 0, h * (k + .5) / 4), b + (0, 0, h * (k + .5) / 4), .024, h / 4 - .035, bevel=0, cut=3, tint=tint, vary=.07)


def _ship(m, a, b, h, tint, lost):
    """Three pipes between stanchions, as round a ship's bridge."""
    for t in (.16, .45, .74):
        rod(m, "steel", a + (0, 0, h * t), b + (0, 0, h * t), .015, 6, end="none", tint=tint)
    count = max(1, round(math.dist(a, b) / 1.05))
    for k in range(1, count):
        rod(m, "steel", a + (b - a) * k / count, a + (b - a) * k / count + (0, 0, h), .019, 6, end="none", tint=tint)


CHINESE = [(.14, .2, .86, .2, 0), (.14, .8, .86, .8, 1), (.14, .2, .14, .8, 2), (.86, .2, .86, .8, 3), (0, 0, .14, .2, 1), (1, 0, .86, .2, 2), (0, 1, .14, .8, 3), (1, 1, .86, .8, 0),
           (.14, .5, .5, .8, 0), (.5, .8, .86, .5, 2), (.86, .5, .5, .2, 1), (.5, .2, .14, .5, 3)]
DIAMOND = [(0, .5, .5, 1, 0), (.5, 1, 1, .5, 1), (1, .5, .5, 0, 0), (.5, 0, 0, .5, 1)]
RAYS = [(.5, 0, x, z, k % 4) for k, (x, z) in enumerate(((0, .05), (0, .5), (0, .98), (.25, 1), (.5, 1), (.75, 1), (1, .98), (1, .5), (1, .05)))]
RAILS = dict(picket=_pickets(.13), pairs=_pickets(.24, .075), fiddle=_fiddle, cross=_panels([(0, 0, 1, 1, 0), (0, 1, 1, 0, 1)], .95), chinese=_panels(CHINESE, 1.1), diamond=_panels(DIAMOND, .7),
             rays=_panels(RAYS, 1.2), planks=_planks, ship=_ship)


# posts and floors ---------------------------------------------------------------------------------------------

def round_column(m, x, y, z0, z1, w, tint):
    """A round column that swells a little on its way up, with a square foot and head: 260 triangles."""
    r, h = w / 2, z1 - z0
    for a, b, k in ((0, .06, 1.3), (h - .05, h, 1.32)):
        box(m, "gloss", (x - r * k, y - r * k, z0 + a), (x + r * k, y + r * k, z0 + b), bevel=.006, tint=tint)
    shape = [(r * 1.2, .06), (r * 1.2, .1), (r, .135), (r * 1.01, h * .35), (r * .84, h - .17), (r * .98, h - .145), (r * .84, h - .12), (r * 1.18, h - .05)]
    lathe(m, "gloss", shape, x, y, z0, 12, limit=50, tint=tint)


def column(m, x, y, z0, z1, style, w, tint):
    """A porch post: turned and round ones in the lighter form, the others as they come."""
    if style in ("turned", "round"):
        return (turned if style == "turned" else round_column)(m, x, y, z0, z1, w, tint)
    return porch.column(m, x, y, z0, z1, style, w, tint)


def bracket(m, x, y, z, out, size, style, tint):
    """A bracket: scroll in the lighter form, the others as they come."""
    if style == "scroll":
        return scroll(m, x, y, z, out, size, tint)
    return porch.bracket(m, x, y, z, out, size, style, tint)


def grille(m, x, z, w=.44, h=.2, tint="charcoal", frame="chalk"):
    """An iron vent in a foundation wall, in the wall's own frame: 50 triangles where the shared one takes 170."""
    m.quads("dark", [[(x - w / 2, -.003, z - h / 2), (x + w / 2, -.003, z - h / 2), (x + w / 2, -.003, z + h / 2), (x - w / 2, -.003, z + h / 2)]], tint="black")
    for s in (-1, 1):
        beam(m, "concrete", (x - w / 2 - .03, -.012, z + s * h / 2), (x + w / 2 + .03, -.012, z + s * h / 2), .03, .045, bevel=0, hide="f", tint=frame)
    for k in range(5):
        cx = x + w * ((k + .5) / 5 - .5)
        beam(m, "iron", (cx, -.014, z - h / 2), (cx, -.014, z + h / 2), .012, .012, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=tint)


def corner(m, x, z0, z1, side, tint, age, wide=.11):
    """A corner board on a wall's face, its outer edge at x, with the paint gone from its foot."""
    mid = x + side * (wide / 2 - .012)
    beam(m, "paint", (mid, -.016, z0), (mid, -.016, z1), wide + .024, .034, up=(0, -1, 0), bevel=.005, cut=2, tint=tint)              # a lower roof lets one see its back
    worn.corner(m, mid, -.033, z0, z1, wide + .01, age)

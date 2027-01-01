"""Windows, shutters and what hangs on them. Drawn about the middle of the opening's foot: x along, z up, outside is -y."""
import math

import numpy as np

from shop.colour import shade as darker, tint as light
from shop.outline import circle, creased
from shop.solids import beam, box, extrude, plate, rod, sweep, tube

from .mouldings import blocks
from .rooms import cell, glimpse, pane
from .walls import reveals
from .wear import stain

LAP = .004          # how far a stick runs on behind the softened edge of what it meets; if it stops at the edge, light shows in the joint

class Window:
    """A window in its casing. 340 triangles, plain 130; with a pair of louvred shutters 790, plain 320.

    style: sash, casement, slider, fixed, jalousie. panes: how each sash is divided, across and up.
    case: wood, band (a raised stucco surround), or none. shutters: None, louvre, board, bahama.
    room: what is behind (see rooms.py). through: real see-through glass instead, for buildings you can walk into.
    pitch: how far apart a shutter's slats are; .07 is enough for upper floors and the far side of a house.
    plain: the same window with square edges, for upper floors, ends and backs, and wherever windows stand by the dozen.
    stuff: what the casing is made of, if not painted wood or render: a band of steel makes a metal frame.
    shut: which of its two shutters are closed, "l", "r" or "lr". With both closed no window is drawn behind them: 620 triangles, plain 260, of boards 550 and 180.
    """

    def __init__(self, w=.9, h=1.4, style="sash", panes=(2, 1), trim="white", sash=None, case="wood", wide=.1, hood="cap", shutters=None,
                 shade="teal", deep=.11, room="home", through=False, age=.4, extra=None, pitch=.042, plain=False, stuff=None, shut=""):
        self.w, self.h, self.style, self.panes, self.trim, self.sash, self.case = w, h, style, panes, trim, sash or trim, case
        self.wide, self.hood, self.shutters, self.shade, self.deep = wide, hood, shutters, shade, deep
        self.room, self.through, self.age, self.extra, self.pitch = room, through, age, extra, pitch
        self.plain, self.made, self.shut = plain, stuff, shut

    def hole(self, x, z):
        return x - self.w / 2, z, x + self.w / 2, z + self.h

    def draw(self, m):
        w, h = self.w, self.h
        reveals(m, [(-w / 2, 0, w / 2, h)], self.deep + .02, made(self), self.trim)
        self.place = None if self.through else glimpse(m, self.room, w, h)
        self.tone = m.rnd(.75, 1.)
        around(m, self)
        _inside(m, self)
        if self.shutters:
            dict(louvre=side_shutters, board=side_shutters, bahama=bahama)[self.shutters](m, self)
        if self.extra:
            self.extra(m, self)
        if self.age > .2:
            for side in (-1, 1):
                if m.chance(self.age):
                    stain(m, "drip", side * (w / 2 + self.wide * .7), -.06, .16, m.rnd(.4, .9), .5 * self.age, .0 if self.case != "wood" else -.022)

    def glass(self, m, x0, z0, x1, z1, y):
        if self.through:
            m.quads("glass", [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], tint=(.55, .68, .68), fade=.28)
        else:
            pane(m, self.place, x0, z0, x1, z1, (-self.w / 2, 0, self.w / 2, self.h), y, self.tone)


# surrounds ----------------------------------------------------------------------------------------------------

def made(u, usual=None):
    """What the frame of an opening is made of: what its maker asked for, or else paint on boards and render on a band."""
    return getattr(u, "made", None) or usual or ("gloss" if u.case == "wood" else "stucco")


def around(m, u, sill=True):
    """What goes round an opening, by its case: boards, a band of render with its sill, or nothing; with square edges if u is plain. Boards 160 triangles, plain 50; render
    70 and 30."""
    if u.case == "none":
        return
    if getattr(u, "plain", False):
        plain_case(m, u, sill or u.case == "band")
    elif u.case == "wood":
        casing(m, u, sill)
    else:
        surround(m, u)


def casing(m, u, sill=True):
    """Boards round an opening: sides, a head with a drip cap, and a sloping sill with an apron."""
    w, h, c, stuff, paint = u.w, u.h, u.wide, made(u, "gloss"), dict(tint=u.trim, vary=.03)
    for s in (-1, 1):                                                 # through a see-through window one sees their inner edges from behind
        beam(m, stuff, (s * (w / 2 + c / 2 - .008), -.018, 0), (s * (w / 2 + c / 2 - .008), -.018, h), c, .036, up=(0, -1, 0), bevel=.005, hide="s" if getattr(u, "through", False) else "bs", **paint)
    _laps(m, u, stuff, .008)
    half = w / 2 + c + .012
    beam(m, stuff, (-half, -.0205, h + c * .55), (half, -.0205, h + c * .55), c * 1.1, .041, up=(0, -1, 0), bevel=.005, hide="bs", **paint)
    if u.hood == "cap":
        beam(m, stuff, (-half - .02, -.034, h + c * 1.1 + .012), (half + .02, -.034, h + c * 1.1 + .012), .075, .022, bevel=.005, **paint)
    elif u.hood == "peak":
        peak(m, u, half)
    if sill:
        with m.at(0, -.03, -.022, tip=8):
            beam(m, stuff, (-half - .03, 0, 0), (half + .03, 0, 0), .19, .042, bevel=.008, **paint)
        beam(m, stuff, (-half + .03, -.0165, -.085), (half - .03, -.0165, -.085), .08, .033, up=(0, -1, 0), bevel=.004, hide="b", **paint)


def _laps(m, u, stuff, wide):
    """The backs of the side boards where they stand a little way into the opening, which one sees from a room, or past an open door."""
    a, b = u.w / 2 - wide, u.w / 2
    if not getattr(u, "through", False):          # there the whole boards have backs
        m.quads(stuff, [[(q, 0, 0), (p, 0, 0), (p, 0, u.h), (q, 0, u.h)] for p, q in ((-b, -a), (a, b))], tint=u.trim)


def peak(m, u, half):
    """A small gabled hood over the head."""
    foot, top = u.h + u.wide * 1.1, .13 + u.w * .12
    plate(m, "gloss", [(-half, foot), (half, foot), (0, foot + top)], .03, y=-.034, tint=u.trim, vary=.03)
    for s in (-1, 1):
        beam(m, "gloss", (s * (half + .05), -.05, foot + .002), (0, -.05, foot + top + .04), .11, .026, bevel=.004, tint=u.trim, vary=.03)


def surround(m, u):
    """A raised band of render, with a sill that throws off water. 70 triangles."""
    w, h, c = u.w, u.h, u.wide
    band = [(c, 0), (c, .026), (c - .01, .035), (.01, .035), (-.002, .026), (-.002, -.02)] + [(.002, -.02)] * bool(getattr(u, "through", False))          # just clear of the reveal, or it would flicker there
    sweep(m, made(u, "stucco"), band, [(w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h), (-w / 2, 0, 0)], up=(0, -1, 0), limit=50, ring_closed=False, tint=u.trim, vary=.03)
    sill = [(-.02, 0), (.08, 0), (.1, .012), (.1, .06), (.085, .075), (-.02, .088)]
    sweep(m, made(u, "stucco"), sill, [(-w / 2 - c - .04, 0, -.085), (w / 2 + c + .04, 0, -.085)], limit=50, tint=u.trim, vary=.03)


# what opens ---------------------------------------------------------------------------------------------------

def _inside(m, u):
    """What fills the opening; behind two closed shutters it is only the dark that shows in the joint between them."""
    if len(getattr(u, "shut", "")) > 1 and not u.through:
        pane(m, u.place, -u.w / 2, 0, u.w / 2, u.h, (-u.w / 2, 0, u.w / 2, u.h), .05, u.tone * .5)
    elif u.plain:
        _plain(m, u)
    else:
        dict(sash=_sashes, casement=_casement, slider=_slider, fixed=_fixed, jalousie=_jalousie)[u.style](m, u)


def leaf(m, u, x0, z0, x1, z1, y, bars=(1, 1), stile=.045, rail=.05, foot=None, thick=.034, back=None):
    """A glazed frame with glazing bars, glass a little way back. back draws it from behind too; see-through windows do so unasked."""
    both = getattr(u, "through", False) if back is None else back
    look, mid = dict(tint=u.sash, vary=.02, up=(0, -1, 0), hide="" if both else "b"), y + thick / 2
    foot = foot or rail
    a, b, c, d = x0 + stile, z0 + foot, x1 - stile, z1 - rail
    for x in (x0 + stile / 2, x1 - stile / 2):
        beam(m, "gloss", (x, mid, z0), (x, mid, z1), stile, thick, bevel=.004, **look)
    for z, high in ((z0 + foot / 2, foot), (z1 - rail / 2, rail)):
        beam(m, "gloss", (a - LAP, mid, z), (c + LAP, mid, z), high, thick - .002, bevel=.004, end="none", **look)
    for k in range(1, bars[0]):
        x = a + (c - a) * k / bars[0]
        beam(m, "gloss", (x, mid - .004, b - LAP), (x, mid - .004, d + LAP), .02, thick - .01, bevel=0, end="none", **look)
    for k in range(1, bars[1]):
        z = b + (d - b) * k / bars[1]
        beam(m, "gloss", (a - LAP, mid - .0035, z), (c + LAP, mid - .0035, z), .02, thick - .013, bevel=0, end="none", **look)
    u.glass(m, a, b, c, d, mid + .004)


def _sashes(m, u):
    w, h = u.w / 2, u.h
    half = h * .5
    lift = m.rnd(.08, .3) * h if m.chance(.15) else 0.
    leaf(m, u, -w, half - .02, w, h, .03, u.panes)
    if lift:
        u.glass(m, -w, 0, w, lift + .03, .1)                                    # up behind the sash's foot, or one sees over it from below
    leaf(m, u, -w, lift, w, half + .02 + lift, .068, (u.panes[0] if u.panes[0] > 1 else 1, u.panes[1]), foot=.07)


def _casement(m, u):
    for s in (-1, 1):
        leaf(m, u, *sorted((0, s * u.w / 2))[:1], .0, sorted((0, s * u.w / 2))[1], u.h, .04, u.panes, foot=.07)
    beam(m, "gloss", (0, .035, 0), (0, .035, u.h), .05, .02, up=(0, -1, 0), bevel=.004, hide="b", tint=u.sash)


def _slider(m, u):
    w = u.w / 2
    leaf(m, u, -w, 0, .02, u.h, .03, u.panes, stile=.035, rail=.035)
    leaf(m, u, -.02, 0, w, u.h, .066, u.panes, stile=.035, rail=.035)


def _fixed(m, u):
    leaf(m, u, -u.w / 2, 0, u.w / 2, u.h, .04, u.panes)


def _jalousie(m, u, step=.1, edge=.003):
    """Glass slats in an aluminium frame, cranked open a little."""
    w, hide = u.w / 2, "" if u.through else "b"
    for x in (-w + .02, w - .02):
        beam(m, "zinc", (x, .05, 0), (x, .05, u.h), .04, .05, up=(0, -1, 0), bevel=edge, hide=hide)
    for z in (.015, u.h - .015):
        beam(m, "zinc", (-w + .04, .05, z), (w - .04, .05, z), .03, .05, up=(0, -1, 0), bevel=edge, hide=hide)
    tip = math.radians(m.rnd(14, 38))
    u_, place = (-w, 0, w, u.h), None if u.through else u.place or cell(m, u.room)
    if place:
        pane(m, place, -w, 0, w, u.h, u_, u.deep, u.tone * .6)          # the room again, seen between the slats
    count = int((u.h - .05) / step)
    for k in range(count):
        z = .035 + k * step
        out, up = 1.12 * step * math.sin(tip), 1.12 * step * math.cos(tip)
        _slat(m, place, w - .04, z, min(z + up, u.h), .035 - out * .5, out, u_, u.tone * m.rnd(.85, 1.1), 2. if k == count - 1 else 3.2)


UNDER = .075, .1, .095          # glass from below, with a dim ceiling behind it


def _slat(m, place, w, z, top, y, out, frame, tone, high=3.2):
    """One pane that leans back by out, and its polished lower edge; an underside where it hangs higher than high. Without a place it is clear glass, and its edge a thin wedge that can be seen from all sides."""
    edge = [[(-w, y + .006, z), (w, y + .006, z), (w, y, z), (-w, y, z)]]
    if place:
        pane(m, place, -w, z, w, top, frame, y, tone, out)
        if (m.turned @ (0, y, top) + m.moved)[2] > high:          # so high that one looks up behind it, and no other slat hides the uppermost one
            m.quads("plastic", [[(w, y + .002, z), (-w, y + .002, z), (-w, y + out + .002, top), (w, y + out + .002, top)]], tint=tuple(tone * v for v in UNDER))
    else:
        m.quads("glass", [[(-w, y, z), (w, y, z), (w, y + out, top), (-w, y + out, top)]], tint=(.55, .68, .68), fade=.28)
        edge += [[(-w, y, z), (w, y, z), (w, y + .006, z + .003), (-w, y + .006, z + .003)], [(w, y + .006, z), (-w, y + .006, z), (-w, y + .006, z + .003), (w, y + .006, z + .003)]]
    m.quads("plastic", edge, tint=(.45, .68, .6))


# shutters -----------------------------------------------------------------------------------------------------

def shutter(m, w, h, tint, kind="louvre", age=.4, both=False, pitch=.042, plain=False):
    """One leaf standing on its foot with its left edge at 0, face out. both draws the back as well; else it is a plain sheet. pitch is from slat to slat. 220 triangles,
    plain 95."""
    if plain or kind == "board":
        return LEAVES[kind == "board", plain](m, w, h, tint, both, pitch)
    look, s, t = dict(tint=tint, vary=.04, up=(0, -1, 0)), min(.05, w * .15), .032
    hide, stop, y, deep = ("", -.001, -t / 2, t - .003) if both else ("bs", -.002, .0007 - t / 2, t - .0016)          # rails reach the sheet behind a one-sided leaf
    for x in (s / 2, w - s / 2):
        beam(m, "gloss", (x, -t / 2, 0), (x, -t / 2, h), s, t, bevel=.004, hide=hide, **look)
    rails = _rails(h)
    for z, high in rails:
        beam(m, "gloss", (s - LAP, y, z + high / 2), (w - s + LAP, y, z + high / 2), high, deep, bevel=.004, end="none", hide=hide, **look)
    for (z, high), (to, _) in zip(rails, rails[1:]):
        slats(m, s - LAP, w - s + LAP, z + high, to, tint, pitch, deep=min(.034 * (pitch / .042) ** .5, .05), back=both, stop=stop, ends=pitch > .05)
    if not both:
        _shut_off(m, (0, w), (s, w - s), h, tint)
    return None


def _rails(h):
    """Where the rails of a louvred leaf start, and how high each is: a low one has none in its middle."""
    return [(0, .08), (h * .52, .06), (h - .06, .06)] if h > .9 else [(0, .06), (h - .05, .05)]


def _shut_off(m, whole, inner, h, tint, y=0.):
    """The back of a leaf drawn from the front only: a plain sheet behind, a dark one where light would fall through from in front. 4 triangles."""
    for (a, b), at, by in ((whole[::-1], y, .8), (inner, y - .0015, .42)):
        q = np.array([(a, at, 0), (b, at, 0), (b, at, h), (a, at, h)])
        m.quads("gloss", [q], q[:, (2, 0)], tint=darker(tint, by))


def slats(m, x0, x1, z0, z1, tint, pitch=.042, y=-.016, deep=.034, back=False, stuff="paint", stop=None, ends=False):
    """A bank of sloping slats, 4 triangles each, 6 where they hang so high that one looks up into them. back draws the far side too, 8 each.

    Run them a few millimetres into the stiles, or their open ends show; ends closes those, where slats stand out further than the stiles: 2 more, 4 with back. stop is
    how far back they may go, where a sheet closes the leaf behind them.
    """
    count, high = max(1, round((z1 - z0) / pitch)), lambda z: m.turned[2, 1] * y + m.turned[2, 2] * z + m.moved[2]
    z, overhead = z0 + (np.arange(count) + .5) * (z1 - z0) / count, high(z1) > 3.2
    front, rear = _profile(pitch, y, deep, stop)
    strips = lambda z, pairs: [[(x0, a[0], k + a[1]), (x1, a[0], k + a[1]), (x1, b[0], k + b[1]), (x0, b[0], k + b[1])] for k in z for a, b in pairs]
    q = strips(z, front + rear[:2 if back else int(overhead)])
    uv = np.tile(np.array([(x0, 0), (x1, 0), (x1, .03), (x0, .03)]), (len(q), 1, 1))
    m.quads(stuff, q, uv + np.repeat(m.dice.uniform(0, 5, (len(q), 1, 2)), 4, 1), tint=tint, vary=.02)
    steep = z[high(z) > 1.9] if not (back or overhead) else ()          # whoever stands close looks up into the topmost of a low bank too
    if len(steep):
        m.quads(stuff, strips(steep, rear[:1]), uv[:len(steep)], tint=tint)
    if ends:
        _slat_ends(m, stuff, x0, x1, z, [*front[0], *(a for a, _ in rear[::-1])], back, tint)


def _slat_ends(m, stuff, x0, x1, z, side, back, tint):
    """Both ends of every slat; of those one sees from in front only a pointed piece, which leaves no more than a hair open far back between the stiles."""
    side = side if back else [*side[:2], np.mean(side[2:], 0)]
    p = np.array([[(x, a, k + b) for a, b in side[::way]] for k in z for x, way in ((x1, -1), (x0, 1))])
    if back:
        m.quads(stuff, p, tint=tint)
    else:
        m.put(stuff, p, np.arange(p.size // 3).reshape(-1, 3), tint=tint)


def _profile(pitch, y, deep, stop, t=.007):
    """The cross section of a slat as strips (depth, height): its lip and its upper face, then its underside and its rear edge."""
    f, drop = y - deep / 2, .52 * pitch
    r = y + deep / 2 if stop is None else min(y + deep / 2, stop)
    top = drop * (2 * (r - f) / deep - 1) if deep else drop
    return [((f, -drop), (f, -drop + t)), ((f, -drop + t), (r, top + t))], [((r, top), (f, -drop)), ((r, top + t), (r, top))]


def _board_leaf(m, w, h, tint, both, _):
    look, hide, count = dict(tint=tint, vary=.04, up=(0, -1, 0)), "" if both else "bs", max(2, round(w / .13))
    rear = "s" if both else "b"                                                                  # from behind one sees the ledges through the joints
    for k in range(count):
        x = w * (k + .5) / count
        beam(m, "paint", (x, -.012, 0), (x, -.012, h), w / count - .004, .022, bevel=.003, hide=hide, **look)
    for z in (h * .16, h * .84):
        beam(m, "paint", (.015, -.032, z), (w - .015, -.032, z), .09, .02, bevel=.004, hide=rear, **look)
    beam(m, "paint", (.05, -.03, h * .2), (w - .05, -.03, h * .8), .08, .016, bevel=.004, hide=rear, **look)
    if hide:
        _shut_off(m, (.002, w - .002), (.002, w - .002), h, tint, -.001)


def side_shutters(m, u):
    """A leaf folded back on each side of the window, or closed over its own half of it where u.shut names that side."""
    wide, shut = u.w / 2 + .01, [dict(l=-1, r=1)[v] for v in getattr(u, "shut", "")]
    _shut(m, u, shut)
    for s in sorted({-1, 1} - set(shut)):
        x = s * (u.w / 2 + u.wide - .01)
        ajar = m.rnd(1, 7) + (m.rnd(8, 40) if m.chance(.12 * u.age * 2) else 0)
        with m.at(x, -.045, .01 - (m.rnd(0, .02) if m.chance(u.age) else 0), turn=-ajar * s, lean=m.dice.normal(0, .6) * u.age, mirror=s < 0):
            shutter(m, wide, u.h - .02, u.shade, u.shutters, u.age, both=ajar > 12, pitch=u.pitch, plain=getattr(u, "plain", False))
        for z in () if getattr(u, "plain", False) else (.2, u.h - .2):
            box(m, "steel", (x - .012, -.06, z - .04), (x + .012, -.03, z + .04), bevel=0, tint="charcoal", hide="f")


FRONT = dict(louvre=(-.0385, -.0325), board=(-.0485, -.0235))          # how far out the hinges of a closed leaf lie, and the bar that holds two of them


def _shut(m, u, sides):
    """The leaves that are closed, with a bar across where there are two and neither hangs loose."""
    loose, y = [_closed(m, u, s) for s in sides], FRONT[u.shutters][1]
    if len(sides) > 1 and not any(loose):
        blocks(m, "iron", (-.07, y, u.h * .5 - .017), (.07, y + .008, u.h * .5 + .017), "klrtb", "charcoal")


def _closed(m, u, s):
    """One leaf closed over its half of the window on two long hinges, or come a little way open again: says by how many degrees."""
    plain, wide, ajar = getattr(u, "plain", False), u.w / 2 - .005, m.rnd(6, 30) if m.chance(.2 * u.age) else 0
    with m.at(s * (u.w / 2 - .003), .006, .008, turn=ajar * s, mirror=s > 0):
        shutter(m, wide, u.h - .014, u.shade, u.shutters, u.age, both=bool(ajar or u.through), pitch=u.pitch, plain=plain)
        if not plain:
            y = FRONT[u.shutters][0]
            blocks(m, "iron", [(.004, y, u.h * v - .017) for v in (.16, .84)], [(wide * .62, y + .008, u.h * v + .017) for v in (.16, .84)], "klrtb", "charcoal")
    return ajar


def bahama(m, u):
    """One wide louvred leaf hung from the head and propped open."""
    w, h, out = u.w + .16, u.h + .02, m.rnd(30, 40)
    with m.at(-w / 2, -.05, u.h + .05, tip=-out):
        with m.at(0, 0, -h):
            shutter(m, w, h, u.shade, "louvre", u.age, both=True, pitch=u.pitch, plain=getattr(u, "plain", False))
    a = math.radians(out)
    for x in (-w / 2 + .08, w / 2 - .08):
        rod(m, "steel", (x, -.03, .06), (x, -.06 - math.sin(a) * h * .9, u.h + .05 - math.cos(a) * h * .9), .008, 6, tint="silver")


# the light form -----------------------------------------------------------------------------------------------

def sticks(m, stuff, lay, faces, tint):
    """Many square-edged pieces of wood from a list of (x0, z0, x1, z1, y0, y1), y0 in front, with only the faces named: k the front, f the back, l r t b. 2 triangles a face."""
    q = np.array(lay, float).reshape(-1, 6)
    blocks(m, stuff, q[:, (0, 4, 1)], q[:, (2, 5, 3)], faces, tint, .03, grain=True)


def _plain(m, u):
    """What opens in a plain window."""
    w, h = u.w / 2, u.h
    if u.style == "jalousie":
        return _jalousie(m, u, .14, 0)
    leaves = dict(sash=[(-w, h * .5 - .02, w, h, .03), (-w, 0, w, h * .5 + .02, .068)], casement=[(-w, 0, -.02, h, .04), (.02, 0, w, h, .04)], slider=[(-w, 0, .02, h, .03), (-.02, 0, w, h, .068)],
                  fixed=[(-w, 0, w, h, .04)])[u.style]
    for x0, z0, x1, z1, y in leaves:
        plain_leaf(m, u, x0, z0, x1, z1, y, u.panes)
    if u.style == "casement":
        sticks(m, "gloss", [(-.021, 0, .021, h, .025, .07)], "klr" + _seen(u), u.sash)
    return None


def _seen(u):
    return "f" * bool(getattr(u, "through", False))          # one sees the back of things only through real glass


def plain_leaf(m, u, x0, z0, x1, z1, y, bars=(1, 1), stile=.045, rail=.045, foot=.06):
    """A glazed frame like leaf, with square edges. 30 triangles and 6 for each bar."""
    a, b, c, d, back = x0 + stile, z0 + foot, x1 - stile, z1 - rail, _seen(u)
    x, z = np.linspace(a, c, bars[0] + 1)[1:-1], np.linspace(b, d, bars[1] + 1)[1:-1]
    sticks(m, "gloss", [(x0, z0, a, z1, y, y + .034), (c, z0, x1, z1, y, y + .034)], "klrb" + "ft" * bool(back), u.sash)          # an upper sash ends in mid-air
    sticks(m, "gloss", [(a, z0, c, b, y, y + .034), (a, d, c, z1, y, y + .034)] + [(a, v - .01, c, v + .01, y + .008, y + .026) for v in z], "ktb" + back, u.sash)
    sticks(m, "gloss", [(v - .01, b, v + .01, d, y + .006, y + .028) for v in x], "klr" + back, u.sash)
    u.glass(m, a, b, c, d, y + .02)


def plain_case(m, u, sill=True):
    """The boards or the band of render round an opening and its sill, with square edges. 50 triangles, 30 without a sill."""
    w, h, c, back, wood = u.w / 2, u.h, u.wide, _seen(u), u.case == "wood"
    stuff, lap, far, head = made(u), *((.008, w + c + .012, h + c * 1.1) if wood else (.002, w + c, h + c))
    sticks(m, stuff, [(s - c / 2, 0, s + c / 2, h, -.036, 0) for s in (-w - c / 2 + lap, w + c / 2 - lap)], "klr" + back, u.trim)
    _laps(m, u, stuff, lap)
    sticks(m, stuff, [(-far, h, far, head, -.041, 0)], "klrtb" + back, u.trim)
    if sill:
        _plain_sill(m, stuff, far, wood, u.trim, back)
    if wood and u.hood == "cap":
        sticks(m, stuff, [(-far - .02, head, far + .02, head + .022, -.07, 0)], "klrtb", u.trim)
    elif wood and u.hood == "peak":
        peak(m, u, far)


def _plain_sill(m, stuff, far, wood, tint, back):
    sticks(m, stuff, [(-far - .03, -.05 if wood else -.085, far + .03, .002, -.11, .012)], "klrtb" + back, tint)          # its top lies over the floor of the opening
    if wood:
        sticks(m, stuff, [(-far + .03, -.125, far - .03, -.05, -.033, 0)], "klrb", tint)


def _plain_boards(m, w, h, tint, both, _):
    """A leaf of upright boards on two ledges, with square edges."""
    n = max(2, round(w / .17))
    sticks(m, "paint", [(w * k / n + .002, 0, w * (k + 1) / n - .002, h, -.022, 0) for k in range(n)], "klrtb" + "f" * both, tint)
    sticks(m, "paint", [(.02, z - .045, w - .02, z + .045, -.04, -.022) for z in (h * .16, h * .84)], "klrtb" + "f" * both, tint)
    if not both:
        _shut_off(m, (.002, w - .002), (.002, w - .002), h, tint, -.001)


def _plain_louvres(m, w, h, tint, both, pitch):
    """A louvred leaf with square edges. Its slats are one folded sheet, so that nothing can show through them."""
    s, t, back = min(.05, w * .15), .032, "f" * both
    rails = [0, .08, h * .5, h * .5 + .06, h - .06, h] if h > .9 else [0, .06, h - .05, h]
    sticks(m, "gloss", [(x, 0, x + s, h, -t, 0) for x in (0, w - s)], "klrtb" + back, tint)
    sticks(m, "gloss", [(s, a, w - s, b, -t, 0) for a, b in zip(rails[::2], rails[1::2])], "ktb" + back, tint)
    folds(m, s, w - s, rails[1::2], rails[2::2], tint, max(pitch, .08), -t / 2 - .0005 if both else -.004)
    if both:
        with m.at(w, -t, 0, turn=180):
            folds(m, s, w - s, rails[1::2], rails[2::2], tint, max(pitch, .08), -t / 2 - .0005)
    else:
        m.quads("gloss", [[(w, 0, 0), (0, 0, 0), (0, 0, h), (w, 0, h)]], tint=darker(tint, .8))


LEAVES = {(True, False): _board_leaf, (True, True): _plain_boards, (False, True): _plain_louvres}         # boards or not, plain or not


def folds(m, x0, x1, low, high, tint, pitch, r, f=-.03):
    """Slats from side to side as a folded sheet, its front edges at f, its folds at r and dark: 4 triangles each."""
    q, tone = [], []
    for a, b in zip(low, high):
        z = np.linspace(a, b, max(1, round((b - a) / pitch)) + 1)
        q += [[(x0, f, p), (x1, f, p), (x1, r, t), (x0, r, t)] for p, t in zip(z, z[1:])] + [[(x0, r, p), (x1, r, p), (x1, f, p), (x0, f, p)] for p in z[1:-1]]
        tone += [(1., 1., .6, .6)] * (len(z) - 1) + [(.35, .35, .45, .45)] * (len(z) - 2)
    uv = np.tile([(x0, 0), (x1, 0), (x1, .07), (x0, .07)], (len(q), 1, 1)) + m.dice.uniform(0, 5, (len(q), 1, 2))
    m.quads("paint", q, uv, tint=np.asarray(tone).reshape(-1, 1) * light(tint))


# things added to windows --------------------------------------------------------------------------------------

def bars(tint="charcoal", gap=.13):
    """Iron bars over the opening."""
    def draw(m, u):
        n = max(2, round(u.w / gap))
        for k in range(n + 1):
            x = (k / n - .5) * (u.w + .04)
            rod(m, "iron", (x, -.07, -.04), (x, -.07, u.h + .04), .007, 6, tint=tint)
        for z in (.05, u.h * .5, u.h - .05):
            beam(m, "iron", (-u.w / 2 - .06, -.07, z), (u.w / 2 + .06, -.07, z), .03, .008, up=(0, -1, 0), bevel=0, tint=tint)
            for s in (-1, 1):
                rod(m, "iron", (s * (u.w / 2 + .05), -.07, z), (s * (u.w / 2 + .05), .0, z), .007, 6, end="none", tint=tint)
    return draw


def cooler(m, u):
    """An air conditioner sticking out of the lower half, on a bracket, with its drip below."""
    w, h = min(.62, u.w - .08), .4
    box(m, "plastic", (-w / 2, -.42, .03), (w / 2, .06, .03 + h), bevel=.015, tint="bone", hide="f")
    for s in (-1, 1):
        slats(m, *sorted((s * .03, s * (w / 2 - .03))), .07, h - .01, "chalk", pitch=.024, y=-.425, deep=.014, stuff="plastic", ends=True)
    for s in (-1, 1):
        beam(m, "zinc", (s * w * .38, .0, -.16), (s * w * .38, -.34, .02), .03, .03, bevel=0)
    beam(m, "ply", (-u.w / 2, .05, h + .06), (u.w / 2, .05, h + .06), .06, .02, up=(0, -1, 0), bevel=.002, hide="b")
    stain(m, "drip", m.rnd(-.1, .1), -.1, .4, 1.5, .8, -.022)


def awning(m, w, out=.9, drop=.5, tint="teal", second="cream", stripe=.16, valance=.18, sag=.02, x=0., z=0., y=0.):
    """A striped canvas awning on a pipe frame, scalloped along the front. z is where it meets the wall."""
    n = max(3, round(w / stripe))
    xs, t = np.linspace(-w / 2, w / 2, n + 1) + x, np.linspace(0, 1, 5)
    line = np.stack([y - out * t, z - drop * t - sag * np.sin(t * np.pi)], -1)
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        look = dict(tint=second if k % 2 else tint, vary=.015)
        m.grid("canvas", np.array([[(a, p, q), (b, p, q)] for p, q in line[::-1]]), None, [[(a, v), (b, v)] for v in t], **look)
        _scallop(m, a, b, y - out, z - drop, valance, look)
    low = z - drop
    for s, way in ((xs[0], -1), (xs[-1], 1)):
        side = np.array([(s, y, z), (s, y - out, low), (s, y - out, low - valance * .5), (s, y, low - valance * .5)])[::way]
        m.quads("canvas", [side], side[:, 1:], tint=tint)
    pipe = [(xs[0], y, low), (xs[0], y - out + .02, low), (xs[-1], y - out + .02, low), (xs[-1], y, low)]
    sweep(m, "zinc", circle(.013, 6), pipe, limit=100, caps=False)
    m.dice.uniform(0, 5, 4)          # it used to be three pipes, each with a chance of its own: what is drawn after an awning stays as it was


def _scallop(m, a, b, y, z, high, look):
    """The flap of one stripe, hanging from z and rounded off below."""
    mid, half = (a + b) / 2, (b - a) / 2
    edge = [(mid + half * math.cos(s), z - high * .55 - high * .45 * math.sin(s)) for s in np.linspace(math.pi, 0, 7)]
    fan = np.array([(p, y, q) for p, q in [(b, z), (a, z)] + edge])
    m.put("canvas", fan, [(0, j, j + 1) for j in range(1, len(fan) - 1)], np.repeat([[0, -1., 0]], len(fan), 0), fan[:, (0, 2)], **look)


def bracket(m, a, b, r=.012, tint="charcoal"):
    """A plain iron stay from a to b with a flat foot at each end."""
    extrude(m, "iron", creased(circle(r, 6), limit=100), a, b, None, 9, "flat", 1., tint=tint)
    for p in (a, b):
        tube(m, "iron", [np.array(p) - (0, 0, .03), np.array(p) + (0, 0, .03)], r * 1.5, 6, tint=tint)

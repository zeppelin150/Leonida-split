"""What the yachts and the cutter are moulded from: hulls that may sit a little forward of the middle, houses with round noses and raked fronts, glass
bent onto them, thin decks with teak on them, parapets whose height swings, stairs.

As in parts/hulls.py the bow points to +y and the sea is z = 0. A Shell knows its own skin as a Hull does, so paint, panes and stains are drawn flat
on a sheet and pressed onto it.
"""
import contextlib
import math

import numpy as np

from parts import hulls, marine, wear
from parts.rooms import cell, lot, slice_of
from shop.mesh import unit
from shop.outline import fill, grow, wound
from shop.solids import beam, box, lathe, plate, tube

WHITE, GLASS, WOOD = "#eceae3", (.045, .055, .065), "#a8713f"


# hulls --------------------------------------------------------------------------------------------------------

class Boat(hulls.Hull):
    """A hull moved forward by shift, which leaves room for a bathing platform behind her transom."""

    def __init__(self, form, long, wide, shift, **change):
        self.shift = shift
        super().__init__(form, long, wide, **change)

    def skin_at(self, s, t):
        return super().skin_at(s, t) + (0, self.shift, 0)


def launch(m, form, long, wide, shift, paint, bottom, stripe, sheer=None, trims=WHITE, age=.4, gates=False, **change):
    """hulls.hull() for a Boat: skin, rubbing strake, rail, deck and weather. gates=True ends strake and rail at her quarters and leaves out the sole of her well, for a design
    that lets people in through her transom and has rooms under that sole."""
    h = Boat(form, long, wide, shift, tones=dict(paint=paint, bottom=bottom, stripe=stripe, sheer=sheer, trims=trims, cap=change.pop("wood", None) or trims), age=age, **change)
    hulls._skin(m, h)
    if h.rub:
        out, high, drop = h.rub
        line(m, h, drop, out, high, trims, stern=not gates)
    if h.cap:
        a, high = h.cap[0] / 2, h.cap[1]
        c = high * .35
        marine.trim(m, h.trim, [(-a, 0), (a, 0), (a, high - c), (a - c, high), (c - a, high), (-a, high - c)], hulls.loop(h, 0., h.thick / 2)[:-5 if gates else None], closed=not gates, tint=h.tones.get("cap", trims))
    hulls.deck(m, h, aft=not gates)
    hulls._weather(m, h)
    return h


def line(m, h, drop, out, high, tint, stuff="gelcoat", stern=True):
    """A raised line round her, drop below the rail: a rubbing strake, a knuckle, a spray rail. stern=False stops it short of the transom, where a name stands."""
    shape = [(-.01, -high / 2), (out * .6, -high / 2), (out, -high * .1), (out, high * .2), (out * .5, high / 2), (-.01, high / 2)]
    way = hulls.loop(h, drop)
    way = way if stern else way[1:2 * int(np.argmax(way[:, 1]))]
    marine.trim(m, stuff, shape, way, closed=stern, solid=False, tint=tint)


def pinstripe(m, h, drop, high, tint):
    """A line of paint all the way round her, its middle drop below the rail."""
    marine.trim(m, "gelcoat", [(.0035, -high / 2), (.0035, high / 2)], hulls.loop(h, drop), closed=True, solid=False, tint=tint)


def spray(m, h, z, out=.06, tint=WHITE, until=.9):
    """The edge low on her sides that throws the water down, from the stern to where her bow is narrow."""
    p = h.line(z, h.ribs)
    p = p[:max(3, int(len(p) * until))]
    for port in (False, True):
        with m.at(mirror=port):
            marine.trim(m, "gelcoat", [(-.02, 0), (out, 0), (out * .9, .018), (-.02, .05)], p, solid=False, tint=tint)


def quarters(m, h, curve, inner, tint=WHITE, drawn=.14, short=0.):
    """Her sides run on aft past the transom and down to the bathing platform, hollow shoulders with the stairs between them. curve is their after edge,
    (y, z) from the foot up; inner is where the stairs' cheek stands. short: how far cheek and head stay behind, where a bulwark's inner side would show them. 330 triangles."""
    y, z = np.array(curve, float).T
    up = np.linspace(z[0], z[-1], 14)
    aft, corner = np.interp(up, z, y), h.net[:, 0]
    start = np.interp(up, corner[:, 2], corner[:, 1]) + .2
    k = np.linspace(0, 1, 7)[:, None]                            # 0 at the edge, 1 where they grow out of her side
    x = np.array([h.out(a, b) for a, b in zip(start, up)]) + .012
    edge = np.maximum(x - drawn, inner + .08)
    skin = np.stack([edge + (x - edge) * np.sin(k * math.pi / 2), aft + (start - aft) * k, np.broadcast_to(up, (7, 14))], -1)
    lip, in_ = skin[0], np.stack([np.full(14, inner), aft, up], -1)
    for port in (False, True):
        with m.at(mirror=port):
            m.grid("gelcoat", skin.swapaxes(0, 1), tint=tint)
            soft = lip + (-.035, -.03, .012)
            m.grid("gelcoat", np.stack([in_, soft, lip], 1), tint=tint)
            m.grid("gelcoat", np.stack([in_ * (1, 0, 1) + (start - short)[:, None] * (0, 1, 0), in_], 1), tint=tint)
            m.quads("gelcoat", [[in_[-1], soft[-1], lip[-1], lip[-1]]], tint=tint)          # the head of that round edge
            top = skin[:, -1] - (k == 1) * np.array([0, short, 0])
            m.grid("gelcoat", np.stack([top * (0, 1, 1) + (inner, 0, 0), top], 1), tint=tint)


def stern_lamp(m, h, z, wide=.5, tint=WHITE, out=0.):
    """A lamp under a little hood on the transom, so that her name can be read after dark."""
    p, _ = h.press(np.zeros(1), np.array([float(z)]), np.zeros(1), stern=True)
    y = p[0, 1] - out
    box(m, "gelcoat", (-wide / 2, y - .09, z), (wide / 2, y + .04 + out, z + .05), .012, tint=tint)
    m.quads("lamp", [[(-wide * .4, y - .075, z - .003), (-wide * .4, y - .02, z - .003), (wide * .4, y - .02, z - .003), (wide * .4, y - .075, z - .003)]], tint="#fff1d6")


# houses -------------------------------------------------------------------------------------------------------

class Shell(hulls.Hull):
    """The sides and the round front of a house on deck. rings, lowest first: (z, half its width aft, half its width where the front begins to bend,
    its after end, its foremost point, how long the bend is). Between them the lines are fair; square makes the nose blunter (2 is an ellipse)."""

    def __init__(self, rings, levels=7, side=7, nose=10, square=2.5):
        r = np.asarray(rings, float)
        z = np.linspace(r[0, 0], r[-1, 0], levels)
        deg = min(3, len(r) - 1)
        every = np.column_stack([z] + [np.polyval(np.polyfit(r[:, 0], r[:, k], deg), z) for k in range(1, 6)])
        self.net = np.array([self._row(v, side, nose, square) for v in every])
        self.z, self.wide, self.slack, self.nose_from = z, float(r[:, 1:3].max() * 2), .002, side

    @staticmethod
    def _row(v, side, nose, square):
        z, aft, mid, y0, y1, bend = v
        k, a = np.linspace(0, 1, side + 1), np.linspace(0, math.pi / 2, nose + 1)[1:]
        x = np.concatenate([aft + (mid - aft) * k ** 1.5, mid * np.clip(np.cos(a), 0, 1) ** (2 / square)])
        y = np.concatenate([y0 + (y1 - bend - y0) * k, y1 - bend + bend * np.sin(a) ** (2 / square)])
        return np.column_stack([x, y, np.full(len(x), z)])

    def _rows(self, z):
        k = np.clip(np.searchsorted(self.z, z) - 1, 0, len(self.z) - 2)
        t = ((np.clip(z, self.z[0], self.z[-1]) - self.z[k]) / (self.z[k + 1] - self.z[k]))[:, None, None]
        return self.net[k] * (1 - t) + self.net[k + 1] * t

    def half(self, y, z):
        """Half her width at y and z."""
        row = self._rows(np.array([float(z)]))[0]
        return float(np.interp(y, row[:, 1], row[:, 0]))

    def _at(self, along, z, front):
        """Points of the starboard skin (along is y), or of the front (along is metres round it from the middle, to port)."""
        out = []
        for a, row in zip(along, self._rows(z)):
            if front:
                q = row[::-1]
                run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
                out.append((-np.sign(a) * np.interp(abs(a), run, q[:, 0]), np.interp(abs(a), run, q[:, 1])))
            else:
                out.append((np.interp(a, row[:, 1], row[:, 0]), a))
        return np.column_stack([np.array(out).reshape(-1, 2), z])

    def press(self, along, up, depth, left=False, hang=False, stern=False):
        """As Hull.press(); stern=True is the round front here."""
        a = along if stern or not left else -along
        e = .06
        here = self._at(a, up, stern)
        da, dz = (self._at(a + e * i, up + e * j, stern) - self._at(a - e * i, up - e * j, stern) for i, j in ((1, 0), (0, 1)))
        n = unit(np.cross(da, dz))
        n *= np.sign((n[:, :2] * (here[:, :2] - (0, self.net[0, self.nose_from, 1] - 1.))).sum(1))[:, None]
        side = np.array([-1 if left and not stern else 1, 1, 1])
        return (here + n * (depth[:, None] + self.slack)) * side, n * side

    def draw(self, m, tint=WHITE, stuff="gelcoat", aft=True):
        for port in (False, True):
            with m.at(mirror=port):
                m.grid(stuff, self.net, tint=tint)
        if aft:
            edge = self.net[:, 0]
            m.grid(stuff, np.stack([edge * (v, 1, 1) for v in (-1, 0, 1)], 1), tint=tint)

    def rim(self, z):
        """Her outline at z, counter-clockwise from the starboard quarter."""
        row = self._rows(np.array([float(z)]))[0][:, :2]
        return np.concatenate([row, row[-2::-1] * (-1, 1)])


@contextlib.contextmanager
def lamps_on(m, number=.8):
    """All windows drawn inside share one number, as one room does: at night they are lit or dark together. Which, depends on where each copy of her lies."""
    before, m.number = getattr(m, "number", None), number
    yield
    m.number = before


def glaze(m, h, panes, front=False, rim="#22262a", room=None, tone=.5, tint=GLASS, wide=.022, proud=.007, corner=.05, **how):
    """Panes on a Shell or a Hull. Each is a list of corners: (y, z) on her sides, drawn on both, or on the front (metres round it from the middle to
    the right as one looks at her, z). room puts a picture of one behind all of them, tone as dark as the glass."""
    shapes = [marine.soft_corners(wound(p), corner, 3) for p in panes]
    lo, hi = (f([f(p, 0) for p in shapes], 0) for f in (np.min, np.max))
    for left in (False,) if front else (False, True):
        way = np.array([-1 if left else 1, 1])
        number = lot(m, (lo[0] * way[0], lo[1], hi[0] * way[0], hi[1]))
        with h.sheet(m, left=left, stern=front, **how) as s:
            s.number = getattr(m, "number", None)
            for p in shapes:
                q = (p * way)[::int(way[0])]
                _pane(s, q, way[0], proud, room, lo, hi, tone, tint, number)
                marine.trim(s, "steel", [(-wide, -.007), (.004, -.007), (.004, .005), (-.004, .011), (-wide, .009)], np.insert(q, 1, -proud + .002, 1), closed=True, up=(0, -1, 0), sharp=60, tint=rim)


def _pane(s, q, way, proud, room, lo, hi, tone, tint, number):
    p, t = fill(q)
    face, n = np.insert(p, 1, -proud, 1), np.tile((0., -1, 0), (len(p), 1))
    if not room:
        s.put("smoked", face, t, n, p, tint=tint)
        return
    u0, v0, u1, v1 = cell(s, room)
    page, left = ("atlas_halls", 1) if u0 >= 1 else ("atlas_rooms", 0)
    share = np.clip((p[:, 0] * way - lo[0]) / (hi[0] - lo[0]), 0, 1)
    uv = np.column_stack([u0 - left + (u1 - u0) * share, v0 + (v1 - v0) * (p[:, 1] - lo[1]) / (hi[1] - lo[1])])
    tone = tone * .5                                              # by day a yacht's glass is a dark mirror, and one only guesses at the room
    s.put(page, face, t, n, uv, tint=(tone * .92, tone * .97, tone), fade=number)


def port(m, x=0., z=0., r=.17, tint="brass", stuff=None, room="lamp", tone=.5):
    """A round port with something behind its glass, in a wall's frame: a cabin with its lamp, a curtain."""
    marine.porthole(m, x, z, r, tint, stuff, y=-.016)
    t = np.linspace(0, 2 * math.pi, 15)[:-1]
    ring = np.stack([x + r * .83 * np.cos(t), z + r * .83 * np.sin(t)], -1)
    _pane(m, ring, 1, .028, room, ring.min(0), ring.max(0), tone, GLASS, lot(m, (x - r, z - r, x + r, z + r)))


def light(m, x, y, z, kind="white"):
    """marine.light with a lens that is lit."""
    marine.light(m, x, y, z, kind)
    lathe(m, "led", [(.035, .025), (.039, .05), (.035, .082)], x, y, z, 8, tint={"red": "#ff3a30", "green": "#35e07a"}.get(kind, "#fff6dc"))


def window(m, x0, z0, x1, z1, room="living", part=(0, 1), tone=.6, rim="#22262a", y=0., wide=.05):
    """A flat pane in a wall's own frame, with a room behind it and a square frame: glass doors, cabin backs."""
    u0, v0, u1, v1 = slice_of(cell(m, room), *part)
    page, left = ("atlas_halls", 1) if min(u0, u1) >= 1 else ("atlas_rooms", 0)
    m.quads(page, [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], [(u0 - left, v0), (u1 - left, v0), (u1 - left, v1), (u0 - left, v1)], tint=(tone, tone, tone * 1.03), fade=lot(m, (x0, z0, x1, z1)))
    marine.trim(m, "steel", [(-wide / 2, -.01), (wide / 2, -.01), (wide / 2, .03), (-wide / 2, .03)], [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], closed=True, up=(0, -1, 0), sharp=30, tint=rim)


# decks --------------------------------------------------------------------------------------------------------

def deck(m, outline, z, thick=.16, tint=WHITE, teak=.14, soft=.045, under=None):
    """A thin deck that stands out over what is below it: a moulded edge, a smooth underside, teak on top so far in from its rim (None for none)."""
    marine.slab(m, "gelcoat", outline, z, thick, soft, under=under is None, tint=tint)
    if under:
        q, t = fill(wound(outline))
        m.put("gelcoat", np.insert(q, 2, z - thick, 1), t[:, ::-1], np.tile((0., 0, -1), (len(q), 1)), q, tint=under)
    if teak is not None:
        planks(m, grow(wound(outline), -teak), z + .004)


def planks(m, outline, z, tint=None, holes=()):
    """Teak laid on a level place, its seams running fore and aft. z may be one height, or a function of x and y."""
    q, t = fill(wound(outline), holes)
    high = np.array([z(*p) for p in q]) if callable(z) else np.full(len(q), z)
    m.put("teak", np.column_stack([q, high]), t, np.tile((0., 0, 1), (len(q), 1)), q[:, ::-1] + m.slide(), tint=tint)


def nose(half_aft, half, y0, y1, bend, side=4, steps=9, square=2.5):
    """The outline of a deck with a round front, counter-clockwise, for deck(), marine.roof() and parapets."""
    row = Shell._row((0, half_aft, half, y0, y1, bend), side, steps, square)[:, :2]
    return np.concatenate([row, row[-2::-1] * (-1, 1)])


def parapet(m, path, low, tops, thick=.07, lean=.05, tint=WHITE, inside=None, cap=None, ends=True):
    """A low wall along a path that has its outside to the right. low and tops are heights, one or one for each point; its head leans out by lean."""
    q = np.asarray(path, float)[:, :2]
    way = unit(np.gradient(q, axis=0))
    out = np.stack([way[:, 1], -way[:, 0]], -1)
    lo, hi = (np.broadcast_to(np.asarray(v, float), len(q)) for v in (low, tops))
    at = lambda off, z: np.column_stack([q + out * np.asarray(off).reshape(-1, 1), z])
    bulge = at(lean * .75, lo + (hi - lo) * .5)
    m.grid("gelcoat", np.stack([at(0, lo), bulge, at(lean, hi - .02)]), tint=tint)
    m.grid("gelcoat", np.stack([at(-thick, lo), at(lean - thick, hi - .02)])[:, ::-1], tint=inside or tint)
    m.grid("gelcoat", np.stack([at(lean, hi - .02), at(lean - .014, hi), at(lean - thick + .014, hi), at(lean - thick, hi - .02)]), tint=cap or tint)
    for k, flip in ((0, 1), (-1, -1)) if ends else ():
        a, b, c, d, e, f, g = (v[k] for v in (at(0, lo), bulge, at(lean, hi - .02), at(lean - .014, hi), at(lean - thick + .014, hi), at(lean - thick, hi - .02), at(-thick, lo)))
        m.quads("gelcoat", [q[::flip] for q in ([a, b, f, g], [b, c, f, f], [c, d, e, f])], tint=tint)
    return at(lean - thick / 2, hi)


def screen(m, foot, high=.4, lean=.5, tint=GLASS):
    """A dark screen along a line of points that runs counter-clockwise round a bow; it grows out of the line at both ends and leans inwards."""
    foot = np.asarray(foot, float)
    way = unit(np.gradient(foot, axis=0))
    share = np.linspace(0, 1, len(foot))
    up = (high * np.clip(np.minimum(share, 1 - share) * 4, .04, 1) ** .7)[:, None]
    head = foot - np.stack([way[:, 1], -way[:, 0], 0 * share], -1) * up * lean + up * (0, 0, 1)
    m.both("smoked", np.stack([foot, head]), tint=tint)
    tube(m, "chrome", head, .011, 5, tint="silver")


def capping(m, points, tint=WOOD, wide=.09, high=.03):
    """A varnished rail of wood along the top of a parapet."""
    marine.trim(m, "gloss", [(-wide / 2, 0), (wide / 2, 0), (wide / 2, high * .6), (wide * .3, high), (-wide * .3, high), (-wide / 2, high * .6)], points, tint=tint)


def wing(m, x, outline, thick=.09, tint=WHITE, both=True):
    """A plate that stands fore and aft at x: outline is (y, z). The swept supports between two decks."""
    for s in (1, -1) if both else (1,):
        with m.at(mirror=s < 0), m.along((x, 0), (x, 1)):
            plate(m, "gelcoat", marine.soft_corners(wound(outline), .05, 2), thick, tint=tint)


# ways up ------------------------------------------------------------------------------------------------------

def steps(m, foot, head, wide=.7, tint=WHITE, treads="teak", closed=True, rise=.225, skirt=.0):
    """Stairs from foot to head, (x, y, z) of the middle of their lower and upper edge; the last riser meets the upper floor. Returns how many."""
    a, b = np.asarray(foot, float), np.asarray(head, float)
    n = max(2, round((b[2] - a[2]) / rise))
    flat = (b - a) * (1, 1, 0)
    far, high = np.linalg.norm(flat), (b[2] - a[2]) / n
    with m.facing(a, np.cross(unit(flat), (0, 0, 1)), unit(flat)):
        for k in range(n - 1):
            y0, y1, z = k * far / (n - 1), (k + 1) * far / (n - 1), (k + 1) * high
            box(m, "gelcoat", (-wide / 2, y0, z - (high if closed else .05)), (wide / 2, y1 + .02, z), .012, tint=tint)
            c, y0, y1 = wide / 2 - .04, y0 + .035, y1 - .005
            m.quads(treads, [[(-c, y0, z + .004), (c, y0, z + .004), (c, y1, z + .0008), (-c, y1, z + .0008)], [(-c, y0, z - .001), (c, y0, z - .001), (c, y0, z + .004), (-c, y0, z + .004)]])
        for s in (-1, 1):
            with m.along((s * (wide / 2 + .02), 0), (s * (wide / 2 + .02), 1)) if s > 0 else m.along((s * (wide / 2 + .02), 1), (s * (wide / 2 + .02), 0)):
                f = (lambda y: y) if s > 0 else (lambda y: 1 - y)
                q = [(f(-.02), skirt), (f(.28), skirt), (f(far), b[2] - a[2] - .3), (f(far), b[2] - a[2]), (f(far - .05), b[2] - a[2]), (f(-.02), high * 1.05)]
                plate(m, "gelcoat", wound(q), .04, tint=tint)
    return n


def banister(m, foot, head, side=0., high=.9, r=.018):
    """A bent pipe beside stairs, side metres to the right of whoever climbs them."""
    a, b = np.asarray(foot, float), np.asarray(head, float)
    out = np.cross(unit((b - a) * (1, 1, 0)), (0, 0, 1)) * side
    a, b = a + out, b + out
    marine.pipe(m, [a, a + (0, 0, high), b + (0, 0, high), b], r)
    mid = (a + b) / 2
    marine.pipe(m, [mid, mid + (0, 0, high)], r * .8)


# upholstery ---------------------------------------------------------------------------------------------------

def settee(m, a, b, z, deep=.62, pad="#b5532c", base=WHITE, back=.42, high=.43, cut=.85, pillows=()):
    """A built-in sofa from a to b; whoever sits on it looks to the right of that way. A moulded foot set back, cushions, a leaning back."""
    long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
    with m.along(a, b, z):
        box(m, "gelcoat", (.02, .07, 0), (long - .02, deep, high - .13), .02, hide="b", tint=base)
        n = max(1, round(long / cut))
        for k in range(n):
            x0, x1 = long * k / n, long * (k + 1) / n
            box(m, "canvas", (x0 + .006, 0, high - .13), (x1 - .006, deep - .12 * (back > 0), high), .035, hide="b", tint=pad, vary=.03)
            if back:
                with m.at(0, deep - .15, high - .03, tip=-9):
                    box(m, "canvas", (x0 + .012, 0, 0), (x1 - .012, .14, back), .04, hide="b", tint=pad, vary=.03)
        for x, tint in pillows:
            with m.at(x, deep - .3, high + .17, tip=-20, lean=m.rnd(-14, 14)):
                box(m, "canvas", (-.19, -.07, -.18), (.19, .07, .18), .065, tint=tint)


def streaks(m, h, spots, strength=.4, **how):
    """Runs of dirty water on her skin under the corners of windows and vents: (along, z, wide, long) on both sides."""
    for left in (False, True):
        with h.sheet(m, left=left, **how) as s:
            for along, z, w, v in spots:
                wear.stain(s, s.pick(("drip", "drip", "rustrun")), (-along if left else along) + s.rnd(-.03, .03), z, w, v * s.rnd(.7, 1.2), strength)


def strut(m, a, b, w=.05, t=.12, tint=WHITE):
    """A flat support, its broad side fore and aft."""
    beam(m, "gelcoat", a, b, w, t, up=(0, 1, 0), bevel=.012, tint=tint, vary=0)


def soffit(m, x0, y0, x1, y1, z, lamps=(), strips=7, tint="#c39a6b"):
    """A panel of pale wood let into the underside of a deck, and lamps in it: (x, y, whether it lights anything)."""
    wide = (x1 - x0) / strips
    for k in range(strips):
        a = x0 + k * wide
        box(m, "gloss", (a + .008, y0, z - .016), (a + wide - .008, y1, z), 0, hide="t", tint=tint, vary=.05)
    for x, y, on in lamps:
        q = [(x - .05, y - .05, z - .019), (x - .05, y + .05, z - .019), (x + .05, y + .05, z - .019), (x + .05, y - .05, z - .019)]
        m.quads("lamp" if on else "led", [q], tint="#fff1d6")


def handrail(m, points, r=.015, every=1.1, off=(0, 0, -.06)):
    """A grab rail along a house side, on short feet that reach off towards the wall."""
    q = np.asarray(points, float)
    marine.pipe(m, [q[0] + off, *q, q[-1] + off], r, bend=.05)
    far = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    for d in np.linspace(0, far, max(2, round(far / every)) + 1)[1:-1]:
        p = np.array([np.interp(d, run, q[:, k]) for k in range(3)])
        marine.pipe(m, [p, p + off], r * .8)

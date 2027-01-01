"""Cars of thirty and forty years ago, cheap enough for a row of them: along a kerb, behind a workshop, on blocks in a yard. They are scenery and not to be driven.

car() draws a saloon, an estate, a coupe, a pickup or a van, its nose to +y, standing on z = 0 with its middle at the origin. A Body knows the shape: how wide it is at each
place, how high its belt line runs, where its wheels are. Everything else asks it, so that lids, seams and lamps lie where the sheet is.
A car under a dust cover is wheels_more.covered_car, half a pickup for a trailer wheels_more.pickup_bed; lorries are in lorries.py.
"""
import copy
import math

import numpy as np

from shop import stuffs
from shop.colour import tint as light
from shop.letters import flat, lay, moved, onto
from shop.mesh import box_uv, cross, unit
from shop.solids import box, lathe

from . import marine                                                    # for its polished "gelcoat"
from .bodies import noise
from .fittings import hoop
from .modern import bars

stuffs.add("bodywork", "metal_paint", 1.2, rough=.5, two=True)          # a car's own sheet, which one sees from inside as well, round its windows

IN, UP = .09, .046                                                      # its shoulder: how far it goes inwards from the top of a side, and how much higher
ACROSS, EDGE = np.array([-1, -.42, .42, 1]), .88
LENS = "#1f1e1c", "#dfe3de"                                              # its headlamps: what is left of them without glass, and whole


class Body:
    """top: how high its sides are along y; cab: where the glass part starts and ends at the belt and where its roof does; windows: shares of its length;
    doors: where their seams are; r: its wheels; bed: where the box of a pickup begins; tail: how much narrower its tail is, as a share; roof: how wide that is, as a share; seats: how many benches."""

    def __init__(self, long, half, axles, top, cab, high, windows, doors, r=.315, sill=.24, bed=None, round_=False, tail=.1, roof=.7, seats=2):
        self.long, self.half, self.axles, self.line, self.cab, self.high, self.windows, self.doors = long / 2, half, axles, np.array(top, float).T, cab, high, windows, doors
        self.r, self.sill, self.bed, self.round, self.tail, self.arch = r, sill, bed, round_, tail, r + .07
        self.belt, self.low, self.up, self.seats = self.top(0.) + UP, self.wide(0., self.top(0.)) - IN, half * roof, seats
        self.rows, self.ys = (.4,), self._places(7)

    def _places(self, arch):
        """Where its sheet has corners along y: ends, doors, and so many on each wheel arch."""
        a = np.cos(np.linspace(0, math.pi, arch)) * self.arch
        every = [-self.long, .2 - self.long, self.long - .2, self.long, *self.line[0], *self.cab[:2], *self.doors, *(y + v for y in self.axles for v in (*a, -self.arch - .002, self.arch + .002))]
        return np.unique(np.round([*every, *([self.bed] if self.bed else [])], 4))

    def light(self):
        """The same car with fewer corners."""
        b = copy.copy(self)
        b.rows, b.ys = (), self._places(5)
        return b

    def top(self, y):
        return np.interp(y, *self.line)

    def wide(self, y, z):
        """Half its width: narrower at nose and tail, and a little at the sill and at the belt."""
        y = np.asarray(y) / self.long
        return self.half * (1 - np.where(y < 0, self.tail, .1) * np.abs(y) ** 5) + np.interp(z, (self.sill, self.sill + .22, self.sill + .42, self.sill + .75), (-.055, -.008, 0, -.04))

    def foot(self, y):
        """The lower edge of its side: the sill, or a wheel arch."""
        low = np.full(np.shape(y), self.sill)
        for at in self.axles:
            off = np.abs(y - at)
            low = np.where(off <= self.arch + 1e-6, np.maximum(low, self.r + np.sqrt(np.clip(self.arch ** 2 - off ** 2, 0, None))), low)
        return low

    def side(self, s, ys, rows=slice(None), off=0.):
        """Points and normals of one side as a net from its foot to the belt, the way Model.grid wants them; off lifts it."""
        top, foot = self.top(ys), self.foot(ys)
        z = np.stack([foot, *(np.maximum(foot, self.sill + v * (top - self.sill)) for v in self.rows), top])
        y = np.broadcast_to(ys, z.shape)
        d = .01
        n = unit(np.stack([0 * z + s, (self.wide(y - d, z) - self.wide(y + d, z)) / (2 * d), (self.wide(y, z - d) - self.wide(y, z + d)) / (2 * d)], -1))
        p = np.stack([s * self.wide(y, z), y, z], -1) + n * off
        return p[rows][:, ::s], n[rows][:, ::s]

    def across(self, y, crown):
        """The line over a lid at y, from left to right."""
        h = self.top(y)
        return np.stack([ACROSS * (self.wide(y, h) - IN), 0 * ACROSS + y, h + UP + crown * (1 - ACROSS ** 2)], -1)

    def glasshouse(self, v, front):
        """How far along the cabin's rear (0) or front (1) edge is at a height from 0 at the belt to 1 at the roof, how wide it is there, and that height.
        It is as much narrower as the body is there, and its foot stands a little way out on the shoulder, which is curved while the cabin is straight."""
        y = self.cab[front]
        return y + (self.cab[2 + front] - y) * v, self.wide(y, self.top(0.)) - IN + .015 + (self.up - self.low) * v, self.belt + (self.high - self.belt) * v


KINDS = {
    "saloon": Body(4.7, .87, (-1.36, 1.4), ((-2.35, .82), (-2.22, .89), (-1.55, .93), (1.05, .93), (2.2, .85), (2.35, .78)), (-1.55, 1.05, -.98, .22), 1.4, ((.2, .5), (.55, .9)), (-.84, .1, 1.)),
    "wagon": Body(4.75, .87, (-1.36, 1.4), ((-2.375, .87), (-2.33, .93), (1.05, .93), (2.22, .85), (2.375, .78)), (-2.27, 1.05, -2.06, .22), 1.42, ((.05, .32), (.36, .62), (.66, .92)), (-.84, .1, 1.), tail=.03),
    "coupe": Body(4.5, .86, (-1.3, 1.38), ((-2.25, .8), (-2.12, .87), (-1.62, .9), (.86, .9), (2.1, .81), (2.25, .73)), (-1.62, .86, -.66, .08), 1.3, ((.34, .9),), (-.56, .84), round_=True),
    "pickup": Body(5., .92, (-1.5, 1.6), ((-2.5, .98), (1.12, .98), (2.36, .92), (2.5, .85)), (-.5, 1.12, -.4, .42), 1.68, ((.1, .9),), (-.42, 1.), .36, .36, -.56, True, seats=1),
    "van": Body(4.7, .9, (-1.35, 1.5), ((-2.35, 1.), (-2.31, 1.04), (1.42, 1.04), (2.15, .96), (2.35, .86)), (-2.27, 1.42, -2.24, .86), 2., ((.74, .93),), (.34, 1.34), .33, .3, round_=True, tail=.03, roof=.8, seats=1),
}


def _coat(tint, age, seed, sill):
    """Old paint as a function of places: blotched, chalky where the sun lies on it, dusty along the sill."""
    base, chalk, dust = light(tint), light("#c9c4b6"), light("#8d7b5c")

    def at(p):
        q = np.asarray(p, float).reshape(-1, 3)
        lumps = np.clip(.5 + .5 * noise(q, 1.3, seed), 0, 1)
        sun, mud = .45 * age * np.clip((q[:, 2] - .8) * 4, 0, 1) * lumps, .6 * age * np.clip(1 - (q[:, 2] - sill) / .3, 0, 1)
        rgb = base * (1 - .22 * age * lumps)[:, None]
        rgb = rgb + (chalk * max(base.max(), .3) - rgb) * sun[:, None]
        return rgb + (dust - rgb) * mud[:, None]
    return at


def _looking(q, to):
    """Each of these faces turned over if it doesn't look towards a place."""
    q = np.asarray(q, float).reshape(-1, 4, 3)
    away = (cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]) * (np.asarray(to, float) - q.mean(1))).sum(1) < 0
    return np.where(away[:, None, None], q[:, ::-1], q)


def car(m, x=0., y=0., z=0., turn=0., tint="#7f9aa3", kind="saloon", rust=.3, stands="wheels", glass=True, plate=None, trim="chrome", seats="#6a4a38", roof=None, plain=False, words=None, ink="navy", sign=None):
    """An old car with what is inside it, 4.5 to 5 m long, its nose to +y. 1,800 to 1,950 triangles, plain 1,050 to 1,100 with dark windows, 140 less without rust.
    kind: saloon, wagon, coupe, pickup, van. stands: wheels, flat (on its rims, the tyres 5 cm in the ground) or blocks. rust from 0 to 1 also ages its paint; glass=False: none left, nor in its lamps;
    plate: the words on its number plates, 17 a letter; trim: chrome or black bumpers; roof: another paint for it. words: what both its flanks say in ink, on the door or
    on the side of a van, 15 to 30 a letter; sign: the word on a lit box on its roof, a taxi's."""
    b = KINDS[kind].light() if plain else KINDS[kind]
    coat = _coat(tint, .3 + .7 * rust, m.rnd(0, 9), b.sill)
    with m.at(x, y, z - .055 * (stands == "flat"), turn):
        _sheet(m, b, coat), _cabin(m, b, coat, _coat(roof, .4, 1., 0.) if roof else coat), _panes(m, b, glass, plain), _wells(m, b)
        for front in (0, 1):
            _end(m, b, front, coat), _face(m, b, front, trim, plate, plain, glass)
            for s in (-1, 1):
                _stand(m, b, s, b.axles[front], stands, plain)
        if words or sign:
            _lettered(m, b, words, ink, sign)
        if not plain:
            _inside(m, b, seats), _seams(m, b, trim)
        if rust > .15:
            _rust(m, b, rust)


# sheet metal -------------------------------------------------------------------------------------------------------

def _sheet(m, b, coat):
    """Both sides with their shoulders, the lids, and the floor."""
    for s in (-1, 1):
        p, n = b.side(s, b.ys)
        m.grid("bodywork", p, n, box_uv(p.reshape(-1, 3), np.broadcast_to((s * 1., 0, 0), p.shape).reshape(-1, 3)), tint=coat(p))
        h = b.top(b.ys)
        p = np.stack([np.stack([s * (b.wide(b.ys, h) - d), b.ys, h + up], -1) for d, up in ((0, 0), (IN, UP))])[:, ::s]
        m.grid("bodywork", p, np.broadcast_to([[(s * .98, 0, .2)], [(s * .1, 0, .99)]], p.shape), tint=coat(p))
    _lid(m, b, b.cab[1], b.long, .03, coat)
    if b.bed is None:
        _lid(m, b, -b.long, b.cab[0], .02, coat)
    else:
        _bed(m, b, coat)
    _bottom(m, b)


def _bottom(m, b):
    """What one sees of its floor from the gutter, and from below when it stands on a lift."""
    ys, line = b.ys[[all(abs(y - at) > b.arch + .001 for at in b.axles) for y in b.ys]], []                                   # the very corners that the sides have
    for y, x in zip(ys, ys[1:]):
        between = any(y < at < x for at in b.axles)
        line.append([(d * (b.half - .3 if between else b.wide(t, b.sill)), t, b.sill) for d, t in ((-1, y), (-1, x), (1, x), (1, y))])
    m.quads("iron", line, tint="#2a2622")


def _lid(m, b, y0, y1, crown, coat):
    """A bonnet or a boot lid, arched a little."""
    net = np.stack([b.across(y, crown) for y in b.ys[(b.ys >= y0 - 1e-6) & (b.ys <= y1 + 1e-6)]])
    m.grid("bodywork", net, tint=coat(net))


def _bed(m, b, coat):
    """The box of a pickup: floor, inner walls, a hump over each wheel, and the edge behind the cab."""
    rear, floor, high = .06 - b.long, b.sill + .27, b.top(0.) + UP
    a = float(b.wide(-1., b.top(-1.))) - IN
    ring = [(-a, rear), (a, rear), (a, b.bed), (-a, b.bed)]
    walls = [[(*p, floor), (*q, floor), (*q, high), (*p, high)] for p, q in zip(ring, ring[1:] + ring[:1])]
    inside = _looking([*walls, [(*p, floor) for p in ring]], (0, (rear + b.bed) / 2, high + 1.))
    edges = np.array([[(-a, -b.long, high), (a, -b.long, high), (a, rear, high), (-a, rear, high)], [(-a, b.bed, high), (a, b.bed, high), (a, b.cab[0] + .05, high), (-a, b.cab[0] + .05, high)]])
    for q in (inside, edges):
        m.quads("bodywork", q, tint=coat(q) * .8)
    for s in (-1, 1):
        box(m, "bodywork", (s * (a - .2), b.axles[0] - .42, floor), (s * a, b.axles[0] + .42, floor + .22), 0, hide="b" + "lr"[s > 0], tint=coat([(s, b.axles[0], .7)])[0] ** (1 / 2.2))


def _end(m, b, front, coat):
    """The flat of the nose or of the tail."""
    y = b.long * (2 * front - 1)
    p, _ = b.side(1, np.array([y]))
    h, lid = b.top(y), b.across(y, .03 if front else .02 * (b.bed is None))
    right = [*p[:, 0], (b.wide(y, h) - IN, y, h + UP)]
    ring = np.array([*right, *lid[-2:0:-1], *(np.array(right) * (-1, 1, 1))[::-1]])
    fan = np.array([(0, k, k + 1) for k in range(1, len(ring) - 1)])
    m.put("bodywork", ring, fan[:, ::-1] if front else fan, np.repeat([(0, 2. * front - 1, 0)], len(ring), 0), tint=coat(ring))


def _frame(S, us, vs, holes=()):
    """Faces between places us and vs of a surface, but for those cells (number across, number up) that are windows."""
    return [[S(us[i], vs[j]), S(us[i + 1], vs[j]), S(us[i + 1], vs[j + 1]), S(us[i], vs[j + 1])] for j in range(len(vs) - 1) for i in range(len(us) - 1) if (i, j) not in holes]


def _flank(b, s):
    """The cabin's side: u from its rear pillar to its front one, v from the belt to the roof."""
    def at(u, v):
        (rear, wide, high), (fore, broad, _) = b.glasshouse(v, 0), b.glasshouse(v, 1)
        return s * (wide + (broad - wide) * u), rear + (fore - rear) * u, high
    return at


def _screen(b, front):
    """Its windscreen or rear window, bowed a little: u from left to right, v up."""
    def at(u, v):
        y, wide, high = b.glasshouse(v, front)
        return u * wide, y + (2 * front - 1) * .05 * (1 - u * u), high
    return at


SCREEN, FRAME = (-1, -EDGE, 0, EDGE, 1), (-.04, .09, .91, 1)              # it begins a little below the belt, where the sheet covers it


def _cabin(m, b, coat, top):
    """Pillars and roof; the posts between side windows are black."""
    cuts = [0, *(v for w in b.windows for v in w), 1]
    for s in (-1, 1):
        at, out = _flank(b, s), (s * 9., 0, 1.)
        q = _looking([f for us, vs in ((cuts[::len(cuts) - 1], FRAME[:2]), (cuts[::len(cuts) - 1], FRAME[2:]), (cuts[:2], FRAME[1:3]), (cuts[-2:], FRAME[1:3])) for f in _frame(at, us, vs)], out)
        m.quads("bodywork", q, tint=coat(q))
        for k in range(2, len(cuts) - 2, 2):
            m.quads("bodywork", _looking(_frame(at, cuts[k:k + 2], FRAME[1:3]), out), tint="#17191b")
    for front in (0, 1):
        q = _looking(_frame(_screen(b, front), SCREEN, FRAME, {(1, 1), (2, 1)}), (0, 18. * front - 9, 3.))
        m.quads("bodywork", q, tint=coat(q))
    (rear, wide, high), (fore, broad, _) = b.glasshouse(1., 0), b.glasshouse(1., 1)
    u, v = np.meshgrid(SCREEN, (-1, -.8, 0, .8, 1))
    ys = (rear + fore) / 2 + v * (fore - rear) / 2 + np.sign(v) * np.abs(v) ** 4 * .05 * (1 - u * u)
    net = np.stack([u * (wide + (broad - wide) * (v + 1) / 2), ys, high + .034 * (1 - np.abs(u) ** 4) * (1 - v ** 4)], -1)
    m.grid("bodywork", net, tint=top(net))


def _openings(b):
    """Its windows, two faces for each screen."""
    sides = [p for s in (-1, 1) for w in b.windows for p in _looking(_frame(_flank(b, s), w, FRAME[1:3]), (s * 9., 0, 1.))]
    return sides + [p for front in (0, 1) for p in _looking(_frame(_screen(b, front), SCREEN[1:4], FRAME[1:3]), (0, 18. * front - 9, 3.))]


def _panes(m, b, glass, plain):
    """Green glass that one sees through, or nearly black panes where nothing was drawn behind them."""
    q = _openings(b)
    if plain:
        m.quads("gelcoat", q, tint=np.tile([light("#101517"), light("#101517"), light("#3c4a4f"), light("#3c4a4f")], (len(q), 1)) if glass else "#0b0b0b")
    elif glass:
        m.quads("glass", [*q, *(p[::-1] for p in q)], tint="#4f5d56", fade=.42)


# under it and inside --------------------------------------------------------------------------------------------------

def _wells(m, b):
    """What is dark behind the wheel arches."""
    for s in (-1, 1):
        for at in b.axles:
            y = b.ys[np.abs(b.ys - at) < b.arch + .003]                                                            # the very corners its sheet has there
            out = np.stack([s * b.wide(y, b.foot(y)), y, b.foot(y)], -1)
            back = out * (0, 1, 1) + (s * (b.half - .3), 0, 0)
            n = len(y) - 1
            m.quads("smooth", _looking([[out[k], out[k + 1], back[k + 1], back[k]] for k in range(n)], (s * (b.half - .15), at, b.r)), tint="#141210")
            low = back * (1, 1, 0) + (0, 0, b.sill)
            m.quads("smooth", _looking([[back[k], back[k + 1], low[k + 1], low[k]] for k in range(1, n - 1)], (s * 9., at, b.r)), tint="#0d0c0b")


def _stand(m, b, s, y, stands, plain):
    """A wheel with its tyre and hub cap, or the rusty drum that is left when somebody has taken it, and a block under the sill."""
    with m.at(s * (b.half - .03), y, b.r, lean=90 * s):
        if stands == "blocks":
            lathe(m, "iron", [(0, -.14), (.14, -.14), (.14, -.05), (.06, -.04), (.05, .02), (0, .02)], seg=9, limit=40, tint="#7a5a46")
        else:
            r, seg = b.r, 9 if plain else 11
            lathe(m, "rubber", [(0, -.17), (r, -.17), (r, -.035), *[(r * .92, .006)] * (not plain), (r * .62, -.002)], seg=seg, limit=50, tint="#2b2a28")          # one sees its back under the car
            lathe(m, "steel", [(r * .63, -.002), (r * .38, -.036)], seg=seg, limit=50, tint="#8f908c"), lathe(m, "chrome", [(r * .39, -.036), (0, .012)], seg=seg, limit=50, tint="silver")
    if stands == "blocks":
        at = y + (.56 if y < 0 else -.56)
        box(m, "cinder", (s * (b.half - .32), at - .2, 0), (s * (b.half - .12), at + .2, b.sill - .035), 0, hide="b", tint="silver")
        box(m, "bare", (s * (b.half - .36), at - .14, b.sill - .035), (s * (b.half - .08), at + .14, b.sill + .004), 0, hide="t", tint="tan")


def _lining(m, b, line, shelf):
    """What one sees of its inside: a floor that goes up and down along the points (y, z) of line, and walls that lean out until they meet the cabin below
    its windows."""
    def ends(y, z):
        w = float(b.wide(y, b.top(0.))) - IN + .018 - .06 * (shelf - z)
        return (-w, y, z), (w, y, z)
    floor, walls = [], []
    for a, c in zip(line, line[1:]):
        (p, q), (o, r) = ends(*a), ends(*c)
        floor.append([p, q, r, o])
        if a[1] == c[1] < shelf:
            (u, v), (t, w) = ends(a[0], shelf), ends(c[0], shelf)
            walls += [[p, o, t, u], [r, q, v, w]]
    m.quads("smooth", floor, tint="#1d1b1a"), m.quads("smooth", walls, tint="#3d332c")


def _inside(m, b, seats):
    """Its lining, benches, a dashboard and the wheel. Behind the last bench lies a shelf, and in an estate the floor for the luggage, high enough for the wheels."""
    (rear, fore), floor, shelf = b.cab[:2], b.sill + .1, b.belt - .02
    dash, back = fore - .42, max(rear + .08, b.axles[0] + b.arch + .03)
    deck = shelf if b.bed else b.r + b.arch + .03 if back - rear > 1 else shelf - .1
    _lining(m, b, [(rear - .06, shelf), (rear - .06, deck), (back, deck), (back, floor), (dash, floor), (dash, shelf), (fore + .06, shelf)][bool(b.bed):], shelf)
    w = float(b.wide(back, b.top(0.))) - IN - .07
    for at in [dash - .55] + [back + .38] * (b.seats > 1):
        box(m, "smooth", (-w, at - .26, floor + .04), (w, at + .26, floor + .3), 0, hide="b", tint=seats)
        with m.at(0, at - .25, floor + .28, tip=-14):
            box(m, "smooth", (-w, -.07, 0), (w, .05, .5), .025, 9., "b", tint=seats)
    hoop(m, (-.36, dash - .1, shelf + .02), (0, -.55, .83), .18, .012, "plastic", 9, "#1a1817")


# what is fixed to it --------------------------------------------------------------------------------------------------

def _face(m, b, front, trim, plate, plain, glass):
    """Bumper, lamps, grille and number plate of the nose or of the tail, drawn as on a wall: outside is -y."""
    y = b.long * (2 * front - 1)
    high, half, low = float(b.top(y)), float(b.wide(y, .6)), b.sill + .13
    chrome = dict(stuff="chrome", tint="silver") if trim == "chrome" else dict(stuff="plastic", tint="#1c1d1f")
    with m.at(0, y, 0, turn=180 * front):
        box(m, lo=(-half - .03, -.11, low), hi=(half + .03, -.015, low + .115), bevel=0 if plain else .018, cut=9., **chrome)
        for s in (-1, 1):
            box(m, lo=(s * (half + .03), -.03, low + .01), hi=(s * (half + .005), .26, low + .105), bevel=0, **chrome)
        _lamps(m, b, high - .065, half, plain, LENS[bool(glass)]) if front else _tails(m, b, high - .065, half, plain)
        at, draw = ((-.1125, low + .057), m.both) if front else ((-.006, high - .09), m.grid)                         # on its bumper one sees it from behind too
        draw("smooth", [[(a * .155, at[0], at[1] + c * .0625) for a in (-1, 1)] for c in (-1, 1)], tint="cream")
        if plate:
            flat(m, "smooth", [("navy", moved(lay(plate, "block", fit=(.27, .075), fine=.1), 0, at[1]))], at[0] - .002)


def _lamps(m, b, z, half, plain, lens):
    """The nose: a grille between two lamps, blinkers at the corners."""
    m.quads("smooth", [[(-half + .05, -.003, z - .075), (half - .05, -.003, z - .075), (half - .05, -.003, z + .07), (-half + .05, -.003, z + .07)]], tint="#121314")
    if not plain:
        bars(m, "chrome", [(-half + .36, v - .006, half - .36, v + .006) for v in np.linspace(z - .066, z + .062, 5)], -.016, -.003, "lr", tint="silver")
    for s in (-1, 1):
        if b.round:
            with m.at(s * (half - .2), -.003, z, tip=90):
                lathe(m, "chrome", [(.1, 0), (.102, .02), (.084, .024)], seg=8 if plain else 11, limit=40, tint="silver"), lathe(m, "smooth", [(.085, .02), (.05, .036), (0, .041)][::2 if plain else 1], seg=8 if plain else 11, limit=90, tint=lens)
        else:
            x = s * (half - .222)
            box(m, "chrome", (x - .12, -.02, z - .068), (x + .12, -.003, z + .064), 0, hide="f", tint="silver")
            box(m, "smooth", (x - .108, -.03, z - .056), (x + .108, -.02, z + .052), 0, hide="f", tint=lens)
        box(m, "plastic", (s * (half - .072) - .022, -.02, z - .05), (s * (half - .072) + .022, -.003, z + .046), 0, hide="f", tint="orange")


def _tails(m, b, z, half, plain):
    for s in (-1, 1):
        box(m, "plastic", (s * (half - .04), -.018, z - .075), (s * (half - .34), .02, z + .035), 0, hide="f", tint="#a3201c")
        if not plain:
            box(m, "plastic", (s * (half - .2), -.021, z - .066), (s * (half - .27), 0, z + .026), 0, hide="f", tint="#d9d6cc")


def _lettered(m, b, words, ink, sign):
    """What is painted on both flanks, and the lit sign on the roof."""
    for s in (-1, 1) if words else ():
        y, z = sum(b.doors[-2:]) / 2, (b.r + b.arch + b.top(0.)) / 2 - .065
        size, out = (.62, .14), b.half + .02
        if b.seats < 2 and b.bed is None:                                                                          # the blind side of a van
            (y, _), z, size = (b.cab[0] * .5 + b.doors[0] * .5, 0), b.belt + (b.high - b.belt) * .5, (1.9, .42)
        with m.along((s * out, y - s), (s * out, y + s)):
            flat(m, "smooth", [(ink, moved(lay(words, "block", fit=size, fine=.08), 1., z))], over=onto(m, .003, .35, .4))
    if sign:
        at = (b.cab[2] + b.cab[3]) / 2 + .2
        box(m, "plastic", (-.24, at - .07, b.high + .02), (.24, at + .07, b.high + .19), 0, hide="b", tint="#f3d98a")
        for turn in (0, 180):
            with m.at(0, at, 0, turn=turn):
                flat(m, "smooth", [("charcoal", moved(lay(sign, "block", fit=(.38, .1), fine=.08), 0, b.high + .115))], -.073)


def _seams(m, b, trim):
    """The gaps round the doors and beside the bonnet, handles, a strip along the side, mirrors, wipers."""
    handles, strip = dict(stuff="chrome", tint="silver") if trim == "chrome" else dict(stuff="plastic", tint="#1c1d1f"), b.r + b.arch - .12
    for s in (-1, 1):
        for y in (*b.doors, *([b.bed] if b.bed else [])):
            p, _ = b.side(s, np.array([y - .004, y + .004]), off=.0016)
            m.grid("smooth", p, np.broadcast_to((s * 1., 0, 0), p.shape), tint="#15130f")
        y = np.array([b.cab[1] + .02, *b.line[0][-2:]])
        edge, h = s * (b.wide(y, b.top(y)) - IN), b.top(y) + UP + .0025
        m.grid("smooth", np.stack([np.stack([edge + d, y, h], -1) for d in (-.008 - .004 * s, -.004 * s)], 1), tint="#15130f")
        for y in b.doors[:-1]:
            z = b.top(y) - .085
            box(m, lo=(s * (b.wide(y, z) - .004), y + .06, z - .013), hi=(s * (b.wide(y, z) + .018), y + .19, z + .013), bevel=0, hide="lr"[s < 0], **handles)
        a, c = b.axles[0] + b.arch + .015, b.axles[1] - b.arch - .015
        x = b.wide(a, strip) + .007
        m.quads(q=_looking([[(s * x, a, strip), (s * x, c, strip), (s * x, c, strip + .028), (s * x, a, strip + .028)]], (s * 9., 0, 1.)), **handles)
        y = b.cab[0] + (b.cab[1] - b.cab[0]) * .9
        box(m, lo=(s * (b.low + .035), y - .03, b.belt - .02), hi=(s * (b.low + .17), y + .03, b.belt + .1), bevel=0, **handles)
        at = np.array([[_screen(b, 1)(u - .35 + .35 * s, v + .05 * (u > 0)) for u in (.62, 0)] for v in (.1, .13)]) + (0, .01, .005)
        m.both("plastic", at, thick=.001, tint="#15130f")


def _rust(m, b, much):
    """Rust that comes through along the sills and round the arches, and in blooms on the bonnet."""
    lids = [(b.cab[1] + .05, b.long - .02, .03)] + [(.02 - b.long, b.cab[0] - .05, .02)] * (b.bed is None)
    nets = [(*b.side(s, b.ys, slice(0, 2), .0022), .95, .1) for s in (-1, 1)]                                 # how thick it is along their lower line and along the upper one
    nets += [(np.stack([b.across(y, crown) for y in np.linspace(y0, y1, 4)]) + (0, 0, .004), np.broadcast_to((0., 0, 1), (4, len(ACROSS), 3)), .39, .39) for y0, y1, crown in lids]
    for p, n, low, high in nets:
        q, flat_on = p.reshape(-1, 3), np.broadcast_to(n.mean((0, 1)), p.shape).reshape(-1, 3)
        share = np.repeat([low, high], [p.shape[1], len(q) - p.shape[1]])
        fade = np.clip(.3 + much * share * (.35 + .65 * (1 + noise(q, .5, 3.))), 0, 1)
        m.grid("rustspots", p, n, box_uv(q, flat_on) + m.slide(2), tint="#c2ab95", fade=fade)

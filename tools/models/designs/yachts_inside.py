"""Rooms in boats that one can walk into: a house with real openings cut through its skin and its lining, glass that is a dark mirror from outside and clear from inside, floors
and ceilings, a sliding door that stands open, a helm, a short galley, a stair that goes down to a shut door.

Everything starts from a yachts_form.Shell. House() lays a Shell flat: s is metres round her from the middle of the front, starboard above 0, z the height. Openings are given
in numbers one knows, (y, z) for the sides and (x, z) for the front, and House turns them into places on that sheet; skin, lining and reveals are then cut along the same points,
so nothing gapes. The order that works: skin(), lining(), reveals(), panes(), then end_wall() with slider(), then level() for floor and ceiling.

Walls' frames here have their outside at -y, as everywhere in the forge.
"""
import numpy as np

from parts import lamps
from parts.glasswalls import bars
from shop import letters
from shop.mesh import unit
from shop.outline import fill, grow, wound
from shop.solids import beam, box, lathe, plate, rod, tube

from . import owned_things as made

DARK, INK, WHITE, STEEL = "#1d2023", "#0f1113", "#eceae3", "#b9bdbd"
OUTER, INNER = ((.012, .016, .02), .82), ((.62, .74, .76), .08)          # glass from outside and from inside: tint and how much it hides


# a house with openings ----------------------------------------------------------------------------------------

class House:
    """A Shell with openings. sides: outlines in (y, z), each cut on both sides of her; front: outlines in (x, z) round her nose. thick: from skin to lining.
    cut: no triangle longer than that; smaller for tight bends."""

    def __init__(self, shell, sides=(), front=(), thick=.09, cut=.36):
        self.shell, self.thick, self.cut = shell, thick, cut
        self.holes = [self.ring(q, way) for q in sides for way in (1, -1)] + [self.ring(q) for q in front]

    def _rows(self, z):
        """Her outline at each height, from the middle of the front to the starboard quarter, and how far along it each corner is."""
        rows = self.shell._rows(np.asarray(z, float))[:, ::-1]
        run = np.concatenate([np.zeros((len(rows), 1)), np.cumsum(np.linalg.norm(np.diff(rows[..., :2], axis=1), axis=2), 1)], 1)
        return rows, run

    def _bare(self, s, z):
        rows, run = self._rows(z)
        a, n = np.clip(np.abs(s), 0, run[:, -1] - 1e-9), np.arange(len(rows))
        k = np.clip((run <= a[:, None]).sum(1) - 1, 0, run.shape[1] - 2)
        t = ((a - run[n, k]) / (run[n, k + 1] - run[n, k]))[:, None]
        p = rows[n, k] * (1 - t) + rows[n, k + 1] * t
        return np.column_stack([p[:, 0] * np.where(np.asarray(s) < 0, -1, 1), p[:, 1], np.clip(z, *self.shell.z[[0, -1]])])

    def spot(self, s, z, deep=0.):
        """Points at s and z, deep metres inside the skin, and the ways out of it."""
        s, z = np.broadcast_arrays(np.atleast_1d(np.asarray(s, float)), np.asarray(z, float))
        p, e = self._bare(s, z), .05
        n = unit(np.cross(self._bare(s + e, z) - self._bare(s - e, z), self._bare(s, z + e) - self._bare(s, z - e)))
        bend = self._rows(z)[0][:, -1 - self.shell.nose_from, 1]                  # where the front begins to bend at that height
        n *= np.sign(n[:, 0] * p[:, 0] + n[:, 1] * (p[:, 1] - bend + 1.))[:, None]
        return p - n * np.reshape(deep, (-1, 1)), n

    def side(self, y, z):
        """s of places on her starboard side at y and z."""
        rows, run = self._rows(np.broadcast_to(z, np.shape(y)))
        return np.array([np.interp(-a, -r[:, 1], k) for a, r, k in zip(y, rows, run)])

    def front(self, x, z):
        """s of places on her front at x and z."""
        rows, run = self._rows(np.broadcast_to(z, np.shape(x)))
        k = rows.shape[1] - self.shell.nose_from
        return np.array([np.sign(a) * np.interp(abs(a), r[:k, 0], u[:k]) for a, r, u in zip(x, rows, run)])

    def ring(self, corners, way=0):
        """A closed outline on the flat sheet. way: 1 starboard, -1 port, both with corners in (y, z); 0 the front, corners in (x, z)."""
        q = dense(corners, self.cut * .5)
        flat = np.column_stack([self.side(q[:, 0], q[:, 1]) * way if way else self.front(q[:, 0], q[:, 1]), q[:, 1]])
        return dense(wound(flat), self.cut * .97)

    def _whole(self, low, top):
        """The outline of both her sides between two lines of (y, z) that run from aft to bow."""
        half = []
        for line in (low, top):
            q = dense(line, self.cut * .9, closed=False)
            half.append(np.column_stack([self.side(q[:, 0], q[:, 1]), q[:, 1]]))
        (a, b), flip = half, (-1, 1)
        return dense(_apart(np.concatenate([a[::-1] * flip, b * flip, b[::-1], a])[::-1]), self.cut * .97)

    def _levels(self, low, top):
        z, y = self.shell.z, self.shell.net[0, 0, 1]
        return [line if line is not None else [(y, k), (99., k)] for line, k in ((low, z[0]), (top, z[-1]))]

    def _lay(self, m, stuff, loop, holes, deep, way, **look):
        """A piece of the flat sheet bent onto her. way 1 faces out, -1 in."""
        p, t = meshed(loop, holes, self.cut)
        at, n = self.spot(p[:, 0], p[:, 1], deep)
        a, b, c = (at[t[:, k]] for k in range(3))
        turned = (np.cross(b - a, c - a) * n[t[:, 0]]).sum(1) * way < 0
        t[turned] = t[turned][:, ::-1]
        m.put(stuff, at, t, n * way, p, **look)

    def skin(self, m, tint=WHITE, stuff="gelcoat", low=None, top=None, deep=0., **look):
        """Her outside with the openings in it. low and top: lines of (y, z) from aft to bow where it ends, for a skirt that follows a deck; a y past her nose is her middle."""
        self._lay(m, stuff, self._whole(*self._levels(low, top)), self.holes, deep, 1, tint=tint, **look)

    def lining(self, m, tint=WHITE, stuff="gelcoat", low=None, top=None, **look):
        """Her inside, thick behind the skin; low and top as in skin(). On a front that leans far back it ends thick lower than top says: let it run on past the ceiling."""
        self._lay(m, stuff, self._whole(*self._levels(low, top)), self.holes, self.thick, -1, tint=tint, **look)

    def reveals(self, m, tint=WHITE, rim=INK, stuff="gelcoat", lip=.024):
        """The sides of the openings: a dark gasket so deep as lip, then the lining's colour."""
        for loop in self.holes:
            for a, b, what, paint in ((0, lip, "rubber", rim), (lip, self.thick, stuff, tint)):
                self._around(m, what, loop, a, b, paint)

    def _around(self, m, stuff, loop, a, b, tint):
        p, q = (self.spot(loop[:, 0], loop[:, 1], d)[0] for d in (a, b))
        faces = np.stack([p, np.roll(p, -1, 0), np.roll(q, -1, 0), q], 1)
        n = np.cross(faces[:, 1] - faces[:, 0], faces[:, 3] - faces[:, 0])
        inward = (n * (p.mean(0) - faces.mean(1))).sum() > 0
        m.quads(stuff, faces if inward else faces[:, ::-1], tint=tint)

    def panes(self, m, outer=OUTER, inner=INNER, joints=(), front=(), bar=.05, tint=DARK, sunk=.012):
        """Glass in every opening, one sheet seen from outside and one from inside. outer and inner: tint and fade. joints on the sides, each ((y, z), (y, z)), and front, in
        (x, z): where two sheets meet, a black line outside and a post bar wide behind it."""
        for loop in self.holes:
            self._lay(m, "glass", loop, (), sunk, 1, tint=outer[0], fade=outer[1])
            self._lay(m, "glass", loop, (), sunk + .014, -1, tint=inner[0], fade=inner[1])
        for line, way in [(j, w) for j in joints for w in (1, -1)] + [(j, 0) for j in front]:
            (a, b), (z0, z1) = np.transpose(line)
            u, z = np.linspace(a, b, 4), np.linspace(z0, z1, 4)
            self._joint(m, self.side(u, z) * way if way else self.front(u, z), z, bar, tint, sunk)

    def _joint(self, m, s, z, bar, tint, sunk):
        (p, n), (q, _) = self.spot(s, z, sunk - .003), self.spot(s, z, sunk + .018 + bar * .5)
        side = unit(np.cross(n, np.gradient(p, axis=0))) * .008
        strip = np.stack([p[:-1] - side[:-1], p[:-1] + side[:-1], p[1:] + side[1:], p[1:] - side[1:]], 1)
        m.quads("rubber", np.concatenate([strip[:, ::-1], strip]), tint=INK)
        for a, b, up in zip(q, q[1:], n):
            beam(m, "gloss", a, b, bar, bar, up=up, bevel=0, tint=tint, vary=0)

    def edge(self, m, line, tint=WHITE, stuff="gelcoat", a=0., b=None, down=False):
        """Closes the gap between skin and lining along a line of (y, z) from aft to bow: the head of a low wall, the sill under a windscreen. a and b: from how deep to how deep, skin to lining
        if left out; down=True faces down, for the lip under an overhang. Returns its middle, port to starboard."""
        q = dense(line, self.cut * .6, closed=False)
        s = self.side(q[:, 0], q[:, 1])
        s, z = np.concatenate([-s, s[::-1]]), np.concatenate([q[:, 1], q[::-1, 1]])
        keep = np.r_[True, np.abs(np.diff(s)) > 1e-6]
        (p, _), (r, _) = self.spot(s[keep], z[keep], a), self.spot(s[keep], z[keep], self.thick if b is None else b)
        m.grid(stuff, np.stack([p, r] if down else [r, p]), tint=tint)
        return (p + r) / 2

    def inner(self, z, gap=0., y=None):
        """The outline of the room at height z, counter-clockwise from the starboard quarter, gap clear of the lining (below 0 it reaches into the wall); y cuts it off there."""
        rim = self.shell.rim(z)
        s = np.concatenate([v := self._rows([z])[1][0][::-1], -v[-2::-1]])
        n = self.spot(s, z)[1][:, :2]
        long = np.linalg.norm(n, axis=1, keepdims=True)
        q = rim - n / long * (self.thick / long + gap)
        if y is None:
            return q
        fore = q[:, 1] <= y
        x = np.interp(y, q[:len(v), 1], q[:len(v), 0])
        k = np.argmin(fore)
        return np.concatenate([q[:k], [(x, y), (-x, y)], q[k:][fore[k:]]])


def dense(line, step, closed=True):
    """The same outline with corners no further apart than step."""
    q = np.asarray(line, float)
    ends = np.roll(q, -1, 0) if closed else q[1:]
    out = [a + (b - a) * np.linspace(0, 1, max(1, int(np.ceil(np.linalg.norm(b - a) / step))), endpoint=False)[:, None] for a, b in zip(q, ends)]
    return np.concatenate(out + ([] if closed else [q[-1:]]))


def within(p, loop):
    """Which points of a flat sheet lie inside an outline."""
    a, b = loop, np.roll(loop, -1, 0)
    x, y = p[:, :1], p[:, 1:]
    up = (a[:, 1] > y) != (b[:, 1] > y)
    rise = np.where(a[:, 1] == b[:, 1], 1., b[:, 1] - a[:, 1])
    return (up & (x < a[:, 0] + (y - a[:, 1]) / rise * (b[:, 0] - a[:, 0]))).sum(1) % 2 == 1


def meshed(loop, holes, step):
    """Even triangles over an outline with holes that keep its own corners and add none to its edges: what bends well. Points and index triples."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    loops = [loop, *holes]
    edge, count = np.concatenate(loops), np.cumsum([0] + [len(q) for q in loops])
    grid = np.stack(np.meshgrid(*(np.linspace(a, b, max(2, int((b - a) / step) + 1))[1:-1] for a, b in zip(edge.min(0), edge.max(0)))), -1).reshape(-1, 2)
    inside = lambda p: within(p, loop) & ~sum((within(p, h) for h in holes), np.zeros(len(p), bool))
    clear = np.linalg.norm(grid[:, None] - edge[None], axis=2).min(1, initial=9.) > step * .45
    p = np.concatenate([edge, grid[clear & inside(grid)]])
    sides = [(k, k + 1 if k + 1 < b else a) for a, b in zip(count, count[1:]) for k in range(a, b)]
    at, _, faces, *_ = delaunay_2d_cdt([Vector(v) for v in p], sides, [], 0, 1e-6)
    at, t = np.array([tuple(v) for v in at]), np.array(faces)
    return at, t[inside(at[t].mean(1))]


def _apart(q):
    """Without corners that lie on the one before."""
    return q[np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-5]


# floors, ceilings, flat walls ---------------------------------------------------------------------------------

def level(m, stuff, outline, z, holes=(), down=False, fore=True, **look):
    """A level sheet of any outline in (x, y), with holes: a floor, or a ceiling with down=True. fore: its boards run fore and aft."""
    q, t = fill(wound(outline), [wound(h) for h in holes])
    way = -1 if down else 1
    m.put(stuff, np.insert(q, 2, z, 1), t[:, ::way], np.tile((0., 0, way), (len(q), 1)), q[:, ::-1 if fore else 1] + m.slide(), **look)


def ceiling(m, outline, z, spots=(), strips=(), tint="white", stuff="smooth", lines=()):
    """A ceiling at z: outline from House.inner(z, -.03). spots: (x, y, whether it lights the room). strips: (how far in from the outline, stuff, tint) of light all round it:
    "led" only glows, "neon" throws its colour about after dark. lines: (x, y0, y1), bands of warm light let
    into it that one sees from outside through the dark glass at night."""
    level(m, stuff, outline, z, down=True, tint=tint)
    for x, y, on in spots:
        lamps.downlights(m, ((x, y, z),), .09 if on else .06, lights=on)
    for x, y0, y1 in lines:
        m.quads("led", [[(x - .035, y0, z - .005), (x - .035, y1, z - .005), (x + .035, y1, z - .005), (x + .035, y0, z - .005)]], tint="#ffe2b8")
    for gap, what, paint in strips:
        q = grow(wound(outline), -gap)
        r = grow(q, -.03)
        a, b = np.insert(q, 2, z - .006, 1), np.insert(r, 2, z - .006, 1)
        m.quads(what, np.stack([a, b, np.roll(b, -1, 0), np.roll(a, -1, 0)], 1), tint=paint)


def glass(m, corners, outer=OUTER, inner=INNER, gap=.014):
    """A flat pane in a wall's frame: four corners, counter-clockwise seen from outside, dark from there and clear from inside."""
    q = np.asarray(corners, float)
    m.quads("glass", [q], tint=outer[0], fade=outer[1])
    m.quads("glass", [(q + (0, gap, 0))[::-1]], tint=inner[0], fade=inner[1])


def end_wall(m, house, y, hole, z0=None, z1=None, tint=WHITE, thick=.09):
    """The flat wall across the after end of a House at y, with one hole (x0, z0, x1, z1) in it for a slider(). Both its faces; z0 and z1 where it ends below and above."""
    z = np.linspace(house.shell.z[0] if z0 is None else z0, house.shell.z[-1] if z1 is None else z1, 5)
    x = np.array([house.shell.half(y, v) for v in z]) - .004
    a, b, c, d = hole
    with m.at(0, y, 0):
        plate(m, "gelcoat", np.concatenate([np.column_stack([x, z]), np.column_stack([-x, z])[::-1]]), thick, holes=[[(a, b), (c, b), (c, d), (a, d)]], tint=tint)


def slider(m, x0, x1, z0, z1, way=(-.5, .5), posts=(), tint=DARK, deep=.07, pull="silver", outer=OUTER, inner=INNER):
    """A glass wall in a wall's frame, from x0 to x1 and z0 to z1, its door slid open: nothing stands between the two x of way but a flat sill. posts: where else a sheet ends.
    The leaf of the door is parked behind the sheet to the right of the way, or to the left if that is wider."""
    a, b, w = *way, .045
    sides = sorted({x0, a, b, x1, *posts})
    bars(m, "steel", [(x0, z1 - w, x1, z1), (x0, z0, a, z0 + w), (b, z0, x1, z0 + w)] + [(min(max(x - w / 2, x0), x1 - w), z0 + w, max(min(x + w / 2, x1), x0 + w), z1 - w) for x in sides],
         0, deep, back=True, tint=tint)
    box(m, "steel", (a, -.01, z0 - .02), (b, deep + .01, z0 + .012), .003, hide="b", tint=STEEL)
    for u, v in zip(sides, sides[1:]):
        if u != a:
            glass(m, [(u, deep * .3, z0 + w), (v, deep * .3, z0 + w), (v, deep * .3, z1 - w), (u, deep * .3, z1 - w)], outer, inner)
    long, right = b - a, x1 - b >= a - x0
    u = min(b + .03, x1 - long) if right else max(a - long - .03, x0)
    with m.at(0, deep + .015, 0):
        bars(m, "steel", [(u, z0 + .01, u + long, z0 + .06), (u, z1 - .06, u + long, z1 - .01), (u, z0 + .06, u + .05, z1 - .06), (u + long - .05, z0 + .06, u + long, z1 - .06)], 0, .03, back=True, tint=tint)
        glass(m, [(u + .05, .01, z0 + .06), (u + long - .05, .01, z0 + .06), (u + long - .05, .01, z1 - .06), (u + .05, .01, z1 - .06)], outer, inner)
        x = u + .025 if right else u + long - .025
        box(m, "chrome", (x - .008, .03, z0 + .8), (x + .008, .055, z0 + 1.25), .004, tint=pull)


# what stands in it --------------------------------------------------------------------------------------------

def helm(m, x, y, z, wide=1.6, high=.86, deep=.55, screens=3, tint=DARK, pad="#8d8f8c", glow="#0f5f86", land="#c9b26a", wheel="black", rim="rubber", lid=True):
    """A lower helm. Its front stands at y, whoever steers stands at -y of it and looks to +y; x is its middle, z the floor. A box wide and high with a raked panel: screens (a
    chart, a radar, the engines), a wheel, two throttles, switches, a compass and a radio. lid=False leaves the top off where a dashboard runs on. 900 triangles."""
    with m.at(x, y, z):
        box(m, "gelcoat", (-wide / 2, 0, 0), (wide / 2, deep, high - .1), .02, hide="bf", tint=tint)
        box(m, "canvas", (-wide / 2 + .02, -.05, high - .17), (wide / 2 - .02, .05, high - .09), .03, tint=pad)
        slope = np.array([(0, high - .1), (.3, high + .12), (deep, high + .12)][:3 if lid else 2])
        for (a, b), (c, d) in zip(slope, slope[1:]):
            m.quads("gelcoat", [[(-wide / 2, a, b), (wide / 2, a, b), (wide / 2, c, d), (-wide / 2, c, d)]], tint=tint)
        for s in (-1, 1):
            m.quads("gelcoat", [[(s * wide / 2, 0, high - .1), (s * wide / 2, deep, high - .1), (s * wide / 2, deep, high + .12), (s * wide / 2, .3, high + .12)][::s]], tint=tint)
        with m.at(0, 0, high - .1, tip=np.degrees(np.arctan2(.22, .3))):
            _screens(m, wide, screens, glow, land)
            for k in range(8):
                box(m, "plastic", (wide / 2 - .33 + .035 * k, .035, .001), (wide / 2 - .312 + .035 * k, .065, .014), 0, hide="b", tint="white" if k != 5 else "red")
        _wheel(m, 0, -.09, high - .02, wheel, rim)
        with m.at(min(wide * .33, .5), .03, high - .07):                                             # two levers on a low block
            box(m, "chrome", (-.07, -.05, 0), (.07, .07, .05), .012, hide="b", tint="silver")
            for s in (-1, 1):
                rod(m, "chrome", (s * .035, .01, .04), (s * .035, .05 + .02 * s, .17), .008, 6, tint="silver"), box(m, "plastic", (s * .035 - .018, .035 + .02 * s, .16), (s * .035 + .018, .07 + .02 * s, .2), .008, tint="black")
        if lid:
            lathe(m, "plastic", [(.07, 0), (.075, .03), (.055, .085), (0, .1)], 0, .4, high + .12, 12, tint="black")


def _screens(m, wide, count, glow, land):
    """Screens side by side on the raked panel: a chart with an island on it, a radar with its rings, bars of the engines."""
    w = min((wide - .2) / max(count, 1), .46)
    for k in range(count):
        with m.at((k - (count - 1) / 2) * w, .215, 0):
            a, b = w / 2 - .012, .115
            box(m, "plastic", (-a, -b, 0), (a, b, .014), .005, hide="b", tint="black")
            m.quads("led", [[(.012 - a, .012 - b, .0155), (a - .012, .012 - b, .0155), (a - .012, b - .012, .0155), (.012 - a, b - .012, .0155)]], tint=glow if k != 1 else "#07160f")
            _shown(m, k, a, b, land)


def _shown(m, k, a, b, land):
    t = np.linspace(0, 2 * np.pi, 13)[:-1]
    if k == 0:
        r = np.array([.3, .42, .34, .5, .38, .3, .44, .36, .28, .4, .46, .33])
        q = np.column_stack([a * (.25 + r * np.cos(t)), b * (.1 + 1.3 * r * np.sin(t)), np.full(12, .017)])
        m.put("led", q, [(0, i, i + 1) for i in range(1, 11)], tint=land)
    elif k == 1:
        for r in (.45, .85):
            rings = [np.column_stack([b * v * np.cos(t), b * v * np.sin(t), np.full(12, .017)]) for v in (r, r - .05)]
            m.quads("led", np.stack([rings[0], np.roll(rings[0], -1, 0), np.roll(rings[1], -1, 0), rings[1]], 1), tint="#2fae62")
        m.quads("led", [[(.3 * b, .5 * b, .0175), (.42 * b, .5 * b, .0175), (.42 * b, .62 * b, .0175), (.3 * b, .62 * b, .0175)]], tint="#e8c23a")
    else:
        for i, h in enumerate((.9, .84, .5, .2)):
            x = a * (-.6 + .4 * i)
            m.quads("led", [[(x - .018, -.75 * b, .017), (x + .018, -.75 * b, .017), (x + .018, (-.75 + 1.4 * h) * b, .017), (x - .018, (-.75 + 1.4 * h) * b, .017)]], tint="#e0e6e6" if i < 3 else "#e2452f")


def _wheel(m, x, y, z, spokes, rim, r=.2):
    """A steering wheel that leans towards whoever holds it."""
    with m.at(x, y, z, tip=58):
        t = np.linspace(0, 2 * np.pi, 15)
        tube(m, rim, np.column_stack([r * np.cos(t), r * np.sin(t), 0 * t]), .015, 6, end="none", tint=spokes)
        for k in range(3):
            a = np.radians(90 + 120 * k)
            beam(m, "chrome", (0, 0, 0), (r * np.cos(a), r * np.sin(a), 0), .03, .01, bevel=0, tint="silver")
        lathe(m, "plastic", [(.03, -.11), (.045, -.01), (.045, .012), (0, .018)], seg=10, tint=spokes)


def galley(m, long=2.2, tall=.62, deep=.58, high=.9, head=1.95, tint="#d8d5cc", top="#3a3d40", front="gloss", knobs="steel", hob=True):
    """A short galley in a wall's frame, from x = 0 on, its floor at z = 0: a cupboard as high as head and so wide as tall with the fridge and the oven in it (tall=0 for none),
    then a worktop long metres with a sink, a tap and two rings. high: where the worktop's underside is; keep it under the window sill. 700 triangles."""
    x = tall
    if tall:
        box(m, front, (0, -deep, .06), (tall, 0, head), .006, hide="b", tint=tint), box(m, "dark", (.02, -deep + .05, 0), (tall - .02, 0, .06), 0, hide="bft")
        for low, up, paint in ((.1, 1.0, tint), (1.02, 1.5, INK), (1.52, head - .03, tint)):
            box(m, front, (.01, -deep - .018, low), (tall - .01, -deep, up), .004, hide="f", tint=paint)
        rod(m, "chrome", (.07, -deep - .05, .3), (.07, -deep - .05, .9), .009, 6, tint="silver"), rod(m, "chrome", (.08, -deep - .05, 1.45), (tall - .08, -deep - .05, 1.45), .009, 6, tint="silver")
    hole = (x + long * .58, -deep + .12, x + long * .58 + .42, -.14)
    made.cupboards(m, x, x + long, deep, high=high, tint=tint, stuff=front, drawers=(1,), knobs=knobs, panels=False, width=.55)
    made.top(m, x, x + long, deep + .03, high, "gloss", top, hole=hole), made.sink(m, hole, high + .035, tint=STEEL, stuff="steel", tap="chrome", tall=.26)
    for v in (.16, .4) if hob else ():
        lathe(m, "iron", [(.1, 0), (.1, .012), (.085, .016), (0, .014)], x + long * .22, -deep + v, high + .035, 14, tint=INK)


def down(m, x, y, z, wide=.8, steps=5, rise=.2, going=.25, tint="#d9d4c8", tread="teak", door="#b08a5c", head=1.0, sign=None):
    """A stair that goes down towards +y from its upper edge at x, y on a floor at z, and ends before a shut door. head: how far the door's wall stands over the upper floor; what is
    forward of it is the caller's to close. sign: words on the door. Returns the hole to leave in the floor, (x0, y0) to (x1, y1)."""
    far, low, w = going * (steps - 1) + .62, -rise * steps, wide / 2
    with m.at(x, y, z):
        for k in range(1, steps + 1):
            y0, y1, v = (k - 1) * going, k * going if k < steps else far, -k * rise
            m.quads(tread, [[(-w, y0, v), (w, y0, v), (w, y1, v), (-w, y1, v)]], [(y0, -w), (y0, w), (y1, w), (y1, -w)])
            m.quads("gelcoat", [[(w, y0, v), (-w, y0, v), (-w, y0, v + rise), (w, y0, v + rise)]], tint=tint)
            box(m, "chrome", (-w, y0 - .002, v + rise - .006), (w, y0 + .022, v + rise + .004), 0, hide="blr", tint="silver")
        for s in (-1, 1):
            m.quads("gelcoat", [[(s * w, 0, low), (s * w, far, low), (s * w, far, 0), (s * w, 0, 0)][::-s]], tint=tint)
        with m.at(0, far, low):
            box(m, "gelcoat", (-w, 0, 0), (w, .05, head - low), 0, hide="bf", tint=tint)
            a, top = min(w - .07, .36), head - low - .07
            box(m, "gloss", (-a, -.025, .01), (a, 0, top), .004, hide="fb", tint=door)
            for u in (-a - .035, a):
                box(m, "gloss", (u, -.035, 0), (u + .035, 0, top + .035), 0, hide="fb", tint=tint)
            lathe(m, "chrome", [(.03, 0), (.03, .01), (.012, .014), (.012, .04)], a - .08, -.06, 1., 8, tint="silver"), rod(m, "chrome", (a - .08, -.06, 1.02), (a - .2, -.06, 1.02), .009, 6, tint="silver")
            if sign:
                with m.at(0, 0, 1.45):
                    box(m, "gloss", (-.17, -.034, -.07), (.17, -.025, .07), 0, hide="f", tint="white"), letters.flat(m, "smooth", [(INK, letters.lay(sign, "plain", fit=(.28, .1), fine=.05))], -.036)
    return [(x - w, y), (x + w, y), (x + w, y + far), (x - w, y + far)]


def barrier(m, a, b, z, high=.82, tint="#8f2f3c", posts=(True, True), sign=None, sag=.14):
    """A rope between two posts of brass across a way in, a card hung on it that looks to the right of the way from a to b. posts=False where it hooks on to a wall."""
    a, b = (np.array([*p, z + high], float) for p in (a, b))
    t = np.linspace(0, 1, 9)[:, None]
    line = a * (1 - t) + b * t - (0, 0, sag) * np.sin(t * np.pi)
    tube(m, "rope", line, .017, 7, end="none", tint=tint)
    for p, stands in zip((a, b), posts):
        if stands:
            lathe(m, "chrome", [(.13, 0), (.13, .012), (.03, .03), (.018, .05), (.018, high), (.032, high + .02), (.02, high + .05), (0, high + .055)], p[0], p[1], z, 12, limit=50, tint="gold")
        else:
            lathe(m, "chrome", [(.03, -.02), (.03, .02), (0, .024)], *p, 8, tint="gold")
    if sign:
        long = float(np.linalg.norm(b - a))
        with m.along(a[:2], b[:2], z + high - sag - .02), m.at(long / 2, -.022):
            box(m, "gloss", (-.17, 0, -.2), (.17, .006, 0), 0, tint="white"), letters.flat(m, "smooth", [(INK, letters.moved(letters.lay(sign, "plain", fit=(.28, .15), fine=.05), 0, -.1))], -.0015)

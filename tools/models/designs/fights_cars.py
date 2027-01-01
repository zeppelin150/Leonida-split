"""Bodies of cars and trucks, put together from pressed sheets: sides with wheel arches, shoulders, lids, a cab with its windows.

A Car knows its own shape: how wide it is at each place along it, how its side bulges, where its belt line and its wheels are. Every part asks it, so a
door, a wing and a bonnet drawn one by one still meet. Front to +y. s is the side: 1 right (+x), -1 left.
"""
import numpy as np

from shop.solids import box, tube

from .fights_skin import coat, dented, rim_steps, sheet, steps

SEAM = .0035          # half the gap between two panels


class Car:
    """plan: half the width along y. tuck: how far the side draws in at each height (0 or less). levels: heights to cut the side at, folds among them.
    top: the upper edge of its sides along y. arches: (y, height, reach, squareness) of each wheel arch. round: the radius of its shoulders, inset how
    far those run on to the seam of bonnet and lid."""

    def __init__(self, plan, tuck, levels, top, arches, sill=.36, round_=.045, inset=.05, paint="white", seed=0., mud=.5, rust=None, primer=None, knocks=((), ()), flare=0., **coats):
        self.plan, self.tuck, self.levels, self.top, self.arches, self.sill = plan, tuck, levels, top, arches, sill
        self.round, self.inset, self.seed, self.mud, self.rust, self.primer, self.knocks, self.flare, self.coats = round_, inset, seed, mud, rust, primer, knocks, flare, coats
        self.paint = self.coat(paint)

    def coat(self, tint, **how):
        return tint if callable(tint) else coat(tint, **{**dict(seed=self.seed, mud=self.mud, sill=self.sill), **self.coats, **how})

    def half(self, y, z):
        """Half the width at a place on its side, swelling a little round the wheels."""
        wide = self.plan(y) + self.tuck(z)
        for at, high, reach, _ in self.arches if self.flare else ():
            far = np.hypot(y - at, z - high) / reach
            wide = wide + self.flare * np.exp(-((far - 1.) / .22) ** 2)
        return wide

    def flank(self, s):
        """Its side as a surface over y and z, with its dents."""
        return dented(lambda y, z: np.stack([s * self.half(y, z), y, z], -1), (-s, 0, 0), self.knocks[s < 0])

    def foot(self, y):
        """The lower edge of its side: the sill, or the wheel arch where there is one."""
        low = np.full(np.shape(y), float(self.sill))
        for at, high, reach, square in self.arches:
            off = np.clip(np.abs(y - at) / reach, 0, 1)
            low = np.where(np.abs(y - at) < reach - 1e-6, np.maximum(low, high + reach * (1 - off ** square) ** (1 / square)), low)
        return low

    def arch_steps(self, y0, y1):
        """Places to cut the side at so that its arches come out round."""
        out = []
        for at, _, reach, square in self.arches:
            a = np.linspace(0, np.pi, 13)
            out += list(at + reach * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / square)) + [at - reach + 1e-4, at + reach - 1e-4]
        return [v for v in out if y0 < v < y1]


def _tint(c, tint):
    """A paint, or the coat of the whole car where none is given."""
    return c.paint if tint is None else c.coat(tint) if not callable(tint) else tint


def side(m, c, s, y0, y1, tint=None, top=None, rust=True, gap=.12, **look):
    """One panel of a side from y0 to y1, its seams left open."""
    y0, y1 = y0 + SEAM, y1 - SEAM
    return sheet(m, c.flank(s), steps(y0, y1, gap, *c.arch_steps(y0, y1)), np.array(c.levels), (s, 0, 0), c.foot, top or c.top, tint=_tint(c, tint), rust=c.rust if rust else None, primer=c.primer if rust else None, **look)


def shoulder(m, c, s, y0, y1, tint=None, drop=0., inset=None, top=None, gap=.16, **look):
    """The round edge along the top of a side, and the flat strip beyond it as far as the seam. drop folds it down again inside, for the rim of a bed."""
    top, inset, r = top or c.top, c.inset if inset is None else inset, c.round

    def S(y, v):
        a, h = np.clip(v, 0, 1) * np.pi / 2, top(y)
        x = c.half(y, h) - r * (1 - np.cos(a)) - inset * np.clip(v - 1, 0, 1)
        return np.stack([s * x, y, h + r * np.sin(a) - drop * np.clip(v - 2, 0, 1)], -1)
    vs = [0, .33, .67, 1, 2] + [2.02, 3] * bool(drop)
    return sheet(m, S, steps(y0 + SEAM, y1 - SEAM, gap), np.array(vs), (s * .5, 0, 1), tint=_tint(c, tint), **{"primer": c.primer, **look})


def lid(m, c, y0, y1, tint=None, crown=.03, bulge=None, knocks=(), rust=None, gap=.16, pull=0., **look):
    """A bonnet or a boot lid between the two shoulders, from y0 to y1, arched by crown. bulge is (half its width, its height); pull draws the corners of its
    front edge back, over a rounded nose."""
    def S(u, y):
        h, y = c.top(y), y - pull * np.abs(u) ** 4 * np.clip((y - y0) / (y1 - y0), 0, 1) ** 5
        flat = np.clip((y1 - y) / .22, 0, 1) ** .5          # its front edge is straight, to meet the nose
        z = h + c.round + crown * (1 - u * u) * flat
        if bulge:
            z = z + flat * bulge[1] * np.clip((bulge[0] - np.abs(u)) / .07 + .5, 0, 1)
        return np.stack([u * (c.half(y, h) - c.round - c.inset - SEAM), y, z], -1)
    us = np.linspace(-1, 1, 9) if not bulge else np.array(sorted([-1, -.8, .8, 1, 0, -bulge[0] * .55, bulge[0] * .55] + [b * bulge[0] + d for b in (-1, 1) for d in (-.04, .04)]))
    return sheet(m, dented(S, (0, 0, -1), knocks), us, steps(y0 + SEAM, y1 - SEAM, gap), (0, 0, 1), tint=_tint(c, tint), rust=rust, primer=c.primer, **look)


class Cab:
    """What stands on the belt line: its sides lean in, its screens lean back. low and high: (rear, front) at the belt and at the roof; wide: half the
    width below and above; rise: how high the glass part is; windows: shares (from, to) of its length on each side."""

    def __init__(self, low, high, belt=1.05, rise=.66, wide=(.8, .66), windows=((.14, .86),), sash=(.1, .9), crown=.05, bow=.04, posts=.1, back=True):
        self.low, self.high, self.belt, self.rise, self.wide, self.windows, self.sash = low, high, belt, rise, wide, windows, sash
        self.crown, self.bow, self.posts, self.back = crown, bow, posts, back

    def across(self, v):
        return self.wide[0] + (self.wide[1] - self.wide[0]) * (.82 * v + .18 * v * v)

    def end(self, v, front):
        return self.low[front] + (self.high[front] - self.low[front]) * v

    def flank(self, s):
        """Its side: u from the rear pillar to the front one, v from belt to roof."""
        return lambda u, v: np.stack([s * self.across(v), self.end(v, 0) * (1 - u) + self.end(v, 1) * u, self.belt + self.rise * v], -1)

    def screen(self, front):
        """Its front or rear: u from -1 to 1 across, v up."""
        k = 1 if front else -1
        return lambda u, v: np.stack([u * self.across(v), self.end(v, front) + k * self.bow * (1 - u * u), self.belt + self.rise * v], -1)

    def roof(self, u, v):
        """u across from -1 to 1, v from -1 at the rear to 1."""
        y = (self.end(1., 0) * (1 - v) + self.end(1., 1) * (1 + v)) / 2 + np.sign(v) * np.abs(v) ** 6 * self.bow * (1 - u * u)
        edge = (np.clip(1 - np.abs(u) ** 5, 0, 1) * np.clip(1 - np.abs(v) ** 9, 0, 1)) ** .5
        return np.stack([u * self.across(1.), y, self.belt + self.rise + self.crown * edge + .015 * (1 - u * u)], -1)


def _unset(S, out, deep):
    """The same surface a little further in, for glass in its frame."""
    return lambda u, v: S(u, v) - np.asarray(out, float) * deep


def cab(m, c, g, inside="#3a3733", glass=("front", "rear", 1, -1), tint=None, roof=True, rust=None, knocks=(), seal=True, pane="#39443f", clear=.5, stuff="steel"):
    """Draws a Cab: pillars, screens, roof, and the glass that is left in it. glass names the openings that still have theirs."""
    paint = _tint(c, tint)
    look = dict(tint=paint, inner=inside, lip=.03, rust=rust, stuff=stuff)
    for s in (1, -1):
        cuts = [v for w in g.windows for v in w]
        holes = [(a, g.sash[0], b, g.sash[1]) for a, b in g.windows]
        vs = np.array([0, g.sash[0], .35, .65, g.sash[1], 1])
        sheet(m, dented(g.flank(s), (-s, 0, 0), knocks), steps(0, 1, .3, *cuts), vs, (s, 0, 0), holes=holes, **look)
        for h in holes:
            glazed(m, g.flank(s), h, (s, 0, 0), s in glass, seal, pane, clear)
    for front in (1, 0):
        _screen(m, g, front, look, knocks, (("rear", "front")[front] in glass, seal, pane, clear))
    if roof:
        sheet(m, dented(g.roof, (0, 0, -1), knocks), rim_steps(5), rim_steps(4), (0, 0, 1), **look)


def _screen(m, g, front, look, knocks, panes):
    """The sheet round the windscreen or the rear window of a cab, and its pane."""
    edge, there = 1 - g.posts / g.wide[0], front or g.back
    h = (-edge, .08 if front else .2, edge, .93)
    S, out = g.screen(front), (0, 2 * front - 1, .2)
    sheet(m, dented(S, (0, 1 - 2 * front, 0), knocks), np.unique([-1, *np.linspace(-edge, edge, 7), 1]), np.array([0, h[1], .5, h[3], 1]), out, holes=[h] if there else [], **look)
    if there:
        glazed(m, S, h, out, *panes)


def glazed(m, S, h, out, whole, seal, pane, clear):
    """What fills a window: its black rubber all round, and glass if nobody has broken it."""
    u0, v0, u1, v1 = h
    if whole:
        sheet(m, _unset(S, out, .012), np.linspace(u0, u1, 5), np.array([v0, v1]), out, stuff="glass", tint=pane, lip=0, fade=clear)
    if seal:
        du, dv = (u1 - u0) * .07, (v1 - v0) * .1
        ring = [(u0 + du, v0), (0, v0), (u1 - du, v0), (u1 - du * .3, v0 + dv * .3), (u1, v0 + dv), (u1, v1 - dv), (u1 - du * .3, v1 - dv * .3), (u1 - du, v1), (0, v1), (u0 + du, v1),
                (u0 + du * .3, v1 - dv * .3), (u0, v1 - dv), (u0, v0 + dv), (u0 + du * .3, v0 + dv * .3), (u0 + du, v0)]
        mid = (u0 + u1) / 2
        u, v = np.array([(mid if a == 0 else a, b) for a, b in ring]).T
        tube(m, "rubber", S(u, v), .013, 4, end="none", tint="#4a4a4a")


def arches(m, c, deep=.31, tint="#1d1b19", both=False):
    """Dark wells behind the wheel arches, closed towards the middle, and the rolled lip along each arch. both lets them be seen from inside the car too."""
    for s in (1, -1):
        for at, high, reach, square in c.arches:
            a = np.linspace(0, np.pi, 11)
            y, z = (at + reach * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / square)), high + reach * np.sin(a) ** (2 / square)
            ring = c.flank(s)(y, z)
            x = np.abs(ring[:, 0])
            tube(m, "steel", ring, .009, 5, end="none", tint=c.paint(ring.mean(0, keepdims=True))[0] ** (1 / 2.2))
            inner = ring.copy()
            inner[:, 0] = s * (x - deep)
            net = np.stack([ring - (s * .008, 0, 0), inner])
            net = net if s > 0 else net[::-1]
            m.grid("iron", net, -_round(net, at, high), tint=tint)
            fan = np.concatenate([inner, [[s * (x[0] - deep), at, high]]])
            t = np.array([(11, k, k + 1) for k in range(10)])
            m.put("iron", fan, t if s > 0 else t[:, ::-1], np.repeat([[s * 1., 0, 0]], 12, 0), tint=tint)
            if both:
                m.grid("iron", net[::-1] + .001 * _round(net[::-1], at, high), _round(net[::-1], at, high), tint=tint)
                m.put("iron", fan - (s * .001, 0, 0), t[:, ::-1] if s > 0 else t, np.repeat([[-s * 1., 0, 0]], 12, 0), tint=tint)


def _round(net, at, high):
    """Normals that look to the axle, for the inside of a wheel arch."""
    from shop.mesh import unit
    return unit(net - np.stack([net[..., 0], np.full(net.shape[:2], at), np.full(net.shape[:2], high)], -1))


def belly(m, c, y0, y1, z=.46, tint="#23201d"):
    """The floor of a body seen from below and from above, and its inner walls up to the belt, so that one never looks out through a door panel."""
    wide = min(float(c.half(y0, z)), float(c.half(y1, z))) - .035
    box(m, "iron", (-wide, y0, z - .02), (wide, y1, z + .02), 0, 1., tint=tint)


def on_side(c, s, y, z, off=.004):
    """Where a flat drawing (x, z) lands when it is painted on a side with its middle at y, z. For shop.letters.flat, as over=."""
    def over(q):
        at, high = y + s * q[:, 0], z + q[:, 1]
        return np.stack([s * (c.half(at, high) + off), at, high], -1), np.repeat([[s * 1., 0, 0]], len(q), 0)
    return over

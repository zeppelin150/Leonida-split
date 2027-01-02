"""Hulls drawn from a few numbers: working boats, motor boats, yachts, cutters, ships, a half-sunk smuggler. Skiffs, pontoons and wrecks are in hulls_more.py.

The bow points to +y and the sea is at z = 0. hull() draws a boat up to her rail and hands back a Hull that knows where everything is:

    h = hulls.hull(m, "lobster", paint="white", bottom="oxblood", stripe="teal")
    x, z = h.rail(2.)                                # the top of her side two metres forward of the middle
    marine.cleat(m, x - .2, 2., h.deck(2.))
    with h.sheet(m) as s:                            # a flat sheet that is pressed onto her starboard side afterwards
        wear.stain(s, "rustrun", 3.1, 1.2, .2, .6)   # x runs along her, z up from the sea, out is -y; left=True is the port side, stern=True the transom
"""
import numpy as np

from shop.finish import noise
from shop.mesh import Model, net_normals, unit
from shop.outline import rounded, wound
from shop.solids import beam, lathe, plate

from . import wear
from .hull_lines import DENSE, FORMS, GROWS, Hull, _ease, _finer, _keep, _mix  # noqa: F401 (the numbers and the shape are kept there, and asked for here)
from .marine import trim


FLAKES = .34               # so far below the rubbing strake a working boat loses paint, metres


# painting -----------------------------------------------------------------------------------------------------

def _soup(h, p, u, v, n=None):
    """A net of corners as loose triangles; each corner knows its height over the paint line and its depth under the rail."""
    rows, cols = p.shape[:2]
    n, flat = net_normals(p) if n is None else n, p.reshape(-1, 3)
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(cols - 1), indexing="ij")
    k = (i * cols + j).ravel()
    fore = np.interp(flat[:, 1], h.ends, (0, 1))
    up, down = flat[:, 2] - h.boot[2] * fore ** 2.5, np.interp(flat[:, 1], h.net[-1, :, 1], h.net[-1, :, 2]) - flat[:, 2]
    a = np.concatenate([flat, n.reshape(-1, 3), np.stack(np.broadcast_arrays(u, v), -1).reshape(-1, 2), up[:, None], down[:, None]], 1)
    return a, np.concatenate([np.stack([k, k + 1, k + cols + 1], -1), np.stack([k, k + cols + 1, k + cols], -1)])


def _opened(soup, outline):
    """Loose triangles less what lies inside a convex outline of (y, z): a port in a bulwark, the side of an open passage."""
    a, t = soup
    q = wound(np.asarray(outline, float))
    sides = a[t][:, :, 1:3]
    near = (sides.min(1) < q.max(0)).all(1) & (sides.max(1) > q.min(0)).all(1)
    pieces, b, u = [(a, t[~near])], a, t[near]
    for (y0, z0), (y1, z1) in zip(q, np.roll(q, -1, 0)) if near.any() else ():
        inside = (y1 - y0) * (b[:, 2] - z0) - (z1 - z0) * (b[:, 1] - y0)
        pieces.append(_keep(b, u, -inside))
        b, u = _keep(b, u, inside)
    return _joined(pieces)


def _joined(pieces):
    """Several lots of loose triangles as one, without the corners that none of them uses."""
    corners, sides, count = [], [], 0
    for a, t in pieces:
        used, t = np.unique(t, return_inverse=True)
        corners.append(a[used]), sides.append(t.reshape(-1, 3) + count)
        count += len(used)
    return np.concatenate(corners), np.concatenate(sides)


def _lined(m, h, soup):
    """The inner face of her plates, where one sees it through what is open."""
    low, end = h.lined
    a, t = _keep(*soup, soup[0][:, 2] - low)
    a, t = _joined([_keep(a, t, end - a[:, 1])])
    if len(t):
        m.put(h.skin, a[:, :3] - a[:, 3:6] * h.thick * .7, t[:, ::-1], -a[:, 3:6], a[:, 6:8], tint=h.tones["paint"])


def _coat(m, h, soup):
    """A piece of her skin in its paints: bottom, boot stripe, a band under the rail, and the side."""
    a, t = soup
    for k, edge, tone in ((8, h.boot[0], h.tones["bottom"]), (8, h.boot[1], h.tones["stripe"]), (9, h.band, h.tones["sheer"]), (9, 1e6, h.tones["paint"])):
        if tone:
            b, q = _keep(a, t, edge - a[:, k])
            a, t = _keep(a, t, a[:, k] - edge)
            used, q = np.unique(q, return_inverse=True)
            if len(used):
                b = b[used]
                m.put(h.foul if (k, edge) == (8, h.boot[0]) else h.skin, b[:, :3], q.reshape(-1, 3), b[:, 3:6], b[:, 6:8], tint=tone)


def loop(h, drop=0., inset=0.):
    """A way round her, counter-clockwise from the starboard quarter: drop below the rail, inset from her skin."""
    p = h.line(h.ribs[-1, :, 2] - drop, h.ribs)
    way = unit(np.gradient(p, axis=0) * (1, 1, 0))
    p = p - np.stack([way[:, 1], -way[:, 0], 0 * way[:, 0]], -1) * inset
    p[0] += way[0] * inset
    last = int(np.argmax(p[:, 0] <= 1e-6)) or len(p)
    tip = p[-1] + (0, h.nose, 0) if last == len(p) else _mix(p[last - 1], p[last], p[last - 1, 0] / max(p[last - 1, 0] - p[last, 0], 1e-9))
    side = p[:last]
    k = np.linspace(-1, 1, 7)[1:-1, None] if h.tuck else np.zeros((0, 1))
    stern = p[0] * (1, 0, 0) * k + p[0] * (0, 1, 1) - np.array([0, h.tuck, 0]) * (1 - k ** 2)
    return np.concatenate([side, [tip * (0, 1, 1)], side[::-1] * (-1, 1, 1), stern])


def room(h, y0, y1, z=None, gap=.05, steps=2):
    """The outline of the free floor inside her from y0 to y1, at height z or on her deck, gap clear of her sides: for cushions, seats and houses. Wall 0 is aft."""
    y = np.linspace(y0, y1, steps + 1)
    x = np.maximum(_edge(h, y, np.array([h.deck(v) for v in y]) if z is None else np.full(len(y), float(z))) - gap, .05)
    return np.roll(np.concatenate([np.stack([x, y], -1), np.stack([-x, y], -1)[::-1]]), 1, 0)


def _skins(h):
    """Nets for one side, the rounded corner to the transom, the transom and the stem, each with its picture's u and v."""
    middle = h.skin_at([.45], np.linspace(0, 3, 49))[:, 0]
    girth = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(middle, axis=0), axis=1))])
    for t in h.rows():
        v = np.interp(t, np.linspace(0, 3, 49), girth)[:, None]
        p = h.skin_at(h.s, t)
        yield "side", p, p[..., 1], v
        edge, c = p[:, 0], h.corner
        in_ = edge - (c, c, 0) * (edge[:, :1] > c * 1.5)
        n = np.stack([np.tile([[.2, -.98, 0.]], (len(t), 1)), net_normals(p)[:, 0]], 1)
        yield "corner", np.stack([in_, edge], 1), np.array([[0, c]]), v, unit(n)
        k = np.linspace(-1, 1, 9)
        stern = np.stack([in_[:, :1] * k, in_[:, 1:2] - h.tuck * (1 - k ** 2), np.repeat(in_[:, 2:], 9, 1)], -1)
        yield "stern", stern, stern[..., 0], stern[..., 2]
        a, tip = np.radians(np.linspace(90, -90, 7)), p[:, -1]
        stem = np.stack([tip[:, :1] * np.sin(a), tip[:, 1:2] + tip[:, :1] * 1.2 * np.cos(a), np.repeat(tip[:, 2:], 7, 1)], -1)
        yield "stem", stem, stem[..., 0], v


def _skin(m, h):
    """The whole outside. Sides are drawn once and mirrored; a narrow strip closes her along the keel."""
    foot = h.ribs[0]
    m.grid(h.foul, np.stack([foot * (v, 1, 1) for v in (1, -1)], 1), tint=h.tones["bottom"])
    for name, p, u, v, *n in _skins(h):
        if name == "stern":                                         # closes the crescent between the keel strip and the bulging transom
            straight = np.column_stack([np.linspace(-1, 1, 9) * h.nose, np.full(9, foot[0, 1]), np.full(9, foot[0, 2])])
            m.grid(h.foul, np.stack([straight, p[0]]), tint=h.tones["bottom"])
        soup = _soup(h, p, u, v, *n)
        for outline in h.gone:
            soup = _opened(soup, outline)
        for port in (False, True)[:2 if name in ("side", "corner") else 1]:
            with m.at(mirror=port):
                _coat(m, h, soup)
                if h.lined:
                    _lined(m, h, soup)


def hull(m, form="lobster", long=None, wide=None, paint="white", bottom="oxblood", stripe="blue", sheer=None, trims="white", age=.5, decked=True, **change):
    """A hull with her rail, rubbing strake, deck and wear. Returns her Hull. Forms: see FORMS in hull_lines.py; any number in there can be given, bulge= for a bulb, ahead= to move her forward, tide= for
    how high the scum reaches.

    Triangles: lobster 8,100, shrimp 9,100, motor 4,700, yacht 8,000, cutter 10,400, ship 12,400, sub 4,200. sheer paints a band under the rail. The form skiff is not for here: hulls_more.skiff() builds
    that boat, which is open and has an inside.
    """
    h = Hull(form, long, wide, tones=dict(paint=paint, bottom=bottom, stripe=stripe, sheer=sheer, trims=trims), age=age, **change)
    _skin(m, h)
    _keel(m, h)
    if h.rub:
        out, high, drop = (v * h.by for v in h.rub)
        trim(m, h.trim, [(-.01, -high / 2), (out * .7, -high / 2), (out, -high * .28), (out, high * .28), (out * .7, high / 2), (-.01, high / 2)], loop(h, drop), closed=True, tint=trims)
        if h.skin == "strakes":
            trim(m, "chips", [(out + .003, -high * .28), (out + .003, high * .28)], loop(h, drop), closed=True, solid=False, slant=.37, fade=_bare(m, .44 * age))
    if h.cap:
        wide_, high = (v * h.by for v in h.cap)
        a, c = wide_ / 2, high * .35
        trim(m, h.trim, [(-a, 0), (a, 0), (a, high - c), (a - c, high), (c - a, high), (-a, high - c)], loop(h, 0., h.thick / 2), closed=True, tint=trims)
        if h.skin == "strakes":
            trim(m, "chips", [(a - c, high + .003), (c - a, high + .003)], loop(h, 0., h.thick / 2), closed=True, solid=False, slant=.29, fade=_bare(m, .4 * age))
    if h.bulge:
        _bulb(m, h)
    if decked:
        deck(m, h)
    _weather(m, h)
    return h


def _keel(m, h):
    """The timber she stands on, deepest aft."""
    if not h.skeg:
        return
    s = np.linspace(.05, .8, 9)
    k, w = h.skin_at(s, [0.])[0], max(.05, h.nose * 1.4)
    low = np.linspace(-h.draught - h.skeg, -h.draught, 9)
    with m.facing((w / 2, 0, 0), (0, 1, 0), (-1, 0, 0)):
        plate(m, h.trim, [*zip(k[:, 1], np.minimum(low, k[:, 2] - .01)), *zip(k[::-1, 1], k[::-1, 2] + .05)], w, tint=h.tones["bottom"])


def _bulb(m, h):
    """The swelling under a big ship's stem."""
    r, a = h.bulge, np.linspace(0, np.pi / 2, 7)
    with m.at(0, h.net[0, -1, 1], -h.draught + r * 1.1, tip=-90):
        lathe(m, h.skin, [(r * .5, -r * 5), (r * .9, -r * 2), *zip(r * np.cos(a), r * 1.9 * np.sin(a))], seg=14, limit=70, tint=h.tones["bottom"])


def _edge(h, ys, z, inset=None):
    return np.maximum(h.out(ys, z) - (h.thick if inset is None else inset), 0)


def _fitted(h, ys, z):
    """Stations drawn back from the bow to where there is still room between her sides at height z: her stem rakes, so lower down she is shorter."""
    line = h.line(float(np.ravel(z)[-1]))
    over = ys[-1] - line[line[:, 0] > h.thick, 1].max()
    return ys - over * np.clip(1 - (ys[-1] - ys) / (6 * over), 0, 1) if over > 0 else ys


def _floor(m, h, stuff, ys, z, crown, tint):
    """A deck between her sides, across the stations ys."""
    ys = _fitted(h, ys, z)
    x, k = _edge(h, ys, z)[:, None], np.linspace(-1, 1, 7)
    p = np.stack(np.broadcast_arrays(x * k, ys[:, None], np.reshape(z, (-1, 1)) + crown * (1 - k ** 2) * x / (h.wide / 2)), -1)
    p[0, :, 1] -= h.tuck * (1 - k ** 2) * (ys[0] < h.ahead)              # her after end bulges with the transom
    m.grid(stuff, p, uv=p[..., (1, 0)] * h.plank, tint=tint)


def deck(m, h, stuff=None, tint=None, inside=None, aft=True):
    """The deck, and the inside of the sides up to the rail. A well (height, where it ends) has its own sole behind a bulkhead; aft=False leaves out that sole and the inside
    of the transom, for a design that lays a floor with openings in it."""
    stuff, tint, inside = stuff or h.deck_stuff, tint or h.deck_tint, inside or h.tones["paint"]
    rail = h.ribs[-1]
    wall = lambda y: np.interp(y, h.ends, h.wall)
    room = h.net[-1, h.net[-1, :, 0] > h.thick, 1]
    ys = np.unique(np.clip(rail[:, 1], room[0] + h.thick, room[-1]))
    if h.well:
        end = h.well[1]
        _well(m, h, stuff, np.unique(np.append(ys[ys < end], end)), tint, inside, aft)
        ys = np.unique(np.append(end, ys[ys > end]))
    z = np.interp(ys, rail[:, 1], rail[:, 2]) - wall(ys)
    _floor(m, h, stuff, ys, z, h.camber, tint)
    _inside(m, h, ys, z, inside, stern=not h.well)
    if wall(ys[0]) < .03 and not h.well:                            # no bulwark: the transom is carried up to the deck's crown
        k, x = np.linspace(-1, 1, 7), float(_edge(h, ys[0], z[0]))
        m.grid(h.skin, _brim(h, np.stack([x * k, np.full(7, ys[0]), z[0] + h.camber * (1 - k ** 2) * x / (h.wide / 2)], -1)), tint=h.tones["paint"])


def _well(m, h, stuff, ys, tint, inside, aft):
    """A working deck at one height, her sides round it, and the bulkhead where it ends."""
    low, end = h.well
    if aft:
        _floor(m, h, stuff, ys, np.full(len(ys), low), 0., tint)
    _inside(m, h, ys, low, inside, stern=aft, past=end + .02)
    k, high = np.linspace(-1, 1, 7), h.rail(end)[1] - np.interp(end, h.ends, h.wall)
    rows = [(z, float(_edge(h, end, z)), c) for z, c in ((low, 0), ((low + high) / 2, 0), (high, h.camber))]     # narrower at the foot, like her sides
    m.grid(h.skin, np.array([np.stack([x * k, np.full(7, end), z + c * (1 - k ** 2) * x / (h.wide / 2)], -1) for z, x, c in rows]), tint=inside)


def _inside(m, h, ys, z, tint, stern=True, past=()):
    """The inner face of her sides from z up to the rail, and of the transom. past: a station further on, behind the sides of the next deck, whose corners lie at other heights."""
    ys = np.append(ys, past)
    top = np.interp(ys, h.ribs[-1, :, 1], h.ribs[-1, :, 2])
    if np.max(top - z) < .03:
        return
    rows = np.stack([_mix(z * np.ones(len(ys)), top, k) for k in np.linspace(0, 1, int(np.clip(np.max(top - z) / .3, 2, 7)) + 1)])      # enough to follow a hollow bow
    p = np.stack([np.stack([_edge(h, _fitted(h, ys, r), r), _fitted(h, ys, r), r], -1) for r in rows])
    p[:, -1, 0] *= p[:, -1, 0] > 2 * h.thick                          # both sides meet at the stem
    p[-1, 1:, 2] += .3 * np.min(h.cap) * h.by                         # a little way up into the rail on top, which lies a hair higher where her sheer climbs
    for port in (False, True):
        with m.at(mirror=port):
            m.grid(h.skin, p[:, ::-1], uv=p[:, ::-1, 1:], tint=tint)
            if h.ribbed:
                for y in np.arange(ys[0] + .3, ys[-1 - np.size(past)] - .3, h.ribbed):
                    lo = float(np.interp(y, ys, z * np.ones(len(ys))))
                    a, b = ((float(_edge(h, y, v)) + .01, y, v) for v in (lo, h.rail(y)[1]))
                    beam(m, h.trim, a, b, .07 * h.by, .06 * h.by, up=(-1, 0, 0), bevel=.006, hide="b", end="none", tint=tint)
    if stern:
        k = np.linspace(1, -1, 7)
        back = np.stack([p[:, :1, 0] * k, ys[0] - h.tuck * (1 - k ** 2) * np.ones((len(rows), 1)), np.repeat(p[:, :1, 2], 7, 1)], -1)
        m.grid(h.skin, back, uv=back[..., (0, 2)], tint=tint)
        m.grid(h.skin, _brim(h, back[-1, ::-1]), tint=h.tones["trims"])          # the transom stands further aft than the cap on it reaches


def _brim(h, top):
    """What closes the top of her transom, from its outer edge, which has nine corners and a round one at each end, to a line of seven from port to starboard."""
    nine, seven, (x, y, z), c = np.linspace(-1, 1, 9), np.linspace(-1, 1, 7), h.net[-1, 0], h.corner
    rim = np.stack([np.r_[-x, (x - c) * nine, x], np.r_[y, y - c - h.tuck * (1 - nine ** 2), y], np.full(11, z)])
    k = np.unique(np.round(np.r_[-1.1, nine, seven, 1.1], 6))
    return np.stack([np.stack([np.interp(k, at, v) for v in line], -1) for at, line in ((np.r_[-1.1, nine, 1.1], rim), (seven, top.T))])


def _bare(m, much):
    """How much paint is gone from a rail at each place along it: where ropes and crates go over it, a lot; in between, hardly any."""
    start = m.rnd(0, 50)
    return lambda q: np.clip(.3 + much * (2.6 * noise(q * (0, 1, 1), 1.6, start) - .55), .3, .9)


def _ends(h, left, short=.03):
    """How far along a sheet her side runs, a little short of the stem."""
    a, b = h.ribs[-1, 0, 1] + .05 * h.by, h.ribs[24, -1, 1] - short * h.long
    return (-b, -a) if left else (a, b)


def _strip(s, stuff, a, b, low, high, v, repeat, fade, cols=26, rows=2, **look):
    """A band of picture along a sheet, already fine enough to bend, fading away at both its ends."""
    x, z, u = np.linspace(a, b, cols), np.linspace(low, high, rows + 1), s.rnd()
    fade = np.tile(np.r_[0, [fade] * (cols - 2), 0], rows + 1)
    p = np.stack(np.broadcast_arrays(x, -.004, z[:, None]), -1)
    s.grid(stuff, p, np.broadcast_to((0., -1, 0), p.shape), np.stack(np.broadcast_arrays(u + x / repeat, np.linspace(v[0] + .004, v[1] - .004, rows + 1)[:, None]), -1), fade=fade, **look)


def _flaked(s, stuff, a, b, low, high, much, cut=.5, sink=0., **look):
    """Paint gone in patches over part of a sheet: much is 0 to 1, sink draws them to the lower edge. The edges of the area stay whole."""
    x, z = np.linspace(a, b, int((b - a) / cut) + 2), np.linspace(low, high, max(3, int((high - low) / cut) + 2))
    lumps = s.dice.random((len(z), len(x)))
    lumps = (lumps + np.roll(lumps, 1, 0) + np.roll(lumps, 1, 1)) / 3
    fade = .36 + much * (.3 + .6 * lumps) + sink * np.linspace(1, 0, len(z))[:, None] ** 2
    fade[-1], fade[:, 0], fade[:, -1] = .3, .3, .3
    fade[0] = np.minimum(fade[0], .3 + sink)
    p = np.stack(np.broadcast_arrays(x, -.0025, z[:, None]), -1)
    s.grid(stuff, p, np.broadcast_to((0., -1, 0), p.shape), p[..., (0, 2)] + s.dice.uniform(0, 5, 2), fade=np.clip(fade, 0, 1).ravel(), **look)


def _weather(m, h):
    """Runs from the rail, paint gone along the rubbing strake, a line of scum where the water stands. At true size: a drip is no longer on a large boat than on a small one,
    or the large one looks like a toy."""
    worn = {"strakes": "chips", "plates": "rustspots", "shipplates": "rustspots"}.get(h.skin)
    if h.snug:
        _long_weather(m, h, worn)
    drop = (h.rub[1] / 2 + h.rub[2]) * h.by if h.rub else .01
    for left in () if h.snug else (False, True):
        a, b = _ends(h, left)
        with h.sheet(m, left, True) as s:
            high = min(.17 * h.wide, .55)
            _strip(s, "atlas_grime", a, b, -drop - high, -drop, wear.STREAKS, 4 * high, .5 * h.age, int((b - a) / .5) + 2)
            if worn:
                _flaked(s, worn, a, b, -drop - FLAKES, -drop, h.age * .42, max(.17, (b - a) / 90))
        with h.sheet(m, left) as s:
            _strip(s, "atlas_tide", a, b, -.12 * h.by, h.tide * h.by, (.4, .97), 2 * h.by, .35 + .6 * h.age)
    if h.scuppers and h.wall[0] > .05:
        scuppers(m, h)


def _long_weather(m, h, worn):
    """The same on a ship: bands cut out of her own plates, for a flat sheet so long would lie over them here and under them there. Her rust goes slantwise through its picture,
    or the same spots would stand in a row."""
    own = [Model(m.name, int(m.dice.integers(1 << 30))) for _ in range(4)][0]              # takes as many dice as the four sheets of other hulls
    high, (a, b), start, far = min(.17 * h.wide, 2.6), _ends(h, False), own.rnd(0, 9), .06 * h.long
    for p in (h.skin_at(h.s, t) for t in h.rows()):
        soup = _soup(h, p, p[..., 1], p[..., 2])
        for stuff, k, low, top, (v0, v1), size, fade in (("atlas_grime", 9, .01, .01 + high, wear.STREAKS[::-1], 4 * high, .55 * h.age),
                                                         ("atlas_tide", 8, -.12 * h.by, h.tide * h.by, (.4, .97), 2 * h.by, .35 + .6 * h.age)):
            q, t = _within(soup, k, low, top)
            uv = np.stack([q[:, 1] / size, v0 + (v1 - v0) * (.004 + .992 * (q[:, k] - low) / (top - low))], -1)
            _both_sides(m, stuff, q, t, .008, uv + own.slide(2) * (1, 0), fade * np.clip(np.minimum(q[:, 1] - a, b - q[:, 1]) / far, 0, 1))
        if worn:
            q, t = _within(soup, 9, .01, .01 + high)
            much = np.clip(4 - 4 * np.abs(1.1 - 2 * q[:, 9] / high), 0, 1) * np.clip(np.minimum(q[:, 1] - a, b - q[:, 1]) / far, 0, 1)
            _both_sides(m, worn, q, t, .011, np.stack([q[:, 1], q[:, 2] + .27 * q[:, 1]], -1) + own.slide(2), (.36 + .45 * h.age) * much * (.35 + .75 * noise(q[:, :3] * (0, 1, 1), 7., start)))


def _within(soup, k, low, top):
    """The part of some loose triangles where their corners' k-th value lies between two others."""
    q, t = _keep(*soup, soup[0][:, k] - low)
    q, t = _keep(q, t, top - q[:, k])
    used, t = np.unique(t, return_inverse=True)
    return q[used], t.reshape(-1, 3)


def _both_sides(m, stuff, q, t, lift, uv, fade):
    for port in (False, True):
        with m.at(mirror=port):
            m.put(stuff, q[:, :3] + q[:, 3:6] * lift, t, q[:, 3:6], uv, fade=fade)


def scuppers(m, h, count=None, rust=.6):
    """Slots at deck level that let the water out, each with a dirty streak under it. 120 triangles each."""
    count, w = count or h.scuppers, .17 * h.by
    a, b = h.ribs[-1, 0, 1] + .1 * h.long, h.ribs[-1, 0, 1] + .68 * h.long
    for k in range(count):
        y = _mix(a, b, (k + .5) / count)
        z = (h.well[0] if h.well and y < h.well[1] else h.deck(y, 9)) + .07 * h.by
        for left in (False, True):
            x = -y if left else y
            with h.sheet(m, left, cut=.07 * h.wide) as s:
                wear.stain(s, m.pick(("rustwide", "drip", "drip")), x + m.rnd(-.02, .02), z - .02, w * m.rnd(1.2, 1.9), m.rnd(.5, 1.) * (z + .1), rust * m.rnd(.5, 1))
                with s.at(x, -.003, z):
                    plate(s, "rubber", rounded(w, w * .42, w * .19, 2), .002, back=False)
                    plate(s, h.trim, rounded(w * 1.25, w * .62, w * .29, 2), .008, [rounded(w, w * .42, w * .19, 2)], y=-.006, back=False, tint=h.tones["trims"])

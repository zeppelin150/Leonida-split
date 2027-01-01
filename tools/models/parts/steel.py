"""Steelwork: rolled bars, plates and bolts, trusses, lattice towers, grating, walkways, railings, stairs, caged ladders. Metres; colours are paint names.

Sheds and their doors are in steel_more.py, tanks and pipes in steel_tanks.py. Small galvanised pieces wear the stuff "duct", painted ones "steel".
"""
import math

import numpy as np

from shop import stuffs
from shop.mesh import unit
from shop.outline import circle, creased, grow
from shop.solids import beam, box, extrude, frame as facing, lathe, plate, rod, tube

from .fittings import bend, spaced

stuffs.add("duct", "zinc", .5, gain=1.1, metal=1.)                            # galvanised sheet, as in roofs.py
stuffs.add("grating", "grating", .3, gain=1.1, metal=.6, alpha="MASK", two=True)  # bar grating: its bars run along v
CONCRETE = "#c6beae"                                                          # pads, kerbs and blocks


# bars and plates ----------------------------------------------------------------------------------------------

def _outline(kind, h, w, t):
    """A rolled bar's section as (side, top) points. An angle's corner and a channel's back lie at 0, 0 of their bigger side."""
    a, b, c, f = w / 2, h / 2, t / 2, t * 1.5
    return np.array({"i": [(a, -b), (a, f - b), (c, f - b), (c, b - f), (a, b - f), (a, b), (-a, b), (-a, b - f), (-c, b - f), (-c, f - b), (-a, f - b), (-a, -b)],
                     "u": [(0, -b), (w, -b), (w, f - b), (t, f - b), (t, b - f), (w, b - f), (w, b), (0, b)],
                     "l": [(0, 0), (w, 0), (w, t), (t, t), (t, h), (0, h)], "flat": [(a, -b), (a, b), (-a, b), (-a, -b)]}[kind])


def bar(m, a, b, kind="i", h=.2, w=None, t=None, up=None, roll=0., cut=2.5, end="flat", stuff="steel", tint="charcoal", **look):
    """A rolled bar from a to b. kind: i (44 triangles), u (a channel, 28), l (an angle, 20), box (12), flat (12), pipe (h across, 28). end="none" saves a third.

    h is its height along up, w its width, t its thickness. roll turns it about its length in degrees. An angle's corner runs along the line itself, and so does
    the back of a channel, whose lips point to the right of up x way.
    """
    look.update(tint=tint)
    if kind == "pipe":
        rod(m, stuff, a, b, h / 2, 8, cut, end, **look)
        return
    w, t = w or {"i": h * .5, "u": h * .36}.get(kind, h), t or max(.006, h * .05)
    if kind in ("box", "flat"):
        beam(m, stuff, a, b, w if kind == "box" else t, h, up, 0, cut, end, **look)
        return
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    extrude(m, stuff, creased(_outline(kind, h, w, t) @ np.array([(c, s), (-s, c)])), a, b, up, cut, end, **look)


def lids(m, a, b, r, seg, tint, ends="ab", stuff="steel"):
    """Shuts the mouths of a rod from a to b that was drawn with end="none", where one can look into them: a its first, b its last. It throws no dice."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, side, top = facing(a, b)
    ring, fan = (circle(r, seg) @ np.array([side, top])), np.array([(0, k, k + 1) for k in range(1, seg - 1)])
    for e in ends:
        m.put(stuff, (a if e == "a" else b) + ring, fan[:, ::-1] if e == "a" else fan, np.repeat([-way if e == "a" else way], seg, 0), tint=tint)


def nuts(m, spots, out=(0, 0, 1), r=.011, tint="silver", stuff="steel"):
    """Bolt heads of four sides, for where there are many: 10 triangles each."""
    out = unit(out)
    side = unit(np.cross(out, (0, 0, 1) if abs(out[2]) < .9 else (0, 1, 0)))
    for p in spots:
        with m.facing(p, side, np.cross(out, side)):
            lathe(m, stuff, [(r, 0), (r * .9, r), (0, r)], seg=4, first=m.rnd(0, 90), limit=20, tint=tint)


def gusset(m, at=(0, 0, 1.), x=(1, 0, 0), out=(0, -1, 0), w=.24, h=.24, thick=.01, spots=None, tint="charcoal", stuff="steel", back=True, plain=False, r=.011):
    """A plate with cut corners where bars meet, its middle at at, running along x and facing out. spots: where its bolts are, across and up. 24 triangles and 10 a bolt."""
    x, out = unit(x), unit(out)
    c, a, b = min(w, h) * .2, w / 2, h / 2
    shape = [(a, c - b), (a, b - c), (a - c, b), (c - a, b), (-a, b - c), (-a, c - b), (c - a, -b), (a - c, -b)]
    with m.facing(at, x, -out):
        plate(m, stuff, shape[::2] if plain else shape, thick, y=-thick / 2, back=back, tint=tint)
        for p in () if plain else spots if spots is not None else [(s * a * .6, t * b * .55) for s in (-1, 1) for t in (-1, 1)]:
            nuts(m, [(p[0], -thick / 2, p[1])], (0, -1, 0), r)


def foot(m, x=0., y=0., z=0., w=.3, pad=.16, tint="charcoal", plain=False):
    """What a steel leg stands on: a concrete pad, grout, a plate and four bolts. The pad stands .03 above z. 150 triangles, plain 10."""
    if pad:
        box(m, "concrete", (x - w * .85, y - w * .85, z - pad), (x + w * .85, y + w * .85, z + .03), .02 * (not plain), hide="b", tint=CONCRETE)
    if plain:
        return
    z += .03 * bool(pad)
    box(m, "steel", (x - w / 2, y - w / 2, z + .004), (x + w / 2, y + w / 2, z + .022), 0, hide="b", tint=tint)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        rod(m, "steel", (x + a * w * .36, y + b * w * .36, z), (x + a * w * .36, y + b * w * .36, z + .06), .009, 4, tint="silver")
        nuts(m, [(x + a * w * .36, y + b * w * .36, z + .022)], r=.018)


# trusses and towers -------------------------------------------------------------------------------------------

def _stick(m, kind, a, b, size, up, look, roll=0.):
    """One member, without ends: 12 triangles, and 6 for a wire."""
    if kind == "angle":
        bar(m, a, b, "l", size, t=max(.005, size * .1), up=up, roll=roll, cut=9., end="none", **look)
    elif kind == "box":
        beam(m, a=a, b=b, w=size, t=size, up=up, bevel=0, cut=9., end="none", **look)
    else:
        rod(m, a=a, b=b, r=size / 2, seg=3 if kind == "wire" else 6, cut=9., end="none", **look)


def truss(m, a=(-4, 0, 3.), b=(4, 0, 3.), high=.6, bays=None, kind="warren", bars="angle", chord=.07, web=.045, tint="charcoal", stuff="steel", plates=True, up=(0, 0, 1)):
    """A flat truss from a to b, hanging so much below that line. kind: warren (zigzag), pratt (uprights too). bars: angle, pipe, box. 110 triangles a bay, 50 without plates."""
    a, b, look = np.asarray(a, float), np.asarray(b, float), dict(tint=tint, stuff=stuff)
    way, long = unit(b - a), math.dist(a, b)
    out, n = unit(np.cross(way, up)), bays or max(2, round(long / high / 1.1))
    down, at = np.cross(way, out) * high, a + (b - a) * np.linspace(0, 1, n + 1)[:, None]
    for off in (0 * down, down):
        bar(m, a + off, b + off, {"angle": "i"}.get(bars, bars), chord, chord, up=up, cut=long / n * 2, tint=tint, stuff=stuff)
    webs = _webs(n, kind == "pratt")
    for j, k in webs:
        _stick(m, bars, at[j], at[k] + down, web, out, look)
    for off, s, end in ((0 * down, 1, 0), (down, -1, 1)) if plates else ():
        for k in {w[end] for w in webs}:
            gusset(m, at[k] + off + unit(down) * s * .07 + way * .06 * ((k == 0) - (k == n)), way, out, .24, .15, web * .9, [(-.07, 0), (.07, 0)], **look)


def _webs(n, pratt):
    """Which joints the bars between a truss's chords join, each as one on the top chord and one on the bottom."""
    lean = [k < n / 2 if pratt else k % 2 == 0 for k in range(n)]
    return [(k, k + 1) if down else (k + 1, k) for k, down in enumerate(lean)] + [(k, k) for k in (range(n + 1) if pratt else (0, n))]


def box_truss(m, a=(-3, 0, 4.), b=(3, 0, 4.), wide=.32, bays=None, r=.024, tint="silver", stuff="duct", up=(0, 0, 1)):
    """A square truss of thin pipe, for stages, signs and lamps. Its middle runs from a to b. 100 triangles a bay as long as it is wide."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, n = unit(b - a), bays or max(2, round(math.dist(a, b) / wide / 1.3))
    side = unit(np.cross(up, way))
    top, at = np.cross(way, side), a + (b - a) * np.linspace(0, 1, n + 1)[:, None]
    corners = [(side * s + top * t) * wide / 2 for s, t in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    for k, c in enumerate(corners):
        rod(m, stuff, a + c, b + c, r, 6, 3., tint=tint)
        d = corners[(k + 1) % 4]
        for j, (p, q) in enumerate(zip(at, at[1:])):
            rod(m, stuff, p + (c if j % 2 else d), q + (d if j % 2 else c), r * .5, 4, end="none", tint=tint)
        for p in (at[0], at[-1]):
            rod(m, stuff, p + c, p + d, r * .7, 5, end="none", tint=tint)


def levels(h, foot, top, ratio=1.):
    """Heights that cut a tapering tower into bays about as high as they are wide."""
    z, wide = [0.], lambda v: foot + (top - foot) * v / h
    while z[-1] < h:
        z.append(z[-1] + max(wide(z[-1]), .2) * ratio)
    z = np.array(z[:-1] if len(z) > 2 and z[-1] - h > (z[-1] - z[-2]) * .55 else z)
    return z * h / z[-1]


def lattice(m, h=12., foot_=2.4, top=.9, sides=4, kind="angle", brace="x", leg=.11, web=.055, tint="silver", tints=None, stuff="steel", bolted=2, feet=True, rings=True,
            ratio=1., zs=None, plain=False):
    """A tower of legs, rings and crossed braces. foot_ and top are its width there. 190 triangles a bay with four legs, 100 plain; each bolted level costs 1,000 more.

    sides: 4 stands square to the front, others stand on a circle so wide. kind: angle, pipe, box. brace: x, z (one slope), rod (thin crossed rods with a tightener),
    none. tints paints the bays in turn, as ("red", "white"). feet: pads of concrete under its legs, "plate" only the plates with their bolts, False nothing.
    Gives back [(height, [the legs' points]), ...] to hang things on.
    """
    zs = levels(h, foot_, top, ratio) if zs is None else np.asarray(zs, float)
    (pts, out), bolted = _legs(zs, foot_, top, sides), min(bolted, len(zs) - 1) * (not plain)
    for k, i in np.ndindex(len(zs) - 1, sides):
        look, j = dict(tint=tints[k % len(tints)] if tints else tint, stuff=stuff, vary=.05), (i + 1) % sides
        _side(m, k, (pts[k, i], pts[k, j], pts[k + 1, i], pts[k + 1, j]), out[i], kind, brace, leg, web, rings, look, bolted, plain)
    for p in pts[0] if feet else ():
        foot(m, *p, leg * 2.6, 0 if feet == "plate" else .16, tint, plain)
    return [(float(z), list(row)) for z, row in zip(zs, pts)]


def _legs(zs, foot_, top, sides):
    """Where the legs are at each height, and which way each of them faces."""
    a = (np.arange(sides) + .5) * 2 * math.pi / sides - math.pi / 2
    far = (foot_ + (top - foot_) * zs / zs[-1]) / 2 * (2 ** .5 if sides == 4 else 1)
    out = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    return out * far[:, None, None] + np.stack([0 * zs, 0 * zs, zs], -1)[:, None], out


def _side(m, k, corners, out, kind, brace, leg, web, rings, look, bolted, plain):
    """One side of a tower's k-th bay: the leg at its left, what braces it, and its plates if it is one of the bolted bays."""
    face = unit(np.cross(corners[1] - corners[0], corners[2] - corners[0]))                                    # it leans with the legs
    _stick(m, "box" if plain else kind, corners[0], corners[2], leg, out, look, 225)
    _face(m, corners, face, brace, "wire" if plain else kind, web, leg, rings, look)
    if k < bolted:
        _joint(m, k, *corners, face * (max(.005, web * .1) + .001), leg * (1.5 if kind == "pipe" else 2.4), look, k + 1 == bolted)


def _face(m, corners, face, brace, kind, web, leg, ring, look):
    """One panel between two legs: a brace before them, one behind them, and behind that the bar along its top, each 3 mm or more from the next, or they would flicker."""
    p, q, p2, q2 = corners
    t, deep = max(.005, web * .1), max(.005, leg * .1)
    before, behind, last = (t, deep + t + .004, deep + .0075) if kind == "angle" else (web * .1, web * .2, 0)
    if ring:
        up = face * -last + (0, 0, .004 * (abs(face[0]) > abs(face[1])))                                       # where those of two sides cross, one lies higher
        _stick(m, kind, p2 + up, q2 + up, web, face, look, 270)
    if brace in ("x", "z"):
        _stick(m, kind, p + face * before, q2 + face * before, web, face, look, 270)
    if brace == "x":
        _stick(m, kind, q - face * behind, p2 - face * behind, web, -face, look, 270)
    if brace == "rod":
        for a, b, s in ((p, q2, .5), (q, p2, -.5)):
            _tie(m, a + face * web * s, b + face * web * s, web * .55, kind == "wire", look)


def _tie(m, a, b, size, plain, look):
    """A rod with a tightener on it."""
    _stick(m, "wire" if plain else "pipe", a, b, size, None, look)
    if not plain:
        mid, way = a * .7 + b * .3, unit(b - a) * .11
        rod(m, "steel", mid - way, mid + way, size, 6, tint="charcoal")


def _joint(m, k, p, q, p2, q2, out, size, look, last):
    """The plates where braces meet the legs, and the one in the middle where they cross, so far out that they lie over the braces. Those at the top belong to the next bay,
    unless this is the last one with plates."""
    way, look = unit(q - p), {k: v for k, v in look.items() if k != "vary"}                     # plates have no tone of their own
    for c, s, up in ((p, 1, k == 0), (q, -1, k == 0), (p2, 1, False), (q2, -1, False))[:4 if last else 2]:
        gusset(m, c + way * s * size * .42 + (0, 0, size * .3 * up) + out, way, out, size, size * 1.25, .006, [(-.22 * size, .3 * size), (-.22 * size, -.3 * size), (.2 * size, 0)], **look)
    wide = math.dist(p, q), math.dist(p2, q2)                                                              # on a tapering face they cross above the middle
    gusset(m, p + (q2 - p) * wide[0] / (wide[0] + wide[1]) + out, way, out, size * .8, size * .8, .006, [(0, 0)], **look)


# grating, railings and walkways -------------------------------------------------------------------------------

def grating(m, x0=-.5, y0=-.5, x1=.5, y1=.5, z=0., along="y", deep=.03, gap=.036, rods=.1, tint="silver", stuff="duct", plain=False, frame=True):
    """A floor of steel bars you can see through, its top at z. The bars run along y, or along x. 260 triangles for a metre across the bars however long they are,
    40 for each metre along; plain: a cut-out picture, 2 triangles in all."""
    if plain:
        q = np.array([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
        m.quads("grating", [q], q[:, [0, 1] if along == "y" else [1, 0]] + m.rnd(0, 3), tint=tint)
        return
    q = _bars(*((x0, x1, y0, y1) if along == "y" else (y0, y1, x0, x1)), deep, gap, rods) + (0, 0, z)
    m.quads(stuff, q if along == "y" else q[:, ::-1][..., (1, 0, 2)], tint=tint)
    for e in ([(x0, y0), (x1, y0)], [(x1, y0), (x1, y1)], [(x1, y1), (x0, y1)], [(x0, y1), (x0, y0)]) if frame else ():
        beam(m, stuff, (*e[0], z - deep / 2), (*e[1], z - deep / 2), .006, deep, None, 0, 9., "none", tint=tint)


def _bars(a, b, c, d, deep, gap, rods, half=.0028):
    """Bars that stand on edge from y = c to d, and the rods across them, as four-sided faces."""
    q = []
    for s in np.linspace(a + .012, b - .012, max(2, round((b - a) / gap))):
        for s0, s1, u0, u1 in ((s - half, s + half, 0, 0), (s + half, s + half, 0, -deep), (s - half, s - half, -deep, 0), (s + half, s - half, -deep, -deep)):
            q.append([(s0, c, u0), (s1, c, u1), (s1, d, u1), (s0, d, u0)])
    for t in np.arange(c + rods * .5, d, rods) if rods else ():
        q += [[(a, t - e, -u), (b, t - e, -u), (b, t + e, -u), (a, t + e, -u)] for e, u in ((.0035, .004), (-.0035, .00405))]          # no daylight between their two skins
    return np.array(q)


def guard(m, points=((-1.5, 0, 0), (1.5, 0, 0)), high=1.1, rails=2, gap=1.5, r=.021, tint="yellow", toe=.1, feet=True, infill=None, plain=False, side=0., close=False):
    """A works railing along points at floor level: welded pipe, a toe plate, posts on bolted plates. 44 triangles a metre and 120 more, plain 9 and 47. It follows a slope.

    infill="mesh" hangs chain-link in it. side: how far out the posts stand from the points, bolted to the edge of the floor (right of the way, left below 0).
    close joins the last point to the first.
    """
    p, look, seg = _beside(np.asarray([*points, points[0]] if close else points, float), side), dict(tint=tint, vary=.03), 5 if plain else 8
    for k in range(rails):
        tube(m, "steel", bend(p + (0, 0, high * (1 - k / rails)), .09, seg // 3 + 1), r * (1 - .15 * (k > 0)), seg, **look)
    _posts(m, spaced(p, gap)[:-1 if close else None], high, r * .95, seg, side, feet and not plain and not side, look)
    _between(m, p, high, toe, infill, look)


def _posts(m, spots, high, r, seg, side, feet, look):
    """A railing's posts: those beside the floor reach down its edge, those on it may have feet, a plate with two bolts."""
    for q in spots:
        rod(m, "steel", q - (0, 0, .16 * bool(side)), q + (0, 0, high), r, seg, end="none" if seg < 8 else "flat", **look)
        if seg < 8:
            lids(m, q - (0, 0, .16 * bool(side)), q + (0, 0, high), r, seg, look["tint"])
        if feet:
            box(m, "steel", q - (.055, .055, 0), q + (.055, .055, .01), 0, **look)          # shut below too, for it may stand on a grating
            nuts(m, [q + (c, c, .01) for c in (-.036, .036)], r=.01)


def _between(m, p, high, toe, infill, look):
    """A railing's toe board and the wire that fills it."""
    for a, b in zip(p, p[1:]):
        if toe:
            beam(m, "steel", a + (0, 0, toe / 2 + .012), b + (0, 0, toe / 2 + .012), .006, toe, None, 0, 3., "flat", **look)
        if infill:
            m.quads("mesh", [[a + (0, 0, .1), b + (0, 0, .1), b + (0, 0, high), a + (0, 0, high)]])


def _beside(p, off):
    """A path moved so far to the right of its way, its corners kept square."""
    way = unit(np.diff(p, axis=0) * (1, 1, 0))
    right = np.stack([way[:, 1], -way[:, 0], 0 * way[:, 0]], -1)
    mid = right[:-1] + right[1:]
    return p + np.concatenate([right[:1], mid * 2 / np.maximum((mid * mid).sum(1, keepdims=True), .5), right[-1:]]) * off


def walkway(m, a=(-2, 0, 2.6), b=(2, 0, 2.6), wide=.9, rails=(-1, 1), legs=0., tint="charcoal", rail="yellow", ends=(), plain=False, toe=.1, deep=.16):
    """A bridge of grating between two channels from a to b, whose floor is at their z, with railings left (1) and right (-1) of the way. 170 triangles a metre and 440 more,
    plain 38 and 160.

    legs: the gap between pairs of braced legs down to z = 0, 0 for none. ends: which ends are railed off, 0 and 1.
    """
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, turn = math.dist(a, b), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    with m.at(*a, turn=turn):
        _deck(m, long, wide, deep, tint, plain)
        for s in rails:
            guard(m, [(0, s * wide / 2, 0), (long, s * wide / 2, 0)], side=-.035 * s, tint=rail, plain=plain, toe=toe)
        for k in ends:
            guard(m, [(long * k, -wide / 2, 0), (long * k, wide / 2, 0)], tint=rail, plain=plain, toe=toe, feet=False)
        for x in np.linspace(.15, long - .15, max(2, round(long / legs) + 1)) if legs else ():
            _trestle(m, x, wide, a[2], deep, tint, plain)


def _deck(m, long, wide, deep, tint, plain):
    """Two channels, the angles between them, and lengths of grating on top."""
    for s in (-1, 1):
        bar(m, (0, s * (wide / 2 + .002), -deep / 2 + .004), (long, s * (wide / 2 + .002), -deep / 2 + .004), "u", deep, .06, .0078, roll=0 if s < 0 else 180, tint=tint)
    for x in np.linspace(.1, long - .1, max(2, round(long / (2.4 if plain else 1.2)) + 1)):
        bar(m, (x, -wide / 2, -.05), (x, wide / 2, -.05), "l", .05, t=.006, roll=180, end="none", tint=tint)
    stops = np.linspace(0, long, 2 if plain else max(1, round(long / 2.4)) + 1)
    for x0, x1 in zip(stops, stops[1:]):
        grating(m, x0 + .007, -wide / 2 + .01, x1 - .007, wide / 2 - .01, along="x", plain=plain)


def _trestle(m, x, wide, z, deep, tint, plain):
    """A pair of legs under a walkway with a cross between them."""
    for s in (-1, 1):
        bar(m, (x, s * wide / 2, -z + .02), (x, s * wide / 2, .02 - deep), "box", .08, up=(0, 1, 0), end="none", tint=tint)
        foot(m, x, s * wide / 2, -z + .02, .2, .12, tint, plain)
    for s in (-1, 1) if z > 1.6 else ():
        _stick(m, "wire" if plain else "angle", (x + .03 * s, -s * wide / 2, -z + .35), (x + .03 * s, s * wide / 2, -deep - .15), .045, (1, 0, 0), dict(tint=tint))


# stairs and ladders -------------------------------------------------------------------------------------------

def tread(m, w=.8, deep=.25, tint="charcoal", plain=False, ends=False):
    """One step of grating: its back edge at y = 0, its front at -deep, its top at z = 0. 110 triangles, plain 10. ends=True shuts its yellow edge at the sides, where
    nothing stands before them."""
    grating(m, -w / 2, -deep + .034, w / 2, 0, along="x", rods=.1, plain=plain, frame=False)
    beam(m, "steel", (-w / 2, -deep + .016, -.016), (w / 2, -deep + .016, -.016), .032, .034, None, 0, 9., "none", tint="yellow" if tint == "charcoal" else tint)
    if ends:
        end = np.array([(w / 2, -deep, -.033), (w / 2, -deep + .032, -.033), (w / 2, -deep + .032, .001), (w / 2, -deep, .001)])
        m.quads("steel", [end, (end * (-1, 1, 1))[::-1]], tint="yellow" if tint == "charcoal" else tint)
    for s in (-1, 1) if not plain else ():
        beam(m, "steel", (s * (w / 2 - .003), -deep + .03, -.03), (s * (w / 2 - .003), 0, -.03), .006, .06, None, 0, 9., "flat", tint=tint)


def stair(m, rise=2.8, run=None, wide=.8, rails=(-1, 1), tint="charcoal", rail="yellow", riser=.19, plain=False, foot_=True):
    """Works stairs: channels at the sides, steps of grating, pipe railings. The foot is at 0, 0, 0 and it climbs towards +y, to a floor whose edge is at run.
    190 triangles a step, plain 25. Gives back run."""
    n = max(2, round(rise / riser))
    run = run or (n - 1) * .25
    up, go = rise / n, run / (n - 1)
    for s in (-1, 1):
        _stringer(m, s, wide / 2, run, rise, up, foot_ and not plain, tint)
        if s in rails:
            guard(m, [(s * wide / 2, 0, up), (s * wide / 2, run, rise)], 1., side=s * .035, tint=rail, toe=0, plain=plain, gap=1.3)
    for k in range(1, n):
        with m.at(0, go * k + .03, up * k):
            tread(m, wide, min(go + .03, .3), tint, plain)
            for s in (-1, 1) if not plain else ():
                nuts(m, [(s * (wide / 2 + .0105), y, -.03) for y in (-.13, -.05)], (s, 0, 0), .009)
    return run


def _stringer(m, s, half, run, rise, up, foot_, tint):
    """The channel that carries one end of the steps, and the plate it stands on."""
    e = s * (half + .004)
    bar(m, (e, -.03, up * .5 - .05), (e, run, rise - up * .5 - .03), "u", .2, .055, .007, roll=0 if s > 0 else 180, tint=tint)
    if foot_:
        box(m, "steel", (s * (half + .03) - .06, -.14, 0), (s * (half + .03) + .06, .1, .012), 0, hide="b", tint=tint)
        nuts(m, [(s * (half + .03) + c, -.1, .012) for c in (-.035, .035)])


def spiral(m, h=3., r=.85, turn=None, tint="charcoal", rail=None, hand=1, first=0., plain=False, landing=True):
    """A spiral stair about a pole: wedge steps of patterned plate, a bar to each, a rail that winds with them. hand 1 climbs turning left. 55 triangles a step, plain 43.
    Gives back the angle in degrees where it arrives."""
    n, rail, (thin, thick, round_) = max(4, round(h / .2)), rail or tint, (4, 5, 8) if plain else (6, 7, 12)
    step = math.radians((turn or n * 26.) / n) * hand
    lathe(m, "steel", [(.14, 0), (.14, .012), (.058, .014), (.058, h + 1.04), (.07, h + 1.05), (0, h + 1.09)], seg=round_, tint=tint)
    a0 = math.radians(first)
    for k in range(1, n + 1):
        with m.at(0, 0, h * k / n, turn=math.degrees(a0 + step * k)):
            last = landing and k == n
            _wedge(m, r, abs(step) * (1.14 if not last else 3.2), tint, plain, hand)
            foot_, head = (r - .03, 0, -.03), (r - .03, 0, .95 - h / n * .5)
            rod(m, "steel", foot_, head, .011, thin, end="none", tint=rail), lids(m, foot_, head, .011, thin, rail, "a")
    a = a0 + step * (np.arange(0, n + 1, 1))
    line = np.stack([(r - .03) * np.cos(a), (r - .03) * np.sin(a), .95 + h * np.arange(n + 1) / n - h / n * .5], -1)
    tube(m, "steel", line, .02, thick, tint=rail)
    return math.degrees(a0 + step * n)


def _wedge(m, r, wide, tint, plain, hand):
    """A spiral stair's step: a wedge of patterned plate with its edges turned down."""
    a = np.array([-.5, .5]) * wide + wide * .42 * hand
    q = [(.05 * math.cos(a[0]), .05 * math.sin(a[0])), *[(r * math.cos(v), r * math.sin(v)) for v in np.linspace(*a, 2 if plain or wide < .7 else 5)], (.05 * math.cos(a[1]), .05 * math.sin(a[1]))]
    p, n = np.array(q), len(q)
    flat = lambda z: np.column_stack([p, np.full(n, z)])
    fan = np.array([(0, k, k + 1) for k in range(1, n - 1)])
    m.put("tread", flat(0), fan, np.repeat([[0, 0, 1.]], n, 0), p, tint=tint)
    m.put("tread", flat(-.005), fan[:, ::-1], np.repeat([[0, 0, -1.]], n, 0), p, tint=tint)
    _turned_down(m, p, tint)


def _turned_down(m, p, tint):
    """The edges of a step with outline p, bent down all round it, seen from both sides."""
    pairs, q = [(k, (k + 1) % len(p)) for k in range(len(p))], grow(p, -.005)                                      # both skins meet at the foot, which shuts it
    m.quads("steel", [[(*p[i], -.045), (*p[j], -.045), (*p[j], 0), (*p[i], 0)] for i, j in pairs], tint=tint)
    m.quads("steel", [[(*p[j], -.045), (*p[i], -.045), (*q[i], -.005), (*q[j], -.005)] for i, j in pairs], tint=tint)


def caged(m, h=6., wide=.46, out=.2, start=2.2, over=1.1, x=0., y=0., z=0., tint="yellow", cage=True, gap=.28, plain=False, tie=1.9):
    """A ladder up a wall in its frame (outside is -y), climbing h from z, with a cage of hoops from start up and rails that run on over the edge. 220 triangles a metre,
    plain 88; 102 and 45 without the cage."""
    with m.at(x, y, z):
        for s in (-1, 1):
            e = s * wide / 2
            beam(m, "steel", (e, -out, 0), (e, -out, h + over), .012, .055, (0, 1, 0), 0, 2.5, tint=tint)
            if out > .02:
                _ties(m, e, out, np.arange(.4, h, tie), tint, plain)
            if over:
                beam(m, "steel", (e, -out, h + over - .006), (e, .1, h + over - .006), .05, .012, None, 0, tint=tint)
                beam(m, "steel", (e, .1, h), (e, .1, h + over), .012, .05, (0, 1, 0), 0, tint=tint)
        for t in np.arange(.25, h + .04, gap):
            rod(m, "steel", (-wide / 2, -out, t), (wide / 2, -out, t), .012, 4 if plain else 6, end="none", tint=tint)
        if cage and h > start + .5:
            _cage(m, wide, out, start, h + over - .1, tint, plain)


def _ties(m, x, out, heights, tint, plain):
    """What holds a ladder's side off the wall: flat bars, each on a plate with two bolts."""
    for z in heights:
        beam(m, "steel", (x, 0, z), (x, -out, z), .05, .008, None, 0, 9., "none", tint=tint)
        end = np.array([(x - .025, -out, z - .004), (x + .025, -out, z - .004), (x + .025, -out, z + .004), (x - .025, -out, z + .004)])
        m.quads("steel", [end, end[::-1] + (0, out, 0)], tint=tint)                                                # its ends, for there isn't always a wall behind it
        if not plain:
            gusset(m, (x, -.005, z), w=.07, h=.12, tint=tint, plain=True), nuts(m, [(x, -.01, z + c) for c in (-.04, .04)], (0, -1, 0), .009)


def _cage(m, wide, out, low, high, tint, plain):
    """Hoops round a climber's back, tied by upright bars."""
    a = np.linspace(-.14, 1.14, 7 if plain else 10) * math.pi
    ring = np.stack([.36 * np.cos(a), -out - .3 - .34 * np.sin(a)], -1)
    ring = np.concatenate([[(wide / 2, -out)], ring, [(-wide / 2, -out)]])
    hoops = np.linspace(low, high, max(2, round((high - low) / .9)) + 1)
    a, b = ring[:-1], ring[1:]
    way = unit(b - a)
    off, q = np.column_stack([way[:, 1], -way[:, 0]]) * (.0003 if plain else .006), []                                 # towards the climber
    at = lambda v, z: np.column_stack([v, np.full(len(v), z)])
    for z in hoops:
        low_, high_ = z - .022, z + .022
        foot_ = off * (not plain)                                                                                   # a light one's two sides meet below, where one looks up at it
        q += [[at(b - foot_, low_), at(a - foot_, low_), at(a - off, high_), at(b - off, high_)], [at(a + foot_, low_), at(b + foot_, low_), at(b + off, high_), at(a + off, high_)]]
        if not plain:
            q += [[at(a + off, high_), at(b + off, high_), at(b - off, high_), at(a - off, high_)], [at(b + off, low_), at(a + off, low_), at(a - off, low_), at(b - off, low_)]]
    m.quads("steel", np.swapaxes(np.array(q), 1, 2).reshape(-1, 4, 3), tint=tint)
    for k in range(2, len(ring) - 2, 2 if plain else 1):
        rod(m, "steel", (*ring[k], low), (*ring[k], high), .011, 3 if plain else 4, 9., "none", tint=tint), lids(m, (*ring[k], low), (*ring[k], high), .011, 3 if plain else 4, tint)

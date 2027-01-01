"""Small things all three container ships share: thin bars by the hundred, rails, ladders, cabin windows, weathertight doors, rounded steel houses, lamps, drains.

Ships are so long that everything here is drawn for the eye at twenty metres: three-sided bars, flat frames. Lengths in metres, colours are paint names.
"""
import numpy as np

from parts import marine, rooms, wear
from shop.mesh import cross, unit
from shop.outline import circle, rounded
from shop.solids import box, lathe, panel, plate, rod


def sticks(m, stuff, a, b, r=.025, tint="white", sides=3, foot=False):
    """Thin straight bars from every a to every b, 2 triangles for each of their sides and no ends. Square ones have their ends shut and hard edges, those of five sides and more shut ends;
    foot shuts the end at a of three-sided ones."""
    a, b = np.reshape(a, (-1, 3)).astype(float), np.reshape(b, (-1, 3)).astype(float)
    if not len(a):
        return
    way = unit(b - a)
    side = unit(cross(way, np.where(np.abs(way[:, 2:]) > .9, (1., 0, 0), (0., 0, 1))))
    top = cross(way, side)
    turn = np.radians((45 if sides == 4 else 90) + np.arange(sides) * 360 / sides)
    n = np.cos(turn)[None, :, None] * side[:, None] + np.sin(turn)[None, :, None] * top[:, None]
    low, high = a[:, None] + n * r, b[:, None] + n * r
    if sides == 4:
        nxt = (1, 2, 3, 0)
        q = np.stack([low, low[:, nxt], high[:, nxt], high], 2).reshape(-1, 4, 3)
        m.quads(stuff, np.concatenate([q, low[:, ::-1], high]), tint=tint)
        return
    k = np.arange(sides)
    one = np.concatenate([np.stack([k, (k + 1) % sides, (k + 1) % sides + sides], -1), np.stack([k, (k + 1) % sides + sides, k + sides], -1)])
    if sides > 4 or foot:
        one = np.concatenate([one, [(0, i + 1, i) for i in range(1, sides - 1)], *[[(sides, sides + i, sides + i + 1) for i in range(1, sides - 1)]] * (not foot)])
    t = (np.arange(len(a))[:, None, None] * 2 * sides + one).reshape(-1, 3)
    m.put(stuff, np.concatenate([low, high], 1).reshape(-1, 3), t, np.concatenate([n, n], 1).reshape(-1, 3), tint=tint)


def sheets(m, stuff, q, thick=.03, **look):
    """Flat four-cornered plates with both faces and all edges, 12 triangles each: treads, brackets, fins. q: k x 4 x 3; they thicken to both sides."""
    q = np.asarray(q, float).reshape(-1, 4, 3)
    up = unit(cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]))[:, None] * thick / 2
    a, b, nxt = q + up, q - up, (1, 2, 3, 0)
    m.quads(stuff, np.concatenate([a, b[:, ::-1], np.stack([b, b[:, nxt], a[:, nxt], a], 2).reshape(-1, 4, 3)]), **look)


def rail(m, path, high=1.05, every=1.5, rows=3, tint="white", r=.026, closed=False):
    """A ship's rail along a path at deck level: stanchions, a hand rail and bars under it. 4 triangles a metre and 18 for each bend."""
    q = np.asarray(path, float)
    q = np.concatenate([q, q[:1]]) if closed else q
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    at = np.unique(np.concatenate([np.linspace(0, far[-1], max(1, round(far[-1] / every)) + 1), far[1:-1]]))
    at = at[np.concatenate([[True], np.diff(at) > .35])]
    foot = np.stack([np.interp(at, far, q[:, k]) for k in range(3)], -1)
    sticks(m, "steel", foot - (0, 0, .02), foot + (0, 0, high), r, tint)          # a deck's edge is round, and the feet stand open
    for k in range(rows):
        up = np.array([0, 0, high * (1 - k / rows)])
        sticks(m, "steel", q[:-1] + up, q[1:] + up, r * (1.25 if k == 0 else .7), tint)


def rungs(m, a, b, wide=.42, gap=.32, tint="white", side=(1, 0, 0), stand=0.):
    """A ladder from a up to b. stand gives it stays every two metres, so far back along the wall behind it (away from side x up)."""
    a, b, side = (np.asarray(v, float) for v in (a, b, side))
    half = side * wide / 2
    sticks(m, "steel", [a - half, a + half], [b - half, b + half], .028, tint)
    share = np.arange(gap, np.linalg.norm(b - a), gap)[:, None] / np.linalg.norm(b - a)
    sticks(m, "steel", a + (b - a) * share - half, a + (b - a) * share + half, .016, tint)
    if stand:
        back = cross(side, unit(b - a)) * stand
        share = np.linspace(.05, .95, max(2, int(np.linalg.norm(b - a) / 2)))[:, None]
        for s in (-1, 1):
            sticks(m, "steel", a + (b - a) * share + half * s, a + (b - a) * share + half * s + back, .02, tint)


def window(m, x, z, w=.72, h=.92, rim="white", room=None, age=.5):
    """A cabin window bolted to a steel wall, in the wall's frame, its foot at z: a rounded frame, a pane with a cabin behind it, a dirty streak. 60 triangles."""
    with m.at(x, 0, z + h / 2):
        plate(m, "steel", rounded(w + .2, h + .2, .2, 1), .05, [rounded(w, h, .12, 1)], y=-.05, back=False, tint=rim)
        place = rooms.glimpse(m, room or m.pick(("home", "work", "sheer", "blind", "home", "halfblind", "lamp")), w, h)
        rooms.pane(m, place, -w / 2, -h / 2, w / 2, h / 2, (-w / 2, -h / 2, w / 2, h / 2), y=-.006)
        if m.chance(age):
            wear.stain(m, m.pick(("drip", "rustrun", "rustwide")), m.rnd(-.3, .3) * w, -h / 2 - .08, w * m.rnd(.3, .7), m.rnd(.5, 1.3), m.rnd(.5, .8))


def port(m, x, z, r=.21, rim="white"):
    """A round port in a wall's frame: ring, dark glass, a run of rust. 40 triangles."""
    with m.at(x, 0, z):
        plate(m, "steel", circle(r + .07, 10), .05, [circle(r, 8)], y=-.05, back=False, tint=rim)
        plate(m, "gloss", circle(r, 8), .01, y=-.006, back=False, tint="#1d2a33")
        if m.chance(.5):
            wear.stain(m, "rustrun", 0, -r - .05, r * 1.4, m.rnd(.5, 1.), .6)


def door(m, x, z=0., tint="white", w=.78, h=1.85, lit=False, leaf=None):
    """A weathertight door in a wall's frame: a raised sill, a rounded leaf, its clips and its wheel, a round pane. lit hangs a lamp over it, leaf paints it in another colour than the wall."""
    with m.at(x, 0, z):
        box(m, "steel", (-w / 2 - .12, -.16, 0), (w / 2 + .12, .0, .2), .01, 9., hide="bf", tint=tint)
        with m.at(0, 0, .22 + h / 2):
            plate(m, "steel", rounded(w + .16, h + .16, .2, 2), .07, y=-.07, back=False, tint=tint)
            plate(m, "steel", rounded(w, h, .14, 2), .05, y=-.115, back=False, tint=leaf or tint)
            sticks(m, "steel", [(s * (w / 2 - .02), -.13, c) for s in (-1, 1) for c in (-.6, .6)], [(s * (w / 2 - .2), -.14, c + .05) for s in (-1, 1) for c in (-.6, .6)], .02, "silver", 4)
            plate(m, "gloss", circle(.13, 8, 0, .45), .01, y=-.12, back=False, tint="#1d2a33")
            plate(m, "steel", circle(.15, 8, 0, -.12), .03, [circle(.11, 8, 0, -.12)], y=-.17, back=False, tint="silver")
            sticks(m, "steel", [(-.14, -.155, -.12), (0, -.155, -.26), (0, -.1, -.12)], [(.14, -.155, -.12), (0, -.155, .02), (0, -.16, -.12)], .016, "silver")
            wear.stain(m, "rustrun", m.rnd(-.3, .3), -h / 2 - .02, .5, .3, .6, y=-.16)
        if lit:
            lamp(m, 0, -.16, h + .62)


def lamp(m, x, y, z, r=.12, lights=True):
    """A ship's lamp: a fat jar of glass under a hood. 60 triangles."""
    with m.at(x, y, z):
        lathe(m, "lamp" if lights else "led", [(0, -r * 1.3), (r * .75, -r * 1.1), (r, 0)], seg=7, tint="#ffe2ae")
        lathe(m, "steel", [(r * 1.5, -.01), (r * 1.3, r * .5), (r * .4, r * .9), (0, r * .95)], seg=7, tint="white")
        lathe(m, "steel", [(r * .8, -.01), (r * 1.5, -.01)], seg=7, tint="white")


def block(m, outline, z, high, tint="white", roof=None, over=.12, stuff="steel", lid=True, soft=0., cut=3.):
    """A steel house with its roof plate. outline is (x, y) counter-clockwise; soft rounds its corners."""
    q = marine.soft_corners(np.asarray(outline, float), soft, 2) if soft else np.asarray(outline, float)
    for a, b in zip(q, np.roll(q, -1, 0)):
        long = float(np.linalg.norm(b - a))
        if long > .02:
            with m.along(a, b, z):
                panel(m, stuff, [(0, 0), (long, 0), (long, high), (0, high)], cut=cut, tint=tint)
    if lid:
        marine.slab(m, stuff, _wider(q, over), z + high + .08, .1, .02, tint=roof or tint)


def _wider(q, by):
    before, after = unit(q - np.roll(q, 1, 0)), unit(np.roll(q, -1, 0) - q)
    out = unit(np.stack([(before + after)[:, 1], -(before + after)[:, 0]], -1))
    return q + out * by / np.maximum((out * np.stack([after[:, 1], -after[:, 0]], -1)).sum(1, keepdims=True), .5)


def square(x0, y0, x1, y1):
    """The corners of a house, counter-clockwise, wall 0 aft."""
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def drips(m, long, z, high, much=.5, x0=0., holes=()):
    """Dirt down a white wall from a ledge at z, in the wall's frame: a soft band of it, and here and there a run of rust."""
    wear.band(m, "streaks", x0 + .05, long - .05, z, high, much, holes=holes)
    for _ in range(int((long - x0) * .16 * much * 2)):
        w = m.rnd(.3, .9)
        x = m.rnd(x0 + .7, long - .7)
        if not any(a - w < x < b + w for a, _, b, _ in holes):
            wear.stain(m, m.pick(("rustrun", "rustwide", "drip")), x, z, w, m.rnd(.5, 1.) * high * 1.4, m.rnd(.5, .85), y=-.008)


def mushroom(m, x, y, z, r=.3, high=1.1, tint="white"):
    """A ventilator: a pipe with a round lid. 50 triangles."""
    lathe(m, "steel", [(r * .62, 0), (r * .62, high * .8), (r, high * .8), (r * .96, high * .94), (r * .4, high), (0, high)], x, y, z, seg=9, tint=tint)


def pipe(m, a, b, r=.08, tint="white", seg=5):
    rod(m, "steel", a, b, r, seg, 99., "none", tint=tint)

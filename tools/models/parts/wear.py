"""Dirt and damage laid over a wall, a hair in front of it. All in a wall's own frame: x along, z up, out is -y."""
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import unit

from .names import Names

# The grime picture: two bands that repeat sideways, then eight cells. Given as left, bottom, right, top.
CELLS = Names("stains", {name: (k / 8, .003, (k + 1) / 8, .497) for k, name in enumerate(("drip", "rustwide", "rustrun", "soot", "blot", "moss", "oil", "mud"))})
STREAKS, SPLASH = (.6875, 1.), (.5, .6875)
CLEAR = .004
LIES = dict(chips=.6, spall=.78, rustspots=.95)          # how far out of that each kind of damage lies, so that two of them in one place don't flicker


def stain(m, kind, x, z, w, h, strength=.8, y=0., tint=None, flat=False):
    """One mark with its top middle at x, z. flat lays it on the ground with its middle at x, z (there, x and y), its long side along the longer one of w and h."""
    u0, v0, u1, v1 = CELLS[kind]
    if m.chance(.5):
        u0, u1 = u1, u0
    if flat:
        q = [(x - w / 2, z - h / 2, y + CLEAR), (x + w / 2, z - h / 2, y + CLEAR), (x + w / 2, z + h / 2, y + CLEAR), (x - w / 2, z + h / 2, y + CLEAR)]
    else:
        q = [(x - w / 2, y - CLEAR, z - h), (x + w / 2, y - CLEAR, z - h), (x + w / 2, y - CLEAR, z), (x - w / 2, y - CLEAR, z)]
    at = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    m.quads("atlas_grime", [q], at[-1:] + at[:-1] if flat and w > h else at, tint=tint, fade=strength)


def splat(m, x, y, z, w, d, tint="#e6e2d6", much=.95):
    """A pale mark on a level place, ragged at its rim: what birds leave, dried salt, spilled paint. The marks in the grime picture stay dark whatever
    tint they get. 32 triangles."""
    a, b = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 5))
    fade = np.clip(much * 1.15 - .8 * np.hypot(a, b) + m.dice.uniform(-.14, .14, a.shape), 0, 1)
    fade[[0, -1]] = fade[:, [0, -1]] = 0
    net = np.stack([x + a * w / 2, y + b * d / 2, np.full(a.shape, z + CLEAR * .85)], -1)
    m.grid("wallpaint", net, uv=net[..., :2] * 3 + m.dice.uniform(0, 5, 2), tint=tint, fade=fade.ravel())


def runs(m, x, z, w, h, y=0., tint="#e6e2d6"):
    """The same where it has run down a wall from z: a tongue, thick above, thinner and broken below. 48 triangles."""
    a, b = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(1, 0, 7))
    fade = np.clip(.62 + .4 * (1 - b) - .55 * a ** 2 + m.dice.uniform(-.2, .2, a.shape), 0, 1)
    fade[[0, -1]] = fade[:, [0, -1]] = .1
    net = np.stack([x + a * w / 2 * (1 - .5 * b), np.full(a.shape, y - CLEAR * .85), z - b * h], -1)
    m.grid("wallpaint", net, uv=np.stack([net[..., 0] * 5, net[..., 2] * 1.2], -1) + m.dice.uniform(0, 5, 2), tint=tint, fade=fade.ravel())


def band(m, kind, x0, x1, z, h, strength=.7, y=0., holes=(), tint=None):
    """Streaks running down from z, or splash rising from z, from x0 to x1. Above and below a hole it runs on, as if behind what fills it."""
    v0, v1 = STREAKS if kind == "streaks" else SPLASH
    top, low = (z, z - h) if kind == "streaks" else (z + h, z)
    slide, wide = m.rnd(), 4. * h
    for a, b, c, d in _spans(x0, x1, low, top, holes):
        u, v = [slide + e / wide for e in (a, b)], [v0 + .004 + (e - low) / h * (v1 - v0 - .008) for e in (c, d)]
        q = [(a, y - CLEAR, c), (b, y - CLEAR, c), (b, y - CLEAR, d), (a, y - CLEAR, d)]
        m.quads("atlas_grime", [q], [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])], tint=tint, fade=strength)


def wrap(m, kind, way, z, h, strength=.7, tint=None, closed=False):
    """band round a wall that bends: a tower, a rounded corner, an apse. way is the wall's line on the ground, (x, y) after (x, y) with the building on the
    left, as for Model.along; closed joins its end to its start."""
    way = np.asarray(way, float)[:, :2]
    way = np.vstack([way, way[:1]]) if closed else way
    step = np.diff(way, axis=0)
    out = unit(np.stack([step[:, 1], -step[:, 0]], -1))
    before, after = np.vstack([out[-1:] if closed else out[:1], out]), np.vstack([out, out[:1] if closed else out[-1:]])
    n = unit(before + after)
    line = way + n * CLEAR / np.maximum((n * after).sum(1, keepdims=True), .3)
    far = np.append(0, np.cumsum(np.hypot(*step.T))) / (4. * h)
    u = m.rnd() + (far * max(1, round(far[-1])) / far[-1] if closed else far)
    v0, v1 = STREAKS if kind == "streaks" else SPLASH
    low = z - h if kind == "streaks" else z
    net = np.stack([np.column_stack([line, np.full(len(line), e)]) for e in (low, low + h)])
    uv = np.stack([np.column_stack([u, np.full(len(u), e)]) for e in (v0 + .004, v1 - .004)])
    m.grid("atlas_grime", net, np.broadcast_to(np.column_stack([n, 0 * n[:, 0]]), net.shape), uv, tint=tint, fade=strength)


def arch(x, z, w, h, rise=None, cuts=9):
    """An arched opening for holes=, which only knows rectangles: upright strips that cover it. x is its middle, z its sill, and rise how much of h the curve
    takes, half of w for a round arch."""
    rise = w / 2 if rise is None else rise
    ends = np.linspace(-1, 1, cuts + 1)
    near = np.where(ends[:-1] * ends[1:] <= 0, 0, np.minimum(abs(ends[:-1]), abs(ends[1:])))          # where a strip reaches highest
    return [(x + a * w / 2, z, x + b * w / 2, z + h - rise + rise * math.sqrt(1 - c * c)) for a, b, c in zip(ends, ends[1:], near)]


def _spans(x0, x1, low, top, holes):
    """What is left of a band between low and top once the holes are out: left, right, bottom and top of each piece. Windows may stand above one another."""
    met = np.clip(np.reshape(holes, (-1, 4)), (x0, low, x0, low), (x1, top, x1, top))
    met = met[(met[:, 0] < met[:, 2]) & (met[:, 1] < met[:, 3])]
    cuts, out = np.unique([x0, x1, *met[:, 0], *met[:, 2]]), {}
    for a, b in zip(cuts, cuts[1:]):
        mine = met[(met[:, 0] < (a + b) / 2) & (met[:, 2] > (a + b) / 2)]
        for c, d in free(low, top, mine[:, [1, 3]].tolist()):
            a0 = out.pop((a, c, d), a)          # goes on where the one before it ended
            out[(b, c, d)] = a0
    return [(a, b, c, d) for (b, c, d), a in out.items() if d - c > .02]


def patches(m, stuff, x0, x1, z0, z1, much, y=0., tint=None, holes=(), cut=.5, low=0., big=0., seed=None, runs_on=""):
    """Chips, spalls or rust over an area. much is 0 to 1; low pulls them towards the bottom; big 1 gathers them into a few large ones, which on a whole wall
    lie where walls suffer, with calm stretches between. It stops at the holes. Every two metres or so it is another part of the picture, with nothing at
    the seam. m.under says what "spall" lays bare: block, unless the house is older. runs_on names the sides of the area (l, r, t, b) past which the same wall
    goes on: there it thins out instead of ending along a line."""
    xs, zs = np.linspace(x0, x1, max(2, int((x1 - x0) / cut) + 2)), np.linspace(z0, z1, max(2, int((z1 - z0) / cut) + 2))
    gx, gz = np.meshgrid(xs, zs)
    lumps = m.dice.random(gx.shape)
    own = np.random.default_rng(int(lumps[0, 0] * 2 ** 32))          # not m.dice: that would throw everything drawn after this wall differently
    lumps = (lumps + np.roll(lumps, 1, 0) + np.roll(lumps, 1, 1)) / 3
    foot = low * .3 * m.dice.uniform(.1, 1.25, len(xs)) * (1 - (gz - z0) / max(z1 - z0, 1e-6)) ** 2
    part = np.concatenate([[0], np.cumsum(m.dice.random(len(xs) - 2) < cut / 2.2)])
    slides = m.dice.uniform(0, 5, (part[-1] + 1, 2))
    if stuff == "spall" and big >= .6 and much < .65 and max(x1 - x0, z1 - z0) > 4:
        fade = _thin(.3 + foot + _spots(own, gx, gz, much, low, holes, lumps), runs_on)
        part = _regions(_most(fade) >= .5)
        slides = own.uniform(0, 5, (part.max() + 1, 2))
    else:
        lumps = lumps * (1 - big) + big * np.clip((lumps - .5) * 3.4, -.2, 1.3)
        fade = .36 + much * (.3 + .6 * lumps) + foot
        fade[:, 1:-1][:, part[1:] != part[:-1]] = .3
        fade[-1] = np.where(low > 0, np.minimum(fade[-1], .45), fade[-1])          # what climbs from the foot ends by itself, not along a line
        part, fade = np.tile(part, (len(zs) - 1, 1)), _thin(fade, runs_on)
    what, deep = m.under if stuff == "spall" else stuff, y - CLEAR * LIES.get(stuff, .6)
    for i, j in np.argwhere(_most(fade) >= .5):
        slide = slides[part[i, j]]
        for a, b, c, d in _without((xs[j], zs[i], xs[j + 1], zs[i + 1]), holes):
            q = np.array([(a, b), (c, b), (c, d), (a, d)])
            u, v = ((q - (xs[j], zs[i])) / (xs[j + 1] - xs[j], zs[i + 1] - zs[i])).T
            some = fade[i, j] * (1 - u) * (1 - v) + fade[i, j + 1] * u * (1 - v) + fade[i + 1, j + 1] * u * v + fade[i + 1, j] * (1 - u) * v
            m.quads(what, [np.insert(q, 1, deep, 1)], q @ _slant(stuff, slide) + slide, tint=tint, fade=np.clip(some, 0, 1))


def _thin(fade, sides):
    """Lets the damage run out before these sides."""
    for side, edge in dict(l=np.s_[:, 0], r=np.s_[:, -1], b=np.s_[0], t=np.s_[-1]).items():
        if side in sides:
            fade[edge] = np.minimum(fade[edge], .3)
    return fade


def _most(fade):
    """The most there is at any corner of each cell."""
    return np.max([fade[:-1, :-1], fade[:-1, 1:], fade[1:, :-1], fade[1:, 1:]], 0)


def _regions(live):
    """Numbers the cells that touch each other, so that each bare place has a part of the picture to itself."""
    number = np.arange(1, live.size + 1).reshape(live.shape) * live
    while True:
        wide = np.pad(number, 1)
        most = np.max([wide[a:a + len(live), b:b + live.shape[1]] for a in range(3) for b in range(3)], 0) * live
        if (most == number).all():
            return number
        number = most


def _spots(dice, gx, gz, much, low, holes, lumps):
    """A few bare places of half a metre to three metres: at the foot, at the ends, under the corners of windows, now and then in the open."""
    (x0, z0), (x1, z1) = (gx.min(), gz.min()), (gx.max(), gz.max())
    out = np.zeros(gx.shape)
    for _ in range(int((x1 - x0) * (z1 - z0) * much / 5 + dice.uniform(.3, 1.3))):
        x, z, r = dice.uniform(x0, x1), dice.uniform(z0, z1), .55 * 2.6 ** dice.random()
        where = dice.random()
        if where < .25 + .3 * low:
            z = z0 + dice.uniform(0, .5)
        elif where < .6:
            x = (x0, x1)[int(dice.integers(2))]
        elif where < .85 and len(holes):
            h = holes[int(dice.integers(len(holes)))]
            x, z = h[(0, 2)[int(dice.integers(2))]], h[1] - dice.uniform(0, .4)
        far = np.hypot(gx - x, (gz - z) * dice.uniform(.8, 1.5)) / r + (lumps - .5) * 1.1
        out = np.maximum(out, dice.uniform(.45, .68) * np.clip(1.5 - far, 0, 1))
    return out


def _slant(stuff, slide):
    """Rust lies at a slant, another one each time, because the one large patch in its picture has a straight edge. Chips follow the grain."""
    a = (.35 + slide[0] * 3 % .85) * (1 if slide[1] * 7 % 2 < 1 else -1) if stuff == "rustspots" else 0
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])


def _without(cell, holes):
    """What is left of a rectangle (left, bottom, right, top) once the holes are cut out of it, as rectangles."""
    rest = [cell]
    for hole in holes:
        rest = [r for old in rest for r in _around(old, hole)]
    return rest


def _around(r, hole):
    (x0, z0, x1, z1), (a, b, c, d) = r, hole
    if x0 >= c or x1 <= a or z0 >= d or z1 <= b:
        return [r]
    p, q = max(x0, a), min(x1, c)
    return [s for s in ((x0, z0, p, z1), (q, z0, x1, z1), (p, z0, q, b), (p, d, q, z1)) if s[2] - s[0] > .004 and s[3] - s[1] > .004]


def free(a, b, blocks):
    """What is left of a line from a to b once the blocks are taken out."""
    out, at = [], a
    for p, q in sorted(blocks):
        if p > at:
            out.append((at, min(p, b)))
        at = max(at, q)
        if at >= b:
            break
    if at < b:
        out.append((at, b))
    return [(p, q) for p, q in out if q - p > 1e-4]


def weathered(m, tone, vary=.05):
    """A paint's light value for one board: a little different from its neighbour."""
    return light(tone) * (1 + m.dice.normal(0, vary)) * (1 + m.dice.normal(0, vary * .3, 3))

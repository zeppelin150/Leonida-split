"""Barrel tile: a wave dressed with a picture of the tiles, its ends stopped with mortar or its first course modelled tile by tile, and single half-round
tiles for ridges, hips and edges. roofs.py lays it on planes, whose own frame has x along the eave, y up the slope and z out of the roof."""
import math

import numpy as np

from shop.colour import shade, tint as light, to_eye
from shop.finish import noise
from shop.mesh import unit
from shop.outline import upright
from shop.solids import frame

from .walls import aside
from .wear import weathered

PITCH, COURSE, MORTAR = .3, .4, "#c9ad8c"  # one barrel tile: across, and up the slope. The picture holds eight by six

# A cover and the pan beside it: how far across in tiles, how high, and how far the roof leans there, in degrees. The picture's bumps are
# measured from this shape: after changing it, make the picture again with forge.py textures roof_tile.
BARREL = np.array([(-.3, .044, -56), (-.17, .091, -28), (0, .104, 0), (.17, .091, 28), (.3, .044, 56), (.5, .013, 0), (.7, .044, -56)])


def barrel_way(x):
    """Which way the clay wave faces, x metres across: how much sideways and how much out of the roof."""
    turn, lean_ = (np.asarray(x) / PITCH + .3) % 1 - .3, np.radians(BARREL[:, 2])
    side, out = (np.interp(turn, BARREL[:, 0], f(lean_)) for f in (np.sin, np.cos))
    return side / np.hypot(side, out), out / np.hypot(side, out)


def claytile(m, flat, tint=None, age=.4, real=True, shut=False):
    """Barrel tile. The body is a wave dressed with a picture of the tiles; the first course is modelled tile by tile. real=False only stops the wave's ends
    with mortar, for eaves nobody gets close to, such as those of a hip roof above a storey: a third lighter. In a Style: how=dict(real=False). shut puts mortar
    in the upper ends too, for a slope that ends in the open and is seen from behind or from a roof above it: 39 triangles a metre."""
    x0, x1 = flat[:, 0].min(), flat[:, 0].max()
    count = max(1, round((x1 - x0) / PITCH))
    wide = (x1 - x0) / count
    for k in range(count + 1):
        for shape in (BARREL[:5], BARREL[4:]):                # a line of covers, then one of pans, each from another part of the picture
            near = shape[(shape[:, 0] + k > -1e-6) & (shape[:, 0] + k < count + 1e-6)]
            if len(near) > 1:
                _barrel_line(m, flat, near, x0 + k * wide, wide, tint)
    if real:
        _eave_tiles(m, flat, count, tint)
    else:
        _stops(m, flat, count, x0, wide)
    if shut:
        with aside(m):
            head(m, flat)


def _stops(m, flat, count, x0, wide):
    """Mortar in the open ends of the wave, along the eave."""
    low = flat[:, 1].min()
    foot = (flat[flat[:, 1] < low + .02][:, 0] - x0) / wide
    if np.ptp(foot) < .1:
        return
    s, high = _wave_over(foot, count)
    top = np.stack([x0 + s * wide, 0 * s + low, high], -1)
    m.grid("cement", [top * (1, 1, 0) + (0, .004, -.018), top], None, tint="#7d6c58", vary=.03)


def _wave_over(foot, count, off=0., points=(0, 1, 2, 3, 4, 5)):
    """Where the wave bends between two places along it, counted in tiles, and how high it is there."""
    shape = BARREL[list(points)]
    at, high = (np.arange(count + 1)[:, None] + shape[:, 0] + off).ravel(), np.tile(shape[:, 1], count + 1)
    s = np.concatenate([[foot.min()], at[(at > foot.min() + .01) & (at < foot.max() - .01)], [foot.max()]])
    return s, np.interp(s, at, high)


def head(m, flat, light=False, pitch=PITCH):
    """Mortar in the wave's upper ends, for a slope that leans on no wall: one sees them from behind. light: under tops.paletile, which bends less often and may
    have waves of another width."""
    x0, x1, top = flat[:, 0].min(), flat[:, 0].max(), flat[:, 1].max()
    count = max(1, round((x1 - x0) / pitch))
    wide, ends = (x1 - x0) / count, flat[flat[:, 1] > top - .02][:, 0]
    if np.ptp(ends) < .1:          # a slope that runs up to a point
        return
    s, high = _wave_over((ends - x0) / wide, count, .3 * light, (0, 2, 4, 5) if light else range(6))
    line = np.stack([x0 + s * wide, 0 * s + top, high], -1)[::-1]
    m.grid("cement", [line * (1, 1, 0) + (0, 0, -.018), line], None, tint="#7d6c58", vary=.03)


def _barrel_line(m, flat, shape, x, wide, tint):
    xs, low = x + shape[:, 0] * wide, flat[:, 1].min()
    ends = np.array([upright(flat, v) for v in xs])
    if (ends[:, 1] - ends[:, 0]).max() < .02:
        return
    share = np.linspace(0, 1, max(2, int((flat[:, 1].max() - low) / 1.2) + 2))[:, None]
    y = ends[:, 0] + (ends[:, 1] - ends[:, 0]) * share
    p = np.stack([np.broadcast_to(xs, y.shape), y, np.broadcast_to(shape[:, 1], y.shape)], -1)
    n = np.stack([np.sin(np.radians(shape[:, 2])), np.zeros(len(xs)), np.cos(np.radians(shape[:, 2]))], -1)
    uv = np.stack([np.broadcast_to(shape[:, 0] * PITCH, y.shape), y - low], -1) + (round(m.rnd(0, 7)) * PITCH, round(m.rnd(0, 5)) * COURSE)
    flecks = noise(p.reshape(-1, 3) @ m.turned.T + m.moved, 1.1, 5)[:, None]
    m.grid("claytile", p, np.broadcast_to(n, p.shape), uv, tint=weathered(m, tint, .025) * (.8 + .26 * flecks))


def _eave_tiles(m, flat, count, tint):
    """The first course in the round: pans with their ends over the edge, covers on them, and mortar behind."""
    (x0, low), wide = flat.min(0), np.ptp(flat[:, 0]) / count
    for k in range(count * 2 + 1):
        x, r = x0 + k * wide / 2, wide / 2
        a, b = upright(flat, x)
        if a > low + .02 or b - a < .1:
            continue
        x, y = x + m.dice.normal(0, .004), a + m.dice.normal(0, .008)
        if k % 2:
            _pan_end(m, x, y - .075, min(.14, b - a), r * .56, tint)
        else:
            far = min(.425, b - a)
            half_tile(m, (x, y - .05, .033), (x + m.dice.normal(0, .004), a + far, -.008 if far > .4 else .03), r * .67, tint, stop=m.rnd(.02, .045), free=k in (0, count * 2))


def _pan_end(m, x, y, far, r, tint, thick=.015, seg=5):
    """The end of an upturned tile sticking out over the eave."""
    ang = np.linspace(.12, np.pi - .12, seg + 1)
    way = np.stack([np.cos(ang)[::-1], np.zeros(seg + 1), np.sin(ang)[::-1] * .72], -1)
    look, v = dict(tint=_fired(m, tint)), np.cos(ang)[::-1] * .05 + PITCH * (round(m.rnd(0, 7)) + .5)
    rows = [np.array([x, y + d, .016 + r * .72 - drop]) + way * (r, 1, -r) for d, drop in ((0, 0), (far + .075, .014))]
    n = np.repeat((-way * (1, 1, -1))[None], 2, 0)
    m.grid("claytile", rows, n, np.stack([np.stack([v, np.full(seg + 1, t)], -1) for t in (.2, .2 + far)]), **look)
    low = rows[0] + way * (thick, 0, -thick)                                                    # its lower face, which one sees from under the eave
    m.grid("claytile", [low + (0, .12, 0), low], -n, np.stack([np.stack([v, np.full(seg + 1, t)], -1) for t in (.32, .2)]), tint=shade(look["tint"], .75))
    for k in (0, -1):                                                                           # and its two long edges
        side = np.array([low[k], rows[0][k], rows[0][k] + (rows[1][k] - rows[0][k]) * .12 / (far + .075), low[k] + (0, .12, 0)])
        m.quads("claytile", [side[::-1] if k else side], **look)
    lip = [low, rows[0]]
    m.grid("claytile", lip, np.broadcast_to([0., -1, 0], (2, seg + 1, 3)), np.stack([np.stack([v, np.full(seg + 1, t)], -1) for t in (.2, .21)]), **look)


def _fired(m, tint):
    """One tile's own shade, as it came out of the kiln."""
    return tuple(to_eye(np.clip(weathered(m, tint, .03) * m.pick((1, 1, .95, .9, .8, .62)) * m.rnd(.88, 1.04), 0, 1)))


def half_tile(m, a, b, r, tint=None, up=(0, 0, 1), seg=6, thick=.014, taper=.84, stop=None, flat_=.82, shut=0., free=False):
    """One half-round tile from its wide end a to its narrow end b. stop draws its inside as far as some mortar that many metres in; free is for an
    end that one sees from below and behind as well: it draws its two long edges and the back of the mortar. shut is for a tile that lies on
    another: its end reaches that much further down, into the shadow, so that nobody looks in between the two. 24 triangles, free 28, with mortar 45."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, side, top = frame(a, b, up)
    ang = np.linspace(-.12, np.pi + .12, seg + 1)
    ring, out = (np.cos(ang)[:, None] * side * p + np.sin(ang)[:, None] * top * q for p, q in ((1, flat_), (flat_, 1)))
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    look = dict(tint=_fired(m, tint))
    inside, u, v = a + ring * (r - thick), PITCH * round(m.rnd(0, 7)) - np.cos(ang) * .082, COURSE * round(m.rnd(0, 5)) + .05
    strip = lambda p, q, n, t0, t1, **more: m.grid("claytile", np.stack([p, q]), np.broadcast_to(n, (2, seg + 1, 3)), np.stack([np.stack([u, np.full(seg + 1, t)], -1) for t in (t0, t1)]), **{**look, **more})
    strip(a + ring * r, b + ring * r * taper, out, v, v + .31)
    clay = light(look["tint"])
    strip(inside - ring * shut + way * shut * .5, a + ring * r, -way, v + .04, v + .05, **(dict(tint=np.repeat([clay * .12, clay], seg + 1, 0)) if shut else {}))
    if stop is not None:
        strip(inside + way * stop, inside, -out, v + .08, v + .05, tint=shade(look["tint"], .6))
        if free:                         # and behind the mortar, where one looks up between the tile and the roof
            strip(inside + way * (stop + .11), inside + way * stop, -out, v + .16, v + .05, tint=shade(look["tint"], .4))
        _mouth(m, inside + way * stop, way, side, a + way * stop - top * .05, free)
    for k in (0, -1) if free else ():                                                           # all along, for at the corner of a gable it stands out over its mortar
        sole = np.array([inside[k], a + ring[k] * r, b + ring[k] * r * taper, b + ring[k] * (r - thick) * taper])
        m.quads("claytile", [sole[::-1] if np.cross(sole[1] - sole[0], sole[2] - sole[1]) @ top > 0 else sole], **look)


def _mouth(m, arch, way, side, foot, back=False):
    """Mortar stuffed into the open end of a tile, pushed in by thumb. back: seen from behind as well, where that end stands out over a corner."""
    wide = np.linalg.norm(arch[0] - arch[-1]) / 2
    edge = np.concatenate([arch, [foot - side * wide, foot + side * wide]])
    mid = edge.mean(0) - way * m.rnd(-.006, .014) + side * m.rnd(-.02, .02)
    k = np.arange(len(edge))
    fan = np.stack([k, np.full(len(k), len(edge)), np.roll(k, -1)], -1)
    m.put("cement", np.concatenate([edge, [mid]]), fan, None, None, tint=MORTAR, vary=.08)
    if back:
        m.put("cement", np.concatenate([edge, [mid + way * .004]]), fan[:, ::-1], None, None, tint=MORTAR)


# over hips and ridges and up the edges -------------------------------------------------------------------------

def barrels(m, a, b, up, tint, step=.36, lift=.052, r=.115):
    """A line of covers up a hip, or along a ridge from both ends with one over the join. a, b and up are arrays. 140 triangles a metre."""
    if abs(b[2] - a[2]) < .1 and step:
        mid = (a + b) / 2
        for end in (a, b):
            barrels(m, end, mid, up, tint, None, lift, r)
            half_tile(m, mid + unit(end - mid) * .2 + up * (lift + .008), mid + up * (lift + .008), r + .004, tint, up, 8, taper=1, shut=.022)
        return
    long, way, side = float(np.linalg.norm(b - a)), unit(b - a), unit(np.cross(b - a, up))
    count = max(1, round(long / (step or .36)))
    for k in range(count):
        off = side * m.dice.normal(0, .006)
        p, q = a + way * (k * long / count - (.07 if k == 0 else .03)) + up * lift, a + way * ((k + 1) * long / count + .03) + up * (lift - .014)
        half_tile(m, p + off, q + off, r, tint, up, 8, **(dict(shut=.022) if k else dict(stop=.03, free=True)))


def bed(m, a, b, n, tint=MORTAR):
    """Mortar between a line of ridge tiles and the roof on one side, whose outward way is n. tint: what it is made of or painted with. 35 triangles a metre."""
    long = float(np.linalg.norm(b - a))
    way, t = (b - a) / long, np.linspace(0, 1, max(4, round(long / .11)))[:, None]
    down = np.cross(n, way) * (1 if np.cross(n, way)[2] < 0 else -1)
    slant = min(way[2] / math.sqrt(max(1 - n[2] ** 2, 1e-6)), 1)
    late = math.sqrt(1 - slant ** 2) / slant if slant > .1 else 0      # up a hip it starts at the eave: the further out, the further up
    rough = lambda by: m.dice.uniform(-by, by, t.shape)
    net = np.array([a + way * (out * late + (long - out * late) * t) + down * (out + rough(lump)) + n * (high + rough(lump * .7))
                    for out, high, lump in ((.165, .018, .028), (.135, .07, .016), (.05, _heaped(way, n), 0))])
    turned = np.cross(net[0, -1] - net[0, 0], net[-1, 0] - net[0, 0]) @ n < 0
    m.grid("cement", net[:, ::-1] if turned else net, None, tint=tint, vary=.04)
    if late:                                                                                   # its end at the eave, or one would look in under it there
        line = np.concatenate([net[:, 0], [a + n * .09]])
        end = np.stack([line - ((line - a) @ n + .03)[:, None] * n, line])
        m.grid("cement", end if np.cross(end[0, -1] - end[0, 0], n) @ way < 0 else end[:, ::-1], None, tint=tint)          # by its whole length: its lumps may cross


def _heaped(way, n):
    """How high the mortar stands below a line of ridge tiles, seen from a slope: up to their edge, which is further from a steep one."""
    c = float(n @ unit((0, 0, 1.) - way * way[2]))
    s = math.sqrt(max(1 - c * c, 0))
    out, high = .114 * c - .041 * s, .114 * s + .041 * c          # where that edge is: along the slope and away from it
    share = (out - .05) / .085
    reach = (high + .003 - .07 * share) / (1 - share)
    return reach if reach > .106 else .095


def _plug(m, at, out, up, side, r=.092):
    """Mortar in the upper end of a tile, which shows where no other slope comes to meet it."""
    line = [(r * 1.06, -.06), *((r * 1.04 * math.cos(t), r * math.sin(t)) for t in np.linspace(-.1, np.pi + .1, 6)), (-r, -.06)]
    m.put("cement", [at + out * x + up * h for x, h in line[::int(side)]], [(0, k, k + 1) for k in range(1, 7)], tint=MORTAR)


def rake(m, a, b, side, tint):
    """Covers laid up the edge of a gable, and the mortar under their outer side. side is 1 or -1, the way out in x. 85 triangles a metre."""
    long, way, out = float(np.linalg.norm(b - a)), unit(b - a), np.array([side, 0, 0.])
    up = np.cross(out, way) * np.sign(np.cross(out, way)[2])
    count = max(1, round(long / COURSE))
    for k in range(count):
        p, q = (a + way * (long * t / count + slip) - out * m.rnd(.014, .026) + up * high for t, slip, high in ((k, -.05 if k else -.06, .058), (k + 1, .03, .044)))
        half_tile(m, p, q, .11, tint, up, **(dict(shut=.022) if k else dict(stop=.03, free=True)))
    _plug(m, q, out, up, side)
    _bedding(m, a - way * .04, b, way, out, up)


def _bedding(m, a, b, way, out, up):
    """The mortar under the edge tiles of a gable. Its front is as low as their edges, or one would look up into them, and at the peak it meets that of the slope behind;
    a lean-to has none there, so its upper end is closed as well."""
    shape, rise = [(.02, -.004), (.095, .024), (.095, .046), (.03, .046)], way[2] / math.hypot(*way[:2])
    low, top = (np.array([p + out * x + up * z + way * s * min(z * rise, .03) for x, z in shape]) for p, s in ((a, 0), (b, 1)))
    for q, n in [(np.array([low[k], top[k], top[k + 1], low[k + 1]]), n) for k, n in enumerate((out - up, out, up))] + [(low, -way), (top, way)]:
        m.quads("cement", [q if np.cross(q[1] - q[0], q[3] - q[0]) @ n > 0 else q[::-1]], tint=MORTAR)

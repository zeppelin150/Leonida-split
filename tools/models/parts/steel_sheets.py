"""Ribbed steel sheets with their dents and rust, and the marks and strips that go on them. Sheds and doors made of them are in steel_more.py. rusting() eats the paint of anything.

All in a wall's own frame (m.along): x along it, z up, its face at y and outside towards -y.
"""
import math
from contextlib import contextmanager

import numpy as np

from pictures.damage import CELLS, spot
from shop import stuffs
from shop.colour import tint as light
from shop.colour import to_eye
from shop.finish import noise
from shop.mesh import unit
from shop.outline import creased
from shop.solids import beam

from .wear import STREAKS, free

stuffs.add("atlas_damage", "damage", 1., dirt=0., alpha="BLEND")
BLOOMS = ("bloom0", "bloom1", "bloom2")                                       # rust creeping out under paint: goes behind a patch of "rustspots"

# the gap between two ribs, how deep they are, the shape of one as (share of the gap, share of the depth), how much it may bend and stay smooth, how wide a sheet is
SHEETS = {"wave": (.0762, .018, ((0, 0), (.25, .5), (.5, 1), (.75, .5)), 75., .76), "rib": (.25, .032, ((0, 0), (.58, 0), (.66, 1), (.92, 1)), 20., 1.),
          "seam": (.45, .036, ((0, 0), (.955, 0), (.965, 1), (.99, 1)), 20., .45), "box": (.278, .036, ((0, 0), (.26, 0), (.5, 1), (.76, 1)), 20., 1.112)}


# sheets -------------------------------------------------------------------------------------------------------

def ribbed(kind, a, b, also=()):
    """A sheet's outline seen from above between a and b, its ribs standing out to -y, with a point at each place in also as well: where a gable has its peak."""
    pitch, deep, wave = SHEETS[kind][:3]
    at, up = np.array(wave).T
    x = (np.arange(math.floor(a / pitch), math.ceil(b / pitch) + 1)[:, None] + at).ravel() * pitch
    ours = np.r_[a, x[(x > a + .002) & (x < b - .002)], b]
    ours = np.sort(np.r_[ours, [v for v in also if a < v < b and np.abs(ours - v).min() > .002]])
    return np.column_stack([ours, np.interp(ours, x, -np.resize(up, len(x)) * deep)])


def _corners(rows):
    """Where the rows of a sheet that are given as points (x, z) have their corners."""
    return [v for r in rows if np.ndim(r) for v in np.array(r)[:, 0]]


def _knocked(x, z, knocks):
    """How far each point has been pushed in, and how that tilts it along x and z."""
    deep = [0 * x, 0 * x, 0 * x]
    for at, up, r, d in knocks:
        u, v = (x - at) / r, (z - up) / r
        k = np.clip(1 - (u * u + v * v) / 2.4, 0, 1)                                                 # nothing at all from 1.55 r on, which _dented counts on
        for i, part in enumerate((d * k ** 3, -2.5 * u / r * d * k ** 2, -2.5 * v / r * d * k ** 2)):
            deep[i] = deep[i] + part
    return deep


def weathered(m, tint, low, high, worn):
    """Paint as years outside leave it, for sheets from low up to high: each rib a tone of its own, dust towards the foot. As a function of places (x, z), for _sheet."""
    base, dust, tone, dusty = light(tint), light("#93836a"), 1 + m.dice.normal(0, .1 * worn, 97), m.dice.uniform(0, .5, 97) * worn

    def paint(q):
        k = np.floor(q[..., 0] / .139 + .01).astype(int) % 97
        mix = (dusty[k] * np.clip((high - q[..., 1]) / (high - low), 0, 1))[..., None]
        return base * tone[k][..., None] * (1 - mix) + dust * mix
    return paint


def _painted(tint, flat, hollow, lift):
    """The colours of a sheet's corners. lift: its first and last ones hide behind rails, so they are brighter in its hollows, or finish() would spread their shade over the whole
    of a long wall."""
    if not lift and not callable(tint):
        return tint
    ends = np.eye(len(flat))[[0, -1]].sum(0)[:, None] * lift
    return ((tint(flat) if callable(tint) else light(tint)) * (1 + ends * hollow)[..., None]).reshape(-1, 3)


def _sheet(m, stuff, kind, a, b, rows, y, tint, knocks=(), uv=None, fade=None, inner=False, lift=0., off=0., tuck=0.):
    """One sheet from a to b. rows: heights, each a number or points (x, z). uv, fade and off are for layers of rust and dirt that lie so far off it, inner is its other side.
    tuck: how far its two ends are bent in, to lie under the next piece. Gives back its corners."""
    p, n, _, gaps = creased(ribbed(kind, a, b, _corners(rows)), False, SHEETS[kind][3])
    z = np.array([np.interp(p[:, 0], *np.array(r).T) if np.ndim(r) else np.full(len(p), float(r)) for r in rows])
    x = np.broadcast_to(p[:, 0], z.shape)
    d, dx, dz = _knocked(x, z, knocks)
    way, flat = unit(np.stack([n[:, 0] / np.maximum(-n[:, 1], .2) + dx, np.full(z.shape, -1.), dz], -1)), np.stack([x, z], -1)
    p = _raised(p, n, gaps, off) if off else p
    bent = tuck * np.eye(len(p))[[0, -1]].sum(0)
    net = [np.stack([np.broadcast_to(p[:, 0], z.shape), y + p[:, 1] + d + bent, z], -1), way, uv(flat) if uv else flat + m.dice.uniform(0, 5, 2)]
    look = dict(tint=_painted(tint, flat, 1 + p[:, 1] / SHEETS[kind][1], lift)) if fade is None else dict(tint=tint, fade=np.asarray(fade(flat), float).ravel())
    if inner:
        _inner(m, stuff, *net, gaps, look)
    else:
        m.grid(stuff, *net, drop=gaps, **look)
    return net[0]


def _raised(p, n, gaps, off):
    """An outline moved out so that each of its faces, the steep ones too, lies so far before the one under it."""
    n = n.copy()
    for j in gaps:
        n[j] = n[j + 1] = (n[j] + n[j + 1]) / (1 + n[j] @ n[j + 1])
    return p + n * off


def _inner(m, stuff, p, n, uv, gaps, look):
    """The other side of a net, cut into the same triangles as m.grid() makes of it: in dents, other ones would stick out through the first side."""
    rows, cols = p.shape[:2]
    a = (np.arange(rows - 1)[:, None] * cols + [j for j in range(cols - 1) if j not in gaps]).ravel()
    m.put(stuff, p, np.concatenate([np.stack([a, a + cols + 1, a + 1], -1), np.stack([a, a + cols, a + cols + 1], -1)]), -n, uv, **look)


def _dented(m, stuff, kind, a, b, rows, y, tint, knocks=(), uv=None, fade=None, inner=False, off=0.):
    """What _sheet draws, for long walls: with all its rows of corners near a dent, and with the first and the last of them away from it."""
    slide, at, lap, rib = m.dice.uniform(0, 5, 2), a, .004 * (fade is None), SHEETS[kind][0]      # a sheet laps under its dented piece, or light would show in the joint
    near = sorted(tuple(np.clip((math.floor((k[0] - 1.55 * k[2]) / rib) * rib, math.ceil((k[0] + 1.55 * k[2]) / rib) * rib), a, b)) for k in knocks)
    for low, high in [*near, (b, b)]:
        for end, some, dents, more in ((low, rows[::len(rows) - 1], (), lap), (high, rows, knocks, 0)):
            if end > at:
                _sheet(m, stuff, kind, max(a, at - more), min(b, end + more), some, y, tint, dents, uv or (lambda q: q + slide), fade, inner, 1.5 * (fade is None and not inner), off,
                       more * (-1 if inner else 1))
                at = end


def sheeting(m, x0=0., x1=6., z0=.1, z1=3., kind="rib", holes=(), y=0., tint="sky", stuff="seam", age=.5, dents=.5, odd=(), lights=(), screws=1.3, back="flat", plain=False,
             foot=None, shut="lr"):
    """A wall of ribbed steel sheets, knocked about and rusting from the foot up. kind: rib (140 triangles a metre of wall when new, 280 with
    its dents and rust, plain 36), wave (old tin, 420, 900, plain 110), seam (standing seams, 90, 170, plain 26), box (a container's side, 130, 260, plain 32).

    z1 may be a list of (x, z) for a gable. holes are (x0, z0, x1, z1). odd: paints of sheets that were replaced. lights: numbers of the sheets that let light in.
    back is how it looks from inside: flat, ribs (half as many triangles again) or None. foot: the height that rust and dust climb from, for a wall put together of several
    strips, so that not each of them rusts at its own lower edge; left out, it is z0. shut: the sides where the gap before a flat back is closed, l r t b (left, right, top,
    bottom): "lrt" for a fence that one looks over, 24 triangles a metre more for ribs and 86 for waves.
    """
    tops, wide, foot = _tops(x0, x1, z1), SHEETS[kind][4], z0 if foot is None else foot
    knocks = _knocks(m, x0, x1, z0, dents * (not plain))
    deepest = max([n[3] for n in knocks], default=0)
    for k, a in enumerate(np.arange(x0, x1 - .03, wide)):
        look, worn = _which(m, k, lights, odd, stuff, tint, age * (not plain))
        rust = _eaten(m, worn)
        for part in _pieces(a, min(a + wide, x1), z0, tops, holes):
            near = _near(knocks, *part[:2])
            rows = _rows(part, z0, near, plain)
            net = _panel(m, kind, part, rows, foot, y - .003 * (k % 2), look, near, worn, rust)
            _lapped(m, net, look, k % 2, back == "ribs")
            _behind(m, kind, part, rows, y - .003 * (k % 2) * (back == "ribs"), look[0], back, near, deepest)
            _shut(m, net, _ends(part, x0, x1, z0, shut * (back == "flat")), y + .004 + deepest, look)
    if back == "flat":
        _reveals(m, holes, y - SHEETS[kind][1] - .004, y, y + .004 + deepest, stuff, tint)
    for z in np.arange(z0 + .12, tops[:, 1].min(), screws) if screws and not plain else ():
        _screws(m, kind, x0, x1, z, y, holes)


def _tops(x0, x1, z1):
    """The top edge of a wall as points (x, z), from a height or from the points themselves."""
    return np.array(z1 if np.ndim(z1) else [(x0, z1), (x1, z1)], float)


def _near(knocks, a, b):
    """The dents that reach into a sheet from a to b."""
    return [k for k in knocks if a - k[2] * 2 < k[0] < b + k[2] * 2]


def _reveals(m, holes, front, wall, back, stuff, tint):
    """The trim round the holes in a wall that has an outer and an inner skin: it closes the ribs, and stands out between them, so it has an outer side too. 16 triangles each."""
    for hole in holes:
        x0, z0, x1, z1 = hole[:4]
        edge, foot_ = ([(x0 - t, y, z0 - t), (x1 + t, y, z0 - t), (x1 + t, y, z1 + t), (x0 - t, y, z1 + t)] for y, t in ((front, 0), (wall, .006)))
        deep = [(x, back, z) for x, _, z in edge]
        m.quads(stuff, [q for k in range(4) for j in [(k + 1) % 4] for q in ([edge[k], edge[j], deep[j], deep[k]], [edge[j], edge[k], foot_[k], foot_[j]])], tint=tint)


def _lapped(m, net, look, over, both):
    """The cut edges of a sheet that lies over its neighbours, or one would look in under it from the side. both: one sees the step from inside too."""
    deep = .00303 if both else .0035
    for p, s in (([net[:, -1], net[:, -1] + (0, deep, 0)], -1), ([net[:, 0] + (0, deep, 0), net[:, 0]], 1)) if over else ():
        m.grid(look[0], np.stack(p, 1), tint=look[1])
        if both:
            m.grid(look[0], np.stack(p[::-1], 1) + (s * .0002, .00003, 0), tint="silver")


def _ends(part, x0, x1, z0, shut):
    """Which of the sides in shut a piece of sheet has on the edge of its wall."""
    return [s for s, here in zip("lrtb", (part[0] < x0 + .002, part[1] > x1 - .002, np.ndim(part[3]), part[2] < z0 + .002)) if here and s in shut]


def _shut(m, net, sides, back, look):
    """Closes the gap between a piece of sheet and the flat skin that stands behind it at back, along those of its sides. The upright ones lie a hair in from the edge, where
    at a corner the next wall has its own face."""
    for side in sides:
        line = {"l": net[:, 0] + (.001, 0, 0), "r": net[:, -1] - (.001, 0, 0), "t": net[-1], "b": net[0]}[side]
        pair, way = [line, line * (1, 0, 1) + (0, back, 0)][::1 if side in "rt" else -1], {"l": (-1., 0, 0), "r": (1., 0, 0), "t": (0, 0, 1.), "b": (0, 0, -1.)}[side]
        strip = np.stack(pair, 1 if side in "lr" else 0)
        bare = np.flatnonzero(np.ptp(line, 0).max() * 1e-5 > np.linalg.norm(np.diff(line, axis=0), axis=1)) if side in "tb" else ()
        m.grid(look[0], strip, np.broadcast_to(way, strip.shape), drop=bare, tint=look[1])


def _eaten(m, worn):
    """How much a sheet rusts and how its pattern lies, the same beside a window as below it. None if it does not."""
    return (worn * m.rnd(.5, 1.), askew(m)) if worn and m.chance(.35 + worn) else None


def _which(m, k, lights, odd, stuff, tint, age):
    """What the k-th sheet is made of, its own tone, and how worn it is."""
    if k in lights:
        return ("plastic", "#cfd6b8"), 0
    new = bool(odd) and m.chance(.14)
    return (stuff, tuple(to_eye(light(m.pick(odd) if new else tint) * (1 + m.dice.normal(0, .035))))), age * (not new)


def _rows(part, z0, knocks, plain):
    """Where a piece of sheet needs corners: more of them near a dent."""
    _, _, low, top = part
    high = np.min(np.reshape(top, (-1, 2))[:, 1]) if np.ndim(top) else top
    spare = () if plain else (.3, .75, 1.3, 3., 5.) if knocks else (.55, 1.5)
    return [low] + [z0 + v for v in spare if low + .1 < z0 + v < high - .1] + [top]


def _knocks(m, x0, x1, z0, much):
    """Where things have hit a wall: low down, as lorries and barrows do."""
    return [(m.rnd(x0, x1), z0 + m.rnd(.2, 1.5), m.rnd(.2, .5), m.rnd(.02, .06)) for _ in range(int((x1 - x0) * much * .6 + m.rnd()))]


def _pieces(a, b, z0, tops, holes):
    """What the holes leave of one sheet from a to b: each piece's left, right, bottom, and its top as a height or as points."""
    cuts = np.unique(np.round([a, b] + [v for h in holes for v in (h[0], h[2]) if a < v < b], 4))
    for c, d in zip(cuts, cuts[1:]):
        line = np.concatenate([[(c, np.interp(c, *tops.T))], tops[(tops[:, 0] > c) & (tops[:, 0] < d)], [(d, np.interp(d, *tops.T))]])
        for low, up in free(z0, line[:, 1].max(), [(h[1], h[3]) for h in holes if h[0] < (c + d) / 2 < h[2]]):
            yield c, d, low, line if up > line[:, 1].max() - 1e-6 else up


def askew(m):
    """For laying the rust picture at a slant of its own each time: the one big straight-edged patch in it would show otherwise. Gives a function for uv."""
    a, slide = m.rnd(.35, 1.2) * m.pick((-1, 1)), m.dice.uniform(0, 5, 2)
    way = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return lambda q: q @ way + slide


def on_ribs(m, name, kind, x0, x1, rows, y=0., tint=None, fade=1., knocks=(), cut=0.):
    """A mark from the shared picture over the ribs and dents of a sheet that stands at y, from x0 to x1 and rows[0] to rows[-1]. Give it the sheet's own rows
    if it has dents. cut leaves out so much of the picture's lower part, for rust that climbs from a foot. 30 triangles a metre."""
    (u0, v0, u1, v1), low, tall = spot(name), rows[0], rows[-1] - rows[0]
    v0 += (v1 - v0) * cut
    _dented(m, "atlas_damage", kind, x0, x1, rows, y, tint, knocks, lambda q: np.stack([u0 + (q[..., 0] - x0) / (x1 - x0) * (u1 - u0), v0 + (q[..., 1] - low) / tall * (v1 - v0)], -1),
            lambda q: np.full(q.shape[:2], float(fade)), off=.004)


def _panel(m, kind, part, rows, z0, y, look, knocks, age, rust):
    """One piece of sheet with its rust and its streaks. Gives back its corners."""
    a, b, low, top = part
    net = _sheet(m, look[0], kind, a, b, rows, y, weathered(m, look[1], z0, z0 + 3, age) if age else look[1], knocks)
    if rust and low < z0 + .3:
        _climbing(m, kind, part, rows, z0, y, knocks, *rust)
    if np.ndim(top) and age and m.chance(.4 + age * .5):
        slide, strong, rise = m.rnd(), min(1, age * m.rnd(.7, 1.3)), np.linspace(STREAKS[0] + .004, STREAKS[1] - .004, 2)[:, None]
        _sheet(m, "atlas_grime", kind, a, b, [max(low, top[:, 1].min() - m.rnd(.8, 1.9)), top], y, None, knocks,
               lambda w: np.stack([slide + w[..., 0] / 6, rise * np.ones(w.shape[1])], -1), lambda w: np.full(w.shape[:2], strong), off=.005)
    return net


def _climbing(m, kind, part, rows, z0, y, knocks, much, lay):
    """Rust that climbs from the foot of a piece of sheet: a cloud of it, and in front the flakes, which are gone at 1.3 m or stop under a window."""
    (a, b, _, top), levels = part, [v for v in rows if np.ndim(v) == 0 and v < z0 + 1.6]
    if len(levels) < 2:
        levels += [min(z0 + 1.9, np.min(np.reshape(top, (-1, 2 if np.ndim(top) else 1))[:, -1]))]
    x, wide = m.rnd(a, b), m.rnd(.3, .6)
    if min(b, x + wide) - max(a, x - wide) > .3:
        on_ribs(m, m.pick(BLOOMS), kind, max(a, x - wide), min(b, x + wide), levels, y, fade=.5 + much * .5, knocks=knocks, cut=.42)
    _sheet(m, "rustspots", kind, a, b, levels, y, None, knocks, lay, lambda w: .5 / (1 - np.clip(much * (1 - (w[..., 1] - z0) / 1.3), 0, .49)), off=.008)


def _behind(m, kind, part, rows, y, stuff, back, knocks, deepest):
    """The inner side of a piece of sheet: its own ribs so close behind that no daylight comes between, or flat behind the deepest dent of the wall."""
    a, b, low, top = part
    if back == "ribs":
        _sheet(m, stuff, kind, a, b, rows if knocks else [low, top], y + .0001, "silver", knocks, inner=True)
    elif back:
        line = np.array(top if np.ndim(top) else [(a, top), (b, top)])[::-1]
        net = np.stack([np.stack([line[:, 0], 0 * line[:, 0] + y + .004 + deepest, z], -1) for z in (0 * line[:, 1] + low, line[:, 1])])
        m.grid(stuff, net, np.broadcast_to((0, 1., 0), net.shape), net[..., [0, 2]], tint="silver")


def _screws(m, kind, x0, x1, z, y, holes, r=.009):
    """A row of screw heads along a girt, on the ribs."""
    pitch, deep, wave = SHEETS[kind][:3]
    xs = (np.arange(math.ceil(x0 / pitch), math.floor(x1 / pitch)) + np.mean([s for s, h in wave if h == 1])) * pitch
    for h in holes:
        xs = xs[(xs < h[0] - .02) | (xs > h[2] + .02) | (not h[1] < z < h[3])]
    xs = xs[::2 if kind == "wave" else 1, None]
    y = y - deep - .0045 - .003 * ((xs - x0) // SHEETS[kind][4] % 2)                                          # every second sheet lies over its neighbours
    if len(xs):
        m.quads("steel", np.stack([np.concatenate([xs + a, 0 * xs + y, 0 * xs + z + b], 1) for a, b in ((-r, -r), (r, -r), (r, r), (-r, r))], 1), tint="brown")


def mark(m, name, x=0., z=1., w=.4, h=None, y=0., tint=None, fade=1., flip=False, stuff="atlas_damage"):
    """A mark from the shared picture (pictures/damage.py lists them) on a wall that looks to -y, its middle at x, z. 2 triangles."""
    (u0, v0, u1, v1), (_, _, a, b) = spot(name), CELLS["damage"][name]
    h, (u0, u1) = h or w * b / a, (u1, u0) if flip else (u0, u1)
    m.quads(stuff, [[(x - w / 2, y - .004, z - h / 2), (x + w / 2, y - .004, z - h / 2), (x + w / 2, y - .004, z + h / 2), (x - w / 2, y - .004, z + h / 2)]],
            [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], tint=tint, fade=fade)


def flashing(m, points, wide=.11, tint="white", off=.045, y=0., stuff="seam"):
    """A strip that covers the cut edges of sheets, along points (x, z) in the wall's frame, standing out so far. 20 triangles for each length."""
    for a, b in zip(points, points[1:]):
        beam(m, stuff, (a[0], y - off / 2, a[1]), (b[0], y - off / 2, b[1]), wide, off, (0, -1, 0), 0, 2.5, tint=tint)


# rust on anything ---------------------------------------------------------------------------------------------

@contextmanager
def rusting(m, much=.4, foot=None, size=.9, joints=(), cut=None, seed=3, rust="#8c5632", deep="#41261a"):
    """Whatever is drawn inside loses its paint to rust, in blotches about size metres wide: much is how much of it, 0 to 1. More is gone below the height foot, where the
    spray gets, and round the heights of the joints, both counted in the model, not in the frame at hand. For towers, railings, tanks, signs on posts:

        with steel_sheets.rusting(m, .4, foot=4., cut=1.): steel.lattice(m, ...)

    It colours corners, so it is as fine as they lie close. cut: triangles with sides longer than that many metres are halved first, as often as it takes. A tower of 9 m
    costs a tenth more with cut=2, twice as much with 1, and nothing more without it, but then bars rust as a whole. Glass and lamps stay as they are."""
    old = {stuff: pile.count for stuff, pile in m.piles.items()}
    yield m
    for stuff in [s for s in m.piles if not s.startswith(("glass", "lamp", "led", "neon", "atlas"))]:
        pile, k = m.piles[stuff], old.get(stuff, 0)
        if pile.count == k:
            continue
        *looks, t = pile.whole()
        new = t.min(1) >= k
        a, more = _finer(np.concatenate([q[k:] for q in looks], 1), t[new] - k, cut or np.inf)
        bare = _bare(a[:, :3], size, seed, foot, joints) + much - 1
        how, dark = np.clip(bare / .1, 0, 1)[:, None], np.clip((bare - .18) / .2, 0, 1)[:, None]
        a[:, 8:11] += (light(rust) * (1 - dark) + light(deep) * dark - a[:, 8:11]) * how
        pile.p, pile.n, pile.uv, pile.c = ([q[:k], b] for q, b in zip(looks, np.split(a, (3, 6, 8), 1)))
        pile.t, pile.count = [t[~new], more + k], k + len(a)


def _bare(p, size, seed, foot, joints):
    """How easily the paint goes at some places, about 0 to 1."""
    out = noise(p, size, seed) * .65 + noise(p, size * .3, seed + 1) * .35
    if foot is not None:
        out += .28 * np.clip((foot - p[:, 2]) / 4, -.4, 1)
    return out + sum(.17 * np.exp(-((p[:, 2] - up + .12) / .3) ** 2) for up in joints)


def _finer(a, t, cut):
    """Triangles halved across their longest side until none is longer than cut. Halves meet in the middle, so neighbours still fit. a: place, normal, picture and colour."""
    while True:
        long = np.linalg.norm(a[t[:, (1, 2, 0)], :3] - a[t, :3], axis=2)
        side, some = long.argmax(1), np.flatnonzero(long.max(1) > cut)
        if not len(some):
            return a, t
        p, q, r = (t[some, (side[some] + k) % 3] for k in range(3))
        ends, new = np.unique(np.sort(np.stack([p, q], 1), 1), axis=0, return_inverse=True)
        mid, new = a[ends].mean(1), new.reshape(-1) + len(a)
        mid[:, 3:6] = unit(mid[:, 3:6])
        a, t = np.concatenate([a, mid]), np.concatenate([np.delete(t, some, 0), np.stack([p, new, r], 1), np.stack([new, q, r], 1)])

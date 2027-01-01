"""What a century in the sea did to the Sapphire Hope's sides. Her skin has come off in ragged places; where the cover burst off as well, the iron shows, a grid of bars in rough
brown concrete. Rust runs down from it, and black water from under the strake and from every broken edge.

Everything here goes onto her curved side. side(s, p, off) says where: p holds flat points, metres along her (y) and above the sea, s is 1 for starboard and -1 for port, and off is
how far out of the wall. whole(s, p) says how many metres of sound wall there are round such points.
"""
import numpy as np

from parts import wear
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import net_cells
from shop.solids import tube

from .wrecks_skin import cut, soft

IRON = ("#8a5238", "#a0623e", "#74452f", "#b07a4e")
CLOSE, STEP, STRAKE = .0034, .17, (3.98, 4.5)


def aged(m, side, whole, keep, crest):
    """keep: places that stay as they are, for what is written there: side, from, to, bottom, top. crest(s, y) is how high her wall stands."""
    keep = [*keep, *((s, -50, 50, *STRAKE) for s in (1, -1))]
    for s in (1, -1):
        for y in np.arange(-41, 40, 2.35):
            w, h, iron = m.rnd(1.1, 3.4), m.rnd(.7, 2.1), m.chance(.5)
            y, z = y + m.rnd(-.7, .7), m.pick((m.rnd(.9, 3.2), m.rnd(.9, 3.2), m.rnd(4.9, 6.2)))
            if _free(keep, s, y, z, w, h):
                _burst(m, side, whole, s, (y, z), (w, h), iron)
                keep.append((s, y - w / 2, y + w / 2, z - h / 2, z + h / 2))
        for z0, high, reach in ((STRAKE[0], 1.7, 1.), (None, 1.3, .8)):
            _weeping(m, side, whole, crest, s, z0, high, reach)


def _free(keep, s, y, z, w, h):
    return not any(s == a and y + w / 2 > b and y - w / 2 < c and z + h / 2 > d and z - h / 2 < e for a, b, c, d, e in keep)


def _shy(z):
    """How far all this keeps from a broken edge: her wall is drawn in larger pieces above the strake, and bends a little where it ends."""
    return np.where(z > STRAKE[0], .6, .36)


def _ragged(whole, s, at, size, seed):
    """A ragged place round at: a function of flat points that says how many metres they lie inside it."""
    half = np.divide(size, 2)

    def deep(p):
        r = np.abs((p - at) / half).max(1)
        q = np.column_stack([p, np.full(len(p), seed)])
        rough = 1.9 * (noise(q, 1.05, 3) - .47) + .55 * (noise(q, .27, 4) - .5)
        return np.minimum.reduce([(.55 - r) * min(half) * .5 + rough * .62, (1 - r) * min(half) * 2.5, whole(s, p) - _shy(p[:, 1])])
    return deep


def _burst(m, side, whole, s, at, size, iron):
    """One place where her skin came off: darker under its upper rim, lighter on its lower one, so that it looks as deep as it is. iron: the bars show."""
    deep, (w, h) = _ragged(whole, s, at, size, m.rnd(0, 90)), size
    u, v = np.meshgrid(np.linspace(-w / 2, w / 2, int(w / STEP) + 2), np.linspace(-h / 2, h / 2, int(h / STEP) + 2))
    p = np.stack([at[0] + s * u, at[1] + v], -1)
    left = deep(p.reshape(-1, 2))
    if left.max() < .16:
        return
    q, n = side(s, p.reshape(-1, 2), CLOSE)
    a, t = cut(np.column_stack([q, n, u.ravel() + m.rnd(0, 5), v.ravel() + m.rnd(0, 5), p.reshape(-1, 2)]), net_cells(p), left)
    if not len(t):
        return
    flat, inside = a[:, 8:10], a[:, -1]
    rim = np.clip(1 - inside / .13, 0, 1)
    over, under = deep(flat + (0, .07)) < inside - .01, deep(flat - (0, .07)) < inside - .01
    tone = light(m.pick(("#aaa39b", "#9d978f", "#b2aaa0")) if iron else m.pick(("#c2beb6", "#b4b0a8", "#cbc6bc")))
    rust = (soft(noise(np.column_stack([flat, 0 * inside]), .5, 8), .45, .8) * (.55 if iron else .12))[:, None]
    tone = (tone * (1 - rust) + light("#99745a") * rust) * (.8 + .4 * noise(a[:, :3], .45, 9))[:, None]
    m.put("cement", a[:, :3], t, a[:, 3:6], a[:, 6:8], tint=np.clip(tone * (1 - .62 * rim * over + .3 * rim * under)[:, None], 0, 1))
    if iron:
        _bars(m, side, s, at, size, deep)
    _bleeds(m, side, whole, s, at, size, deep, .9 if iron else .35)


def _bars(m, side, s, at, size, deep):
    """Her iron, up and down and across, half sunk in what is left of the concrete. It goes under the cover at the rim; some bars have rusted through."""
    for k, gap, off in ((0, .3, .0125), (1, .38, .003)):
        reach = np.linspace(-size[1 - k] / 2, size[1 - k] / 2, 25)
        for c in np.arange(-size[k] / 2 + m.rnd(.05, gap), size[k] / 2, gap):
            line = np.stack([np.full(25, c), reach][::1 if k == 0 else -1], -1) + at
            bare = np.flatnonzero(deep(line) > .015)
            if len(bare) > 3 and m.chance(.86):
                _bar(m, side, s, line[bare[0]:bare[-1] + 1], off)


def _bar(m, side, s, line, off):
    line = line[np.unique(np.linspace(0, len(line) - 1, 3).astype(int))]
    out = np.full(len(line), off)
    if m.chance(.25):          # broken, its end bent out
        line, out[-1] = line * 1., m.rnd(.03, .12)
        line[-1] = line[1] + (line[-1] - line[1]) * m.rnd(.3, .8)
    q, n = side(s, line, 0.)
    tube(m, "rust", q + n * out[:, None], m.rnd(.008, .012), 3, end="none", tint=m.pick(IRON))


def _bleeds(m, side, whole, s, at, size, deep, much):
    """Rust that ran down from the lower rim."""
    for y in np.arange(at[0] - size[0] * .4, at[0] + size[0] * .4, .42):
        column = np.column_stack([np.full(20, y), np.linspace(at[1] - size[1] / 2, at[1] + size[1] / 2, 20)])
        bare = np.flatnonzero(deep(column) > .02)
        if len(bare) and m.chance(much * .75):
            _run(m, side, whole, s, m.pick(("rustwide", "rustrun", "rustrun")), y + m.rnd(-.1, .1), column[bare[0], 1] + .03, m.rnd(.2, .6), m.rnd(.5, 2.) * (.5 + much / 2), m.rnd(.5, 1.) * much ** .5)


def _run(m, side, whole, s, kind, y, top, w, h, strength):
    h = min(h, top - .45)
    if h < .25 or top > STRAKE[1] > top - h:          # the strake stands out there
        return
    p = np.array([(y - s * w / 2, top - h), (y + s * w / 2, top - h), (y + s * w / 2, top), (y - s * w / 2, top)])
    ring = np.concatenate([p, [(y, top), (y, top - h / 2), (y, top - h)]])
    if (whole(s, ring) < _shy(ring[:, 1])).any():
        return
    q, n = side(s, p, CLOSE + .0012)
    u0, v0, u1, v1 = wear.CELLS[kind]
    m.quads("atlas_grime", [q], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], n=n[None], fade=strength)


def _weeping(m, side, whole, crest, s, z0, high, much):
    """Black water down her side, from the strake (z0) or from the broken edge wherever that is, in a strip that fades where there is no wall for it."""
    y = np.arange(-42, 41.01, .7)
    top = np.full(len(y), z0) if z0 else crest(s, y) - .5
    h = np.minimum(high * (.55 + .9 * noise(np.column_stack([y, 0 * y, 0 * y + s]), 2.1, 12)), np.maximum(top - .5, .05))
    rows = np.stack([np.column_stack([y, top - h * k]) for k in (1., .5, 0.)])
    sound = (whole(s, rows.reshape(-1, 2)) > _shy(rows[..., 1].ravel())).reshape(3, -1).all(0) & (h > .3)
    if not z0:
        sound &= np.abs(top - 4.2) > .9
    fade = much * soft(noise(np.column_stack([y, 0 * y + s, 0 * y]), 3.2, 13), .3, .62)
    net = [side(s, r, CLOSE + .0005) for r in rows]
    uv = np.stack([np.column_stack([s * y / 4.4, np.full(len(y), v)]) for v in (wear.STREAKS[0] + .004, np.mean(wear.STREAKS), wear.STREAKS[1] - .004)])
    for j in np.flatnonzero(sound[:-1] & sound[1:] & (np.maximum(fade[:-1], fade[1:]) > .1)):
        k = [j, j + 1][::s]
        m.grid("atlas_grime", np.stack([p[k] for p, _ in net]), np.stack([n[k] for _, n in net]), uv[:, k], fade=np.tile(fade[k], 3))

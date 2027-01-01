"""Walls that guns, roots or time have brought down: what still stands, its render broken off in a ragged line, and the stone that fell from it."""
import numpy as np

from shop.colour import mix, shade
from shop.mesh import unit
from shop.solids import box, tube

from .mouldings import blocks, seep
from .wear import band

SKIN = .03          # how thick the render is


def ruin(m, crest=((0, 4.5), (2.6, 4.5), (3.6, 2.6), (4.6, 1.1), (6.4, .5), (7.6, 1.9), (8.6, 4.5), (11, 4.5)), thick=.6, course=.36, stone=.62, stuff="stucco", tint="stucco", core="coral", core_tint=None, plain=False, age=.5):
    """A wall as it stands after part of it came down, in its own frame, outer face at y = 0. crest: its top as points (x, z) from left to right; a breach is a dip.

    The broken edges are single stones of core, and the render of stuff has dropped off round them. Lay rubble at the foot. 3,000 triangles for 11 m with a breach, 1,200 plain.
    """
    crest = np.asarray(crest, float)
    top = crest[:, 1].max()
    rows = np.cumsum([0., *m.dice.uniform(.75, 1.25, max(1, round(top / course)))])
    rows *= top / rows[-1]
    leaves, bare, firm, fast = [_standing(m, crest, rows, stone) for _ in range(2)], [], [[], []], np.zeros((2, 2))          # fast: how high the ends stand, outside and inside
    near = lambda a, b, z: np.interp(np.linspace(a - 1.3, b + 1.3, 9), *crest.T).min() < min(top - .02, z + 1.)
    for side, k in np.ndindex(2, len(rows) - 1):
        whole, loose = _sort(crest, leaves[side], leaves[1 - side], k)
        for a, b in loose:
            _loose(m, a, b, rows[k], rows[k + 1] - rows[k], side, thick / 2, core, core_tint, plain)
        bare += [(a, b, rows[k], rows[k + 1], side) for a, b in whole if near(a, b, rows[k + 1])]
        firm[side] = {a for a, _ in whole}                                                    # in the end those of the top course
        fast[side] = np.where([crest[0, 0] in whole[:, 0], crest[-1, 0] in whole[:, 1]], rows[k + 1], fast[side])
    _core(m, core, bare, thick, core_tint), _heart(m, core, leaves, firm, rows, thick, core_tint)
    for side in (0, 1):
        levels = rows if plain else np.sort(np.append(rows, (rows[1:] + rows[:-1]) / 2))
        _render(m, levels, _held(m, levels, rows, leaves[side]), side, thick, stuff, tint, fast.min(0) < top - .02)
    _ends(m, crest, thick, (stuff, tint), (core, core_tint), fast), _weathered(m, crest, top, age)


def _ends(m, crest, thick, skin, core, fast):
    """The wall's two ends, where it may not meet another: render, or bare stone if the wall is broken there too, on either side as high as stones stand fast."""
    for x, s, (a, b) in zip(crest[[0, -1], 0], (1, -1), fast.T):
        whole = min(a, b) > crest[:, 1].max() - .02
        (stuff, tint), e = (skin, 0) if whole else (core, SKIN)
        for lo, hi, z in [(e, thick - e, a)] if a == b else [(e, thick / 2, a), (thick / 2, thick - e, b)]:
            m.quads(stuff, [[(x, hi, 0), (x, lo, 0), (x, lo, z), (x, hi, z)][::s]], tint=tint)
        if whole:          # its edges from behind, which one sees where no render hides them
            m.quads(stuff, [[(x + s * .002, y, 0), (x + s * .002, y + SKIN, 0), (x + s * .002, y + SKIN, a), (x + s * .002, y, a)][::s] for y in (0, thick - SKIN)], tint=tint)


def _weathered(m, crest, top, age):
    """Damp along the foot, and streaks below the top where the wall still has its full height, fading away towards the break."""
    foot = min(.7, crest[:, 1].min() - .15)
    if foot > .1:
        band(m, "splash", crest[0, 0], crest[-1, 0], 0, foot, age)
    for (a, p), (b, q) in zip(crest, crest[1:]):
        whole = np.array([a == crest[0, 0], b == crest[-1, 0]])
        a, b = np.array([a, b]) + (.6, -.6) * ~whole
        if min(p, q) > top - .02 and b - a > .4:
            seep(m, a, b, top, min(1.6, top * .5), age, thin=~whole, soft=min(.45, 1.2 / (b - a)))


def _standing(m, crest, rows, stone):
    """Which stones of each course are left: a list of (x0, x1) a course, each resting on one below."""
    x0, x1, left = crest[0, 0], crest[-1, 0], []
    for k, (low, high) in enumerate(zip(rows, rows[1:])):
        cuts = np.concatenate([[x0], np.arange(x0 + stone * (.5 if k % 2 else 1), x1 - .3 * stone, stone), [x1]])
        cuts[1:-1] += m.dice.uniform(-.3, .3, len(cuts) - 2) * stone
        top = np.interp((cuts[1:] + cuts[:-1]) / 2, *crest.T)
        broken = top < crest[:, 1].max() - .02
        keep = top + broken * m.dice.uniform(-.8, .8, len(top)) * (high - low) > (low + high) / 2
        left.append([(a, b) for a, b, ok in zip(cuts, cuts[1:], keep) if ok and (not k or any(p < b and q > a for p, q in left[-1]))])
    return left


def _covered(a, b, others):
    return sum(max(0, min(b, q) - max(a, p)) for p, q in others) > .96 * (b - a)


def _sort(crest, leaf, other, k):
    """The stones of one course parted into those with others all round them and those at the break."""
    run, (first, last) = leaf[k], crest[[0, -1], 0]
    above = leaf[k + 1] if k + 1 < len(leaf) else [s for s in run if np.interp(s, *crest.T).min() > crest[:, 1].max() - .02]
    fast = [all((a == first or _covered(a - .1, a, run), b == last or _covered(b, b + .1, run), _covered(a, b, above), _covered(a, b, other[k]))) for a, b in run]
    run, fast = np.reshape(run, (-1, 2)), np.array(fast, bool)
    return run[fast], run[~fast]


def _core(m, stuff, flat, thick, tint):
    """The bare faces of stones that still stand fast, outside and inside."""
    slide = m.dice.uniform(0, 5, 2)
    for side, way, y in ((0, -1, SKIN), (1, 1, thick - SKIN)):
        q = np.array([[(a, c - .0005), (b, c - .0005), (b, d + .0005), (a, d + .0005)][::-way] for a, b, c, d, s in flat if s == side]).reshape(-1, 2)
        m.quads(stuff, np.column_stack([q[:, 0], np.full(len(q), y), q[:, 1]]), q + slide, np.repeat([[0., way, 0]], len(q), 0), tint=tint)


def _heart(m, stuff, leaves, firm, rows, thick, tint):
    """The top of what stands to its full height, deeper under loose stones, and a dark sheet down the middle, so that the gaps round them look deep and no daylight comes through."""
    y, top = thick / 2, []
    for side in (0, 1):
        for a, b in leaves[side][-1]:
            if _covered(a, b, leaves[1 - side][-1]):
                z, (lo, hi) = rows[-1] - .05 * (a not in firm[side]), ((SKIN, y), (y, thick - SKIN))[side]
                top += [[(a, lo, z), (b, lo, z), (b, hi, z), (a, hi, z)], [(a, hi, z - .002), (b, hi, z - .002), (b, lo, z - .002), (a, lo, z - .002)]]
    m.quads(stuff, top, tint=tint)
    q = np.array([[(a + .05, y, low), (b - .05, y, low), (b - .05, y, high), (a + .05, y, high)] for stones, low, high in zip(leaves[0], rows, rows[1:]) for a, b in _joined(stones)])
    m.quads(stuff, np.concatenate([q - (0, .001, 0), q[:, ::-1] + (0, .001, 0)]), tint=shade(tint or "clean", .25))


def _joined(stones):
    """Neighbouring stones of a course taken together: from where to where it runs without a break."""
    out = []
    for a, b in stones:
        if out and a - out[-1][1] < .01:
            out[-1][1] = b
        else:
            out.append([a, b])
    return out


def _render(m, levels, spans, side, thick, stuff, tint, broken=(False, False)):
    """The render that still holds on one side, as far as its ragged edge. spans: from where to where at each level, see _held. broken: whether the wall's own ends show bare stone,
    so that the render's edge is seen there too."""
    far, way, flat, rims = side * thick, (1, -1)[side], [], []
    lo, hi = sorted((far, far + way * SKIN))
    left, right = spans[0][0][0] + .01 - broken[0], spans[0][-1][1] - .01 + broken[1]
    for z0, z1, low, up in zip(levels, levels[1:], spans, spans[1:]):
        if len(low) != len(up):          # the floor of a breach, where one can also look down behind the render
            inner = far + way * SKIN
            rims += [[(a, lo, z0), (b, lo, z0), (b, hi, z0), (a, hi, z0)] for a, b in low]
            rims += [[(b, inner, z0 * .4), (a, inner, z0 * .4), (a, inner, z0), (b, inner, z0)][::way] for a, b in low]
        for a, b, c, d in _between(low, up):
            flat.append([(a, far, z0), (b, far, z0), (d, far, z1), (c, far, z1)][::way])
            edges = ([(a, hi, z0), (a, lo, z0), (c, lo, z1), (c, hi, z1)], c > left), ([(b, lo, z0), (b, hi, z0), (d, hi, z1), (d, lo, z1)], d < right)
            rims += [q for q, broken in edges if broken]
            if z1 == levels[-1]:          # its upper edge, and its inner side, which one sees from above over loose stones
                inner, k = far + way * SKIN, .06 / (z1 - z0)
                rims += [[(c, lo, z1), (d, lo, z1), (d, hi, z1), (c, hi, z1)], [(d + (b - d) * k, inner, z1 - .06), (c + (a - c) * k, inner, z1 - .06), (c, inner, z1), (d, inner, z1)][::way]]
    m.quads(stuff, flat + rims, tint=tint)


def _between(low, up):
    """Which stretches of render at one level run on into which at the next: x from a to b below, c to d above."""
    return [(max(a, c - .5), min(b, d + .5), c, d) for c, d in up for a, b in low if a < d and b > c]


def _held(m, levels, rows, leaf):
    """From where to where the render reaches at each level: a list of (x0, x1) a level. It only holds where stones stand, and keeps a hand to a metre away from the last of them."""
    first, last = leaf[0][0][0], leaf[0][-1][1]
    x, wave, out = np.append(np.arange(first, last - .01, .03), last), m.rnd(0, 6), []
    stands = np.array([[any(a <= u <= b for a, b in stones) for u in x] for stones in leaf])
    k, rank = np.clip(np.searchsorted(rows, levels + [[-.001], [.001]]) - 1, 0, len(leaf) - 1), np.arange(len(levels))
    on = stands[k[0]] & stands[k[1]]
    near = np.array([np.convolve(s, np.ones(13), "same") > .5 for s in on])          # no long shards: each level stays within a hand of the next
    on &= near[np.maximum(rank - 1, 0)] & near[np.minimum(rank + 1, rank[-1])]
    for z, holds in zip(levels, on):
        flips = np.flatnonzero(np.diff(np.concatenate([[0], holds.astype(int), [0]])))
        back = np.maximum(.06, .36 + .26 * np.sin(2.3 * z + wave + np.arange(len(flips)) * 2) + m.dice.uniform(-.1, .1, len(flips)))
        back = np.where((flips == 0) | (flips == len(x)), 0, back) * (-1) ** np.arange(len(flips))
        ends = (x[np.minimum(flips, len(x) - 1)] + back).reshape(-1, 2)
        out.append([(a, b) for a, b in ends if b - a > .2])
    return out


def _loose(m, a, b, z, h, side, half, stuff, tint, plain):
    """A stone at the broken edge, a little out of its place and out of square."""
    lo, hi = np.array([a - b, -half, -.008]) / 2 - .01, np.array([b - a, half, 2 * h + .008]) / 2 + .01       # a little too big, so that nothing shows between them
    (hi if side else lo)[1] += (1 if side else -1) * m.rnd(-.045, -.034)          # its face, just behind the render
    (lo if side else hi)[1] += -.025 if side else .025          # its back, past the dark sheet in the middle however much it is out of true
    with m.at((a + b) / 2, half / 2 + side * half, z, turn=m.rnd(-1.2, 1.2)):
        m.turned = m.turned @ (np.eye(3) + m.dice.uniform(-.03, .03, (3, 3)))
        if plain:          # one side's stones are a hair lower, or two that meet in the middle would lie in one plane
            blocks(m, stuff, lo + (0, 0, .01 * side), hi - (0, 0, .012 * side), "klrftb", tint, .08)
        else:
            box(m, stuff, lo, hi, .035, tint=tint, vary=.08)


def rubble(m, x=0., y=0., z=0., r=1.6, h=.55, count=24, size=.45, stuff="coral", tint=None, dust="coral", plain=False):
    """Fallen blocks and chips lying on a lumpy mound of the same rock broken small (dust). 55 triangles a block with its chip, 12 plain, and 190 for the mound."""
    a, t = np.linspace(0, 2 * np.pi, 20), np.linspace(0, 1, 6)[:, None]
    rough, lumps = (np.concatenate([v := m.dice.uniform(-.16, .16, (6, 19)), v[:, :1]], 1) for _ in range(2))
    rise = lambda s: h * .7 * (1 - s ** 1.3)
    net = np.stack([r * t * (1 + rough) * np.cos(a), r * t * (1 + rough) * np.sin(a), rise(t) + lumps * h * (t > 0) * (1.1 - t) - .05 * (t == 1)], -1)
    with m.at(x, y, z):
        m.grid(dust, net[::-1, :], None, net[::-1, :, :2] + m.dice.uniform(0, 5, 2), tint=mix(tint or "clean", "sand", .35))
        for k in range(count * (1 if plain else 2)):
            chip = k >= count
            far, turn = (m.rnd(0, 1.3)) ** (.45 if chip else .7), m.rnd(0, 6.283)
            half = size / 2 * m.rnd(.45, 1.1) * (1.15 - .35 * far) * np.array([m.rnd(.9, 1.3), m.rnd(.7, .95), m.rnd(.5, .75)]) * (.34 if chip else 1)
            with m.at(r * far * np.cos(turn), r * far * np.sin(turn), rise(min(1, far)) + half[2] * .55, m.rnd(0, 360), m.rnd(-24, 24), m.rnd(-24, 24)):
                m.turned = m.turned @ (np.eye(3) + m.dice.uniform(-.13, .13, (3, 3)))       # no block comes down square
                if plain or chip:
                    blocks(m, stuff, -half, half, "klrftb", tint, .1)
                else:
                    box(m, stuff, -half, half, .035, tint=tint, vary=.1)


def stump(m, a, b, w=.3, d=.3, iron=.8, rough=.25, stuff="cement", tint="#b0a898", core="#8d867a", cut=1.5, plain=False):
    """A concrete post or beam from a to b, whole at a and broken off at b in a ragged end about rough metres long, out of which its four rods stand, bent and rusty, by up to
    iron metres; 0 for none. w and d: how thick it is. For piers a storm took, shelled houses, wrecks. 90 triangles for 1.5 m, plain 16."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along, n, step = unit(b - a), 1 if plain else max(1, round(np.linalg.norm(b - a) / cut)), 1 + bool(plain)
    u = unit(np.cross(np.eye(3)[np.abs(along).argmin()], along))
    v = np.cross(along, u)
    ring = np.array([(1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)])[::step] * (w / 2, d / 2)
    off, jag = ring[:, :1] * u + ring[:, 1:] * v, m.dice.uniform(-rough, .4 * rough, len(ring) - 1)
    net = a + (b - a) * np.linspace(0, 1, n + 1)[:, None, None] + off * np.append(1, m.dice.uniform(.97, 1.02, n))[:, None, None]
    net[-1] += np.append(jag, jag[0])[:, None] * along
    for j in range(0, len(ring) - 1, 3 - step):
        m.grid(stuff, net[:, j:j + 4 - step], tint=tint, vary=.06)
    fan = np.array([(k, k + 1, len(ring)) for k in range(len(ring) - 1)])
    for rim, tip, way, paint in ((net[0], a, -1, tint), (net[-1], b - along * rough * m.rnd(.1, .4), 1, core)):
        m.put(stuff, np.vstack([rim, tip]), fan[:, ::way], tint=paint)
    if iron and not plain:
        _rods(m, b - along * (rough + .05), along, [u * s * w * .36 + v * t * d * .36 for s in (1, -1) for t in (1, -1)], iron, rough)


def _rods(m, foot, along, places, iron, hidden):
    """Reinforcing bars that stand out of a break, each bent its own way. hidden: how much of each is still in the concrete."""
    for p in places:
        long, bent = iron * m.rnd(.3, 1.) + hidden, along + m.dice.normal(0, .25, 3)
        tube(m, "rust", [foot + p, foot + p + along * long * .6, foot + p + bent * long * 1.1 - (0, 0, .15 * long)], .012, 3, tint="#b98a70")

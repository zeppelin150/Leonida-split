"""Skins of things that lie in the sea: plates, sheet, concrete or gelcoat with holes eaten in them, bent and thick at every torn edge, and crusted by what lives there.

skin() draws any net of corners that way and gives back what is left of it, for reef() in wrecks_growth.py to plant corals on. drowned() does the same to whatever shared parts are
drawn inside it: winches, seats, lorries."""
import math
from contextlib import contextmanager

import numpy as np

from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import Model, box_uv, net_cells, net_normals, unit
from shop.solids import tube

OLIVE, UMBER, PINK, ORANGE, SILT, PALE = ("#77724a", "#62503a", "#a8808a", "#a8643a", "#aaa184", "#cbc5ad")


def world(m, p):
    """Points of the frame at hand as the whole model has them."""
    return np.asarray(p, float) @ m.turned.T + m.moved


def soft(v, a, b):
    """0 up to a, 1 from b, smooth between."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def life(q, n, seed=0., deep=0.):
    """The colours of what grows on old iron: brown and olive turf, pink crust, orange sponge where it is dark, silt on whatever looks up."""
    def lay(rgb, paint, much):
        return rgb + (light(paint) - rgb) * np.clip(much, 0, 1)[:, None]
    a, b, c = noise(q, 1.7, seed), noise(q, .55, seed + 1), noise(q, .21, seed + 2)
    rgb = lay(np.repeat(np.reshape(light(OLIVE), (1, 3)), len(q), 0), UMBER, soft(a, .3, .7))
    rgb = lay(rgb, PINK, soft(noise(q, .85, seed + 3) + .25 * c, .66, .9) * .7)
    rgb = lay(rgb, ORANGE, soft(noise(q, .5, seed + 5) - .35 * np.clip(n[:, 2], 0, 1), .66, .8) * .8)
    rgb = lay(rgb, SILT, soft(n[:, 2], .35, .95) * (.35 + .5 * b))
    rgb = lay(rgb, PALE, soft(c, .72, .9) * .6)
    return rgb * (.62 + .75 * b + .25 * c - .3 * deep)[:, None]


# cutting ----------------------------------------------------------------------------------------------------------

HALFWAY = (1, 2, 3, 5, 6, 7, 9, 10, 11)          # which of the twelve corners that finer() makes of a triangle are new


def finer(a, t, some):
    """Some of the triangles cut in four. New corners lie on the old edges, so the whole ones beside them still fit."""
    a_, b_, c_ = (a[t[some, k]] for k in range(3))
    ab, bc, ca = (a_ + b_) / 2, (b_ + c_) / 2, (c_ + a_) / 2
    new = np.stack([a_, ab, ca, ab, b_, bc, ca, bc, c_, ab, bc, ca], 1).reshape(-1, a.shape[1])
    return np.concatenate([a, new]), np.concatenate([t[~some], np.arange(len(new)).reshape(-1, 3) + len(a)])


def cut(a, t, left):
    """What lies where left is more than nothing, with clean edges along the line where it is nothing. Gives new corners, left in their last column."""
    a = np.column_stack([a, left])
    inside = left[t] > 0
    count = inside.sum(1)
    out = [a[t[count == 3]].reshape(-1, a.shape[1])]
    for wanted in (1, 2):
        some = np.flatnonzero(count == wanted)
        odd = inside[some] if wanted == 1 else ~inside[some]
        k = odd.argmax(1)
        p, q, r = (a[t[some, (k + j) % 3]] for j in range(3))
        pq, pr = _half(p, q), _half(p, r)
        out.append(np.stack([p, pq, pr] if wanted == 1 else [pq, q, r, pq, r, pr], 1).reshape(-1, a.shape[1]))
    return welded(np.concatenate(out))


def _half(p, q):
    """The corner between p and q where their last column is nothing."""
    share = p[:, -1] / np.where(np.abs(p[:, -1] - q[:, -1]) < 1e-9, 1e-9, p[:, -1] - q[:, -1])
    out = p + (q - p) * np.clip(share, 0, 1)[:, None]
    out[:, -1] = 0
    return out


def welded(a):
    """A soup of triangles with its double corners made one, and without those that have no size."""
    _, first, back = np.unique(np.round(a[:, :8], 4), axis=0, return_index=True, return_inverse=True)
    t = back.reshape(-1, 3)
    b = a[first]
    size = np.linalg.norm(np.cross(b[t[:, 1], :3] - b[t[:, 0], :3], b[t[:, 2], :3] - b[t[:, 0], :3]), axis=1)
    return b, t[size > 1e-6]


def no_scraps(a, t, least):
    """Without the pieces that hang on nothing: one must have so many square metres to stay."""
    _, k = np.unique(np.round(a[:, :3], 3), axis=0, return_inverse=True)
    q = k.reshape(-1)[t]
    tag, old = np.arange(k.max() + 1), None
    while old is None or (old != tag).any():
        old = tag.copy()
        np.minimum.at(tag, q.ravel(), np.repeat(tag[q].min(1), 3))
        tag = tag[tag]
    size = np.linalg.norm(np.cross(a[t[:, 1], :3] - a[t[:, 0], :3], a[t[:, 2], :3] - a[t[:, 0], :3]), axis=1) / 2
    return t[np.bincount(tag[q[:, 0]], size, len(tag))[tag[q[:, 0]]] > least]


def rim(a, t):
    """The open edges of some triangles, as pairs of corners in the order the triangles have them."""
    _, first, k = np.unique(np.round(a[:, :3], 4), axis=0, return_index=True, return_inverse=True)
    q = k.reshape(-1)[t]
    e = np.concatenate([q[:, (0, 1)], q[:, (1, 2)], q[:, (2, 0)]])
    alone = ~np.isin(e[:, 0] * len(first) + e[:, 1], e[:, 1] * len(first) + e[:, 0]) & (e[:, 0] != e[:, 1])
    return first[e[alone]]


def fitted(a, more, t):
    """Corners of some triangles moved by more, but without a crack where a fine part borders on a coarse one: a corner that lay on a neighbour's whole edge lies on it again."""
    new = a[:, :3] + more
    _, first, k = np.unique(np.round(a[:, :3], 4), axis=0, return_index=True, return_inverse=True)
    e, place, k = k.reshape(-1)[rim(a, t)], a[first, :3], k.reshape(-1)
    if not len(e):
        return new
    spots = np.unique(e)
    edge, spot, share = _on_edges(place[e[:, 0]], place[e[:, 1]], place[spots])
    if not len(edge):
        return new
    _, one = np.unique(spot, return_index=True)          # the longest edge comes first
    hung, (i, j), share, moved = spots[spot[one]], e[edge[one]].T, share[one][:, None], new[first]
    for _ in range(4):          # an edge may itself end on the middle of another
        moved[hung] = moved[i] * (1 - share) + moved[j] * share
    late = np.isin(k, hung)
    new[late] = moved[k[late]]
    return new


def _on_edges(p, q, spots):
    """Which spots lie between the ends of which edges p to q, the longest edges first: numbers of edges, of spots, and how far along."""
    k = int(np.ptp(spots, 0).argmax())
    order, way = np.argsort(spots[:, k]), q - p
    low, high = (np.searchsorted(spots[order, k], f(p[:, k], q[:, k]) + d) for f, d in ((np.minimum, -1e-4), (np.maximum, 1e-4)))
    edge = np.repeat(np.arange(len(p)), high - low)
    spot = order[np.arange(len(edge)) - np.repeat(np.cumsum(high - low) - high, high - low)]
    size = np.maximum(np.einsum("ij,ij->i", way, way), 1e-12)
    d = spots[spot] - p[edge]
    share = np.einsum("ij,ij->i", d, way[edge]) / size[edge]
    on = (share * np.sqrt(size[edge]) > 2e-4) & ((1 - share) * np.sqrt(size[edge]) > 2e-4)
    edge, spot, share, d = edge[on], spot[on], share[on], d[on]
    on = np.linalg.norm(d - way[edge] * share[:, None], axis=1) < 2e-4
    first = np.argsort(-size[edge[on]], kind="stable")
    return edge[on][first], spot[on][first], share[on][first]


# the skin ---------------------------------------------------------------------------------------------------------

class Look:
    """What a skin is made of. stuff and tint: its paint (tint may be a function of points that gives linear rows); bare: what shows where the paint is gone, worn how
    much of it is; crust how much is overgrown, and lump how thick; inner: what its back is made of; thick in metres; curl how far torn edges bend, over what
    width. tide: nothing grows above that height. flakes: paint ends in hard edges where bare shows; without it, it turns into the colour rust by and by, as on a ship's side.
    bleed: how much of that colour runs into sound paint."""

    def __init__(self, stuff="plates", tint="white", bare="rust", bare_tint="#d8c0ae", worn=.45, crust=.5, lump=.07, inner=None, inner_tint=None, thick=.03, curl=.12, width=.4,
                 scrap=.5, patch=1.2, seed=0., picture=1., inside=True, flakes=False, rust="#9a5f3c", tide=None, bleed=None):
        self.__dict__.update({k: v for k, v in locals().items() if k != "self"})


def skin(m, p, look, holes=None, n=None, uv=None, refine=2, neat=None):
    """A net of corners p[i][j], outside as in Model.grid, with holes: a function of its points that says how many metres each is from a hole (less than nothing is in one).
    neat is the same for openings that somebody made on purpose, such as doors and windows: their edges don't bend.
    Gives back points and triangles of its outside as the whole model has them, and how far each point is overgrown."""
    p = np.asarray(p, float)
    n = _round_normals(p) if n is None else n
    a = np.concatenate([p, n, (_laid(p) + m.slide()) if uv is None else uv], -1).reshape(-1, 8)
    q = world(m, a[:, :3])
    a = np.column_stack([a, _crusted(q, a @ np.eye(8)[:, 3:6] @ m.turned.T, look), _worn(q, look)])
    t, seed = net_cells(p), look.seed
    a, t, loose = (a, t, a[:, :3].copy()) if holes is None else _torn(a, t, holes, look, refine, neat)
    if not len(t):
        return np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros(0)
    edge, back = rim(a, t), a[:, :3] - a[:, 3:6] * look.thick
    lumps = a[:, 3:6] * _lumps(world(m, loose), a[:, 8], look)[:, None]
    a[:, :3] = fitted(a, lumps, t)
    _coats(m, *_bordered(m, a, t, look), look, seed)
    if look.inside:
        _back(m, a, back, t, edge, look, seed)
    return world(m, loose + lumps), t, a[:, 8]          # as it was before fitted(), so that the corals stay where they have always grown


def _lumps(q, grown, look):
    return soft(grown, 0, .12) * look.lump * (.35 + noise(q, .33, look.seed + 41) + .5 * noise(q, .13, look.seed + 42))


def _bend(p, left, look):
    """How far a torn edge stands off: in the frame of the net, left is metres from the hole."""
    return (1 - soft(left, 0, look.width)) ** 2 * (noise(p, look.width * 1.5, look.seed + 5) - .3) * look.curl


def lifted(m, p, out, left, look):
    """Where something screwed to a skin ends up, one place p that looks out: how far off the skin stands there, and how far it is overgrown."""
    p, q = np.asarray(p, float)[None], world(m, np.asarray(p, float)[None])
    grown = _crusted(q, np.asarray(out, float)[None] @ m.turned.T, look)
    return float((_bend(p, left, look) + _lumps(q, grown, look))[0]), float(grown[0])


def overgrown(m, p, n, look):
    """Which places of the frame at hand lie under a skin's crust. n says which way they look."""
    return _crusted(world(m, p), np.asarray(n, float) @ m.turned.T, look) > 0


def _round_normals(p):
    """Normals of a net; where it closes on itself both edges get the same ones, or it would part there."""
    n = net_normals(p)
    if np.allclose(p[:, 0], p[:, -1]):
        n[:, 0] = n[:, -1] = unit(n[:, 0] + n[:, -1])
    return n


def _bordered(m, a, t, look):
    """Crust ends in a broken line, not along the edges of large triangles, and so does paint that flakes: those on such a border are cut finer and the line is looked up anew."""
    if look.crust > 0:
        a, t = _ragged(a, t, 8, lambda p, n: _crusted(world(m, p), n @ m.turned.T, look), .6)
    if look.flakes:
        a, t = _ragged(a, t, 9, lambda p, n: _worn(world(m, p), look) + .16 * (noise(world(m, p), .16, look.seed + 23) - .5), 1.)
    return a, t


def _ragged(a, t, col, much, share):
    """One round of it for the line where a column is nothing."""
    over, old = a[t, col] > 0, len(a)
    some = over.any(1) & ~over.all(1)
    if not some.any():
        return a, t
    a, t = finer(a, t, some)
    mid = np.arange(old, len(a))[np.isin(np.arange(len(a) - old) % 12, HALFWAY)]
    a[mid, col] = (1 - share) * a[mid, col] + share * much(a[mid, :3], a[mid, 3:6])
    return a, t


def _laid(p):
    """Where a net lies in its picture: metres along it and across it."""
    u, v = (np.concatenate([np.zeros_like(np.take(p[..., 0], [0], k)), np.cumsum(np.linalg.norm(np.diff(p, axis=k), axis=-1), k)], k) for k in (1, 0))
    return np.stack([u, v], -1)


def _crusted(q, n, look):
    """Over nothing where the skin is overgrown: more on what looks up."""
    dry = 0 if look.tide is None else .7 * soft(q[:, 2] + .5 * noise(q, .8, look.seed + 13), look.tide - .2, look.tide + .6)
    return -dry + .55 * (look.crust - .5) + .5 * (noise(q, look.patch, look.seed + 11) * .7 + noise(q, look.patch * .3, look.seed + 12) * .3 - .5) + .05 * unit(n)[:, 2]


def _worn(q, look):
    return .55 * (look.worn - .5) + .5 * (noise(q, look.patch * 1.3, look.seed + 21) * .6 + noise(q, look.patch * .25, look.seed + 22) * .4 - .5)


def _torn(a, t, holes, look, refine, neat):
    left_at = holes if neat is None else lambda p: np.minimum(holes(p), neat(p))
    for k in range(refine):
        left = left_at(a[:, :3])
        near = np.abs(left[t]).min(1) < look.width * (.3 if k == 0 else 0)
        if neat is not None:          # a window is smaller than a cell of the net and would fall between its corners
            near |= np.abs(neat(a[:, :3])[t]).min(1) < (.4, .12, 0)[k]
        across = (left[t].min(1) < 0) & (left[t].max(1) > 0)
        a, t = finer(a, t, near | across)
    a, t = cut(a, t, left_at(a[:, :3]))
    t = no_scraps(a, t, look.scrap) if len(t) else t
    bent = a[:, 3:6] * _bend(a[:, :3], a[:, -1] if neat is None else np.maximum(holes(a[:, :3]), 0), look)[:, None]
    loose = a[:, :3] + bent
    a[:, :3] = fitted(a, bent, t)
    return a, t, loose


def _coats(m, a, t, look, seed):
    """Paint, bare metal and crust, each where it is."""
    b, s = cut(a, t, a[:, 8])
    _overgrown(m, b, s, look, seed)
    b, s = cut(a, t, -a[:, 8])
    for stuff, tone, sign in ((look.bare, look.bare_tint, 1), (look.stuff, look.tint, -1))[0 if look.flakes else 1:]:
        c, r = cut(b, s, b[:, 9] * sign) if len(s) and look.flakes else (b, s)
        if len(r):
            m.put(stuff, c[:, :3], r, c[:, 3:6], c[:, 6:8] * look.picture, tint=_toned(m, c, tone, look, stained=sign < 0))


def _toned(m, c, tone, look, stained):
    """Paint in clouds of light and dark, rust running into it from where it has gone, and a first film of weed."""
    q = world(m, c[:, :3])
    base = tone(c[:, :3]) if callable(tone) else np.repeat(np.reshape(light(tone), (1, 3)), len(c), 0)
    if stained:
        near = (1 - soft(-c[:, 9], 0, .09))[:, None] * (look.bleed or (.75 if look.flakes else .95))
        base = base * (1 - near) + rusty(q, look) * near
    film = (soft(c[:, 8] + (.3 if look.tide is None else .15), 0, .3) * .55 * min(1, look.crust * 2))[:, None]
    base = base * (1 - film) + life(q, unit(c[:, 3:6] @ m.turned.T), look.seed) * film
    return np.clip(base * (.6 + .65 * noise(q, look.patch * .9, look.seed + 31))[:, None], 0, 1)


def rusty(q, look):
    """Rust is never one colour: purple brown where it is old, orange where water got in last year."""
    a, b = noise(q, look.patch * .8, look.seed + 61)[:, None], noise(q, look.patch * .3, look.seed + 62)[:, None]
    old = light(look.rust) * (1 - .55 * soft(a, .35, .7)) + light("#4a3a38") * .55 * soft(a, .35, .7)
    return old + (light("#c07a40") - old) * soft(b, .6, .85) * .6


def _overgrown(m, b, s, look, seed):
    if not len(s):
        return
    q, way = world(m, b[:, :3]), unit(b[:, 3:6] @ m.turned.T)
    crusted(m, b[:, :3], s, _lit(b[:, :3], s, b[:, 3:6]), np.clip(life(q, way, seed), 0, 1))


def crusted(m, p, t, n, rgb, scale=1.6):
    """Crust with its picture laid on from the side each triangle looks to. Chosen for each corner instead, the picture would be drawn out into stripes wherever a skin bends."""
    mean = n[t].mean(1)
    k = np.abs(mean).argmax(1)
    side = k * 2 + (mean[np.arange(len(t)), k] < 0)
    key, back = np.unique(t * 6 + side[:, None], return_inverse=True)
    i, side = key // 6, key % 6
    face = np.eye(3)[side // 2] * np.where(side % 2, -1., 1.)[:, None]
    m.put("karst", p[i], back.reshape(-1, 3), n[i], (box_uv(p[i], face) + m.slide()) * scale, tint=rgb[i])


def _lit(p, t, old):
    """Normals of a lumpy skin, half way to its old ones, so that it doesn't look folded."""
    flat = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    n = np.zeros_like(p)
    for k in range(3):
        np.add.at(n, t[:, k], flat)
    return unit(unit(n) + old * .5)


def _back(m, a, back, t, edge, look, seed):
    """The inside of the skin, and the thickness that shows round every hole."""
    stuff, tone = look.inner or look.bare, look.inner_tint or look.bare_tint
    q = world(m, back)
    shade = (.45 + .6 * noise(q, 1.1, seed + 51))[:, None]
    grown = (soft(noise(q, .5 * look.patch, seed + 52), .45, .75) * .75 * min(1, look.crust * 1.6))[:, None]
    bare = light(tone) if look.inner else rusty(q, look)
    rgb = (bare * (1 - grown) + life(q, unit(-a[:, 3:6] @ m.turned.T), seed + 7) * grown) * shade * 1.2
    m.put(stuff, back, t[:, ::-1], -a[:, 3:6], a[:, 6:8] * look.picture, tint=np.clip(rgb, 0, 1))
    if len(edge):
        i, j = _bare(a, edge).T
        m.quads(stuff, np.stack([a[j, :3], a[i, :3], back[i], back[j]], 1), tint=tone)


def _bare(a, edge):
    """Open edges but for those where a coarse part borders on a fine one: a wall on the long edge and on the short ones along it would hide from fitted() that they belong together."""
    spots, size, gone = np.unique(edge), np.linalg.norm(a[edge[:, 1], :3] - a[edge[:, 0], :3], axis=1), np.zeros(len(edge), bool)
    long, spot, _ = _on_edges(a[edge[:, 0], :3], a[edge[:, 1], :3], a[spots, :3])
    for k in np.unique(long):
        along = np.isin(edge, [*edge[k], *spots[spot[long == k]]]).all(1)
        gone |= along & (abs(size[along].sum() - 2 * size[k]) < 2e-3)
    return edge[~gone]


def bars(m, p, holes, gap=.5, r=.014, reach=.8, inside=.1, seed=5, share=.8):
    """The iron in a slab, where it is broken: two ways of rods under the net p, drawn only where they stick out into a hole, bent at random. 40 triangles each."""
    p = np.asarray(p, float)
    p = p - net_normals(p) * inside
    wide = [max(2, int(np.linalg.norm(np.diff(p, axis=k), axis=-1).mean(1 - k).sum() / gap)) for k in (0, 1)]
    for way in (0, 1):
        q = _spread(_spread(p if way else p.swapaxes(0, 1), 0, wide[1 - way] + 1), 1, wide[way] * 3)          # one line of iron after another
        left = holes(q.reshape(-1, 3)).reshape(q.shape[:2])
        long = reach * m.dice.uniform(.15, 1, len(q)) ** 1.5
        for line, far, most in zip(q, left, long):
            if m.chance(share):
                _bent(m, line, far, np.flatnonzero((far < .15) & (far > -most)), r)


def _bent(m, line, far, k, r):
    for run in np.split(k, np.flatnonzero(np.diff(k) > 1) + 1):
        if len(run) < 2 or far[run].max() <= 0:          # it has to be held by something
            continue
        way, bend = line[run], m.dice.normal(0, .35, 3) * (1, 1, .8)
        tube(m, "rust", way + bend * (np.clip(-far[run], 0, None) ** 1.5)[:, None], r, 3, tint=m.pick(("#b98a70", "#a06a4c", "#d0a080")))


def _spread(p, axis, n):
    """A net laid out anew with n even steps along one axis."""
    u, v = np.linspace(0, p.shape[axis] - 1, n), np.arange(p.shape[axis])
    k = np.clip(np.floor(u).astype(int), 0, len(v) - 2)
    w = np.reshape(u - k, (-1, 1, 1) if axis == 0 else (1, -1, 1))
    return np.take(p, k, axis) * (1 - w) + np.take(p, k + 1, axis) * w


def ring_of(m, a, b, n):
    """Random numbers round a ring, the last one the same as the first."""
    w = m.dice.uniform(a, b, n)
    return np.append(w, w[0])


def stump(m, a, b, w, d, stuff="cement", tint="#b0a898", iron=.8, cut=1.5, rough=.25):
    """A concrete post or beam from a to b, whole at a and broken off at b, its four rods sticking out by up to iron. 90 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = unit(b - a)
    u = unit(np.cross((0, 1., 0) if abs(along[1]) < .9 else (1., 0, 0), along))
    v, n = np.cross(along, u), max(1, int(np.linalg.norm(b - a) / cut))
    ring = np.array([(1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]) * (w / 2, d / 2)
    off, jag = ring[:, :1] * u + ring[:, 1:] * v, ring_of(m, -rough, rough * .4, 8)[:, None] * along
    net = np.array([a + (b - a) * k / n + off * m.rnd(.96, 1.02) + (jag if k == n else 0) for k in range(n + 1)])
    for j in range(0, 8, 2):
        m.grid(stuff, net[:, j:j + 3], tint=tint, vary=.06)
    m.quads(stuff, [(net[0, j + 1], net[0, j], a, a) for j in range(8)], tint=tint)
    top = b + along * m.rnd(-.1, .1) * rough
    m.quads("form", [(net[-1, j], net[-1, j + 1], top, top) for j in range(8)], tint="#8d867a")
    for s, t in ((1, 1), (1, -1), (-1, 1), (-1, -1)) if iron else ():
        foot, lean = b + u * s * w * .36 + v * t * d * .36 - along * .25, m.dice.normal(0, .25, 3)
        long = iron * m.rnd(.3, 1.)
        tube(m, "rust", [foot, foot + along * long * .6, foot + (along + lean) * long * 1.1 + (0, 0, -.15 * long)], .016, 3, end="none", tint="#b98a70")


# things that have been down there as long ---------------------------------------------------------------------------

@contextmanager
def drowned(m, crust=.5, lump=.03, mute=.75, seed=3., swap=None, patch=.6, large=.2, loose=None):
    """Shared parts as the sea leaves them: everything drawn on the model this gives is dulled, overgrown in patches and a little lumpy. swap says which stuffs became
    others, such as {"chrome": "rust"}; patch is how wide the crusts are; large: bigger triangles than that, in square metres, are cut finer where a crust ends on them.
    loose: a second model that gets the same before its cracks are closed, for corals to choose their places on, so that they stay where they have always grown."""
    s = Model(m.name, int(m.dice.integers(1 << 30)))
    s.turned, s.moved, s._known = np.eye(3), np.zeros(3), (None, None, False)
    yield s
    much = lambda p, n: .55 * ((crust or .3) - .5) + .5 * (noise(world(m, p), patch, seed) * .7 + noise(world(m, p), patch * .35, seed + 1) * .3 - .5) + .06 * unit(n @ m.turned.T)[:, 2]
    bulge = lambda a, n: n * (soft(a[:, 12], 0, .1) * lump * (.3 + noise(world(m, a[:, :3]), .2, seed + 4)))[:, None]
    piles = []
    for stuff, pile, way in _together(s):
        p, n, uv, c, t = pile.whole()
        a, name = np.column_stack([p, n, uv, c, np.zeros((len(p), 4))]), (swap or {}).get(stuff, stuff)
        a[:, 12] = much(p, way)
        a[:, 13:] = bulge(a, way)
        whole = name.startswith("atlas") or not crust
        for _ in range(0 if whole else 2):          # large triangles on the border of a crust would show as such
            size = np.linalg.norm(np.cross(a[t[:, 1], :3] - a[t[:, 0], :3], a[t[:, 2], :3] - a[t[:, 0], :3]), axis=1) / 2
            a, t = _wide(a, t, size > large, much, bulge)
        q, way, rgb = world(m, a[:, :3]), unit(a[:, 3:6] @ m.turned.T), a[:, 8:11]
        film = (soft(a[:, 12] + .25, 0, .3) * .5)[:, None]
        a[:, 8:11] = (rgb * mute + rgb.mean(1, keepdims=True) * (1 - mute) * .8) * (1 - film) + life(q, way, seed + 2) * film
        piles.append((name, a, t, whole))
    _all_kept(m, piles, seed, loose)


def _together(s):
    """Each pile of a model with the normals of its corners, those of one place alike whatever stuff they are of: a sheet and its rim move together."""
    wholes = [pile.whole() for pile in s.piles.values()]
    if not wholes:
        return []
    ends = np.cumsum([len(p) for p, *_ in wholes])[:-1]
    return zip(s.piles, s.piles.values(), np.split(_shared(*(np.concatenate([w[k] for w in wholes]) for k in (0, 1))), ends))


def _all_fitted(lumpy):
    """Where the corners of several piles go, fitted together, so that none parts from its neighbour."""
    if not lumpy:
        return []
    first = np.cumsum([0] + [len(a) for a, _ in lumpy])
    both = np.concatenate([a for a, _ in lumpy])
    return np.split(fitted(both, both[:, 13:16], np.concatenate([t + k for (_, t), k in zip(lumpy, first)])), first[1:-1])


def _all_kept(m, piles, seed, loose):
    """Draws the piles of a drowned thing."""
    fit = _all_fitted([(a, t) for _, a, t, whole in piles if not whole])
    for name, a, t, whole in piles:
        if whole:
            m.put(name, a[:, :3], t, a[:, 3:6], a[:, 6:8], tint=np.clip(a[:, 8:11], 0, 1), fade=a[:, 11])
            continue
        if loose is not None:
            loose.turned, loose.moved = m.turned, m.moved
            _kept(loose, name, np.column_stack([a[:, :3] + a[:, 13:16], a[:, 3:]]), t, seed)
        _kept(m, name, np.column_stack([fit.pop(0), a[:, 3:]]), t, seed)


def _shared(p, n):
    """Normals for places rather than corners, so that corners that lie together are overgrown alike."""
    _, back = np.unique(np.round(p, 4), axis=0, return_inverse=True)
    back, way = back.reshape(-1), np.zeros((len(p), 3))
    np.add.at(way, back, n)
    return unit(way[back] + 1e-9)


def _wide(a, t, large, much, bulge):
    """The large triangles cut finer where the crust's border runs through or close by. New corners on an edge whose other side stays whole lie where that side has them."""
    near = np.abs(a[t, 12]).min(1) < .06
    some = large & (near | ((a[t, 12] > 0).any(1) & ~(a[t, 12] > 0).all(1)))
    if not some.any():
        return a, t
    old = len(a)
    a, t = finer(a, t, some)
    new = old + np.flatnonzero(np.isin(np.arange(len(a) - old) % 12, HALFWAY))
    _, back, count = np.unique(np.round(a[new, :3], 4), axis=0, return_inverse=True, return_counts=True)
    free = new[count[back.reshape(-1)] > 3]
    if not len(free):
        return a, t
    way = _shared(a[free, :3], a[free, 3:6])
    a[free, 12] = much(a[free, :3], way)
    a[free, 13:] = bulge(a[free], way)
    return a, t


def _kept(m, name, a, t, seed):
    """What one sees of a thing itself, and the crust on the rest of it."""
    near = a[t, 12]
    for over, sign in ((False, -1), (True, 1)):
        whole, part = (near * sign > 0).all(1), ((near * sign).max(1) > 0) & ((near * sign).min(1) <= 0)
        b, r = cut(a, t[whole | part], a[:, 12] * sign) if (whole | part).any() else (a, t[:0])
        if not len(r):
            continue
        if over:
            crusted(m, b[:, :3], r, b[:, 3:6], np.clip(life(world(m, b[:, :3]), unit(b[:, 3:6] @ m.turned.T), seed + 2), 0, 1))
        else:
            m.put(name, b[:, :3], r, b[:, 3:6], b[:, 6:8], tint=np.clip(b[:, 8:11], 0, 1), fade=b[:, 11])

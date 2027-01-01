"""What a cannon does to the front of Banco Guardia: which parts of a wall are gone, and the wall that is left, in its real thickness: two leaves of brick with the
render torn off round every hole.

Everything is in the street wall's own frame: x from 0 at its left end as seen from the street, z up, outside is -y. The wall is .5 thick.
"""
import numpy as np

from shop.colour import tint as light
from shop.outline import lines

WIDE, THICK = 18., .5
CRATERS = tuple((9 - x, z, r) for x, z, r in [(-6.8, 5.2, 1.5), (-3.2, 7.4, 1.7), (.4, 4.9, 1.6), (3.4, 6.6, 1.3), (6.4, 3., 1.9), (7.6, 8.6, 1.5), (-1.4, 2.4, 1.), (-8.4, 1.6, 1.2), (2.2, 9.8, 1.2)])
GONE, BARE, SOOT = .8, 1.16, 2.15          # in crater sizes from its middle: how far the brick is through, the render off, and the paint black
LOST = .02 + .34 * np.arange(33)           # the ends of the wall lose their render in steps between these heights


class Whole:
    """A wall that nothing has happened to."""
    hurt = False

    def near(self, x, z):
        return np.full(np.broadcast(x, z).shape, 9.)

    def ok(self, x, z, reach=1.05):
        """Whether what is screwed on at x, z still has a wall behind it."""
        return bool(self.near(x, z) > reach)

    def spans(self, x0, x1, z, reach=1.):
        """What is left between x0 and x1 of something that runs along the wall at height z."""
        return [(x0, x1)]


class Shot(Whole):
    """The same wall after the armoured car."""
    hurt = True

    def near(self, x, z):
        """How far it is to the nearest hit, counted in the size of its hole, which is nowhere round."""
        out = np.full(np.broadcast(x, z).shape, 9.)
        for k, (cx, cz, r) in enumerate(CRATERS):
            dx, dz = np.asarray(x) - cx, np.asarray(z) - cz
            a = np.arctan2(dz, dx)
            ragged = 1 + .09 * np.sin(3 * a + k * 1.7) + .06 * np.sin(7 * a + k) + .035 * np.sin(13 * a + k * 2.3)
            out = np.minimum(out, np.hypot(dx, dz) / (r * ragged))
        return out

    def spans(self, x0, x1, z, reach=1.):
        x = np.linspace(x0, x1, max(2, int((x1 - x0) / .06)))
        return [(x[a], x[b]) for a, b in _runs(self.near(x, z) > reach) if x[b] - x[a] > .15]


def _runs(on):
    """First and last places of each stretch where on is true."""
    edge = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
    return [(a, min(b, len(on) - 1)) for a, b in zip(edge[::2], edge[1::2])]


# the brick ----------------------------------------------------------------------------------------------------

def brickwork(m, wall, holes, z1, y0, y1, seed, high=.083, long=.235, through=GONE, tint=None, lined=()):
    """One leaf of the wall from y0 to y1, brick by brick where the holes are. Only what lies open is drawn: the faces round the holes and the broken edges.
    lined: openings whose sides are rendered, and so hide the brick wherever no hole has come near."""
    dice = np.random.default_rng(seed)
    across, levels = _edges(holes)
    rows, before = lines(.02, z1, high, [v for v in levels if v < z1]), []
    fronts, sides, flats = [], [], []
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        x = np.unique(np.round(np.concatenate([[0, WIDE], np.arange(-(k % 2) * long / 2, WIDE, long).clip(0), across]), 4))
        mid, z = (x[:-1] + x[1:]) / 2, (a + b) / 2
        near = wall.near(mid, z)
        stands = (near > through + dice.normal(0, .035, len(mid))) & ~_in(mid, z, holes)
        now = _course(x, near, stands, a, b, holes, lined, fronts, sides, before)
        flats += _steps(wall, before, now, a, lined) if k else []
        before = now
    flats += [(p, q, z1, 1) for p, q in _less(before, [(a + .03, b - .03) for a, b in wall.spans(0, WIDE, z1)])]          # its top, where the coping has gone
    _brick_faces(m, wall, fronts, sides, flats, y0, y1, tint)


def _edges(holes):
    """Where the openings begin and end: across, and up."""
    return [h[k] for h in holes for k in (0, 2)], [h[k] for h in holes for k in (1, 3)]


def _course(x, near, stands, a, b, holes, lined, fronts, sides, before):
    """One course from a to b: its open faces go to fronts, its open ends to sides, a little way into the course below where that runs on. Gives the stretches that stand."""
    ends = _ends(x, near, _stretches(stands), (a + b) / 2, lined)
    fronts += [(ends.get((i, -1), x[i]), a, ends.get((j, 1), x[j]), b) for i, j in _stretches(stands & (near < 1.75))]
    low = lambda at, s: a - .004 * any(p < at + s * .01 < q for p, q in before)
    sides += [(at, low(at, s), b, s) for (k, s), at in ends.items() if near[k - (s > 0)] < _seen(x[k], (a + b) / 2, holes, lined)]
    return [(ends[i, -1], ends[j, 1]) for i, j in _stretches(stands)]


def _ends(x, near, stretches, z, lined):
    """Where each stretch of one course ends, by its column and the way it looks: a hair behind the render of an opening, less where that is torn."""
    ends = [(k, near[n], s) for i, j in stretches for k, n, s in ((i, i, -1), (j, j - 1, 1))]
    return {(k, s): x[k] - s * (.004 if beside > 1.14 else .0012) * _beside(x[k], z, lined) for k, beside, s in ends}


def _beside(x, z, holes):
    """Whether x is an edge of one of these openings at height z."""
    return any(h[1] < z < h[3] and min(abs(x - h[0]), abs(x - h[2])) < .01 for h in holes)


def _seen(x, z, holes, lined):
    """Up to how far from a hole the brick at x lies open: everywhere in an opening that has lost its frame, hardly where there is render over it."""
    if _beside(x, z, lined):
        return 1.4
    return 99. if _beside(x, z, holes) else 1.6 if 0 < x < WIDE else 1.9


def _steps(wall, before, now, z, lined):
    """The tops and undersides that two courses leave open where they meet at z. Under a rendered lintel there is nothing to see."""
    def bare(p, q):
        return not any(h[0] - .01 < p and q < h[2] + .01 and abs(z - h[3]) < .01 and wall.near((p + q) / 2, z) > 1.4 for h in lined)
    low = lambda p, q: .003 * any(h[0] - .01 < p and q < h[2] + .01 and abs(z - h[1]) < .01 for h in lined)          # a hair below the sill of a window
    return [(p, q, z - low(p, q), 1) for p, q in _less(before, now)] + [(p, q, z, -1) for a, b in _less(now, before) for p, q in _pairs(a, b, .3) if bare(p, q)]


def _in(x, z, holes):
    """Which places lie in an opening."""
    return np.any([np.zeros(len(x), bool)] + [(h[0] < x) & (x < h[2]) & (h[1] < z < h[3]) for h in holes], axis=0)


def _stretches(on):
    edge = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
    return list(zip(edge[::2], edge[1::2]))


def _less(a, b):
    """The stretches a without the stretches b."""
    out = []
    for p, q in a:
        for r, s in b:
            if s > p and r < q:
                out += [(p, r)] if r > p else []
                p = max(p, s)
        out += [(p, q)] if q > p else []
    return [(p, q) for p, q in out if q - p > .002]


def _brick_faces(m, wall, fronts, sides, flats, y0, y1, tint):
    """Puts the quads down, a little blacker towards the middle of each hole: a fresh break shows its own red."""
    def put(q, back=None):
        q = np.array(q, float).reshape(-1, 4, 3)
        tone = sooted(wall, q, tint or "#ffe9da", .3, 1.35)
        m.quads("oldbrick", q, back if back is None else back.reshape(-1, 2), tint=tone)
    q = np.array([[(a, y0, c), (b, y0, c), (b, y0, d), (a, y0, d)] for p, c, r, d in fronts for a, b in _pairs(p, r)])
    put(q, q[..., [0, 2]])
    q = q[:, ::-1] * (1, 0, 1) + (0, y1, 0)
    put(q, q[..., [0, 2]])
    put([[(x, y0, a), (x, y1, a), (x, y1, b), (x, y0, b)][::s] for x, a, b, s in sides])
    put([[(p, y0, z), (q_, y0, z), (q_, y1, z), (p, y1, z)][::s] for p, q_, z, s in flats])


def _pairs(a, b, step=.7):
    cut = lines(a, b, step)
    return list(zip(cut, cut[1:]))


def sooted(wall, q, tint, least=.05, far=SOOT):
    """A paint for each corner of q, blackened where it burned: as dark as least beside a hole, clean from so many of its sizes on. Smoke goes up, so it reaches
    further over a hole than under it, and in tongues."""
    q = np.asarray(q, float).reshape(-1, 3)
    x, z = q[:, 0], q[:, 2]
    near = np.minimum(wall.near(x, z), wall.near(x, z - .45) + .1) + .16 * np.sin(x * 5.3 + 1.2 * np.sin(z * 2.1)) + .09 * np.sin(x * 11.7 + z * 3.1)
    share = np.clip((near - .95) / (far - .95), 0, 1)
    return light(tint)[None] * (least + (1 - least) * share ** 1.15)[:, None]


# the render ---------------------------------------------------------------------------------------------------

def skin(m, wall, holes, z0, z1, tint, y=0., thick=.03, stuff="stucco", x0=0., x1=WIDE, off=BARE, flip=False, step=.15, hem=False, backs=()):
    """Render over the wall from z0 to z1, torn away round the holes, with a lip where it breaks off. flip: the plaster inside, which looks the other way.
    hem: where nothing covers its outer edges, at a hole beside an opening, an end or the top of the wall, they get that lip too.
    backs: openings that it runs behind: there one sees its other side, looking up through a hole under them."""
    flat, lip = [], []
    corners = [_corners(a, b, cuts, step) for a, b, cuts in zip((x0, z0), (x1, z1), _edges(holes))]
    for tile in _cut(holes, x0, z0, x1, z1, step * 8):
        _tile(wall, off, *tile, step, flat, lip)
        lip += _hems(wall, off, tile, corners) if hem else []
    lip += _beside_openings(wall, off, holes, corners) if hem else []
    way = -1 if flip else 1
    p = np.array(flat).reshape(-1, 3, 2)[:, ::way].reshape(-1, 2)
    out = np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], -1)
    slide = m.slide()
    m.put(stuff, out, np.arange(len(p)).reshape(-1, 3), np.repeat([(0., -way, 0)], len(p), 0), p + slide, tint=sooted(wall, out, tint))
    behind = _before(p.reshape(-1, 3, 2), backs)[:, ::-1].reshape(-1, 2)
    if len(behind):
        out = np.stack([behind[:, 0], np.full(len(behind), y + way * (thick - .002)), behind[:, 1]], -1)
        m.put(stuff, out, np.arange(len(out)).reshape(-1, 3), np.repeat([(0., way, 0)], len(out), 0), behind + slide, tint=sooted(wall, out, "#b9ad98"))
    if lip:
        deep = y + way * (thick + .002)          # a little way into the brick
        q = np.array([[(a[0], y, a[1]), (b[0], y, b[1]), (b[0], deep, b[1]), (a[0], deep, a[1])][::-way] for a, b in lip])
        m.quads("concrete", q, tint=sooted(wall, q, "chalk"))


def _before(triangles, openings):
    """Those triangles of a sheet that lie before one of these openings, or reach into it."""
    low, high = triangles.min(1), triangles.max(1)
    return triangles[np.any([np.zeros(len(low), bool)] + [(low[:, 0] < h[2]) & (high[:, 0] > h[0]) & (low[:, 1] < h[3]) & (high[:, 1] > h[1]) for h in openings], axis=0)]


def niche(m, wall, h, y0, y1):
    """The sides and the top of an opening h from y0 to y1, behind a window that has held out: the hole under it lets one look up into it."""
    a, b, c, d = h
    for x, s in ((a, 1), (c, -1)):
        up = np.linspace(b, d, 40)
        low = up[np.flatnonzero(wall.near(x, up) < 1.36)[-1]] if (wall.near(x, up) < 1.36).any() else b          # below that the broken bricks are drawn one by one
        q = np.array([[(x, y0, low), (x, y1, low), (x, y1, d), (x, y0, d)][::s]])
        m.quads("oldbrick", q, q[..., [1, 2]], tint=sooted(wall, q, "#ffe9da", .3, 1.35))
    q = np.array([[(a, y1, d - .002), (c, y1, d - .002), (c, y0, d - .002), (a, y0, d - .002)]])
    m.quads("oldbrick", q, q[..., [0, 1]], tint=sooted(wall, q, "#ffe9da", .3, 1.35))


def _cut(holes, x0, z0, x1, z1, size):
    """The render between the openings as tiles (x0, z0, x1, z1)."""
    xs, zs = (lines(a, b, size, cuts) for a, b, cuts in zip((x0, z0), (x1, z1), _edges(holes)))
    return [(c, a, d, b) for a, b in zip(zs, zs[1:]) for c, d in zip(xs, xs[1:]) if not _in(np.array([(c + d) / 2]), (a + b) / 2, holes)[0]]


def _hems(wall, off, tile, corners, top=10.9):
    """The sides of one tile that lie open at the ends and at the top of the wall, the render on their left. The render is torn straight from one corner of its tiles
    to the next, so its edge is too."""
    (c, a, d, b), (across, up), out = tile, corners, []
    for x, here, turned in ((d, abs(d - across[-1]) < .001, 1), (c, abs(c - across[0]) < .001, -1)):
        for p, q in _where(a, b, LOST, lambda z: not rendered_end(wall, x, z)) if here else []:
            out += _along(wall, off, *((x, p), (x, q))[::turned], corners)
    for p, q in _where(c, d, across, lambda x: wall.near(x, b) < 1.3) if b > top - .001 else []:
        out += _along(wall, off, (q, b), (p, b), corners)
    return out


def _where(a, b, at, true):
    """The stretches from a to b, cut at these places, where something is true."""
    at = np.unique(np.clip([a, *at, b], a, b))
    return [(at[i], at[j]) for i, j in _stretches(np.array([bool(true((p + q) / 2)) for p, q in zip(at, at[1:])]))]


def _beside_openings(wall, off, holes, corners):
    """The same along the sides of the openings, wherever a piece of their own render (see ragged_reveals in dens_shot.py) has gone."""
    out = []
    for a, b, c, d in holes:
        for p, q in (((a, b), (a, d)), ((c, d), (c, b)), ((a, d), (c, d)), ((c, b), (a, b))):
            t = np.linspace(0, 1, pieces(0, abs(q[0] - p[0]) + abs(q[1] - p[1])) + 1)
            at = [(p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s) for s in t]
            for u, v in zip(at, at[1:]):
                if corners[1][0] < (u[1] + v[1]) / 2 < corners[1][-1] and not (wall.ok(*u, 1.1) and wall.ok(*v, 1.1)):
                    out += _along(wall, off, u, v, corners)
    return out


def _corners(a, b, cuts, step):
    """Where the tiles of the render between a and b have their corners and the squares inside them theirs: see _cut and _tile."""
    at = lines(a, b, step * 8, cuts)
    return np.concatenate([np.linspace(p, q, max(2, round((q - p) / step)) + 1)[:-1] for p, q in zip(at, at[1:])] + [at[-1:]])


def _along(wall, off, u, v, corners):
    """What stands of the render from u to v, two places one over the other or side by side, in as few pieces as will do."""
    k = int(u[0] == v[0])
    grid, low, high = corners[k], min(u[k], v[k]), max(u[k], v[k])
    at = lambda s: (u[0], s) if k else (s, u[1])
    s = np.array([low, *grid[(grid > low + 1e-6) & (grid < high - 1e-6)], high])
    runs = []
    for a, b in _standing(s, np.interp(s, grid, _stands(wall, off, *at(grid)))):
        runs[-1:] = [(runs[-1][0], b)] if runs and runs[-1][1] == a else [*runs[-1:], (a, b)]
    return [(at(a), at(b)) if u[k] < v[k] else (at(b), at(a)) for a, b in runs]


def _standing(t, f):
    """The stretches of a line where the render stands: f says how far inside its torn edge the places t are, and changes evenly from one to the next."""
    out = []
    for i, j in zip(range(len(t)), range(1, len(t))):
        if max(f[i], f[j]) > 0:
            cut = t[i] + (t[j] - t[i]) * f[i] / (f[i] - f[j] or 1.)
            out.append((t[i] if f[i] > 0 else cut, t[j] if f[j] > 0 else cut))
    return out


def pieces(a, b):
    """In how many pieces the side of an opening from a to b is rendered."""
    return max(2, round(abs(b - a) / .16))


def rendered_end(wall, x, z):
    """Whether the end of the wall at x is still rendered at height z: it is in steps of .34 (LOST), where no hole has come near."""
    a, x = .02 + .34 * np.floor((z - .02) / .34), min(max(x, 0), WIDE)
    return min(wall.near(x, a), wall.near(x, a + .34)) > 1.45


def _stands(wall, off, x, z):
    """How far places lie inside the torn edge of the render: below 0 it is gone."""
    return wall.near(x, z) - off - .07 * np.sin(x * 9.1 + z * 4) * np.sin(z * 11.3 - x * 3)


def _tile(wall, off, x0, z0, x1, z1, step, flat, lip):
    """One tile of the render: whole, gone, or cut along the torn edge."""
    nx, nz = (max(2, round(v / step)) for v in (x1 - x0, z1 - z0))
    x, z = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1))
    f = _stands(wall, off, x, z)
    if (f > 0).all():
        return _untouched(x0, z0, x1, z1, 2 if f.min() < SOOT - off + .3 else 1, flat)
    whole = (f[:-1, :-1] > 0) & (f[:-1, 1:] > 0) & (f[1:, :-1] > 0) & (f[1:, 1:] > 0)
    for i in range(nz):
        for a, b in _stretches(whole[i]):          # whole squares side by side make one
            _square(x, z, i, a, b, flat)
    for i, j in np.argwhere(~whole):
        at = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
        _torn([(x[k], z[k]) for k in at], [f[k] for k in at], flat, lip)


def _untouched(x0, z0, x1, z1, cut, flat):
    """A whole tile, cut a few times so that the soot has corners to lie on."""
    x, z = np.meshgrid(np.linspace(x0, x1, cut + 1), np.linspace(z0, z1, cut + 1))
    for i, j in np.ndindex(cut, cut):
        _square(x, z, i, j, j + 1, flat)


def _square(x, z, i, a, b, flat):
    """Two triangles for the squares a to b of row i."""
    p, q, r, s = ((x[v], z[v]) for v in ((i, a), (i, b), (i + 1, b), (i + 1, a)))
    flat.extend([[p, q, r], [p, r, s]])


def _torn(p, f, flat, lip):
    """What is left of one small square whose corners p lie f inside the render: triangles, and the edge where it breaks off."""
    out, cut = [], []
    for k in range(4):
        j = (k + 1) % 4
        if f[k] > 0:
            out.append(p[k])
        if (f[k] > 0) != (f[j] > 0):
            t = f[k] / (f[k] - f[j])
            out.append((p[k][0] + (p[j][0] - p[k][0]) * t, p[k][1] + (p[j][1] - p[k][1]) * t))
            cut.append((len(out) - 1, f[k] > 0))
    flat += [[out[0], out[k], out[k + 1]] for k in range(1, len(out) - 1)]
    if len(cut) == 2:
        leave, back = sorted(cut, key=lambda c: not c[1])
        lip.append((out[leave[0]], out[back[0]]))

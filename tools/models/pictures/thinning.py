"""Makes a scanned model light: leaves out what nobody can see, thins the rest, and copies what it looked like into one square picture.

A mesh here is a dict: points p, triangles t, each corner's normal n and uv, and each triangle's material mat.
form() does the whole job. Needs bpy, because Blender does the thinning.
"""
import itertools
import math

import numpy as np

from shop.finish import ray_ways
from shop.mesh import unit

from .tools import eye

FINE = 2   # dots looked at for each dot of the picture, across and up


# tidying ------------------------------------------------------------------------------------------------------

def kept(mesh, which):
    """The same mesh with only some of its triangles."""
    return dict(mesh, **{k: mesh[k][which] for k in ("t", "n", "uv", "mat")})


def crosses(p, t):
    """Each triangle's normal, as long as twice its area."""
    return np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])


def welded(mesh):
    """Corners on the same spot made one. Triangles without any size, or drawn twice, are left out."""
    _, first, back = np.unique(np.round(mesh["p"], 5), axis=0, return_index=True, return_inverse=True)
    mesh = dict(mesh, p=mesh["p"][first], t=back.reshape(-1)[mesh["t"]])
    _, one = np.unique(np.sort(mesh["t"], 1), axis=0, return_index=True)
    keep = np.zeros(len(mesh["t"]), bool)
    keep[one] = True
    return kept(mesh, keep & (np.linalg.norm(crosses(mesh["p"], mesh["t"]), axis=1) > 1e-9))


def pieces(t, count):
    """Which loose piece every point belongs to."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    edges = np.concatenate([t[:, (0, 1)], t[:, (1, 2)]])
    return connected_components(coo_matrix((np.ones(len(edges)), edges.T), (count, count)), False)


def swept(mesh, crumbs):
    """Leaves out loose pieces smaller than this: screws and rivets, which the picture shows anyway."""
    count, which = pieces(mesh["t"], len(mesh["p"]))
    low, high = np.full((count, 3), 1e9), np.full((count, 3), -1e9)
    np.minimum.at(low, which, mesh["p"]), np.maximum.at(high, which, mesh["p"])
    return kept(mesh, (np.linalg.norm(high - low, axis=1) >= crumbs)[which[mesh["t"][:, 0]]])


def wrapped(mesh, crumbs, each=True):
    """Every big piece wrapped tight, together with whatever lies in its box, or all of them as one: right for boxes, drums and sacks."""
    p, (count, which) = mesh["p"], pieces(mesh["t"], len(mesh["p"]))
    bits = [p[which == k] for k in np.unique(which[mesh["t"]])]
    long = lambda b: float(np.linalg.norm(np.ptp(b, 0)))
    bits = sorted((b for b in bits if long(b) > crumbs), key=long, reverse=True)
    points, tris, first = [], [], 0
    for b in _together(bits) if each else [np.concatenate(bits)]:
        points.append(b), tris.append(_hull(b) + first)
        first += len(b)
    p, t = np.concatenate(points), np.concatenate(tris)
    return welded(dict(mesh, p=p, t=t, n=np.zeros((len(t), 3, 3)), uv=np.zeros((len(t), 3, 2)), mat=np.zeros(len(t), int)))


def _together(bits):
    """Small pieces thrown in with the big one whose box holds most of them."""
    groups = []
    for b in bits:
        for g in groups:
            shared = np.minimum(b.max(0), g[0].max(0) + .01) - np.maximum(b.min(0), g[0].min(0) - .01)
            if np.prod(np.clip(shared, 0, None) / np.maximum(np.ptp(b, 0), .001)) > .6:
                g.append(b)
                break
        else:
            groups.append([b])
    return [np.concatenate(g) for g in groups]


def _hull(b):
    """The triangles of a skin stretched round some points, facing out. Flat pieces are shaken a little, or there would be none."""
    from scipy.spatial import ConvexHull
    hull = ConvexHull(b, qhull_options="QJ" if np.ptp(b, 0).min() < .002 or len(b) < 8 else "Qt")
    t = hull.simplices
    return np.where(((crosses(b, t) * hull.equations[:, :3]).sum(1) > 0)[:, None], t, t[:, ::-1])


def _tree(p, t):
    import bpy  # noqa: F401  mathutils can only be had after it
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(p.tolist(), t.tolist(), all_triangles=True)


def _gets_away(p, t, side, ways):
    """For each triangle, looks from four spots on it all over the half dome in front of it, or behind it with side -1: the ways of those that meet nothing."""
    tree, far = _tree(p, t), float(np.ptp(p, 0).max()) * 4
    dome, up = ray_ways(ways), unit(crosses(p, t)) * side
    a = unit(np.cross(up, np.where(np.abs(up[:, 2:]) < .9, (0, 0, 1.), (1., 0, 0))))
    b = np.cross(up, a)
    spots = np.einsum("sk,tkx->tsx", ((.34, .33, .33), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)), p[t]) + up[:, None] * 1e-4
    for k in range(len(t)):
        rays = (dome @ np.stack([a[k], b[k], up[k]])).tolist()
        yield (d for d in rays for s in spots[k].tolist() if tree.ray_cast(s, d, far)[2] is None)


def seen(p, t, side=1, least=1):
    """Which triangles somebody outside could see, from the front or, with side -1, from behind. least: how many of 160 looks must get through."""
    return np.array([sum(1 for _ in itertools.islice(free, least)) >= least for free in _gets_away(p, t, side, 40)])


def worth(p, t, hung=False):
    """How much each triangle is looked at, .4 to 1, so that insides and undersides take less room in the picture. hung: people see it from below."""
    much = [np.array([sum(hung or d[2] > 0 for d in free) for free in _gets_away(p, t, side, 20)]) for side in (1, -1)]
    return np.clip(np.maximum(*much) / 80 / .45, .4, 1)


def outside(mesh, least=1):
    """Leaves out what nobody can see. A triangle next to one that can be seen stays."""
    touched = np.zeros(len(mesh["p"]), bool)
    touched[mesh["t"][seen(mesh["p"], mesh["t"], 1, least) | seen(mesh["p"], mesh["t"], -1, least)]] = True
    return kept(mesh, touched[mesh["t"]].any(1))


# Blender's share ----------------------------------------------------------------------------------------------

def _object(p, t, uv, mat=None):
    import bpy
    mesh = bpy.data.meshes.new("thing")
    mesh.from_pydata(p.tolist(), [], t.tolist())
    mesh.uv_layers.new(name="uv").data.foreach_set("uv", uv.astype(np.float32).ravel())
    if mat is not None:
        for _ in range(int(mat.max()) + 1):
            mesh.materials.append(None)
        mesh.polygons.foreach_set("material_index", mat.astype(np.int32))
    ob = bpy.data.objects.new("thing", mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _away(ob):
    import bpy
    mesh = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(mesh)


def _read(data, name, kind, wide):
    out = np.empty(len(data) * wide, kind)
    data.foreach_get(name, out)
    return out.reshape(-1, wide) if wide > 1 else out


def thinned(p, t, uv, mat, count):
    """The mesh brought down to about count triangles."""
    import bpy
    if count >= len(t):
        return p, t, uv, mat
    ob = _object(p, t, uv, mat)
    how = ob.modifiers.new("thin", "DECIMATE")
    how.ratio, how.use_collapse_triangulate = count / len(t), True
    done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = done.to_mesh()
    q, s = _read(mesh.vertices, "co", np.float32, 3).astype(float), _read(mesh.loops, "vertex_index", np.int32, 1).reshape(-1, 3).astype(np.int64)
    w, m = _read(mesh.uv_layers[0].data, "uv", np.float32, 2).reshape(-1, 3, 2).astype(float), _read(mesh.polygons, "material_index", np.int32, 1)
    done.to_mesh_clear()
    _away(ob)
    good = np.linalg.norm(crosses(q, s), axis=1) > 1e-10
    return q, s[good], w[good], m[good]


def cut_anew(p, t):
    """A new layout for a mesh whose own no longer fits: every side laid flat by the way it faces."""
    import bpy
    ob = _object(p, t, np.zeros((len(t), 3, 2)))
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0)
    bpy.ops.object.mode_set(mode="OBJECT")
    new = _read(ob.data.uv_layers[0].data, "uv", np.float32, 2).reshape(-1, 3, 2).astype(float)
    _away(ob)
    return new


def _flat(uv):
    """Every triangle's area in the picture."""
    b, c = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    return np.abs(b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]) / 2


def islands(t, uv, near=.012):
    """Which island of the picture each triangle lies in. Islands that lie right on top of one another count as one."""
    from scipy.spatial import cKDTree
    _, at = np.unique(np.concatenate([np.round(uv.reshape(-1, 2) * 4096), t.reshape(-1, 1)], 1), axis=0, return_inverse=True)
    at = at.reshape(-1, 3)
    count, which = pieces(at, at.max() + 1)
    which = which[at[:, 0]]
    low, high = np.full((count, 2), 1e9), np.full((count, 2), -1e9)
    np.minimum.at(low, which, uv.min(1)), np.maximum.at(high, which, uv.max(1))
    same = cKDTree(np.concatenate([low, high], 1)).query_pairs(near, output_type="ndarray")
    count, group = pieces(np.concatenate([same, same[:, :1]], 1), count)
    return group[which]


def laid_out(p, t, uv, mat, cell, much):
    """The thinned skin laid flat in a square along the model's own seams, every island as large as its size and its worth ask for."""
    size, one = np.linalg.norm(crosses(p, t), axis=1) / 2, np.empty_like(uv)
    for k, which in enumerate(np.unique(mat)):
        mine = mat == which
        one[mine] = uv[mine] * (1, -1) * math.sqrt(size[mine].sum() / max(_flat(uv[mine]).sum(), 1e-9)) + (k * 99., 0)
    which, total = islands(t, uv + np.stack([mat * 99., mat * 0.], -1)[:, None]), 0.
    bits = [np.flatnonzero(which == k) for k in np.unique(which)]
    for b in bits:
        part = float(np.average(much[b], weights=size[b] + 1e-12))
        one[b] = one[b] * part
        total += size[b].sum() * part ** 2
    bits.sort(key=lambda b: -np.ptp(one[b], (0, 1)).max())
    small, big, best = 0., 1.2 * cell / math.sqrt(total), None
    for _ in range(9):
        scale = (small + big) / 2
        spots = _fitted([(one[b] - one[b].min((0, 1))) * scale / 2 for b in bits], cell // 2)
        small, big, best = (scale, big, spots) if spots else (small, scale, best)
    if best is None:
        raise ValueError(f"{len(bits)} islands don't fit in a picture of {cell} dots")
    out = np.empty_like(uv)
    for b, new in zip(bits, best):
        out[b] = new / (cell // 2)
    return out, small


def _fitted(bits, wide, gap=2):
    """Every island put in the lowest free place of a square, as it is or on its side, or None when they don't all fit. The square has half
    as many dots as the picture, so a gap of 2 leaves 4 of the picture's."""
    from scipy.fft import irfft2, rfft2
    from scipy.ndimage import binary_dilation
    full, out = np.pad(np.zeros((wide - 2 * gap,) * 2, np.float32), gap, constant_values=1), []
    for bit in bits:
        taken, best = rfft2(full), None
        for new in (bit, np.stack([bit[..., 1].max() - bit[..., 1], bit[..., 0]], -1)):
            shape = _shadow(new)
            h, w = shape.shape
            if max(h, w) < wide:
                free = irfft2(taken * np.conj(rfft2(shape, (wide, wide))), (wide, wide))[:wide - h + 1, :wide - w + 1] < .5
                spot = divmod(int(free.argmax()), free.shape[1])
                if free[spot] and (best is None or spot < best[0]):
                    best = spot, new, binary_dilation(np.pad(shape, gap), iterations=gap)
        if best is None:
            return None
        (y, x), new, fat = best
        part = full[y - gap:y - gap + len(fat), x - gap:x - gap + fat.shape[1]]
        np.maximum(part, fat[:part.shape[0], :part.shape[1]], part)
        out.append(new + (x, y))
    return out


def _shadow(uv):
    """The dots an island touches."""
    from PIL import Image, ImageDraw
    w, h = np.ceil(uv.max((0, 1))).astype(int) + 1
    img = Image.new("1", (int(w), int(h)))
    draw = ImageDraw.Draw(img)
    for a, b, c in uv.tolist():
        draw.polygon([tuple(a), tuple(b), tuple(c)], 1, 1)
    return np.asarray(img, np.float32)


def grain(p, t, n, uv):
    """Which way u and v run at every corner, worked out as the game does it, so that bumps come out right."""
    import bpy  # noqa: F401
    ob = _object(p, t, uv)
    ob.data.normals_split_custom_set(n.reshape(-1, 3).tolist())
    ob.data.calc_tangents()
    u, sign = _read(ob.data.loops, "tangent", np.float32, 3).reshape(-1, 3, 3).astype(float), _read(ob.data.loops, "bitangent_sign", np.float32, 1).reshape(-1, 3, 1)
    _away(ob)
    return u, np.cross(n, u) * sign


# looking through the thinned skin at the full model -----------------------------------------------------------

def below(tree, spots, ways, reach):
    """For spots on a thinned skin, the nearest triangle of the full one straight above or below that faces the same way (-1 for none), and where.
    What lies above counts as nearer than it is, or a planter's black lining would show on its boards."""
    from mathutils import Vector
    which, where, cast = np.full(len(spots), -1), spots.copy(), tree.ray_cast
    for i, (spot, way) in enumerate(zip(spots.tolist(), ways.tolist())):
        spot, way, best = Vector(spot), Vector(way), reach
        for to, odds in ((way, .4), (-way, 1.)):
            start, gone = spot, 0.
            for _ in range(3):
                at, up, k, far = cast(start, to, best - gone)
                if k is None:
                    break
                gone += far
                if up.dot(way) > .3:
                    best, which[i], where[i] = gone * odds, k, at
                    break
                start, gone = at + to * 1e-5, gone + 1e-5
    return which, where


def behind(tree, spots, ways, far=1.):
    """What lies straight ahead of each spot."""
    which, where = np.full(len(spots), -1), spots.copy()
    for i, (spot, way) in enumerate(zip((spots + ways * 2e-4).tolist(), ways.tolist())):
        at, _, k, _ = tree.ray_cast(spot, way, far)
        if k is not None:
            which[i], where[i] = k, at
    return which, where


def weights(corner, spot):
    """How near each spot is to the three corners of its triangle."""
    a, b, d = corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0], spot - corner[:, 0]
    c = np.cross(a, b)
    size = np.maximum((c * c).sum(1), 1e-20)
    v, w = (np.cross(d, b) * c).sum(1) / size, (np.cross(a, d) * c).sum(1) / size
    return np.clip(np.stack([1 - v - w, v, w], -1), 0, 1)[..., None]


def shaded(p, t, whole, tree, reach):
    """Normals for a thinned mesh, looked up on the full one so that light falls on both alike."""
    face = np.repeat(unit(crosses(p, t)), 3, 0)
    spots = (p[t] * .8 + p[t].mean(1, keepdims=True) * .2).reshape(-1, 3)
    which, where = below(tree, spots, face, reach)
    hit = which >= 0
    face[hit] = unit((whole["n"][which[hit]] * weights(whole["p"][whole["t"][which[hit]]], where[hit])).sum(1))
    return _shared(t, face)


def _shared(t, flat, limit=.86):
    """Corners that meet at one point with nearly the same normal get exactly the same."""
    out, order = flat.copy(), np.argsort(t.ravel(), kind="stable")
    for left in np.split(order, np.flatnonzero(np.diff(t.ravel()[order])) + 1):
        while len(left):
            near = flat[left] @ flat[left[0]] > limit
            near[0] = True
            out[left[near]] = unit(flat[left[near]].sum(0))
            left = left[~near]
    return out.reshape(-1, 3, 3)


# pictures -----------------------------------------------------------------------------------------------------

def covered(uv, size):
    """Which triangle covers each dot of a square size dots wide (-1 for none), and how near the dot is to its corners."""
    who, near = np.full((size, size), -1, np.int32), np.zeros((size, size, 3), np.float32)
    q = np.stack([uv[..., 0], 1 - uv[..., 1]], -1) * size
    low, high = np.clip(np.floor(q.min(1) - .5), 0, size - 1).astype(int), np.clip(np.ceil(q.max(1) + .5), 1, size).astype(int)
    a, b, c = q[:, 0], q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
    area = b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]
    for k in np.flatnonzero(np.abs(area) > 1e-9):
        (x0, y0), (x1, y1) = low[k], high[k]
        x, y = np.arange(x0, x1) + .5 - a[k, 0], (np.arange(y0, y1) + .5 - a[k, 1])[:, None]
        v, w = (x * c[k, 1] - y * c[k, 0]) / area[k], (y * b[k, 0] - x * b[k, 1]) / area[k]
        hit = (v >= -1e-4) & (w >= -1e-4) & (v + w <= 1.0001)
        who[y0:y1, x0:x1][hit] = k
        near[y0:y1, x0:x1][hit] = np.stack([1 - v - w, v, w], -1)[hit]
    return who, near


def sample(picture, uv):
    """Colours at places in a picture, blended between dots and wrapping round."""
    h, w = picture.shape[:2]
    x, y = uv[:, 0] * w - .5, uv[:, 1] * h - .5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - i)[:, None], (y - j)[:, None]
    row = lambda r: picture[r % h, i % w] * (1 - fx) + picture[r % h, (i + 1) % w] * fx
    return row(j) * (1 - fy) + row(j + 1) * fy


def looks(whole, clothes, which, where):
    """What the full model looks like at places on it: colour, normal, hollows-roughness-metal, and how solid (to the eye, to the light)."""
    t = whole["t"][which]
    near = weights(whole["p"][t], where)
    uv, n = whole["uv"][which], unit((whole["n"][which] * near).sum(1))
    at, mat = (uv * near).sum(1), whole["mat"][which]
    u, v = _slopes(whole["p"][t], uv)
    out = [np.zeros((len(which), k)) for k in (3, 3, 3, 1, 1)]
    for k in np.unique(mat):
        mine = mat == k
        c, bumps, o, solid, thick = clothes[k]
        b = sample(bumps, at[mine]) * 2 - 1
        mask = sample(solid, at[mine])
        up = n[mine]
        for box, value in zip(out, (sample(c, at[mine]), unit(up * b[:, 2:] + unit(u[mine] - up * (up * u[mine]).sum(1, keepdims=True)) * b[:, :1]
                                                               + unit(v[mine] - up * (up * v[mine]).sum(1, keepdims=True)) * b[:, 1:2]), sample(o, at[mine]), mask * thick, mask)):
            box[mine] = value
    return out


def _slopes(corner, uv):
    """The way across each triangle in which the picture runs to the right, and the way in which it runs up."""
    a, b, e, f = corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0], uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    d = e[:, :1] * f[:, 1:] - e[:, 1:] * f[:, :1]
    d = np.where(np.abs(d) < 1e-14, 1e-14, d)
    return (a * f[:, 1:] - b * e[:, 1:]) / d, (a * f[:, :1] - b * e[:, :1]) / d


def painted(low, whole, tree, clothes, cell, reach, lift=0.):
    """The cell's three pictures, and the part of the skin that found nothing to copy. lift: how far above the skin the looking starts."""
    from scipy.ndimage import distance_transform_edt
    size = cell * FINE
    who, near = covered(low["uv"], size)
    hit = who >= 0
    k, f = who[hit], near[hit][..., None]
    spot, up = (low["p"][low["t"][k]] * f).sum(1), unit((low["n"][k] * f).sum(1))
    which, where = below(tree, spot + up * lift, up, reach)
    found = which >= 0
    hit[hit], k, f, up, which, where = found, k[found], f[found], up[found], which[found], where[found]
    c, n, o = through(whole, tree, clothes, which, where, -up)
    c = c * np.clip(1.15 - 6 * np.linalg.norm(where - (low["p"][low["t"][k]] * f).sum(1), axis=1), .12, 1)[:, None]
    u, v = ((a[k] * f).sum(1) for a in grain(low["p"], low["t"], low["n"], low["uv"]))
    n = np.stack([(n * a).sum(1) for a in (u, v, up)], -1)
    to = distance_transform_edt(~hit, return_distances=False, return_indices=True)
    out = []
    for dots in (c, unit(n), o):
        a = np.zeros((size, size, 3), np.float32)
        a[hit] = dots
        out.append(a[to[0], to[1]].reshape(cell, FINE, cell, FINE, 3).mean((1, 3)))
    return (eye(out[0]), unit(out[1]) * .5 + .5, out[2]), 1 - found.mean()


def through(whole, tree, clothes, which, where, ways):
    """What shows at each spot. Through grilles and glass we look on at what is behind, which gets less light."""
    c, n, o, solid, feel = looks(whole, clothes, which, where)
    left, rest = 1 - solid, 1 - feel
    c, n, o = c * solid, n * feel, o * feel
    for _ in range(4):
        go = np.flatnonzero(left[:, 0] > .02)
        which, where[go] = behind(tree, where[go], ways[go])
        go, which = go[which >= 0], which[which >= 0]
        if not len(go):
            break
        c2, n2, o2, solid, feel = looks(whole, clothes, which, where[go])
        c[go] += c2 * solid * left[go] * .6
        n[go], o[go] = n[go] - ways[go] * feel * rest[go] * .5 + n2 * feel * rest[go] * .5, o[go] + o2 * feel * rest[go]
        left[go], rest[go] = left[go] * (1 - solid), rest[go] * (1 - feel)
    return c, unit(n - ways * 1e-3), o + rest * (.3, .8, 0)


# the whole job ------------------------------------------------------------------------------------------------

def outline(tree, p, t, across=40):
    """How much of its outline, seen from six sides, a thinned form shares with the full one. Much below 1, something is torn or filled in."""
    mine, mid, reach = _tree(p, t), (p.min(0) + p.max(0)) / 2, float(np.linalg.norm(np.ptp(p, 0))) / 2
    both, either, steps = 0, 0, ((np.arange(across) + .5) / across * 2 - 1) * reach
    for way in unit([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.6, .6, .5), (-.6, .6, .5), (.3, -.8, .4)]):
        side = unit(np.cross(way, (0, 0, 1.) if way[2] < .9 else (1., 0, 0)))
        up, down = np.cross(side, way), (-way).tolist()
        for start in (mid + way * reach + side * steps[:, None, None] + up * steps[None, :, None]).reshape(-1, 3).tolist():
            a, b = tree.ray_cast(start, down)[2] is not None, mine.ray_cast(start, down)[2] is not None
            both, either = both + (a and b), either + (a or b)
    return both / max(either, 1)


def form(whole, clothes, count, cell, crumbs, fresh=False, wrap=None, least=1, hung=False):
    """A mesh brought down to about count triangles with its looks in one picture, cell dots wide. What comes back: (p, n, uv, t), the three
    pictures, and how it went. whole is the full mesh, clothes its materials, crumbs the smallest piece that counts, in metres.
    The model's own seams are kept unless fresh, which cuts new ones. wrap: "each" or "all" to wrap the pieces tight instead of thinning them.
    least, hung: see outside and worth."""
    long = float(np.linalg.norm(np.ptp(whole["p"], 0)))
    tree, reach = _tree(whole["p"], whole["t"]), max(.01, long * {None: .05, "each": .3, "all": 1.}[wrap])  # into the bottom of an open drum
    shell = outside(wrapped(whole, crumbs, wrap == "each") if wrap else swept(whole, crumbs), least)
    p, t, uv, mat = thinned(*(shell[k] for k in ("p", "t", "uv", "mat")), count)
    if fresh or wrap:
        uv, mat = cut_anew(p, t), mat * 0
    new, sharp = laid_out(p, t, uv, mat, cell, worth(p, t, hung))
    low = dict(p=p, t=t, n=shaded(p, t, whole, tree, reach), uv=new)
    # a skin round the whole thing has nothing above it: there we copy what the eye meets first, or the staves would show instead of the hoops
    pictures, lost = painted(low, whole, tree, clothes, cell, reach, long * .03 if wrap == "all" else 0.)
    return listed(low), pictures, f"{len(t)} triangles, {sharp:.0f} dots to a metre, {outline(tree, p, t):.0%} of its outline" + (f", {lost:.0%} blank" if lost > .01 else "")


def listed(mesh):
    """Each corner's place, normal and uv once, and the triangles between them: p, n, uv, t."""
    every = np.concatenate([mesh["p"][mesh["t"]], mesh["n"], mesh["uv"]], -1).reshape(-1, 8)
    _, first, back = np.unique(np.round(every, 4), axis=0, return_index=True, return_inverse=True)
    one = every[first].astype(np.float32)
    return one[:, :3], one[:, 3:6], one[:, 6:], back.reshape(-1, 3).astype(np.int32)

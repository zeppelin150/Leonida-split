"""Finds dirt and damage that hangs in the air. Chips and streaks lie a hair in front of a wall; one that runs on across a door or past a corner has nothing
behind it there, and a player who walks by sees it float."""
import numpy as np

from .flicker import net_of, picture_at, seen

THIN = ("chips", "spall", "spallbrick", "spallraw", "rustspots", "atlas_grime")
GAP, EACH, MOST = .05, .01, 60          # metres to the wall that pass as lying on it; square metres one look stands for; looks at a large face
FEW = .08                               # square metres that nobody minds


def afloat(parts):
    """Every such place, largest first: square metres, stuff, a point in it. parts are as shop.glb loads them."""
    solid, thin = [q for q in parts if _bears(q[0])], [q for q in parts if q[0]["name"] in THIN]
    net = net_of(solid or parts)
    return sorted((place for spec, *shape in thin for place in _places(net, spec, shape)), key=lambda v: -v[0])


def _places(net, spec, shape):
    """Where one thin layer floats, spots that lie together as one place."""
    places, (at, ways, size) = {}, _spots(spec, *shape)
    loose = net.rays.first(at + ways * .004, -ways[:, None], GAP + .004)[1][:, 0] < 0
    for q, way, s in zip(at[loose], ways[loose], size[loose]):
        if seen(net, q, way):
            places.setdefault((*np.round(way, 1), round(float(q @ way), 1), *np.round(q / 1.5)), []).append((s, tuple(q.tolist())))
    return [(sum(s for s, _ in spots), spec["name"], spots[len(spots) // 2][1]) for spots in places.values()]


def _bears(spec):
    """Whether dirt may lie on it: not on glass, nor on other dirt."""
    return spec["name"] == "water" or spec.get("alphaMode", "OPAQUE") != "BLEND" and spec["name"] not in THIN


def says(found, most=3):
    """The same in words: nothing if it is hardly worth it."""
    total = sum(f[0] for f in found)
    spots = [f"{area:.2f} m2 {what} near ({at[0]:.2f}, {at[1]:.2f}, {at[2]:.2f})" for area, what, at in found[:most]]
    return [f"{total:.2f} m2 of dirt and damage hang in the air, across an opening or past an edge (give wear.* its holes=): " + "; ".join(spots)] if total > FEW else []


def _spots(spec, p, _, uv, c, t):
    """Places spread over the faces of a thin layer where something of it can be seen, with the way they face and the square metres they stand for."""
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]).astype(float)
    area = np.linalg.norm(n, axis=1) / 2
    many = np.clip((area / EACH).astype(int) + 1, 1, MOST)
    of = np.repeat(np.arange(len(t)), many)
    w = np.random.default_rng(2).dirichlet((1, 1, 1), len(of))[:, :, None]
    at, where, fade = ((w * np.asarray(v, float)[t[of]]).sum(1) for v in (p, uv, c))
    shows = picture_at(spec["pic"], where)[:, 3] * fade[:, 3] > (.5 if spec.get("alphaMode") == "MASK" else .25)
    way = n[of] / np.maximum(np.linalg.norm(n[of], axis=1, keepdims=True), 1e-12)
    keep = shows & (at[:, 2] > np.where(way[:, 2] > .9, .15, .03))          # on the ground lies the island's own, and below it nobody looks
    return at[keep], way[keep], (area / many)[of][keep]


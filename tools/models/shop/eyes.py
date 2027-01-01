"""Looks for holes the way a player would: looks at a model from all round, and from wherever one can stand inside it, and notes where a look
meets the back of a one-sided face. Games don't draw those, one looks right through them; in quick pictures they are magenta."""
from collections import namedtuple

import numpy as np

from .rays import Rays
from .stuffs import look

EYE, WIDE, HIGH = 1.7, 150, 60                                 # height of an eye, looks across and up and down from each place
FEW = .04                                                      # square metres of hairlines that nobody minds
THIN = .02                                                     # a back is no hole if another face that looks at the eye lies so close behind it
Scene = namedtuple("Scene", "rays faces both low high ground")          # what to look at, which way its triangles face, which of them have two sides


def holes(parts, least=3, **how):
    """Backs seen by several looks on one and the same plane, worst first: square metres, stuff, middle, and from where. Single ones are only
    looks that slipped through between two faces. parts are as shop.glb loads them."""
    flat, worst = {}, {}
    for at, n, name, area, eye in _backs(parts, **how):
        flat.setdefault((name, *np.round(n, 1), round(float(np.dot(at, n)), 1), eye), []).append((at, area))
    for (name, *plane, eye), seen in flat.items():
        area = sum(a for _, a in seen)
        if len(seen) >= least and area > worst.get((name, *plane), (0,))[0]:
            spots = np.array([at for at, _ in seen])
            worst[(name, *plane)] = area, name, spots[np.linalg.norm(spots - spots.mean(0), axis=1).argmin()], eye
    return sorted(worst.values(), key=lambda w: -w[0])


def says(found, most=3):
    """The same in words: nothing if they are only hairlines."""
    total = sum(f[0] for f in found)
    spots = [f"{area:.2f} m2 {what} near ({at[0]:.1f}, {at[1]:.1f}, {at[2]:.1f}) seen from ({eye[0]:.1f}, {eye[1]:.1f}, {eye[2]:.1f})" for area, what, at, eye in found[:most]]
    return [f"{total:.2f} m2 of holes, backs of faces that a game doesn't draw: " + "; ".join(spots)] if total > FEW else []


def backs(m):
    """What says() has to say about a model that isn't saved yet. Of a part that belongs on a wall the back is open, and counts here too."""
    return says(holes([(dict(name=k, alphaMode=look(k)["alpha"] or "OPAQUE", doubleSided=look(k)["two"]), *pile.whole()) for k, pile in m.piles.items()]))


# looking ---------------------------------------------------------------------------------------------------------

def _outside(low, high):
    """Places to look from: a street's width away on all sides, close to the front and the back, and above the corners."""
    mid, half = (low + high) / 2, (high - low) / 2
    off, out = max(2.5, half.max() * .6), []
    for k in range(8):
        a = np.pi / 4 * k + .2
        spot = mid[:2] + np.array([np.sin(a), np.cos(a)]) * (half[:2] + off)
        out += [(*spot, EYE)] + [(*spot, high[2] + 3)] * (k % 2)
    return out + [(mid[0] + half[0] * .3, high[1] + 1.5, EYE), (mid[0] - half[0] * .4, low[1] - 1.5, EYE)]


def within(scene, count=7, most=18):
    """Places inside the outline where one can stand: on porches and galleries, under arcades, in courtyards and walled gardens, on flat roofs."""
    low, high = scene.low, scene.high
    spots = (low[:2] + (high - low)[:2] * (np.indices((count, count)).reshape(2, -1).T + 1) / (count + 1)).tolist()
    out = [(x, y, z + EYE - .1) for x, y in spots for z in _floors(scene, x, y, high[2] + 1)]
    out = [eye for eye in out if _free(scene, eye)]
    return [out[k] for k in np.unique(np.linspace(0, len(out) - 1, most).round().astype(int))] if out else []


def _floors(scene, x, y, z, most=12):
    """How high the level places lie that one passes on the way down from z, down to the ground."""
    out = []
    for _ in range(most):
        far, k = scene.rays.one((x, y, z), (0, 0, -1))
        if k < 0 or z - far < .05:
            return out + [0.]
        out += [z - far] * int(scene.faces[k, 2] > .9)
        z = z - far - .05
    return out


def _free(scene, eye):
    """Whether an eye is in the open: nothing nearer than a foot, and no back of a wall, which it would see from inside a closed body."""
    ways = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (.0995, 0, .995), (0, .0995, -.995)])
    (far,), (k,) = scene.rays.first([eye], ways[None])
    backs = (k >= 0) & ~scene.both[k] & ((scene.faces[k] * ways).sum(1) > 0)
    return not (far < .3).any() and not backs.any()


def span(eye, low, high):
    """The fan that takes in the whole model from an eye: the way to its middle, how far to either side of that, and how far down and up."""
    corners = np.array([[(low, high)[k >> a & 1][a] for a in range(3)] for k in range(8)]) - eye
    mid = np.arctan2(*(corners.mean(0)[:2]))
    turn = (np.arctan2(corners[:, 0], corners[:, 1]) - mid + np.pi) % (2 * np.pi) - np.pi
    lift = np.arctan2(corners[:, 2], np.hypot(corners[:, 0], corners[:, 1]))
    if (eye[:2] > low[:2]).all() and (eye[:2] < high[:2]).all():
        return mid, -np.pi, np.pi, -1., 1.35
    return mid, max(turn.min(), -1.5), min(turn.max(), 1.5), max(lift.min(), -1.3), min(lift.max() + .1, 1.3)


def _looks(eye, low, high):
    """Ways to look from an eye over the whole model, and how much of a ball round the eye each one stands for."""
    mid, left, right, down, up = span(eye, low, high)
    fine = np.clip((high - low).max() / 15, 1, 2.5)
    a, b = mid + np.linspace(left, right, int(WIDE * fine)), np.linspace(down, up, int(HIGH * fine))
    wide, tall = a[1] - a[0], b[1] - b[0]
    a, b = (v.ravel() for v in np.meshgrid(a, b))
    a, b = (v + np.random.default_rng(3 + k).uniform(-.5, .5, len(v)) * s for k, (v, s) in enumerate(((a, wide), (b, tall))))          # or a whole row slips through one crack
    return ways(a, b), np.cos(b) * wide * tall


def ways(a, b):
    """Looks of length 1 that turn by a from +y towards +x and rise by b, both in radians."""
    return np.stack([np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), np.sin(b)], -1)


def _of(parts, mode):
    return [q for q in parts if q[0].get("alphaMode", "OPAQUE") == mode]


def _rays(parts):
    """One thing to cast at, and which part each of its triangles came from."""
    first, t = np.cumsum([0] + [len(q[1]) for q in parts]), [np.asarray(q[5]).reshape(-1, 3) for q in parts]
    return Rays(np.concatenate([q[1] for q in parts]), np.concatenate([f + k for f, k in zip(t, first)])), np.repeat(np.arange(len(parts)), [len(f) for f in t])


def scene(parts, ground=0.):
    """What there is to look at, the part each of its triangles came from, and the cut-out pictures that lie on them; None if nothing is solid."""
    solid, cut = _of(parts, "OPAQUE"), _of(parts, "MASK")
    if not solid:
        return None
    rays, who = _rays(solid)
    names = np.array([q[0]["name"] for q in solid], object)[who]
    return Scene(rays, rays.faces(), np.array([bool(q[0].get("doubleSided")) for q in solid])[who], rays.p.min(0), rays.p.max(0), ground), names, _rays(cut)[0] if cut else None


def _backs(parts, places=None, ground=0.):
    """Every look that meets a back: where, which way the face looks, its stuff, how many square metres it stands for and from where it was seen."""
    what, found = scene(parts, ground), []
    if what is None:
        return found
    seen, names, lying = what
    for eye in places or _outside(seen.low, seen.high) + within(seen):
        at, k, area = _from(seen, np.array(eye, float))
        keep = bare(lying, at, eye) if lying and len(at) else slice(None)
        found += [(a, seen.faces[j], names[j], s, eye) for a, j, s in zip(at[keep], k[keep], area[keep].tolist())]
    return found


def _from(scene, eye):
    """The backs seen from one eye: where, the triangles, and how many square metres each look stands for."""
    looks, size = _looks(eye, scene.low, scene.high)
    at, k, far = meets_backs(scene, eye, looks)
    return at, k, (size[far > 0] * far[far > 0] ** 2)


def meets_backs(scene, eye, looks, most=1e30):
    """The looks that meet the back of a face above the ground: where, which triangle, and for all looks how far it was, 0 if it met none."""
    (far,), (k,) = scene.rays.first([eye], looks[None], most)
    at = eye + looks * np.where(k < 0, 0, far)[:, None]
    backs = np.flatnonzero((k >= 0) & ~scene.both[k] & (at[:, 2] > scene.ground + .02) & ((scene.faces[k] * looks).sum(1) > .02))
    backs = backs[~_closed(scene, at[backs], looks[backs])]
    met = np.zeros(len(looks))
    met[backs] = far[backs]
    return at[backs], k[backs], met


def _closed(scene, at, looks):
    """Whether a face that looks at the eye lies so close behind a back that nobody sees the difference, such as the other side of a leaf drawn twice."""
    hit = scene.rays.through(at - looks * .001, looks, THIN, 6)
    return ((hit >= 0) & (scene.both[hit] | ((scene.faces[hit] * looks[:, None]).sum(-1) < -.02))).any(1)


def bare(cut, at, eye):
    """Which backs have no cut-out picture lying on them, as a solar panel has on its box."""
    way = at - eye
    way = way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)
    return cut.first(at - way * .25, way[:, None], .25)[1][:, 0] < 0

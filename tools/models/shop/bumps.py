"""What stops somebody who walks about a model: the few of its triangles that one can bump into or stand on, for the walkthrough's collision.

A house has tens of thousands of triangles, and a wall of boards or slats only small ones. So somebody is sent for a walk: wherever there is room to
stand, looks go out all round between knee and shoulder and down to the floor. Of all they meet within a hand's width of one another the largest triangle
is kept. What is left of the allowance goes to the largest of the rest, for whoever climbs on the roof."""
import numpy as np

from .rays import Rays
from .stuffs import look

SOFT = {"leaves", "atlas_leaves", "atlas_cloths", "canvas", "stripes", "water"}          # you can walk through these, and through overlays
HARD = {"mesh", "glass", "gabion", "grating", "atlas_wire"}                              # but not through these, though you can see through them
MOST, AMPLE = 80000, 5000                                                                # triangles to bump into, at most, and how many are always given
NEAR, ROOM, STEEP = 2.2, 1.2, .5                                # how far a look goes, what somebody needs over a floor, how level a floor is at least
WAYS, LEVELS = 16, ((.2, .6), (.6, 1.05), (1.05, 1.6))          # looks from one place all round, and between which heights they start
STEP, PLACES = .45, 40000                                       # how far apart one stands, and in how many places at most over the whole outline
HAND = .22                                                      # of several triangles that lie within so much of each other one is enough


def solid(parts):
    """For each part (stuff, points, triangles) those of its triangles that stop somebody."""
    out = [t[:0] for _, _, t in parts]
    kept = [k for k, (name, _, t) in enumerate(parts) if len(t) and _stops(name)]
    if kept:
        names, points, corners = zip(*(parts[k] for k in kept))
        for k, chosen in zip(kept, _chosen(names, points, corners)):
            out[k] = parts[k][2][chosen]
    return out


def _chosen(names, points, corners):
    """The same as yes or no for every triangle of these parts."""
    long, first = [len(t) for t in corners], np.cumsum([0] + [len(p) for p in points])
    rays = Rays(np.concatenate(points), np.concatenate([t + k for t, k in zip(corners, first)]))
    return np.split(_worth(rays, np.repeat([look(n)["two"] for n in names], long)), np.cumsum(long)[:-1])


def _stops(name):
    return name in HARD or not (look(name)["alpha"] or name in SOFT)


def _areas(rays):
    a, b, c = (rays.p[rays.t[:, k]] for k in range(3))
    return np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2


def _worth(rays, both):
    """Which triangles to keep: what stood in the way first, then the largest of the rest."""
    areas = _areas(rays)
    met = np.zeros(len(areas), bool)
    for at, who in _met(rays, both):
        met[_largest(at, who, areas)] = True
    return np.isin(np.arange(len(met)), np.lexsort((-areas, ~met))[:np.clip(met.sum(), AMPLE, MOST)]) & (areas > 1e-7)


def _largest(at, who, areas):
    """One triangle for every hand's width of what was met: the largest."""
    _, cell = np.unique(np.round(at / HAND).astype(np.int64), axis=0, return_inverse=True)
    order = np.lexsort((areas[who], cell.ravel()))
    last = np.append(np.diff(cell.ravel()[order]) > 0, True)[:len(who)]
    return np.unique(who[order][last])


def _met(rays, both):
    """Where looks met something, as places and numbers of triangles: first floors, then walls, each side of them by itself. The back of a one-sided
    face doesn't count: whoever sees that is inside a wall."""
    faces, rng = rays.faces(), np.random.default_rng(11)
    at, floors, under = _floors(rays, rng)
    yield floors, under
    for low, high in LEVELS:
        turns = rng.uniform(0, 2 * np.pi, (len(at), 1)) + np.arange(WAYS) * 2 * np.pi / WAYS
        ways = np.stack([np.sin(turns), np.cos(turns), 0 * turns], -1)
        eyes = at + np.stack([0 * at[:, 0], 0 * at[:, 0], rng.uniform(low, high, len(at))], 1)
        far, who = rays.first(eyes, ways, NEAR)
        seen = (who >= 0) & (both[who] | ((faces[who] * ways).sum(-1) < 0))
        spots = (eyes[:, None] + ways * np.where(seen, far, 0)[..., None])[seen]
        yield np.column_stack([spots - .5 * HAND * ways[seen], np.round(ways[seen][:, :2]) * HAND]), who[seen]


def _floors(rays, rng):
    """Wherever somebody can stand, in the model and a step outside it; where there is a floor under them, and the triangles it has there."""
    low, high = rays.p.min(0) - .7, rays.p.max(0) + .7
    step = max(STEP, float(np.sqrt((high[0] - low[0]) * (high[1] - low[1]) / PLACES)))
    x, y = (np.arange(low[k] + step / 2, high[k], step) for k in (0, 1))
    spots = np.stack(np.meshgrid(x, y), -1).reshape(-1, 2)
    at = spots + rng.uniform(-.3, .3, spots.shape) * step
    stood, _, _ = _down(rays, at, high[2])
    fine = (spots[:, None] + (np.indices((2, 2)).reshape(2, -1).T - .5) * step / 2).reshape(-1, 2)
    _, floors, under = _down(rays, fine, high[2])
    afloat = [np.column_stack([at, np.full(len(at), z)]) for z in np.arange(-1.5, low[2], min(-1.5, low[2] / 5))]          # swimmers, where something goes down into the water
    return np.concatenate([stood, *afloat]), floors, under


def _down(rays, spots, top, most=14):
    """The same for these columns, from floor to floor down to the ground at 0."""
    faces, stood, floors, under = rays.faces()[:, 2], [], [], []
    at, over = np.column_stack([spots, np.full(len(spots), top)]), np.full(len(spots), 1e9)          # over: what is free above the next thing down
    for _ in range(most):
        far, who = (v[:, 0] for v in rays.first(at, np.tile([[[0., 0., -1.]]], (len(at), 1, 1))))
        down = np.column_stack([at[:, :2], np.where(who < 0, 0., at[:, 2] - np.where(who < 0, 0., far))])
        room = over + at[:, 2] - down[:, 2] > ROOM
        floor = (who >= 0) & (faces[who] > STEEP) & room
        stood.append(down[room & (floor | (who < 0))])
        floors.append(down[floor])
        under.append(who[floor])
        on = (who >= 0) & (down[:, 2] > .05)
        at, over = down[on] - (0, 0, .02), np.full(on.sum(), .02)
        if not len(at):
            break
    return np.concatenate(stood), np.concatenate(floors), np.concatenate(under)

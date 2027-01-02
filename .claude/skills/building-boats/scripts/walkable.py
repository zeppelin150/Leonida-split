"""walkable.py FILE.glb X,Y,Z X,Y,Z [solid]: can a body .7 m wide and 1.8 m high walk from the first spot to the second over the model's own triangles?

The body is a capsule, round at its foot like the one in the walkthrough. Spots lie on a net of 6 cm. At each the floors are felt for from above, under the middle and on seven rings
round it, and the round foot comes to rest on the highest of them, which is how it gets up stairs. It can stand there if nothing comes into the capsule and nothing touches its crown.
From a spot one goes to its eight neighbours if the floor under the middle is at most .25 m higher or lower there. Prints yes or no, how far it is, and where it got stuck.
With the word solid at the end only those triangles count that the walkthrough takes for its collision."""
import collections
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "tools" / "models"))
from shop import glb, people  # noqa: E402
from shop.people import joined  # noqa: E402
from shop.rays import Rays  # noqa: E402

NET, WIDE, TALL, STEP = .06, .35, 1.8, .25
SOFT = {"leaves", "atlas_leaves", "atlas_cloths", "canvas", "stripes", "water", "atlas_grime", "atlas_tide"}
TURNS = np.arange(16) * np.pi / 8
AROUND = np.stack([np.cos(TURNS), np.sin(TURNS), 0 * TURNS], 1)
HIGHS = np.linspace(STEP + .02, TALL - .1, 10)
REACH = np.where(HIGHS < WIDE, np.sqrt(np.maximum(WIDE ** 2 - (WIDE - HIGHS) ** 2, 0)), WIDE) - .005          # how wide the capsule is at those heights
FOOT = np.array([(0, 0), (.05, 0), (-.05, 0), (0, .05), (0, -.05)] + [(r * np.cos(a), r * np.sin(a)) for r in (.1, .14, .18, .22, .26, .3, .34) for a in TURNS[::2]])          # where the foot feels for floors
LIFT = WIDE - np.sqrt(WIDE ** 2 - (FOOT ** 2).sum(1))          # how far over its lowest point the round foot is there


class Ground:
    def __init__(self, path, solid=False):
        doc, parts = glb.load(pathlib.Path(path))
        if solid:
            self.rays, self.known = people.solid(pathlib.Path(path), doc, parts), {}
            return
        hard = [(q[1], q[5]) for q in parts if q[0]["name"] not in SOFT - {"canvas"} and q[0].get("alphaMode") != "MASK" or q[0]["name"] in ("mesh", "grating")]
        self.rays, self.known = Rays(*joined(hard)), {}

    def floor(self, x, y, z):
        """How high the floor lies at x, y for somebody who comes from z, and where the round foot rests; None if there is no floor within a step."""
        from_ = z + STEP + LIFT + .005
        at = np.column_stack([FOOT + (x, y), from_])
        hit = from_ - self.rays.first(at, np.tile([[[0, 0, -1.]]], (len(at), 1, 1)), 2 * STEP + WIDE)[0][:, 0]
        mid = hit[:5].max()
        if not np.isfinite(mid) or abs(mid - z) > STEP + .005:
            return None
        return mid, max(mid, (hit - LIFT).max())

    def free(self, x, y, z):
        """None if the capsule fits with its foot at z, or where it bumps into something."""
        key = (round(x / NET), round(y / NET), round(z / .02))
        if key not in self.known:
            far, _ = self.rays.first(np.array([(x, y, z + h) for h in HIGHS]), np.tile(AROUND, (len(HIGHS), 1, 1)), WIDE)
            up, _ = self.rays.one((x, y, z + STEP), (0, 0, 1.), TALL - STEP)
            over = (REACH[:, None] - far)
            k = np.unravel_index(np.argmax(over), far.shape)
            self.known[key] = tuple(np.array((x, y, z + HIGHS[k[0]])) + AROUND[k[1]] * far[k]) if over.max() > 0 else (x, y, z + STEP + up) if np.isfinite(up) else None
        return self.known[key]


def key(x, y, z):
    return round(x / NET), round(y / NET), round(z / .1)


def _next(ground, here, seen, stops):
    """The spots one step from here where the body fits, as (x, y, floor). What it bumps into goes into stops."""
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        x, y = here[0] + i * NET, here[1] + j * NET
        found = ground.floor(x, y, here[2])
        if found is None or key(x, y, found[0]) in seen:
            continue
        bump = ground.free(x, y, found[1])
        if bump:
            stops.append(("bumps into something", bump, (x, y, found[0])))
        else:
            yield x, y, found[0]


def _back(before, places, k):
    way = []
    while k is not None:
        way.append(places[k])
        k = before[k]
    return way[::-1]


def _landed(ground, a, stops):
    """The first spot on its floor, or None and the reason in stops."""
    first = ground.floor(*a)
    bump = first and ground.free(a[0], a[1], first[1])
    if first is None or bump:
        return stops.append(("no room at the first spot", bump) if bump else ("no floor under the first spot", a))
    return a[0], a[1], first[0]


def walk(path, a, b, solid=False):
    """Breadth first from a to b. Gives the way there or None, all that was reached, and what stood in the way."""
    ground, goal, stops = Ground(path, solid), np.array(b), []
    start = _landed(ground, a, stops)
    if start is None:
        return None, [], stops
    before, places, queue = {key(*start): None}, {key(*start): start}, collections.deque([start])
    while queue:
        here = queue.popleft()
        if np.hypot(*(goal[:2] - here[:2])) < NET * 1.1 and abs(goal[2] - here[2]) < .3:
            return _back(before, places, key(*here)), list(places.values()), stops
        for spot in _next(ground, here, before, stops):
            if key(*spot) not in before:
                before[key(*spot)], places[key(*spot)] = key(*here), spot
                queue.append(spot)
    return None, list(places.values()), stops


if __name__ == "__main__":
    began = time.time()
    a, b = (tuple(float(v) for v in t.split(",")) for t in sys.argv[2:4])
    way, seen, stops = walk(sys.argv[1], a, b, "solid" in sys.argv[4:])
    said = f"{sys.argv[2]} to {sys.argv[3]}"
    if way:
        q = np.array(way)
        print(f"yes  {said}: {np.linalg.norm(np.diff(q, axis=0), axis=1).sum():.1f} m, from {q[:, 2].min():.2f} up to {q[:, 2].max():.2f}, {time.time() - began:.0f} s")
    else:
        near = min(seen or [a], key=lambda p: np.linalg.norm(np.subtract(p, b)))
        last = sorted((s for s in stops if len(s) > 2), key=lambda s: np.linalg.norm(np.subtract(s[2], b)))[:3]
        print(f"no   {said}: got as near as ({near[0]:.2f}, {near[1]:.2f}, {near[2]:.2f}); " + "; ".join(f"at ({s[2][0]:.2f}, {s[2][1]:.2f}, {s[2][2]:.2f}) {s[0]} at ({s[1][0]:.2f}, {s[1][1]:.2f}, {s[1][2]:.2f})" for s in last) + "".join(f"; {s[0]} {s[1]}" for s in stops if len(s) == 2))
    sys.exit(not way)

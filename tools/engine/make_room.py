#!/usr/bin/env python3
"""Makes room for the people of both islands, and for what stands about there, among the finished models.

    python tools/engine/make_room.py          # needs Blender's Python (bpy), numpy and scipy, and build/terrain as populate.py leaves it

The people were placed among stand-ins. A finished model has more steps, posts, benches and plants than its stand-in, so here and there somebody would stand in a
planter or walk through a post. This moves whoever stands in something to the nearest free spot and bends paths round what is in their way, those of the story
events too. Plants, bins and parked cars that stand in a model are moved as well (room_things.py). It writes the islands' lists anew to godot/newer, where the
walkthrough looks first; they go out with update.pck. Run it again when models or islands have changed.
"""
import fnmatch
import json
import pathlib
import sys

import numpy as np

TOOLS = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TOOLS / "models"), str(TOOLS / "terrain"), str(TOOLS / "engine")]

from scipy.sparse import csr_matrix  # noqa: E402
from scipy.sparse.csgraph import dijkstra  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

import crews  # noqa: E402
import looks  # noqa: E402
import press_ground  # noqa: E402
import room_things  # noqa: E402
from shop import glb, people  # noqa: E402
from shop.order import base  # noqa: E402
from shop.places import MODELS, STANDINS  # noqa: E402

FOLDERS = {"cayo_hueso_3": "island", "islas_del_sol": "sol"}
BOATS = {"shrimp_boat": ["cayo_shrimp_boat_01"], "lobster_boat": ["cayo_lobster_boat_01"], "dive_boat": ["cayo_dive_boat_01"],
         "party_boat": ["cayo_pontoon_party_01", "cayo_pontoon_party_02"], "yacht": ["cayo_yacht_01", "cayo_yacht_02"],
         "mega_yacht": ["cayo_mega_yacht_01"]}          # the boats with somebody on deck, and which of ours they are by their numbers (see shop_swaps.gd)
CLOSE, OFF, FREE = .17, .28, .32           # a body is in a wall when it is this near, in the floor when it is this deep; a new spot has this much room round it
RINGS = (.35, .5, .7, .95, 1.25, 1.6, 2., 2.5)
CELL, AROUND, BEFORE = .3, 4., 3          # a way round something is looked for on a grid of this width, this far to all sides, from this many half metres before it
SUNK, LOOSE = .06, .12                     # so deep in the ground, or so far off a seat, somebody may be without anyone noticing
CAR = (2.6, 1.15)                          # half a parked car, with an arm's width round it
EVENTS = ("parties/*/ways/*", "block/neighbors/*/path", "raid_secreto/guards/*/path", "raid_secreto/boss", "raid_secreto/runner")          # who walks in the story
SOLID = ("lamp", "bin", "post", "sign", "bench", "table", "hydrant", "box", "meter", "planter", "bollard", "barrier", "rack", "crate", "stand")


class Town:
    """Everything on one island that one can't walk through."""

    def __init__(self, k, placed):
        self.k, self.placed, self.rays, self.old, self.all = k, placed, {}, {}, {}
        self.paved = press_ground.Paved(press_ground.paving(json.loads((people.LAND / f"{people.ISLES[k]}_roads.json").read_text()), placed))
        self.things = [o for o in placed["objects"] if (STANDINS / f"{o['model'].lower()}.npz").exists()]
        self.looks = looks.deal(self.things, MODELS)
        self.middles = cKDTree([o["pos"][:2] for o in self.things])
        self.reach = max(np.hypot(*self.of(o)[1][:2]) for o in self.things)
        self.cars = cKDTree([v["pos"][:2] for v in placed["vehicles"]])
        self.props = cKDTree([p[2:4] for p in placed["props"] if any(w in p[0] for w in SOLID)])

    def of(self, thing):
        """A model's rays, and how far it reaches from its middle."""
        name = thing["model"].lower()
        if name not in self.rays:
            file = MODELS / f"{name}.glb"
            rays = people.solid(file, *glb.load(file)) if file.exists() else self.standin(name)
            self.rays[name] = rays, np.abs(rays.p).max(0) + .5
        return self.rays[name]

    def standin(self, name):
        """The rays of the block that stood there before."""
        if name not in self.old:
            with np.load(STANDINS / f"{base(name)}.npz") as z:
                self.old[name] = people.Rays(z["p"].astype(float), z["t"].astype(np.int64))
        return self.old[name]

    def seen(self, name):
        """The rays of all one sees of a model: a cushion or a hammock isn't there for those who walk, but somebody lies on it."""
        if name not in self.all:
            file = MODELS / f"{name}.glb"
            self.all[name] = people.Rays(*people.joined([(q[1], q[5]) for q in glb.load(file)[1]])) if file.exists() else self.standin(name)
        return self.all[name]

    def around(self, spots, room, by=None, turned=False):
        """For every model with some of the spots within room of it: its rays (by, if given, finds others for its name), which spots, and where they are in its
        own frame. turned adds its heading."""
        tree = cKDTree(spots[:, :2])
        for n in np.unique(np.concatenate([np.array(x, int) for x in self.middles.query_ball_point(spots[:, :2], self.reach + room)])):
            thing = self.things[n]
            rays, half = self.of(thing)
            k = np.array(tree.query_ball_point(thing["pos"][:2], np.hypot(*half[:2]) + room), int)
            p = self.inward(thing, spots[k]) if len(k) else np.zeros((0, 3))
            inside = (np.abs(p) < half + (room, room, 0)).all(1)
            if inside.any():
                found = by(thing["model"].lower()) if by else rays, k[inside], p[inside]
                yield (*found, thing["heading"]) if turned else found

    def walks(self):
        """A search tree over the lines people walk on, a spot every half metre."""
        return cKDTree(np.concatenate([_cut(np.asarray(line, float))[2][:, :2] for line in self.placed["life"]["walk_lines"]]))

    def ground_at(self, spots):
        """How far the ground, or the paving that lies on it, is over each spot."""
        spots = np.asarray(spots, float)
        return np.fmax(people.ground_at(self.k, spots), [self.paved.over(*spot) for spot in spots])

    def feel(self, spots):
        """For each spot how near the nearest wall is, and how far the floor lies above it."""
        spots = np.asarray(spots, float)
        ground = self.ground_at(spots)
        wall, floor = np.full(len(spots), 9.), ground.copy()
        for rays, k, p in self.around(spots, 0.):
            wall[k] = np.minimum(wall[k], people.walls(rays, p))
            floor[k] = np.maximum(floor[k], people.floors(rays, p, ground[k]))
        return wall, floor

    @staticmethod
    def inward(thing, spots):
        """Places on the island in a model's own frame."""
        d, a = spots - thing["pos"], np.radians(thing["heading"])
        return np.stack([d[:, 0] * np.cos(a) - d[:, 1] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 1] * np.cos(a), d[:, 2]], 1)

    def parked(self, spots):
        """Whether a spot is taken by a parked car or by something that stands on the street."""
        out = np.array([len(x) > 0 for x in self.props.query_ball_point(spots[:, :2], .45)])
        for n, near in enumerate(self.cars.query_ball_point(spots[:, :2], 3.)):
            for v in (self.placed["vehicles"][c] for c in near):
                p = self.inward(v, spots[n:n + 1])[0]
                out[n] |= abs(p[0]) < CAR[1] and abs(p[1]) < CAR[0]
        return out


def stuck(wall, floor):
    """Who is in a wall, or up to the knees in something."""
    return (wall < CLOSE) | ((floor > OFF) & (floor < .9))


def spread(town, folk):
    """Moves those who stand in something. Gives back how many were in trouble and how many of them still are."""
    standing = [p for p in folk if p[0] == "stand"]
    at = np.array([p[2:5] for p in standing], float)
    wall, floor = town.feel(at)
    others, bad, left = cKDTree(at[:, :2]), np.flatnonzero(stuck(wall, floor)), 0
    for n in np.flatnonzero((floor > SUNK) & (floor <= OFF)):
        standing[n][4] = round(float(at[n, 2] + floor[n]), 2)
    for n in bad:
        spot = _free(town, at[n], others, n)
        if spot is None:
            left += 1
        else:
            standing[n][2:5] = [round(float(v), 2) for v in spot]
    return len(bad), left


def rest(town, folk):
    """Lifts or lowers those who sit or lie, where a model's seat or floor is at another height than its stand-in's was, and takes those out of the sand who
    lie in it. Gives back how many."""
    low = [p for p in folk if p[0] != "stand"]
    at = np.array([p[2:5] for p in low], float)
    ground = town.ground_at(at)
    was, now = ground.copy(), ground.copy()
    for by, floor in ((town.standin, was), (town.seen, now)):
        for rays, k, p in town.around(at, 0., by):
            floor[k] = np.maximum(floor[k], people.floors(rays, p, ground[k]))
    off = np.where(np.abs(now - was) > LOOSE, now - was, np.where(ground > SUNK, ground, 0))
    wrong = np.flatnonzero((off != 0) & (np.abs(off) < .9))
    for n in wrong:
        low[n][4] = round(float(at[n, 2] + off[n]), 2)
    return len(wrong)


def _free(town, at, others, me):
    """The nearest spot where somebody can stand without touching anything or anybody, or None."""
    tries = np.array([at + (r * np.sin(a), r * np.cos(a), 0) for r in RINGS for a in np.arange(16) * np.pi / 8])
    wall, floor = town.feel(tries)
    alone = np.array([set(near) <= {me} for near in others.query_ball_point(tries[:, :2], .55)])
    good = np.flatnonzero((wall > FREE) & (np.abs(floor) < .25) & alone & ~town.parked(tries))
    return tries[good[0]] + (0, 0, floor[good[0]]) if len(good) else None


def bend(town, path, light=False):
    """A path that goes round what is in its way, or None when it is free already. Also how many half metres of it were blocked and still are. Those who are light
    on their feet find the floor by themselves, so a path that runs a little over or under it is free."""
    path = np.asarray(path, float)
    far, at, line = _cut(path)
    if light:
        wall, floor = town.feel(line)
        line[:, 2] += np.where((wall > CLOSE) & (np.abs(floor) < 2 * OFF), floor, 0)
    bad = stuck(*town.feel(line))
    if far[-1] < 1. or not bad.any():
        return None, 0, 0
    left = 0
    for a, b in _runs(bad, int(3 / (at[1] - at[0]))):
        a, b = max(a - BEFORE, 0), min(b + BEFORE, len(line)) - 1
        way = _way_round(town, line[a:b + 1])
        way = _lifted(town, line[a:b + 1]) if way is None else way
        if way is None:
            left += int(bad[a:b + 1].sum())
        else:
            path, far = _with(path, far, at[a], at[b], way)
    return np.round(path, 2).tolist() if left < bad.sum() else None, int(bad.sum()), left


def _cut(path):
    """How far along a path its corners are, and spots on it half a metre apart: how far along, and where."""
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path[:, :2], axis=0), axis=1))]
    at = np.linspace(0, far[-1], max(3, int(far[-1] / .5) + 1))
    return far, at, np.stack([np.interp(at, far, path[:, c]) for c in range(3)], 1)


def _runs(bad, gap):
    """First and last of every blocked stretch; stretches closer together than a gap are one."""
    k = np.flatnonzero(bad)
    cuts = np.flatnonzero(np.diff(k) > gap)
    return list(zip(np.r_[k[0], k[cuts + 1]], np.r_[k[cuts], k[-1]] + 1))


def _with(path, far, a, b, way):
    """A path with the stretch from a to b replaced by another way, and how far along its corners are, still counted on the old one."""
    before, after = far < a, far > b
    return np.concatenate([path[before], way, path[after]]), np.concatenate([far[before], np.linspace(a, b, len(way)), far[after]])


def _way_round(town, line):
    """The shortest free way from the first to the last spot of a blocked stretch, found on a grid a foot wide. None if there is none."""
    low, high = line[:, :2].min(0) - AROUND, line[:, :2].max(0) + AROUND
    grid = np.stack(np.meshgrid(np.arange(low[0], high[0], CELL), np.arange(low[1], high[1], CELL), indexing="ij"), -1)
    shape, spots = grid.shape[:2], _floor_of(town, line, grid.reshape(-1, 2))
    wall = town.feel(spots)[0]
    spots[(wall < CLOSE + .1) | town.parked(spots), 2] = np.nan
    ends = [_nearest(spots, end) for end in (line[0], line[-1])]
    way = None if None in ends else _shortest(spots[:, 2], 1 + 2 * np.clip(.6 - wall, 0, .6), shape, *ends)
    return None if way is None else spots[_pulled(way, spots[:, 2].reshape(shape))]


def _floor_of(town, line, grid):
    """The cells of a grid with the height of the floor there, as far as it is within reach of the feet of those who walk along a line. The ground of the outer
    islands isn't in our map, and there the line itself is the floor."""
    spots = np.c_[grid, line[cKDTree(line[:, :2]).query(grid)[1], 2]]
    floor = town.feel(spots)[1]
    if (town.feel(line)[1] < -1).mean() > .3:
        floor[floor < -1] = 0
    spots[:, 2] += np.where(np.abs(floor) < 2 * OFF, floor, np.nan)
    return spots


def _lifted(town, line):
    """The line itself, set on the floor that it runs a little under, or None if there is more in the way than that."""
    wall, floor = town.feel(line)
    return line + floor[:, None] * (0, 0, 1) if (wall > CLOSE).all() and (np.abs(floor) < .9).all() else None


def _nearest(spots, at):
    """The free spot nearest to a place, or None if that is more than a step or two away."""
    far = np.where(np.isfinite(spots[:, 2]), np.linalg.norm(spots[:, :2] - at[:2], axis=1), np.inf)
    k = int(far.argmin())
    return k if far[k] < 1.5 else None


def _shortest(height, dear, shape, start, goal):
    """The cells of the cheapest way over a grid from start to goal, or None. Nobody takes a step higher than OFF; crossing a cell costs what dear says."""
    num = np.arange(height.size).reshape(shape)
    steps = ((num[:, :-1], num[:, 1:], 1.), (num[:-1], num[1:], 1.), (num[:-1, :-1], num[1:, 1:], 2 ** .5), (num[:-1, 1:], num[1:, :-1], 2 ** .5))
    a, b = (np.concatenate([step[k].ravel() for step in steps]) for k in (0, 1))
    long = np.concatenate([np.full(step[0].size, step[2]) for step in steps]) * (dear[a] + dear[b]) / 2
    both = np.abs(height[a] - height[b]) < OFF
    far, back = dijkstra(csr_matrix((long[both], (a[both], b[both])), shape=(height.size,) * 2), directed=False, indices=start, return_predecessors=True)
    if not np.isfinite(far[goal]):
        return None
    way = [goal]
    while way[-1] != start:
        way.append(int(back[way[-1]]))
    return np.array(way[::-1])


def _pulled(way, height):
    """Which cells of a way are left when it is pulled tight, so that one walks straight wherever nothing stands between."""
    at = np.stack(np.unravel_index(way, height.shape), 1)

    def straight(a, b):
        cells = np.round(np.linspace(at[a], at[b], 2 * int(np.abs(at[b] - at[a]).max()) + 2)).astype(int)
        return (np.abs(np.diff(height[cells[:, 0], cells[:, 1]])) < OFF).all()
    keep = [0]
    while keep[-1] < len(way) - 1:
        k = keep[-1]
        keep.append(next((j for j in range(len(way) - 1, k + 1, -1) if straight(k, j)), k + 1))
    return way[keep]


def paths(town, life):
    """Bends the sidewalks' lines and the rounds of those who have a day's routine."""
    count = np.zeros(2, int)
    lines = [(life["walk_lines"], k) for k in range(len(life["walk_lines"]))] + [(part, "path") for r in life["routines"] for part in r["day"]]
    for home, k in lines:
        new, was, left = bend(town, home[k])
        count += was, left
        if new:
            home[k] = new
    return count


def walks(x, name=""):
    """Every line of places in an event list that somebody walks along: what holds it, and its key there."""
    for k, part in x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else ():
        full = f"{name}/{k}".lstrip("/")
        if any(fnmatch.fnmatchcase(full, one) for one in EVENTS):
            yield x, k
        else:
            yield from walks(part, full)


def rounds(town, folder, out):
    """Bends the ways people take in the story events: guests on their way to a party, guards on their rounds."""
    events = json.loads((TOOLS / "engine/godot" / folder / "events.json").read_text())
    count, bent = np.zeros(2, int), 0
    for home, k in walks(events):
        new, was, left = bend(town, home[k], light=True)
        count += was, left
        bent += new is not None
        home[k] = new or home[k]
    print("    story events: %d ways bent, %d half metres blocked, %d still are" % (bent, *count), flush=True)
    (out / f"{folder}_events.json").write_text(json.dumps(events, separators=(",", ":")))


def things(town, folder, out):
    """Plants, street furniture and parked cars. island.gd reads the cars' moves from the same file."""
    import keys_vehicles
    copies = json.loads((TOOLS / "engine/godot" / folder / "scatter.json").read_text())
    count = room_things.small_things(town, copies, town.ground_at)
    copies["moved"], left = room_things.cars(town, keys_vehicles.TYPES, town.ground_at)
    print("    plants and things: %d moved, %d lifted or lowered, %d left out;" % count, f"cars: {len(copies['moved']) // 5} moved, {left} still touch something", flush=True)
    (out / f"{folder}_scatter.json").write_text(json.dumps(copies, separators=(",", ":")))


def main():
    import living_meshes
    out = TOOLS / "engine/godot/newer"
    out.mkdir(exist_ok=True)
    for k, (isle, folder) in enumerate(FOLDERS.items()):
        placed = json.loads((people.LAND / f"{isle}_placements.json").read_text())
        town = Town(k, placed)
        (out / f"{folder}_looks.json").write_text(json.dumps(town.looks, separators=(",", ":")))
        print(isle, "standing: %d in something, %d still are;" % spread(town, placed["life"]["people"]), rest(town, placed["life"]["people"]), "who sit or lie lifted or lowered;",
              "half metres of path: %d blocked, %d still are" % tuple(paths(town, placed["life"])), flush=True)
        lists = living_meshes.lists(placed["life"])
        print("    crews of boats: %d stand elsewhere on deck, %d found no place" % crews.aboard(town, lists["fleet_boats"], BOATS), flush=True)
        text = json.dumps(lists, separators=(",", ":")).replace("/", "-")
        (out / f"{folder}_life.json").write_text(text)
        things(town, folder, out)
        rounds(town, folder, out)


if __name__ == "__main__":
    main()

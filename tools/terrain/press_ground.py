#!/usr/bin/env python3
"""Presses the ground down where it would come up through what lies on it.

    python3 tools/terrain/press_ground.py OUT_DIR KEY

The engine draws every second sample of the ground and straight lines between them. Over the crest of a street, or between a street and a lot that was filled beside it, such a
line can lie a hand's breadth over the asphalt. Here the samples round such places go down by as little as it takes. Under the sea cliffs of Islas del Sol the ground goes down
to the sea floor, because it ran through them as a slope and its grass showed in their caves. The rock's own top reaches back over the land and covers the step.

populate.py and populate_sol.py call run() last. It changes <key>_ground.npy and <key>_placements.json. Plants and people on ground that sinks go down with it, and plants on
a cliff stand on its rock. What was put down on the ground where paving lies, such as market stalls, chairs, people and parked cars, goes up onto it. A second run finds
nothing left to do.
"""
import json
import pathlib
import sys

import bpy          # mathutils comes with it
import mathutils
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree

import level_lots
import lot_meshes
import road_meshes
import sea_cliffs

STEP = level_lots.STEP
UNDER = .015                    # metres that paving lies over the ground at the least
FINE = .6                       # metres between the places where that is looked at
OWN = 1.                        # ground further than this over a surface isn't what it lies on
LIFT = dict(boardwalk=.32, paved=.1, dirt=.1)          # how far road_meshes.py lays each kind of path over its points
BACK, FRONT, OUT = -3.9, 3., 8.          # under a cliff the ground goes down from here to here, before its middle, and there the sea floor goes on as it was
FLOOR = -1.2                    # the sea floor in the caves
ROOTS = .12
CHUNK = 400_000
STANDING = ("points", "props", "vehicles")
AMID = (0, .6, .6, -.6, -.6), (0, .6, -.6, -.6, .6)          # five places in a lot, as shares of its half width and half depth
ITS_OWN = level_lots.NATURAL | {"golf_green"}          # these belong into the ground and not onto what lies there
LIVING = ("people", "wildlife")
SEATS, ARM, FLAT = ("cafe_table", "bar_stool", "bench", "picnic_table", "chairs", "lounger"), 1.5, (1, 1, 4)          # who sits this near one of them sits on it, if it stands at the same height
SHOE = .02                      # so deep in the paving nobody sees it


class Drawn:
    """The samples the engine draws, and the triangles between them."""

    def __init__(self, height, size):
        self.high, self.size = height[::STEP, ::STEP].astype(float), size

    def grip(self, x, y):
        """The three samples round each place, and how much each of them counts there. Every square is cut from its south-western corner to its north-eastern one."""
        rows, cols = self.high.shape
        r, c = np.clip((.5 - y / self.size[1]) * (rows - 1), 0, rows - 1.001), np.clip((x / self.size[0] + .5) * (cols - 1), 0, cols - 1.001)
        i, j = r.astype(int), c.astype(int)
        a, b, k = r - i, c - j, i * cols + j
        upper = a + b < 1
        corner = np.where(upper, [k, k + 1, k + cols], [k + cols + 1, k + cols, k + 1]).T
        return corner, np.where(upper, [1 - a - b, b, a], [a + b - 1, 1 - b, 1 - a]).T

    def at(self, x, y):
        corner, share = self.grip(np.asarray(x, float), np.asarray(y, float))
        return (self.high.ravel()[corner] * share).sum(1)

    def press(self, spots):
        """Lowers the samples round these places until the ground lies under every one of them. Small steps first, so that neighbours share the work."""
        corner, share = self.grip(spots[:, 0], spots[:, 1])
        weight = share / (share ** 2).sum(1)[:, None]
        for part in (*[.35] * 12, 1.):
            over = (self.high.ravel()[corner] * share).sum(1) - spots[:, 2] + UNDER
            down = np.zeros(self.high.size)
            np.maximum.at(down, corner.ravel(), (np.clip(over, 0, None)[:, None] * weight * part).ravel())
            self.high -= down.reshape(self.high.shape)


def cliffs(data):
    """All stretches of sea cliff. Where a row ends, the ground keeps its slope against the last one's side."""
    row = sea_cliffs.stretches(data["objects"])
    for one, way in list(sea_cliffs.free_ends(row)):
        one.ends[way > 0] -= 2.6
    return row


def sink(drawn, row):
    """Takes the ground under the cliffs down to the sea floor, except where it is the land behind another one."""
    rows, cols = drawn.high.shape
    xs, ys = np.linspace(-.5, .5, cols) * drawn.size[0], np.linspace(.5, -.5, rows) * drawn.size[1]
    for one in row:
        near = [other for other in row if np.hypot(*(other.at - one.at)[:2]) < 40]
        c, r = np.flatnonzero(np.abs(xs - one.at[0]) < 15), np.flatnonzero(np.abs(ys - one.at[1]) < 15)
        x, y = np.meshgrid(xs[c], ys[r])
        behind = np.any([other.on(x, y, -12, BACK) for other in near], 0)
        floor = np.interp(one.own(x, y)[1], (FRONT, OUT), (FLOOR, 0))
        here = np.ix_(r, c)
        drawn.high[here] = np.where(one.on(x, y, BACK, OUT) & ~behind, np.minimum(drawn.high[here], floor), drawn.high[here])


def paving(plan, placed):
    """Everything that lies on the ground, as triangles."""
    verts, faces = [], []
    for pts, wide, lift in strips(plan["roads"], placed):
        road_meshes.ribbon(verts, faces, pts, wide / 2, lift)
    road_meshes.caps(verts, faces, plan["roads"])
    for lot in placed.get("lots", ()):
        lot_meshes.slab(verts, faces, lot)
        lot_meshes.way_in((verts, faces), lot)
    for shape in (shape for _, shapes in placed.get("ground", ()) for shape in shapes):
        faces.append(tuple(range(len(verts), len(verts) + len(shape))))
        verts += [tuple(p) for p in shape]
    at = np.array(verts, float)
    triangles = at[np.array([three for face in faces for three in split(at, face)])]
    way = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    return triangles[np.abs(way[:, 2]) > .7 * np.linalg.norm(way, axis=1)]          # without the walls of quays


def strips(roads, placed):
    """Roads, sidewalks, paths and drives: their points, how wide they are, and how far road_meshes.py lays them over their points."""
    for road in roads:
        yield road["pts"], road["width"], .06
        if road["walk"]:
            yield road["pts"], road["width"] + 2 * road["walk"], .02
    for path in placed.get("paths", ()):
        yield path["pts"], path["width"], LIFT[path["kind"]]
    for drive in placed.get("drives", ()):
        yield drive["pts"], drive["width"], .13


def split(at, face):
    """A flat shape as triangles."""
    if len(face) <= 4:
        return [(face[0], face[k], face[k + 1]) for k in range(1, len(face) - 1)]
    return [tuple(face[k] for k in three) for three in mathutils.geometry.tessellate_polygon([[mathutils.Vector((*at[n][:2], 0)) for n in face]])]


def places(triangles):
    """Spots all over them, in portions."""
    edge = np.linalg.norm(triangles - np.roll(triangles, 1, 1), axis=2).max(1)
    count = np.maximum(1, np.ceil(edge / FINE)).astype(int)
    for n in np.unique(count):
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1))
        keep = i + j <= n
        share = np.stack([i[keep], j[keep], n - i[keep] - j[keep]], -1) / n
        some = triangles[count == n]
        for k in range(0, len(some), max(1, CHUNK // len(share))):
            yield np.einsum("kc,tcd->tkd", share, some[k:k + max(1, CHUNK // len(share))]).reshape(-1, 3)


def covered(drawn, triangles):
    """The spots of these surfaces that the ground lies over."""
    out = []
    for spots in places(triangles):
        over = drawn.at(spots[:, 0], spots[:, 1]) - spots[:, 2]
        out.append(spots[(over > -UNDER + .002) & (over < OWN)])
    return np.concatenate(out)


class Paved:
    """Everything that lies on the ground, to be asked place by place."""

    def __init__(self, triangles):
        self.tree = BVHTree.FromPolygons(triangles.reshape(-1, 3).tolist(), np.arange(len(triangles) * 3).reshape(-1, 3).tolist())

    def over(self, x, y, z, near=.35):
        """How far paving lies over this place, or under it, where some does at about its height. Otherwise nan."""
        hit = self.tree.ray_cast((x, y, z + near), (0, 0, -1), 2 * near)[0]
        return np.nan if hit is None else hit[2] - z

    def about(self, x, y, z):
        """The same for a table with its chairs, which may stand across the edge of the paving."""
        lies = [self.over(x + .6 * a, y + .6 * b, z) for a, b in zip((0, 1, -1, 0, 0), (0, 0, 0, 1, -1))]
        return lies[0] if np.isfinite(lies[0]) or np.isfinite(lies).sum() < 2 else np.nanmax(lies)


def follow(data, before, drawn, paved, row):
    """What stands on ground that has sunk goes down with it. What stands on a cliff goes up or down to its rock."""
    spots = list(level_lots.places([*(data.get(name, []) for name in STANDING), *(data["life"].get(name, []) for name in LIVING)]))
    at = np.array([value[first:first + 3] for value, first in spots], float)
    old, now = before.at(at[:, 0], at[:, 1]), drawn.at(at[:, 0], at[:, 1])
    k = np.flatnonzero((np.abs(now - old) > .02) & (np.abs(at[:, 2] - old) < .6))
    k = [n for n in k if np.isnan(paved.over(*at[n]))]
    for n in k:
        value, first = spots[n]
        value[first + 2] = round(float(foot(row, *at[n], now[n] - old[n])), 2)
    return len(k)


def foot(row, x, y, z, by):
    """Where something stands after the ground under it has moved."""
    rock = [one.top(x, y) for one in row if by < -.5 and one.on(x, y, -6.5, 1.5)]
    return max(rock) - ROOTS if rock else z + by


def rise(lot, drawn, paved):
    """How far paving lies over the foot of something that was put down on the ground there."""
    if lot.item["type"] in ITS_OWN or lot.z < level_lots.BEACH[0] or abs(drawn.at([lot.x], [lot.y])[0] - lot.z) > .3:
        return 0.
    lies = [paved.over(x, y, lot.z) for x, y in zip(*lot.spots(*AMID))]
    return float(np.nanmedian(lies)) if np.isfinite(lies).sum() > 3 else 0.


def onto(data, drawn, paved):
    """Lifts such things onto the paving, with everybody who stands on them. Otherwise a market stall would stand with its goods in the flagstones. Says how many they were."""
    spots = list(level_lots.standing(data, []))
    at = np.array([value[first:first + 3] for value, first in spots], float)
    lots = [(lot, up) for lot in map(level_lots.Lot, data["objects"]) if (up := rise(lot, drawn, paved)) > UNDER]
    for lot, up in lots:
        on = (at[:, 2] > lot.z + .4) & (at[:, 2] < lot.z + lot.item["size"][2] + 1)
        on[on] = lot.gap(*at[on, :2].T) <= 0
        for value, first in [*(spots[n] for n in np.flatnonzero(on)), (lot.item["pos"], 0)]:
            value[first + 2] = round(value[first + 2] + up, 2)
    return len(lots)


def loose(data):
    """Everybody and everything small that was put down on the ground. Not the plants, which grow through the paving, nor the poles, because wires hang on them."""
    yield from (p for p in data["props"] if p[0] != "utility_pole")
    yield from (p for p in data["points"] if p[0] == "street_light")
    yield from data["vehicles"]
    yield from (one for name in LIVING for one in data["life"][name])


def up(data, paved):
    """Lifts them onto the paving where some lies, and who sits goes up with the seat. Says how many they were."""
    seats = np.array([p[2:5] for p in data["props"] if p[0] in SEATS])
    chairs, rises, count = cKDTree(seats * FLAT), [paved.about(*seat) for seat in seats], 0
    for value, first in level_lots.places(list(loose(data))):
        spot = value[first:first + 3]
        seat = chairs.query(np.multiply(spot, FLAT), distance_upper_bound=ARM)[1] if value[0] in ("sit", *SEATS) else len(seats)
        lies = rises[seat] if seat < len(seats) else paved.over(*spot)
        if lies > SHOE:
            value[first + 2], count = round(spot[2] + float(lies), 2), count + 1
    return count


def run(out, key):
    """Presses the ground of one island, and says what it did."""
    size, plan = json.loads((out / f"{key}.json").read_text())["size_m"], json.loads((out / f"{key}_roads.json").read_text())
    file = out / f"{key}_placements.json"
    data, height = json.loads(file.read_text()), np.load(out / f"{key}_ground.npy")
    before, drawn, row, triangles = Drawn(height, size), Drawn(height, size), cliffs(data), paving(plan, data)
    paved = Paved(triangles)
    sink(drawn, row)
    spots = covered(drawn, triangles)
    drawn.press(spots)
    moved, lifted = follow(data, before, drawn, paved, row), onto(data, drawn, paved) + up(data, paved)
    change = drawn.high - before.high
    said = dict(covered_spots=len(spots), samples=int((change < -.005).sum()), cliffs=len(row), deepest=round(float(np.where(change < -2, 0, change).min()), 2), moved_along=moved, lifted=lifted)
    if lifted or (change < 0).any():
        data["report"]["pressed"] = said
        np.save(out / f"{key}_ground.npy", (height + level_lots.between(change, height.shape)).astype(np.float32))
        file.write_text(json.dumps(data, separators=(",", ":")))
    return said


if __name__ == "__main__":
    print(sys.argv[2], run(pathlib.Path(sys.argv[1]), sys.argv[2]))

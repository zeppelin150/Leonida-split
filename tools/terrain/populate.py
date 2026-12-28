#!/usr/bin/env python3
"""Puts buildings, docks, trees and street props on Cayo Hueso.

    python3 tools/terrain/populate.py OUT_DIR [sizes.json]

Run after plan.py. Writes <key>_placements.json: one entry per object with a GTA VI model
name, position in metres from the island's centre, and heading. Deterministic: same input,
same island.
"""
import json
import pathlib
import random
import sys

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely.strtree import STRtree

import keys_catalog as cat
import keys_groups
import keys_scatter
import keys_sets
import keys_unique
import plan
from regions import CAYO_THIRD


ON_APRON = {"terminal", "hangar", "small_hangar", "heli_hangar"}     # may touch the apron they serve


def rectangle(x, y, heading, w, d):
    """Footprint whose front faces the heading (degrees clockwise from north)."""
    a = np.radians(heading)
    front, side = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
    c = np.array([x, y])
    return Polygon([c + front * d / 2 * i + side * w / 2 * j for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))])


class Island:
    """The ground, what is already on it, and what has been placed."""

    def __init__(self, cfg, out, sizes):
        base = out / cfg["key"]
        self.height, self.sizes = np.load(f"{base}_graded.npy"), sizes
        self.plan = json.loads(pathlib.Path(f"{base}_roads.json").read_text())
        self.size = self.plan["size_m"]
        self.cfg, self.source = cfg, (self.height.shape[1] // 2, self.height.shape[0] // 2)
        self.land = plan.land_shape(np.load(f"{base}_height.npy"), self.size)
        self.districts = {d["name"]: unary_union([Polygon(r).buffer(0) for r in d["rings"]]) for d in self.plan["districts"]}
        self.zones = [(n, prep(s)) for n, s in reversed(self.districts.items())]
        corridors = [LineString([p[:2] for p in r["pts"]]).buffer(r["width"] / 2 + r["walk"]) for r in self.plan["roads"]]
        self.roads = unary_union(corridors)
        self.solid = prep(self.land.buffer(-3))
        self.paved = unary_union([Polygon(self.metres(p)) for p in [*plan.runway_shapes(cfg), *cfg["aprons"]]])
        self.busy = prep(unary_union([self.roads, self.paved.buffer(6)]))
        self.items, self.shapes, self.cells = [], [], {}
        self.uses, self.places = {}, {}

    def metres(self, points):
        return plan.to_metres(points, self.cfg, self.source)

    def ground(self, x, y):
        rows, cols = self.height.shape
        r = int((0.5 - y / self.size[1]) * (rows - 1))
        c = int((x / self.size[0] + 0.5) * (cols - 1))
        return float(self.height[min(max(r, 0), rows - 1), min(max(c, 0), cols - 1)])

    def district(self, x, y):
        p = Point(x, y)
        return next((n for n, s in self.zones if s.contains(p)), "")

    def squares(self, shape):
        x0, y0, x1, y1 = (int(v // 60) for v in shape.bounds)
        return [(i, j) for i in range(x0, x1 + 1) for j in range(y0, y1 + 1)]

    def clear(self, shape, gap=0.0):
        near = {i for s in self.squares(shape.buffer(gap)) for i in self.cells.get(s, ())}
        return all(self.shapes[i].distance(shape) >= gap for i in near)

    def fits(self, shape, gap):
        return self.solid.contains(shape) and not self.busy.intersects(shape) and self.clear(shape, gap)

    def pick(self, kind, x, y):
        """The least used model of a type that isn't already standing close by."""
        def score(model):
            spots = self.places.get(model, ())
            close = min((abs(a - x) + abs(b - y) for a, b in spots), default=1e9)
            return (close < 90, self.uses.get(model, 0), -close)
        return min(cat.TYPES[kind][2], key=score)

    def size_of(self, kind, model=None):
        return self.sizes.get(model, cat.TYPES[kind][0])

    def put(self, kind, x, y, heading, model, shape, base=None):
        w, d, h = self.size_of(kind, model)
        z = self.ground(x, y) if base is None else base
        for s in self.squares(shape):
            self.cells.setdefault(s, []).append(len(self.shapes))
        self.shapes.append(shape)
        self.uses[model] = self.uses.get(model, 0) + 1
        self.places.setdefault(model, []).append((x, y))
        self.items.append(dict(type=kind, model=model, pos=[round(x, 2), round(y, 2), round(z, 2)], heading=round(heading, 1),
                               size=[w, d, h], district=self.district(x, y)))


def frontage(line, s, side, reach):
    """A point beside the road at distance s, and the heading that faces the road."""
    a, b = line.interpolate(max(s - 2, 0)), line.interpolate(min(s + 2, line.length))
    along = np.array([b.x - a.x, b.y - a.y])
    along /= np.hypot(*along) or 1
    out = np.array([along[1], -along[0]]) * side
    p = line.interpolate(s)
    return p.x + out[0] * reach, p.y + out[1] * reach, float(np.degrees(np.arctan2(-out[0], -out[1]))) % 360


def try_lot(island, road, s, side, kind, gap, setback):
    line = road["line"]
    w, d, _ = island.size_of(kind)
    edge = road["width"] / 2 + road["walk"] + setback
    x, y, heading = frontage(line, s + w / 2, side, edge + d / 2)
    model = island.pick(kind, x, y)
    w, d, _ = island.size_of(kind, model)
    shape = rectangle(x, y, heading, w, d)
    if not island.fits(shape, gap):
        return 0.0
    island.put(kind, x, y, heading, model, shape)
    return w + gap


def lots_on(island, roads, district, name):
    lots = [(r, s, side) for r in roads if r["name"] == name for s in range(8, int(r["line"].length) - 8, 12) for side in (1, -1)]
    return [lot for lot in lots if island.district(*frontage(lot[0]["line"], lot[1], lot[2], 25)[:2]) == district]


def one_offs(island, roads):
    missed = []
    for kind, district, name in cat.FIRST:
        lots = lots_on(island, roads, district, name)
        random.Random(f"{kind}{len(island.items)}").shuffle(lots)
        if not any(try_lot(island, *lot, kind, 4.0, 5.0) for lot in lots):
            missed.append((kind, district))
    return missed


def recipe(island, road, s, side):
    if road["name"] in cat.MAIN_STREETS:
        return cat.MAIN_STREETS[road["name"]]
    x, y, _ = frontage(road["line"], s, side, road["width"] / 2 + road["walk"] + 8)
    return cat.STREETS.get(island.district(x, y))


def fill_side(island, road, side, dice):
    s, end = 4.0, road["line"].length - 4
    while s < end:
        plan_here = recipe(island, road, s, side)
        step = 0.0
        if plan_here:
            mix, gap, setback, share = plan_here
            if dice.random() > share:
                s += dice.uniform(12, 24)
                continue
            kinds = dice.choices([k for k, _ in mix], [n for _, n in mix], k=3)
            for kind in dict.fromkeys(kinds):
                step = step or try_lot(island, road, s, side, kind, gap, setback + dice.uniform(0, 1.2))
        s += step or 4.0


def streets(island):
    roads = [dict(r, line=LineString([p[:2] for p in r["pts"]])) for r in island.plan["roads"] if sum(r["deck"]) < len(r["deck"]) / 2]
    return sorted((r for r in roads if r["line"].length > 20), key=lambda r: (r["name"] not in cat.MAIN_STREETS, -r["width"], -r["line"].length))


def set_pieces(island):
    skipped = []
    for kind, px, py, heading in keys_sets.PIECES:
        x, y = island.metres([(px, py)])[0]
        model = island.pick(kind, x, y)
        shape = rectangle(x, y, heading, *island.size_of(kind, model)[:2])
        if shape.intersects(island.roads) and kind != "coastguard_jetty" or not island.clear(shape):
            skipped.append((kind, px, py))
            continue
        island.put(kind, x, y, heading, model, shape, 0.6 if "jetty" in kind else None)
    return skipped


def overlaps(shapes):
    tree = STRtree(shapes)
    return sum(1 for n, s in enumerate(shapes) for m in tree.query(s) if m > n and s.intersection(shapes[m]).area > 0.1)


def problems(island):
    """Counts anything standing in water, on a road or through a neighbour."""
    solid = [(i, s) for i, s in zip(island.items, island.shapes) if i["type"] not in keys_scatter.ON_WATER]
    return dict(in_water=sum(not island.land.contains(s) for _, s in solid),
                on_road=sum(s.intersects(island.roads) for _, s in solid),
                on_runway=sum(s.intersection(island.paved).area > 1 and i["type"] not in ON_APRON for i, s in solid),
                overlapping=overlaps([s for _, s in solid]))


def run(cfg, out, sizes):
    island = Island(cfg, out, sizes)
    roads = streets(island)
    skipped = set_pieces(island)
    keys_unique.register(island)
    moved, lost = keys_unique.place(island, roads)
    keys_groups.marinas(island)
    missed = one_offs(island, roads)
    keys_groups.courts(island)
    for n, road in enumerate(roads):
        for side in (1, -1):
            fill_side(island, road, side, random.Random(f"{n}/{side}"))
    keys_scatter.docks(island)
    points = keys_scatter.points(island, roads)
    report = dict(objects=len(island.items), points=len(points), models=len(island.uses), most_repeated=max(island.uses.values()),
                  not_placed=skipped + missed + lost, unique_moved_m=moved, **problems(island))
    data = dict(island=cfg["title"], centre=list(cfg["world_centre"]), report=report, objects=island.items, points=points)
    (out / f"{cfg['key']}_placements.json").write_text(json.dumps(data, separators=(",", ":")))
    print(cfg["title"], report)
    return island


if __name__ == "__main__":
    measured = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
    run(CAYO_THIRD, pathlib.Path(sys.argv[1]), measured)

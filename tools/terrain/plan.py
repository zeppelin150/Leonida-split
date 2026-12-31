#!/usr/bin/env python3
"""Adds roads and districts to generated terrain.   python3 tools/terrain/plan.py OUT_DIR

Run after generate.py. Reads <key>_height.npy, writes <key>_graded.npy (land
shaped to the roads) and <key>_roads.json (districts, roads with heights, checks).
"""
import json
import pathlib
import sys

import cv2
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

import road_heights
import roads
from regions import REGIONS
from surface import runway_shapes


def to_metres(points, cfg, source):
    s, (w, h) = cfg["metres_per_px"], source
    return [((x - w / 2) * s, (h / 2 - y) * s) for x, y in points]


def land_shape(height, size):
    found, order = cv2.findContours((height > 0).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    scale = np.array([size[0] / (height.shape[1] - 1), -size[1] / (height.shape[0] - 1)])
    move = np.array([-size[0] / 2, size[1] / 2])
    outlines = [cv2.approxPolyDP(c, 1.0, True)[:, 0] for c in found]
    rings = [Polygon(c * scale + move).buffer(0) if len(c) > 3 else Polygon() for c in outlines]
    outer = unary_union([r for r, o in zip(rings, order[0]) if o[3] < 0])
    return outer.difference(unary_union([r for r, o in zip(rings, order[0]) if o[3] >= 0]))


def in_metres(cfg, source):
    out = dict(cfg)
    out["roads"] = [(n, k, to_metres(p, cfg, source)) for n, k, p in cfg["roads"]]
    out["streets"] = [(n, k, to_metres(p, cfg, source)) for n, k, p in cfg.get("streets", ())]
    out["roundabouts"] = to_metres(cfg["roundabouts"], cfg, source)
    out["districts"] = [{**d, "shape": Polygon(to_metres(d["area"], cfg, source)).buffer(0)} for d in cfg["districts"]]
    return out


def edge_record(data):
    width, lanes, speed, walk, _ = roads.CLASSES[data["kind"]]
    xyz = [[round(x, 1), round(y, 1), round(float(z), 2)] for (x, y), z in zip(data["xy"], data["z"])]
    return dict(name=data["name"], kind=data["kind"], width=width, lanes=lanes, speed=speed, walk=walk,
                pts=xyz, deck=[int(v) for v in data["deck"]])


def runway_record(runway, cfg, source):
    name, a, b, width = runway
    ends = to_metres([a, b], cfg, source)
    return dict(name=name, width=width, length=round(float(np.hypot(*np.subtract(*ends)))),
                ends=[[round(v, 1) for v in p] for p in ends])


def ring_list(shape):
    parts = getattr(shape, "geoms", [shape])
    return [[[round(x), round(y)] for x, y in g.simplify(2).exterior.coords] for g in parts if g.area > 400]


def count(graph, test):
    return sum(1 for _, n in graph.degree() if test(n))


def checks(graph, dropped):
    lines = [d for _, _, d in graph.edges(data=True)]
    drowned = sum(1 for d in lines for w, z in zip(d["wet"], d["z"]) if w and z < 2.5)
    grade, where = road_heights.steepest(graph)
    return dict(road_km=round(sum(roads.length(d) for d in lines) / 1000, 1),
                intersections=count(graph, lambda n: n > 2),
                dead_ends=count(graph, lambda n: n == 1),
                disconnected=dropped, underwater_points=drowned,
                steepest_pct=round(grade * 100, 1), steepest_road=where)


def area_record(district, land):
    shape = district["shape"].intersection(land)
    return dict(name=district["name"], kind=district["kind"], provisional=district.get("provisional", False),
                rings=ring_list(shape), km2=round(shape.area / 1e6, 3),
                at=[round(v) for v in shape.representative_point().coords[0]])


def run(cfg, out):
    base = out / cfg["key"]
    height = np.load(f"{base}_height.npy")
    source = (height.shape[1] // 2, height.shape[0] // 2)
    size = [source[0] * cfg["metres_per_px"], source[1] * cfg["metres_per_px"]]
    local, land = in_metres(cfg, source), land_shape(height, size)
    paved = [*runway_shapes(cfg), *cfg.get("aprons", ())]
    paved = [Polygon(to_metres(p, cfg, source)).buffer(25) for p in paved]
    quiet = [d["shape"] for d in local["districts"] if d["name"] in cfg.get("no_streets", ())]
    graph, dropped = roads.network(local, land, unary_union([*paved, *quiet]))
    ground = road_heights.Ground(height, size)
    road_heights.solve(graph, ground, cfg["decks"])
    np.save(f"{base}_graded.npy", road_heights.grade_terrain(graph, ground, cfg["metres_per_px"] / 2))
    report = checks(graph, dropped)
    areas = [area_record(d, land) for d in local["districts"]]
    marks = [[n, *to_metres([(x, y)], cfg, source)[0]] for n, x, y in cfg.get("landmarks", ())]
    strips = [runway_record(r, cfg, source) for r in cfg.get("runways", ())]
    pads = to_metres([p[:2] for p in cfg.get("helipads", ())], cfg, source)
    data = dict(size_m=size, runways=strips, helipads=pads, checks=report, landmarks=marks, districts=areas, roads=[edge_record(d) for _, _, d in graph.edges(data=True)])
    pathlib.Path(f"{base}_roads.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print(cfg["title"], report)


if __name__ == "__main__":
    for region in REGIONS:
        run(region, pathlib.Path(sys.argv[1]))

"""Patrol boats round the bases and pairs of guards on foot along the fences."""
import numpy as np
from shapely.geometry import LineString, Point, box
from shapely.ops import linemerge, unary_union

import keys_security
import keys_ships

BOATS = {"Merryweather Key": ("gofast", 62, 11.0, 5), "Coast Guard Station": ("patrol_boat", 95, 9.0, 4)}
PAIR_EVERY = 170.0


def pieces(shape):
    merged = linemerge(shape) if shape.geom_type == "MultiLineString" else shape
    return [g for g in getattr(merged, "geoms", [merged]) if g.geom_type in ("LineString", "LinearRing")]


def racetrack(line, wide=9.0):
    """Out along a line and back beside it, as one closed loop."""
    return line.simplify(3).buffer(wide, join_style=1).exterior


def deep_enough(island, line, depth=-.75):
    return [LineString(run) for run in split([line.interpolate(s) for s in np.arange(0, line.length, 8)], lambda p: island.ground(p.x, p.y) < depth)]


def split(points, good):
    runs, now = [], []
    for p in points:
        if good(p):
            now.append(p)
        else:
            runs.append(now)
            now = []
    return [r for r in [*runs, now] if len(r) > 6]


MOORED = ("cruise_ship", "cruise_pier", "cutter", "mega_yacht", "yacht", "dock")


def in_the_way(island):
    """Land, low bridges and moored ships, the cruise ship's berth among them, with room to spare."""
    x, y = keys_ships.CRUISE_BERTH
    bridges = [LineString([p[:2] for p in r["pts"]]).buffer(r["width"] / 2 + 24) for r in island.plan["roads"] if any(r["deck"])]
    ships = [s.buffer(22) for i, s in zip(island.items, island.shapes) if i["type"] in MOORED] + [box(x - 13.5, y - 93, x + 13.5, y + 93).buffer(22)]
    return unary_union([island.land.buffer(26), *bridges, *ships])


def boat_routes(island, name, off):
    """The clear runs of water at a distance from a base's shore, each out and back."""
    zone = island.districts[name]
    if name == "Coast Guard Station":
        zone = unary_union([zone, island.districts["Fort Zachary"], island.districts["Malady Square"]])
    ring = LineString(zone.buffer(off).simplify(4).buffer(30).buffer(-30).exterior.coords)
    runs = [r for piece in pieces(ring.difference(in_the_way(island))) for r in deep_enough(island, piece)]
    return [racetrack(r) for r in runs if r.length > 220]


def boats(island):
    out = []
    for name, (kind, off, speed, count) in BOATS.items():
        routes = boat_routes(island, name, off)
        whole = sum(g.length for g in routes)
        for loop in routes:
            pts = [loop.interpolate(s) for s in np.arange(0, loop.length, 7)]
            here = max(1, round(count * loop.length / whole))
            out.append(dict(kind=kind, speed=speed, pts=[[round(p.x, 1), round(p.y, 1), 0.0] for p in pts], starts=[round(n / here, 3) for n in range(here)]))
    return out


def beats(c):
    """Where guards walk: just inside the shore of each base, and along the landward fence."""
    island = c.island
    yield "soldier", LineString(keys_security.shore_line(island, "Merryweather Key", 8.5))
    station = island.districts["Coast Guard Station"].buffer(-4)
    for line in pieces(island.land.buffer(-7).boundary.intersection(station)):
        yield "coastguard", line
    for part in keys_security.COAST_GUARD:
        fence = LineString(island.metres(keys_security.at(*part)))
        inside = max((fence.parallel_offset(5, side) for side in ("left", "right")), key=lambda g: station.contains(g.interpolate(.5, normalized=True)))
        yield from (("coastguard", line) for line in pieces(inside.intersection(station)))


def on_foot(c):
    """Pairs of guards, spaced out along every beat."""
    for role, beat in beats(c):
        spots = [beat.interpolate(s) for s in np.arange(0, beat.length, 4)]
        for run in split(spots, lambda p: not c.lot.solid.hit(Point(p.x, p.y).buffer(1.1)) and c.island.land.contains(p)):
            line = [[round(p.x, 2), round(p.y, 2), round(c.island.ground(p.x, p.y) + .05, 2)] for p in run]
            long = len(line) * 4
            count = max(1, round(long / PAIR_EVERY))
            for n in range(count if long > 45 else 0):
                start, way = (n + .5) / count, c.dice.choice((1, -1))
                for step in (0, 1.8 / long):
                    c.walkers.append([len(c.lines), round(start + step, 4), way, role, c.dice.randrange(6), 1.25, "always"])
            c.lines.append(line)

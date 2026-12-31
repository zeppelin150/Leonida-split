"""Docks along the harbor shores, and the trees, street lights and beach props."""
import random

import numpy as np
from shapely.geometry import Point
from shapely.prepared import prep

import keys_catalog as cat
import keys_ships

ON_WATER = {"jetty", "floating", "coastguard_jetty", "dock", "finger", "boat", "gofast", *keys_ships.TYPES, "launch_house", "mile_pier"}
# district: (what to moor along its shore, spacing in metres)
SHORES = {"Garrison Bight": ("floating", 30), "Livestock Island": ("jetty", 170)}
# district: (tree type, one tree per this many square metres)
TREES = {"Old Town": ("shade", 420), "Villa Bahama": ("palm", 350), "Midtown": ("palm", 450), "New Town": ("palm", 650), "Conch Cemetery": ("royal_palm", 500),
         "Fort Zachary": ("shade", 150), "Salt Ponds": ("mangrove", 70), "Malady Square": ("palm", 700), "Livestock Island": ("palm", 900),
         "Smothers Beach": ("palm", 260), "South Beach": ("palm", 200), "Wreckers Key": ("mangrove", 110),
         "Sandbar Keys": ("palm", 500),
         "Coast Guard Station": ("palm", 1200), "Merryweather Key": ("palm", 1800), "The Breakwater": ("palm", 500)}


BEACHES = ("Smothers Beach", "South Beach")          # loungers, parasols and lifeguards


def rings(shape):
    return [ring for g in getattr(shape, "geoms", [shape]) for ring in [g.exterior, *g.interiors]]


def seaward(island, ring, s):
    """A shore point and the direction out to sea, or nothing if the shore isn't clear."""
    a, b, p = ring.interpolate(s - 6), ring.interpolate(s + 6), ring.interpolate(s)
    t = np.array([b.x - a.x, b.y - a.y])
    n = np.array([t[1], -t[0]]) / (np.hypot(*t) or 1)
    if island.land.contains(Point(p.x + n[0] * 5, p.y + n[1] * 5)):
        n = -n
    return p, n


def moor(island, ring, s, kind):
    from populate import rectangle
    p, n = seaward(island, ring, s)
    model = island.pick(kind, p.x, p.y)
    w, d, _ = island.size_of(kind, model)
    reach = d / 2 - 1 if kind == "jetty" else d / 2 + 3
    x, y = p.x + n[0] * reach, p.y + n[1] * reach
    heading = float(np.degrees(np.arctan2(n[0], n[1]))) % 360
    shape = rectangle(x, y, heading, w, d)
    wet = shape.intersection(island.land).area < shape.area * 0.15
    if not wet or shape.intersects(island.roads) or not island.clear(shape, 9):
        return False
    island.put(kind, x, y, heading, model, shape, 0.6 if kind == "jetty" else 0.0)
    return True


def docks(island):
    for name, (kind, spacing) in SHORES.items():
        zone = prep(island.districts[name].buffer(6))
        for ring in (r for r in rings(island.land) if r.length > 700):
            s = 10.0
            while s < ring.length - 10:
                placed = zone.contains(ring.interpolate(s)) and moor(island, ring, s, kind)
                s += spacing if placed else 5


def point(island, kind, x, y, heading, dice):
    return [kind, dice.choice(cat.POINTS[kind]), round(x, 1), round(y, 1), round(island.ground(x, y), 2), heading]


def trees(island, dice):
    out = []
    for name, (kind, per) in TREES.items():
        area = island.districts[name]
        x0, y0, x1, y1 = area.bounds
        inside = prep(area.intersection(island.land.buffer(-2)))
        for _ in range(int((x1 - x0) * (y1 - y0) / per)):
            p = Point(dice.uniform(x0, x1), dice.uniform(y0, y1))
            spot = p.buffer(1.5)
            if inside.contains(p) and not island.busy.intersects(spot) and island.clear(spot):
                out.append(point(island, kind, p.x, p.y, dice.randrange(360), dice))
    return out


def beside(road, spacing, extra):
    line, reach = road["line"], road["width"] / 2 + extra
    for n, s in enumerate(np.arange(spacing / 2, line.length - 6, spacing)):
        a, b, p = line.interpolate(max(s - 1, 0)), line.interpolate(s + 1), line.interpolate(s)
        t = np.array([b.x - a.x, b.y - a.y]) / (np.hypot(b.x - a.x, b.y - a.y) or 1)
        side = 1 if n % 2 else -1
        yield p.x + t[1] * side * reach, p.y - t[0] * side * reach, round(float(np.degrees(np.arctan2(-t[1] * side, t[0] * side))) % 360)


def free_spot(island, roads, road, spot):
    p = Point(spot[:2])
    return island.land.contains(p) and island.clear(p.buffer(0.8)) and not on_other_road(roads, road, spot)


def roadside(island, roads, dice):
    out = []
    for road in roads:
        lit, lined = road["kind"] in ("highway", "boulevard", "avenue"), road["kind"] == "boulevard"
        for kind, wanted, spacing in (("street_light", lit, 34), ("royal_palm", lined, 19)):
            spots = beside(road, spacing, 0.9 if kind == "street_light" else 2.6) if wanted else ()
            out += [point(island, kind, *q, dice) for q in spots if free_spot(island, roads, road, q)]
    return out


def on_other_road(roads, own, spot):
    p = Point(spot[:2])
    return any(r is not own and r["line"].distance(p) < r["width"] / 2 + 0.4 for r in roads)


def lifeguard(island, x, y, heading):
    from populate import rectangle
    model = island.pick("lifeguard", x, y)
    shape = rectangle(x, y, heading, *island.size_of("lifeguard", model)[:2])
    if island.land.contains(shape) and island.clear(shape, .5):
        island.put("lifeguard", x, y, heading, model, shape)


def up_the_sand(island, strip, back=14):
    """Every nine metres along a beach: a count, a spot a little way up from the water, and the way to the sea."""
    for ring in rings(island.land):
        for n, s in enumerate(np.arange(10, ring.length - 10, 9)):
            p, sea = seaward(island, ring, s)
            x, y = p.x - sea[0] * back, p.y - sea[1] * back
            if strip.contains(Point(x, y)) and not island.busy.intersects(Point(x, y).buffer(4)):
                yield n, x, y, round(float(np.degrees(np.arctan2(sea[0], sea[1]))) % 360)


def beach(island, dice):
    out = []
    for name in BEACHES:
        for n, x, y, heading in up_the_sand(island, island.districts[name]):
            if n % 28 == 0:
                lifeguard(island, x, y, heading)
            elif dice.random() < 0.6:
                out += [point(island, "lounger", x, y, heading, dice), point(island, "parasol", x + 1.4, y + 0.4, 0, dice)]
    return out


def points(island, roads):
    dice = random.Random("cayo")
    return beach(island, dice) + roadside(island, roads, dice) + trees(island, dice)

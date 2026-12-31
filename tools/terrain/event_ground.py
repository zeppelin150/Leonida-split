"""Helpers for staging events: a building's own frame of reference, free ground, and the way to the nearest street."""
import math
import random

import cv2
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree
from skimage.graph import MCP_Geometric


def turned(origin, heading, x, y, z=0.0):
    """A spot given in something's own metres (across, toward its front, up) as east, north, height."""
    a = math.radians(heading)
    return [round(origin[0] + math.cos(a) * x + math.sin(a) * y, 2), round(origin[1] - math.sin(a) * x + math.cos(a) * y, 2), round((origin[2] if len(origin) > 2 else 0) + z, 2)]


def bearing(a, b):
    """Heading from one spot to another."""
    return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360, 1)


def box_of(pos, heading, w, d, grow=0.0):
    a = math.radians(heading)
    return Polygon([(pos[0] + math.cos(a) * u + math.sin(a) * v, pos[1] - math.sin(a) * u + math.cos(a) * v) for u, v in ((-w / 2 - grow, -d / 2 - grow), (w / 2 + grow, -d / 2 - grow), (w / 2 + grow, d / 2 + grow), (-w / 2 - grow, d / 2 + grow))])


class Ground:
    """What is standing where, for finding room for people and cars."""

    def __init__(self, island, town):
        import keys_vehicles
        self.island, self.town, self.dice = island, town, random.Random("events")
        solid = [box_of(i["pos"], i["heading"], *i["size"][:2]) for i in island.items if i["type"] not in ("moat", "dance_floor", "helipad")]
        solid += [box_of(v["pos"], v["heading"], *keys_vehicles.TYPES[v["type"]][0][:2]) for v in town["vehicles"]]
        solid += [Point(p[2], p[3]).buffer(.6) for p in town["props"] if p[0] != "litter"]
        self.solid, self.tree = solid, STRtree(solid)
        self.roads = [(r, LineString([p[:2] for p in r["pts"]])) for r in island.plan["roads"]]
        self.road_tree = STRtree([line for _, line in self.roads])

    def item(self, kind, **match):
        return next(i for i in self.island.items if i["type"] == kind and all(i.get(k) == v for k, v in match.items()))

    def z(self, x, y, lift=.05):
        return round(self.island.ground(x, y) + lift, 2)

    def at(self, item, x, y, z=None, lift=.05):
        """A spot in an item's own metres; on the ground there unless z says how far above the item's base."""
        spot = turned(item["pos"], item["heading"], x, y, z or 0)
        if z is None:
            spot[2] = self.z(spot[0], spot[1], lift)
        return spot

    def road_near(self, x, y):
        """The nearest street: its record, its line and the closest point on it."""
        n = self.road_tree.nearest(Point(x, y))
        road, line = self.roads[n]
        return road, line, line.interpolate(line.project(Point(x, y)))

    def clear(self, x, y, room):
        spot = Point(x, y).buffer(room)
        return self.island.land.contains(spot) and not any(self.solid[n].intersects(spot) for n in self.tree.query(spot))

    def off_road(self, x, y, spare=.3):
        road, _, p = self.road_near(x, y)
        return p.distance(Point(x, y)) > road["width"] / 2 + spare

    def crowd(self, x, y, near, far, count, room=.55, apart=.9, road=False):
        """Free spots for people round a place, nearest rings first."""
        out, tries = [], 0
        while len(out) < count and tries < count * 90:
            tries += 1
            a, r = self.dice.uniform(0, math.tau), near + (far - near) * self.dice.random() ** .8
            px, py = x + math.cos(a) * r, y + math.sin(a) * r
            if all(math.dist((px, py), q[:2]) > apart for q in out) and self.clear(px, py, room) and (road or self.off_road(px, py)):
                out.append([round(px, 2), round(py, 2), self.z(px, py)])
        return out

    def yard_off_street(self, centre, near, far, room=5.5):
        """Somewhere a car can wait out of sight: open ground a short clear drive from a street. Returns (spot, way in from the lane)."""
        best = None
        for _ in range(4000):
            a, r = self.dice.uniform(0, math.tau), self.dice.uniform(near, far)
            x, y = centre[0] + math.cos(a) * r, centre[1] + math.sin(a) * r
            if not self.clear(x, y, room):
                continue
            road, _, p = self.road_near(x, y)
            away = p.distance(Point(x, y)) - road["width"] / 2
            drive = LineString([(x, y), (p.x, p.y)]).buffer(1.5)
            if 8 < away < 26 and not any(self.solid[n].intersects(drive) for n in self.tree.query(drive)):
                score = abs(away - 15)
                if best is None or score < best[0]:
                    best = (score, [round(x, 2), round(y, 2), self.z(x, y)], [round(p.x, 2), round(p.y, 2), self.z(p.x, p.y)])
        return best[1:]


    def walk(self, a, c, cell=.6, margin=30.0):
        """A way on foot between two spots, round whatever is standing between them."""
        x0, x1 = min(a[0], c[0]) - margin, max(a[0], c[0]) + margin
        y0, y1 = min(a[1], c[1]) - margin, max(a[1], c[1]) + margin
        grid = np.ones((int((y1 - y0) / cell) + 1, int((x1 - x0) / cell) + 1), np.float32)
        area = Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        for n in self.tree.query(area):
            ring = [((x - x0) / cell, (y1 - y) / cell) for x, y in self.solid[n].buffer(.4).exterior.coords]
            cv2.fillPoly(grid, [np.array(ring, np.int32)], 60.0)
        for r in range(0, grid.shape[0], 4):
            for k in range(0, grid.shape[1], 4):
                if self.island.ground(x0 + k * cell, y1 - r * cell) < .1:
                    grid[r:r + 4, k:k + 4] = 400.0

        def spot(p):
            return min(max(int((y1 - p[1]) / cell), 0), grid.shape[0] - 1), min(max(int((p[0] - x0) / cell), 0), grid.shape[1] - 1)
        search = MCP_Geometric(grid)
        search.find_costs([spot(a)], [spot(c)])
        cells = search.traceback(spot(c))
        line = LineString([a[:2], *[(x0 + k * cell, y1 - r * cell) for r, k in cells[1:-1]], c[:2]]).simplify(.7)
        return [[round(x, 2), round(y, 2), self.z(x, y)] for x, y in line.coords]


def shore_near(island, x, y):
    """The closest point of the coast to a spot out at sea, and one a few metres further in."""
    line = island.land.boundary
    p = line.interpolate(line.project(Point(x, y)))
    way = np.array([p.x - x, p.y - y])
    way = way / (np.hypot(*way) or 1)
    return (p.x, p.y), (p.x + way[0] * 9, p.y + way[1] * 9), way

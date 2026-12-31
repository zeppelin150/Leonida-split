"""Finds a way over open water between any two places, clear of land, shallows, docks and low bridges."""
import copy

import cv2
import numpy as np
from shapely.geometry import LineString
from skimage.graph import MCP_Geometric

CELL = 12.5
CAYO = (-4600.0, 9000.0, -4600.0, 4000.0)          # west, east, south, north
DRAFT = -1.25
ROUNDING = ((9.0, 28.0), (5.0, 16.0), (2.5, 10.0))          # how far a line may stray when its corners are cut, and how often it is plotted: the first that stays clear is used
KEEP_OFF = {"dock", "finger", "jetty", "coastguard_jetty", "cruise_pier", "mile_pier", "manor_pier", "cutter", "launch_house", "sailboat", "yacht", "shrimp_boat", "boat", "gofast", "patrol_boat", "reef_light",
            "boom", "boat_trap", "rock_armour", "float_bar", "dive_buoy", "floating", "wreck_boat", "concrete_wreck", "grotto", "sea_cliff", "tide_pools", "bungalow", "seaplane", "palafito", "palafito_row", "pearl_house", "oyster_lines", "pearl_raft", "ship_hulk", "skiff", "lobster_boat"}


def bridges(island):
    """What each road covers where it runs over water."""
    for road in island.plan["roads"]:
        deck = [p[:2] for p, up in zip(road["pts"], road["deck"]) if up]
        if len(deck) > 1:
            yield LineString(deck).buffer(road["width"] / 2 + 4)


class Water:
    def __init__(self, island, items, bounds=CAYO, draft=DRAFT, under_bridges=False, girth=0.0, shut=()):
        """girth is how far off the edge of the open water a long ship has to stay. shut is outlines that nothing sails into."""
        self.island = island
        self.west, _, _, self.north = west, east, south, north = bounds
        xs, ys = np.arange(west, east, CELL) + CELL / 2, np.arange(north, south, -CELL) - CELL / 2
        self.depth = np.array([[island.ground(x, y) for x in xs] for y in ys], np.float32)
        self.solid = [corners(item, 3.0) for item in items if item["type"] in KEEP_OFF] + list(shut)
        if not under_bridges:
            self.solid += [list(deck.exterior.coords) for deck in bridges(island)]
        self.wider, self.girth = None, girth
        self.chart(draft)

    def chart(self, draft):
        """Works out where a hull that deep can go, and how close to the edges it likes to be."""
        self.draft, closed = draft, (self.depth > draft).astype(np.uint8)
        for shape in self.solid:
            self.fill(closed, shape)
        near = cv2.distanceTransform(1 - closed, cv2.DIST_L2, 5) * CELL
        closed[near < self.girth] = 1
        self.near, self.closed, self.found = near, closed, {}
        self.cost = np.where(closed > 0, np.inf, 1 + 9 * np.exp(-near / 32) + 3 * np.exp(-near / 110))

    def for_draft(self, draft, girth=0.0):
        """The same water for a deeper and longer hull."""
        other = copy.copy(self)
        other.girth = girth
        other.chart(draft)
        return other

    def among(self, moored):
        """The same water with boats lying in it, each given as its corners."""
        other = copy.copy(self)
        other.solid, other.wider = [*self.solid, *moored], self
        other.chart(self.draft)
        return other

    def room(self, x, y):
        """How far it is from a spot to anything in the way."""
        r, c = self.cell(x, y)
        return float(self.near[r, c])

    def fill(self, grid, points):
        cv2.fillPoly(grid, [np.array([self.cell(x, y)[::-1] for x, y in points], np.int32)], 1)

    def cell(self, x, y):
        return int((self.north - y) / CELL), int((x - self.west) / CELL)

    def spot(self, r, c):
        return self.west + (c + .5) * CELL, self.north - (r + .5) * CELL

    def nearest_open(self, x, y, reach=9):
        """The closest cell of clear water to a berth or a mooring."""
        r, c = self.cell(x, y)
        r0, c0 = max(r - reach, 0), max(c - reach, 0)
        rows, cols = np.nonzero(self.closed[r0:r + reach + 1, c0:c + reach + 1] == 0)
        if not len(rows):
            return self.nearest_open(x, y, reach * 3)
        best = np.argmin((rows + r0 - r) ** 2 + (cols + c0 - c) ** 2)
        return int(rows[best] + r0), int(cols[best] + c0)

    def search(self, cell):
        """The cheapest way from one cell to every other, worked out once."""
        if cell not in self.found:
            self.found[cell] = MCP_Geometric(self.cost)
            self.found[cell].find_costs([cell])
        return self.found[cell]

    def route(self, start, end):
        """A smooth line from start to end as [x, y] points."""
        a, b = self.nearest_open(*start), self.nearest_open(*end)
        if a not in self.found and b in self.found:
            return self.route(end, start)[::-1]
        try:
            cells = self.search(a).traceback(b)
        except ValueError:
            if self.wider is None:
                raise
            return self.wider.route(start, end)          # shut in by other boats, so it has to squeeze past them
        points = [tuple(start), *[self.spot(r, c) for r, c in cells][1:-1], tuple(end)]
        return next((line for line in (smooth(points, *how) for how in ROUNDING) if self.clear(line)), smooth(points, 1.0, 8.0))

    def clear(self, line):
        """Whether a line that has had its corners rounded still keeps to open water. Its ends may lie in a berth."""
        way = LineString(line)
        return not any(self.closed[self.cell(p.x, p.y)] for p in map(way.interpolate, np.arange(26, way.length - 26, 5.0)))


def corners(item, grow=0.0):
    a = np.radians(item["heading"])
    w, d = item["size"][0] / 2 + grow, item["size"][1] / 2 + grow
    x, y = item["pos"][:2]
    return [(x + np.cos(a) * u + np.sin(a) * v, y - np.sin(a) * u + np.cos(a) * v) for u, v in ((-w, -d), (w, -d), (w, d), (-w, d))]


def smooth(points, tolerance=9.0, step=28.0):
    """Straightens the steps of a grid path and rounds its corners."""
    line = list(LineString(points).simplify(tolerance).coords)
    for _ in range(3):
        cut = [line[0]]
        for (ax, ay), (cx, cy) in zip(line, line[1:]):
            cut += [(ax * .75 + cx * .25, ay * .75 + cy * .25), (ax * .25 + cx * .75, ay * .25 + cy * .75)]
        line = [*cut, line[-1]]
    whole = LineString(line)
    count = max(2, int(whole.length / step))
    return [[round(v, 1) for v in whole.interpolate(k / count, normalized=True).coords[0]] for k in range(count + 1)]


def length(points):
    return LineString(points).length

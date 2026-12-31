"""Where people walk: front walks, worn shortcuts, beach boardwalks, park and base paths.

Each path is a kind, a width and points with heights, like the roads. In the game these guide
the walking areas of the navmesh as well as the ground texture.
"""
import numpy as np
from shapely.geometry import LineString, Point

import keys_grove
import keys_vehicles as cars
from keys_groups import axes
from layout_cayo_third import at

DOORS = cars.HOMES - {"shed"} | {"church", "barracks", "mess_hall", "armory", "office", "coastguard", "flats", "raised_flats"}
SHORTCUTS = {"Livestock Island": .8, "Midtown": .3, "New Town": .35, "Old Town": .15, "The Harbor": .5, "Malady Square": .4}
BEACH_ROADS, TO_THE_SEA = {"South Rosenfelt Blvd", "South St"}, 95          # streets with boardwalks to the beach, and the longest one worth laying
# drawn by hand: kind, width, points in layout_cayo_third units
DRAWN = [("dirt", 1.8, at((1112, 156), (1117.5, 162), (1117.5, 188), (1121, 190), (1168, 190), (1171, 194), (1168, 198), (1121, 198), (1117.5, 194), (1117.5, 188))),
         ("paved", 1.8, at((1040, 114.5), (1056, 114.5))), ("paved", 1.8, at((1068, 117), (1068, 121))), ("paved", 1.8, at((1093, 117), (1093, 121)))]


class Paths:
    def __init__(self, lot):
        self.lot, self.island, self.dice, self.out = lot, lot.island, lot.dice, []

    def clear(self, line, width, own=None):
        return not self.lot.solid.hit(line.buffer(width / 2 + .15, cap_style=2), own)

    def add(self, kind, width, points, own=None, block=True):
        """Keeps a path if nothing stands on it."""
        line = LineString(points)
        if line.length < 1 or not self.clear(line, width, own) or kind != "boardwalk" and not self.island.land.contains(line):
            return False
        spots = [line.interpolate(s) for s in np.linspace(0, line.length, max(2, round(line.length / 2.5)))]
        self.out.append(dict(kind=kind, width=width, pts=[[round(p.x, 1), round(p.y, 1), round(max(self.island.ground(p.x, p.y), .3 if kind == "boardwalk" else -9), 2)] for p in spots]))
        if block:
            self.lot.walks.add(line.buffer(width / 2, cap_style=2))
        return True

    def march(self, spot, way, reach, goal, step=.5):
        """Walks in a straight line until the goal is met."""
        for n in range(1, int(reach / step)):
            p = spot + way * n * step
            if goal(Point(p)):
                return p
        return None

    def arrived(self, p):
        return self.lot.near_road(p) or self.lot.drives.hit(p)


def front_walks(c):
    for item in c.island.items:
        if item["type"] in DOORS:
            front, _ = axes(item["heading"])
            door = np.array(item["pos"][:2]) + front * (item["size"][1] / 2 - .1)
            end = c.march(door, front, 17, lambda p: c.arrived(p) or c.island.paved.contains(p))
            if end is not None:
                c.add("dirt" if item["type"] in ("trailer", "park_trailer") else "paved", 1.1, [door, end + front * .4], own=id(item))


def wander(a, b, dice):
    """A line between two points with a lazy bend in it."""
    a, b = np.array(a), np.array(b)
    side = np.array([-(b - a)[1], (b - a)[0]]) / (np.hypot(*(b - a)) or 1)
    lean, turns = dice.uniform(-1.6, 1.6), dice.choice((1, 2))
    return [a + (b - a) * t + side * lean * np.sin(t * np.pi * turns) for t in np.linspace(0, 1, 12)]


def shortcut(c, start, way, reach=115):
    """A worn track from one street through the block to the next, at the first angle that's clear."""
    for turn in (0, 12, -12, 24, -24):
        a = np.radians(turn)
        bent = np.array([way[0] * np.cos(a) - way[1] * np.sin(a), way[0] * np.sin(a) + way[1] * np.cos(a)])
        end = c.march(start + bent * 4, bent, reach, c.arrived)
        if end is not None and np.hypot(*(end - start)) > 14 and c.add("dirt", 1.2, wander(start, end + bent * .3, c.dice)):
            return True
    return False


def shortcuts(c, roads, drives):
    from populate import frontage
    for drive in drives:
        (x0, y0), (x1, y1) = drive["line"].coords
        way = np.array([x1 - x0, y1 - y0]) / drive["line"].length
        shortcut(c, np.array([x1, y1]) - way * .5, way, 70)
    for road in (r for r in roads if r["kind"] in ("street", "narrow", "avenue")):
        for s in np.arange(30, road["line"].length - 25, 55):
            x, y, heading = frontage(road["line"], float(s) + c.dice.uniform(-12, 12), c.dice.choice((1, -1)), road["width"] / 2 + road["walk"] - .2)
            if c.dice.random() < SHORTCUTS.get(c.island.district(x, y), 0):
                shortcut(c, np.array([x, y]), -axes(heading)[0])


def boardwalks(c, roads):
    """From the beach road over the sand, stopping short of the water."""
    from populate import frontage
    for road in (r for r in roads if r["name"] in BEACH_ROADS):
        for s in np.arange(20, road["line"].length - 10, 95):
            for side in (1, -1):
                x, y, heading = frontage(road["line"], float(s), side, road["width"] / 2 + road["walk"] - .2)
                way = -axes(heading)[0]
                sea = c.march(np.array([x, y]), way, TO_THE_SEA, lambda p: not c.island.land.contains(p))
                if sea is not None and np.hypot(*(sea - (x, y))) > 22:
                    c.add("boardwalk", 1.8, [(x, y), sea - way * 11])


def cemetery(c):
    """Paths from the middle of the cemetery out to the streets."""
    spot, last = c.island.districts["Conch Cemetery"].centroid, None
    for turn in range(0, 360, 6):
        end = c.march(np.array([spot.x, spot.y]), axes(turn)[0], 120, c.arrived)
        if end is not None and (last is None or turn - last > 60) and c.add("paved", 1.8, [(spot.x, spot.y), end]):
            last = turn


def fort_loop(c):
    """Round the fort and back to its road."""
    fort = next(i for i in c.island.items if i.get("name") == "Fort Zachary")
    front, side = axes(fort["heading"])
    w, d, _ = fort["size"]
    ring = [np.array(fort["pos"][:2]) + side * x * (w / 2 + 7) + front * y * (d / 2 + 7) for x, y in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))]
    c.add("dirt", 2.2, ring)
    road = min((r for r in c.lot.roads if r["name"] == "Fort Rd"), key=lambda r: r["line"].distance(Point(ring[2])))
    near = road["line"].interpolate(road["line"].project(Point(ring[2])))
    c.add("dirt", 2.2, [(near.x, near.y), ring[2]])


def run(lot, drives):
    c = Paths(lot)
    for kind, width, points in DRAWN:
        c.add(kind, width, c.island.metres(points))
    front_walks(c)
    c.add("boardwalk", 2.0, c.island.metres(at(*keys_grove.bend(keys_grove.WALK))))
    cemetery(c)
    fort_loop(c)
    boardwalks(c, lot.roads)
    shortcuts(c, lot.roads, drives)
    return c.out

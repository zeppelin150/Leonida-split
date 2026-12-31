"""The harbor promenade with its plaza, and the buildings that fill out the Coast Guard station.

Positions here are metres from the island's centre, east then north. The promenade follows the
shore wherever that runs, so it survives changes to the coast.
"""
import random

import numpy as np
from shapely.geometry import Point, box
from shapely.ops import linemerge, unary_union
from shapely.prepared import prep

import keys_pier

TYPES = {
    "coffee_stand": ((4.2, 3.2, 3.4), "food", ["cayo_coffee_stand_01", "cayo_coffee_stand_02"]),
    "food_truck": ((6.6, 2.6, 3.2), "food", ["cayo_food_truck_01"]),
    "dance_floor": ((16, 16, 5), "food", ["cayo_dance_floor_01"]),
    "dj_stage": ((11, 6, 5.5), "food", ["cayo_dj_stage_01"]),
    "fountain": ((8, 8, 3), "civic", ["sb_01b_build4e_01_fountain"]),
    "bandstand": ((9, 9, 6.5), "civic", ["ky_29b_bd_gazebo_01"]),
    "outdoor_gym": ((18, 11, 3), "beach", ["prop_am_barbell_benchpress_castiron_01a"]),
    "gym": ((26, 20, 8), "shop", ["cayo_gym_01"]),                     # interior is dn32c_gym_1
    "gun_shop": ((20, 16, 6.5), "shop", ["tw3_05_gun_shop"]),
    "launch_house": ((9, 16, 7), "work", ["tw10_08d_boathouse_02"]),
    "ops_center": ((24, 15, 11), "base", ["cayo_cg_ops_center_01"]),
    "radar_mast": ((6, 6, 24), "base", ["ky_27_am_e_tower_mono_03b_cln"]),
}
NAMES = {"gun_shop": "Ammu-Nation", "gym": "Iron Conch Gym", "coffee_stand": "Café con Conch", "dj_stage": "Sunset party"}


def spots(kind, heading, *points):
    """Set pieces, turned into the padded layout units keys_sets uses."""
    return [(kind, (x + 2130) / 2, (1236 - y) / 2, heading) for x, y in points]


STATION = [
    *spots("barracks", 180, (-1438, -229)), *spots("barracks", 0, (-1438, -286)), *spots("flagpole", 90, (-1460, -257)),
    *spots("mess_hall", 270, (-1372, -235)), *spots("armory", 270, (-1372, -262)), *spots("ops_center", 270, (-1370, -289)),
    *spots("truck_yard", 180, (-1335, -306)), *spots("heli_hangar", 90, (-1370, -393)), *spots("barracks", 0, (-1310, -531)),
    *spots("radar_mast", 270, (-1283, -352)), *spots("guard_tower", 270, (-1457, -242), (-1419, -418)), *spots("guard_tower", 180, (-1277, -421), (-1276, -541)),
    *spots("gabion", 0, (-1408, -224), (-1290, -462)), *spots("fuel_tank", 270, (-1414, -404), (-1414, -398)),
    *spots("launch_house", 270, (-1435, -346), (-1435, -362), (-1435, -378)),
]
PIECES = [
    *spots("dance_floor", 180, (-1478, -40)), *spots("dj_stage", 180, (-1478, -26)), *spots("fountain", 0, (-1514, -38)), *spots("bandstand", 0, (-1300, -46)),
    *spots("coffee_stand", 90, (-1537, -58)), *spots("coffee_stand", 0, (-1500, -63), (-1405, -58), (-1350, -52), (-1238, -42)), *spots("coffee_stand", 270, (-1612, -120)), *spots("coffee_stand", 180, (-1530, 98)),
    *spots("food_truck", 0, (-1478, -66), (-1466, -66)), *spots("outdoor_gym", 180, (-120, -800)),
    *spots("launch_house", 90, (-1518, 30), (-1518, 48), (-1517, 66)), *spots("launch_house", 270, (438, 762), (438, 780), (438, 798)),
]
FORECOURTS = [keys_pier.FORECOURT]          # the paving in front of Mile End Pier
YARDS = [box(-1466, -273, -1406, -242), box(-1424, -424, -1403, -334), box(-1358, -294, -1312, -287), box(-1388, -330, -1328, -318)]          # concrete at the station
WINDOW = box(-1672, -190, -1194, 140)
PLAZA = [box(-1543, -71, -1456, -8), box(-1650, -172, -1604, -100)]


def level(kind):
    """Floating things sit at the water; everything else on the ground."""
    return 0.0 if kind in ("launch_house", "mile_pier") else 0.6 if "jetty" in kind else None


def parts(shape):
    return [g for g in getattr(shape, "geoms", [shape]) if g.geom_type == "Polygon" and g.area > 60]


def lines(shape):
    merged = linemerge(shape) if shape.geom_type == "MultiLineString" else shape
    return [g for g in getattr(merged, "geoms", [merged]) if g.length > 25]


class Waterfront:
    """Works out the paving, keeps buildings off it, then dresses it."""

    def __init__(self, island):
        self.island, self.dice = island, random.Random("waterfront")
        land = max(getattr(island.land, "geoms", [island.land]), key=lambda g: g.area).intersection(WINDOW.buffer(30))
        plaza = unary_union(PLAZA).intersection(land.buffer(-3))
        band = land.buffer(-3).difference(land.buffer(-11.5)).intersection(WINDOW)
        self.tile = band.union(plaza).buffer(1.5).buffer(-1.5).difference(island.roads.buffer(.3)).intersection(land.buffer(-2.5))
        self.lawn = land.buffer(-11.5).intersection(WINDOW).difference(unary_union([plaza, island.roads.buffer(.2)]))
        self.walks = [line for line in lines(land.buffer(-7).boundary.intersection(WINDOW))]
        self.inner = [line for line in lines(land.buffer(-10.6).boundary.intersection(WINDOW))]
        self.outer = [line for line in lines(land.buffer(-3.9).boundary.intersection(WINDOW))]
        island.block(unary_union([self.tile, *FORECOURTS]))
        self.ground = [["tile", self.cells(self.tile, 4, .13)], ["lawn", self.cells(self.lawn, 6, .05)],
                       ["path", self.cells(unary_union(YARDS + FORECOURTS).intersection(island.land.buffer(-1)).difference(island.roads), 6, .09)]]

    def cells(self, shape, step, lift):
        """The surface cut into small pieces that follow the ground."""
        out = []
        for part in parts(shape):
            x0, y0, x1, y1 = part.bounds
            ready = prep(part)
            for x in np.arange(np.floor(x0 / step) * step, x1, step):
                for y in np.arange(np.floor(y0 / step) * step, y1, step):
                    square = box(x, y, x + step, y + step)
                    if ready.intersects(square):
                        out += [self.piece(g, lift) for g in parts_of(square if ready.contains(square) else part.intersection(square))]
        return out

    def piece(self, shape, lift):
        return [[round(x, 2), round(y, 2), round(self.island.ground(x, y) + lift, 2)] for x, y in list(shape.exterior.coords)[:-1]][::shape.exterior.is_ccw * 2 - 1]

    def along(self, runs, step):
        """Points along the shore with the heading out to sea."""
        for line in runs:
            for s in np.arange(step / 2, line.length - 1, step):
                a, b, p = line.interpolate(max(s - 2, 0)), line.interpolate(s + 2), line.interpolate(s)
                across = np.array([b.y - a.y, a.x - b.x]) / (np.hypot(b.x - a.x, b.y - a.y) or 1)
                if self.island.land.contains(Point(p.x + across[0] * 13, p.y + across[1] * 13)):
                    across = -across
                yield p.x, p.y, round(float(np.degrees(np.arctan2(*across)))) % 360

    def free(self, x, y, gap=1.0):
        spot = Point(x, y).buffer(gap)
        return self.island.land.contains(spot) and self.island.clear(spot) and not self.island.roads.intersects(spot)

    def planting(self):
        """Lamps on the sea side, palms on the inner side, shade trees and beds on the lawn."""
        from keys_scatter import point
        out = [point(self.island, "street_light", x, y, (h + 180) % 360, self.dice) for x, y, h in self.along(self.outer, 24) if self.free(x, y, .5)]
        out += [point(self.island, "royal_palm", x, y, h, self.dice) for x, y, h in self.along(self.inner, 13) if self.free(x, y, 1.2)]
        inside = prep(self.lawn.buffer(-2))
        x0, y0, x1, y1 = self.lawn.bounds
        for _ in range(900):
            x, y = self.dice.uniform(x0, x1), self.dice.uniform(y0, y1)
            kind = self.dice.choice(("shade", "palm", "bougainvillea", "bush", "bush", "agave", "seagrape", "hedge"))
            if inside.contains(Point(x, y)) and self.free(x, y, 2.6 if kind == "shade" else 1.4):
                out.append(point(self.island, kind, x, y, self.dice.randrange(360), self.dice))
        return out

    def furnish(self, clutter):
        """Benches facing the water, planters, bins, tables on the plaza and boards by the stands."""
        for n, (x, y, heading) in enumerate(self.along(self.inner, 6.5)):
            kind = ("bench", "planter", "bench", "potted_plant", "bench", "bin", "bike_rack", "bench", "planter")[n % 9]
            clutter.put(kind, x, y, heading)
        for shape in PLAZA:
            x0, y0, x1, y1 = shape.bounds
            for x in np.arange(x0 + 6, x1 - 4, 7.5):
                for y in np.arange(y0 + 5, y1 - 4, 7.5):
                    clutter.put(self.dice.choice(("cafe_table", "cafe_table", "planter", "bench")), x + self.dice.uniform(-1, 1), y + self.dice.uniform(-1, 1), self.dice.randrange(360))


def parts_of(shape):
    return [g for g in getattr(shape, "geoms", [shape]) if g.geom_type == "Polygon" and g.area > .05]


def strolls(front, longest=150.0):
    """The promenade as lines for walkers, in stretches."""
    for line in front.walks:
        count = max(1, round(line.length / longest))
        for n in range(count):
            a, b = line.length * n / count, line.length * (n + 1) / count
            spots_ = [line.interpolate(s) for s in np.linspace(a, b, max(2, round((b - a) / 5)))]
            yield [[round(p.x, 2), round(p.y, 2), round(front.island.ground(p.x, p.y) + .15, 2)] for p in spots_]


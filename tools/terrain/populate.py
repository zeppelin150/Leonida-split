#!/usr/bin/env python3
"""Puts buildings, docks, trees and street props on Cayo Hueso.

    python3 tools/terrain/populate.py OUT_DIR

Run after plan.py. Writes <key>_placements.json: one entry per object with a GTA VI model
name, position in metres from the island's centre, and heading. The game's own buildings take
up the room they really need (game_models.py). Deterministic: same input, same island.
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

import game_models
import keys_airport
import keys_base
import keys_catalog as cat
import keys_groups
import keys_grove
import keys_livestock
import keys_lots
import keys_parking
import keys_scatter
import keys_security
import keys_services
import keys_sets
import keys_ships
import keys_lawns
import keys_owned
import keys_pier
import keys_port
import keys_unique
import keys_waterfront
import level_lots
import air_link
import event_places
import fleet_check
import fleet_plan
import fleet_types
import outer_ground
import outer_places
import outer_types
import stray_check
import plan
import press_ground
from layout_cayo_third import at
from regions import CAYO_THIRD


ON_APRON = {*keys_airport.TYPES, *keys_security.FLIGHT, "hangar", "small_hangar", "heli_hangar", "fuel_tank"}     # may touch the apron they serve


def rectangle(x, y, heading, w, d):
    """Footprint whose front faces the heading (degrees clockwise from north)."""
    a = np.radians(heading)
    front, side = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
    c = np.array([x, y])
    return Polygon([c + front * d / 2 * i + side * w / 2 * j for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))])


class Island:
    """The ground, what is already on it, and what has been placed."""

    def __init__(self, cfg, out, sizes, open_ground=keys_base.OPEN, outer=outer_ground.Outer):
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
        self.kept_clear = unary_union([self.roads, self.paved.buffer(6), *[Polygon(self.metres(p)) for p in open_ground]])
        self.busy = prep(self.kept_clear)
        self.items, self.shapes, self.cells = [], [], {}
        self.uses, self.places, self.lots = {}, {}, []
        self.outer = outer(self.height, self.size)

    def metres(self, points):
        return plan.to_metres(points, self.cfg, self.source)

    def block(self, shape):
        """Keeps buildings and trees off a piece of ground."""
        self.kept_clear = unary_union([self.kept_clear, shape])
        self.busy = prep(self.kept_clear)

    def on_lot(self, x, y):
        return keys_lots.on_any(self.lots, x, y)

    def ground(self, x, y):
        rows, cols = self.height.shape
        r, c = int((0.5 - y / self.size[1]) * (rows - 1)), int((x / self.size[0] + 0.5) * (cols - 1))
        inside = 0 <= r < rows and 0 <= c < cols
        return self.outer.ground(x, y, float(self.height[r, c]) if inside else None)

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

    def order(self, kind, x, y):
        """The models of a type, best first: one that isn't already standing close by, suits the street and is least used."""
        widest = cat.WIDEST.get(self.district(x, y), 1e9)

        def score(model):
            spots = self.places.get(model, ())
            close = min((abs(a - x) + abs(b - y) for a, b in spots), default=1e9)
            return (close < 90, self.size_of(kind, model)[0] > widest, self.uses.get(model, 0), -close)
        return sorted(cat.TYPES[kind][2], key=score)

    def pick(self, kind, x, y):
        return self.order(kind, x, y)[0]

    def options(self, kind, x, y):
        """Models to try on a spot, best first, with their frontage and depth. One no smaller than another that has just failed is skipped."""
        failed = []
        for model in self.order(kind, x, y):
            w, d, _ = self.size_of(kind, model)
            if not any(w >= a and d >= b for a, b in failed):
                yield model, w, d
                failed.append((w, d))

    def snug(self, kind, x, y, heading, spare=7.0, gap=0.0):
        """The model for a spot laid out by hand, where there's little more room than this type was planned with."""
        wide, deep, _ = cat.TYPES[kind][0]

        def fits(model):
            w, d, _ = self.size_of(kind, model)
            return w <= wide + spare and d <= deep + spare and self.clear(rectangle(x, y, heading, w, d), gap)
        models = self.order(kind, x, y)
        return next((m for m in models if fits(m)), min(models, key=lambda m: self.size_of(kind, m)[0] * self.size_of(kind, m)[1]))

    def size_of(self, kind, model=None):
        return self.sizes.get(model, cat.TYPES[kind][0])

    def real(self, kind):
        """The size of the first model of a type."""
        return self.size_of(kind, cat.TYPES[kind][2][0])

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


def try_lot(island, road, s, side, kind, gap, setback, only=None):
    """Puts up the best model of a type that fits here. Returns how much street it took, or 0."""
    line, (w, d, _) = road["line"], island.size_of(kind, only)
    edge = road["width"] / 2 + road["walk"] + setback + cat.SETBACK.get(kind, 0)
    x, y, _ = frontage(line, s + w / 2, side, edge + d / 2)
    for model, w, d in ((only, w, d),) if only else island.options(kind, x, y):
        x, y, heading = frontage(line, s + w / 2, side, edge + d / 2)
        shape = rectangle(x, y, heading, w, d)
        if island.fits(shape, gap):
            island.put(kind, x, y, heading, model, shape)
            return w + gap
    return 0.0


def lots_on(island, roads, district, name):
    lots = [(r, s, side) for r in roads if r["name"] == name for s in range(8, int(r["line"].length) - 8, 12) for side in (1, -1)]
    return [lot for lot in lots if island.district(*frontage(lot[0]["line"], lot[1], lot[2], 25)[:2]) == district]


def first_lot(island, lots, kind):
    """The best model that fits any of these lots, behind its own parking lot if it's the sort of building that has one."""
    models = list({island.size_of(kind, m): m for m in reversed(island.order(kind, 0, 0))}.values())[::-1]
    parking = keys_services.BEHIND_LOT.get(kind)
    behind = parking and any(keys_lots.try_site(island, *lot, kind, model, parking) for model in models for lot in lots)
    return behind or any(try_lot(island, *lot, kind, 4.0, 5.0, model) for model in models for lot in lots)


def fixed_lots(island):
    """Airport and beach lots, drawn by hand."""
    for (px, py), w, d, heading, fill, share in keys_airport.LOTS:
        keys_lots.reserve(island, *island.metres([(px, py)])[0], heading, w, d, fill, share)["gate"] = 4.9
    for spot, w, d, heading in keys_services.BEACH_LOTS:
        keys_lots.reserve(island, *island.metres(at(spot))[0], heading, w, d, "cars", .55)["gate"] = 13.0


def one_offs(island, roads):
    missed = []
    for kind, district, name in cat.FIRST:
        lots = lots_on(island, roads, district, name)
        random.Random(f"{kind}{len(island.items)}").shuffle(lots)
        if not first_lot(island, lots, kind):
            missed.append((kind, district))
    return missed


def recipe(island, road, s, side, book):
    if book is cat.STREETS and road["name"] in cat.MAIN_STREETS:
        return cat.MAIN_STREETS[road["name"]]
    x, y, _ = frontage(road["line"], s, side, road["width"] / 2 + road["walk"] + 8)
    return book.get(island.district(x, y))


def smaller(island, road, s, side):
    """What to try on a lot that is too tight for anything the street usually has."""
    return cat.GAPS.get(island.district(*frontage(road["line"], s, side, road["width"] / 2 + road["walk"] + 8)[:2]), ()) if cat.GAPS else ()


def build_lot(island, road, s, side, here, dice):
    """Tries up to three building types on one lot. Returns how far to move along."""
    mix, gap, setback, share, *deep = here
    if dice.random() > share:
        return dice.uniform(9, 18)
    if deep and dice.random() < deep[0][0]:
        setback = deep[0][1]
    for kind in [*dict.fromkeys(dice.choices([k for k, _ in mix], [n for _, n in mix], k=3)), *smaller(island, road, s, side)]:
        step = try_lot(island, road, s, side, kind, gap, setback + dice.uniform(0, 1.2))
        if step:
            return step
    return 2.0


def fill_side(island, road, side, dice, book):
    s, end = road.get("first", 4.0), road["line"].length - 4
    while s < end:
        here = recipe(island, road, s, side, book)
        s += build_lot(island, road, s, side, here, dice) if here else 2.0


def streets(island):
    roads = [dict(r, line=LineString([p[:2] for p in r["pts"]])) for r in island.plan["roads"] if sum(r["deck"]) < len(r["deck"]) / 2]
    return sorted((r for r in roads if r["line"].length > 20), key=lambda r: (r["name"] not in cat.MAIN_STREETS, -r["width"], -r["line"].length))


def set_pieces(island):
    skipped = []
    for kind, px, py, heading in keys_sets.PIECES:
        x, y = island.metres([(px, py)])[0]
        model = island.snug(kind, x, y, heading, keys_sets.SPARE.get(kind, 7.0))
        shape = rectangle(x, y, heading, *island.size_of(kind, model)[:2])
        if shape.intersects(island.roads) and kind != "coastguard_jetty" or not island.clear(shape):
            skipped.append((kind, px, py))
            continue
        island.put(kind, x, y, heading, model, shape, keys_waterfront.level(kind))
    return skipped


def overlaps(shapes):
    tree = STRtree(shapes)
    return sum(1 for n, s in enumerate(shapes) for m in tree.query(s) if m > n and s.intersection(shapes[m]).area > 0.1)


def in_the_way(island, solid):
    return sum(s.intersects(island.roads) for i, s in solid if i["type"] != "checkpoint")


def problems(island):
    """Counts anything standing in water, on a road or through a neighbour."""
    solid = [(i, s) for i, s in zip(island.items, island.shapes) if i["type"] not in keys_scatter.ON_WATER]
    return dict(in_water=sum(not island.land.contains(s) for _, s in solid), on_road=in_the_way(island, solid),
                on_runway=sum(s.intersection(island.paved).area > 1 and i["type"] not in ON_APRON for i, s in solid),
                overlapping=overlaps([s for i, s in solid if i["type"] not in keys_airport.PLANES + ("air_bridge",)]))


def put_names(island):
    names = {**keys_waterfront.NAMES, **outer_types.NAMES, **keys_pier.NAMES, **fleet_types.NAMES}
    for item in island.items:
        if item["type"] in names:
            item["name"] = names[item["type"]]


def fill_streets(island, roads, drives):
    """Lots along every street, then behind them, then along the shared driveways."""
    runs = [(f"{n}/", road, book) for book in (cat.STREETS, cat.BEHIND) for n, road in enumerate(roads)]
    runs += [(f"drive {n}/", drive, {"Livestock Island": keys_livestock.BEHIND}) for n, drive in enumerate(drives)]
    for seed, road, book in runs:
        for side in (1, -1):
            fill_side(island, road, side, random.Random(f"{seed}{side}"), book)


def run(cfg, out):
    island = Island(cfg, out, game_models.sizes(cat.TYPES))
    front = keys_waterfront.Waterfront(island)
    keys_port.reserve(island)
    roads = streets(island)
    skipped = set_pieces(island)
    keys_security.helicopters(island)
    island.gates = keys_security.checkpoints(island)
    fixed_lots(island)
    keys_unique.register(island)
    moved, lost = keys_unique.place(island, roads)
    keys_groups.marinas(island)
    skipped += keys_ships.launch(island)
    missed = one_offs(island, roads)
    put_names(island)
    keys_groups.courts(island)
    drives = keys_parking.driveways(island, roads)
    fill_streets(island, roads, drives)
    keys_scatter.docks(island)
    points = keys_scatter.points(island, roads)
    points += keys_grove.points(island)
    points += front.planting()
    island.front = front
    town = keys_parking.run(island, roads, drives, points)
    checks = problems(island)
    owned = keys_owned.run(island, town)
    paving, lamps = keys_port.run(island, town, points)
    front.ground.append(paving)
    pier, more = keys_pier.run(island, town, points)
    far = outer_places.run(island)
    rounds, town["life"]["boats"] = town["life"]["boats"], []
    extra = outer_places.merge(far, town, points)
    extra["lamps"] += lamps + more
    extra["areas"].append(keys_pier.area())
    island.items = air_link.vacate(island.items) + pier + far.items
    fleet = fleet_plan.run(island, island.items, far, rounds)
    town["life"]["fleet_boats"] = fleet.boats
    events = event_places.run(island, town, fleet.open, points)
    report = dict(objects=len(island.items), points=len(points), vehicles=len(town["vehicles"]), props=len(town["props"]), paths=len(town["paths"]), people=len(town["life"]["people"]) + len(town["life"]["walkers"]), animals=sum(g["count"] for g in town["life"]["wildlife"]), traffic=len(town["life"]["fleet"]), fleet=len(fleet.boats), lots=len(island.lots), models=len(island.uses), most_repeated=max(island.uses.values()),
                  not_placed=skipped + missed + lost, unique_moved_m=moved, **checks)
    data = dict(island=cfg["title"], centre=list(cfg["world_centre"]), report=report, objects=island.items, points=points,
                lots=island.lots, ground=front.ground + far.ground, owned=owned, outer=extra, events=events, drives=[dict(width=d["width"], pts=d["pts"]) for d in drives], **town)
    report["grass_ha"] = keys_lawns.run(island, out, data)
    report["strays"] = stray_check.strays(island, data)
    report["ground"] = level_lots.run(island, data, out / cfg["key"])
    (out / f"{cfg['key']}_placements.json").write_text(json.dumps(data, separators=(",", ":")))
    report["pressed"] = press_ground.run(out, cfg["key"])
    print(cfg["title"], report)
    for touch in fleet_check.run(fleet.boats, island.items, island.land, fleet_plan.size_of):
        print("   boat touches something:", *touch)
    return island


if __name__ == "__main__":
    run(CAYO_THIRD, pathlib.Path(sys.argv[1]))

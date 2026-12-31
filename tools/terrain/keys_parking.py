"""Driveways and parked vehicles.

Driveways go in before the houses, so houses keep clear of them. Vehicles go in last, wherever
one fits: under raised homes, in carports, beside houses, nose-in at shops and along the kerb.
"""
import random

import numpy as np
from shapely.geometry import LineString, Point
from shapely.prepared import prep

import keys_airport
import keys_catalog
import keys_clutter
import keys_green
import keys_lots
import keys_paths
import keys_flights
import keys_patrols
import keys_people
import keys_routines
import keys_security
import keys_traffic
import keys_transit
import keys_vehicles as cars
import keys_wildlife
from keys_groups import axes
from layout_cayo_third import at


class Taken:
    """Shapes on a coarse grid, for quick overlap checks."""

    def __init__(self, cell=20):
        self.cell, self.grid = cell, {}

    def squares(self, shape):
        x0, y0, x1, y1 = (int(v // self.cell) for v in shape.bounds)
        return [(i, j) for i in range(x0, x1 + 1) for j in range(y0, y1 + 1)]

    def add(self, shape, tag=None):
        for s in self.squares(shape):
            self.grid.setdefault(s, []).append((shape, tag))

    def hit(self, shape, but=None):
        return any((but is None or tag != but) and other.intersects(shape) for s in self.squares(shape) for other, tag in self.grid.get(s, ()))


def driveways(island, roads):
    """Shared gravel drives into the middle of the blocks on Livestock Island."""
    out = []
    for road in (r for r in roads if r["kind"] in ("street", "avenue") and r["line"].length > 40):
        for side in (1, -1):
            s = 20.0
            while s < road["line"].length - 14:
                drive = driveway(island, road, s, side)
                out += [drive] if drive else []
                s += 38.0 if drive else 4.0
    return out


def driveway(island, road, s, side, width=3.6, reach=34.0):
    """One drive off the road, or nothing if the way is blocked."""
    from populate import frontage
    x, y, heading = frontage(road["line"], s, side, road["width"] / 2 + road["walk"] + .4)
    front, _ = axes(heading)
    shape = LineString([(x, y), (x - front[0] * reach, y - front[1] * reach)]).buffer(width / 2 + .3, cap_style=2)
    if island.district(x, y) != "Livestock Island" or not island.fits(shape, 1.0):
        return None
    island.block(shape)
    start = np.array([x, y]) + front * (road["walk"] + .4)
    steps = [start - front * d for d in np.linspace(0, reach + road["walk"], 14)]
    return dict(name="Driveway", kind="driveway", width=width, walk=0.0, line=LineString([steps[0], steps[-1]]), first=14.0,
                pts=[[round(float(px), 1), round(float(py), 1), round(island.ground(px, py), 2)] for px, py in steps])


class Lot:
    """Keeps track of what is parked and what is in the way."""

    def __init__(self, island, dice):
        self.island, self.dice, self.vehicles = island, dice, []
        self.solid, self.parked = Taken(), Taken()
        for item, shape in zip(island.items, island.shapes):
            self.solid.add(shape, id(item))
        self.drives, self.walks = Taken(), Taken()
        self.streets = prep(island.roads)

    def near_road(self, p):
        return self.streets.contains(p)

    def shape(self, kind, x, y, heading):
        from populate import rectangle
        w, d, _ = cars.TYPES[kind][0]
        return rectangle(x, y, heading, w + .25, d + .3)

    def park(self, kind, x, y, heading, z=None, own=None, on_road=False):
        shape = self.shape(kind, x, y, heading)
        blocked = self.solid.hit(shape, own) or self.parked.hit(shape) or not self.island.land.contains(shape)
        if blocked or not on_road and (shape.intersects(self.island.roads) or self.drives.hit(shape) or self.walks.hit(shape)):
            return False
        self.parked.add(shape)
        z = self.island.ground(x, y) if z is None else z
        self.vehicles.append(dict(type=kind, model=self.dice.choice(cars.TYPES[kind][1]), pos=[round(float(x), 2), round(float(y), 2), round(float(z), 2)],
                                  heading=round(float(heading) % 360, 1), district=self.island.district(x, y)))
        return True

    def pick(self, district, small=True):
        mix = [(k, n) for k, n in cars.CROWD.get(district, cars.RESIDENTS) if small or k not in ("scooter", "golf_cart")]
        return self.dice.choices([k for k, _ in mix], [n for _, n in mix])[0]


def at_home(lot, item):
    """Under the house or in the carport first, then beside it, then out front."""
    share, kind = cars.AT_HOME.get(item["district"], 0), item["type"]
    w, d, _ = item["size"]
    under = cars.UNDER.get(kind) or [(w / 2 + past, y, turn) for past, y, turn in cars.COURT.get(kind, ())]
    beside = [(w / 2 + 1.4, d / 2 - 2.6, 0), (-w / 2 - 1.4, d / 2 - 2.6, 0), (w / 4, d / 2 + 3, 180), (-w / 4, d / 2 + 3, 0)]
    wanted = len(under) if len(under) > 4 else 1 + (lot.dice.random() < .25)
    for x, y, turn in [*under, *(beside if kind in cars.HOMES else [])]:
        if wanted and lot.dice.random() < share:
            wanted -= place(lot, item, x, y, turn, lot.pick(item["district"], False))


def place(lot, item, x, y, turn, kind):
    front, side = axes(item["heading"])
    spot = np.array(item["pos"][:2]) + side * x + front * y
    below = (x, y, turn) in cars.UNDER.get(item["type"], ())
    if below and kind == "truck":
        kind = "pickup"
    return lot.park(kind, *spot, item["heading"] + turn, own=id(item) if below else None)


def nose_in(lot, item):
    """A row facing the front of a shop, workshop or public building. Freight places get box trucks."""
    w, d, _ = item["size"]
    freight = item["type"] in cars.FREIGHT and item["district"] != "Merryweather Key"
    for x in np.arange(-w / 2 + 1.7, w / 2 - 1, 3.3 if freight else 3.0):
        if lot.dice.random() < .65:
            kind = lot.dice.choice(["truck", "truck", "truck", "van", "pickup"]) if freight else lot.pick(item["district"], False)
            place(lot, item, float(x), d / 2 + (4.9 if kind == "truck" else 3.2), 180, kind)


def yard_trucks(lot, item):
    """Box trucks backed into the bays of a fenced yard."""
    for i in range(8):
        if lot.dice.random() < .8:
            front, side = axes(item["heading"])
            spot = np.array(item["pos"][:2]) + side * (-item["size"][0] / 2 + 3.1 + i * 3.4) + front * (-item["size"][1] / 2 + 4.6)
            lot.park("truck", *spot, item["heading"], own=id(item))


def airside(lot):
    """Ground crew vehicles on the apron and pick-ups at the terminal kerb."""
    island = lot.island
    for kind, heading, spots in keys_airport.CREW:
        for x, y in island.metres(at(*spots)):
            lot.park(kind, x, y, heading, on_road=True)
    road = next(r for r in lot.roads if r["name"] == "Terminal Dr")
    for kind, px in keys_airport.CURB:
        x, y = island.metres(at((px, 821)))[0]
        near = road["line"].project(Point(x, y))
        cx, cy, z = level(road, near)
        lot.park(kind, cx, cy + road["width"] / 2 - 1.2, 270, z, on_road=True)


def trailers(lot, item):
    """A boat on a trailer down the side of a yard."""
    w, d, _ = item["size"]
    if lot.dice.random() < cars.BOATS[item["district"]]:
        for x in (-w / 2 - 1.6, w / 2 + 1.6):
            if place(lot, item, x, -d / 2 + 2.5, 0, "boat_trailer"):
                return


def level(road, s):
    p = road["line3"].interpolate(s)
    return p.x, p.y, p.z + .07


def kerb(lot, road):
    """Cars along the edge of a street, facing the way the traffic goes."""
    sides = cars.KERB_ROADS.get(road["name"], cars.KERB.get(road["kind"], 0))
    if not sides or road["name"] in cars.NO_KERB:
        return
    first = 1 if int(road["pts"][0][0]) % 2 else -1
    for side in (first, -first)[:sides]:
        for s in np.arange(12, road["line"].length - 12, 6.1):
            slot(lot, road, float(s) + lot.dice.uniform(-.3, .3), side)


def slot(lot, road, s, side):
    x, y, z = level(road, s)
    a, b = road["line"].interpolate(s - 2), road["line"].interpolate(s + 2)
    along = np.array([b.x - a.x, b.y - a.y])
    along /= np.hypot(*along) or 1
    out = np.array([along[1], -along[0]]) * side
    heading = np.degrees(np.arctan2(along[0], along[1])) + (180 if side < 0 else 0)
    x, y = x + out[0] * (road["width"] / 2 - 1.15), y + out[1] * (road["width"] / 2 - 1.15)
    district = lot.island.district(x, y)
    kind = lot.pick(district)
    if lot.dice.random() > cars.FULL.get(district, 0) or lot.drives.hit(Point(x, y).buffer(3.2)) or crossing(lot, road, x, y):
        return
    if kind != "scooter":
        lot.park(kind, x, y, heading, z, on_road=True)
        return
    for n in range(4):
        step = along * (n - 1.5) * 1.15
        lot.park("scooter", x + step[0], y + step[1], heading + 78, z, on_road=True)


def crossing(lot, road, x, y):
    p = Point(x, y)
    return any(r is not road and r["line"].distance(p) < r["width"] / 2 + 4 for r in lot.roads if abs(r["pts"][0][0] - x) + abs(r["pts"][0][1] - y) < 900)


def set_up(island, roads, drives, points):
    from populate import rectangle
    lot = Lot(island, random.Random("parking"))
    lot.roads = roads
    for road in roads:
        road["line3"] = LineString(road["pts"])
    for drive in drives:
        lot.drives.add(drive["line"].buffer(drive["width"] / 2, cap_style=2))
    for spot in island.lots:
        lot.drives.add(rectangle(spot["x"], spot["y"], spot["heading"], spot["w"], spot["d"]))
        lot.drives.add(rectangle(*keys_lots.spot(spot, 0, spot["d"] / 2 + spot["gate"] / 2), spot["heading"], keys_lots.GATE, spot["gate"]))
    for _, _, x, y, _, _ in points:
        lot.solid.add(Point(x, y).buffer(.35))
    return lot


def at_building(lot, item):
    kind = item["type"]
    if kind == "truck_yard":
        yard_trucks(lot, item)
    elif kind in cars.ROWS and not item.get("lot"):
        nose_in(lot, item)
    elif kind in cars.HOMES or kind in cars.UNDER:
        at_home(lot, item)


def at_buildings(lot, items):
    for item in items:
        at_building(lot, item)
    for item in items:
        if item["district"] in cars.BOATS and item["type"] in cars.HOMES:
            trailers(lot, item)


def lot_planting(island, points):
    """Trees and hedges in the parking lots."""
    for spot in island.lots:
        points += [[kind, keys_catalog.POINTS[kind][0], round(float(x), 1), round(float(y), 1), round(island.ground(x, y), 2), round(spot["heading"])] for kind, x, y in keys_lots.green(spot)
                   if island.land.contains(Point(x, y)) and not island.roads.intersects(Point(x, y).buffer(.5))]


def living(island, lot, clutter, points, paths, routes):
    """People, animals and traffic, and then the reef."""
    out = dict(flights=keys_flights.run(island), boats=keys_patrols.boats(island), routines=keys_routines.run(lot), **keys_people.run(lot, clutter.out, points, paths), wildlife=keys_wildlife.run(island, lot), **keys_traffic.run(island, random.Random("traffic"), routes))
    points += keys_wildlife.seabed(island, [i["pos"][:2] for i in island.items if i["type"].startswith("wreck_")])
    return out


def run(island, roads, drives, points):
    """Lots and roadworks, then cars at buildings and along the kerb, then everything small, then plants."""
    lot_planting(island, points)
    lot = set_up(island, roads, drives, points)
    paths = keys_paths.run(lot, drives)
    clutter = keys_clutter.Clutter(lot)
    for spot in island.lots:
        keys_lots.fill(lot, spot)
    airside(lot)
    for name, fraction in cars.ROADWORKS:
        keys_clutter.repairs(clutter, name, fraction)
    keys_clutter.boxes(roads)
    routes = keys_transit.lines(island)
    bus_lines = keys_transit.build(lot, clutter, routes)
    keys_security.secure(clutter, island.gates)
    island.front.furnish(clutter)
    keys_clutter.patios(clutter)
    at_buildings(lot, island.items)
    for road in roads:
        kerb(lot, road)
    keys_clutter.scatter(clutter)
    keys_clutter.airport(clutter)
    keys_green.run(lot, points)
    life = living(island, lot, clutter, points, paths, routes)
    return dict(life=life, vehicles=lot.vehicles, props=clutter.out, wires=clutter.wires, paths=paths, bus_lines=bus_lines)

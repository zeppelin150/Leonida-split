"""Planting that makes yards and streets look lived in: hedges, bushes, flowers and street trees."""
import numpy as np
from shapely.geometry import Point

import keys_vehicles as cars
from keys_groups import axes

SIZES = {"bush": .7, "hedge": .9, "bougainvillea": .9, "banana": .9, "seagrape": 1.2, "agave": .6, "palm": .5, "shade": .7, "mango": 1.6, "royal_palm": .5}
# how green each district is: yards, trees behind houses, street trees
LUSH = {"Old Town": (1, .85, .75), "Villa Bahama": (1, .85, .7), "Midtown": (.95, .8, .7), "New Town": (.85, .7, .6), "Livestock Island": (.65, .5, .35), "Malady Square": (.7, .4, .55),
        "The Harbor": (.4, .25, .25)}
CANOPY = {"Old Town": ["shade", "shade", "palm", "mango"], "Villa Bahama": ["shade", "palm", "mango"], "Midtown": ["shade", "palm", "mango"], "New Town": ["palm", "shade", "mango"], "Livestock Island": ["palm", "seagrape", "shade"]}


class Garden:
    def __init__(self, lot, points):
        self.lot, self.dice, self.points, self.models = lot, lot.dice, points, None

    def plant(self, kind, x, y, heading=0, models=None):
        import keys_catalog
        shape, island = Point(x, y).buffer(SIZES[kind]), self.lot.island
        busy = any(t.hit(shape) for t in (self.lot.solid, self.lot.parked, self.lot.drives, self.lot.walks))
        if busy or shape.intersects(island.roads) or not island.land.contains(shape) or island.on_lot(x, y):
            return False
        self.lot.solid.add(Point(x, y).buffer(SIZES[kind] * .7))
        self.points.append([kind, self.dice.choice(models or keys_catalog.POINTS[kind]), round(float(x), 1), round(float(y), 1), round(island.ground(x, y), 2), round(float(heading)) % 360])
        return True


def yard(g, item):
    """Hedge or flowers along the front, bushes at the corners, something tall behind."""
    yards, trees, _ = LUSH.get(item["district"], (0, 0, 0))
    front, side = axes(item["heading"])
    w, d, _ = item["size"]
    dice, home = g.dice, np.array(item["pos"][:2])

    def put(kind, x, y):
        g.plant(kind, *(home + side * x + front * y), item["heading"])
    if dice.random() < yards * .45:
        for x in np.arange(-w / 2 + .6, w / 2, 2.05):
            if abs(x) > 1.5:
                put("hedge", x, d / 2 + 1.1)
    elif dice.random() < yards:
        put(dice.choice(("bougainvillea", "bush", "agave")), -w / 3, d / 2 + 1.1)
        put(dice.choice(("bougainvillea", "bush", "bush")), w / 3, d / 2 + 1.1)
    for x in (-w / 2 - 1.1, w / 2 + 1.1):
        if dice.random() < yards * .6:
            put(dice.choice(("bush", "banana", "bush", "bougainvillea", "seagrape")), x, dice.uniform(-d / 2, d / 3))
    behind(g, item, put, yards, trees)


def behind(g, item, put, yards, trees):
    """Shade and fruit trees in the back yard."""
    w, d, _ = item["size"]
    dice = g.dice
    for _ in range(2):
        if dice.random() < trees:
            put(dice.choice(CANOPY.get(item["district"], ["palm"])), dice.uniform(-w / 2, w / 2), -d / 2 - dice.uniform(2.6, 8))
        if dice.random() < yards * .6:
            put(dice.choice(("banana", "bush", "seagrape")), dice.uniform(-w / 2, w / 2), -d / 2 - dice.uniform(1.4, 6))


def street_trees(g, road):
    from populate import frontage
    if road["kind"] not in ("street", "narrow", "avenue"):
        return
    for side in (1, -1):
        for s in np.arange(10, road["line"].length - 8, 15):
            x, y, _ = frontage(road["line"], float(s) + g.dice.uniform(-3, 3), side, road["width"] / 2 + road["walk"] + 1.0)
            district = g.lot.island.district(x, y)
            if g.dice.random() < LUSH.get(district, (0, 0, 0))[2]:
                g.plant(g.dice.choice(CANOPY.get(district, ["palm"])[:2]), x, y, g.dice.randrange(360))


def wild(g, name, kinds, per):
    """Undergrowth scattered over a district's open ground."""
    area = g.lot.island.districts[name]
    x0, y0, x1, y1 = area.bounds
    from shapely.prepared import prep
    inside = prep(area)
    for _ in range(int((x1 - x0) * (y1 - y0) / per)):
        p = Point(g.dice.uniform(x0, x1), g.dice.uniform(y0, y1))
        if inside.contains(p) and not g.lot.island.paved.contains(p):
            g.plant(g.dice.choice(kinds), p.x, p.y, g.dice.randrange(360))


# district, what grows wild there, and square metres for each try at planting something
WILD = [("Fort Zachary", ["bush", "seagrape", "shade", "bush"], 42), ("Salt Ponds", ["bush", "seagrape", "bush", "palm"], 70), ("Smothers Beach", ["seagrape", "palm", "bush", "agave"], 80),
        ("South Beach", ["seagrape", "palm", "bush"], 70), ("Conch Cemetery", ["bougainvillea", "bush", "royal_palm"], 90), ("Wreckers Key", ["bush", "seagrape"], 50),
        ("Merryweather Key", ["bush", "palm", "seagrape"], 420), ("Coast Guard Station", ["bush", "palm"], 200), ("Fleming Navy Key", ["seagrape", "bush", "palm"], 110),
        ("Manatee Key", ["bush", "seagrape", "bush"], 55), ("Sailor Key", ["bush", "seagrape"], 55), ("Pelican Key", ["bush", "seagrape"], 55),
        ("The Breakwater", ["seagrape", "bush", "palm"], 90), ("Livestock Island", ["bush", "palm", "bush", "seagrape", "bougainvillea"], 80), ("New Town", ["bush", "palm", "shade", "seagrape"], 105), ("Midtown", ["bush", "shade", "palm", "bougainvillea"], 95),
        ("Old Town", ["bush", "shade", "palm", "banana", "bougainvillea"], 85), ("Villa Bahama", ["bush", "shade", "palm", "banana"], 85), ("Malady Square", ["palm", "bush", "bougainvillea"], 150), ("The Harbor", ["bush", "palm", "seagrape"], 200),
        ("Garrison Bight", ["seagrape", "palm", "bush"], 100)]


def run(lot, points):
    g = Garden(lot, points)
    for item in lot.island.items:
        if item["type"] in cars.HOMES - {"shed"} or item["type"] in cars.EATING:
            yard(g, item)
    for road in lot.roads:
        street_trees(g, road)
    for name, kinds, per in WILD:
        wild(g, name, kinds, per)

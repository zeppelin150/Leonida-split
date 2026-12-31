"""Marked parking lots: rows of bays with aisles, a way in from the road, and trees at the ends.

A lot is placed like a building, front edge to the road. Rows run across it, nose to nose.
"""
import numpy as np
from shapely.geometry import Point

from keys_groups import axes

BAY, DEEP, AISLE, GATE = 2.75, 5.0, 6.6, 7.0
FILL = {"police": ["police_car"], "buses": ["bus"], "trucks": ["truck"]}


def rows(depth, buses=False):
    """Distance of each row's centre from the front edge, and which way its cars face."""
    if buses:
        return [(depth - 6.6, 0)]
    if depth < 25:
        return [(DEEP / 2, 180), (DEEP * 1.5 + AISLE, 0)]
    return [(DEEP / 2, 180), (DEEP * 1.5 + AISLE, 0), (DEEP * 2.5 + AISLE, 180), (DEEP * 3.5 + AISLE * 2, 0)]


def bays(lot):
    """Every bay as (across, toward the front, turn). The way in cuts through all but the back row."""
    wide = 4.3 if lot["fill"] == "buses" else BAY
    lines = rows(lot["d"], lot["fill"] == "buses")
    count = int((lot["w"] - 3) / wide)
    for n, (back, turn) in enumerate(lines):
        for i in range(count):
            x = (i - (count - 1) / 2) * wide
            if n == len(lines) - 1 or abs(x) > GATE / 2 + wide / 2:
                yield x, lot["d"] / 2 - back, turn


def spot(lot, x, y):
    front, side = axes(lot["heading"])
    return np.array([lot["x"], lot["y"]]) + side * x + front * y


def surface(island, lot, step=3.0):
    """Heights over the lot so the asphalt follows the ground."""
    across, deep = max(2, round(lot["w"] / step)), max(2, round(lot["d"] / step))
    lot["z"] = [[round(island.ground(*spot(lot, -lot["w"] / 2 + lot["w"] * i / across, -lot["d"] / 2 + lot["d"] * j / deep)), 2) for i in range(across + 1)] for j in range(deep + 1)]


def reserve(island, x, y, heading, w, d, fill, share, shape=None):
    """Records a lot and keeps buildings off it."""
    from populate import rectangle
    lot = dict(x=round(float(x), 2), y=round(float(y), 2), heading=round(float(heading) % 360, 1), w=w, d=d, fill=fill, share=share)
    surface(island, lot)
    island.block(shape or rectangle(x, y, heading, w, d))
    island.lots.append(lot)
    return lot


def try_site(island, road, s, side, kind, model, plan):
    """A building behind its own lot, or nothing if both don't fit."""
    from populate import frontage, rectangle
    depth, fill, share = plan
    w, d, _ = island.size_of(kind, model)
    wide, edge = max(w, 30.0), road["width"] / 2 + road["walk"]
    x, y, heading = frontage(road["line"], s + wide / 2, side, edge + 1.2 + depth / 2)
    front, _ = axes(heading)
    asphalt = rectangle(x, y, heading, wide, depth)
    bx, by = np.array([x, y]) - front * (depth / 2 + 2.5 + d / 2)
    block = rectangle(bx, by, heading, w, d)
    if not island.fits(asphalt, 1.0) or not island.fits(block, 3.0):
        return False
    island.put(kind, float(bx), float(by), heading, model, block)
    island.items[-1]["lot"] = True
    lot = reserve(island, x, y, heading, wide, depth, fill, share, asphalt)
    lot["gate"] = round(1.2 + road["walk"] + .5, 1)
    return True


def fill(lot_keeper, lot):
    """Parks cars in the bays."""
    dice = lot_keeper.dice
    for x, y, turn in bays(lot):
        if dice.random() < lot["share"]:
            place = spot(lot, x, y)
            kinds = FILL.get(lot["fill"])
            kind = dice.choice(kinds) if kinds else lot_keeper.pick("", False)
            lot_keeper.park(kind, *place, lot["heading"] + turn, on_road=True)


def green(lot):
    """Palms and bushes at the ends of the rows and lights down the middle."""
    for back, _ in rows(lot["d"], lot["fill"] == "buses"):
        for end in (-1, 1):
            yield ("palm", *spot(lot, end * (lot["w"] / 2 + 1.0), lot["d"] / 2 - back))
    for x in np.arange(-lot["w"] / 2 + 8, lot["w"] / 2, 24):
        yield ("street_light", *spot(lot, x, -lot["d"] / 2 - .6))


def contains(lot, p):
    front, side = axes(lot["heading"])
    gap = np.array([p.x - lot["x"], p.y - lot["y"]])
    return abs(gap @ side) < lot["w"] / 2 and abs(gap @ front) < lot["d"] / 2


def on_any(lots, x, y):
    return any(contains(lot, Point(x, y)) for lot in lots)

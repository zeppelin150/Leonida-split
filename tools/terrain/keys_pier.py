"""Mile End Pier on the south beach: a dining deck over the water with a compass rose at the far end.

Spots are in the pier's own metres: across it (west positive, looking out to sea) and along it
from the beach. Everything on the deck is added after the island is finished, so nothing moves.
"""
import math
import random

from shapely.geometry import Point, Polygon
from shapely.prepared import prep

import kit_pier
from kit_pier import DECK, HEAD, JOIN, REACH, ROSE, WIDE

START, HEADING = (-243.8, -819.7), 156.6          # where the deck leaves the beach and the way it runs
ROAD_END = (-263.6, -773.8)          # the lane from the boulevard stops here, at the forecourt
TYPES = {
    "mile_pier": ((HEAD, REACH, 8), "dock", ["cayo_mile_end_pier_01"]),
    "tier_bar": ((18, 18, 10.4), "food", ["cayo_mile_end_bar_01"]),
    "compass_rose": ((16, 16, .13), "civic", ["cayo_compass_rose_01"]),
}
NAMES = {"mile_pier": "Mile End Pier", "tier_bar": "The Tin Pagoda", "compass_rose": "Compass rose"}
COLUMNS, SEATS = (-5.7, -2.0, 1.7), ((.95, 0), (-.95, 0), (0, .95), (0, -.95))
AISLE = 5.3
KEPT = {"street_light", "palm", "royal_palm"}          # plants that may stand in the paving


def at(x, y):
    a = math.radians(HEADING)
    return START[0] + math.cos(a) * x + math.sin(a) * y, START[1] - math.sin(a) * x + math.cos(a) * y


def piece(kind, turn, x, y):
    """A set piece in the padded layout units keys_sets uses."""
    east, north = at(x, y)
    return kind, (east + 2130) / 2, (1236 - north) / 2, (HEADING + turn) % 360


PIECES = [piece("mile_pier", 0, 0, REACH / 2), piece("tier_bar", 0, -17, -16), piece("food_truck", 270, 10.5, -30), piece("coffee_stand", 270, 10, -16)]
FORECOURT = Polygon([at(x, y) for x, y in ((-29, -50), (14, -50), (14, 1), (-29, 1))])


def height(island, x, y):
    """The deck, the ramp up to it, or the paving on the beach."""
    if y >= 0:
        return DECK
    ground = island.ground(*at(x, y)) + .1
    return max(ground, 1.2 + (y + 7) / 7 * (DECK - 1.2)) if y > -7 else ground


class Dresser:
    """Adds props and people in the pier's own metres."""

    def __init__(self, island, town):
        self.island, self.town, self.life, self.dice = island, town, town["life"], random.Random("mile end")

    def prop(self, kind, x, y, turn=0):
        from keys_clutter import PROPS
        east, north = at(x, y)
        self.town["props"].append([kind, self.dice.choice(PROPS[kind][1]), round(east, 2), round(north, 2), round(height(self.island, x, y), 2), round(HEADING + turn) % 360])

    def person(self, pose, role, x, y, turn, when, act=0, lift=.02):
        east, north = at(x, y)
        self.life["people"].append([pose, role, round(east, 2), round(north, 2), round(height(self.island, x, y) + lift, 2), round(HEADING + turn) % 360, when, act])


def tables(d):
    """Three rows of tables under lime umbrellas, with an aisle down the west side."""
    for row in range(int((JOIN - 12) / 4.2)):
        for column in COLUMNS:
            if d.dice.random() < .05:
                continue
            x, y = column + d.dice.uniform(-.12, .12), 8 + row * 4.2 + d.dice.uniform(-.15, .15)
            table(d, x, y)


def table(d, x, y):
    d.prop("bar_table", x, y)
    if d.dice.random() < .93:
        d.prop("lime_parasol", x, y, d.dice.choice((0, 45, 20)))
    for dx, dy in SEATS:
        sx, sy = x + dx * d.dice.uniform(.95, 1.1), y + dy * d.dice.uniform(.95, 1.1)
        d.prop("bar_stool", sx, sy, d.dice.randrange(-15, 16))
        if d.dice.random() < .46:
            d.person("sit", d.dice.choice(("tourist", "tourist", "local", "beach")), sx, sy, math.degrees(math.atan2(-dx, -dy)), "meals", lift=.2)


def far_end(d):
    """Benches round the rose, people fishing at the rail and people taking pictures."""
    for i in range(8):
        a = i * math.tau / 8 + math.pi / 8
        if 2 < i < 5:
            continue
        x, y = math.sin(a) * 12.6, ROSE + math.cos(a) * 12.6
        d.prop("bench", x, y, math.degrees(a) + 180)
    for a in (-1.9, -1.2, -.4, .2, .9, 1.7):
        d.person("stand", d.dice.choice(("local", "tourist")), math.sin(a) * 13.6, ROSE + math.cos(a) * 13.6, math.degrees(a), "day")
    for _ in range(12):
        a, r = d.dice.uniform(0, math.tau), d.dice.uniform(6.5, 10.5)
        d.person("stand", "tourist", math.sin(a) * r, ROSE + math.cos(a) * r, math.degrees(a) + 180 + d.dice.uniform(-40, 40), "day")


def forecourt(d):
    """Pots, bikes, boards and benches on the beach side, and staff at the bar."""
    for y in (-46, -38, -8):
        for x in (-28, 13):
            d.prop("planter", x, y)
    for x, y, turn, kind in ((-8, -47, 90, "bike_rack"), (-11, -47, 90, "bike_rack"), (5.5, -9, 180, "sandwich_board"), (-6.5, -9, 180, "sandwich_board"), (12.6, -23, 270, "bench"), (12.6, -42, 270, "bench"), (-12, -34, 180, "bench"), (-20, -34, 180, "bench"),
                            (9.5, -5, 0, "bin"), (-9.5, -5, 0, "bin")):
        d.prop(kind, x, y, turn)
    for n in range(4):
        a = n * math.tau / 4 + .4
        d.person("stand", "local", -17 + math.sin(a) * 2.2, -16 + math.cos(a) * 2.2, math.degrees(a), "meals", lift=.14)
    for n in range(12):
        a = n * math.tau / 12 + .2
        d.person("sit", d.dice.choice(("tourist", "local", "beach")), -17 + math.cos(a) * 4.75, -16 + math.sin(a) * 4.75, 270 - math.degrees(a), "meals", lift=.28)
    for n in range(4):
        d.person("stand", "tourist", 7.6 - n * .8, -30, 90, "meals")


def strollers(d):
    """People walking out to the end and back."""
    line = [(AISLE, y) for y in range(-36, int(JOIN), 6)]
    line += [(math.sin(a) * 9.6, ROSE - math.cos(a) * 9.6) for a in (.6, 1.2, 1.9, 2.6, 3.3, 4.0, 4.7, 5.4)]
    pts = [[round(v, 2) for v in (*at(x, y), height(d.island, x, y) + .02)] for x, y in line]
    for n in range(18):
        d.life["walkers"].append([len(d.life["walk_lines"]), round(d.dice.random(), 3), d.dice.choice((1, -1)), d.dice.choice(("tourist", "tourist", "local", "beach")), d.dice.randrange(6), round(d.dice.uniform(.9, 1.4), 2), "day"])
    d.life["walk_lines"].append(pts)


def lamps():
    """Every other pole on the string lights gets a real light after dark."""
    return [[round(v, 2) for v in (*at(x, y), DECK + 4.0)] for line in kit_pier.light_poles() for x, y in line[::2]]


def area():
    """The pier's outline, so the walkthrough can name it over the water."""
    half = HEAD / 2 + 2
    return dict(name=NAMES["mile_pier"], rings=[], around=[[list(at(x, y)) for x, y in ((-half, 1), (half, 1), (half, REACH + 2), (-half, REACH + 2))]])


def run(island, town, points):
    """Dresses the pier. Returns the extra objects and where the lights are."""
    d = Dresser(island, town)
    paving = prep(FORECOURT.buffer(.8))
    points[:] = [p for p in points if p[0] in KEPT or not paving.contains(Point(p[2], p[3]))]
    tables(d)
    far_end(d)
    forecourt(d)
    strollers(d)
    east, north = at(0, ROSE)
    boat, spot = "boat", at(WIDE / 2 + 7, 84)
    items = [dict(type="compass_rose", model=TYPES["compass_rose"][2][0], name=NAMES["compass_rose"], pos=[round(east, 2), round(north, 2), DECK], heading=0.0, size=list(TYPES["compass_rose"][0]), district="Smothers Beach"),
             dict(type=boat, model="prop_am_boat_covered_bombora_01a", name="Water taxi", pos=[round(spot[0], 2), round(spot[1], 2), 0.0], heading=HEADING, size=[3.6, 9, 3], district="")]
    return items, lamps()

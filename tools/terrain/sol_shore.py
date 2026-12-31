"""The edges of Islas del Sol: marinas, cruise piers, the seaplane docks, the fish fry, cabanas and villas over the water.

Spots are metres. A dock is given as a place near the shore and a heading out to sea; it finds the
water's edge by itself, starts on land and only takes boats that have enough water under them.
"""
import math
import random

import numpy as np
from shapely.geometry import LineString, Point

from sol_land import SANDS, port
from sol_sites import BAY, settle

DECK = .6          # how high a dock floats when nothing says otherwise
# docks: about where they leave the shore, heading, sections of 26 m, what ties up along them, share of berths with a boat always in
DOCKS = [
    # the old quay: tour boats, sailing boats, the harbor police
    (port(610, 6), BAY, 2, ("boat", "sailboat"), .55), (port(694, 6), BAY, 2, ("yacht",), .6), (port(780, 6), BAY, 2, ("sailboat", "boat"), .55), (port(880, 6), BAY, 2, ("gofast", "boat"), .5),
    # Marina del Sol, on the strait
    ((292, -1456), 90, 3, ("yacht",), .55), ((292, -1538), 90, 3, ("sailboat", "boat"), .6), ((292, -1620), 90, 3, ("yacht", "yacht"), .5), ((292, -1699), 90, 2, ("gofast", "boat"), .6),
    # conch boats
    ((-1705, -1478), 338, 2, ("shrimp_boat",), .4), ((-1640, -1462), 350, 2, ("shrimp_boat", "boat"), .4),
    # the resort's yacht basin
    ((436, -905), 187, 2, ("mega_yacht",), .5), ((556, -891), 187, 2, ("mega_yacht",), .5), ((330, -1010), 172, 1, ("boat",), .6),
    # Coral Point and the airport's shore
    ((2070, -2145), 10, 2, ("boat", "sailboat"), .6),
    # Isla Rosa: the fishing harbor behind the mole, and the pearl divers' own docks on the west shore
    ((-60, 2806), 150, 2, ("lobster_boat", "shrimp_boat"), .4), ((20, 2830), 172, 3, ("shrimp_boat",), .4), ((102, 2826), 185, 3, ("lobster_boat", "boat"), .45), ((-1296, 2738), 192, 2, ("lobster_boat", "boat"), .5), ((-996, 2846), 164, 2, ("lobster_boat", "boat"), .5),
]
BERTH = {"boat": (6.4, 8.0), "gofast": (6.4, 8.5), "sailboat": (7.6, 10.0), "yacht": (10.4, 17.0), "shrimp_boat": (13.0, 12.0), "mega_yacht": (19.0, 28.0), "lobster_boat": (7.0, 9.0), "patrol_boat": (7.0, 9.4)}          # room along the dock, and out to the middle of the boat
AHEAD = {"yacht": 31, "mega_yacht": 54}          # how far out of its berth a long boat goes before it turns, to clear its neighbors
DRAWS = {"boat": .8, "gofast": .8, "sailboat": 1.5, "yacht": 1.6, "shrimp_boat": 1.5, "mega_yacht": 2.4, "lobster_boat": 1.0, "patrol_boat": 1.0}          # how much water each needs
# piers for ships: where they leave the shore, heading, sections of 62 m, the name, who is on them and when
PIERS = [(port(150, 4), BAY, 4, "Muelle de Cruceros", "tourist", "cruise"), ((1016, -2520), 280, 2, "Muelle de Carga", "worker", "work")]
# seaplane docks: where, heading. Each has a float at the end with a plane tied to it
FLOATS = [((-330, 2772), 235), (port(-22, 6), BAY), ((-396, 2800), 225)]
FRY = [(-1692 + k * 11.2, y, turn) for y, turn in ((-1590, 180), (-1624, 0)) for k in range(13)]
STANDS = [(*port(1026 + k * 9, 24), BAY) for k in range(5)]
# cabanas: which beach (sol_land.SANDS), and the stretch of it as shares of its length
CABANAS = [(5, .47, .60), (5, .30, .36), (5, .78, .90), (3, .26, .42), (0, .10, .24), (0, .52, .68)]
BOARDWALK, BEACON = ((-548, -962), 338), 14.0


class Shore:
    """Everything placed so far that isn't a building: people, props, paths, lamps, animals and names."""

    def __init__(self, island):
        self.island, self.dice = island, random.Random("sol shore")
        self.people, self.props, self.paths, self.lamps, self.parties, self.wild, self.areas, self.lights, self.berths, self.points, self.carts, self.ships, self.floats = [], [], [], [], [], [], [], [], {}, [], [], [], []
        self.search, self.lines, self.walkers, self.rounds = [], [], [], []          # searchlights, beats on foot and who walks them, boats going round

    def person(self, pose, role, x, y, z, heading, when="day", act=0):
        self.people.append([pose, role, round(float(x), 2), round(float(y), 2), round(float(z), 2), round(heading) % 360, when, act])

    def prop(self, kind, x, y, heading, z=None):
        from keys_clutter import PROPS
        self.props.append([kind, self.dice.choice(PROPS[kind][1]), round(float(x), 2), round(float(y), 2), round(self.island.ground(x, y) if z is None else z, 2), round(heading) % 360])

    def plant(self, kind, x, y):
        from keys_scatter import point
        self.points.append(point(self.island, kind, float(x), float(y), self.dice.randrange(360), self.dice))

    def lamp(self, spot, z):
        self.lamps.append([round(float(spot[0]), 1), round(float(spot[1]), 1), z])

    def animals(self, kind, model, x, y, z, count, spread, radius=0.0, speed=0.0, mode="stay", flat=True):
        self.wild.append(dict(kind=kind, model=model, at=[round(float(v), 1) for v in (x, y, z)], count=count, spread=spread, radius=round(float(radius), 1), speed=speed, mode=mode, flat=flat))

    def afloat(self, kind, x, y, heading, base=0.0, name=""):
        """Puts something down on or over the water without asking whether there is land under it."""
        from populate import rectangle
        model = self.island.pick(kind, x, y)
        shape = rectangle(x, y, heading, *self.island.size_of(kind, model)[:2])
        if not self.island.clear(shape):
            return False
        self.island.put(kind, float(x), float(y), heading % 360, model, shape, base)
        if name:
            self.island.items[-1]["name"] = name
        return True

    def path(self, kind, width, line):
        whole = LineString(line)
        spots = [whole.interpolate(s) for s in np.linspace(0, whole.length, max(2, round(whole.length / 2.5)))]
        self.paths.append(dict(kind=kind, width=width, pts=[[round(p.x, 1), round(p.y, 1), round(max(self.island.ground(p.x, p.y), .25), 2)] for p in spots]))


def axes(heading):
    a = math.radians(heading)
    return np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])


def landing(island, spot, ahead, high=1.15, reach=90):
    """Where a dock leaves the shore: the last dry ground a metre or so up, coming from the land side. And how high it is."""
    start = np.array(spot, float) - ahead * 45
    line = [island.ground(*(start + ahead * s)) for s in range(reach)]
    wet = next((s for s in range(20, reach) if line[s] < -.3), None)
    if wet is None:
        raise ValueError(f"no water ahead of {spot}")
    dry = max((s for s in range(wet) if line[s] > high), default=wet - 3)
    return start + ahead * (dry - 1), line[dry], wet - dry


# ---- docks and piers ----

def dock(shore, spot, heading, sections, kinds, share):
    """A dock out from the shore with boats down both sides. Empty berths go to the fleet."""
    ahead, right = axes(heading)
    start, high, over_sand = landing(shore.island, spot, ahead)
    deck, sections = level(high), sections + int(over_sand > 14)
    for n in range(sections):
        shore.afloat("dock", *(start + ahead * 26 * (n + .5)), heading, deck)
        shore.lamp(start + ahead * 26 * (n + .8), 3.6 + deck)
    for side in (1, -1):
        reach, k = 9.0, 0
        while reach < sections * 26 - 2:
            kind = kinds[k % len(kinds)]
            room, out = BERTH[kind]
            place, turn = start + ahead * (reach + room / 2) + right * side * out, heading + 90 * side
            if afloat_there(shore.island, kind, place, turn):
                tie_up(shore, kind, place, turn, share)
                reach, k = reach + room, k + 1
            else:
                reach += 3.0
    for n in range(sections):
        shore.person("stand", shore.dice.choice(("crew", "tourist", "local")), *(start + ahead * (26 * n + shore.dice.uniform(3, 22)) + right * shore.dice.uniform(-.9, .9)), deck + .72, shore.dice.randrange(360))
    to_the_street(shore, start)
    return start


def level(high):
    """The height of a dock, so that its boards meet the ground they start from."""
    return round(min(max(high - .7, DECK), 1.7), 2)


def afloat_there(island, kind, spot, turn):
    """Whether a boat has water under all of it, and nothing else tied up where it would lie."""
    from populate import rectangle
    w, d, _ = island.size_of(kind)
    front, side = axes(turn)
    deep = all(island.ground(*(np.array(spot) + front * d * u + side * w * v)) < -DRAWS[kind] for u in (-.5, 0, .5) for v in (-.5, .5))
    return deep and island.clear(rectangle(*spot, turn, w, d), .6)


def to_the_street(shore, start, longest=75.0):
    """A paved way from the foot of a dock to the nearest road, unless something stands in between."""
    roads, foot = shore.island.roads, Point(start)
    near = roads.exterior.interpolate(roads.exterior.project(foot)) if roads.geom_type == "Polygon" else min((g.exterior.interpolate(g.exterior.project(foot)) for g in roads.geoms), key=foot.distance)
    line = LineString([foot, near])
    if 2 < line.length < longest and shore.island.clear(line.buffer(1.4)):
        shore.path("paved", 2.6, line.coords)
        shore.island.block(line.buffer(1.6))


def tie_up(shore, kind, spot, turn, share):
    if shore.dice.random() < share:
        shore.afloat(kind, *spot, turn)
    else:
        shore.berths.setdefault(kind, []).append((float(spot[0]), float(spot[1]), turn % 360, AHEAD.get(kind, 20)))


def cruise_pier(shore, spot, heading, sections, name, role, when):
    """A long pier with room for a ship down either side."""
    ahead, right = axes(heading)
    start = landing(shore.island, spot, ahead, 1.6)[0]
    for n in range(sections):
        shore.afloat("cruise_pier", *(start + ahead * 62 * (n + .5)), heading, 0.0, name)
    for _ in range(sections * 9):
        shore.person("stand", role, *(start + ahead * shore.dice.uniform(4, sections * 62 - 6) + right * shore.dice.uniform(-5.5, 5.5)), 2.0, shore.dice.randrange(360), when)
    for k in range(sections * 2):
        shore.lamp(start + ahead * (16 + k * 31), 7.0)
    shore.ships.append((start, ahead, right, heading, sections * 62.0))


def seaplane_dock(shore, spot, heading):
    """A short dock with a float across the end of it. The planes come and go; one is always being looked after."""
    ahead, right = axes(heading)
    start, high, over_sand = landing(shore.island, spot, ahead)
    long, deck = 26 * (1 + int(over_sand > 10)), level(high)
    for s in range(13, long, 26):
        shore.afloat("dock", *(start + ahead * s), heading, deck)
    shore.afloat("dock", *(start + ahead * (long + 1.6)), heading + 90, deck)
    shore.afloat("seaplane", *(start + ahead * (long - 10) + right * 10.6), heading, 0.0, "Rosa Air")
    x, y = start + ahead * (long + 13.6)
    shore.floats.append([round(float(x), 2), round(float(y), 2), round((heading + 90) % 360, 1)])
    for _ in range(4):
        shore.person("stand", shore.dice.choice(("tourist", "crew")), *(start + ahead * (long + 1.6) + right * shore.dice.uniform(-11, 11)), deck + .72, shore.dice.randrange(360))
    to_the_street(shore, start)


def overwater(shore):
    """Thatched villas either side of a boardwalk over the pale water by the lighthouse."""
    spot, heading = BOARDWALK
    ahead, right = axes(heading)
    start, high, over_sand = landing(shore.island, spot, ahead)
    out = start + ahead * over_sand
    for n in range(4 + int(over_sand > 10)):
        shore.afloat("dock", *(start + ahead * 26 * (n + .5)), heading, level(high))
    for n in range(4):
        for side in (1, -1):
            shore.afloat("bungalow", *(out + right * side * 9.4 + ahead * (20 + n * 22)), heading + (270 if side > 0 else 90), -.3, "Villa over the water" if n == 0 and side > 0 else "")
        shore.lamp(out + ahead * (12 + n * 22), 4.0)


# ---- the fish fry and the beaches ----

def fish_fry(shore):
    """Two rows of shacks facing each other across an alley of tables, and the conch stands by the bridge and the ships."""
    for x, y, turn in FRY:
        settle(shore.island, "fry_shack", x, y, turn, "Fish fry" if x < -1690 else "", 6)
    alley(shore, np.array([-1694.0, -1607.0]), np.array([-1556.0, -1607.0]))
    for x, y, turn in STANDS:
        settle(shore.island, "conch_stand", x, y, turn, "Conch stand", 8)


def alley(shore, left, right):
    """Tables, people and lights down the middle of the fry."""
    for k in range(30):
        spot = left + (right - left) * (k + .5) / 30 + (0, shore.dice.uniform(-3.4, 3.4))
        if k % 3:
            shore.prop("picnic_table", *spot, shore.dice.choice((0, 90)))
        shore.person("stand", shore.dice.choice(("tourist", "local", "beach")), *(spot + (1.6, .8)), shore.island.ground(*spot) + .1, shore.dice.randrange(360), "meals", 6 if k % 7 == 0 else 0)
    for k in range(8):
        shore.lamp(left + (right - left) * (k + .5) / 8, 5.0)
    middle = (left + right) / 2
    shore.parties.append(dict(stand=[round(float(v), 1) for v in left + (12, 0)], look=[round(float(v), 1) for v in right], at=[round(float(middle[0]), 1), round(float(middle[1]), 1), round(shore.island.ground(*middle), 1)], hours="party"))


def cabanas(shore, back=15.0):
    """Rows of striped tents a little way up the sand, each facing the water."""
    shores = [g.exterior for g in getattr(shore.island.land, "geoms", [shore.island.land])]
    for sand, a, c in CABANAS:
        line = LineString(SANDS[sand][0])
        ring = min(shores, key=lambda r: r.distance(line.interpolate((a + c) / 2, normalized=True)))
        for s in np.arange(a * line.length, c * line.length, 7.5):
            at = ring.project(line.interpolate(s))
            p, q = ring.interpolate(at - 6), ring.interpolate(at + 6)
            way = np.array([q.x - p.x, q.y - p.y]) / (math.hypot(q.x - p.x, q.y - p.y) or 1)
            here, sea = np.array(ring.interpolate(at).coords[0]), np.array([way[1], -way[0]])
            sea = -sea if shore.island.land.contains(Point(here + sea * 6)) else sea
            settle(shore.island, "cabana", *(here - sea * back), math.degrees(math.atan2(*sea)), "", 4)


def run(island):
    shore = Shore(island)
    for spec in PIERS:
        cruise_pier(shore, *spec)
    for spec in FLOATS:
        seaplane_dock(shore, *spec)
    for spec in DOCKS:
        dock(shore, *spec)
    overwater(shore)
    fish_fry(shore)
    cabanas(shore)
    return shore

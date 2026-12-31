"""Every vessel that comes and goes, and its timetable.

A boat has legs: a line, the hour it sets off and how fast. Where it is depends only on the
clock, so skipping hours puts everything where it belongs. Working boats repeat every day,
mega yachts every ten days and cargo ships every five. rule says when a boat stays in:
"fair" boats don't go out in rain, "calm" ones only stay in for storms. Hours are game hours,
which last a real minute.

This island and Islas del Sol share one sea, so whatever comes from far off appears and goes
where it can't be seen from either, and nothing's way runs over the other island.
"""
import math
import random

import numpy as np
from shapely.geometry import LineString

import fleet_check
import keys_catalog
import keys_port
import keys_ships
import sea_lanes
from keys_flights import rounded
from regions import CAYO_THIRD, SOL

MINUTE = 60.0          # real seconds in a game hour
# off the east side of Livestock Island, the nearest water to the far keys: two rows, set so that each boat has a clear way out between the others
MOORINGS = [(1504.0 + k % 2 * 32, 88.0 + k // 2 * 12 + k % 2 * 6, 90, 62 - k % 2 * 32) for k in range(36)]
# the mooring field at the quiet end of the breakwater harbor, and the way in past the docks, where nobody may anchor
YACHT_HOMES = [(-1150, 182, 105), (-1087, 176, 105), (-1024, 170, 105), (-1150, 224, 105), (-1087, 219, 105), (-1024, 213, 105), (-1118, 262, 105), (-1055, 258, 105), (-968, 190, 105)]
FAIRWAY = [(-1470, 128), (-1420, 110), (-1370, 104), (-1320, 108), (-1270, 116), (-1220, 124), (-1170, 134)]
# places a yacht might drop anchor for a few hours
ANCHORAGES = [(-2620, -240), (-2440, 330), (-1900, -620), (-1250, -1010), (-560, -1080), (120, -1000), (860, -1130), (1480, -940), (-1620, 420), (-1000, 560), (3300, -460), (3450, 300), (-250, 520), (1650, -420)]
# where the big ones lie: spot and heading
BERTHS = [(-1720, 330, 30), (-1560, 690, 200), (-1300, 224, 80), (-1960, -560, 340), (60, -1010, 95), (3560, -560, 282), (5600, -1000, 260), (-2700, 260, 310), (920, -1210, 85)]
# the ways in from the open sea: where each meets the chart the boats steer by, and where it starts
OFFING = [((-4300, -3300), (-10000, -5500)), ((4300, -3300), (6500, -9500)), ((-1713, -4300), (-2600, -10000)), ((-4300, 3300), (-10000, 4300)), ((8700, -4300), (10500, -9500))]
GROUNDS = [((-900, 1500), (300, 1750)), ((500, 1900), (-700, 2350)), ((-2400, 1500), (-1500, 2050)), ((-3000, -1500), (-2100, -1750)), ((-2600, -2700), (-1900, -2950)), ((1700, -1450), (2600, -1700)), ((2300, 1500), (1300, 1800)), ((-300, -1850), (700, -1800))]
RUN, TOW = 15.0, 2.0            # a shrimper under way, and with its nets down
TRAPS = [(-1500, 760), (-1950, 900), (-90, 980), (400, 1090)]          # clear of the seaplane's run in to Fleming Key and of Merryweather's harbor
WIND = 105          # boats at anchor all lie with their bows to it
# Shipping lanes, from west to east. The northern one comes down through the open water between the atoll and Islas del
# Sol, because the cays shut the bay beyond, and all four pass well to the south of the airport there.
FAR_WEST, FAR_EAST = -12500.0, 22500.0
PAST = SOL["world_centre"][1] - CAYO_THIRD["world_centre"][1] - 4880.0          # how far south the first of them is there
LANES = {"north": [(FAR_WEST, 2790.0), (6600.0, 2790.0), (8200.0, 1200.0), (8300.0, -2000.0), (10000.0, PAST), (FAR_EAST, PAST)],
         **{name: [(FAR_WEST, here), (6200.0, here), (8600.0, PAST - off), (FAR_EAST, PAST - off)] for name, here, off in (("inshore", -2900.0, 600.0), ("south", -3500.0, 1200.0), ("far south", -4100.0, 1800.0))}}
NORTH, SOUTH, FAR_SOUTH, INSHORE = "north", "south", "far south", "inshore"
APART, STEP = 260.0, 500.0          # how far those going west keep to the north of those going east, and how often a course is plotted
# cargo: kind, look, which day of five and hour it comes into view, lane, metres a second
SAILINGS = [("container_aft", 0, 0, 3, FAR_SOUTH, 1, 12), ("coaster", 0, 0, 8, INSHORE, -1, 8), ("cargo_m", 0, 0, 17, NORTH, 1, 9), ("container_fwd", 1, 0, 23, SOUTH, -1, 12.5),
            ("coaster", 1, 1, 6, INSHORE, 1, 7.5), ("feeder_fwd", 0, 1, 12, SOUTH, -1, 10.5), ("container_aft", 3, 1, 20, FAR_SOUTH, 1, 12), ("cargo_m", 1, 2, 4, SOUTH, -1, 9),
            ("coaster", 2, 2, 10, NORTH, -1, 8), ("container_fwd", 4, 2, 16, FAR_SOUTH, 1, 12.5), ("feeder_fwd", 1, 3, 1, NORTH, 1, 10), ("cargo_m", 3, 3, 9, FAR_SOUTH, 1, 9.5),
            ("container_aft", 2, 3, 15, SOUTH, -1, 12), ("coaster", 3, 3, 22, INSHORE, 1, 7.5), ("container_fwd", 2, 4, 5, SOUTH, -1, 12.5), ("feeder_fwd", 2, 4, 11, FAR_SOUTH, 1, 10.5), ("cargo_m", 2, 4, 18, NORTH, -1, 9)]


def leg(at, pts, speed, rest=None, astern=False, hold=None):
    """hold is a heading kept the whole way, for a ship that tugs push sideways."""
    out = dict(at=round(at, 3), pts=[[round(float(x), 1), round(float(y), 1)] for x, y in pts], speed=speed, rest=None if rest is None else round(rest) % 360, astern=astern)
    return out if hold is None else dict(out, hold=round(hold) % 360)


def facing(pts, astern):
    """The way a boat points when it stops at the end of a leg, if nobody has said otherwise."""
    here = pts[-1]
    before = next((p for p in reversed(pts) if math.dist(p, here) > .5), here)
    return round(math.degrees(math.atan2(here[0] - before[0], here[1] - before[1])) + 180 * astern) % 360


def size_of(kind):
    return keys_catalog.TYPES[kind][0]


def hours(pts, speed):
    return sea_lanes.length(pts) / speed / MINUTE


def ahead(spot, metres=None):
    """So many metres in front of a berth. A berth is east, north, heading and, if 20 metres isn't enough to be clear of the neighbors, how far is."""
    a, far = math.radians(spot[2]), metres if metres is not None else spot[3] if len(spot) > 3 else 20
    return spot[0] + math.sin(a) * far, spot[1] + math.cos(a) * far


def into_the_wind(n):
    return (WIND + n * 7 % 23 - 11) % 360


def person(role, look, x, y, z, turn=0, way=0, work=0):
    """Someone aboard: where they stand on deck, and what they do under way and when they get there."""
    return [f"person/stand/{role}/{look}", x, y, z, turn, way, work]


class Fleet:
    def __init__(self, water, moored=()):
        """moored is where boats will be lying, so that the others steer round them."""
        self.open, self.water, self.boats, self.dice = water, water.among(moored) if moored else water, [], random.Random("fleet")
        self.taken = []          # places at anchor that are spoken for: east, north, half a boat's length

    def lie(self, spot, long, water=None):
        """A place at anchor for one boat and nobody else, as near to a spot as there is room."""
        water, half = water or self.open, long / 2
        for k in range(1600):
            x, y = spot[0] + math.cos(k * 2.4) * 5 * k ** .5, spot[1] + math.sin(k * 2.4) * 5 * k ** .5
            if water.room(x, y) > half and all(math.dist((x, y), t[:2]) > half + t[2] + 18 for t in self.taken):
                self.taken.append((x, y, half))
                return round(x, 1), round(y, 1)
        raise ValueError(f"no room to anchor near {spot}")

    def keep(self, spots, long):
        """Marks fixed berths as taken."""
        self.taken += [(*spot[:2], long / 2) for spot in spots]

    def moored(self):
        """The outline of everything that lies still for a while, with a little room round it."""
        return [list(shape.buffer(2.5, join_style=2).exterior.coords)[:4] for _, shape, *_ in fleet_check.rests(self.boats, size_of)]

    def add(self, kind, look, legs, rule="always", crew=(), name="", cycle=24, passing=False):
        legs = [one if one["rest"] is not None else dict(one, rest=facing(one["pts"], one["astern"])) for one in legs]
        self.boats.append(dict(title=f"event/{kind}/{look}", name=name, cycle=cycle, rule=rule, legs=legs, crew=list(crew), passing=passing))

    def relay(self, kind, look, legs, cycle, name="Cruise ship"):
        """A ship that couldn't be back in time for its next call: two take turns."""
        for turn in (0, cycle):
            self.add(kind, look, [dict(one, at=round(one["at"] + turn, 3)) for one in legs], name=name, cycle=cycle * 2, passing=True)

    def out(self, home, spot):
        """From a berth, straight ahead until clear, then over open water."""
        return [home[:2], *self.water.route(ahead(home), spot[:2])]

    def home(self, spot, berth, at, speed):
        """Back to just off the berth, round, and in stern first. spot may be a berth too, and is left the same way."""
        way = self.out(spot, ahead(berth)) if len(spot) > 3 else self.water.route(spot[:2], ahead(berth))
        return self.into(way, berth, at, speed)

    def into(self, way, berth, at, speed):
        return [leg(at, way, speed, berth[2]), leg(at + hours(way, speed) + .16, [ahead(berth), berth[:2]], 2.2, berth[2], True)]

    def day_out(self, kind, look, berth, spot, leave, back, speed, rule, crew=(), name=""):
        """Out in the morning, stay put all day, home in the evening. A spot that is a berth is backed into."""
        out = self.into(self.out(berth, ahead(spot)), spot, leave, speed) if len(spot) > 3 else [leg(leave, self.out(berth, spot), speed, spot[2] if len(spot) > 2 else None)]
        self.add(kind, look, [*out, *self.home(spot, berth, back, speed)], rule, crew, name)


def dive_boats(fleet, sites):
    crew = [person("crew", 0, .3, 2.6, 1.12), person("beach", 1, -.9, -1.5, 1.12), person("tourist", 2, .9, -2.4, 1.12), person("beach", 4, -.9, -3.6, 1.12), person("crew", 3, 0, -5.4, 1.12)]
    for n, (site, berth) in enumerate(zip(sites, keys_port.berths()["dive_boat"])):
        spot = (*site["at"], site["heading"])
        far = sea_lanes.length(fleet.out(berth, spot))
        speed = 13 if far < 2500 else 18 if far < 5200 else 23 if far < 7000 else 30
        fleet.day_out("dive_boat", 0, berth, spot, max(5.3, 8.6 - far / speed / MINUTE * .75) + n * .11, 15.3 + n * .13, speed, "fair", crew, f"Dive boat for {site['name']}")


def fishing_boats(fleet):
    """Shrimpers leave before dawn, drag their nets over deep water and are tied up again by eight in the evening."""
    berths = keys_port.berths()
    crew = [person("worker", 1, 1.6, -3.5, 1.35), person("worker", 4, -1.5, -5.5, 1.35, 90)]
    for n, (berth, (a, c)) in enumerate(zip(berths["shrimp_boat"], GROUNDS)):
        out, leave = fleet.out(berth, a), 3.4 + n * .22
        there = leave + hours(out, RUN) + .1
        back = 19.4 + n * .13 - hours(out, RUN)
        half = (back - there) / 2
        part = min(1.0, half * MINUTE * TOW / math.dist(a, c))
        turn = (a[0] + (c[0] - a[0]) * part, a[1] + (c[1] - a[1]) * part)
        fleet.add("shrimp_boat", n % 5, [leg(leave, out, RUN), leg(there, [a, turn], TOW), leg(there + half, [turn, a], TOW), *fleet.home(a, berth, back, RUN)], "calm", crew, "Shrimper")
    for n, (berth, spot) in enumerate(zip(berths["lobster_boat"], TRAPS)):
        legs, here, at = [], berth, 5.2 + n * .3
        for k in range(5):
            goal = (spot[0] + math.cos(k * 1.9 + n) * 130, spot[1] + math.sin(k * 1.9 + n) * 90)
            way = fleet.out(berth, goal) if k == 0 else fleet.water.route(here, goal)
            legs.append(leg(at, way, 9 if k == 0 else 5))
            here, at = goal, at + hours(way, 9 if k == 0 else 5) + 1.0
        fleet.add("lobster_boat", n, [*legs, *fleet.home(here, berth, at, 9)], "calm", [person("worker", n, .9, -1.0, 1.05, 90)], "Lobster boat")


def dancers(n):
    """Seven people on the deck of a pontoon boat, busy once it has arrived."""
    return [person(("beach", "beach", "tourist")[k % 3], (n + k) % 6, -1.1 + k % 3 * 1.05, -3.2 + k // 3 * 2.6 + k % 2 * .7, .51, (n * 53 + k * 97) % 360, 0, 6) for k in range(7)]


def by_the_sandbar(fleet, raft, n):
    """Where one boat of a raft-up lies: tied to the others, or at anchor near them."""
    kind, spot, heading = raft["boats"][n]
    return (*spot, heading, 26) if n < raft["tied"] else (*fleet.lie(spot, size_of(kind)[1]), into_the_wind(n))


def party_boats(fleet, rafts):
    """Two raft-ups, out late in the morning and silent again by dark. The first boats of each tie up side by side, and
    back in to do it; the rest anchor round them."""
    moorings = iter(MOORINGS)
    tied = [(*spot, heading, 26) for raft in rafts for _, spot, heading in raft["boats"][:raft["tied"]]]
    fleet.keep([p for berth in tied for p in (berth, ahead(berth, 20))], 13)
    for raft, speed, leave in zip(rafts, (17, 22), (9.1, 8.4)):
        for n, (kind, *_) in enumerate(raft["boats"]):
            crew = dancers(n) if kind == "party_boat" else [person("beach", n % 6, 0, -.6, .75, 0, 0, 6)]
            fleet.day_out(kind, n % 4, next(moorings), by_the_sandbar(fleet, raft, n), leave + n * .07, 17.7 + n * .06, speed, "fair", crew, raft["name"] if n == 1 else "")


def yachts(fleet):
    """The smaller yachts: two stops round the keys each day and back behind the breakwater at night."""
    fleet.keep(YACHT_HOMES, 27)
    fleet.keep(FAIRWAY, 30)
    for n, home in enumerate(YACHT_HOMES):
        near = fleet.dice.choice([a for a in ANCHORAGES if math.dist(a, home[:2]) < 3200])
        after = fleet.dice.choice([a for a in ANCHORAGES if a != near and math.dist(a, near) < 2400 and math.dist(a, home[:2]) < 2600])
        first, second = fleet.lie(near, 27), fleet.lie(after, 27)
        leave = 7.6 + n * .33
        out = fleet.out(home, first)
        between = fleet.water.route(first, second)
        noon = max(12.4 + n * .15, leave + hours(out, 11) + .6)
        evening = max(17.2 + n * .12, noon + hours(between, 11) + .5)
        fleet.add("yacht", n % 4, [leg(leave, out, 11, into_the_wind(n)), leg(noon, between, 11, into_the_wind(n)), *fleet.home(second, home, evening, 12)], "fair", [person("beach", n % 6, .8, -9.5, 2.3), person("tourist", n % 5, -1, -8.5, 2.3)])


def visits(count=13, seed=459):
    """When each mega yacht is here: (arrives, how long it stays) in hours of a ten-day round. The seed was picked
    so that there are never fewer than two or more than seven."""
    dice = random.Random(seed)
    arrivals = sorted(dice.uniform(0, 240) for _ in range(count))
    return [(round(at, 2), round(dice.uniform(40, 100), 2)) for at in arrivals]


def aboard(hour, plan, cycle=240):
    return sum((hour - arrive) % cycle < stay for arrive, stay in plan)


def mega_yachts(fleet):
    """Between two and seven at a time. Each comes in from the open sea, stays a few days, often moves once, and goes."""
    water, deep = fleet.water.for_draft(-2.6, 20), fleet.open.for_draft(-2.6)
    for n, (arrive, stay) in enumerate(visits()):
        spot, other = ((*fleet.lie(b, 48, deep), b[2]) for b in (BERTHS[n % len(BERTHS)], BERTHS[(n * 4 + 2) % len(BERTHS)]))
        came, goes = OFFING[n % len(OFFING)], OFFING[(n * 2 + 1) % len(OFFING)]
        legs = [leg(arrive - hours(came, 11), coming_in(water, came, spot), 11, spot[2])]
        last = spot
        if n % 3 != 1:
            legs.append(leg(arrive + stay * .5, water.route(spot[:2], other[:2]), 7, other[2]))
            last = other
        legs.append(leg(arrive + stay, coming_in(water, goes, last)[::-1], 11))
        fleet.add("mega_yacht", n % 5, legs, "always", [person("crew", 2, 1.5, -18, 2.6), person("beach", n % 6, -1.6, -16, 2.6)], cycle=240, passing=True)


def coming_in(water, offing, spot):
    """From out of sight to somewhere near the island."""
    return [offing[1], *water.route(offing[0], spot[:2])]


def lane_line(lane, look, way):
    """A shipping lane from one end to the other, not quite straight. way is 1 to the east and -1 to the west."""
    line = LineString([p[:2] for p in rounded([(*p, 0.0) for p in LANES[lane]], 1300)])
    out = []
    for k, s in enumerate(np.arange(0, line.length, STEP)):
        here, on = line.interpolate(s), line.interpolate(s + 40)
        ahead_x, ahead_y = (on.x - here.x) / 40, (on.y - here.y) / 40
        aside = 130 * math.sin(k * .22 + look) + (0 if way > 0 else APART)
        out.append((here.x - ahead_y * aside, here.y + ahead_x * aside))
    return out[::way]


def ships(fleet):
    """Cargo ships going by offshore, both ways, and the two cruise ships."""
    for kind, look, day, hour, lane, way, speed in SAILINGS:
        early = 0 if way > 0 else (FAR_EAST - 8500) / speed / MINUTE          # hour is when it comes into view of Cayo Hueso
        fleet.add(kind, look, [leg(day * 24 + hour - early, lane_line(lane, look, way), speed)], "always", cycle=120, passing=True)
    berth = keys_ships.CRUISE_BERTH
    out, basin, far = (-1713, -4400), (-1713, -1300), (-1713, -10000)
    fleet.relay("cruise_ship", 0, [leg(2.0 - hours([far, out], 14), [far, out, (-1713, -900)], 14), leg(6.3, [(-1713, -900), berth], 4.5, 0), leg(17.4, [berth, basin], 4.2, 180, True), leg(22.2, [basin, far], 15)], 24)
    west = [(-10000, -2500), (-5200, 300), (-2700, 1300), (-1700, 1150), (-1130, 760)]
    fleet.relay("cruise_ship", 3, [leg(33.7 - hours(west, 12), west, 12, 62), leg(42.0, [(-1130, 760), (-1900, 1250), (-3800, 2300), (-10000, 3600)], 11)], 48)


def patrols(fleet, rounds):
    """The bases' own boats: half go out at six in the morning and half at six at night."""
    homes = {"gofast": [(x, 822.5, 180) for x in (420, 408, 396, 384, 372)], "patrol_boat": [(-1434.5, y, 270) for y in (-400, -408, -416, -392)]}          # stern to the mole, and to the station's quay
    used = {}
    for loop in rounds:
        for n, start in enumerate(loop["starts"]):
            k = used.get(loop["kind"], 0)
            used[loop["kind"]] = k + 1
            berth = homes[loop["kind"]][k % len(homes[loop["kind"]])]
            shift(fleet, loop, berth, 6.0 + (k % 3) * .3 + (12 if k % 2 else 0), n)


def shift(fleet, loop, berth, leave, n):
    pts, speed = [p[:2] for p in loop["pts"]], loop["speed"]
    near = min(range(len(pts)), key=lambda i: math.dist(pts[i], berth[:2]))
    ring = pts[near:] + pts[:near + 1]
    out = fleet.out(berth, ring[0])
    away = leave + hours(out, speed)
    laps = max(1, int((11.2 - hours(out, speed) * 2) / hours(ring, speed)))
    legs = [leg(leave, out, speed)]
    for lap in range(laps):
        legs.append(leg(away + lap * hours(ring, speed), ring, speed))
    fleet.add(loop["kind"], 0, [*legs, *fleet.home(ring[0], berth, away + laps * hours(ring, speed) + .02, speed)], "always", [person("soldier" if loop["kind"] == "gofast" else "coastguard", n % 6, 0, -1.2, .8)], "Patrol")


def late(boats):
    """Boats still out when they should be leaving again."""
    out = []
    for boat in boats:
        first, final = boat["legs"][0], boat["legs"][-1]
        if boat["cycle"] == 24 and final["at"] + hours(final["pts"], final["speed"]) > first["at"] + 24:
            out.append(boat["title"])
    return out


def run(island, items, far, rounds):
    """The whole fleet, ready for the engine. rounds are the bases' patrol loops, which it takes over. Planned twice: the
    first time to see where everything lies, and the second time to steer round it."""
    water = sea_lanes.Water(island, items)
    return plan(Fleet(water, plan(Fleet(water), far, rounds).moored()), far, rounds)


def plan(fleet, far, rounds):
    dive_boats(fleet, far.sites)
    fishing_boats(fleet)
    party_boats(fleet, far.rafts)
    yachts(fleet)
    mega_yachts(fleet)
    ships(fleet)
    patrols(fleet, rounds)
    return fleet

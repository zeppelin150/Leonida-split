"""Cayo Secreto: the boss's house on its hill, and everything that keeps people away from it.

The watchtowers, searchlights, rock armour, boat traps, boom and patrol boats used to stand round Hacienda Tapia.
Here they guard a real outpost: a wall with a walk along it, a gate above the dock, a garrison, an alarm on
four poles, one generator that everything hangs on, and one stretch of wall that came down in a storm.
"""
import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon

import sol_land
import sol_paving
from sol_shore import axes, dock
from sol_sites import settle

RING = [(2290, 1650), (2298, 1704), (2362, 1720), (2420, 1688), (2460, 1636), (2466, 1571), (2418, 1546), (2362, 1582)]          # the corners of the wall, clockwise from the west. A tower on each
GATE_SIDE, BREACH = 7, (2, 2)          # the gate is in the last side, above the dock; the gap is the third piece of the third, facing the trees
PIECE, SPAN = 12.0, 13.0          # a stretch of wall, and the gate
HOUSE = [("gov_house", (2372, 1642), 200, "Cayo Secreto"), ("pool_terrace", (2396, 1592), 200, "Pool"), ("helipad", (2424, 1614), 0, "Helipad"), ("guard_post", (2322, 1692), 168, "North barracks"), ("guard_post", (2434, 1574), 330, "South barracks"),
         ("generator", (2408, 1668), 130, "Generator"), ("ammo_store", (2322, 1662), 90, "Ammunition"), ("radar_mast", (2446, 1628), 0, "Radio mast")]
ALARMS = [((2322, 1622), "gate"), ((2388, 1620), "house"), ((2410, 1684), "generator"), ((2276, 1590), "dock")]
NESTS = [((2288, 1586), 235), ((2236, 1700), 280), ((2440, 1460), 190), ((2520, 1640), 60)]
DOCK = ((2262, 1580), 230)
TRUCKS = [((2344, 1614), 230), ((2296, 1598), 240), ((2400, 1700), 40)]
ARMOUR, TRAPS, BOOM, BEAT, ROUND = 1.0, (21.0, 29.0), 46.0, -9.0, 92.0          # how far out from the water's edge each ring lies
DECK = 13.5 - 4.2 + .32          # how high a tower's gallery is


def side(n):
    """One side of the wall: where it starts and ends, the way along it, and the heading that looks out."""
    a, c = np.array(RING[n], float), np.array(RING[(n + 1) % len(RING)], float)
    way = (c - a) / math.hypot(*(c - a))
    return a, c, way, math.degrees(math.atan2(-way[1], way[0])) % 360


def pieces(start, end):
    """Middles of the stretches of wall that close a gap. They overlap a little rather than leave a hole."""
    count = math.ceil((end - start) / PIECE - .02)
    return [start + PIECE / 2 + k * (end - start - PIECE) / max(1, count - 1) for k in range(count)]


def stretches(n, long):
    """All of one side, from tower to tower or from each tower to the gate."""
    half = SPAN / 2 - .3
    return [*pieces(3.0, long / 2 - half), *pieces(long / 2 + half, long - 3.0)] if n == GATE_SIDE else pieces(3.0, long - 3.0)


def put(island, kind, spot, turn, z, name=""):
    from rosa_places import put as stand
    return stand(island, kind, *spot, turn, name, z)


def walls(shore):
    """The wall, side by side, with steps up to its walk and a guard every other piece."""
    island, stood = shore.island, []
    for n in range(len(RING)):
        a, c, way, out = side(n)
        long, inward = math.hypot(*(c - a)), -axes(out)[0]
        for k, s in enumerate(stretches(n, long)):
            spot = a + way * s
            z = round(island.ground(*spot), 2)
            put(island, "fort_breach" if (n, k) == BREACH else "fort_wall", spot, out, z)
            stood.append((spot, z))
            if k == 1:
                put(island, "fort_stair", spot + inward * 3.5, out, z)
            if k % 2 == 0 and (n, k) != BREACH:
                shore.person("stand", "gangster", *(spot + inward * .5), z + 2.96, out + shore.dice.uniform(-30, 30), "always")
    return stood


def gate(shore):
    a, c, way, out = side(GATE_SIDE)
    spot = (a + c) / 2
    z = shore.island.ground(*spot)
    put(shore.island, "fort_gate", spot, out, round(z, 2), "The gate")
    ahead, right = axes(out)
    for across in (-3.4, 3.4):
        shore.person("stand", "gangster", *(spot + ahead * 2.2 + right * across), shore.island.ground(*(spot + ahead * 2.2)) + .06, out, "always")
    return spot, ahead


def towers(shore):
    """A tower at every corner, each with two men and a searchlight."""
    middle = np.mean(RING, axis=0)
    for x, y in RING:
        out = math.degrees(math.atan2(x - middle[0], y - middle[1])) % 360
        z = round(min(shore.island.ground(x + dx, y + dy) for dx in (-2, 2) for dy in (-2, 2)), 2)
        put(shore.island, "manor_tower", (x, y), out, z)
        ahead, right = axes(out)
        for across, along, turn in ((-1.1, 1.2, 0), (1.2, -.9, 150)):
            shore.person("stand", "gangster", *(np.array([x, y]) + right * across + ahead * along), z + DECK, out + turn, "always")
        spot = np.array([x, y]) + ahead * 3
        shore.search.append([round(float(spot[0]), 1), round(float(spot[1]), 1), round(z + DECK + 1.2, 1), round(out)])


def inside(shore):
    """The house and what serves it, a floor of its own to each."""
    island = shore.island
    for kind, spot, turn, name in HOUSE:
        settle(island, kind, *spot, turn, name, 24)
        x, y, z = island.items[-1]["pos"]
        if kind == "gov_house":
            sol_paving.forecourts(island)
        if kind == "helipad":
            island.shapes.append(Point(x, y).buffer(.1))
            island.items.append(dict(type="private_heli", model="maverick", pos=[x, y, round(z + .3, 2)], heading=45, size=[13, 14, 4.2], district=""))


def posts(shore):
    """Alarms, sandbags and gun trucks, on what ground the track leaves."""
    island = shore.island
    for spot, name in ALARMS:
        settle(island, "alarm_post", *spot, 200, f"Alarm, {name}", 12)
    for spot, turn in NESTS:
        settle(island, "gun_nest", *spot, turn, "Gun nest", 14)
        shore.person("stand", "gangster", *island.items[-1]["pos"][:2], island.items[-1]["pos"][2] + .06, turn, "always")
    for spot, turn in TRUCKS:
        settle(island, "gun_truck", *spot, turn, "Gun truck", 14)
    for n in range(34):          # low cover all over the yard, and some on the slope outside
        a, r = n * 2.4, 14 + (n * 37 % 100) * (.62 if n < 22 else 1.05)
        x, y = 2378 + math.cos(a) * r, 1636 + math.sin(a) * r
        if n % 3 == 0:
            settle(island, "sandbags", x, y, n * 41, "", 8)
        else:
            shore.prop(("crates", "pallets", "boxes", "tyres")[n % 4], x, y, n * 57)


def edge(island):
    """The shoreline, smoothed, as a ring."""
    land = min(getattr(island.land, "geoms", [island.land]), key=lambda g: g.distance(Point(2372, 1640)))
    return Polygon(land.exterior).simplify(1.5)


def round_the_shore(island, off, gap):
    """Spots a way out from the water's edge (or in, if less than nothing) and the heading out to sea."""
    line = LineString(edge(island).buffer(off).exterior.coords)
    for s in np.linspace(0, line.length, max(4, round(line.length / gap)), endpoint=False):
        p, q, r = line.interpolate(s), line.interpolate((s - 1.5) % line.length), line.interpolate((s + 1.5) % line.length)
        way = math.degrees(math.atan2(r.x - q.x, r.y - q.y))
        ahead = axes(way + 90)[0]
        yield p.x, p.y, (way + (270 if edge(island).contains(Point(p.x + ahead[0] * (abs(off) + 12), p.y + ahead[1] * (abs(off) + 12))) else 90)) % 360


def by_the_dock(x, y, room):
    """Whether a spot is in front of the dock, where the boats come and go."""
    ahead, right = axes(DOCK[1])
    off = np.array([x, y]) - DOCK[0]
    return off @ ahead > -30 and abs(off @ right) < room


def shore_works(shore):
    """Heavy stone and cast tetrapods at the water's edge, spikes in the shallows and a floating boom outside them."""
    island = shore.island
    for x, y, turn in round_the_shore(island, ARMOUR, PIECE):
        if not by_the_dock(x, y, 22):
            put(island, "rock_armour", (x, y), turn, .35)
    for n, off in enumerate(TRAPS):
        for k, (x, y, turn) in enumerate(round_the_shore(island, off, 9.5)):
            if (k + n) % 2 == 0 and not by_the_dock(x, y, 34):
                put(island, "boat_trap", (x, y), turn + k * 37, round(island.ground(x, y), 2))
    for x, y, turn in round_the_shore(island, BOOM, PIECE):
        if not by_the_dock(x, y, 40):
            put(island, "boom", (x, y), turn, 0.0)


def patrols(shore):
    """Pairs on the beach behind the stone, pairs round the yard, and dogs with them."""
    island, dice = shore.island, shore.dice
    beach = [(x, y) for x, y, _ in round_the_shore(island, BEAT, 6.0)]
    yard = LineString([*RING, RING[0]]).parallel_offset(8, "right")
    rings = [beach, [yard.interpolate(s).coords[0] for s in np.arange(0, yard.length, 6)]]
    for spots, pairs in zip(rings, (5, 3)):
        line = [[round(x, 2), round(y, 2), round(island.ground(x, y) + .05, 2)] for x, y in spots]
        long = len(line) * 6
        for n in range(pairs):
            for step in (0, 1.8 / long):
                shore.walkers.append([len(shore.lines), round((n + .5) / pairs + step, 4), 1 if n % 2 else -1, "gangster", dice.randrange(6), 1.2, "always"])
        shore.lines.append(line)
    for x, y in ((2330, 1640), (2400, 1650), (2310, 1600)):
        shore.animals("dog", "crm_dog_carolinastray_m_00", x, y, island.ground(x, y), 2, 3.0)


def fields_of_fire(shore):
    """The garrison keeps the trees down either side of the wall, so that nobody gets near it unseen. Only at the breach have they grown back."""
    island, wall = shore.island, Polygon(RING)
    hole = next(i for i in island.items if i["type"] == "fort_breach")["pos"][:2]
    island.block(wall.buffer(18).difference(wall.buffer(-8)).difference(Point(hole).buffer(18)))
    for item in island.items:
        if item["type"] in ("gun_truck", "gun_nest") and wall.distance(Point(item["pos"][:2])) < 90:
            island.block(Point(item["pos"][:2]).buffer(7))


def around_the_generator(island, points):
    """Nothing is left to grow right up against it. Takes the plants out of the finished list."""
    spots = [i["pos"][:2] for i in island.items if i["type"] == "generator" and Polygon(RING).contains(Point(i["pos"][:2]))]
    return [p for p in points if all(math.dist(p[2:4], at) > 4.5 for at in spots)]


def boats(shore):
    """Two fast boats going round outside the boom."""
    pts = [[round(x, 1), round(y, 1), 0.0] for x, y, _ in round_the_shore(shore.island, ROUND, 9)]
    shore.rounds.append(dict(kind="gofast", speed=7.5, pts=pts, starts=[0.0, .5]))


def track(shore, spot, ahead):
    """The way up from the dock to the gate and on to the front door."""
    island = shore.island
    foot = np.array(dock(shore, *DOCK, 2, ("yacht", "gofast"), 1.0))
    house = next(i for i in island.items if i.get("name") == "Cayo Secreto")
    front, _ = axes(house["heading"])
    door = np.array(house["pos"][:2]) + front * (house["size"][1] / 2 + 1)
    for line in ([foot, foot + (spot - foot) * .5 + axes(DOCK[1] + 90)[0] * 6, spot + ahead * 3], [spot + ahead * 3, spot - ahead * 9, door + front * 13, door]):
        shore.path("paved", 3.2, line)
        island.block(LineString(line).buffer(2.0))


def run(shore):
    spot, ahead = gate(shore)
    walls(shore)
    towers(shore)
    inside(shore)
    track(shore, spot, ahead)
    posts(shore)
    shore_works(shore)
    fields_of_fire(shore)
    patrols(shore)
    boats(shore)
    shore.areas.append(dict(name="Cayo Secreto", around=[sol_land.LAND["secreto"]]))

"""Boats round Islas del Sol, on the same clock as Cayo Hueso's (see fleet_plan.py): day trips to the pigs and
the wrecks, conch boats, yachts, the ferry, police, big visitors and the cruise ships. Isla Rosa has none of the
yachts: it has a fishing fleet, cargo and relief ships at its quay, raiders at night, and Merryweather waiting for them.
"""
import math

from shapely.geometry import LineString, Point
from shapely.ops import unary_union

import sea_lanes
import sol_paving
from fleet_plan import Fleet, ahead, coming_in, hours, into_the_wind, leg, person, size_of
from regions import SOL
from sol_land import WHARF, heading, port, wharf
from sol_sites import BAY

BOUNDS = (-3480.0, 3480.0, -3980.0, 3980.0)
WIDE = (-5600.0, 5600.0, -5600.0, 5600.0)          # for what comes in from the open sea
# where day boats go: a spot, heading, how many
OUTINGS = [("Pig Cay", (-2316, 962), 200, 8), ("The Sapphire Hope", None, 60, 4), ("The Stone Road", None, 30, 3), ("Sandbar", (1512, -1306), 40, 9), ("La Linterna", (2694, 872), 80, 4), ("La Salina", (1560, -760), 10, 4)]
ANCHOR = [(-1050, -690), (180, -470), (1128, -900), (720, -1220), (-2330, -1760), (-560, -2960), (2290, -720), (2060, 1180), (-2230, 730), (1960, -690), (1500, -640), (2960, -1640), (1180, -1300)]
BIG = [(-1330, -650, 60), (640, -480, 120), (1190, -470, 30), (-2080, -820, 40), (1560, -360, 110), (2230, 860, 20)]
# the ways in from the open sea, as in fleet_plan.py: from the west past the atoll, from the north a good kilometre off Vice Beach, and up the strait from the south
OFFING = [((-4400, -300), (-5200, -10500)), ((-1100, 4700), (-800, 10500)), ((560, -4700), (900, -10500))]
# the square of sea west of Isla Rosa where the game keeps a film set, hills and all (docs/gta6/real-map.md)
FILM_SET = [(x - SOL["world_centre"][0], y - SOL["world_centre"][1]) for x, y in ((1024, -8192), (2560, -8192), (2560, -6144), (1024, -6144))]
# how the ferry comes alongside: at the old port, away from it again, and at Isla Rosa. It is 27 m long, so it can only turn a little while it's near the wall
TO_PORT = [port(470, -76), port(420, -28), port(385, -12.5), port(360, -7.6), port(330, -5.8)]
FROM_PORT = [port(330, -5.8), port(300, -7.4), port(270, -13), port(246, -26), port(236, -60), port(240, -130)]
TO_ROSA = [(-225.0, 2646.0), (-262.0, 2686.0), (-285.5, 2714.5), (-304.6, 2742.4)]
# calls: what, its name, which pier, which side of it, the ship's colours, hour at the gate, hour it leaves, how often, and which way in
CALLS = [("cruise_ship", "Cruise ship", 0, 1, 2, 0.0, 17.2, 24, 0), ("cruise_ship", "Cruise ship", 0, -1, 4, 7.0, 42.5, 48, 0), ("coaster", "Mail boat", 1, -1, 0, 1.4, 15.6, 24, 2)]
# the same at Isla Rosa's cargo quay: what, its name, its colours, how far along the quay, hour alongside, hour it leaves, how often, which way in, and how fast it comes
AT_THE_QUAY = [("cargo_m", "Cargo ship", 2, 372, 5.0, 38.0, 48, 1, 9), ("coaster", "Aid ship", 4, 152, 8.0, 33.0, 48, 0, 8)]
# Isla Rosa's boats: where the fishermen work, where the raiders lie up and go round, and the two beats Merryweather keeps
GROUNDS = [(-1560, 2420), (-1880, 2620), (-1200, 2440), (-560, 2520), (-120, 2420), (640, 2400), (940, 2420), (-1960, 3240), (-1300, 3240), (-420, 3390), (420, 3330), (1220, 2880), (2060, 2460), (2120, 2140)]
LAIR = [(1838, 1856, 100), (1806, 1846, 95), (1720, 1862, 280), (1700, 1836, 240)]
HUNT = [(1180, 1620), (260, 2060), (-900, 2160), (-500, 1420), (700, 1040), (1660, 1240)]
GATE = [(1420, 1760), (1120, 1980), (980, 2180), (1100, 1840)]
SOUTH, NORTH = [(-1520, 2300), (-700, 2240), (160, 2180), (760, 2060), (-100, 2010), (-1200, 2120)], [(-1500, 3330), (-700, 3430), (200, 3440), (900, 3130), (300, 3560), (-900, 3560)]
PACE = {"cruise_ship": (17, 4.0, 23.5), "coaster": (9, 2.6, 14.4)}          # under way, alongside, and how far off the middle of the pier it lies
CLEAR = 24.0          # room between a ship's stern and the end of the pier when it turns


def crew(role, *spots):
    return [person(role, n, *spot) for n, spot in enumerate(spots)]


ABOARD = {"boat": crew("beach", (0, -.6, .75), (.4, 1.2, .75)), "gofast": crew("beach", (0, -1.2, .8), (.5, -2.2, .8)), "sailboat": crew("tourist", (0, -3.2, 1.1), (.6, .5, 1.1)), "yacht": crew("beach", (.8, -9.5, 2.3), (-1, -8.5, 2.3)),
          "shrimp_boat": crew("worker", (1.6, -3.5, 1.35), (-1.5, -5.5, 1.35)), "lobster_boat": crew("worker", (.9, -1.0, 1.02, 90), (-.9, -3.2, 1.02, 200))}
SPEED = {"boat": 14, "gofast": 20, "sailboat": 5.5, "yacht": 10, "shrimp_boat": 11, "lobster_boat": 12}


def stuck(water, berth, spot, quays=None, room=0):
    """Whether a berth is shut in by shallows, by a quay in front of it, or by bridges for anything with a mast."""
    if quays and quays.distance(Point(ahead(berth))) < room:
        return True
    try:
        way = LineString([berth[:2], *water.route(ahead(berth), spot)])
    except ValueError:
        return True
    return any(water.island.ground(p.x, p.y) > -.9 for p in map(way.interpolate, range(0, int(way.length), 6)))


def able(water, shore, kinds, spot, quays):
    """Berths whose boats can get out to open water. Boats in the others stay tied up for good."""
    out = []
    for kind in kinds:
        for berth in shore.berths.get(kind, []):
            if stuck(water, berth, spot, quays, size_of(kind)[1] / 2 + 2):
                shore.afloat(kind, *berth[:3])
            else:
                out.append((kind, berth))
    return out


def day_trips(fleet, small, places):
    """Small boats leave in the morning for somewhere to swim and are back before dark."""
    turns = [(name, spot) for name, spot, count in places for _ in range(count)]
    for n, ((kind, berth), (name, spot)) in enumerate(zip(small, turns)):
        there = (*fleet.lie(spot, size_of(kind)[1]), into_the_wind(n))
        fleet.day_out(kind, n % 4, berth, there, 8.6 + n * .12, 16.8 + n * .09, SPEED[kind], "fair", ABOARD[kind], name if n % 5 == 0 else "")


def within_reach(fleet, kind, berth, spots):
    """The anchorages a boat can sail to and be home the same day, by the way it would really go."""
    far = {spot: sea_lanes.length(fleet.out(berth, spot)) for spot in spots}
    near = sorted(spots, key=far.get)
    return [s for s in near[:7] if far[s] < SPEED[kind] * 330] or near[:1]


def wanderers(fleet, berths, spots):
    """Yachts and sailing boats: out to one anchorage, on to another, home by evening."""
    for n, (kind, berth) in enumerate(berths):
        near = within_reach(fleet, kind, berth, spots)
        first, second = (fleet.lie(near[k % len(near)], size_of(kind)[1]) for k in (n * 3, n * 5 + 2))
        speed, leave = SPEED[kind], 7.8 + n % 9 * .31
        out, between = fleet.out(berth, first), fleet.water.route(first, second)
        noon = max(12.3 + n % 7 * .2, leave + hours(out, speed) + .4)
        evening = max(16.4 + n % 8 * .2, noon + hours(between, speed) + .4)
        fleet.add(kind, n % 4, [leg(leave, out, speed, into_the_wind(n)), leg(noon, between, speed, into_the_wind(n)), *fleet.home(second, berth, evening, speed)], "fair", ABOARD[kind])


def conch_boats(fleet, berths, spots):
    for n, (_, berth) in enumerate(berths):
        spot = fleet.lie(spots[(n * 4 + 1) % len(spots)], 19)
        fleet.day_out("shrimp_boat", n % 5, berth, (*spot, into_the_wind(n)), 4.2 + n * .3, 15.8 + n * .2, SPEED["shrimp_boat"], "calm", ABOARD["shrimp_boat"], "Conch boat")


def fishing_fleet(fleet, berths):
    """Everything with a net or a trap in it leaves Isla Rosa in the dark and is back for the evening market."""
    for n, (kind, berth) in enumerate(berths):
        spot = fleet.lie(GROUNDS[(n * 5 + 2) % len(GROUNDS)], size_of(kind)[1])
        fleet.day_out(kind, n % 5, berth, (*spot, into_the_wind(n)), 4.0 + n * .17, 15.2 + n * .15, SPEED[kind], "calm", ABOARD[kind], "Fishing boat")


def beat(fleet, kind, look, home, loop, begin, long, speed, crew, name):
    """Out of a berth, round and round a loop for so many hours, and home."""
    ring = [p for a, c in zip(loop, [*loop[1:], loop[0]]) for p in fleet.water.route(a, c)[:-1]]
    out = fleet.out(home, ring[0])
    first, lap = begin + hours(out, speed), hours(ring, speed)
    laps = max(1, int((long - hours(out, speed) * 2) / lap))
    fleet.add(kind, look, [leg(begin, out, speed), *[leg(first + n * lap, ring, speed) for n in range(laps)], *fleet.home(ring[0], home, first + laps * lap + .02, speed)], "always", crew, name)


def raiders(fleet):
    """The gang's fast boats: one off the port all day, three out in the strait after dark."""
    crew = [person("gangster", 0, 0, -.8, .8), person("gangster", 3, .5, -2.4, .8), person("gangster", 4, -.5, -3.2, .8)]
    beat(fleet, "gofast", 1, (*LAIR[0], 24), GATE, 7.4, 10.8, 7, crew, "Raider")
    for n in range(3):
        beat(fleet, "gofast", n % 3, (*LAIR[n + 1], 24 + n * 9), HUNT[n * 2:] + HUNT[:n * 2], 19.4 + n * .5, 8.4, 13 + n, crew, "Raider")


def picket(fleet, homes):
    """Merryweather's boats keep a beat either side of Isla Rosa, day and night."""
    crew = [person("soldier", 1, 0, -1.2, .8), person("soldier", 3, .4, 2.6, .8)]
    for n, (loop, begin) in enumerate(((SOUTH, 5.5), (NORTH, 6.0), (SOUTH, 17.5), (NORTH, 18.0))[:len(homes)]):
        beat(fleet, "patrol_boat", 0, homes[n], loop, begin, 11.4, 8, crew, "Merryweather patrol")


def quay_calls(fleet, deep):
    """Ships at Muelle Grande. Each stops off its berth, swings to lie along the quay, and tugs push it in sideways."""
    along = heading(WHARF)
    for kind, name, look, spot, come, go, cycle, gate, fast in AT_THE_QUAY:
        wide, long, _ = size_of(kind)
        berth, off = wharf(spot, -4.4 - wide / 2), wharf(spot, -long / 2 - 34)
        way, push, turn = coming_in(deep, OFFING[gate], (*off, along)), 1.3, .5
        slow = hours([off, berth], push)
        arrive = come - slow - turn - hours(way, fast)
        fleet.relay(kind, look, [leg(arrive, way, fast, along), leg(come - slow, [off, berth], push, along, hold=along), leg(go, [berth, off], push, along, hold=along), leg(go + slow + turn, way[::-1], fast)], cycle, name)


def ferry(fleet, fast=24):
    """The boats between the old port and Puerto Rosa, two round trips a day, one starting from each end. They lie
    along the quay at both: at the port they drive in and out, at Isla Rosa the mole is in the way and they back off."""
    out, home = fleet.water.route(FROM_PORT[-1], TO_ROSA[0]), fleet.water.route(TO_ROSA[0], TO_PORT[0])
    over = [(FROM_PORT, 5, None), (out, fast, None), (TO_ROSA, 4, 323)]
    back = [(TO_ROSA[::-1], 2.6, None), (home, fast, None), (TO_PORT, 5, 261)]
    for n, start in enumerate((5.6, 5.9)):
        legs, at = [], start
        for trip in ((over, back) if n == 0 else (back, over)) * 2:
            for pts, speed, rest in trip:
                legs.append(leg(at, pts, speed, rest, pts[0] == TO_ROSA[-1]))
                at += hours(pts, speed)
            at += .4
        fleet.add("yacht", 1 + n, legs, "calm", crew("tourist", (.8, -9, 2.3), (-1, -8, 2.3), (.2, -7, 2.3)), "Rosa ferry")


def police(fleet, homes, loop):
    ring = [p for a, c in zip(loop, [*loop[1:], loop[0]]) for p in fleet.water.route(a, c)[:-1]]
    for shift, berth in zip((6.0, 18.0), homes):
        out = fleet.out(berth, ring[0])
        laps = max(1, int((11.0 - hours(out, 9) * 2) / hours(ring, 9)))
        begin = shift + hours(out, 9)
        fleet.add("patrol_boat", 1, [leg(shift, out, 9), *[leg(begin + n * hours(ring, 9), ring, 9) for n in range(laps)], *fleet.home(ring[0], berth, begin + laps * hours(ring, 9) + .02, 9)], "always", [person("police", 1, 0, -1.2, .8)], "Harbor police")


def visitors(fleet, wide, moored, spots):
    """Mega yachts that stay a few days each: between two and five at once."""
    steer = wide.among(moored) if moored else wide
    for n in range(7):
        spot = spots[n % len(spots)]
        arrive, stay, berth = n * 34.0 + 5, 96.0 + n % 3 * 9, (*fleet.lie(spot, 48, wide), spot[2])
        came, goes = OFFING[n % len(OFFING)], OFFING[(n * 2 + 1) % len(OFFING)]
        fleet.add("mega_yacht", n % 5, [leg(arrive - hours(came, 11), coming_in(steer, came, berth), 11, berth[2]), leg(arrive + stay, coming_in(steer, goes, berth)[::-1], 11)], "always", [person("crew", 2, 1.5, -18, 2.6), person("beach", n % 6, -1.6, -16, 2.6)], cycle=238, passing=True)


def ship_calls(fleet, deep, piers):
    """They turn on the spot straight ahead of their berth, clear of the pier, and back in along it. One cruise ship comes to the city every morning and
    goes at dusk, and one stays there the night and goes the next evening. The mail boat, a small freighter, brings
    everything the southern islands eat and drink."""
    for kind, name, pier, side, look, come, go, cycle, gate in CALLS:
        (start, out, right, heading, long), (fast, slowly, abeam), hull = piers[pier], PACE[kind], size_of(kind)[1]
        berth = tuple(start + out * (long - hull * .375) + right * side * abeam)          # the bow sticks out past the end of the pier
        basin = ahead((*berth, heading), hull * .875 + CLEAR)
        way, clear = coming_in(deep, OFFING[gate], basin), [basin, berth]
        begin, turn, slow = come - hours(OFFING[gate], fast), .4, hours(clear, slowly)
        away = math.degrees(math.atan2(way[-3][0] - basin[0], way[-3][1] - basin[1]))
        fleet.relay(kind, look, [leg(begin, way, fast, heading), leg(begin + hours(way, fast) + turn, clear, slowly, heading, True), leg(go, clear[::-1], slowly, away), leg(go + slow + turn, way[::-1], fast)], cycle, name)


def under_sail(fleet, high, moored, berths):
    """Sailing boats keep to anchorages they can reach without going under a bridge."""
    low, fleet.open, fleet.water = (fleet.open, fleet.water), high, high.among(moored) if moored else high
    wanderers(fleet, berths, [s for s in ANCHOR if not stuck(high, (*ANCHOR[0], 0), s)])
    fleet.open, fleet.water = low


def who_can_leave(island, shore):
    """The berths of each kind of boat that can get out to sea. The rest of the boats are tied up for good here."""
    quays = unary_union([LineString(line) for _, line, _ in sol_paving.walls(island)])
    low, high = (sea_lanes.Water(island, island.items, BOUNDS, under_bridges=under) for under in (True, False))
    out = {name: able(high if name == "sailboat" else low, shore, kinds, ANCHOR[0], quays) for name, kinds in (("small", ("boat", "gofast")), ("yacht", ("yacht",)), ("sailboat", ("sailboat",)), ("shrimp_boat", ("shrimp_boat",)), ("lobster_boat", ("lobster_boat",)))}
    for berth in shore.berths.get("mega_yacht", [])[1::2]:
        shore.afloat("mega_yacht", *berth[:3])
    (conch, trawlers), (_, lobstermen), (small, _) = (at_home(out[kind]) for kind in ("shrimp_boat", "lobster_boat", "small"))
    return dict(out, shrimp_boat=conch, fishing=trawlers + lobstermen, small=small, picket=[(*b[:3], 24) for b in shore.berths.get("patrol_boat", [])])


def at_home(boats):
    """Boats of the southern islands, and boats of Isla Rosa."""
    return [pair for pair in boats if pair[1][1] < 2000], [pair for pair in boats if pair[1][1] > 2000]


def run(island, shore, wrecks):
    """Planned twice, like Cayo Hueso's: the first time to see where everything lies, and again to steer round it."""
    berths = who_can_leave(island, shore)
    fixed = [i for i in island.items if i["type"] in ("cruise_pier", "dock")]
    seas = dict(low=sea_lanes.Water(island, island.items, BOUNDS, under_bridges=True, shut=[FILM_SET]), high=sea_lanes.Water(island, island.items, BOUNDS, shut=[FILM_SET]),
                wide=sea_lanes.Water(island, island.items, WIDE, -2.9, girth=20, shut=[FILM_SET]), deep=sea_lanes.Water(island, fixed, WIDE, -7.4, girth=48, shut=[FILM_SET]))
    outings = [(name, spot or wrecks[name], count) for name, spot, _, count in OUTINGS]
    return plan(seas, plan(seas, (), berths, outings, shore.ships).moored(), berths, outings, shore.ships)


def plan(seas, moored, berths, outings, piers):
    fleet = Fleet(seas["low"], moored)
    visitors(fleet, seas["wide"], moored, BIG)
    day_trips(fleet, berths["small"], outings)
    wanderers(fleet, berths["yacht"], ANCHOR)
    under_sail(fleet, seas["high"], moored, berths["sailboat"])
    conch_boats(fleet, berths["shrimp_boat"], ANCHOR)
    fishing_fleet(fleet, berths["fishing"])
    raiders(fleet)
    picket(fleet, berths["picket"])
    ferry(fleet)
    police(fleet, [(*port(930, -8.9), BAY), (*port(938, -8.9), BAY)], [(-900, -1250), (-960, -800), (280, -470), (1180, -600), (760, -1160), (180, -1240)])
    deep = seas["deep"].among(moored) if moored else seas["deep"]
    ship_calls(fleet, deep, piers)
    quay_calls(fleet, deep)
    return fleet

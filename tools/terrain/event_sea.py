"""Staging for what happens on the water: Flight 419, the hammerhead, the burning yacht, the smugglers and divers."""
import math

import keys_pier
import outer_places
from event_crimes import last, pull_over
from event_ground import shore_near, turned
from event_streets import joined, spaced

# Flight 419: a run to the east, then a right-hand turn back toward the beach. Metres, metres a second
RUNWAY, LIFT_OFF, STRIKE, OUT = (62.0, -554.0), 800.0, 1420.0, 1950.0
RADIUS, FLOAT = 430.0, -3.6
REST = (1545.0, -1415.0, 270.0)
RESCUERS = ["patrol_boat", "patrol_boat", "gofast", "lobster_boat", "boat", "jet_ski", "boat", "jet_ski", "party_boat", "lobster_boat", "boat", "jet_ski", "gofast", "boat", "yacht", "boat"]
YACHT = (-930.0, 150.0, 330.0)
SUB_ROUTE = [(-3300, -2950), (-2500, -3080), (-1600, -3000), (-700, -3120)]
CHASE = [(-4300, -3300), (-3700, -2900), (-3300, -2250), (-3650, -1700), (-3050, -1350), (-2500, -1750), (-2700, -2350), (-2150, -2600), (-1950, -2050)]
SWIMMER = (-340.0, -962.0)
SUNK_SUB = (2930.0, -1880.0, 325.0)


def timed(points):
    """[x, y, z, speed] to [x, y, z, seconds]."""
    out, t = [], 0.0
    for k, p in enumerate(points):
        if k:
            q = points[k - 1]
            t += math.dist(p[:3], q[:3]) / max((p[3] + q[3]) / 2, .5)
        out.append([round(p[0], 1), round(p[1], 1), round(p[2], 2), round(t, 2)])
    return out


def ease(t):
    return t * t * (3 - 2 * t)


def flight_path(z):
    """The roll, the climb, the turn with no engines, and the ditching."""
    x0, y = RUNWAY
    pts = [(x0 + (LIFT_OFF - x0) * (k / 26) ** 1.6, y, z, max(2.0, 78 * (k / 26) ** .8)) for k in range(27)]
    pts += [(LIFT_OFF + (STRIKE - LIFT_OFF) * k / 20, y, z + 80 * ease(k / 20) ** .85, 79) for k in range(1, 21)]
    pts += [(STRIKE + (OUT - STRIKE) * k / 14, y, z + 80 + 38 * math.sin(k / 14 * math.pi / 2), 78 - 5 * k / 14) for k in range(1, 15)]
    top = z + 118
    for k in range(1, 41):
        a = math.radians(90 - 180 * k / 40)
        pts.append((OUT + math.cos(a) * RADIUS, y - RADIUS + math.sin(a) * RADIUS, top - (top - 23) * ease(k / 40), 73 - 9 * k / 40))
    down = y - RADIUS * 2
    touch = REST[0] + 165
    pts += [(OUT + (touch - OUT) * k / 12, down, 23 * (1 - k / 12) ** 1.4 + FLOAT * k / 12 + 1.5 * (1 - k / 12), 64) for k in range(1, 13)]
    pts += [(touch + (REST[0] - touch) * (1 - (1 - k / 16) ** 1.8), down + (REST[1] - down) * k / 16, FLOAT + .5 * math.sin(k) * (1 - k / 16), max(2.0, 62 * (1 - k / 16) ** .8)) for k in range(1, 17)]
    return timed(pts), 27 + 19, 27 + 20 + 8, 27 + 20 + 14 - 1, 27 + 20 + 14 + 40 + 11


def rescuers(water, landings):
    """Every boat that comes out to the airliner: from where, to which side of it, and where on the beach it goes after."""
    boats = []
    for n, kind in enumerate(RESCUERS):
        a = math.radians(n * 360 / len(RESCUERS) + 8)
        spot = (REST[0] + math.cos(a) * (44 + n % 3 * 9), REST[1] + math.sin(a) * (30 + n % 4 * 6))
        far = ((1160 + n * 17 % 60, -120 - n * 13 % 90), (1900 + n * 53 % 400, -900 - n * 71 % 900), (500 + n * 61 % 700, -1500 - n * 47 % 500))[n % 3]
        come, skis = water.route(far, spot), kind == "jet_ski"
        boats.append(dict(title="animal/jet_ski/0" if skis else f"event/{kind}/0", come=flat(come), to_shore=flat(water.route(spot, landings[n])), wait=round(6 + n * 1.3 + n % 4 * 2, 1), holds=2 if skis else 5))
    return boats


def flight(ground, streets, water):
    island = ground.island
    track, strike, first_out, all_out, touch = flight_path(2.72)
    edge, inland, way = shore_near(mainland(island), REST[0] - 120, REST[1] + 500)
    along = (-way[1], way[0])
    landings = [(edge[0] - way[0] * 13 + along[0] * 9 * (k - 7.5), edge[1] - way[1] * 13 + along[1] * 9 * (k - 7.5)) for k in range(16)]
    boats = rescuers(water, landings)
    beach = ground.crowd(inland[0] + way[0] * 14, inland[1] + way[1] * 14, 0, 26, 48, .6, 1.1)
    kerbs = [pull_over(streets, inland, 2.4, 260, k * 9.0) for k in (-1, 0, 1, 2)]
    ambulances = [dict(path=joined(last(streets.route((900, -790) if k % 2 else (1290, 40), c[2], 90), 420), [c[0]]), heading=c[1]) for k, c in enumerate(kerbs)]
    bed = round(island.ground(*REST[:2]), 2)
    return dict(track=track, strike=track[strike][3], first_out=track[first_out][3], all_out=track[all_out][3], touch=track[touch][3], rest=[REST[0], REST[1], bed], heading=REST[2], float=FLOAT, boats=boats,
                beach=beach, ambulances=ambulances, watch=[round(inland[0], 1), round(inland[1], 1), ground.z(*inland)], dive=[REST[0] + 34, REST[1] + 22, round(bed + 9, 1)])


def flat(line, z=0.0):
    return [[p[0], p[1], z] for p in line]


def mainland(island):
    """Just the big island, so the nearest beach is never an islet's."""
    return type("Main", (), {"land": max(getattr(island.land, "geoms", [island.land]), key=lambda g: g.area)})


def fishing(ground, water):
    """The pier, the surfboard, the dive boat and the swimmer: the same hammerhead each time."""
    def pier(x, y, z=keys_pier.DECK):
        east, north = keys_pier.at(x, y)
        return [round(east, 2), round(north, 2), z]
    out_to_sea = flat(water.route((-60, -960), (260, -1560)))
    site = next(d for d in outer_places.DIVES if d[0] == "Sandy Key reef")[1]
    others = [pier(7.2, y) for y in (92, 97, 104, 119, 124)] + [pier(-7.2, y) for y in (100, 108, 118)]
    return dict(pier=dict(angler=pier(7.3, 111), facing=round((keys_pier.HEADING + 90) % 360, 1), over=pier(13.5, 112, -.2), drag=[pier(13.5, 112, -.5), pier(30, 122, -.8), pier(46, 116, -1.0), pier(38, 101, -.6)],
                          swim=[pier(38, 101, -1.25), pier(22, 104, -1.25), pier(10.4, 103, -1.25)], steps=[pier(10.4, 101, -1.9), pier(10.4, 94.2, .52), pier(9.4, 84, .52), pier(9.2, 75, .52), pier(9.2, 64, 2.02), pier(6.4, 62.6, 2.02), pier(5.2, 70, 2.02)], others=others),
                board=dict(path=out_to_sea, watch=[-75, -925, 1.2]), boat=dict(at=[site[0] - 60, site[1] + 90, 0.0], heading=70, name="Sandy Key"),
                hunt=dict(at=[*SWIMMER, -1.8], bed=round(ground.island.ground(*SWIMMER), 2), beach=[*shore_near(mainland(ground.island), *SWIMMER)[1], .3]))


def divers(ground):
    """Dive sites with room for a shark, and shallow enough to see what happens."""
    out = []
    for n, (name, (x, y), _, _) in enumerate(outer_places.DIVES):
        bed = ground.island.ground(x, y)
        if -22 < bed < -4.5:
            out.append(dict(name=name, at=[x, y, round(max(bed + 3.2, bed * .6), 2)], bed=round(bed, 2), boat=[x + 22, y - 9, 0.0], heading=40 * n))
    return out


def yacht_fire(water):
    """A yacht burns inside the breakwater; days later the flat-bottomed boat lifts it and takes it away."""
    x, y, heading = YACHT
    beside = turned((x, y, 0), heading, 9.5, 2)
    come = water.route((-900, 1500), beside[:2])
    return dict(at=[x, y, 0.0], heading=heading, helpers=[flat(water.route((-1440, -360), turned((x, y, 0), heading, -17, 6)[:2])), flat(water.route((-1500, 150), turned((x, y, 0), heading, 26, -10)[:2]))],
                barge=flat(come), beside=beside, tow=flat(come[::-1]))


def smugglers(ground, water):
    """A race boat with a load of cocaine, the boats and helicopter that chase it, and the submarines."""
    far = [[*p, 0.0] for p in CHASE]
    line = []
    for p0, p1, p2, p3 in zip([far[0], *far], far, far[1:], [*far[2:], far[-1]]):
        for k in range(12):
            t = k / 12
            line.append([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)])
    chase = spaced([*line, far[-1]], 24)
    end = chase[-1]
    return dict(chase=chase, cutters=[flat(water.route((-1700, -1500), end[:2])), flat(water.route((-2700, -900), end[:2]))], heli=[-1373.0, -470.0, 6.0], home=flat(water.route(end[:2], (-1470, -432))),
                sub=spaced([[*p, 0.0] for p in SUB_ROUTE], 30), wreck=[*SUNK_SUB[:2], round(ground.island.ground(*SUNK_SUB[:2]), 2)])


def run(ground, streets, water):
    return dict(flight=flight(ground, streets, water), fishing=fishing(ground, water), divers=divers(ground), yacht=yacht_fire(water), smugglers=smugglers(ground, water))

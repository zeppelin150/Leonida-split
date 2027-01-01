"""Staging for the raid that can be watched on Cayo Secreto: four swimmers over the rocks at night, through the gap in the wall.

Everything is measured from what sol_fort.py built, so it follows the fort if the fort moves.
The engine plays it (tools/engine/godot/ev_fort.gd). Metres from the middle of the map; headings clockwise from north.
"""
import math

import numpy as np
from shapely.geometry import Point, Polygon

import event_views
import sol_fort
from event_ground import Ground, turned
from sol_shore import axes

MEN = 4
OUT = 74.0          # how far off the rocks they start swimming, which is outside the boom
WALL = -3.75          # where the storm wall behind the rocks is, out from the middle of a stretch of rock armour
HOLLOWS = ((-3.2, -.1, .62), (-1.2, -.1, .47), (1.9, -.7, .59), (3.8, -.3, .46))          # across, out and up: room between the rocks for a man on one knee, out of sight from the land
TOP = 2.96          # how high the walk along the wall is


def of(island, kind, name=None):
    near = Polygon(sol_fort.RING).buffer(120)
    return [i for i in island.items if i["type"] == kind and near.contains(Point(i["pos"][:2])) and name in (None, i.get("name"))]


def flat(item):
    return np.array(item["pos"][:2], float)


def spot(ground, p, lift=.05):
    return [round(float(p[0]), 2), round(float(p[1]), 2), ground.z(*p, lift)]


def water_line(island, start, ahead):
    """Where the land ends in front of a spot."""
    return next(start + ahead * s for s in np.arange(0, 220, 1.0) if island.ground(*(start + ahead * s)) < .1)


def past(ground, shore_spot):
    """A stretch of the guards' own beat along the beach, going by in front of the landing."""
    ring = [np.array(p[:2]) for p in sol_fort.round_the_shore(ground.island, sol_fort.BEAT, 6.0)]
    k = min(range(len(ring)), key=lambda n: math.dist(ring[n], shore_spot))
    return [spot(ground, ring[(k + n) % len(ring)]) for n in range(-9, 13)]


def in_the_yard(ground, danger, count):
    """Where the garrison gets down: behind sandbags first, then wherever is clear."""
    out = []
    for item in of(ground.island, "sandbags"):
        away = flat(item) - danger
        p = flat(item) + away / max(math.hypot(*away), 1) * 1.3
        if 14 < math.dist(p, danger) < 75 and Polygon(sol_fort.RING).contains(Point(p)) and ground.clear(*p, .3):
            out.append(spot(ground, p))
    return (out + ground.crowd(*(danger + np.array([-34, -10])), 4, 22, count, .5, 2.0, True))[:count]


def landing(ground, hole):
    """Over one stretch of the sea wall: how each man swims in, where he waits among the rocks, and the way over the top."""
    beach = water_line(ground.island, flat(hole), axes(hole["heading"])[0])
    rocks = min(of(ground.island, "rock_armour"), key=lambda i: math.dist(i["pos"][:2], beach))
    (ahead, right), base = axes(rocks["heading"]), rocks["pos"][2]

    def at(across, out, up=None):
        p = flat(rocks) + right * across + ahead * out
        return spot(ground, p) if up is None else [round(float(p[0]), 2), round(float(p[1]), 2), round(base + up, 2)]
    lanes = [(k - 1.5) * 2.4 for k in range(MEN)]
    return dict(swim=[[at(x, OUT, -base), at(x, 3.4, -base)] for x in lanes], rocks=[at(*hollow) for hollow in HOLLOWS],
                over=[[at(x, WALL, 1.55), at(x, WALL - 1.6)] for x in lanes], rocks_view=[at(9.5, 1.0, 2.7), at(-5.0, -5.4, 1.3)]), at(0, WALL - 3)


def way_in(ground, hole):
    """From the open water to the gap in the wall: the swim, the rocks, the climb and the step through."""
    (ahead, right), (steps, ashore) = axes(hole["heading"]), landing(ground, hole)
    outside, inside = flat(hole) + ahead * 6, flat(hole) - ahead * 7
    return dict(steps, hole=hole["pos"], out=round(hole["heading"], 1), beat=past(ground, ashore[:2]), climb=ground.walk(ashore, outside),
                through=[spot(ground, outside), [*hole["pos"][:2], round(hole["pos"][2] + .5, 2)], spot(ground, inside)],
                wall=[[*(round(float(v), 2) for v in flat(hole) + right * s - ahead * .5), round(hole["pos"][2] + TOP, 2)] for s in (-10.5, 11.5)],
                pickup=spot(ground, inside - ahead * 16 - right * 14))


def views(ground, points, found):
    """Cameras that can see: the gap from inside, the barracks when they empty, the yard they empty into."""
    door, hole = found["guards"][0]["path"], found["hole"]
    step = [hole[k] + (found["through"][2][k] - hole[k]) * .36 for k in range(3)]          # just inside: in the gap itself the wall's own box would hide everybody
    return dict(gap=event_views.overlook(ground, points, found["through"][2], [step], (hole, found["out"] + 180)),
                door=event_views.overlook(ground, points, door[0], door[1:4]),
                yard=event_views.overlook(ground, points, found["guards"][2]["at"], [one["at"] for one in found["guards"]]))


def garrison(ground, house, danger):
    """The man who gets to the bell, and where everybody from the two barracks takes cover."""
    alarm = min(of(ground.island, "alarm_post"), key=lambda i: math.dist(i["pos"][:2], danger))
    side = np.array(turned(house["pos"], house["heading"], house["size"][0] / 2 + 2.5, 0)[:2])
    doors = [np.array(turned(i["pos"], i["heading"], 0, i["size"][1] / 2 + 2)[:2]) for i in of(ground.island, "guard_post")]
    guards = [dict(at=p, path=ground.walk(doors[n % len(doors)], p)) for n, p in enumerate(in_the_yard(ground, danger, 9))]
    return dict(runner=ground.walk(side, flat(alarm) + np.array([.9, .4])), alarm=alarm["pos"], guards=guards)


def way_out(ground, house):
    """The boss's own way out: his front door, the dock and a fast boat."""
    front = np.array(turned(house["pos"], house["heading"], 0, house["size"][1] / 2 + 3)[:2])
    ahead, right = axes(sol_fort.DOCK[1])
    end = np.array(sol_fort.DOCK[0]) + ahead * 72
    return dict(boss=[spot(ground, front), *ground.walk(front, sol_fort.DOCK[0])[1:], [*(round(float(v), 2) for v in end), 1.4]],
                boat=[[*(round(float(v), 1) for v in end + ahead * s + right * 5), 0.0] for s in (0, 60, 900)])


def raid(island, town, points):
    ground = Ground(island, town)
    hole, generator, house = (of(island, kind)[0] for kind in ("fort_breach", "generator", "gov_house"))
    danger, (ahead, right) = flat(generator), axes(hole["heading"])
    inside = flat(hole) - ahead * 7
    found = dict(zone=[*spot(ground, np.mean(sol_fort.RING, axis=0)), 150.0], generator=generator["pos"],
                 box=spot(ground, danger + (inside - danger) / math.dist(inside, danger) * 2.6),
                 hold=[spot(ground, danger + right * (k * 2.6 - 3.2) + ahead * (4.6 + k % 2 * 1.4)) for k in range(MEN)],
                 **way_in(ground, hole), **garrison(ground, house, danger), **way_out(ground, house))
    found.update(cross=[ground.walk(found["through"][-1], p) for p in found["hold"]], back=ground.walk(found["box"], found["hold"][0]), board=[ground.walk(p, found["pickup"]) for p in found["hold"]])
    return dict(found, views=views(ground, points, found))


def titles():
    return [*(f"person/stand/{role}/{look}" for role, count in (("soldier", 3), ("gangster", 6), ("local", 3)) for look in range(count)), "event/rifle/0", "event/ak/0", "event/valkyrie/0", "event/gofast/0"]


def look_again(island, town, data):
    """The cameras once more, after the ground has been leveled."""
    found = data["events"]["raid_secreto"]
    found["views"] = views(Ground(island, town), data["points"], found)


def build(island, town, points):
    return dict(raid_secreto=raid(island, town, points)), titles()

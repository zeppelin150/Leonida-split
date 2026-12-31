#!/usr/bin/env python3
"""Flights between Cayo Hueso and Islas del Sol: two connectors, two private jets, the jet the viewer rides in, and the seaplanes.

    python3 tools/terrain/air_link.py OUT_DIR ENGINE_DIR

Run after both islands are populated. It writes links.json for the engine, and flights_between.json for
the handoff with the same planes in the game's coordinates. Every plane has a stand at both airports and one line to
follow each way, from stand to stand, with the second at which it reaches each point. Positions
are metres from Cayo Hueso's centre, east then north, even at Islas del Sol: both islands lie in
one sea, and the engine knows how far apart they are.

Planes take off and land to the east at both airports, like the rest of the traffic. So the way
out is nearly straight, and the way back goes round: over the harbor of Islas del Sol City, west along
the south shore of Cayo Hueso, right past Hacienda Tapia, and in over Old Town.
"""
import json
import math
import pathlib
import sys

import numpy as np

import seaplane_link
from keys_flights import fine, rounded
from regions import CAYO_THIRD, SOL
from sol_land import airport

GAP = tuple(b - a for a, b in zip(CAYO_THIRD["world_centre"], SOL["world_centre"]))
HOMEWARD = 7.0          # how fast a plane turns onto its stand
# how each kind flies, in metres a second and metres: speed on the taxiway, when it lifts off, cruising and over the fence; how steeply it climbs; and the length of its run
JET = dict(taxi=13.0, lift=52.0, cruise=160.0, final=53.0, climb=.13, run=340.0, corner=11.0)
PROP = dict(taxi=10.0, lift=45.0, cruise=105.0, final=47.0, climb=.10, run=330.0, corner=11.0)


def sol(u, v):
    """A spot in the frame of Islas del Sol's runway (along it, then away from the terminal), in Cayo Hueso's metres."""
    x, y = airport(u, v)
    return x + GAP[0], y + GAP[1]


# Taxiways as (x, y) from the lane beside the stands to where the take-off run starts, and from the end of the landing run back to the lane.
FIELDS = {
    "prop": dict(lane=lambda x: (x, -384.0), out=[(320.0, -384.0), (320.0, -408.0)], ahead=(1.0, 0.0), touch=(285.0, -408.0), stop=(575.0, -408.0), back=[(594.0, -410.0), (594.0, -400.0), (320.0, -400.0), (320.0, -384.0)]),
    "main": dict(lane=lambda x: (x, -612.0), out=[(380.0, -612.0), (380.0, -554.0)], ahead=(1.0, 0.0), touch=(240.0, -554.0), stop=(762.0, -554.0), back=[(780.0, -554.0), (780.0, -612.0)]),
    "sol": dict(lane=lambda u: sol(u, -140.0), out=[sol(-50, -140), sol(-50, 0)], ahead=tuple(np.subtract(sol(1, 0), sol(0, 0))), touch=sol(-460, 0), stop=sol(-66, 0), back=[sol(-50, 0), sol(-50, -140)]),
}
# title, what it is, its stands (field, how far along the lane, how far off it; a minus is to the right looking along the runway), how it flies, how high each way, and how far north or south of the others it keeps.
# The planes that live at each airport circle at 420 m, so nothing here cruises near that.
PLANES = [("animal/commuter/0", "Connector", ("main", 566.0, -32.0), ("sol", 106.0, 46.0), PROP, (310, 510), 260), ("animal/commuter/0", "Connector", ("main", 592.0, -32.0), ("sol", 134.0, 46.0), PROP, (330, 540), -260),
          ("animal/business_jet/0", "Private jet", ("prop", 358.0, 16.0), ("sol", -180.0, 28.0), JET, (540, 620), 480), ("animal/business_jet/1", "Private jet", ("main", 722.0, -28.0), ("sol", -214.0, 28.0), JET, (600, 680), -480)]
RIDE = ("event/ride_jet/0", "The jet", ("prop", 462.0, 16.0), ("sol", -140.0, 28.0), JET, (480, 560), 0)


def unit(v):
    v = np.array(v, float)
    return v / (np.hypot(*v) or 1)


def stand(field, along, off):
    """Where a plane parks, and the spot on the lane it turns off at."""
    here = np.array(FIELDS[field]["lane"](along))
    ahead = np.array(FIELDS[field]["ahead"])
    return here + np.array([-ahead[1], ahead[0]]) * off, here


def flat(points, corner, step):
    """A line on the ground with its corners cut to curves, as an array of (x, y)."""
    return np.array(fine(rounded([(*p[:2], 0.0) for p in points], corner), step))[:, :2]


def pushback(place, how):
    """Tail first out of the stand, round until the nose points along the taxiway."""
    spot, lane = stand(*place)
    onward = unit(np.array(FIELDS[place[0]]["out"][0]) - lane)
    return flat([spot, lane, lane - onward * 17], how["corner"], 1.5)


def ways(start, end, how, aside):
    """The whole line over the ground from one stand to the other, and the points on it where something changes."""
    leave, reach = FIELDS[start[0]], FIELDS[end[0]]
    begin, (spot, lane) = pushback(start, how)[-1], stand(*end)
    line_up = np.array(leave["out"][-1])
    lift = line_up + unit(leave["ahead"]) * how["run"]
    taxi_out = flat([begin, *leave["out"], line_up + unit(leave["ahead"]) * 30], how["corner"], 3)
    air = [line_up + unit(leave["ahead"]) * 30, *(homeward if end[0] != "sol" else outward)(lift, reach, aside), reach["touch"]]
    air = np.array(fine(rounded([(*p, 0.0) for p in air], 900), 25))[:, :2]
    taxi_in = flat([reach["stop"], *reach["back"], lane, spot], how["corner"], 3)
    run = flat([reach["touch"], reach["stop"]], 1, 12)
    return dict(taxi_out=taxi_out, air=air, run=run, taxi_in=taxi_in)


def outward(lift, reach, aside):
    """Out over the sea past Boca Grande and the atoll, then in along the south shore of the city island."""
    ahead = unit(reach["ahead"])
    return [(1500.0, lift[1]), np.array((5200.0, 1300.0 + aside)), np.array(reach["touch"]) - ahead * 4300]


def homeward(lift, reach, aside):
    """Left round over the strait and the old port, back past the atoll, along Cayo Hueso's south shore and round to land."""
    south, west = -1650.0 - abs(aside) * .5, -3200.0 - abs(aside)
    return [sol(1450, 0), sol(1450, -1500 - aside * .4), (6300.0, 250.0 + aside), (2300.0, south), (west, south), (west, reach["touch"][1])]


def heights(gone, lift, touch, ground, how, high):
    """How high it is after each metre: up, level, down and over the fence."""
    up, down = gone - lift, touch - gone
    rise = np.where(up < 260, how["climb"] * np.maximum(up, 0) ** 2 / 520, how["climb"] * (up - 130))
    fall = np.where(down < 140, .078 * np.maximum(down, 0) ** 2 / 280, .078 * (down - 70))
    out = np.minimum(np.minimum(ground[0] + rise, ground[1] + fall), high)
    smooth = np.convolve(np.pad(out, 12, mode="edge"), np.ones(25) / 25, "valid")
    near = np.clip(np.minimum(up, down) / 900, 0, 1)          # only up in the air, so the wheels stay on the runway
    out = out * (1 - near) + smooth * near
    return np.where(up <= 0, ground[0], np.where(down <= 0, ground[1], out))


def clock(gone, marks):
    """Seconds at each point, with the speed changing evenly between marks of (metres, speed)."""
    at, fast = zip(*marks)
    speed = np.sqrt(np.interp(gone, at, np.square(fast)))
    return np.concatenate([[0], np.cumsum(np.diff(gone) / np.maximum((speed[1:] + speed[:-1]) / 2, .6))])


def flight(start, end, how, high, aside, ground):
    """One way: the push back, the line from there to the other stand, and the seconds that matter to the runways."""
    legs = ways(start, end, how, aside)
    line = np.concatenate([legs["taxi_out"], legs["air"][1:], legs["run"][1:], legs["taxi_in"][1:]])
    gone = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    out, touch = len(legs["taxi_out"]) - 1, len(legs["taxi_out"]) + len(legs["air"]) - 2
    stop = touch + len(legs["run"]) - 1
    lift = gone[out] + how["run"] - 30
    z = heights(gone, lift, gone[touch], ground, how, high)
    seconds = clock(gone, [(0, 1.5), (18, how["taxi"]), (gone[out] - 45, how["taxi"] * .8), (gone[out], 6), (lift, how["lift"]), (lift + 2600, how["cruise"]), (gone[touch] - 6500, how["cruise"]), (gone[touch] - 1500, how["final"] * 1.08),
                           (gone[touch], how["final"]), (gone[stop], 13), (gone[stop] + 20, how["taxi"]), (gone[-1] - 34, HOMEWARD), (gone[-1], 1.2)])
    wait = int(np.searchsorted(gone, gone[touch] - (6800 if end[0] == "sol" else 13500)))
    aside_of = np.abs((line - line[touch]) @ np.array([-FIELDS[end[0]]["ahead"][1], FIELDS[end[0]]["ahead"][0]]))
    off = stop + int(np.argmax(aside_of[stop:] > 13))
    back = pushback(start, how)
    return dict(back=numbers(back, np.full(len(back), ground[0]), clock(distance(back), [(0, 1.0), (6, 2.6), (distance(back)[-1] - 4, 2.6), (distance(back)[-1], .8)])), track=numbers(line, z, seconds),
                enter=tenth(seconds[np.searchsorted(gone, gone[out] - 55)]), clear=tenth(seconds[np.searchsorted(gone, lift + 420)]), land=tenth(seconds[touch]), off=tenth(seconds[off]),
                lift=tenth(seconds[np.searchsorted(gone, lift)]), wait=tenth(seconds[wait]), ring=ring(line, z, wait, how["cruise"]))


def distance(line):
    return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])


def tenth(v):
    return round(float(v), 1)


def numbers(line, z, seconds):
    return [[*(round(float(v), 2) for v in (x, y, h)), round(float(t), 4)] for (x, y), h, t in zip(line, z, seconds)]


def ring(line, z, at, speed, radius=520.0):
    """A circle to the left, back to the same spot, for when the runway isn't free."""
    ahead = unit(line[at + 1] - line[at])
    left = np.array([-ahead[1], ahead[0]])
    middle, turns = line[at] + left * radius, np.linspace(0, math.tau, 61)
    around = np.array([middle - left * radius * math.cos(a) + ahead * radius * math.sin(a) for a in turns])
    return numbers(around, np.full(len(turns), z[at]), turns * radius / speed)


def plane(title, name, west, east, how, high, aside, ground):
    """A plane with its two stands, and its two flights: out to Islas del Sol, and home."""
    homes = []
    for place, z in ((west, ground[0]), (east, ground[1])):
        spot, lane = stand(*place)
        face = unit(spot - lane)
        homes.append(dict(strip=place[0] if place[0] != "sol" else "main", stand=[round(float(spot[0]), 2), round(float(spot[1]), 2), z], heading=round(math.degrees(math.atan2(face[0], face[1])) % 360, 1)))
    return dict(title=title.replace("/", "-"), name=name, homes=homes, flights=[flight(west, east, how, high[0], aside, ground), flight(east, west, how, high[1], aside, ground[::-1])])


def vacate(items, at_sol=False):
    """Leaves out the parked planes whose stands these use."""
    spots = [stand(*place)[0] - (GAP if at_sol else (0, 0)) for one in (*PLANES, RIDE) for place in one[2:4] if (place[0] == "sol") == at_sol]
    return [i for i in items if i["type"] not in ("commuter", "business_jet") or min(math.dist(i["pos"][:2], s) for s in spots) > 8]


def in_game(data):
    """The same planes in Leonida's own coordinates, for the handoff."""
    cx, cy = CAYO_THIRD["world_centre"]

    def moved(points):
        return [[round(x + cx, 2), round(y + cy, 2), *rest] for x, y, *rest in points]
    return [dict(one, homes=[dict(home, stand=moved([home["stand"]])[0]) for home in one["homes"]], flights=[{k: moved(v) if isinstance(v, list) else v for k, v in way.items()} for way in one["flights"]])
            for one in (*data["planes"], *data["seaplanes"], data["ride"])]


def run(out, target):
    ground = [json.loads((out / f"{key}_placements.json").read_text())["life"]["flights"]["planes"][0]["stand"][2] for key in ("cayo_hueso_3", "islas_del_sol")]
    data = dict(planes=[plane(*one, ground) for one in PLANES], ride=plane(*RIDE, ground), seaplanes=seaplane_link.run(json.loads((out / "islas_del_sol_placements.json").read_text())["floats"]))
    (target / "links.json").write_text(json.dumps(data, separators=(",", ":")))
    (out / "flights_between.json").write_text(json.dumps(in_game(data), separators=(",", ":")))
    for one in [*data["planes"], *data["seaplanes"], data["ride"]]:
        print(one["name"], [f"{f['track'][-1][3]:.0f} s, lands after {f['land']:.0f}, up to {max(p[2] for p in f['track']):.0f} m" for f in one["flights"]])


if __name__ == "__main__":
    run(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))

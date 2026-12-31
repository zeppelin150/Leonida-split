"""Aircraft on the move: holding patterns, approaches, taxi routes, stands and departures.

Every flight path is a list of points, each with a height and the second it is reached. The
engine only has to follow them and keep two aircraft off one runway. Metres, east then north.
Landings and takeoffs are both to the east, into the trade wind.
"""
import math

import numpy as np

MAIN = dict(name="main", y=-554, start=22, end=1022, high=420, far=2200, out=3600, hold=(-2300, 1500), final=68, roll=60, cruise=95, taxi=11, rest=(210, 380),
            touch=170, stop=760, off=[(780, -554), (780, -612)], lane=-612, on=[(380, -612), (380, -554), (52, -554)], pace=130)
PROP = dict(name="prop", y=-408, start=162, end=762, high=150, far=1150, out=1700, hold=(-1500, 750), final=40, roll=34, cruise=52, taxi=7, rest=(35, 90),
            touch=225, stop=500, off=[(510, -404), (320, -404), (320, -382)], lane=-382, on=[(320, -382), (320, -408), (180, -408)], pace=12)
# aircraft, runway, where it parks (x, y), and which way it faces there
FLEET = [("airliner", "main", 491, -638), ("airliner", "main", 638, -638), ("light_plane", "prop", 202, -366), ("light_plane", "prop", 262, -366), ("light_plane", "prop", 302, -366),
         ("business_jet", "prop", 386, -368), ("business_jet", "prop", 426, -368)]


def rounded(points, radius):
    """Corners cut to curves. Points are (x, y, z)."""
    pts = [np.array(p, float) for p in points]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        before, after = a - b, c - b
        reach = min(radius, np.linalg.norm(before[:2]) * .49, np.linalg.norm(after[:2]) * .49)
        p, q = b + before / (np.linalg.norm(before[:2]) or 1) * reach, b + after / (np.linalg.norm(after[:2]) or 1) * reach
        steps = max(4, int(reach / 12) + 4)
        out += [p * (1 - t) ** 2 + 2 * b * t * (1 - t) + q * t * t for t in np.linspace(0, 1, steps)]
    return out + [pts[-1]]


def timed(legs):
    """Joins legs of (points, speed at the start, speed at the end) into [x, y, z, seconds]."""
    out, clock = [], 0.0
    for points, fast, slow in legs:
        gaps = [float(np.linalg.norm(b - a)) for a, b in zip(points, points[1:])]
        whole, gone = sum(gaps) or 1, 0.0
        if not out:
            out.append([*points[0], 0.0])
        for point, gap in zip(points[1:], gaps):
            if gap < .05:
                continue
            gone += gap
            speed = math.sqrt(max(fast ** 2 + (slow ** 2 - fast ** 2) * (gone - gap / 2) / whole, 1.0))
            clock += gap / speed
            out.append([*point, clock])
    return [[round(float(v), 2) for v in p] for p in out]


def fine(points, step):
    """More points along straight stretches, so speed changes smoothly."""
    out = [points[0]]
    for a, b in zip(points, points[1:]):
        count = max(1, int(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * (i + 1) / count for i in range(count)]
    return out


def hold(r):
    """The oval aircraft wait in, starting at the point where they may leave it."""
    x, long = r["hold"]
    y, z, wide = -r["far"], r["high"], long * .8
    ring = [(x, y, z), (x - long / 2, y, z), (x - long / 2, y - wide, z), (x + long / 2, y - wide, z), (x + long / 2, y, z), (x, y, z)]
    return timed([(fine(rounded(ring, wide / 2), 40), r["cruise"], r["cruise"])])


def arrival(r, stand, ground):
    """From the oval round to final, down, off the runway and onto the stand. Also when it lands and when the runway is clear."""
    x, long = r["hold"]
    sx, sy = stand
    begin = r["start"] - (r["high"] - 12) / .07
    turn = r["far"] * .3
    air = [(x, -r["far"], r["high"]), (min(x - long * .3, begin - turn), -r["far"], r["high"]), (min(x - long * .3, begin - turn), r["y"], r["high"]), (begin, r["y"], r["high"]),
           (r["start"] - 60, r["y"], 13), (r["touch"], r["y"], ground)]
    down = [np.array((r["touch"], r["y"], ground), float), np.array((r["stop"], r["y"], ground), float)]
    taxi = [(r["stop"], r["y"], ground), *[(*p, ground) for p in r["off"]], (sx, r["lane"], ground), (sx, sy, ground)]
    legs = [(fine(rounded(air, turn), 25), r["cruise"], r["final"]), (fine(down, 12), r["final"] * .92, r["taxi"]), (fine(rounded(taxi, 9), 4), r["taxi"], 2.5)]
    path = timed(legs)
    land = next(p[3] for p in path if p[2] <= ground + .05)
    clear = next(p[3] for p in path if p[3] > land and abs(p[1] - r["y"]) > 14)
    return dict(path=path, land=land, clear=clear)


def departure(r, stand, ground):
    """Back out of the stand, taxi, take off and fly round to the oval."""
    sx, sy = stand
    way = -1 if r["on"][0][0] < sx else 1
    back = timed([(fine([np.array((sx, sy, ground), float), np.array((sx, r["lane"], ground), float)], 3), 2.2, 2.2)])
    taxi = [(sx, r["lane"], ground), (sx + way * 14, r["lane"], ground), *[(*p, ground) for p in r["on"]], (r["on"][-1][0] - 12, r["y"] + 9, ground), (r["on"][-1][0] - 4, r["y"], ground), (r["on"][-1][0] + 14, r["y"], ground)]
    lift = r["start"] + (r["end"] - r["start"]) * .62
    x, long = r["hold"]
    air = [(lift, r["y"], ground), (lift + 160, r["y"], ground + 12), (r["out"], r["y"], r["high"]), (r["out"] + r["far"] * .3, r["y"], r["high"]), (r["out"] + r["far"] * .3, -r["far"], r["high"]), (x, -r["far"], r["high"])]
    run_up = [np.array(taxi[-1], float), np.array((lift, r["y"], ground), float)]
    legs = [(fine(rounded(taxi, 7), 4), 2.5, r["taxi"]), (fine(run_up, 12), 3, r["roll"]), (fine(rounded(air, r["far"] * .28), 30), r["roll"], r["cruise"])]
    path = timed(legs)
    return dict(back=back, path=path, enter=next(p[3] for p in path if abs(p[1] - r["y"]) < 12), clear=next(p[3] for p in path if p[2] > ground + 25))


def run(island):
    strips, planes = {}, []
    for r in (MAIN, PROP):
        strips[r["name"]] = dict(hold=hold(r), pace=r["pace"])
    for kind, name, x, y in FLEET:
        r = MAIN if name == "main" else PROP
        ground = island.ground(x, y) + .05
        planes.append(dict(kind=kind, strip=name, stand=[x, y, round(ground, 2)], arrive=arrival(r, (x, y), ground), depart=departure(r, (x, y), ground), rest=r["rest"]))
    return dict(strips=strips, planes=planes)

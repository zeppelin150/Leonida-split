"""Seaplanes, the only way to fly to Isla Rosa: one from the old port, one from Cayo Hueso.

They share no runway, so all they wait for is daylight and fair weather. Each has a berth at both ends
and one line to follow each way, from berth to berth: slowly out over the water, a run into the wind, the
flight, a splash and slowly in to the dock. Positions are metres from Cayo Hueso's centre. air_link.py
writes them into links.json with the other planes.
"""
import math

import numpy as np

import keys_port
from keys_flights import fine, rounded

HOW = dict(taxi=11.0, lift=34.0, cruise=62.0, final=33.0, climb=.12, run=250.0)
ACROSS = 170.0          # how far it runs on after the splash
# where each place's planes leave the water and come down to it: a spot in the place's own metres, and the way they point
WATER = {"port": dict(leave=((-1480.0, -1400.0), 300.0), land=((-1830.0, -1196.0), 120.0)), "rosa": dict(leave=((-440.0, 2560.0), 200.0), land=((-594.0, 2140.0), 20.0)), "cayo": dict(leave=((-440.0, 610.0), 8.0), land=((-352.0, 1130.0), 189.0))}
# what it flies over on the way: each spot from the middle of the island it is near
OVER = {("port", "rosa"): [("sol", -2384.0, -280.0), ("sol", -1784.0, 1120.0)], ("rosa", "port"): [("sol", -984.0, 1320.0), ("sol", -2784.0, 320.0)],
        ("cayo", "rosa"): [("cayo", 700.0, 2300.0), ("sol", -3884.0, 720.0), ("sol", -1584.0, 720.0)], ("rosa", "cayo"): [("sol", -1384.0, 1120.0), ("sol", -3884.0, 120.0), ("cayo", 2100.0, 2700.0), ("cayo", 300.0, 2600.0)]}
# title, name, its two ends as (place, which float), and how high it flies each way
PLANES = [("event/seaplane/0", "Rosa Air", ("port", 1), ("rosa", 0), (170, 150)), ("event/seaplane/2", "Rosa Air", ("cayo", None), ("rosa", 2), (190, 160))]


def toward(heading):
    a = math.radians(heading)
    return np.array([math.sin(a), math.cos(a)])


def berth(place, which, floats, gap):
    """Where a plane lies at a dock, and the way it points."""
    x, y, heading = keys_port.FLOAT if place == "cayo" else floats[which]
    return np.array([x, y]) + (0 if place == "cayo" else gap), heading


def flat(points, corner, step):
    return np.array(fine(rounded([(*p[:2], 0.0) for p in points], corner), step))[:, :2]


def lane(place, what, gap):
    (x, y), heading = WATER[place][what]
    return np.array([x, y]) + (0 if place == "cayo" else gap), toward(heading)


def line(start, end, over, floats, gap):
    """Everything from one berth to the other, as three stretches: out over the water, through the air, and in."""
    (here, way), (there, last) = berth(*start, floats, gap), berth(*end, floats, gap)
    (off, ahead), (splash, down) = lane(start[0], "leave", gap), lane(end[0], "land", gap)
    out = flat([here, here + toward(way) * 30, off - ahead * 70, off], 16, 3)
    air = flat([off, off + ahead * (HOW["run"] + 420), *over, splash - down * 1300, splash], 420, 14)
    come = flat([splash, splash + down * ACROSS, there - toward(last) * 75 + side(there, splash, last) * 45, there - toward(last) * 38, there], 16, 3)
    return out, air, come


def side(there, splash, heading):
    """Away from the dock: the side of the berth that the open water is on."""
    right = toward(heading + 90)
    return right if (splash - there) @ right > 0 else -right


def flight(start, end, high, floats, gap):
    from air_link import clock, distance, heights, numbers, tenth
    over = [np.array([x, y]) + (gap if near == "sol" else 0) for near, x, y in OVER[start[0], end[0]]]
    out, air, come = line(start, end, over, floats, gap)
    whole = np.concatenate([out, air[1:], come[1:]])
    gone = distance(whole)
    off, down = gone[len(out) - 1], gone[len(out) + len(air) - 2]
    lift, stop = off + HOW["run"], down + ACROSS
    z = heights(gone, lift, down, (0.0, 0.0), HOW, high)
    seconds = clock(gone, [(0, .8), (14, HOW["taxi"]), (off - 20, HOW["taxi"]), (off, 5), (lift, HOW["lift"]), (lift + 1500, HOW["cruise"]), (down - 3600, HOW["cruise"]), (down - 700, HOW["final"] * 1.1), (down, HOW["final"]), (stop, 9), (stop + 20, HOW["taxi"]), (gone[-1] - 90, 7), (gone[-1] - 30, 3.2), (gone[-1], .6)])
    track = numbers(whole, z, seconds)
    return dict(back=track[:2], track=track, ring=track[:2], enter=0.0, clear=tenth(seconds[np.searchsorted(gone, lift)]), land=tenth(seconds[np.searchsorted(gone, down)]), off=tenth(seconds[-1]), lift=tenth(seconds[np.searchsorted(gone, lift)]), wait=0.0)


def run(floats):
    from air_link import GAP
    gap = np.array(GAP)
    out = []
    for title, name, west, east, high in PLANES:
        homes = []
        for end in (west, east):
            spot, way = berth(*end, floats, gap)
            homes.append(dict(strip="water", stand=[round(float(spot[0]), 2), round(float(spot[1]), 2), 0.0], heading=way))
        out.append(dict(title=title.replace("/", "-"), name=name, homes=homes, flights=[flight(west, east, high[0], floats, gap), flight(east, west, high[1], floats, gap)]))
    return out

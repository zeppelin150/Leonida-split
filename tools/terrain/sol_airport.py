"""Islas del Sol International: fence, lights, ground crew, parking and the planes that come and go. Also the
parking lots elsewhere, which are laid beside a road so that every one has a way in.

The airport is measured along the runway and away from the terminal (see sol_land.airport) and turned
into the island's metres here.
"""
import math

import numpy as np
from shapely.geometry import LineString, Point

import keys_flights
import keys_lots
from sol_land import RUNWAY, airport, heading, inland

ALONG, OCEAN = heading(RUNWAY), inland(RUNWAY)
FENCE = [(-40, -262), (-430, -232), (-700, -190), (-716, 60), (716, 66), (716, -150), (420, -205), (322, -250), (300, -262)]
STRIP = dict(name="main", y=0, start=-640, end=640, high=420, far=2200, out=3600, hold=(-2600, 1500), final=68, roll=60, cruise=95, taxi=11, rest=(220, 400),
             touch=-520, stop=235, off=[(287, 0), (287, -140)], lane=-140, on=[(-300, -140), (-661, -140), (-661, 0)], pace=95)
PLANES = [("airliner", 0, -186), ("airliner", 240, -186), ("business_jet", -160, -168), ("business_jet", -196, -168), ("light_plane", -246, -170), ("light_plane", -282, -170)]
# working vehicles: kind, along, across, turn from the runway's heading
CREW = [("tug", 70, -176, 0), ("tug", 170, -176, 0), ("baggage_cart", 73.4, -176, 0), ("baggage_cart", 76.8, -176, 0), ("baggage_cart", 173.4, -176, 0), ("fuel_truck", 90, -172, 20), ("fuel_truck", 214, -174, 0), ("shuttle", 146, -200, 0),
        ("truck", -76, -196, 90), ("truck", -82, -196, 90), ("truck", -94, -196, 90), ("van", -120, -196, 0)]
CURB = [("shuttle", 84), ("shuttle", 91), ("sedan", 100), ("sedan", 106), ("compact", 112), ("suv", 121), ("sedan", 128), ("van", 137), ("shuttle", 146)]
# lots: the road they open on, a spot on the side they're on, width, depth, share of bays taken
LOTS = [("Terminal Loop", airport(120, -300), 84, 33, .7), ("Terminal Loop", airport(36, -300), 58, 33, .5), ("Terminal Loop", airport(206, -300), 58, 33, .6), ("Calle del Caracol", (-1652, -1690), 46, 17, .8),
        ("Paseo Marítimo", (-1762, -1880), 58, 17, .7), ("Paseo Marítimo", (-1880, -2120), 58, 17, .5), ("Paseo Marítimo", (-1490, -1790), 50, 17, .6), ("Avenida del Sol", (232, -1600), 46, 17, .7), ("Avenida del Sol", (238, -1810), 46, 17, .5),
        ("Avenida Coral", (1560, -2110), 60, 17, .7), ("Avenida Coral", (2140, -2210), 60, 17, .6), ("Avenida Coral", (1880, -2166), 56, 17, .5), ("Paseo Paraíso", (92, -990), 58, 17, .8), ("Paseo Paraíso", (-60, -1020), 50, 17, .7),
        ("Paseo del Golf", (366, -884), 40, 17, .6)]


def beside(island, roads, name, spot, w, d, share):
    """A lot along a road, on the side the spot is on, as close to it as there is room."""
    from populate import frontage, rectangle
    road = min((r for r in roads if r["name"] == name), key=lambda r: r["line"].distance(Point(spot)))
    line = road["line"]
    s, edge = line.project(Point(spot)), road["width"] / 2 + road["walk"] + 2.5
    for shift in (0, 8, -8, 16, -16, 26, -26, 38, -38):
        for side in (1, -1):
            x, y, turn = frontage(line, min(max(s + shift, 0), line.length), side, edge + d / 2)
            shape = rectangle(x, y, turn, w, d)
            if math.dist((x, y), spot) < math.dist((2 * line.interpolate(s).x - x, 2 * line.interpolate(s).y - y), spot) and island.fits(shape, 1.0):
                keys_lots.reserve(island, x, y, turn, w, d, "cars", share)["gate"] = round(2.5 + road["walk"] + .6, 1)
                return True
    return False


def lots(island, roads):
    """Every lot, and the ones there was no room for."""
    return [("lot", name) for name, *rest in LOTS if not beside(island, roads, name, *rest)]


def fence(clutter, step=4.0):
    line = LineString([airport(*p) for p in FENCE])
    for s in np.arange(step / 2, line.length, step):
        a, b, p = line.interpolate(s - 1), line.interpolate(s + 1), line.interpolate(s)
        if clutter.lot.island.land.contains(p):
            clutter.put("fence_panel", p.x, p.y, math.degrees(math.atan2(b.x - a.x, b.y - a.y)) + 90)
    for u in range(-672, 673, 56):
        for v in (24, -24):
            clutter.put("runway_light", *airport(u, v), 0)
    clutter.put("windsock", *airport(-420, -60), 40)


def crew(lot):
    """Carts and trucks on the apron and pick-ups at the terminal kerb."""
    for kind, u, v, turn in CREW:
        lot.park(kind, *airport(u, v), ALONG + turn, on_road=True)
    road = min((r for r in lot.roads if r["name"] == "Terminal Loop"), key=lambda r: r["line"].distance(Point(airport(120, -262))))
    for kind, u in CURB:
        s = road["line"].project(Point(airport(u, -262)))
        p, q = road["line3"].interpolate(s), road["line"].interpolate(s + 1)
        along = np.array([q.x - p.x, q.y - p.y]) / (math.hypot(q.x - p.x, q.y - p.y) or 1)
        toward = np.array(airport(u, -240)) - (p.x, p.y)
        out = np.array([along[1], -along[0]])
        out = out if out @ toward > 0 else -out
        lot.park(kind, p.x + out[0] * (road["width"] / 2 - 1.2), p.y + out[1] * (road["width"] / 2 - 1.2), math.degrees(math.atan2(along[0], along[1])), p.z + .07, on_road=True)


def turned(path):
    return [[round(v, 2) for v in airport(x, y)] + [z, t] for x, y, z, t in path]


def flights(island):
    """The same flying as Cayo Hueso's main runway, turned to lie along this one."""
    planes = []
    for kind, u, v in PLANES:
        ground = island.ground(*airport(u, v)) + .05
        come, go = keys_flights.arrival(STRIP, (u, v), ground), keys_flights.departure(STRIP, (u, v), ground)
        planes.append(dict(kind=kind, strip="main", stand=[*(round(m, 2) for m in airport(u, v)), round(ground, 2)], arrive=dict(come, path=turned(come["path"])), depart=dict(go, back=turned(go["back"]), path=turned(go["path"])), rest=STRIP["rest"]))
    return dict(strips=dict(main=dict(hold=turned(keys_flights.hold(STRIP)), pace=STRIP["pace"])), planes=planes)

"""The cays of Islas del Sol: the village, the pigs, the smugglers, the swim-in cave, the sea cliffs and the lake
with the flamingos. The boss's own island is in sol_fort.py. Spots are metres.
"""
import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points

import sol_fort
import sol_land
import sol_sites
from sol_shore import axes, dock
from sol_sites import settle

PIG = "crm_pig_yorkshireamerican_m_00"
VILLAGE = [(2588, -1388), (2650, -1330), (2708, -1240), (2752, -1140), (2822, -1040), (2886, -962), (2938, -912)]
STRIP = (np.array([2972.0, -40.0]), np.array([2986.0, 500.0]))
CAVE = (2652.0, 930.0)
LAKE = sol_land.PONDS["salina"]


def village(shore):
    """Cayo Viejo: one path, a church, and a few dozen painted houses that have watched every hurricane go by."""
    line = LineString(VILLAGE)
    shore.path("dirt", 3.2, list(line.coords))
    shore.island.block(line.buffer(3))
    settle(shore.island, "church", 2716, -1196, 60, "Church of the Sponge Divers", 30)
    for n, s in enumerate(np.arange(18, line.length - 10, 14.5)):
        p, q = line.interpolate(s), line.interpolate(s + 1)
        along = math.degrees(math.atan2(q.x - p.x, q.y - p.y))
        for side in (1, -1):
            if shore.dice.random() < .9:
                _, right = axes(along)
                spot = np.array([p.x, p.y]) + right * side * 9.5
                settle(shore.island, "island_cottage" if (n + side) % 3 else "island_house", *spot, along - 90 * side, "", 6)
                shore.person("stand", "local", *(np.array([p.x, p.y]) + right * side * 2.6), shore.island.ground(p.x, p.y) + .1, shore.dice.randrange(360))
    lane(shore, dock(shore, (2660, -1170), 300, 2, ("boat", "sailboat"), .6), line)
    shore.areas.append(dict(name="Cayo Viejo", around=[sol_land.LAND["viejo"]]))


def lane(shore, foot, goal, kind="dirt"):
    """The way up from a dock to the nearest point of whatever it serves."""
    near = goal.interpolate(goal.project(Point(foot))) if goal.geom_type == "LineString" else nearest_points(goal, Point(foot))[0]
    shore.path(kind, 2.4, [foot, near.coords[0]])
    shore.island.block(LineString([foot, near]).buffer(1.6))


def pig_cay(shore):
    """Pigs on the sand and pigs in the water, waiting for the tour boats."""
    settle(shore.island, "pig_shelter", -2360, 850, 20, "Pig shelter", 20)
    dry = [p for p in ((-2330, 878), (-2392, 872), (-2268, 898), (-2440, 872)) if shore.island.ground(*p) > .3]
    for n, (x, y) in enumerate(dry):
        shore.animals("pig", PIG, x, y, shore.island.ground(x, y), 9 - n * 2, 6.0)
    sx, sy = -2320.0, 912.0
    while shore.island.ground(sx, sy) > -.4:
        sy += 2
    shore.animals("pig", PIG, sx, sy + 3, -.42, 8, 7.0, 11, .6, "circle")
    for _ in range(9):
        px, py = sx + shore.dice.uniform(-16, 16), sy - shore.dice.uniform(-3, 7)
        shore.person("stand", "beach", px, py, max(shore.island.ground(px, py), -1.1), shore.dice.randrange(360), "sandbar")
    for dx in (-26, 24):
        shore.afloat("boat", sx + dx, sy + 30, 200)
    shore.areas.append(dict(name="Pig Cay", around=[sol_land.LAND["pigs"]]))


def smugglers(shore):
    """Cayo Contrabando: a dirt strip, two sheds, a plane that is leaving tonight and one that never made it."""
    a, c = STRIP
    shore.strip = LineString([a, c]).buffer(7.5, cap_style=2)
    shore.island.block(LineString([a, c]).buffer(11))
    way = (c - a) / np.hypot(*(c - a))
    turn = math.degrees(math.atan2(way[0], way[1]))
    _, right = axes(turn)
    for along, off, kind in ((60, 24, "shed"), (74, 23, "shed"), (44, 28, "work")):
        settle(shore.island, kind, *(a + way * along + right * off), turn - 90, "", 14)
    for k in range(14):
        p = a + way * (84 + k * 1.3) + right * (16 + k % 3 * 1.1)
        shore.prop("crates" if k % 3 else "pallets", *p, k * 25)
    spot = a + way * 26 + right * 2
    shore.island.shapes.append(Point(*spot).buffer(6))
    shore.island.items.append(dict(type="light_plane", model="duster", pos=[round(float(spot[0]), 2), round(float(spot[1]), 2), round(shore.island.ground(*spot) + .1, 2)], heading=round(turn, 1), size=[11, 8, 3], district=""))
    for k in range(5):
        p = a + way * (30 + k * 9) + right * 9
        shore.person("stand", "gangster" if k % 2 else "worker", *p, shore.island.ground(*p) + .1, shore.dice.randrange(360), "always")
    lane(shore, dock(shore, (2868, 180), 270, 2, ("gofast",), .7), shore.strip)
    sunk(shore, "sunk_plane", (2920.0, 720.0), -3.2, 40, "The late delivery")
    shore.areas.append(dict(name="Cayo Contrabando", around=[sol_land.LAND["contrabando"]]))


def sunk(shore, kind, spot, depth, heading, name, reach=260.0):
    """Puts a wreck on the nearest bottom of about the right depth."""
    x0, y0 = spot
    best = min(sol_sites.spots_near(x0, y0, reach), key=lambda p: abs(shore.island.ground(*p) - depth) * 40 + math.hypot(p[0] - x0, p[1] - y0) * .12)
    bed = shore.island.ground(*best)
    shore.afloat(kind, *best, heading, round(bed, 2) if kind != "concrete_wreck" else 0.0, name)
    shore.wild += reef_life(*best, bed)
    return best


def reef_life(x, y, bed):
    """Fish round a wreck."""
    out = []
    for kind, model, count, radius, speed in (("yellowtail", "crf_snapper_yellowtail_m_00", 34, 9, 1.4), ("grunt", "crf_grunt_bluestriped_m_00", 26, 5, .9), ("damselfish", "crf_damselfish_yellowtail_m_00", 20, 4, .7), ("shark", "crf_shark_blacktip_m_00", 2, 24, 2.0)):
        out.append(dict(kind=kind, model=model, at=[round(float(x), 1), round(float(y), 1), round(float(min(bed + 1.6, -.7)), 1)], count=count, spread=2.4, radius=radius, speed=speed, mode="circle", flat=False))
    return out


# ---- what nature put there ----

def lantern(shore):
    """The cave: a hollow rock on the sand with fish inside, boats waiting outside, and the sun coming through the roof."""
    x, y = CAVE
    shore.afloat("grotto", x, y, 0, 0.0, "La Linterna")
    shore.wild += [dict(one, radius=round(one["radius"] * .7, 1)) for one in reef_life(x, y, -3.4)[:3]]
    for dx, dy, turn in ((42, 8, 250), (-38, 26, 120), (8, -46, 20)):
        shore.afloat("boat", x + dx, y + dy, turn)
    for k in range(5):
        shore.person("stand", "beach", x + shore.dice.uniform(-6, 6), y + shore.dice.uniform(-5, 5), -1.15, shore.dice.randrange(360), "sandbar")


def cliffs(shore):
    """Rock faces along the shore of Isla Rosa, wherever the land stands high over the water."""
    zones = [Polygon(outline).buffer(26) for outline, _ in sol_land.CLIFFS] + [Point(sol_land.SWELL[0]).buffer(105)]
    for land in getattr(shore.island.land, "geoms", [shore.island.land]):
        if any(z.intersects(land.exterior) for z in zones):
            face_the_sea(shore, land.exterior, zones)


def face_the_sea(shore, ring, zones):
    for s in np.arange(6.0, ring.length, 12.5):
        p, a, c = ring.interpolate(s), ring.interpolate(s - 7), ring.interpolate(s + 7)
        along = np.array([c.x - a.x, c.y - a.y]) / (math.hypot(c.x - a.x, c.y - a.y) or 1)
        out = np.array([along[1], -along[0]])
        if shore.island.land.contains(Point(p.x + out[0] * 6, p.y + out[1] * 6)):
            out = -out
        top = shore.island.ground(p.x - out[0] * 9, p.y - out[1] * 9)
        if top > 4.5 and any(z.contains(p) for z in zones):
            wall(shore, p, out, top)


def wall(shore, p, out, top):
    """One stretch of cliff, sunk so that its top meets the ground behind it."""
    from populate import rectangle
    x, y, turn = p.x + out[0] * .6, p.y + out[1] * .6, math.degrees(math.atan2(out[0], out[1])) % 360
    model = shore.island.pick("sea_cliff", x, y)
    shore.island.put("sea_cliff", x, y, turn, model, rectangle(x, y, turn, 15, 7), round(min(top - 11.0, 0.0), 2))


def salt_cay(shore):
    """La Salina: a cay that is mostly lake. Flocks in the shallows, a walk out to look at them, a dock for the boats that
    bring people, and salt in heaps from the years when somebody still raked it."""
    ring = Polygon(LAKE)
    middle = np.array(ring.centroid.coords[0])
    for k in range(13):
        a = k * math.tau / 13
        edge = middle + np.array([math.cos(a) * 1.28, math.sin(a)]) * (62 + k % 3 * 13)
        if shore.island.ground(*edge) < .25:
            shore.animals("flamingo", "crb_flamingo_american_m_00", *edge, max(shore.island.ground(*edge), -.3), 14 + k % 4 * 5, 11.0)
    shed = next(i for i in shore.island.items if i.get("name") == "Flamingo lookout")
    start = np.array([1690.0, -978.0])
    way = (middle - start) / np.hypot(*(middle - start))
    shore.path("boardwalk", 2.0, [start - way * 6, start + way * 62])
    foot = dock(shore, (1562, -954), 272, 3, ("boat",), .4)
    shore.path("dirt", 2.2, [foot, (1610.0, -972.0), (1654.0, -986.0), tuple(start - way * 6)])
    shore.island.block(LineString([foot, (1610.0, -972.0), (1654.0, -986.0), tuple(start)]).buffer(2.4))
    for k, (x, y) in enumerate(((1704, -1076), (1718, -1088), (1696, -1062), (1732, -1098), (1686, -1048))):
        settle(shore.island, "salt_heap", x, y, k * 40, "", 8)
    settle(shore.island, "shed", 1668, -1072, 40, "Salt rakers' shed", 14)
    for _ in range(16):
        x, y = shed["pos"][0] + shore.dice.uniform(-9, 9), shed["pos"][1] + shore.dice.uniform(-9, 9)
        shore.person("stand", "tourist", x, y, shore.island.ground(x, y) + .06, 95 + shore.dice.uniform(-40, 40), "day")
    shore.areas.append(dict(name="La Salina", around=[sol_land.LAND["salina"]]))


def run(island, shore):
    village(shore)
    pig_cay(shore)
    sol_fort.run(shore)
    smugglers(shore)
    lantern(shore)
    cliffs(shore)
    salt_cay(shore)
    sunk(shore, "concrete_wreck", (2110.0, -620.0), -5.0, 62, "The Sapphire Hope")
    sunk(shore, "stone_road", (-2520.0, 640.0), -4.6, 24, "The Stone Road")

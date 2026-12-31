"""Paving round the landmarks of Islas del Sol: the square and its walks, church path, hotel terraces, the fry's
alley, the Malecón along the harbor and its quay wall, with palms in rows, benches and lamps.

Distances are metres from the middle of a building, across it and toward its front.
"""
import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from sol_land import port, wharf

CELL = {"tile": 2.0, "path": 2.0, "dirt": 3.0, "lawn": 4.0}
LIFT = {"tile": .10, "path": .085, "dirt": .08, "lawn": .07}
# open ground kept in front of a building: extra width either side, depth
FORECOURTS = {"El Colonial": (4, 22), "Casino Monte Sol": (0, 46), "Palacio del Sol": (6, 60), "Fuerte San Telmo": (10, 48), "Water tower": (16, 30), "Templo del Agua": (0, 26), "Candy Light": (14, 36), "Palm Grove Golf Club": (4, 26),
              "Mercado de Paja": (2, 16), "Cruise hall": (4, 22), "Conch hill": (8, 16), "Marina del Sol": (0, 8), "Cayo Secreto": (4, 34)}
# paved rectangles: whose, kind, x0, y0, x1, y1, measured from its front wall
TERRACES = [("Parliament", "tile", -15, 0, 15, 5), ("The Senate", "tile", -15, 0, 15, 4), ("The Law Courts", "tile", -15, 0, 15, 4), ("Catedral de los Náufragos", "path", -9, 0, 9, 7), ("Government House", "path", -20, 0, 20, 5),
            ("Mercado de Paja", "tile", -29, -30, 29, 5), ("El Colonial", "tile", -46, 0, 46, 9), ("Casino Monte Sol", "tile", -36, 0, 36, 20), ("Palacio del Sol", "tile", -58, 0, 58, 26), ("Cruise hall", "tile", -38, -28, 38, 14),
            ("Templo del Agua", "path", -26, -50, 26, 7), ("Water tower", "path", -9, -14, 9, 8), ("Palm Grove Golf Club", "path", -22, 0, 22, 6), ("Fuerte San Telmo", "path", -9, 0, 9, 10), ("Marina del Sol", "tile", -14, 0, 14, 12), ("El Nudo", "tile", -14, 0, 14, 12)]
# walks straight out from a front door to the street: whose, kind, width, longest
WALKS = [("Catedral de los Náufragos", "path", 5, 70), ("Government House", "path", 6, 70), ("Casino Monte Sol", "tile", 14, 80), ("Palacio del Sol", "tile", 16, 110), ("Water tower", "path", 4, 70), ("Palm Grove Golf Club", "path", 5, 60),
         ("Candy Light", "path", 3.2, 60)]
AVENUES = [("Government House", 10, 36), ("Palacio del Sol", 22, 74), ("Casino Monte Sol", 16, 44)]          # royal palms in two rows: how far apart, how far out
# open paving, in metres: kind, width, line. The square on the Malecón, the fry's alley, and the freight yards with their ways in
YARDS = [("tile", 82.0, [port(514, 17), port(514, 69)]), ("tile", 11.0, [(-1697.0, -1607.0), (-1553.0, -1607.0)]), ("path", 4.0, [(-1553.0, -1607.0), (-1531.0, -1607.0)]), ("path", 4.0, [(-1697.0, -1607.0), (-1720.0, -1607.0)]),
         ("path", 58.0, [(1462.0, -2512.0), (1722.0, -2550.0)]), ("path", 9.0, [(1590.0, -2540.0), (1590.0, -2622.0)]), ("path", 9.0, [(1532.0, -2520.0), (1540.0, -2424.0)]), ("path", 30.0, [(1022.0, -2516.0), (1078.0, -2508.0)]), ("path", 46.0, [(1180.0, -2500.0), (1352.0, -2534.0)]), ("path", 9.0, [(1240.0, -2510.0), (1232.0, -2596.0)]),
         ("path", 112.0, [wharf(0, 57), wharf(566, 57)]), ("path", 44.0, [(-252.0, 2837.0), (-252.0, 2895.0)]), ("path", 34.0, [(-292.0, 2752.0), (-176.0, 2738.0)])]          # Isla Rosa: the cargo quay, the plaza and the landing
# promenades and park walks, with benches and lamps: kind, width, line
LINES = [("tile", 17.5, [port(-29, 9.2), port(1300, 9.2)]),          # the Malecón
         ("path", 3.6, [(-1290.0, -1746.0), (-1296.0, -1830.0), (-1284.0, -1930.0), (-1259.0, -1992.0)]), ("path", 3.6, [(-1410.0, -1884.0), (-1340.0, -1896.0), (-1284.0, -1930.0), (-1210.0, -1950.0), (-1146.0, -1940.0)]),          # through the park, past the fort
         ("path", 3.6, [(-1271.0, -1962.0), (-1300.0, -1990.0), (-1306.0, -2050.0), (-1300.0, -2130.0), (-1262.0, -2230.0), (-1236.0, -2330.0), (-1230.0, -2426.0)]), ("path", 3.6, [(-1262.0, -2230.0), (-1190.0, -2210.0), (-1102.0, -2224.0)]),
         ("path", 3.0, [(-150.0, 2706.0), (-98.0, 2664.0), (-4.0, 2633.0), (88.0, 2648.0)])]          # the top of the mole
# promenades that follow the shore, wherever it really runs: kind, width, from about here to about here, how far back from the water
ALONG = [("tile", 9.6, (300, -1444), (300, -1730), 4.0), ("path", 8.0, (-340, 2796), (-176, 2703), 3.7), ("path", 8.0, (-140, 2718), (116, 2826), 3.7)]
# walls that hold the land up at the water: height of the top, and the line, or the two ends of a stretch of shore. Land is on the left going along it
QUAYS = [(2.55, [port(1318, -1.6), port(-46, -1.6)]), (2.55, [wharf(-4, -1.6), wharf(569, -1.6)]), (2.5, [(357.5, -1019), (350, -925), (610, -892), (620, -976)])]
STANDS_ON_IT = {"libertador", "drop_off", "lagoon_pool", "quay_crane", "container_rows", "gun_truck", "fire_drum", "stall"}          # paving runs on underneath these
COPING = 4.0          # wider where the shore runs askew to the ground's own grid, whose steps would show in front of a narrow one
SHORE_QUAYS = [(2.45, (300, -1734), (300, -1440)), (2.25, (-140, 2718), (116, 2826)), (2.25, (-344, 2800), (-172, 2703)), (2.55, (1000, -2446), (1046, -2580))]


class Paving:
    def __init__(self, island, shore):
        self.island, self.shore, self.laid = island, shore, {"tile": [], "path": []}
        self.named = {i["name"]: i for i in island.items if i.get("name")}

    def at(self, name, x, y):
        """A spot measured from the middle of a building's front."""
        item = self.named[name]
        a, y = math.radians(item["heading"]), y + item["size"][1] / 2
        return item["pos"][0] + math.cos(a) * x + math.sin(a) * y, item["pos"][1] - math.sin(a) * x + math.cos(a) * y

    def rect(self, name, x0, y0, x1, y1):
        return Polygon([self.at(name, *p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])

    def walk(self, kind, wide, line):
        self.laid[kind].append(LineString(line).buffer(wide / 2, cap_style=2, join_style=1))

    def light(self, x, y, heading):
        self.shore.points.append(["street_light", "prop_am_streetlight_01a", round(float(x), 1), round(float(y), 1), round(self.island.ground(x, y), 2), round(heading) % 360])


def forecourts(island):
    """Keeps lots and trees off the ground in front of the landmarks, so that they can be seen."""
    p = Paving(island, None)
    for name, (extra, deep) in FORECOURTS.items():
        if name in p.named:
            half = p.named[name]["size"][0] / 2 + extra
            island.block(p.rect(name, -half, 0, half, deep))


def to_the_street(p, name, longest):
    """How far a walk from a front door runs before it meets a road, or None if it never does."""
    line = LineString([p.at(name, 0, 0), p.at(name, 0, longest)])
    hit = line.intersection(p.island.roads)
    return None if hit.is_empty else Point(line.coords[0]).distance(hit)


def along_shore(island, a, c, back):
    """The shoreline between two spots, moved inland."""
    ring = min((g.exterior for g in getattr(island.land, "geoms", [island.land])), key=lambda r: r.distance(Point(a)) + r.distance(Point(c)))
    s, e = ring.project(Point(a)), ring.project(Point(c))
    way = (e - s + ring.length / 2) % ring.length - ring.length / 2
    line = [ring.interpolate((s + way * t) % ring.length) for t in np.linspace(0, 1, max(2, round(abs(way) / 6)))]
    line = np.array([(p.x, p.y) for p in line])
    line[1:-1] = (line[:-2] + line[1:-1] * 2 + line[2:]) / 4
    along = np.gradient(line, axis=0)
    side = np.stack([-along[:, 1], along[:, 0]], 1) / np.maximum(np.hypot(*along.T), 1e-6)[:, None]
    middle = line[len(line) // 2] + side[len(line) // 2] * 4
    return line + side * back * (1 if island.land.contains(Point(middle)) else -1)


def fronts(p):
    for name, kind, x0, y0, x1, y1 in TERRACES:
        p.laid[kind].append(p.rect(name, x0, y0, x1, y1))
    for name, kind, wide, longest in WALKS:
        far = to_the_street(p, name, longest)
        if far:
            p.walk(kind, wide, [p.at(name, 0, 0), p.at(name, 0, far + 1)])
    for name, apart, out in AVENUES:
        for y in np.arange(8, min(out, (to_the_street(p, name, 140) or out) - 4), 8.5):
            for s in (1, -1):
                p.shore.plant("royal_palm", *p.at(name, s * apart, y))


def square(p):
    """Walks from each building to a round of tiles about the Liberator, benches facing him, and people."""
    x, y, _ = p.named["The Liberator"]["pos"]
    p.laid["tile"].append(Point(x, y).buffer(11.5))
    for name in ("Parliament", "The Senate", "The Law Courts", "Bandstand"):
        p.walk("tile", 4.2, [(x, y), p.at(name, 0, 1)])
    a = math.radians(p.named["Parliament"]["heading"])
    ahead, right = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
    for s in (1, -1):
        p.walk("tile", 3.4, [(x, y), tuple(np.array([x, y]) + ahead * 46 + right * s * 31)])
    for k in range(8):
        t = math.radians(k * 45 + 22 + math.degrees(a))
        spot = (x + math.sin(t) * 10.4, y + math.cos(t) * 10.4)
        p.shore.prop("bench", *spot, k * 45 + 22 + math.degrees(a) + 180)
        if k % 2:
            p.light(x + math.sin(t + .3) * 11.8, y + math.cos(t + .3) * 11.8, math.degrees(t) + 180)
    crowd(p, (x, y), 34, 4.5, 24)


def crowd(p, middle, count, near, far):
    dice = p.shore.dice
    for _ in range(count):
        a, r = dice.uniform(0, math.tau), dice.uniform(near, far)
        x, y = middle[0] + math.sin(a) * r, middle[1] + math.cos(a) * r
        if p.island.clear(Point(x, y).buffer(.6)):
            p.shore.person("stand", dice.choice(("tourist", "tourist", "local", "local", "worker")), x, y, p.island.ground(x, y) + .1, dice.randrange(360), "day", dice.choice((0, 0, 0, 5)))


def lines(p):
    """The Malecón, the alley of the fry and the other waterfronts, with a bench or a lamp every few steps."""
    for kind, wide, line in YARDS:
        p.walk(kind, wide, line)
    for kind, wide, line in [*LINES, *[(kind, wide, along_shore(p.island, a, c, back)) for kind, wide, a, c, back in ALONG]]:
        p.walk(kind, wide, line)
        whole = LineString(line)
        for n, s in enumerate(np.arange(9, whole.length - 4, 14.0)):
            a, c = whole.interpolate(s), whole.interpolate(s + 1)
            along = math.degrees(math.atan2(c.x - a.x, c.y - a.y))
            t = math.radians(along + 90)
            side = wide / 2 - (.5 if wide < 12 else 14.5)
            x, y = a.x + math.sin(t) * side, a.y + math.cos(t) * side
            if n % 2:
                p.light(x, y, along - 90)
            else:
                p.shore.prop("bench", x, y, along - 90)


def quay_wall(top, line, coping, foot=-11.0):
    """A concrete edge: a coping to sit on, and a wall down into the water in front of it."""
    whole = LineString(line)
    count = max(1, round(whole.length / 9))
    edge = np.array([whole.interpolate(k / count, normalized=True).coords[0] for k in range(count + 1)])
    back = edge + inward(edge) * coping
    for a, c, e, d in zip(edge, edge[1:], back[1:], back):
        yield [[*a, top], [*c, top], [*e, top], [*d, top]]
        yield [[*a, foot], [*c, foot], [*c, top], [*a, top]]
        yield [[*e, top - 1.0], [*d, top - 1.0], [*d, top], [*e, top]]


def inward(edge):
    """Which way is inland at each point of a quay, halfway between the stretches either side of it, so that the stones meet round a bend."""
    ways = np.diff(edge, axis=0)
    ways /= np.hypot(*ways.T)[:, None]
    both = np.vstack([ways[:1], ways]) + np.vstack([ways, ways[-1:]])
    both /= np.hypot(*both.T)[:, None]
    bend = np.maximum((both * np.vstack([ways[:1], ways])).sum(1), .6)
    return np.stack([-both[:, 1], both[:, 0]], 1) / bend[:, None]


def walls(island):
    """Every quay wall as its height, its line and how wide the top is."""
    return [*[(top, np.array(line), 2.6) for top, line in QUAYS], *[(top, along_shore(island, a, c, 1.0 - COPING), COPING) for top, a, c in SHORE_QUAYS]]


def quays(held):
    return [[[round(float(v), 2) for v in p] for p in face] for top, line, coping in held for face in quay_wall(top, line, coping)]


def pieces(island, shape, kind, held=()):
    """Cuts a shape into squares that follow the ground, for the engine and for Blender. Behind a quay wall the
    ground dips toward the water, so the paving there is held level with the top of the wall."""
    out, cell = [], CELL[kind]
    level = [(top - .15, LineString(line).buffer(9)) for top, line, _ in held]
    for part in getattr(shape, "geoms", [shape]):
        x0, y0, x1, y1 = part.bounds
        for x in np.arange(math.floor(x0 / cell) * cell, x1, cell):
            for y in np.arange(math.floor(y0 / cell) * cell, y1, cell):
                bit = part.intersection(box(x, y, x + cell, y + cell))
                out += [face(island, g, LIFT[kind], level) for g in getattr(bit, "geoms", [bit]) if g.geom_type == "Polygon" and g.area > .05]
    return out


def surface(island, x, y):
    """The ground as the engine draws it, which only uses every second height, or the real one where that is higher."""
    coarse, (w, h) = island.height[::2, ::2], island.size
    c, r = (x / w + .5) * (coarse.shape[1] - 1), (.5 - y / h) * (coarse.shape[0] - 1)
    i, j = min(int(c), coarse.shape[1] - 2), min(int(r), coarse.shape[0] - 2)
    u, v = c - i, r - j
    drawn = (coarse[j, i] * (1 - u) + coarse[j, i + 1] * u) * (1 - v) + (coarse[j + 1, i] * (1 - u) + coarse[j + 1, i + 1] * u) * v
    return max(float(drawn), island.ground(x, y))


def face(island, shape, lift, level=()):
    least = max((top for top, near in level if near.intersects(shape)), default=-9.0)
    return [[round(float(x), 2), round(float(y), 2), round(max(surface(island, x, y) + lift, least), 2)] for x, y in list(orient(shape, 1).exterior.coords)[:-1]]


def lay(island, shore):
    """Everything paved, as ground for the placements file. Later planting keeps off it."""
    p = Paving(island, shore)
    fronts(p)
    square(p)
    lines(p)
    solid = unary_union([s for i, s in zip(island.items, island.shapes) if i["type"] not in STANDS_ON_IT])
    tile = unary_union(p.laid["tile"]).difference(island.roads).difference(solid)
    plain = unary_union(p.laid["path"]).difference(island.roads).difference(solid).difference(tile)
    shore.paved = unary_union([tile, plain])
    island.block(shore.paved)
    held = walls(island)
    return [["tile", pieces(island, tile, "tile", held)], ["path", pieces(island, plain, "path", held)], ["quay", quays(held)], ["dirt", pieces(island, shore.strip, "dirt")]]

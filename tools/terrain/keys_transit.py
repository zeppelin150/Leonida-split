"""Bus lines: which streets each follows, and where the stops are."""
import networkx as nx
import numpy as np
from shapely.geometry import LineString

# name, colour, streets it prefers, and the corners it turns at: two street names, or a building type.
# Where two streets meet more than once, a third value picks the meeting, counted from the west.
LINES = [
    ("1 Calle Hueso Loop", "#d5403f", ("Calle Hueso", "South St", "Off-White St", "Front St"),
     [("Front St", "Calle Hueso"), ("Calle Hueso", "South St"), ("South St", "Off-White St"), ("Off-White St", "Front St"), ("Front St", "Calle Hueso")]),
    ("2 Rosenfelt Line", "#1f7a8c", ("Dewey Ave", "North Rosenfelt Blvd", "Overseas Highway", "Livestock Rd"),
     [("Front St", "Calle Hueso"), ("Calle Hueso", "Dewey Ave"), ("Dewey Ave", "North Rosenfelt Blvd"), ("Overseas Highway", "Livestock Rd"), "bus_depot"]),
    ("3 Airport Line", "#e09f1f", ("South St", "South Rosenfelt Blvd", "Terminal Dr"),
     [("Calle Hueso", "South St"), ("South St", "South Rosenfelt Blvd"), ("Terminal Dr", "South Rosenfelt Blvd", 0), ("Terminal Dr", "South Rosenfelt Blvd", -1),
      ("South Rosenfelt Blvd", "North Rosenfelt Blvd")]),
]
STOP_EVERY = 260.0
ALWAYS = {"Terminal Dr"}        # worth a detour, with stops closer together


def tips(road):
    return [tuple(round(v) for v in p[:2]) for p in (road["pts"][0], road["pts"][-1])]


def network(island, liked):
    """Junctions and the best road between each pair. Liked streets count as shorter."""
    graph = nx.Graph()
    for road in island.plan["roads"]:
        a, b = tips(road)
        ease = .05 if road["name"] in ALWAYS & set(liked) else .3 if road["name"] in liked else 1.0
        cost = LineString([p[:2] for p in road["pts"]]).length * ease
        if a != b and (not graph.has_edge(a, b) or graph[a][b]["cost"] > cost):
            graph.add_edge(a, b, cost=cost, road=road)
    return graph


def nearest(graph, island, kind):
    x, y = next(i["pos"][:2] for i in island.items if i["type"] == kind)
    return min(graph.nodes, key=lambda n: np.hypot(n[0] - x, n[1] - y))


def corner(graph, island, where):
    """The junction a line turns at."""
    if isinstance(where, str):
        return nearest(graph, island, where)
    first, second = ({t for road in island.plan["roads"] if road["name"] == name for t in tips(road)} for name in where[:2])
    both = sorted(first & second)
    if not both:
        raise ValueError(f"{where[0]} and {where[1]} never meet")
    return both[where[2] if len(where) > 2 else 0]


def route(graph, corners):
    """The roads between corners, in order, each with its points the way the bus drives them."""
    out = []
    for a, b in zip(corners, corners[1:]):
        path = nx.shortest_path(graph, a, b, weight="cost")
        for p, q in zip(path, path[1:]):
            pts = graph[p][q]["road"]["pts"]
            out.append((graph[p][q]["road"], pts if tuple(round(v) for v in pts[0][:2]) == p else pts[::-1]))
    return out


def stop_at(road, pts, s):
    line = LineString(pts)
    a, b, p = line.interpolate(s - 2), line.interpolate(s + 2), line.interpolate(s)
    along = np.array([b.x - a.x, b.y - a.y]) / (np.hypot(b.x - a.x, b.y - a.y) or 1)
    return dict(at=(p.x, p.y), along=along, right=np.array([along[1], -along[0]]), road=road, z=p.z)


def places(road, length):
    """Distances along a road where a stop could go."""
    if length <= 45 or road["walk"] == 0 or any(road["deck"]):
        return ()
    return np.arange(length / 2 if length < 170 else 40, length - 20, 65)


def stops_on(legs, taken, reach=70.0):
    """Stops on the right-hand sidewalk, clear of corners and of other lines' stops."""
    gone, last, found = 0.0, -STOP_EVERY * .8, []
    for road, pts in legs:
        length = LineString([p[:2] for p in pts]).length
        for s in places(road, length):
            here = stop_at(road, pts, float(s))
            clear = min((np.hypot(here["at"][0] - x, here["at"][1] - y) for x, y in taken), default=1e9) > reach
            if clear and gone + s - last > STOP_EVERY * (.6 if road["name"] in ALWAYS else 1):
                taken.append(here["at"])
                found.append(here)
                last = gone + s
        gone += length
    return found


def lines(island):
    taken, out = [], []
    for name, colour, liked, turns in LINES:
        graph = network(island, liked)
        legs = route(graph, [corner(graph, island, t) for t in turns])
        out.append(dict(name=name, colour=colour, legs=legs, stops=stops_on(legs, taken)))
    return out


def build(lot, clutter, bus_lines):
    """Shelters at the stops, a bus at some of them, and the record of each line."""
    record = []
    for line in bus_lines:
        kept = []
        for n, stop in enumerate(line["stops"]):
            road, right, along = stop["road"], stop["right"], stop["along"]
            x, y = np.array(stop["at"]) + right * (road["width"] / 2 + road["walk"] - 1.0)
            if clutter.put("bus_stop", x, y, float(np.degrees(np.arctan2(-right[0], -right[1]))), stop["z"] + .04):
                kept.append([round(float(x), 1), round(float(y), 1)])
                bus = np.array(stop["at"]) + right * (road["width"] / 2 - 1.5) + along * 5
                if n % 3 == 1:
                    lot.park("bus", *bus, float(np.degrees(np.arctan2(*along))), stop["z"] + .07, on_road=True)
        pts = [[round(p[0]), round(p[1])] for _, leg in line["legs"] for p in leg[::3]]
        record.append(dict(name=line["name"], colour=line["colour"], pts=pts, stops=kept))
    return record

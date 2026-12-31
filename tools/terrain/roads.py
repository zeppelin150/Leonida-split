"""Main roads + districts -> a connected street network.

Everything is in local metres (x east, y north, origin at the map centre).
"""
import math

import networkx as nx
import numpy as np
from shapely import STRtree
from shapely.geometry import LineString, MultiLineString, Point
from shapely.ops import substring, unary_union

CLASSES = {  # carriageway width m, lanes, speed m/s, sidewalk m, rank
    "highway": (19.0, 4, 27, 0.0, 5), "boulevard": (17.0, 4, 18, 4.0, 4), "avenue": (12.0, 2, 14, 3.0, 3),
    "street": (9.0, 2, 11, 2.5, 2), "narrow": (7.0, 2, 8, 1.8, 2),
    "lane": (6.5, 2, 9, 0.0, 1)}
MERGE_M = 17.0      # intersections closer than this become one
RING_M = 27.0       # roundabout radius


def smooth(points, step=7.0):
    """Centripetal-style Catmull-Rom curve through the points, resampled evenly."""
    p = np.asarray(points, float)
    if len(p) == 2:
        return LineString(p)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(q[:-3], q[1:-2], q[2:-1], q[3:]):
        t = np.linspace(0, 1, 16, endpoint=False)[:, None]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    line = LineString(np.vstack(out + [p[-1:]]))
    n = max(2, round(line.length / step))
    return LineString([line.interpolate(i / n, normalized=True) for i in range(n + 1)])


def snap_ends(roads, reach=60.0):
    """Pulls each road end onto the nearest earlier or later road, a touch past it."""
    out = list(roads)
    for i, (name, kind, line) in enumerate(out):
        others = unary_union([r[2] for j, r in enumerate(out) if j != i])
        pts = list(line.coords)
        for end in (0, -1):
            tip = Point(pts[end])
            if tip.distance(others) < reach:
                pts[end] = reach_past(pts[1 if end == 0 else -2], nearest(others, tip))
        out[i] = (name, kind, LineString(pts))
    return out


def reach_past(before, near, extra=1.5):
    """The joining point, pushed slightly through the other road so the two really cross."""
    gap = math.dist(before, (near.x, near.y)) or 1.0
    grow = 1 + extra / gap
    return before[0] + (near.x - before[0]) * grow, before[1] + (near.y - before[1]) * grow


def nearest(others, tip):
    best = min(getattr(others, "geoms", [others]), key=lambda g: g.distance(tip))
    return best.interpolate(best.project(tip))


def bend(points, amount, seed):
    """Gentle waves so suburban streets don't run dead straight."""
    a, b = seed * 1.7, seed * 0.9
    x, y = points[:, 0], points[:, 1]
    return points + amount * np.stack([np.sin(y / 118 + a) + 0.5 * np.sin(x / 71 + b),
                                       np.sin(x / 131 + b) + 0.5 * np.sin(y / 83 + a)], -1)


def street_grid(area, grid, seed):
    angle, width, depth, wave = grid
    centre = np.array(area.centroid.coords[0])
    reach = math.hypot(*(np.array(area.bounds[2:]) - area.bounds[:2])) / 2 + depth
    rot = np.array([[math.cos(math.radians(angle)), math.sin(math.radians(angle))],
                    [-math.sin(math.radians(angle)), math.cos(math.radians(angle))]])
    run = np.arange(-reach, reach, 7.0)
    lines = []
    for gap, across in ((width, False), (depth, True)):
        for offset in np.arange(-reach + gap / 2, reach, gap):
            flat = np.stack([run, np.full_like(run, offset)] if across else [np.full_like(run, offset), run], -1)
            piece = LineString(bend(flat @ rot + centre, wave, seed)).intersection(area)
            lines += [g for g in getattr(piece, "geoms", [piece]) if g.geom_type == "LineString" and g.length > 20]
    return lines


def local_streets(districts, main, land, blocked):
    inside = land.buffer(-13).difference(blocked)
    corridor = unary_union([line for _, _, line in main]).buffer(27)
    out = []
    for i, d in enumerate(districts):
        if not d["grid"]:
            continue
        for line in street_grid(d["shape"].intersection(inside), d["grid"], i):
            if line.intersection(corridor).length < 0.55 * line.length:
                out.append((d["name"] + " street", d.get("streets", "street"), line))
    return out


def next_road(tip, before, others, reach):
    """Where a street would meet the next road if it carried straight on, or None."""
    gap = math.dist(tip, before) or 1.0
    ray = LineString([tip, (tip[0] + (tip[0] - before[0]) / gap * reach, tip[1] + (tip[1] - before[1]) / gap * reach)])
    hit = ray.intersection(others)
    ahead = [g.distance(Point(tip)) for g in getattr(hit, "geoms", [hit]) if not g.is_empty]
    ahead = [d for d in ahead if d > 2]
    return ray.interpolate(min(ahead) + 1.5) if ahead else None


def extend(line, others, land, reach=78.0):
    """Runs a street on to the next road when one lies straight ahead on dry land."""
    pts = list(line.coords)
    for end, inner in ((0, 1), (-1, -2)):
        (x, y), (u, v) = pts[end], pts[inner]
        tail = substring(line, 0, 45) if end == 0 else substring(line, line.length - 45, line.length)
        reached = None if tail.distance(others) < 2.5 else next_road((x, y), (u, v), others, reach)
        if reached and land.contains(LineString([(x, y), reached])):
            pts.insert(0 if end == 0 else len(pts), (reached.x, reached.y))
    return LineString(pts)


def join_streets(main, streets, land):
    for _ in range(2):
        lines = [line for _, _, line in main + streets]
        skip = len(main)
        streets = [(n, k, extend(line, unary_union(lines[:skip + i] + lines[skip + i + 1:]), land))
                   for i, (n, k, line) in enumerate(streets)]
    return streets


def add_roundabouts(roads, centres):
    for centre in centres:
        disc = Point(centre).buffer(RING_M, 24)
        cut = []
        for name, kind, line in roads:
            rest = line.difference(disc)
            cut += [(name, kind, g) for g in getattr(rest, "geoms", [rest]) if g.length > 1]
        roads = cut + [("Roundabout", "avenue", LineString(disc.exterior.coords))]
    return roads


def key(p):
    return (round(p[0], 1), round(p[1], 1))


def to_graph(roads):
    pieces = unary_union(MultiLineString([line for _, _, line in roads]))
    tree = STRtree([line for _, _, line in roads])
    graph = nx.MultiGraph()
    for piece in getattr(pieces, "geoms", [pieces]):
        mid = piece.interpolate(0.5, normalized=True)
        hits = [roads[i] for i in tree.query(mid.buffer(0.3)) if roads[i][2].distance(mid) < 0.3]
        name, kind, _ = max(hits, key=lambda r: CLASSES[r[1]][4])
        a, b = key(piece.coords[0]), key(piece.coords[-1])
        graph.add_edge(a, b, pts=[a, *piece.coords[1:-1], b], name=name, kind=kind)
    return graph


def length(data):
    return LineString(data["pts"]).length


def rank(graph, node):
    return max((CLASSES[d["kind"]][4] for _, _, d in graph.edges(node, data=True)), default=0)


def merge_close(graph):
    """Collapses very short links so near-miss crossings become one intersection."""
    while True:
        short = [(length(d), a, b) for a, b, d in graph.edges(data=True) if a != b and length(d) < MERGE_M
                 and d["name"] != "Roundabout"]
        if not short:
            return graph
        _, a, b = min(short)
        keep, gone = (a, b) if (rank(graph, a), graph.degree(a)) >= (rank(graph, b), graph.degree(b)) else (b, a)
        move_node(graph, gone, keep)


def move_node(graph, gone, keep):
    for a, b, data in list(graph.edges(gone, data=True)):
        other = b if a == gone else a
        pts = data["pts"] if key(data["pts"][0]) == gone else data["pts"][::-1]
        if other in (gone, keep) and length(data) < MERGE_M * 2:
            continue
        pts = [keep] + [p for p in pts[1:-1] if math.dist(p, keep) > 9] + [pts[-1]]
        graph.add_edge(keep, other, **{**data, "pts": pts})
    graph.remove_node(gone)


def prune(graph, stub=72.0):
    """Drops short dead ends and streets squeezed against a bigger road."""
    edges = list(graph.edges(keys=True, data=True))
    big = unary_union([LineString(d["pts"]) for _, _, _, d in edges if CLASSES[d["kind"]][4] >= 3])
    graph.remove_edges_from([(a, b, k) for a, b, k, d in edges if squeezed(d, big.buffer(30))])
    ends = stubs(graph, stub)
    while ends:
        graph.remove_edges_from(ends)
        ends = stubs(graph, stub)
    graph.remove_nodes_from(list(nx.isolates(graph)))
    return graph


def squeezed(data, zone):
    line = LineString(data["pts"])
    return data["name"].endswith(" street") and line.length > 34 and line.intersection(zone).length > 0.75 * line.length


def stubs(graph, stub):
    return [(a, b, k) for a, b, k, d in graph.edges(keys=True, data=True)
            if min(graph.degree(a), graph.degree(b)) == 1 and is_stub(d, stub)]


def is_stub(data, stub):
    return length(data) < (stub if data["name"].endswith(" street") else 4.0)


def reach(graph, part):
    """Metres of road in a part of the network."""
    return sum(length(d) for _, _, d in graph.subgraph(part).edges(data=True))


def connected(graph, enough=2500.0):
    """The network without its loose ends: the largest part, and any other that is an island's own."""
    parts = sorted(nx.connected_components(graph), key=len, reverse=True)
    kept = [p for n, p in enumerate(parts) if n == 0 or reach(graph, p) > enough]
    dropped = [sorted({d["name"] for _, _, d in graph.subgraph(p).edges(data=True)}) for p in parts if p not in kept]
    return graph.subgraph(set().union(*kept)).copy(), dropped


def network(cfg, land, blocked):
    main = snap_ends([(n, k, smooth(p)) for n, k, p in cfg["roads"]])
    streets = local_streets(cfg["districts"], main, land, blocked)
    streets = join_streets(main, streets, land.buffer(-9))
    streets += [(name, kind, LineString(points)) for name, kind, points in cfg.get("streets", ())]          # already joined up, see street_cells.py
    graph = to_graph(add_roundabouts(main + streets, cfg["roundabouts"]))
    graph = prune(merge_close(prune(graph)))
    return connected(graph)

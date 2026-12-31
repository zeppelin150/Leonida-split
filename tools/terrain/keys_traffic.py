"""Lanes for moving traffic: every road split by direction, joined by turns at the junctions.

A lane is a line of points with a speed and the lanes it can lead to. Turns are short lanes of
their own that also name their junction, so only one stream uses a junction at a time. The game
wants the same thing: nodes, links, lane counts and speeds.
"""
import math

import networkx as nx
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import substring

import keys_vehicles as cars

QUIET = {"Station Rd", "Merryweather Rd", "Perimeter Rd", "Barracks Rd", "Cutter Pier", "Breakwater", "Mile End Pier", "Navy Rd", "Hangar Rd", "Fort Rd", "Manatee Key Rd", "Sailor Key Rd", "Pelican Key Rd"}
SHUT = []          # outlines no traffic gets into, in metres
MIX = [("sedan", 6), ("compact", 5), ("suv", 5), ("pickup", 4), ("van", 2), ("truck", 2), ("open_jeep", 2), ("golf_cart", 1), ("scooter", 2), ("police_car", 1)]


def parked_side(road):
    """Which side keys_parking puts kerb cars on, for streets that only use one."""
    if cars.KERB.get(road["kind"]) == 1 and road["name"] not in cars.NO_KERB:
        return 1 if int(road["pts"][0][0]) % 2 else -1
    return 0


def offsets(road):
    """Distance right of the centre for each lane in the direction of travel."""
    wide = road["width"]
    if road["name"] in cars.KERB_ROADS:
        return [wide / 8 + .4]
    if road["lanes"] == 4:
        return [wide / 8, wide * 3 / 8]
    return [wide / 4 if road["kind"] != "avenue" or road["name"] in cars.NO_KERB else wide * .16]


def shifted(line, off):
    out = []
    for s in np.linspace(0, line.length, max(2, round(line.length / 6))):
        a, b, p = line.interpolate(max(s - 1, 0)), line.interpolate(min(s + 1, line.length)), line.interpolate(s)
        gap = math.hypot(b.x - a.x, b.y - a.y) or 1
        out.append([round(p.x + (b.y - a.y) / gap * off, 2), round(p.y - (b.x - a.x) / gap * off, 2), round(p.z + .07, 2)])
    return out


def tips(road):
    return [tuple(round(v) for v in p[:2]) for p in (road["pts"][0], road["pts"][-1])]


def main_part(roads, both):
    """Junctions a car can reach and leave again."""
    graph = nx.DiGraph()
    for road in roads:
        a, b = tips(road)
        graph.add_edges_from([(a, b), (b, a)] if id(road) in both else [(a, b)])
    return max(nx.strongly_connected_components(graph), key=len)


def both_ways(roads):
    """Narrow streets that must keep traffic both ways, or cars would drive in and never get out."""
    both, trapped = set(), {id(r) for r in roads if r["kind"] != "narrow"}
    while trapped:
        both |= trapped
        main = main_part(roads, both)
        trapped = {id(r) for r in roads if id(r) not in both and not set(tips(r)) <= main}
    return both


class Net:
    def __init__(self, roads):
        self.lanes, self.into, self.out_of = [], {}, {}
        self.wide, self.both = {}, both_ways(roads)
        for road in roads:
            for tip in tips(road):
                self.wide[tip] = max(self.wide.get(tip, 0), road["width"])

    def add(self, pts, speed, road=None, node=None):
        self.lanes.append(dict(pts=pts, speed=round(speed, 1), next=[], node=node, road=road))
        return len(self.lanes) - 1

    def road(self, road):
        """Lanes both ways, cut back from the junctions. Narrow streets with parked cars go one way."""
        start, end = tips(road)
        line = LineString(road["pts"])
        cut0, cut1 = self.wide[start] / 2 + 3, self.wide[end] / 2 + 3
        if line.length < cut0 + cut1 + 4:
            return
        body = substring(line, cut0, line.length - cut1)
        side = parked_side(road)
        one_way = road["kind"] == "narrow" and id(road) not in self.both
        ways = [(body, start, end, 1), (LineString(list(body.coords)[::-1]), end, start, -1)]
        for way, a, b, sign in ways[:1] if one_way else ways:
            for off in [-side * 1.1] if one_way else [o - side * sign * .55 * (side != 0) for o in offsets(road)]:
                lane = self.add(shifted(way, off), road["speed"] * .72, road)
                self.out_of.setdefault(a, []).append(lane)
                self.into.setdefault(b, []).append(lane)

    def turns(self):
        """Curved links from every lane that arrives at a junction to every one that leaves it."""
        for node, arriving in self.into.items():
            leaving = self.out_of.get(node, [])
            for a in arriving:
                ahead = [b for b in leaving if self.lanes[b]["road"] is not self.lanes[a]["road"]] or leaving
                for b in ahead:
                    link = self.add(curve(self.lanes[a]["pts"], self.lanes[b]["pts"]), 5.5, node=f"{node[0]},{node[1]}")
                    self.lanes[a]["next"].append(link)
                    self.lanes[link]["next"].append(b)


def curve(before, after, steps=7):
    """A smooth path from the end of one lane to the start of the next."""
    p0, p3 = np.array(before[-1]), np.array(after[0])
    d0, d3 = p0 - np.array(before[-2]), np.array(after[1]) - p3
    reach = np.linalg.norm(p3 - p0) * .42
    p1, p2 = p0 + d0 / (np.linalg.norm(d0) or 1) * reach, p3 - d3 / (np.linalg.norm(d3) or 1) * reach
    out = []
    for t in np.linspace(0, 1, steps):
        p = p0 * (1 - t) ** 3 + 3 * p1 * t * (1 - t) ** 2 + 3 * p2 * t * t * (1 - t) + p3 * t ** 3
        out.append([round(float(v), 2) for v in p])
    return out


def lanes_by_road(net):
    out = {}
    for i, lane in enumerate(net.lanes):
        if lane["road"] is not None:
            out.setdefault(id(lane["road"]), []).append(i)
    return out


def bus_routes(net, bus_lines):
    """Each line as the lanes it drives, out and back, with where it pauses."""
    by_road, out = lanes_by_road(net), []
    for line in bus_lines:
        trip = [*line["legs"], *[(road, pts[::-1]) for road, pts in line["legs"][::-1]]]
        found = [facing(net, by_road.get(id(road), []), pts) for road, pts in trip]
        out.append(dict(name=line["name"], lanes=joined(net, [i for i in found if i is not None]), stops=[[round(float(v), 1) for v in stop["at"]] for stop in line["stops"]]))
    return out


def facing(net, lanes, pts):
    """The kerb-side lane of a road that runs the same way as pts."""
    way = np.array(pts[-1][:2]) - np.array(pts[0][:2])
    same = [i for i in lanes if (np.array(net.lanes[i]["pts"][-1][:2]) - np.array(net.lanes[i]["pts"][0][:2])) @ way > 0]
    return same[-1] if same else None


def joined(net, lanes):
    """Adds the turn between each pair of lanes, drawing one where the network has none."""
    out = []
    for a, b in zip(lanes, lanes[1:] + lanes[:1]):
        out.append(a)
        if a != b:
            link = next((i for i in net.lanes[a]["next"] if b in net.lanes[i]["next"]), None)
            if link is None:
                link = net.add(curve(net.lanes[a]["pts"], net.lanes[b]["pts"]), 5.0)
                net.lanes[link]["next"] = [b]
            out.append(link)
    return out


def turns_by_junction(net):
    nodes = {}
    for i, lane in enumerate(net.lanes):
        if lane["node"]:
            nodes.setdefault(lane["node"], []).append((i, LineString([p[:2] for p in lane["pts"]])))
    return nodes.values()


def conflicts(net, room=2.3):
    """For each turn, the other turns at its junction that cross or join it."""
    source = {link: i for i, lane in enumerate(net.lanes) if lane["road"] is not None for link in lane["next"]}
    out = {}
    for links in turns_by_junction(net):
        for i, a in links:
            out[i] = [j for j, b in links if source.get(i) != source.get(j) and a.distance(b) < room]
    return out


def cars_for(net, dice, count):
    """Where each car starts: more on the busy roads."""
    main = [i for i, lane in enumerate(net.lanes) if lane["road"] is not None and lane["next"]]
    weight = [LineString(net.lanes[i]["pts"]).length * (.6 if net.lanes[i]["road"]["kind"] == "narrow" else 2.4) for i in main]
    kinds = dice.choices([k for k, _ in MIX], [n for _, n in MIX], k=count)
    return [[kind, dice.randrange(9), lane, round(dice.random(), 3)] for kind, lane in zip(kinds, dice.choices(main, weight, k=count))]


def open_to_cars(road):
    middle = LineString([p[:2] for p in road["pts"]]).interpolate(.5, normalized=True)
    return road["name"] not in QUIET and not any(Polygon(ring).contains(middle) for ring in SHUT)


def run(island, dice, bus_lines, count=460):
    roads = [r for r in island.plan["roads"] if open_to_cars(r)]
    net = Net(roads)
    for road in roads:
        net.road(road)
    net.turns()
    routes, against = bus_routes(net, bus_lines), conflicts(net)
    lanes = [dict(pts=lane["pts"], speed=lane["speed"], next=lane["next"], against=against.get(i, [])) for i, lane in enumerate(net.lanes)]
    return dict(lanes=lanes, fleet=cars_for(net, dice, count), buses=routes)

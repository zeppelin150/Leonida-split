"""Looks over the finished Islas del Sol for the things that make a town look wrong: streets that go nowhere,
parking lots without a way in, docks that don't reach the shore, boats on the sand, terraces over the water,
houses with their backs to the street, and anything standing inside something else.

Each check gives back a list of what it found and where. All of them should be empty.
"""
import math

import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely.strtree import STRtree

import rosa_places
import sol_paving
from sol_shore import DRAWS

FACING = {"island_house", "island_cottage", "island_villa", "island_shop", "island_row", "flats", "hotel", "bank_block", "bank_tower", "food", "bar", "general", "shop_row", "work", "warehouse", "church", "gas", "supermarket", "hospital", "fire", "police", "midrise", "midrise_long", "midrise_tall", "midrise_low", "fishmonger", "factory", "big_warehouse", "clinic", "school"}
SHARE = {"dock", "seaplane", "sea_cliff", "rock_window", "tide_pools", "light_plane", "business_jet", "commuter", "airliner", "air_bridge", "drop_off", "terminal", "concourse", "helipad", "private_heli", "fountain", *rosa_places.TOUCHING}          # made to touch each other


def shapes(island):
    """Every object with the ground it covers. Worked out afresh, because planes have left the list since it was placed."""
    from populate import rectangle
    return [(i, rectangle(*i["pos"][:2], i["heading"], *i["size"][:2])) for i in island.items]


def where(x, y):
    return round(float(x)), round(float(y))


def ahead(item, reach):
    """A spot so far in front of the middle of a thing's front wall."""
    a, out = math.radians(item["heading"]), item["size"][1] / 2 + reach
    return item["pos"][0] + math.sin(a) * out, item["pos"][1] + math.cos(a) * out


def dead_ends(island):
    """Street ends that no other street comes to."""
    lines = [LineString([p[:2] for p in r["pts"]]) for r in island.plan["roads"]]
    ends = {tuple(round(v) for v in line.coords[k]) for line in lines for k in (0, -1)}
    return [spot for spot in ends if len(STRtree(lines).query(Point(spot), "dwithin", 3.0)) < 2]


def shut_lots(island):
    """Parking lots whose way in stops short of a road."""
    out = []
    for lot in island.lots:
        a = math.radians(lot["heading"])
        reach = lot["d"] / 2 + lot.get("gate", 3.0) + .8
        if not island.roads.buffer(.5).contains(Point(lot["x"] + math.sin(a) * reach, lot["y"] + math.cos(a) * reach)):
            out.append(where(lot["x"], lot["y"]))
    return out


def loose_docks(island, stand):
    """Runs of dock that never touch land."""
    docks = unary_union([s.buffer(2) for i, s in stand if i["type"] in ("dock", "cruise_pier")])
    return [where(*g.centroid.coords[0]) for g in getattr(docks, "geoms", [docks]) if not g.intersects(island.land)]


def aground(island, stand):
    """Boats lying where there isn't water enough for them."""
    out = []
    for item, shape in stand:
        need = DRAWS.get(item["type"])
        if need and max(island.ground(*p) for p in list(shape.exterior.coords)[:4]) > -need * .85:
            out.append((item["type"], *where(*item["pos"][:2])))
    return out


def over_water(island, ground, held):
    """Paving with no land under it. Along the quays it may reach past the edge of the ground, as far as the wall."""
    dry = prep(unary_union([island.land.buffer(1.8), *[LineString(line).buffer(6) for _, line, _ in held]]))
    spots = [np.mean([p[:2] for p in face], axis=0) for kind, faces in ground if kind in ("tile", "path", "lawn") for face in faces]
    return [where(*p) for p in spots if not dry.contains(Point(p))]


def turned_away(island, paths, open_ground):
    """Buildings whose front door looks at neither a street nor a path."""
    ways = unary_union([island.roads, open_ground, *[LineString([q[:2] for q in p["pts"]]).buffer(p["width"]) for p in paths if len(p["pts"]) > 1], *[Point(lot["x"], lot["y"]).buffer(lot["w"] / 2) for lot in island.lots]])
    return [(i["type"], *where(*i["pos"][:2])) for i in island.items if i["type"] in FACING and not ways.intersects(LineString([ahead(i, 0), ahead(i, 22)]))]


def inside_each_other(stand):
    pairs = [(i, s) for i, s in stand if i["type"] not in SHARE]
    tree = STRtree([s for _, s in pairs])
    return [(a["type"], pairs[m][0]["type"], *where(*a["pos"][:2])) for n, (a, s) in enumerate(pairs) for m in tree.query(s) if m > n and s.intersection(pairs[m][1]).area > .3]


def backward_quays(island, held):
    """Quay walls drawn with the sea on their left, whose top would hang out over the water."""
    out = []
    for _, line, _ in held:
        a, c = np.array(line[len(line) // 2 - 1], float), np.array(line[len(line) // 2], float)
        way = (c - a) / math.hypot(*(c - a))
        if not island.land.contains(Point((a + c) / 2 + np.array([-way[1], way[0]]) * 8)):
            out.append(where(*a))
    return out


def on_the_road(island, stand):
    """Bridges don't count: they pass over boats and docks."""
    roads = unary_union([LineString([p[:2] for p in r["pts"]]).buffer(r["width"] / 2) for r in island.plan["roads"] if not any(r["deck"])])
    return [(i["type"], *where(*i["pos"][:2])) for i, s in stand if s.intersects(roads) and i["type"] not in rosa_places.IN_THE_STREET]


def run(island, ground, paths, open_ground):
    """Every check, by name, with what it found."""
    stand, held = shapes(island), sol_paving.walls(island)
    found = dict(dead_ends=dead_ends(island), lots_without_a_way_in=shut_lots(island), docks_off_the_shore=loose_docks(island, stand), boats_aground=aground(island, stand), paving_over_water=over_water(island, ground, held),
                 facing_away=turned_away(island, paths, open_ground), inside_each_other=inside_each_other(stand), on_the_road=on_the_road(island, stand), backward_quays=backward_quays(island, held))
    return {name: (len(rows), rows[:8]) if rows else 0 for name, rows in found.items()}

"""Puts life into Islas del Sol: vehicles, street furniture, planting, people, traffic and animals.

The same steps as keys_parking.run, without Cayo Hueso's bases, grove and promenade.
"""
import math
import random

import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from shapely.prepared import prep

import keys_clutter
import keys_green
import keys_lots
import keys_parking
import keys_paths
import keys_people
import keys_traffic
import keys_transit
import keys_wildlife
import rosa_blocks
import rosa_people
import sol_airport
import sol_land
import sol_rules

CARS = 430
REEFS = [(2330, -930), (1300, -980), (-900, -640), (900, -520), (2900, 1500), (2300, 2350), (-500, 3380), (-1900, 2820), (1150, 2880), (-2700, -2200), (2600, -500), (-2250, 640)]          # reef heads worth a dive, metres
MANGROVES = [((-1140, -2560), 210), ((-640, -2520), 190)]          # where the creeks are: middle, how far the trees go


def paths(lot, shore):
    """Front walks, shortcuts and boardwalks, after the ones the shore already laid."""
    for path in shore.paths:
        lot.walks.add(LineString([p[:2] for p in path["pts"]]).buffer(path["width"] / 2, cap_style=2))
    lot.walks.add(shore.paved)
    c = keys_paths.Paths(lot)
    keys_paths.front_walks(c)
    keys_paths.boardwalks(c, lot.roads)
    keys_paths.shortcuts(c, lot.roads, [])
    return c.out


def small_things(lot, shore, roads):
    clutter = keys_clutter.Clutter(lot)
    clutter.out += shore.props
    for spot in lot.island.lots:
        keys_lots.fill(lot, spot)
    sol_airport.crew(lot)
    for x, y, heading in shore.carts:
        lot.park("golf_cart", x, y, heading)
    for name, fraction in sol_rules.keys_vehicles.ROADWORKS:
        keys_clutter.repairs(clutter, name, fraction)
    keys_clutter.boxes(roads)
    routes = keys_transit.lines(lot.island)
    stops = keys_transit.build(lot, clutter, routes)
    keys_clutter.patios(clutter)
    keys_parking.at_buildings(lot, lot.island.items)
    for road in roads:
        keys_parking.kerb(lot, road)
    keys_clutter.scatter(clutter)
    sol_airport.fence(clutter)
    return clutter, routes, stops


def people(lot, clutter, points, walks, shore):
    c = keys_people.Crowd(lot)
    c.people += shore.people
    keys_people.using_props(c, clutter.out)
    keys_people.beachgoers(c, points)
    keys_people.on_the_sand(c)
    keys_people.at_work(c)
    keys_people.anglers(c)
    keys_people.on_duty(c)
    keys_people.on_sidewalks(c)
    keys_people.on_paths(c, walks)
    first = len(c.lines)
    walkers = curfew(c) + [[line + first, *rest] for line, *rest in shore.walkers]
    return dict(hours={**keys_people.HOURS, **rosa_people.HOURS}, people=c.people, walk_lines=c.lines + shore.lines, walkers=walkers)


def curfew(crowd):
    """On Isla Rosa nobody walks about at night who can help it: each of its walkers keeps to part of the day."""
    ours = [rosa_blocks.REACH.contains(Point(line[0][:2])) for line in crowd.lines]
    return [[*w[:-1], crowd.dice.choice(("water", "market", "day", "day", "evening"))] if ours[w[0]] else w for w in crowd.walkers]


def animals(island, lot, shore):
    ark = keys_wildlife.Ark(island)
    keys_wildlife.sea_life(ark, [i["pos"][:2] for i in island.items if i["type"] in ("concrete_wreck", "stone_road", "sunk_plane")])
    keys_wildlife.land_life(ark, lot)
    dice = ark.dice
    for kind, (model, flocks, count, spread, radius, speed, height) in keys_wildlife.AIR.items():
        for _ in range(flocks):
            ark.group(kind, model, dice.uniform(-3000, 3000), dice.uniform(-3300, 3300), dice.uniform(*height), dice.randint(*count), spread, dice.uniform(*radius), speed, "fly")
    for kind, model, groups, radius, speed in (("jet_ski", "seashark", 9, (35, 70), 12), ("boat", "bombora", 8, (70, 140), 8)):
        for _ in range(groups):
            r = dice.uniform(*radius)
            spot = ark.water(-14, -2.6, r)
            if spot:
                ark.group(kind, model, *spot[:2], 0, 2 if kind == "jet_ski" else 1, 9, r, speed, "circle", True)
                ark.out[-1]["when"] = "beach"
    return ark.out + shore.wild


def cays(island, shore):
    """Palms, sea grape and scrub on every islet, thicker in the middle."""
    dice = shore.dice
    for land in (g for g in getattr(island.land, "geoms", [island.land]) if g.area < 160000):
        x0, y0, x1, y1 = land.bounds
        for _ in range(int((x1 - x0) * (y1 - y0) / 62)):
            p = Point(dice.uniform(x0, x1), dice.uniform(y0, y1))
            deep = land.exterior.distance(p) if land.contains(p) else 0
            if deep > 3 and free(island, p):
                shore.plant(dice.choice(("palm", "seagrape", "seagrape", "bush") if deep < 14 else ("palm", "shade", "bush", "bush", "seagrape", "agave")), p.x, p.y)


def free(island, p):
    return island.clear(p.buffer(1.6)) and not island.busy.intersects(p.buffer(1.0))


def clumps(island, shore):
    """What grows by itself on the big islands: sea grape and palms in clumps behind the beaches, mangroves round the
    creeks, and patches of trees on the open ground, with clear grass in between."""
    sand = unary_union([LineString(line).buffer(wide - 8) for line, wide, _ in sol_land.SANDS])
    open_ground = prep(unary_union([island.districts[n] for n in sol_rules.WOODS]).difference(sand))
    for land in (g for g in getattr(island.land, "geoms", [island.land]) if g.area >= 160000):
        along_the_shore(island, shore, land, prep(sand))
        on_open_ground(island, shore, land, open_ground)
    for middle, reach in MANGROVES:
        creek(island, shore, middle, reach)


def along_the_shore(island, shore, land, sandy):
    """Behind the sand where there is any, not on it."""
    dice = shore.dice
    for s in range(0, int(land.exterior.length), 17):
        a, b = land.exterior.interpolate(s), land.exterior.interpolate(s + 2)
        if dice.random() < (.16 if rosa_blocks.REACH.contains(a) else .62):          # most of Isla Rosa's went for firewood
            turn = np.array([b.y - a.y, a.x - b.x]) / (math.hypot(b.x - a.x, b.y - a.y) or 1)
            turn = turn if land.contains(Point(a.x + turn[0] * 9, a.y + turn[1] * 9)) else -turn
            back = 44 if sandy.contains(Point(a.x, a.y)) else 14
            clump(island, shore, np.array([a.x, a.y]) + turn * (back + dice.uniform(6, 26)), dice.randint(2, 6), 4.0, ("seagrape", "palm", "seagrape", "bush", "palm"))


def on_open_ground(island, shore, land, open_ground):
    dice, (x0, y0, x1, y1) = shore.dice, land.bounds
    for _ in range(int((x1 - x0) * (y1 - y0) / 1500)):
        p = Point(dice.uniform(x0, x1), dice.uniform(y0, y1))
        if open_ground.contains(p):
            clump(island, shore, (p.x, p.y), dice.randint(5, 15), dice.uniform(7, 15), dice.choice((("shade", "bush", "palm", "bush"), ("palm", "palm", "bush", "agave"), ("shade", "shade", "bush", "seagrape"))))


def creek(island, shore, middle, reach):
    """Mangroves standing in the shallows and on the mud beside them."""
    dice = shore.dice
    for _ in range(int(reach * 3.2)):
        a, r = dice.uniform(0, math.tau), reach * math.sqrt(dice.random())
        p = Point(middle[0] + math.cos(a) * r, middle[1] + math.sin(a) * r)
        if -.7 < island.ground(p.x, p.y) < .9 and island.clear(p.buffer(1.4)) and not island.roads.intersects(p.buffer(2)):
            shore.plant("mangrove", p.x, p.y)


def clump(island, shore, middle, count, spread, kinds):
    for _ in range(count):
        p = Point(shore.dice.gauss(middle[0], spread), shore.dice.gauss(middle[1], spread))
        if island.land.contains(p.buffer(2)) and free(island, p):
            shore.plant(shore.dice.choice(kinds), p.x, p.y)


def run(island, roads, shore, points):
    keys_parking.lot_planting(island, points)
    lot = keys_parking.set_up(island, roads, [], points)
    walks = paths(lot, shore)
    clutter, routes, stops = small_things(lot, shore, roads)
    keys_green.run(lot, points)
    life = dict(flights=sol_airport.flights(island), boats=shore.rounds, routines=[], **people(lot, clutter, points, walks, shore), wildlife=animals(island, lot, shore), **keys_traffic.run(island, random.Random("sol traffic"), routes, CARS))
    points += keys_wildlife.seabed(island, [i["pos"][:2] for i in island.items if i["type"] in ("concrete_wreck", "stone_road", "sunk_plane")] + REEFS)
    return dict(life=life, vehicles=lot.vehicles, props=clutter.out, wires=clutter.wires, paths=[*shore.paths, *walks], bus_lines=stops)


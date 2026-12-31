"""Fences, gates, checkpoints and roadblocks round the bases and the airport, and the helicopters."""
import numpy as np
from shapely.geometry import LineString, Point

from layout_cayo_third import at

TYPES = {
    "checkpoint": ((13, 7, 4), "base", ["nb_tpk_04_securitygate"]),
    "valkyrie": ((15, 17, 4.8), "plane", ["valkyrie"]),
    "attack_heli": ((11, 11, 3.6), "plane", ["buzzard"]),
    "rescue_heli": ((13, 14, 4), "plane", ["maverick"]),
}
FLIGHT = {"valkyrie", "attack_heli", "rescue_heli"}
HELIS = [("valkyrie", *at(p)[0], 246) for p in ((918, 189), (939, 180), (960, 170))] + [("attack_heli", *at((981, 161))[0], 246), ("rescue_heli", *at((252, 663))[0], 300)]
# road, how far from its first point (layout units give the spot), and which way the checkpoint faces
GATES = [("Merryweather Rd", (930, 236), True), ("Cutter Pier", (266, 703), True), ("Station Rd", (206, 580), True), ("Merryweather Rd", (930.5, 424), False)]        # the last is on the town side of the bridge, with no room for a chicane
# concrete barriers staggered across the road before each gate: distances along the road and side
CHICANE = [(-12, 1), (-19, -1), (-26, 1)]
COAST_GUARD = [[(171, 616), (171, 574), (233, 574), (240, 606), (258, 628), (270, 640), (272, 668), (271, 694)], [(270, 712), (270, 742), (236, 742), (208, 738)]]
AIRPORT_FRONT = [[(1064, 815.3), (1086, 815.3)], [(1094, 815.3), (1171, 815.3)], [(1219, 815.3), (1286, 815.3)], [(1292, 815.6), (1350, 814)]]
SLIDING = [((1090, 815.3), 180), ((1289, 815.4), 180)]


def shore_line(island, name, inset=5.0):
    """A closed run just inside the coast of one key."""
    zone = island.districts[name].buffer(20)
    pieces = [g for g in getattr(island.land.buffer(-inset), "geoms", [island.land.buffer(-inset)]) if g.intersects(zone)]
    return max(pieces, key=lambda g: g.area).exterior


def panels(line, step=4.0):
    for s in np.arange(step / 2, line.length, step):
        a, b, p = line.interpolate(s - 1.5), line.interpolate(s + 1.5), line.interpolate(s)
        yield p.x, p.y, float(np.degrees(np.arctan2(b.x - a.x, b.y - a.y))) + 90


def runs(island):
    """Every stretch of fence, as lines in metres."""
    quay = LineString(island.metres(at((1032, 110), (1128, 110)))).buffer(14)
    key = shore_line(island, "Merryweather Key").difference(quay)
    yield from getattr(key, "geoms", [key])
    for part in [*COAST_GUARD, *AIRPORT_FRONT]:
        yield LineString(island.metres(at(*part)))


def helicopters(island):
    from populate import rectangle
    for kind, px, py, heading in HELIS:
        x, y = island.metres([(px, py)])[0]
        island.put(kind, x, y, heading, island.pick(kind, x, y), rectangle(x, y, heading, *TYPES[kind][0][:2]))


def checkpoints(island):
    """A booth and barrier arms over each base road, before anything else is built there."""
    from populate import rectangle
    out = []
    for road, spot, staggered in GATES:
        x, y = island.metres(at(spot))[0]
        lines = [LineString([p[:2] for p in r["pts"]]) for r in island.plan["roads"] if r["name"] == road]
        line = min(lines, key=lambda g: g.distance(LineString([(x, y), (x + .1, y)])))
        s = line.project(LineString([(x, y), (x + .1, y)]).centroid)
        a, b, p = line.interpolate(s - 2), line.interpolate(s + 2), line.interpolate(s)
        heading = float(np.degrees(np.arctan2(b.x - a.x, b.y - a.y)))
        if island.ground(*line.coords[0]) > island.ground(*line.coords[-1]):
            heading += 180
        shape = rectangle(p.x, p.y, heading, *island.real("checkpoint")[:2])
        island.put("checkpoint", p.x, p.y, heading % 360, island.pick("checkpoint", p.x, p.y), shape)
        out.append((p.x, p.y, heading, staggered))
    return out


def work_yard(clutter):
    """What a busy coast guard dock has lying about."""
    island, dice = clutter.lot.island, clutter.dice
    for spot, kinds in (((197, 640), ("buoys", "crates", "pallets", "buoys", "outboards")), ((197, 662), ("crates", "pallets", "tyres", "buoys", "boxes")), ((262, 684), ("cone", "crates", "outboards"))):
        x, y = island.metres(at(spot))[0]
        for n in range(16):
            clutter.put(dice.choice(kinds), x + n % 4 * 2.4 - 4, y + n // 4 * 2.6 - 4, dice.choice((0, 90, 10)))


def chicane(clutter, x, y, heading):
    a = np.radians(heading)
    along, side = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
    for s, k in CHICANE:
        for sign in (1, -1):
            spot = np.array([x, y]) - along * s * sign + side * k * 1.9
            clutter.put("concrete_barrier", *spot, heading, clutter.lot.island.ground(*spot) + .12, True)


def secure(clutter, gates):
    """Fences and roadblocks."""
    work_yard(clutter)
    island = clutter.lot.island
    for line in runs(island):
        for x, y, heading in panels(line):
            if not island.roads.intersects(Point(x, y).buffer(1.2)):
                clutter.put("fence_panel", x, y, heading)
    for spot, heading in SLIDING:
        clutter.put("sliding_gate", *island.metres(at(spot))[0], heading)
    for x, y, heading, staggered in gates:
        if staggered:
            chicane(clutter, x, y, heading)

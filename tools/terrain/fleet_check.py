"""Follows every boat with a timetable along its whole way, turning as it turns in the engine, and looks for a hull
over dry land, over a quay, or through a dock, a moored boat or another boat lying in its berth.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree

STEP, TURN = 2.5, 1.3          # metres between looks, and how fast a bow comes round (fleet.gd)
MINUTE = 60.0
HARD = {"dock", "finger", "jetty", "coastguard_jetty", "floating", "cruise_pier", "mile_pier", "manor_pier", "boat", "gofast", "sailboat", "yacht", "mega_yacht", "shrimp_boat", "patrol_boat", "cutter", "seaplane", "launch_house", "bungalow", "wreck_boat",
        "reef_light", "rock_armour", "boom", "palafito", "palafito_row", "pearl_house", "pearl_raft", "ship_hulk", "lobster_boat"}
SPARE = .94          # hulls are rounder than the boxes they are measured by
TOUCH = 1.5          # square metres of overlap that nobody would see


def boxes(at, turn, size):
    """The water a hull covers at each of many places."""
    wide, long = size[0] / 2 * SPARE, size[1] / 2 * SPARE
    front, side = np.stack([np.sin(turn), np.cos(turn)], 1), np.stack([np.cos(turn), -np.sin(turn)], 1)
    return shapely.polygons(np.stack([at + side * u * wide + front * v * long for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1))


def course(leg):
    """Where a boat is every few metres along a leg, and which way it points."""
    way = LineString([p[:2] for p in leg["pts"]])
    s = np.arange(0, way.length + STEP, STEP)
    at, behind, ahead = (shapely.get_coordinates(shapely.line_interpolate_point(way, np.clip(s + d, 0, way.length))) for d in (0, -5, 5))
    turn = np.unwrap(np.arctan2(*(ahead - behind).T))
    ease = 1 - math.exp(-TURN * STEP / max(leg["speed"], .5))
    for n in range(1, len(turn)):
        turn[n] = turn[n - 1] + (turn[n] - turn[n - 1]) * ease
    if "hold" in leg:
        turn = np.full(len(s), math.radians(leg["hold"]))
    return s, at, turn + (math.pi if leg["astern"] else 0)


def kind_of(boat):
    return boat["title"].split("/")[1]


def rests(boats, size_of):
    """Everywhere a boat lies still for more than a few minutes: whose, the water it covers, from when, and for how long."""
    out = []
    for n, boat in enumerate(boats):
        legs = boat["legs"]
        for leg, following in zip(legs, [*legs[1:], None if boat["passing"] else dict(legs[0], at=legs[0]["at"] + boat["cycle"])]):
            begin = leg["at"] + LineString([p[:2] for p in leg["pts"]]).length / leg["speed"] / MINUTE
            if following and leg["rest"] is not None and following["at"] - begin > .2:
                out.append((n, boxes(np.array([leg["pts"][-1][:2]], float), np.radians([leg["rest"]]), size_of(kind_of(boat)))[0], begin, following["at"] - begin))
    return out


def still_there(begin, long, hour, cycles):
    """Whether one boat can come by while another lies there. Rounds of different lengths drift against each other by
    whatever divides them both, so sooner or later every such hour comes up."""
    return (hour - begin) % math.gcd(*cycles) < long


class Lookout:
    """Everything a hull could run into, and the worst that each boat does to each kind of thing."""

    def __init__(self, boats, items, land, size_of, quays):
        from populate import rectangle
        self.boats, self.land, self.size_of, self.found = boats, land, size_of, {}
        self.solid = [(i["type"], rectangle(*i["pos"][:2], i["heading"], *i["size"][:2])) for i in items if i["type"] in HARD] + [("quay", q) for q in quays]
        self.resting = rests(boats, size_of)
        self.things, self.still = STRtree([s for _, s in self.solid]), STRtree([r[1] for r in self.resting])
        shapely.prepare(land)

    def note(self, n, what, at, hull, shape):
        area = hull.intersection(shape).area
        if area > max(TOUCH, self.found.get((n, what), (0, 0, 0))[2]):
            self.found[(n, what)] = (round(float(at[0])), round(float(at[1])), round(float(area), 1))

    def along(self, n, leg):
        """Follows one boat down one leg of its round."""
        s, at, turn = course(leg)
        hulls = boxes(at, turn, self.size_of(kind_of(self.boats[n])))
        for k in np.nonzero(shapely.intersects(hulls, self.land))[0]:
            self.note(n, "land", at[k], hulls[k], self.land)
        for k, m in self.things.query(hulls, "intersects").T:
            self.note(n, self.solid[m][0], at[k], hulls[k], self.solid[m][1])
        for k, m in self.still.query(hulls, "intersects").T:
            self.pass_by(n, leg["at"] + s[k] / leg["speed"] / MINUTE, at[k], hulls[k], *self.resting[m])

    def pass_by(self, n, hour, at, hull, whose, shape, begin, long):
        other = self.boats[whose]
        if whose != n and still_there(begin, long, hour, (self.boats[n]["cycle"], other["cycle"])):
            self.note(n, "resting " + (other["name"] or kind_of(other)), at, hull, shape)


def run(boats, items, land, size_of, quays=()):
    """Every boat that touches something: what it is, what it hit, where, and by how many square metres. quays are the tops of walls."""
    look = Lookout(boats, items, land, size_of, quays)
    for n, boat in enumerate(boats):
        for leg in boat["legs"]:
            if LineString([p[:2] for p in leg["pts"]]).length > 1:
                look.along(n, leg)
    return [(boats[n]["name"] or kind_of(boats[n]), what, *spot) for (n, what), spot in look.found.items()]


def tops(walls):
    """The top of each quay wall, from sol_paving.walls()."""
    return [unary_union([LineString(line).buffer(wide, single_sided=True)]) for _, line, wide in walls]

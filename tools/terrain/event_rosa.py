"""Staging for the fight that can be watched on Isla Rosa: Merryweather and Jason take one block off the gang.

The block is the one the gang keeps for itself, with the gun truck in the yard. Four men climb the stair of the midrise at
its west end while five go down the alley from one piece of cover to the next. Where they climb, where they get
down and who they meet are all read off the finished town, so the fight moves if the houses do.
The engine plays it (tools/engine/godot/ev_block.gd). Metres from the middle of the map; headings clockwise from north.
"""
import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon

import keys_transit
import rosa_blocks
import rosa_people
from event_ground import Ground, bearing, turned
from kit_rosa_flats import DEEP, SHAFT, STOREY

YARD = (-46, 2986)          # a spot in the gang's own yard
SOLID = {"yard_wall": .3, "cistern": 1.2, "shed": 2.5, "rubble": 1.7, "cook_shed": 1.7, "burnt_car": .9}          # what stops a bullet, and how thick it is
MEN, ROOF = 5, 4          # how many go down the alley, and how many over the roof
HIT, MATE = 2, 4          # the one who is hit, and the one who goes to him


def flat(p):
    return np.array(p[:2], float)


def unit(v):
    return v / (math.hypot(*v) or 1)


def corner(item, way):
    """How far an item reaches from its middle in a direction."""
    box = Polygon([turned(item["pos"], item["heading"], x * item["size"][0] / 2, y * item["size"][1] / 2)[:2] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return max((np.array(p) - flat(item["pos"])) @ way for p in box.exterior.coords)


def lane(shore, block, east):
    """The alley through a block, from its west end."""
    line = next(p["pts"] for p in shore.paths if p["kind"] == "dirt" and block.shape.contains(Point(p["pts"][len(p["pts"]) // 2][:2])))
    line = [flat(p) for p in line]
    return line if (line[-1] - line[0]) @ east > 0 else line[::-1]


def behind(ground, block, danger, start, east):
    """Places to get down in, each on the side of something solid that is away from the danger, in order along the yard."""
    out = []
    for item in ground.island.items:
        if item["type"] in SOLID and block.shape.contains(Point(item["pos"][:2])):
            away = unit(flat(item["pos"]) - danger)
            side = np.array([away[1], -away[0]])
            for shift in (0, 1.1, -1.1) if item["type"] == "yard_wall" else (0,):
                spot = flat(item["pos"]) + away * (corner(item, away) + .62) + side * shift
                if ground.clear(*spot, .3):
                    out.append((float((spot - start) @ east), [round(float(spot[0]), 2), round(float(spot[1]), 2), ground.z(*spot)]))
    return sorted(out, key=lambda row: row[0])


def bounds(ground, spots, reach):
    """Three lines of cover on the way to the truck, a man to a place. Nobody shares."""
    out, left = [], list(spots)
    for n in range(3):
        near = [row for row in left if reach * (n * .29 + .04) < row[0] < reach * (n * .29 + .36)]
        near = near[-MEN:] if n else near[:MEN]
        left = [row for row in left if row not in near]
        out += [close_up(ground, [p for _, p in near])] if near else []
    return out


def close_up(ground, line):
    """Men who find no cover of their own get down behind someone who has, wherever there is room."""
    out = list(line)
    near = [(r * math.cos(a), r * math.sin(a)) for r in (1.25, 2.5, 3.75, 5.0, 6.25) for a in (math.pi + turn for turn in (.28, -.28, .7, -.7, 1.1, -1.1))]
    while len(out) < MEN:
        first = flat(line[(len(out) - len(line)) % len(line)])
        p = next(first + step for step in near if ground.clear(*(first + step), .35) and all(math.dist(first + step, q[:2]) > 1.1 for q in out))
        out.append([round(float(p[0]), 2), round(float(p[1]), 2), ground.z(*p)])
    return out


def climb(item, back):
    """Up the outside stair of a midrise, two flights to a floor, and out on the roof: a line, then a place each along the edge that looks over the yard."""
    w, d, h = item["size"]
    left, front, floors = -w / 2, d / 2 - DEEP, round((h - .9) / STOREY)
    turn, line = front - 3.0, [(left + .82, d / 2 + 1.4, .05)]
    for level in range(floors):
        z = level * STOREY
        line += [(left + .82, front - .3, z + .05), (left + .82, turn, z + 1.55), (left + .82, turn - .75, z + 1.55), (left + 2.4, turn - .75, z + 1.55), (left + 2.4, turn, z + 1.55), (left + 2.4, front - .5, z + 3.05), (left + 2.4, front - .2, z + 3.05)]
    top = floors * STOREY + .02
    line.append((left + SHAFT + .9, front - .65, top))
    edge = -d / 2 + .85 if back else d / 2 - .85
    places = [(left + SHAFT + 2.6 + k * 3.4, edge, top) for k in range(ROOF)]
    return [turned(item["pos"], item["heading"], *p) for p in line], [turned(item["pos"], item["heading"], *p) for p in places]


def lookout_house(island, start):
    """The midrise nearest the west end of the alley."""
    return min((i for i in island.items if i["type"] in rosa_blocks.TALL), key=lambda i: math.dist(rosa_blocks.stairs_at(i)[0], start) + abs(i["size"][2] - 10) * 2)


def gang(shore, block, truck):
    """The men who are there anyway: the one on the gun, and the rest by how near they stand to it."""
    men = sorted((p for p in shore.people if p[1] == "gangster" and block.shape.contains(Point(p[2], p[3])) and p[4] < truck["pos"][2] + 3), key=lambda p: math.dist(p[2:4], truck["pos"][:2]))
    gunner = turned(truck["pos"], truck["heading"], 0, -truck["size"][1] * .24 - .62, 1.08)
    return gunner, [p[2:5] for p in men if math.dist(p[2:4], gunner[:2]) > .8][:9]


def neighbors(ground, shore, block):
    """People in the yard, and their way out of it: through the open bay of the nearest midrise."""
    doors = [rosa_blocks.stairs_at(i)[1] for i in ground.island.items if i["type"] in rosa_blocks.TALL and block.shape.contains(Point(i["pos"][:2]))]
    out = []
    for p in shore.people:
        if p[1] in ("local", "worker") and block.shape.contains(Point(p[2], p[3])) and abs(p[4] - ground.island.ground(p[2], p[3])) < .4 and len(out) < 9:
            door = min(doors, key=lambda q: math.dist(q, p[2:4]))
            out.append(dict(role=p[1], path=[p[2:5], *ground.walk(p[2:4], door)[1:]]))
    return out


def drive_off(island, end):
    """The pickup the last of them leave in: where it waits by the east end of the alley, and its way out of town."""
    line = rosa_people.along_streets(island, keys_transit.network(island, ()), [tuple(end), (300, 2946), (480, 2870), (860, 2712)], .25)
    first = min(range(len(line)), key=lambda k: math.dist(line[k][:2], end))
    return line[first:]


def upstairs(house, danger):
    """The stair and the roof of a midrise, using whichever long edge looks toward the danger."""
    front = flat(turned(house["pos"], house["heading"], 0, 10)) - flat(house["pos"])
    return climb(house, (danger - flat(house["pos"])) @ front < 0)


def open_part(ground, path):
    """A run cut short at the first open ground past the middle of it."""
    line = LineString([p[:2] for p in path])
    for share in np.arange(.4, .8, .02):
        p = line.interpolate(share, normalized=True)
        if ground.clear(p.x, p.y, 1.7):
            break
    done = [q for q in path if line.project(Point(q[:2])) < share * line.length]
    return [*done, [round(p.x, 2), round(p.y, 2), ground.z(p.x, p.y)]]


def far_side(ground, truck, men):
    """Where the gang get down when it starts: past the truck, a clear spot each."""
    out = []
    for n in range(len(men)):
        want = truck + [3.2 + n % 3 * 2.4, (4 - n) * 1.5]
        ring = [want + [math.sin(a) * r, math.cos(a) * r] for r in np.arange(0, 9, .7) for a in np.arange(0, math.tau, .6)]
        p = next(q for q in ring if ground.clear(*q, .4) and all(math.dist(q, o[:2]) > .9 for o in out))
        out.append([round(float(p[0]), 2), round(float(p[1]), 2), ground.z(*p)])
    return out


def ways(ground, found):
    """Every run in the fight, worked out round whatever is standing in between."""
    runs, at, end, car = [], found["gather"], found["alley"][-1], found["away"][0]
    for row in found["bounds"]:
        runs.append([ground.walk(a, c) for a, c in zip(at, row)])
        at = row
    hit = open_part(ground, runs[-1][HIT])
    beside = [hit[-1][0] + .9, hit[-1][1] - .5]
    dug = far_side(ground, flat(found["truck"]["at"]), found["men"])
    return dict(runs=runs, hit=hit, help=ground.walk(found["bounds"][-2][MATE], beside), on=[ground.walk(hit[-1], found["bounds"][-1][HIT]), ground.walk(beside, found["bounds"][-1][MATE])],
                to_stair=ground.walk(found["come"][1], found["stair"][0]), dug=[ground.walk(a, c) for a, c in zip(found["men"], dug)],
                leave=[ground.walk(a, end) + ground.walk(end, car)[1:] for a in dug])


def take_a_block(island, shore, town):
    ground = Ground(island, town)
    block = rosa_blocks.holding(rosa_blocks.cells(island), *YARD)
    truck = min((i for i in island.items if i["type"] == "gun_truck"), key=lambda i: math.dist(i["pos"][:2], YARD))
    alley = lane(shore, block, np.array([1.0, 0.0]))
    start, end, danger = alley[0], alley[-1], flat(truck["pos"])
    east = unit(end - start)
    right = np.array([east[1], -east[0]])

    def spots(points):
        return [[round(float(x), 2), round(float(y), 2), ground.z(x, y)] for x, y in points]
    stair, roof = upstairs(lookout_house(island, start), danger)
    gunner, men = gang(shore, block, truck)
    outside = start - east * 4.6
    found = dict(zone=[*spots([block.middle])[0], 110.0], way=round(bearing(start, end), 1), alley=spots(alley), come=spots([outside + right * 26 - east * 1.5, outside + right * 8, outside]), gather=spots([start - east * (1.2 + k * 1.1) + right * (.9 if k % 2 else -.7) for k in range(MEN)]),
                 bounds=bounds(ground, behind(ground, block, danger, start, east), float((danger - start) @ east)), stair=stair, roof=roof, truck=dict(at=truck["pos"], heading=truck["heading"]), gunner=gunner, men=men, lookouts=lookouts(island, block),
                 neighbors=neighbors(ground, shore, block), away=drive_off(island, end))
    return dict(found, **ways(ground, found))


def lookouts(island, block):
    """Men on the roofs round the yard."""
    near = block.shape.buffer(3)
    return [dict(at=[*i["pos"][:2], round(i["pos"][2] + .02, 2)], heading=i["heading"]) for i in island.items if i["type"] == "lookout" and near.contains(Point(i["pos"][:2]))]


def titles():
    """Every model the fight needs."""
    people = [f"person/stand/{role}/{look}" for role, count in (("soldier", 3), ("gangster", 6), ("local", 6), ("worker", 4)) for look in range(count)]
    return [*people, "event/rifle/0", "event/ak/0", "event/valkyrie/0", *(f"car/pickup/{n}" for n in range(5))]


def build(island, shore, town):
    return dict(block=take_a_block(island, shore, town)), titles()

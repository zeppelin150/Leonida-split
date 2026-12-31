"""Who is where on Isla Rosa, hour by hour.

About eight people in nine are neighbors: on the galleries, at the stalls, in the camp, in line for water, food or
a doctor, mending nets, opening oysters, unloading ships. The rest are the gang: at the tolls, on the gun trucks, on
the roofs, and on foot in threes. By day the streets belong to the neighbors and four patrols are out. After dark
people go in and there are nine. West of the burnt blocks it is the neighbors' own watch that stands at the barricade.
"""
import math

import networkx as nx
import numpy as np
from shapely.geometry import LineString, Point

import keys_transit
import rosa_blocks
import rosa_rules as rules
from kit_rosa_flats import BAY, DEEP, SHAFT, STOREY
from sol_land import wharf
from sol_shore import axes

HOURS = {"water": (5.5, 11.5), "market": (5.5, 15.5), "aid": (7.5, 17.0), "evening": (16.5, 22.5), "night": (19.5, 5.5)}
GANG, OURS = "gangster", ("local", "local", "worker")
# beats on foot, as corners the streets are followed between: by day and after dark
DAY = [[(-440, 2958), (-236, 2946), (-60, 2941), (142, 2932), (300, 2908), (470, 2872)], [(-330, 2845), (-190, 2782), (-20, 2880), (110, 2876), (260, 2836), (400, 2822)], [(700, 2785), (860, 2712), (975, 2697), (1080, 2668), (1176, 2592)]]
NIGHT = [[(-440, 3088), (-240, 3105), (-40, 3092), (66, 3078)], [(66, 3078), (271, 3030), (430, 2950), (480, 2870)], [(-470, 2962), (-350, 3012), (-107, 3031), (17, 3020), (142, 3000), (300, 2946)], [(-440, 2958), (-236, 2946), (-60, 2941)], [(230, 2925), (400, 2890), (560, 2840), (700, 2785)]]
WATCH = [[(-1240, 2853), (-1060, 2908), (-900, 2952), (-790, 2966)], [(-900, 3026), (-1060, 2980), (-1240, 2910)]]
LEAVING = [[(-600, 2972), (-740, 2972), (-900, 2952)], [(-560, 3064), (-690, 3010), (-790, 3046)]]          # families walking out of the burnt blocks with what they can carry
POSTS = [(-432, 3078), (-238, 3098), (-107, 2950), (66, 3072), (142, 2940), (372, 2980), (-348, 2956), (270, 3022), (17, 3014), (-139, 3098), (-330, 2900), (250, 2880)]          # crossroads with a man on the nearest roof


def at(item, across, along, up=0.0):
    return rosa_blocks.on_roof(item, across, along, up)


def someone(shore, item, across, along, up, role, when, turn=0.0, pose="stand", act=0):
    """A person at a spot measured from the middle of an item, turned from the way it faces."""
    x, y, z = at(item, across, along, up)
    shore.person(pose, role, x, y, z, item["heading"] + turn, when, act)


def of(island, *kinds):
    return [i for i in island.items if i["type"] in kinds and rosa_blocks.REACH.contains(Point(i["pos"][:2]))]


def look_of(item, looks=10):
    """Which version of a model an item gets, worked out the way placed_meshes.py does."""
    return int(abs(item["pos"][0]) * 7 + abs(item["pos"][1]) * 13) % looks


# ---- neighbors ----

def galleries(island, shore):
    """People at their front doors, all the way up the midrises."""
    dice = shore.dice
    for item in of(island, *rosa_blocks.TALL):
        wide, deep, high = item["size"]
        for level in range(1, round((high - .9) / STOREY)):
            for bay in range(round((wide - SHAFT) / BAY)):
                if dice.random() < .26:
                    across = -wide / 2 + SHAFT + BAY * (bay + dice.uniform(.2, .8))
                    someone(shore, item, across, deep / 2 - DEEP * .55, level * STOREY + .02, dice.choice(OURS), dice.choice(("day", "day", "evening", "always")), dice.uniform(-70, 70), dice.choice(("stand", "stand", "sit")))


def porches(island, shore):
    dice = shore.dice
    for item in of(island, "palafito", "palafito_row", "pearl_house"):
        floor = {"palafito": 1.7 + look_of(item) % 3 * .25, "palafito_row": 2.0, "pearl_house": 2.5}[item["type"]]
        if dice.random() < .5:
            someone(shore, item, dice.uniform(-.3, .3) * item["size"][0], item["size"][1] / 2 - .8, floor + .02, dice.choice(OURS), dice.choice(("day", "evening", "always")), dice.uniform(-60, 60), dice.choice(("stand", "sit")))


def tents(island, shore):
    """The camp: somebody at nearly every flap, sitting more than standing."""
    dice = shore.dice
    for item in of(island, "shelter"):
        for _ in range(dice.choice((0, 1, 1, 2))):
            someone(shore, item, dice.uniform(-1.5, 1.5), item["size"][1] / 2 + dice.uniform(.3, .9), .04, "local", dice.choice(("day", "always", "evening")), dice.uniform(-80, 80), dice.choice(("sit", "sit", "stand")))


def line_up(shore, spot, turn, count, when, role="local", apart=.78, bend=11):
    """A line of people waiting, folded back on itself when it gets long. The first stands at the spot, and turn is the way they look."""
    dice, (ahead, right) = shore.dice, axes(turn)
    for n in range(count):
        row, place = divmod(n, bend)
        back = place if row % 2 == 0 else bend - 1 - place
        x, y = np.array(spot) - ahead * back * apart + right * (row * 1.1 + dice.uniform(-.14, .14))
        if shore.island.clear(Point(x, y).buffer(.25)):
            shore.person("stand", role if dice.random() < .8 else "worker", x, y, shore.island.ground(x, y) + .05, turn + dice.uniform(-16, 16), when)


def waiting(island, shore):
    """The lines: for water at first light, for food and the doctor all day."""
    for step in (for_water, for_food, for_the_doctor):
        step(island, shore, shore.dice)


def for_water(island, shore, dice):
    for item in of(island, "water_point"):
        ahead, right = axes(item["heading"])
        for k in range(4):
            someone(shore, item, -1.8 + k * 1.2, 1.5, .14, "local", "water", 180)
        line_up(shore, np.array(item["pos"][:2]) + ahead * 3.4, item["heading"] + 180, dice.randint(12, 20), "water")


def for_food(island, shore, dice):
    for item in of(island, "food_point"):
        for k in range(3):
            someone(shore, item, -2 + k * 2, -.6, .05, "medic" if k == 1 else "local", "aid", 0)
        ahead, _ = axes(item["heading"])
        line_up(shore, np.array(item["pos"][:2]) + ahead * 2.2, item["heading"] + 180, 34, "aid", bend=9)


def for_the_doctor(island, shore, dice):
    for item in of(island, "aid_tent"):
        someone(shore, item, 1.8, item["size"][1] / 2 + .6, .05, "medic", "aid", 160)
        ahead, _ = axes(item["heading"])
        line_up(shore, np.array(item["pos"][:2]) + ahead * (item["size"][1] / 2 + 1.4), item["heading"] + 180, 6, "aid")
    for item in of(island, "clinic"):
        for k in range(6):
            someone(shore, item, -13 + k * 5.2, item["size"][1] / 2 - 1.3, .18, "medic" if k % 3 == 0 else "local", "always", dice.uniform(-90, 90), "stand" if k % 3 == 0 else "sit")
        ahead, _ = axes(item["heading"])
        line_up(shore, np.array(item["pos"][:2]) + ahead * (item["size"][1] / 2 + 1.6), item["heading"] + 180, 16, "aid", bend=4)


def trades(island, shore):
    """The market, the fish hall, the stalls under people's homes, and the oyster tables."""
    for step in (market, fishmongers, work_on_the_shore):
        step(island, shore, shore.dice)


def market(island, shore, dice):
    for item in of(island, "stall"):
        someone(shore, item, 0, -.6, .05, dice.choice(OURS), "market")
        for _ in range(dice.randint(0, 3)):
            someone(shore, item, dice.uniform(-1.3, 1.3), 1.7 + dice.uniform(0, .5), .05, dice.choice(OURS), "market", 180 + dice.uniform(-30, 30))
    for item in of(island, "fish_hall"):
        for k in range(28):
            someone(shore, item, -14 + k % 14 * 2.1, (-6.4, 6.0)[k // 14] + dice.uniform(-.4, .4), .2, dice.choice(("worker", "local")), "dockside" if k % 3 else "market", dice.uniform(0, 360))


def fishmongers(island, shore, dice):
    for item in of(island, "fishmonger"):
        someone(shore, item, -.6, item["size"][1] / 2 - 2.9, .02, "worker", "market")
        if dice.random() < .6:
            someone(shore, item, dice.uniform(-2, 1), item["size"][1] / 2 - .5, .05, "local", "market", 180)


def work_on_the_shore(island, shore, dice):
    for item in of(island, "pearl_house"):
        for across, along, turn in ((-1.9, -1.0, 0), (2.2, .9, 180)):
            someone(shore, item, across, along, .02, "worker", "work", turn)
    for item in of(island, "net_frame", "drying_rack", "smokehouse"):
        if dice.random() < .6:
            someone(shore, item, dice.uniform(-2, 2), item["size"][1] / 2 + .7, .04, "worker", "work", 180, dice.choice(("stand", "sit")))


def dockers(island, shore):
    """The port by day."""
    dice = shore.dice
    for _ in range(64):
        x, y = wharf(dice.uniform(6, 560), dice.uniform(5, 34) if dice.random() < .7 else dice.uniform(34, 108))
        if island.clear(Point(x, y).buffer(.5)):
            shore.person("stand", "worker", x, y, island.ground(x, y) + .1, dice.randrange(360), "work")
    hulk = of(island, "ship_hulk")[0]
    for _ in range(14):
        someone(shore, hulk, dice.uniform(-5, 5), dice.uniform(6, 30), .72, "worker", "work", dice.uniform(0, 360))


# ---- the gang, and who stands against it ----

def crews(island, shore):
    """Three men to a gun truck, a toll or a barricade, two to a nest."""
    dice = shore.dice
    for item in of(island, "gun_truck"):
        someone(shore, item, 0, -item["size"][1] * .24 - .62, 1.08, GANG, "always")
        for across in (-1.6, 1.7):
            someone(shore, item, across, dice.uniform(-1.5, 1.8), .06, GANG, "always", dice.uniform(-60, 60))
    for item in of(island, "toll_post"):
        for across, along, turn in ((.6, 1.5, 0), (2.2, 1.6, 20), (3.1, -.2, -40)):
            someone(shore, item, across, along, .06, GANG, "always", turn)
    for item in of(island, "gun_nest"):
        someone(shore, item, 0, -.5, .06, GANG, "always")
    at_the_barricades(island, shore, dice)


def at_the_barricades(island, shore, dice):
    """The gang on its side of the burnt blocks, and four neighbors on theirs."""
    for item in of(island, "barricade"):
        ours = item["pos"][0] < -760
        for k in range(4 if ours else 3):
            someone(shore, item, -3.6 + k * 2.3, -3.0 - k % 2 * .7, .06, dice.choice(OURS) if ours else GANG, "always", dice.uniform(-25, 25))


def rooftops(island, shore):
    """A man on the roof over every crossroads that matters."""
    from populate import rectangle
    free = [i for i in of(island, *rosa_blocks.TALL) if i["district"] in (rules.BLOCKS, rules.HARBOR)]
    for n, spot in enumerate(POSTS):
        item = min(free, key=lambda i: math.dist(i["pos"][:2], spot))
        free.remove(item)
        top = round((item["size"][2] - .9) / STOREY) * STOREY
        x, y, z = at(item, item["size"][0] * .12, item["size"][1] / 2 - DEEP, top + .01)
        island.items.append(dict(type="lookout", model=island.pick("lookout", x, y), pos=[round(x, 2), round(y, 2), round(z, 2)], heading=item["heading"], size=[3.4, 2.8, 2.5], district=item["district"]))
        island.shapes.append(rectangle(x, y, item["heading"], 3.4, 2.8))
        shore.person("stand", GANG, *at(item, item["size"][0] * .12 + .7, item["size"][1] / 2 - DEEP, top + .02), item["heading"] + shore.dice.uniform(-40, 40), "always")
        if n % 2:
            shore.person("stand", GANG, *at(item, item["size"][0] * .12 - .9, item["size"][1] / 2 - DEEP, top + .02), item["heading"] + 150, "night")


def round_the_fire(island, shore):
    dice = shore.dice
    for item in of(island, "fire_drum"):
        ours = item["pos"][0] < -760
        for k in range(3):
            a = math.radians(k * 120 + dice.uniform(-25, 25))
            x, y = item["pos"][0] + math.sin(a) * 1.3, item["pos"][1] + math.cos(a) * 1.3
            shore.person("stand", "local" if ours else GANG, x, y, item["pos"][2] + .04, math.degrees(a) + 180, "night")
    x, y = -46, 2986          # the court the gang keeps for itself
    for _ in range(13):
        px, py = x + dice.uniform(-15, 15), y + dice.uniform(-7, 7)
        if island.clear(Point(px, py).buffer(.4)):
            shore.person("stand", GANG, px, py, island.ground(px, py) + .06, dice.randrange(360), dice.choice(("always", "evening")))


def along_streets(island, graph, corners, lane=0.0):
    """The sidewalk along the streets between some corners, as one line, or a lane if told how far across the street it lies."""
    nodes, out = [min(graph.nodes, key=lambda n: math.dist(n, c)) for c in corners], []
    for a, b in zip(nodes, nodes[1:]):
        path = nx.shortest_path(graph, a, b, weight="cost")
        for p, q in zip(path, path[1:]):
            road = graph[p][q]["road"]
            pts = road["pts"] if tuple(round(v) for v in road["pts"][0][:2]) == p else road["pts"][::-1]
            out += beside(pts, road["width"] * lane or road["width"] / 2 + min(road["walk"] / 2, 1.2))
    return out


def beside(pts, off):
    line, out = LineString(pts), []
    for s in np.linspace(3, line.length - 3, max(2, round(line.length / 9))):
        p, q = line.interpolate(s), line.interpolate(s + 1)
        gap = math.hypot(q.x - p.x, q.y - p.y) or 1
        out.append([round(p.x + (q.y - p.y) / gap * off, 2), round(p.y - (q.x - p.x) / gap * off, 2), round(p.z + .05, 2)])
    return out


def on_foot(shore, line, groups, size, role, when, speed=1.15):
    """Groups of people keeping together along a line, up and back."""
    dice, long = shore.dice, LineString([p[:2] for p in line]).length
    for g in range(groups):
        start, way = (g + dice.uniform(.2, .8)) / groups, dice.choice((1, -1))
        for n in range(size):
            shore.walkers.append([len(shore.lines), round(start + n * 1.05 / long, 4), way, role if isinstance(role, str) else dice.choice(role), dice.randrange(6), speed, when])
    shore.lines.append(line)


def beats(island, shore):
    graph = keys_transit.network(island, ())
    for corners in DAY:
        on_foot(shore, along_streets(island, graph, corners), 1, 3, GANG, "always")
    for corners in NIGHT:
        on_foot(shore, along_streets(island, graph, corners), 1, 3, GANG, "night")
    for corners in WATCH:
        on_foot(shore, along_streets(island, graph, corners), 1, 2, "local", "night")
    for corners in LEAVING:
        on_foot(shore, along_streets(island, graph, corners), 5, 3, OURS, "town", .85)
    quay = [[*(round(v, 2) for v in wharf(u, 30)), 2.6] for u in range(12, 560, 9)]
    on_foot(shore, quay, 1, 3, GANG, "always")


def picket(island, shore):
    """Merryweather on its cay."""
    dice, here = shore.dice, [i for i in island.items if i["pos"][0] < -1640 and i["pos"][1] > 2900]
    for item in here:
        if item["type"] in ("field_tent", "gabion", "generator"):
            someone(shore, item, dice.uniform(-1, 1), item["size"][1] / 2 + 1.0, .05, "soldier", "always", dice.uniform(-50, 50))
    in_a_ring(island, shore, next(i for i in here if i["type"] == "guard_tower"))


def in_a_ring(island, shore, tower):
    """Six of them being told what comes next, below the tower."""
    dice = shore.dice
    for k in range(6):
        a = k * math.tau / 6
        x, y = tower["pos"][0] - 22 + math.sin(a) * 7, tower["pos"][1] - 14 + math.cos(a) * 5
        if island.clear(Point(x, y).buffer(.4)) and island.ground(x, y) > .5:
            shore.person("stand", "soldier", x, y, island.ground(x, y) + .05, dice.randrange(360), "work")


def run(island, shore):
    for step in (galleries, porches, tents, waiting, trades, dockers, crews, rooftops, round_the_fire, beats, picket):
        step(island, shore)

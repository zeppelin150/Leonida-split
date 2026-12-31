"""Puts Isla Rosa's set pieces down: the cargo port, the camp at La Cancha, the plaza, the two lines of barricades with
the burnt blocks between them, the gang's posts, the houses over the mud, the pearlers' shore and Merryweather's picket.

Two things pull against each other here and both have to be there wherever you look. Most of the people on the
island are families: the camp, the clinic, the lines for water and food, the market. The gang is a few dozen men
who hold the crossroads, the harbor gate, the road through La Ventana and the port. West of the burnt blocks
the neighbors keep their own watch, and nobody else gets in.
"""
import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import rosa_blocks
import rosa_sites as sites
from sol_land import LAND, wharf
from sol_shore import axes, dock
from sol_sites import settle


# what may stand over water, what is made to touch something else, and what belongs in the street
OVER_WATER = {"palafito", "palafito_row", "pearl_house", "oyster_lines", "pearl_raft", "ship_hulk", "quay_crane", "skiff", "rock_armour", "boat_trap", "boom", "valkyrie"}
TOUCHING = {"lookout", "roof_plank", "fort_wall", "fort_breach", "fort_stair", "fort_gate", "manor_tower", "helipad", "private_heli", "valkyrie", "rock_armour", "white_flag", "fire_drum"}
IN_THE_STREET = {"barricade", "box_wall", "gun_truck", "burnt_car", "fire_drum", "aid_truck", "white_flag", "toll_post"}


def put(island, kind, x, y, turn, name="", base=None, lift=0.0):
    """Stands something exactly where it's wanted, streets included. Later things keep clear of it."""
    from populate import rectangle
    model = island.pick(kind, x, y)
    shape = rectangle(x, y, turn, *island.size_of(kind, model)[:2])
    island.put(kind, float(x), float(y), turn % 360, model, shape, (island.ground(x, y) if base is None else base) + lift)
    if name:
        island.items[-1]["name"] = name
    return island.items[-1]


def nearest_street(island, x, y):
    """The middle of the nearest street, which way it runs there, how high it is and how wide with its sidewalks."""
    here = Point(x, y)
    road = min(island.plan["roads"], key=lambda r: LineString([p[:2] for p in r["pts"]]).distance(here))
    line = LineString(road["pts"])
    s = LineString([p[:2] for p in road["pts"]]).project(here)
    p, q = line.interpolate(max(s, .5)), line.interpolate(min(s + 1, line.length))
    return np.array([p.x, p.y]), math.degrees(math.atan2(q.x - p.x, q.y - p.y)) % 360, p.z, road["width"] / 2 + road["walk"]


def facing(run, want):
    """The one of a street's two directions that is nearer the way something should look."""
    return run if abs((run - want + 180) % 360 - 180) < 90 else (run + 180) % 360


# ---- the port ----

def port(island, shore):
    for kind, along, back, turn, name in sites.PORT:
        x, y = wharf(along, back)
        if kind == "quay_crane":
            put(island, kind, x, y, sites.SEA, name)
        else:
            settle(island, kind, x, y, (sites.SEA + turn) % 360, name, 20)
    for along, back in sites.STACKS:
        settle(island, "container_rows", *wharf(along, back), sites.SEA, "", 4)
    (x, y), turn = sites.HULK
    put(island, "ship_hulk", x, y, turn, "The half-cut ship", .6)
    dice = shore.dice
    for _ in range(90):          # what lies about on a quay
        shore.prop(dice.choice(("pallets", "crates", "tyres", "concrete_barrier", "boxes")), *wharf(dice.uniform(4, 560), dice.uniform(23, 34)), dice.randrange(360))
    for k in range(18):
        shore.lamp(wharf(16 + k * 32, 34), 9.0)


# ---- the camp ----

def camp(island, shore, blocks):
    """La Cancha: the football pitch and the schoolyard, with a corner of the pitch still kept for football."""
    pitch, yard = rosa_blocks.holding(blocks, -936, 2981), rosa_blocks.holding(blocks, -850, 2996)
    way = 180 if pitch.way[0] < 0 else 0          # so that along always means east
    turn = (pitch.turn + way) % 360

    def at(east, north):
        a = math.radians(turn)
        return pitch.middle + np.array([math.sin(a), math.cos(a)]) * east + np.array([-math.cos(a), math.sin(a)]) * north
    school_walk(island, shore)
    south = (turn + 90) % 360
    for kind, east, north, face in (("food_point", -30, -18, south), ("water_point", 4, -20, south), ("water_point", -40, 14, south + 90), ("latrines", -22, 25, south), ("latrines", -9, 25, south), ("latrines", 4, 25, south),
                                    ("aid_tent", 44, 12, south + 90), ("aid_tent", 44, 1, south + 90), ("aid_tent", 30, 18, south)):
        settle(island, kind, *at(east, north), face, "Clinic tent" if kind == "aid_tent" else "", 10)
    play = Polygon([at(-24, -9), at(10, -9), at(10, 12), at(-24, 12)])
    for east, face in ((-23, turn), (9, turn + 180)):
        put(island, "goal", *at(east, 1.5), face)
    island.block(play)
    ground = unary_union([pitch.shape.buffer(-1), yard.shape.buffer(-1)])
    shore.strip = unary_union([shore.strip, pitch.shape.buffer(-1.2)])
    count = sum(shelters(island, b, ground.difference(play), shore.dice) for b in (pitch, yard))
    return count + beach_camp(island, shore)


def school_walk(island, shore):
    """A way kept open from the school's door to the street."""
    school = next(i for i in island.items if i.get("name") == "Escuela de La Cancha")
    ahead, _ = axes(school["heading"])
    here = np.array(school["pos"][:2])
    shore.path("paved", 3.0, [here + ahead * (school["size"][1] / 2 + 6), here + ahead * 44])
    island.block(LineString([here + ahead * 6, here + ahead * 44]).buffer(1.8))


def shelters(island, block, ground, dice, share=.93):
    """Rows of tarps with room to walk between them, two and two facing each other."""
    from populate import rectangle
    done = 0
    for row in range(-9, 10):
        for k in range(-16, 17):
            x, y = block.at(k * 4.9 + row % 2 * 1.3, row * 5.7 + (0 if row % 2 else .7))
            shape = rectangle(x, y, block.turn + (90 if row % 2 else -90), 3.6, 4.2)
            if dice.random() < share and ground.contains(shape) and island.fits(shape, .7):
                island.put("shelter", x, y, (block.turn + (90 if row % 2 else -90) + dice.uniform(-7, 7)) % 360, island.pick("shelter", x, y), shape)
                done += 1
    return done


def beach_camp(island, shore):
    """Where the later ones went: up the sand behind the school."""
    from populate import rectangle
    dice, done = shore.dice, 0
    for x in np.arange(-960, -712, 5.6):
        for y in np.arange(3034, 3084, 6.4):
            spot = (x + dice.uniform(-.8, .8), y + (x + 960) * .13 + dice.uniform(-.8, .8))
            shape = rectangle(*spot, 0, 4.4, 4.4)
            if dice.random() < .62 and island.ground(*spot) > 1.0 and island.fits(shape, 1.0):
                island.put("shelter", *spot, dice.uniform(0, 360), island.pick("shelter", *spot), shape)
                done += 1
    return done


# ---- the town ----

def plaza(island, shore):
    """The square in front of the church: stalls, a water point and the soup kitchen."""
    x, y, wide, deep = sites.SQUARE
    settle(island, "food_point", x - 13, y + 20, 180, "Soup kitchen", 8)
    for row in range(4):
        for k in range(6):
            put(island, "stall", x - wide / 2 + 6 + k * 6.6, y - deep / 2 + 8 + row * 8.6, 0 if row % 2 else 180)
    island.block(Polygon([(x + sx * wide / 2, y + sy * deep / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
    for k in range(8):
        shore.lamp((x - wide / 2 + k * wide / 7, y - deep / 2 + (k % 2) * deep), 4.6)


def landing(island, shore):
    """What stands about on the point where the ferry and the seaplanes come in."""
    for kind, x, y, turn in (("boat_shelter", -222, 2768, 0), ("net_frame", -206, 2718, 20), ("net_frame", -196, 2716, 24), ("skiff", -176, 2726, 60), ("skiff", -170, 2722, 40), ("skiff", -162, 2720, 75), ("stall", -262, 2766, 45), ("stall", -258, 2770, 45), ("shed", -268, 2738, 40), ("shed", -146, 2740, 100)):
        settle(island, kind, x, y, turn, "", 12)
    for _ in range(26):
        shore.prop(shore.dice.choice(("crates", "traps", "buoys", "pallets", "tyres", "outboards")), shore.dice.uniform(-300, -140), shore.dice.uniform(2700, 2776), shore.dice.randrange(360))


def relief(island, shore):
    """Water points with a line at each, aid trucks at the camp and the clinic, and sheets on poles where nobody is to shoot."""
    for x, y, turn in sites.WATER:
        settle(island, "water_point", x, y, turn, "Water point", 26)
    for x, y in sites.FLAGS:
        put(island, "white_flag", x, y, 90)
    for (x, y), want in (((-912, 2948), 74), ((-874, 2958), 74), ((-196, 2943), 90), ((-268, 2790), 90)):
        by_the_kerb(island, "aid_truck", x, y, want, "Aid truck")


def by_the_kerb(island, kind, x, y, want, name=""):
    """At the edge of the nearest street, pointing along it."""
    middle, run, z, half = nearest_street(island, x, y)
    turn = facing(run, want)
    _, right = axes(turn)
    wide = island.size_of(kind)[0]
    side = 1 if (np.array([x, y]) - middle) @ right >= 0 else -1
    return put(island, kind, *(middle + right * side * (half - wide / 2 + .3)), turn, name, z + .08)


# ---- the gang ----

def front_line(island, shore):
    """Two lines of barricades with the burnt blocks between them, and the gang's own corners walled off."""
    for kind, (x, y), want in sites.CLOSED:
        middle, run, z, _ = nearest_street(island, x, y)
        put(island, kind, *middle, facing(run, want), "", z + .04)
    for n, (x, y) in enumerate(sites.WRECKS):
        middle, run, z, half = nearest_street(island, x, y)
        _, right = axes(run)
        put(island, "burnt_car", *(middle + right * (half * .5 - (n * 37 % 10) * .4)), run + n * 53 % 80 - 40, "", z + .06)


def posts(island, shore):
    """Gun trucks, tolls, gun nests and fires in drums."""
    for (x, y), want, kerb in sites.GUNS:
        by_the_kerb(island, "gun_truck", x, y, want, "Gun truck") if kerb else settle(island, "gun_truck", x, y, want, "Gun truck", 24)
    for (x, y), turn in sites.TOLLS:
        settle(island, "toll_post", x, y, turn, "Toll", 26)
    for (x, y), turn in sites.NESTS:
        settle(island, "gun_nest", x, y, turn, "Gun nest", 20)
    for x, y in sites.DRUMS:
        item = put(island, "fire_drum", x, y, 0)
        shore.lamp(item["pos"][:2], round(item["pos"][2] + 1.3, 1))


# ---- the shore ----

def shoreline(island, a, c):
    """The water's edge between two spots, as points with the way out to sea at each."""
    ring = min((g.exterior for g in getattr(island.land, "geoms", [island.land])), key=lambda r: r.distance(Point(a)) + r.distance(Point(c)))
    s, e = ring.project(Point(a)), ring.project(Point(c))
    way = (e - s + ring.length / 2) % ring.length - ring.length / 2
    line = np.array([ring.interpolate((s + way * t) % ring.length).coords[0] for t in np.linspace(0, 1, max(3, round(abs(way) / 8)))])
    for _ in range(4):          # a boardwalk doesn't follow every bump
        line[1:-1] = (line[:-2] + line[1:-1] * 2 + line[2:]) / 4
    along = np.gradient(line, axis=0)
    out = np.stack([along[:, 1], -along[:, 0]], 1) / np.maximum(np.hypot(*along.T), 1e-6)[:, None]
    probe = line[len(line) // 2] + out[len(line) // 2] * 9
    return line, -out if island.land.contains(Point(probe)) else out


def over_the_mud(island, shore, a, c, count, kinds, gap=2.3):
    """Rows of houses standing in the shallows, each behind a boardwalk of its own, with gangways between them."""
    line, out = shoreline(island, a, c)
    whole = LineString(line)
    for row in range(count):
        walk, homes = line + out * (3.0 + row * 14.6), LineString(line + out * (11.4 + row * 14.6))
        shore.path("boardwalk", 2.0, walk.tolist())
        s, n = 5.0, row
        while s < homes.length - 6:
            kind = kinds[n % len(kinds)]
            wide = island.size_of(kind)[0]
            s, n = s + wide / 2, n + 1
            p, q = homes.interpolate(s), homes.interpolate(s + 1)
            s += wide / 2 + gap
            face = math.degrees(math.atan2(q.x - p.x, q.y - p.y)) + (90 if (q.x - p.x) * out[len(out) // 2][1] - (q.y - p.y) * out[len(out) // 2][0] > 0 else -90)
            if island.ground(p.x, p.y) > -2.4:
                shore.afloat(kind, p.x, p.y, face, 0.0)
    for s in np.arange(12, whole.length - 8, 46.0):          # gangways, from dry land out to the last row
        k = min(round(s / whole.length * (len(line) - 1)), len(line) - 1)
        shore.path("boardwalk", 1.6, [(line[k] - out[k] * 7).tolist(), (line[k] + out[k] * (3.4 + (count - 1) * 14.6)).tolist()])


def pearlers(island, shore):
    """The west shore: houses over the shallows, racks and nets on the sand, shell heaps, stakes and rafts out on the water."""
    dice = shore.dice
    over_the_mud(island, shore, (-1132, 2798), (-1030, 2838), 1, ("pearl_house", "palafito", "pearl_house"))
    over_the_mud(island, shore, (-960, 2856), (-880, 2868), 1, ("palafito", "pearl_house", "palafito"))
    line, out = shoreline(island, (-1330, 2742), (-560, 2834))
    for n, k in enumerate(range(2, len(line) - 2, 3)):
        kind = ("drying_rack", "shell_heap", "net_frame", "drying_rack")[n % 4]
        settle(island, kind, *(line[k] - out[k] * 9), math.degrees(math.atan2(*out[k])), "", 5)
    skiffs(island, shore, line, out, 40, 3.2)
    line, out = shoreline(island, (-1380, 2850), (-980, 3084))
    skiffs(island, shore, line, out, 26, 5.0)
    for x, y in ((-1236, 2690), (-1214, 2668), (-1192, 2696), (-1150, 2716), (-1128, 2694), (-1072, 2758), (-1050, 2734), (-940, 2796), (-916, 2774), (-880, 2812), (-858, 2790), (-1036, 2766)):
        shore.afloat("oyster_lines", x, y, 340 + dice.uniform(-6, 6), 0.0, "Oyster lines")
    for x, y in ((-1180, 2640), (-1096, 2676), (-1028, 2696), (-930, 2742), (-850, 2770)):
        shore.afloat("pearl_raft", x, y, dice.randrange(360), 0.0, "Pearl raft")


def skiffs(island, shore, line, out, every, back):
    """Plank boats pulled up on the sand, bows inland."""
    for s in np.arange(10, LineString(line).length - 6, every / 2):
        k = min(round(s / LineString(line).length * (len(line) - 1)), len(line) - 1)
        if shore.dice.random() < .6:
            settle(island, "skiff", *(line[k] - out[k] * back), math.degrees(math.atan2(*-out[k])) + shore.dice.uniform(-24, 24), "", 4)


def beaches(island, shore):
    """Playa Rosa, with the boats up on it, and the mud on the other side."""
    line, out = shoreline(island, (-560, 3190), (560, 3040))
    skiffs(island, shore, line, out, 34, 6.0)
    over_the_mud(island, shore, (512, 2712), (700, 2640), 2, ("palafito", "palafito", "palafito_row", "palafito"))
    over_the_mud(island, shore, (178, 2774), (300, 2772), 1, ("palafito", "palafito"))


def picket(island, shore):
    """The nearest cay to the west, which Merryweather uses to come and go. The helicopter waits there and so do two boats."""
    for kind, spot, turn, name in sites.PICKET:
        settle(island, kind, *spot, turn, name, 22)
        if kind == "helipad":
            x, y, z = island.items[-1]["pos"]
            island.shapes.append(Point(x, y).buffer(.1))
            island.items.append(dict(type="valkyrie", model="valkyrie", pos=[x, y, round(z + .3, 2)], heading=80, size=[15, 17, 4.8], district=""))
    for x, y, turn in ((-1700, 2952, 150), (-1688, 2960, 130), (-1812, 2958, 230), (-1806, 3014, 320), (-1700, 3014, 40), (-1750, 3018, 0), (-1756, 2944, 180)):
        settle(island, "gabion", x, y, turn, "", 10)
    dock(shore, (-1672, 2972), 95, 2, ("patrol_boat",), 0.0)
    shore.areas.append(dict(name="Merryweather's picket", around=[LAND["tail"]]))


def run(island, shore):
    """Everything by hand, before the streets fill up."""
    blocks = rosa_blocks.cells(island)
    port(island, shore)
    front_line(island, shore)
    plaza(island, shore)
    landing(island, shore)
    relief(island, shore)
    posts(island, shore)
    tents = camp(island, shore, blocks)
    pearlers(island, shore)
    beaches(island, shore)
    picket(island, shore)
    return tents

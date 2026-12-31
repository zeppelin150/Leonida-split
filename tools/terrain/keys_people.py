"""People: who is where, and the lines the walkers follow.

Static people have a pose and a role; walkers have a line, a starting point and a direction.
Roles map to character models in the index, so the game's own crowd system can take over later.
"""
import math

import numpy as np
from shapely.geometry import Point

import keys_patrols
import keys_vehicles as cars
import keys_waterfront
from keys_groups import axes

MODELS = {"tourist": "a_m_x_aa_tourist_casual_mixed_low_00", "local": "a_f_x_aa_genpop_casual_mixed_mid_00", "beach": "a_f_x_aa_tourist_swim_mixed_high_00", "worker": "a_m_x_aa_genpop_casual_mixed_low_00",
          "soldier": "s_m_x_aa_securityguard_00", "coastguard": "s_m_x_aa_coastguard_00", "police": "s_m_x_aa_securityguard_00", "crew": "a_m_x_aa_activewear_casual_mixed_mid_00",
          "suit": "s_m_x_aa_securityguard_00", "guest": "a_f_x_aa_tourist_nightlife_mixed_mid_00", "medic": "s_f_x_aa_medicalstaff_00", "gangster": "a_m_x_aa_hiphop_casual_mixed_mid_00"}
# walkers per kilometre of sidewalk, and who they are
CROWDS = {"Old Town": (22, ["tourist", "tourist", "local"]), "Malady Square": (45, ["tourist", "tourist", "local"]), "Villa Bahama": (14, ["local", "tourist"]), "Midtown": (10, ["local"]), "New Town": (12, ["local", "local", "worker"]),
          "Livestock Island": (18, ["worker", "local", "worker"]), "The Harbor": (12, ["worker", "tourist"]), "Smothers Beach": (26, ["beach", "tourist"]), "South Beach": (30, ["beach", "tourist"]),
          "Cayo Hueso International": (20, ["tourist", "crew"]), "Garrison Bight": (14, ["local"]), "Conch Cemetery": (20, ["tourist"])}
# opening hours for people, from and to; the engine shows each group only then
HOURS = {"always": (0, 24), "day": (7, 20), "work": (6.5, 18.5), "shop": (8.5, 22), "meals": (8, 23.5), "beach": (8, 19.5), "party": (18.5, 3), "coffee": (6, 20), "workout": (6.5, 21), "cruise": (11, 23), "sandbar": (12, 17.6), "dockside": (4.2, 8.5), "boarding": (5, 8.2), "diving": (10.2, 15.2)}
BUSY = {"Calle Hueso": 90, "Front St": 50}


class Crowd:
    def __init__(self, lot):
        self.lot, self.island, self.dice, self.people, self.lines, self.walkers = lot, lot.island, lot.dice, [], [], []

    def add(self, pose, role, x, y, z, heading, when="day", act=0):
        self.people.append([pose, role, round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(heading)) % 360, when, act])

    def stand(self, role, x, y, heading, spread=0.0, pose="stand", when="day"):
        x, y = x + self.dice.uniform(-spread, spread), y + self.dice.uniform(-spread, spread)
        shape = Point(x, y).buffer(.3)
        if self.island.land.contains(shape) and not self.lot.solid.hit(shape) and not self.lot.parked.hit(shape):
            self.add(pose, role, x, y, self.island.ground(x, y) + .06, heading, when)
            return True
        return False


def at_table(c, x, y, z, heading):
    """In the chairs the table is drawn with."""
    seats = 2 + int(abs(x) * 5 + abs(y) * 3) % 5 % 3
    for i in range(seats):
        if c.dice.random() < .62:
            a = i * math.tau / seats + .5 - math.radians(heading)
            px, py = x + math.cos(a) * .72, y + math.sin(a) * .72
            c.add("sit", c.dice.choice(("tourist", "tourist", "local")), px, py, z, math.degrees(math.atan2(x - px, y - py)), "meals")


def waiting(c, x, y, z, heading):
    front, side = axes(heading)
    for i in range(c.dice.randint(0, 3)):
        spot = np.array([x, y]) + side * (i * .8 - .7) + front * .2
        c.add("stand", c.dice.choice(("local", "worker", "tourist")), *spot, z + .02, heading)


def resting(c, x, y, z, heading):
    if c.dice.random() < .6:
        c.add("sit", c.dice.choice(("tourist", "local")), x, y, z, heading)


def using_props(c, props):
    """Two or three to a cafe table, a few at each bus stop, someone on most benches."""
    uses = {"cafe_table": at_table, "bus_stop": waiting, "bench": resting}
    for kind, _, x, y, z, heading in props:
        if kind in uses:
            uses[kind](c, x, y, z, heading)


def beachgoers(c, points):
    for kind, _, x, y, z, heading in points:
        if kind == "lounger" and c.dice.random() < .5:
            c.add("lie", "beach", x, y, z + .37, heading, "beach")
        elif kind == "lounger" and c.dice.random() < .5:
            c.stand("beach", x, y, c.dice.randrange(360), 7, when="beach")
        if kind == "lounger" and c.dice.random() < .5:
            c.add("lie", "beach", x + c.dice.uniform(3, 5), y + c.dice.uniform(-3, 3), z + .02, c.dice.randrange(360), "beach")


TOWELS = [("Smothers Beach", 260), ("South Beach", 70), ("Sandbar Keys", 14)]


def on_the_sand(c):
    """People standing or lying within thirty metres of the water, in twos and threes."""
    shore = c.island.land.boundary
    for name, wanted in TOWELS:
        x0, y0, x1, y1 = c.island.districts[name].bounds
        for _ in range(wanted * 60):
            x, y = c.dice.uniform(x0, x1), c.dice.uniform(y0, y1)
            if wanted > 0 and c.island.district(x, y) == name and 4 < shore.distance(Point(x, y)) < 30:
                for _ in range(c.dice.randint(1, 3)):
                    wanted -= c.stand("beach", x, y, c.dice.randrange(360), 1.8, c.dice.choice(("stand", "lie", "lie")), "beach")


OPEN = {"worker": "work", "soldier": "work", "coastguard": "work", "police": "always", "crew": "work"}


WHO = {**dict.fromkeys(("shop", "terminal", "drop_off", "unique", "hotel", "fountain", "bandstand", "food_truck"), "tourist"), **dict.fromkeys(("shop_row", "strip_shops", "gas", "church", "hospital", "supermarket", "gym", "gun_shop"), "local"),
       **dict.fromkeys(("raised_shop", "warehouse", "big_warehouse", "work", "fish", "container_yard", "fuel_farm", "bus_depot"), "worker"), **dict.fromkeys(("barracks", "armory", "mess_hall", "heli_hangar"), "soldier"),
       "police": "police", "sheriff": "police", "coastguard": "coastguard", "ops_center": "coastguard", "launch_house": "coastguard", "hangar": "crew"}


def out_front(c, item, role):
    front, side = axes(item["heading"])
    w, d, _ = item["size"]
    for _ in range(c.dice.randint(*((2, 6) if role == "tourist" else (1, 4)))):
        spot = np.array(item["pos"][:2]) + side * c.dice.uniform(-w / 2, w / 2) + front * (d / 2 + c.dice.uniform(.8, 2.8))
        c.stand(role, *spot, item["heading"] + c.dice.choice((0, 180, 90, 270)) + c.dice.uniform(-25, 25), when=OPEN.get(role, "shop"))


def at_the_door(c, item):
    front, _ = axes(item["heading"])
    spot = np.array(item["pos"][:2]) + front * (item["size"][1] / 2 + 1.6)
    c.stand("worker" if item["district"] == "Livestock Island" else "local", *spot, item["heading"], 1.2)


def at_work(c):
    """Someone outside most shops, workshops and stations, and at some front doors."""
    for item in c.island.items:
        role = WHO.get(item["type"])
        if role == "soldier" and item["district"] == "Coast Guard Station":
            role = "coastguard"
        if role:
            out_front(c, item, role)
        if item["type"] in cars.HOMES and c.dice.random() < .22:
            at_the_door(c, item)


def anglers(c):
    """People fishing off the ends of the docks, and passengers on the cruise pier."""
    for item in c.island.items:
        front, side = axes(item["heading"])
        spot = np.array(item["pos"][:2])
        if item["type"] == "jetty" and c.dice.random() < .55:
            c.add("stand", "local", *(spot + front * item["size"][1] * .46), item["pos"][2] + .72, item["heading"] + c.dice.uniform(-40, 40))
        for _ in range(26 if item["type"] == "cruise_pier" else 0):
            x, y = spot + front * item["size"][1] * c.dice.uniform(-.45, .47) + side * item["size"][0] * c.dice.uniform(-.4, .4)
            c.add("stand", "tourist", x, y, item["pos"][2] + 2.0, c.dice.randrange(360))


def guards(c, item, spot, front, side):
    role = "coastguard" if item["district"] == "Coast Guard Station" else "soldier"
    for x, y in ((1.2, 2.9), (-1.2, -3.1), (3.6, 2.7)):
        p = spot + side * x + front * y
        c.add("stand", role, *p, item["pos"][2] + .1, item["heading"] + 180 * (y > 0), "always")


def shooters(c, item, spot, front, side):
    for lane in (0, 1, 3, 4):
        p = spot + side * (-15 + lane * 6) + front * .6
        c.add("stand", "soldier", *p, item["pos"][2] + .1, item["heading"], "work")


def ground_crew(c, item, spot, front, side):
    role = {"rescue_heli": "coastguard", "airliner": "crew", "commuter": "crew"}.get(item["type"], "soldier")
    for x in (-item["size"][0] * .3, item["size"][0] * .3):
        p = spot + side * x + front * item["size"][1] * .2
        c.add("stand", role, *p, c.island.ground(*p) + .06, item["heading"] + 90, "work")


POSTS = {"checkpoint": guards, "range_shelter": shooters, **dict.fromkeys(("valkyrie", "attack_heli", "rescue_heli", "airliner", "commuter"), ground_crew)}


def baristas(c, item, spot, front, side):
    """Someone behind the counter and a short queue."""
    c.add("stand", "local", *(spot - front * .2), item["pos"][2] + .05, item["heading"], "coffee")
    for n in range(c.dice.randint(1, 4)):
        p = spot + front * (item["size"][1] / 2 + .7 + n * .9) + side * c.dice.uniform(-.2, .2)
        c.add("stand", c.dice.choice(("tourist", "local")), *p, item["pos"][2] + .15, item["heading"] + 180, "coffee")


def dancers(c, item, spot, front, side):
    for n in range(64):
        p = spot + side * c.dice.uniform(-6.6, 6.6) + front * c.dice.uniform(-6.6, 6.6)
        c.add("stand", c.dice.choice(("tourist", "tourist", "beach", "local")), *p, item["pos"][2] + .21, item["heading"] + c.dice.uniform(-70, 70) + 180, "party", 6)


def disc_jockey(c, item, spot, front, side):
    c.add("stand", "local", *(spot + front * .1), item["pos"][2] + .72, item["heading"], "party", 6)


def lifters(c, item, spot, front, side):
    """People working out, indoors at the window or on the outdoor mat."""
    wide, deep = item["size"][0] * .4, item["size"][1] / 2
    for n in range(10):
        y = c.dice.uniform(-deep * .6, deep * .7) if item["type"] == "outdoor_gym" else deep + c.dice.uniform(1.2, 3.4)
        p = spot + side * (-wide + n * wide * 2 / 9) + front * y
        c.add("stand", "beach", *p, item["pos"][2] + .1, item["heading"], "workout", c.dice.choice((3, 4, 5, 5)))


POSTS.update(coffee_stand=baristas, dance_floor=dancers, dj_stage=disc_jockey, outdoor_gym=lifters, gym=lifters)


def on_duty(c):
    """Everyone at a fixed post. The rest of the bases follow keys_routines."""
    for item in c.island.items:
        if item["type"] in POSTS:
            POSTS[item["type"]](c, item, np.array(item["pos"][:2]), *axes(item["heading"]))


def sidewalk(road, side, reach):
    from populate import frontage
    length = road["line"].length
    out = []
    for s in np.linspace(3, length - 3, max(2, round(length / 9))):
        x, y, _ = frontage(road["line"], float(s), side, reach)
        out.append([round(x, 2), round(y, 2), round(road["line3"].interpolate(float(s)).z + .03, 2)])
    return out


def on_sidewalks(c):
    for road in (r for r in c.lot.roads if r["walk"] > 0 and r["line"].length > 30):
        mid = road["line"].interpolate(.5, normalized=True)
        rate, roles = CROWDS.get(c.island.district(mid.x, mid.y), (5, ["local"]))
        rate = BUSY.get(road["name"], rate)
        for side in (1, -1):
            join(c, sidewalk(road, side, road["width"] / 2 + min(road["walk"] / 2, 1.2)), rate * road["line"].length / 1000, roles)


def on_promenade(c):
    for line in keys_waterfront.strolls(c.island.front):
        join(c, line, len(line) * 5 / 1000 * 75, ["tourist", "tourist", "local", "beach"])


def on_paths(c, paths):
    for path in paths:
        lift = .36 if path["kind"] == "boardwalk" else .1
        pts = [[x, y, z + lift] for x, y, z in path["pts"]]
        long = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        if long > 26:
            home = c.island.district(*pts[len(pts) // 2][:2])
            join(c, pts, long / 45, ["soldier"] if home == "Merryweather Key" else CROWDS.get(home, (5, ["tourist"]))[1])


def join(c, line, wanted, roles):
    count = int(wanted) + (c.dice.random() < wanted % 1)
    if count:
        for _ in range(count):
            c.walkers.append([len(c.lines), round(c.dice.random(), 3), c.dice.choice((1, -1)), c.dice.choice(roles), c.dice.randrange(6), round(c.dice.uniform(.9, 1.6), 2), "town"])
        c.lines.append(line)


def run(lot, props, points, paths):
    c = Crowd(lot)
    using_props(c, props)
    beachgoers(c, points)
    on_the_sand(c)
    at_work(c)
    anglers(c)
    on_duty(c)
    on_sidewalks(c)
    on_paths(c, paths)
    on_promenade(c)
    keys_patrols.on_foot(c)
    return dict(hours=HOURS, people=c.people, walk_lines=c.lines, walkers=c.walkers)

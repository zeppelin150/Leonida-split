"""What stands on the outer ground: the manor on Cayo Ocaso, the far keys, reef lights, parties and dive sites.

Everything is added after the main island is finished, so nothing there moves. Positions are
metres from the main island's centre, east then north.
"""
import math
import random

import numpy as np

import deep_life
import game_models
import keys_catalog
import keys_clutter
import manor_places
from outer_types import NAMES, TYPES

CLUSTER = [(-3.5, 0), (0, 0), (3.5, 0), (7, 0), (-7, 0), (-3.5, 10.4), (0, 10.4), (3.5, 10.4)]
# raft-ups: where, how the boats lie, and the shuffle of the loose ones round it that leaves every boat a way in
PARTIES = [("Boca Grande sandbar", (3850, -478), 352, "anchored off Boca Grande sandbar"), ("Marqués lagoon", (5420, -160), 330, "anchored off Marqués lagoon, 1")]
LIGHTS = [("Sandy Key Light", "sandy_light", (0, 0)), ("Overseas Reef Light", "east_light", (0, 0)), ("Smitten Shoal Light", "north_light", (0, 0)), ("Rebecca Shoal Light", "west_light", (0, 0))]
# name, spot, what is down there (or nothing extra), its heading
DIVES = [("Sandy Key reef", (-960, -2330), None, 0), ("The Drowned Governor", (4530, 220), "sea_statue", 300), ("Nuestra Señora de la Deuda", (6740, -690), "wreck_galleon", 230), ("The Blue Hole", (6710, 30), "blue", 0),
         ("Boca Grande plane", (3240, 60), "wreck_smuggler", 320), ("Rebecca Shoal wreck", (4490, -1520), "wreck_trawler", 160), ("The Vandenbilt", (-1862, 640), None, 0)]


class Far:
    """Collects objects, plants, props, people and animals out here."""

    def __init__(self, island):
        self.island, self.outer, self.dice = island, island.outer, random.Random("outer")
        self.items, self.points, self.props, self.people, self.lines, self.walkers = [], [], [], [], [], []
        self.wild, self.rounds, self.ground, self.lights, self.parties, self.lamps, self.search = [], [], [], [], [], [], []
        self.rafts, self.sites = [], []          # boats that come out for the day: see fleet_plan.py

    def z(self, x, y):
        return self.island.ground(x, y)

    def put(self, kind, x, y, heading, base=None, name=""):
        size, _, models = keys_catalog.TYPES[kind]
        model = models[len(self.items) % len(models)]
        item = dict(type=kind, model=model, pos=[round(float(x), 2), round(float(y), 2), round(float(self.z(x, y) if base is None else base), 2)], heading=round(float(heading) % 360, 1),
                    size=list(game_models.size_as(kind, model) or size), district="")
        name = name or NAMES.get(kind, "")
        self.items.append(dict(item, name=name) if name else item)

    def plant(self, kind, x, y, heading=None, z=None):
        self.points.append([kind, self.dice.choice(keys_catalog.POINTS[kind]), round(float(x), 1), round(float(y), 1), round(float(self.z(x, y) if z is None else z), 2), round(float(self.dice.randrange(360) if heading is None else heading)) % 360])

    def prop(self, kind, x, y, heading=0, z=None):
        self.props.append([kind, self.dice.choice(keys_clutter.PROPS[kind][1]), round(float(x), 1), round(float(y), 1), round(float(self.z(x, y) if z is None else z), 2), round(float(heading)) % 360])

    def person(self, pose, role, x, y, z, heading, when, act=0):
        self.people.append([pose, role, round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(heading)) % 360, when, act])

    def animals(self, kind, x, y, z, count, spread, radius, speed, mode="circle", flat=False):
        self.wild.append(dict(kind=kind, model=kind, at=[round(float(x), 1), round(float(y), 1), round(float(z), 1)], count=count, spread=spread, radius=radius, speed=speed, mode=mode, flat=flat))


def planting(far):
    """Mangrove and scrub on the far keys, palms on the sand, and reef where it is shallow."""
    recipes = {"boca_grande": (3600, ("mangrove", "seagrape", "bush", "bush"), ("palm", "bush", "agave")), "marques": (5200, ("mangrove", "mangrove", "mangrove", "bush"), ("palm", "seagrape")), "sandy_light": (60, ("bush",), ("bush",))}
    for key, (wanted, inland, shore) in recipes.items():
        for x, y in ashore(far, key, wanted):
            z = far.z(x, y)
            if z > .75:
                far.plant(far.dice.choice(inland), x, y)
            elif z > .35 and far.dice.random() < .3:
                far.plant(far.dice.choice(shore), x, y)
    for patch in far.outer.patches:
        reef(far, patch)


def scatter(far, key, count):
    patch = far.outer[key]
    (w, h), (cx, cy) = patch["size_m"], patch["centre"]
    return [(cx + far.dice.uniform(-w / 2, w / 2), cy + far.dice.uniform(-h / 2, h / 2)) for _ in range(count)]


def ashore(far, key, count):
    """Random spots on the land of a patch."""
    patch = far.outer[key]
    rows, cols = np.nonzero(patch["height"] > .1)
    picks = [far.dice.randrange(len(rows)) for _ in range(count)]
    (w, h), (cx, cy), cell = patch["size_m"], patch["centre"], patch["cell"]
    return [(cx - w / 2 + (cols[i] + far.dice.random()) * cell, cy + h / 2 - (rows[i] + far.dice.random()) * cell) for i in picks]


def reef(far, patch):
    from keys_wildlife import bed_kind
    area = patch["size_m"][0] * patch["size_m"][1]
    dense = 260 if patch["key"].endswith("light") else 1100
    for x, y in scatter(far, patch["key"], int(area / dense)):
        kind = bed_kind(x, y, far.z(x, y), False, far.dice)
        in_moat = patch["key"] == "manor" and abs(x - patch["centre"][0]) < 84 and abs(y - patch["centre"][1]) < 72
        for _ in range(2 if kind and not in_moat else 0):
            px, py = x + far.dice.uniform(-3, 3), y + far.dice.uniform(-3, 3)
            if far.z(px, py) < -.8:
                far.plant(kind, px, py)


def lighthouses(far):
    for name, key, (dx, dy) in LIGHTS:
        x, y = far.outer[key]["centre"]
        far.put("reef_light", x + dx, y + dy, 20, round(far.z(x + dx, y + dy), 2) + 1.4, name)
        far.lights.append([round(x + dx, 1), round(y + dy, 1), round(far.z(x, y) + 1.4 + TYPES["reef_light"][0][2] - 3.1, 1)])


def raft_up(far, name, spot, heading, shuffle):
    """Pontoon boats tied side by side in two rows, stern to stern, with a bar and swimmers round them.
    The bar stays; the boats belong to the fleet and go home at night."""
    a, middle = math.radians(heading), np.array(spot)
    front, side = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
    boats = [("party_boat", middle + side * dx + front * dy, heading + (180 if dy == 0 else 0)) for dx, dy in CLUSTER]
    dice = random.Random(shuffle)          # its own, so that nothing placed before it can push these boats into each other
    boats += [(("boat", "party_boat", "boat", "gofast")[n % 4], middle + side * dx + front * dy, dice.randrange(360)) for n, (dx, dy) in enumerate(at_anchor(dice))]
    far.put("float_bar", *(middle + side * 24 + front * 3), heading, 0.0, "Floating bar")
    far.rafts.append(dict(name=name, tied=len(CLUSTER), boats=[(kind, tenths(at), round(turn % 360)) for kind, at, turn in boats]))
    swimmers(far, spot, side, front)
    for dx, dy in ((-8, 5), (0, -5), (0, 15), (8, 5), (24, 3)):
        far.lamps.append([*tenths(middle + side * dx + front * dy), 3.6])
    far.parties.append(dict(stand=tenths(middle - front * 2.6), look=tenths(middle + front * 9 + side * 7), at=[*tenths(middle + (0, 5)), .5], hours="sandbar"))
    far.animals("jet_ski", spot[0] + 30, spot[1] - 20, 0, 3, 9, 95, 11, flat=True)
    far.wild[-1]["when"] = "sandbar"


def tenths(p):
    return [round(float(v), 1) for v in p]


def at_anchor(dice, wanted=9, apart=15.0):
    """Spots for boats anchored on their own, clear of the raft and of each other."""
    out = []
    while len(out) < wanted:
        p = dice.uniform(-46, 46), dice.choice((-26, 34)) + dice.uniform(-8, 8)
        if all(math.dist(p, q) > apart for q in out):
            out.append(p)
    return out


def swimmers(far, spot, side, front):
    """People standing in the shallows and lying on floats."""
    for n in range(46):
        x, y = np.array(spot) + side * (24 + far.dice.gauss(0, 11)) + front * far.dice.gauss(3, 11)
        z = far.z(x, y)
        if -1.35 < z < -.5 and abs((np.array([x, y]) - spot) @ side) > 11 and math.dist((x, y), np.array(spot) + side * 24 + front * 3) > 3.4:
            far.person("stand", "beach", x, y, z, far.dice.randrange(360), "sandbar", 6 if n % 3 == 0 else 0)
    for n in range(12):
        x, y = np.array(spot) + side * far.dice.uniform(-26, 36) + front * far.dice.choice((-13, 24)) + front * far.dice.uniform(-3, 3)
        heading = far.dice.randrange(360)
        far.prop("pool_float", x, y, heading, .02)
        far.person("lie", "beach", x, y, .16, heading, "sandbar")


def dive_sites(far):
    """A marked buoy, a boat with its flag up, divers below and plenty of fish."""
    for n, (name, (x, y), below, heading) in enumerate(DIVES):
        if below and below != "blue":
            far.put(below, x, y, heading, far.z(x, y), name)
        far.put("dive_buoy", x + 14, y + 10, 0, 0.0, f"Dive site: {name}")
        far.sites.append(dict(name=name, at=[x + 22, y - 9], heading=40 * n))
        bed = max(far.z(x, y), -24)
        far.animals("diver", x, y, max(bed + 3.2, bed * .6), 4, 3, 9 if below != "blue" else 26, .7)
        far.wild[-1]["when"] = "diving"
        for kind, count, radius, speed in (("yellowtail", 40, 11, 1.4), ("grunt", 30, 6, .9), ("parrotfish", 6, 9, .9), ("damselfish", 24, 4, .7)):
            far.animals(kind, x + far.dice.uniform(-8, 8), y + far.dice.uniform(-8, 8), min(bed + far.dice.uniform(1, 4), -.8), count, 2.6, radius, speed)
        far.animals("sea_turtle", x, y, max(bed + 3, -5), 2, 4, 16, .9)
        far.animals("shark" if n % 2 else "eagle_ray", x, y, min(bed + 4, -2), 2, 5, 28, 2.0)
        for _ in range(70):
            px, py = x + far.dice.gauss(0, 15), y + far.dice.gauss(0, 15)
            if -30 < far.z(px, py) < -1.2:
                far.plant(far.dice.choice(("coral_fan", "coral_brain", "coral_staghorn", "sponge", "sea_rock")), px, py)


def life_out_there(far):
    """Birds over the keys, wading birds and iguanas on them."""
    for key, count in (("boca_grande", 40), ("marques", 70)):
        for x, y in scatter(far, key, count * 9)[:count * 9]:
            if .2 < far.z(x, y) < 1.7:
                far.animals(far.dice.choice(("heron", "pelican", "gull", "spoonbill", "iguana", "land_crab", "ibis")), x, y, far.z(x, y) + .01, 1, 2, 0, 0, "stay", True)
        cx, cy = far.outer[key]["centre"]
        for kind, radius, up in (("frigatebird", 130, 70), ("gull", 70, 24), ("pelican", 150, 14)):
            far.animals(kind, cx, cy, up, 7, 14, radius, 7, "fly")
    for _, key, _ in LIGHTS:
        cx, cy = far.outer[key]["centre"]
        far.animals("gull", cx, cy, 30, 8, 9, 34, 7, "fly")
    far.animals("dolphin", 3000, -700, -.45, 5, 6, 90, 5, "leap", True)
    far.animals("dolphin", 4700, 500, -.45, 6, 6, 110, 5, "leap", True)


def run(island):
    far = Far(island)
    manor_places.run(far)
    lighthouses(far)
    for party in PARTIES:
        raft_up(far, *party)
    dive_sites(far)
    deep_life.run(far)
    planting(far)
    life_out_there(far)
    return far


def merge(far, town, points):
    """Adds it all to the main island's lists."""
    life = town["life"]
    first = len(life["walk_lines"])
    life["walk_lines"] += far.lines
    life["walkers"] += [[w[0] + first, *w[1:]] for w in far.walkers]
    life["people"] += far.people
    life["wildlife"] += far.wild
    life["boats"] += far.rounds
    town["props"] += far.props
    points += far.points
    areas = [dict(name=p["title"], rings=far.outer.rings(p), around=[box(p)]) for p in far.outer.patches]
    areas += [dict(name=f"Dive site: {name}", rings=[], around=[[[x + sx * 45, y + sy * 45] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]]) for name, (x, y), _, _ in DIVES]
    areas += deep_life.names()
    return dict(lights=far.lights, parties=far.parties, areas=areas, lamps=far.lamps, search=far.search)


def box(patch):
    (w, h), (x, y) = patch["size_m"], patch["centre"]
    return [[x + sx * w * .36, y + sy * h * .36] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

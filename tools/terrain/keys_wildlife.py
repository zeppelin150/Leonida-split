"""Animals on land, in the air and in the sea round Cayo Hueso.

Each entry is a group: a kind, a model, a place, how many, how they spread out and how they move.
Models are from the index (crb_ birds, crc_ crustaceans, crf_ fish, crm_ mammals, crr_ reptiles).
There are no sea snakes in the real Atlantic and none in the index, so that one is ours.
"""
import random

import numpy as np
from shapely.geometry import Point
from shapely.prepared import prep

# kind: (model, groups, animals per group, spread, circle radius, speed, shallowest and deepest water, how far off the bottom)
SEA = {
    "yellowtail": ("crf_snapper_yellowtail_m_00", 46, (22, 46), 3.2, (8, 20), 1.6, (-16, -2.2), (.6, 4)),
    "grunt": ("crf_grunt_bluestriped_m_00", 40, (18, 40), 2.4, (4, 10), .9, (-12, -1.8), (.4, 1.6)),
    "damselfish": ("crf_damselfish_yellowtail_m_00", 36, (14, 30), 1.8, (2, 6), .8, (-12, -1.6), (.3, 1.2)),
    "parrotfish": ("crf_parrotfish_stoplight_m_00", 30, (3, 8), 2.6, (6, 14), 1.0, (-12, -1.8), (.4, 1.5)),
    "herring": ("crf_herring_threadatlantic_m_00", 18, (70, 120), 4.6, (14, 34), 2.6, (-18, -5), (2, 8)),
    "grouper": ("crf_grouper_goliathatlantic_m_00", 12, (1, 2), 2, (3, 8), .6, (-18, -6), (.6, 1.6)),
    "barracuda": ("crf_barracuda_great_m_00", 18, (1, 5), 3, (12, 28), 2.0, (-16, -2.5), (1, 4)),
    "shark": ("crf_shark_blacktip_m_00", 14, (1, 2), 5, (25, 60), 2.4, (-20, -4.5), (1.5, 6)),
    "hammerhead": ("crf_shark_hammerheadgreat_m_00", 5, (1, 1), 1, (40, 80), 2.6, (-20, -9), (2, 7)),
    "stingray": ("crf_stingray_atlantic_m_00", 18, (1, 3), 4, (6, 16), .9, (-9, -1.3), (.15, .4)),
    "eagle_ray": ("crf_ray_eaglespotted_m_00", 12, (2, 5), 5, (20, 45), 1.9, (-18, -4), (1.5, 5)),
    "sea_turtle": ("crr_turtle_seagreen_m_00", 18, (1, 2), 4, (12, 30), 1.0, (-14, -2), (.8, 4)),
    "sea_snake": ("cayo_sea_snake_01", 22, (1, 4), 3, (4, 12), .8, (-10, -1.2), (.2, 1.5)),
    "jellyfish": ("crf_jellyfish_moon_m_00", 16, (8, 20), 6, (3, 8), .25, (-18, -3), (1.5, 6)),
    "lobster": ("crc_lobster_spinycaribbean_m_00", 24, (2, 5), 2.0, (0, 0), 0, (-14, -2), (0, 0)),
}
# always at the surface: kind: (model, groups, count, spread, radius, speed, depth range)
SURFACE = {"dolphin": ("crm_dolphin_bottlenosecommon_m_00", 6, (3, 6), 6, (50, 110), 5.0, (-20, -6))}
MANATEES = ("crm_manatee_florida_m_00", 22, (2, 5), 5, (6, 16), .45)
# land kinds: (model, {district: how many})
LAND = {
    "iguana": ("crr_iguana_green_m_00", {"Old Town": 60, "Villa Bahama": 22, "Midtown": 36, "New Town": 34, "Livestock Island": 40, "Fort Zachary": 30, "Smothers Beach": 24, "Manatee Key": 26, "Sailor Key": 14,
                                         "Conch Cemetery": 14, "Cayo Hueso International": 30, "Merryweather Key": 24, "The Breakwater": 12, "Salt Ponds": 26}),
    "anole": ("crr_iguana_green_m_00", {"Old Town": 120, "Villa Bahama": 40, "Midtown": 60, "New Town": 40, "Livestock Island": 50, "Conch Cemetery": 20, "Manatee Key": 40, "Fort Zachary": 30}),
    "land_crab": ("crc_crab_landblue_m_00", {"Manatee Grove": 60, "Sailor Key": 20, "Pelican Key": 20, "Salt Ponds": 30, "South Beach": 12, "Sandbar Keys": 14}),
    "key_deer": ("crm_deer_whitetailed_f_00", {"Manatee Key": 14, "Sailor Key": 6, "Salt Ponds": 5}),
    "raccoon": ("crm_raccoon_northern_m_00", {"Manatee Key": 8, "Livestock Island": 8, "Fort Zachary": 6}),
    "cat": ("crm_cat_shorthairamerican_m_00", {"Old Town": 26, "Villa Bahama": 8, "Livestock Island": 12}),
    "dog": ("crm_dog_carolinastray_m_00", {"Livestock Island": 14, "Midtown": 8, "New Town": 8, "Smothers Beach": 5}),
    "crocodile": ("crr_crocodile_american_m_00", {"Salt Ponds": 7, "Manatee Grove": 9}),
    "tortoise": ("crr_tortoise_gopher_m_00", {"Manatee Key": 8, "Fort Zachary": 6}),
    "heron": ("crb_heron_bluegreat_m_00", {"Manatee Grove": 26, "Salt Ponds": 16, "Sailor Key": 8, "Pelican Key": 8}),
    "ibis": ("crb_ibis_whiteamerican_m_00", {"Salt Ponds": 34, "New Town": 20, "Cayo Hueso International": 24, "Fort Zachary": 12}),
    "spoonbill": ("crb_spoonbill_roseate_m_00", {"Salt Ponds": 18, "Manatee Grove": 22}),
    "gull": ("crb_gull_laughing_m_00", {"Smothers Beach": 70, "South Beach": 30, "The Harbor": 40, "Malady Square": 40, "Sandbar Keys": 40, "Livestock Island": 24}),
    "pelican": ("crb_pelican_browneastern_m_00", {"The Harbor": 18, "Malady Square": 18, "Livestock Island": 14, "Sandbar Keys": 16, "The Breakwater": 14}),
}
# birds in the air: (model, flocks, count, spread, radius, speed, height)
AIR = {"gull": ("crb_gull_laughing_m_00", 26, (4, 12), 9, (25, 70), 7, (12, 35)), "pelican": ("crb_pelican_browneastern_m_00", 14, (3, 7), 7, (60, 160), 8, (8, 26)),
       "vulture": ("crb_vulture_turkey_m_00", 8, (3, 7), 14, (30, 60), 6, (60, 110)), "frigatebird": ("crb_frigatebird_magnificent_m_00", 6, (2, 5), 16, (50, 120), 7, (50, 95))}


class Ark:
    def __init__(self, island):
        self.island, self.dice, self.out = island, random.Random("wildlife"), []
        self.w, self.h = island.size

    def depth(self, x, y):
        return self.island.ground(x, y)

    def group(self, kind, model, x, y, z, count, spread, radius, speed, mode, flat=False):
        self.out.append(dict(kind=kind, model=model, at=[round(float(v), 1) for v in (x, y, z)], count=count, spread=spread, radius=round(float(radius), 1), speed=speed, mode=mode, flat=flat))

    def water(self, low, high, radius, near=None, tries=900):
        """A spot whose whole circle lies in water of the right depth."""
        for _ in range(tries):
            if near:
                x, y = near[0] + self.dice.uniform(-near[2], near[2]), near[1] + self.dice.uniform(-near[2], near[2])
            else:
                x, y = self.dice.uniform(-self.w * .47, self.w * .47), self.dice.uniform(-self.h * .46, self.h * .46)
            ring = [self.depth(x + np.cos(a) * radius, y + np.sin(a) * radius) for a in np.arange(0, 6.28, .8)]
            if low <= self.depth(x, y) <= high and max(ring) < high * .55:
                return x, y, max(ring)
        return None


def shoal(ark, kind, near):
    """One group of a sea creature, near a wreck if there is room for it there."""
    model, _, count, spread, radius, speed, (low, high), off = SEA[kind]
    r = ark.dice.uniform(*radius)
    spot = near and ark.water(low, high, r, near, 120) or ark.water(low, high, r)
    if spot:
        x, y, shallow = spot
        floor = shallow if speed else ark.depth(x, y)
        ark.group(kind, model, x, y, min(floor + ark.dice.uniform(*off), -.5), ark.dice.randint(*count), spread, r, speed, "circle" if speed else "stay", kind in ("stingray", "lobster"))


def sea_life(ark, wrecks):
    """Half of every kind gathers round the wrecks, the rest anywhere it suits."""
    for kind, (_, groups, *_rest) in SEA.items():
        for n in range(groups):
            shoal(ark, kind, (*wrecks[n % len(wrecks)], 45) if n % 2 else None)
    for kind, (model, groups, count, spread, radius, speed, (low, high)) in SURFACE.items():
        for _ in range(groups):
            r = ark.dice.uniform(*radius)
            spot = ark.water(low, high, r)
            if spot:
                ark.group(kind, model, *spot[:2], -.45, ark.dice.randint(*count), spread, r, speed, "leap", True)


def manatees(ark):
    """Slow family groups in the mangrove channels and the bight, never in the open sea."""
    model, groups, count, spread, radius, speed = MANATEES
    for n in range(groups):
        r = ark.dice.uniform(*radius)
        near = (1620, 700, 330) if n < 17 else (-450, 300, 160)
        spot = ark.water(-6, -.75, r, near)
        if spot:
            ark.group("manatee", model, *spot[:2], max(ark.depth(*spot[:2]) + .5, -1.0) if n < 17 else -1.2, ark.dice.randint(*count), spread, r, speed, "circle", True)
            ark.out[-1]["deep"] = round(ark.depth(*spot[:2]), 1)


def free_ground(island, lot, p):
    return not (island.roads.contains(p) or lot.solid.hit(p.buffer(.5)) or lot.parked.hit(p.buffer(.4)))


def settle(ark, lot, kind, model, name, wanted):
    """Animals of one kind in one district."""
    dice, island = ark.dice, ark.island
    zone = island.districts[name].intersection(island.land)
    inside, (x0, y0, x1, y1) = prep(zone), zone.bounds
    for _ in range(wanted * 25):
        p = Point(dice.uniform(x0, x1), dice.uniform(y0, y1))
        if wanted > 0 and inside.contains(p) and free_ground(island, lot, p):
            flock = dice.randint(2, 6) if kind in ("ibis", "gull") else 1
            ark.group(kind, model, p.x, p.y, island.ground(p.x, p.y) + .01, flock, 2.0, .0, 0, "stay", True)
            wanted -= flock


def land_life(ark, lot):
    for kind, (model, homes) in LAND.items():
        for name, wanted in homes.items():
            settle(ark, lot, kind, model, name, wanted)


def sky(ark):
    dice = ark.dice
    for kind, (model, flocks, count, spread, radius, speed, height) in AIR.items():
        for _ in range(flocks):
            ark.group(kind, model, dice.uniform(-1700, 1800), dice.uniform(-900, 900), dice.uniform(*height), dice.randint(*count), spread, dice.uniform(*radius), speed, "fly")


def boats_and_aircraft(ark):
    """Things that go round in circles too: patrols, jet skis and a sightseeing plane."""
    dice = ark.dice
    for kind, model, groups, count, radius, speed in (("gofast", "squalo", 5, 1, (110, 190), 17), ("boat", "bombora", 9, 1, (60, 130), 8), ("jet_ski", "seashark", 8, 2, (35, 70), 12),):
        for _ in range(groups):
            r = dice.uniform(*radius)
            spot = ark.water(-20, -3.5, r)
            if spot:
                ark.group(kind, model, *spot[:2], 0, count, 9, r, speed, "circle", True)
    ark.group("valkyrie", "valkyrie", 330, 640, 85, 1, 0, 420, 32, "circle")
    ark.group("rescue_heli", "maverick", -1500, -500, 60, 1, 0, 330, 26, "circle")


def run(island, lot):
    ark = Ark(island)
    sunk = [i["pos"][:2] for i in island.items if i["type"].startswith("wreck_")]
    sea_life(ark, sunk)
    manatees(ark)
    land_life(ark, lot)
    sky(ark)
    boats_and_aircraft(ark)
    return ark.out


REEF = ("coral_fan", "coral_brain", "coral_staghorn", "sponge", "sea_rock", "coral_brain")


def bed_kind(x, y, z, by_wreck, dice):
    """What grows on this bit of seabed, or nothing."""
    if by_wreck:
        return dice.choice(REEF) if z < -.8 else None
    if not -13 < z < -.8:
        return None
    patch = np.sin(x * .021) * np.cos(y * .026) + np.sin(x * .007 + y * .011)
    return dice.choice(REEF) if patch > .25 else "seagrass"


def seabed(island, sunk, want=9000):
    """Reef on the shallow banks and round the wrecks, seagrass on the flats."""
    import keys_catalog
    dice, out = random.Random("seabed"), []
    w, h = island.size
    for n in range(want):
        cx, cy = sunk[n // 5 % len(sunk)]
        x, y = (cx + dice.gauss(0, 24), cy + dice.gauss(0, 24)) if n % 5 == 0 else (dice.uniform(-w * .48, w * .48), dice.uniform(-h * .47, h * .47))
        kind = bed_kind(x, y, island.ground(x, y), n % 5 == 0, dice)
        for _ in range(3 if kind else 0):
            px, py = x + dice.uniform(-3, 3), y + dice.uniform(-3, 3)
            ground = island.ground(px, py)
            if ground < -.8:
                out.append([kind, dice.choice(keys_catalog.POINTS[kind]), round(px, 1), round(py, 1), round(ground, 2), dice.randrange(360)])
    return out

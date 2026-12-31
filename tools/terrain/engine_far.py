"""What the engine needs to know about the far keys and the places for sale: viewpoints, lights, parties, prompts."""
import math


SPREADING = {"shade": 3.2, "mango": 2.6, "seagrape": 1.0, "mangrove": 1.0}


def spot(placed, kind, step, look, nth=0, **more):
    """A viewpoint measured from an object, in its own metres (across, toward its front)."""
    return near([i for i in placed["objects"] if i["type"] == kind][nth], step, look, **more)


def near(item, step, look, **more):
    a, (x, y, z) = math.radians(item["heading"]), item["pos"]

    def turn(across, ahead):
        return [round(x + math.cos(a) * across + math.sin(a) * ahead, 1), round(y - math.sin(a) * across + math.cos(a) * ahead, 1)]
    return dict(at=[*turn(*step), round(max(z, more.pop("up", z)), 2)], look=turn(*look), **more)


def clearance(view, things):
    """How close anything comes to the first part of a line of sight."""
    (ax, ay), (bx, by) = view["at"][:2], view["look"]
    line = [(ax + (bx - ax) * t / 12, ay + (by - ay) * t / 12) for t in range(10)]
    return min((math.dist(thing[:2], p) - thing[2] for thing in things for p in line), default=99)


def in_the_way(placed, item):
    """Cars and trees near a building, with how much more room than usual each needs."""
    things = [(*v["pos"][:2], 0) for v in placed["vehicles"]] + [(*p[2:4], SPREADING.get(p[0], 0)) for p in placed["points"] if p[0] != "street_light"]
    return [t for t in things if math.dist(t[:2], item["pos"][:2]) < max(45, item["size"][1] / 2 + 95)]


def open_view(placed, kind, name):
    return front_of(placed, next(i for i in placed["objects"] if i["type"] == kind), name)


def front_of(placed, item, name, backs=(9, 12, 15, 7), **more):
    """The spot across the street with the fewest cars and trees between it and the front door."""
    things, reach = in_the_way(placed, item), item["size"][1] / 2
    tries = [near(item, (across, reach + back), (across * .2, 2), name=name, **more) for back in backs for across in (2, -4, 6, -8, 10, -12)]
    return next((v for v in tries if clearance(v, things) > 3.4), max(tries, key=lambda v: clearance(v, things)))


def views(placed):
    """More places to stand, reached with the bracket keys."""
    yield dict(name="Hacienda Tapia", **spot(placed, "hacienda", (3, 62), (0, 0)))
    yield dict(name="Tapia's garden walk", **spot(placed, "belvedere", (-9, -8), (2, 6), pitch=.06))
    yield dict(name="Shark moat", **spot(placed, "moat", (86, 38), (66, 0), pitch=-.2))
    yield dict(name="Hacienda courtyard", **spot(placed, "hacienda", (-8, 2.4), (6, -7)))
    yield dict(name="Mile End Pier", **spot(placed, "mile_pier", (5.4, -84), (3, 0), up=2.1))
    yield dict(name="Compass rose", **spot(placed, "mile_pier", (-7.5, 53), (0, 65), up=2.1, pitch=-.3))
    for n, party in enumerate(placed["outer"]["parties"]):
        yield dict(name=("Boca Grande sandbar party", "Marqués lagoon party")[n], at=[*party["stand"], -.5], look=party["look"])
    yield dict(name="Working port", at=[-641, 616, 1.7], look=[-700, 640])
    yield dict(name="Dive dock", at=[-664, 502.4, 1.4], look=[-700, 490])
    yield dict(name="The Blue Hole", **spot(placed, "blue_hole", (6, -46), (0, 0), up=-10, pitch=-.55))
    yield dict(name="El Ojo", **spot(placed, "el_ojo", (4, -52), (0, 0), up=1.6))
    yield dict(name="The cave to the sea", at=[3726, -80, -42], look=[3738, -30], pitch=0)
    yield dict(name="Sandy Key Light", **spot(placed, "reef_light", (74, 14), (0, 0), up=1.0))
    yield dict(name="The Drowned Governor", **spot(placed, "sea_statue", (4, 11), (0, 0), pitch=.12))
    yield dict(name="The galleon", **spot(placed, "wreck_galleon", (-20, 22), (0, 0), nth=-1, pitch=-.05))
    for kind, name in (("bank", "Banco Guardia"), ("stash_house", "The stash house"), ("hideout", "The pickpockets' trailer"), ("owned_warehouse", "Warehouse for sale"), ("home_conch", "The Conch House"), ("home_modern", "Casa Salina")):
        if any(i["type"] == kind for i in placed["objects"]):
            yield open_view(placed, kind, name)


def extras(placed):
    """Merged into island.json."""
    outer = placed["outer"]
    return dict(beacons=outer["lights"], lake=outer.get("lake", []), search=outer["search"], lamps=outer["lamps"], parties=outer["parties"], owned=placed["owned"])

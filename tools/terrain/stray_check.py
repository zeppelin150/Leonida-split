"""Finds anything that was left standing in the open sea, off the main map and away from every other piece of ground.

It matters after the keys are moved about: a lighthouse or a dive site whose position wasn't
moved with them turns up here.
"""
from itertools import chain

import event_sea


def grounds(island):
    """The main map and every patch, as (middle, size)."""
    return [((0, 0), island.outer.main), *[(p["centre"], p["size_m"]) for p in island.outer.patches]]


def placed(data):
    """Buildings, plants, props, parked vehicles, people and animals: what each is, metres east, metres north."""
    for item in data["objects"]:
        yield item["type"], *item["pos"][:2]
    for vehicle in data["vehicles"]:
        yield "vehicle", *vehicle["pos"][:2]
    for things in (data["points"], data["props"], data["life"]["people"]):
        for thing in things:
            yield thing[0], *thing[2:4]
    for group in data["life"]["wildlife"]:
        yield group["kind"], *group["at"][:2]


def marked(data):
    """Lights, boat parties, blue holes and dive sites, the same way."""
    outer, events = data["outer"], data["events"]
    for key in ("lights", "lamps", "search"):
        for spot in outer[key]:
            yield key, *spot[:2]
    for party in outer["parties"]:
        yield "party", *party["at"][:2]
    for hole in events["holes"]:
        yield "blue hole", *hole[:2]
    for site in events["divers"]:
        yield site["name"], *site["at"][:2]


def lost(spots, boxes, spare=150.0):
    """Which of these (name, east, north) are more than a little way outside every box."""
    return [(name, round(x), round(y)) for name, x, y in spots if not any(abs(x - cx) < w / 2 + spare and abs(y - cy) < h / 2 + spare for (cx, cy), (w, h) in boxes)]


def strays(island, data):
    """Everything out of place. The sunk submarine is the one thing that is meant to lie out on the open floor."""
    x, y = event_sea.SUNK_SUB[:2]
    return [one for one in lost(chain(placed(data), marked(data)), grounds(island)) if one[1:] != (round(x), round(y))]

"""The places the player can buy: where the doors, signs, lifts and lamps are, worked out from each building.

The engine uses this for its prompts. In the game the same entries feed the property system in
src/leonida, which already handles price, income, upkeep and the deck workbench.
"""
import math

import kit_owned
from outer_types import NAMES, OWNED

ROOM_DEPTH = 7.0          # how far the grow room's floor is below the warehouse's
DEALS = {"owned_warehouse": dict(price=210000, income=1500, upkeep=400), "home_conch": dict(price=465000, income=0, upkeep=300), "home_modern": dict(price=890000, income=0, upkeep=650)}
# in the building's own metres: across, toward the street, up. door: middle, width, height
PLANS = {
    "owned_warehouse": dict(doors=[(-6, 9.9, .1, 5.0, 4.3), (5.6, 9.9, .1, 1.2, 2.4)], sign=(1.5, 12.2, 0), bench=(10.8, 3.6, .1), lamps=[(-6, 0, 6.2), (2, 5, 6.2), (9, -3, 6.2)]),
    "home_conch": dict(doors=[(0, 6.8, .6, 1.2, 2.2)], sign=(3.6, 11.4, 0), bench=(1.6, -8.5, .6), lamps=[(-2, 3, 3.1), (1, -5, 3.1), (-2, 3, 6.0)]),
    "home_modern": dict(doors=[(0, 4.4, .3, 1.8, 2.6)], sign=(6.5, 11, 0), bench=(-8, -8.3, .3), lamps=[(-5.4, 0, 3.2), (3.4, -3, 3.2), (8, -2, 3.2)]),
}


def world(item, spot):
    x, y, z = spot
    a = math.radians(item["heading"])
    px, py, pz = item["pos"]
    return [round(px + math.cos(a) * x + math.sin(a) * y, 2), round(py - math.sin(a) * x + math.cos(a) * y, 2), round(pz + z, 2)]


def entry(item):
    kind = item["type"]
    plan = PLANS[kind]
    return dict(key=kind, name=NAMES[kind], **DEALS[kind], heading=item["heading"], sign=world(item, plan["sign"]), workbench=world(item, plan["bench"]),
                doors=[dict(at=world(item, d[:3]), wide=d[3], tall=d[4]) for d in plan["doors"]], lamps=[world(item, lamp) for lamp in plan["lamps"]])


def basement(item):
    """The grow room as an object, and how to get to it."""
    x, y, z = item["pos"]
    room = dict(item, type="grow_room", model="cayo_grow_room_01", name="Grow room", pos=[x, y, round(z - ROOM_DEPTH, 2)], size=[24, 18, 3.6])
    lift = kit_owned.SHAFT
    link = dict(needs="owned_warehouse", label="the grow room", back="the warehouse", top=world(item, (*lift, .3)), bottom=world(room, (*lift, .2)))
    lamps = [world(room, (px, py, 2.4)) for px in (-1.6, 6.2) for py in (-4.5, 4.5)]
    return room, dict(link=link, lamps=lamps, dry=dict(at=world(room, (0, 0, 0)), reach=16.5, top=round(z - ROOM_DEPTH + 3.6, 2)))


def staff(room):
    """Growers at work under the lamps: [pose, role, x, y, z, heading, hours, act]."""
    out = []
    for x, y, turn in ((-1.65, -3, 90), (2.2, 2.5, 270), (6.1, -1, 90), (-8.1, -2.1, 0), (-1.65, 5, 270)):
        px, py, pz = world(room, (x, y, .02))
        out.append(["stand", "worker", px, py, pz, round(room["heading"] + turn) % 360, "always", 0])
    return out


def run(island, town):
    """Prompts for every owned place, and the room under the warehouse."""
    homes = {i["type"]: i for i in island.items if i["type"] in OWNED}
    out = dict(places=[entry(homes[k]) for k in OWNED if k in homes], links=[], dry=[], rooms=[])
    if "owned_warehouse" in homes:
        room, extra = basement(homes["owned_warehouse"])
        island.items.append(room)
        out.update(links=[extra["link"]], dry=[extra["dry"]], rooms=extra["lamps"])
        town["life"]["people"] += staff(room)
    return out

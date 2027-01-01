"""Where each event happens, who is in it and the ways they go, worked out from the finished island.

The engine plays these (tools/engine/godot/ev_*.gd). Everything is in metres from the island's
centre, east, north, up; headings are clockwise from north. The same numbers can feed the mod's
own scripts later.
"""
import math

import deep_holes
import event_crimes
import event_sea
import event_streets
import event_views
from event_ground import Ground, turned
from kit_dens import HEAD, SILL, WINDOWS
from kit_tapia import FLOOR, door_spots

PEOPLE = {"stand": {"robber": 3, "gangster": 6, "hoodie": 2, "passenger": 6, "medic": 2, "chemist": 1, "police": 3, "soldier": 3, "coastguard": 2, "worker": 4, "beach": 6, "tourist": 6, "local": 6, "crew": 3}, "sit": {"local": 3, "beach": 3}}
CARS = ("police_car", "van", "open_jeep", "sedan", "compact", "suv", "pickup")
CARGO = {"container_aft", "container_fwd", "feeder_fwd", "cargo_m", "coaster"}
ALSO = {"yacht", "dive_buoy", "dive_boat", "patrol_boat", "gofast", "boat", "party_boat", "lobster_boat", "valkyrie", "rescue_heli"}
LINKS = ("animal/commuter/0", "animal/business_jet/0", "animal/business_jet/1", "event/ride_jet/0", "event/ride_jet/1", "event/ride_jet/2", "event/ride_wing/0", "event/ride_cabin/0")          # see air_link.py
SECOND_LOOK = ("jumbo", "bank_front", "surfboard", "rod", "flat_door", "ak")          # broken, bitten or burnt ones


def titles():
    """Every mesh the events may ask for."""
    import fleet_types
    out = [f"person/{pose}/{role}/{look}" for pose, roles in PEOPLE.items() for role, count in roles.items() for look in range(count)]
    out += [f"car/{kind}/{look}" for kind in CARS for look in range(5)]
    out += [f"event/{kind}/0" for kind in ({*fleet_types.SHIPS, *fleet_types.PROPS} - CARGO) | ALSO]
    return sorted({*out, *(f"event/{kind}/1" for kind in SECOND_LOOK), "animal/hammerhead/0", "animal/martillo/0", "animal/shark/0", "animal/jet_ski/0", "animal/jet_ski/1", "air/pelican/0", "air/gull/0", "animal/diver/0", "animal/diver/1", "event/yacht/1", "event/yacht/9", "event/flat_door/2", *LINKS})


def doors(ground):
    """Leaves that swing open when someone comes near: hinge, heading when shut, which way they turn, and how close is near."""
    house = ground.item("hacienda")
    d = house["size"][1]
    out = [dict(title="event/door_leaf/0", at=ground.at(house, x, y, FLOOR), heading=house["heading"] + turn, swing=way * 82, reach=13.0) for x, y, turn, way in door_spots(d / 2 - 13, d / 2 - 5)]
    for kind, x, y, z, turn, look in (("stash_house", -.55, 17 / 2 - 2.72, .6, 0, 1), ("hideout", 5 / 2 - .7 - .06, .5, .75, 90, 2)):
        item = ground.item(kind)
        out.append(dict(title=f"event/flat_door/{look}", at=ground.at(item, x, y, z), heading=item["heading"] + turn, swing=-96, reach=4.5))
    return [dict(o, heading=round(o["heading"] % 360, 1)) for o in out]


def bank_pieces(item):
    """The bank's front, its street windows and its door, which the engine draws so that they can be broken."""
    front = item["size"][1] / 2
    panes = [dict(title="event/bank_pane/0", at=turned(item["pos"], item["heading"], (a + c) / 2, front - .27, SILL)) for a, c in WINDOWS]
    return dict(front=dict(at=item["pos"], heading=item["heading"]), panes=panes, door=dict(title="event/bank_door/0", at=turned(item["pos"], item["heading"], 0, front - .27, .12)), head=HEAD)


def run(island, town, water, points):
    ground = Ground(island, town)
    streets = event_streets.Streets(town["life"]["lanes"])
    out = dict(titles=titles(), doors=doors(ground), holes=[[*h["centre"], h["rim"]] for h in deep_holes.HOLES.values()])
    out["bank"] = dict(event_crimes.bank(ground, streets), **bank_pieces(ground.item("bank")))
    out["raid"] = event_crimes.raid(ground, streets)
    out["dealer"] = event_crimes.dealer(ground, streets)
    out["parties"] = event_crimes.house_parties(ground, streets)
    for party in out["parties"]:
        party["view"] = event_views.overlook(ground, points, party["music"], party["guests"]) or [party["music"][0], party["music"][1] - 14, party["music"][2] + 9]
    out["pickpockets"] = event_crimes.pickpockets(ground, streets)
    out.update(event_sea.run(ground, streets, water))
    wrong = check(out)
    if wrong:
        raise ValueError(f"no proper position for {wrong[:5]}")
    return out


def check(events):
    """Anything that isn't a number where one is needed, so that the build stops here and not in the engine."""
    bad = []

    def look(name, value):
        if isinstance(value, dict):
            [look(f"{name}.{k}", v) for k, v in value.items()]
        elif isinstance(value, (list, tuple)):
            [look(name, v) for v in value]
        elif isinstance(value, float) and not math.isfinite(value):
            bad.append(name)
    look("events", events)
    return bad

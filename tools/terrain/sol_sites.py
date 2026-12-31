"""Landmarks and set pieces on Islas del Sol that get their ground before anything else, placed by hand.

Spots are metres, most of them measured along and back from the old port's quay (sol_land.port) or
the runway (sol_land.airport). If a spot turns out to be a little too tight, the building shuffles
outward until it fits. Isla Rosa's are in rosa_sites.py.
"""
import math

import numpy as np
from shapely.geometry import Point

import rosa_sites
from sol_land import QUAY, RUNWAY, airport, heading, inland, port

HILL = inland(QUAY)          # away from the harbor
BAY = HILL + 180          # toward it
EAST, WEST = heading(QUAY), heading(QUAY) + 180
OCEAN = inland(RUNWAY)          # from the terminal toward the runway
TOWN = OCEAN + 180
RESORT = 166.0          # the way the resort's buildings face: the drive, with the harbor behind it
SQUARE = port(514, 111)
ROUNDS = [port(1000, 78), (1230.0, -2370.0)]          # the middles of the roundabouts

# kind, spot, heading, name
CITY = [
    ("parliament", port(514, 135), BAY, "Parliament"), ("parliament", port(543, 107), WEST, "The Senate"), ("parliament", port(485, 107), EAST, "The Law Courts"), ("libertador", SQUARE, BAY, "The Liberator"),
    ("bandstand", port(514, 42), HILL, "Bandstand"), ("cathedral", port(514, 185), BAY, "Catedral de los Náufragos"), ("gov_house", port(514, 352), BAY, "Government House"), ("water_tower", port(690, 350), BAY, "Water tower"),
    ("grand_hotel", port(4, 42), BAY, "El Colonial"), ("cruise_hall", port(150, 42), BAY, "Cruise hall"), ("straw_market", port(264, 46), HILL, "Mercado de Paja"), ("ticket_office", port(330, 27), BAY, "Island boat tickets"),
    ("fort_sol", (-1252, -2030), 350, "Fuerte San Telmo"), ("beach_club", (-1335, -1696), 10, "Beach club"),
    # the marina on the strait
    ("marina_office", (262, -1508), 90, "Marina del Sol"), ("big_bar", (260, -1560), 90, "El Nudo"), ("boat_shop", (256, -1694), 90, "Slipway"), ("boat_rack", (258, -1642), 90, ""), ("boat_rack", (258, -1622), 90, ""),
    # the point where the conch boats land
    ("conch_hill", (-1590, -1552), 0, "Conch hill"), ("bandstand", (-1678, -1580), 90, "The stage"), ("work", (-1660, -1478), 170, "Ice house"),
    ("fountain", ROUNDS[0], 0, ""), ("bandstand", (-1322, -1884), 330, "Park bandstand"),
    # hotels' own places on the sand
    ("beach_club", (-1812, -1800), 285, "Beach club"), ("beach_club", (-1900, -2080), 280, "Beach club"),
]
PARADISE = [
    ("sun_palace", (66, -852), RESORT, "Palacio del Sol"), ("casino", (-104, -893), RESORT + 2, "Casino Monte Sol"), ("water_temple", (212, -800), RESORT, "Templo del Agua"), ("lagoon_pool", (62, -778), RESORT, "Lagoon pool"),
    ("lagoon_pool", (150, -762), RESORT, "Adults' pool"), ("resort_wing", (-214, -906), 164, "Palacio del Sol, garden wing"), ("resort_wing", (262, -834), 160, "Palacio del Sol, ocean wing"),
    ("beach_club", (-30, -800), 346, "Beach club"), ("beach_club", (-330, -900), 344, "Beach club"), ("candy_light", (-686, -1098), 250, "Candy Light"), ("golf_club", (374, -814), 256, "Palm Grove Golf Club"), ("beach_club", (640, -668), 0, "Beach club"),
    ("clubhouse", (490, -874), 190, "Paraíso Yacht Club"), ("ticket_office", (332, -962), 100, "Water taxi"),
]
AIRPORT = [
    ("terminal", airport(120, -226), TOWN, "Islas del Sol International"), ("concourse", airport(45, -223), TOWN, ""), ("concourse", airport(195, -223), TOWN, ""), ("drop_off", airport(120, -243), TOWN, ""),
    ("tower", airport(262, -228), TOWN, "Control tower"), ("hangar", airport(-140, -212), OCEAN, ""), ("hangar", airport(-180, -212), OCEAN, ""), *[("small_hangar", airport(u, -210), OCEAN, "") for u in (-232, -262, -292, -322)],
    ("airport_office", airport(-362, -206), OCEAN, "Island hoppers"), ("cargo_shed", airport(-88, -216), TOWN, ""), *[("fuel_tank", airport(290 + x, -222 - y), 0, "") for x in (0, 8) for y in (0, 8)],
    *[("airliner", airport(u, -188), TOWN, "") for u in (56, 184)], *[("commuter", airport(u, -186), TOWN, "") for u in (106, 134)], *[("air_bridge", airport(u, -209), TOWN, "") for u in (42, 58, 182, 198)],
    *[("light_plane", airport(u, -170), OCEAN + 23, "") for u in (-230, -262, -300, -330)], *[("business_jet", airport(u, -168), OCEAN, "") for u in (-140, -180)],
    # the cargo dock on the strait, and what stands behind it
    ("container_yard", (1150, -2512), 280, "Container yard"), ("big_warehouse", (1216, -2496), 190, "Bonded store"), ("warehouse", (1284, -2508), 190, ""), ("warehouse", (1330, -2540), 190, ""),
    ("fuel_farm", (1500, -2518), 190, "Tank farm"), ("container_yard", (1566, -2528), 190, "Freight yard"), ("truck_yard", (1626, -2538), 190, ""), ("container_yard", (1690, -2546), 190, ""), ("fountain", ROUNDS[1], 0, ""),
    ("beach_club", (1700, -2098), 10, "Beach club"), ("beach_club", (2240, -2198), 10, "Beach club"),
]
SITES = [*CITY, *PARADISE, *AIRPORT, *rosa_sites.TOWN]
CLUBS = ("Ola Azul", "La Concha", "Playa Papi")          # a chain: the name goes with the model, which has it on the sign
AFLOAT = {"concrete_wreck", "stone_road", "sunk_plane"}
MAY_TOUCH = {"airliner", "commuter", "light_plane", "business_jet", "air_bridge", "drop_off", "terminal", "concourse", "hangar", "small_hangar", "cargo_shed", "airport_office", "tower", "fuel_tank"}
FIXED = {"rock_window": 0.0, "tide_pools": 0.0}          # stand at sea level wherever they are, over water or land
# ground nothing else may be built on: middle, heading, width, depth
OPEN = [(port(514, 113), BAY, 78, 60), (port(514, 186), BAY, 74, 58), (port(514, 330), BAY, 60, 74), (port(514, 40), BAY, 88, 58), (port(150, 40), BAY, 100, 64)]


def spots_near(x, y, reach):
    """The spot itself, then rings round it."""
    yield x, y
    for r in np.arange(4, reach + 1, 4.0):
        for a in np.arange(0, 2 * np.pi, .7):
            yield x + math.cos(a) * r, y + math.sin(a) * r


def free(island, kind, shape):
    if kind in MAY_TOUCH:
        return island.land.contains(shape) and not shape.intersects(island.roads) and island.clear(shape)
    return island.fits(shape, 1.0)


def settle(island, kind, x, y, turn, name="", reach=44.0, base=None):
    from populate import rectangle
    model = island.pick(kind, x, y)
    w, d, _ = island.size_of(kind, model)
    for px, py in spots_near(x, y, reach):
        shape = rectangle(px, py, turn, w, d)
        if kind in FIXED or free(island, kind, shape):
            z = FIXED.get(kind, lowest(island, shape, kind) if base is None else base)
            island.put(kind, px, py, turn % 360, model, shape, z)
            if name:
                island.items[-1]["name"] = CLUBS[int(model[-2:]) - 1] if kind == "beach_club" else name
            return True
    return False


def lowest(island, shape, kind):
    """Big things sit on the average of their corners, so that hills don't swallow or float them."""
    corners = [island.ground(*p) for p in list(shape.exterior.coords)[:4]]
    return float(np.mean([*corners, island.ground(*shape.centroid.coords[0])])) if kind not in MAY_TOUCH else island.ground(*shape.centroid.coords[0])


def place(island):
    """Puts every landmark down. Returns the ones that found no room."""
    from populate import rectangle
    missed = [(kind, name) for kind, (x, y), turn, name in SITES if not settle(island, kind, x, y, turn, name)]
    for (x, y), turn, w, d in OPEN:
        island.block(rectangle(x, y, turn, w, d))
    for spot in ROUNDS:
        island.block(Point(spot).buffer(24))
    return missed

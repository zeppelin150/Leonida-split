"""The working port on Fleming Key: two docks for the fishing fleet and one for the dive boats.

The breakwater harbor is for yachts, so the boats that earn a living are kept here, on the west
shore of the old navy key, outside the breakwater. No ships call here, so the water is only
dredged for small boats. The quiet east shore has the seaplane dock, where the plane to Isla Rosa
leaves from. Positions are metres from the island's centre, east then north.
"""
import random

import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union

DECK = .88          # puts the planks level with the quay
FISH_DOCKS, DIVE_DOCK, SECTIONS, SECTION = (640.0, 592.0), 500.0, 3, 24.4
FLOAT_DOCK, FLOAT = 540.0, (-481.0, 540.0, 0.0)          # how far north the seaplane dock is, and where the plane lies at its end: east, north, heading
YARDS = [(-656.0, 488.0, -599.0, 660.0), (-634.0, 452.0, -599.0, 488.0), (-591.0, 538.6, -521.0, 541.4)]          # the quay apron, the dive shop's yard, and the walk to the seaplane
# type, east, north, heading, name
BUILDINGS = [("fish", -617, 640, 270, "Fleming Key Fish House"), ("fish", -617, 612, 270, ""), ("work", -616, 586, 270, "Ice house"), ("boat_shelter", -619, 560, 270, "Net shed"),
             ("dive_shop", -627, 508, 270, "Bottom Time Divers"), ("shed", -636, 484, 270, "Compressor shed"), ("boat_rack", -618, 466, 270, ""),
             ("boat_shop", -566, 604, 270, "Slipway repairs"), ("storage_units", -566, 566, 270, ""), ("bar", -568, 520, 270, "The Bilge Pump"), ("work", -566, 484, 270, ""), ("trailer", -560, 452, 270, ""), ("trailer", -560, 440, 270, ""), ("ticket_office", -545, 531, 0, "Rosa Air")]
# kind, east, north, heading
PROPS = [*[("traps", x, y, 90 * (n % 2)) for n, (x, y) in enumerate(((-646, 654), (-644, 654), (-646, 651), (-644, 651), (-646, 648), (-645, 604), (-643, 604), (-645, 601), (-646, 578), (-644, 578), (-646, 575), (-606, 552), (-606, 549)))],
         *[("pallets", x, y, 20) for x, y in ((-646, 630), (-644, 627), (-604, 600), (-604, 597))], *[("crates", x, y, 70) for x, y in ((-645, 634), (-604, 640), (-604, 637), (-644, 588))],
         ("ice_box", -628, 621, 270), ("ice_box", -628, 619, 270), ("dumpster", -604, 625, 90), ("dumpster", -604, 575, 90), ("tyres", -628, 552, 0), ("outboards", -627, 549, 90), ("outboards", -627, 546, 90),
         *[("buoys", x, y, 0) for x, y in ((-647, 645), (-647, 597), (-644, 572), (-629, 556))], ("kayaks", -634, 494, 0), ("kayaks", -634, 491, 0), ("bench", -652, 516, 270), ("bench", -652, 508, 270), ("bench", -652, 524, 270),
         ("sandwich_board", -638, 505, 300), ("picnic_table", -642, 526, 0), ("picnic_table", -642, 532, 0), ("gas_pump", -653, 617, 270), ("gas_pump", -653, 614, 270), ("picnic_table", -576, 508, 0), ("picnic_table", -576, 532, 0), ("grill", -578, 536, 90), ("binbags", -575, 496, 0), ("laundry", -556, 446, 0),
         ("vending", -634, 516, 270), ("bike_rack", -603, 512, 90), ("chairs", -552, 452, 40), ("wreck_car", -548, 470, 30), ("boxes", -603, 565, 0)]
TRUCKS = [("truck", -607, 655, 90), ("truck", -607, 620, 180), ("pickup", -607, 545, 0), ("pickup", -607, 538, 0), ("van", -607, 531, 0), ("sedan", -607, 524, 0), ("pickup", -607, 480, 0), ("suv", -607, 473, 0), ("van", -580, 545, 180), ("pickup", -580, 498, 180),
          ("pickup", -580, 460, 0), ("compact", -580, 453, 0), ("boat_trailer", -552, 590, 90)]


def docks():
    """Every dock section and finger: kind, middle, heading."""
    out = []
    for y, shore in ((FISH_DOCKS[0], -656.5), (FISH_DOCKS[1], -658.2), (DIVE_DOCK, -661.0)):
        out += [("dock", shore - SECTION * (n + .5), y, 270) for n in range(SECTIONS)]
    out += [("dock", -520.6 + SECTION / 2, FLOAT_DOCK, 90), ("dock", -520.6 + SECTION + 1.7, FLOAT_DOCK, 0)]
    for k in range(5):
        for s in (1, -1):
            out.append(("finger", -676.0 - k * 12, DIVE_DOCK + s * 7.7, 0 if s > 0 else 180))
    return out


def berths():
    """Where each kind of boat lives: (east, north, heading). All lie stern to the dock, so none is shut in by another."""
    fish = [(-672.0 - k * 9.5, y - 12.0, 180) for y in FISH_DOCKS for k in range(4)]
    small = [(-690.0 - k * 7.0, FISH_DOCKS[0] + 7.8, 0) for k in range(4)]
    dive = [(-682.0 - k * 12, DIVE_DOCK + s * 9.2, 0 if s > 0 else 180) for k in range(4) for s in (1, -1)]
    return dict(shrimp_boat=fish, lobster_boat=small, dive_boat=dive)


class Port:
    def __init__(self, island, town):
        self.island, self.town, self.dice = island, town, random.Random("port")

    def put(self, kind, x, y, heading, base=None, name=""):
        from populate import rectangle
        model = self.island.snug(kind, x, y, heading, gap=.3)
        self.island.put(kind, x, y, heading, model, rectangle(x, y, heading, *self.island.size_of(kind, model)[:2]), base)
        if name:
            self.island.items[-1]["name"] = name

    def person(self, pose, role, x, y, z, heading, when, act=0):
        self.town["life"]["people"].append([pose, role, round(x, 2), round(y, 2), round(z, 2), round(heading) % 360, when, act])

    def prop(self, kind, x, y, heading, z=None):
        from keys_clutter import PROPS as KINDS
        self.town["props"].append([kind, self.dice.choice(KINDS[kind][1]), x, y, round(self.island.ground(x, y) if z is None else z, 2), heading % 360])


def reserve(island):
    """Keeps trees off the yard and the building plots."""
    from shapely.geometry import box
    from populate import rectangle
    plots = [rectangle(x, y, heading, *island.size_of(kind)[:2]).buffer(4) for kind, x, y, heading, _ in BUILDINGS]
    island.block(unary_union([*[box(*yard).buffer(1) for yard in YARDS], box(-584, 440, -544, 625), *plots]))


def paving(island):
    """The yard, in four-metre pieces that follow the ground."""
    out = []
    for x0, y0, x1, y1 in YARDS:
        for x in np.arange(x0, x1, 4.0):
            for y in np.arange(y0, y1, 4.0):
                corners = [(x, y), (min(x + 4, x1), y), (min(x + 4, x1), min(y + 4, y1)), (x, min(y + 4, y1))]
                if all(island.land.contains(Point(p)) for p in corners):
                    out.append([[round(float(a), 2), round(float(c), 2), round(island.ground(a, c) + .06, 2)] for a, c in corners])
    return ["path", out]


def waiting(port):
    """People about to go somewhere: divers at the dive dock, and passengers for the seaplane."""
    ground = port.island.ground
    for k in range(7):
        port.person("stand", ("tourist", "beach")[k % 2], -648.0 + k % 3 * 1.4, 509 + k * 1.3, ground(-648, 509) + .06, port.dice.randrange(360), "boarding")
    for k in range(5):
        port.person("stand", "beach", -668.0 - k * 11, DIVE_DOCK + port.dice.uniform(-.8, .8), DECK + .72, 270, "boarding")
    for x, y, role in ((-543, 537, "tourist"), (-530, 540.6, "tourist"), (-528, 539.4, "beach")):
        port.person("stand", role, x, y, ground(x, y) + .08, port.dice.randrange(360), "day")
    port.person("stand", "crew", -494, 536, DECK + .72, 90, "day")


def people(port):
    """Deckhands before dawn and in the evening, the fish house by day, and whoever is waiting for a ride."""
    ground = port.island.ground
    waiting(port)
    for x, y, heading in ((-628, 640, 270), (-648, 636, 300), (-649, 646, 250), (-627, 612, 270), (-651, 615, 200), (-650, 588, 270), (-647, 600, 40), (-606, 632, 90), (-606, 603, 80), (-577, 604, 270)):
        port.person("stand", "worker", x, y, ground(x, y) + .08, heading, "work")
    for y in FISH_DOCKS:
        for k in range(4):
            port.person("stand", port.dice.choice(("worker", "crew")), -664.0 - k * 17, y + port.dice.uniform(-.9, .9), DECK + .72, port.dice.randrange(360), "dockside")
    for x, y in ((-576, 508), (-576, 532)):
        for s in (1, -1):
            port.person("sit", "local", x + s * .75, y, ground(x, y) + .02, 90 if s < 0 else 270, "meals")


def lamps():
    return [[-500.0, FLOAT_DOCK, 4.4]] + [[-662.0 - k * 26, y, 4.4] for y in (*FISH_DOCKS, DIVE_DOCK) for k in range(3)] + [[-651.0 if y > 488 else -631.0, y, 6.0] for y in (468, 512, 566, 624, 654)]


def light_poles(port, points):
    from keys_scatter import point
    for y in (468, 512, 566, 624, 654):
        points.append(point(port.island, "street_light", -653.0 if y > 488 else -632.5, y, 90, port.dice))
    for x, y in ((-598, 536), (-632, 458), (-560, 535), (-558, 500), (-546, 610), (-548, 640), (-575, 660), (-610, 670), (-552, 575)):
        points.append(point(port.island, "palm", x, y, port.dice.randrange(360), port.dice))


def run(island, town, points):
    """Builds the port. Returns paving and lamps for the caller to merge."""
    port = Port(island, town)
    for kind, x, y, heading in docks():
        port.put(kind, x, y, heading, DECK)
    for kind, x, y, heading, name in BUILDINGS:
        port.put(kind, x, y, heading, None, name)
    for kind, x, y, heading in PROPS:
        port.prop(kind, x, y, heading)
    for y in FISH_DOCKS:
        for k in range(5):
            port.prop(("traps", "crates", "buoys")[k % 3], -668.0 - k * 13, y + (.9 if k % 2 else -.9), 90, DECK + .72)
    import keys_vehicles
    for kind, x, y, heading in TRUCKS:
        town["vehicles"].append(dict(type=kind, model=port.dice.choice(keys_vehicles.TYPES[kind][1]), pos=[x, y, round(island.ground(x, y) + .06, 2)], heading=heading, district="Fleming Key"))
    people(port)
    light_poles(port, points)
    return paving(island), lamps()

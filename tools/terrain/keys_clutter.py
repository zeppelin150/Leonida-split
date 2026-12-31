"""Street furniture, roadworks and the things people leave in their yards."""
import numpy as np
from shapely.geometry import Point

import keys_airport
import keys_vehicles as cars
from keys_groups import axes
from layout_cayo_third import at as spots


def named(stem, tails):
    return [f"prop_am_{stem}{t}" for t in tails.split()]


# type: (clear radius in metres, models)
PROPS = {
    "cone": (.3, named("roadcone_", "01a 01b 02a 02b")), "road_barrier": (.9, named("barrier_plastic_", "01a 02a 03a 04a")),
    "bin": (.45, named("bin_", "01a 01b 02a 03a 04a")), "dumpster": (1.2, named("dumpster_", "06a 07a 07b")),
    "bench": (.9, named("bench_", "01c 11a 25b")), "newsbox": (.35, named("newsbox_", "01a 01b")), "mailbox": (.4, named("mailbox_", "01a")),
    "home_mailbox": (.2, named("mailbox_res_", "01a 02a 03a 06a 07a 09a")), "hydrant": (.3, named("firehydrant_", "01a 02a")),
    "stop_sign": (.2, named("sign_stop_", "01a")), "utility_pole": (.3, named("utilitypole_", "01a 01b 02a 02b 02c")),
    "sandwich_board": (.45, named("sign_aframe_", "01a 02a boattours_01a cart_hire_01a cafe_deli_01a dirtyoar_01a")), "bike_rack": (1.2, named("bikerack_", "03a 03b")),
    "traps": (.9, named("lobster_boxes_", "01b 02b 03b")), "cooler": (.4, named("con_bag_player_fish_cooler_", "01a")), "chairs": (.8, named("chair_plastic_", "01a 02a 03a 04a")),
    "grill": (.5, named("bbq_", "01a 03a 05a 07a")), "outboards": (.8, named("outboard_rack_", "01a 02a")), "tyres": (.7, named("rub_tyre_pile_", "01a 05a 05b 05d")),
    "pallets": (.8, named("pallet_pile_", "01a")), "laundry": (1.8, named("laundry_pole_", "01a")), "bicycle": (.7, ["cruiser", "scorcher"]),
    "cafe_table": (1.05, named("table_", "parasol_02a picnic_02b")), "picnic_table": (1.1, named("table_picnic_", "01a 02a 03a 06a")), "bus_stop": (1.3, named("busstop_", "02a 04a")),
    "parking_meter": (.2, named("parking_meter_", "01a 03a")), "traffic_light": (.3, named("trafficlight_", "03b")), "fence_panel": (.1, named("fence_chainlink_", "02b 02c 08b")),
    "windsock": (.4, named("windsock_", "01a")), "runway_light": (.2, named("light_airport_taxiway_", "01a")), "kayaks": (1.4, ["prefab_am_kayak_rack_02a"]), "crates": (.9, named("crate_wood_", "03a 06a")),
    "concrete_barrier": (.9, named("barrier_concrete_", "03a 03b")), "sliding_gate": (1.0, named("gate_military_", "01a")), "binbags": (.7, named("binbag_", "03a 04a 05a 05b")), "boxes": (.8, named("", "clutter_boxes_13a clutter_boxes_15a clutter_boxes_18a rub_cardboard_14a")),
    "potted_plant": (.4, [f"veg_pot_{t}_01" for t in ("croton_med", "dracaena_med", "snakeplant_lrg", "avocado_sml")]), "surfboards": (1.1, named("surfboard_", "01a")), "vending": (.6, named("vending_", "soda_01a snacks_01a water_01a")), "trolley": (.5, named("cart_shopping_", "01a 02a")),
    "aircon": (.6, named("aircon_s_", "13a 14a")), "dish": (.4, named("satellite_dish_", "03b 03c")), "litter": (.6, named("rub_litter_", "01a 02a 02b 02c")), "fronds": (.8, [f"veg_debris_{t}" for t in ("palm_frond_01", "palm_frond_dead_01", "royal_palm_dead_03")]),
    "wreck_car": (2.5, named("wreck_", "sedan_emperor_01a compact_blista2_01a pickup_rancher_01a pickup_ganado_01a")), "buoys": (.3, named("buoy_decoration_", "01a 02a 03a 04a")),
    "bar_table": (.6, named("table_", "16a wood_05a barrel_01a")), "bar_stool": (.3, named("chair_stool_", "17b 27a 37a")), "lime_parasol": (1.2, named("parasol_", "07a 07h")),
    "pool_float": (1.2, named("inflatable_", "lilo_01a alligator_01a")), "planter": (.8, ["cayo_tiled_planter_01"]), "garden_light": (.2, named("garden_light_", "03a")), "gas_pump": (.5, named("gaspump_", "01a ron_01a globe_01a")), "ice_box": (.6, named("icebox_", "01a")), "chicken": (.2, ["crb_chicken_cubalaya_m_00", "crb_chicken_cubalaya_f_00"]),
}
SHOPS = {"Old Town", "Malady Square"}
YARD = {"Livestock Island": (.85, ["traps", "traps", "cooler", "chairs", "chairs", "grill", "outboards", "tyres", "pallets", "laundry", "bicycle", "bin", "binbags", "aircon", "dish", "boxes", "buoys", "buoys", "potted_plant", "wreck_car", "fronds", "litter"]),
        "The Harbor": (.8, ["crates", "pallets", "pallets", "crates", "traps", "outboards", "tyres", "ice_box", "dumpster", "boxes", "binbags", "buoys", "aircon", "litter"]),
        "Midtown": (.6, ["bin", "grill", "chairs", "bicycle", "laundry", "potted_plant", "aircon", "surfboards", "fronds", "dish"]), "New Town": (.55, ["bin", "grill", "chairs", "pallets", "aircon", "potted_plant", "boxes", "trolley", "fronds"]),
        "Old Town": (.6, ["bicycle", "bin", "chairs", "bicycle", "potted_plant", "potted_plant", "aircon", "surfboards", "buoys", "chicken"]), "Villa Bahama": (.6, ["bicycle", "chairs", "chicken", "bin", "potted_plant", "aircon", "fronds"]), "Merryweather Key": (.8, ["pallets", "tyres", "bin", "crates", "crates"]), "Coast Guard Station": (.9, ["buoys", "crates", "pallets", "bin", "outboards"]), "Malady Square": (.5, ["potted_plant", "bin", "bicycle", "binbags", "aircon"]),
        "Cayo Hueso International": (.6, ["potted_plant", "bin", "pallets"])}


class Clutter:
    def __init__(self, lot):
        self.lot, self.dice, self.out, self.wires = lot, lot.dice, [], []

    def put(self, kind, x, y, heading, z=None, on_road=False):
        island, shape = self.lot.island, Point(x, y).buffer(PROPS[kind][0])
        if self.lot.solid.hit(shape) or self.lot.parked.hit(shape) or self.lot.drives.hit(shape) or self.lot.walks.hit(shape) or not island.land.contains(shape):
            return False
        if not on_road and self.on_road(x, y):
            return False
        self.lot.parked.add(shape)
        z = island.ground(x, y) if z is None else z
        self.out.append([kind, self.dice.choice(PROPS[kind][1]), round(float(x), 1), round(float(y), 1), round(float(z), 2), round(float(heading)) % 360])
        return True

    def on_road(self, x, y):
        p = Point(x, y)
        return any(r["line"].distance(p) < r["width"] / 2 + .15 for r in self.lot.roads if r["box"][0] < x < r["box"][2] and r["box"][1] < y < r["box"][3])


def at(road, s, side, reach):
    """Beside a road: position, height, and the heading that faces it."""
    from populate import frontage
    x, y, heading = frontage(road["line"], float(s), side, reach)
    return x, y, heading, road["line3"].interpolate(float(s)).z


def furniture(c, road):
    """What stands on the sidewalk."""
    line, edge = road["line"], road["width"] / 2 + road["walk"] - .45
    for side in (1, -1):
        for s in np.arange(12, line.length - 9, 24):
            s = s + c.dice.uniform(-8, 8)
            x, y, heading, z = at(road, s, side, edge)
            c.put(sidewalk_kind(c, road, c.lot.island.district(x, y)), x, y, heading, z + .04)


def sidewalk_kind(c, road, district):
    if road["name"] == "Calle Hueso" or district in SHOPS and road["kind"] != "narrow":
        return c.dice.choice(["bin", "bench", "sandwich_board", "newsbox", "bike_rack", "sandwich_board", "mailbox", "parking_meter", "parking_meter", "parking_meter", "potted_plant", "potted_plant", "vending", "binbags", "litter"])
    return c.dice.choice(["bin", "bin", "home_mailbox", "home_mailbox", "hydrant", "bicycle", "litter", "fronds", "binbags"] + (["chicken"] if district in ("Old Town", "Villa Bahama") else ["bin"]))


def corners(c, road):
    """Stop signs where a small street meets another."""
    if road["kind"] not in ("street", "narrow") or road["line"].length < 45:
        return
    x, y, heading, z = at(road, road["line"].length - 9, 1, road["width"] / 2 + .6)
    c.put("stop_sign", x, y, heading - 90, z + .02)


def poles(c, road):
    """Utility poles down one side of the ordinary streets, with wires between them."""
    if road["kind"] not in ("street", "narrow", "avenue") or road["name"] in cars.NO_KERB:
        return
    last, side = None, -1 if int(road["pts"][0][0]) % 2 else 1
    for s in np.arange(14, road["line"].length - 6, 36):
        x, y, heading, z = at(road, s, side, road["width"] / 2 + road["walk"] + .35)
        here = c.put("utility_pole", x, y, heading, z)
        spot = [round(x, 1), round(y, 1), round(z, 2), round(heading)]
        if here and last:
            c.wires.append([last, spot])
        last = spot if here else None


def repairs(c, name, fraction):
    """One lane coned off, with a van inside."""
    pieces = sorted((r for r in c.lot.roads if r["name"] == name), key=lambda r: -r["line"].length)
    if not pieces:
        return
    road = pieces[int(fraction * min(3, len(pieces)))]
    middle, lane = road["line"].length / 2, road["width"] / 4
    for n in range(-3, 4):
        x, y, heading, z = at(road, middle + n * 3.2, 1, lane * (.15 if abs(n) < 3 else 1))
        c.put("cone", x, y, heading, z + .07, True)
    for n in (-12.5, 12.5):
        x, y, heading, z = at(road, middle + n, 1, lane)
        c.put("road_barrier", x, y, heading + 90, z + .07, True)
    x, y, heading, z = at(road, middle, 1, lane + .4)
    c.lot.park("van", x, y, heading + 90, z + .07, on_road=True)


def yard(c, item):
    share, kinds = YARD.get(item["district"], (0, ())) if item["type"] in cars.HOMES | cars.ROWS | {"flats", "raised_flats", "barracks"} else (0, ())
    front, side = axes(item["heading"])
    w, d, _ = item["size"]
    for _ in range(3):
        if c.dice.random() < share:
            kind = c.dice.choice(kinds)
            gap, along = PROPS[kind][0] + .35, c.dice.uniform(-.45, .45)
            x, y = c.dice.choice([(along * w, d / 2 + gap), (along * w, -d / 2 - gap), (w / 2 + gap, along * d), (-w / 2 - gap, along * d)])
            spot = np.array(item["pos"][:2]) + side * x + front * y
            c.put(kind, *spot, item["heading"] + c.dice.choice((0, 0, 90, 20)))


def boxes(roads):
    """Bounds of each road, to skip far ones quickly."""
    for road in roads:
        x0, y0, x1, y1 = road["line"].bounds
        road["box"] = (x0 - 14, y0 - 14, x1 + 14, y1 + 14)


def patios(c):
    """Tables and parasols in front of anywhere that serves food, on the sidewalk if need be."""
    for item in c.lot.island.items:
        if item["type"] in cars.EATING:
            front, side = axes(item["heading"])
            w, d, _ = item["size"]
            for back in (1.35, 3.8, 6.2):
                for x in np.arange(-w / 2 + 1.3, w / 2 - .6, 2.5):
                    if abs(x) > 1.4 and c.dice.random() < .8:
                        spot = np.array(item["pos"][:2]) + side * x + front * (d / 2 + back)
                        c.put("cafe_table", *spot, item["heading"] + c.dice.randrange(90))


def crossroads(roads):
    """Junctions where four or more main road ends meet: lists of (road, True at its far end)."""
    ends = {}
    for road in (r for r in roads if r["kind"] in ("avenue", "boulevard")):
        for tip, last in ((road["pts"][0], False), (road["pts"][-1], True)):
            ends.setdefault((round(tip[0]), round(tip[1])), []).append((road, last))
    return [legs for legs in ends.values() if len(legs) > 3]


def signals(c):
    """Traffic lights where four main roads meet."""
    for legs in crossroads(c.lot.roads):
        back = max(r["width"] for r, _ in legs) / 2 + 7
        for road, last in legs:
            if back < road["line"].length:
                x, y, heading, z = at(road, road["line"].length - back if last else back, 1 if last else -1, road["width"] / 2 + .7)
                c.put("traffic_light", x, y, heading, z + .03)


def airport(c):
    """Boundary fence, runway edge lights and a windsock."""
    metres = c.lot.island.metres
    for x, y, heading in keys_airport.fence_posts(metres):
        c.put("fence_panel", x, y, heading)
    for x, y in keys_airport.edge_lights(metres):
        c.put("runway_light", x, y, 0)
    x, y = metres(spots((1150, 692)))[0]
    c.put("windsock", x, y, 40)


def scatter(c):
    signals(c)
    for road in (r for r in c.lot.roads if r["kind"] not in ("highway", "lane")):
        corners(c, road)
        poles(c, road)
        furniture(c, road)
    for item in c.lot.island.items:
        yard(c, item)

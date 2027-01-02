"""Ships afloat and ships that sank: cruise ships, yachts, patrol boats, wrecks and the lost airliner.

Positions are metres from the island's centre, east then north. Floating things sit at sea level;
wrecks sit on the seabed wherever that is.
"""
TYPES = {
    "cruise_ship": ((27, 186, 44), "boat", ["po_01_cruise_mid_01_cln"]),            # built from the pieces of the one in Vice City's port
    "cruise_pier": ((14, 62, 3), "dock", ["cayo_cruise_pier_01"]),
    "mega_yacht": ((9.5, 48, 15), "boat", ["cayo_mega_yacht_01"]),
    "yacht": ((6.2, 27, 9), "boat", ["cayo_yacht_01", "cayo_yacht_02"]),
    "sailboat": ((4, 13, 17), "boat", ["marquis"]),
    "shrimp_boat": ((6.2, 20.7, 13.8), "boat", ["cayo_shrimp_boat_01"]),
    "patrol_boat": ((3.4, 12, 5), "boat", ["coastguard"]),
    "cutter": ((10.4, 64.2, 23), "boat", ["cayo_coastguard_cutter_01"]),
    "wreck_freighter": ((13, 72, 14), "wreck", ["cayo_wreck_freighter_01"]),
    "wreck_trawler": ((6, 19, 8), "wreck", ["sea_tr_05_ec_kentonwreck_loc4"]),
    "wreck_galleon": ((9, 32, 9), "wreck", ["sea_tr_05_ec_kentonwreck_loc2"]),
    "wreck_boat": ((3, 9, 3), "wreck", ["prop_am_wreck_boat_01a", "prop_am_wreck_boat_02a", "prop_am_wreck_boat_04a"]),
    "wreck_smuggler": ((12, 11, 3), "wreck", ["sea_tr_05_bermudasmallplane"]),
}
AFLOAT = {"cruise_ship", "cruise_pier", "mega_yacht", "yacht", "sailboat", "shrimp_boat", "patrol_boat", "cutter"}
WRECKS = {k for k in TYPES if k.startswith("wreck_")}

# Only what stays put: everything else comes and goes, and is in fleet_plan.py.
FLEET = [
    ("cruise_pier", -1667, -165, 270),
    ("sailboat", -1310, 225, 60), ("sailboat", -1290, 190, 75), ("sailboat", -1100, 85, 55), ("sailboat", -1420, 180, 40), ("sailboat", -1480, 620, 130), ("sailboat", -420, 260, 70),
    ("sailboat", -330, 330, 95), ("sailboat", -480, 380, 60), ("sailboat", 420, -900, 80), ("sailboat", 700, -960, 100),
    ("shrimp_boat", 1530, 60, 10), ("shrimp_boat", 960, 130, 180), ("shrimp_boat", 955, 40, 175),
    ("cutter", -1420, -448, 275),
]
CRUISE_BERTH = (-1713.0, -194.0)          # where the cruise ship lies when it's in (fleet_plan.py), north and south
# what sank, where, and how deep to look: name shown to the player
SUNK = [("wreck_freighter", -1900, 620, 40, "The Vandenbilt"), ("wreck_freighter", 700, 1130, 95, "SS Overdue"),
        ("wreck_galleon", 206, -1180, 70, "Nuestra Señora del Embargo"), ("wreck_galleon", -1520, -960, 15, "The Unlucky Strike"),
        ("wreck_trawler", 1830, -130, 200, "Shrimp Louis"), ("wreck_trawler", -300, 760, 310, "Net Loss"), ("wreck_trawler", -760, -980, 80, "The Second Mortgage"), ("wreck_trawler", 1300, 1090, 20, "Knot Today"),
        ("wreck_smuggler", 1330, -1010, 250, "Smuggler's plane"), ("wreck_smuggler", 1900, 420, 30, "Smuggler's plane"),
        ("wreck_boat", 860, 300, 120, ""), ("wreck_boat", -1425, -556, 75, ""), ("wreck_boat", 1420, 500, 160, ""),
        ("wreck_boat", -1980, 60, 45, ""), ("wreck_boat", 1230, -680, 95, "")]


def has_water(island, kind, shape, deep):
    if kind == "cruise_pier":
        return True
    return not shape.intersects(island.land) and (kind != "cruise_ship" or deep <= -6)


def launch(island):
    """Puts the fleet on the water and the wrecks on the seabed. Returns what wouldn't fit."""
    from populate import rectangle
    missed = []
    for kind, x, y, heading, *name in [*FLEET, *SUNK]:
        model = island.pick(kind, x, y)
        shape = rectangle(x, y, heading, *island.size_of(kind, model)[:2])
        deep = round(island.ground(x, y), 2)
        if not has_water(island, kind, shape, deep) or not island.clear(shape):
            missed.append((kind, x, y, deep))
            continue
        island.put(kind, x, y, heading, model, shape, 0.0 if kind in AFLOAT else deep)
        if any(name):
            island.items[-1]["name"] = name[0]
    return missed

"""Cayo Hueso International: terminal, concourses, planes, ground crew vehicles, lots and fence.

Same coordinates as layout_cayo_third.py, 2 m to the unit.
"""
import numpy as np
from shapely.geometry import LineString

from layout_cayo_third import RUNWAYS, at

TYPES = {
    "terminal": ((84, 24, 13), "airport", ["cayo_airport_terminal_01"]),
    "concourse": ((60, 13, 7), "airport", ["ap_07_nterminalc01_b_02"]),
    "air_bridge": ((3.6, 13, 5.6), "airport", ["cayo_airport_jet_bridge_01"]),
    "drop_off": ((64, 5, 5), "airport", ["cayo_airport_canopy_01"]),
    "cargo_shed": ((38, 22, 9), "airport", ["ap_03_warehouse"]),
    "airport_office": ((18, 12, 5), "airport", ["ap_03_office_shed"]),
    "airliner": ((29, 30, 9), "plane", ["jet2"]),
    "commuter": ((18, 16, 5), "plane", ["216cstreamer"]),
    "business_jet": ((14, 15, 5), "plane", ["shamal", "nimbus"]),
    "light_plane": ((11, 8, 3), "plane", ["mammatus", "duster", "dodo"]),
}
PLANES = ("airliner", "commuter", "business_jet", "light_plane")


def sets(kind, heading, *points):
    return [(kind, *at(p)[0], heading) for p in points]


PIECES = [
    *sets("terminal", 180, (1195, 804)), *sets("concourse", 180, (1158.5, 801), (1231.5, 801)), *sets("drop_off", 180, (1195, 813)),
    *sets("airliner", 180, (1167, 787), (1240.5, 787)), *sets("commuter", 180, (1188, 790), (1201, 790)),
    *sets("air_bridge", 180, (1152.2, 794.2), (1168.7, 794.2), (1225.7, 794.2), (1242.2, 794.2)),
    *sets("tower", 180, (1340, 806)), *sets("hangar", 0, (1108, 800), (1290, 800)), *sets("cargo_shed", 180, (1080, 802)), *sets("airport_office", 180, (1263, 808)),
    *sets("small_hangar", 180, (1012, 634), (1036, 634), (1060, 634), (1084, 634)), *sets("hangar", 180, (1114, 636), (1140, 636)),
    *sets("light_plane", 200, (1016, 652), (1026, 651), (1046, 652)), *sets("business_jet", 190, (1084, 652)),
    *sets("fuel_tank", 0, (1314, 800), (1318, 800), (1314, 804), (1318, 804)),
]
# lots between Terminal Dr and the beach road: centre, width and depth in metres, heading, fill, share of bays taken
LOTS = [(at((x, 834.6))[0], w, 33, 0, "cars", share) for x, w, share in ((1118, 80, .7), (1166, 84, .8), (1214, 84, .85), (1259, 74, .55))]
# working vehicles on the apron: kind, heading, spots
CREW = [("tug", 90, [(1160, 794.5), (1177, 794), (1234, 794.5), (1194.5, 794)]), ("baggage_cart", 90, [(1158.2, 794.5), (1156.4, 794.5), (1175.2, 794), (1232.2, 794.5), (1230.4, 794.5)]),
        ("fuel_truck", 0, [(1177.5, 784), (1251, 786), (1309, 806)]), ("shuttle", 270, [(1212, 794.5)]), ("truck", 180, [(1072, 811), (1075, 811), (1078, 811), (1084, 811), (1087, 811)])]
CURB = [("shuttle", 1176), ("shuttle", 1180.5), ("sedan", 1187), ("sedan", 1190.4), ("sedan", 1193.8), ("suv", 1199), ("van", 1206), ("shuttle", 1212)]
FENCE = [(1064, 812), (1000, 820), (902, 814), (896, 700), (906, 658), (984, 640), (998, 628), (1000, 624), (1152, 624), (1158, 652), (1300, 654), (1396, 680), (1432, 745), (1402, 806),
         (1350, 814)]


def fence_posts(metres, step=4.0):
    """Panel centres and headings along the airport's boundary."""
    line = LineString(metres(at(*FENCE)))
    for s in np.arange(step / 2, line.length, step):
        a, b, p = line.interpolate(s - 1), line.interpolate(s + 1), line.interpolate(s)
        yield p.x, p.y, float(np.degrees(np.arctan2(b.x - a.x, b.y - a.y))) + 90


def edge_lights(metres, step=60.0):
    for _, a, b, width in RUNWAYS:
        a, b = (np.array(p) for p in metres([a, b]))
        along = (b - a) / np.hypot(*(b - a))
        side = np.array([along[1], -along[0]]) * (width / 2 + 1.5)
        for s in np.arange(0, np.hypot(*(b - a)) + 1, step):
            for k in (1, -1):
                yield tuple(a + along * s + side * k)

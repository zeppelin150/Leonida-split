"""Cayo Hueso, third draft: Key West's layout with the best of the first draft.

Kept from the first draft, lifted from its traced shoreline (see STAMPS): the harbor
with its curling breakwater road, the Manatee, Sailor and Pelican keys on the highway,
and the sandy islets off the beach. The harbor and the keys are mirrored so they face
the way Key West does. The airport is new: two parallel runways on a filled point.

Points are pixels (2.00 m here) on the second draft's map, moved by at() onto a larger one.
"""
import layout_key_west as kw

SCALE = 2.00        # tighter than the 2.30 of the earlier drafts, to keep the island near its planned size
SIZE = (2130, 1236)
PAD = (160, 150)


def at(*points):
    return [(x + PAD[0], y + PAD[1]) for x, y in points]


def west(*points):
    """Key West coordinates, see layout_key_west."""
    return at(*[kw.px(*p) for p in points])


def moved(points, dx=0, dy=0):
    return [(x + PAD[0] + dx, y + PAD[1] + dy) for x, y in points]


def smaller(points, about, by=0.85):
    return [(about[0] + (x - about[0]) * by, about[1] + (y - about[1]) * by) for x, y in points]


def keys(*points):
    """First-draft pixels to the mirrored keys."""
    return at(*[(2485 - x, y - 65) for x, y in points])


# (source box in first-draft pixels, mirrored, top-left corner here, whole islands only)
STAMPS = [((948, 262, 1560, 500), True, at((40, 282))[0], False),
          ((525, 40, 1200, 300), True, at((1285, -25))[0], True),
          ((1040, 660, 1290, 880), False, at((1000, 868))[0], True),
          ((215, 735, 350, 815), False, at((1330, 940))[0], True)]

FLEMING, OCASO = (130, -40), (-125, 10)
LAND = {
    "main": at((222, 596), (150, 574), (84, 556), (66, 524), (130, 500), (240, 480), (345, 470), (440, 470), (560, 470), (640, 470), (652, 520))
    + west((787.5, 560.2), (785.5, 559.9), (784.4, 560.7), (784, 562.4), (782.5, 563.8), (779, 564.6), (775, 566.5), (770, 568.8),
           (765, 571.1), (759, 573.1), (754, 573.5), (750.6, 572.3), (749.6, 568))
    + at((1336, 500), (1360, 575), (1420, 628), (1482, 680), (1500, 745), (1484, 822), (1410, 874), (1200, 890), (1000, 892), (880, 888), (780, 880))
    + west((787, 545.6), (791, 545.5), (795, 545.2), (798.4, 545.3), (801, 544.4), (805, 544.2), (809, 545.4), (811.4, 547.2),
           (811.4, 549.8), (809.8, 551.6), (808.2, 552), (807.9, 554.6), (809.4, 555.4), (809.9, 557)),
    "resort": moved(kw.LAND["resort"], *OCASO), "wreckers": moved(kw.LAND["wreckers"], -110, -150),
    "fleming": smaller(moved(kw.LAND["fleming"], *FLEMING), at((609, 300))[0]),
    "officers": smaller(moved(kw.LAND["officers"]), west((773, 577))[0]), "working": moved(kw.LAND["working"]),
}
PONDS = [at((1180, 556), (1196, 520), (1250, 492), (1296, 500), (1300, 556), (1240, 574)),
         at((1060, 584), (1100, 556), (1150, 552), (1150, 584), (1104, 598))]
SAND = [west((811.2, 549.4), (811, 547.2), (808.6, 545.4), (805, 544.3)), west((797, 545.3), (791, 545.5), (787, 545.6)),
        at((780, 878), (880, 888), (1000, 892), (1200, 890), (1410, 874), (1484, 822), (1500, 745), (1482, 684)),
        moved(kw.pts((816.4, 563.4), (815.4, 561.5), (813.3, 561.9)), *OCASO)]
SHOALS = [(at((640, 330), (560, 60), (800, 0), (1300, 40), (1360, 300), (900, 400)), 0.7),
          (at((1290, 120), (1400, -40), (1700, -40), (1960, 0), (1960, 110), (1700, 170), (1620, 420), (1540, 560)), 0.7),
          (at((-160, 420), (-20, 400), (30, 480), (20, 570), (-60, 620), (-160, 600)), 0.5),
          (at((560, 900), (1100, 900), (1500, 880), (1560, 700), (1640, 900), (1480, 1040), (1000, 1070), (640, 960)), 0.65)]


def dredged(x0, y0, x1, y1, depth):
    return x0 + PAD[0], y0 + PAD[1], x1 + PAD[0], y1 + PAD[1], depth


HARBOURS = [dredged(130, 312, 500, 500, -7.0), dredged(170, 610, 246, 730, -8.0), dredged(640, 440, 756, 566, -4.0)]

ROADS = [
    ("Overseas Highway", "highway", at((1792, -152)) + keys((738, -5), (788, 58), (812, 112), (848, 155), (893, 188), (925, 235), (940, 290))
     + at((1526, 284), (1480, 316), (1400, 324), (1340, 326), (1285, 331))),
    ("North Rosenfelt Blvd", "boulevard", moved(kw.ROADS[1][2])),
    ("Dewey Ave", "boulevard", moved(kw.ROADS[2][2])),
    ("South Rosenfelt Blvd", "boulevard", at((1285, 331), (1306, 434), (1320, 525), (1350, 594), (1408, 642), (1455, 690), (1470, 745),
                                             (1453, 802), (1384, 839), (1200, 850), (1000, 850), (884, 846), (762, 828))),
    ("Flogger Ave", "avenue", moved(kw.ROADS[4][2][:-1]) + at((1306, 434))),
    ("Calle Hueso", "boulevard", at((261, 512)) + moved(kw.ROADS[5][2])),
    ("Blackhead St", "avenue", at((205, 526)) + moved(kw.ROADS[6][2])),
    ("Off-White St", "avenue", at((518, 479)) + moved(kw.ROADS[7][2])),
    ("Mile End Pier", "lane", moved(kw.ROADS[8][2])),
    ("South St", "avenue", moved(kw.ROADS[9][2])),
    ("Front St", "avenue", at((138, 519), (190, 528), (240, 519), (300, 506), (360, 496), (434, 490), (490, 482), (545, 474), (584, 462),
                              (600, 436), (602, 384))),
    ("Beaton St", "avenue", moved(kw.ROADS[11][2])),
    ("Palm Ave", "avenue", moved(kw.ROADS[12][2])),
    ("Kennel Dr", "avenue", moved(kw.ROADS[13][2])),
    ("First St", "avenue", moved(kw.ROADS[14][2][:2]) + at((874, 750), (884, 846))),
    ("Terminal Dr", "avenue", at((1070, 850), (1084, 824), (1180, 821), (1290, 823), (1306, 846))),
    ("Hangar Rd", "street", at((950, 612), (985, 622), (1040, 616), (1120, 616))),
    ("Harbor St", "avenue", at((640, 386), (570, 383), (510, 380), (480, 372))),
    ("Breakwater", "lane", at((480, 372), (460, 348), (435, 321), (400, 304), (340, 304), (270, 313), (210, 324))),
    ("Navy Rd", "street", at((602, 384), (608, 340), (609, 300), (609, 240), (609, 130))),
    ("Merryweather Rd", "street", moved(kw.ROADS[17][2][:2]) + at((931, 212))),
    ("Perimeter Rd", "lane", at((931, 212), (886, 222), (868, 198), (904, 168), (958, 141), (1008, 132), (1020, 156), (984, 188), (931, 212))),
    ("Cutter Pier", "lane", at((275, 702), (240, 706), (196, 712))),
    ("Fort Rd", "street", moved(kw.ROADS[18][2])),
    ("Livestock Rd", "avenue", at((1470, 317)) + moved(kw.ROADS[19][2][1:])),
    ("Shrimp Rd", "street", moved(kw.ROADS[20][2])),
    ("Manatee Key Rd", "lane", keys((812, 105), (766, 112), (722, 121), (690, 108), (640, 98), (596, 100))),
    ("Sailor Key Rd", "lane", keys((880, 180), (858, 192), (832, 212), (790, 217), (730, 214))),
    ("Pelican Key Rd", "lane", keys((880, 180), (906, 170), (940, 150))),
]

SAME = {d["name"]: d for d in kw.DISTRICTS}


def kept(name, dx=0, dy=0):
    return {**SAME[name], "area": moved(SAME[name]["area"], dx, dy)}


def area(name, kind, *points, grid=None):
    return dict(name=name, kind=kind, grid=grid, area=at(*points))


DISTRICTS = [
    *[kept(n) for n in ("Old Town", "Conch Cemetery", "Villa Bahama", "Fort Zachary", "New Town")],
    {**kept("Navy Annex"), "name": "Coast Guard Station", "kind": "industry"},
    {**kept("Officers Key"), "name": "Merryweather Key", "kind": "industry", "grid": None},
    area("Livestock Island", "industry", (1360, 222), (1660, 222), (1660, 580), (1360, 580), grid=(12, 96, 118, 0)),
    area("Malady Square", "marina", (40, 385), (190, 385), (250, 440), (345, 430), (345, 594), (280, 635), (200, 610), (40, 600)),
    area("The Harbor", "industry", (345, 430), (345, 594), (388, 569), (450, 545), (549, 524), (662, 505), (662, 320), (470, 320), (470, 400),
         grid=(-3, 100, 100, 0)),
    area("The Breakwater", "park", (110, 270), (470, 270), (470, 385), (110, 384)),
    dict(name="Midtown", kind="homes", grid=(32, 72, 108, 4),
         area=west((793.2, 561.8), (789, 562.4), (787, 559), (781, 561.4), (778.6, 562.5), (777, 555.6)) + at((884, 846), (762, 828))),
    area("Garrison Bight", "marina", (652, 520), (669, 570), (795, 533), (840, 509), (815, 447), (700, 440)),
    area("Salt Ponds", "nature", (863, 657), (1306, 434), (1320, 525), (1350, 594), (1408, 642), (1300, 632), (960, 600), (884, 640)),
    area("Cayo Hueso International", "airport", (863, 657), (960, 600), (1300, 632), (1408, 642), (1455, 690), (1470, 745), (1453, 802), (1384, 839), (1200, 850),
         (884, 846)),
    area("Smothers Beach", "beach", (762, 828), (884, 846), (1000, 850), (1200, 850), (1384, 839), (1453, 802), (1470, 745), (1455, 690), (1408, 642),
         (1350, 594), (1320, 525), (1380, 520), (1540, 660), (1540, 860), (1400, 925), (762, 925)),
    dict(name="South Beach", kind="beach", grid=None, area=west((799, 546.4), (791, 546.9)) + at((762, 828), (762, 925)) + west((799.6, 543))),
    kept("Fleming Navy Key", *FLEMING), kept("Cayo Ocaso", *OCASO), kept("Wreckers Key", -110, -150),
    dict(name="Manatee Key", kind="nature", grid=None, area=keys((525, 40), (775, 40), (775, 160), (525, 160))),
    dict(name="Sailor Key", kind="nature", grid=None, area=keys((625, 170), (870, 170), (870, 260), (625, 260))),
    dict(name="Pelican Key", kind="nature", grid=None, area=keys((888, 100), (1010, 100), (1010, 190), (888, 190))),
    area("Sandbar Keys", "beach", (1000, 905), (1500, 905), (1500, 1080), (1000, 1080)),
]

# name, centre-line ends, width in metres
RUNWAYS = [("Main runway", *at((916, 745), (1416, 745)), 46.0), ("Prop runway", *at((986, 672), (1286, 672)), 28.0)]
APRONS = [at((916, 704), (1416, 704), (1416, 713), (916, 713)),                                   # parallel taxiway
          *[at((x, 672), (x + 9, 672), (x + 9, 745), (x, 745)) for x in (986, 1138, 1277)],         # links
          at((916, 704), (925, 704), (925, 745), (916, 745)), at((1407, 704), (1416, 704), (1416, 745), (1407, 745)),
          at((1066, 768), (1324, 768), (1324, 812), (1066, 812)), at((1090, 745), (1100, 745), (1100, 770), (1090, 770)),
          at((1290, 745), (1300, 745), (1300, 770), (1290, 770)), at((1000, 628), (1150, 628), (1150, 662), (1000, 662)),
          at((1060, 660), (1070, 660), (1070, 674), (1060, 674))]
APRONS += [at((900, 183), (988, 144), (999, 167), (911, 206)), at((236, 650), (268, 650), (268, 676), (236, 676))]
HELIPADS = [*[(*at((x, y))[0], 11.0) for x, y in ((918, 189), (939, 180), (960, 170), (981, 161))], (*at((252, 663))[0], 11.0)]
PLATE = at((900, 652), (986, 624), (1300, 646), (1400, 672), (1432, 745), (1400, 806), (1200, 818), (900, 812))
ROUNDABOUTS = []
DECKS = {**kw.DECKS, "Breakwater": 2.4, "Cutter Pier": 2.7}
HILLS = [(*west((w, n))[0], r, m) for w, n, r, m in ((798, 555.8, 95, 3.6), (795, 551, 90, 1.4), (808.6, 548.6, 40, 4.6), (780, 558, 90, 1.0))]
HILLS.append((*keys((650, 95))[0], 45, 1.2))
LANDMARKS = [("Sunset pier", *at((84, 520))[0])] + [(n, *west((w, v))[0]) for n, w, v in kw.LANDMARKS[1:] if n.startswith("Mile")]
LANDMARKS += [("Merryweather flight line", *at((950, 175))[0]), ("Coast Guard cutter pier", *at((200, 712))[0]),
              ("Main runway, 1,000 m", *at((1370, 745))[0]), ("Prop runway, 600 m", *at((1225, 672))[0]), ("Player hangar", *at((1030, 640))[0])]

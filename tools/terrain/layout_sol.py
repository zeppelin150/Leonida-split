"""Islas del Sol: roads, districts and the airport's paving, in metres on the frames of sol_land.py.

The main roads are drawn here and make closed rings: round the city, round the airport's island,
round the resort. Isla Rosa has a file of its own. Neighborhood streets fill the ground between them (street_cells.py).
"""
from shapely.geometry import LineString

import layout_rosa
import roads
import street_cells
from sol_land import LAND, SANDS, airport, coral, pixels, port

MAIN = [
    # the old port and the ridge behind it
    ("Avenida de la Bahía", "avenue", [port(-60, 78), port(1000, 78)]),
    ("Calle Colina", "street", [port(-60, 294), port(1000, 294)]),
    ("Avenida Oeste", "avenue", [port(-60, 78), port(-60, 294), port(-60, 474), port(-60, 804), port(-60, 870)]),
    ("Avenida Centro", "boulevard", [port(1000, 78), port(1000, 294), port(1000, 474), port(1000, 700), port(1000, 860)]),
    ("Mirador", "street", [port(40, 294), port(74, 344), port(150, 380), port(260, 394), port(400, 400), port(520, 412), port(640, 408), port(760, 388), port(860, 356), port(920, 294)]),
    ("Calle de la Loma", "street", [port(-60, 474), port(1000, 474)]),
    ("Calle Cruz", "street", [port(224, 294), port(224, 392), port(224, 474)]),
    ("Cuesta Azul", "street", [port(776, 294), port(776, 386), port(776, 474)]),
    # round the city
    ("Avenida del Sol", "boulevard", [(-1430, -2400), (-1300, -2424), port(-60, 870), port(200, 866), port(500, 862), port(760, 858), port(1000, 860), (60, -2180), (110, -2060), (180, -1920), (205, -1780), (186, -1640), (182, -1520), (150, -1418), port(1240, 78)]),
    ("Paseo Marítimo", "boulevard", [port(-60, 78), (-1290, -1738), (-1430, -1750), (-1560, -1752), (-1660, -1800), (-1730, -1900), (-1800, -2020), (-1840, -2150), (-1800, -2270), (-1700, -2350), (-1570, -2390), (-1430, -2400)]),
    ("Vía Central", "avenue", [(-1430, -1750), (-1410, -1880), (-1370, -2040), (-1360, -2220), (-1350, -2416)]),
    ("Avenida Marina", "boulevard", [port(1000, 78), port(1120, 78), port(1240, 78)]),
    ("Summit Dr", "street", [(-1376, -2010), (-1480, -1960), (-1590, -1980), (-1680, -2070), (-1690, -2180), (-1610, -2260), (-1490, -2270), (-1357, -2230)]),
    ("Overlook", "lane", [(-1590, -1980), (-1600, -1890), (-1580, -1755)]),
    ("Camino de los Esteros", "lane", [port(100, 868), (-920, -2470), (-860, -2560), (-720, -2600), (-560, -2580), (-420, -2510), (-330, -2440), port(690, 859)]),
    # the long bridge, and round the airport's island
    ("Puente Largo", "avenue", [(60, -2180), (240, -2200), (560, -2250), (840, -2310), (1080, -2350), (1230, -2370)]),
    ("Avenida Coral", "avenue", [(1230, -2370), (1130, -2270), (1170, -2160), coral(0, 0), coral(300, 0), coral(700, 0), coral(1100, 0), coral(1330, 10), (2740, -2400), (2760, -2480), (2700, -2560), (2590, -2610), (2440, -2620)]),
    ("Avenida del Aeropuerto", "boulevard", [(1230, -2370), (1400, -2400), (1600, -2436), (1800, -2470), (2000, -2505), (2200, -2550), (2440, -2620)]),
    ("Terminal Loop", "avenue", [(2000, -2505), airport(-30, -330), airport(-46, -290), airport(0, -262), airport(120, -262), airport(240, -262), airport(286, -290), airport(270, -340), (2310, -2584)]),
    ("Calle Industrial", "street", [(1400, -2400), (1370, -2500), (1420, -2590), (1560, -2620), (1720, -2620), (1800, -2560), (1800, -2470)]),
    ("Muelle de Carga", "street", [(1096, -2352), (1066, -2440), (1086, -2536), (1180, -2588), (1290, -2596), (1384, -2552)]),
    # the conch shacks on the point
    ("Calle del Caracol", "street", [(-1540, -1752), (-1528, -1650), (-1544, -1552), (-1620, -1506), (-1696, -1524), (-1722, -1600), (-1706, -1700), (-1682, -1820)]),
    # the resort island
    ("Puente del Sol", "avenue", [port(1000, 78), port(1000, 0), port(996, -160), port(990, -330), (-250, -1010)]),
    ("Puente Paraíso", "avenue", [port(1240, 78), port(1240, 0), port(1236, -160), port(1230, -330), (4, -968)]),
    ("Paseo del Sol", "avenue", [(-250, -1010), (-400, -1052), (-520, -1076), (-610, -1086), (-650, -1050), (-600, -1006), (-500, -982), (-390, -966), (-250, -1010)]),
    ("Paseo Paraíso", "avenue", [(-250, -1010), (-120, -990), (4, -968), (160, -930), (300, -880)]),
    ("Paseo del Golf", "street", [(300, -880), (400, -852), (540, -836), (680, -840), (800, -818), (890, -772), (884, -720), (800, -704), (690, -712), (560, -730), (430, -752), (330, -800), (300, -880)]),
    *layout_rosa.MAIN,
]
# name, class, a spot inside the cell, the way it runs (degrees from north), gaps between streets each way, bend
GRIDS = [
    ("Islas del Sol City street", "street", port(500, 180), 350.67, (92, 72), 0),
    ("Centro street", "street", port(500, 640), 350.67, (106, 66), 0),
    ("Marina District street", "street", port(1100, 200), 350.67, (112, 78), 0),
    ("Coral Point street", "street", coral(500, 120), 10, (118, 92), 7),
    *layout_rosa.GRIDS,
]



def network():
    """Main roads and streets, as (name, class, line in metres)."""
    main = roads.snap_ends([(name, kind, roads.smooth(points)) for name, kind, points in MAIN])
    return main, street_cells.fill(main, GRIDS)


def beach(n, wide=46):
    """The strip along one of the beaches."""
    return list(LineString(SANDS[n][0]).buffer(wide, cap_style=2).exterior.coords)


# Later ones lie on top of earlier ones.
AREAS = [
    ("Los Esteros", "nature", [(-1700, -2360), (-1430, -2410), (-1350, -2430), port(-60, 885), port(1000, 875), (60, -2200), (340, -2200), (340, -2620), (-700, -2800), (-1500, -2760), (-2040, -2460), (-1850, -2290)]),
    ("Bayside District", "resort", [(-1440, -1560), (-1365, -1750), (-1376, -2010), (-1480, -1960), (-1590, -1980), (-1680, -2070), (-1690, -2180), (-1800, -2290), (-2040, -2460), (-2060, -2060), (-1850, -1580)]),
    ("Sunset Heights", "hills", [(-1376, -2010), (-1480, -1960), (-1590, -1980), (-1680, -2070), (-1690, -2180), (-1800, -2270), (-1700, -2350), (-1430, -2400), (-1350, -2416), (-1357, -2230)]),
    ("Parque del Fuerte", "park", [(-1430, -1750), port(-60, 78), port(-60, 870), (-1350, -2416), (-1360, -2220), (-1370, -2040), (-1410, -1880)]),
    ("Punta Caracol", "marina", [(-1860, -1380), (-1440, -1380), (-1440, -1700), (-1560, -1740), (-1700, -1790), (-1840, -1680)]),
    ("Islas del Sol City", "downtown", [port(-140, -20), port(1000, -20), port(1000, 294), port(-60, 294), port(-60, 100)]),
    ("La Loma", "hills", [port(-60, 294), port(1000, 294), port(1000, 474), port(-60, 474)]),
    ("Centro", "mixed", [port(-60, 474), port(1000, 474), port(1000, 860), port(-60, 870)]),
    ("Marina District", "marina", [port(1000, -20), port(1360, -20), (360, -1500), (350, -1900), (300, -2160), (60, -2190), port(1000, 860)]),
    ("Islas del Sol International", "airport", [(940, -2330), (1230, -2375), (1800, -2480), (2440, -2625), (2800, -2620), (2960, -2900), (2960, -3320), (2300, -3300), (1150, -3080)]),
    ("Coral Point", "homes", [(940, -2330), (1230, -2375), (1800, -2480), (2440, -2625), (2800, -2640), (2960, -2420), (2600, -2180), (1300, -1960), (940, -2060)]),
    ("Zona Industrial", "industry", [(960, -2350), (1100, -2360), (1400, -2400), (1800, -2470), (1800, -2560), (1720, -2620), (1560, -2620), (1180, -2620), (980, -2640)]),
    ("Isla Paraíso", "resort", [(-820, -1000), (-400, -780), (330, -590), (330, -1080), (-600, -1260), (-820, -1200)]),
    ("Palm Grove", "golf", [(330, -590), (800, -570), (1080, -760), (900, -920), (560, -1040), (330, -1080)]),
    *layout_rosa.AREAS,
    ("Playa del Sol", "beach", beach(0)), ("Playa Coral", "beach", beach(3)), ("Playa Paraíso", "beach", beach(5)),
    *[(title, "nature", LAND[key]) for title, key in (("La Salina", "salina"), ("Cayo Viejo", "viejo"), ("Cayo Contrabando", "contrabando"), ("Cayo Secreto", "secreto"), ("Pig Cay", "pigs"))],
]


def strip(u0, v0, u1, v1):
    """A rectangle of paving in the airport's frame."""
    return pixels([airport(u0, v0), airport(u1, v0), airport(u1, v1), airport(u0, v1)])


ROADS = [(name, kind, pixels(points)) for name, kind, points in MAIN]
STREETS = [(name, kind, pixels(line.coords)) for name, kind, line in network()[1]]
DISTRICTS = [dict(name=name, kind=kind, grid=None, provisional=True, area=pixels(points)) for name, kind, points in AREAS]
RUNWAYS = [("Main runway", *pixels([airport(-672, 0), airport(672, 0)]), 45.0)]
APRONS = [strip(-672, -148, 300, -132), strip(-672, -134, -650, -20), strip(276, -134, 298, -20), strip(-60, -134, -40, -20), strip(-30, -211, 300, -146), strip(-420, -186, -120, -146)]
ROUNDABOUTS = pixels([port(1000, 78), (1230, -2370)])
# bridges: the height of the deck, or how high it starts and how high it may climb
DECKS = {"Puente del Sol": (3.0, 13.0), "Puente Paraíso": (3.0, 13.0), "Puente Largo": (3.4, 15.0), "Camino Real": 10.5}

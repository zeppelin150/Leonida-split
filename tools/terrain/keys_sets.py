"""Hand-placed pieces for the bases and the airport on Cayo Hueso: (type, x, y, heading).

Same pixels as layout_cayo_third.py. Heading is in degrees clockwise from north and is the way
the front faces.
"""
from layout_cayo_third import at


def sets(kind, heading, *points):
    return [(kind, *at(p)[0], heading) for p in points]


PIECES = [
    *sets("terminal", 180, (1195, 806)), *sets("tower", 180, (1340, 806)),
    *sets("hangar", 0, (1108, 800), (1290, 800)),
    *sets("small_hangar", 180, (1012, 634), (1036, 634), (1060, 634), (1084, 634)),
    *sets("hangar", 180, (1114, 636), (1140, 636)),
    *sets("heli_hangar", 336, (924, 205), (944, 196), (964, 187)), *sets("office", 336, (985, 178)),
    *sets("guardhouse", 180, (938, 222)), *sets("office", 156, (930, 160)),
    *sets("coastguard", 270, (219, 630), (219, 644)), *sets("coastguard", 180, (238, 636), (252, 636), (252, 686), (252, 722)),
    *sets("coastguard_jetty", 270, (231, 692)),
    *sets("chapel", 56, (562, 606)), *sets("mausoleum", 56, (515, 612), (524, 606), (533, 600), (542, 594), (551, 588)),
]

# trailer courts on Livestock Island: centre, heading of the rows, columns, rows
COURTS = [(*at((1452, 375))[0], 348, 7, 4), (*at((1505, 420))[0], 348, 7, 3), (*at((1590, 345))[0], 348, 7, 3)]
# marina docks: a point on land behind the quay, the way the dock runs, and its length in sections
MARINAS = [(*at((285, 500))[0], 354, 4), (*at((335, 490))[0], 354, 4), (*at((385, 480))[0], 354, 3), (*at((505, 415))[0], 270, 2)]

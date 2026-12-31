"""Hand-placed pieces for the bases and the airport on Cayo Hueso: (type, x, y, heading).

Same pixels as layout_cayo_third.py. Heading is in degrees clockwise from north and is the way
the front faces.
"""
import keys_airport
import keys_base
import keys_pier
import keys_waterfront
from layout_cayo_third import at


def sets(kind, heading, *points):
    return [(kind, *at(p)[0], heading) for p in points]


PIECES = [
    *keys_airport.PIECES,
    *sets("heli_hangar", 336, (924, 205), (944, 196), (964, 187)), *sets("office", 336, (985, 178)),
    *sets("guardhouse", 180, (938, 222)), *sets("office", 156, (930, 160)),
    *sets("coastguard", 270, (219, 630), (219, 644)), *sets("coastguard", 180, (238, 636), (252, 636), (252, 686), (252, 722)),
    *sets("coastguard_jetty", 270, (231, 692)),
    *sets("chapel", 56, (562, 606)), *sets("mausoleum", 56, (515, 612), (524, 606), (533, 600), (542, 594), (551, 588)),
    *keys_base.PIECES, *keys_waterfront.STATION, *keys_waterfront.PIECES, *keys_pier.PIECES,
]

SPARE = {"small_hangar": 12.0}          # metres a building may be bigger than planned, where that's more than the usual 7
# marina docks: a point on land behind the quay, the way the dock runs, its length in sections, and what is moored
MARINAS = [(*at((212, 494))[0], 354, 3, "boat"), (*at((250, 499))[0], 354, 3, "boat"), (*at((285, 500))[0], 354, 4, "boat"), (*at((335, 490))[0], 354, 4, "boat"), (*at((385, 480))[0], 354, 3, "boat"), (*at((505, 415))[0], 270, 2, "boat"),
           *keys_base.MARINAS]

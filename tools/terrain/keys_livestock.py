"""Homes on Livestock Island: what working people live in where hurricanes come through.

Modelled on Stock Island. Trailers do badly in a storm, and the county won't let one that was
wrecked be replaced with another, so the island is a mix of three ages: old concrete-block
duplexes on the ground, newer small homes and flats raised on concrete posts, and one trailer
court that has survived, with bare slabs where trailers were lost. Models that start with
cayo_ls_ are ours to make.
"""
from layout_cayo_third import at

TYPES = {
    "duplex": ((16, 10, 4.2), "home", [f"cayo_ls_block_duplex_{n:02d}" for n in range(1, 5)]),
    "raised_home": ((8, 12, 8), "home", [f"cayo_ls_raised_home_{n:02d}" for n in range(1, 5)]),
    "raised_flats": ((36, 14, 13), "home", ["cayo_ls_raised_flats_01", "cayo_ls_raised_flats_02"]),
    "slab": ((5, 14, .4), "trailer", ["cayo_ls_empty_slab_01"]),
}
STREET = ([("raised_home", 9), ("stilt", 7), ("raised_shop", 2), ("raised_flats", 1), ("strip_shops", 3), ("duplex", 2), ("trailer", 1), ("work", 1), ("warehouse", 1), ("truck_yard", 1), ("boat_rack", 1)], 2.5, 2.5, 0.96, (0.3, 6.4))      # the last number is how many sit back far enough for a car out front
BEHIND = ([("raised_home", 7), ("stilt", 2), ("duplex", 1), ("trailer", 1)], 3.0, 0.8, 0.95)       # along the shared driveways, behind the houses on the street

TRAILERS = ["park_trailer", "park_trailer", "slab", "park_trailer", "trailer", "park_trailer", "wrecked_trailer", "park_trailer", "park_trailer", "slab", "park_trailer"]
# centre, heading of the rows, columns, rows, spacing across and between rows, what stands there in turn
COURTS = [(*at((1450, 378))[0], 348, 7, 4, 11, 24, TRAILERS), (*at((1505, 420))[0], 348, 6, 3, 10.5, 22, ["raised_home"]),
          (*at((1590, 345))[0], 348, 1, 2, 40, 34, ["raised_flats"])]

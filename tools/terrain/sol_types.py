"""Building and set-piece types for Islas del Sol: assumed size, colour group and model names.

There is no Bahamas in GTA VI to borrow from, so nearly all of these are our own (cayo_/sol_ names).
Homes, shops, boats and airport pieces that match Leonida's still use the game's names in keys_catalog.py. Isla Rosa's are in rosa_types.py.
"""
from rosa_types import TYPES as ROSA, ours

TOWN = {
    "island_shop": ((10, 14, 9), "shop", ours("arcade_shop", 10)), "island_row": ((28, 14, 9.5), "shop", ours("arcade_row", 8)),
    "island_house": ((11, 12, 6.6), "home", ours("clapboard_house", 12)), "island_cottage": ((7.5, 9, 5), "home", ours("clapboard_cottage", 10)),
    "island_villa": ((20, 24, 9.5), "home", ours("villa", 8)), "bank_tower": ((22, 20, 26), "civic", ours("offshore_bank", 4)),
    "bank_block": ((20, 18, 16), "civic", ours("offshore_office", 4)),
    "fry_shack": ((8, 8, 4.6), "food", ours("fry_shack", 8)), "conch_stand": ((3.6, 3.2, 3), "food", ours("conch_stand", 4)),
    "cabana": ((3, 3, 2.8), "beach", [f"sb_38_pool07_cabana_{n:02d}" for n in range(1, 7)]), "bungalow": ((10, 13, 8), "home", ours("overwater_villa", 5)),
}
CIVIC = {
    "parliament": ((26, 14, 12), "civic", ours("parliament", 3)), "libertador": ((5, 5, 8), "civic", ours("libertador_statue", 1)),
    "gov_house": ((38, 24, 15), "civic", ours("government_house", 1)), "cathedral": ((26, 48, 32), "civic", ours("cathedral", 1)),
    "straw_market": ((54, 26, 11), "shop", ours("straw_market", 1)), "fort_sol": ((46, 66, 13), "civic", ours("fort", 1)),
    "water_tower": ((11, 11, 38), "civic", ours("water_tower", 1)), "rum_house": ((38, 26, 14), "work", ours("rum_distillery", 1)),
    "cruise_hall": ((66, 24, 15), "civic", ours("cruise_hall", 1)), "candy_light": ((14, 16, 35), "civic", ours("candy_light", 1)),
    "golf_club": ((42, 26, 11), "civic", ours("golf_club", 1)), "junkanoo_hall": ((30, 20, 10), "civic", ours("junkanoo_hall", 1)),
}
RESORT = {
    "sun_palace": ((196, 62, 82), "hotel", ours("palacio_del_sol", 1)), "resort_wing": ((84, 24, 30), "hotel", ours("resort_wing", 3)),
    "casino": ((72, 54, 26), "civic", ours("casino", 1)), "water_temple": ((46, 46, 24), "civic", ours("water_temple", 1)),
    "grand_hotel": ((92, 38, 36), "hotel", ours("grand_hotel", 1)), "lagoon_pool": ((64, 44, 1), "civic", ours("lagoon_pool", 2)),
    "beach_club": ((28, 20, 8), "food", ours("beach_club", 3)),
}
SEA = {
    "concrete_wreck": ((15, 86, 14), "wreck", ours("concrete_ship", 1)), "stone_road": ((18, 92, 1), "wreck", ours("stone_road", 1)),
    "conch_hill": ((22, 22, 6), "civic", ours("conch_hill", 1)), "sunk_plane": ((33, 25, 7), "wreck", ours("sunk_cargo_plane", 1)),
    "pig_shelter": ((7, 5, 3), "civic", ours("pig_shelter", 1)), "golf_green": ((24, 20, 3), "civic", ours("golf_green", 3)),
}
NATURE = {
    "rock_window": ((34, 40, 10.4), "civic", ours("rock_bridge", 1)), "grotto": ((56, 46, 13), "civic", ours("swim_in_cave", 1)), "tide_pools": ((40, 24, 2.4), "civic", ours("tide_pools", 1)),
    "sea_cliff": ((15, 7, 11), "civic", ours("sea_cliff", 4)), "jetty_light": ((3, 3, 8), "civic", ours("jetty_light", 1)),
    "seaplane": ((15.5, 11, 4.2), "plane", ["dodo"]),          # the game's index has a plane by this name, which was a floatplane in GTA V
}
TYPES = {**TOWN, **CIVIC, **RESORT, **SEA, **NATURE, **ROSA}

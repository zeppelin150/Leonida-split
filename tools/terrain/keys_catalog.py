"""What fills the islands: the types of building, and which type goes where on Cayo Hueso.

Names come from the gta6-hash-database index (github.com/NotHGM/gta6-hash-database, MIT) and the
published lists of the real map (docs/gta6/real-map.md). Prefix ky_ is Rockstar's Leonida Keys, ap_
the airport, lo_rtrk_01 the Coast Guard base, tr_abi_02 Southwind, tr_abi_18 the base beside it,
tw10_ Port Gellhorn, tw4_ Capri and vk_ Gloriana Key.

Each type carries an assumed footprint: frontage, depth and height in metres. Cayo Hueso doesn't go
by it where the building is the game's own, because the true size is in game_models.json. It still
counts for the ones we have to make, and for all of Islas del Sol.
"""


import keys_airport
import keys_base
import keys_cast
import keys_grove
import keys_livestock
import keys_security
import keys_services
import keys_ships
import keys_pier
import keys_waterfront
import fleet_types
import outer_types
import sol_types
from keys_cast import numbered


# type: (assumed size, colour group). The models are in keys_cast.py
BUILDINGS = {
    "house": ((11, 12, 7), "home"), "cottage": ((8, 10, 5), "home"), "stilt": ((11, 11, 9), "home"), "flats": ((26, 15, 10), "home"), "floating": ((7, 12, 6), "home"),
    "trailer": ((5, 13, 4), "trailer"), "park_trailer": ((5, 14, 4), "trailer"), "wrecked_trailer": ((5, 14, 3), "trailer"),
    "shop": ((14, 13, 6), "shop"), "shop_row": ((28, 15, 7), "shop"), "supermarket": ((38, 28, 8), "shop"), "ticket_office": ((8, 6, 4), "shop"),
    "food": ((15, 14, 6), "food"), "bar": ((18, 15, 6), "food"), "big_bar": ((24, 18, 7), "food"), "hotel": ((38, 18, 13), "hotel"), "general": ((14, 13, 7), "general"),
    "work": ((22, 18, 8), "work"), "fish": ((20, 16, 7), "work"), "boat_rack": ((18, 10, 9), "work"), "shed": ((5, 5, 3), "work"), "boat_shop": ((24, 18, 8), "work"), "boathouse": ((22, 16, 8), "work"),
    "gas": ((24, 18, 6), "civic"), "church": ((14, 24, 13), "civic"), "chapel": ((9, 14, 8), "civic"), "mausoleum": ((5, 6, 4), "civic"), "fire": ((24, 20, 8), "civic"), "hospital": ((46, 30, 13), "civic"),
    "marina": ((26, 16, 7), "civic"), "clubhouse": ((30, 18, 8), "civic"), "marina_office": ((22, 14, 8), "civic"),
    "dock": ((3, 26, 1), "dock"), "finger": ((1.6, 11, 1), "dock"), "jetty": ((3, 26, 1), "dock"), "coastguard_jetty": ((6, 40, 1), "dock"), "boat": ((3.6, 9, 3), "boat"),
    "tower": ((10, 10, 26), "airport"), "hangar": ((28, 26, 10), "airport"), "small_hangar": ((20, 18, 7), "airport"),
    "heli_hangar": ((26, 22, 9), "base"), "office": ((22, 14, 8), "base"), "guardhouse": ((5, 5, 4), "base"), "coastguard": ((22, 15, 8), "base"), "lifeguard": ((4, 4, 4), "beach"),
}
# type: (assumed size, colour group, models)
TYPES = {
    **{kind: (size, look, keys_cast.MODELS[kind]) for kind, (size, look) in BUILDINGS.items()},
    **keys_base.TYPES, **keys_livestock.TYPES, **keys_services.TYPES, **keys_airport.TYPES, **keys_security.TYPES, **keys_ships.TYPES, **keys_waterfront.TYPES, **outer_types.TYPES, **keys_pier.TYPES, **fleet_types.TYPES, **sol_types.TYPES,
}

# trees and props are points: type -> models. Picked by their real size (game_props.json): no 30 m palms, no closed parasols
POINTS = {
    "palm": numbered("veg_tree_palm_coconut_", "med_02 med_04 sml_04 sml_05 sml_06 sml_07 sml_08 sml_09")
    + numbered("veg_tree_palm_sabal_", "med_01 med_02 med_bend_01 sml_01 sml_02"),
    "royal_palm": numbered("veg_tree_palm_royal_", "lrg_01 lrg_03 med_01 med_02 med_03 med_04"),
    "shade": numbered("veg_tree_", "gumbolimbo_med_ur_01 gumbolimbo_med_ur_02 mahogany_sml_01 mahogany_sml_ur_01 poinciana_med_01 poinciana_med_05 banyan_sml_01"),
    "mangrove": numbered("veg_tree_", "red_mangrove_lrg_01 red_mangrove_med_01 black_mangrove_med_01 black_mangrove_sml_01 button_mangrove_med_01"),
    "mango": keys_grove.MODELS["mango"],
    "banana": numbered("veg_tree_banana_", "med_02 sml_01"), "seagrape": numbered("veg_tree_seagrape_", "med_01 sml_01") + ["veg_bush_seagrape_low_01"],
    "bougainvillea": numbered("veg_bush_bougainvillea_", "lrg_01 lrg_02 lrg_03 med_01 med_02"), "hedge": numbered("veg_hedge_a_2m_", "01 02") + ["veg_hedge_b_2m_01"],
    "bush": numbered("veg_bush_", "croton_sml_01_grp oleander_pink_sml_01 oleander_white_sml_01 birdofparadise_med_01 fern_med_01 fern_med_02 philodendron_lrg_01 broad_01"),
    "agave": numbered("veg_bush_", "agave_lrg_01 agave_med_01 aloe_med_01"),
    "coral_fan": numbered("veg_coral_", "purpleseafan_01"), "coral_brain": numbered("veg_coral_", "groovedbrain_01 boulderstar_01"), "coral_staghorn": numbered("veg_coral_", "staghorn_01 elkhorn_01"),
    "sponge": numbered("veg_coral_", "pipesponge_01"), "sea_rock": ["cayo_sea_rock_01"], "seagrass": numbered("veg_seagrass_manatee_", "01 02"),
    "street_light": ["prop_am_streetlight_01a"],
    "lounger": numbered("prop_am_lounger_", "02b 08a 10a 16a 22a 23a"),
    "parasol": numbered("prop_am_parasol_", "beach_01a beach_02a solsisters_01a 12a"),
}

# What fills the lots along a street, by district: (type, weight), ... ; gap between lots;
# setback; share of lots built on. The rest stay as yards.
# Rockstar's own Keys have about 225 distinct building models for the whole chain, and Key Lento's
# built-up ground is about 0.7 km2, so roughly 300 buildings per km2 at most. Cayo Hueso is well past that
# on purpose: it is the one real town out here, and at street level anything thinner looks abandoned.
STREETS = {
    "Old Town": ([("house", 9), ("cottage", 2), ("general", 5), ("shop", 1)], 3.2, 1.8, 0.93),
    "Villa Bahama": ([("house", 8), ("cottage", 2), ("general", 2)], 4.0, 2.2, 0.90),
    "Midtown": ([("house", 7), ("cottage", 1), ("stilt", 2), ("flats", 1), ("general", 3)], 8.0, 4.0, 0.80, (0.4, 6.4)),
    "New Town": ([("house", 6), ("stilt", 4), ("general", 3), ("flats", 1), ("shop_row", 1), ("work", 1)], 9.0, 6.0, 0.72),
    "Livestock Island": keys_livestock.STREET,
    "The Harbor": keys_services.HARBOR,
    "Malady Square": ([("shop", 4), ("bar", 2), ("food", 2), ("general", 2), ("shop_row", 1)], 3.0, 2.0, 0.92),
    "Garrison Bight": ([("general", 1), ("boat_rack", 1)], 8.0, 4.0, 0.6),
}
# main streets override their district
MAIN_STREETS = {"Calle Hueso": ([("shop", 5), ("bar", 3), ("food", 3), ("general", 2), ("shop_row", 1)], 0.8, 0.4, 0.98),
                "Dewey Ave": ([("house", 5), ("general", 3), ("shop", 2), ("food", 1), ("flats", 1)], 4.0, 2.5, 0.90),
                "North Rosenfelt Blvd": ([("shop_row", 3), ("general", 3), ("food", 2), ("work", 1), ("shop", 2)], 20.0, 10.0, 0.62)}

# frontage in metres that suits a district: wider buildings go there only when nothing narrower does
WIDEST = {"Old Town": 14.5, "Villa Bahama": 14.5, "Malady Square": 17.0, "Livestock Island": 14.0}
SETBACK = {}          # extra room in front of some types, for steps that come down toward the street
GAPS = {}          # district -> smaller types to try where none of the usual ones fits
# small houses down a path behind the ones on the street, as in the real Old Town
BEHIND = {"Old Town": ([("cottage", 1)], 5.0, 17.0, 0.22), "Villa Bahama": ([("cottage", 1)], 5.0, 17.0, 0.15)}

# one-offs that get first choice of a lot: (type, district, road)
FIRST = [*outer_types.FIRST, *keys_services.FIRST, ("farm_stand", "Manatee Key", "Manatee Key Rd"), ("hospital", "New Town", "North Rosenfelt Blvd"), ("supermarket", "New Town", "North Rosenfelt Blvd"),
         ("supermarket", "New Town", "North Rosenfelt Blvd"), ("supermarket", "New Town", "Kennel Dr"),
         ("gas", "New Town", "North Rosenfelt Blvd"), ("gas", "Livestock Island", "Overseas Highway"), ("gas", "Midtown", "Dewey Ave"),
         ("hotel", "New Town", "North Rosenfelt Blvd"), ("hotel", "Malady Square", "Front St"),
         ("fire", "Old Town", "Beaton St"), ("church", "Midtown", "Dewey Ave"), ("church", "Livestock Island", "Livestock Rd"),
         ("marina", "The Harbor", "Front St"), ("marina_office", "The Harbor", "Harbor St"), ("boat_shop", "The Harbor", "Front St"),
         ("boathouse", "The Harbor", "Harbor St"), ("clubhouse", "Malady Square", "Front St"), ("ticket_office", "Malady Square", "Front St"),
         ("big_bar", "Malady Square", "Front St")]

# How each type gets made. The rest of the types are "kit": a few plain shells varied with paint,
# signs, awnings, air conditioners and yard clutter. "unique" buildings are in landmarks.py.
REPEATED = {"house", "cottage", "stilt", "trailer", "park_trailer", "wrecked_trailer", "flats", "shed", "floating", "small_hangar"}
AS_IS = {"gun_shop", *sol_types.TYPES, *fleet_types.TYPES, *outer_types.TYPES, *keys_pier.TYPES, *keys_security.TYPES, *keys_ships.TYPES, "fuel_farm", "big_warehouse", "police", "sheriff", "bus_depot", "warehouse", *keys_airport.TYPES, "gas", "church", "supermarket", "fire", "hospital", "marina", "clubhouse", "boat_shop", "boathouse", "marina_office", "ticket_office", "big_bar",
         "terminal", "tower", "hangar", "heli_hangar", "office", "guardhouse", "coastguard", "coastguard_jetty", "chapel", "mausoleum", "lifeguard",
         "jetty", "dock", "finger", "boat", *[k for k, t in keys_base.TYPES.items() if not t[2][0].startswith("cayo_")]}
OURS = {k for k, t in TYPES.items() if t[2][0].startswith("cayo_")}


def tier(kind):
    if kind == "unique" or kind in OURS:
        return "bespoke"
    return "repeated" if kind in REPEATED else "as_is" if kind in AS_IS else "kit"


# no model by a matching name turned up for these either
MISSING = ["cruise terminal", "helipad deck", "cemetery wall"]

"""GTA VI models used to fill Cayo Hueso, by type. Names only; nothing here is game data.

Names come from the gta6-hash-database index (github.com/NotHGM/gta6-hash-database, MIT),
rows it marks as found in the game files. Prefix ky_ is Rockstar's Leonida Keys, ap_ the
airport, lo_rtrk_01 the Coast Guard base, tw10_ Port Gellhorn, vk_ what looks like Gloriana Key
(it holds the stadium and the oceanarium) and fi_ a port island off Vice City. One-off story buildings are left out on purpose:
Jason's house, Cal's house, Brian's marina, Donnie's trailer.

SIZES ARE GUESSES. The index has no dimensions, so each type carries an assumed footprint
(frontage, depth, height in metres). Put measured sizes in a JSON file, {"model": [w, d, h]},
and pass it to populate.py to have every lot refitted.
"""


def numbered(stem, numbers, tail=""):
    return [f"{stem}{n}{tail}" for n in numbers.split()]


# type: (assumed size, colour group, models)
TYPES = {
    "house": ((11, 12, 7), "home", numbered("ky_34_house_", "01 02 03 04 05 08 10") + numbered("ky_40_house_", "01 02 03 04")
              + numbered("ky_41_house_", "01 02 03 04") + numbered("ky_36_house_", "01 02") + numbered("ky_38_house_", "01 02")
              + ["ky_29_house01", "ky_29_hex_house", "ky_29_cornerhouse", "ky_29b_house_white_01", "ky_43_house", "ky_43_house_01",
                 "ky_51_house01", "ky_51_house_c1", "ky_51_house_d001", "ky_51_green_house_02", "ky_27b_house_13"]),
    "cottage": ((8, 10, 5), "home", numbered("ky_29b_smallhouse_", "01 02 03 04") + ["ky_49_psychichouse", "ky_37_constrhouse", "ky_34_shophouse"]),
    "stilt": ((11, 11, 9), "home", numbered("ky_27b_housestilt_", "03 031") + ["ky_40_stilthouse_01", "ky_45_housestilt_033", "ky_47_housestilt_04",
              "ky_47_stilthouse_01", "ky_48_housestilt_03"]),
    "trailer": ((5, 13, 4), "trailer", numbered("ky_34_trailer_", "03 04 05 06 yellow") + ["ky_27_trailer_01", "ky_33_trailer_01", "ky_40_trailer_01",
                "ky_49_trailer_02", "ky_49_trailer_04", "ky_42_trailerhouse", "ky_35_housetrailer"]),
    "park_trailer": ((5, 14, 4), "trailer", numbered("tw10_09d_am_e_trailer", "01_cln 03_i_cln 03b_i_cln 04_cln 08_cln 15smlb_cln")
                     + numbered("tw10_09e_am_e_trailer", "02_cln 09_cln 14_cln") + numbered("tw10_05c_am_e_trailer", "06_cln 07_cln")
                     + ["tw10_09c_am_e_trailer05_cln", "tw10_09c_am_e_trailer12_cln", "tw10_10b_am_e_trailer10_i_cln", "tw10_07d_trailer_01", "tw10_07d_trailer_02",
                        "tw10_03_trailer_01", "tw10_01_trailer_02", "tw10_05c_trailer_13"]),
    "wrecked_trailer": ((5, 14, 3), "trailer", ["tw10_09e_destroyed_trailer_00", "tw10_09e_destroyed_trailer_01", "tw10_09d_trailer08_damaged"]),
    "flats": ((26, 15, 10), "home", numbered("ky_41_apartment_", "01 02")),
    "shop": ((14, 13, 6), "shop", ["ky_40_gift_shop", "ky_33_kite_shop", "ky_47_pawn_shop", "ky_50_shop_01", "ky_49_market", "ky_24_nautic_store",
             "ky_24_store_02", "ky_24_vet001", "ky_24_tiki_shop_a", "ky_37_scoober_shope", "ky_23_outfitters_01", "ky_47_architect", "ky_49_psychic",
             "ky_23_commercial_c001"]),
    "shop_row": ((28, 15, 7), "shop", ["ky_23_shops_02", "ky_34_main_shops", "ky_44_shops_structure", "ky_37_con_structure"]),
    "food": ((15, 14, 6), "food", ["ky_49_cafe", "ky_49_pizza", "ky_42_burger", "ky_44_shops_icecream", "ky_46_restaruant_01", "ky_39_senor_frijoles001",
             "ky_32b_juicebar"]),
    "bar": ((18, 15, 6), "food", ["ky_47_bar", "ky_51_bar_lorelei", "ky_39_big_chill_bar", "ky_39_sundowners001", "ky_29b_bd_shell_bar", "ky_50_tiki_01"]),
    "hotel": ((38, 18, 13), "hotel", ["ky_38_hotel", "ky_47_ky47_hotel", "ky_27b_shopk_hotel"]),
    "general": ((14, 13, 7), "general", numbered("ky_37_structures_", "00 01 03 07 08 10 11 12 13 017 018")
                + numbered("ky_45_structure_", "00 01 02 03 04 05 06 07 08 09 10 11") + numbered("ky_40_structure_", "00 01")
                + numbered("ky_27b_build_", "02 03 04 05 06 09 12 015 022 023") + numbered("ky_49_build_", "00 01 02 03 04 05 06 07 08 09 10 11")
                + numbered("ky_45_build_", "01 12 17 20 21") + numbered("ky_51_build_", "01 02 03 04") + numbered("ky_40_build_", "00 01 02 03")
                + numbered("ky_47_build_", "01 02 03") + numbered("ky_35_buildb_", "00 01 02 03") + numbered("ky_35_builda_", "02 03 05")
                + ["ky_23_building_008", "ky_23_building_05", "ky_24_building_06", "ky_27_build_17", "ky_27_build_18", "ky_29_build_19", "ky_34_building_01",
                   "ky_42_building_01", "ky_42_building_02", "ky_46_building_04", "ky_46_building_08", "ky_50_build_11", "ky_50_build_12"]),
    "work": ((22, 18, 8), "work", ["ky_41_warehouse", "ky_41_warehouse_01", "ky_24_building_07_wrhs", "ky_24_auto_shop", "ky_47_auto_trailer_shop", "ky_42_garage",
             "ky_42_garage_01", "ky_42_supply", "ky_49_storage", "ky_33_boat_garage", "ky_49_boat_shop", "ky_49_boat_shack", "ky_27_rundown_building_01",
             "ky_46_rundown", "ky_44_factorytower"]),
    "fish": ((20, 16, 7), "work", numbered("ky_42_fishhouse_", "01 02") + ["ky_51_fishing_club_bis001"]),
    "boat_rack": ((18, 10, 9), "work", ["vk_02_boatrack_01", "ky_23_boat_rack", "ky_32_marina_boat_rack", "ky_41_boat_racks", "ky_37_bigks_01_boatracka"]),
    "shed": ((5, 5, 3), "work", ["ky_33_shed_a", "ky_34_shed_02", "ky_50_shed_01", "ky_50_shed_03", "ky_51_shed_a", "ky_51_shed_b", "ky_32_shed"]),
    "gas": ((24, 18, 6), "civic", ["ky_28_gasstation_01"]),
    "church": ((14, 24, 13), "civic", ["ky_27_church", "ky_46_church"]),
    "supermarket": ((38, 28, 8), "shop", ["ky_46_supermarket", "ky_28_247_supermarket_01", "ky_37_bigks_01"]),
    "fire": ((24, 20, 8), "civic", ["ky_28b_fire_station"]),
    "hospital": ((46, 30, 13), "civic", ["ky_28b_hospital"]),
    "marina": ((26, 16, 7), "civic", ["ky_32_marina"]),
    "clubhouse": ((30, 18, 8), "civic", ["vk_02_clubhouse"]),
    "boat_shop": ((24, 18, 8), "work", ["vk_02_boatmodshop2"]),
    "boathouse": ((22, 16, 8), "work", ["vk_02_boathouse"]),
    "marina_office": ((22, 14, 8), "civic", ["fi_03_marinabuilding_01"]),
    "ticket_office": ((8, 6, 4), "shop", ["vk_02_ticket_office"]),
    "big_bar": ((24, 18, 7), "food", ["vk_02_bar_big"]),
    "dock": ((3, 26, 1), "dock", numbered("fi_03_jetty_", "a b c d")),
    "finger": ((1.6, 11, 1), "dock", numbered("fi_03_jetty_", "e f g")),
    "boat": ((3.6, 9, 3), "boat", ["prop_am_boat_covered_bombora_01a", "prop_am_boat_covered_lurepredator_01a", "prop_am_boat_covered_squalo_01a", "prop_am_boat_marquis_01b"]),
    "jetty": ((3, 26, 1), "dock", ["ky_32_marina_jetty", "ky_33_jetty_01", "ky_35_jetty_01", "ky_41_jetty", "ky_35_builda_jetty"] + numbered("ky_40_jetty_", "01 02 03 04 05")
              + numbered("ky_51_jetty", "002 003 004 005") + numbered("ky_29_pier_", "01 02 03 04")),
    "floating": ((7, 12, 6), "home", numbered("ky_33_floating_house_", "01 02 03 04 05 06") + ["ky_32b_houseboat_02", "ky_32b_yellow_hb"]),
    "terminal": ((62, 16, 10), "airport", ["ap_05_n_terminal_02"]),
    "tower": ((10, 10, 26), "airport", ["ap_09_tower"]),
    "hangar": ((28, 26, 10), "airport", ["ap_02_hangar_03", "ap_02_hangar_04", "ap_02b_hangar_01", "ap_02b_hangar_02", "ap_05_hangar_01", "ap_02h_hangar_05"]),
    "small_hangar": ((20, 18, 7), "airport", ["ky_33_hangar"]),
    "heli_hangar": ((26, 22, 9), "base", ["ap_02b_heli_hangar_01", "ap_12c_heli_hanger"]),
    "office": ((22, 14, 8), "base", ["ap_02h_office1", "lo_rtrk_02_office", "lo_rtrk_02_office002"]),
    "guardhouse": ((5, 5, 4), "base", ["ma_sps_02_guardhouse"]),
    "coastguard": ((22, 15, 8), "base", ["lo_rtrk_01_coastguard01"] + numbered("lo_rtrk_01_coastguard_", "02 03 04 07 009 10 011 012 13")),
    "coastguard_jetty": ((6, 40, 1), "dock", ["lo_rtrk_01_coastguard_jetty"]),
    "chapel": ((9, 14, 8), "civic", ["ma_sfm_15_cemetery_chapel"]),
    "mausoleum": ((5, 6, 4), "civic", numbered("ma_sfm_15_cemetery_mausoleum", "1 2 3")),
    "lifeguard": ((4, 4, 4), "beach", ["nb_06_lifeguardhut_01", "nb_16_lifeguardhut_01"]),
}

# trees and props are points: type -> models
POINTS = {
    "palm": numbered("veg_tree_palm_coconut_", "lrg_01 med_02 med_03 med_04 med_05 sml_04 sml_05 bend_lrg_01")
    + numbered("veg_tree_palm_sabal_", "lrg_01 med_01 med_02 med_03"),
    "royal_palm": numbered("veg_tree_palm_royal_", "lrg_01 lrg_02 lrg_03 med_01 med_02 med_03"),
    "shade": numbered("veg_tree_", "gumbolimbo_med_ur_01 gumbolimbo_sml_01 poinciana_med_01 poinciana_med_02 poinciana_med_03 banyan_med_01 banyan_sml_01"),
    "mangrove": numbered("veg_tree_", "red_mangrove_lrg_01 red_mangrove_med_01 black_mangrove_med_01 black_mangrove_sml_01 button_mangrove_med_01"),
    "street_light": ["prop_am_streetlight_01a"],
    "lounger": numbered("prop_am_lounger_", "01a 07a 11a 12a"),
    "parasol": numbered("prop_am_parasol_beach_", "01b 02b 03b 04b"),
}

# What fills the lots along a street, by district: (type, weight), ... ; gap between lots;
# setback; share of lots built on. The rest stay as yards.
# Rockstar's own Keys have about 225 distinct building models for the whole chain, and Key Lento's
# built-up ground is about 0.7 km2, so roughly 300 buildings per km2 at most. Old Town goes to about
# twice that because it is the one real town out here; everywhere else stays near Key Lento.
STREETS = {
    "Old Town": ([("house", 5), ("cottage", 2), ("general", 5), ("shop", 1)], 7.5, 3.0, 0.60),
    "Villa Bahama": ([("cottage", 2), ("house", 5), ("general", 2)], 10.0, 4.0, 0.52),
    "Midtown": ([("house", 6), ("stilt", 2), ("flats", 1), ("cottage", 1), ("general", 2)], 14.0, 6.0, 0.50),
    "New Town": ([("general", 5), ("stilt", 3), ("house", 3), ("flats", 1), ("shop_row", 1), ("work", 1)], 14.0, 8.0, 0.52),
    "Livestock Island": ([("park_trailer", 6), ("trailer", 3), ("work", 3), ("shed", 1), ("boat_rack", 1), ("cottage", 1)], 6.0, 4.0, 0.62),
    "The Harbor": ([("fish", 3), ("work", 5), ("general", 2), ("bar", 1), ("boat_rack", 1)], 13.0, 4.0, 0.62),
    "Malady Square": ([("shop", 4), ("bar", 2), ("food", 2), ("general", 2), ("shop_row", 1)], 7.0, 3.0, 0.72),
    "Garrison Bight": ([("general", 1), ("boat_rack", 1)], 8.0, 4.0, 0.6),
}
# main streets override their district
MAIN_STREETS = {"Calle Hueso": ([("shop", 5), ("bar", 3), ("food", 3), ("general", 2), ("shop_row", 1)], 2.5, 0.5, 0.92),
                "North Rosenfelt Blvd": ([("shop_row", 3), ("general", 3), ("food", 2), ("work", 1), ("shop", 2)], 20.0, 10.0, 0.62)}

# one-offs that get first choice of a lot: (type, district, road)
FIRST = [("hospital", "New Town", "North Rosenfelt Blvd"), ("supermarket", "New Town", "North Rosenfelt Blvd"),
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
AS_IS = {"gas", "church", "supermarket", "fire", "hospital", "marina", "clubhouse", "boat_shop", "boathouse", "marina_office", "ticket_office", "big_bar",
         "terminal", "tower", "hangar", "heli_hangar", "office", "guardhouse", "coastguard", "coastguard_jetty", "chapel", "mausoleum", "lifeguard",
         "jetty", "dock", "finger", "boat"}


def tier(kind):
    if kind == "unique":
        return "bespoke"
    return "repeated" if kind in REPEATED else "as_is" if kind in AS_IS else "kit"


# no model by a matching name turned up for these either
MISSING = ["cruise terminal", "helipad deck", "cemetery wall"]

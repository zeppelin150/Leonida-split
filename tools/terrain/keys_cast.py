"""Which of GTA VI's own buildings stand on Cayo Hueso, by type.

Every name here is on the real map, and its true size is in game_models.json. Leonida Keys come
first (ky_), then Southwind, the town nearest to our island (tr_abi_02_), and the base beside it
(tr_abi_18_); other places only fill gaps. Buildings the story owns are left out on purpose: Jason's
house, Cal's house, Brian's marina, Donnie's trailer, and anything the game shows wrecked or burnt.
"""


def numbered(stem, numbers, tail=""):
    return [f"{stem}{n}{tail}" for n in numbers.split()]


HOMES = {
    "house": numbered("ky_34_house_", "01b 02 03 03b 04 05 08 10") + numbered("ky_40_house_", "01 02 03 04") + numbered("ky_41_house_", "01 02 03 04")
    + numbered("ky_36_house_", "01 02") + numbered("ky_29b_smallhouse_", "01 02 03 04") + numbered("ky_51_", "house01 house_c1 house_d001 green_house_02")
    + numbered("tr_abi_02_house", "1a 2a 3a 4a 5a 6a 7a 9a 10a")
    + ["ky_38_house_01", "ky_45_house_green003_str", "ky_45_build_21", "ky_29_house01", "ky_29_hex_house", "ky_29b_house_white_01", "ky_43_house", "ky_43_house_01",
       "ky_27b_house_13", "ky_49_psychichouse", "ky_37_constrhouse", "ky_34_shophouse"],
    "cottage": numbered("ky_34_house_", "01 04b 07b") + numbered("ky_50_build_", "11 12")
    + ["ky_38_house_02", "ky_27_building_18", "ky_49_build_11", "ky_51_build_03", "ky_37_structure_001", "ky_45_structure_01", "ky_37_structures_12",
       "lo_afm_05_house_01", "tw4_11_house_04b_cln", "tw4_30_09_house", "tw10_10_house_03", "tw7_23_housea_08", "tw7_23_housea_10", "tr_mari_01_house_san_03", "ma_mar_03_cabin_01"],
    "stilt": numbered("ky_27b_housestilt_", "03 031") + ["ky_40_stilthouse_01", "ky_47_stilthouse_01", "ky_47_housestilt_04", "ky_48_housestilt_03"]
    + numbered("lo_slv_02_hc_stilthut_", "01 02 03 04 05 06 07 08") + ["vk_06_stilt_01", "vk_06_stilt_03"],
    "trailer": numbered("ky_34_trailer_", "03 04 05 06 yellow") + ["ky_27_trailer_01", "ky_49_trailer_02", "ky_49_trailer_04", "ky_42_trailerhouse", "ky_35_housetrailer"],
    "park_trailer": ["ky_27b_am_e_trailer05_cln", "ky_33_am_e_trailer08_cln", "ky_34_am_e_trailer07_cln", "ky_37_am_e_trailer06_cln", "ky_27b_am_e_trailer11b_cln", "ky_34_am_e_trailer12_cln",
                     "tw10_05c_am_e_trailer04_cln", "tw10_09e_am_e_trailer03_i_cln", "tw10_05c_am_e_trailer03b_i_cln", "tw10_05_trailer01", "tw10_03_trailer_01"],
    "wrecked_trailer": ["tw10_09d_trailer08_damaged", "tw10_09c_destroyed_trailer_00"],
    "flats": numbered("ky_41_apartment_", "01 02") + ["nb_lel_02e_apartment_14", "nb_lel_02e_apartment_11", "sn_36_apartment1"],
    "floating": numbered("ky_33_floating_house_", "01 02 03 04 05 06") + ["ky_32b_houseboat_02", "ky_32b_yellow_hb"],
    "shed": ["ky_33_shed_a", "ky_34_shed_02", "ky_51_shed_a", "ky_51_shed_b"],
}
TRADE = {
    "shop": ["ky_40_gift_shop", "ky_47_pawn_shop", "ky_50_shop_01", "ky_49_market", "ky_24_nautic_store", "ky_24_vet001", "ky_37_scoober_shope", "ky_23_outfitters_01", "ky_23_commercial_c001",
             "tr_abi_02_shop3a", "tw4_19_shopsgrey_01a", "tw4_19_shopswhite_h", "tw4_25_newshops_08", "tw4_26_store_2_structure", "tw4_30_01_shop", "tw4_30_shop_03", "sn_20_cornershop",
             "nb_nrb_01_shop_02b", "ma_mar_03_gladeshop", "lo_dhl_02_farmshop"],
    "shop_row": ["ky_44_shops_str_chiropracto", "ky_37_con_structure", "ky_33_kite_shop", "ky_47_architect", "ky_44_shops_structure", "tr_abi_02_shop2a"],
    "food": ["ky_49_cafe", "ky_49_pizza", "ky_42_burger", "ky_44_shops_icecream", "ky_46_restaruant_01", "ky_39_senor_frijoles001", "ky_32b_juicebar", "tw3_13_deli", "lo_orc_03_cafe",
             "vk_04_foodshack", "ss_16_fastfood", "ma_mar_05_diner"],
    "bar": ["ky_47_bar", "ky_39_sundowners001", "ky_29b_bd_shell_b", "tr_abi_02_bar1a", "nb_tpk_01_resort_bar", "tw10_11e_oyster_bar_str", "nb_54_hotel_bar"],
    "hotel": ["ky_47_ky47_hotel", "ky_38_hotel", "ky_27b_shopk_hotel", "tw7_11_motel"],
    "general": numbered("ky_37_structures_", "01 03 07 08 11 13") + numbered("ky_45_structure_", "02 03 05 06 07 08 09 10 11") + numbered("ky_40_structure_", "00 01")
    + numbered("ky_27b_build_", "05 12") + numbered("ky_49_build_", "01 05 06 07 08 09 10") + numbered("ky_45_build_", "01 12 17 20 structure") + numbered("ky_51_build_", "01 02 04")
    + numbered("ky_40_build_", "00 01 02 03") + numbered("ky_47_build_", "01 02 03") + numbered("ky_35_buildb_", "00 02 03 04") + numbered("ky_35_builda_", "02 03 05") + numbered("ky_41_build_", "00 01")
    + ["ky_23_bld_007", "ky_23_building_008", "ky_24_buidling_08", "ky_27b_04_structure", "ky_27_build_17", "ky_27_build_18", "ky_29_build_19", "ky_34_building_01", "ky_48_structure_02", "ky_32_build_04"],
    "work": ["ky_24_building_07_wrhs", "ky_24_auto_shop", "ky_47_auto_trailer_shop", "ky_42_garage", "ky_42_garage_01", "ky_42_supply", "ky_49_storage", "ky_49_boat_shack", "ky_27_rundown_building_01",
             "ky_46_rundown", "tr_abi_02_storagea"],
    "fish": numbered("ky_42_fishhouse_", "01 02") + ["ky_51_fishing_club_bis001"] + numbered("tw10_11c_fishyard_", "13 03 14_2 09"),
    "supermarket": ["ky_46_building_04", "ky_46_supermarket", "tw2_12_supermarket"],
    "gas": ["ky_37_gaz_02", "ky_27_gs", "tr_abi_02_gas_stationa", "tr_sby_01_gasstation"],
    "big_bar": ["ky_39_big_chill_bar"],
    "ticket_office": ["vk_02_ticket_office", "nb_12_kiosk"],
}
CIVIC = {
    "church": ["ky_27_church", "ky_46_church", "fh_shl_01_church"], "chapel": ["ma_sfm_15_cemetery_chapel"], "mausoleum": numbered("ma_sfm_15_cemetery_mausoleum", "1 2 3"),
    "fire": ["ky_28b_fire_station", "fh_shl_06_firestation"], "hospital": ["ky_28b_hospital"], "lifeguard": ["nb_16_lifeguardhut_01", "sb_24_lifeguardhut_01", "nb_06_lifeguardhut_pr"],
    "coastguard": numbered("lo_rtrk_01_coastguard_", "07 009 03 04"), "office": numbered("tr_abi_18_building_", "29 18"), "guardhouse": ["ma_sps_02_guardhouse"],
}
HARBOR = {
    "marina": ["ky_32_marina"], "clubhouse": ["tw10_08_clubhouse"], "marina_office": ["tw7_22_marina_01_part1"], "boathouse": ["tw7_04_boat_hangar"], "boat_shop": ["ky_40_boat_shop", "ky_49_boat_shop"],
    "boat_rack": ["ky_23_boat_rack", "sn_03_boatracks_02", "ky_32_marina_boat_rack"], "dock": ["ky_51_jetty005"], "finger": ["nb_tpk_01_marina_pier"],
    "jetty": ["ky_35_builda_jetty", "ky_51_jetty005", "ky_51_jetty004", "ky_51_jetty002", "tw7_21_jetty"], "coastguard_jetty": ["tw7_04_pier"],
    "boat": ["prop_am_boat_covered_bombora_01a", "prop_am_boat_covered_lurepredator_01a", "prop_am_boat_covered_squalo_01a"],
}
AIRPORT = {
    "tower": ["lo_pen_01_airtower"], "hangar": ["tr_abi_18_hanger_small", "ap_02h_hangar_08", "ma_mar_02_hangar_02", "lo_pen_01_hanger_01"], "small_hangar": ["ky_33_hangar", "lo_pen_01_hanger_02"],
    "heli_hangar": numbered("tr_abi_18_hangar_", "04 08 12 07"),
}
MODELS = {**HOMES, **TRADE, **CIVIC, **HARBOR, **AIRPORT}

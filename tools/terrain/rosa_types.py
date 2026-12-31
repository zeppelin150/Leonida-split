"""Building and set-piece types for Isla Rosa and the outpost on Cayo Secreto: assumed size, colour group and model names.

The shapes are all our own designs. Where the public index of the game's files has something that fits by its name, the type
carries that name, so that Rockstar's model can take its place on the PC release; those come from Vice City's port
(po_, prop_am_crane_port_, prop_am_container_), its poorer blocks (sn_), the swamp (ma_mar_) and the prison (lo_pri_).
Names starting sol_ are ours to make. Nothing here has been seen in the game: what a name is gets read from the name, and
sizes are assumed. The midrises come in lengths of 5.6 m homes plus a 3.2 m stair, and floors of three metres.
"""


def ours(stem, count):
    return [f"sol_{stem}_{n:02d}" for n in range(1, count + 1)]


def named(stem, ends):
    return [stem + end for end in ends.split()]


HOMES = {
    "midrise": ((31.2, 12.8, 15.9), "home", named("sn_", "11_flats_01 11_flats_02 17_apartments 36_apartment1 36_apartment2 36_apartment3 23_apart1 26_apt 38_apt")), "midrise_long": ((42.4, 12.8, 15.9), "home", named("", "nb_25_apart_01 nb_15b_apartments dn_04_b1_apartments sb_35_apartments_shell")),
    "midrise_tall": ((25.6, 12.8, 21.9), "home", named("nm_", "18_apartments 18_apartments_02 24_apart_01 24_apart_02")), "midrise_low": ((25.6, 12.8, 9.9), "home", named("sn_", "01_blockbuild_01 01_blockbuild_02 01_blockbuild_03_intact 26_cornerapt_01 38_apt2b")),
    "midrise_burnt": ((31.2, 12.8, 12.9), "wreck", ["sn_01_blockbuild_03_burnt"]), "burnt_house": ((8.4, 9.6, 3.6), "wreck", ["sn_36_druglab_burnt"]),
    "palafito": ((6.2, 7.8, 5.2), "home", named("ma_mar_", "04_gator_smlshack_00 04_gator_smlshack_01 04_gator_smlshack_02 04_gator_smlshack_03 03_mrmangrove_shack_02_01 03_mrmangrove_shack_02_02 03_mrmangrove_shack_02_03 04_gator_shacks_06 04_gator_shacks_07")),
    "palafito_row": ((16.5, 7.2, 5.4), "home", named("ma_mar_", "04_gator_shacks_00 04_jettyshack_02 05_jettyshack 03_boatshack")), "fishmonger": ((7.6, 11.0, 7.6), "shop", ["ss_36_fishmarket_sideroom", "tw7_06_fish_house", "sn_17_cnrshp", "sn_17_shpssml"]),
    "pearl_house": ((8.6, 9.4, 7.4), "home", ours("pearl_diver_house", 8)),
}
SHORE = {
    "fish_hall": ((33, 17, 8.4), "food", ["ss_36_fishmarket"]), "smokehouse": ((7, 6, 6.4), "work", ours("smokehouse", 3)), "drying_rack": ((8, 2.6, 2.3), "work", ["prop_am_fish_hanging_01a"]), "net_frame": ((7, 2.4, 2.6), "work", ["prop_am_fishingnet_pile_01a"]),
    "pearl_office": ((14, 10, 5.4), "shop", ours("pearl_office", 1)), "shell_heap": ((5.4, 4.2, 1.7), "work", ["veg_ocean_oysters_01"]), "oyster_lines": ((15, 26, 1.0), "work", named("lo_mwb_01_ec_oyster_farm", "01 04 05 06 07 08")), "pearl_raft": ((8, 6.4, 3.4), "boat", ours("pearl_raft", 3)),
    "salt_heap": ((6, 6, 2.6), "work", ours("salt_heap", 2)), "skiff": ((1.7, 6.4, 1.0), "boat", ours("wooden_skiff", 6)),
}
PORT = {
    "quay_crane": ((17, 52, 44), "work", ["prop_am_crane_port_02b_leonida"]), "container_rows": ((38.2, 13.2, 10.5), "work", named("prop_am_container_", "01c 01d 02a 02b 02c 02d 02e 03a 03b 03c")),
    "factory": ((56, 36, 11.5), "work", ["nb_nrb_01_factory", "nb_nrb_01_factory_01", *named("ma_sqr_08_factory_bld_", "01 02 03 04")]), "cannery": ((46, 27, 16), "work", ["fh_shl_07_factory_01"]),
    "port_office": ((22, 14, 8), "civic", ["po_02e_port_office_01"]), "transit_shed": ((38, 20, 9), "work", ["po_02c_shed_02", "po_02e_shed_01", "po_01c_portmain_shed", "po_01d_po_03_shed07", "po_01d_po_03_shed08"]),
    "silos": ((32, 18, 26), "work", ["id_08b_concretesilo_01"]), "power_station": ((46, 30, 25), "work", ["ma_sps_06_pp_building_01"]), "scrapyard": ((36, 30, 8.5), "work", named("prefab_am_car_crushed_stack_", "01a 01b 01c 01d")), "ship_hulk": ((16, 66, 17), "wreck", ["fh_lfm_04_freighter_base"]),
}
STREET = {
    "stall": ((3.0, 2.4, 2.4), "food", ours("market_stall", 6)), "gun_truck": ((1.95, 5.4, 2.6), "vehicle", ours("gun_truck", 4)), "burnt_car": ((1.8, 4.4, 1.4), "wreck", named("prop_am_wreck_", "sedan_stanierg2_01a muscle_vamos_01a suv_montagnexl_01a sedan_emperor_01a")), "barricade": ((11, 4.8, 1.6), "wreck", ours("barricade", 6)),
    "toll_post": ((8.6, 4.2, 2.9), "base", ours("toll_post", 4)), "lookout": ((3.4, 2.8, 2.5), "base", named("prop_am_sandbag_", "01a 01b 01c 01d")), "roof_plank": ((1.1, 7.0, .1), "prop", ours("roof_plank", 2)),
    "box_wall": ((12.4, 2.5, 5.2), "base", named("prop_am_container_", "damaged_01a boxtrax_01a jetsam_01a landocorp_01a navitrak_01a")), "fire_drum": ((.7, .7, 1.0), "prop", ["prop_am_barrel_brazier_01a"]),
}
YARD = {
    "yard_wall": ((6.0, 1.2, 1.4), "general", named("prop_am_wall_breeze_blocks_01a_", "con corner end invert")), "cistern": ((2.6, 2.4, 1.5), "general", named("nb_nrb_01_pv_watertank_", "b c d")), "cook_shed": ((4.4, 3.4, 2.7), "general", ours("cook_shed", 3)),
    "wash_line": ((6.4, 2.0, 2.1), "general", ours("washing_line", 3)), "rubble": ((4.6, 3.4, 1.2), "wreck", ["ec_coh_rubble_01"]),
}
RELIEF = {
    "shelter": ((3.6, 4.2, 2.3), "home", named("prefab_am_tarp_", "01 01a 02 02a 03 03a")), "aid_tent": ((7.5, 12, 3.8), "civic", named("prefab_am_raceway_tent_", "01 02 03")), "water_point": ((5.6, 4.6, 4.0), "civic", ["nb_nrb_01_pv_watertank_a"]),
    "latrines": ((8.75, 1.5, 2.5), "civic", ours("latrines", 2)), "food_point": ((8, 9, 3.3), "food", ours("food_point", 1)), "clinic": ((30, 16, 5.2), "civic", ["sn_23_clinic"]), "school": ((44, 12, 7.9), "civic", ours("school", 1)),
    "goal": ((5.6, 1.8, 2.2), "civic", ["prop_am_soccer_goal_mini_01a"]), "aid_truck": ((2.4, 7.6, 3.2), "vehicle", ["benson"]), "white_flag": ((1.6, .3, 4.6), "prop", ours("white_flag", 1)),
}
FORT = {
    "fort_wall": ((12, 2.8, 4.8), "base", named("lo_pri_01_perimeterwall_", "a b c d e f g h i j k l m n")), "fort_breach": ((12, 2.8, 4.8), "base", ours("fort_breach", 1)), "fort_stair": ((1.6, 4.2, 2.9), "base", ours("fort_stair", 1)), "fort_gate": ((13, 1.6, 6.6), "base", ours("fort_gate", 1)), "gun_nest": ((5, 5, 2.5), "base", ["prop_am_military_gabion_01a", "prop_am_military_gabion_02a"]),
    "alarm_post": ((1.2, .7, 6), "base", ours("alarm_post", 1)), "generator": ((5, 2.8, 2.6), "base", ["prefab_am_generator_02a", "prefab_am_generator_03a"]), "ammo_store": ((10, 8, 3.4), "base", ours("ammo_store", 1)), "guard_post": ((15, 8.4, 3.8), "base", ours("guard_post", 2)),
    "field_tent": ((5.4, 8.4, 3.0), "base", ours("field_tent", 1)),
}
TYPES = {**HOMES, **SHORE, **PORT, **STREET, **YARD, **RELIEF, **FORT}
# what the game keeps in several pieces: ours in one, and the rest of its parts by name
IN_PIECES = {
    "quay_crane": named("prop_am_crane_port_02", "c d e f g h i j k"), "ship_hulk": named("fh_lfm_04_freighter_", "bow bridge stern structure stairs tower cargohold mid_cargohold catwalks crane crane02 crane03 crane04"),
    "cargo_m": named("po_02c_cargo_ship_hull_", "02 03 04 05"), "clinic": named("sn_23_clinic_", "a b roof_assets_a roof_assets_b"), "fish_hall": named("ss_36_fishmarket_", "shed stairs sign"), "cannery": named("fh_shl_07_factory_01_", "chimney pipes stair hook"),
}

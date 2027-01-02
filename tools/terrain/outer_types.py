"""Catalog entries for the manor, the far keys and the places the player can own."""

TYPES = {
    "hacienda": ((46, 40, 14.8), "manor", ["cayo_hacienda_01"]),
    "guest_house": ((18, 13, 6.4), "manor", ["cayo_hacienda_guest_01"]),
    "moat": ((168, 256, 7), "manor", ["cayo_hacienda_moat_01"]),
    "parterre": ((24, 17, 2), "manor", ["cayo_hacienda_parterre_01"]),
    "pool_terrace": ((24, 17, 3), "manor", ["cayo_hacienda_pool_01"]),
    "helipad": ((20, 20, .3), "manor", ["cayo_hacienda_helipad_01"]),
    "private_heli": ((13, 14, 4.2), "manor", ["maverick"]),
    "manor_pier": ((5, 62, 5), "manor", ["cayo_hacienda_pier_01"]),
    "reflecting_pool": ((13, 4.8, 1.8), "manor", ["cayo_hacienda_basin_01"]),
    "belvedere": ((7.4, 7.4, 6.8), "manor", ["vi_09_gazebo_01"]),
    "pergola": ((12, 4, 3.3), "manor", ["vi_08_plot_06_mansion_pergola", "vi_08_plot_06_mansion_pergola_02"]),
    "orchid_house": ((18, 8, 5), "manor", ["ma_sfm_07_greenhouse_01_01"]),
    "loggia": ((10, 5, 5.4), "manor", ["cayo_hacienda_loggia_01"]),
    "footbridge": ((3, 17, 2.2), "manor", ["cayo_hacienda_footbridge_01"]),
    "garden_statue": ((1.3, 1.3, 3.4), "manor", ["nb_15b_prbstatue_01", "nb_15b_prbstatue_02", "nb_15b_prbstatue_03"]),
    "manor_tower": ((6.4, 6.4, 13.5), "manor", ["lo_pri_01_guardtower_01", "lo_pri_01_guardtower_02", "lo_pri_01_guardtower_03", "lo_pri_01_guardtower_04"]),          # this and the three below stand on Cayo Secreto
    "rock_armour": ((12, 8, 3), "manor", ["sol_secreto_rock_armour_01"]),
    "boat_trap": ((3.2, 3.2, 3.4), "manor", ["sol_secreto_boat_trap_01"]),
    "boom": ((12, 2, 2), "manor", ["sol_secreto_boom_01"]),
    "blue_hole": ((150, 150, 119), "rock", ["cayo_blue_hole_01"]),
    "el_ojo": ((100, 280, 76), "rock", ["cayo_blue_hole_02"]),
    "back_door": ((46, 46, 31), "rock", ["cayo_blue_hole_03"]),
    "reef_light": ((16, 16, 38), "light", ["cayo_reef_light_01", "cayo_reef_light_02"]),
    "party_boat": ((3.05, 9, 3), "boat", ["cayo_pontoon_party_01", "cayo_pontoon_party_02"]),
    "float_bar": ((7, 7, 4.6), "boat", ["cayo_float_bar_01"]),
    "dive_boat": ((4.8, 15.6, 7.5), "boat", ["cayo_dive_boat_01"]),
    "dive_buoy": ((1.2, 1.2, 2.6), "boat", ["cayo_dive_buoy_01"]),
    "sea_statue": ((4.4, 4.4, 7.4), "wreck", ["cayo_drowned_governor_01"]),
    "owned_warehouse": ((26, 20, 8), "owned", ["cayo_owned_warehouse_01"]),
    "grow_room": ((24, 18, 3.6), "owned", ["cayo_grow_room_01"]),
    "home_conch": ((13, 19, 9.6), "owned", ["cayo_home_conch_01"]),
    "home_modern": ((21, 19, 7), "owned", ["cayo_home_modern_01"]),
}
OWNED = ("owned_warehouse", "home_conch", "home_modern")
NAMES = {"owned_warehouse": "Dry Storage Co.", "home_conch": "The Conch House", "home_modern": "Casa Salina", "hacienda": "Hacienda Tapia", "guest_house": "Hacienda Tapia, guest house"}
# main-island sites: type, district, street
FIRST = [("owned_warehouse", "The Harbor", "Harbor St"), ("home_conch", "Old Town", "Old Town street"), ("home_modern", "New Town", "South Rosenfelt Blvd"),
         ("bank", "Old Town", "Calle Hueso"), ("stash_house", "Old Town", "Off-White St"), ("hideout", "Livestock Island", "Shrimp Rd")]

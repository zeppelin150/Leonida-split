"""Catalog entries for ships, event vehicles, props and event buildings: assumed size, group, and the model it stands for.

Names without cayo_ in front are in the public index of GTA VI's own files, so the game already
has them. The rest are ours to make.
"""

SHIPS = {
    "container_aft": ((32.2, 240, 44), "boat", ["cayo_container_ship_aft_01"]),
    "container_fwd": ((48.2, 300, 50), "boat", ["cayo_container_ship_fwd_01"]),
    "feeder_fwd": ((20.6, 107, 24), "boat", ["cayo_feeder_ship_fwd_01"]),
    "cargo_m": ((22, 142, 34), "boat", ["po_02c_cargo_ship_hull_01"]),
    "coaster": ((11.5, 68, 20), "boat", ["prefab_am_cargo_ship_s_bow_01"]),
    "salvage_barge": ((8, 21, 9), "boat", ["flatdeck"]),
    "lobster_boat": ((4.1, 11.9, 5.3), "boat", ["cayo_lobster_boat_01"]),
    "narco_boat": ((2.8, 12.5, 2.4), "boat", ["speeder700gt"]),
    "narco_sub": ((2.6, 16, 2.4), "boat", ["cayo_narco_sub_01"]),
    "wreck_narco_sub": ((6, 17, 3), "wreck", ["cayo_wreck_narco_sub_01"]),
    "jumbo": ((60, 68, 19.5), "airport", ["jet"]),
    "wreck_jumbo": ((60, 68, 16), "wreck", ["cayo_wreck_jet_419_01"]),
    "ride_jet": ((16, 17, 5.5), "plane", ["nimbus"]),
    "ride_wing": ((16, 17, 5.5), "plane", ["nimbus"]),
    "ride_cabin": ((2.3, 10.6, 3.3), "plane", ["nimbus"]),
}
PROPS = {
    "apc": ((2.9, 7.0, 2.1), "vehicle", ["apc"]),
    "apc_turret": ((1.9, 4.6, .8), "vehicle", ["apc_turret_1mod"]),
    "ambulance": ((2.2, 6.4, 2.8), "vehicle", ["ambulance2"]),
    "ak": ((.05, 1.1, .3), "prop", ["w_ar_adb_01"]),
    "rifle": ((.05, 1.0, .3), "prop", ["w_ar_adb_01"]),
    "pistol": ((.04, .2, .15), "prop", ["w_pi_pistol"]),
    "duffle": ((.9, .45, .45), "prop", ["prop_am_con_bag_player_duffle_01a"]),
    "rod": ((.05, 2.3, 1.9), "prop", ["prop_am_fish_rod_display_01a"]),
    "surfboard": ((.75, 3.0, .12), "prop", ["cayo_fishing_board_01"]),
    "raft_plank": ((1.4, 2.4, .1), "prop", ["prop_am_shipwreck_debris_01a"]),
    "debris": ((2, 2, .3), "prop", ["prefab_am_shipwreck_debris_01"]),
    "rubble": ((5, 3, .9), "prop", ["prefab_am_rubbish_concrete_debris_01"]),
    "wallets": ((.8, .8, .2), "prop", ["cayo_wallet_pile_01"]),
    "liferaft": ((3.6, 3.6, 1.5), "prop", ["cayo_life_raft_01"]),
    "slide": ((2.2, 9, .5), "prop", ["cayo_jet_escape_slide_01"]),
    "bale": ((.6, .85, .4), "prop", ["ma_mar_02_kf_crashcocaine"]),
    "feathers": ((.8, .8, .5), "prop", ["cayo_feathers_01"]),
    "hook_line": ((.02, 1, .02), "prop", ["cayo_fishing_line_01"]),
    "bank_front": ((18, 20, 11), "event", ["cayo_banco_guardia_front_01"]),
    "bank_pane": ((3.1, .1, 3.5), "event", ["cayo_banco_guardia_window_01"]),
    "bank_door": ((2.2, .1, 3.2), "event", ["cayo_banco_guardia_door_01"]),
    "shards": ((3.4, 3, .1), "prop", ["cayo_window_glass_01"]),
    "flat_door": ((1.1, .1, 2.1), "prop", ["cayo_flat_door_01"]),
    "door_leaf": ((1.8, .1, 3.8), "manor", ["cayo_hacienda_door_01"]),
}
BUILDINGS = {
    "dive_shop": ((14, 13, 6), "shop", ["ky_37_scoober_shope"]),
    "bank": ((18, 20, 11), "event", ["cayo_banco_guardia_01"]),
    "stash_house": ((12, 17, 8.6), "event", ["cayo_stash_house_01"]),
    "hideout": ((5, 14, 4), "event", ["cayo_hideout_trailer_01"]),
    "raid_flats": ((36, 14, 13), "event", ["cayo_ls_raised_flats_raid_01"]),
}
TYPES = {**SHIPS, **PROPS, **BUILDINGS}
NAMES = {"bank": "Banco Guardia", "stash_house": "Stash house", "hideout": "The pickpockets' trailer", "raid_flats": "Raised flats"}

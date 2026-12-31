"""Police, buses, storage and freight: building types and where the one-offs go."""

TYPES = {
    "police": ((30, 18, 9), "civic", ["tr_abi_02_police"]),
    "sheriff": ((24, 15, 6), "civic", ["nb_lel_02e_policestation_structure"]),
    "bus_depot": ((36, 16, 8), "civic", ["fh_shl_06_depot_01"]),
    "warehouse": ((32, 22, 9), "work", ["tw3_18_marina_wrhs1", "tw7_08_warehouse01", "tw10_11e_boatwarehouse", "ma_sqr_05_warehouse", "tw7_06_warehouse_1", "tr_abi_02_boatyard_warehouse"]),
    "big_warehouse": ((46, 30, 11), "work", ["ma_sqr_08_warehouse_01", "tw3_26_railwarehouse04", "tw10_08_warehouse_03", "sn_19_wrhs03", "tr_abi_02_warehouse_01", "vi_14_warehouse_01"]),
    "fuel_farm": ((46, 34, 11), "work", ["cayo_fuel_farm_01"]),          # tanks inside: fi_01_silo_01 to 08, ap_12_fuel_tank_
    "strip_shops": ((25, 13, 5), "shop", ["cayo_strip_shops_01", "cayo_strip_shops_02", "cayo_strip_shops_03"]),
    "raised_shop": ((13, 14, 7.5), "shop", ["cayo_raised_shop_01", "cayo_raised_shop_02"]),
    "storage_units": ((34, 9, 3.4), "work", ["cayo_storage_units_01", "cayo_storage_units_02"]),
    "container_yard": ((30, 22, 6), "work", ["cayo_container_yard_01", "cayo_container_yard_02"]),
    "truck_yard": ((30, 20, 3), "work", ["cayo_truck_yard_01"]),
    "farm_stand": ((9, 7, 4), "shop", ["cayo_mango_stand_01"]),
}
HARBOR = ([("big_warehouse", 5), ("warehouse", 2), ("container_yard", 5), ("truck_yard", 5), ("storage_units", 4), ("work", 2), ("fish", 2), ("general", 1)], 6.0, 3.0, 0.9, (0.5, 9.0))
# buildings that stand behind their own parking lot: depth of the lot in metres, what fills it, share taken
BEHIND_LOT = {"supermarket": (33, "cars", .6), "hospital": (33, "cars", .7), "hotel": (17, "cars", .6), "police": (17, "police", .6), "sheriff": (17, "police", .6),
              "church": (17, "cars", .25), "marina": (17, "cars", .6), "bus_depot": (28, "buses", .75), "clubhouse": (17, "cars", .5)}
FIRST = [("gun_shop", "New Town", "North Rosenfelt Blvd"), ("gym", "Midtown", "Dewey Ave"), ("police", "New Town", "North Rosenfelt Blvd"), ("bus_depot", "Livestock Island", "Shrimp Rd"), ("sheriff", "Livestock Island", "Overseas Highway"),
         ("gas", "Livestock Island", "Livestock Rd"), *[("strip_shops", "Livestock Island", street) for street in ("Livestock Rd", "Shrimp Rd", "Livestock Rd")], ("fuel_farm", "The Harbor", "Harbor St"), ("fuel_farm", "The Harbor", "Front St")]
# public lots by the beach: centre in layout units, width, depth, heading
BEACH_LOTS = [((945, 835), 90, 17, 180), ((830, 822), 50, 17, 176)]

"""Vehicle types and the GTA VI models that fill them, for parked cars on Cayo Hueso.

Names are from the vehicle list in the gta6-hash-database (MIT). In the game these become
parking spots the engine fills, so the type matters more than the exact model.
"""

# type: (width, length, height), models
TYPES = {
    "sedan": ((1.85, 4.8, 1.45), ["stanier", "primo", "emperor", "asterope2", "intruder", "feroci", "impaler6", "cypher"]),
    "compact": ((1.7, 4.0, 1.45), ["blista2", "futo", "penumbra", "sugoi"]),
    "suv": ((1.95, 4.8, 1.8), ["granger", "baller2", "cavalcade3", "landstalker2", "mesa", "dubsta", "montagne", "aleutian", "minivan"]),
    "pickup": ((1.95, 5.4, 1.85), ["bison", "bobcatxl", "yosemite", "rebel", "walton", "reclaimer", "montagnepu", "bison4"]),
    "van": ((2.0, 5.3, 2.2), ["speedo", "burrito", "rumpo", "youga2", "yougaxl"]),
    "truck": ((2.2, 6.6, 2.9), ["boxville", "mule", "benson"]),
    "open_jeep": ((1.8, 4.0, 1.7), ["mesa", "bfinjection4", "crawler", "hellion"]),
    "golf_cart": ((1.25, 2.5, 1.8), ["caddy", "caddy2"]),
    "scooter": ((.7, 1.8, 1.1), ["nepa"]),
    "boat_trailer": ((2.3, 7.2, 2.4), ["trailerboats1", "trailerboats2", "trailerboats3", "trailerboats4", "trailerboats5"]),
    "patrol": ((2.0, 5.0, 1.9), ["patriot3", "granger3600lx"]),
    "bus": ((2.6, 11.5, 3.1), ["bus2"]),
    "police_car": ((1.9, 5.0, 1.65), ["stanierg2", "stanier"]),
    "shuttle": ((2.1, 6.4, 2.7), ["shuttle", "rentalbus"]),
    "fuel_truck": ((2.5, 8.4, 2.9), ["trailerjetfuel"]),
    "tug": ((1.5, 2.8, 1.5), ["airtug", "ripley"]),
    "baggage_cart": ((1.5, 3.0, 1.7), ["trailerbaggage2"]),
}
# who parks where: (type, weight)
RESIDENTS = [("sedan", 5), ("compact", 4), ("suv", 4), ("pickup", 3), ("van", 1)]
WORKERS = [("pickup", 6), ("sedan", 5), ("van", 3), ("compact", 3), ("suv", 2), ("scooter", 1)]
VISITORS = [("open_jeep", 3), ("sedan", 4), ("suv", 3), ("compact", 4), ("golf_cart", 3), ("scooter", 3)]
TRADES = [("pickup", 5), ("van", 5), ("truck", 2)]
CROWD = {"Livestock Island": WORKERS, "Old Town": VISITORS, "Malady Square": VISITORS, "The Harbor": TRADES, "Merryweather Key": [("patrol", 1)]}

# spots in a building's own frame: (right of centre, toward the front, turn in degrees)
UNDER = {"raised_home": [(-1.9, 1.0, 0), (1.0, 1.0, 180)], "stilt": [(2.5, .6, 0), (-2.5, 2.9, 180)], "duplex": [(6.35, .4, 0)],
         "raised_flats": [(-17.6 + 5.87 * bay + 1.6 + 2.65 * n, y, 0) for bay in range(5) for n in (0, 1) for y in (3.4, -3.3)]}
UNDER["raid_flats"] = [spot for spot in UNDER["raised_flats"] if abs(spot[0]) < 14]          # room by the stairs
COURT = {"park_trailer": [(2.0, 2, 0)], "slab": [(2.3, 3.4, 180)], "trailer": [(2.0, 2, 0)]}          # the first number here is how far past the side of the trailer
HOMES = {"house", "cottage", "stilt", "general", "duplex", "trailer", "park_trailer", "raised_home", "shed"}
# places with a row of cars in front, nose in
ROWS = {"supermarket", "hospital", "hotel", "shop_row", "marina", "clubhouse", "work", "fish", "warehouse", "storage_units", "strip_shops", "big_warehouse", "church", "fire", "coastguard", "armory",
        "office", "mess_hall", "gas", "boat_shop", "marina_office", "heli_hangar", "airport_office"}
FREIGHT = {"work", "fish", "boat_shop", "warehouse", "storage_units", "big_warehouse"}
# places with tables out front
EATING = {"food", "bar", "big_bar", "hotel", "farm_stand", "coffee_stand", "food_truck"}

# streets with parked cars, by class: sides used. Calle Hueso gives up its outer lanes, like the real Duval Street.
KERB = {"narrow": 1, "street": 1, "avenue": 2}
KERB_ROADS = {"Calle Hueso": 2}
NO_KERB = {"Livestock Rd", "Terminal Dr", "Hangar Rd", "Navy Rd", "Fort Rd", "Merryweather Rd"}
# share of kerb spaces taken
FULL = {"Old Town": .42, "Villa Bahama": .32, "Midtown": .24, "New Town": .18, "Livestock Island": .3, "Malady Square": .5, "The Harbor": .25}
AT_HOME = {"Livestock Island": .5, "Midtown": .5, "New Town": .55, "Old Town": .3, "Villa Bahama": .35}
# share of yards with a boat on a trailer
BOATS = {"Livestock Island": .14, "Midtown": .06, "New Town": .08}
# lanes closed for repairs: street, how far along
ROADWORKS = [("Flogger Ave", .35), ("Livestock Rd", .55), ("Palm Ave", .3), ("Blackhead St", .6)]

"""Islas del Sol's own tables: what fills each district, who lives there, what they drive and what grows.

The shared town code keeps these by district name and was written for Cayo Hueso. use() puts ours in their
place, so run it once, before anything else, in a process that only builds Islas del Sol. Isla Rosa's rows are in rosa_rules.py.
"""
import keys_catalog
import keys_clutter
import keys_green
import keys_lawns
import keys_paths
import keys_people
import keys_scatter
import keys_traffic
import keys_transit
import keys_vehicles
import keys_wildlife
import rosa_rules as rosa

CITY, LOMA, CENTRO, MARINA = "Islas del Sol City", "La Loma", "Centro", "Marina District"
BAYSIDE, HEIGHTS, FORT, POINT, CREEKS = "Bayside District", "Sunset Heights", "Parque del Fuerte", "Punta Caracol", "Los Esteros"
AIRPORT, CORAL, FREIGHT = "Islas del Sol International", "Coral Point", "Zona Industrial"
RESORT, GOLF = "Isla Paraíso", "Palm Grove"
SOL, PARADISE, REEF, LAKE = "Playa del Sol", "Playa Paraíso", "Playa Coral", "La Salina"
OLD, STRIP, SECRET, PIGS = "Cayo Viejo", "Cayo Contrabando", "Cayo Secreto", "Pig Cay"

# what stands along the streets: (type, weight), gap, setback, share of lots built on
STREETS = {
    CITY: ([("island_shop", 6), ("island_row", 4), ("bank_block", 1), ("bar", .6), ("food", .8)], 1.0, .5, .96),
    CENTRO: ([("island_cottage", 8), ("island_house", 6), ("island_shop", .8), ("flats", .5)], 3.6, 2.0, .93), LOMA: ([("island_villa", 1)], 15.0, 8.0, .62),
    MARINA: ([("island_row", 3), ("island_shop", 3), ("flats", 1.4), ("bar", .7), ("food", 1)], 4.0, 2.0, .90),
    BAYSIDE: ([("hotel", 1.5), ("flats", 1.6), ("island_row", 2), ("island_shop", 2), ("bar", .8), ("food", 1)], 6.0, 4.0, .86), HEIGHTS: ([("island_villa", 1)], 12.0, 7.0, .80),
    POINT: ([("island_cottage", 3), ("food", 1), ("bar", 1)], 7.0, 3.0, .55), CORAL: ([("island_house", 7), ("island_villa", 2), ("island_cottage", 2.5)], 7.0, 4.5, .88),
    FREIGHT: ([("work", 3), ("warehouse", 2), ("storage_units", 1), ("big_warehouse", .5)], 9.0, 6.0, .85), GOLF: ([("island_villa", 1)], 18.0, 9.0, .55),
    **rosa.STREETS,
}
MAIN_STREETS = {"Avenida de la Bahía": ([("island_row", 4), ("bar", 1.6), ("food", 2), ("island_shop", 3), ("hotel", .7)], 2.0, 1.0, .95),
                "Avenida Centro": ([("island_row", 3), ("island_shop", 3), ("bank_block", 1.4), ("flats", 1), ("food", 1)], 2.5, 1.5, .93),
                "Avenida Marina": ([("island_row", 3), ("bank_block", 1.6), ("island_shop", 2), ("food", 1)], 3.0, 1.0, .93),
                "Avenida del Aeropuerto": ([("shop_row", 2), ("general", 3), ("food", 1.4), ("storage_units", .7), ("work", .6)], 14.0, 8.0, .62)}
# one of each, given first choice of a street
FIRST = [("rum_house", CREEKS, "Avenida del Sol"), ("hospital", CREEKS, "Avenida del Sol"), ("supermarket", CREEKS, "Avenida del Sol"), ("gas", CREEKS, "Avenida del Sol"), ("junkanoo_hall", CENTRO, "Centro street"), ("church", CENTRO, "Centro street"),
         ("gym", CENTRO, "Centro street"), ("police", CITY, "Islas del Sol City street"), ("fire", CENTRO, "Avenida Centro"), ("bank_tower", CITY, "Avenida Centro"), ("bank_tower", CITY, "Avenida Centro"), ("bank_tower", MARINA, "Avenida Marina"),
         ("bank_tower", MARINA, "Avenida Marina"), ("bank_tower", CITY, "Avenida de la Bahía"), ("hotel", BAYSIDE, "Paseo Marítimo"), ("hotel", BAYSIDE, "Paseo Marítimo"), ("big_bar", BAYSIDE, "Paseo Marítimo"),
         ("gas", CORAL, "Avenida del Aeropuerto"), ("supermarket", CORAL, "Avenida del Aeropuerto"), ("hotel", CORAL, "Avenida Coral"), ("church", CORAL, "Coral Point street"), ("bus_depot", FREIGHT, "Calle Industrial"), *rosa.FIRST]

PASTEL_HOMES = {"island_house", "island_cottage", "island_villa"} | rosa.HOMES
FULL = {CITY: .42, CENTRO: .34, BAYSIDE: .4, MARINA: .36, CORAL: .2, POINT: .5, FREIGHT: .2, **rosa.FULL}
WALKERS = {CITY: (40, ["tourist", "local", "tourist"]), CENTRO: (22, ["local", "local", "worker"]), BAYSIDE: (34, ["tourist", "local", "beach"]), MARINA: (32, ["tourist", "crew", "local"]), POINT: (30, ["tourist", "local"]), LOMA: (7, ["local"]),
           HEIGHTS: (6, ["local"]), CORAL: (10, ["local"]), RESORT: (45, ["beach", "tourist"]), GOLF: (8, ["tourist"]), SOL: (30, ["beach", "tourist"]),
           PARADISE: (30, ["beach", "tourist"]), FORT: (8, ["tourist"]), LAKE: (5, ["tourist"]), AIRPORT: (16, ["tourist", "crew"]), FREIGHT: (8, ["worker"]), CREEKS: (4, ["local"]), **rosa.WALKERS}
HOMELY = ["laundry", "chairs", "bicycle", "bin", "grill", "potted_plant", "chicken", "cooler", "dish", "aircon"]
YARDS = {CENTRO: (.75, HOMELY), CORAL: (.6, ["grill", "chairs", "bin", "potted_plant", "surfboards", "bicycle"]), POINT: (.6, ["buoys", "crates", "chairs", "bin"]),
         BAYSIDE: (.55, ["bicycle", "bin", "chairs", "potted_plant", "aircon"]), CITY: (.5, ["bin", "binbags", "aircon", "potted_plant", "crates"]), MARINA: (.5, ["bin", "aircon", "potted_plant", "bicycle"]), HEIGHTS: (.3, ["potted_plant", "grill"]),
         LOMA: (.3, ["potted_plant", "grill"]), FREIGHT: (.6, ["pallets", "crates", "bin"]), **rosa.YARDS}
LUSH = {CITY: (.5, .35, .6), CENTRO: (1, .85, .75), BAYSIDE: (.95, .75, .75), MARINA: (.8, .5, .7), LOMA: (1, .95, .7), HEIGHTS: (1, .95, .7), CORAL: (1, .9, .75), GOLF: (1, .9, .7), RESORT: (1, .6, .9), POINT: (.6, .5, .5), **rosa.LUSH,
        FREIGHT: (.4, .3, .3), FORT: (0, 0, .8), CREEKS: (.6, .6, .6)}
TALL = {CITY: ["royal_palm", "palm"], CENTRO: ["shade", "palm", "mango"], BAYSIDE: ["palm", "royal_palm"], MARINA: ["palm", "shade"], LOMA: ["shade", "royal_palm", "mango"], HEIGHTS: ["shade", "royal_palm", "mango"], CORAL: ["palm", "shade", "mango"],
        GOLF: ["royal_palm", "shade"], RESORT: ["royal_palm", "palm"], **rosa.TALL, FORT: ["shade", "palm"], CREEKS: ["palm", "shade"]}
# undergrowth everywhere, thin where people live and thick where they don't; the big clumps are sol_town.clumps
WILD = [(CENTRO, ["bush", "shade", "banana", "bougainvillea", "palm"], 95), (CORAL, ["bush", "palm", "bougainvillea", "seagrape", "shade"], 95), (BAYSIDE, ["palm", "bush", "bougainvillea"], 120), (CITY, ["palm", "bush"], 280),
        (MARINA, ["palm", "bush"], 240), (LOMA, ["bush", "shade", "bush", "palm", "agave"], 70), (HEIGHTS, ["bush", "shade", "bush", "palm", "agave"], 60), (POINT, ["palm", "bush"], 220), (RESORT, ["palm", "bougainvillea", "bush", "royal_palm"], 95),
        *rosa.WILD, (LAKE, ["bush", "agave", "seagrape"], 90), (CREEKS, ["bush", "seagrape"], 100), (FREIGHT, ["bush", "palm"], 320)]
WOODS = (CREEKS, FORT, HEIGHTS, LOMA, LAKE, GOLF, OLD, *rosa.WOODS)
TREES = {BAYSIDE: ("palm", 520), CENTRO: ("palm", 560), CORAL: ("palm", 480), **rosa.TREES, MARINA: ("palm", 800), RESORT: ("royal_palm", 480), AIRPORT: ("palm", 6000)}
GREEN = {CITY: (.80, .08), CENTRO: (.92, .20), BAYSIDE: (.92, .16), MARINA: (.8, .12), LOMA: (.95, .30), HEIGHTS: (.95, .32), CORAL: (.94, .20), GOLF: (1, .04), RESORT: (.96, .08), POINT: (.7, .2), FREIGHT: (.6, .5), FORT: (.96, .18),
         AIRPORT: (.95, .12), CREEKS: (.95, .8), **rosa.GREEN, LAKE: (.7, .7), SOL: (.4, .3), PARADISE: (.4, .2), REEF: (.5, .35), OLD: (.9, .5), STRIP: (.8, .7), SECRET: (.95, .2), PIGS: (.8, .6)}
LAND = {
    "iguana": ("crr_iguana_green_m_00", {HEIGHTS: 30, LOMA: 20, FORT: 22, LAKE: 24, CORAL: 16, GOLF: 12, OLD: 20, SECRET: 12}),
    "anole": ("crr_iguana_green_m_00", {CENTRO: 60, BAYSIDE: 30, CORAL: 40, HEIGHTS: 40, CREEKS: 40}), "land_crab": ("crc_crab_landblue_m_00", {SOL: 30, REEF: 24, CREEKS: 30}),
    "cat": ("crm_cat_shorthairamerican_m_00", {CENTRO: 18, CITY: 14}), "dog": ("crm_dog_carolinastray_m_00", {CENTRO: 18, CORAL: 8, SOL: 6, OLD: 4}),
    "gull": ("crb_gull_laughing_m_00", {MARINA: 40, CITY: 30, SOL: 40, POINT: 40}), "pelican": ("crb_pelican_browneastern_m_00", {MARINA: 16, POINT: 18}),
    "parrot": ("crb_parrot_macawscarlet_m_00", {RESORT: 14, HEIGHTS: 16, GOLF: 10, FORT: 10}), "ibis": ("crb_ibis_whiteamerican_m_00", {GOLF: 30, AIRPORT: 24, CREEKS: 40}),
}
LAND = {kind: (model, {**homes, **rosa.ANIMALS.get(kind, {})}) for kind, (model, homes) in LAND.items()}
# minibuses: name, colour, streets they like, corners they turn at
LINES = [("10 Centro y Playa", "#d5403f", ("Avenida de la Bahía", "Paseo Marítimo", "Avenida Centro", "Avenida del Sol"), [("Avenida del Sol", "Vía Central"), ("Paseo Marítimo", "Vía Central"), ("Avenida de la Bahía", "Avenida Oeste"), ("Avenida Centro", "Calle de la Loma"), ("Avenida del Sol", "Avenida Centro")]),
         ("12 Aeropuerto", "#1f7a8c", ("Avenida Centro", "Puente Largo", "Avenida del Aeropuerto", "Terminal Loop"), [("Avenida Centro", "Calle Colina"), ("Avenida del Sol", "Puente Largo"), ("Avenida del Aeropuerto", "Terminal Loop"), ("Avenida del Aeropuerto", "Avenida Coral", -1)]),
         rosa.LINE]


def tables():
    """Module, name of the table in it, and what to put there."""
    cars = keys_vehicles
    yield from ((keys_catalog, "STREETS", STREETS), (keys_catalog, "MAIN_STREETS", MAIN_STREETS), (keys_catalog, "BEHIND", {}), (keys_catalog, "FIRST", FIRST))
    yield from ((cars, "CROWD", {CITY: cars.VISITORS, BAYSIDE: cars.VISITORS, RESORT: cars.VISITORS, CENTRO: cars.WORKERS, FREIGHT: cars.TRADES, rosa.WORKS: cars.TRADES, **dict.fromkeys(rosa.CROWD, cars.WORKERS)}), (cars, "KERB_ROADS", {}), (cars, "FULL", FULL),
                (cars, "NO_KERB", {"Terminal Loop", "Puente Largo", "Puente del Sol", "Puente Paraíso", "Paseo del Sol", "Paseo Paraíso", "Avenida Marina", "Summit Dr", "Mirador", "Camino Real", "Calle Rosa", "Calle del Muelle", "Calle de las Fábricas", "Avenida del Puerto", *rosa.NO_CARS, "Camino de los Esteros", "Muelle de Carga"}),
                (cars, "AT_HOME", {**dict.fromkeys((CENTRO, CORAL, LOMA, HEIGHTS, GOLF), .5), **dict.fromkeys(rosa.CROWD, .06)}), (cars, "BOATS", {CORAL: .12, rosa.PEARL: .12}), (cars, "ROADWORKS", [("Centro street", .4), ("Coral Point street", .5)]), (cars, "HOMES", cars.HOMES | PASTEL_HOMES),
                (cars, "EATING", cars.EATING | {"beach_club", "fry_shack"}), (cars, "ROWS", cars.ROWS | {"bank_block", "bank_tower", "rum_house", "golf_club"}))
    yield from ((keys_clutter, "SHOPS", {CITY, BAYSIDE, MARINA}), (keys_clutter, "YARD", YARDS), (keys_people, "CROWDS", WALKERS), (keys_people, "BUSY", {"Avenida de la Bahía": 70, "Avenida Centro": 45}), (keys_people, "TOWELS", [(SOL, 260), (PARADISE, 120), (REEF, 70)]),
                (keys_people, "WHO", {**keys_people.WHO, **dict.fromkeys(("island_shop", "island_row", "straw_market", "cruise_hall", "casino", "sun_palace", "grand_hotel", "beach_club", "parliament", "cathedral", "golf_club"), "tourist"), "bank_tower": "local", "bank_block": "local", "fry_shack": "local", "rum_house": "worker"}))
    yield from ((keys_green, "LUSH", LUSH), (keys_green, "CANOPY", TALL), (keys_green, "WILD", WILD), (keys_scatter, "TREES", TREES), (keys_scatter, "SHORES", {}), (keys_scatter, "BEACHES", (SOL, PARADISE)))
    yield from ((keys_paths, "DRAWN", []), (keys_paths, "BEACH_ROADS", {"Paseo Marítimo", "Avenida Coral"}), (keys_paths, "TO_THE_SEA", 190), (keys_paths, "SHORTCUTS", {CENTRO: .5, CORAL: .3, rosa.PEARL: .4, rosa.HARBOR: .4, rosa.BLOCKS: .4}), (keys_paths, "DOORS", keys_paths.DOORS | PASTEL_HOMES))
    yield from ((keys_traffic, "QUIET", {"Overlook", "Camino de los Esteros", *rosa.NO_CARS}), (keys_traffic, "SHUT", rosa.SHUT), (keys_catalog, "SETBACK", rosa.SETBACK), (keys_catalog, "GAPS", rosa.GAPS), (keys_transit, "LINES", LINES), (keys_transit, "ALWAYS", set()), (keys_wildlife, "LAND", LAND), (keys_lawns, "GREEN", GREEN))


def use():
    for module, name, value in tables():
        assert hasattr(module, name), f"{module.__name__} has no {name}"
        setattr(module, name, value)

"""Isla Rosa's rows in the tables of sol_rules.py: what fills each quarter, who lives there and what grows there."""

PEARL, CAMP, BURNT, BLOCKS, HARBOR, MUD = "Barrio Perlero", "La Cancha", "Los Quemados", "Los Bloques", "Puerto Rosa", "La Marea"
WINDOW, WORKS, QUAY, IRON, PINK = "La Ventana", "Zona Franca", "Muelle Grande", "Punta Hierro", "Playa Rosa"
HOMES = {"palafito", "palafito_row", "pearl_house", "fishmonger", "midrise", "midrise_low", "midrise_long", "midrise_tall"}
# as in sol_rules.STREETS: (type, weight), gap, setback, share of lots built on
STREETS = {
    PEARL: ([("fishmonger", 4), ("pearl_house", 4), ("palafito", 4), ("palafito_row", 1.6)], 2.0, .7, .97),
    CAMP: ([("fishmonger", 2), ("palafito", 5), ("palafito_row", 2), ("midrise_low", 1)], 2.2, .8, .92),
    BURNT: ([("midrise_burnt", 5), ("burnt_house", 6)], 3.0, 1.2, .90),
    BLOCKS: ([("midrise", 6), ("midrise_long", 2.4), ("midrise_tall", 2), ("midrise_low", 2.4)], 3.4, 1.0, .985),
    HARBOR: ([("midrise_low", 2.6), ("midrise", 1.6), ("fishmonger", 4), ("palafito", 3), ("palafito_row", 1.6)], 2.4, .8, .96),
    MUD: ([("palafito", 7), ("palafito_row", 3)], 1.8, .6, .97),
    WORKS: ([("factory", 5), ("big_warehouse", 2), ("warehouse", 2), ("work", 1.4), ("storage_units", 1)], 7.0, 5.0, .95),
    IRON: ([("palafito", 5), ("palafito_row", 2), ("work", 1.4)], 2.6, 1.0, .92), PINK: ([("palafito", 5), ("palafito_row", 3), ("fishmonger", 1.4)], 2.4, .8, .8),          # the beach side of the back street
}
SETBACK = {"palafito": 2.5, "palafito_row": 2.6, "pearl_house": 2.9}          # room for the steps
# smaller things for whatever gaps are left between the big ones, in the same order
GAPS = {BLOCKS: ["fishmonger", "palafito"], BURNT: ["burnt_house"], HARBOR: ["fishmonger", "palafito"], WORKS: ["work", "storage_units"], CAMP: ["palafito"], PEARL: ["palafito"]}
FIRST = [("gas", HARBOR, "Camino Real"), ("scrapyard", IRON, "Avenida del Puerto")]
FULL = {PEARL: .05, CAMP: .04, BURNT: 0, BLOCKS: .12, HARBOR: .12, MUD: .03, WORKS: .14, IRON: .06, QUAY: 0}
WALKERS = {PEARL: (34, ["local", "worker", "local"]), CAMP: (52, ["local"]), BURNT: (3, ["local"]), BLOCKS: (42, ["local", "local", "worker"]), HARBOR: (44, ["local", "worker", "local"]), MUD: (26, ["local"]),
           WINDOW: (3, ["local"]), WORKS: (16, ["worker"]), QUAY: (0, ["worker"]), IRON: (18, ["worker", "local"]), PINK: (2, ["local"])}
YARDS = {PEARL: (.75, ["traps", "buoys", "crates", "outboards", "laundry", "chicken", "chairs", "potted_plant"]), CAMP: (.5, ["laundry", "chairs", "cooler", "bin"]), BURNT: (.8, ["litter", "tyres", "binbags", "boxes", "wreck_car"]),
         BLOCKS: (.7, ["laundry", "binbags", "aircon", "chairs", "tyres", "crates", "bin", "dish", "chicken"]), HARBOR: (.7, ["crates", "buoys", "chairs", "laundry", "traps", "bin", "chicken", "ice_box"]), MUD: (.7, ["laundry", "tyres", "chicken", "buoys", "chairs"]),
         WORKS: (.7, ["pallets", "crates", "tyres", "bin", "dumpster"]), IRON: (.8, ["tyres", "crates", "pallets", "wreck_car", "outboards"])}
LUSH = {PEARL: (.35, .3, .3), CAMP: (.15, .1, .15), BURNT: (.05, .05, .1), BLOCKS: (.18, .12, .2), HARBOR: (.25, .2, .25), MUD: (.4, .3, .3), WORKS: (.12, .1, .1), IRON: (.12, .1, .15), QUAY: (0, 0, 0)}
TALL = {PEARL: ["palm", "seagrape"], CAMP: ["palm"], BURNT: ["palm"], BLOCKS: ["palm", "shade"], HARBOR: ["palm", "shade"], MUD: ["palm", "seagrape"], WORKS: ["palm"], IRON: ["palm"]}
WILD = [(PEARL, ["palm", "bush", "banana"], 420), (BLOCKS, ["palm", "bush", "banana"], 620), (HARBOR, ["palm", "bush"], 560), (MUD, ["palm", "seagrape", "bush"], 300), (WINDOW, ["bush", "agave", "seagrape"], 80), (WORKS, ["bush", "palm"], 900), (IRON, ["bush", "seagrape"], 420)]
WOODS = (WINDOW,)
TREES = {PEARL: ("palm", 1500), BLOCKS: ("palm", 2400), HARBOR: ("palm", 2200)}
GREEN = {PEARL: (.42, .5), CAMP: (.16, .5), BURNT: (.10, .5), BLOCKS: (.26, .5), HARBOR: (.30, .5), MUD: (.45, .6), WINDOW: (.75, .65), WORKS: (.22, .7), IRON: (.28, .7), QUAY: (0, 0), PINK: (.35, .6)}
ANIMALS = {"iguana": {WINDOW: 26}, "cat": {PEARL: 14, HARBOR: 14, BLOCKS: 10}, "dog": {CAMP: 8, BLOCKS: 14, HARBOR: 8, MUD: 6, BURNT: 6, IRON: 6}, "gull": {HARBOR: 60, PEARL: 50, QUAY: 40}, "pelican": {HARBOR: 22, PEARL: 14}, "land_crab": {PINK: 40, MUD: 24}}
CROWD = (PEARL, CAMP, BLOCKS, HARBOR, MUD, IRON)          # workers' cars, and few of them
# streets with no moving cars: the west side is behind barricades and the gang keeps its own corners closed
NO_CARS = {"Los Bloques street", "Calle de la Cuesta", "La Marea street", "Calle de la Marea", "Punta Hierro street", "Calle del Hierro", "Camino del Morro"}
SHUT = [[(-1500, 2600), (-476, 2600), (-476, 3300), (-1500, 3300)]]
LINE = ("20 Isla Rosa", "#e09f1f", ("Camino Real", "Avenida del Puerto"), [("Camino Real", "Calle de la Cuesta"), ("Camino Real", "Calle Rosa", -1), ("Camino Real", "Avenida del Puerto"), ("Avenida del Puerto", "Calle del Hierro")])

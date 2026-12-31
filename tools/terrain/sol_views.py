"""Where the walkthrough of Islas del Sol stops: twelve places on the number keys, the rest on the bracket keys."""
import engine_far
import sol_cays
import sol_land
from sol_land import port, wharf

# name, whose front it is, how far back to stand, how far up to look
SIGHTS = {"Palacio del Sol": ("Palacio del Sol", (70, 60, 84), .22), "Casino Monte Sol": ("Casino Monte Sol", (34, 26), .08),
          "Mercado de Paja": ("Mercado de Paja", (16, 12), 0), "Government House": ("Government House", (34, 28), .06), "Fuerte San Telmo": ("Fuerte San Telmo", (26, 20), .10),
          "Water tower": ("Water tower", (30, 24, 36), .42), "Conch hill": ("Conch hill", (14, 10), 0), "Palm Grove Golf Club": ("Palm Grove Golf Club", (26, 20), .04), "Beach club": ("Ola Azul", (14, 10), 0),
          "Candy Light": ("Candy Light", (34, 28, 40), .32), "The fish hall": ("Lonja de Pescado", (16, 20, 12), .04), "Clínica Santa Rosa": ("Clínica Santa Rosa", (22, 18, 26), .02), "La Planta": ("La Planta", (30, 38, 24), .16),
          "The boss's house": ("Cayo Secreto", (26, 20), .02)}
BY_KIND = {"Rum distillery": ("rum_house", (20, 16), .06), "Junkanoo hall": ("junkanoo_hall", (20, 16), .06), "Offshore Row": ("bank_tower", (30, 24, 36), .30)}
# places without a building to stand in front of: where, looking at, and how far up or down
SPOTS = {"The Malecón": (port(356, 9), port(150, -60), .04), "El Colonial": (port(74, 7), port(8, 34), .16), "Marina del Sol": ((295.0, -1584.0), (352.0, -1520.0), .02), "Plaza del Carmen": ((-251.5, 2838.0), (-254.0, 2918.0), .04), "Los Bloques": ((-150.0, 3031.0), (60.0, 3014.0), .10), "La Cancha": ((-952.0, 2976.0), (-896.0, 2994.0), 0),
         "Los Quemados": ((-520.0, 2970.0), (-700.0, 2974.0), .02), "The neighbors' barricade": ((-796.0, 2966.0), (-700.0, 2973.0), 0), "Muelle Grande": (wharf(262, 24), wharf(330, 2), .16), "The breakers' beach": ((1874.0, 1974.0), (1893.0, 1946.0), .10),
         "La Marea": ((640.0, 2714.0), (690.0, 2690.0), 0), "La Perlería": ((-1124.0, 2797.0), (-1060.0, 2786.0), 0), "The toll at La Ventana": ((868.0, 2713.0), (930.0, 2700.0), 0), "Merryweather's picket": ((-1748.0, 2968.0), (-1730.0, 2988.0), 0),
         "Playa Rosa": ((-300.0, 3172.0), (60.0, 3176.0), 0), "La Ventana": ((986.0, 2752.0), (976.0, 2697.0), .12), "Los Baños": ((1052.0, 2738.0), (1036.0, 2762.0), -.2),
         "Catedral de los Náufragos": (port(551, 158), port(511, 186), .17), "Templo del Agua": ((252.0, -734.0), (212.0, -800.0), .16), "Palm Grove golf": ((590.0, -742.0), (650.0, -744.0), 0),
         "Camino Real": ((1040.0, 2690.0), (930.0, 2704.0), 0), "La Salina": ((1650.0, -1010.0), (1840.0, -960.0), 0), "Rosa Air": ((-300.0, 2766.0), (-350.0, 2742.0), 0)}
FIRST = ("Parliament Square", "The Malecón", "El Colonial", "The fish fry", "Marina del Sol", "Palacio del Sol", "Airport", "Plaza del Carmen", "Los Bloques", "La Cancha", "Muelle Grande", "Cayo Secreto")


def called(placed, name):
    return next((i for i in placed["objects"] if i.get("name") == name), None)


def of_kind(placed, kind):
    return next((i for i in placed["objects"] if i["type"] == kind), None)


def fronts(placed, rows, find):
    for name, (key, backs, pitch) in rows.items():
        item = find(placed, key)
        if item:
            yield engine_far.front_of(placed, item, name, backs, pitch=pitch)


def from_item(item, name, step, look, **more):
    return dict(name=name, **engine_far.near(item, step, look, **more))


def spots():
    for name, (at, look, pitch) in SPOTS.items():
        yield dict(name=name, at=[*at, 0.0], look=list(look), pitch=pitch)


def outdoors(placed):
    """The square, the fish fry, the beach, the pier and the runway."""
    yield engine_far.front_of(placed, called(placed, "The Liberator"), "Parliament Square", (19, 22, 25), pitch=.05)
    fry = placed["outer"]["parties"][0]
    yield dict(name="The fish fry", at=[*fry["stand"], fry["at"][2]], look=fry["look"])
    yield from_item(of_kind(placed, "cruise_pier"), "Muelle de Cruceros", (3, -26), (0, 60), up=2.2)
    tent = min((i for i in placed["objects"] if i["type"] == "cabana"), key=lambda i: abs(i["pos"][0]))
    yield from_item(tent, "Cabana beach", (-22, 9), (14, 5), pitch=.04)
    yield from_item(called(placed, "Islas del Sol International"), "Airport", (22, -60), (-46, -34))
    yield from_item(called(placed, "Villa over the water"), "Villas over the water", (0, -11.6), (2, 40), up=1.5)
    yield from_item(called(placed, "The gate"), "Cayo Secreto", (5, 20), (0, 0), pitch=.05)


def cays(placed):
    """The outer islands, the sights out at sea, and what lies on the bottom."""
    (x0, y0), (x1, y1) = sol_cays.VILLAGE[2], sol_cays.VILLAGE[3]
    yield dict(name="Cayo Viejo", at=[x0, y0, 0.0], look=[x1, y1])
    x, y, z = next(g for g in placed["life"]["wildlife"] if g["kind"] == "pig")["at"]
    yield dict(name="Pig Cay", at=[x - 7, y + 14, max(z, .4)], look=[x + 6, y - 3])
    plane = min((i for i in placed["objects"] if i["model"] == "duster"), key=lambda i: abs(i["pos"][1]))          # not the one at the airport
    yield from_item(plane, "Cayo Contrabando", (11, -12), (-4, 12))
    (x, y), reach = sol_land.HOLES[0]
    yield dict(name="Pozo Azul", at=[x, y - reach - 5, -.4], look=[x, y], pitch=-.34)
    for name, step, up, pitch in (("La Linterna", (0, 9), .2, .3), ("The late delivery", (18, -16), -2.4, .02), ("The Sapphire Hope", (30, 40), 1.4, .04), ("The Stone Road", (6, -54), -4.4, -.16)):
        yield from_item(called(placed, name), name, step, (0, 0), up=up, pitch=pitch)


def on_foot(view, ground):
    """Puts a viewpoint on the ground where it stands, not on the level of what it looks at, unless it is in the water."""
    x, y, z = view["at"]
    here = ground(x, y)
    return dict(view, at=[x, y, round(here, 2) if here > .3 and abs(here - z) > .4 else z])


def views(placed, ground):
    stops = [on_foot(v, ground) for v in (*outdoors(placed), *spots(), *fronts(placed, SIGHTS, called), *fronts(placed, BY_KIND, of_kind), *cays(placed))]
    return sorted(stops, key=lambda v: FIRST.index(v["name"]) if v["name"] in FIRST else len(FIRST))

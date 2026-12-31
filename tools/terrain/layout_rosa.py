"""Isla Rosa: its streets and its quarters, in metres.

The island is one long working town. Three streets run side by side from the pearlers' houses in the
west to the harbor, with short cross streets that never line up, so nobody can see or shoot far.
Camino Real is the only way through the gap at La Ventana to the port, which has a ring of its own.

    west  Barrio Perlero   fishmongers and pearl divers. The neighbors' own watch keeps it
          La Cancha        the school and its football pitch, now a camp
          Los Quemados     the burnt blocks, where the fighting is
          Los Bloques      concrete midrises on the hill. The gang holds the corners
          Puerto Rosa      the fishing harbor
          La Marea         stilt houses over the mud
          La Ventana       the rock bridge, and the gang's toll
    east  Zona Franca, Muelle Grande, Punta Hierro: factories, the cargo port, the breakers' beach
"""
from sol_land import wharf

GATE = (1176, 2592)          # where the road from the bridge splits, one way along the quay and one behind the factories
MAIN = [
    ("Camino Real", "street", [(-1318, 2832), (-1240, 2853), (-1160, 2876), (-1060, 2908), (-900, 2952), (-740, 2972), (-560, 2972), (-330, 2947), (-60, 2941), (230, 2925), (480, 2870), (700, 2785), (860, 2712), (975, 2697), (1080, 2668), GATE]),
    ("Calle de los Perleros", "narrow", [(-500, 2904), (-620, 2892), (-740, 2889), (-850, 2897), (-960, 2879), (-1060, 2849), (-1160, 2815), (-1250, 2794), (-1306, 2802), (-1320, 2832), (-1298, 2874), (-1240, 2910), (-1160, 2944)]),
    ("Calle de la Playa", "narrow", [(-1160, 2944), (-1060, 2980), (-900, 3026), (-770, 3052), (-650, 3034)]),
    ("Calle Rosa", "narrow", [(-740, 2972), (-650, 3034), (-470, 3085), (-240, 3105), (30, 3085), (270, 3030), (430, 2950), (480, 2870)]),
    ("Calle de la Cuesta", "narrow", [(-470, 2962), (-380, 3006), (-260, 3028), (-120, 3032), (30, 3022), (170, 2994), (300, 2946), (392, 2892)]),
    ("Calle del Muelle", "narrow", [(-560, 2972), (-534, 2932), (-500, 2904), (-420, 2880), (-330, 2845), (-262, 2790), (-190, 2782), (-120, 2830), (-20, 2880), (110, 2876), (260, 2836), (400, 2822), (480, 2870)]),
    ("Calle de la Marea", "lane", [(520, 2856), (548, 2790), (602, 2740), (690, 2702), (768, 2692), (812, 2733)]),
    # the port
    ("Avenida del Puerto", "avenue", [GATE, wharf(-66, 104), wharf(20, 126), wharf(140, 126), wharf(280, 126), wharf(420, 126), wharf(570, 126), wharf(640, 140), wharf(690, 178)]),
    ("Calle de las Fábricas", "street", [GATE, wharf(-74, 196), wharf(-10, 254), wharf(140, 282), wharf(280, 282), wharf(420, 282), wharf(560, 268), wharf(650, 232), wharf(690, 178)]),
    ("Calle del Hierro", "lane", [wharf(690, 178), (1842, 2034), (1862, 1996), (1840, 1950), (1776, 1928), (1702, 1948), wharf(570, 126)]),
    ("Camino del Morro", "lane", [wharf(420, 282), (1744, 2264), (1800, 2226), (1824, 2172), (1812, 2112), wharf(664, 222)]),
]
# as in layout_sol.GRIDS, with the shortest street worth having
GRIDS = [
    ("Barrio Perlero street", "narrow", (-900, 2925), 348, (92, 0), 3, 44),
    ("La Cancha street", "narrow", (-900, 2988), 344, (118, 0), 3, 44),
    ("Los Bloques street", "narrow", (-100, 3066), 358, (98, 0), 3, 44),
    ("Los Bloques street", "narrow", (-100, 2986), 356, (122, 0), 3, 44),
    ("Puerto Rosa street", "narrow", (-200, 2880), 358, (86, 0), 0, 44),
    ("La Marea street", "lane", (660, 2760), 22, (82, 0), 4, 40),
    ("Zona Franca street", "street", wharf(280, 200), 51.1, (146, 0), 0, 70),
    ("Punta Hierro street", "lane", (1770, 1975), 20, (80, 0), 0, 40),
]
# how much of the ground in each quarter is trodden to packed earth
BARE = {"Barrio Perlero": .72, "La Cancha": 1.0, "Los Quemados": .9, "Los Bloques": 1.0, "Puerto Rosa": .85, "La Marea": .75, "Zona Franca": .8, "Muelle Grande": .5, "Punta Hierro": .95}
AREAS = [
    ("Playa Rosa", "beach", [(-1440, 2960), (-1000, 3180), (-300, 3300), (300, 3220), (740, 3000), (480, 2872), (436, 2962), (276, 3042), (30, 3097), (-240, 3117), (-470, 3097), (-640, 3048), (-770, 3066), (-900, 3040), (-1060, 2994), (-1160, 2958), (-1260, 2916)]),
    ("Barrio Perlero", "mixed", [(-1500, 2680), (-1440, 2960), (-1260, 2916), (-1160, 2958), (-1060, 2994), (-958, 3024), (-958, 2780), (-1120, 2690)]),
    ("La Cancha", "mixed", [(-958, 2780), (-958, 3024), (-900, 3040), (-770, 3066), (-708, 3056), (-740, 2972), (-740, 2780)]),
    ("Los Quemados", "mixed", [(-740, 2780), (-740, 2972), (-708, 3056), (-640, 3048), (-470, 3097), (-470, 2790)]),
    ("Los Bloques", "downtown", [(-470, 2958), (-470, 3097), (-240, 3117), (30, 3097), (276, 3042), (436, 2962), (492, 2866), (230, 2925), (-60, 2941), (-330, 2947)]),
    ("Puerto Rosa", "marina", [(-470, 2780), (-470, 2964), (-330, 2947), (-60, 2941), (230, 2925), (492, 2866), (520, 2760), (480, 2690), (100, 2600), (-60, 2600), (-360, 2620)]),
    ("La Marea", "mixed", [(492, 2866), (700, 2785), (840, 2722), (840, 2610), (480, 2610), (480, 2690), (520, 2760)]),
    ("La Ventana", "nature", [(492, 2866), (700, 2785), (840, 2722), (840, 2580), (1120, 2480), (1176, 2560), (1210, 2620), (1240, 2780), (960, 2830), (740, 3010), (560, 2990)]),
    ("Zona Franca", "industry", [(1120, 2480), wharf(-30, 118), wharf(720, 118), (1960, 2060), (1960, 2300), (1500, 2760), (1240, 2780), (1210, 2620), (1176, 2560)]),
    ("Muelle Grande", "industry", [(1120, 2480), wharf(-60, -20), wharf(590, -20), wharf(590, 118), wharf(-30, 118)]),
    ("Punta Hierro", "industry", [wharf(590, -20), wharf(590, 118), wharf(720, 118), wharf(720, 190), (1960, 2060), (1960, 1840), (1700, 1840)]),
]

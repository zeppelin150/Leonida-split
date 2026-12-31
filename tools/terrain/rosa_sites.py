"""Where things stand on Isla Rosa that are placed by hand: landmarks, the cargo port, the front line and the gang's posts.

Spots are metres. The port's are measured along its quay and back from the water (sol_land.wharf). Only the lists
are here; rosa_places.py puts them down.
"""
from sol_land import WHARF, heading, inland, wharf

SEA = inland(WHARF) + 180          # from the port toward the water
ALONG = heading(WHARF)
# kind, spot, heading, name. These get their ground first, with the landmarks of the other islands (sol_sites.py)
TOWN = [
    ("fish_hall", (28, 2866), 180, "Lonja de Pescado"), ("work", (-96, 2800), 130, "Ice house"), ("boat_shop", (-196, 2744), 180, "Boatyard"), ("marina_office", (-246, 2722), 205, "Harbor office"),
    ("ticket_office", (-284, 2758), 230, "Ferry tickets"), ("airport_office", (-300, 2792), 235, "Rosa Air"), ("jetty_light", (90, 2650), 0, "Harbor light"), ("fuel_tank", (-158, 2756), 0, "Fuel dock"), ("fuel_tank", (-164, 2750), 0, ""),
    ("clinic", (-168, 2961), 180, "Clínica Santa Rosa"), ("church", (-254, 2918), 180, "Iglesia del Carmen"), ("school", (-824, 3020), 169, "Escuela de La Cancha"),
    ("pearl_office", (-1200, 2787), 344, "La Perlería"), ("smokehouse", (-1012, 2845), 348, "Smokehouse"), ("smokehouse", (-984, 2852), 350, ""), ("smokehouse", (-796, 2872), 358, ""),
    ("pig_shelter", (1672, -990), 95, "Flamingo lookout"),          # on La Salina, which used to be here
    ("rock_window", (976, 2697), 11, "La Ventana"), ("tide_pools", (1048, 2741), 9, "Los Baños"),
]
# the port, as (kind, along, back from the water, turn from facing it, name)
PORT = [
    ("quay_crane", 96, 1, 0, "Muelle Grande crane one"), ("quay_crane", 300, 1, 0, "Muelle Grande crane two"), ("quay_crane", 408, 1, 0, "Muelle Grande crane three"),
    ("silos", 520, 38, 0, "Cementos"), ("transit_shed", 482, 92, 0, "Shed four"), ("transit_shed", 526, 92, 0, "Shed five"), ("port_office", 18, 98, 180, "Port office"), ("fuel_farm", 6, 48, 180, "Bunker tanks"),
    ("cannery", 172, 162, 0, "Conservas"), ("power_station", 345, 162, 0, "La Planta"), ("fuel_farm", 330, 238, 180, "Diesel for La Planta"), ("scrapyard", 606, 168, 0, "Chatarra Hierro"), ("radar_mast", 560, 321, 0, "La Antena"),
]
STACKS = [(46 + k * 44.6, row) for row in (43, 63, 83) for k in range(10) if (k, row) not in ((3, 63), (6, 43), (0, 43), (0, 63), (9, 83))]          # container stacks: along, back
HULK = ((1893, 1946), 317)          # the ship on the breakers' beach: where the middle of it lies, and which way its open end faces
# streets the two sides have closed: kind, about where, and which way it looks. They go square across the nearest street
CLOSED = [("barricade", (-772, 2968), 90), ("barricade", (-772, 2889), 90), ("barricade", (-776, 3052), 90), ("barricade", (-489, 2967), 270), ("barricade", (-452, 3089), 270), ("barricade", (-489, 2903), 270), ("barricade", (-586, 2950), 270), ("barricade", (-444, 3030), 270),
          ("box_wall", (-239, 3062), 0), ("box_wall", (66, 3052), 0), ("box_wall", (-107, 2986), 0), ("box_wall", (271, 2992), 0), ("box_wall", (-298, 2882), 0), ("box_wall", (218, 2888), 0)]
# gun trucks: where, which way they point, and whether they stand on a street's edge
GUNS = [((-462, 2954), 285, True), ((-431, 3096), 265, True), ((-46, 2990), 268, False), ((476, 2876), 300, True), ((912, 2706), 290, True), ((-120, 3150), 350, False), ((196, 3098), 15, False), ((1168, 2604), 315, True), (wharf(196, 104), SEA, False), ((-226, 2776), 200, True)]
TOLLS = [((886, 2718), 200), ((1104, 2664), 215), ((-150, 2796), 0), ((462, 2890), 160)]
NESTS = [((-330, 3140), 350), ((40, 3140), 0), ((330, 3090), 20), ((938, 2676), 180), ((1012, 2712), 20), (wharf(8, 16), SEA)]          # sandbag rings with a heavy gun
WRECKS = [(-742, 2955), (-716, 2972), (-690, 2890), (-668, 3030), (-650, 2974), (-628, 2894), (-604, 3056), (-584, 2972), (-560, 2895), (-540, 3066), (-536, 2976), (-522, 2914), (-512, 2968), (-702, 3010), (-596, 2930), (-540, 3020)]
DRUMS = [(-776, 2962), (-480, 2958), (-492, 2972), (-46, 2982), (-38, 2988), (470, 2884), (890, 2710), (1108, 2656), (-446, 3082), (-154, 2788), (130, 3040), (-300, 3018), (1160, 2596)]
# relief
WATER = [(-250, 2860, 0), (-150, 2990, 180), (-1090, 2866, 0), (150, 3040, 180), (330, 2866, 180), (620, 2776, 0), (1740, 1972, 0)]
FLAGS = [(-190, 2951), (-146, 2951), (-268, 2902), (-240, 2902), (-880, 2958), (-930, 2952), (-848, 3012), (-800, 3014)]
SQUARE = (-252, 2866, 44, 58)          # Plaza del Carmen: middle, across, along
PICKET = [("helipad", (-1732, 2985), 0, "Merryweather's picket"), ("field_tent", (-1768, 2972), 90, ""), ("field_tent", (-1768, 2984), 90, ""), ("field_tent", (-1768, 2996), 90, ""), ("guard_tower", (-1690, 2990), 90, ""), ("radar_mast", (-1790, 2996), 0, ""), ("generator", (-1780, 2958), 0, ""), ("fuel_tank", (-1794, 2976), 0, "")]

"""Real Key West buildings to model one by one for Cayo Hueso.

Each has our parody name, the real building, how to find its spot, and a size in metres.
A spot is either ("map", w, n), real coordinates in thousandths of a degree as in
layout_key_west, or ("street", our street, fraction) from the house number along the street,
or ("free", x, y, heading) in second-draft pixels for things that don't front a street.
checked is what a source gives for the size; everything else is an estimate to be measured.
Sources are listed in docs/gta6/landmarks.md.
"""


def spot(number, name, real, address, where, size, look, checked=""):
    return dict(number=number, name=name, real=real, address=address, where=where, size=size, look=look, checked=checked,
                model="cayo_" + "".join(c if c.isalnum() else "_" for c in name.lower()).replace("__", "_"))


def duval(house):
    return "street", "Calle Hueso", house / 1420


def whitehead(house):
    return "street", "Blackhead St", house / 1420


UNIQUE = [
    spot(1, "Old Costume House", "Custom House", "281 Front St", whitehead(130), (38, 24, 22),
         "Red brick, Richardsonian Romanesque, four stories, broad arches along a wraparound porch. Opened 1891", "four stories"),
    spot(2, "Hotel La Caracola", "La Concha Hotel", "430 Duval St", duval(430), (42, 28, 26),
         "Spanish-style stucco, 1920s, the tallest building in town. Sources say six stories", "six stories"),
    spot(3, "Cayo Hueso Light", "Key West Lighthouse", "938 Whitehead St", ("free", 390, 763, 56), (8, 8, 22),
         "White conical brick tower, black lantern, gallery near the top, 88 iron steps inside. 1848", "tower 73 ft (22 m)"),
    spot(4, "Keeper's House", "Lighthouse keeper's quarters", "938 Whitehead St", whitehead(960), (15, 12, 7),
         "White wooden dwelling with green blinds, 1887, in the lighthouse garden"),
    spot(5, "Writer's House", "Ernest Hemingway Home", "907 Whitehead St", ("map", 800.56, 551.11), (18, 16, 10),
         "Two-story house with wraparound balconies and tall shutters in a walled garden. Bring the cats"),
    spot(6, "Southernmost-ish House", "Southernmost House", "1400 Duval St", duval(1385), (20, 18, 14),
         "Pastel pink and blue brick, Queen Anne, 1896: porches, a round tower, peaked roofs, widow's walk, tiled entry stairs"),
    spot(7, "Southernmost-ish Point", "Southernmost Point buoy", "Whitehead and South St", ("free", 433, 871, 180), (3, 3, 4),
         "Painted concrete marker shaped like a giant buoy, at the sea wall"),
    spot(8, "Soggy Joe's", "Sloppy Joe's Bar", "201 Duval St", duval(201), (22, 22, 9),
         "Corner bar open to both streets, arched openings, painted wall sign"),
    spot(9, "Second National Bank", "Old First National Bank", "Duval and Front St", duval(20), (18, 18, 11),
         "Moorish-looking, 1897, triangular plan: red and cream striped brick, columned balcony, red-tiled corner turret"),
    spot(10, "Instituto San Marcos", "San Carlos Institute", "500 block, Duval St", duval(516), (18, 32, 13),
         "Cuban heritage hall, 1924: white Spanish-style front with arches and a balustrade"),
    spot(11, "St. Saul's", "St. Paul's Episcopal Church", "Duval and Eaton St", duval(401), (20, 34, 20),
         "Crisp white church with a corner bell tower and red doors"),
    spot(12, "Our Lady of the Reef", "Basilica of St. Mary Star of the Sea", "1010 Windsor Ln", ("map", 795.46, 553.10), (20, 42, 24),
         "1905, twin silver spires, slender columns and arches, built from the island's own coral rock"),
    spot(13, "The Stranded", "Strand Theater", "500 block, Duval St", duval(545), (16, 32, 12),
         "Early 1920s cinema with an ornate arched front, now a shop"),
    spot(14, "Little Off-White House", "Truman Little White House", "Truman Annex", ("map", 806.94, 556.39), (32, 15, 9),
         "Built 1890 as naval officers' housing, white, long louvered porches"),
    spot(15, "Birdman's House", "Audubon House", "205 Whitehead St", whitehead(205), (16, 14, 11),
         "1840s wrecker captain's house in a tropical garden with brick courtyards"),
    spot(16, "The Oldish House", "Oldest House", "322 Duval St", duval(322), (9, 13, 6),
         "Small wooden Bahamian-style house, 1829, with a separate cookhouse behind"),
    spot(17, "Wreckers' Lookout", "Shipwreck Museum and tower", "1 Whitehead St", whitehead(40), (20, 16, 20),
         "Wooden warehouse with an open timber lookout tower climbing out of it", "tower 65 ft (20 m)"),
    spot(18, "Turtle Cannery", "Thompson Fish House and Turtle Kraals", "200 Margaret St", ("map", 801.11, 561.67), (26, 16, 6),
         "Weathered timber sheds on the dock beside old turtle pens"),
    spot(19, "Captain Terry's", "Captain Tony's Saloon", "428 Greene St", ("map", 804.70, 559.30), (13, 20, 6),
         "Low 1850s building, once an ice house and the city morgue, now a dark bar"),
    spot(20, "The Green Parakeet", "Green Parrot", "601 Whitehead St", whitehead(601), (14, 16, 7),
         "Open-sided corner dive bar with shutters, a bar since 1890"),
    spot(21, "Blue Purgatory", "Blue Heaven", "729 Thomas St", ("map", 803.40, 551.90), (18, 16, 7),
         "Painted timber building around a dirt courtyard with trees, bright tables and chickens"),
    spot(22, "Haggerty Mansion", "Fogarty Mansion", "Duval and Caroline St", duval(250), (22, 18, 12),
         "Grand 1887 house with stacked porches"),
    spot(23, "Millionaire's House", "Curry Mansion", "511 Caroline St", ("map", 803.90, 557.75), (20, 18, 13),
         "Georgian Revival, 1905, white, deep verandas and a widow's walk"),
    spot(24, "Cigar Baron's House", "Eduardo H. Gato House", "1209 Virginia St", ("map", 790.28, 555.28), (22, 20, 10),
         "Cigar maker's mansion built around an inner courtyard"),
    spot(25, "The Armory", "The Armory", "600 White St", ("map", 794.17, 559.72), (20, 30, 10),
         "Wooden drill hall with square corner towers"),
    spot(26, "Casa Marea", "Casa Marina", "1500 Reynolds St", ("map", 789.40, 547.90), (74, 28, 18),
         "Mediterranean seaside hotel finished in 1920, arched ground floor, tiled roofs. Longer in real life; squeezed here"),
    spot(27, "Old Coast Guard Offices", "Old Coast Guard headquarters", "Front and Whitehead St", whitehead(75), (30, 13, 10),
         "Two-story harbor office building with arcades, now shops"),
    spot(28, "Fort Zachary", "Fort Zachary Taylor", "Truman Waterfront", ("free", 214, 812, 30), (76, 46, 9),
         "Low brick sea fort with gun arches in the walls and a grass parade ground. Much bigger in real life"),
    spot(29, "Fort East Martini", "East Martello Tower", "3501 South Roosevelt Blvd", ("free", 1000, 872, 0), (40, 40, 11),
         "Square brick tower inside low vaulted brick galleries, 1862", "tower 56 ft square, 36 ft high (17 x 17 x 11 m)"),
    spot(30, "Fort West Martini", "West Martello Tower", "1100 Atlantic Blvd", ("free", 716, 852, 0), (36, 28, 5),
         "Ruined brick arches on the beach with a garden growing inside, 1862"),
]

"""Palm Grove: six short holes on the sheltered end of Isla Paraíso, with greens, golfers and carts."""
import numpy as np
from shapely.geometry import LineString

from sol_paving import pieces
from sol_sites import settle

# tee, bend and green, in metres
HOLES = [((396, -806), (430, -790), (474, -790)), ((478, -818), (510, -806), (546, -814)), ((556, -748), (600, -740), (648, -742)), ((706, -752), (752, -736), (806, -736)), ((852, -768), (806, -782), (752, -794)), ((690, -872), (756, -866), (830, -848))]
WIDE = 11.0


def lay(island, shore):
    """Greens first, then the fairways between them, clear of roads and of the lake."""
    grass, dice = [], shore.dice
    for n, (tee, bend, green) in enumerate(HOLES):
        line = [tee, bend, green]
        settle(island, "golf_green", *line[-1], n * 40, f"Hole {n + 1}", 44)
        fairway = LineString(line).buffer(WIDE).difference(island.roads.buffer(3)).intersection(island.land.buffer(-4))
        grass += pieces(island, fairway, "lawn")
        island.block(LineString(line).buffer(WIDE * .8))
        start, end = np.array(line[0]), np.array(line[-1])
        for k in range(3):
            for spot in (start, end):
                x, y = spot + (dice.uniform(-5, 5), dice.uniform(-5, 5))
                shore.person("stand", "tourist", x, y, island.ground(x, y) + (.45 if spot is end else .08), dice.randrange(360))
        shore.carts.append((*(start + (7, 3)), dice.randrange(360)))
        shore.carts.append((*(end + (-13, 9)), dice.randrange(360)))
    return ["lawn", grass]

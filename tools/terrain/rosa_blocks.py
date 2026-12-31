"""The insides of Isla Rosa's blocks: an alley down the middle of each, small houses or a court behind the
street fronts, and the roofs above, joined by planks.

A block is the ground between the streets round it. The town is laid out to be fought over on foot, so
every block can be crossed: by its alley, through the open bay at the foot of each midrise, or over the top.
"""
import math

import numpy as np
from shapely.geometry import LineString, Point, box
from shapely.ops import polygonize, unary_union

import rosa_rules as rules
from kit_rosa_flats import DEEP, SHAFT, STOREY

REACH = box(-1500, 1800, 2000, 3300)          # Isla Rosa and nothing else
TALL = ("midrise", "midrise_long", "midrise_tall", "midrise_low")
# what goes behind the street fronts, by quarter: small houses or sheds with weights, how tight, and how many of the places get one
YARD = {
    rules.PEARL: ([("palafito", 5), ("shed", 1), ("drying_rack", 1), ("net_frame", 1), ("wash_line", .7), ("cook_shed", .6)], 1.7, .92), rules.CAMP: ([("palafito", 5), ("shelter", 3)], 1.6, .9), rules.BURNT: ([("burnt_house", 5), ("rubble", 2.4), ("yard_wall", 1.6), ("shelter", .5)], 2.0, .78),
    rules.BLOCKS: ([("palafito", 5), ("shed", 2), ("shelter", 1)], 1.9, .62), rules.HARBOR: ([("palafito", 6), ("shed", 1.2), ("net_frame", .8), ("wash_line", .9), ("cook_shed", .7), ("yard_wall", 1)], 1.7, .9), rules.MUD: ([("palafito", 1)], 1.6, .95), rules.IRON: ([("palafito", 4), ("shed", 1), ("yard_wall", 1), ("rubble", .6)], 1.8, .85),
    rules.WORKS: ([("shed", 2), ("container_rows", 2)], 5.0, .5),
}
COVER = ("yard_wall", "cistern", "yard_wall", "cook_shed", "yard_wall", "wash_line", "rubble", "cistern", "shed", "wash_line")          # behind the midrises, in turn
PLANK = 7.0          # how long the boards between roofs are


class Block:
    """One city block, with a frame laid along its longer side."""

    def __init__(self, shape, name):
        self.shape, self.name = shape, name
        ring = np.array(shape.minimum_rotated_rectangle.exterior.coords)
        sides = ring[1:3] - ring[:2]
        long = sides[int(np.argmax(np.hypot(*sides.T)))]
        self.way = long / np.hypot(*long)
        self.side = np.array([self.way[1], -self.way[0]])
        self.middle = np.array(shape.centroid.coords[0])
        self.turn = math.degrees(math.atan2(*self.way)) % 360

    def at(self, along, across):
        return self.middle + self.way * along + self.side * across


def largest(shape):
    return max(getattr(shape, "geoms", [shape]), key=lambda g: g.area)


def cells(island):
    """Every block on the island, west to east."""
    lines = [LineString([p[:2] for p in r["pts"]]) for r in island.plan["roads"]]
    lines = [line for line in lines if REACH.contains(line)]
    found = [largest(cell.difference(island.roads)) for cell in polygonize(unary_union(lines))]
    out = [Block(cell, island.district(*cell.representative_point().coords[0])) for cell in found if cell.area > 300]
    return sorted(out, key=lambda b: tuple(b.middle))


def holding(blocks, x, y):
    """The block a spot is in."""
    return next(b for b in blocks if b.shape.contains(Point(x, y)))


# ---- behind the fronts ----

def alleys(island, shore, dice):
    """Kept clear before anything is built: a way through each block from end to end. A third of the midrise blocks are
    closed at the ends, and there the only ways across are the open bays at the foot of the buildings."""
    for block in cells(island):
        if block.name in YARD and not (block.name == rules.BLOCKS and dice.random() < .34):
            alley(island, shore, block)


def alley(island, shore, block):
    """As straight as what already stands in the block allows."""
    reach = math.sqrt(block.shape.area) * 2
    solid = unary_union([island.shapes[i].buffer(1.3) for s in island.squares(block.shape) for i in island.cells.get(s, ())])
    for across in (0, 3, -3, 6, -6, 9, -9):
        line = largest_line(LineString([block.at(-reach, across), block.at(reach, across)]).intersection(block.shape.buffer(.4)))
        if line is not None and not solid.intersects(line) and line.length > 24:
            shore.path("dirt", 2.2, list(line.coords))
            island.block(line.buffer(1.5, cap_style=2))
            return


def largest_line(shape):
    lines = [g for g in getattr(shape, "geoms", [shape]) if g.geom_type == "LineString" and g.length > 1]
    return max(lines, key=lambda g: g.length) if lines else None


def rows(block, wide, deep):
    """Places on both sides of the alley, facing it, row behind row."""
    reach = math.sqrt(block.shape.area) * 1.6
    for n in range(4):
        for side in (1, -1):
            across = side * (2.0 + deep / 2 + n * (deep + 1.8))
            for along in np.arange(-reach, reach, wide):
                yield (*block.at(along + (n % 2) * wide / 2, across), block.turn + (90 if side < 0 else -90) + (180 if n % 2 else 0))


def stand(island, block, kind, spot, turn, gap):
    """Puts something down inside a block if there is room for it."""
    from populate import rectangle
    model = island.pick(kind, *spot)
    shape = rectangle(*spot, turn, *island.size_of(kind, model)[:2])
    if block.shape.contains(shape) and island.fits(shape, gap):
        island.put(kind, *spot, turn % 360, model, shape)


def fill(island, shore, block, dice):
    """Small houses, sheds and shelters wherever there is room left inside a block."""
    mix, gap, share = YARD[block.name]
    kinds, weights = [k for k, _ in mix], [n for _, n in mix]
    lead = island.size_of(kinds[0])
    for x, y, turn in rows(block, lead[0] + gap, lead[1] + (2.2 if kinds[0] == "palafito" else 0)):
        if dice.random() > share:
            continue
        stand(island, block, dice.choices(kinds, weights)[0], (x, y), turn + dice.uniform(-4, 4), gap)


def court(island, shore, block, dice):
    """What midrises have in the middle: a tank, a wreck, a goal and the tins to sit on. Something to get behind stands every
    few steps, first on one side of the alley and then on the other, so that the yard is crossed in short runs."""
    from sol_sites import settle
    turn = block.turn
    for kind, along, across, heading in (("water_point", 16, 0, turn + 90), ("goal", -18, 0, turn), ("burnt_car", 4, 5, turn + 30), ("shed", -30, 4, turn + 90)):
        if dice.random() < .55:
            settle(island, kind, *block.at(along, across), heading, "", 18)
    reach, first = math.sqrt(block.shape.area), dice.randrange(len(COVER))
    for n, along in enumerate(np.arange(-reach, reach, 6.6)):
        for row, across in enumerate((4.6, 11.0)):
            side = 1 if (n + row) % 2 else -1
            stand(island, block, COVER[(first + n * 2 + row) % len(COVER)], block.at(along + dice.uniform(-.8, .8), side * across), turn + 90 * ((n + row) // 2 % 2) + dice.uniform(-9, 9), .9)
    for _ in range(7):
        spot = block.at(dice.uniform(-32, 32), dice.uniform(-8, 8))
        shore.prop(dice.choice(("tyres", "crates", "chairs", "binbags", "laundry", "picnic_table")), *spot, dice.randrange(360))


# ---- over the top ----

def roofs(island):
    """Midrises you can get on top of: the item, how high the roof is and how far apart its ends are."""
    for item in island.items:
        if item["type"] in TALL and REACH.contains(Point(item["pos"][:2])):
            yield item, round((item["size"][2] - .9) / STOREY) * STOREY


def on_roof(item, across, along, up=0.0):
    """A spot on a building in its own metres (to its right, toward its front) as map metres."""
    a, (x, y, z) = math.radians(item["heading"]), item["pos"]
    return x + math.cos(a) * across + math.sin(a) * along, y - math.sin(a) * across + math.cos(a) * along, z + up


def planks(island, dice, share=.7):
    """Boards from the end of one roof to the start of the next, where the two are level and near enough. They lie along the front edge, where the parapet stops short."""
    from populate import rectangle
    tops, out = list(roofs(island)), []
    for a, high in tops:
        lane = a["size"][1] / 2 - DEEP / 2
        end = on_roof(a, a["size"][0] / 2, lane, high)
        for b, tall in tops:
            start = on_roof(b, -b["size"][0] / 2, b["size"][1] / 2 - DEEP / 2, tall)
            gap = math.dist(end[:2], start[:2])
            if a is not b and gap < PLANK - 1.6 and abs(end[2] - start[2]) < .5 and dice.random() < share:
                x, y = (end[0] + start[0]) / 2, (end[1] + start[1]) / 2
                turn = math.degrees(math.atan2(start[0] - end[0], start[1] - end[1])) % 360
                shape = rectangle(x, y, turn, 1.1, PLANK)
                island.items.append(dict(type="roof_plank", model=island.pick("roof_plank", x, y), pos=[round(x, 2), round(y, 2), round(max(end[2], start[2]), 2)], heading=round(turn, 1), size=[1.1, PLANK, .1], district=a["district"]))
                island.shapes.append(shape)
                out.append((a, b))
    return out


def stairs_at(item):
    """Where the foot of a midrise's stair is, and the way through beside it, in map metres."""
    w, d = item["size"][:2]
    return on_roof(item, -w / 2 + SHAFT / 2, d / 2 - DEEP / 2)[:2], on_roof(item, -w / 2 + SHAFT + 2.8, 0)[:2]


def run(island, shore, dice):
    """After the street fronts are up."""
    for block in cells(island):
        if block.name in YARD:
            if block.name == rules.BLOCKS:
                court(island, shore, block, dice)
            fill(island, shore, block, dice)
    return planks(island, dice)

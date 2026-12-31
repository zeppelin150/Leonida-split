"""The mangrove grove between Manatee, Sailor and Pelican Keys, and the old mango orchard.

mask() cuts the ground when the island is drawn; the rest plants it. Low mud islands with
winding channels wide enough for a skiff, thicker in the middle and ragged at the edges.
"""
import cv2
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.prepared import prep

from heights import fractal
from trace import UP

# layout units (2 m) on the padded map
PAD = (160, 150)
EDGE = [(1485, 45), (1590, 60), (1660, 58), (1720, 22), (1808, -14), (1898, 2), (1962, 34), (1938, 84), (1880, 146), (1856, 182), (1780, 192), (1680, 186), (1618, 184),
        (1590, 130), (1500, 116)]
CHANNELS = [([(1570, 100), (1660, 104), (1720, 92), (1790, 104), (1860, 96), (1960, 70)], 11), ([(1690, 40), (1700, 92), (1760, 134), (1840, 140), (1870, 190)], 8),
            ([(1790, 104), (1800, 134), (1764, 160), (1760, 200)], 7), ([(1500, 60), (1560, 84), (1600, 66)], 7)]
ORCHARD = [(1782, 20), (1810, 6), (1846, 2), (1880, 12), (1914, 36), (1892, 58), (1850, 64), (1812, 56), (1790, 42)]
# a boardwalk from Sailor Key across to Manatee Key
WALK = [(1735, 151), (1745, 130), (1768, 113), (1762, 90), (1776, 68), (1772, 57)]
MODELS = {"mango": ["veg_tree_mango_lrg_01", "veg_tree_mango_med_01"]}


def pixels(points):
    return np.round([((x + PAD[0]) * UP, (y + PAD[1]) * UP) for x, y in points]).astype(np.int32)


def bend(points):
    """Extra points so a channel curves."""
    from roads import smooth
    return list(smooth(points, 4).coords)


def mask(land, cfg):
    """Mud islands to add, given the land that is already there."""
    shape = land.shape
    inside = np.zeros(shape, np.uint8)
    cv2.fillPoly(inside, [pixels(EDGE)], 1)
    depth = np.clip(cv2.distanceTransform(inside, cv2.DIST_L2, 5) / 70, 0, 1)
    lumps = fractal(shape, 41, first=44, octaves=5) + fractal(shape, 43, first=190, octaves=2) * .42 + depth * 1.1 - .55
    mud = (lumps > 0) & (inside > 0)
    water = np.zeros(shape, np.uint8)
    for line, wide in CHANNELS:
        cv2.polylines(water, [pixels(bend(line))], False, 1, wide * UP // 2 + 6)
    highway = next(points for name, _, points in cfg["roads"] if name == "Overseas Highway")
    cv2.polylines(water, [np.round(np.array(bend(highway)) * UP).astype(np.int32)], False, 1, 56)
    mud &= water == 0
    mud = cv2.morphologyEx(mud.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(bool)
    return mud & ~land, cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 12)


def area(island, points):
    return Polygon(island.metres([(x + PAD[0], y + PAD[1]) for x, y in points])).buffer(0)


def growing(island):
    """A test for where mangroves may stand, giving the chance of one."""
    walk = LineString(island.metres([(x + PAD[0], y + PAD[1]) for x, y in bend(WALK)])).buffer(2.6)
    open_ground = area(island, EDGE).difference(area(island, ORCHARD).buffer(6)).difference(walk).difference(island.roads.buffer(7))
    allowed, dry, wade = prep(open_ground), prep(island.land.buffer(1)), prep(island.land.buffer(5))

    def chance(p):
        if not allowed.contains(p):
            return 0
        return .93 if dry.contains(p) else .5 if wade.contains(p) else 0
    return chance


def trees(island, dice, apart=4.4):
    """Mangroves on the mud and wading a few metres out from it."""
    x0, y0, x1, y1 = area(island, EDGE).bounds
    chance = growing(island)
    for x in np.arange(x0, x1, apart):
        for y in np.arange(y0, y1, apart):
            p = Point(x + dice.uniform(-1.9, 1.9), y + dice.uniform(-1.9, 1.9))
            if dice.random() < chance(p):
                yield "mangrove", p.x, p.y, max(island.ground(p.x, p.y), -.7)


def orchard(island, dice, row=7.5):
    """Mango trees in lines on Manatee Key's high ground, with gaps where old ones died."""
    zone = prep(area(island, ORCHARD).intersection(island.land.buffer(-9)))
    x0, y0, x1, y1 = area(island, ORCHARD).bounds
    for x in np.arange(x0, x1, row):
        for y in np.arange(y0, y1, row):
            p = Point(x + dice.uniform(-.6, .6), y + dice.uniform(-.6, .6))
            if zone.contains(p) and not island.busy.intersects(p.buffer(2)) and island.clear(p.buffer(2.6)) and dice.random() < .92:
                yield "mango", p.x, p.y, island.ground(p.x, p.y)


def points(island):
    """Every grove and orchard tree, ready for the placements file."""
    import random
    import keys_catalog
    dice = random.Random("grove")
    return [[kind, dice.choice(keys_catalog.POINTS[kind]), round(x, 1), round(y, 1), round(z, 2), dice.randrange(360)]
            for source in (trees, orchard) for kind, x, y, z in source(island, dice)]

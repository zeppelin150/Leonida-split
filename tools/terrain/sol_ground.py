"""Turns the drawn land of Islas del Sol into the masks and the sea floor that heights.py works from.

The banks lie three metres down with grass and coral on them. At their lip they fall off a wall into
deep water, on the ocean side and round the bay between the islands. The sand ribbons are long low
dunes on the inner side of the eastern bank, pale on top and dark with grass in the troughs.
"""
import cv2
import numpy as np

import layout_rosa
import roads
import sol_land as land
from heights import distance_m, ease, fractal
from trace import UP, ellipse

CELL = land.SCALE / UP


def cells(points):
    """Map cells for points in metres."""
    return np.round(np.array([land.px(p) for p in points]) * UP).astype(np.int32)


def rounded(points):
    ring = [*points[-2:], *points, *points[:3]]
    line = np.array(roads.smooth(ring, 6.0).coords)
    first, last = (int(np.argmin(np.hypot(*(line - np.array(points[0])).T + np.where(mask, 0, 1e9)))) for mask in (np.arange(len(line)) < len(line) / 2, np.arange(len(line)) >= len(line) / 2))
    return line[first:last]


def filled(shape, outlines, soft=True):
    out = np.zeros(shape, np.uint8)
    for points in outlines:
        cv2.fillPoly(out, [cells(rounded(points) if soft else points)], 1)
    return out


def signed(mask):
    """Metres inside (plus) or outside (minus) a mask."""
    return (cv2.distanceTransform(mask, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - mask, cv2.DIST_L2, 5)) * CELL


def shore_strips(shape, wanted):
    """Sand along stretches of shore, 1 at the water and fading inland. `wanted` says whether pink ones or the others."""
    out = np.zeros(shape, np.float32)
    for line, wide, pink in land.SANDS:
        if pink == wanted:
            mask = np.ones(shape, np.uint8)
            cv2.polylines(mask, [cells(roads.smooth(line, 8.0).coords)], False, 0, 1)
            out = np.maximum(out, np.clip((wide - cv2.distanceTransform(mask, cv2.DIST_L2, 5) * CELL) / 16, 0, 1))
    return out


def shoreline(shape):
    """Everything that is land, with a natural wobble except where the shore is built."""
    drawn = signed(filled(shape, land.LAND.values()))
    firm = cv2.GaussianBlur(filled(shape, land.FIRM, soft=False).astype(np.float32), (0, 0), 20)
    wobble = fractal(shape, 5, first=26, octaves=5) * 26 * (1 - np.clip(firm * 1.6, 0, 1))
    small = np.clip(drawn / 60 + 1.4, .45, 1)          # little cays keep their shape
    out = drawn + wobble * small > 0
    ponds = signed(filled(shape, land.PONDS.values())) + fractal(shape, 8, first=60, octaves=3) * 9 > 0
    gap = signed(filled(shape, [land.GAP], soft=False)) + fractal(shape, 9, first=120, octaves=3) * 5 > 0
    out &= ~ponds & ~gap & (filled(shape, land.BASINS, soft=False) == 0)
    return cv2.morphologyEx(out.astype(np.uint8), cv2.MORPH_OPEN, ellipse(9)).astype(bool)


def masks(cfg):
    """land, sand, built, reef and our own: rose (pink sand), rock (cliffs) and brine (the salt lake)."""
    shape = (land.SIZE[1] * UP, land.SIZE[0] * UP)
    ground = shoreline(shape)
    rose, pale = shore_strips(shape, True), shore_strips(shape, False)
    rock = np.zeros(shape, np.float32)
    for outline, high in land.CLIFFS:
        rock = np.maximum(rock, cv2.GaussianBlur(filled(shape, [outline]).astype(np.float32), (0, 0), 6) * high)
    sand = np.maximum(rose, pale) * ground * (1 - np.clip(rock / 6, 0, 1))
    yard = [land.wharf(0, 0), land.wharf(566, 0), land.wharf(566, 116), land.wharf(0, 116)]
    quays = np.maximum(filled(shape, [land.FIRM[7], yard], soft=False) * np.float32(.95), filled(shape, [land.FIRM[n] for n in (0, 2)], soft=False) * np.float32(.38))          # bare at the cargo ports, trodden on the other two
    built = cv2.GaussianBlur(np.maximum(quays, city(shape, cfg)), (0, 0), 9) * (1 - sand)
    brine = cv2.dilate(filled(shape, [land.PONDS["salina"]]), ellipse(41)).astype(np.float32)
    return dict(land=ground, sand=sand, built=built, dust=cv2.GaussianBlur(quarters(shape, cfg, layout_rosa.BARE), (0, 0), 7), ash=cv2.GaussianBlur(quarters(shape, cfg, {"Los Quemados": 1.0}), (0, 0), 9), reef=reef(shape), rose=rose, rock=rock * ground, brine=cv2.GaussianBlur(brine, (0, 0), 8), land_src=ground[::UP, ::UP])


def city(shape, cfg):
    return quarters(shape, cfg, dict(downtown=.46, mixed=.40, homes=.26, industry=.72, marina=.44, resort=.16, airport=.2), "kind")


def quarters(shape, cfg, weight, by="name"):
    """The districts, each filled with its weight."""
    out = np.zeros(shape, np.float32)
    for d in cfg["districts"]:
        cv2.fillPoly(out, [np.round(np.array(d["area"]) * UP).astype(np.int32)], weight.get(d[by], 0.0))
    return out


# ---- under water ----

def waves(shape):
    """The sand ribbons: -1 in the troughs to 1 on the crests, and how strongly they show."""
    zone = cv2.GaussianBlur(filled(shape, [land.RIBBONS]).astype(np.float32), (0, 0), 46)
    rows, cols = np.indices(shape, dtype=np.float32)
    along = (rows * .93 + cols * .36) * CELL
    bend = fractal(shape, 31, first=9, octaves=3) * 150 + fractal(shape, 32, first=30, octaves=2) * 26
    phase = (along + bend) / 86 * 2 * np.pi
    crest = np.sin(phase + .55 * np.sin(phase))          # steep on one side, as currents leave them
    return crest, zone


def reef(shape):
    """0 for bare sand, 1 for coral and grass."""
    inside = signed(filled(shape, [b for b, _ in land.BANKS]))
    lip = np.exp(-((inside - 45) / 60) ** 2)
    patches = np.clip(fractal(shape, 17, first=30, octaves=5) * 1.7 + .15, 0, 1)
    crest, zone = waves(shape)
    out = np.clip(lip * .9 + patches * .75, 0, 1)
    return out * (1 - zone) + np.clip(.45 - crest * .75, 0, 1) * zone


def bank_floor(shape):
    noise = fractal(shape, 21, first=16, octaves=5)
    floor = np.full(shape, land.DEEP, np.float32)
    for outline, middle in land.BANKS:
        inside = signed(filled(shape, [outline])) + noise * 70
        top = land.EDGE + (middle - land.EDGE) * ease(inside / 330)
        wall = land.EDGE + (land.DEEP - land.EDGE) * ease(-inside / land.WALL)
        floor = np.maximum(floor, np.where(inside > 0, top, wall))
    crest, zone = waves(shape)
    shallow = np.clip(1 + floor / 14, 0, 1)
    return floor + noise * 1.5 * shallow + crest * zone * 1.25


def dig(floor, offshore):
    """Harbors with steep sides, then the ways in to them."""
    for outline, depth, *steep in land.HARBORS:
        blend = np.clip(cv2.GaussianBlur(filled(floor.shape, [outline], soft=False).astype(np.float32), (0, 0), 24) * 1.7 - .1, 0, 1)
        floor = floor * (1 - blend) + np.minimum(floor, np.maximum(depth, -.8 - offshore * (steep or [1.1])[0])) * blend
    for line, flat, rim, depth in land.LANES:
        lane = np.ones(floor.shape, np.uint8)
        cv2.polylines(lane, [cells(line)], False, 0, 1)
        blend = ease((rim - cv2.distanceTransform(lane, cv2.DIST_L2, 5) * CELL) / (rim - flat))
        floor = floor * (1 - blend) + np.minimum(floor, np.maximum(depth, -.35 - offshore * .26)) * blend
    return floor


def bed(found, cfg, cell):
    """The whole sea floor: banks, walls, a gentle slope off every beach, and dredged water."""
    shape = found["land"].shape
    offshore = distance_m(~found["land"], cell)
    ragged = np.maximum(offshore * (1 + .35 * fractal(shape, 52, first=40, octaves=3)), 0)
    shelving = -.3 - ragged * (.038 + .22 * np.clip(cv2.GaussianBlur(found["rock"], (0, 0), 24) / 5, 0, 1)) - np.maximum(ragged - 90, 0) * .05 - np.maximum(offshore - 150, 0) * .6
    floor = np.minimum(np.maximum(bank_floor(shape), shelving), -.25)
    floor = np.where(found["brine"] > .5, np.maximum(floor, -.32), floor)
    return holes(dig(floor, offshore))


def away_from(shape, spot):
    """Metres from every cell to a spot."""
    rows, cols = np.indices(shape, dtype=np.float32)
    return np.hypot((cols / UP - land.SIZE[0] / 2) * land.SCALE - spot[0], (land.SIZE[1] / 2 - rows / UP) * land.SCALE - spot[1])


def holes(floor):
    """The blue holes: over the edge to a ledge eleven metres down, then straight on to the bottom."""
    ragged = fractal(floor.shape, 63, first=90, octaves=3) * 5
    for spot, reach in land.HOLES:
        inside = reach + ragged - away_from(floor.shape, spot)
        floor = np.where(inside > 0, np.minimum(floor, -2.5 - 8.5 * ease(inside / 5) - 47 * ease((inside - 9) / 11)), floor)
    return floor


def cliffs(ground, found, cell):
    """Rock that stands straight up out of the water, uneven on top."""
    inland = distance_m(found["land"], cell)
    rough = 1 + .12 * fractal(ground.shape, 44, first=70, octaves=3)
    middle, spread, high = land.SWELL
    swell = high * np.exp(-(away_from(ground.shape, middle) / spread) ** 2 / 2)
    return np.maximum(ground, np.maximum(np.minimum(found["rock"] * rough, .4 + inland * 1.5), np.minimum(swell, .4 + inland * 1.9)))

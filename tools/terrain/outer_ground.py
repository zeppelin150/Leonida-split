"""Ground beyond the main map: the manor's island, the far keys to the east and the lighthouse reefs.

Each patch is a small height field of its own that shelves gently down to the open sea floor
round it (open_sea.py). Where two overlap the higher one is what you see and stand on. The far
keys were drawn for a chain running west and then turned round, so their shapes are read from
east to west.
Positions are metres from the main island's centre, east then north.
"""
import cv2
import numpy as np

import deep_holes
import open_sea
import surface
from heights import fractal

LEVEL = 2.4                                  # ground round the manor
MOAT_IN, MOAT_OUT = (62.0, 50.0), (82.0, 70.0)          # half sizes, east then north
CHANNELS = ((40.0, 1), (-40.0, -1))          # where each leaves the moat, and which shore it runs to
CHANNEL = 8.0
MANOR = (-2190.0, -70.0)
TURNED = {"boca_grande", "marques", "west_light"}
BLUR = 160.0                                 # metres over which a patch takes on the open floor's colours
TUCK = .04                                   # how far a patch's edge sits above the open floor


def grid(size, cell):
    """East and north of every sample, from the patch's own centre."""
    cols, rows = int(size[0] / cell) + 1, int(size[1] / cell) + 1
    x, y = np.linspace(-size[0] / 2, size[0] / 2, cols, dtype=np.float32), np.linspace(size[1] / 2, -size[1] / 2, rows, dtype=np.float32)
    return np.meshgrid(x, y)


def ease(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


def settle(bed, floor, x, y, size, reach, noise):
    """Turns a patch's own seabed into the open sea floor toward its edges, along an uneven line."""
    away = (np.abs(x / size[0] * 2) ** 2.6 + np.abs(y / size[1] * 2) ** 2.6) ** (1 / 2.6)
    edge = (1 - away) * min(size) / 2 + np.minimum(noise * reach * .5, 0)
    blend = ease(1 - edge / reach)
    return bed * (1 - blend) + np.minimum(floor + TUCK, -.5) * blend


def from_shore(land, cell):
    """Metres inland (positive) or offshore (negative)."""
    if not land.any():
        return np.full(land.shape, -999.0, np.float32)
    inside = cv2.distanceTransform(land.astype(np.uint8), cv2.DIST_L2, 5) * cell
    return inside - cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5) * cell


def low_key(land, cell, top, slope, noise):
    """A low sandy island with a shallow shelf round it."""
    d = from_shore(land, cell)
    ground = top * (1 - np.exp(-np.maximum(d, 0) / 16)) + .12 + noise * .25 * np.clip(d / 30, 0, 1)
    bed = -.15 + np.minimum(d, 0) * slope + noise * .5 * np.clip(-d / 40, 0, 1)
    return np.where(land, np.maximum(ground, .12), np.minimum(bed, -.12))


def manor(x, y, cell, noise):
    round_ = (np.abs(x) / 126) ** 3 + (np.abs(y) / 112) ** 3 + noise * .16
    land = round_ < 1
    d = from_shore(land, cell)
    berth = ease(1.6 - np.hypot((x - 176) / 46, y / 44))          # dredged for the yacht at the end of the pier
    bed = np.minimum(-.3 + d * .034 + noise * .4, -.12)
    height = np.where(land, LEVEL * (1 - np.exp(-np.maximum(d, 0) / 6)) + .1, bed * (1 - berth) + np.minimum(bed, -4.6) * berth)
    court = ease((np.minimum(100 - np.abs(x), 88 - np.abs(y))) / 8)
    height = height * (1 - court) + LEVEL * court
    lip = .7
    dug = (np.abs(x) < MOAT_OUT[0] + lip) & (np.abs(y) < MOAT_OUT[1] + lip) & ~((np.abs(x) < MOAT_IN[0] - lip) & (np.abs(y) < MOAT_IN[1] - lip))
    for at, way in CHANNELS:
        dug |= (np.abs(x - at) < CHANNEL / 2 + lip) & (y * way > MOAT_IN[1] + 4) & (y * way < 185)
    return np.where(dug, np.minimum(height, -4.6), height)


def boca_grande(x, y, cell, noise):
    body = (x / 330) ** 2 + ((y - 40 * np.sin(x / 140)) / 175) ** 2 + noise * .5
    lagoon = ((x - 58) / 122) ** 2 + ((y - 32) / 66) ** 2 + noise * .16 < 1          # the lake round El Ojo
    spit = (np.abs(y + 235 + x * .12) < 13 + noise * 8) & (np.abs(x + 30) < 190)
    height = low_key((body < 1) & ~lagoon | spit, cell, 1.5, .022, noise)
    flats = ease(1 - np.hypot((x + 40) / 260, (y + 330) / 90))          # a sandbar to stand on, waist deep
    return np.where(height < 0, height * (1 - flats) + np.minimum(-1.05, height * 0 - 1.05) * flats, height)


def marques(x, y, cell, noise):
    """A broken ring of mangrove keys round a shallow lagoon. The Blue Hole is off its far side (deep_holes.py)."""
    out, around = np.hypot(x / 760, y / 560), np.arctan2(y, x)
    width = .034 + .055 * (np.sin(around * 3 + 1) + .7 * np.sin(around * 7 + 2)) + noise * .06
    height = low_key(np.abs(out - 1) < width, cell, 1.3, .02, noise)
    lagoon = ease((1.02 - out) * 8)
    return np.where(height < 0, height * (1 - lagoon) + np.maximum(height, -1.5 + noise * .4) * lagoon, height)


def reef_with(cay):
    """A round reef for a lighthouse, with or without a strip of sand showing."""
    def shape(x, y, cell, noise):
        away = np.hypot(x, y * 1.3)
        top = -2.2 - away * .016 + noise * 1.5
        sand = 1.2 - np.hypot(x - 70, (y + 10) * 2.6) * .045 + noise * .3
        height = np.maximum(np.minimum(top, -1.0), sand if cay else -99)
        return np.where(np.abs(height) < .1, .12 * np.sign(height + .001), height)
    return shape


# key: (title, centre, size, metres per sample, shape, reach of the slope at its edges)
PATCHES = {
    "manor": ("Cayo Ocaso", MANOR, (720, 680), 1.0, manor, 150),
    "boca_grande": ("Boca Grande Key", (3780, -150), (1700, 1500), 2.0, boca_grande, 380),
    "marques": ("Marqués Keys", (5750, -150), (3000, 2300), 2.5, marques, 300),
    "sandy_light": ("Sandy Key", (-900, -2350), (800, 800), 2.5, reef_with(True), 230),
    "east_light": ("Overseas Reef", (1500, -2250), (760, 760), 2.5, reef_with(False), 230),
    "north_light": ("Smitten Shoal", (-700, 2300), (900, 900), 2.5, reef_with(False), 330),
    "west_light": ("Rebecca Shoal", (4650, -1500), (760, 760), 2.5, reef_with(False), 230),
}


def colours(height, noise, cell):
    """Sand at the edges, scrub inland, and the same seabed tones as the main map."""
    blank = np.empty(height.shape + (3,), np.float32)
    ground, bed = blank.copy(), blank
    ground[:], bed[:] = surface.SAND, surface.SEABED
    inland = from_shore(height > 0, cell)
    ground = surface.mix(ground, surface.GRASS, (inland - 11) / 12 + noise * .7)
    ground = surface.mix(ground, surface.FOREST, (inland - 26) / 30 + noise * .9)
    bed = surface.mix(bed, surface.REEF, .35 + noise)
    bed = surface.mix(bed, surface.DEEP, -height / 22.0)
    out = np.where((height > 0)[..., None], ground, bed) * (1 + noise * .1)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


class Outer:
    """Every patch and the open floor between them, worked out once from the main map's heights."""

    def __init__(self, main, size):
        self.patches, self.floor, self.main, self.sea = [], open_sea.build(main, size), size, None
        for n, (key, (title, centre, size, cell, shape, reach)) in enumerate(PATCHES.items()):
            x, y = grid(size, cell)
            noise = fractal(x.shape, 40 + n, first=8, octaves=4)[:, ::-1 if key in TURNED else 1]
            height = shape(-x if key in TURNED else x, y, cell, noise)
            floor = open_sea.sample(self.floor, x + centre[0], y + centre[1])
            height = np.where(height < 0, settle(height, floor, x, y, size, reach, noise), height)
            height = deep_holes.dig(dict(key=key, centre=centre), height, x, y).astype(np.float32)
            self.patches.append(dict(key=key, title=title, centre=centre, size_m=size, cell=cell, height=height, noise=noise))

    def __getitem__(self, key):
        return next(p for p in self.patches if p["key"] == key)

    def ground(self, x, y, base=None):
        """The highest of the patches here and the main map, or the open floor where there is neither."""
        for p in self.patches:
            u, v = (x - p["centre"][0]) / p["size_m"][0] + .5, .5 - (y - p["centre"][1]) / p["size_m"][1]
            if 0 <= u < 1 and 0 <= v < 1:
                rows, cols = p["height"].shape
                here = float(p["height"][int(v * (rows - 1) + .5), int(u * (cols - 1) + .5)])
                base = here if base is None else max(base, here)
        return open_sea.at(self.floor, x, y) if base is None else base

    def sea_picture(self):
        """Colours for the open floor."""
        if self.sea is None:
            self.sea = colours(self.floor, fractal(self.floor.shape, 78, first=20, octaves=4), open_sea.CELL)
        return self.sea

    def picture(self, patch):
        """Colours for a patch, turning into the open floor's own toward its edges so that no line shows where they meet."""
        x, y = grid(patch["size_m"], patch["cell"])
        shade = colours(patch["height"], patch["noise"], patch["cell"]).astype(np.float32)
        around = open_sea.sample(self.sea_picture().astype(np.float32), x + patch["centre"][0], y + patch["centre"][1])
        inside = np.minimum(patch["size_m"][0] / 2 - np.abs(x), patch["size_m"][1] / 2 - np.abs(y))
        blend = (ease(1 - inside / BLUR) * (patch["height"] < 0))[..., None]
        shade = (shade * (1 - blend) + around * blend).astype(np.uint8)
        if patch["key"] == "manor":
            lawn = ease(np.minimum(98 - np.abs(x), 86 - np.abs(y)) / 6) * (patch["height"] > 1)
            shade = surface.mix(shade.astype(np.float32), (104, 140, 62), lawn).astype(np.uint8)
        return shade

    def rings(self, patch):
        """Outlines of its land, for names and planting."""
        found, _ = cv2.findContours((patch["height"] > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cx, cy = patch["centre"]
        out = []
        for line in found:
            line = cv2.approxPolyDP(line, 1.5, True)[:, 0]
            if len(line) > 3:
                out.append([[round(float(c * patch["cell"] - patch["size_m"][0] / 2 + cx), 1), round(float(patch["size_m"][1] / 2 - r * patch["cell"] + cy), 1)] for c, r in line])
        return out

"""Builds a height field in metres (sea level 0) from the traced masks."""
import cv2
import numpy as np

from trace import UP


STEEPEST = 0.06          # metres down for each metre out from a shore
DREDGED = 0.26           # the same beside a dug channel


def distance_m(mask, cell):
    return cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5) * cell


def fractal(shape, seed, first=6, octaves=5):
    """Smooth noise in about -1..1."""
    rng = np.random.default_rng(seed)
    total, amp, norm = np.zeros(shape, np.float32), 1.0, 0.0
    for i in range(octaves):
        n = first * 2 ** i
        grid = rng.standard_normal((n, int(n * shape[1] / shape[0]) + 1)).astype(np.float32)
        total += amp * cv2.resize(grid, shape[::-1], interpolation=cv2.INTER_CUBIC)
        norm += amp
        amp *= 0.5
    return total / norm


def hill_field(shape, hills):
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32) / UP
    out = np.zeros(shape, np.float32)
    for x, y, radius, metres in hills:
        out += metres * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * (radius * 0.62) ** 2))
    return out


def land_heights(masks, cfg, cell):
    inland = distance_m(masks["land"], cell)
    ramp = 1 - np.exp(-inland / cfg["base_reach"] * 2.2)
    shape = inland.shape
    noise = fractal(shape, 7) * cfg["noise"] * (1 - 0.65 * masks["built"])
    ground = 0.9 + (cfg["base_height"] + hill_field(shape, cfg["hills"]) + noise) * ramp
    beach = 0.05 + inland * 0.055 + inland * inland * 0.0004
    hard = np.clip((masks["built"] - 0.45) * 5, 0, 1) * (1 - masks["sand"])
    return np.maximum(np.minimum(ground, beach + 1.5 * hard), 1.6 * hard)


def flatten(height, land, cfg, cell):
    for poly, metres in cfg["flats"]:
        mask = np.zeros(height.shape, np.uint8)
        cv2.fillPoly(mask, [np.array(poly, np.int32) * UP], 1)
        away = distance_m(mask == 0, cell)
        blend = np.clip(1 - away / 70.0, 0, 1)
        blend = blend * blend * (3 - 2 * blend) * land
        height = height * (1 - blend) + metres * blend
    return height


def seabed(masks, cfg, cell):
    offshore = cv2.GaussianBlur(distance_m(~masks["land"], cell), (0, 0), 14)
    slope = -(0.35 + offshore * cfg["shore_slope"])
    deep = cfg["deep"] * (1 - np.exp(slope / -cfg["deep"] * 1.4))
    noise = fractal(offshore.shape, 21, first=10)
    shelf = cfg["shelf"] + noise * 0.9
    reef = np.clip(masks["reef"] * 1.5, 0, 1)
    reef = reef * reef * (3 - 2 * reef)
    bed = deep * (1 - reef) + np.maximum(deep, shelf) * reef
    return np.minimum(bed + noise * 0.05 * np.abs(bed), -0.25)


def dredge(bed, masks, cfg, cell):
    offshore = distance_m(~masks["land"], cell)
    for x0, y0, x1, y1, depth in cfg["harbours"]:
        box = np.zeros(bed.shape, np.float32)
        box[y0 * UP:y1 * UP, x0 * UP:x1 * UP] = 1
        box = cv2.GaussianBlur(box, (0, 0), 14)
        wall = np.maximum(depth, -0.6 - offshore * 0.6)
        bed = bed * (1 - box) + np.minimum(bed, wall) * box
    return bed


def ease(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


def sink(bed, shelving, blend, depth):
    return bed * (1 - blend) + np.minimum(bed, np.maximum(depth, shelving)) * blend


def scour(bed, masks, cfg, cell):
    """Deep water along the north edge of the map or all round it, dredged ship lanes, and wide bowls under the two freighters.

    Nothing falls away faster than STEEPEST from a shore, so islands near the edge still have a
    beach that shelves.
    """
    rows, cols = np.indices(bed.shape, dtype=np.float32)
    offshore = distance_m(~masks["land"], cell)
    shelving = -.35 - offshore * STEEPEST
    if "deep_north" in cfg:
        reach, depth = cfg["deep_north"]
        bed = sink(bed, shelving, ease(1 - rows * cell / reach), depth)
    if "drop_off" in cfg:
        reach, depth = cfg["drop_off"]
        edge = np.minimum(np.minimum(rows, bed.shape[0] - 1 - rows), np.minimum(cols, bed.shape[1] - 1 - cols)) * cell
        bed = sink(bed, shelving, ease(1 - edge / reach), depth)
    for points, flat, rim, depth in cfg.get("ship_lanes", ()):
        lane = np.zeros(bed.shape, np.uint8)
        cv2.polylines(lane, [np.array(points, np.int32) * UP], False, 1)
        bed = sink(bed, -.35 - offshore * DREDGED, ease((rim - distance_m(lane == 0, cell)) / (rim - flat)), depth)
    for x, y, flat, rim, depth in cfg.get("hollows", ()):
        blend = ease((rim - np.hypot(cols - x * UP, rows - y * UP) * cell) / (rim - flat))
        bed = bed * (1 - blend) + np.minimum(bed, depth) * blend
    return bed


def build(masks, cfg):
    cell = cfg["metres_per_px"] / UP
    land = masks["land"]
    ground = land_heights(masks, cfg, cell)
    ground = flatten(cv2.GaussianBlur(ground.astype(np.float32), (0, 0), 2.0), land, cfg, cell)
    if "mud" in masks:
        ground = np.where(masks["mud"], np.minimum(ground, 0.38), ground)
    if "rock" in masks:
        ground = cfg["cliffs"](ground, masks, cell)
    bed = cfg["bed"](masks, cfg, cell) if "bed" in cfg else scour(dredge(seabed(masks, cfg, cell), masks, cfg, cell), masks, cfg, cell)
    if "grove" in masks:
        bed = bed * (1 - masks["grove"]) + np.maximum(bed, -1.1) * masks["grove"]
    height = np.where(land, np.maximum(ground, 0.12), np.minimum(bed, -0.12)).astype(np.float32)
    return height, cell

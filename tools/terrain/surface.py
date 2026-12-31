"""Paints the bare-terrain colour map: sand, scrub, forest, cleared ground, seabed."""
import cv2
import numpy as np

from heights import fractal
from trace import UP

SAND = (232, 214, 172)
GRASS = (124, 146, 74)
FOREST = (62, 96, 48)
MUD = (74, 82, 52)
CLEARED = (186, 176, 158)
RUNWAY = (92, 94, 98)
APRON = (150, 150, 146)
PAINT = (236, 236, 228)
REEF = (150, 186, 160)
SEABED = (196, 196, 160)
DEEP = (70, 104, 112)
ROSE = (243, 196, 186)
ROCK = (168, 160, 144)
BRINE = (226, 142, 148)
DUST, ASH = (172, 154, 128), (96, 88, 80)


def mix(base, colour, weight):
    w = np.clip(weight, 0, 1)[..., None]
    return base * (1 - w) + np.array(colour, np.float32) * w


def strip(start, end, width_px):
    """Outline of a runway from its centre line."""
    a, b = np.array(start, float), np.array(end, float)
    side = np.array([a[1] - b[1], b[0] - a[0]]) / np.hypot(*(b - a)) * width_px / 2
    return [a + side, b + side, b - side, a - side]


def runway_shapes(cfg):
    if "runways" not in cfg:
        return [cfg["flats"][0][0]]
    return [strip(a, b, width / cfg["metres_per_px"]) for _, a, b, width in cfg["runways"]]


def fill_all(shape, outlines):
    out = np.zeros(shape, np.uint8)
    for line in outlines:
        cv2.fillPoly(out, [np.round(np.array(line, float) * UP).astype(np.int32)], 1)
    return out.astype(np.float32)


def centre_lines(shape, cfg, dash=26, gap=20):
    """Dashed white centre lines, in metres."""
    out = np.zeros(shape, np.uint8)
    for _, a, b, _ in cfg.get("runways", ()):
        a, b = np.array(a, float) * UP, np.array(b, float) * UP
        span = np.hypot(*(b - a))
        step = UP / cfg["metres_per_px"]
        for s in np.arange(40 * step, span - 40 * step, (dash + gap) * step):
            ends = [tuple(int(v) for v in a + (b - a) * t / span) for t in (s, s + dash * step)]
            cv2.line(out, *ends, 1, 2)
    return out.astype(np.float32)


def pad_rings(shape, cfg):
    """A painted circle for each helipad, radius in metres."""
    out = np.zeros(shape, np.uint8)
    for x, y, radius in cfg.get("helipads", ()):
        cv2.circle(out, (round(x * UP), round(y * UP)), round(radius * UP / cfg["metres_per_px"]), 1, 2)
        cv2.circle(out, (round(x * UP), round(y * UP)), 2, 1, -1)
    return out.astype(np.float32)


def paint(masks, height, cfg):
    shape = height.shape
    detail = fractal(shape, 3, first=40, octaves=4)
    built = cv2.GaussianBlur(masks["built"], (0, 0), 26)
    ground = np.empty(shape + (3,), np.float32)
    ground[:] = GRASS
    ground = mix(ground, FOREST, 0.55 + detail * 0.9 - built * 1.1)
    ground = mix(ground, CLEARED, built * 1.5 - 0.35 + detail * 0.25)
    if "dust" in masks:
        ground = mix(ground, DUST, masks["dust"] * (1.05 + detail * .5))
        ground = mix(ground, ASH, masks["ash"] * (.72 + detail * 1.3))
    ground = mix(ground, SAND, masks["sand"] * 1.6)
    ground = mix(ground, SAND, 1.2 - height * 1.6)
    if "mud" in masks:
        ground = mix(ground, MUD, cv2.GaussianBlur(masks["mud"].astype(np.float32), (0, 0), 2) * 1.2)
    if "rock" in masks:
        ground = mix(ground, ROSE, masks["rose"] * 1.5 * (masks["rock"] < 3))
        ground = mix(ground, ROCK, np.clip(masks["rock"] / 5, 0, 1) * (1.15 - height / 26) + detail * .5 * (masks["rock"] > 1))
    ground = mix(ground, APRON, fill_all(shape, cfg.get("aprons", ())) * 0.9)
    ground = mix(ground, RUNWAY, fill_all(shape, runway_shapes(cfg)) * 0.9)
    ground = mix(ground, PAINT, np.maximum(centre_lines(shape, cfg), pad_rings(shape, cfg)))
    bed = np.empty_like(ground)
    bed[:] = SEABED
    bed = mix(bed, REEF, masks["reef"] * 0.8 + detail * 0.5)
    if "brine" in masks:
        bed = mix(mix(bed, ROSE, masks["rose"] * .8), BRINE, masks["brine"])
    bed = mix(bed, DEEP, -height / 22.0)
    out = np.where(masks["land"][..., None], ground, bed)
    out *= (1 + detail * 0.10)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

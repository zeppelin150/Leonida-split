"""Paints the bare-terrain colour map: sand, scrub, forest, cleared ground, seabed."""
import cv2
import numpy as np

from heights import fractal
from trace import UP

SAND = (232, 214, 172)
GRASS = (124, 146, 74)
FOREST = (62, 96, 48)
CLEARED = (186, 176, 158)
RUNWAY = (92, 94, 98)
REEF = (150, 186, 160)
SEABED = (196, 196, 160)
DEEP = (70, 104, 112)


def mix(base, colour, weight):
    w = np.clip(weight, 0, 1)[..., None]
    return base * (1 - w) + np.array(colour, np.float32) * w


def paint(masks, height, cfg):
    shape = height.shape
    detail = fractal(shape, 3, first=40, octaves=4)
    built = cv2.GaussianBlur(masks["built"], (0, 0), 26)
    ground = np.empty(shape + (3,), np.float32)
    ground[:] = GRASS
    ground = mix(ground, FOREST, 0.55 + detail * 0.9 - built * 1.1)
    ground = mix(ground, CLEARED, built * 1.5 - 0.35 + detail * 0.25)
    ground = mix(ground, SAND, masks["sand"] * 1.6)
    ground = mix(ground, SAND, 1.2 - height * 1.6)
    runway = np.zeros(shape, np.uint8)
    cv2.fillPoly(runway, [np.array(cfg["flats"][0][0], np.int32) * UP], 1)
    ground = mix(ground, RUNWAY, runway.astype(np.float32) * 0.9)
    bed = np.empty_like(ground)
    bed[:] = SEABED
    bed = mix(bed, REEF, masks["reef"] * 0.8 + detail * 0.5)
    bed = mix(bed, DEEP, -height / 22.0)
    out = np.where(masks["land"][..., None], ground, bed)
    out *= (1 + detail * 0.10)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

"""Masks for islands that are drawn as shapes, in place of tracing a picture."""
import cv2
import numpy as np

from heights import fractal
from trace import UP, ellipse


def rounded(points, passes=2):
    """Chaikin corner cutting on a closed outline."""
    p = np.asarray(points, float)
    for _ in range(passes):
        q = np.roll(p, -1, axis=0)
        p = np.stack([p * 0.75 + q * 0.25, p * 0.25 + q * 0.75], 1).reshape(-1, 2)
    return p


def fill(shape, outlines, soft=True):
    out = np.zeros(shape, np.uint8)
    for line in outlines:
        points = rounded(line) if soft else np.asarray(line, float)
        cv2.fillPoly(out, [np.round(points * UP).astype(np.int32)], 1)
    return out


def ragged(mask, amount, seed):
    """Natural wobble on a shoreline, in cells."""
    inside = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    outside = cv2.distanceTransform(1 - mask, cv2.DIST_L2, 5)
    return (inside - outside + fractal(mask.shape, seed, first=26, octaves=4) * amount) > 0


def hard_edges(shape, cfg):
    """1 near dredged harbours, where the shore is a straight quay."""
    out = np.zeros(shape, np.float32)
    for x0, y0, x1, y1, _ in cfg["harbours"]:
        out[max(0, y0 * UP):y1 * UP, max(0, x0 * UP):x1 * UP] = 1
    return cv2.GaussianBlur(out, (0, 0), 10)


def strips(shape, lines, width):
    out = np.zeros(shape, np.uint8)
    for line in lines:
        cv2.polylines(out, [np.round(np.asarray(line) * UP).astype(np.int32)], False, 1, width)
    return cv2.GaussianBlur(out.astype(np.float32), (0, 0), 5)


BUILT = dict(historic=0.8, mixed=0.75, downtown=0.95, homes=0.5, industry=0.85, marina=0.8, resort=0.35, airport=0.45)


def built(shape, cfg, quay):
    out = np.zeros(shape, np.float32)
    for d in cfg["districts"]:
        out[fill(shape, [d["area"]], soft=False) > 0] = BUILT.get(d["kind"], 0.0)
    return cv2.GaussianBlur(np.maximum(out, quay * 0.95), (0, 0), 9)


def shoals(shape, cfg):
    out = np.zeros(shape, np.float32)
    for outline, strength in cfg["drawn"]["shoals"]:
        out = np.maximum(out, fill(shape, [outline]) * np.float32(strength))
    out = cv2.GaussianBlur(out, (0, 0), 34)
    return np.clip(out * (0.75 + 0.9 * fractal(shape, 17, first=12)), 0, 1)


def masks(cfg):
    width, tall = cfg["drawn"]["size"]
    shape = (tall * UP, width * UP)
    quay = hard_edges(shape, cfg)
    outlines = cfg["drawn"]["land"].values()
    land = np.where(quay > 0.4, fill(shape, outlines, soft=False) > 0, ragged(fill(shape, outlines), 17, 5))
    land &= ~ragged(fill(shape, cfg["drawn"]["ponds"]), 5, 8)
    land = cv2.morphologyEx(land.astype(np.uint8), cv2.MORPH_OPEN, ellipse(9)).astype(bool)
    sand = strips(shape, cfg["drawn"]["sand"], 58) * land
    return dict(land=land, land_src=land[::UP, ::UP], sand=np.clip(sand, 0, 1),
                built=np.clip(built(shape, cfg, quay) * (1 - sand), 0, 1), reef=shoals(shape, cfg))

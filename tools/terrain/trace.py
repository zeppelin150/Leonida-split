"""Turns a map picture into land, sand, built-up, harbour and reef masks."""
import cv2
import numpy as np

UP = 2  # working grid cells per source pixel


def channels(img):
    return [img[..., i].astype(np.int32) for i in (2, 1, 0)]


def water_mask(img):
    r, g, b = channels(img)
    deep = (b > r + 35) & (g > r + 25) & (b > g - 25)
    surf = (g > r + 22) & (b > r + 12)
    return deep | surf


def fill_box(mask, box, value):
    x0, y0, x1, y1 = box[:4]
    mask[y0:y1, x0:x1] = value


def drop_small(mask, min_px):
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= min_px
    return keep[lab]


def ellipse(size):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))


def open_in_box(land, box, size):
    """Removes boats, finger docks and road decks but keeps quays and breakwaters."""
    x0, y0, x1, y1 = box[:4]
    opened = cv2.morphologyEx(land.astype(np.uint8), cv2.MORPH_OPEN, ellipse(size)).astype(bool)
    land[y0:y1, x0:x1] = opened[y0:y1, x0:x1]


def polygons(shape, polys):
    out = np.zeros(shape, np.uint8)
    for poly in polys:
        cv2.fillPoly(out, [np.array(poly, np.int32)], 1)
    return out.astype(bool)


def line_mask(shape, lines):
    out = np.zeros(shape, np.uint8)
    for line, width in lines:
        cv2.polylines(out, [np.array(line, np.int32)], False, 1, width)
    return out.astype(bool)


def clear_loose_docks(land, cfg):
    """Drops leftover boats and floating docks: small pieces inside a harbour box."""
    big = drop_small(land, 420)
    for box in cfg["harbours"]:
        x0, y0, x1, y1 = box[:4]
        land[y0:y1, x0:x1] = big[y0:y1, x0:x1]


def land_mask(img, cfg):
    land = ~water_mask(img)
    for box in cfg["labels"]:
        fill_box(land, box, False)
    for box in cfg["harbours"]:
        open_in_box(land, box, cfg["quay_px"])
    land &= ~line_mask(land.shape, cfg["bridges"] + cfg["channels"])
    land |= polygons(land.shape, cfg["shore_fixes"])
    land = drop_small(land, 28)
    clear_loose_docks(land, cfg)
    return ~drop_small(~land, cfg["pond_px"])


def sand_mask(img, land, cfg):
    r, g, b = channels(img)
    sand = land & (r > 205) & (g > 180) & (r - b > 28) & (r >= g)
    if cfg["key"] == "cayo_hueso":  # its fix is a beach; the other is a pier
        sand |= polygons(land.shape, cfg["shore_fixes"]) & land
    sand = cv2.morphologyEx(sand.astype(np.uint8), cv2.MORPH_CLOSE, ellipse(5))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(sand)
    shore = cv2.dilate((~land).astype(np.uint8), ellipse(9)).astype(bool)
    touching = np.zeros(n, bool)
    touching[np.unique(lab[shore & (sand > 0)])] = True
    touching[0] = False
    return touching[lab] & land


def built_mask(img, land):
    r, g, b = channels(img)
    spread = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    grey = land & (spread < 42) & (r > 85)
    roof = land & (r > g + 25) & (r > 110) & (g < 150)
    return cv2.GaussianBlur((grey | roof).astype(np.float32), (0, 0), 5)


def reef_index(img, land, cfg):
    """0 for open sea, 1 for bright reef, from how turquoise the water is drawn."""
    r, g, b = channels(img)
    water = ~land & water_mask(img)
    for box in cfg["labels"]:
        fill_box(water, box, False)
    base = np.percentile(g[water], 25)
    index = np.clip((g - base - 6) / 75.0, 0, 1) * 255
    clean = cv2.erode(water.astype(np.uint8), ellipse(9)).astype(bool)
    small = (img.shape[1] // 2, img.shape[0] // 2)
    index = cv2.resize(index.astype(np.uint8), small, interpolation=cv2.INTER_AREA)
    hole = cv2.resize((~clean).astype(np.uint8), small, interpolation=cv2.INTER_NEAREST)
    filled = cv2.inpaint(index, hole, 6, cv2.INPAINT_TELEA)
    filled = cv2.resize(filled, img.shape[1::-1], interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(filled.astype(np.float32) / 255, (0, 0), 6.0)


def upscale(mask):
    big = cv2.resize(mask.astype(np.float32), None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(big, (0, 0), 1.6)


def trace(img, cfg):
    land = land_mask(img, cfg)
    return dict(
        land=upscale(land) > 0.5,
        land_src=land,
        sand=np.clip(upscale(sand_mask(img, land, cfg)), 0, 1),
        built=np.clip(upscale(built_mask(img, land)), 0, 1),
        reef=np.clip(upscale(reef_index(img, land, cfg)), 0, 1),
    )

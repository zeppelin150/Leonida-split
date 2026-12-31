#!/usr/bin/env python3
"""The real ground of Leonida, worked out from things whose height is known.

The lists have no height grid. They do say how low and how high each 64 m tile of terrain
reaches, and where every fence post, bin and street light stands. A tilted plane through each
tile gives the first guess, the things standing on it pull the guess into place, and no spot
may leave the span of its own tile.
"""
import re

import numpy as np
from scipy import ndimage

WEST, EAST, SOUTH, NORTH = -10240, 3584, -8704, 10240          # what the game's terrain covers
STEP = 8          # metres between heights
SHAPE = ((NORTH - SOUTH) // STEP, (EAST - WEST) // STEP)          # rows from the south, columns from the west
TILE = re.compile(r"^[ns]\d+_[ew]\d+_\d+[a-d]?_hd$")
STANDS = re.compile(r"^prop_am_(fencetech|fence_|bin_|bollard|streetlight|utilitypole_\d|firehydrant|trafficlight|sign_|mailbox|roadcone|barrier_|dumpster"
                    r"|trafficdrum|trafficbarricade|parking_meter|pathlight|bench_|garden_|haybale|electricbox|lounger|table_picnic)|^veg_(tree_stump|tree_log)|^rock_")
NOT_GROUND = re.compile(r"wall|roof|ceiling|hang|int(_|$)|cable|top|bracket")
SLACK = 0.4          # metres a thing may stand above or below its tile
DEEP = -300.0          # the sea floor where the game has none
BLIND = (-10240, -6144, -8704, -5120)          # round Southwind and Mile Zero, where the lists have things but no terrain
SET = (1024, 2560, -8192, -6144)          # a film set of hills hidden in the sea, not part of Leonida


def cell(at):
    """Row and column of each position."""
    return ((at[:, 1] - SOUTH) // STEP).astype(int), ((at[:, 0] - WEST) // STEP).astype(int)


def inside(row, col):
    return (row >= 0) & (row < SHAPE[0]) & (col >= 0) & (col < SHAPE[1])


def tiles(lists):
    """[x, y, half width, half depth, lowest, highest] of every terrain tile."""
    found = np.where(lists.mask(TILE.match))[0]
    at, box = lists.at[found], lists.box[found]
    return np.column_stack([at[:, 0] + box[:, [0, 3]].mean(1), at[:, 1] + box[:, [1, 4]].mean(1), lists.size[found, 0] / 2, lists.size[found, 1] / 2,
                            at[:, 2] + box[:, 2], at[:, 2] + box[:, 5]])


def spans(tile):
    """The lowest and highest the ground may be at each cell, nan where there is no terrain."""
    low, high = np.full(SHAPE, np.nan), np.full(SHAPE, np.nan)
    for x, y, wide, deep, bottom, top in tile:
        (r0, r1), (c0, c1) = cell(np.array([[x - wide + 1, y - deep + 1], [x + wide - 1, y + deep - 1]]))
        part = np.s_[max(r0, 0):r1 + 1, max(c0, 0):c1 + 1]
        low[part], high[part] = np.fmin(low[part], bottom), np.fmax(high[part], top)
    return low, high


def fill(values, known, passes=9):
    """Carries known values into the gaps, from coarse to fine."""
    if passes == 0 or min(values.shape) < 4:
        return np.where(known, values, (values * known).sum() / max(known.sum(), 1))
    rows, cols = [n + n % 2 for n in values.shape]
    pad = [(0, rows - values.shape[0]), (0, cols - values.shape[1])]
    weight = np.pad(known.astype(float), pad).reshape(rows // 2, 2, cols // 2, 2).sum((1, 3))
    total = np.pad(np.where(known, values, 0.0), pad).reshape(rows // 2, 2, cols // 2, 2).sum((1, 3))
    small = fill(np.divide(total, weight, out=np.zeros_like(total), where=weight > 0), weight > 0, passes - 1)
    smooth = ndimage.zoom(small, 2, order=1, mode="nearest", grid_mode=True)[:values.shape[0], :values.shape[1]]
    return np.where(known, values, smooth)


def patch64(bounds):
    west, east, south, north = bounds
    return np.s_[(south - SOUTH) // 64:(north - SOUTH) // 64, (west - WEST) // 64:(east - WEST) // 64]


def first_guess(tile):
    """A plane for each tile, leaning the way its neighbours say and as far as its span allows."""
    size = 64 // STEP
    shape = (SHAPE[0] // size, SHAPE[1] // size)
    row, col = (tile[:, 1] - SOUTH).astype(int) // 64, (tile[:, 0] - WEST).astype(int) // 64
    ok = (row >= 0) & (row < shape[0]) & (col >= 0) & (col < shape[1])
    middle, span, known = np.zeros(shape), np.zeros(shape), np.zeros(shape, bool)
    middle[row[ok], col[ok]] = tile[ok, 4:].mean(1)
    span[row[ok], col[ok]] = tile[ok, 5] - tile[ok, 4]
    known[row[ok], col[ok]] = True
    middle[patch64(BLIND)] = np.where(known[patch64(BLIND)], middle[patch64(BLIND)], 2.0)
    known[patch64(BLIND)] = True
    middle = fill(middle, known)
    lean_y, lean_x = np.gradient(middle)
    most = np.abs(lean_x) + np.abs(lean_y)
    grow = np.clip(span / np.maximum(most, 0.05), 0.3, 2.5)
    step = (np.arange(size) + 0.5) / size - 0.5
    plane = middle[:, :, None, None] + (lean_y * grow)[:, :, None, None] * step[None, None, :, None] + (lean_x * grow)[:, :, None, None] * step[None, None, None, :]
    return plane.transpose(0, 2, 1, 3).reshape(SHAPE)


def markers(lists, low, high):
    """Things that stand on the ground: their cells and heights."""
    upright = np.abs(lists.turn[:, :2]).max(1) < 0.08
    foot = lists.box[:, 2]
    stands = lists.mask(lambda word: STANDS.match(word) and not NOT_GROUND.search(word)) & upright & (foot > -1.5) & (foot < 0.05)
    at = lists.at[stands]
    row, col = cell(at)
    ok = inside(row, col)
    row, col, up = row[ok], col[ok], at[ok, 2]
    ok = (up > low[row, col] - SLACK) & (up < high[row, col] + SLACK)
    return row[ok], col[ok], up[ok]


def by_cell(row, col, up):
    """The lower middle height among the things in each cell: a few always stand on something."""
    order = np.lexsort((up, row * SHAPE[1] + col))
    spot = (row * SHAPE[1] + col)[order]
    first = np.flatnonzero(np.r_[True, spot[1:] != spot[:-1]])
    count = np.diff(np.r_[first, len(spot)])
    values, known = np.zeros(SHAPE), np.zeros(SHAPE, bool)
    values.flat[spot[first]] = up[order][first + (count - 1) // 3]
    known.flat[spot[first]] = True
    return values, known


def patch(bounds):
    """The cells inside [west, east, south, north]."""
    west, east, south, north = bounds
    return np.s_[(south - SOUTH) // STEP:(north - SOUTH) // STEP, (west - WEST) // STEP:(east - WEST) // STEP]


def close_holes(low, high, most=64):
    """Tiles missing here and there among the others: their span is whatever the tiles round them allow."""
    holes, count = ndimage.label(np.isnan(low))
    size = np.bincount(holes.ravel(), minlength=count + 1)
    small = (holes > 0) & (size[holes] <= most * (64 // STEP) ** 2)
    reach = 2 * (128 // STEP) + 1
    under = ndimage.minimum_filter(np.where(np.isnan(low), np.inf, low), reach)
    over = ndimage.maximum_filter(np.where(np.isnan(high), -np.inf, high), reach)
    small &= np.isfinite(under)
    spare = 0.5 * (over - under)
    low[small], high[small] = under[small], (over + np.where(under > 1.0, spare, 0.0))[small]


def blind_spans(low, high):
    """Where the lists have no terrain, anything near the sea is believed."""
    part = patch(BLIND)
    missing = np.isnan(low[part])
    low[part], high[part] = np.where(missing, -1.0, low[part]), np.where(missing, 9.0, high[part])


def heights(lists, keep=None):
    """Metres above the sea every eight metres, and where the game's own terrain is listed."""
    tile = tiles(lists)
    west, east, south, north = SET
    tile = tile[~((tile[:, 0] > west) & (tile[:, 0] < east) & (tile[:, 1] > south) & (tile[:, 1] < north))]
    low, high = spans(tile)
    close_holes(low, high)
    real = ~np.isnan(low)
    blind_spans(low, high)
    ground = ~np.isnan(low)
    low, high = np.where(ground, low, DEEP), np.where(ground, high, DEEP)
    row, col, up = markers(lists, low, high)
    if keep is not None:
        row, col, up = row[keep(len(row))], col[keep(len(row))], up[keep(len(row))]
    values, known = by_cell(row, col, up)
    out = np.clip(np.where(ground, first_guess(tile), DEEP), low, high)
    for blur in (2.0, 1.0):
        out = np.clip(ndimage.gaussian_filter(out, blur), low, high)
        out = np.clip(out + fill(values - out, known), low, high)
    return np.where(known, out, np.clip(ndimage.gaussian_filter(out, 0.7), low, high)).astype(np.float32), real


def height_at(grid, at):
    """The ground under each position, between the cells' middles."""
    row, col = (at[:, 1] - SOUTH) / STEP - 0.5, (at[:, 0] - WEST) / STEP - 0.5
    return ndimage.map_coordinates(grid, [row, col], order=1, mode="nearest")

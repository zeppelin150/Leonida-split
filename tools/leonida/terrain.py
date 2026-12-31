#!/usr/bin/env python3
"""The finished ground of the real Leonida every four metres: shores where the map draws them, streets lying on it, lakes and rivers dug into it."""
import numpy as np
from scipy import ndimage

import chart
import ground
import land

BANK = 1.6          # metres of water over the bed of a lake


def finer(heights):
    """From every eight metres to every four."""
    row = np.clip((np.arange(heights.shape[0] * 2) + 0.5) / 2 - 0.5, 0, heights.shape[0] - 1)
    col = np.clip((np.arange(heights.shape[1] * 2) + 0.5) / 2 - 0.5, 0, heights.shape[1] - 1)
    return ndimage.map_coordinates(heights, np.meshgrid(row, col, indexing="ij"), order=1).astype(np.float32)


def index(points):
    """Row and column of positions on the four-metre grid."""
    return ((points[:, 1] - ground.SOUTH) // land.STEP).astype(int), ((points[:, 0] - ground.WEST) // land.STEP).astype(int)


def bed_streets(up, kinds, streets, reach=10.0):
    """Lays the ground flat under each street that runs on it. Streets well above the ground keep their decks."""
    total, share = np.zeros(up.shape), np.zeros(up.shape)
    around = int(np.ceil((reach + 7.0) / land.STEP))
    offset = np.array([(r, c) for r in range(-around, around + 1) for c in range(-around, around + 1)])
    for kind, points, height in streets:
        row, col = index(points)
        ok = (row >= around) & (row < up.shape[0] - around) & (col >= around) & (col < up.shape[1] - around)
        points, height, row, col = points[ok], height[ok], row[ok], col[ok]
        gap = height - up[row, col]
        on = (gap > -5.0) & (gap < 2.6) & (kinds[row, col] != land.SEA)
        half = chart.WIDTH[kind] / 2
        for dr, dc in offset:
            r, c = row[on] + dr, col[on] + dc
            away = np.hypot(ground.SOUTH + (r + 0.5) * land.STEP - points[on, 1], ground.WEST + (c + 0.5) * land.STEP - points[on, 0])
            weight = np.clip(1.0 - (away - half - 1.0) / reach, 0.0, 1.0) ** 3
            np.add.at(total, (r, c), weight * height[on])
            np.add.at(share, (r, c), weight)
    pull = np.clip(share * 1.6, 0.0, 1.0)
    return np.where(share > 0, up + (total / np.maximum(share, 1e-6) - 0.04 - up) * pull, up).astype(np.float32)


def shores(up, kinds, water):
    """Land stays above the sea, the sea and the lakes below their surface, and the banks slope."""
    sea, lake = kinds == land.SEA, kinds == land.WATER
    out = ndimage.distance_transform_edt(sea) * land.STEP
    up = np.where(sea, np.minimum(up, -0.25 - np.minimum(out / 12.0, 1.2)), np.maximum(up, 0.45))
    level = np.where(np.isfinite(water), water, 0.0)
    away, (row, col) = ndimage.distance_transform_edt(~lake, return_indices=True)
    up = np.where(~lake & ~sea & (away <= 2.9), np.maximum(up, level[row, col] + 0.3), up)          # a bank round every lake
    deep = ndimage.distance_transform_edt(lake) * land.STEP
    return np.where(lake, np.minimum(up, level - np.minimum(0.3 + deep / 8.0, BANK)), up).astype(np.float32)


def finish(heights, kinds, streets, water):
    return shores(bed_streets(finer(heights), kinds, streets), kinds, water)


def height_at(up, points):
    """The finished ground under each position."""
    row, col = (points[:, 1] - ground.SOUTH) / land.STEP - 0.5, (points[:, 0] - ground.WEST) / land.STEP - 0.5
    return ndimage.map_coordinates(up, [row, col], order=1, mode="nearest")

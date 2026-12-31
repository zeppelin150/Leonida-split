#!/usr/bin/env python3
"""How high every lake, river and pool of the real map lies."""
import re

import numpy as np
import shapely
from scipy import ndimage
from scipy.spatial import cKDTree

import ground
import land
import pieces

PIECE = re.compile(r"(^|_)water(_|\d|$)")
SCUM = re.compile(r"water_scum")          # floats on still water
POOL = re.compile(r"(^|_)(pool|spa|hottub|jacuzzi)\d*_water|pool_water")
NOT_WATER = re.compile(r"^(prop|mint|prefab)|lod|proxy|tower|intake|puddle|fall|fx|pipe|standing|storage|tank|spout|spray|drip")
SEA_LEVEL = 0.6          # water lower than this is the sea


def listed(lists):
    """(places, levels, whether a pool, rows) of every piece of water in the lists. A piece stands at its surface, with its depth below."""
    size, box = lists.size, lists.box
    surface = lists.mask(lambda name: bool(PIECE.search(name)) and not NOT_WATER.search(name)) & (np.abs(box[:, 5]) < 0.3)
    found = np.where((surface | lists.mask(SCUM.search)) & (size[:, :2].min(1) > 1.2))[0]
    return pieces.middles(lists, found)[:, :2], lists.at[found, 2], lists.mask(POOL.search)[found], found


def pools(lists):
    """[(outline, level)] of the swimming pools."""
    _, level, pool, found = listed(lists)
    shapes = pieces.outlines(lists, found[pool])
    return list(zip(shapes, level[pool]))


def surface(lists, kinds, heights):
    """The level of inland water every four metres, nan where there is none or where it's the sea."""
    at, level, pool, _ = listed(lists)
    at, level = at[~pool], level[~pool]
    wet = kinds == land.WATER
    row, col = np.nonzero(wet)
    spot = np.column_stack([ground.WEST + (col + 0.5) * land.STEP, ground.SOUTH + (row + 0.5) * land.STEP])
    away, near = cKDTree(at).query(spot, k=3)
    share = 1.0 / (away + 4.0)
    guess = (level[near] * share).sum(1) / share.sum(1)
    out = np.full(kinds.shape, np.nan, np.float32)
    out[row, col] = np.where(away[:, 0] < 120.0, guess, np.nan)
    return settle(out, wet, heights)


def settle(level, wet, heights):
    """One level for each small water, a gentle fall along the long ones, and the ground's own lowest height where the lists have none."""
    each, count = ndimage.label(wet)
    land_up = np.repeat(np.repeat(heights, 2, 0), 2, 1)
    index = np.arange(1, count + 1)
    known = np.isfinite(level)
    size = np.bincount(each.ravel(), minlength=count + 1)[1:]
    has = np.bincount(each[known], minlength=count + 1)[1:]
    low = ndimage.minimum(land_up, each, index)
    middle = np.where(has > 0, ndimage.median(np.where(known, level, 0.0), np.where(known, each, 0), index), low)
    lowest = ndimage.minimum(np.where(known, level, np.inf), each, index)
    highest = ndimage.maximum(np.where(known, level, -np.inf), each, index)
    whole = (size < 1500) | (highest - lowest < 1.0) | (has == 0)
    one = np.concatenate([[np.nan], middle])[each]
    out = np.where(wet & (np.concatenate([[True], whole])[each] | ~known), one, level)
    out[wet & (out < SEA_LEVEL)] = 0.0
    return out.astype(np.float32)

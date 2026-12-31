#!/usr/bin/env python3
"""What covers the ground of Leonida: sea, sand, marsh, scrub, lawns, towns and inland water."""
import numpy as np
from scipy import ndimage

import chart
import ground

SEA, LAND, SAND, MARSH, SCRUB, LAWN, TOWN, FARM, WATER, PAVED = range(10)
COVERS = [("landuse", ("residential", "commercial", "industrial"), TOWN), ("landuse", ("farmland",), FARM), ("natural", ("scrub",), SCRUB),
          ("landuse", ("grass",), LAWN), ("natural", ("wetland",), MARSH), ("natural", ("beach", "sand"), SAND)]
STEP = 4


def canvas(start=0):
    return chart.Canvas(ground.WEST, ground.EAST, ground.SOUTH, ground.NORTH, STEP, start)


def dry(drawn, heights):
    """Where there is land: islands drawn as outlines, and whatever the open coastlines close off that isn't below the sea."""
    islands, lines = canvas(), canvas()
    for notes, rings in drawn.shapes("natural", "coastline"):
        for ring in rings:
            if np.hypot(*(ring[0] - ring[-1])) < 1.0 and len(ring) > 3:
                islands.area([ring], 1)
            lines.line(ring, 1, STEP)
    walls = lines.grid() > 0
    region, count = ndimage.label(~walls)
    up = np.repeat(np.repeat(heights, ground.STEP // STEP, 0), ground.STEP // STEP, 1)
    high = ndimage.median(up, region, np.arange(count + 1)) > 0.2
    large = np.bincount(region.ravel()) > 20000 / STEP ** 2
    high[0] = False
    land = np.where(large[region] & (region > 0), high[region], islands.grid() > 0)
    return land | (walls & ndimage.binary_dilation(land, iterations=1))


def built_up(kinds, shapes, least=0.12):
    """Open land with buildings all round is town, whether or not the drawn map says so."""
    paint = canvas()
    for shape in shapes:
        for part in getattr(shape, "geoms", [shape]):
            if part.geom_type == "Polygon" and not part.is_empty:
                paint.area([np.array(part.exterior.coords)[:, :2]], 1)
    share = ndimage.gaussian_filter((paint.grid() > 0).astype(np.float32), 9.0)
    return np.where((kinds == LAND) & (share > least), TOWN, kinds)


def shelve(heights, kinds, real):
    """Sea floor where the lists have none: down one metre in twenty to 24 m, then steeply, and no step beside the game's own floor."""
    sea = (kinds == SEA)[::ground.STEP // STEP, ::ground.STEP // STEP]
    out = ndimage.distance_transform_edt(sea) * ground.STEP
    slope = np.maximum(-0.6 - np.minimum(out / 20.0, 24.0) - np.maximum(out - 480.0, 0.0) / 4.0, ground.DEEP)
    away, (row, col) = ndimage.distance_transform_edt(~real, return_indices=True)
    ease = np.clip(away * ground.STEP / 900.0, 0.0, 1.0)
    ease = ease * ease * (3.0 - 2.0 * ease)
    beside = ndimage.gaussian_filter(np.where(real, heights, heights[row, col]), 6.0)
    made = sea & ~real
    return np.where(made, np.minimum(beside + (slope - beside) * ease, -0.6), heights).astype(np.float32)


def cover(drawn, heights):
    """The kind of ground at every four metres, first row in the south."""
    land = dry(drawn, heights)
    paint = canvas(LAND)
    for key, kinds, value in COVERS:
        for _, rings in drawn.shapes(key, *kinds):
            if rings and len(rings[0]) > 2:
                paint.area(rings, value)
    kinds = paint.grid()
    pools = canvas()
    for _, rings in drawn.shapes("natural", "water"):
        if rings and len(rings[0]) > 2:
            pools.area(rings, 1, 0)
    kinds[~land] = SEA
    kinds[land & (pools.grid() > 0)] = WATER
    return kinds

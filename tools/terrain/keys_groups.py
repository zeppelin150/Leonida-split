"""Things that come in groups on Cayo Hueso: trailer courts and marina docks."""
import numpy as np
from shapely.geometry import Point

import keys_sets


def axes(heading):
    a = np.radians(heading)
    return np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])


def settle(island, kind, spot, heading, base=None, gap=0.0):
    """Places one piece if the ground (or the water, when base is given) is free."""
    from populate import rectangle
    model = island.pick(kind, *spot)
    shape = rectangle(*spot, heading, *island.size_of(kind, model)[:2])
    free = island.clear(shape, gap) and not shape.intersects(island.land) if base is not None else island.fits(shape, gap)
    if free:
        island.put(kind, float(spot[0]), float(spot[1]), heading % 360, model, shape, base)
    return free


def courts(island, across=9.5, apart=21.0):
    """Rows of trailers, every ninth one a wreck, turned end-on to the lane between rows."""
    count = 0
    for px, py, heading, columns, rows in keys_sets.COURTS:
        centre = np.array(island.metres([(px, py)])[0])
        front, side = axes(heading)
        for n in range(columns * rows):
            row, column = divmod(n, columns)
            spot = centre + side * (column - (columns - 1) / 2) * across + front * (row - (rows - 1) / 2) * apart
            kind = "wrecked_trailer" if n % 9 == 5 else "park_trailer"
            count += settle(island, kind, spot, heading + 180 * (row % 2), gap=1.5)
    return count


def quay(island, spot, front, step=0.5):
    """Walks out from a point on land to just past the water's edge."""
    for _ in range(400):
        spot = spot + front * step
        if not island.land.contains(Point(spot)):
            return spot
    raise ValueError("marina dock never reaches the water")


def marinas(island, section=26.0, berth=13.0):
    """Docks with finger piers down both sides and a boat in most berths."""
    for px, py, heading, sections in keys_sets.MARINAS:
        front, side = axes(heading)
        start = quay(island, np.array(island.metres([(px, py)])[0]), front) + front * 0.6
        for n in range(sections):
            settle(island, "dock", start + front * (n + 0.5) * section, heading, 0.6)
        for n in range(1, int(sections * section / berth)):
            for sign in (1, -1):
                root = start + front * n * berth
                settle(island, "finger", root + side * sign * 7.3, heading + 90 * sign, 0.6)
                if (n * 2 + (sign > 0)) % 5:
                    settle(island, "boat", root + side * sign * 7.6 + front * 4.4, heading + 90 * sign, 0.0)

"""Neighborhood streets that always lead somewhere.

The main roads cut the land into cells. A grid is laid inside a cell and trimmed to it, so every
street starts on one road and ends on another. Nothing stops short, and no two streets nearly meet.
Everything is in metres.
"""
import math

import numpy as np
from shapely.geometry import LineString, MultiLineString, Point
from shapely.ops import polygonize, unary_union

import roads

PAST = 1.5          # a street runs this far through the road it ends on, so that the two really cross


def cells(main):
    """The pieces of ground the main roads enclose."""
    return list(polygonize(unary_union(MultiLineString([line for _, _, line in main]))))


def across(cell, angle, gaps, wave, seed):
    """Both families of a grid over a cell: the way each runs is `angle` degrees from north, then square to it."""
    a = math.radians(angle)
    way, side = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
    middle = np.array(cell.centroid.coords[0])
    reach = math.hypot(cell.bounds[2] - cell.bounds[0], cell.bounds[3] - cell.bounds[1]) / 2 + 50
    run = np.arange(-reach, reach + 1, 7.0)
    for (ahead, over), gap in (((way, side), gaps[0]), ((side, way), gaps[1])):
        if not gap:
            continue
        wide = [float((np.array(p) - middle) @ over) for p in cell.exterior.coords]
        count = max(1, round((max(wide) - min(wide)) / gap))
        step = (max(wide) - min(wide)) / count
        for n in range(1, count):
            line = middle + np.outer(run, ahead) + over * (min(wide) + step * n)
            yield LineString(roads.bend(line, wave, seed))


def runs(line, cell):
    """The parts of a line inside a cell, each pushed a touch through the roads at its ends."""
    inside = line.intersection(cell)
    for part in getattr(inside, "geoms", [inside]):
        if part.geom_type != "LineString" or part.length < 2:
            continue
        pts = [np.array(p) for p in part.coords]
        for end, inner in ((0, 1), (-1, -2)):
            out = pts[end] - pts[inner]
            pts[end] = pts[end] + out / (np.hypot(*out) or 1) * PAST
        yield LineString(pts)


def worth_it(line, edge, shortest):
    """Long enough, and not hugging one of the roads round the cell."""
    room = min(30.0, shortest * .42)
    return line.length > shortest and line.interpolate(.5, normalized=True).distance(edge) > room and line.intersection(edge.buffer(room * .86)).length < .6 * line.length


def fill(main, grids):
    """Streets for every grid: name, class, a spot in its cell, angle, the two gaps, how much it bends and, for shallow blocks, the shortest worth having."""
    found, out = cells(main), []
    for n, (name, kind, at, angle, gaps, wave, *least) in enumerate(grids):
        cell = next((c for c in found if c.contains(Point(at))), None)
        if cell is None:
            raise ValueError(f"{name}: {at} isn't enclosed by main roads")
        for line in across(cell, angle, gaps, wave, n):
            out += [(name, kind, part) for part in runs(line, cell) if worth_it(part, cell.exterior, (least or [70])[0])]
    return out

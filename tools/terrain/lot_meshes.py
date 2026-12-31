"""Asphalt, bay lines and ways in for the parking lots."""
import bpy
import numpy as np

import keys_lots
import road_meshes


def height(lot, x, y):
    """Ground height inside a lot, from its saved grid."""
    grid = np.array(lot["z"])
    rows, cols = grid.shape[0] - 1, grid.shape[1] - 1
    u, v = np.clip((x / lot["w"] + .5) * cols, 0, cols - 1e-6), np.clip((y / lot["d"] + .5) * rows, 0, rows - 1e-6)
    i, j, a, c = int(v), int(u), v - int(v), u - int(u)
    return float((grid[i, j] * (1 - c) + grid[i, j + 1] * c) * (1 - a) + (grid[i + 1, j] * (1 - c) + grid[i + 1, j + 1] * c) * a)


def slab(verts, faces, lot, lift=.13):
    grid, base = lot["z"], len(verts)
    rows, cols = len(grid) - 1, len(grid[0]) - 1
    for j in range(rows + 1):
        for i in range(cols + 1):
            x, y = keys_lots.spot(lot, -lot["w"] / 2 + lot["w"] * i / cols, -lot["d"] / 2 + lot["d"] * j / rows)
            verts.append((float(x), float(y), grid[j][i] + lift))
    faces += [(base + j * (cols + 1) + i, base + (j + 1) * (cols + 1) + i, base + (j + 1) * (cols + 1) + i + 1, base + j * (cols + 1) + i + 1) for j in range(rows) for i in range(cols)]


def line(lot, x, y0, y1):
    return [(*map(float, keys_lots.spot(lot, x, y)), height(lot, x, y)) for y in np.linspace(y0, y1, 3)]


def bay_lines(mesh, lot):
    wide = 4.3 if lot["fill"] == "buses" else keys_lots.BAY
    deep = 12.5 if lot["fill"] == "buses" else keys_lots.DEEP
    for x, y, _ in keys_lots.bays(lot):
        for edge in (-wide / 2, wide / 2):
            road_meshes.ribbon(*mesh, line(lot, x + edge, y - deep / 2 + .2, y + deep / 2 - .2), .05, .16)


def way_in(mesh, lot):
    front = lot["d"] / 2
    z = height(lot, 0, front)
    pts = [(*map(float, keys_lots.spot(lot, 0, y)), z) for y in (front - .3, front + lot["gate"])]
    road_meshes.ribbon(*mesh, pts, keys_lots.GATE / 2, .13)


def build(lots):
    group = bpy.data.collections.new("parking_lots")
    bpy.context.scene.collection.children.link(group)
    asphalt, paint = ([], []), ([], [])
    for lot in lots:
        slab(*asphalt, lot)
        bay_lines(paint, lot)
        way_in(asphalt, lot)
    road_meshes.add(group, "lots", *asphalt, "asphalt")
    road_meshes.add(group, "lot_lines", *paint, "white")

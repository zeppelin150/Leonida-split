"""The outer patches and the open sea floor as terrain tiles, for the engine export and the Blender file."""
import bmesh
import bpy
import cv2
import numpy as np

import blender_build as build
import deep_holes
import open_sea
import outer_ground

TILE = 160          # samples


def detail(top):
    """Every sample where there is land, every second in the shallows, every fourth where it is deep."""
    return 1 if top > .1 else 2 if top > -5 else 4


def without(mesh, centre, hidden):
    """Takes out the faces whose middles hidden(x, y) says are covered or cut away."""
    middles = np.empty(len(mesh.polygons) * 3, np.float32)
    mesh.polygons.foreach_get("center", middles)
    gone = [n for n, (x, y, _) in enumerate(middles.reshape(-1, 3)) if hidden(float(x) + centre[0], float(y) + centre[1])]
    if gone:
        work = bmesh.new()
        work.from_mesh(mesh)
        work.faces.ensure_lookup_table()
        bmesh.ops.delete(work, geom=[work.faces[n] for n in gone], context="FACES")
        work.to_mesh(mesh)
        work.free()


def in_a_hole(x, y):
    return any(deep_holes.inside(h, x, y, deep_holes.lip(h) * .4) for h in deep_holes.HOLES.values())


def under_a_patch(outer):
    """Where a patch or the main map lies over the open floor with a good margin."""
    boxes = [((0, 0), outer.main), *[(p["centre"], p["size_m"]) for p in outer.patches]]
    return lambda x, y: any(abs(x - cx) < w / 2 - 45 and abs(y - cy) < h / 2 - 45 for (cx, cy), (w, h) in boxes)


def near_a_hole(centre, size, box):
    """Whether a tile, given as a share of its patch, comes close enough to a hole to need full detail."""
    (u0, u1), (v0, v1) = box
    x0, x1, y1, y0 = centre[0] + (u0 - .5) * size[0], centre[0] + (u1 - .5) * size[0], centre[1] + (.5 - v0) * size[1], centre[1] + (.5 - v1) * size[1]
    return any(x0 - h["rim"] * 1.4 < h["centre"][0] < x1 + h["rim"] * 1.4 and y0 - h["rim"] * 1.4 < h["centre"][1] < y1 + h["rim"] * 1.4 for h in deep_holes.HOLES.values())


def tiles(name, height, size, centre, material, group, step_of=detail, hidden=None):
    rows, cols = height.shape[0] - 1, height.shape[1] - 1
    for r in range(0, rows, TILE):
        for c in range(0, cols, TILE):
            r1, c1 = min(r + TILE, rows), min(c + TILE, cols)
            cut = hidden or (in_a_hole if near_a_hole(centre, size, ((c / cols, c1 / cols), (r / rows, r1 / rows))) else None)
            step = 1 if cut else step_of(height[r:r1 + 1, c:c1 + 1].max())
            mesh = build.tile_mesh(f"ground_{name}_{r // TILE:02d}_{c // TILE:02d}", height, dict(size_m=size), build.steps(r, r1, step), build.steps(c, c1, step), 2.0)
            if cut:
                without(mesh, centre, cut)
            mesh.materials.append(material)
            thing = bpy.data.objects.new(mesh.name, mesh)
            thing.location = (*centre, 0)
            group.objects.link(thing)


def tucked(outer):
    """The open floor, lowered where the main map or a patch covers it."""
    x, y = np.meshgrid(np.arange(open_sea.WEST, open_sea.EAST + 1, open_sea.CELL), np.arange(open_sea.NORTH, open_sea.SOUTH - 1, -open_sea.CELL))
    floor = outer.floor - .3
    for (cx, cy), (w, h) in [((0, 0), outer.main), *[(p["centre"], p["size_m"]) for p in outer.patches]]:
        margin = np.minimum(w / 2 - np.abs(x - cx), h / 2 - np.abs(y - cy)) / open_sea.CELL - 1
        floor = floor - np.clip(margin, 0, 1) * 14
    return floor.astype(np.float32)


def add(out, group, main, size):
    """Writes each picture beside the other outputs and adds the tiles to a collection."""
    outer = outer_ground.Outer(main, size)
    middle = ((open_sea.WEST + open_sea.EAST) / 2, (open_sea.NORTH + open_sea.SOUTH) / 2)
    cv2.imwrite(str(out / "outer_sea.png"), outer.sea_picture()[..., ::-1])
    tiles("open_sea", tucked(outer), (open_sea.EAST - open_sea.WEST, open_sea.NORTH - open_sea.SOUTH), middle, build.image_material("outer_sea", out / "outer_sea.png"), group, lambda top: 1, under_a_patch(outer))
    for patch in outer.patches:
        path = out / f"outer_{patch['key']}.png"
        cv2.imwrite(str(path), outer.picture(patch)[..., ::-1])
        tiles(patch["key"], patch["height"], patch["size_m"], patch["centre"], build.image_material(f"outer_{patch['key']}", path), group)

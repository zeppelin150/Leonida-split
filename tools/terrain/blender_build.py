#!/usr/bin/env python3
"""Height fields -> Blender terrain.   python3 tools/terrain/blender_build.py OUT_DIR [--render]

Needs `pip install bpy`. Writes <key>.blend: terrain cut into tiles of about
512 m, each at three detail levels (HD, LOD, SLOD) in its own collection, plus
roads, bridges, road centre lines, district markers, a sea plane and two materials (bare terrain, and the source map).
X is east, Y is north, Z is metres above sea level, origin at the map centre.
"""
import json
import pathlib
import sys

import bpy
import numpy as np

import living_meshes
import lot_meshes
import placed_meshes
import road_meshes

LEVELS = [("HD", 1), ("LOD", 4), ("SLOD", 16)]
TILE_M = 512


def steps(start, stop, step):
    idx = list(range(start, stop, step))
    return np.array(idx + [stop])


def is_big(height):
    """Whether a map has so much open sea that it pays to leave detail out there."""
    return height.size > 4e6


def bend(part):
    """How far the ground strays from a straight line between every fourth sample."""
    worst = 0.0
    for a in (part, part.T):
        k = (a.shape[1] - 1) // 4
        if k:
            worst = max(worst, float(np.abs(a[:, 2::4][:, :k] - (a[:, ::4][:, :k] + a[:, 4::4][:, :k]) / 2).max()))
    return worst


def stride(height, box):
    """1 where there is land, or a drop like the rim of a blue hole. Elsewhere at sea every fourth sample will do."""
    r, r1, c, c1 = box
    part = height[r:r1 + 1, c:c1 + 1]
    return 1 if part.max() > -0.8 or bend(part) > 1.5 else 4


def hem(co, ids, drop):
    """A curtain hanging from the edge of a patch, facing out. Neighbors with wider spacing don't quite meet it, and
    without this the gaps show as dark hairlines under clear water."""
    rim = np.concatenate([ids[0, ::-1], ids[1:, 0], ids[-1, 1:], ids[-2::-1, -1]])          # once round, counter-clockwise from above
    n, first = len(rim), len(co)
    around = np.concatenate([co[rim], co[rim] - (0, 0, drop)])
    k = np.arange(n - 1)
    return np.concatenate([co, around]), np.stack([first + k, first + n + k, first + n + k + 1, first + k + 1], -1), np.concatenate([np.arange(first), rim, rim])


def tile_mesh(name, height, meta, rows, cols, drop=0.0):
    """One grid patch. rows and cols are sample indexes into the height field. drop hangs a curtain that long from its edge."""
    size_x, size_y = meta["size_m"]
    u = cols / (height.shape[1] - 1)
    v = rows / (height.shape[0] - 1)
    uu, vv = np.meshgrid(u, v)
    co = np.stack([(uu - 0.5) * size_x, (0.5 - vv) * size_y, height[np.ix_(rows, cols)]], -1)
    n, m = len(rows), len(cols)
    ids = np.arange(n * m).reshape(n, m)
    quads = np.stack([ids[1:, :-1], ids[1:, 1:], ids[:-1, 1:], ids[:-1, :-1]], -1).reshape(-1, 4)
    co, same = co.reshape(-1, 3), np.arange(n * m)
    if drop:
        co, curtain, same = hem(co, ids, drop)
        quads = np.concatenate([quads, curtain])
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(co))
    mesh.vertices.foreach_set("co", co.astype(np.float32).ravel())
    mesh.loops.add(quads.size)
    mesh.loops.foreach_set("vertex_index", quads.astype(np.int32).ravel())
    mesh.polygons.add(len(quads))
    mesh.polygons.foreach_set("loop_start", np.arange(0, quads.size, 4, dtype=np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(quads), bool))
    uv = np.stack([uu.ravel()[same[quads.ravel()]], 1 - vv.ravel()[same[quads.ravel()]]], -1)
    mesh.uv_layers.new(name="map").data.foreach_set("uv", uv.astype(np.float32).ravel())
    mesh.update()
    return mesh


def ground_picture(out, key):
    """The greener picture populate.py paints, or the plain one before it has run."""
    green = out / f"{key}_ground.png"
    return green if green.exists() else out / f"{key}_surface.png"


def image_material(name, path):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path.resolve()))
    tex.image.pack()
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.95
    mat.node_tree.links.new(tex.outputs["Color"], shader.inputs["Base Color"])
    mat.use_fake_user = True
    return mat


def sea(meta):
    bpy.ops.mesh.primitive_plane_add(size=1)
    plane = bpy.context.object
    plane.name = "sea_level"
    far_keys = meta["key"].startswith("cayo_hueso_3")
    plane.scale = (12000, 9000, 1)
    plane.location = (-2400 if far_keys else 0, 0, 0)
    mat = bpy.data.materials.new("sea")
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.01, 0.16, 0.22, 1)
    shader.inputs["Roughness"].default_value = 0.12
    shader.inputs["Alpha"].default_value = 0.42
    plane.data.materials.append(mat)


def markers(districts):
    group = bpy.data.collections.new("districts")
    bpy.context.scene.collection.children.link(group)
    for d in districts:
        empty = bpy.data.objects.new(d["name"], None)
        empty.location = (*d["at"], 12)
        empty.empty_display_type = "SINGLE_ARROW"
        empty.empty_display_size = 60
        empty.show_name = True
        empty["kind"] = d["kind"]
        group.objects.link(empty)


def terrain(height, meta, key, material):
    cell = meta["size_m"][0] / height.shape[1]
    span = max(16, round(TILE_M / cell / 16) * 16)
    rows, cols = height.shape[0] - 1, height.shape[1] - 1
    for level, step in LEVELS:
        group = bpy.data.collections.new(f"terrain_{level}")
        bpy.context.scene.collection.children.link(group)
        for r in range(0, rows, span):
            for c in range(0, cols, span):
                name, box = f"{key}_{c // span:02d}_{r // span:02d}_{level.lower()}", (r, min(r + span, rows), c, min(c + span, cols))
                skip = max(step, stride(height, box)) if is_big(height) else step
                mesh = tile_mesh(name, height, meta, steps(*box[:2], skip), steps(*box[2:], skip))
                mesh.materials.append(material)
                group.objects.link(bpy.data.objects.new(name, mesh))
        group.hide_viewport = group.hide_render = level != "HD"


def render(path, meta):
    scene = bpy.context.scene
    size = meta["size_m"][0]
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.clip_end = size * 4
    camera.location = (0, -size * 0.62, size * 0.42)
    camera.rotation_euler = (0.93, 0, 0)
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.render.resolution_x, scene.render.resolution_y = 1400, 760
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = str(path.resolve())
    bpy.ops.render.render(write_still=True)


def light():
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (0.9, 0.25, 0.7)
    bpy.context.scene.collection.objects.link(sun)
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.72, 0.9, 1)
    bpy.context.scene.world = world


def heights(out, key):
    """The ground with its lots leveled, or as plan.py left it on the earlier drafts, which have no buildings."""
    leveled = out / f"{key}_ground.npy"
    return np.load(leveled if leveled.exists() else out / f"{key}_graded.npy")


def build(out, key, with_render):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meta = json.loads((out / f"{key}.json").read_text())
    height = heights(out, key)[::2, ::2]
    plan = json.loads((out / f"{key}_roads.json").read_text())
    bare = image_material("bare_terrain", ground_picture(out, key))
    if (out / f"{key}_drape.png").exists():
        image_material("source_map", out / f"{key}_drape.png")
    terrain(height, meta, key, bare)
    if key.startswith("cayo_hueso_3"):
        import outer_tiles
        outer_tiles.add(out, bpy.data.collections["terrain_HD"], heights(out, key), meta["size_m"])
    sea(dict(meta, key=key))
    markers(plan["districts"])
    road_meshes.build(plan["roads"])
    placed = out / f"{key}_placements.json"
    if placed.exists():
        spots = json.loads(placed.read_text())
        road_meshes.extras(spots)
        lot_meshes.build(spots.get("lots", ()))
        placed_meshes.build(spots)
        living_meshes.build(spots)
    light()
    if with_render:
        render(out / f"{key}_render.png", meta)
    bpy.ops.wm.save_as_mainfile(filepath=str((out / f"{key}.blend").resolve()), compress=True)


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[1])
    for info in sorted(folder.glob("*_roads.json")):
        build(folder, info.stem.removesuffix("_roads"), "--render" in sys.argv)

"""Stand-in blocks for placed objects in Blender, one shared mesh per type.

Each object carries its GTA VI model name as the custom property "model", so the real
thing can be swapped in later without moving anything.
"""
import math

import bpy

import keys_catalog as cat

COLOURS = {"home": (.85, .62, .3), "trailer": (.75, .72, .62), "shop": (.85, .25, .1), "food": (.75, .06, .06), "hotel": (.75, .2, .55), "general": (.62, .43, .3),
           "work": (.24, .27, .32), "civic": (.05, .2, .6), "dock": (.28, .14, .06), "airport": (.35, .55, .7), "base": (.12, .3, .2), "beach": (.8, .1, .05), "boat": (.9, .9, .92), "unique": (.16, .02, .62)}
FLAT = {"unique", "boat", "dock", "work", "airport", "base", "hotel", "shop", "trailer"}
POINT_SIZE = {"palm": (5, 9), "royal_palm": (4.5, 13), "shade": (8, 8), "mangrove": (6, 4.5), "street_light": (.25, 8), "lounger": (.8, .5), "parasol": (2, 2.2)}


def material(name, colour):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour, 1)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*colour, 1)
    return mat


def block(name, pitched):
    """A unit building standing on its base, front towards +Y."""
    top = 0.62 if pitched else 1.0
    verts = [(x, y, z) for z in (0, top) for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
    faces = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if pitched:
        verts += [(-.5, 0, 1), (.5, 0, 1)]
        faces += [(4, 5, 9, 8), (6, 7, 8, 9), (5, 6, 9), (7, 4, 8)]
    else:
        faces.append((4, 5, 6, 7))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    return mesh


def spike(name):
    ring = [(math.cos(a) / 2, math.sin(a) / 2, .35) for a in (i * math.tau / 6 for i in range(6))]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(0, 0, 0), *ring, (0, 0, 1)], [], [(0, i % 6 + 1, i) for i in range(1, 7)] + [(7, i, i % 6 + 1) for i in range(1, 7)])
    return mesh


def group(parent, name):
    child = bpy.data.collections.new(name)
    parent.children.link(child)
    return child


def add(collection, mesh, model, pos, heading, scale):
    thing = bpy.data.objects.new(model, mesh)
    thing.location, thing.scale = pos, scale
    thing.rotation_euler = (0, 0, -math.radians(heading))
    thing["model"] = model
    collection.objects.link(thing)


def build(placed):
    buildings, points = group(bpy.context.scene.collection, "buildings"), group(bpy.context.scene.collection, "trees_and_props")
    paint = {name: material(f"block_{name}", colour) for name, colour in COLOURS.items()}
    kinds = {}
    for item in placed["objects"]:
        kind = item["type"]
        if kind not in kinds:
            family = "unique" if kind == "unique" else cat.TYPES[kind][1]
            mesh = block(kind, family not in FLAT)
            mesh.materials.append(paint[family])
            kinds[kind] = group(buildings, kind), mesh
        add(*kinds[kind], item["model"], item["pos"], item["heading"], item["size"])
    green, plain = material("tree", (.06, .25, .07)), material("prop", (.8, .75, .6))
    for kind, model, x, y, z, heading in placed["points"]:
        if kind not in kinds:
            mesh = spike(kind)
            mesh.materials.append(green if kind in ("palm", "royal_palm", "shade", "mangrove") else plain)
            kinds[kind] = group(points, kind), mesh
        wide, tall = POINT_SIZE[kind]
        add(*kinds[kind], model, (x, y, z), heading, (wide, wide, tall))

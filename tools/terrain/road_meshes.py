"""Road, sidewalk and bridge meshes for Blender, from <key>_roads.json."""
import math

import bpy

COLOURS = {"asphalt": (0.045, 0.047, 0.052, 1), "sidewalk": (0.42, 0.40, 0.36, 1), "bridge": (0.33, 0.33, 0.32, 1)}


def normals(pts):
    out = []
    for i in range(len(pts)):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        gap = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        out.append((-(b[1] - a[1]) / gap, (b[0] - a[0]) / gap))
    return out


def ribbon(verts, faces, pts, half, lift):
    base = len(verts)
    for (x, y, z), (nx, ny) in zip(pts, normals(pts)):
        verts += [(x + nx * half, y + ny * half, z + lift), (x - nx * half, y - ny * half, z + lift)]
    faces += [(base + 2 * i, base + 2 * i + 1, base + 2 * i + 3, base + 2 * i + 2) for i in range(len(pts) - 1)]


def disc(verts, faces, p, radius, lift, sides=16):
    base = len(verts)
    verts += [(p[0] + radius * math.cos(2 * math.pi * i / sides), p[1] + radius * math.sin(2 * math.pi * i / sides),
               p[2] + lift) for i in range(sides)]
    faces.append(tuple(range(base, base + sides)))


def deck(verts, faces, pts, half, depth=1.1):
    """A solid slab under each raised stretch."""
    base = len(verts)
    for (x, y, z), (nx, ny) in zip(pts, normals(pts)):
        for side, drop in ((1, 0.02), (-1, 0.02), (-1, depth), (1, depth)):
            verts.append((x + nx * half * side, y + ny * half * side, z - drop))
    for i in range(len(pts) - 1):
        a, b = base + 4 * i, base + 4 * i + 4
        faces += [(a + j, b + j, b + (j + 1) % 4, a + (j + 1) % 4) for j in range(4)]


def raised_runs(road):
    run = []
    for p, up in zip(road["pts"], road["deck"]):
        if up:
            run.append(p)
        elif len(run) > 1:
            yield run
            run = []
        else:
            run = []
    if len(run) > 1:
        yield run


def add(group, name, verts, faces, colour):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mat = bpy.data.materials.get(colour) or bpy.data.materials.new(colour)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = COLOURS[colour]
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    mesh.materials.append(mat)
    group.objects.link(bpy.data.objects.new(name, mesh))


def curves(group, roads):
    """The centre lines, kept as editable curves with their class and lanes."""
    for i, road in enumerate(roads):
        curve = bpy.data.curves.new(f"{road['name']} {i:03d}", "CURVE")
        curve.dimensions = "3D"
        spline = curve.splines.new("POLY")
        spline.points.add(len(road["pts"]) - 1)
        for point, p in zip(spline.points, road["pts"]):
            point.co = (*p, 1)
        item = bpy.data.objects.new(curve.name, curve)
        for field in ("kind", "lanes", "speed", "width"):
            item[field] = road[field]
        group.objects.link(item)


def junctions(group, roads):
    """One cap per road end, so crossings have no gaps and nothing overlaps."""
    ends = {}
    for r in roads:
        for p in (r["pts"][0], r["pts"][-1]):
            spot = (round(p[0]), round(p[1]))
            ends[spot] = max(ends.get(spot, (0, p)), (r["width"] / 2, p))
    caps = ([], [])
    for half, p in ends.values():
        disc(*caps, p, half, 0.09)
    add(group, "junctions", *caps, "asphalt")


def surfaces(group, roads, kind):
    top, walk = ([], []), ([], [])
    for r in (r for r in roads if r["kind"] == kind):
        ribbon(*top, r["pts"], r["width"] / 2, 0.06)
        if r["walk"]:
            ribbon(*walk, r["pts"], r["width"] / 2 + r["walk"], 0.02)
    add(group, f"road_{kind}", *top, "asphalt")
    if walk[0]:
        add(group, f"sidewalk_{kind}", *walk, "sidewalk")


def build(roads):
    root = bpy.context.scene.collection
    solid, lines = bpy.data.collections.new("roads"), bpy.data.collections.new("road_centrelines")
    root.children.link(solid)
    root.children.link(lines)
    for kind in sorted({r["kind"] for r in roads}):
        surfaces(solid, roads, kind)
    junctions(solid, roads)
    slabs = ([], [])
    for r in roads:
        for run in raised_runs(r):
            deck(*slabs, run, r["width"] / 2 + r["walk"] + 0.4)
    add(solid, "bridge_decks", *slabs, "bridge")
    curves(lines, roads)
    lines.hide_viewport = lines.hide_render = True

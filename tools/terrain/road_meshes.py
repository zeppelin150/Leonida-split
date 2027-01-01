"""Road, sidewalk and bridge meshes for Blender, from <key>_roads.json."""
import math

import bpy

COLOURS = {"asphalt": (0.045, 0.047, 0.052, 1), "sidewalk": (0.42, 0.40, 0.36, 1), "bridge": (0.33, 0.33, 0.32, 1), "gravel": (0.27, 0.22, 0.15, 1), "path": (0.40, 0.38, 0.34, 1), "dirt": (0.30, 0.23, 0.15, 1), "boardwalk": (0.28, 0.20, 0.13, 1), "tile": (0.62, 0.50, 0.38, 1), "quay": (0.46, 0.44, 0.39, 1), "lawn": (0.10, 0.20, 0.05, 1), "wire": (0.02, 0.02, 0.02, 1), "yellow": (0.62, 0.42, 0.04, 1), "white": (0.72, 0.72, 0.70, 1)}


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


def caps(verts, faces, roads):
    """One cap per road end, so crossings have no gaps and nothing overlaps."""
    ends = {}
    for r in roads:
        for p in (r["pts"][0], r["pts"][-1]):
            spot = (round(p[0]), round(p[1]))
            ends[spot] = max(ends.get(spot, (0, p)), (r["width"] / 2, p))
    for half, p in ends.values():
        disc(verts, faces, p, half, 0.09)


def surfaces(group, roads, kind):
    top, walk = ([], []), ([], [])
    for r in (r for r in roads if r["kind"] == kind):
        ribbon(*top, r["pts"], r["width"] / 2, 0.06)
        if r["walk"]:
            ribbon(*walk, r["pts"], r["width"] / 2 + r["walk"], 0.02)
    add(group, f"road_{kind}", *top, "asphalt")
    if walk[0]:
        add(group, f"sidewalk_{kind}", *walk, "sidewalk")


def along(pts, start, stop):
    """The stretch of a road between two distances from its start."""
    out, run = [], 0.0
    for a, b in zip(pts, pts[1:]):
        gap = math.dist(a, b) or 1e-6
        for goal in (start, stop):
            if run <= goal < run + gap:
                t = (goal - run) / gap
                out.append(tuple(p + (q - p) * t for p, q in zip(a, b)))
        run += gap
        if start < run < stop:
            out.append(tuple(b))
    return out


def shifted(pts, off):
    return [(x + nx * off, y + ny * off, z) for (x, y, z), (nx, ny) in zip(pts, normals(pts))]


def dashes(pts, length, clear, dash=3.0, gap=6.0):
    count = int((length - 2 * clear) // (dash + gap))
    return [along(pts, clear + i * (dash + gap), clear + i * (dash + gap) + dash) for i in range(count)]


def paint_road(road, yellow, white, clear=9.0):
    """Double yellow centre lines on main roads, dashes elsewhere, lane lines on four lanes."""
    pts, wide = road["pts"], road["width"]
    length = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    if length < 2 * clear + 3:
        return
    broken = dashes(pts, length, clear)
    if wide >= 12:
        for off in (-.16, .16):
            ribbon(*yellow, shifted(along(pts, clear, length - clear), off), .055, .1)
    else:
        for piece in broken:
            ribbon(*yellow, piece, .06, .1)
    for off in ((-wide / 4, wide / 4) if road["lanes"] == 4 else ()):
        for piece in broken:
            ribbon(*white, shifted(piece, off), .06, .1)


def markings(group, roads):
    yellow, white, ends = ([], []), ([], []), meetings(roads)
    for road in roads:
        zebra(white, road, ends)
        if road["width"] >= 9:
            paint_road(road, yellow, white)
    add(group, "paint_yellow", *yellow, "yellow")
    add(group, "paint_white", *white, "white")



def wire(verts, faces, a, b, side, sag=.7, parts=6):
    """One sagging line between two poles."""
    gap = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    nx, ny = -(b[1] - a[1]) / gap * side, (b[0] - a[0]) / gap * side
    line = []
    for i in range(parts + 1):
        t = i / parts
        line.append((a[0] + (b[0] - a[0]) * t + nx, a[1] + (b[1] - a[1]) * t + ny, a[2] + (b[2] - a[2]) * t + 12.25 - sag * 4 * t * (1 - t)))
    base = len(verts)
    verts += [(x, y, z + lift) for x, y, z in line for lift in (0, .035)]
    faces += [(base + 2 * i, base + 2 * i + 2, base + 2 * i + 3, base + 2 * i + 1) for i in range(parts)]


def walked(group, paths):
    """Footpaths. Boardwalks stand a step above the sand."""
    for kind, colour in (("paved", "path"), ("dirt", "dirt"), ("boardwalk", "boardwalk")):
        mesh = ([], [])
        for path in (p for p in paths if p["kind"] == kind):
            ribbon(*mesh, path["pts"], path["width"] / 2, .32 if kind == "boardwalk" else .1)
            if kind == "boardwalk":
                deck(*mesh, [(x, y, z + .32) for x, y, z in path["pts"]], path["width"] / 2, .5)
                for post in path["pts"][::2]:
                    deck(*mesh, [(post[0] - .1, post[1], post[2]), (post[0] + .1, post[1], post[2])], path["width"] / 2 - .1, 2.4)
        add(group, f"path_{kind}", *mesh, colour)


def zebra(white, road, ends, bars=.5):
    """Crosswalks on main roads, set back from junctions of three or more roads."""
    length = sum(math.dist(a, b) for a, b in zip(road["pts"], road["pts"][1:]))
    if road["kind"] not in ("avenue", "boulevard") or length < 50:
        return
    for tip, pts in ((road["pts"][0], road["pts"]), (road["pts"][-1], road["pts"][::-1])):
        count, wide = ends[round(tip[0]), round(tip[1])]
        if count > 2:
            stretch = along(pts, wide / 2 + 3, wide / 2 + 6)
            for n in range(int(road["width"] / (bars * 2))):
                ribbon(*white, shifted(stretch, -road["width"] / 2 + bars * (2 * n + 1)), bars / 2, .1)


def meetings(roads):
    ends = {}
    for road in roads:
        for x, y, _ in (road["pts"][0], road["pts"][-1]):
            count, wide = ends.get((round(x), round(y)), (0, 0))
            ends[round(x), round(y)] = (count + 1, max(wide, road["width"]))
    return ends


def plinth(verts, faces, block, inset=.1):
    """Masonry under a building that stands higher than the ground around it."""
    x, y, heading, w, d, top, foot = block
    base, a, half = len(verts), math.radians(heading), (w / 2 - inset, d / 2 - inset)
    for z in (foot, top):
        verts += [(x + math.cos(a) * u * half[0] + math.sin(a) * v * half[1], y - math.sin(a) * u * half[0] + math.cos(a) * v * half[1], z) for u, v in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    faces += [(base + 4, base + 5, base + 6, base + 7), *((base + k, base + (k + 1) % 4, base + 4 + (k + 1) % 4, base + 4 + k) for k in range(4))]


def extras(placed):
    """Gravel driveways, plinths and overhead wires, from the placements file."""
    group = bpy.data.collections.new("drives_and_wires")
    bpy.context.scene.collection.children.link(group)
    gravel, wires, stone = ([], []), ([], []), ([], [])
    for block in placed.get("plinths", ()):
        plinth(*stone, block)
    for drive in placed.get("drives", ()):
        ribbon(*gravel, drive["pts"], drive["width"] / 2, .13)
    for a, b in placed.get("wires", ()):
        for side in (-1, 0, 1):
            wire(*wires, a, b, side)
    walked(group, placed.get("paths", ()))
    for colour, shapes in placed.get("ground", ()):
        verts, faces = [], []
        for shape in shapes:
            faces.append(tuple(range(len(verts), len(verts) + len(shape))))
            verts += [tuple(p) for p in shape]
        add(group, f"ground_{colour}", verts, faces, colour)
    add(group, "plinths", *stone, "quay")
    add(group, "driveways", *gravel, "gravel")
    add(group, "wires", *wires, "wire")


def build(roads):
    root = bpy.context.scene.collection
    solid, lines = bpy.data.collections.new("roads"), bpy.data.collections.new("road_centrelines")
    root.children.link(solid)
    root.children.link(lines)
    for kind in sorted({r["kind"] for r in roads}):
        surfaces(solid, roads, kind)
    rounds = ([], [])
    caps(*rounds, roads)
    add(solid, "junctions", *rounds, "asphalt")
    markings(solid, roads)
    slabs = ([], [])
    for r in roads:
        for run in raised_runs(r):
            deck(*slabs, run, r["width"] / 2 + r["walk"] + 0.4)
    add(solid, "bridge_decks", *slabs, "bridge")
    curves(lines, roads)
    lines.hide_viewport = lines.hide_render = True

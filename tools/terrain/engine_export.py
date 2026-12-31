#!/usr/bin/env python3
"""Exports a populated island as .glb files for a game engine.

    python3 tools/terrain/engine_export.py OUT_DIR KEY ENGINE_DIR

Run after populate.py. Writes terrain.glb, roads.glb and town.glb (metres, Y up, one shared
mesh per design), and island.json with the places to visit. Ground tiles with land on them
keep full detail; open sea is coarse.
"""
import json
import pathlib
import sys

import bpy
import numpy as np

import blender_build as build
import engine_far
import grass_pack
import living_meshes
import lot_meshes
import outer_tiles
import placed_meshes
import road_meshes
import sol_views

TILE = 128          # samples, 2 m each
HEM = 2.0          # metres of curtain below the edge of each square of ground
# title, street, how far along it (0 to 1), which way to look (1 or -1, or 0 for the marina)
STOPS = [("Calle Hueso", "Calle Hueso", .34, 1), ("The harbor", "Breakwater", .72, 0), ("Dewey Avenue", "Dewey Ave", .30, 1), ("Livestock Island", "Shrimp Rd", .35, 1)]


def squares(height):
    """The ground in squares, as (rows and columns, stride). On the big map, squares with only a corner of land are quartered."""
    rows, cols = height.shape[0] - 1, height.shape[1] - 1
    for r in range(0, rows, TILE):
        for c in range(0, cols, TILE):
            box = (r, min(r + TILE, rows), c, min(c + TILE, cols))
            if not build.is_big(height) or build.stride(height, box) == 4:
                yield box, build.stride(height, box)
                continue
            half = TILE // 2
            for r0, r1 in ((r, min(r + half, box[1])), (r + half, box[1])):
                for c0, c1 in ((c, min(c + half, box[3])), (c + half, box[3])):
                    if r1 > r0 and c1 > c0:
                        yield (r0, r1, c0, c1), build.stride(height, (r0, r1, c0, c1))


def ground(height, meta, key, material):
    group = placed_meshes.group(bpy.context.scene.collection, "terrain")
    for (r, r1, c, c1), step in squares(height):
        mesh = build.tile_mesh(f"ground_{r:04d}_{c:04d}", height, meta, build.steps(r, r1, step), build.steps(c, c1, step), HEM)
        mesh.materials.append(material)
        group.objects.link(bpy.data.objects.new(mesh.name, mesh))
    return group


def save(path):
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_extras=True, export_yup=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=88, export_vertex_color="ACTIVE", export_animations=False, export_cameras=False, export_lights=False)
    print(path.name, round(path.stat().st_size / 1e6, 1), "MB")


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def on_street(plan, name, fraction, way):
    """A spot part of the way along a street, and a point further on."""
    pts = whole_street(plan, name)
    n = min(max(1, round(fraction * (len(pts) - 1))), len(pts) - 2)
    ahead = pts[min(max(n + way * 6, 0), len(pts) - 1)]
    return pts[n], ahead


def whole_street(plan, name):
    """All of a street's points in order from its north or west end."""
    pts = [tuple(p) for r in plan["roads"] if r["name"] == name for p in r["pts"]]
    tall = max(p[1] for p in pts) - min(p[1] for p in pts) > max(p[0] for p in pts) - min(p[0] for p in pts)
    return sorted(set(pts), key=lambda p: -p[1] if tall else p[0])


def marina(placed):
    docks = [i["pos"] for i in placed["objects"] if i["type"] == "dock"]
    return [round(sum(p[k] for p in docks) / len(docks), 1) for k in (0, 1)]


def first_of(placed, kind):
    return next(i["pos"] for i in placed["objects"] if i["type"] == kind)


def manatee_spot(placed):
    groups = [g for g in placed["life"]["wildlife"] if g["kind"] == "manatee"]
    return max(groups, key=lambda g: (g["at"][0] > 0 and g["deep"] < -2, g["count"], -g["radius"]))["at"]


def street_views(plan, placed):
    for title, street, fraction, way in STOPS:
        (x, y, z), ahead = on_street(plan, street, fraction, way)
        yield dict(name=title, at=[x, y, z], look=list(ahead[:2]) if way else marina(placed))


def step_clear(placed, x, y, look, room=3.2):
    """Moves a viewpoint along its own line of sight until no parked car is in the way."""
    way = np.array(look) - (x, y)
    way = way / np.hypot(*way)
    for n in range(20):
        spot = np.array([x, y]) + way * n
        if all(np.hypot(*(np.array(v["pos"][:2]) - spot)) > room for v in placed["vehicles"]):
            return [round(float(v), 1) for v in spot]
    return [x, y]


def views(placed, plan):
    """Spots worth standing in, or swimming in."""
    out = list(street_views(plan, placed))
    x, y, z, look = trailer_lane(placed)
    out.insert(3, dict(name="Trailer court", at=[*step_clear(placed, x, y, look), z], look=look))
    hall = first_of(placed, "terminal")
    out.append(dict(name="Airport", at=[hall[0] - 47, hall[1] - 23, 3.2], look=[hall[0] + 10, hall[1] - 14]))
    x, y = plan["helipads"][0]
    out.append(dict(name="Merryweather Key", at=[x - 14, y - 6, 3], look=[x + 60, y + 24]))
    out.append(dict(name="Boat basin", **beside(placed, "gofast", (-6, -27), (22, 20))))
    out.append(dict(name="Cruise pier", **beside(placed, "cruise_pier", (62, -12), (-50, 6))))
    x, y, z = first_of(placed, "dance_floor")
    out[1] = dict(name="Promenade", at=[x - 14, y - 22, z], look=[x + 2, y + 4])
    walk = max((p["pts"] for p in placed["paths"] if p["kind"] == "boardwalk"), key=lambda pts: pts[-1][1])
    out.append(dict(name="Mangrove grove", at=[*walk[3][:2], 1.4], look=walk[7][:2]))
    x, y, z = manatee_spot(placed)
    out.append(dict(name="Manatees", at=[x - 2, y - 2, -3.9], look=[x, y], pitch=-.05))
    return out


def beside(placed, kind, step, look):
    """A spot off to one side of the first thing of a kind, looking past it (metres east, north)."""
    x, y, z = next(i["pos"] for i in placed["objects"] if i["type"] == kind)
    return dict(at=[x + step[0], y + step[1], max(z, 2.5)], look=[x + look[0], y + look[1]])


def trailer_lane(placed):
    """Between two rows of a trailer court, looking down the lane."""
    court = [i for i in placed["objects"] if i["type"] == "park_trailer"]
    first = max(court, key=lambda i: sum(np.hypot(i["pos"][0] - o["pos"][0], i["pos"][1] - o["pos"][1]) < 40 for o in court))
    a = np.radians(first["heading"])
    x, y, z = first["pos"]
    x, y = x + np.sin(a) * 12, y + np.cos(a) * 12
    near = min((o["pos"] for o in court if np.hypot(o["pos"][0] - x, o["pos"][1] - y) > 35), key=lambda p: abs((p[0] - x) * np.sin(a) + (p[1] - y) * np.cos(a)))
    side = np.sign((near[0] - x) * np.cos(a) - (near[1] - y) * np.sin(a)) or 1
    return round(float(x), 1), round(float(y), 1), z, [round(float(x + np.cos(a) * 40 * side), 1), round(float(y - np.sin(a) * 40 * side), 1)]


def level(height, size):
    """The ground's height at a spot, in metres."""
    rows, cols = height.shape
    return lambda x, y: float(height[int((.5 - y / size[1]) * (rows - 1)), int((x / size[0] + .5) * (cols - 1))])


def span(placed, size):
    """How far the ground goes, the outlying keys included: west, east, south and north."""
    boxes = [(-size[0] / 2, size[0] / 2, -size[1] / 2, size[1] / 2)]
    for area in placed["outer"]["areas"]:
        for ring in area.get("rings", ()):
            xs, ys = zip(*(p[:2] for p in ring))
            boxes.append((min(xs), max(xs), min(ys), max(ys)))
    west, east, south, north = zip(*boxes)
    return [round(v) for v in (min(west), max(east), min(south), max(north))]


def about(placed, plan, meta, height):
    """island.json: its place on the map, places to stand, names of districts, lights and parties."""
    areas = [dict(name=d["name"], rings=d["rings"]) for d in plan["districts"]] + [dict(name=a["name"], rings=a["around"]) for a in placed["outer"]["areas"]]
    more = engine_far.extras(placed)
    if any(i["type"] == "dance_floor" for i in placed["objects"]):          # Cayo Hueso
        stops = [*views(placed, plan), *engine_far.views(placed)]
        more["parties"] = [dict(at=first_of(placed, "dance_floor"), hours="party"), *more["parties"]]
    else:
        stops = sol_views.views(placed, level(height, meta["size_m"]))
    return dict(name=placed["island"].split(",")[0], world=placed["centre"], span=span(placed, meta["size_m"]), size=meta["size_m"], views=stops, districts=areas, **more)


def one_copy(path):
    """Tells Godot not to store the ground twice. It makes a second mesh for shadows with shared corners, which the ground has already, and on Islas del Sol that came to 60 MB."""
    note, setting = pathlib.Path(f"{path}.import"), "meshes/create_shadow_meshes="
    text = note.read_text() if note.exists() else f'[remap]\n\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\n\n[params]\n\n{setting}false\n'
    note.write_text(text.replace(setting + "true", setting + "false"))


def run(out, key, target):
    target.mkdir(parents=True, exist_ok=True)
    meta = json.loads((out / f"{key}.json").read_text())
    plan = json.loads((out / f"{key}_roads.json").read_text())
    placed = json.loads((out / f"{key}_placements.json").read_text())
    clear()
    height = np.load(out / f"{key}_graded.npy")
    home = ground(height[::2, ::2], meta, key, build.image_material("ground", build.ground_picture(out, key)))
    if key.startswith("cayo_hueso"):
        outer_tiles.add(out, home, height, meta["size_m"])
    save(target / "terrain.glb")
    one_copy(target / "terrain.glb")
    grass_pack.write(out, key, height, meta["size_m"], target)
    clear()
    road_meshes.build(plan["roads"])
    road_meshes.extras(placed)
    lot_meshes.build(placed.get("lots", ()))
    bpy.data.batch_remove([o for o in bpy.data.objects if o.type == "CURVE"])
    save(target / "roads.glb")
    clear()
    placed_meshes.FOR_ENGINE["on"] = True
    cache = placed_meshes.build(placed, small_things=False)
    triangles = sum(len(p.vertices) - 2 for o in bpy.data.objects for p in o.data.polygons)
    print(len(cache), "designs,", len(bpy.data.objects), "objects,", triangles, "triangles")
    save(target / "town.glb")
    clear()
    copies = placed_meshes.scatter(placed)
    print(len(copies), "small designs,", sum(len(v) // 5 for v in copies.values()), "copies")
    save(target / "kit.glb")
    (target / "scatter.json").write_text(json.dumps(copies, separators=(",", ":")))
    clear()
    life = living_meshes.lists(placed["life"])
    home = placed_meshes.group(bpy.context.scene.collection, "life")
    for mesh in living_meshes.meshes(life, placed["events"]["titles"]).values():
        home.objects.link(bpy.data.objects.new(mesh.name, mesh))
    save(target / "life.glb")
    (target / "life.json").write_text(json.dumps(life, separators=(",", ":")).replace("/", "-"))
    (target / "events.json").write_text(json.dumps(placed["events"], separators=(",", ":")).replace("/", "-"))
    (target / "island.json").write_text(json.dumps(about(placed, plan, meta, height), separators=(",", ":")))


if __name__ == "__main__":
    run(pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]).resolve())

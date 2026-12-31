"""Puts our own stand-in buildings, trees and props in Blender, one mesh per design.

Rockstar's models can't be used here, so each spot gets a building of the right type and
size from the kit_* files. Every object keeps the name of the GTA VI model it stands for,
or of the landmark it is waiting for, as its name and its "model" property.
"""
import math
import zlib

import bpy

import game_models
import kit_airport
import kit_base
import kit_body
import kit_dens
import kit_events
import kit_fleet
import kit_fort
import kit_garden
import kit_green
import kit_homes
import kit_jet
import kit_livestock
import kit_manor
import kit_nature
import kit_outer
import kit_owned
import kit_pier
import kit_props
import kit_ride
import kit_rock
import kit_rosa_flats
import kit_rosa_port
import kit_rosa_shore
import kit_rosa_street
import kit_rosa_yard
import kit_seaplane
import kit_security
import kit_services
import kit_ships
import kit_sol_civic
import kit_sol_nature
import kit_sol_resort
import kit_sol_town
import kit_sol_trade
import kit_special
import kit_tapia
import kit_town
import kit_vehicles
import kit_waterfront
from kit_parts import Builder

FIXED = {"asphalt": (.045, .047, .052), "agave": (.25, .36, .30), "rubber": (.02, .02, .022), "whitepaint": (.78, .78, .76), "cone": (.80, .19, .03), "mailblue": (.04, .11, .32), "trim": (.86, .85, .81), "deck": (.40, .33, .26), "concrete": (.50, .48, .44), "glass": (.05, .10, .13), "door": (.16, .12, .10), "metal": (.42, .44, .46),
         "flatroof": (.55, .54, .51), "skirt": (.36, .34, .31), "wood": (.24, .16, .10), "thatch": (.42, .31, .16), "cladding": (.55, .60, .62), "shutterdoor": (.45, .48, .50),
         "reddoor": (.50, .03, .03), "hull": (.82, .84, .85), "rust": (.30, .13, .06), "dirty": (.40, .38, .30), "tarp": (.03, .16, .42), "trunk": (.25, .19, .13),
         "block": (.46, .45, .36), "tactical": (.06, .075, .07), "earth": (.40, .33, .22), "sack": (.52, .45, .30), "paper": (.80, .76, .62),
         "leaf": (.10, .24, .05), "leaf2": (.19, .29, .06), "leaf3": (.06, .17, .045), "leaf4": (.045, .13, .05), "lamp": (1, .9, .65), "coral1": (.62, .18, .34), "coral2": (.66, .45, .14), "coral3": (.36, .16, .52),
         "yellowfish": (.90, .68, .05), "bluefish": (.04, .16, .62), "tealfish": (.04, .50, .48), "pinkfish": (.86, .32, .44), "bluebird": (.28, .36, .44), "manatee": (.25, .26, .25), "iguana": (.36, .40, .10), "jelly": (.72, .74, .84), "pool": (.10, .52, .62), "party1": (.95, .10, .45), "party2": (.10, .70, .95), "party3": (.98, .75, .10), "party4": (.45, .15, .95), "glow": (1, .96, .86), "growpink": (1, .42, .86), "landmark": (.30, .12, .72), "landmark2": (.16, .05, .46)}
WALLS = [(.80, .78, .70), (.78, .52, .44), (.50, .70, .60), (.82, .70, .38), (.42, .62, .74), (.76, .74, .72), (.70, .42, .34), (.60, .72, .48)]
SECOND = [(.60, .30, .22), (.75, .72, .64), (.30, .42, .44), (.72, .60, .44), (.70, .68, .62)]
ROOFS = [(.56, .58, .59), (.72, .72, .70), (.42, .20, .13), (.36, .40, .42), (.50, .30, .22)]
SHUTTERS = [(.05, .20, .16), (.06, .16, .34), (.30, .07, .05), (.75, .74, .70), (.04, .04, .045)]
AWNINGS = [(.55, .06, .05), (.05, .28, .32), (.75, .42, .06), (.06, .22, .12), (.50, .12, .30)]
SIGNS = [(.70, .10, .10), (.08, .30, .55), (.80, .55, .08), (.10, .40, .25), (.60, .14, .42)]
CARS = [(.74, .74, .72), (.05, .05, .055), (.38, .39, .41), (.42, .05, .04), (.05, .13, .30), (.55, .50, .40), (.10, .24, .20), (.62, .64, .66), (.60, .36, .08)]
FLOWERS = [(.72, .05, .32), (.80, .22, .05), (.60, .08, .50), (.82, .80, .74), (.75, .10, .12)]
CYCLES = {"flower": (FLOWERS, 1), "carpaint": (CARS, 1), "wall": (WALLS, 1), "wall2": (SECOND, 1), "roof": (ROOFS, 2), "shutter": (SHUTTERS, 3), "awning": (AWNINGS, 1), "sign": (SIGNS, 2)}
FOR_ENGINE = {"on": False}       # engine_export.py turns this on
HOMES = {"house", "cottage", "stilt", "trailer", "park_trailer", "flats", "floating", "general", "duplex", "raised_home"}
SHOPS = {"shop", "shop_row", "food", "bar", "work", "fish"}
MILITARY = {"office", "heli_hangar", "guardhouse"}
DRAB = {"wall": "block", "wall2": "block", "roof": "cladding", "shutter": "tactical", "sign": "tactical", "awning": "tactical"}
SAME = {"port_office": "marina_office", "transit_shed": "warehouse", "dive_shop": "shop", "park_trailer": "trailer", "cargo_shed": "warehouse", "big_bar": "bar", "shed": "shed"}
MODULES = (kit_airport, kit_base, kit_homes, kit_livestock, kit_services, kit_town, kit_ships, kit_security, kit_waterfront, kit_manor, kit_garden, kit_tapia, kit_rock, kit_fleet, kit_jet, kit_ride, kit_events, kit_dens, kit_outer, kit_owned, kit_pier, kit_special,
           kit_sol_town, kit_sol_civic, kit_sol_trade, kit_sol_resort, kit_sol_nature, kit_seaplane, kit_rosa_flats, kit_rosa_shore, kit_rosa_port, kit_rosa_street, kit_rosa_yard, kit_fort)


def material(name, colour):
    found = bpy.data.materials.get(name)
    if found:
        return found
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = .15 if name == "glass" else .5 if name in ("metal", "hull") else .88
    if name in ("lamp", "glow", "growpink"):
        shader.inputs["Emission Color"].default_value, shader.inputs["Emission Strength"].default_value = (*colour, 1), 2.0
    return mat


def paint(name, look):
    if isinstance(name, tuple):
        return material("tint_%02x%02x%02x" % tuple(round(c * 255) for c in name), name)
    if name in FIXED:
        return material(name, FIXED[name])
    colours, stride = CYCLES[name]
    pick = (look * stride + look // len(colours)) % len(colours)
    return material(f"{name}_{pick}", colours[pick])


def colour_of(name, look):
    if isinstance(name, tuple):
        return name
    if name in FIXED:
        return FIXED[name]
    colours, stride = CYCLES[name]
    return colours[(look * stride + look // len(colours)) % len(colours)]


SPECIAL = ("glass", "lamp", "glow", "growpink")


def slot_of(paint_name):
    """Which engine material a paint belongs to. Party lights keep their colours but get their own, so they can pulse."""
    if paint_name in SPECIAL:
        return paint_name
    return "party" if str(paint_name).startswith("party") else "painted"


def corner_colours(builder, look):
    out = []
    for face, p in zip(builder.faces, builder.paints):
        out += [1, 1, 1, 1] * len(face) if p in SPECIAL else [*colour_of(p, look), 1] * len(face)
    return out


def painted_mesh(name, builder, look):
    """The same mesh with its colours stored per corner and at most three materials, so an engine
    draws it in one step instead of one per colour."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(builder.verts, [], builder.faces)
    used = [slot_of(p) for p in builder.paints]
    slots = {p: i for i, p in enumerate(dict.fromkeys(used))}
    for p in slots:
        mesh.materials.append(material(p, FIXED[p]) if p in FIXED else material(p, (1, 1, 1)))
    mesh.polygons.foreach_set("material_index", [slots[p] for p in used])
    layer = mesh.color_attributes.new("paint", "FLOAT_COLOR", "CORNER")
    layer.data.foreach_set("color", corner_colours(builder, look))
    mesh.color_attributes.active_color = layer
    mesh.update()
    return mesh


def to_mesh(name, builder, look):
    if FOR_ENGINE["on"]:
        return painted_mesh(name, builder, look)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(builder.verts, [], builder.faces)
    slots = {}
    for p in builder.paints:
        if p not in slots:
            slots[p] = len(slots)
            mesh.materials.append(paint(p, look))
    mesh.polygons.foreach_set("material_index", [slots[p] for p in builder.paints])
    mesh.update()
    return mesh


def drawing(kind):
    name = SAME.get(kind, kind)
    if name in kit_special.PLAIN:
        return kit_special.PLAIN[name]
    return next(getattr(m, name) for m in MODULES if hasattr(m, name))


def true_to_life(item):
    """Whether an object is one of the game's own at its true size."""
    return tuple(item["size"]) == game_models.size_as(item["type"], item["model"])


def styles(kind, item):
    """(which form a building takes, which paint). One of the game's own keeps the same form wherever it stands, and comes in a few colours."""
    if kind == "unique":
        return 0, 0
    spot = int(abs(item["pos"][0]) * 7 + abs(item["pos"][1]) * 13)
    if kind in HOMES | SHOPS and true_to_life(item):
        return zlib.crc32(item["model"].encode()) % 24, spot % 5
    look = spot % (24 if kind in HOMES else 10)
    return look, look


def mesh_key(kind, item, form, look):
    """Buildings with the same key share a mesh."""
    if kind == "unique":
        return item["model"]
    return (item["model"], look) if true_to_life(item) else (kind, tuple(item["size"]), form, look)


def draw_building(kind, item, form):
    """A landmark, one of the game's own with its walls where the real one has them, or a kit that fills its size."""
    b, size = Builder(), item["size"]
    walls = game_models.walls_as(kind, item["model"]) if true_to_life(item) else None
    if kind == "unique":
        kit_special.landmark(b, *size, item["model"])
    elif walls:
        kit_body.draw(b, drawing(kind), kind, size, walls, form)
    else:
        drawing(kind)(b, *size, form)
    if kind in MILITARY:
        b.paints = [DRAB.get(p, p) for p in b.paints]
    return b


def building_mesh(item, cache):
    kind = item["type"]
    form, look = styles(kind, item)
    key = mesh_key(kind, item, form, look)
    if key not in cache:
        cache[key] = to_mesh(f"{item['model'] if kind == 'unique' else kind}_{look:02d}", draw_building(kind, item, form), look)
    return cache[key]


def plant(kind, model, look):
    """A plant or street lamp, as big as the game's own if we know how big that is."""
    b, size = Builder(), game_models.PROPS.get(model)
    if size and kind in ("palm", "royal_palm"):
        kit_nature.real_palm(b, kind, look, size, "bend" in model)
        return b
    (kit_green if kind in kit_green.KINDS else kit_nature).draw(b, kind, look)
    if size and kind not in ("lounger", "parasol"):
        kit_nature.fit(b, *size[:3])
    return b


def point_mesh(kind, model, spot, cache):
    """Each model in two or three forms, so that a row of them doesn't look stamped."""
    look = int(abs(spot[0]) * 5 + abs(spot[1]) * 3) % (3 if kind in ("palm", "bush", "shade") else 2)
    key = ("point", model, look)
    if key not in cache:
        number = sum(k[0] == "point" and cache[k].name.startswith(kind) for k in cache if isinstance(k, tuple))
        cache[key] = to_mesh(f"{kind}_{number:02d}", plant(kind, model, zlib.crc32(model.encode()) % 7 + look), number)
    return cache[key]


def group(parent, name):
    child = bpy.data.collections.new(name)
    parent.children.link(child)
    return child


def add(collection, mesh, model, pos, heading, label="", made=True):
    thing = bpy.data.objects.new(model, mesh)
    thing.location = pos
    thing.rotation_euler = (0, 0, -math.radians(heading))
    thing["model"] = model
    if label:
        thing["label"] = label
    if model.startswith("cayo_") and label and not made:
        thing["landmark"] = 1
    collection.objects.link(thing)


def scatter(placed):
    """One of each plant and prop, and where every copy stands: name -> [x, y, z, heading, scale, ...]."""
    home, cache, out = group(bpy.context.scene.collection, "kit"), {}, {}
    for kind, model, x, y, z, heading in placed["points"]:
        size = .92 + (abs(x) * 3.7 + abs(y) * 1.9) % 1 * .16 if kind not in ("street_light", "hedge", "lounger", "parasol") else 1
        out.setdefault(point_mesh(kind, model, (x, y), cache).name, []).extend((x, y, z, heading, round(size, 2)))
    for kind, _, x, y, z, heading in placed.get("props", ()):
        out.setdefault(prop_mesh(kind, x, y, cache).name, []).extend((x, y, z, heading, 1))
    for mesh in cache.values():
        home.objects.link(bpy.data.objects.new(mesh.name, mesh))
    return out


def build(placed, small_things=True):
    """Everything as objects. small_things=False leaves plants and props to scatter()."""
    buildings, nature = group(bpy.context.scene.collection, "buildings"), group(bpy.context.scene.collection, "trees_and_props")
    groups, cache = {}, {}
    for item in placed["objects"]:
        home = groups.get(item["type"]) or groups.setdefault(item["type"], group(buildings, item["type"]))
        add(home, building_mesh(item, cache), item["model"], item["pos"], item["heading"], item.get("name", ""), item["type"] != "unique")
    for kind, model, x, y, z, heading in placed["points"] if small_things else ():
        home = groups.get(kind) or groups.setdefault(kind, group(nature, kind))
        add(home, point_mesh(kind, model, (x, y), cache), model, (x, y, z), heading)
    vehicles(placed.get("vehicles", ()), cache)
    props(placed.get("props", ()) if small_things else (), group(nature, "props"), cache)
    return cache


def vehicles(parked, cache):
    import keys_vehicles
    home = group(bpy.context.scene.collection, "vehicles")
    for item in parked:
        kind, look = item["type"], int(abs(item["pos"][0]) * 7 + abs(item["pos"][1]) * 13) % len(CARS)
        if ("car", kind, look) not in cache:
            b = Builder()
            kit_vehicles.draw(b, kind, keys_vehicles.TYPES[kind][0], look)
            cache["car", kind, look] = to_mesh(f"car_{kind}_{look:02d}", b, look)
        add(home, cache["car", kind, look], item["model"], item["pos"], item["heading"])


def props(small, home, cache):
    for kind, model, x, y, z, heading in small:
        add(home, prop_mesh(kind, x, y, cache), model, (x, y, z), heading)


def prop_mesh(kind, x, y, cache):
    look = int(abs(x) * 5 + abs(y) * 3) % 5
    if ("prop", kind, look) not in cache:
        b = Builder()
        kit_props.draw(b, kind, look)
        cache["prop", kind, look] = to_mesh(f"prop_{kind}_{look:02d}", b, look)
    return cache["prop", kind, look]

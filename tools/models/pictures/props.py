"""Small scanned things for porches, yards, docks and roofs: Poly Haven's models (CC0) made light, their pictures in one atlas.

Each line of THINGS is one prop. For every one we fetch the model, take the pieces we want, stand them on the ground with the front
to +y, and have thinning.py bring it down twice: a full form, and a light one for things with many copies. Each form has a cell of its own.
Out come build/props/<name>.npz and the set props_c, props_n, props_o. Needs bpy, like rooms.py. What has been made is kept beside the
downloads, so a second run only makes the lines that changed.
"""
import fnmatch
import json

import numpy as np

from shop.mesh import spin, unit
from shop.places import PROPS, SCANS

from .tools import curl, light, save

SIZE = 4096  # of the atlas
LOOK = 1     # raise this when the code makes things differently, so that all of them are made again
ALONE = True


def thing(id, tris, cell=256, **how):
    """One prop: Poly Haven's name for it, and the triangles and the width of picture it deserves.

    only, leave  which pieces, by name       move   {piece: (x, y, z, turn, tip, lean)}, where to put it instead
    turn, tip    how it is set down          light  triangles of the light form, a quarter unless it says so
    size         some were made larger than life: this brings a seat to .45 and a table to .75
    far          it is seen from afar or stands alone, so the light form gets a smaller picture
    hung         it goes up on walls and ceilings, where people see it from below
    wrap, few    "each" or "all": the full form, or the light one, is made by wrapping the pieces tight instead of thinning them
    crumbs       smallest piece, in metres   least  how well a side must show to be kept, in looks out of 160
    fresh        cut the picture anew        glass  {material: how solid it looks, or a colour for milk glass}
    grille       {material: its colour}, for wire whose picture is black where the holes are
    paint        (from, to): a colour that turns into another, so that what was red can take any tint
    patch        [(x0, y0, x1, y1, dx, dy)], parts of the picture covered with what is dx, dy away, in dots of 1024. {material: [...]} if only one
                 of its materials has something to hide
    """
    return dict(id=id, tris=tris, cell=cell, how=how)


PALE, MILK = (.86, .86, .84), (.80, .78, .70)
THINGS = {
    # walls, roofs and lights
    "aircon": thing("exterior_aircon_unit", 2000, 512, only="*rusted*", grille={"*_02": (.75, .72, .66)}, few="each", hung=True),
    "aircon_clean": thing("exterior_aircon_unit", 2000, 512, leave="*rusted*", grille={"*_02": (.86, .86, .84)}, few="each", hung=True),
    "hose": thing("garden_hose_wall_mounted_01", 2000, few="all", hung=True),
    "powerbox": thing("utility_box_01", 1000, 512, few="each"),
    "powerbox_wide": thing("utility_box_02", 1100, 512, few="each"),
    "fusebox": thing("power_box_01", 400, move={"*door": (.16, .04, 0)}, least=8, few="each", patch=[(506, 520, 628, 554, -106, 460)]),
    "camera": thing("security_camera_02", 900, patch=[(430, 214, 450, 235, 24, 0), (4, 625, 25, 646, 26, 0), (362, 626, 384, 648, -26, 0)], hung=True),
    "yardlight": thing("security_light", 900, light=300, glass={"*glass": (.60, .64, .60)}, hung=True),
    "lamp_bulkhead": thing("industrial_wall_lamp", 900, size=.75, glass={"*glass": .3}, hung=True),
    "lamp_barn": thing("industrial_wall_sconce", 900, light=280, hung=True),
    "lamp_cage": thing("industrial_caged_sconce", 1100, light=380, only="*sconce_b", hung=True),
    "lamp_bracket": thing("street_lamp_02", 1400, light=420, glass={"*glass": MILK}, far=True, hung=True),
    "lamppost": thing("street_lamp_01", 1800, light=500, glass={"*glass": MILK}, far=True, hung=True),
    "lamp_hang": thing("hanging_industrial_lamp", 1000, light=520, glass={"*glass": .3}, hung=True),
    "floodlight": thing("flood_lights", 800, only="*_wall_*", glass={"*glass": .3}, hung=True),
    "fan": thing("ceiling_fan", 1300, hung=True),
    # seats and tables
    "chair_plastic": thing("plastic_monobloc_chair_01", 900, 512, light=280),
    "chair_white": thing("painted_wooden_chair_01", 724, 512),
    "chair_blue": thing("painted_wooden_chair_02", 1000, 512, size=.8),
    "chair_cafe": thing("outdoor_table_chair_set_01", 1400, only="*chair_01", turn=76),
    "table_cafe": thing("outdoor_table_chair_set_01", 900, only="*table"),
    "chair_school": thing("SchoolChair_01", 1000, size=.9, light=300),
    "desk_school": thing("SchoolDesk_01", 1000, size=.86),
    "rocker": thing("Rockingchair_01", 1900, 512),
    "bench": thing("painted_wooden_bench", 630, 512, size=.8),
    "daybed": thing("vintage_day_bed", 1500, 512, far=True),
    "stool_bar": thing("bar_chair_round_01", 1200, 512, light=350),
    "stool_leather": thing("metal_stool_01", 1300, size=.86, light=480),
    "stool_steel": thing("metal_stool_03", 1000, light=320),
    "stool_white": thing("painted_wooden_stool", 500),
    "table_long": thing("painted_wooden_table", 600, 512, size=.8, paint=((.27, .35, .40), PALE)),
    "table_fold": thing("folding_wooden_stool", 1000),
    "picnic": thing("wooden_picnic_table", 1300, 512, turn=90),
    # things that hold things
    "bin": thing("metal_trash_can", 1000, 512, size=.82, leave="*rust*", move={"*_lid": (-.5, 0, .9)}, least=8, few="each"),
    "bin_rusty": thing("metal_trash_can", 1300, 512, size=.82, only="*rust*", light=450),
    "binbag": thing("trashbag", 900),
    "drum": thing("barrel_03", 700, 512, paint=((.23, .33, .47), PALE), few="each"),
    "drum_red": thing("Barrel_01", 600, 512, few="each"),
    "drum_plastic": thing("Barrel_02", 700, few="each"),
    "drum_rust": thing("barrel_stove", 1200, 512, few="all"),
    "barrel": thing("wine_barrel_01", 800, 512, wrap="all", few="all"),
    "crate_wood": thing("wooden_crate_01", 900, 512, few="each"),
    "crate_chest": thing("wooden_crate_02", 800, 512, turn=90, few="each", patch=[(26, 735, 142, 866, 0, 132), (246, 742, 376, 870, 0, 128)]),
    "crate_plastic": thing("plastic_crate_02", 1200, 512, light=400),
    "carton": thing("cardboard_box_01", 500, few="each"),
    "tote": thing("plastic_container", 1000, 512, few="each", patch=[(450, 834, 508, 893, -62, 0)]),
    "jerrycan": thing("metal_jerrycan", 800, few="each"),
    "jerrycan_green": thing("metal_jerrycan_green", 800, few="each"),
    "fuelcan": thing("plastic_jerrycan", 700, few="each", patch=[(90, 528, 178, 628, 178, 0), (178, 528, 266, 628, 90, 0), (440, 838, 584, 954, 150, 0)]),
    "gas": thing("propane_tank", 900, light=300, paint=((.55, .20, .20), PALE), patch=[(288, 514, 396, 594, 0, 110)]),
    "gas_small": thing("small_lpg_tank", 900, size=.7, light=300, patch=[(686, 845, 836, 950, -180, 0)]),
    "jug": thing("plastic_bottle_gallon", 500, 128),
    "bucket": thing("wooden_bucket_01", 800, light=300),
    "tub": thing("wooden_bucket_02", 900, 512, light=420),
    "pot_clay": thing("planter_pot_clay", 600),
    "planter": thing("planter_box_01", 800, 512, light=420),
    "planter_long": thing("planter_box_02", 900, 512, light=420),
    "planter_tall": thing("planter_box_03", 900, 512, light=500),
    "crate_army": thing("old_military_crate", 900, 512, only="*_a", leave="*cloth*", few="each"),
    "ammo_box": thing("ammo_box", 600, turn=90, few="each"),
    "sack_cement": thing("cement_bag", 400, few="each", patch=[(712, 448, 772, 590, 200, 0), (843, 806, 908, 934, 70, 0)]),
    # by the sea
    "lifering": thing("lifebuoy", 900, 512, light=300, patch=[(806, 182, 866, 246, 87, 18), (862, 236, 922, 330, 63, 34), (896, 322, 952, 394, 52, 0),
                      (636, 696, 690, 778, 52, 0), (652, 760, 726, 872, 48, -25), (706, 846, 760, 900, 30, -60), (744, 886, 782, 940, -60, 30)]),
    "lifejacket": thing("life_jacket", 1000, size=.65),
    "buoy": thing("ocean_buoy", 1500, 512, light=500, far=True, hung=True),
    "marker": thing("lateral_sea_marker", 1800, 512, light=600, crumbs=.2, few="each", far=True, hung=True),
    # yards, sheds and bars
    "stepladder": thing("wooden_ladder", 1000, turn=90),
    "ladder": thing("ladder_sectioned_01", 1200, only="ladder_section_01", light=500),
    "tyre": thing("old_tyre", 700, tip=90, light=260),
    "barrier": thing("concrete_road_barrier", 500, 512),
    "barrier_plain": thing("concrete_road_barrier_02", 500),
    "cannon": thing("cannon_01", 2200, 512, leave="*ball*", light=700, far=True),
    "shark": thing("bronze_shark_statue", 1400, turn=90),
    "lion": thing("lion_head", 1400, light=450),
    "gnome": thing("garden_gnome", 1200),
    "cat": thing("concrete_cat_statue", 900, 128),
    "firepit": thing("stone_fire_pit", 1100, 512, far=True),
    "generator": thing("portable_generator", 2200, 512, glass={"*glass": .2}, few="all",
                       patch={"portable_generator": [(487, 988, 534, 1016, 49, -4), (312, 882, 350, 897, 78, -536), (723, 560, 759, 594, -101, 206)]}),
    "compressor": thing("old_military_compressor", 2400, 512, glass={"*glass": .2}, light=1200),
    "handtruck": thing("hand_truck", 1300, light=420),
    "spade": thing("rusted_spade_01", 500, 128, light=180),
    "wateringcan": thing("watering_can_metal_01", 900, 128, least=14, light=300),
    "hydrant": thing("fire_hydrant", 1500, only="*_aged", leave="*chain*", light=420),
    "toolbox": thing("metal_toolbox", 700, least=8, few="each",
                     move={"*lid": (0, -.1, .12), "*_handle": (0, 0, .21), "*latch_l": (.12, .11, .13), "*latch_r": (-.12, .11, .13)}),
    "lantern": thing("Lantern_01", 1500, light=900, crumbs=.008, glass={"*glass": (.46, .47, .42)}),
    "car_cover": thing("covered_car", 2000, 512, few="all", far=True),
    "chalkboard": thing("standing_chalkboard_01", 600, 512, size=.76, light=200),
    "sign_wet": thing("WetFloorSign_01", 228, light=120),
    "tv": thing("television_02", 700, patch=[(274, 455, 291, 534, 0, -78)]),
    "radio": thing("boombox", 1000, size=.82, patch={"boombox": [  # its stickers and makers' names
        (554, 382, 682, 510, -526, -2), (742, 514, 850, 634, -406, -126), (716, 778, 840, 892, -348, -382), (13, 117, 39, 133, 523, 177), (317, 877, 354, 889, 619, 83)]}),
    "boots": thing("rubber_boots", 900, only="*dirt*", least=16, light=300,
                   patch=[(448, 48, 504, 74, 80, 0), (648, 398, 704, 424, -80, 0), (0, 0, 384, 352, 384, 0), (0, 352, 384, 740, 384, 0)]),
    "dartboard": thing("dartboard", 300),
    "rack": thing("worn_metal_rack", 1100, light=400),
    "ball": thing("dirty_football", 400, 128),
    "chest": thing("treasure_chest", 1300, 512, wrap="each", few="each"),
}


# fetching and reading -----------------------------------------------------------------------------------------

def got(id):
    """The folder with a model's glTF and its pictures, downloaded if need be."""
    d = SCANS / "models" / id
    if (d / "done").exists():
        return d
    d.mkdir(parents=True, exist_ok=True)
    curl(f"https://api.polyhaven.com/files/{id}", d / "files.json")
    doc = json.loads((d / "files.json").read_text())["gltf"]["1k"]["gltf"]
    for name, file in {f"{id}.gltf": doc, **doc["include"]}.items():
        if ".." in name or name.startswith("/") or not file["url"].startswith("https://dl.polyhaven.org/"):
            raise ValueError(f"{id} wants to write {name} from {file['url']}")
        (d / name).parent.mkdir(parents=True, exist_ok=True)
        curl(file["url"], d / name)
    (d / "done").touch()
    return d


def _spots(doc):
    """Where every node stands, its parents' moves included, as 4 x 4 each."""
    own = []
    for n in doc["nodes"]:
        x, y, z, w = n.get("rotation", (0, 0, 0, 1))
        m = np.eye(4)
        m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                              [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * n.get("scale", (1, 1, 1))
        m[:3, 3] = n.get("translation", (0, 0, 0))
        own.append(m)
    above = {child: k for k, n in enumerate(doc["nodes"]) for child in n.get("children", ())}
    out = []
    for k, m in enumerate(own):
        while k in above:
            k = above[k]
            m = own[k] @ m
        out.append(m)
    return out


def _like(name, patterns):
    return any(fnmatch.fnmatch(name, p) for p in ([patterns] if isinstance(patterns, str) else patterns))


def _taker(folder, doc):
    """A function that reads one list of numbers from a glTF."""
    blob = (folder / doc["buffers"][0]["uri"]).read_bytes()

    def take(k):
        a = doc["accessors"][k]
        wide = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a["type"]]
        kind = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]
        first = doc["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(blob, kind, a["count"] * wide, first).reshape(-1, wide)
    return take


OURS = np.array([[-1., 0, 0], [0, 0, 1], [0, 1, 0]])  # from a glTF's axes, y up and front at z, to ours


def read_model(id, only="*", leave=(), move=None, **_):
    """A model's wanted pieces as one mesh: points p, triangles t, and for each corner its normal n and uv, for each triangle its material mat."""
    folder = got(id)
    doc = json.loads((folder / f"{id}.gltf").read_text())
    take, out, count = _taker(folder, doc), [[] for _ in range(5)], 0
    for node, spot in zip(doc["nodes"], _spots(doc)):
        name = node.get("name", "")
        if "mesh" in node and _like(name, only) and not _like(name, leave):
            for part in doc["meshes"][node["mesh"]]["primitives"]:
                for box, v in zip(out, _read_part(take, part, *_placed(name, spot, move or {}), count)):
                    box.append(v)
                count += len(out[0][-1])
    return doc, dict(zip(("p", "t", "n", "uv", "mat"), map(np.concatenate, out)))


def _placed(name, spot, move):
    """How a piece is turned and where it stands: as the file has it, or as its line in THINGS says."""
    for like, (x, y, z, *turns) in move.items():
        if _like(name, like):
            return spin(*turns) @ OURS, np.array([x, y, z])
    return OURS @ spot[:3, :3], OURS @ spot[:3, 3]


def _read_part(take, part, way, shift, first):
    look = part["attributes"]
    p, n, t = take(look["POSITION"]).astype(float), take(look["NORMAL"]).astype(float), take(part["indices"]).astype(np.int64).reshape(-1, 3)
    uv = take(look["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in look else np.full((len(p), 2), .5)
    return p @ way.T + shift, t + first, unit(n @ np.linalg.inv(way))[t], uv[t], np.full(len(t), part["material"])


# one prop -----------------------------------------------------------------------------------------------------

def set_down(mesh, turn=0., tip=0., size=1., **_):
    """Turned so that its front is at +y, and stood on z = 0 with its middle at the origin."""
    r = spin(turn, tip)
    p = mesh["p"] @ r.T * size
    used = p[np.unique(mesh["t"])]
    low, high = used.min(0), used.max(0)
    return dict(mesh, p=p - ((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]), n=mesh["n"] @ r.T)


def _painted(c, old, new):
    """Everything near one colour turned into another, scratches and all."""
    old, new, grey = (light(np.array(v, np.float32)) for v in (old, new, (1., 1., 1.)))
    way = old / np.linalg.norm(old)
    size = np.linalg.norm(c, axis=-1, keepdims=True)
    off = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6) - grey / 3 ** .5
    near = (off(c) * off(way)).sum(-1, keepdims=True) / (off(way) ** 2).sum()
    much = np.clip((near - .25) / .35, 0, 1)
    lit = size / np.median(size[much > .5]) if (much > .5).any() else size
    return c * (1 - much) + np.clip(new * lit ** .8, 0, 1) * much


def wardrobe(doc, folder, patch=(), glass=None, grille=None, paint=None, **_):
    """For every material: its colour (in linear light), its bumps and its hollows-roughness-metal as pictures, and how solid it is, dot by dot and to the light."""
    out = []
    for m in doc["materials"]:
        pbr, thick = m.get("pbrMetallicRoughness", {}), _for(m["name"], glass, 1.)
        spots = _for(m["name"], patch, ()) if isinstance(patch, dict) else patch
        c, bumps, packed = (_picture(doc, folder, ref, otherwise, spots) for ref, otherwise in (
            (pbr.get("baseColorTexture"), .7), (m.get("normalTexture"), (.5, .5, 1.)), (pbr.get("metallicRoughnessTexture"), (1., .6, 0.))))
        c, solid, wire = light(c), np.ones((4, 4, 1), np.float32), _for(m["name"], grille, None)
        if paint:
            c = _painted(c, *paint)
        if wire:
            c, solid = light(np.array(wire, np.float32)) * np.ones_like(c), np.clip(c[..., :1] * 2 - .3, 0, 1)
        if isinstance(thick, tuple):
            c, thick = light(np.array(thick, np.float32)) * np.ones_like(c), 1.
        out.append((c, bumps, packed, solid, thick))
    return out


def _for(name, table, otherwise):
    """What a table of name patterns says about a name."""
    return next((v for like, v in (table or {}).items() if _like(name, like)), otherwise)


def _picture(doc, folder, ref, otherwise, patch):
    """One of a model's pictures with its patches put on, or a plain one where it has none."""
    from PIL import Image
    if not ref:
        return np.full((4, 4, 3), otherwise, np.float32)
    a = np.asarray(Image.open(folder / doc["images"][doc["textures"][ref["index"]]["source"]]["uri"]).convert("RGB"), np.float32) / 255
    for x0, y0, x1, y1, dx, dy in np.array(patch, int).reshape(-1, 6) * len(a) // 1024:
        a[y0:y1, x0:x1] = a[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
    return a


def made(name):
    """Makes one prop from its line in THINGS: for the full and the light form, its mesh and its pictures."""
    from .thinning import form, welded
    spec = THINGS[name]
    how, cell, looks = spec["how"], spec["cell"], dict(least=spec["how"].get("least", 1), hung=spec["how"].get("hung", False))
    doc, whole = read_model(spec["id"], **how)
    whole, clothes = set_down(welded(whole), **how), wardrobe(doc, got(spec["id"]), **how)
    small = how.get("crumbs", max(.012, float(np.linalg.norm(np.ptp(whole["p"], 0))) * .02))
    full = form(whole, clothes, spec["tris"], cell, small, how.get("fresh", False), how.get("wrap"), **looks)
    few = form(whole, clothes, how.get("light", spec["tris"] // 4), few_cell(spec), small * 3 if "crumbs" not in how else small, True, how.get("few"), **looks)
    print(f"{name}: {full[2]}; light {few[2]}", flush=True)
    return full[:2], few[:2]


def few_cell(spec):
    """How wide the light form's picture is."""
    return max(128, spec["cell"] // (4 if spec["how"].get("far") else 2))


# the atlas ----------------------------------------------------------------------------------------------------

def ready(name):
    """A prop made, or brought out from last time if its line in THINGS is still the same. The light form's keys begin with an l."""
    file, line = SCANS / "models" / "made" / f"{name}.npz", f"{LOOK} {THINGS[name]}"
    if file.exists():
        with np.load(file) as old:
            if str(old["line"]) == line:
                return dict(old)
    data = dict(line=line)
    for form, (mesh, pictures) in zip(("", "l"), made(name)):
        data.update({form + k: v for k, v in zip(("p", "n", "uv", "t"), mesh)})
        data.update({form + k: np.round(np.clip(v, 0, 1) * 255).astype(np.uint8) for k, v in zip(("colour", "bumps", "packed"), pictures)})
    file.parent.mkdir(exist_ok=True)
    np.savez(file, **data)
    return data


def places(cells):
    """Where each square goes in the atlas. The biggest come first, along a Z that folds into itself, so no room is lost between them."""
    bits = lambda v: sum((v >> 2 * b & 1) << b for b in range(8))
    small, out, k = min(cells.values()), {}, 0
    for who in sorted(cells, key=lambda who: -cells[who]):
        out[who] = bits(k) * small, bits(k >> 1) * small
        k += (cells[who] // small) ** 2
    if k * small ** 2 > SIZE ** 2:
        raise ValueError(f"the props need {k * small ** 2 / SIZE ** 2:.2f} atlases; make some cells smaller")
    return out


def _on_floor(p):
    """Thinning lifts some things off the floor by a little and pushes a corner of others through it: both go back to z = 0."""
    up = p[:, 2] - max(p[:, 2].min(), 0)
    return np.column_stack((p[:, :2], np.maximum(up, 0))).astype(p.dtype)


def props():
    """All of them: pictures into the atlas, meshes into build/props with their uv moved to fit."""
    cells = {(name, form): few_cell(spec) if form else spec["cell"] for name, spec in THINGS.items() for form in ("", "l")}
    spots, table = places(cells), {}
    sheets = {"colour": np.full((SIZE, SIZE, 3), 128, np.uint8), "bumps": np.full((SIZE, SIZE, 3), (128, 128, 255), np.uint8), "packed": np.full((SIZE, SIZE, 3), (255, 200, 0), np.uint8)}
    PROPS.mkdir(parents=True, exist_ok=True)
    for name in THINGS:
        d, out = ready(name), {}
        for form in ("", "l"):
            (x, y), wide = spots[name, form], cells[name, form]
            for kind, sheet in sheets.items():
                sheet[y:y + wide, x:x + wide] = d[form + kind]
            hollows = sheets["packed"][y:y + wide, x:x + wide, 0]
            np.maximum(hollows, 80, out=hollows)  # some scans have whole sides at nothing, and those would be black in the shade
            out.update({form + "p": _on_floor(d[form + "p"]), **{form + k: d[form + k] for k in ("n", "t")}})
            out[form + "uv"] = (d[form + "uv"] * wide + (x, SIZE - y - wide)).astype(np.float32) / SIZE
        np.savez(PROPS / f"{name}.npz", **out)
        table[name] = (*np.ptp(out["p"].astype(float), 0).round(2).tolist(), len(out["t"]))
    for key, kind in zip("cno", list(sheets)):
        save("props", **{key: sheets.pop(kind) / np.float32(255)})
    compare(table)


def compare(table):
    """Says so when the sizes written down in parts/props.py are no longer right, and what they should be."""
    from parts.props import PROPS as told
    wrong = {name: size for name, size in table.items() if told.get(name) != size}
    if wrong or set(told) - set(table):
        print("parts/props.py should say:", *(f'    "{name}": ({", ".join(f"{v:g}" for v in size)}),' for name, size in wrong.items()), sep="\n")
        print("    and no longer:", ", ".join(sorted(set(told) - set(table))) or "nothing")


SETS = {"props": props}

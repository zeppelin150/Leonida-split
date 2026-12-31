"""Writes the island in the layout the game reads, and lists the models that still have to be made.

    python3 tools/terrain/handoff.py OUT_DIR KEY HANDOFF_DIR

Run after populate.py. The map files use the text form of GTA V's ymap, the closest public match
to GTA VI's own (docs/gta6/map-formats.md): one file per 512 m square, each object with its model
name, world position, rotation and level of detail. Nothing here can go into GTA VI yet; it is
there so that nothing has to be placed twice.
"""
import collections
import csv
import json
import math
import pathlib
import shutil
import sys
from xml.sax.saxutils import escape

import numpy as np

import game_models
import keys_catalog

CELL = 512.0
README = """{island}, in the game's own layout
{line}

map/                    one file for each 512 m square: {objects:,} objects, {parts:,} doors, lamps and other pieces
                        that go with them, and {cars:,} parked cars, with model name, world position,
                        rotation and detail level
models_to_make.csv      the {ours} models that don't exist in the game{landmarks},
                        with sizes in metres, how many times each is used and one place to see it
game_models_used.csv    the {theirs} models we only point at, because the game already has them, with
                        their true sizes, where the original stands and how its angle is known
boats.json              every boat on a timetable: its model, the hours it sets off, its route and its speed
{extra}grass_map.png           a metre to a pixel: red is how thick the grass is, green is how tall

The map files are the text form of GTA V's ymap, the nearest public match to GTA VI's format. They
haven't been opened in the game or in a map editor. Rotations are stored inverted, as the game stores
them. Positions are Leonida's own coordinates, in metres; the island's centre is at {centre}.

{facing}Ground, seabed, roads and water are not objects, so they are not here; they are in the Blender file,
cut into tiles.
"""
MEASURED = """The game's own buildings are turned and set down by the real map: which way each one faces, where its
origin sits and how high it stands over the ground are worked out from where Rockstar put it. For {unsure}
of them the angle is only a guess, marked "its own turn" in game_models_used.csv, so look at those first.
"""
UNMEASURED = """What will need correcting once the real models can be opened: which way each one faces, where its
origin sits, and its true size.
"""
HUNG = {"buoys", "outboards"}          # props made to hang on something, with their own spot at the top or the middle
AFLOAT = {"dock", "finger", "jetty", "coastguard_jetty", "launch_house", "boat"}          # these stand on the sea floor, so their height counts from the water
HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n<CMapData>\n <name>{name}</name>\n <parent />\n <flags value="0" />\n <contentFlags value="{content}" />\n'
ENTITY = (' <Item type="CEntityDef">\n  <archetypeName>{model}</archetypeName>\n  <flags value="1572864" />\n  <guid value="{guid}" />\n  <position x="{x:.3f}" y="{y:.3f}" z="{z:.3f}" />\n'
          '  <rotation x="0" y="0" z="{qz:.6f}" w="{qw:.6f}" />\n  <scaleXY value="{scale}" />\n  <scaleZ value="{scale}" />\n  <parentIndex value="-1" />\n  <lodDist value="{lod}" />\n  <childLodDist value="0" />\n'
          '  <lodLevel>LODTYPES_DEPTH_ORPHANHD</lodLevel>\n  <numChildren value="0" />\n  <priorityLevel>PRI_REQUIRED</priorityLevel>\n  <extensions />\n  <ambientOcclusionMultiplier value="255" />\n'
          '  <artificialAmbientOcclusion value="255" />\n  <tintValue value="0" />\n </Item>\n')
CAR = (' <Item type="CCarGen">\n  <position x="{x:.3f}" y="{y:.3f}" z="{z:.3f}" />\n  <orientX value="{ox:.4f}" />\n  <orientY value="{oy:.4f}" />\n  <perpendicularLength value="2.6" />\n  <carModel>{model}</carModel>\n'
       '  <flags value="3680" />\n  <bodyColorRemap1 value="-1" />\n  <bodyColorRemap2 value="-1" />\n  <bodyColorRemap3 value="-1" />\n  <bodyColorRemap4 value="-1" />\n  <popGroup />\n  <livery value="-1" />\n </Item>\n')


def joaat(name):
    """The hash the engine knows a model by."""
    h = 0
    for c in name.lower().encode():
        h = (h + c) & 0xFFFFFFFF
        h = (h + (h << 10)) & 0xFFFFFFFF
        h ^= h >> 6
    h = (h + (h << 3)) & 0xFFFFFFFF
    h ^= h >> 11
    return (h + (h << 15)) & 0xFFFFFFFF


def stored_rotation(heading):
    """Z and W of the quaternion for a heading clockwise from north, stored as its inverse like the game does."""
    half = math.radians(heading) / 2
    return math.sin(half), math.cos(half)


def by_the_map(item):
    """Whether an object is one of the game's own at its true size, so that the real map says how it stands."""
    return tuple(item["size"]) == game_models.size_as(item["type"], item["model"])


def standing(item):
    """An object as the game would have it: from its own origin, turned from how it was made, with the pieces that go with it."""
    x, y, z = item["pos"]
    if not by_the_map(item):
        yield item["model"], item["type"], x, y, z, item["heading"], 1.0
        return
    whole, *parts = game_models.stand(item["type"], item["model"], x, y, 0.0 if item["type"] in AFLOAT else z, item["heading"])
    yield whole[0], item["type"], *whole[1:], 1.0
    for part in parts:
        yield part[0], "part", *part[1:], 1.0


def everything(placed):
    """Every object with its pieces, every plant and prop as (model, kind, x, y, z, heading, scale), in island metres."""
    for item in placed["objects"]:
        yield from standing(item)
    for kind, model, x, y, z, heading in placed["points"]:
        yield model, kind, x, y, z, heading, 1.0
    for kind, model, x, y, z, heading in placed["props"]:
        yield model, kind, x, y, z - (game_models.PROPS[model][3] if kind in HUNG else 0), heading, 1.0


def by_square(rows, centre):
    """Moves rows to world coordinates and sorts them into squares."""
    out = collections.defaultdict(list)
    for model, kind, x, y, z, heading, scale in rows:
        east, north = x + centre[0], y + centre[1]
        out[math.floor(east / CELL), math.floor(north / CELL)].append((model, east, north, z, heading, scale))
    return out


def extents(rows, margin):
    pts = np.array([r[1:4] for r in rows])
    for tag, corner in (("Min", pts.min(0) - margin), ("Max", pts.max(0) + margin)):
        yield tag, 'x="%.2f" y="%.2f" z="%.2f"' % tuple(corner)


def entity(square, n, row, unique):
    model, x, y, z, heading, scale = row
    qz, qw = stored_rotation(heading)
    return ENTITY.format(model=escape(model), guid=joaat(f"{square}{n}{model}"), x=x, y=y, z=z, qz=qz, qw=qw, scale=scale, lod=500 if unique else -1)


def car(row):
    model, x, y, z, heading, _ = row
    a = math.radians(heading)
    return CAR.format(model=escape(model), x=x, y=y, z=z, ox=math.sin(a) * 5, oy=math.cos(a) * 5)


def ours(model):
    return model.startswith(("cayo_", "sol_"))


def map_file(prefix, square, things, cars):
    """The text of one square's map file."""
    name = "%s_%d_%d" % (prefix, *square)
    both = things + cars
    parts = [HEAD.format(name=name, content=1 if things else 0)]
    for label, margin in (("streaming", 500), ("entities", 60)):
        parts += [f" <{label}Extents{tag} {corner} />\n" for tag, corner in extents(both, margin)]
    parts += [" <entities>\n", *[entity(name, n, row, ours(row[0])) for n, row in enumerate(things)], " </entities>\n"]
    parts += [" <containerLods />\n <boxOccluders />\n <occludeModels />\n <physicsDictionaries />\n <instancedData>\n  <ImapLink />\n  <PropInstanceList />\n  <GrassInstanceList />\n </instancedData>\n <timeCycleModifiers />\n"]
    parts += [" <carGenerators>\n", *[car(row) for row in cars], " </carGenerators>\n</CMapData>\n"]
    return name, "".join(parts)


def boat_type(title):
    """The size and model name of a boat from its title, which is event/kind/look."""
    kind, look = title.split("/")[1:]
    size, _, models = keys_catalog.TYPES[kind]
    return kind, size, models[int(look) % len(models)]


def timetable(placed):
    """The fleet, with routes in world coordinates. Hours run on past 24 for boats that take longer than a day."""
    cx, cy = placed["centre"]
    for boat in placed["life"]["fleet_boats"]:
        kind, _, model = boat_type(boat["title"])
        yield dict(kind=kind, model=model, name=boat["name"], repeats_every_hours=boat["cycle"], stays_in={"fair": "rain", "calm": "storms"}.get(boat["rule"], ""), legs=[dict(leg, pts=[[round(x + cx, 1), round(y + cy, 1)] for x, y in leg["pts"]]) for leg in boat["legs"]])


def moored(placed):
    """The fleet as if each boat lay where it sets off from, so that its models are counted with the rest."""
    for boat in placed["life"]["fleet_boats"]:
        kind, size, model = boat_type(boat["title"])
        yield dict(type=kind, model=model, pos=boat["legs"][0]["pts"][0], size=size)


def original(model):
    """Where the game's own copy of a model stands on the real map, and how its angle is known there."""
    record = game_models.RECORDS.get(model)
    return dict(original_in=record["where"], original_at="%.0f %.0f" % tuple(record["at"][:2]), angle_known_by=record["known_by"]) if record else dict(original_in="", original_at="", angle_known_by="")


def tally(placed):
    """How many of each model there are, how big its stand-in is and one place to see it."""
    out = {}
    for item in [*placed["objects"], *moored(placed)]:
        row = out.setdefault(item["model"], dict(model=item["model"], hash="0x%08X" % joaat(item["model"]), stands_for=item["type"], count=0, wide_m=item["size"][0], deep_m=item["size"][1], high_m=item["size"][2], name=item.get("name", ""), first_at="%.0f %.0f" % tuple(item["pos"][:2]), **original(item["model"])))
        row["count"] += 1
    for group in ("points", "props"):
        for kind, model, x, y, *_ in placed[group]:
            row = out.setdefault(model, dict(model=model, hash="0x%08X" % joaat(model), stands_for=kind, count=0, wide_m="", deep_m="", high_m="", name="", first_at="%.0f %.0f" % (x, y), **original(model)))
            row["count"] += 1
    return sorted(out.values(), key=lambda r: (r["stands_for"] != "unique", -r["count"], r["model"]))


def table(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def for_sale(placed):
    """The places the player can own, moved to world coordinates, in the terms src/leonida uses."""
    cx, cy = placed["centre"]

    def world(p):
        return [round(p[0] + cx, 2), round(p[1] + cy, 2), p[2]]
    places = [dict(id="cayo_" + p["key"], name=p["name"], price=p["price"], income=p["income"], upkeep=p["upkeep"], pos=world(p["sign"]), heading=p["heading"], workbench=world(p["workbench"]), doors=[world(d["at"]) for d in p["doors"]]) for p in placed["owned"]["places"]]
    return dict(places=places, lifts=[dict(needs="cayo_" + l["needs"], top=world(l["top"]), bottom=world(l["bottom"])) for l in placed["owned"]["links"]])


def describe(placed, report):
    """The text of README.txt."""
    island, sale = placed["island"].split(",")[0], placed["owned"]["places"]
    landmarks = f", {report['landmarks']} of them real Key West landmarks" if report["landmarks"] else ""
    extra = ("places_for_sale.json    the warehouse and the two homes: price, doors, workbench, and the lift to the grow room\n"
             "flights.json            the planes between the two islands: their stands, and each line from stand to stand with\n"
             "                        the height and the second they get there. The last one is the jet you can ride in\n") if sale else ""
    facing = MEASURED.format(unsure=report["angle_unsure"]) if report["parts"] else UNMEASURED
    return README.format(island=island, line="=" * (len(island) + 26), objects=report["objects"], parts=report["parts"], facing=facing, cars=report["parked_cars"], ours=report["models_to_make"], landmarks=landmarks, extra=extra, theirs=report["game_models"], centre="x %d, y %d" % tuple(placed["centre"]))


def write_map(folder, prefix, placed):
    """One file for each square with anything in it. Returns how many of what."""
    folder.mkdir(parents=True)
    things = by_square(everything(placed), placed["centre"])
    cars = by_square(((c["model"], c["type"], *c["pos"], c["heading"], 1.0) for c in placed["vehicles"]), placed["centre"])
    for square in sorted({*things, *cars}):
        name, text = map_file(prefix, square, things.get(square, []), cars.get(square, []))
        (folder / f"{name}.ymap.xml").write_text(text, encoding="utf-8")
    parts = sum(kind == "part" for _, kind, *_ in everything(placed))
    return dict(squares=len({*things, *cars}), objects=sum(map(len, things.values())) - parts, parts=parts, parked_cars=sum(map(len, cars.values())))


def unsure(placed):
    """How many of the game's models we place without knowing for certain which way they stand."""
    return len({i["model"] for i in placed["objects"] if by_the_map(i) and game_models.RECORDS[i["model"]]["known_by"] == "its own turn"})


def run(out, key, target):
    placed = json.loads((out / f"{key}_placements.json").read_text())
    shutil.rmtree(target, ignore_errors=True)
    report = write_map(target / "map", key.split("_")[0].replace("islas", "sol"), placed)
    rows = tally(placed)
    new, theirs = [r for r in rows if ours(r["model"])], [r for r in rows if not ours(r["model"])]
    table(target / "models_to_make.csv", new)
    table(target / "game_models_used.csv", theirs)
    (target / "boats.json").write_text(json.dumps(list(timetable(placed)), separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    if placed["owned"]["places"]:
        (target / "places_for_sale.json").write_text(json.dumps(for_sale(placed), indent=1, ensure_ascii=False), encoding="utf-8")
        shutil.copy(out / "flights_between.json", target / "flights.json")
    report.update(angle_unsure=unsure(placed), models_to_make=len(new), landmarks=sum(r["stands_for"] == "unique" for r in new), game_models=len(theirs))
    (target / "README.txt").write_text(describe(placed, report), encoding="utf-8")
    shutil.copy(out / f"{key}_grass.png", target / "grass_map.png")
    print(report)
    return report


if __name__ == "__main__":
    run(pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]))

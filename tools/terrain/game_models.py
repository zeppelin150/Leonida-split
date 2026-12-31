#!/usr/bin/env python3
"""The game's own buildings as they really are: how big, which way they face, where their origin sits.

The numbers are in game_models.json and game_props.json, written by tools/leonida/measure.py from the real map.

    python3 tools/terrain/game_models.py ENGINE_DIR

writes originals.json, so that the walkthrough can say how big the building behind a stand-in really is
and take the viewer to it in Leonida: model name -> east, north, ground, bearing of its front, frontage,
depth, height, place.
"""
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
RECORDS = json.loads((HERE / "game_models.json").read_text())
PROPS = json.loads((HERE / "game_props.json").read_text())          # plants and small things: across, deep, top, foot
# These always stand with their narrow end to the front, whichever way the street runs past them on the real map
END_ON = {"trailer", "park_trailer", "wrecked_trailer", "dock", "finger", "jetty", "coastguard_jetty", "boat", "floating", "fuel_tank", "launch_house", "course_bars", "wreck_trawler", "wreck_galleon", "wreck_boat"}
BROADSIDE = {"concourse", "gabion", "boat_rack"}          # and these with their long side


def swapped(kind, record):
    """Whether a type wants this model turned a quarter from how it was measured."""
    wide, deep, _ = record["size"]
    return kind in END_ON and wide > deep or kind in BROADSIDE and wide < deep


def size_as(kind, model):
    """Frontage, depth and height of a model where it's used as this type, or None if it isn't on the real map."""
    record = RECORDS.get(model)
    if record is None:
        return None
    wide, deep, high = record["size"]
    return (deep, wide, high) if swapped(kind, record) else (wide, deep, high)


def walls_as(kind, model):
    """Where the real walls stand inside that size: left, back, right and front from the middle, or None if nobody has drawn them."""
    record = RECORDS.get(model, {})
    return None if not record or swapped(kind, record) else record.get("walls")


def sizes(types):
    """{model: size} for every model of these types that has been measured."""
    return {model: size_as(kind, model) for kind, (_, _, models) in types.items() for model in models if model in RECORDS}


def turned(x, y, clockwise):
    """A step on the ground turned this many degrees clockwise."""
    cos, sin = math.cos(math.radians(clockwise)), math.sin(math.radians(clockwise))
    return x * cos + y * sin, y * cos - x * sin


def stand(kind, model, x, y, z, heading):
    """Where the game would put a building so that its middle is at x, y, its foot at z and its front faces the heading.

    Yields (model, x, y, z, heading of the object itself) for the building and then for each piece that goes with it.
    """
    record = RECORDS[model]
    by = heading - record["front"] - (90 if swapped(kind, record) else 0)
    dx, dy = turned(*record["middle"], by)
    x, y, z = x - dx, y - dy, z + record["up"]
    yield model, x, y, z, (by - record["turn"]) % 360
    for name, east, north, up, turn in record["parts"]:
        dx, dy = turned(east, north, by)
        yield name, x + dx, y + dy, z + up, (by - turn) % 360


def originals():
    """What the walkthrough needs to know about each building. Props are left out: most stand in hundreds of places."""
    return {model: [*r["at"], r["front"], *r["size"], r["where"]] for model, r in RECORDS.items() if not model.startswith(("prop_", "prefab_"))}


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]) / "originals.json"
    out.write_text(json.dumps(originals(), separators=(",", ":")))
    print(out.name, len(originals()), "buildings")

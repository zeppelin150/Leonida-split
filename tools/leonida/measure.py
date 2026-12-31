#!/usr/bin/env python3
"""True sizes of the game's buildings that we use, and what goes with each.

    python3 tools/leonida/measure.py CACHE_FOLDER leonida.geojson.gz

Takes the names in tools/terrain/keys_catalog.py, finds each on the real map and writes
tools/terrain/game_models.json: only the numbers for the models we use, {model: record}, where a record has
    size      frontage, depth and height over the ground, in metres
    front     compass bearing of the side that faces the street there
    turn      degrees to the left that the object itself is turned there (0 for most buildings)
    middle    how far the building's middle is from the object's own spot, east and north
    up        how far the object's own spot is above the ground
    known_by  how its angle is known: from its fixtures, its drawn outline, or only its own turn
    at        where its middle is on the real map: east, north and the height of the ground there
    where     the nearest town, key or district there
    walls     where the drawn outline stands inside that size, seen from above with the front at the top: left,
              back, right and front edge from the middle. The rest is porches, decks, steps and eaves. Left out
              where there is no outline
    parts     doors, lamps, windows and other pieces that go with it, each as name, east, north, up, turn
game_models.py reads it. It also writes game_props.json: {plant or prop: [across, deep, top, foot]}, the
sizes of the small things we use, placed on the real map or not.

A building of the game's is made in place, already turned the way it stands on its street. Its box is
therefore too big, and to stand elsewhere it has to be turned back first. Doors, wall lamps and the
rooms behind its windows are fixed to it and have a turn of their own, which gives the building's.
"""
import collections
import json
import pathlib
import re
import sys

import numpy as np
import shapely
import shapely.affinity
from scipy.spatial import cKDTree

import chart
import ground
import kinds
import land
import pieces
from lists import Lists

FIXED = re.compile(r"^prefab_am_fakeint|^prop_am_(door_|walllight|window|vent_wall|aircon|roof_vent|electricbox|gutter|satellite|cctv_camera|light_flush)")
WITH_IT = re.compile(r"^(prop_am_(door|walllight|window|vent|aircon|roof|electricbox|gutter|satellite|cctv|ceilinglight|light|antenna|solarpanel|utilitypipe|mailbox_res|awning|doorbell|shutter)|prefab_am_(fakeint|awning|shutter|gutter|window|door|porch))")
LOOSE = re.compile(r"cable|water|vfx|proxy|_slod|_lod|occl|decal_ground|terrain|road|debug")
PROP = re.compile(r"(prop|prefab)_am_")
OURS = pathlib.Path(__file__).resolve().parents[1] / "terrain" / "game_models.json"
PLACES = ("city", "town", "suburb", "neighbourhood", "island")
STREETS = ("motorway", "trunk", "primary", "secondary", "tertiary", "residential", "unclassified", "service")


def fold(angle, by):
    """An angle brought into the range from minus half of `by` to half of it."""
    return (angle + by / 2) % by - by / 2


def common_turn(angles):
    """The turn, in degrees within a quarter circle, that most fixtures share, and how many do. None if they don't agree."""
    if len(angles) < 2:
        return None
    angles = np.asarray(angles) % 90
    apart = np.abs(fold(angles[:, None] - angles[None], 90.0))
    votes = (apart < 1.5).sum(1)
    best = int(votes.argmax())
    if votes[best] < max(2, 0.45 * len(angles)):
        return None
    near = angles[best] + fold(angles - angles[best], 90.0)[apart[best] < 1.5].mean()
    return float(fold(near, 90.0)), int(votes[best])


class Yard:
    """Finds a building on the real map and measures it there."""

    def __init__(self, lists, drawn, heights):
        self.lists, self.heights = lists, heights
        self.where = {word: n for n, word in enumerate(lists.words)}
        self.outlines = np.array([shapely.make_valid(shapely.Polygon(r[0])) for r in drawn.footprints() if len(r[0]) > 3], object)
        self.outline_tree = shapely.STRtree(self.outlines)
        self.streets = np.concatenate([line for kind, _, line in drawn.streets() if kind in STREETS])
        self.street_tree = cKDTree(self.streets)
        self.at_tree = cKDTree(lists.at[:, :2])
        self.fixed = self.names_that(FIXED.match)
        self.with_it = self.names_that(WITH_IT.match)
        self.area = self.names_that(kinds.AREA.match) & ~self.names_that(LOOSE.search)

    def names_that(self, wanted):
        """Which of the words in the lists `wanted` says yes to."""
        return np.array([bool(wanted(word)) for word in self.lists.words])

    def rows(self, model):
        return np.flatnonzero(self.lists.name == self.where[model]) if model in self.where else np.zeros(0, int)

    def near(self, box, spare):
        """Rows of everything that stands in a box on the ground."""
        west, south, east, north = box
        middle = (west + east) / 2, (south + north) / 2
        rows = np.array(self.at_tree.query_ball_point(middle, np.hypot(east - west, north - south) / 2 + spare), int)
        at = self.lists.at[rows]
        return rows[(at[:, 0] > west - spare) & (at[:, 0] < east + spare) & (at[:, 1] > south - spare) & (at[:, 1] < north + spare)]

    def outline(self, box):
        """The drawn outline that this box holds most of, or None."""
        found = self.outline_tree.query(box, predicate="intersects")
        if not len(found):
            return None
        shared = shapely.area(shapely.intersection(self.outlines[found], box))
        good = shared > 0.6 * shapely.area(self.outlines[found])
        if not good.any():
            return None
        best = found[good][shared[good].argmax()]
        return self.outlines[best] if shared[good].max() > 0.2 * box.area else None

    def turn_of(self, row, box, outline):
        """(degrees to the left that the building stands at, how that is known)"""
        own = np.degrees(pieces.heading(self.lists, np.array([row])))[0]
        near = self.near(box.bounds, 0.4)
        low, high = self.lists.at[row, 2] + self.lists.box[row, [2, 5]]
        near = near[self.fixed[self.lists.name[near]] & (self.lists.at[near, 2] > low - 0.5) & (self.lists.at[near, 2] < high + 1.5)]
        if outline is not None:
            near = near[shapely.contains_xy(outline.buffer(1.2), self.lists.at[near, 0], self.lists.at[near, 1])]
        shared = common_turn(np.degrees(pieces.heading(self.lists, near)))
        if shared:
            return shared[0], "fixtures"
        if outline is not None:
            corner = shapely.get_coordinates(shapely.minimum_rotated_rectangle(outline))
            side = corner[1] - corner[0]
            return float(fold(np.degrees(np.arctan2(side[1], side[0])), 90.0)), "outline"
        return float(fold(own, 90.0)), "its own turn"

    @staticmethod
    def by_box(wide, deep, cos, sin):
        """The sides of a rectangle that fills this box when turned. Nonsense close to an eighth of a circle, where many do."""
        spread = cos * cos - sin * sin
        return ((wide * cos - deep * sin) / spread, (deep * cos - wide * sin) / spread) if abs(spread) > 1e-3 else (-1.0, -1.0)

    def sides(self, wide, deep, turn, outline):
        """The two sides of the building inside its box, along the turn and across it."""
        rad = abs(np.radians(fold(turn, 90.0)))
        cos, sin = np.cos(rad), np.sin(rad)
        across, along = self.by_box(wide, deep, cos, sin)
        if outline is None:
            return (across, along) if min(across, along) > 0.35 * max(across, along) else (wide * 0.72, deep * 0.72)
        straight = shapely.affinity.rotate(outline, -turn, origin=(0, 0)).bounds
        drawn = straight[2] - straight[0], straight[3] - straight[1]
        alike = min(across, along) > 1.0 and max(abs(np.log(across / drawn[0])), abs(np.log(along / drawn[1]))) < 0.25
        if alike and cos - sin > 0.3:
            return across, along
        spare = (wide - drawn[0] * cos - drawn[1] * sin + deep - drawn[0] * sin - drawn[1] * cos) / (2 * (cos + sin))
        return drawn[0] + max(spare, 0.0), drawn[1] + max(spare, 0.0)

    @staticmethod
    def inside(across, along, turn, wide, deep):
        """Whether a building with these sides, turned like that, stays inside its box."""
        rad = abs(np.radians(fold(turn, 90.0)))
        cos, sin = np.cos(rad), np.sin(rad)
        return across * cos + along * sin < wide * 1.2 + 0.5 and across * sin + along * cos < deep * 1.2 + 0.5

    def front(self, middle, turn):
        """Compass bearing of the side that faces the nearest street, and which pair of sides that is."""
        _, near = self.street_tree.query(middle)
        way = self.streets[near] - middle
        bearing = np.degrees(np.arctan2(way[0], way[1])) % 360
        choices = [(-turn + 90 * n) % 360 for n in range(4)]
        best = int(np.argmin([abs(fold(bearing - c, 360.0)) for c in choices]))
        return choices[best], best % 2

    def stance(self, row, box, outline):
        """(side across, side along, degrees it stands at, how that is known), the sides being those of the building itself."""
        own = np.degrees(pieces.heading(self.lists, np.array([row])))[0]
        turn, how = self.turn_of(row, box, outline)
        wide, deep = (float(v) for v in self.lists.size[row, :2])
        across, along = wide, deep
        if abs(fold(turn - own, 90.0)) >= 0.7:
            across, along = self.sides(wide, deep, turn - own, outline)
        if not self.inside(across, along, turn - own, wide, deep):          # it bends, or it's several buildings: keep the box it came in
            across, along, turn, how = wide, deep, float(own), "its own turn"
        if abs(fold(turn - own, 180.0)) > 45:
            across, along = along, across
        return across, along, turn, how

    def measure(self, model):
        """Everything about how a model stands on the real map, or None if it isn't on it."""
        rows = self.rows(model)
        if not len(rows):
            return None
        row, lists = int(rows[0]), self.lists
        box = pieces.outlines(lists, np.array([row]))[0]
        outline = self.outline(box)
        across, along, turn, how = self.stance(row, box, outline)
        middle = pieces.middles(lists, np.array([row]))[0]
        front, pair = self.front(middle[:2], turn)
        floor = max(float(ground.height_at(self.heights, middle[None, :2])[0]), 0.0)
        high = lists.at[row, 2] + lists.box[row, 5] - floor
        sides = (along, across) if pair else (across, along)
        return dict(row=row, size=[round(float(v), 1) for v in (*sides, high if high > 1.0 else lists.size[row, 2])], front=round(float(front), 1), how=how, copies=len(rows), middle=[round(float(v), 2) for v in middle[:2] - lists.at[row, :2]],
                    sunk=round(float(lists.at[row, 2] - floor), 2), box=[round(float(v), 1) for v in lists.size[row]], shape=box, outline=outline)

    def own_box(self, model):
        """A prop as it is made: it has a turn of its own everywhere, so its box is already the right size."""
        rows = self.rows(model)
        if not len(rows):
            return None
        row = int(rows[0])
        box = self.lists.box[row]
        turn = float(np.degrees(pieces.heading(self.lists, np.array([row])))[0])
        return dict(row=row, size=[round(float(v), 1) for v in self.lists.size[row]], front=round(-turn % 360, 1), how="its own box", middle=[round(float(v), 2) for v in self.turned((box[0] + box[3]) / 2, (box[1] + box[4]) / 2, turn)], sunk=round(-float(box[2]), 2))

    @staticmethod
    def turned(x, y, left):
        """A step turned this many degrees to the left."""
        cos, sin = np.cos(np.radians(left)), np.sin(np.radians(left))
        return x * cos - y * sin, x * sin + y * cos

    def belongs(self, n, row, model):
        """Whether a map piece was made to go with this building: it starts from the same spot and shares its name or fits its size."""
        lists, word = self.lists, self.lists.words[self.lists.name[n]]
        if not self.area[lists.name[n]] or word == model or np.hypot(*(lists.at[n, :2] - lists.at[row, :2])) > 0.6:
            return False
        stem = re.sub(r"(_hd|_shell|_structure|_\d+[a-z]?)$", "", model)
        return word.startswith(stem) or lists.size[n, :2].max() < lists.size[row, :2].max() * 1.15

    def parts(self, model, found):
        """What else has to come along: pieces made for it, doors, lamps, windows and the rooms behind them, as (name, east, north, up, degrees left)."""
        lists, row, outline = self.lists, found["row"], found["outline"]
        shape = found["shape"] if outline is None else outline.buffer(1.0)
        low, high = lists.at[row, 2] + lists.box[row, [2, 5]]
        near = self.near(found["shape"].bounds, 0.6)
        level = (lists.at[near, 2] > low - 0.5) & (lists.at[near, 2] < high + 2.0)
        fitted = self.with_it[lists.name[near]] & level & shapely.contains_xy(shape, lists.at[near, 0], lists.at[near, 1])
        out = {}
        for n in near[fitted | np.array([self.belongs(n, row, model) for n in near], bool)].tolist():
            gap = lists.at[n] - lists.at[row]
            out[(lists.words[lists.name[n]], *np.round(gap, 1).tolist())] = [lists.words[lists.name[n]], *np.round(gap, 2).tolist(), round(float(np.degrees(pieces.heading(lists, np.array([n]))[0])), 1)]
        return list(out.values())


def wanted():
    """The game's own models in our catalogue."""
    sys.path.insert(0, str(OURS.parent))
    import keys_catalog
    names = {name for _, _, models in keys_catalog.TYPES.values() for name in models}
    return sorted(name for name in names if not re.match(r"cayo_|sol_|veg_", name))


def small_things(lists):
    """{name: [across, deep, top over its own spot, foot]} of the plants and props in our catalogue."""
    import keys_catalog
    import keys_clutter
    named = [*keys_catalog.POINTS.values(), *[models for _, models in keys_clutter.PROPS.values()]]
    table, out = lists.models, {}
    for name in sorted({name for models in named for name in models if not name.startswith("cayo_")}):
        found = np.flatnonzero(table["name"] == lists.words.index(name)) if name in lists.words else ()
        if len(found):
            box = table["box"][found[0]]
            out[name] = [round(float(v), 2) for v in (box[3] - box[0], box[4] - box[1], box[5], box[2])]
    return out


def walls(yard, found):
    """The bounds of the drawn outlines inside a building's size, in its own frame, or None."""
    box, (wide, deep, _) = found["shape"], found["size"]
    near = yard.outlines[yard.outline_tree.query(box, predicate="intersects")]
    mostly = [o for o in near if o.intersection(box).area > 0.6 * o.area]
    if not mostly:
        return None
    middle = np.array(box.centroid.coords[0])
    turned = shapely.affinity.rotate(shapely.union_all(mostly), found["front"], origin=tuple(middle))
    left, back, right, front = turned.bounds
    out = [max(left - middle[0], -wide / 2), max(back - middle[1], -deep / 2), min(right - middle[0], wide / 2), min(front - middle[1], deep / 2)]
    return [round(float(v), 1) for v in out] if min(out[2] - out[0], out[3] - out[1]) > 3.0 else None


def whereabouts(places, spot):
    """The nearest place with a name. A town or city reaches further than a district."""
    reach, name = min((np.hypot(east - spot[0], north - spot[1]) * (0.6 if kind in ("town", "city") else 1.0), name) for kind, name, east, north in places)
    return name if reach < 2600 else "Leonida"


def record(yard, places, model, found):
    """What gets written down about one model."""
    turn = float(np.degrees(pieces.heading(yard.lists, np.array([found["row"]])))[0])
    parts, body = ([], None) if PROP.match(model) else (yard.parts(model, found), walls(yard, found))
    spot = yard.lists.at[found["row"]]
    at = [round(float(v), 1) for v in (spot[0] + found["middle"][0], spot[1] + found["middle"][1], spot[2] - found["sunk"])]
    return dict(size=found["size"], front=found["front"], turn=round(turn, 1), middle=found["middle"], up=found["sunk"], known_by=found["how"], at=at, where=whereabouts(places, at), **(dict(walls=body) if body else {}), parts=parts)


def write(path, rows):
    """One row to a line, so that a change shows up as one line."""
    path.write_text("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in rows.items()) + "\n}\n")


def main(cache, drawn):
    lists, drawn = Lists(cache), chart.Chart(drawn)
    heights, real = ground.heights(lists)
    heights = land.shelve(heights, land.cover(drawn, heights), real)
    yard, out, missing = Yard(lists, drawn, heights), {}, []
    places = [place for place in drawn.places() if place[0] in PLACES]
    for model in wanted():
        found = yard.own_box(model) if PROP.match(model) else yard.measure(model)
        if found is None:
            missing.append(model)
        else:
            out[model] = record(yard, places, model, found)
    write(OURS, out)
    write(OURS.with_name("game_props.json"), small_things(lists))
    print(len(out), "models measured,", sum(len(m["parts"]) for m in out.values()), "parts,", collections.Counter(m["known_by"] for m in out.values()))
    print("not on the real map:", " ".join(missing))


if __name__ == "__main__":
    main(*sys.argv[1:])

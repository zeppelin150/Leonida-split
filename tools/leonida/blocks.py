#!/usr/bin/env python3
"""Turns the chosen pieces of the real map into blocks that can stand: solid buildings, decks, roofs on legs, tanks and masts."""
import numpy as np
import shapely
import shapely.affinity
from scipy import ndimage
from shapely import STRtree

import ground
import kinds
import measure
import pieces


def stood_on(lists, heights):
    """Things that only stand outdoors, on the ground."""
    found = np.where(lists.mask(kinds.OUTSIDE.match) & (lists.size[:, :2].max(1) < 20))[0]
    return found[np.abs(lists.at[found, 2] - ground.height_at(heights, lists.at[found, :2])) < 1.2]


def open_air(shapes, streets, outdoors):
    """Which boxes are open inside: streets run through them (first answer) or outdoor things stand all over them (second)."""
    inner = shapely.buffer(shapes, -1.5)
    lines = np.array([shapely.LineString(line) for kind, bridge, line in streets if not bridge and kind not in ("pedestrian", "path")], object)
    box, line = STRtree(lines).query(inner, predicate="intersects")
    long = np.bincount(box, shapely.length(shapely.intersection(inner[box], lines[line])), len(shapes))
    box, _ = STRtree(shapely.points(outdoors)).query(inner, predicate="contains")
    count = np.bincount(box, minlength=len(shapes))
    return long > 6.0, (count >= 5) & (count > shapely.area(shapes) / 150.0)


def top_of(lists, drawn, heights):
    """How high the things inside each outline reach, for buildings that the lists don't have as one piece."""
    small = np.where(lists.mask(kinds.FITTINGS.search) & (lists.size.max(1) < 8.0))[0]
    shape, thing = STRtree(shapely.points(lists.at[small, :2])).query(drawn, predicate="contains")
    middle = np.array([[p.x, p.y] for p in shapely.point_on_surface(drawn)])
    floor = ground.height_at(heights, middle)
    tops = lists.at[small[thing], 2] + lists.box[small[thing], 5] - floor[shape]
    ok = (tops > 1.0) & (tops < 120.0)
    shape, tops = shape[ok], tops[ok]
    order = np.argsort(shape, kind="stable")
    shape, tops = shape[order], tops[order]
    first = np.searchsorted(shape, np.arange(len(drawn) + 1))
    rise = [np.percentile(tops[a:b], 90) if b - a > 2 else 0.0 for a, b in zip(first[:-1], first[1:])]
    return floor, floor + np.maximum(np.array(rise) + 0.3, 3.4)


def open_ones(area, rise, kind, inside, lumped):
    """Boxes without an outline that aren't one solid thing after all: yards, plates of ground, blocks with streets in them."""
    streets_in, things_in = inside
    solid = (kind == kinds.BUILDING) | (kind == kinds.NAMELESS)
    plate = (area > 1200.0) & (rise < 4.5)
    unsure = (kind == kinds.NAMELESS) & ((area > 1500.0) | (rise > 80.0) | (rise < 1.5))
    group = lumped & (area > 250.0)
    return (solid & (streets_in | things_in | plate | unsure | group)) | ((kind == kinds.ROOF) & streets_in) | ((kind == kinds.SHIP) & things_in & (rise < 2.0))


def round_ones(shapes, boxes, kind):
    """Tanks and silos are round when they're as deep as they're wide."""
    for n in np.flatnonzero(kind == kinds.TANK):
        west, south, east, north = boxes[n].bounds
        wide, deep = east - west, north - south
        if max(wide, deep) < 1.25 * min(wide, deep):
            shapes[n] = shapely.Point((west + east) / 2, (south + north) / 2).buffer((wide + deep) / 4, quad_segs=4)
    return shapes


def turned_ones(shapes, boxes, row, unknown, yard):
    """A building without a good outline, but whose doors and lamps say that it stands at an angle, gets its own sides instead of its box."""
    for n in np.flatnonzero(unknown):
        across, along, turn, how = yard.stance(int(row[n]), boxes[n], yard.outline(boxes[n]))
        if how != "its own turn" and across * along < 0.9 * boxes[n].area:
            x, y = boxes[n].centroid.x, boxes[n].centroid.y
            shapes[n] = shapely.affinity.rotate(shapely.box(x - across / 2, y - along / 2, x + across / 2, y + along / 2), turn, origin=(x, y))
    return shapes


def paved(drawn):
    """Outlines of places to walk: squares, boardwalks and piers."""
    return [shape for rings in drawn.squares() if len(rings[0]) > 3 for shape in [shapely.make_valid(shapely.Polygon(rings[0], [r for r in rings[1:] if len(r) > 3]))] if shape.area > 4]


class Decks:
    """Works out a pier from what stands on it, since its box takes in the water between its fingers."""

    def __init__(self, lists):
        small = np.where((lists.size.max(1) < 9.0) & lists.named)[0]
        self.at = lists.at[small]
        self.tree = STRtree(shapely.points(self.at[:, :2]))

    def shape(self, box, high):
        """(outline, level), or None when too little stands on it to tell."""
        near = self.tree.query(box, predicate="contains")
        at = self.at[near]
        at = at[(at[:, 2] > high - 6.0) & (at[:, 2] < high + 0.3) & (at[:, 2] > 0.2)]
        if len(at) < 8:
            return None
        level = np.round(at[:, 2] * 4)
        values, count = np.unique(level, return_counts=True)
        level = values[np.argmax(count)] / 4
        on = at[np.abs(at[:, 2] - level) < 0.4]
        reach = float(np.clip(1.2 * np.sqrt(box.area / len(on)), 4.0, 11.0))
        outline = shapely.union_all(shapely.buffer(shapely.points(on[:, :2]), reach)).buffer(2.0 - reach).intersection(box).simplify(0.6)
        return (outline, float(np.median(on[:, 2]))) if outline.area > 12.0 else None


def lay_decks(table, lists, largest=900.0):
    """Gives each pier its outline and level. A big one that can't be told apart from its box is left out."""
    decks, keep = Decks(lists), np.ones(len(table["shape"]), bool)
    for n in np.flatnonzero(table["kind"] == kinds.DECK):
        found = decks.shape(table["shape"][n], table["high"][n])
        if found is not None:
            outline, level = found
            table["shape"][n] = table["shape"][n] if table["sure"][n] else outline
            table["high"][n] = level
        elif not table["sure"][n] and table["shape"][n].area > largest:
            keep[n] = False
        table["low"][n] = table["high"][n] - 0.7
    return pick(table, keep)


def pick(table, keep):
    return {key: values[keep] for key, values in table.items()}


def held_up(table, reach=3.0):
    """Which blocks stand on the ground, on the water, or on another block that does."""
    low, high = table["low"], table["high"]
    standing = low <= table["surface"] + reach
    upper, under = STRtree(table["shape"]).query(table["shape"], predicate="intersects")
    ok = (upper != under) & (high[under] >= low[upper] - reach) & (low[under] < low[upper])
    upper, under = upper[ok], under[ok]
    for _ in range(12):
        standing[upper[standing[under]]] = True
    return standing


def roofs(table):
    """A roof over a building is part of it. One with nothing under it is a canopy: a thin slab."""
    solid = np.isin(table["kind"], (kinds.BUILDING, kinds.NAMELESS, kinds.DRAWN))
    roof = np.flatnonzero(table["kind"] == kinds.ROOF)
    body = np.flatnonzero(solid)
    first, second = STRtree(table["shape"][body]).query(table["shape"][roof], predicate="intersects")
    share = shapely.area(shapely.intersection(table["shape"][roof][first], table["shape"][body][second])) / shapely.area(table["shape"][roof][first])
    meets = (share > 0.4) & (table["high"][body][second] > table["low"][roof][first] - 1.5)
    table["kind"][roof[np.unique(first[meets])]] = kinds.BUILDING
    alone = np.flatnonzero(table["kind"] == kinds.ROOF)
    table["low"][alone] = np.maximum(table["low"][alone], table["high"][alone] - 0.6)
    return table


def slender(table):
    """Masts and cranes take up far less room than their boxes."""
    for n in np.flatnonzero(table["kind"] == kinds.MAST):
        tall = table["high"][n] - table["low"][n]
        share = 0.16 if tall > 20 and table["shape"][n].area > 80 else 0.45
        table["shape"][n] = shapely.affinity.scale(table["shape"][n], share, share)
    return table


def boards(table):
    """A billboard is a thin panel high up on posts, not the block that its slanting faces take up."""
    for n in np.flatnonzero((table["kind"] == kinds.BOARD) & (table["high"] - table["low"] > 5.0)):
        box = shapely.minimum_rotated_rectangle(table["shape"][n])
        if box.geom_type != "Polygon":
            continue
        corner = shapely.get_coordinates(box)
        long, short = corner[1] - corner[0], corner[2] - corner[1]
        if np.hypot(*long) < np.hypot(*short):
            long, short = short, long
        middle, thin = corner[:4].mean(0), short / max(np.hypot(*short), 1e-6) * min(0.6, np.hypot(*short) / 2)
        table["shape"][n] = shapely.Polygon([middle - long / 2 - thin, middle + long / 2 - thin, middle + long / 2 + thin, middle - long / 2 + thin])
        table["low"][n] = table["high"][n] - 0.42 * min(table["high"][n] - table["low"][n], 22.0)
    return table


def first_table(lists, drawn, heights):
    """Every chosen piece, cut to its outline where there is one, without the ones that are open inside."""
    chosen = pieces.Sorter(lists).chosen()
    row, kind = np.array([c[0] for c in chosen]), np.array([c[2] for c in chosen])
    name = np.array([c[1] for c in chosen], object)
    boxes, middle, tall = pieces.outlines(lists, row), pieces.middles(lists, row)[:, 2], lists.size[row, 2]
    low, high = middle - tall / 2, middle + tall / 2
    footprints = np.array([shapely.make_valid(shapely.Polygon(rings[0])) for rings in drawn.footprints() if len(rings[0]) > 3], object)
    shapes, sure = pieces.cut(boxes, footprints)
    deck = np.flatnonzero((kind == kinds.DECK) & ~sure)
    shapes[deck], sure[deck] = pieces.cut(boxes[deck], paved(drawn), 0.3, 0.05)
    surface = np.maximum(ground.height_at(heights, spots(shapes)), 0.0)
    inside = open_air(boxes, drawn.streets(), lists.at[stood_on(lists, heights), :2])
    lumped = np.array([bool(kinds.GROUPS.search(word)) for word in name])
    gone = ~sure & open_ones(shapely.area(boxes), high - surface, kind, inside, lumped)
    shapes = turned_ones(shapes, boxes, row, ~sure & ~gone & np.isin(kind, (kinds.BUILDING, kinds.NAMELESS)), measure.Yard(lists, drawn, heights))
    table = dict(shape=round_ones(shapes, boxes, kind), low=low, high=high, surface=surface, kind=kind, name=name, row=row, sure=sure)
    west, east, south, north = ground.SET
    at = lists.at[row]
    gone |= (at[:, 0] > west) & (at[:, 0] < east) & (at[:, 1] > south) & (at[:, 1] < north)
    return pick(table, ~gone & (high > surface + 0.4)), footprints


def spots(shapes):
    """A point inside each shape."""
    return shapely.get_coordinates(shapely.point_on_surface(shapes))


def missing(table, lists, footprints, heights):
    """Outlines that no listed building stands on, as blocks."""
    first, second = STRtree(footprints).query(table["shape"], predicate="intersects")
    share = np.zeros(len(footprints))
    np.add.at(share, second, shapely.area(shapely.intersection(table["shape"][first], footprints[second])) / shapely.area(footprints[second]))
    left = footprints[(share < 0.3) & (shapely.area(footprints) > 6.0)]
    floor, top = top_of(lists, left, heights)
    count = len(left)
    return dict(shape=left, low=floor - 1.0, high=top, surface=floor, kind=np.full(count, kinds.DRAWN), name=np.full(count, "", object), row=np.full(count, -1), sure=np.ones(count, bool))


def build(lists, drawn, heights):
    """dict of arrays, one entry a block: shape, low, high, surface under it, kind, name, row in the lists (-1 when they don't have it), whether an
    outline was found, and whether it needs legs."""
    table, footprints = first_table(lists, drawn, heights)
    table = lay_decks(table, lists)
    extra = missing(table, lists, footprints, heights)
    table = roofs({key: np.concatenate([table[key], extra[key]]) for key in table})
    standing = held_up(table)
    table = boards(slender(table))
    gap = table["low"] - table["surface"]
    table["legs"] = ~standing & (gap < 14.0) | (standing & (table["kind"] == kinds.BOARD) & (gap > 1.0) & (gap < 70.0) & (table["name"] != "")) | (np.isin(table["kind"], (kinds.DECK, kinds.ROOF)) & (gap > 0.8) & (gap < 14.0))
    table = pick(table, standing | table["legs"])
    solid = np.isin(table["kind"], (kinds.BUILDING, kinds.NAMELESS, kinds.DRAWN, kinds.SHIP))
    hidden = np.zeros(len(solid), bool)
    hidden[solid] = pieces.nested(table["shape"][solid], table["low"][solid], table["high"][solid])
    return pick(table, ~hidden)

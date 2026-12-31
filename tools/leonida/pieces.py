#!/usr/bin/env python3
"""Every building, pier, ship, tank and mast on the real map as an outline with a bottom and a top.

A model's place, turn, size and name come from the lists. Most buildings were made in place and
have no turn of their own, so the box round one that stands at an angle is too big: where the
fan-drawn map has an outline for it, the box is cut to that outline.
"""
import collections

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely import STRtree

import kinds

SMALLEST, LOWEST, LARGEST = 2.0, 1.8, 330.0          # metres
ALIKE = 0.22          # how far apart the logs of two sizes may be for one to be the other's far copy
NOT_HERE = ("am_trains",)


def middles(lists, found):
    """The middle of each box where it stands, east, north and up."""
    box = lists.box[found]
    offset = (box[:, :3] + box[:, 3:]) / 2
    angle = heading(lists, found)
    cos, sin = np.cos(angle), np.sin(angle)
    return lists.at[found] + np.column_stack([offset[:, 0] * cos - offset[:, 1] * sin, offset[:, 0] * sin + offset[:, 1] * cos, offset[:, 2]])


def heading(lists, found):
    """Radians a thing is turned to the left. The lists give the turn the other way round."""
    turn = lists.turn[found]
    return -2 * np.arctan2(turn[:, 2], turn[:, 3])


def outlines(lists, found):
    """The four corners of each box on the ground."""
    box, angle, at = lists.box[found], heading(lists, found), lists.at[found]
    cos, sin = np.cos(angle)[:, None], np.sin(angle)[:, None]
    x, y = box[:, [0, 3, 3, 0]], box[:, [1, 1, 4, 4]]
    return shapely.polygons(np.stack([x * cos - y * sin + at[:, [0]], x * sin + y * cos + at[:, [1]]], 2))


class Sorter:
    """Decides which of the listed things are worth a block, and what to call them."""

    def __init__(self, lists):
        self.lists = lists
        code = [kinds.kind(word) for word in lists.words]
        self.code = np.array([-1 if value is None else value for value in code])[lists.name]
        size = lists.size
        self.fits = (size[:, :2].min(1) > SMALLEST) & (size[:, 2] > LOWEST) & (size[:, :2].max(1) < LARGEST)
        away = np.array([bool(kinds.TERRAIN.match(file)) or file in NOT_HERE or "water" in file for file in lists.files])[lists.models["source"][lists.row]]
        self.named = np.where(lists.mask(kinds.AREA.match) & lists.named & self.fits & (self.code >= 0))[0]
        self.other = np.where(~lists.named & self.fits & ~away & ~self.squares(size))[0]

    @staticmethod
    def squares(size):
        """Far copies of the terrain: squares of 64 m or a multiple of it."""
        whole = np.abs(size[:, :2] - np.round(size[:, :2] / 64) * 64) < 0.6
        return whole.all(1) & (size[:, :2].min(1) > 60)

    def once(self, found):
        """Drops things listed twice in the same place."""
        where = np.column_stack([np.round(middles(self.lists, found) * 2), np.round(self.lists.size[found])])
        _, first = np.unique(where, axis=0, return_index=True)
        return found[np.sort(first)]

    def twins(self, found):
        """{thing: the named thing of the same size in the same place} for things without a name."""
        big = np.where(self.lists.named & (self.lists.size[:, :2].max(1) > 1.5))[0]
        tree, size = cKDTree(middles(self.lists, big)), np.maximum(self.lists.size, 0.3)
        away, near = tree.query(middles(self.lists, found), k=12, distance_upper_bound=4.0)
        same = {}
        for thing, gaps, others in zip(found, away, near):
            others = big[others[np.isfinite(gaps)]]
            if len(others):
                apart = np.minimum(self.apart(size[thing], size[others]), self.apart(size[thing][[1, 0, 2]], size[others]))
                best = int(np.argmin(apart))
                if apart[best] < ALIKE:
                    same[int(thing)] = int(others[best])
        return same

    @staticmethod
    def apart(size, others):
        return np.abs(np.log(others / size)).max(1)

    def nameless(self, names):
        """Things without a name that are not the far copy of something else, and the names that a companion gives some of them."""
        twins, words = self.twins(self.other), self.lists.words
        given, alone = {}, []
        for thing in self.other.tolist():
            other = twins.get(thing)
            if other is None:
                alone.append(thing)
                continue
            word = words[self.lists.name[other]]
            main = kinds.COMPANION.sub("", word)
            if main != word and main not in names:
                given[thing] = main
        return np.array(alone), given

    def blocks_of_many(self, found, shapes):
        """Which nameless things are the far copy of a whole block: two or more named ones stand inside."""
        tree = STRtree(shapely.points(middles(self.lists, self.named)[:, :2]))
        inside, _ = tree.query(shapes, predicate="contains")
        count = np.bincount(inside, minlength=len(found))
        return count >= 2

    def chosen(self):
        """[(row in the lists, name or "", kind)]"""
        lists = self.lists
        self.named = self.once(self.named)
        names = {lists.words[n] for n in lists.name[self.named]}
        alone, given = self.nameless(names)
        rows = [(int(row), lists.words[lists.name[row]], int(self.code[row])) for row in self.named]
        rows += [(row, name, kinds.BUILDING) for row, name in given.items() if kinds.kind(name) is not None]
        alone = alone[~self.blocks_of_many(alone, outlines(lists, alone))]
        alone = alone[np.argsort(lists.reach[alone], kind="stable")]
        rows += [(int(row), "", kinds.NAMELESS) for row in self.once(alone)]
        return rows


def its_own(boxes, drawn, first, second, shared, least):
    """Which outlines in a box belong to it: they fit it about as well as any other box, or fill a quarter of it. The rest are its
    neighbours', reaching into a box that is too big. Where too little would be left, they all count."""
    size = shapely.area(boxes)
    fit = shared / (size[first] + shapely.area(drawn[second]) - shared)
    best = np.zeros(len(drawn))
    np.maximum.at(best, second, fit)
    own = (fit > 0.5 * best[second]) | (shared > 0.25 * size[first])
    left = np.bincount(first[own], shared[own], len(boxes))
    return own | (left < least * size)[first]


def cut(boxes, drawn, slack=0.35, least=0.25):
    """Cuts each box to its drawn outlines when they cover at least a quarter of it. Also says which were cut."""
    drawn = shapely.buffer(np.array(drawn, object), slack, join_style="mitre")
    first, second = STRtree(drawn).query(boxes, predicate="intersects")
    parts = shapely.intersection(boxes[first], drawn[second])
    own = its_own(boxes, drawn, first, second, shapely.area(parts), least)
    group = collections.defaultdict(list)
    for box, part in zip(first[own], parts[own]):
        group[box].append(part)
    done = np.zeros(len(boxes), bool)
    shapes = boxes.copy()
    for box, some in group.items():
        shape = shapely.simplify(shapely.union_all(some), 0.35)
        if shape.area > least * boxes[box].area:
            shapes[box], done[box] = shape, True
    return shapes, done


def nested(shapes, low, high):
    """Which shapes lie inside a bigger one and so can't be seen."""
    first, second = STRtree(shapes).query(shapes, predicate="intersects")
    ok = (first != second) & (low[second] <= low[first] + 0.6) & (high[second] >= high[first] - 0.4)
    first, second = first[ok], second[ok]
    area = shapely.area(shapes)
    volume = area * (high - low)
    ok = (volume[second] > volume[first]) | ((volume[second] == volume[first]) & (second < first))
    first, second = first[ok], second[ok]
    shared = shapely.area(shapely.intersection(shapes[first], shapes[second]))
    hidden = np.zeros(len(shapes), bool)
    hidden[first[shared > 0.93 * area[first]]] = True
    return hidden

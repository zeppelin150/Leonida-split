#!/usr/bin/env python3
"""Turns blocks, raised streets and water into triangles, in squares of 512 m, with Godot's axes: X east, Y up, Z south."""
import collections

import mapbox_earcut
import numpy as np
import shapely
from scipy.spatial import cKDTree

import chart
import ground
import kinds
import land
import streets

CHUNK = 512          # metres
LEG = 0.35
PARAPET, THICK = 0.85, 1.2          # metres over and under a raised street
PILLARS = 36.0          # metres between them
TALL = 50          # added to the kind of a building tall enough for floors
SOLID = (kinds.BUILDING, kinds.NAMELESS, kinds.DRAWN)
SURFACE, CONCRETE, TRACK = 20, 21, 22          # what a triangle of a raised street is, where a block has one of the kinds in kinds.py


def chunk_of(x, y):
    return int(np.floor((x - ground.WEST) / CHUNK)), int(np.floor((y - ground.SOUTH) / CHUNK))


def middle(chunk):
    """East and north of a square's middle."""
    return ground.WEST + (chunk[0] + 0.5) * CHUNK, ground.SOUTH + (chunk[1] + 0.5) * CHUNK


class Heap:
    """Triangles of one square, gathered block by block."""

    def __init__(self, chunk):
        self.origin = np.array(middle(chunk))
        self.spots, self.faces, self.marks, self.corners = [], [], [], []
        self.count = self.triangles = 0

    def add(self, x, y, z, face, mark, corners):
        """Points with the way each faces (east, north, up), a pair of numbers for the paint, and three corners a triangle."""
        self.spots.append(np.column_stack([x - self.origin[0], z, -(y - self.origin[1])]).astype(np.float32))
        self.faces.append(np.column_stack([face[:, 0], face[:, 2], -face[:, 1]]).astype(np.float32))
        self.marks.append(np.broadcast_to(np.array(mark, np.float32), (len(x), 2)))
        self.corners.append((np.asarray(corners, np.int64) + self.count).astype(np.int32).ravel())
        self.count += len(x)
        self.triangles += len(np.asarray(corners).reshape(-1, 3))

    def arrays(self):
        return dict(spots=np.concatenate(self.spots), faces=np.concatenate(self.faces), marks=np.concatenate(self.marks), corners=np.concatenate(self.corners))


def rings_of(polygon):
    """The outline and holes of a polygon without the repeated last point, the outline to the left and the holes to the right."""
    polygon = shapely.geometry.polygon.orient(polygon, 1.0)
    return [np.array(ring.coords)[:-1, :2] for ring in (polygon.exterior, *polygon.interiors) if len(ring.coords) > 3]


def walls(heap, ring, low, high, mark):
    ahead = np.roll(ring, -1, 0)
    side = ahead - ring
    long = np.hypot(*side.T)
    ring, ahead, side = ring[long > 0.02], ahead[long > 0.02], side[long > 0.02] / long[long > 0.02][:, None]
    count = len(ring)
    x = np.stack([ring[:, 0], ring[:, 0], ahead[:, 0], ahead[:, 0]], 1).ravel()
    y = np.stack([ring[:, 1], ring[:, 1], ahead[:, 1], ahead[:, 1]], 1).ravel()
    z = np.tile([low, high, high, low], count)
    face = np.repeat(np.column_stack([side[:, 1], -side[:, 0], np.zeros(count)]), 4, 0)
    first = np.arange(count)[:, None] * 4
    heap.add(x, y, z, face, mark, np.concatenate([first + [0, 1, 2], first + [0, 2, 3]], 1).reshape(-1, 3))


def cap(heap, rings, z, mark, upward=True):
    points = np.concatenate(rings)
    corners = mapbox_earcut.triangulate_float64(points, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3).astype(np.int64)
    if not len(corners):
        return
    a, b, c = (points[corners[:, n]] for n in range(3))
    left = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]) > 0
    turn = left == upward          # seen from outside, a front face goes round to the right
    corners[turn] = corners[turn][:, ::-1]
    face = np.tile([0.0, 0.0, 1.0 if upward else -1.0], (len(points), 1))
    heap.add(points[:, 0], points[:, 1], np.full(len(points), z), face, mark, corners)


def prism(heap, polygon, low, high, mark, under):
    rings = rings_of(polygon)
    if not rings:
        return
    for ring in rings:
        walls(heap, ring, low, high, mark)
    cap(heap, rings, high, mark)
    if under:
        cap(heap, rings, low, mark, False)


def parts(shape):
    """The polygons in a shape, slivers left out."""
    return [p for p in shapely.get_parts(shape) if p.geom_type == "Polygon" and p.area > 0.3]


def legs(heap, polygon, bottom, top, mark):
    """Posts under the corners of something that stands clear of the ground, eight at most, or two under something thin."""
    ring = np.array(polygon.buffer(-0.4).exterior.coords)[:-1] if polygon.buffer(-0.4).geom_type == "Polygon" and not polygon.buffer(-0.4).is_empty else np.zeros((0, 2))
    if not len(ring):
        corner = shapely.get_coordinates(polygon)
        long = max((corner[n + 1] - corner[n] for n in range(len(corner) - 1)), key=lambda side: np.hypot(*side))
        ring = shapely.get_coordinates(polygon.centroid) + np.array([[-0.28], [0.28]]) * long
    for x, y in ring[::max(1, len(ring) // 8 + (len(ring) % 8 > 0))]:
        square = np.array([[x - LEG / 2, y - LEG / 2], [x + LEG / 2, y - LEG / 2], [x + LEG / 2, y + LEG / 2], [x - LEG / 2, y + LEG / 2]])
        walls(heap, square, bottom, top, mark)


def mark_of(table, n, seed):
    """What the paint has to know about a block: its kind, whether it has floors of windows, and a number of its own."""
    tall = table["high"][n] - table["surface"][n] > 9.0 and table["kind"][n] in SOLID
    floors = tall and not kinds.HALLS.search(table["name"][n])
    return float(table["kind"][n] + (TALL if floors else 0)), float(seed)


def add_block(heap, table, n, seed):
    low, high, surface = float(table["low"][n]), float(table["high"][n]), float(table["surface"][n])
    clear, mark = low > surface + 0.8, mark_of(table, n, seed)
    for polygon in parts(table["shape"][n]):
        prism(heap, polygon, low if clear else max(low, surface - 12.0), high, mark, clear)
        if table["legs"][n]:
            legs(heap, polygon, surface - 0.5, low, mark)


def blocks(table):
    """{square: (Heap, [(first triangle, entry in the table)])}, each block whole in the square that its middle lies in."""
    heaps, seeds = {}, np.random.default_rng(6).random(len(table["shape"]))
    for n, shape in enumerate(table["shape"]):
        spot = shape.centroid
        key = chunk_of(spot.x, spot.y)
        if key not in heaps:
            heaps[key] = Heap(key), []
        heap, first = heaps[key]
        first.append((heap.triangles, n))
        add_block(heap, table, n, seeds[n])
    return {key: pair for key, pair in heaps.items() if pair[0].count}


class Decks:
    """Raised streets and viaducts: a strip of road with a parapet each side, on pillars."""

    def __init__(self, lines, up, height_at):
        self.up, self.height_at = up, height_at
        self.runs = [(kind, points[a:b], height[a:b]) for kind, points, height in lines for a, b in self.stretches(points, height)]
        every = [(p, h, np.full(len(p), chart.WIDTH[k] / 2)) for k, p, h in lines]
        self.points, self.height, self.half = (np.concatenate([e[n] for e in every]) for n in range(3))
        self.tree = cKDTree(self.points)

    def stretches(self, points, height):
        """[(from, to)] of the steps that need a deck, with one more at each end."""
        need = np.concatenate([[False], streets.raised(points, height, self.up, self.height_at), [False]])
        change = np.flatnonzero(need[1:] != need[:-1])
        out = []
        for a, b in zip(change[::2], change[1::2]):
            a, b = max(a - 1, 0), min(b + 1, len(points))
            if b - a > 1:
                out.append((a, b))
        return out

    def open_sides(self, spots, height, own):
        """Where a parapet would stand in the middle of another street at the same height."""
        near = self.tree.query_ball_point(spots, 9.0)
        shut = np.ones(len(spots), bool)
        for n, others in enumerate(near):
            others = np.array(others, int)
            if len(others):
                away = np.hypot(*(self.points[others] - spots[n]).T)
                shut[n] = not np.any((away < self.half[others] - 0.4) & (np.abs(self.height[others] - height[n]) < 1.5) & (away > 0.1) | (away < own - 1.0) & (np.abs(self.height[others] - height[n]) < 1.0))
        return shut

    def strip(self, heaps, kind, points, height):
        ahead = np.gradient(points, axis=0)
        ahead /= np.maximum(np.hypot(*ahead.T), 1e-6)[:, None]
        left = np.column_stack([-ahead[:, 1], ahead[:, 0]])
        half = chart.WIDTH[kind] / 2
        rail = {}
        for side in (1.0, -1.0):
            edge = points + left * side * half
            rail[side] = np.where(self.open_sides(edge, height, half), PARAPET if half > 1.8 else 0.15, 0.0)
        outer = half + 0.3
        loop = [(half, 0.0, None), (-half, 0.0, None), (-half, 1.0, -1.0), (-outer, 1.0, -1.0), (-outer, -THICK, None), (outer, -THICK, None), (outer, 1.0, 1.0), (half, 1.0, 1.0)]
        lines = []
        for across, rise, side in loop:
            z = height + (rail[side] if side else rise)
            lines.append(np.column_stack([points + left * across, z]))
        for n in range(len(loop)):
            self.face(heaps, lines[n], lines[(n + 1) % len(loop)], SURFACE if n == 0 else CONCRETE, kind)

    @staticmethod
    def face(heaps, one, two, mark, kind):
        """One long side of a deck, shared out among the squares it runs through."""
        a, b, c, d = one[:-1], one[1:], two[1:], two[:-1]
        across, along = d - a, b - a
        out = np.cross(along, -across)
        long = np.linalg.norm(out, axis=1)
        ok = long > 1e-4
        if mark == SURFACE and kind in ("rail", "light_rail", "monorail"):
            mark = TRACK
        spots = np.array([chunk_of(*m) for m in ((a + c) / 2)[:, :2]])
        for key in {tuple(k) for k in spots[ok].tolist()}:
            some = ok & (spots == key).all(1)
            heap = heaps.setdefault(key, Heap(key))
            quad = np.stack([a[some], b[some], c[some], d[some]], 1).reshape(-1, 3)
            face = np.repeat(out[some] / long[some][:, None], 4, 0)
            first = np.arange(some.sum())[:, None] * 4
            heap.add(quad[:, 0], quad[:, 1], quad[:, 2], face, (mark, 0.5), np.concatenate([first + [0, 1, 2], first + [0, 2, 3]], 1).reshape(-1, 3))

    def pillars(self, heaps, kind, points, height):
        """Square posts down to the ground or the sea floor, but not in the middle of a street below."""
        along = np.r_[0.0, np.cumsum(np.hypot(*np.diff(points, axis=0).T))]
        half = min(chart.WIDTH[kind] / 2 * 0.45, 1.6)
        for distance in np.arange(PILLARS / 2, along[-1], PILLARS):
            n = int(np.searchsorted(along, distance))
            x, y = points[n]
            floor = float(self.height_at(self.up, points[n:n + 1])[0])
            if height[n] - floor < 3.5 or self.street_below(points[n], height[n], half):
                continue
            key = chunk_of(x, y)
            square = np.array([[x - half, y - half], [x + half, y - half], [x + half, y + half], [x - half, y + half]])
            walls(heaps.setdefault(key, Heap(key)), square, max(floor - 1.0, -30.0), height[n] - THICK, (CONCRETE, 0.5))

    def street_below(self, point, height, half):
        near = np.array(self.tree.query_ball_point(point, 14.0), int)
        away = np.hypot(*(self.points[near] - point).T)
        return bool(np.any((self.height[near] < height - 3.0) & (away < self.half[near] + half)))

    def build(self):
        """{square: Heap}"""
        heaps = {}
        for kind, points, height in self.runs:
            self.strip(heaps, kind, points, height)
            self.pillars(heaps, kind, points, height)
        return heaps


def lakes(level, up):
    """{square: Heap} of the inland water, in runs of equal cells, reaching a little into banks higher than the water so that no gap shows."""
    step = land.STEP
    known = np.isfinite(level) & (level > 0.05)
    value = np.where(known, np.round(level * 10) / 10, -1.0)
    for _ in range(2):
        grown = np.maximum.reduce([value, np.roll(value, 1, 0), np.roll(value, -1, 0), np.roll(value, 1, 1), np.roll(value, -1, 1)])
        value = np.where((value < 0) & (up > grown + 0.02), grown, value)
    heaps, size = collections.defaultdict(lambda: None), CHUNK // step
    for row in range(value.shape[0]):
        line = value[row]
        if line.max() <= 0:
            continue
        cuts = np.flatnonzero(np.r_[True, (line[1:] != line[:-1]) | (np.arange(1, len(line)) % size == 0), True])
        for a, b in zip(cuts[:-1], cuts[1:]):
            if line[a] > 0:
                key = int(a // size), int(row // size)
                heaps[key] = heaps[key] or Heap(key)
                x = ground.WEST + np.array([a, b, b, a]) * step
                y = ground.SOUTH + np.array([row, row, row + 1, row + 1]) * step
                heaps[key].add(x, y, np.full(4, line[a]), np.tile([0.0, 0.0, 1.0], (4, 1)), (0.0, 0.0), [[0, 2, 1], [0, 3, 2]])
    return dict(heaps)


def pools(found):
    """{square: Heap} of the swimming pools, a finger over the paving."""
    heaps = {}
    for shape, level in found:
        spot = shape.centroid
        key = chunk_of(spot.x, spot.y)
        cap(heaps.setdefault(key, Heap(key)), rings_of(shape), float(level) + 0.05, (1.0, 0.0))
    return heaps


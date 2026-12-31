#!/usr/bin/env python3
"""Writes the white box of the real Leonida for the Godot walkthrough: leonida.bin with everything in it, and leonida.json saying where.

    python3 tools/leonida/pack.py CACHE_FOLDER leonida.geojson.gz OUT_FOLDER

CACHE_FOLDER is what lists.py wrote. Nothing this writes belongs in the repo.
"""
import json
import pathlib
import sys

import numpy as np
import shapely
import zstandard

import blocks
import chart
import ground
import land
import mesher
import paint
import props
import stops
import streets
import terrain
import waters
from lists import Lists

CELL = 128          # metres of the squares that small things come in
AXES = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], np.float32)          # from the game's axes to Godot's
CORNERS = mesher.CHUNK // land.STEP + 3          # heights along a square, with one more all round


class Store:
    """A file of compressed blocks. Each is known by where it starts, how long it is there and how long it is unpacked."""

    def __init__(self, path):
        self.file, self.squeeze = open(path, "wb"), zstandard.ZstdCompressor(level=12)

    def add(self, array):
        raw = np.ascontiguousarray(array).tobytes()
        small = self.squeeze.compress(raw)
        start = self.file.tell()
        self.file.write(small)
        return [start, len(small), len(raw)]


class Names:
    def __init__(self):
        self.index, self.words = {}, []

    def __getitem__(self, word):
        if word not in self.index:
            self.index[word] = len(self.words)
            self.words.append(word)
        return self.index[word]


def window(array, chunk, step, border):
    """A square's part of a grid, with a border all round, repeating the edge where the grid ends."""
    size = mesher.CHUNK // step
    row = np.clip(np.arange(-border, size + border) + chunk[1] * size, 0, array.shape[0] - 1)
    col = np.clip(np.arange(-border, size + border) + chunk[0] * size, 0, array.shape[1] - 1)
    return array[np.ix_(row, col)]


def corner_heights(up):
    """Heights at the corners of the four-metre cells, from the middles round each."""
    wide = np.pad(up, 1, mode="edge")
    return (wide[:-1, :-1] + wide[1:, :-1] + wide[:-1, 1:] + wide[1:, 1:]) / 4


def ground_square(store, chunk, corners, cover, street):
    """One square of ground, north row first as Godot's pictures are. None where it's all deep sea."""
    size = mesher.CHUNK // land.STEP
    row = np.clip(np.arange(-1, size + 2) + chunk[1] * size, 0, corners.shape[0] - 1)
    col = np.clip(np.arange(-1, size + 2) + chunk[0] * size, 0, corners.shape[1] - 1)
    height = (np.round(corners[np.ix_(row, col)][::-1] * 64) / 64).astype(np.float32)          # to a couple of centimetres, which packs better
    if height.max() < -35.0:
        return None
    colour, lines = window(cover, chunk, land.STEP, 1)[::-1], window(street, chunk, paint.FINE, 1)[::-1]
    full = [np.dstack([p, np.full(p.shape[:2], 255, np.uint8)]) for p in (colour, lines)]
    return dict(height=store.add(height), cover=store.add(full[0]), street=store.add(full[1]), low=round(float(height.min()), 1), high=round(float(height.max()), 1))


def mesh(store, heap):
    return {key: store.add(value) for key, value in heap.arrays().items()}


def true_size(shape):
    """Width and depth of the smallest box round an outline."""
    box = shapely.minimum_rotated_rectangle(shape)
    if box.geom_type != "Polygon":
        return 0.0, 0.0
    points = np.array(box.exterior.coords)
    return tuple(sorted((float(np.hypot(*(points[1] - points[0]))), float(np.hypot(*(points[2] - points[1])))), reverse=True))


def named_outlines(drawn):
    """[(name, outline)] of the buildings with a name on the drawn map."""
    return [(notes["name"], shapely.make_valid(shapely.Polygon(rings[0]))) for notes, rings in drawn.shapes("building") if notes.get("name") and rings and len(rings[0]) > 3]


def labels(table, drawn):
    """What the drawn map calls each block, by its outline or by a marked point on it."""
    out, shapes = np.full(len(table["shape"]), "", object), table["shape"]
    tree = shapely.STRtree(shapes)
    for name, outline in named_outlines(drawn):
        for n in tree.query(outline, predicate="intersects"):
            if shapes[n].intersection(outline).area > 0.5 * min(shapes[n].area, outline.area):
                out[n] = name
    for name, east, north in drawn.marks():
        for n in tree.query_nearest(shapely.Point(east, north), max_distance=6.0):
            out[n] = out[n] or name
    return out


def write_blocks(store, squares, table, names, called):
    out = {}
    for key, (heap, first) in mesher.blocks(table).items():
        rows = []
        for _, n in first:
            shape = table["shape"][n]
            wide, deep = true_size(shape)
            spot = shape.centroid
            rows.append([spot.x - heap.origin[0], heap.origin[1] - spot.y, table["low"][n], table["high"][n], wide, deep, table["kind"][n], names[table["name"][n]], names[called[n]], table["surface"][n]])
        out[key] = dict(mesh(store, heap), first=store.add(np.array([f for f, _ in first], np.int32)), table=store.add(np.array(rows, np.float32)))
    for key, entry in out.items():
        squares.setdefault(key, {})["blocks"] = entry


def lay_logs(turn, rounds):
    """A round thing longer than it's tall lies down: its axis goes along its length."""
    long = np.linalg.norm(turn, axis=1)
    across, deep = rounds & (long[:, 0] > 1.4 * long[:, 1]) & (long[:, 0] >= long[:, 2]), rounds & (long[:, 2] > 1.4 * long[:, 1]) & (long[:, 2] > long[:, 0])
    turn[across] = np.stack([-turn[across][:, :, 1], turn[across][:, :, 0], turn[across][:, :, 2]], 2)
    turn[deep] = np.stack([turn[deep][:, :, 0], turn[deep][:, :, 2], -turn[deep][:, :, 1]], 2)
    return turn


def small_things(store, lists, found, table, names):
    """{form: [buffer, names]} for each 128 m square: a placement and a colour a thing, ready for a MultiMesh."""
    form, place, shade, row = props.boxes(lists, found, table)
    turn = np.einsum("ij,njk,lk->nil", AXES, place[:, :, :3], AXES)
    along = (form == props.FENCE) & (np.linalg.norm(place[:, :, 1], axis=1) > np.linalg.norm(place[:, :, 0], axis=1))
    turn[along] = np.stack([turn[along][:, :, 2], turn[along][:, :, 1], -turn[along][:, :, 0]], 2)
    turn = lay_logs(turn, form == props.ROUND)
    square = np.floor(place[:, :2, 3] / CELL).astype(int)
    order = np.lexsort((form, square[:, 1], square[:, 0]))
    form, shade, row, turn, square, at = form[order], shade[order], row[order], turn[order], square[order], place[order][:, :, 3]
    group = np.column_stack([square, form])
    first = np.flatnonzero(np.r_[True, (group[1:] != group[:-1]).any(1)])
    cells = {}
    for a, b in zip(first, np.r_[first[1:], len(form)]):
        x, y, kind = group[a].tolist()
        middle = np.array([(x + 0.5) * CELL, (y + 0.5) * CELL, 0.0])
        rows = np.zeros((b - a, 16), np.float32)
        rows[:, [0, 1, 2, 4, 5, 6, 8, 9, 10]] = turn[a:b].reshape(-1, 9)
        rows[:, [3, 7, 11]] = (at[a:b] - middle) @ AXES.T
        rows[:, 12:15], rows[:, 15] = shade[a:b], 1.0
        what = np.array([names[lists.words[n]] for n in lists.name[row[a:b]]], np.int32)
        cells.setdefault(f"{x},{y}", {})[str(kind)] = [store.add(rows), store.add(what)]
    return cells, len(form)


def street_names(drawn):
    """{square: [[name, east, north]...]} at every twenty metres of a street with a name."""
    out = {}
    for notes, lines in drawn.shapes("highway"):
        if not notes.get("name") or notes["highway"] == "bus_stop":
            continue
        for line in lines:
            along = np.r_[0.0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
            for d in np.arange(0.0, along[-1] + 1, 20.0):
                x, y = float(np.interp(d, along, line[:, 0])), float(np.interp(d, along, line[:, 1]))
                out.setdefault("%d,%d" % mesher.chunk_of(x, y), []).append([notes["name"], round(x), round(y)])
    return out


def work_out(lists, drawn):
    """Everything about the real map that takes thinking: ground, cover, streets, water and blocks."""
    coarse, real_floor = ground.heights(lists)
    cover = land.cover(drawn, coarse)
    coarse = land.shelve(coarse, cover, real_floor)
    lines, rails = streets.solve(drawn.streets(), lists, coarse), streets.solve(drawn.rails(), lists, coarse, True)
    level = waters.surface(lists, cover, coarse)
    up, table = terrain.finish(coarse, cover, lines, level), blocks.build(lists, drawn, coarse)
    print(len(table["shape"]), "blocks")
    return dict(up=up, cover=land.built_up(cover, table["shape"]), lines=lines, rails=rails, level=level, table=table, bridge=stops.bridge(cover))


def write_ground(store, squares, real, drawn):
    corners, colour = corner_heights(real["up"]), paint.cover_picture(real["cover"], real["up"])
    street = paint.street_picture(drawn, real["cover"], real["up"], real["lines"], real["rails"])
    for x in range((ground.EAST - ground.WEST) // mesher.CHUNK):
        for y in range((ground.NORTH - ground.SOUTH) // mesher.CHUNK):
            square = ground_square(store, (x, y), corners, colour, street)
            if square:
                squares[x, y] = dict(ground=square)


def write_rest(store, squares, real, lists):
    """Raised streets, lakes and pools."""
    decks = mesher.Decks(real["lines"] + real["rails"], real["up"], terrain.height_at)
    for title, heaps in (("decks", decks.build()), ("water", mesher.lakes(real["level"], real["up"])), ("pools", mesher.pools(waters.pools(lists)))):
        for key, heap in heaps.items():
            squares.setdefault(key, {})[title] = mesh(store, heap)


def main(cache, drawn, out):
    lists, drawn, out = Lists(cache), chart.Chart(drawn), pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    real = work_out(lists, drawn)
    store, names, squares = Store(out / "leonida.bin"), Names(), {}
    names[""]
    write_ground(store, squares, real, drawn)
    write_blocks(store, squares, real["table"], names, labels(real["table"], drawn))
    write_rest(store, squares, real, lists)
    found, looks = props.choose(lists, real["up"], real["lines"] + real["rails"], real["table"])
    cells, count = small_things(store, lists, found, looks, names)
    print(count, "small things in", len(cells), "squares")
    store.file.close()
    info = dict(west=ground.WEST, south=ground.SOUTH, chunk=mesher.CHUNK, step=land.STEP, cell=CELL, squares=[dict(at=key, middle=mesher.middle(key), **value) for key, value in squares.items()], cells=cells,
                names=names.words, places=[p for p in drawn.places() if p[0] in ("town", "suburb", "neighbourhood", "island", "city")], streets=street_names(drawn), views=stops.views(real["up"], real["lines"]),
                bridge=real["bridge"], film_set=ground.SET)
    (out / "leonida.json").write_text(json.dumps(info, separators=(",", ":"), ensure_ascii=False))
    for file in ("leonida.bin", "leonida.json"):
        print(file, round((out / file).stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main(*sys.argv[1:4])

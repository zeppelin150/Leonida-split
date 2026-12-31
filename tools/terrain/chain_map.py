#!/usr/bin/env python3
"""One picture of both islands, the keys between them and the flights that join them, to scale.

    python3 tools/terrain/chain_map.py OUT_DIR ENGINE_DIR LEONIDA_JSON PICTURE.jpg

OUT_DIR holds what the build and populate scripts wrote and ENGINE_DIR the links.json that
air_link.py wrote. LEONIDA_JSON has the outlines of the game's own land in its own coordinates,
as {"leonida": [[[x, y], ...], ...]}. Positions here are metres from Cayo Hueso's centre.
"""
import json
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import open_sea
import outer_ground
from regions import CAYO_THIRD, SOL

WEST, EAST, SOUTH, NORTH = -4300.0, 18200.0, -4400.0, 7300.0
CELL = 5.0          # metres to a pixel
GAP = tuple(b - a for a, b in zip(CAYO_THIRD["world_centre"], SOL["world_centre"]))
SOFT = 260.0          # metres over which Islas del Sol's own picture turns into plain deep water
FACE = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
INK, HALO = (255, 255, 255), (8, 46, 62)
LAND, SALT = (150, 158, 132), (232, 158, 168)
WATER = ((-24, (14, 66, 104)), (-16, (20, 92, 130)), (-9, (34, 128, 158)), (-4, (70, 176, 184)), (-1.5, (126, 208, 196)), (0, (184, 226, 206)))          # depth in metres and how it looks from above
DEEP = -24.0
LINES = {"Connector": (255, 214, 92), "Private jet": (255, 255, 255), "The jet": (255, 128, 96), "Rosa Air": (255, 170, 214)}
# what to write, where it goes (metres from the middle of Cayo Hueso, and of Islas del Sol), how big, and the spot it points at if that's somewhere else
NAMES = [("CAYO HUESO", (-300, 1640), 50, None), ("Cayo Ocaso and Hacienda Tapia", (-2700, 900), 28, (-2200, 60)), ("Boca Grande Key", (3230, -640), 32, None),
         ("El Ojo", (4560, 130), 26, (3750, -115)), ("Marqués atoll", (5750, -950), 32, None), ("The Blue Hole", (7500, -420), 26, (6760, 0)),
         ("Rebecca Shoal Light", (4650, -1960), 24, None), ("Sandy Key Light", (-900, -2860), 24, None), ("Overseas Reef Light", (1500, -2720), 24, None),
         ("Smitten Shoal Light", (-700, 2850), 24, None), ("Leonida's own Keys", (5600, 6850), 32, None), ("Bridge still to build, 3.0 km", (3480, 3240), 26, None)]
SOL_NAMES = [("ISLAS DEL SOL", (-184, 950), 50, None), ("Islas del Sol City", (-934, -2840), 32, None), ("Isla Paraíso", (76, -420), 26, None),
             ("Airport and Coral Point", (2016, -3510), 32, None), ("Isla Rosa", (-284, 3460), 32, None), ("La Ventana", (1316, 3150), 26, (976, 2700)),
             ("Muelle Grande", (2396, 2650), 26, (1606, 2220)), ("Merryweather's picket", (-2124, 3380), 24, (-1746, 2990)), ("La Salina", (1936, -480), 26, None),
             ("Pozo Azul", (616, 1950), 26, (420, 2480)), ("Pig Cay", (-2330, 1240), 26, None), ("La Linterna", (1956, 1180), 26, (2626, 940)), ("Cayo Secreto", (2816, 1940), 26, None),
             ("Cayo Contrabando", (1876, 250), 26, (2816, 250)), ("Cayo Viejo", (3016, -1600), 26, None)]
BRIDGE = (1774, 1240), (1642, 4241)          # from the end of the Overseas Highway to the nearest land the game has


def pixel(x, y):
    return (x - WEST) / CELL, (NORTH - y) / CELL


def sheet(picture, height):
    """Colours and heights as one array of four layers."""
    if picture.shape[:2] != height.shape:
        height = cv2.resize(height, picture.shape[1::-1], interpolation=cv2.INTER_AREA)
    return np.dstack([picture.astype(np.float32), height.astype(np.float32)])


def paste(canvas, picture, centre, size, soft=0.0):
    """Lays such an array on the map, with its edges fading out over `soft` metres."""
    left, top = (round(v) for v in pixel(centre[0] - size[0] / 2, centre[1] + size[1] / 2))
    wide, high = round(size[0] / CELL), round(size[1] / CELL)
    small = cv2.resize(picture, (wide, high), interpolation=cv2.INTER_AREA)
    x0, y0, x1, y1 = max(left, 0), max(top, 0), min(left + wide, canvas.shape[1]), min(top + high, canvas.shape[0])
    small = small[y0 - top:y1 - top, x0 - left:x1 - left]
    rows, cols = np.mgrid[y0 - top:y1 - top, x0 - left:x1 - left]
    inside = np.minimum(np.minimum(rows, high - 1 - rows), np.minimum(cols, wide - 1 - cols)) * CELL
    share = np.clip(inside / soft, 0, 1)[..., None] if soft else 1.0
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - share) + small * share


def island(out, key):
    """An island's own ground, and its width and height in metres."""
    picture = cv2.imread(str(out / f"{key}_ground.png"))[..., ::-1]
    return sheet(picture, np.load(out / f"{key}_graded.npy")), tuple(json.loads((out / f"{key}.json").read_text())["size_m"])


def under_water(canvas):
    """Paints the sea over the seabed: pale where it's shallow, dark where it's deep, with the reef showing through."""
    ground, height = canvas[..., :3], canvas[..., 3]
    depths, looks = zip(*WATER)
    sea = np.dstack([np.interp(height, depths, [look[n] for look in looks]) for n in range(3)])
    grain = ground.mean(axis=2, keepdims=True) / 150.0
    clear = np.clip(1 + height / 12.0, 0, 1)[..., None] * .55
    return np.where((height > 0)[..., None], ground, sea * (1 - clear + clear * grain))


def ground(out):
    """Both islands, the far keys and the sea."""
    main, size = island(out, "cayo_hueso_3")
    outer = outer_ground.Outer(np.load(out / "cayo_hueso_3_graded.npy"), size)
    canvas = np.full((round((NORTH - SOUTH) / CELL), round((EAST - WEST) / CELL), 4), DEEP, np.float32)
    canvas[..., :3] = 60.0
    wide, high = open_sea.EAST - open_sea.WEST, open_sea.NORTH - open_sea.SOUTH
    paste(canvas, sheet(outer.sea_picture(), outer.floor), (open_sea.WEST + wide / 2, open_sea.SOUTH + high / 2), (wide, high), 900.0)
    paste(canvas, main, (0, 0), size, 60.0)
    for patch in outer.patches:
        paste(canvas, sheet(outer.picture(patch), patch["height"]), patch["centre"], patch["size_m"], 60.0)
    other, size = island(out, "islas_del_sol")
    paste(canvas, other, GAP, size, SOFT)
    return Image.fromarray(salt_lake(out, canvas[..., 3], under_water(canvas).clip(0, 255).astype(np.uint8)))


def salt_lake(out, height, picture):
    """La Salina's water is pink."""
    east, north, reach = json.loads((out / "islas_del_sol_placements.json").read_text())["outer"]["lake"]
    col, row = pixel(east + GAP[0], north + GAP[1])
    rows, cols = np.indices(height.shape)
    picture[(np.hypot(cols - col, rows - row) * CELL < reach) & (height < 0)] = SALT
    return picture


def leonida(draw, rings):
    """The game's own land, flat and grey, for a sense of where all this is."""
    east, north = CAYO_THIRD["world_centre"]
    for ring in rings:
        draw.polygon([pixel(x - east, y - north) for x, y in ring], fill=LAND)


def flights(draw, links):
    for plane in (*links["planes"], *links["seaplanes"], links["ride"]):
        name = plane.get("name", "The jet")
        for way in plane["flights"]:
            draw.line([pixel(*p[:2]) for p in way["track"][::3]], fill=LINES[name], width=3)


def bridge(draw):
    """A broken line where the highway still has to cross."""
    a, b = np.array(BRIDGE, float)
    for t in np.arange(0, 1, .05):
        draw.line([pixel(*(a + (b - a) * t)), pixel(*(a + (b - a) * (t + .028)))], fill=INK, width=4)


def write(draw, words, at, size, anchor="mm"):
    draw.text(at, words, font=ImageFont.truetype(FACE, size), fill=INK, stroke_width=max(size // 9, 3), stroke_fill=HALO, anchor=anchor)


def names(draw):
    there = [(words, np.add(at, GAP), size, points_at and np.add(points_at, GAP)) for words, at, size, points_at in SOL_NAMES]
    for words, at, size, points_at in (*NAMES, *there):
        if points_at is not None:
            draw.line([pixel(*at), pixel(*points_at)], fill=INK, width=2)
        write(draw, words, pixel(*at), size)


def key(draw, wide, high):
    """A scale bar and what the lines mean."""
    x, y = 70, high - 70
    for n in range(4):
        draw.rectangle([x + n * 1000 / CELL, y, x + (n + 1) * 1000 / CELL, y + 14], fill=INK if n % 2 else HALO, outline=INK)
        write(draw, str(n), (x + n * 1000 / CELL, y - 22), 22)
    write(draw, "4 km", (x + 4000 / CELL, y - 22), 22)
    for n, (words, colour) in enumerate((("Connector flights", LINES["Connector"]), ("Private jets", LINES["Private jet"]), ("The jet you can ride in", LINES["The jet"]), ("Seaplanes", LINES["Rosa Air"]))):
        row = high - 204 + n * 44
        draw.line([wide - 520, row, wide - 440, row], fill=colour, width=6)
        write(draw, words, (wide - 420, row), 26, "lm")


def main():
    out, engine, land, picture = map(pathlib.Path, sys.argv[1:5])
    image = ground(out)
    draw = ImageDraw.Draw(image)
    leonida(draw, json.loads(land.read_text())["leonida"])
    flights(draw, json.loads((engine / "links.json").read_text()))
    bridge(draw)
    names(draw)
    key(draw, *image.size)
    image.save(picture, quality=90)
    print(picture.name, image.size)


if __name__ == "__main__":
    main()

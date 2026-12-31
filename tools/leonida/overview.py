#!/usr/bin/env python3
"""One picture of the real Leonida with Cayo Hueso and Islas del Sol where they go, all to scale.

    python3 tools/leonida/overview.py CACHE_FOLDER leonida.geojson.gz OUT_FOLDER PICTURE.jpg

CACHE_FOLDER is what lists.py wrote, OUT_FOLDER what the island builds wrote.
"""
import json
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import chart
import ground
import land
from lists import Lists

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "terrain"))
import open_sea          # noqa: E402
import outer_ground          # noqa: E402
from regions import CAYO_THIRD, SOL          # noqa: E402

WEST, EAST, SOUTH, NORTH = -11800, 9400, -15600, 10400
CELL = 4          # metres to a pixel
FACE = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
SEA = ((-300, (14, 52, 80)), (-60, (18, 66, 98)), (-24, (24, 86, 118)), (-9, (44, 134, 160)), (-3, (98, 188, 192)), (0, (176, 222, 208)))
COVER = {land.LAND: (206, 206, 190), land.SAND: (238, 224, 190), land.MARSH: (164, 184, 150), land.SCRUB: (178, 192, 158), land.LAWN: (188, 206, 162),
         land.TOWN: (212, 208, 196), land.FARM: (206, 204, 160), land.WATER: (98, 168, 186)}
STREET = {"motorway": (252, 214, 130), "motorway_link": (252, 214, 130), "primary": (255, 244, 214), "secondary": (255, 255, 255)}
HIGHWAY_END = (1774, 1240)          # metres from Cayo Hueso's middle
MOTOR = 2500.0          # metres off the coast where a boat's motor died, on a console, 31 December 2026
ALSO = [("Mile Zero Air Station", -7067, -6950, 30), ("Vice City International", -2614, -739, 34), ("Boca Grande Key", -5750, -12150, 34), ("Marqués atoll", -3230, -12480, 34), ("Hacienda Tapia", -11150, -11000, 30)]
ON_SOL = [("Isla Rosa", -350, 3740, 34), ("La Salina", 1950, -350, 30), ("Cayo Secreto", 3050, 1950, 30)]          # these from the middle of Islas del Sol
OURS = {"cayo_hueso_3": CAYO_THIRD, "islas_del_sol": SOL}
BIG = {"city": 74, "town": 40, "island": 34, "suburb": 32}
SAID = {"Vice City", "Vice Beach", "Port Gellhorn", "Ambrosia", "Key Lento", "Southwind", "Hamlet", "Watson Bay", "Moreau", "Grayson", "Millport", "Emerald Springs", "Capri", "Abismo Key",
        "Maroon Key", "Starfish Island", "Gloriana Key", "Downtown", "Peregrine Bay", "Waning Sands", "Belville", "Sundown", "Bluegrass", "Buckskin"}


def by_height(height, steps):
    levels, colours = np.array([s[0] for s in steps], float), np.array([s[1] for s in steps], float)
    return np.stack([np.interp(height, levels, colours[:, n]) for n in range(3)], -1)


def lit(height, step, strength=5.0):
    """Shade from a low sun in the north-west."""
    down, across = np.gradient(height, step)
    return np.clip(1.0 + (across - down) * strength * 0.18, 0.62, 1.25)


def real(heights, kinds):
    """The game's own land and sea floor, first row in the north."""
    up = cv2.resize(heights, kinds.shape[::-1], interpolation=cv2.INTER_LINEAR)
    picture = by_height(np.minimum(up, 0), SEA)
    for kind, colour in COVER.items():
        picture[kinds == kind] = colour
    dry = (kinds != land.SEA) & (kinds != land.WATER)
    picture[dry] *= lit(up, land.STEP)[dry][:, None]
    return picture[::-1]


def pixel(at):
    at = np.asarray(at, float)
    return np.column_stack([(at[..., 0] - WEST) / CELL, (NORTH - at[..., 1]) / CELL])


def lay(canvas, picture, height, middle, metres, fade, only_lighter=False):
    """Puts ground of ours on the map where it belongs, its water fading into the open sea."""
    wide, high = round(metres[0] / CELL), round(metres[1] / CELL)
    picture, height = (cv2.resize(a, (wide, high), interpolation=cv2.INTER_AREA) for a in (picture.astype(np.float32), height.astype(np.float32)))
    x, y = (round(v) for v in pixel(np.array([[middle[0] - metres[0] / 2, middle[1] + metres[1] / 2]]))[0])
    picture = np.where(height[..., None] > 0.05, picture * 0.55 + 100, by_height(np.minimum(height, 0), SEA))
    rows, cols = np.mgrid[0:high, 0:wide]
    inside = np.minimum.reduce([rows, cols, high - 1 - rows, wide - 1 - cols]) * CELL
    soft = np.clip(inside / fade, 0, 1)
    share = np.maximum(soft * soft * (3 - 2 * soft), np.clip((height + 20) / 14, 0, 1) * np.clip(inside / 40, 0, 1))
    y0, y1, x0, x1 = max(y, 0), min(y + high, canvas.shape[0]), max(x, 0), min(x + wide, canvas.shape[1])
    under, mine = canvas[y0:y1, x0:x1], np.s_[y0 - y:y1 - y, x0 - x:x1 - x]
    laid = under + (picture[mine] - under) * share[mine][..., None]
    canvas[y0:y1, x0:x1] = np.maximum(under, laid) if only_lighter else laid


def far_keys(canvas, main, metres):
    """Boca Grande, the Marqués atoll, the hacienda's key and the lights, which lie outside Cayo Hueso's own ground."""
    outer, here = outer_ground.Outer(main, metres), np.array(CAYO_THIRD["world_centre"], float)
    size = open_sea.EAST - open_sea.WEST, open_sea.NORTH - open_sea.SOUTH
    lay(canvas, outer.sea_picture(), outer.floor, here + (open_sea.WEST + size[0] / 2, open_sea.SOUTH + size[1] / 2), size, 1500.0, True)
    return [(outer.picture(patch), patch["height"], here + patch["centre"], patch["size_m"], 120.0) for patch in outer.patches]


def ours(canvas, out):
    for key, region in OURS.items():
        picture, height = cv2.imread(str(out / f"{key}_ground.png"))[..., ::-1], np.load(out / f"{key}_height.npy")
        metres = json.loads((out / f"{key}.json").read_text(encoding="utf-8", errors="replace"))["size_m"]
        keys = far_keys(canvas, np.load(out / f"{key}_graded.npy"), tuple(metres)) if region is CAYO_THIRD else []
        lay(canvas, picture, height, region["world_centre"], metres, 300.0 if keys else 900.0)
        for patch in keys:
            lay(canvas, *patch)


def paint_streets(pen, drawn):
    for kind, _, line in drawn.streets():
        wide = max(1, round(chart.WIDTH[kind] * (1.3 if kind in STREET else 1.0) / CELL))
        pen.line([tuple(p) for p in pixel(line)], fill=STREET.get(kind, (236, 234, 226)), width=wide)


def say(pen, at, words, size, colour=(255, 255, 255)):
    face = ImageFont.truetype(FACE, size)
    pen.text(tuple(at), words, font=face, fill=colour, anchor="mm", stroke_width=max(3, size // 9), stroke_fill=(12, 34, 48))


def gap(pen, kinds):
    """The bridge still to build: from the end of our highway to the nearest land the game has."""
    start = np.add(CAYO_THIRD["world_centre"], HIGHWAY_END)
    row, col = np.nonzero(kinds == land.LAND)
    shore = np.column_stack([ground.WEST + (col + 0.5) * land.STEP, ground.SOUTH + (row + 0.5) * land.STEP])
    end = shore[np.argmin(np.hypot(*(shore - start).T))]
    long = np.hypot(*(end - start))
    for t in np.arange(0, 1, 0.05):
        pen.line([tuple(p) for p in pixel(np.array([start + (end - start) * t, start + (end - start) * (t + 0.028)]))], fill=(255, 255, 255), width=8)
    x, y = pixel([(start + end) / 2])[0]
    say(pen, (x + 330, y), f"bridge to build, {long / 1000:.1f} km", 40)
    return long


def motors_die(pen, kinds):
    """The game kills motors out at sea. One boat trip says how far; that it is the same all round the coast is our guess."""
    west, east, south, north = ground.SET
    dry = ~np.isin(kinds, (land.SEA, land.WATER))
    dry[round((south - ground.SOUTH) / land.STEP):round((north - ground.SOUTH) / land.STEP), round((west - ground.WEST) / land.STEP):round((east - ground.WEST) / land.STEP)] = False
    rim = round(MOTOR / land.STEP) + 40
    away = cv2.distanceTransform(np.pad(~dry, rim, constant_values=True).astype(np.uint8), cv2.DIST_L2, 5) * land.STEP
    lines, _ = cv2.findContours((away < MOTOR).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    for line in lines:
        at = pixel((line[:, 0] - rim + 0.5) * land.STEP + (ground.WEST, ground.SOUTH))
        for n in range(0, len(at) - 14, 24):
            pen.line([tuple(p) for p in at[n:n + 15]], fill=(255, 96, 96), width=9)
    say(pen, pixel([(-3850, -9640)])[0], "a boat's motor dies about here", 46, (255, 170, 160))


def label(pen, drawn):
    for kind, name, east, north in drawn.places():
        if name in SAID:
            say(pen, pixel([[east, north]])[0], name, BIG.get(kind, 28))
    for name, at, size in (*((name, (x, y), size) for name, x, y, size in ALSO), *((name, np.add(SOL["world_centre"], (x, y)), size) for name, x, y, size in ON_SOL)):
        say(pen, pixel([at])[0], name, size)
    for region, name in ((CAYO_THIRD, "CAYO HUESO"), (SOL, "ISLAS DEL SOL")):
        x, y = pixel([region["world_centre"]])[0]
        say(pen, (x, y + (380 if region is CAYO_THIRD else 1040)), name, 84, (255, 222, 120))
    west, east, south, north = ground.SET
    (x0, y0), (x1, y1) = pixel([(west, north), (east, south)])
    pen.rectangle((x0, y0, x1, y1), outline=(255, 128, 96), width=8)
    say(pen, ((x0 + x1) / 2, (y0 + y1) / 2), "hidden\nfilm set", 34, (255, 170, 146))
    x, y = pixel([(-11300, -14350)])[0]
    pen.line([(x, y), (x + 2000 / CELL, y)], fill=(255, 255, 255), width=8)
    say(pen, (x + 1000 / CELL, y - 40), "2 km", 44)


def main(cache, drawn, out, target):
    lists, drawn, out = Lists(cache), chart.Chart(drawn), pathlib.Path(out)
    heights, real_floor = ground.heights(lists)
    kinds = land.cover(drawn, heights)
    heights = land.shelve(heights, kinds, real_floor)
    canvas = np.empty(((NORTH - SOUTH) // CELL, (EAST - WEST) // CELL, 3), np.float32)
    canvas[:] = by_height(np.array(ground.DEEP), SEA)
    picture = real(heights, kinds)
    left, top = (ground.WEST - WEST) // CELL, (NORTH - ground.NORTH) // CELL
    canvas[top:top + picture.shape[0], left:left + picture.shape[1]] = picture
    ours(canvas, out)
    sheet = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    pen = ImageDraw.Draw(sheet)
    paint_streets(pen, drawn)
    for rings in drawn.footprints():
        pen.polygon([tuple(p) for p in pixel(rings[0])], fill=(104, 96, 96))
    motors_die(pen, kinds)
    label(pen, drawn)
    print(f"bridge to build {gap(pen, kinds):.0f} m")
    sheet.save(target, quality=88)
    print(sheet.size)


if __name__ == "__main__":
    main(*sys.argv[1:5])

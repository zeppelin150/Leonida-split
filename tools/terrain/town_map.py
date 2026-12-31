#!/usr/bin/env python3
"""Draws every building of an island on its ground picture, at its true size and place.

    python3 tools/terrain/town_map.py OUT_DIR cayo_hueso_3 PICTURE.jpg

Run after populate.py. One of the game's own buildings gets the colour of its group; the ones we have
to make have a black edge, and the landmarks are purple.
"""
import json
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image

import keys_catalog as cat
import populate
from fight_map import Sheet

WIDE = 2700          # pixels
COLOURS = dict(home=(252, 210, 128), trailer=(245, 245, 240), general=(222, 186, 150), shop=(214, 58, 46), food=(238, 112, 66), hotel=(236, 112, 186), work=(132, 142, 156), civic=(52, 116, 200), airport=(150, 196, 220),
               base=(74, 118, 98), dock=(160, 112, 72), boat=(255, 255, 255), beach=(250, 226, 90), wreck=(112, 66, 40), owned=(20, 150, 130), manor=(240, 232, 214),
               plane=(255, 255, 255), event=(222, 186, 150), unique=(122, 40, 200))
GREEN = {"mangrove": (38, 86, 46), "royal_palm": (70, 140, 60), "palm": (62, 134, 56), "shade": (44, 112, 46), "mango": (50, 116, 44)}
EDGE, ROAD = (28, 28, 30), (62, 64, 72)


def corners(item):
    return list(populate.rectangle(*item["pos"][:2], item["heading"], *item["size"][:2]).exterior.coords)[:4]


def draw(sheet, roads, placed):
    for road in sorted(roads["roads"], key=lambda r: r["width"]):
        sheet.line(road["pts"], ROAD, max(1, round(road["width"] * sheet.scale)))
    for kind, _, x, y, *_ in placed["points"]:
        if kind in GREEN:
            cv2.circle(sheet.image, tuple(int(v) for v in sheet.px([(x, y)])[0] // 16), 2, GREEN[kind], -1, cv2.LINE_AA)
    for item in placed["objects"]:
        group = "unique" if item["type"] == "unique" else cat.TYPES[item["type"]][1]
        ours = item["model"].startswith("cayo_") and group != "unique"
        sheet.fill(corners(item), COLOURS.get(group, (200, 200, 200)))
        sheet.line(corners(item), EDGE if ours else (110, 96, 84), 1, True)


def main(out, key, picture):
    out = pathlib.Path(out)
    roads, placed = (json.loads((out / f"{key}_{name}.json").read_text()) for name in ("roads", "placements"))
    ground = np.array(Image.open(out / f"{key}_ground.png").convert("RGB"))
    wide, high = roads["size_m"]
    sheet = Sheet(ground, (wide, high), (-wide / 2, wide / 2, -high / 2, high / 2), WIDE)
    draw(sheet, roads, placed)
    Image.fromarray(sheet.image).save(picture, quality=84)
    print(picture, sheet.image.shape[1::-1], len(placed["objects"]), "objects")


if __name__ == "__main__":
    main(*sys.argv[1:])

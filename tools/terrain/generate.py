#!/usr/bin/env python3
"""Map pictures -> height fields.   python3 tools/terrain/generate.py MAPS_DIR OUT_DIR

Per region: <key>_height.npy (metres), <key>_height16.png, <key>_surface.png,
<key>_drape.png (the source map) and <key>.json (size, range, how to decode).
"""
import json
import pathlib
import sys

import cv2
import numpy as np

import drawn
import heights
import surface
import trace
from regions import REGIONS


def height_png(height):
    low, high = float(height.min()), float(height.max())
    return np.round((height - low) / (high - low) * 65535).astype(np.uint16), low, high


def stats(height, masks, cell):
    land = masks["land"]
    top = np.unravel_index(np.argmax(np.where(land, height, -999)), height.shape)
    n = cv2.connectedComponents(land.astype(np.uint8))[0] - 1
    return dict(land_km2=round(float(land.sum()) * cell * cell / 1e6, 2), islands=int(n),
                peak_m=round(float(height[top]), 1), peak_px=[int(top[1]) // trace.UP, int(top[0]) // trace.UP],
                deepest_m=round(float(height.min()), 1))


def picture(cfg, maps):
    return cv2.imread(str(maps / cfg["source"]))


def region_masks(cfg, maps):
    if "masks" in cfg:
        return cfg["masks"](cfg)
    if "drawn" not in cfg:
        return trace.trace(picture(cfg, maps), cfg)
    source = cfg["drawn"].get("stamp_source")
    return drawn.masks(cfg, trace.trace(picture(source, maps), source) if source else None)


def run(cfg, maps, out):
    img = picture(cfg, maps) if "source" in cfg else None
    masks = region_masks(cfg, maps)
    height, cell = heights.build(masks, cfg)
    png, low, high = height_png(height)
    base = out / cfg["key"]
    np.save(f"{base}_height.npy", height)
    cv2.imwrite(f"{base}_height16.png", png)
    cv2.imwrite(f"{base}_surface.png", surface.paint(masks, height, cfg)[..., ::-1])
    if img is not None:
        cv2.imwrite(f"{base}_drape.png", img)
    cv2.imwrite(f"{base}_land.png", masks["land"].astype(np.uint8) * 255)
    size = [round(height.shape[1] * cell), round(height.shape[0] * cell)]
    meta = dict(title=cfg["title"], size_m=size, cell_m=cell, height_min=low, height_max=high,
                places=cfg["places"], source_px=[height.shape[1] // trace.UP, height.shape[0] // trace.UP], **stats(height, masks, cell))
    pathlib.Path(f"{base}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    print(cfg["title"], {k: meta[k] for k in ("size_m", "land_km2", "islands", "peak_m", "peak_px", "deepest_m")})


if __name__ == "__main__":
    maps_dir, out_dir = map(pathlib.Path, sys.argv[1:3])
    out_dir.mkdir(parents=True, exist_ok=True)
    for region in REGIONS:
        run(region, maps_dir, out_dir)

"""Packs the grass maps and the ground heights under them for the engine's grass.

ground.bin holds, for each field, its heights as 16-bit floats and then two bytes a sample for
how thick and how wild the grass is. ground.json says where each one starts.
"""
import json

import cv2
import numpy as np

import outer_ground

MAIN_STEP = 2          # the engine's ground mesh uses every second metre, so the grass does too
FAR = ("manor", "boca_grande", "marques")


def field(name, height, grass, centre, size):
    """One field, with its samples lined up on the height field's corners."""
    rows, cols = height.shape
    grass = cv2.resize(grass, (cols, rows), interpolation=cv2.INTER_AREA) if grass.shape[:2] != height.shape else grass
    return dict(name=name, at=[float(v) for v in centre], size=[float(v) for v in size], cols=cols, rows=rows), height.astype("<f2").tobytes(), np.dstack([grass[..., 2], grass[..., 1]]).tobytes()


def fields(out, key, height, size):
    main = height[::MAIN_STEP, ::MAIN_STEP]
    yield field("main", main, cv2.imread(str(out / f"{key}_grass.png")), (0, 0), size)
    far = [name for name in FAR if (out / f"{key}_grass_{name}.png").exists()]
    outer = outer_ground.Outer(height, size) if far else None
    for name in far:
        patch = outer[name]
        step = 2 if name == "manor" else 1
        yield field(name, patch["height"][::step, ::step], cv2.imread(str(out / f"{key}_grass_{name}.png")), patch["centre"], patch["size_m"])


def write(out, key, height, size, target):
    blob, index = bytearray(), []
    for info, heights, grass in fields(out, key, height, size):
        index.append(dict(info, heights=len(blob), grass=len(blob) + len(heights)))
        blob += heights + grass
    (target / "ground.bin").write_bytes(blob)
    (target / "ground.json").write_text(json.dumps(index, separators=(",", ":")))
    print("ground.bin", round(len(blob) / 1e6, 1), "MB")

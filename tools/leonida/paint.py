#!/usr/bin/env python3
"""The pictures laid over the ground of the white box: what covers it every four metres, and how far each spot is from a street every two."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import chart
import ground
import land
import streets
import terrain

FINE = 2          # metres to a texel of the street picture
FAR = 8.0          # metres from a street's edge at which the picture stops counting
WINDOW = 9          # texels each way that a step of street reaches
KERBED = ("motorway_link", "primary", "secondary", "tertiary", "residential", "unclassified")
WALK = 2.2          # metres of pavement beside a street in town
COLOUR = {land.SEA: (196, 184, 150), land.LAND: (190, 188, 170), land.SAND: (232, 216, 178), land.MARSH: (142, 158, 120), land.SCRUB: (150, 166, 122), land.LAWN: (158, 182, 122), land.TOWN: (200, 197, 186),
          land.FARM: (186, 184, 132), land.WATER: (118, 128, 110), land.PAVED: (186, 184, 178)}
DEEP = (96, 118, 112)          # the sea floor twelve metres down


def cover_picture(kinds, up):
    """Colours, first row in the south."""
    table = np.zeros((max(COLOUR) + 1, 3), np.float32)
    for kind, colour in COLOUR.items():
        table[kind] = colour
    picture = table[kinds]
    depth = np.clip(-up / 12.0, 0, 1)[..., None]
    picture = np.where((kinds == land.SEA)[..., None], picture + (np.array(DEEP, np.float32) - picture) * depth, picture)
    return np.stack([ndimage.gaussian_filter(picture[..., n], 0.8) for n in range(3)], -1).clip(0, 255).astype(np.uint8)


def shape():
    return (ground.NORTH - ground.SOUTH) // FINE, (ground.EAST - ground.WEST) // FINE


def distances(lines, up, lift=0.0):
    """Metres from the edge of the nearest street on the ground, less than nothing inside one."""
    out = np.full(shape(), FAR, np.float32)
    window = np.arange(-WINDOW, WINDOW + 1)
    dr, dc = (v.ravel() for v in np.meshgrid(window, window, indexing="ij"))
    for kind, points, height in lines:
        on = ~streets.raised(points, height, up, terrain.height_at)
        keep = on[:-1] & on[1:]
        a, b = points[:-1][keep], points[1:][keep]
        if not len(a):
            continue
        middle = (a + b) / 2
        row = ((middle[:, 1] - ground.SOUTH) // FINE).astype(int)[:, None] + dr
        col = ((middle[:, 0] - ground.WEST) // FINE).astype(int)[:, None] + dc
        x, y = ground.WEST + (col + 0.5) * FINE, ground.SOUTH + (row + 0.5) * FINE
        way = b - a
        share = np.clip(((x - a[:, [0]]) * way[:, [0]] + (y - a[:, [1]]) * way[:, [1]]) / np.maximum((way ** 2).sum(1), 1e-6)[:, None], 0, 1)
        away = np.hypot(x - a[:, [0]] - share * way[:, [0]], y - a[:, [1]] - share * way[:, [1]]) - chart.WIDTH[kind] / 2 - lift
        ok = (row >= 0) & (row < out.shape[0]) & (col >= 0) & (col < out.shape[1]) & (away < FAR)
        np.minimum.at(out, (row[ok], col[ok]), away[ok])
    return out


def paved(drawn, kinds, kerbs):
    """How much of each texel is paving: squares, boardwalks, car parks, and the pavements of town streets."""
    canvas = chart.Canvas(ground.WEST, ground.EAST, ground.SOUTH, ground.NORTH, FINE)
    for rings in drawn.squares() + [lines for _, lines in drawn.shapes("amenity", "parking") if lines]:
        if len(rings[0]) > 2:
            canvas.area(rings, 255, 0)
    town = np.repeat(np.repeat(kinds == land.TOWN, land.STEP // FINE, 0), land.STEP // FINE, 1)
    walk = np.clip((WALK - kerbs) * 0.5 + 0.5, 0, 1) * town
    return np.maximum(canvas.grid(), (walk * 255).astype(np.uint8))


def runways(drawn):
    """[(kind, points, height)] like streets, but as wide as each runway is."""
    found = []
    for notes, lines in drawn.shapes("aeroway", "runway"):
        for line in lines:
            if len(line) > 1:
                found.append((float(notes.get("width", 45)), line))
    return found


def add_runways(out, drawn):
    """Runways are painted like streets."""
    picture = Image.new("L", out.shape[::-1], 0)
    pen = ImageDraw.Draw(picture)
    for wide, line in runways(drawn):
        pen.line([tuple(p) for p in ((line - (ground.WEST, ground.SOUTH)) / FINE).tolist()], fill=1, width=round(wide / FINE))
    mask = np.array(picture) > 0
    if mask.any():
        rows, cols = np.flatnonzero(mask.any(1)), np.flatnonzero(mask.any(0))
        part = np.s_[max(rows[0] - 8, 0):rows[-1] + 9, max(cols[0] - 8, 0):cols[-1] + 9]
        inside, outside = ndimage.distance_transform_edt(mask[part]), ndimage.distance_transform_edt(~mask[part])
        out[part] = np.minimum(out[part], np.where(mask[part], 0.5 - inside, outside - 0.5) * FINE)
    return out


def street_picture(drawn, kinds, up, lines, rails):
    """Three layers: distance from a street, distance from a railway, paving. 128 is the edge and 16 a metre."""
    out = add_runways(distances(lines, up), drawn)
    kerbs = distances([line for line in lines if line[0] in KERBED], up)
    layers = [np.clip(128 + d * 16, 0, 255).astype(np.uint8) for d in (out, distances(rails, up))]
    return np.stack([*layers, paved(drawn, kinds, kerbs)], -1)

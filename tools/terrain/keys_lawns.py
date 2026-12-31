"""Green ground: lawns, verges and rough grass, painted into the ground picture and saved as a grass map.

The grass map says how thick the grass is and how tall, a metre to a pixel, which is what an
engine needs to fill in blades as you walk. Sand, roads, lots, drives, paved yards, runways and
buildings stay bare. Merryweather Key keeps the look it had.
"""
import cv2
import numpy as np

from heights import fractal

LAWN, RICH, DRY = (88, 126, 48), (62, 102, 38), (138, 148, 80)
# district: how much of the open ground is grass, how wild it is (0 mown, 1 waist high)
GREEN = {"Old Town": (.92, .22), "Villa Bahama": (.94, .24), "Midtown": (.94, .18), "New Town": (.92, .16), "Conch Cemetery": (1, .12), "Malady Square": (.85, .10), "Garrison Bight": (.9, .3),
         "The Harbor": (.58, .55), "Livestock Island": (.80, .45), "Coast Guard Station": (.62, .12), "Fleming Navy Key": (.85, .6), "The Breakwater": (.8, .6), "Fort Zachary": (.95, .55),
         "Cayo Hueso International": (.96, .10), "Salt Ponds": (.95, .85), "Smothers Beach": (.9, .45), "South Beach": (.9, .4), "Manatee Key": (.95, .75), "Sailor Key": (.95, .8), "Pelican Key": (.95, .8),
         "Wreckers Key": (.9, .85), "Sandbar Keys": (.75, .6), "Merryweather Key": (0, 0), "Manatee Grove": (0, 0)}
ELSEWHERE = (.85, .45)


class Sheet:
    """A height field with a place in the world, and shapes drawn on it."""

    def __init__(self, height, centre, size):
        self.height, self.centre, self.size, self.shape = height, centre, size, height.shape

    def pixels(self, points):
        pts = np.array(points, float)[:, :2]
        cols = ((pts[:, 0] - self.centre[0]) / self.size[0] + .5) * (self.shape[1] - 1)
        rows = (.5 - (pts[:, 1] - self.centre[1]) / self.size[1]) * (self.shape[0] - 1)
        return np.round(np.stack([cols, rows], 1) * 16).astype(np.int32)

    def fill(self, mask, points, value=1):
        cv2.fillPoly(mask, [self.pixels(points)], value, cv2.LINE_8, 4)

    def stroke(self, mask, points, wide):
        cv2.polylines(mask, [self.pixels(points)], False, 1, max(1, round(wide * self.shape[1] / self.size[0])), cv2.LINE_8, 4)

    def area(self, mask, shape, value=1):
        """A shapely shape, holes and all."""
        for part in sorted(getattr(shape, "geoms", [shape]), key=lambda g: -g.area):
            if part.geom_type == "Polygon" and part.area > .5:
                self.fill(mask, part.exterior.coords, value)
                for hole in part.interiors:
                    self.fill(mask, hole.coords, 0)


def footprint(item, grow=.4):
    a, (x, y, _) = np.radians(item["heading"]), item["pos"]
    w, d = item["size"][0] / 2 + grow, item["size"][1] / 2 + grow
    return [(x + np.cos(a) * u + np.sin(a) * v, y - np.sin(a) * u + np.cos(a) * v) for u, v in ((-w, -d), (w, -d), (w, d), (-w, d))]


def covered(data):
    """Outlines of parking lots, paving and buildings."""
    for lot in data["lots"]:
        yield footprint(dict(heading=lot["heading"], pos=(lot["x"], lot["y"], 0), size=(lot["w"], lot["d"])))
    for kind, laid in data["ground"]:
        yield from laid if kind != "lawn" else ()
    for item in data["objects"]:
        if item["type"] not in NOT_SOLID:
            yield footprint(item)


def bare(sheet, data, roads=None, paved=None):
    """Everything on the ground that isn't grass."""
    mask = np.zeros(sheet.shape, np.uint8)
    for shape in (roads, paved):
        if shape is not None and not shape.is_empty:
            sheet.area(mask, shape.buffer(.3))
    for shape in covered(data):
        sheet.fill(mask, shape)
    for line in data["drives"] + data["paths"]:
        sheet.stroke(mask, line["pts"], line["width"])
    return mask > 0


NOT_SOLID = {"moat", "mile_pier", "grow_room"}


def sandy(picture):
    """How much of each pixel is beach, read from the colour already there."""
    red, blue = picture[..., 0].astype(np.float32), picture[..., 2].astype(np.float32)
    return np.clip((red - blue - 40) / 16, 0, 1) * np.clip((red - 186) / 16, 0, 1)


def by_district(sheet, districts):
    thick, wild = np.full(sheet.shape, ELSEWHERE[0], np.float32), np.full(sheet.shape, ELSEWHERE[1], np.float32)
    for name, shape in districts.items():
        mask = np.zeros(sheet.shape, np.uint8)
        sheet.area(mask, shape)
        thick[mask > 0], wild[mask > 0] = GREEN.get(name, ELSEWHERE)
    return cv2.GaussianBlur(thick, (0, 0), 4) * (thick > 0), cv2.GaussianBlur(wild, (0, 0), 4)


def turf(sheet, thick, wild, blocked, sand):
    """Thickness and wildness with worn patches, thinning toward the sand and hard edges at paving."""
    patches = fractal(sheet.shape, 91, first=60, octaves=4)
    worn = np.clip(1.75 + patches * 2.1 - (1 - thick) * 2.4, 0, 1)
    grass = thick * worn * (1 - sand) * (sheet.height > .35) * ~blocked
    return cv2.GaussianBlur(grass.astype(np.float32), (0, 0), .7), np.clip(wild + patches * .25, 0, 1)


def paint(picture, grass, wild):
    """Greens the picture: rich where it is mown and watered, drier where it runs wild."""
    detail, broad = fractal(grass.shape, 92, first=160, octaves=3), fractal(grass.shape, 93, first=22, octaves=3)
    green = np.empty(picture.shape, np.float32)
    green[:] = LAWN
    for colour, weight in ((RICH, .42 + broad * 1.3), (DRY, wild * .55 - .12 - broad * .8 + detail * .3)):
        w = np.clip(weight, 0, 1)[..., None]
        green = green * (1 - w) + np.array(colour, np.float32) * w
    green *= (1 + detail * .16)[..., None]
    w = np.clip(grass * 1.12, 0, 1)[..., None]
    return np.clip(picture * (1 - w) + green * w, 0, 255).astype(np.uint8)


def save(path, grass, wild):
    """Red holds how thick, green how wild."""
    out = np.zeros(grass.shape + (3,), np.uint8)
    out[..., 2], out[..., 1] = np.round(np.clip(grass, 0, 1) * 255), np.round(wild * 255)
    cv2.imwrite(str(path), out)


def main_island(island, data, base):
    sheet = Sheet(island.height, (0, 0), island.size)
    picture = cv2.imread(f"{base}_surface.png")[..., ::-1]
    thick, wild = by_district(sheet, island.districts)
    grass, wild = turf(sheet, thick, wild, bare(sheet, data, island.roads, island.paved), sandy(picture))
    cv2.imwrite(f"{base}_ground.png", paint(picture, grass, wild)[..., ::-1])
    save(f"{base}_grass.png", grass, wild)
    return float(grass.sum()) * island.size[0] * island.size[1] / grass.size


def far_keys(island, data, base):
    """The hacienda's mown lawns, and long grass inland on the two far keys."""
    for key, thick, wild in (("manor", .95, .06), ("boca_grande", .85, .8), ("marques", .8, .85)):
        patch = island.outer[key]
        sheet = Sheet(patch["height"], patch["centre"], patch["size_m"])
        near = dict(data, lots=[], drives=[], paths=[], objects=[i for i in data["objects"] if i["pos"][0] < -1900])
        inland = np.clip((patch["height"] - (2.2 if key == "manor" else .7)) / .15, 0, 1)
        full = np.ones(sheet.shape, np.float32)
        grass, rough = turf(sheet, full * thick, full * wild, bare(sheet, near), 1 - inland)
        save(f"{base}_grass_{key}.png", grass, rough)


def run(island, out, data):
    """Writes <key>_ground.png, the greener picture, and the grass maps. Returns hectares of grass on the main map."""
    base = out / island.cfg["key"]
    far_keys(island, data, base)
    return round(main_island(island, data, base) / 10000)

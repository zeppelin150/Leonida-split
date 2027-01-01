"""Pictures of finished models in a second or two on one core, without Blender and without waiting for a turn.

Made for looking at shape, paint and wear while you work. Sun, shadows and the light of the sky are there; light thrown from wall to wall is only guessed at.
The back of a one-sided face is painted magenta, because in the game it is a hole. Needs numba and Pillow in an ordinary Python; forge.py quick finds it.
At night it has the walkthrough's moon, lamps and lit rooms instead of the sun.
"""
import ctypes
import json
import math
import os
import pathlib
import sys
import time

import numpy as np
from PIL import Image

from . import glb, heaven, paint, raster, views
from .places import READY, TEXTURES
from .quickly import FILM

SUN, STRENGTH, WARM = (46, 52), 5.2, (1, .93, .82)          # the same afternoon as in render.py
DOMES, TWICE = 96, 2
GUESS = (1., .5, .7, .03)          # how much of the sky's light arrives, what the ground throws up in the shade and in the open, and what is everywhere
BARE, SEA = (.3, .27, .2), (.03, .12, .13)
MOON, DARK, DIM = (.8, 1.04, 1.68), (.14, .185, .31), (.1, .09, .14)          # after dark: the moon, the light that is everywhere, what is left of the sky's colours
ROOMS = {"atlas_rooms": (.94, 1., .7, .4), "atlas_halls": (2., .84, .75, .62)}          # from which number on a television is on, and the colour of the lamps
OPEN = {"atlas_rooms": (.17, .165, .15), "atlas_halls": (.8, .75, .63)}          # by day: what other windows let into a room, and the lamps of a shop
LAMPS, LAMP = 40, 1.41          # how many lamps count, the nearest first, and how strong one of them is
ALPHA = {"MASK": raster.MASK, "BLEND": raster.BLEND}


class Album:
    """All pictures, each followed by its smaller copies. They are made ready once, kept on disk, and only borrowed from there."""

    def __init__(self):
        self.pieces, self.names = [], {}

    def add(self, folder, uri, shrink):
        if uri not in self.names:
            self.names[uri] = len(self.names)
            self.pieces.append(self.ready(folder, uri, shrink))
        return self.names[uri]

    def ready(self, folder, uri, shrink):
        """A picture and its smaller copies in one row of bytes. The first sixteen hold its width and height."""
        path = pathlib.Path(folder, uri)
        path = path if path.exists() else TEXTURES / path.name
        kept = READY / f"{path.stem}_{path.suffix[1:]}{shrink}.npy"
        if not kept.exists() or kept.stat().st_mtime < path.stat().st_mtime:
            kept.parent.mkdir(parents=True, exist_ok=True)
            part = kept.with_name(f"{os.getpid()}{kept.name}")
            np.save(part, self.smaller(self.open(path, shrink)))
            os.replace(part, kept)          # somebody else may be making the same one
        return np.load(kept, mmap_mode="r")

    @staticmethod
    def open(path, shrink):
        """The picture at a half or a quarter of its size: nobody can see more in a picture this big."""
        img = Image.open(path)
        wide = img.width // shrink
        img.draft(img.mode, (wide, img.height // shrink))          # a jpeg can be read at half size in half the time
        left = max(1, img.width // max(wide, 1))
        img = img.convert("RGBA")
        return np.asarray(img.reduce(left) if left > 1 else img)

    @staticmethod
    def smaller(px):
        row = [np.array(px.shape[1::-1], np.int64).view(np.uint8), px.reshape(-1)]
        while min(px.shape[:2]) > 1:
            px = (px[::2, ::2].astype(np.uint16) + px[1::2, ::2] + px[::2, 1::2] + px[1::2, 1::2] + 2 >> 2).astype(np.uint8)
            row.append(px.reshape(-1))
        return np.concatenate(row)

    def closed(self):
        """One array that reaches from the first picture in memory to the last, and where in it each copy of each picture begins."""
        pieces = self.pieces or [self.smaller(np.zeros((1, 1, 4), np.uint8))]
        self.pieces = pieces
        low, high = min(v.ctypes.data for v in pieces), max(v.ctypes.data + v.nbytes for v in pieces)
        at, size = np.zeros((len(pieces), 14), np.int64), np.ones((len(pieces), 3), np.int64)
        for k, row in enumerate(pieces):
            wide, high_ = row[:16].view(np.int64)
            many = int(math.log2(min(wide, high_))) + 1
            steps = [4 * (wide >> j) * (high_ >> j) for j in range(many - 1)]
            at[k] = row.ctypes.data - low + 16 + np.cumsum([0, *steps, *[0] * (14 - many)])
            size[k] = wide, high_, many
        return np.ctypeslib.as_array((ctypes.c_uint8 * (high - low)).from_address(low)), at, size


def stuff(album, doc, spec, folder, clay):
    """One material as a row of numbers for raster.py."""
    pbr, row = spec["pbrMetallicRoughness"], np.zeros(raster.GLOW + 3)
    row[:3] = -1
    if "baseColorTexture" in pbr and not clay:
        uri = lambda ref: doc["images"][doc["textures"][ref["index"]]["source"]]["uri"]
        row[raster.BASE] = album.add(folder, uri(pbr["baseColorTexture"]), 2)
        row[raster.PACKED] = album.add(folder, uri(pbr["metallicRoughnessTexture"]), 4)
        row[raster.BUMPS] = album.add(folder, uri(spec["normalTexture"]), 4)
        row[raster.BUMP] = spec["normalTexture"].get("scale", 1)
    row[raster.METAL], row[raster.ROUGH] = pbr.get("metallicFactor", 1), pbr.get("roughnessFactor", 1)
    row[raster.ALPHA], row[raster.TWO] = 0 if clay else ALPHA.get(spec.get("alphaMode"), 0), bool(spec.get("doubleSided"))
    return row


def glow(spec, at, night):
    """The end of such a row, from SHINES on: how a stuff at this place shines, and in what colour. Neon and screens have theirs in their corners."""
    name, tube = spec["name"], spec["name"] in ("neon", "led")
    hue = np.ones(3) if tube else np.array(spec.get("emissiveFactor", (0, 0, 0)))
    if not night:
        return raster.OWN if tube or name in OPEN else 0, 0, 0, *OPEN.get(name, hue * views.DAYLIT.get(name, 1.))
    if name in ROOMS:
        return raster.ROOM, math.sin(at[0] * 12.9898 - at[1] * 78.233) * 437.585, *ROOMS[name]
    return raster.OWN, 0, 0, *(np.array((1., .82, .58)) if name == "leaded" else hue) * views.NIGHTLY.get(name, 5.5)


def hung(doc, at, spin):
    """A file's lamps as rows for paint.py: where they hang, how far they reach, and how strong they are in red, green and blue."""
    rows = np.reshape(doc["nodes"][0].get("extras", {}).get("lamps", []), (-1, 7)).astype(float)
    return np.column_stack([(rows[:, [0, 2, 1]] * (1, -1, 1)) @ spin + at, 5 + 2.5 * rows[:, 3], rows[:, 4:] * rows[:, 3:4] * LAMP])


def gather(files, clay=False, night=False):
    """Every part of every file in one pile. files are (path, place, turn). Also the box round the first one, and the lamps of all."""
    album, rows, out, first, box, lamps = Album(), [], [[] for _ in range(6)], 0, None, []
    for path, at, turn in files:
        doc, parts = glb.load(path)
        a = math.radians(turn)
        spin = np.array([(math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)])
        lamps.append(hung(doc, at, spin) if night else np.zeros((0, 7)))
        for spec, p, n, uv, tint, t in parts:
            part = (p @ spin + at).astype(np.float32), (n @ spin).astype(np.float32), uv, np.full_like(tint, .6) if clay else tint, t + first, np.full(len(t), len(rows))
            out = [pile + [v] for pile, v in zip(out, part)]
            rows.append(stuff(album, doc, spec, os.path.dirname(os.path.abspath(path)), clay))
            rows[-1][raster.SHINES:] = glow(spec, at, night)
            first += len(p)
        box = box or _box(out[0])
    return [np.concatenate(v) for v in out], np.array(rows), album, box, np.concatenate(lamps)


def _box(piles):
    """The lowest and the highest corner of several piles of points."""
    return np.min([v.min(0) for v in piles], 0), np.max([v.max(0) for v in piles], 0)


def grain(p, uv, t):
    """Which way each triangle's picture runs: along its width, and up it."""
    e, f = p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]
    a, b = uv[t[:, 1]] - uv[t[:, 0]], uv[t[:, 2]] - uv[t[:, 0]]
    area = a[:, :1] * b[:, 1:] - a[:, 1:] * b[:, :1]
    way = np.where(area < 0, -1., 1.)
    along, down = (e * b[:, 1:] - f * a[:, 1:]) * way, (f * a[:, :1] - e * b[:, :1]) * way
    return [v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-20) for v in (along, -down)]


def frame_of(d, p, side):
    """A flat map of everything as seen from far away along d: two rows that give the dot, one that gives the height, and the size of a dot."""
    right = np.cross((0., 1, 0) if abs(d[2]) > .99 else (0, 0, 1.), d)
    right /= np.linalg.norm(right)
    rows = np.array([right, np.cross(right, d), d])
    x0, y0, x1, y1 = raster.reach(p, rows)
    scale = (side - 4) / max(x1 - x0, y1 - y0, 1e-3)
    return np.array([[*(rows[0] * scale), 2 - x0 * scale], [*(rows[1] * scale), 2 - y0 * scale], [*rows[2], 0.], [1 / scale, 0, 0, 0]])


class Lit:
    """The scene with its light worked out, ready to be looked at from anywhere."""

    def __init__(self, files, clay=False, night=False):
        (p, n, uv, tint, t, which), rows, self.album, self.box, lamps = gather(files, clay, night)
        self.night = night
        px, at, size = self.album.closed()
        self.kinds, self.film = rows[which, raster.ALPHA], np.load(FILM)
        along, up = grain(p, uv, t)
        a, b = math.radians(SUN[1]), math.radians(SUN[0])
        sun = np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)])
        k = np.arange(DOMES) + .5
        z, turn = k / DOMES, k * math.pi * (3 - math.sqrt(5))
        ways = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], -1)
        sky = np.tile(DARK, (DOMES, 1)) if night else views.gives(np.array([paint.sky(v) for v in z]))
        light = np.array(MOON) if night else np.array(WARM) * STRENGTH
        ground = np.array(BARE) * (light * sun[2] / math.pi + (sky * z[:, None]).sum(0) * 2 / DOMES)
        big = float(np.linalg.norm(np.ptp(p, 0))) > 32
        side, sunside = (400, 4096) if big else (224, 2048)
        frames = np.array([frame_of(d, p, side) for d in ways])
        corners = np.concatenate([p, n, uv, tint], 1, dtype=np.float32)[t]          # all about one triangle side by side: fetching it is most of the work
        self.scene = raster.Scene(p, uv, tint, t, p[t], corners, which, along, up, rows, px, at, size, light, np.zeros(3), sun,
                                  np.full((1, sunside, sunside), -1e9, np.float32), frame_of(sun, p, sunside)[None], np.full((DOMES, side, side), -1e9, np.float32), frames,
                                  np.concatenate([ways, sky], 1), ground, np.array(GUESS), lamps, np.array(DIM) if night else np.ones(3), np.zeros((3, 3)), 0., False)
        self.shadows()

    def shadows(self):
        """How near to the sun, and to each part of the sky, the first thing is. Leaves let some of the sky through."""
        s, solid = self.scene, self.kinds != raster.BLEND
        flat, two = s.places.transpose(1, 2, 0).reshape(9, -1).copy(), s.stuffs[s.stuff, raster.TWO] > 0
        thick = solid & ((self.kinds != raster.MASK) | (np.arange(len(solid)) % 2 == 1))
        for frame, out, cut, those in ((s.sun_frame[0], s.sun_map[0], True, solid), *((f, out, False, thick) for f, out in zip(s.dome_frames, s.domes))):
            hit = those.copy()
            raster.touching(flat, frame.astype(np.float32), len(out), two, hit)
            raster.heights(s, frame, hit, cut, out)

    def take(self, view, size, water=None, dug=False, holes=True):
        """One picture as an array, red, green and blue from 0 to 1."""
        wide, tall = size[0] * TWICE, size[1] * TWICE
        low, high = self.box
        level = 0. if water is None else water
        eye, rows, lens = views.place(np.maximum(low, (-1e9, -1e9, level - (.3 if water is None else .5))), high, view, wide, tall)
        f = wide * lens / 36
        rays = np.stack([rows[0] / f, -rows[1] / f, -rows[2] - rows[0] * wide / 2 / f + rows[1] * tall / 2 / f], -1)
        s = self.scene._replace(eye=eye, lamps=self.nearest(eye), rays=rays, level=float(level), sea=water is not None)
        x, y, z = ((self.scene.p - eye) @ rows.T).T
        q = np.stack([wide / 2 * -z + f * x, tall / 2 * -z - f * y, -z], -1)
        deep, who, out = np.zeros((tall, wide), np.float32), np.full((tall, wide), -1, np.int32), np.zeros((tall, wide, 3), np.float32)
        raster.see(s, q, self.levels(q), deep, who)
        paint.beyond(s, np.array([low[0], low[1], high[0], high[1]]) if dug else np.zeros(4), deep, who)
        spots, asked, found = (np.zeros((sheets, size[1], size[0]), np.float32) for sheets in (6, 5, 5))
        line, row, free, face, sums = (np.zeros(shape, np.float32) for shape in ((17, size[0]), size[0], size[0], size[0], (4, size[0])))
        paint.survey(s, q, who, spots)
        heaven.asked(s, spots, asked, line, free, face, sums)
        heaven.shared(asked, spots, found, row)
        paint.fill(s, q, who, found, spots, out, holes)
        glass = np.flatnonzero(self.kinds == raster.BLEND)
        paint.glaze(s, q, glass[np.argsort(-q[s.t[glass], 2].mean(1))], deep, found, spots, out)
        small = paint.gathered(out)
        return self.print(haloed(small), False, self.film, -.35) if self.night else self.print(small, isinstance(view, dict), self.film)

    def nearest(self, eye):
        lamps = self.scene.lamps
        return lamps[np.argsort(np.linalg.norm(lamps[:, :3] - eye, axis=1))[:LAMPS]]

    def levels(self, q):
        """Which smaller copy of its picture each cut-out is tested against."""
        s, out = self.scene, np.zeros(len(self.kinds), np.int64)
        k = np.flatnonzero(self.kinds == raster.MASK)
        if len(k):
            area = lambda a: np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]))
            size = s.size[s.stuffs[s.stuff[k], raster.BASE].astype(int)]
            dots = area(s.uv[s.t[k]]) * size[:, 0] * size[:, 1]
            near = q[s.t[k]]
            seen = area(near[:, :, :2] / np.maximum(near[:, :, 2:], raster.NEAR))
            out[k] = np.clip(.5 * np.log2(np.maximum(dots, 1e-9) / np.maximum(seen, 1e-3)), 0, size[:, 2] - 3).astype(int)
        return out

    @staticmethod
    def print(out, inside, film, stops=.4, want=.4):
        """Scene light to a picture. Seen with a person's eyes it is made as bright as they would get used to."""
        for _ in range(4 if inside else 0):
            part = out[::4, ::4].copy()
            paint.develop(part, 2. ** stops, film)
            bright = float(np.clip(part, 0, 1).mean())
            if abs(bright - want) < .04:
                break
            stops = min(4.5, max(-.5, stops + 2. * math.log2(want / max(bright, .03))))
        paint.develop(out, 2. ** stops, film)
        return np.clip(out, 0, 1)


def haloed(out):
    """A glow round whatever is brighter than the film can show, as the eye and the walkthrough have it."""
    high, wide = out.shape[:2]
    far = (np.fft.fftfreq(high)[:, None] ** 2 + np.fft.rfftfreq(wide) ** 2) * -2 * math.pi ** 2 * wide ** 2
    soft = sum(f * np.exp(far * reach ** 2) for f, reach in ((.3, .006), (.2, .025)))
    return out + np.fft.irfft2(np.fft.rfft2(np.clip(out - 1, 0, 5), axes=(0, 1)) * soft[..., None], (high, wide), axes=(0, 1)).clip(0).astype(np.float32)


def shoot(path, out, wanted, size, others=(), water=None, dug=False, clay=False, holes=True, night=False):
    """Pictures of one file, called out_hero_q.jpg and so on, or out_hero_night_q.jpg."""
    lit, names = Lit([(path, (0., 0, 0), 0.), *others], clay, night), []
    for k, view in enumerate(wanted):
        name = f"{out}_{views.called(view, k)}{'_night' * night}_q.jpg"
        Image.fromarray((lit.take(view, size, water, dug, holes) * 255 + .5).astype(np.uint8)).save(name, quality=92)
        names.append(name)
    return names


def main(job):
    wanted = [views.read(v) if isinstance(v, str) else v if isinstance(v, dict) else tuple(v) for v in job["views"]]
    for path, out in job["files"]:
        began = time.time()
        names = shoot(path, out, wanted, job["size"], [(p, tuple(at), turn) for p, at, turn in job["others"]], job["water"], job["dug"], job["clay"], job["holes"], job["night"])
        print("\n".join(names), f"\n    {time.time() - began:.1f} s", flush=True)


if __name__ == "__main__":
    main(json.loads(sys.argv[1]))

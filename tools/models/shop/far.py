"""The plain version of a model, for when it is far off: one piece in one material, with its looks in its corners.

Close by, a furnished house takes some thirty goes to draw, one for each stuff. From a hundred metres away nobody can tell the stuffs apart, only their
average colours. So everything solid is thrown into one heap here, each corner takes the colour its picture has around that spot, and what is thinner
than a finger disappears. The walkthrough changes over to it by itself.
"""
import os

import numpy as np

from .places import BUILD, TEXTURES
from .stuffs import look

ALWAYS = {"atlas_rooms", "atlas_halls", "atlas_leaves", "leaded", "water"}          # these are themselves from any distance, and so is all that glows
BIG = 6.          # square metres of a cut-out that would be missed: rust on a roof, a painted wall
FEW = 5           # a model with no more stuffs than this is cheap as it is
CELL = .06        # corners closer together than this become one: less than a dot of a large screen, from where it is first seen


def plain(parts):
    """parts are (stuff, points, normals, uv, colours, triangles). Gives the numbers of those that stay as they are, and the rest as points, normals,
    looks and triangles. None if it isn't worth it. Looks are four bytes: the colour as a screen counts, then roughness and metal in half a byte each."""
    stays = [k for k, part in enumerate(parts) if _stays(part[0], part[1], part[5])]
    rest = [part for k, part in enumerate(parts) if k not in stays and not look(part[0])["alpha"]]
    if len(parts) <= FEW or not rest:
        return None
    p, n, v, t = thin(*_heap(rest), CELL)
    v = np.clip(v, 0, 1)
    c = np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055)
    return stays, p, n, np.stack([*np.round(c[:, :3].T * 255), np.round(v[:, 3] * 15) * 16 + np.round(v[:, 4] * 15)], 1).astype(np.uint8), t


def _stays(name, p, t):
    s = look(name)
    return name in ALWAYS or bool(s["glow"]) or s["alpha"] == "MASK" and _area(p, t) > BIG


def _heap(parts):
    first = np.cumsum([0] + [len(part[1]) for part in parts])
    p, n, v = (np.concatenate(v) for v in zip(*((p, n, np.pad(c[:, :3], ((0, 0), (0, 2)), constant_values=1) * tone(name, uv)) for name, p, n, uv, c, _ in parts)))
    return p, n, v, np.concatenate([part[5] + f for part, f in zip(parts, first)])


def _area(p, t):
    return float(np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1).sum()) / 2


def tone(name, uv):
    """Colour, roughness and metal as a stuff has them on average, or near each spot where its picture is a sheet of many things."""
    s = look(name)
    if not s["pic"]:
        return np.array([1, 1, 1, s["rough"], s["metal"]])
    small = thumb(s["pic"])[..., :5] * (1, 1, 1, s["rough"], s["metal"])
    if not name.startswith("atlas"):
        return small.mean((0, 1))
    high, wide = small.shape[:2]
    return small[np.clip((uv[:, 1] * high).astype(int), 0, high - 1), np.clip((uv[:, 0] * wide).astype(int), 0, wide - 1)]


def thumb(pic):
    """A picture set made small, its bottom row first: colour as amounts of light, roughness, metal, cover. Made once and kept."""
    file = next(f for f in (TEXTURES / f"{pic}_c.jpg", TEXTURES / f"{pic}_c.png") if f.exists())
    kept = BUILD / "thumbs" / f"{pic}_6.npy"
    if not kept.exists() or kept.stat().st_mtime < file.stat().st_mtime:
        c = _small(file)
        o = _small(TEXTURES / f"{pic}_o.jpg", *c.shape[1::-1])
        kept.parent.mkdir(parents=True, exist_ok=True)
        part = kept.with_name(f"{os.getpid()}{pic}.npy")
        light = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
        np.save(part, np.concatenate([light[..., :3], o[..., 1:3], c[..., 3:]], -1))
        os.replace(part, kept)          # somebody else may be making the same one
    return np.load(kept)


def _small(file, wide=256, high=0):
    import bpy
    image = bpy.data.images.load(str(file))
    high = high or max(1, round(image.size[1] * wide / image.size[0]))
    image.scale(wide, high)
    v = np.empty(wide * high * 4, np.float32)
    image.pixels.foreach_get(v)
    bpy.data.images.remove(image)
    return v.reshape(high, wide, 4)


def thin(p, n, c, t, cell):
    """Draws corners that lie close together into one. Those that face different ways share the place but keep a normal and a colour each, so edges stay sharp."""
    _, spot = np.unique(np.floor(p / cell).astype(np.int64), axis=0, return_inverse=True)
    spot = spot.reshape(-1)
    key = np.concatenate([spot[:, None], np.round(n * 1.6).astype(np.int64)], 1)
    _, one, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    back = back.reshape(-1)
    def mean(v, which, count):
        return np.stack([np.bincount(which, v[:, k], count) for k in range(v.shape[1])], 1) / np.bincount(which, minlength=count)[:, None]

    normals = mean(n, back, len(one))
    t = back[t]
    at = spot[one][t]
    t = t[(at[:, 0] != at[:, 1]) & (at[:, 1] != at[:, 2]) & (at[:, 2] != at[:, 0])]
    t = t[np.unique(np.sort(t, 1), axis=0, return_index=True)[1]]
    used, t = np.unique(t, return_inverse=True)
    return (mean(p, spot, spot.max() + 1)[spot[one]][used], (normals / np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9))[used],
            mean(c, back, len(one))[used], t.reshape(-1, 3))

"""Fetching, reading, evening out and saving pictures. Needs Pillow and scipy besides numpy.

A set is three pictures: _c colour (a .png if it has clear parts), _n bumps (OpenGL way up), _o hollows, roughness and metal in red, green, blue.
Scans come from ambientCG and Poly Haven, both CC0. A name with a capital is from ambientCG, the rest from Poly Haven.
"""
import json
import subprocess
import zipfile

import numpy as np

from shop.places import SCANS as RAW
from shop.places import TEXTURES as OUT

EYE = np.array([.2126, .7152, .0722])


def curl(url, out):
    subprocess.run(["curl", "-sS", "-L", "-f", "--retry", "3", "-A", "texture-fetch/1.0", "-m", "240", "-o", str(out), url], check=True)


def fetch(name, size="2K"):
    """The folder holding one scan, downloaded if need be."""
    d = RAW / name
    if (d / "done").exists():
        return d
    d.mkdir(parents=True, exist_ok=True)
    if name[0].isupper():
        curl(f"https://ambientcg.com/get?file={name}_{size}-JPG.zip", d / "a.zip")
        with zipfile.ZipFile(d / "a.zip") as z:
            for inside in z.namelist():
                if inside.lower().endswith((".jpg", ".png")) and "/" not in inside and ".." not in inside:
                    (d / inside).write_bytes(z.read(inside))
        (d / "a.zip").unlink()
    else:
        curl(f"https://api.polyhaven.com/files/{name}", d / "files.json")
        doc = json.loads((d / "files.json").read_text())
        for key, short in (("Diffuse", "color"), ("nor_gl", "normal"), ("arm", "arm"), ("Displacement", "height")):
            if key in doc:
                curl(doc[key][size.lower()]["jpg"]["url"], d / f"{name}_{short}.jpg")
    (d / "done").touch()
    return d


# reading ------------------------------------------------------------------------------------------------------

def read(path, size=None, colour=False):
    from PIL import Image
    img = Image.open(path)
    img = img.convert("L" if img.mode in ("L", "I;16", "I") and not colour else "RGB")
    if size and img.size != (size, size):
        img = img.resize((size, size), Image.LANCZOS)
    return np.asarray(img, np.float32) / 255


def one(name, what, size):
    """One map of a scan as an array, or None. what: Color, NormalGL, Roughness, AmbientOcclusion, Metalness, Displacement, Opacity."""
    d = fetch(name)
    if name[0].isupper():
        found = sorted(d.glob(f"*_{what}.*"))
        return read(found[0], size, what == "Color") if found else None
    short = dict(Color="color", NormalGL="normal", Displacement="height").get(what)
    if short:
        path = d / f"{name}_{short}.jpg"
        return read(path, size) if path.exists() else None
    layer = dict(AmbientOcclusion=0, Roughness=1, Metalness=2).get(what)
    return None if layer is None else read(d / f"{name}_arm.jpg", size)[..., layer]


def light(c):
    return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)


def eye(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def soften(a, r):
    """A blur that wraps round the edges, so the picture still tiles."""
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a, [r, r] + [0] * (a.ndim - 2), mode="wrap")


def spread(a):
    """Values replaced by their rank, 0 to 1: then a cut at x leaves 1 - x of the picture."""
    order = np.empty(a.size, np.float32)
    order[np.argsort(a.ravel(), kind="stable")] = np.linspace(0, 1, a.size, dtype=np.float32)
    return order.reshape(a.shape)


# changing -----------------------------------------------------------------------------------------------------

def even(c, how):
    """Takes out light and dark blotches bigger than a sixth of the picture, which would show the tiling."""
    lum = c @ EYE.astype(np.float32)
    slow = soften(lum, c.shape[0] / 7)
    return c * (1 - how + how * float(lum.mean()) / np.maximum(slow, 1e-3))[..., None]


def neutral(c, mean=.8, contrast=1., flat=.7, hue=.0):
    """A grey picture bright enough to be tinted. hue keeps some of the scan's own colour."""
    c = even(light(c), flat)
    lum = (c @ EYE.astype(np.float32))[..., None]
    own = c / np.maximum(lum, 1e-3)
    own /= own.reshape(-1, 3).mean(0)
    rel = np.maximum(lum / lum.mean(), 1e-3) ** contrast
    return eye(np.clip(rel * mean / rel.mean(), 0, 1) * (1 - hue + hue * own))


def natural(c, lift=1., grey=0., flat=.5, warm=(1, 1, 1), calm=0.):
    """The scan's own colour, evened out. lift brightens, grey takes colour away, warm shifts what is left, calm takes contrast away."""
    c = even(light(c), flat) * lift
    lum = (c @ EYE.astype(np.float32))[..., None]
    c = (c * (1 - grey) + lum * grey) * np.array(warm, np.float32)
    return eye(c * (1 - calm) + c.reshape(-1, 3).mean(0) * calm)


def packed(name, size, rough=None, metal=None, ao=1.):
    """Shade, roughness and metal in one picture. rough stretches the scan's roughness between two values; metal overrules the scan's."""
    a, r, m = (_grey(name, k, size, blank) for k, blank in (("AmbientOcclusion", 1.), ("Roughness", .7), ("Metalness", 0.)))
    if rough:
        r = np.clip(rough[0] + (r - r.min()) / max(float(np.ptp(r)), 1e-3) * (rough[1] - rough[0]), 0, 1)
    if metal is not None:
        m = np.full((size, size), metal, np.float32)
    return np.stack([1 - (1 - a) * ao, r, m], -1)


def _grey(name, kind, size, blank):
    """One of a scan's grey pictures, or an even one where it has none."""
    got = one(name, kind, size)
    if got is None:
        return np.full((size, size), blank, np.float32)
    return got if got.ndim == 2 else got[..., 0]


def save(name, c=None, n=None, o=None, clear=None, quality=91):
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    byte = lambda a: np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)
    if clear is not None:
        Image.fromarray(np.dstack([byte(c), byte(clear)]), "RGBA").save(OUT / f"{name}_c.png", optimize=True)
    elif c is not None:
        Image.fromarray(byte(c)).save(OUT / f"{name}_c.jpg", quality=quality, subsampling=0)
    if n is not None:
        Image.fromarray(byte(n)).save(OUT / f"{name}_n.jpg", quality=quality, subsampling=0)
    if o is not None:
        Image.fromarray(byte(o)).save(OUT / f"{name}_o.jpg", quality=86)


def turned(a, quarter):
    return np.rot90(a, quarter).copy() if a is not None else None


def turned_bumps(n, quarter):
    """Bumps turned with the picture: their own directions have to turn too."""
    for _ in range(quarter % 4):
        n = np.rot90(n).copy()
        n = np.stack([1 - n[..., 1], n[..., 0], n[..., 2]], -1)
    return n

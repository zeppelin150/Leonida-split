"""Where a model's lamps hang and what colour they give, so that the walkthrough can have the nearest ones really light what is round them after dark."""
import numpy as np

from .stuffs import look

NEAR = 2.2          # glowing things closer together than this many metres give one light between them
BULB = .02          # square metres of glowing glass that count as one porch lamp
FAINT, BRIGHT = .35, 3.          # one bulb of a string, and a tube across a shop front


def lamps(parts):
    """[x, y, z, strength, red, green, blue] for every light, z up, strongest first. parts are (stuff, points, normals, uv, colours, triangles)."""
    bits = [bit for part in parts if look(part[0])["glow"] and look(part[0])["lights"] for bit in _bits(*part)]
    lights = [[*(g[1:4] / g[0]), np.clip((g[0] / BULB) ** .5, FAINT, BRIGHT), *(g[4:] / max(g[4:].max(), 1e-9))] for g in _groups(bits)]
    return [[round(float(v), 3) for v in light] for light in sorted(lights, key=lambda v: -v[3])]


def _groups(bits):
    """Rows of neighbours added up, beginning with the biggest."""
    groups = []
    for bit in sorted(bits, key=lambda b: -b[0]):
        mate = next((k for k, g in enumerate(groups) if np.linalg.norm(g[1:4] / g[0] - bit[1:4] / bit[0]) < NEAR), None)
        if mate is None:
            groups.append(bit)
        else:
            groups[mate] = groups[mate] + bit
    return groups


def _bits(name, p, n, uv, c, t):
    """A glowing stuff in lumps of a quarter of a metre, a row of seven each: how much of it there is, then where and what colour, both times how much."""
    glow = look(name)["glow"]
    corners = p[t]
    areas = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]), axis=1) / 2
    middle, hue = corners.mean(1), c[t][..., :3].mean(1) * (1. if glow == "tint" else glow)
    _, lump = np.unique(np.floor(middle * 4).astype(int), axis=0, return_inverse=True)
    lump = lump.reshape(-1)
    rows = np.column_stack([np.ones(len(t)), middle, hue]) * np.maximum(areas, 1e-12)[:, None]
    return np.stack([np.bincount(lump, rows[:, k]) for k in range(7)], 1)

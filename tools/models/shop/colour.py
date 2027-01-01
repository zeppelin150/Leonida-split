"""Colours. Tints are given as people see them (sRGB) and kept as light (linear)."""
import functools

import numpy as np

from .instead import PAINTS as INSTEAD
from .instead import WALLS

# Paint as it looks after ten years of sun and salt. Names are what a painter would call them.
PAINTS = {
    "white": "#e9e6dc", "chalk": "#dcd8cb", "cream": "#e4d8b4", "butter": "#e3cf8d", "straw": "#cdb878", "yellow": "#dcae45", "mustard": "#b98a34",
    "peach": "#e0ae8c", "coral": "#cf7a62", "terracotta": "#a9583c", "oxblood": "#6e2a26", "red": "#a53a30", "brick": "#8b4334", "pink": "#d9a0a0",
    "conch": "#d98a86", "magenta": "#a4476a", "lilac": "#a99bb8", "plum": "#5f3d57", "sky": "#9cc0cc", "blue": "#4f86a6", "royal": "#2f5b94",
    "navy": "#26374f", "haint": "#b4d3d0", "seafoam": "#a4c9b6", "aqua": "#6fb3b0", "teal": "#2f7f7a", "turquoise": "#3f9fa0", "green": "#4f7d57",
    "bottle": "#274a3a", "olive": "#6d6f47", "sage": "#9fae93", "lime": "#a9b85f", "sand": "#cbb893", "tan": "#a88a63", "brown": "#5f4531",
    "umber": "#3c2c21", "grey": "#8d8f8c", "silver": "#b7b9b6", "slate": "#5a6266", "charcoal": "#33363a", "black": "#1c1c1d", "orange": "#cf7431",
    "clean": "#ffffff", "army": "#5a5d43", "desert": "#b39f78", "gunmetal": "#41464a", "bone": "#d8ceb4", "rust": "#7d4326", "gold": "#c99a3a",
    "bluedoor": "#1f4a94", "stone": "#bdb39b", "keystone": "#cdbf9f", "stucco": "#dcc6b0", "clay": "#a85a38",
}


def to_light(srgb):
    c = np.asarray(srgb, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def to_eye(light):
    c = np.clip(np.asarray(light, float), 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def tint(what):
    """'teal', '#2f7f7a', or three sRGB numbers from 0 to 1, as linear light."""
    if what is None:
        return np.ones(3)
    return _named(INSTEAD.of(what)).copy() if isinstance(what, str) else to_light(what)


def on(stuff, what):
    """A paint as it is for one stuff: the same, except in a variant that has another one only there."""
    if not isinstance(what, str) or not (INSTEAD or WALLS):
        return what
    if f"{stuff}:{what}" in INSTEAD:
        return tuple(to_eye(_named(INSTEAD.of(f"{stuff}:{what}"))))
    return WALLS[-1](what) if WALLS and stuff in ("paint", "stucco", "block") else what


@functools.lru_cache(4096)
def _named(what):
    code = PAINTS.get(what, what).lstrip("#")
    if len(code) != 6 or set(code.lower()) - set("0123456789abcdef"):
        raise KeyError(f"no paint called {what}; there are {', '.join(PAINTS)}, or write #rrggbb")
    return to_light([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def mix(a, b, how):
    """Between two paints, as a tint to hand on. how is 0 for a, 1 for b."""
    return tuple(to_eye(tint(a) * (1 - how) + tint(b) * how))


def shade(a, by):
    """The same paint lighter (above 1) or darker."""
    return tuple(to_eye(tint(a) * by))


# by hue -------------------------------------------------------------------------------------------------------------

TO_CONES = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
TO_LAB = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])


def wheel(what):
    """How light a paint is (0 to 1), how strong (.03 is a tinted white, .2 a fire engine) and where it stands on the wheel in degrees: 20 pink, 90 yellow, 145 green,
    195 aqua, 250 blue, 310 lilac. The steps are even to the eye (Ottosson's OKLab)."""
    light, a, b = TO_LAB @ np.cbrt(TO_CONES @ _named(what))
    return light, np.hypot(a, b), np.degrees(np.arctan2(b, a)) % 360


def painted(light, strong, hue):
    """The paint at that place, as a tint to hand on; weaker where no paint is that strong."""
    for less in np.linspace(1, 0, 21):
        a, b = strong * less * np.cos(np.radians(hue)), strong * less * np.sin(np.radians(hue))
        c = np.linalg.solve(TO_CONES, np.linalg.solve(TO_LAB, [light, a, b]) ** 3)
        if c.min() > -1e-4 and c.max() < 1 + 1e-4:
            break
    return tuple(float(x) for x in to_eye(c))

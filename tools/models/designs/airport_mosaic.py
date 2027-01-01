"""The reef in little glazed tiles: a wall of nearly four thousand, each of one colour, laid in 1957 and mended since with what there was."""
import numpy as np

from shop.colour import tint as light
from shop.solids import box, panel

from .airport_plan import WHITE

SEA = ("#9fd3cf", "#63b3b3", "#3a8f9c", "#26708a", "#1f5372")


def mosaic(m, x0, z0, w, h, size=.1):
    """Its foot at x0, z0 in the wall's frame, in a frame of white stone."""
    for a, b, c, d in ((-.2, -.2, w + .2, 0), (-.2, h, w + .2, h + .2), (-.2, 0, 0, h), (w, 0, w + .2, h)):
        box(m, "stone", (x0 + a, -.13, z0 + b), (x0 + c, 0, z0 + d), bevel=.02, cut=1.6, hide="f", tint=WHITE)
    with m.at(x0, 0, z0):
        panel(m, "cement", [(0, 0), (w, 0), (w, h), (0, h)], y=-.03, cut=2, tint="#b9b3a2")
        nx, nz = round(w / size), round(h / size)
        x, z = (np.arange(nx) + .5) * w / nx, (np.arange(nz) + .5) * h / nz
        x, z = (v.ravel() for v in np.meshgrid(x, z))
        colour = picture(x, z, w, h, m.dice)
        lost = m.dice.random(len(x)) < np.clip(.05 - z * .03, .002, .1)
        t, x, z = np.repeat(colour[~lost], 4, 0), x[~lost], z[~lost]
        g, e = size * .47, m.dice.normal(0, .0015, (len(x), 4))
        q = np.stack([np.stack([x + a * g, -.037 + e[:, k], z + b * g], -1) for k, (a, b) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))], 1)
        m.quads("gloss", q, tint=t)


def paint(c, where, tone):
    c[where] = light(tone)


def picture(x, z, w, h, dice):
    """A colour for every tile."""
    deep = (h - z) / h + .03 * np.sin(x * 1.9) + .02 * np.sin(x * 4.3 + 1)
    c = np.array([light(t) for t in SEA])[np.clip((deep * 5.6 - .6 + dice.normal(0, .25, len(x))).astype(int), 0, 4)]
    sky = z > h * .84 + .07 * np.sin(x * 2.4)
    paint(c, sky, "#f0d9a0")
    paint(c, sky & (np.hypot(x - w * .77, z - h * .9) < .78), "#e08a3c")
    paint(c, ~sky & (z > h * .84 + .07 * np.sin(x * 2.4) - .13), "#f2efe2")
    sand = z < .55 + .12 * np.sin(x * 1.3)
    paint(c, sand, "#dcc690")
    for at, high, tone in ((.7, 1.9, "#c9543f"), (1.25, 1.2, "#e0a04a"), (5.3, 1.35, "#a8466e"), (5.95, 2.1, "#c9543f"), (3.9, .8, "#d98a86")):
        coral(c, x, z, at, high, tone)
    fish(c, x, z, 2.35, 3.35, 2.9, 1, ("#4fa85e", "#e6c23c", "#2f6fa0"))          # the dolphin fish with its blunt head
    fish(c, x, z, 4.9, 2.15, 1.5, -1, ("#2f8f86", "#d98a86", "#e6c23c"))
    for k, (a, b) in enumerate(((.9, 4.2), (1.5, 4.45), (5.0, 4.05), (5.55, 3.75), (5.9, 4.15), (3.3, 1.55), (2.7, 1.3))):
        fish(c, x, z, a, b, .62, -1 if k > 1 else 1, ("#e6c23c", "#2b3f6b", "#e6c23c"))
    turtle(c, x, z, 5.45, 3.05)
    c = c * (1 + dice.normal(0, .07, (len(x), 1)))
    odd = dice.random(len(x)) < .012
    c[odd] = light("#e8e2d2")
    return np.clip(c, 0, 1)


def coral(c, x, z, at, high, tone):
    """Branches that fork twice."""
    for lean, grow in ((-.45, .8), (-.15, 1.), (.2, .92), (.5, .7)):
        for t in np.linspace(0, 1, 24):
            u, v = at + lean * t ** 1.3 * high * .8, .35 + high * grow * t
            paint(c, np.hypot(x - u, z - v) < .11 - .035 * t, tone)


def fish(c, x, z, at, mid, long, way, tones):
    """A body, a forked tail, a fin along its back, a stripe and an eye. way is where it swims, 1 to the right."""
    u, v = (x - at) * way / long * 2, (z - mid) / long * 2
    half = np.clip(.44 * np.clip(1 - ((u - .18) / 1.0) ** 2, 0, 1) ** .7, 0, .42)
    body = (np.abs(v) < half) & (u > -.82) & (u < 1.18)
    tail = (u < -.72) & (u > -1.35) & (np.abs(v) < .12 + (-.72 - u) * .75) & (np.abs(v) > (-1.0 - u) * .9)
    back = (u > -.6) & (u < .75) & (v >= half - .04) & (v < half + .13 + .06 * np.sin(u * 9))
    paint(c, tail | back, tones[2]), paint(c, body, tones[0])
    paint(c, body & (v < -.08 - .1 * u), tones[1])
    paint(c, body & (np.abs(u - .55) < 1.2 / max(long, 1) * .07) & (long > 1), tones[2])
    paint(c, body & (np.hypot(u - .82, v - .1) < max(.075, .1 / long)), "#1b2226")


def turtle(c, x, z, at, mid):
    u, v = x - at, z - mid
    for a, b, p, q in ((-.5, .28, .3, .12), (.42, .34, .34, .12), (-.5, -.3, .24, .1), (.45, -.28, .22, .1), (.72, .05, .17, .13)):
        paint(c, ((u - a) / p) ** 2 + ((v - b) / q) ** 2 < 1, "#8fae6a")
    shell = (u / .58) ** 2 + (v / .4) ** 2
    paint(c, shell < 1, "#6b4a2c"), paint(c, (shell < .62) & ((np.round(u / .2) + np.round(v / .2)) % 2 == 0), "#b98a3c")

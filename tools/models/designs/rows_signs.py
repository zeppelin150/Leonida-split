"""Names and painted words for the rows of shops, in fewer corners than parts.signs has: they are read from the street or from under an arcade, and there are
three shops to a house number.

In a wall's frame: x along, z up, the wall at y = 0, faces looking out to -y.
"""
import math

import numpy as np

from parts.wear import stain
from pictures.signs import drawing
from shop import letters as writing
from shop.colour import shade
from shop.letters import lay, moved
from shop.outline import lines, oblong
from shop.solids import beam, box, tube

from .rows_wear import band


def words(text, font="block", high=.4, x=0., z=0., fine=None, **how):
    """Letters with their middle at x, z, their curves no finer than a passer-by can see: a centimetre off in small ones, less in those of a metre."""
    return moved(lay(text, font, high, fine=fine or min(max(.01 / high, .016), .055), **how), x, z)


def fitted(text, font, w, h, x=0., z=0., fine=.03, **how):
    """Letters made as large as a field w by h allows."""
    return moved(lay(text, font, fit=(w, h), fine=fine, **how), x, z)


def art(picture, x, z, size, swap=None):
    """One of the workshop's drawings as layers of paint, its middle at x, z."""
    return [(p, moved(q, x, z - size / 2, size=size)) for p, q in drawing(picture, swap)]


def field(m, w, h, x=0., z=0., slip=.012):
    """A block of colour with the edges that a brush gives it."""
    a = oblong(w, h, x, z)
    p = np.concatenate([np.linspace(p, q, max(3, round(np.hypot(*(q - p)) / .5)))[:-1] for p, q in zip(a, np.roll(a, -1, 0))])
    return [[p + m.dice.normal(0, slip, p.shape)]]


def onwall(m, layers, left=.86, gap=.8, y=0., swing=.1):
    """Paint laid on render long ago: left is how much of it still holds. layers are (paint, letters), the last on top. Lines cut it into pieces, so that it can
    be gone in one place and hold in the next."""
    every, a = np.concatenate([q for _, word in layers for loops in word for q in loops]), m.dice.uniform(0, 6, 3)
    (x0, z0), (x1, z1) = every.min(0), every.max(0)
    net = [[(x, z0 - .01), (x, z1 + .01)] for x in lines(x0, x1, gap)[1:-1]] + [[(x0 - .01, z), (x1 + .01, z)] for z in lines(z0, z1, gap)[1:-1]]
    thin = lambda q: np.clip(left + swing * np.sin(q[:, 0] * 1.9 + a[0]) * np.sin(q[:, 1] * 2.6 + a[1]) + swing * .5 * np.sin(q[:, 0] * 6 + q[:, 1] * 5 + a[2]), 0, 1)
    writing.flat(m, "wallpaint", layers, y - .0055, net, fade=thin, vary=.02)


def letters(m, text, high=.4, x=0., z=0., font="block", tint="oxblood", side=None, deep=.05, off=.025, run=.5, stuff="gloss", lost=(), **how):
    """Solid letters on pins that nobody sees, the middle of the line at x, z, with a run of rust below some. Those that stand well before the wall
    have backs. lost: the ones that have fallen, of which the wall still shows the shape. 80 triangles a letter in the plainer fonts."""
    every = words(text, font, high, x, z, **how)
    kept = [q for k, q in enumerate(every) if k not in lost]
    writing.raised(m, stuff, kept, deep, -off, tint, side or shade(tint, .55), loose=.4, back=off > .15 or off < 0)
    if len(kept) < len(every):
        writing.flat(m, "wallpaint", [(shade(tint, .5), [every[k] for k in lost])], -.006, fade=.72)
    for word in kept:
        q = np.concatenate(word)
        if m.chance(run):
            stain(m, "rustrun", (q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].min() + .02, .1, high * m.rnd(.6, 1.3), .5)


def roofsign(m, text, high=.95, x=0., z=10., y=1., foot=9., font="block", tint="oxblood", side=None, deep=.12, glow=None):
    """A word on a frame of irons over the roof, which one reads from the boat. y is how far behind the face it stands. glow: the colour of the tube that runs down the
    middle of every letter."""
    every = np.concatenate([q for word in words(text, font, high, x, z) for q in word])
    half = (every[:, 0].max() - every[:, 0].min()) / 2 + .12
    letters(m, text, high, x, z, font, tint, side, deep, -y, 0)
    for c, loops in zip(text.replace(" ", ""), words(text, font, high, x, z) if glow else ()):
        at = np.concatenate(loops)
        mid = (at.min(0) + at.max(0)) / 2
        for path in writing.strokes(words(c, "tube", high * .72, *mid), high * .72, .06):
            tube(m, "led", [(a, y - deep - .03, b) for a, b in path], .018, 3, tint=glow)
    for v in (z - high * .32, z + high * .3):
        beam(m, "steel", (x - half, y + .04, v), (x + half, y + .04, v), .05, .05, bevel=0, tint="charcoal")
    for k in range(4):
        p = x - half * .92 + half * 1.84 * k / 3
        beam(m, "steel", (p, y + .08, foot), (p, y + .08, z + high * .42), .06, .06, up=(0, 1, 0), bevel=0, tint="charcoal")
        beam(m, "steel", (p, y + 1.0, foot), (p, y + .1, z + high * .2), .045, .045, bevel=0, tint="charcoal")


def tilename(m, text, x, z, size=.44, ink="royal", tint="white", edge="mustard", font="carved", y=0.):
    """A name on glazed tiles, one to a letter, a thin line round each. 60 triangles a letter."""
    layers = []
    for k, c in enumerate(text):
        at = x + (k - (len(text) - 1) / 2) * size * 1.03
        box(m, "gloss", (at - size / 2, y - .035, z - size / 2), (at + size / 2, y, z + size / 2), bevel=.006, hide="f", tint=tint, vary=.05)
        layers.append((edge, [[oblong(size * .88, size * .88, at, z), oblong(size * .8, size * .8, at, z)[::-1]]]))
        if c != " ":
            layers.append((ink, words(c, font, size * .56, at, z)))
    writing.flat(m, "gloss", layers, y - .0375)


def nameboard(m, text, w, h, x=0., z=0., font="block", ink="cream", tint="bottle", trim="gold", second=None, y=-.03, high=.5, age=.5, thick=.03, edge=True, hide="f"):
    """A painted board across a front, its foot at z: words, a smaller line in script, a moulding round it. 300 triangles and 15 a letter."""
    mid = z + h * (.6 if second else .5)
    line = [(ink, fitted(text, font, w * .9, h * high, x, mid, .02))] if text else []
    if second:
        line.append((trim, fitted(second, "script", w * .8, h * .24, x, z + h * .2, .02)))
    box(m, "paint", (x - w / 2, y, z), (x + w / 2, y + thick, z + h), bevel=.005, hide=hide, cut=.8, tint=tint)
    if line:
        writing.flat(m, "gloss", line, y - .004)
    for a, b in (((x - w / 2, z), (x + w / 2, z)), ((x - w / 2, z + h), (x + w / 2, z + h)), ((x - w / 2, z), (x - w / 2, z + h)),
                 ((x + w / 2, z), (x + w / 2, z + h))) if edge else ():
        beam(m, "gloss", (a[0], y, a[1]), (b[0], y, b[1]), .045, .045, up=(0, -1, 0), bevel=.01, hide="b" if hide else "", tint=trim)
    band(m, "streaks", x - w / 2, x + w / 2, z + h - .02, h * .9, age, y)


def swinging(m, text, x, z, w=1.7, high=.34, y=.2, top=3.03, font="carved", ink="gold", tint="bottle", edge="gold"):
    """A board on two irons under the beam of an arcade, read from the street and from the walk, its foot at z. 150 triangles and 30 a letter."""
    box(m, "gloss", (x - w / 2, y - .018, z), (x + w / 2, y + .018, z + high), bevel=.006, tint=tint)
    for turn in (0, 180):
        with m.at(x, y, z + high / 2, turn=turn):
            a, b = oblong(w - .05, high - .05), oblong(w - .08, high - .08)
            writing.flat(m, "gloss", [(edge, [[a, b[::-1]]]), (ink, fitted(text, font, w * .84, high * .56))], -.0205)
    for s in (-1, 1):
        beam(m, "iron", (x + s * w * .4, y, z + high - .01), (x + s * w * .4, y, top), .016, .016, up=(0, 1, 0), bevel=0, end="none", tint="black")


def arm(m, x, z, out=.9, tint="black", scroll_=True):
    """An iron arm on a wall, from which something hangs at its end; gives that place. 90 triangles."""
    from parts.screens import scroll
    beam(m, "iron", (x, 0, z), (x, -out, z), .026, .026, bevel=0, tint=tint), beam(m, "iron", (x, -.006, z - .42), (x, -.006, z + .08), .05, .012, up=(1, 0, 0), bevel=0, tint=tint)
    beam(m, "iron", (x, 0, z - .36), (x, -out * .55, z - .01), .02, .02, bevel=0, tint=tint)
    if scroll_:
        with m.at(x, -out * .3, z + .1, turn=90):
            scroll(m, 0, 0, .2, "S", flat=True, tint=tint, count=11)
    return x, -out + .04, z


def tubes(m, text, high, x, z, colour="red", font="tube", y=-.06, r=.014, paint=None, step=.05, seg=4):
    """Writing in glass tubes on a wall or a board, over the same words in paint. 250 triangles a letter: signs.neon has 400 and its own box."""
    from parts.signs import NEONS
    lines_ = words(text, font, high, x, z)
    glow = NEONS.get(colour, colour)
    writing.flat(m, "gloss", [(paint or shade(glow, .3), lines_)], y + .03)
    for path in [p for word in lines_ for p in writing.strokes([word], high, step)]:
        tube(m, "neon", [(a, y, b) for a, b in path], r, seg, tint=glow)


def ray(x, z, r0, r1, a, w=.1):
    """A stroke that points away from x, z at a degrees clockwise from up."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([(p * c + q * s + x, -p * s + q * c + z) for p, q in ((-w / 2, r0), (w / 2, r0), (w / 2 * .6, r1), (-w / 2 * .6, r1))])

"""The two open ends of a row, each a wall eleven metres long that somebody once meant to build against: what is left of a house that stood there, doors that
were bricked up, creepers, stairs.

Drawn in the frame of the end (rows_house.flank), where x is the world's y at the end that looks to +x and minus that at the other. Everything here takes the
world's y and turns it itself.
"""
import math

import numpy as np

from parts import gardens, signs_more
from parts.mouldings import moulding
from parts.plants import cards
from parts.props import prop
from parts.wear import patches, stain
from shop.outline import oblong
from shop.solids import beam, box, panel, plate, rod, tube

from .rows_house import DECK, sheet
from .rows_signs import art, field, onwall, words
from .rows_wear import fallen


def span(h, y0, y1):
    """Two places along the wall, left and right as one stands before it."""
    return sorted((h.way * y0, h.way * y1))


def scar(y0=-6.3, y1=2.6, eave=3.5, ridge=5.9, floor=2.75, stuff="oldbrick", paints=("#7fa9bd", "#dfae9f"), tile="tiles", tiled="seafoam"):
    """What a house leaves on its neighbour when it goes: the line of its roof in tar, bare brick inside it, the holes of its beams, the plaster of its rooms, each
    in its own paint, the tiles of somebody's kitchen, and the zigzag of the stairs."""
    def draw(m, h):
        a, b = span(h, y0, y1)
        mid, high = (a + b) / 2, floor - .14
        plate(m, stuff, [(a, 0), (b, 0), (b, eave), (mid, ridge), (a, eave)], .03, y=-.03, back=False, edge="cement")
        for p, q in (((a - .1, eave - .05), (mid, ridge)), ((mid, ridge), (b + .1, eave - .05))):
            beam(m, "tar", (p[0], -.04, p[1] + .05), (q[0], -.04, q[1] + .05), .14, .05, up=(0, -1, 0), bevel=.012, cut=1.2)
        plaster(m, torn(m, [(a + .12, .05), (mid - .15, .05), (mid - .1, high), (a + .15, high - .1)]), paints[0])
        plaster(m, torn(m, [(a + .12, .05), (mid - .2, .05), (mid - .25, 1.2), (a + .15, 1.25)], .1, .16), tiled, tile, -.058)
        n = 11          # the stairs went up from the foot of the middle wall
        climb = [(mid + .35 + (b - mid - .6) * (k + e) / n, .1 + (floor - .62) * (k + 1) / n) for k in range(n) for e in (0, 1)]
        plaster(m, [(mid + .12, .1), *climb, *torn(m, [(b - .15, high), (mid + .15, high)], closed=False)], paints[1])
        for x in np.arange(a + .35, b - .2, .55):          # where the beams of its floor went in
            m.quads("dark", [[(x - .07, -.0335, floor - .05), (x + .07, -.0335, floor - .05), (x + .07, -.0335, floor + .13), (x - .07, -.0335, floor + .13)]])
            stain(m, "drip", x, floor - .05, .2, .7, .6, -.0335)
        teeth(m, b if h.way > 0 else a, eave, h.way)
    return draw


def torn(m, line, rough=.3, step=.45, closed=True):
    """An outline with its edges torn: more points along it, each pushed a little."""
    line = [np.asarray(p, float) for p in line]
    out = []
    for p, q in zip(line, [*line[1:], line[0]] if closed else line[1:]):
        out += [p + (q - p) * t for t in np.linspace(0, 1, max(2, round(float(np.linalg.norm(q - p)) / step)), endpoint=False)]
    out = np.array(out if closed else [*out, line[-1]])
    return out + m.dice.uniform(-rough, rough, out.shape) * (.5, .5) * (out[:, 1:] > .1)


def plaster(m, shape, tint, stuff="stucco", y=-.044):
    """A skin of plaster or tiles that is left on a wall, with its own stains and holes."""
    shape = np.array(shape)
    plate(m, stuff, shape, .014, y=y, back=False, tint=tint, edge="cement")
    (x0, z0), (x1, z1) = shape.min(0) + .25, shape.max(0) - .25
    if stuff == "stucco":
        patches(m, "spall", x0, x1, z0 + (z1 - z0) * .45, z1, .9, y - .0005, big=.9)
        for _ in range(3):
            stain(m, "drip", m.rnd(x0, x1), m.rnd(z0 + .8 * (z1 - z0), z1), m.rnd(.3, .9), m.rnd(.8, 1.5), .7, y - .0005)


def teeth(m, x, top, way):
    """Bricks left standing out at the corner where the front of the other house was bonded in."""
    for k, z in enumerate(np.arange(.25, top - .1, .24)):
        if m.chance(.85):
            x0, x1 = sorted((x, x + way * (.24 if k % 2 else .13)))
            box(m, "oldbrick", (x0, -m.rnd(.04, .13), z), (x1, .0, z + .11), bevel=.008, hide="f")


def blinded(y, z0=0., w=1.3, h_=2.2, stuff="block", arch=True, trim=True, tint=None, sill=False):
    """A door or a window that was walled up, its frame still there. 90 triangles."""
    def draw(m, h):
        x, out = h.way * y, -.026 if z0 < h.dado < z0 + h_ else -.004          # a wall with a foot has a strip along it, which must not cross the bricks
        top = [(w / 2 * math.cos(t), z0 + h_ + .22 * w * math.sin(t)) for t in np.linspace(0, math.pi, 9)] if arch else [(w / 2, z0 + h_), (-w / 2, z0 + h_)]
        panel(m, stuff, [(x - w / 2, z0), (x + w / 2, z0), *((x + p, q) for p, q in top)], y=out, cut=.8, tint=tint)
        stain(m, "drip", x, z0 + h_, w, 1.1, .7, out - .001)
        line = [(-w / 2, z0), *top[::-1], (w / 2, z0)]
        for p, q in zip(line, line[1:]) if trim else ():
            beam(m, "stone", (x + p[0], -.02, p[1]), (x + q[0], -.02, q[1]), .14, .05, up=(0, -1, 0), bevel=.01, tint=h.trim, hide="b")
        if sill:
            box(m, "stone", (x - w / 2 - .12, -.12, z0 - .1), (x + w / 2 + .12, 0, z0), bevel=.01, hide="f", tint=h.trim)
    return draw


def creeper(y0, y1, high=3., cover=.8):
    """Creeping fig that has climbed a stretch of the wall from one foot: stems that lean apart, and leaves along every one of them, smaller towards the tips and
    with a gap here and there through which one sees the wood. gardens.fig strews its patches by chance, and the highest of them hang in the air."""
    def draw(m, h):
        x0, x1 = span(h, y0, y1)
        foot, n, spots = x0 + (x1 - x0) * m.rnd(.38, .62), max(5, round((x1 - x0) * 2.6)), []
        for k in range(n):
            u = (2 * k + 1) / n - 1
            tall = high * (1 - .5 * abs(u)) * m.rnd(.7, 1.)
            t = np.linspace(0, .96, max(4, round(tall / .2)))
            x = foot + ((x0 + x1) / 2 + u * (x1 - x0) * .42 - foot) * np.minimum(1, t * 2.4) ** .8 + .09 * np.sin(t * tall * 2.1 + m.rnd(0, 6))
            tube(m, "bare", np.stack([x, 0 * x - .012, tall * t - .05], -1)[::3], .014, 3, end="none", tint="#5d4c39")
            spots += [(a + m.rnd(-.17, .17), tall * b, (.66 - .36 * b) * m.rnd(.7, 1.1)) for a, b in zip(x, t) if b < .3 or b > .9 or m.chance(cover)]
        x, z, size = np.array(spots).T
        x, lean = np.clip(x, x0 + size * .6, x1 - size * .6), m.dice.normal(0, .3, len(x))
        over = np.where((z + size * .7 > DECK - .12) & (z - size * .3 < DECK + .12), .08, 0) if h.belt else 0 * z          # it grows over the moulding between the storeys
        at = np.stack([x, -.03 - over - .0033 * (np.arange(len(x))[np.argsort(z)].argsort() % 24), np.maximum(z - size * .3, .003)], -1)
        cards(m, "fig", at, np.stack([lean, 0 * lean - .012, 0 * lean + 1], -1), (0, -1, 0), size, tone=m.dice.uniform(.62, 1, len(x)), tint=(.66, .68, .52),
              centre=at + (0, .5, 0), bent=.3)
    return draw


def weeds(y0, y1, much=.5):
    def draw(m, h):
        x0, x1 = span(h, y0, y1)
        with m.at(x0, -.03, 0):
            gardens.weeds(m, x1 - x0, much, plain=True)
    return draw


def at(y, what, *args, **how):
    """Something from another file, drawn with its x where the wall passes y."""
    def draw(m, h):
        with m.at(h.way * y):
            what(m, *args, **how)
    return draw


def turned(y, what, *args, **how):
    """The same for what rows_backs makes: a thing that wants to know its house."""
    def draw(m, h):
        with m.at(h.way * y):
            what(*args, **how)(m, h)
    return draw


def posters(y, z=1.6, w=2.6, high=1.2, count=5, pieces=("poster_music", "poster_regatta", "poster_domino", "poster_crab", "notice")):
    """Posters over the scraps of older ones, every one of them on a layer of its own so that none comes through another."""
    def draw(m, h):
        for k, u in enumerate(np.linspace(-.5, .5, max(2, round(w / .9)))):
            signs_more.notice(m, "scraps", h.way * y + u * (w - .7), z + m.rnd(-.2, .2) * high, .9, "stuck", lean=m.rnd(-9, 9), y=-.003 * k)
        for k, u in enumerate(np.linspace(-.5, .5, count)):
            piece, layer = pieces[k % len(pieces)], k * 2 % count
            signs_more.notice(m, piece, h.way * y + u * (w - .5), z + m.rnd(-.5, .5) * max(high - .7, .1), None, "paper" if layer == count - 1 else "stuck", lean=m.rnd(-4, 4),
                              y=-.012 - .004 * layer)
    return draw


def belt(z=3.8, high=.17, out=.05, y0=-7., y1=None):
    """A moulding along the wall."""
    return lambda m, h: moulding(m, span(h, y0, h.face if y1 is None else y1), "string", z, high, out, tint=h.trim, joint=0, steps=1)


def advert(y, z, w, high, ground, *rows, left=.72, edge=None, picture=None, age=.5):
    """A field of paint on the end of a row with words on it, older than the shop it speaks of. rows: (ink, text, font, height, z from the middle of the field).
    picture: (name, x, z, size), counted from there too."""
    def draw(m, h):
        x = h.way * y
        layers = [(ground, field(m, w, high, x, z))]
        if edge:
            a, b = oblong(w - .2, high - .2, x, z), oblong(w - .32, high - .32, x, z)
            layers.append((edge, [[a, b[::-1]]]))
        if picture:
            layers += art(picture[0], x + picture[1], z + picture[2], picture[3])
        onwall(m, layers + [(ink, words(text, font, size, x, z + dz)) for ink, text, font, size, dz in rows], left)
        fallen(m, x - w / 2, x + w / 2, z - high / 2, z + high / 2, age, y=-.006)
    return draw


def leaning(*things):
    """Props against the wall: (name, y, out from it)."""
    def draw(m, h):
        for name, y, out in things:
            name, _, tint = name.partition(":")
            prop(m, name, h.way * y, -out, 0, 180 + m.rnd(-20, 20), tint=tint or None, light=True)
    return draw


def outside(h, y0, y1, z0, z1):
    """A stretch of the wall as corners."""
    return sheet(*span(h, y0, y1), z0, z1)


def stairs(y0, y1, top=3.9, w=1., tint="white", stuff="dock", rail=True):
    """A flight of timber up the wall from y0 on the ground to a landing at y1, with a rail on its open side. 30 triangles a step."""
    def draw(m, h):
        a, b, n = h.way * y0, h.way * y1, round(top / .19)
        run = (b - a) / n
        for k in range(n):
            x0, x1 = sorted((a + run * k, a + run * (k + 1.12)))
            box(m, stuff, (x0, -w, top * (k + 1) / n - .04), (x1, -.03, top * (k + 1) / n), bevel=0)
        for y in (-.06, -w + .02):
            beam(m, "gloss", (a, y, .05), (b, y, top + .02), .05, .26, bevel=.006, cut=3., tint=tint)
        end = b + math.copysign(1.1, b - a)
        x0, x1 = sorted((b, end))
        box(m, stuff, (x0, -w, top - .07), (x1, -.02, top), bevel=.01, cut=.9)
        for x in (b, end):
            beam(m, "gloss", (x, -w + .05, 0), (x, -w + .05, top + 1.), .1, .1, bevel=.008, tint=tint)
        for lift in (.5, .95) if rail else ():
            beam(m, "gloss", (a, -w + .03, .1 + lift), (b, -w + .03, top + lift), .05, .05, bevel=0, tint=tint)
            beam(m, "gloss", (b, -w + .03, top + lift), (end, -w + .03, top + lift), .05, .05, bevel=0, tint=tint)
            beam(m, "gloss", (end, -w + .03, top + lift), (end, -.03, top + lift), .05, .05, bevel=0, tint=tint)
        for t in np.linspace(.02, .8, 4) if rail else ():
            x, z = a + (b - a) * t, top * t
            beam(m, "gloss", (x, -w + .03, z), (x, -w + .03, z + 1.02), .06, .06, bevel=0, tint=tint)
    return draw


def pole(y, out=.5, high=5., r=.05, tint="grey"):
    return lambda m, h: rod(m, "steel", (h.way * y, -out, 0), (h.way * y, -out, high), r, 8, tint=tint)


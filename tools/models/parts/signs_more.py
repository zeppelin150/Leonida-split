"""Signs that are paint, paper or cloth: words and drawings painted on walls, banners, flags, bunting, notices of every kind, posters, house numbers, pavement
signs; and the two big ones, letters on a roof and a name over an arch. Boards, letters and neon are in signs.py.

In a wall's frame, like those. notice, posted, number, sandwich, flag and bunting show pieces of the signs picture: see PIECES and CUT in pictures/signs.py.
"""
import math

import numpy as np

from pictures.signs import CUT, PIECES, place
from shop import letters as writing
from shop.colour import shade
from shop.instead import WORDS, turned
from shop.letters import bowed, grown, lay, moved, size_of
from shop.mesh import net_cells, net_normals, unit
from shop.outline import grow, oblong
from shop.solids import beam, box, lathe, rod, sweep, tube
from shop.stuffs import add, look

from .drawings import drawing
from .fittings import bolts, chain, hang, hoop, rope
from .lamps import gooseneck
from .signs import GRIME, OUT, STEEL, _corners, _drips, _flaked, _framed, _net, _patchy, _rusty, _screws, _second, _slab, _up
from .wear import patches, stain

SLATE = "#25302b"
add("wallpaint", "wallpaint", 2., alpha="MASK")                                              # paint on render, flaking: fade says how much is left
add("atlas_signs_cut", "signs_cut", 1., gain=1., dirt=.7, alpha="MASK", two=True)            # flags, stickers and tags


# paint on walls -----------------------------------------------------------------------------------------------

def painted(m, text="MERCADO", x=0., z=2., high=.5, font="block", ink="navy", fit=None, arch=0., shadow=None, edge=None, field=None, second=None, left=.9, y=0., laps=None, small=None):
    """Words painted straight on a rendered wall, long ago. left: how much of the paint is still there (1 all of it, .8 three quarters, .67 half).
    shadow, edge and field are paints for a shadow, an outline and a block of colour behind; second is a smaller line in script, painted in small, or in the shadow's
    paint where none is given, which can't be read on a wall of much the same shade. laps=(foot, rise) paints on the
    lapped boards of walls.siding instead: where the lowest one begins and how high each is (.115). Worn places show concrete block; m.under = "chips", set before,
    shows older paint. 40 triangles a letter, 90 on a block of colour."""
    letters = lay(text, font, high, fit, arch=arch)
    w, h = size_of(letters)
    drop = h * .75 * bool(second)
    layers = [(edge, grown(letters, high * .05))] * bool(edge) + [(ink, letters)]
    if second:
        layers += [(small or shadow or ink, moved(lay(second, "script", fit=(w * .8, drop * .7)), 0, -h * .5 - drop * .45))]
    layers = [(field, _brushed(m, w + high * .8, h + high * .7 + drop, -drop / 2, high * .012))] * bool(field) + [(shadow, moved(letters, high * .07, -high * .07))] * bool(shadow) + layers
    _on_render(m, layers, x, z, left, y, laps)


def _brushed(m, w, h, z, slip):
    """A block of colour with the edges a brush gives it."""
    a = oblong(w, h, 0, z)
    p = np.concatenate([np.linspace(p, q, 14)[:-1] for p, q in zip(a, np.roll(a, -1, 0))])
    return [[p + m.dice.normal(0, slip, p.shape)]]


def mural(m, picture="turtle", x=0., z=1.6, size=1.6, left=.84, swap=None, y=0., laps=None):
    """One of our drawings painted on a rendered wall, x, z its middle. swap={'red': 'blue'} changes its paints, laps puts it on lapped boards as in painted().
    Where the paint has come off one sees concrete block; on another wall set m.under = "chips" before. 200 to 500 triangles."""
    _on_render(m, [(p, moved(q, 0, -size / 2, size=size)) for p, q in drawing(picture, swap)], x, z, left, y, laps)


def _on_render(m, layers, x, z, left, y, laps=None):
    """Thin paint that wears off in patches, and goes with the render where that has come away."""
    every = np.concatenate([q for _, letters in layers for word in letters for q in word]) + (x, z)
    (x0, z0), (x1, z1) = every.min(0), every.max(0)
    if laps:
        return _on_laps(m, [(p, moved(q, x, z)) for p, q in layers], (x0 - .02, z0 - .02, x1 + .02, z1 + .02), left, y, *laps)
    writing.flat(m, "wallpaint", [(p, moved(q, x, z)) for p, q in layers], y - .0055, _net([(x0, z0), (x1, z1)], .4), fade=_patchy(m, left, .05), vary=.02)
    patches(m, "spall", x0, x1, z0, z1, max(0, .97 - left) * 1.6, y - .005, cut=.45)


def _on_laps(m, layers, frame, left, y, foot, rise):
    """The same on lapped boards: each carries its own strip of the paint and leans as the board does, and under its edge there is none."""
    x0, z0, x1, z1 = frame
    joints = foot + rise * np.arange(math.ceil((z0 - foot) / rise), math.ceil((z1 - foot) / rise))
    strips = [[oblong(x1 - x0, .009, (x0 + x1) / 2, v - .002)] for v in joints]
    out = lambda q: .0225 - .016 * ((q[:, 1] - foot) / rise % 1)                     # how far a board of that height stands out of the wall
    worn = _patchy(m, left, .05)
    writing.flat(m, "wallpaint", [*layers, ("-", strips)], fade=worn, vary=.02, over=lambda q: (np.stack([q[:, 0], y - out(q), q[:, 1]], -1), np.repeat([[0., -1, 0]], len(q), 0)))


# cloth --------------------------------------------------------------------------------------------------------

def _hung(w, h, sag, out, a):
    """Where each point of a cloth goes that is tied by its top corners: it sags, folds run in from the corners, and its foot blows out a little."""
    def spot(q):
        u, v = q[:, 0] / w * 2, -q[:, 1] / h
        near = 1 - np.abs(u)
        fold = .04 * np.sin(np.arctan2(v * h + .02, near * w / 2 + .05) * 11 + a) * np.exp(-near * 1.7) * np.clip((v + near) * 3, 0, 1) + .02 * np.sin(q[:, 0] * 9 + a) * v
        return np.stack([q[:, 0] * .99, -out - .07 * (1 - u * u) * v - fold, q[:, 1] - sag * (1 - u * u) * (1 + .25 * v)], -1)
    return spot


def banner(m, text="LOBSTER SEASON", w=3.4, h=.75, x=0., z=3., second=None, font="heavy", ink="red", edge="navy", tint="cream", pictures=("lobster", "lobster"), sag=.12, reach=.45, out=.12, plain=False):
    """A cloth banner tied by its corners to eye bolts reach beyond its ends. x, z is the middle of its top edge before it sags. 4,000 triangles; 3,500
    without the pictures. plain=True, for a street of them, is 400 to 1,100, without pictures or an edge round the letters."""
    fine, pad, hung = (.08, h * .3, _strung) if plain else (None, h * .95 if pictures else .14, _tied)
    shape, layers = oblong(w, h, 0, -h / 2), []
    words = moved(lay(text, font, fit=(w - 2 * pad, h * (.44 if second else .6)), fine=fine), 0, -h * (.38 if second else .5))
    words = [[q + (0, h * .035 * math.sin(k * 1.3)) for q in word] for k, word in enumerate(words)]
    if not plain:
        layers = [(shade(tint, .74), [[grow(shape, -.03), grow(shape, -.036)[::-1]]])] + _at_ends(pictures, w, h, pad) + [(edge, grown(words, h * .03))]
    layers = [(tint, [[shape]])] + layers + [(ink, words)] + _second(second, 0, -h * .8, w - 2 * pad, h * .24, edge, fine)
    with m.at(x, 0, z):
        hung(m, layers, shape, w, h, _hung(w, h, sag, out, m.rnd(0, 6)), reach)


def _at_ends(pictures, w, h, pad):
    """A drawing at either end of a banner, or none."""
    return [(p, moved(q, s * (w / 2 - pad * .52), -h * .84, size=h * .7)) for s, name in zip((-1, 1), pictures or ()) for p, q in drawing(name)]


def _strung(m, layers, shape, w, h, spot, reach):
    """The same as _tied with a fifth of the work: fewer folds, and cords that end in a hook."""
    step, rough = np.array([(.004, 0), (0, .004)]), m.rnd(0, 6)
    dirt = lambda q: .1 + .25 * np.exp(-(q[:, 1] + h) / h / .25) * (1 + .5 * np.sin(q[:, 0] * 3 + rough))
    writing.flat(m, "canvas", layers, cuts=_net(shape, .45), tone=lambda q: 1 - GRIME * dirt(q)[:, None], over=lambda q: (spot(q), unit(np.cross(*(spot(q + d) - spot(q - d) for d in step)))))
    for s, v in ((-1, 0), (1, 0), (-1, 1), (1, 1)):
        a, b = spot(np.array([(s * w / 2, -h * v)]))[0], np.array([s * (w / 2 + reach), -.03, .06 - v * (h + .12)])
        tube(m, "canvas", hang(a, b, .02, 3), .005, 3, end="none", tint="bone")
        beam(m, "zinc", b + (0, .03, 0), b - (0, .015, 0), .02, .02, bevel=0)


def _tied(m, layers, shape, w, h, spot, reach):
    """The cloth itself, its eyelets, and the cords from its corners to eye bolts in the wall. Rain has left its tide marks low down."""
    step, damp, blotch = np.array([(.004, 0), (0, .004)]), m.rnd(0, 6), _patchy(m, .5, .5)
    grime = lambda q: .1 * blotch(q) + .3 * np.exp(-(q[:, 1] + h) / h / (.16 + .1 * np.sin(q[:, 0] * 4 + damp))) + .2 * np.exp(-(w / 2 - np.abs(q[:, 0])) / .12)
    writing.flat(m, "canvas", layers, cuts=_net(shape, .17), tone=lambda q: 1 - GRIME * grime(q)[:, None], over=lambda q: (spot(q), unit(np.cross(*(spot(q + d) - spot(q - d) for d in step)))))
    for s, v in ((-1, 0), (1, 0), (-1, 1), (1, 1)):
        a, b = spot(np.array([(s * (w / 2 - .03), (.03 - h) * v - .03 * (1 - v))]))[0], np.array([s * (w / 2 + reach), -.035, .06 - v * (h + .12)])
        hoop(m, a, OUT, .016, .005, "zinc", 8)
        rope(m, hang(a, b, .02, 5), .005, 4)
        hoop(m, b, (0, 0, 1), .018, .005, "zinc", 8, None)
        bolts(m, [(b[0], 0, b[2])], OUT, .014)


def flag(m, kind="flag_sol", high=.8, x=0., y=0., z=2.6, pole=1.9, mast=False, wind=.35, tint="white", plain=False):
    """A flag from the signs picture on its pole. The pole leans out of a wall at x, z; or, with mast, one that long stands at x, y on the
    ground, whatever z is: m.at(0, 0, z) puts it higher.
    590 triangles, plain 100."""
    (u0, v0, u1, v1), wide, tall, stuff = place(kind)
    way, droop, r = (np.array([0, 0, 1.]), 60, .024) if mast else (unit((0, -.75, .66)), 88, .014)
    (rows, cols, seg, few), droop, a = (4, 9, 6, 5) if plain else (8, 15, 9, 8), math.radians(droop * (1 - wind)), m.rnd(0, 6)
    fly = np.array([math.cos(droop), 0, -math.sin(droop)])
    t, s = np.meshgrid(np.linspace(0, 1, rows), np.linspace(0, 1, cols), indexing="ij")
    wave = high * s ** .7 * (.1 * np.sin(s * 9 - t * 1.6 + a) + .05 * np.sin(s * 17 + t * 2.5))
    p = way * (pole - .05) - way * (t * high)[..., None] + fly * (s * high * wide / tall * .96)[..., None] + unit(np.cross(way, fly)) * wave[..., None]
    with m.at(x, y, z * (not mast)):
        m.grid(stuff, p, net_normals(p), np.stack([u0 + (u1 - u0) * s, v1 - (v1 - v0) * t], -1))
        rod(m, "gloss", way * 0, way * pole, r, seg, tint=tint)
        lathe(m, "gloss", [(0, -.01), (.03, .015), (.03, .035), (0, .06)], *(way * pole), few, limit=100, tint="gold")
        for k in () if plain else (.07, high + .03):
            hoop(m, way * (pole - k), way, r + .006, .004, "iron", 7, "black")
        rod(m, "iron", way * 0, way * .14, r + .01, few, tint="black")
        if plain:
            return
        with m.at() if mast else m.facing((0, 0, 0), (1, 0, 0), (0, 0, 1)):
            lathe(m, "iron", [(r * 5, 0), (r * 5, .012), (r + .01, .022), (0, .024)], seg=10, tint="black")      # closed: the pole leans
            bolts(m, [(r * 3.4 * c, r * 3.4 * d, .013) for c, d in ((1, 0), (-1, 0), (0, 1), (0, -1))], (0, 0, 1), .007, "iron", "black")


def bunting(m, a=(-3, 0, 3.), b=(3, 0, 3.), sag=.35, paints=("red", "yellow", "royal", "white", "green"), size=.2, signals=False):
    """Little flags on a line between two points, a triangle each; or the signal flags that ships are dressed with, two each. 30 triangles a metre."""
    line, (u0, v0, u1, v1) = hang(a, b, sag, max(2, round(math.dist(a, b) / size / 1.25))), place("signals")[0]
    tube(m, "canvas", line, .003, 3, "none", tint="cream")
    for k, (p, q) in enumerate(zip(line[:-1] * .9 + line[1:] * .1, line[1:] * .9 + line[:-1] * .1)):
        down = np.array([0, 0, -size]) + unit(np.cross(q - p, (0, 0, 1))) * size * m.rnd(-.4, .4)
        n, (i, j) = unit(np.cross(down, q - p)), (u0 + (u1 - u0) * (k * 5 % 12 + f) / 12 for f in (.04, .96))
        if signals:
            m.quads("atlas_signs_cut", [(p + down, q + down, q, p)], [(i, v0), (j, v0), (j, v1), (i, v1)], np.repeat(n[None, None], 4, 1))
        else:
            m.put("canvas", [p, (p + q) / 2 + down * 1.25, q], [(0, 1, 2)], np.repeat(n[None], 3, 0), [(0, size), (size / 2, 0), (size, size)], tint=paints[k % len(paints)], vary=.06)


# from the signs picture ---------------------------------------------------------------------------------------

def _picture(m, piece, w, h, y=0., n=1, bend=None, under=None):
    """A piece of the signs picture about 0, 0 at y. bend takes the points of its net, 0 to 1 each way, and says how far each comes out. under is the paint of its
    other side, for a sheet that one can look behind."""
    (u0, v0, u1, v1), _, _, stuff = place(piece)
    i, j = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1), indexing="ij")
    p = np.stack([(j - .5) * w, y - (bend(j, i) if bend else 0 * j), (i - .5) * h], -1)
    way = net_normals(p)
    m.grid(stuff, p, way, np.stack([u0 + (u1 - u0) * j, v0 + (v1 - v0) * i], -1))
    if under and not look(stuff)["two"]:
        m.put("smooth", p - way * .0002, net_cells(p)[:, ::-1], -way, tint=under)          # cut along the same diagonals, or the two would poke through each other


def notice(m, piece="no_parking", x=0., z=1.6, w=None, hold=None, trim="varnish", lean=None, y=0., rust=.6):
    """A piece of the signs picture, w wide or as it was drawn, its middle at x, z on a face at y. hold, chosen by what the piece is made of: paper (pinned, its
    corners lifting), plate (sheet metal on bolts), frame (timber round it), pole (a plate on a steel post that stands on z = 0), stuck (a sticker, or spray
    on the wall). rust is what has run down the wall from a plate: 0 for one that hangs on a chain or a gate. 120 to 180 triangles, stuck 2."""
    _, wide, tall, _ = place(piece)
    words, w = (PIECES | CUT)[piece].split(), w or wide
    hold = hold or dict(paper="paper", metal="plate", wood="frame", chalk="frame", plastic="plate").get(words[3], "stuck")
    with m.at(x, y, z, lean=m.rnd(-1.6, 1.6) if lean is None else lean):
        HUNG[hold](m, piece, w, tall * w / wide, _holes(words, w, tall * w / wide), trim, z, rust)


def _holes(words, w, h):
    """Where a piece has screw heads painted on, so that real ones can cover them; or just inside its corners."""
    if "bolts" not in words:
        return _corners(w, h, .03)
    k = words.index("bolts") + 1
    a, n = float(words[k]) / float(words[0]) * w, (words[k + 1:] or ["4"])[0]
    return {"4": _corners(w, h, a), "2": [(0, h / 2 - a), (0, a - h / 2)], "1": [(w / 2 - 2 * a, h / 2 - a), (2 * a - w / 2, h / 2 - a)]}[n]


def _pinned(m, piece, w, h, spots, *_):
    _paper(m, piece, w, h)
    bolts(m, [(p * .9, -.008, q * .94) for p, q in spots], OUT, .005, "zinc", "gold", plain=True)


def _paper(m, piece, w, h, lift=.05, wave=.004):
    """A sheet on a wall: it waves a little, and its corners lift by up to so much of its size. Whoever stands beside one that lifts sees its back."""
    up, a = [m.rnd(.1, 1) * lift * min(w, h) for _ in range(4)], m.rnd(0, 6)
    corner = lambda u, v, s, t: np.clip((abs(u - s) + abs(v - t)) * 2 - 3.1, 0, 1)
    bend = lambda u, v: wave * (1 + np.sin(u * 7 + v * 4 + a)) + sum(k * corner(u, v, s, t) for k, s, t in zip(up, (0, 1, 0, 1), (0, 0, 1, 1)))
    _picture(m, piece, w, h, -.006, 5, bend, "#d8d2c2" if lift else None)


def _plated(m, piece, w, h, spots, trim, z, rust, y=-.014):
    _slab(m, "zinc", oblong(w, h), [], y, .003, None)
    _picture(m, piece, w, h, y - .0005)
    bolts(m, [(a, y, b) for a, b in spots], OUT, .009 if min(w, h) > .2 else .005)
    bolts(m, [(a, -.001, b) for a, b in spots], OUT, .011, "zinc", plain=True, foot=True)          # on a post that is narrower than the plate they show
    if rust:
        stain(m, "rustwide", 0, -h / 2 + .01, w * .8, h * .5, rust)


def _poled(m, piece, w, h, spots, trim, z, _):
    _slab(m, "zinc", oblong(w, h), [], -.032, .003, None)
    _picture(m, piece, w, h, -.0325)
    bolts(m, [(a, -.032, b) for a, b in spots], OUT, .009)
    beam(m, "zinc", (0, -.014, -z - .1), (0, -.014, h / 2 + .03), .045, .028, up=OUT, bevel=.004)


def _boxed(m, piece, w, h, spots, trim, *_):
    _slab(m, "varnish", oblong(w, h), [], -.03, .026, None)
    _picture(m, piece, w, h, -.0305)
    stuff, tint = ("varnish", None) if trim == "varnish" else ("gloss", trim)
    sweep(m, stuff, [(-.012, -.02), (.03, -.02), (.03, .03), (.022, .038), (-.005, .038), (-.012, .03)], _up(oblong(w, h), -.022), up=OUT, closed=True, tint=tint)


HUNG = dict(paper=_pinned, plate=_plated, frame=_boxed, pole=_poled, stuck=lambda m, piece, w, h, *_: _picture(m, piece, w, h, -.005))


def posted(m, x=0., z=1.5, w=2.6, h=1.3, count=6, pieces=("poster_music", "poster_regatta", "poster_crab", "poster_marlin", "poster_domino", "lost_parrot", "notice"), y=0.):
    """A stretch of wall where everybody pastes posters: scraps of the old ones, then newer ones over them, none quite straight. 50 triangles each.

    They lie flat, 4 mm apart, so that none comes through its neighbour, the scraps 1.5; only those on top may lift their corners.
    """
    for k, u in enumerate(np.linspace(-.5, .5, max(2, round(w / .9)))):
        with m.at(x + u * (w - .7), y + .0035 - .0015 * (k % 4), z + m.rnd(-.2, .2) * h, lean=m.rnd(-9, 9)):
            _picture(m, "scraps", .9, .9, -.005)
    sheets = max(3, math.ceil(.7 * (count - 1) / w) + 1)                # as many as lie over one another somewhere
    for k, u in enumerate(np.linspace(-.5, .5, count)):
        piece = pieces[k % len(pieces)]
        _, wide, tall, _ = place(piece)
        with m.at(x + u * (w - wide), y - .004 * (k % sheets) - .002, z + m.rnd(-.5, .5) * max(h - tall, .1), lean=m.rnd(-4, 4)):
            _paper(m, piece, wide, tall, .06 * (k % sheets == sheets - 1), .001)


def number(m, text="127", x=0., z=1.7, high=.13):
    """A house number in glazed tiles, one for each digit, set in a wall. 40 triangles each. Letters are in fittings.house_number(kind="tile")."""
    (u0, v0, u1, v1), wide, text = place("digits")[0], high * .76, WORDS.of(str(text))
    u0, u1, text = (u1, u0, text[::-1]) if turned() else (u0, u1, text)          # the digits lie in a row in their picture
    for k, c in enumerate(text):
        with m.at(x + (k - (len(text) - 1) / 2) * wide, 0, z, lean=m.rnd(-.8, .8)):
            box(m, "gloss", (-wide * .48, -.012, -high * .49), (wide * .48, 0, high * .49), bevel=.003, hide="kf", tint="cream")
            a, b = (u0 + (u1 - u0) * (int(c) + s) / 10 for s in ((.97, .03) if turned() else (.03, .97)))
            m.quads("atlas_signs", [_up(oblong(wide * .94, high * .97), -.0122)], [(a, v0), (b, v0), (b, v1), (a, v1)])


def sandwich(m, front="chalk_specials", back=None, w=.62, h=1.05, x=0., y=0., turn=0., lines=None, font="hand"):
    """Two framed boards hinged at the top, standing on the pavement, the front towards -y, with a piece of the signs picture on each side. 830 triangles. lines, as in chalkboard, are
    written on the front instead, in any language; the back is then bare slate unless back names a piece. 17 triangles a letter more."""
    with m.at(x, y, h * .975, turn=turn):
        for side, piece in ((0, front), (180, back or front)):
            with m.at(turn=side), m.at(0, -.014, 0, tip=-12.5):
                for s in (-1, 1):
                    beam(m, "varnish", (s * (w / 2 - .02), 0, -h), (s * (w / 2 - .02), 0, 0), .04, .024, up=OUT, bevel=.003)
                    box(m, "iron", (s * w * .28 - .025, -.0135, -.05), (s * w * .28 + .025, -.0125, .006), bevel=0, tint="black")
                for z in (-.02, -h * .88):
                    beam(m, "varnish", (-w / 2 + .04, 0, z), (w / 2 - .04, 0, z), .04, .022, up=OUT, bevel=.003, end="none")
                with m.at(0, 0, -h * .45):
                    _slab(m, "varnish", oblong(w - .08, h * .84), [], -.004, .008, None)
                    _face(m, piece, lines and not (side and back), () if side else lines, w - .08, h * .84, font)
        for s in (.02 - w / 2, w / 2 - .02):
            chain(m, (s, -h * .1, -h * .5), (s, h * .1, -h * .5), .04, .003)


def _face(m, piece, written, lines, w, h, font):
    if written:
        return _chalked(m, lines, w, h, -.0045, font)
    return _picture(m, piece, w, h, -.0045)


def chalkboard(m, lines=(("TODAY", "butter"), ("CONCH SALAD | 9", "chalk"), ("LIME PIE | 4", "chalk")), x=0., z=1.6, w=.8, h=1., y=0., font="hand", frame="varnish", tint=None, slate=SLATE):
    """A framed blackboard on a wall, its middle at x, z, with a menu in any language. lines: (words, paint) from the top down, each as large as its share of the
    board allows; what stands after a | goes to the right edge, such as a price. 50 triangles and 17 a letter. It is shut behind."""
    with m.at(x, y, z):
        _chalked(m, lines, w, h, -.012, font, slate)
        m.quads("bare", [[(w / 2, -.005, -h / 2), (-w / 2, -.005, -h / 2), (-w / 2, -.005, h / 2), (w / 2, -.005, h / 2)]], tint="tan")
        for s in (-1, 1):
            beam(m, frame, (s * (w / 2 + .015), -.014, -h / 2 - .035), (s * (w / 2 + .015), -.014, h / 2 + .035), .045, .028, up=OUT, bevel=0, tint=tint)
            beam(m, frame, (-w / 2 - .008, -.014, s * (h / 2 + .015)), (w / 2 + .008, -.014, s * (h / 2 + .015)), .04, .028, up=OUT, bevel=0, tint=tint)


def _chalked(m, lines, w, h, y, font, slate=SLATE):
    """The blackboard itself about 0, 0 with its words."""
    m.quads("paint", [[(-w / 2, y, -h / 2), (w / 2, y, -h / 2), (w / 2, y, h / 2), (-w / 2, y, h / 2)]], tint=slate)
    deep = (h - .06) / max(len(lines), 1)
    for k, (words, ink) in enumerate(lines):
        (left, _, right), high = (part.strip() for part in words.partition("|")), deep * .62
        for text, side, room in ((left, -1, .68) if right else (left, 0, .9), (right, 1, .2)):
            if text:
                word = lay(text, font, fit=(w * room, high), fine=.06)
                high = size_of(word)[1] * 1.05                                                       # the price no larger than the dish
                writing.flat(m, "paint", [(ink, moved(word, side * (w * .45 - size_of(word)[0] / 2), h / 2 - .03 - deep * (k + .5)))], y - .0015)


def plank_menu(m, rows=(("GROUPER", "14"), ("CONCH", "12"), ("KEY LIME PIE", "6")), x=0., z=2., w=.75, high=.17, y=0., tints=("royal", "cream", "red", "gold"), inks=("cream", "red", "cream", "navy"), font="marker"):
    """A painted board for every dish, nailed up one under the other on two battens, none quite straight; z is the top. 44 triangles a board and 17 a letter."""
    foot = z - len(rows) * (high + .02)
    for s in (-.3, .3):
        beam(m, "bare", (x + s * w, y - .015, foot - .05), (x + s * w, y - .015, z + .05), .05, .03, up=OUT, bevel=0, tint="tan")
    for k, (dish, price) in enumerate(rows):
        with m.at(x + m.rnd(-.02, .02), y - .046, z - (k + .5) * (high + .02), lean=m.rnd(-1.8, 1.8)):
            box(m, "paint", (-w / 2 - m.rnd(0, .03), -.008, -high / 2), (w / 2 + m.rnd(0, .03), .014, high / 2), bevel=.004, cut=9, tint=tints[k % len(tints)], vary=.06)
            for text, side, room in ((dish, -1, .72 if price else .92), (price, 1, .2)):
                if text:
                    word = lay(text, font, fit=(w * room, high * .5), fine=.06)
                    writing.flat(m, "paint", [(inks[k % len(inks)], moved(word, side * bool(price) * (w * .46 - size_of(word)[0] / 2), 0))], -.0095)


# the big ones -------------------------------------------------------------------------------------------------

def on_roof(m, text="MARINA", high=.9, font="heavy", tint="red", side="cream", lift=.7, back=1.1, slope=0., lamps=3, rust=.5, plain=False, lights=True):
    """Big letters on a steel lattice standing on a roof, stayed from behind, with barn lamps over them. lift is the gap below them, slope how much the roof
    rises for each metre back. Its middle stands on 0, 0 and it faces -y. 3,700 triangles for six letters, 1,500 of them in the lamps; with plain lamps 2,700."""
    letters = moved(lay(text, font, high), 0, lift + high / 2)
    w, top = size_of(letters)[0] + .2, lift + high
    writing.raised(m, "gloss", letters, .1, -.045, tint, side, back=True, loose=.8)
    _rusty(m, letters, -.145, rust)
    for z in (lift + high * .1, lift + high * .86):
        beam(m, "iron", (-w / 2, -.02, z), (w / 2, -.02, z), .06, .045, **STEEL)
    stops = np.linspace(-w / 2 + .1, w / 2 - .1, max(2, round(w / 1.15) + 1))
    for x, before in zip(stops, [None, *stops]):
        beam(m, "iron", (x, .03, .006), (x, .03, top + .1), .06, .055, **STEEL)
        beam(m, "iron", (x, .05, lift + high * .72), (x, back, slope * back), .045, .045, **STEEL)
        for spot in ((x, .03, 0), (x, back, slope * back)):
            box(m, "iron", np.add(spot, (-.09, -.09, 0)), np.add(spot, (.09, .09, .014)), bevel=.003, tint="rust")
            bolts(m, [np.add(spot, (s * .06, s * .05, .014)) for s in (-1, 1)], (0, 0, 1), .012)
        for a, b in ((.06, lift), (lift, .06)) if before is not None else ():
            rod(m, "iron", (before, .065, a), (x, .065, b), .011, 5, tint="rust")
    for x in (np.arange(lamps) + .5) / max(lamps, 1) * w - w / 2:
        beam(m, "iron", (x, .0, lift + high * .8), (x, .0, top + .28), .035, .03, **STEEL)
        gooseneck(m, x, -.015, top + .2, reach=.5, plain=plain, lights=lights)
        with m.at(x, -.0145, top + .2, tip=90):                                                          # the plate that it is screwed to, from behind
            lathe(m, "steel", [(0, 0), (.055, 0)], seg=7 if plain else 12, tint="bottle")


def over_arch(m, text="MERCADO PUERTO ROSA", w=4., rise=.7, high=.3, font="slab", ink="cream", tint="teal", trim="yellow", side="charcoal", z=3., feet=.35, age=.5):
    """A name over an arcade or a gate: a curved board w from end to end, its ends at z and its middle rise higher, strapped to the pillars under it.
    3,500 triangles."""
    r, half = (w * w / 4 + rise * rise) / rise / 2, 2 * math.atan2(2 * rise, w)          # half of the arc, as an angle: more than 90 degrees in a horseshoe
    high *= min(1, half * r * 1.84 / size_of(lay(text, font, high))[0])
    t, middle = np.linspace(-half, half, max(15, round(half * 14))), r * math.cos(half)
    edge = [np.stack([(r + s * high * .85) * np.sin(t), (r + s * high * .85) * np.cos(t) - middle], -1) for s in (-1, 1)]
    shape, y = np.concatenate([edge[0], edge[1][::-1]]), -.052
    words = moved(bowed(moved(lay(text, font, high), 0, high / 2), r - high / 2), 0, r - high / 2 - middle)
    with m.at(0, 0, z):
        _slab(m, "paint", shape, [(tint, [[shape]])], y, .04, tint)
        _flaked(m, [shape], y, age)
        _drips(m, words, y, high * .3)
        _framed(m, w, 0, shape, y, trim, .045, .035)
        writing.raised(m, "gloss", words, .04, y, ink, side, loose=.5)
        for a in (.16 - w / 2, w / 2 - .16):
            beam(m, "iron", (a, -.006, -feet - high * .6), (a, -.006, high * .3), .07, .01, **STEEL)
            _screws(m, [(a, -feet - high * .5), (a, -feet * .6 - high * .5)], -.011, .012, .2)

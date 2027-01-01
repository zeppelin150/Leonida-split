"""Signs on boards and signs in letters: painted boards, hanging signs, planks, raised letters, neon. Roof signs, names over arches, paint on walls, banners,
flags, posters, plates and pavement signs are in signs_more.py.

In a wall's frame: x along, z up, the wall at y = 0, faces looking out to -y. Words, drawings (drawings.DRAWN, pictures.signs.DRAWN) and paints come from whoever uses them.
Everything has hung in salt and sun for ten years, and is held up by something you can see.
"""
import importlib
import math

import numpy as np

from shop import letters as writing
from shop.colour import shade, to_eye
from shop.colour import tint as light
from shop.letters import grown, lay, moved, size_of
from shop.mesh import Model
from shop.outline import area, circle, clip, creased, fill, grow, lines, oblong, rounded
from shop.solids import beam, box, lathe, rod, sweep, tube
from shop.solids import plate as slab
from shop.stuffs import add

from .drawings import drawing
from .fittings import bolts, chain, hang, hoop, rope
from .lamps import glow, gooseneck
from .wear import band, patches, stain

OUT, GRIME = (0., -1, 0), np.array((.72, .9, 1.1))                     # which way a wall looks; how much of red, green and blue dirt takes away
LAYER = .006                                                           # how far words stand in front of a board, with room for its chips behind them
STEEL = dict(up=OUT, bevel=.003, tint="charcoal")
MOVED = dict(on_roof="signs_more", over_arch="signs_more", cutout="crests")
NEONS = {"red": (1., .07, .03), "orange": (1., .3, .03), "yellow": (1., .7, .08), "pink": (1., .1, .45), "blue": (.08, .3, 1.), "aqua": (.1, .9, .85), "green": (.1, 1., .2), "white": (1., .85, .7)}
for _name, _light in NEONS.items():
    add(f"neon_{_name}", None, gain=1., rough=.4, dirt=0., glow=_light)


def __getattr__(name):
    """These went to other files. Whoever asks for them here still gets them."""
    if name in MOVED:
        return getattr(importlib.import_module(f".{MOVED[name]}", __package__), name)
    raise AttributeError(f"signs has no {name}")


# what every sign is made with ---------------------------------------------------------------------------------

def _up(p, y):
    """Flat points stood upright at a depth."""
    return np.stack([p[:, 0], np.full(len(p), float(y)), p[:, 1]], -1)


def _ink(tint):
    """A paint that can be read on this one."""
    return "navy" if light(tint) @ (.21, .72, .07) > .2 else "cream"


def _corners(w, h, inset, z=0.):
    return [(s * (w / 2 - inset), z + v * (h / 2 - inset)) for s in (-1, 1) for v in (-1, 1)]


def _screws(m, spots, y=0., r=.011, rust=.14):
    """Bolt heads at x, z on a face at y, each with the brown run that salt has drawn below it."""
    bolts(m, [(x, y, z) for x, z in spots], OUT, r)
    for x, z in spots:
        stain(m, "rustrun", x, z, r * m.rnd(6, 10), rust * m.rnd(.6, 1.4), .75, y)


def _net(shape, gap=.3):
    """Lines to cut a face along, so that dirt and folds have corners to land on; the outer ones lie close to its edge."""
    (x0, z0), (x1, z1) = np.min(shape, 0), np.max(shape, 0)
    return ([[(x, z0 - .01), (x, z1 + .01)] for x in lines(x0, x1, gap, (x0 + .05, x1 - .05))[1:-1]]
            + [[(x0 - .01, z), (x1 + .01, z)] for z in lines(z0, z1, gap, (z0 + .04, z1 - .04))[1:-1]])


def _edge(q, shape):
    """How far points lie from an outline."""
    way = np.roll(shape, -1, 0) - shape
    t = np.clip(((q[:, None] - shape) * way).sum(-1) / (way ** 2).sum(-1), 0, 1)
    return np.linalg.norm(q[:, None] - shape - t[..., None] * way, axis=-1).min(1)


def _patchy(m, left, swing=.1):
    """How much of something there is from place to place."""
    a = m.dice.uniform(0, 6, 3)
    return lambda q: np.clip(left + swing * np.sin(q[:, 0] * 2.3 + a[0]) * np.sin(q[:, 1] * 3.1 + a[1]) + swing * .7 * np.sin(q[:, 0] * 7 + q[:, 1] * 5 + a[2]), 0, 1)


def _slab(m, stuff, shape, layers, y=0., thick=.03, tint="white", both=False, gap=.3):
    """A flat piece: its face at y in one paint or several, darker towards its edges, then the edges and the back, which is the same when both.

    Words and drawings lie LAYER in front of it: cutting them into the face itself would take three times as many triangles.
    """
    shape = np.asarray(shape, float)
    grubby = lambda q: 1 - .42 * GRIME * np.exp(-_edge(q, shape) / .05)[:, None]
    p, n, v, gaps = creased(shape, limit=30)
    m.grid(stuff, np.stack([_up(p, y + thick), _up(p, y)]), np.repeat(_up(n, 0)[None], 2, 0), np.stack(np.broadcast_arrays(v[None], [[thick], [0]]), -1), drop=gaps, tint=shade(tint, .8))
    writing.flat(m, stuff, layers, y, _net(shape, gap), tone=grubby)
    with m.at(0, y * 2 + thick, turn=180):
        if both:
            writing.flat(m, stuff, layers, y, _net(shape, gap), tone=grubby)
        else:
            writing.flat(m, stuff, [(shade(tint, .7), [[shape * (-1, 1)]])], y)


def _flaked(m, loops, y, age):
    """Paint gone from a flat piece of any shape, from its edges first. loops are the closed lines round it."""
    some, near = _patchy(m, .35 + age * .22, age * .18), lambda q: np.min([_edge(q, loop) for loop in loops], 0)
    writing.flat(m, "chips", [(None, [loops])], y - .0028, _net(np.concatenate(loops), .22), fade=lambda q: np.clip(some(q) + age * .3 * np.exp(-near(q) / .04), 0, 1))


def _written(m, stuff, shape, layers, y, age):
    """Words and drawings on a flat piece. Most of its chips are under them, for a sign writer's enamel outlasts the paint it stands on."""
    _flaked(m, [shape], y, age)
    writing.flat(m, stuff, layers, y - LAYER)
    _flaked(m, [shape], y - LAYER, age * .75)


def _drips(m, letters, y, h):
    """Dirt that the rain has washed down from the lowest point of each raised letter."""
    for q in (q for word in letters for q in word if area(q) > 0):
        x, z = q[q[:, 1].argmin()]
        stain(m, "drip", x, z + .004, m.rnd(.04, .09), h * m.rnd(.5, 1.2), m.rnd(.4, .8), y)


def _second(text, x, z, wide, high, paint, fine=None):
    """The smaller line under a name, if there is one, with a rule on either side of it."""
    if not text:
        return []
    words = lay(text, "script", fit=(wide * .84, high), fine=fine)
    half = size_of(words)[0] / 2 + .05
    rule = (wide / 2 - half) * .9
    words = moved(words, x, z) + [[oblong(rule, .012) + (x + s * (half + rule / 2), z)] for s in (-1, 1)] * bool(rule > .05)
    return [(paint, grown(words, high * .02))]


# boards -------------------------------------------------------------------------------------------------------

def board(m, text="THE RUSTY GAFF", w=2.6, h=.75, second=None, font="block", ink="white", tint="teal", edge="frame", trim="bottle", low="yellow", solid=True,
          side="charcoal", picture=None, hold="wall", lift=None, slope=.3, age=.5, lamps=0, plain=False, lights=True, back=False):
    """A painted board with words (a bar | starts a new line) and a smaller second line. edge: frame, rope (round corners) or line (painted).

    solid gives it raised letters with sides of their own colour; otherwise they are painted on. picture puts a drawing in a ring at the left.
    hold: wall (the rain has run dirt down it below the board, so it needs one there), roof (on steel feet, stays running back to a roof that rises slope for
    every metre) or posts. lift is how high its foot is above 0, 0, 0, which is on the ground, or on the roof. 2,100 triangles, 1,600 with painted letters, 4,100 with rope and a drawing. plain=True is a thin board with flat
    letters and no frame, shadows or streaks, for small notices and for under a roof: 200 to 500; back=True shuts it behind where no wall does, as on its posts.
    lights=False: its lamps only glow.
    """
    y, usual = {"wall": (-.06, 2.4), "roof": (0., .16), "posts": (-.03, 1.1)}[hold]
    lift, pad, left = usual if lift is None else lift, .05 + h * .07, h * .86 * bool(picture)
    if plain:
        return _simple(m, [(text, font, ink), (second, "script", low)], w, h, lift, tint, trim, age, hold, slope, back)
    foot = h * .36 if second else pad
    shape = (rounded(w, h, min(.13, h * .2), 4) if edge == "rope" else oblong(w, h)) + (0, h / 2)
    mid, wide = left / 2, w - 2 * pad - left
    words = moved(lay(text, font, fit=(wide, h - pad * .9 - foot)), mid, (foot + h - pad * .9) / 2)
    paint = [(shade(tint, .5), moved(words, .010, -.014)), (ink, words)] * (not solid) + _second(second, mid, h * .2, wide, h * .25, low)
    paint += [(trim, [[grow(shape, -.03), grow(shape, -.045)[::-1]]])] * (edge == "line")
    with m.at(0, 0, lift):
        _slab(m, "paint", shape, _planked(m, shape, tint), y, .03, tint)
        if solid:
            writing.raised(m, "gloss", words, min(.045, .01 + h * .03), y, ink, side, loose=age)
        if picture:
            medallion(m, picture, -w / 2 + pad + h * .38, h / 2, h * .76, y)
        _weather(m, w, h, y, age)
        y -= LAYER
        if paint:
            writing.flat(m, "paint", paint, y)
            patches(m, "chips", .05 - w / 2, w / 2 - .05, .04, h - .04, age * .25, y, cut=.3, low=age * .3)
        band(m, "streaks", .03 - w / 2, w / 2 - .03, h - .02, h * .85, age, y)
        _drips(m, words * solid * (age > 0), y, foot * .8)
        EDGES[edge](m, w, h, shape, y, trim)
        HOLDS[hold](m, w, h, y, lift, slope)
        for x in (np.arange(lamps) + .5) / max(lamps, 1) * w - w / 2:
            beam(m, "iron", (x, y + .05, h * .5), (x, y + .05, h + .17), .04, .03, **STEEL)
            gooseneck(m, x, y + .034, h + .1, reach=.36 - y, lights=lights)


def _simple(m, lines, w, h, lift, tint, rim, age, hold, slope, back):
    """The plain form of board(): one or two lines on a thin board with a painted line round them, flat on its wall or on what holds it up."""
    (text, font, ink), (small, script, low) = lines
    wide, foot = w - .08 - h * .1, h * .28 * bool(small)
    with m.at(0, 0, lift + h / 2):
        lettered(m, [(text, font, ink, 0, foot / 2, wide, h * .76 - foot)] + [(small, script, low, 0, h * .2 - h / 2, wide * .8, h * .2)] * bool(small), w, h, tint=tint, rim=rim, age=age * .5, back=back or hold != "wall")
    if hold != "wall":
        with m.at(0, 0, lift):
            HOLDS[hold](m, w, h, -.03, lift, slope)


def lettered(m, lines=(("TICKETS", "block", "navy", 0, 0, .66, .14),), w=.8, h=.3, shape=None, tint="cream", rim=None, more=(), thick=.03, age=0., back=False, stuff="paint"):
    """A thin board, w by h or sawn to any shape, with words painted flat on it: notices, door plates, menus, directories. Its middle is at 0, 0, its back at y = 0.

    lines: (words, font, paint, x, z, wide, high), each as large as fits in there. rim is the paint of a line round its edge, more other drawings as
    (paint, loops), age how much paint has chipped off. 45 triangles a letter, 17 in lines lower than .12.
    """
    sawn, shape = shape is not None, oblong(w, h) if shape is None else np.asarray(shape, float)
    slab(m, stuff, shape, thick, y=-thick, back=back, tint=tint)
    layers = [*more] + [(rim, [[grow(shape, -.022), grow(shape, -.032)[::-1]]])] * bool(rim)
    for text, font, ink, x, z, wide, high in lines:
        layers.append((ink, moved(lay(text, font, fit=(wide, high), fine=.05 if high < .12 else .025), x, z)))
    writing.flat(m, stuff, layers, y=-thick - .003)
    if age:
        _chipped(m, shape, -thick - .006, age, sawn)


def _chipped(m, shape, y, age, sawn):
    """Paint lost from a board. On a sawn one the chips are cut along its outline, or some would hang in the air beside it."""
    ((x0, z0), (x1, z1)), loose = (shape.min(0) + .03, shape.max(0) - .03), Model("loose") if sawn else m
    loose.dice = m.dice
    patches(loose, "chips", x0, x1, z0, z1, age * .5, y, cut=.3, low=age * .4)
    if sawn and loose.piles:
        p, _, uv, c, _ = loose.piles["chips"].whole()
        for q, at, fade in zip(p.reshape(-1, 4, 3), uv.reshape(-1, 4, 2), c[:, 3].reshape(-1, 4)):
            part = clip(shape, q[:, (0, 2)])
            if len(part) > 2 and area(part) > 1e-6:
                pts, t = fill(part)
                u, v = ((pts - q[0, (0, 2)]) / (q[2] - q[0])[[0, 2]]).T
                some = fade[0] * (1 - u) * (1 - v) + fade[1] * u * (1 - v) + fade[2] * u * v + fade[3] * (1 - u) * v
                m.put("chips", np.insert(pts, 1, q[0, 1], 1), t, [(0., -1., 0.)] * len(pts), at[0] + np.outer(u, at[1] - at[0]) + np.outer(v, at[3] - at[0]), fade=some)


def _planked(m, shape, tint, wide=.25):
    """A face made of boards lying side by side, each a little different."""
    (x0, z0), (x1, z1) = shape.min(0), shape.max(0)
    stops, out = np.linspace(z0, z1, max(1, round((z1 - z0) / wide)) + 1), []
    across = lambda a, b: clip(shape, np.array([(x0 - 1, a), (x1 + 1, a), (x1 + 1, b), (x0 - 1, b)]))
    for a, b in zip([z0 - 1, *stops[1:-1] + .0015], [*stops[1:-1] - .0015, z1 + 1]):                     # a seam between them, none along the edge
        out.append((shade(tint, 1 + m.dice.normal(0, .05)), [[across(a, b)]]))
    return [(shade(tint, .25), [[across(z - .006, z + .006)] for z in stops[1:-1]])] * (len(out) > 1) + out


def _weather(m, w, h, y, age, wide=.25):
    """Paint lost from a board, along its seams and its foot first. The words come after: a sign writer's enamel outlasts the paint it stands on."""
    if age:
        for z in np.linspace(0, h, max(1, round(h / wide)) + 1)[:-1]:
            patches(m, "chips", .03 - w / 2, w / 2 - .03, max(z - .06, .01), z + .06, age * .8, y, cut=.22, low=age * .3)
        patches(m, "chips", .05 - w / 2, w / 2 - .05, .04, h - .04, age * .35, y, cut=.3, low=age * .5)


def _framed(m, w, h, shape, y, trim, wide=.036, proud=.032):
    """A moulding round the edge of a face at y, with a screw in each corner if it is square."""
    line = [(0, -.02), (wide * .4, -.02), (wide * .4, proud * .6), (wide * .2, proud), (-wide * .4, proud), (-wide * .6, proud * .4), (-wide * .6, 0), (0, 0)]
    sweep(m, "gloss", line, _up(shape, y), up=OUT, closed=True, tint=trim, vary=.03)
    _screws(m, _corners(w, h, .006, h / 2) if len(shape) == 4 else [], y - proud + .002, .009, .1)


def _roped(m, w, h, shape, y, trim):
    """Rope round the edge, knotted and looped at each corner."""
    r, t, k = .013 + h * .005, np.linspace(0, 2 * math.pi, 12), np.arange(13)
    rope(m, _up(np.concatenate([grow(shape, r * .3), grow(shape, r * .3)[:1]]), y + .012), r, 7)
    for sx, z, sz in ((-1, 0, -1), (1, 0, -1), (-1, h, 1), (1, h, 1)):
        away = np.array([sx, sz]) / math.sqrt(2)
        hub, side = np.array([sx * w / 2, z]) - away * .02, away[::-1] * (1, -1)
        loop = hub + (.055 * (1 + h * .3) * (1 + np.cos(t)))[:, None] * away + .045 * np.sin(t)[:, None] * side
        coil = hub + away * ((k - 6) * .003)[:, None] + side * (r * 1.9 * np.cos(k * 1.15))[:, None]
        rope(m, np.stack([loop[:, 0], y + .01 + .016 * np.sin(t), loop[:, 1]], -1), r * .85, 5)
        rope(m, np.stack([coil[:, 0], y + .012 - r * 1.9 * np.sin(k * 1.15), coil[:, 1]], -1), r * .8, 5)


EDGES = dict(frame=_framed, rope=_roped, line=lambda m, w, h, shape, y, trim: _screws(m, _corners(w, h, .06, h / 2), y))


def medallion(m, picture="marlin", x=0., z=0., size=.6, y=0., field="cream", swap=None):
    """A drawing in a round field with a rope about it. 700 to 960 triangles."""
    disc = circle(size / 2, 26)
    with m.at(x, y, z):
        _slab(m, "gloss", disc, [(field, [[disc]])], -.018, .018, field)
        _written(m, "gloss", disc, [(p, moved(q, 0, -size * .36, size=size * .72)) for p, q in drawing(picture, swap)], -.018, .5)
        rope(m, _up(np.concatenate([disc, disc[:1]]), -.012), .009 + size * .006, 6)


def _on_wall(m, w, h, y, lift, slope):
    """Battens on the wall, with the board bolted through to them."""
    for x in np.linspace(-w * .38, w * .38, max(2, round(w / 1.3) + 1)):
        beam(m, "dark", (x, y / 2 + .015, .04), (x, y / 2 + .015, h - .04), .05, -y - .031, up=OUT, bevel=0, end="none")
        _screws(m, [(x, .07), (x, h - .07)], y, .009)
    band(m, "streaks", .05 - w / 2, w / 2 - .05, .03, .5 + h * .4, .55)


def _on_slope(m, w, h, y, lift, slope):
    """Black steel feet and stays, bolted down to the roof."""
    for x in np.linspace(-w * .42, w * .42, max(2, round(w / 1.5) + 1)):
        near, far = ((x, y + d, slope * (y + d) - lift) for d in (.05, .4 + h * .8))
        beam(m, "iron", near, (x, y + .05, h * .9), .045, .035, **STEEL)
        beam(m, "iron", (x, y + .05, h * .82), far, .05, .03, **STEEL)
        for spot in (near, far):
            with m.at(*spot, tip=math.degrees(math.atan(slope))):
                box(m, "iron", (-.06, -.06, -.004), (.06, .08, .012), bevel=.002, tint="charcoal")
                bolts(m, [(-.04, .05, .012), (.04, -.04, .012)], (0, 0, 1), .009)


def _on_posts(m, w, h, y, lift, slope):
    for x in (-w * .41, w * .41):
        beam(m, "dark", (x, y + .075, -lift - .4), (x, y + .075, h + .09), .09, .09, up=OUT, bevel=.008, end="bevel")
        _screws(m, [(x, h * .22), (x, h * .78)], y, .013, .18)


HOLDS = dict(wall=_on_wall, roof=_on_slope, posts=_on_posts)


def hanging(m, text="BAIT", w=.8, h=.5, second=None, font="slab", ink="cream", tint="oxblood", trim="yellow", picture=None, oval=False, x=0., z=2.9, arm=True, drop=.16, age=.5, plain=False):
    """A board painted on both sides, on chains from an iron arm that stands out of a wall at x, z. Without the arm it hangs from whatever is above it,
    facing out. 1,400 triangles, 1,000 without the arm, up to 3,800 with a second line. plain=True for a street of them: 300, with a second line up to 950."""
    (fine, many, steps, gap, arms), reach = (.07, 14, 1, 9, _bracket) if plain else (None, 30, 3, .3, _arm), (-w / 2 - .17, w / 2 + .05)
    mid, top, half = -drop - h / 2, -drop - h * (.175 if oval else 0), w * (.2 if oval else .47)
    layers = _face(text, second, picture, w * (.72 if oval else .84), h, mid, font, ink, trim, fine)
    shape = _tablet(w, h, oval, many, steps) + (0, mid)
    with m.at(x, -w / 2 - .17, z, turn=-90) if arm else m.at(x, 0, z):
        if arm:
            arms(m, *reach)
        with m.at(turn=m.rnd(-5, 5), lean=m.rnd(-2.5, 2.5)):
            _slab(m, "paint", shape, [(tint, [[shape]])], -.014, .028, tint, both=True, gap=gap)
            for side in (0, 180):
                with m.at(turn=side):
                    _lettered(m, shape, layers, half, top, h, 0 if plain else age)
            sweep(m, "gloss", [(.012, -.022), (.012, .022), (-.022, .022), (-.022, -.022)], _up(shape, 0), up=OUT, closed=True, smooth=oval, tint=trim)
            _hangers(m, w * .38, top, plain)


def _lettered(m, shape, layers, half, top, h, age):
    """One side of a hanging sign: its words, and what the years have taken off them."""
    if not age:
        return writing.flat(m, "paint", layers, -.014 - LAYER * .6)
    _written(m, "paint", shape, layers, -.014, age)
    return band(m, "streaks", -half, half, top - .01, h * .8, age, -.015 - LAYER)


def _tablet(w, h, oval, many, steps):
    """The outline of a small sign: an oval with so many corners, or a rounded oblong with so many steps to a corner."""
    t = np.linspace(0, 2 * math.pi, many, endpoint=False)
    return np.stack([w / 2 * np.cos(t), h / 2 * np.sin(t)], -1) if oval else rounded(w, h, h * .16, steps)


def _hangers(m, reach, top, plain):
    """What a small sign hangs by on either side: a chain through an eye, or an iron strap."""
    for a in (-reach, reach):
        if plain:
            beam(m, "iron", (a, 0, top + .01), (a, 0, .01), .016, .012, up=OUT, bevel=0, end="none", tint="black")
            continue
        chain(m, (a, 0, .01), (a, 0, top + .032), r=.0045)
        hoop(m, (a, 0, top + .022), (0, 1, 0), .013, .004, "iron", 6, "black")


def _bracket(m, a, b):
    """A plain iron arm along x from a wall at a to b: a bar, a foot and a stay."""
    box(m, "iron", (a, -.025, -.1), (a + .012, .025, .4), bevel=0, hide="l", tint="black")
    beam(m, "iron", (a, 0, .02), (b, 0, .02), .014, .03, bevel=0, tint="black")
    rod(m, "iron", (a + .008, 0, .36), (b - .08, 0, .03), .007, 4, end="none", tint="black")


def _face(text, second, picture, wide, h, z, font, ink, low, fine=None):
    """What is painted on a small sign about z: a drawing over the words, or the words over a smaller line."""
    high, up = (h * .34, h * (-.22 if picture else .1)) if picture or second else (h * .6, 0)
    art = [(p, moved(q, 0, z - h * .06, size=h * .46)) for p, q in drawing(picture)] if picture else []
    return art + [(ink, moved(lay(text, font, fit=(wide, high), fine=fine), 0, z + up))] + _second(second, 0, z - h * .25, wide, h * .24, low, fine)


def _arm(m, a, b):
    """Wrought iron along x from a wall at a to b, with a scroll above it."""
    box(m, "iron", (a, -.03, -.14), (a + .012, .03, .47), bevel=.002, tint="black")
    bolts(m, [(a + .012, 0, z) for z in (-.1, .1, .44)], (1, 0, 0), .009, "iron", "black")
    beam(m, "iron", (a, 0, .02), (b, 0, .02), .014, .03, bevel=.002, tint="black")
    t, u, end = np.linspace(0, math.pi / 2, 9), np.linspace(0, 1, 17)[1:], b - .13
    sweeping = np.stack([end - (end - a - .02) * np.cos(t), .42 - .38 * np.sin(t)], -1)
    curl = np.stack([end + (.075 - .06 * u) * np.sin(u * 8), .115 - (.075 - .06 * u) * np.cos(u * 8)], -1)
    tube(m, "iron", _up(np.concatenate([sweeping, curl]), 0), .007, 5, tint="black")


def planks(m, words=("LIVE BAIT", "COLD BEER", "HOT SHOWERS", "NO CREDIT"), w=1.3, high=.2, x=0., z=1.7, tints=("aqua", "yellow", "coral", "chalk", "royal"),
           fonts=("marker", "block", "hand", "slab"), inks=None, post=False, arrows=False, age=.6):
    """Old boards nailed up one under the other, each in its own paint and its own hand; z is the middle of the top one. post stands them on the ground
    instead of on a wall, still facing -y; arrows gives each a point, left and right in turn. 410 triangles a plank."""
    y, thick, foot, nails = (-.032, .09, -.3, (0,)) if post else (-.052, .03, z - (len(words) - .6) * (high + .025), (-.32 * w, .32 * w))
    for s in nails:
        beam(m, "dark", (x + s, y + .022 + thick / 2, foot), (x + s, y + .022 + thick / 2, z + high * .7), max(thick, .06), thick, up=OUT, bevel=.005, end="bevel")
    for k, word in enumerate(words):
        tint, point = tints[k % len(tints)], (-1, 1)[k % 2] * arrows
        with m.at(x, 0, z - k * (high + .025), lean=m.rnd(-2.4, 2.4)):
            _plank(m, word, w * m.rnd(.86, 1.05), high * m.rnd(.9, 1.08), y, tint, inks[k % len(inks)] if inks else _ink(tint), fonts[k % len(fonts)], point, age)
            bolts(m, [(s + d, y - LAYER, v * high) for s in nails for d, v in ((-.015, -.27), (.015, .25))], OUT, .006, "iron", "rust", plain=True)


def _plank(m, word, w, h, y, tint, ink, font, point, age):
    """One board with a word on it, its ends sawn roughly or brought to a point."""
    ends = [[(s * w / 2, -s * h / 2), (s * (w / 2 + h * .55), 0), (s * w / 2, s * h / 2)] if s == point
            else [(s * (w / 2 + m.rnd(-.014, .01)), s * v) for v in np.linspace(-h / 2, h / 2, 5)] for s in (1, -1)]
    shape = np.array(ends[0] + ends[1])
    _slab(m, "paint", shape, [(tint, [[shape]])], y, .021, tint)
    _written(m, "paint", shape, [(ink, moved(lay(word, font, fit=(w * .8, h * .66)), point * h * .2))], y, age)


# letters ------------------------------------------------------------------------------------------------------

def raised(m, text="MARISCOS", high=.4, x=0., z=2.6, font="slab", tint="teal", side=None, fit=None, arch=0., deep=.05, off=.03, lost=(), rust=.5, bulbs=0., back=False, lights=True):
    """Solid letters standing off a wall on steel pins, the middle of the line at x, z. lost: letters, counted from 0, that have dropped off and left their
    pins and their shape behind. bulbs runs a line of light bulbs along each letter, so many metres apart; lights=False: they only glow. back closes them
    behind, where there is no wall. 230 triangles a letter."""
    letters = moved(lay(text, font, high, fit, arch=arch), x, z)
    kept, gone = ([q for k, q in enumerate(letters) if (k in lost) == dead] for dead in (False, True))
    writing.raised(m, "gloss", kept, deep, -off, tint, side or shade(tint, .55), back=back, loose=.5)
    _rusty(m, kept, -off - deep, rust)
    if gone:
        writing.flat(m, "wallpaint", [("grey", gone)], -.006, fade=_patchy(m, .7, .08))
    if bulbs:
        _bulbs(m, writing.strokes(kept, size_of(kept)[1]), -off - deep, bulbs, lights)
    _pinned_up(m, letters, off, high * .7)


def _pinned_up(m, letters, off, run):
    """Two pins from the wall into each letter, high and low and well inside it, and the rust that runs down from them."""
    for word in letters:
        p, t, _ = writing.fill([word])
        a, b, c = (p[t[:, k]] for k in range(3))
        size, mid = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]), (a + b + c) / 3
        mid = mid[size >= np.quantile(size, .6)]
        for u, v in mid[[mid[:, 1].argmax(), mid[:, 1].argmin()]]:
            rod(m, "iron", (u, 0, v), (u, -off - .006, v), .006, 5, end="none", tint="rust")
            stain(m, "rustrun", u, v, run * .3, run * m.rnd(.7, 1.5), .8)


def _rusty(m, letters, y, much):
    """Paint gone from the faces of solid letters, and only there."""
    if much and letters:
        writing.flat(m, "rustspots", [(None, letters)], y - .003, fade=_patchy(m, .42 + much * .25, .14))


def _bulbs(m, paths, y, gap, lights=True):
    """Light bulbs along lines on a face at y, one in eight of them dead. 30 triangles each."""
    kits = []
    for stuff, tint in (glow(lights), ("gloss", "grey")):
        kits.append(Model("bulb"))
        with kits[-1].facing((0, 0, 0), (1, 0, 0), (0, 0, 1)):
            lathe(kits[-1], stuff, [(.016, 0), (.019, .014), (.012, .028), (0, .033)], seg=6, limit=100, tint=tint)
    for line in paths:
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        at = np.linspace(0, run[-1], max(2, round(run[-1] / gap) + 1))
        for u, v in zip(np.interp(at, run, line[:, 0]), np.interp(at, run, line[:, 1])):
            m.place(kits[m.chance(.12)], [(u, y, v)])


def _glass(m, paths, colour, y, r=.008, lights=True):
    """Glass tubes along lines, 4 cm in front of a face at y, their ends turned back into black sleeves. Without a colour they have gone out."""
    glass, paint = ("steel", "bone") if not colour else (f"neon_{colour}", None) if lights else ("led", tuple(to_eye(NEONS[colour])))
    for line in paths:
        tube(m, glass, np.concatenate([_up(line[:1], y), _up(line, y - .04), _up(line[-1:], y)]), r, 5, "none", tint=paint)
        for (a, b), long, wide, stuff, tint in ((line[0], .024, r * 1.5, "iron", "black"), (line[-1], .024, r * 1.5, "iron", "black"), (line[len(line) // 2], .034, .004, "steel", "white")):
            rod(m, stuff, (a, y, b), (a, y - long, b), wide, 5, tint=tint)


def neon(m, text="BAR", high=.35, colour="red", font="tube", x=0., z=2.4, second=None, low="aqua", panel="box", tint="charcoal", trim="silver", ring="yellow", dead=(), legs=False, lights=True):
    """Writing in neon tubes over the same words in paint, on a deep sheet-iron box. panel: box, tail (a swallow tail at its right end) or None (straight on
    the wall). dead: letters that have gone out. second hangs in a small box of its own below. legs stands it on two steel posts. lights=False: it only glows.
    1,700 triangles for BAR, 3,300 with a second box."""
    letters = lay(text, font, high)
    w, h = np.array(size_of(letters)) + (high * .95, high * .7)
    y = -.14 if panel else 0
    with m.at(x, 0, z):
        if panel:
            _neon_box(m, PANELS[panel](w, h), y, [(shade(NEONS[colour], .3), lay(text, font, high * 1.03, fine=.02))], tint, trim, ring, lights)
            (_legs if legs else _power)(m, w, h, y, z)
        for k, word in enumerate(letters):
            _glass(m, writing.strokes([word], high, .013), None if k in dead else colour, y, lights=lights)
        if second:
            for s in (-.2 * w, .2 * w):
                beam(m, "steel", (s, y + .05, -h / 2 - .12), (s, y + .05, -h / 2 + .02), .03, .01, up=OUT, bevel=0, tint=tint)
            neon(m, second, high * .42, low, font, 0, -h / 2 - .1 - high * .36, panel="box", tint=tint, trim=trim, ring=None, dead=(len(second) - 1,), lights=lights)


PANELS = dict(box=lambda w, h: rounded(w, h, .05, 2), tail=lambda w, h: np.array([(-w / 2, -h / 2), (w / 2 + h * .55, -h / 2), (w / 2 + h * .2, 0), (w / 2 + h * .55, h / 2), (-w / 2, h / 2)]))


def _neon_box(m, shape, y, words, tint, trim, ring, lights):
    """A sheet-iron box 10 cm deep with a bright lip, rust under its top edge, and a tube all round it if ring names a colour."""
    (x0, _), (x1, top) = shape.min(0), shape.max(0)
    _slab(m, "steel", shape, [(tint, [[shape]])], y, .1, tint)
    writing.flat(m, "steel", words, y - LAYER)
    sweep(m, "steel", [(.004, -.02), (.004, .012), (-.008, .012), (-.008, -.02)], _up(shape, y), up=OUT, closed=True, tint=trim)
    stain(m, "rustwide", m.rnd(x0 * .6, x1 * .4), top - .01, (x1 - x0) * .4, top * 1.6, .7, y - LAYER)
    if ring:
        _glass(m, [np.concatenate([grow(shape, -.045), grow(shape, -.045)[:1]])[1:]], ring, y, .006, lights)


def _power(m, w, h, y, z):
    """Irons that hold a neon box off the wall, and the cable that feeds it from a box of its own."""
    for s in (-.35 * w, .35 * w):
        box(m, "iron", (s - .02, y + .1, -h * .36), (s + .02, 0, h * .36), bevel=.002, hide="f", tint="charcoal")
    box(m, "steel", (w * .3, -.09, h / 2 + .1), (w * .3 + .2, 0, h / 2 + .24), bevel=.004, hide="f", tint="grey")
    tube(m, "iron", hang((w * .3 + .05, -.05, h / 2 + .1), (w * .12, y + .05, h / 2), .05, 6), .007, 5, tint="black")
    stain(m, "rustwide", w * .3 + .1, h / 2 + .1, .24, .5, .7)


def _legs(m, w, h, y, z):
    for s in (-.3 * w, .3 * w):
        beam(m, "iron", (s, y + .15, -z), (s, y + .15, h / 2 - .03), .09, .09, up=OUT, bevel=.004, tint="grey")
        bolts(m, [(s, y + .195, v * h) for v in (-.3, .3)], (0, 1, 0), .012)

"""Fittings: what gets screwed to walls, hung under eaves and bolted to decks. Meters, pipes, cables, rails, bollards, straps. Lamps and the porch fan are in lamps.py.

Wall things sit at x, z in a wall's own frame (m.along), its face at y and outside towards -y. Hanging things take the point they hang from; ropes, cables
and pipes take points. age is how much dirt the rain has washed down the wall below: 0 for lamps and hooks, which often hang on beams or indoors (try .5).
"""
import importlib
import math

import numpy as np

from shop.mesh import unit
from shop.outline import arch, rounded
from shop.solids import beam, box, lathe, plate, post, rod, tube

from .wear import stain


MOVED = dict(household=("door_mat", "extinguisher", "gas_bottles", "wind_chime"),
             lamps=("bulb", "gooseneck", "bulkhead", "coach_lantern", "spanish_lantern", "string_lights", "floodlight", "tube_light", "ceiling_fan"))


def __getattr__(name):
    """These went to files of their own, which need what is in here. Whoever asks for them by their old names still gets them."""
    for where, names in MOVED.items():
        if name in names:
            return getattr(importlib.import_module(f".{where}", __package__), name)
    raise AttributeError(f"fittings has no {name}")


def _off(m, x, y, z):
    """A frame on the wall whose z stands out of it, for round things screwed to it."""
    return m.facing((x, y, z), (1, 0, 0), (0, 0, 1))


def _weep(m, x, y, z, w, h, age, kind="rustrun", foot=0.):
    """What the rain has brought down a wall from something screwed to it at z, as far as the wall's foot."""
    if age and z - foot > .04:
        stain(m, kind, x, z, w, min(h * m.rnd(.6, 1.3), z - foot), min(1, age * m.rnd(1., 1.6)), y)


def hang(a, b, sag=.1, n=10):
    """Points along a rope or cable that sinks by sag in its middle."""
    a, b, t = np.asarray(a, float), np.asarray(b, float), np.linspace(0, 1, n + 1)[:, None]
    return a + (b - a) * t - np.array([0, 0, 4 * sag]) * t * (1 - t)


def bend(points, r=.06, n=3):
    """The same path with its corners rounded, as pipe is bent."""
    p = np.asarray(points, float)
    out, t = [p[:1]], np.linspace(0, 1, n + 1)[:, None]
    for a, b, c in zip(p, p[1:], p[2:]):
        cut = min(r, math.dist(a, b) * .45, math.dist(b, c) * .45)
        out.append((b + unit(a - b) * cut) * (1 - t) ** 2 + 2 * b * t * (1 - t) + (b + unit(c - b) * cut) * t ** 2)
    return np.concatenate(out + [p[-1:]])


def spaced(points, gap, mid=False):
    """Spots along a path no further apart than gap, its corners among them; with mid, the middles between those."""
    p, out = [np.asarray(q, float) for q in points], []
    for a, b in zip(p, p[1:]):
        n = max(1, math.ceil(math.dist(a, b) / gap - 1e-6))
        out += [a + (b - a) * (k + .5 * mid) / n for k in range(n)]
    return out if mid else out + [p[-1]]


def rope(m, points, r=.008, seg=6, tint=None, **look):
    """A laid rope through points: always three strands round, however thin it is. 2 x seg triangles a point. One that ends where it began closes without a seam."""
    if len(points) > 3 and math.dist(points[0], points[-1]) < 1e-6:
        return loop(m, "rope", points, r, seg, tint, **look)
    size = r * 2 * math.pi / .1167
    with m.at(size=size):
        tube(m, "rope", np.asarray(points, float) / size, r / size, seg, tint=tint, **look)


def loop(m, stuff, points, r=.01, seg=5, tint=None, **look):
    """A pipe or a rope that closes on itself, through points once round: a tyre, a rim, what is tied round a bale. 2 x seg triangles a point. (A tube that ends where it
    began keeps a slit there.)"""
    p, size = np.asarray(points, float), r * 2 * math.pi / .1167 if stuff == "rope" else 1.
    p, r = (p[:-1] if math.dist(p[0], p[-1]) < 1e-6 else p) / size, r / size
    after, a, middle = np.roll(p, -1, 0), np.linspace(0, 2 * math.pi, seg + 1), p.mean(0)
    way = unit(unit(after - p) + unit(p - np.roll(p, 1, 0)))                         # halfway between the two pieces that meet in a point, however long they are
    side, half = unit(np.cross(way, unit(np.cross(p - middle, after - middle).sum(0)))), (way * unit(after - p)).sum(1)
    n = np.cos(a)[None, :, None] * side[:, None] + np.sin(a)[None, :, None] * np.cross(way, side)[:, None]
    wide = n + np.cos(a)[None, :, None] * (side * np.where(half < .85, 1 / np.maximum(half, .4) - 1, 0)[:, None])[:, None]         # a mitre at sharp corners
    run = np.append(0, np.cumsum(np.linalg.norm(after - p, axis=1))) + m.rnd(0, 5)
    closed = np.append(np.arange(len(p)), 0)
    with m.at(size=size):
        m.grid(stuff, (p[:, None] + wide * r)[closed], n[closed], np.stack(np.broadcast_arrays(run[:, None], a[None] * r), -1), tint=tint, **look)


def lifted(tip, *edges):
    """How far up goes what is tipped about the middle of its foot, so that it rests on its lowest edge and not under the ground. edges: (how far out, how high) each."""
    a = math.radians(tip)
    return max(out * abs(math.sin(a)) - high * math.cos(a) for out, high in edges) if tip else 0.


def hoop(m, at, up=(0, 0, 1), r=.02, thick=.004, stuff="brass", seg=7, tint="gold"):
    """A ring of wire round the line up: eyelets, curtain rings, pipe collars. 42 triangles."""
    up = unit(up)
    side = unit(np.cross(up, (.3, .9, .1) if abs(up[0]) < .9 else (0, 1, 0)))
    with m.facing(at, side, np.cross(up, side)):
        lathe(m, stuff, [(r - thick, 0), (r + thick * .7, -thick), (r + thick * .7, thick), (r - thick, 0)], seg=seg, limit=200, tint=tint)


def chain(m, a, b, sag=0., r=.004, stuff="iron", tint="black"):
    """Links from a to b, each turned a quarter from the last. 36 triangles a link; a link is 9 r."""
    line, turn = hang(a, b, sag, 24), np.linspace(0, 2 * math.pi, 7)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    count = max(1, round(run[-1] / r / 9))
    at = np.stack([np.interp(np.linspace(0, run[-1], count + 1), run, line[:, k]) for k in range(3)], -1)
    for k, (p, q) in enumerate(zip(at, at[1:])):
        way = unit(q - p)
        side = unit(np.cross(way, (.2, 1, 0) if abs(way[1]) < .9 else (1, 0, 0)))
        with m.facing((p + q) / 2, side if k % 2 else np.cross(way, side), way):
            loop(m, stuff, np.stack([r * 2.4 * np.sin(turn), r * 5.6 * np.cos(turn), 0 * turn], -1), r, 3, tint)


def cable(m, a=(0, 0, 3.), b=(0, -6, 3.3), sag=.35, r=.007, tint="black", lines=1, n=14):
    """A cable slung between two points; lines draws several, a little apart, as between a pole and a house. 110 triangles a line."""
    for k in range(lines):
        tube(m, "rubber", hang(a, b, sag * (1 + .22 * k), n) + np.array([.02 * k, .02 * k, -.015 * k]), r, 4, end="none", tint=tint)


def conduit(m, points=((0, 0, 2.2), (0, 0, 1.2), (.8, 0, 1.2), (.8, 0, .2)), r=.012, tint="silver", boxes=(), straps=.8):
    """Pipe for wires along a wall, its bends rounded, with straps so far apart, 0 for none. boxes: the numbers of the points that get a junction box, from 0. 150 triangles a metre."""
    p = np.asarray(points, float) - (0, r + .003, 0)
    tube(m, "steel", bend(p, r * 5), r, 6, tint=tint)
    for a, b in zip(p, p[1:]):
        for c in spaced((a, b), straps, True) if straps else ():
            hoop(m, c, b - a, r + .002, .003, "steel", 6, tint)
    for k in boxes:
        for half, near, far in ((.055, -.03, r + .003), (.059, -.034, -.03)):
            box(m, "steel", p[k] + (-half, near, -half), p[k] + (half, far, half), bevel=.002, hide="f", tint=tint)


def _few(points, plain, *keep):
    """The outline of a turned piece, or for its light form only the points numbered in keep."""
    return [points[k] for k in keep] if plain else points


def _dial(m, plain):
    """The glass of a meter, z out of its box. The plain one is dark and nobody sees through it."""
    seg = 9 if plain else 14
    lathe(m, "chrome", [(.098, 0), (.098, .02), (.086, .028), (.08, .02) if plain else (.081, .011)], seg=seg, tint="silver")
    if plain:
        return lathe(m, "gloss", [(.084, .024), (.07, .06), (0, .075)], seg=seg, limit=70, tint="#3d4a4c")
    lathe(m, "plastic", [(.082, .012), (0, .012)], seg=seg, tint="white"), box(m, "plastic", (-.045, .005, .012), (.045, .035, .02), bevel=0, tint="charcoal")
    lathe(m, "glass", [(.084, .02), (.078, .07), (.055, .09), (0, .094)], seg=seg, limit=60, tint="haint", fade=.22)


def _weatherhead(m, top, plain, look):
    """The hood at the end of a meter's pipe, and the loops of wire that wait for the cable from the street."""
    with m.at(0, -.05, top - .02, tip=38):
        lathe(m, "steel", [(0, -.03)] + [(.026, -.03), (.05, .01), (.052, .06), (.035, .1), (0, .112)][::2 if plain else 1], seg=7 if plain else 10, limit=60, **look)
    for s in (-1, 1) if plain else (-1, 0, 1):
        wire = [(s * .018, -.08, top), (s * .05, -.16, top - .12), (s * .06, -.27, top - .17), (s * .03, -.33, top - .03), (0, -.34, top + .03)]
        tube(m, "rubber", bend(wire, .09, 1 if plain else 3), .006, 3 if plain else 4, tint="black")


def meter(m, x=0., y=0., z=1.5, top=3.3, foot=.05, tint="silver", age=.5, plain=False, to=None, head=True):
    """An electric meter with a pipe down and one up to a weatherhead, whose wires wait for the cable from the street: to is the point that it comes from, in the wall's
    frame. head=False, for low eaves: the pipe simply goes up into them, without hood or wires. 930 triangles, plain 330, without a head 210; the cable 110 more, plain 60."""
    look = dict(tint=tint)
    with m.at(x, y, 0):
        for lo, hi in (((-.14, -.11, z - .22), (.14, 0, z + .2)), ((-.125, -.117, z - .205), (.125, -.11, z - .07)), ((-.1, -.1, z - .62), (.1, 0, z - .34)))[::2 if plain else 1]:
            box(m, "steel", lo, hi, bevel=.006, hide="f", **look)
        beam(m, "steel", (.115, -.05, z - .5), (.115, -.09, z - .42), .012, .02, bevel=.004 * (not plain), tint="red"), _weep(m, .02, 0, z - .6, .2, .5, age)
        with _off(m, 0, -.11, z + .06):
            _dial(m, plain)
        for a, b in ((z + .2, top), (z - .34, z - .22), (foot, z - .62)):
            rod(m, "steel", (0, -.045, a), (0, -.045, b), .022, 5 + 3 * (not plain), end="none", **look)
        for c in () if plain else (*np.arange(z + .55, top - .1, .8), (foot + z - .62) / 2):
            hoop(m, (0, -.045, c), r=.026, thick=.005, stuff="steel", seg=8, **look)
        if head:
            _weatherhead(m, top, plain, look)
    if to:
        cable(m, (x, y - .34, top + .03), to, n=14 - 6 * plain)


def tap_and_hose(m, x=0., y=0., z=.62, hose="green", loops=4, side=.42, hook=1.15, age=.5, plain=False):
    """A garden tap on its pipe, its hose looped over a hook so far to one side and trailing on. age is the moss on the wall under it: 0 for a house on piers or lattice.
    1,100 triangles, plain 400 with no more than three loops."""
    loops, fine = min(loops, 3) if plain else loops, 1 if plain else 3
    with m.at(x, y, 0):
        tube(m, "zinc", bend([(0, -.02, 0), (0, -.02, z), (0, -.08, z)], .03, fine), .011, 4 + fine)
        lathe(m, "brass", [(.014, -.05), (.019, -.02), (.021, .012), (.01, .03), (.008, .055)], 0, -.1, z, 5 + fine, limit=60, tint="gold")
        hoop(m, (0, -.1, z + .055), r=.026, thick=.007, stuff="steel", seg=5 + fine, tint="red"), box(m, "steel", (-.024, -.105, z + .05), (.024, -.095, z + .06), bevel=0, tint="red")
        _weep(m, .03, 0, z * .8, .5, z * .75, age, "moss")
        a = np.linspace(-.3 * math.pi, 2 * math.pi * loops + .1, loops * (9 if plain else 14))
        wob = 1 + .07 * np.sin(a * 1.13 + m.rnd(0, 6))
        ring = np.stack([side + .19 * wob * np.cos(a), -.05 - .05 * (a - a[0]) / a[-1], hook - .3 * wob + .3 * wob * np.sin(a)], -1)
        first = bend([(0, -.1, z - .05), (0, -.11, z - .36), (side * .45, -.12, z - .5), ring[0] + (-.06, 0, -.1)], .2, fine + 2 * (not plain))
        last = bend([ring[-1], ring[-1] + (.01, -.02, -.2), ring[-1] + (.07, -.03, -.62), ring[-1] + (.2, -.05, -.8)], .2, fine + (not plain))
        tube(m, "plastic", np.concatenate([first, ring, last[1:]]), .0095, 3 if plain else 5, tint=hose)
        rod(m, "brass", last[-1], last[-1] + (.09, -.01, -.02), .013, 6, taper=.6, tint="gold")
        tube(m, "iron", bend([(side, 0, hook + .03), (side, -.13, hook + .01), (side, -.14, hook + .07)], .03, fine), .01, 5, tint="black")


def downpipe(m, x=0., y=0., z0=.06, z1=2.9, r=.038, out=.34, tint="white", plain=False):
    """A round downpipe from a gutter that far out of the wall, with a swan neck, collars and a shoe. 420 triangles, plain 130."""
    path = bend([(x, y - out, z1), (x, y - out, z1 - .08), (x, y - r - .02, z1 - .12 - out * .6), (x, y - r - .02, z0 + .07), (x, y - r - .17, z0)], .07, 1 if plain else 3)
    tube(m, "steel", path, r, 7 if plain else 10, tint=tint)
    for z in np.linspace(z0 + .3, z1 - .25 - out * .6, max(2, round((z1 - z0) / 1.3))):
        if not plain:
            hoop(m, (x, y - r - .02, z), r=r + .004, thick=.008, stuff="steel", seg=10, tint=tint)
        box(m, "steel", (x - r - .03, y - .012, z - .012), (x + r + .03, y, z + .012), bevel=0, hide="f", tint=tint)


def letter_box(m, x=0., y=0., z=None, kind="wall", tint="black", number=None, age=.5):
    """A letter box: wall (sloping lid, a newspaper under it, its middle at 1.25) or post (round-topped, by the kerb, flag up, at 1.05). 290 triangles, a number 190 more."""
    wall, look, z = kind == "wall", dict(tint=tint), z or (1.25 if kind == "wall" else 1.05)
    with m.at(x, y, z):
        if wall:
            box(m, "steel", (-.17, -.1, -.13), (.17, 0, .1), bevel=.006, hide="ft", **look)
            beam(m, "steel", (-.185, -.058, .108), (.185, -.058, .108), .145, .01, up=(0, -.32, .95), bevel=.002, **look)
            box(m, "steel", (-.11, -.106, 0), (.11, -.1, .03), bevel=.002, hide="f", tint="gold")
            for s in (-.1, .1):
                tube(m, "iron", bend([(s, -.02, -.13), (s, -.02, -.21), (s, -.1, -.21), (s, -.1, -.16)], .03), .005, 4, **look)
            rod(m, "plastic", (-.15, -.06, -.17), (.16, -.06, -.17), .03, 8, tint="bone"), _weep(m, 0, 0, -.1, .3, .45, age, "drip", -z)
        else:
            post(m, "dock", 0, .25, -1.35, -.03, .09), box(m, "dock", (-.09, .02, -.03), (.09, .5, -.005), bevel=.003)
            plate(m, "steel", arch(.18, .13, .22, 8), .5, limit=50, **look)
            plate(m, "steel", arch(.165, .13, .21, 8), .008, y=-.008, back=False, **look)
            for lo, hi, paint in (((-.02, -.022, .17), (.02, -.006, .19), "silver"), ((.093, .16, .1), (.099, .18, .3), "red"), ((.093, .1805, .25), (.099, .25, .3), "red")):
                box(m, "steel", lo, hi, bevel=.002, tint=paint)
        if number:
            house_number(m, 0, -.108 if wall else -.01, -.06 if wall else .08, number, .05, "white", "bare")


def proud(m, x=0., z=0., w=.2, h=.2, y=0.):
    """How far out the wall that is drawn already stands behind something w by h about x, z: y, or less where lapped boards, stones or trim stand before it.
    For whatever is thin: notice(m, ..., y=proud(m, x, z, .5, .3))."""
    from shop.letters import skin
    u, v = np.meshgrid(np.linspace(x - w / 2, x + w / 2, 5), np.linspace(z - h / 2, z + h / 2, 5 + round(h / .01)))
    return float(skin(m, np.stack([u.ravel(), v.ravel()], -1), y, .06).min())


def house_number(m, x=0., y=0., z=1.7, number="12", high=.12, tint="black", kind="plate", back="white", font="slab"):
    """A house number in raised figures, on lapped boards too if they are drawn first. kind: plate (an enamel plate), tile (one blue and white tile a figure),
    bare. About 100 triangles a figure."""
    from shop.instead import WORDS, turned
    from shop.letters import lay, raised
    number, deep = WORDS.of(str(number)), 0. if kind == "bare" else .016
    with m.at(x, proud(m, x, z, high * (.74 * len(number) + .4), high * 1.5, y), z):
        if kind == "plate":
            plate(m, "plastic", rounded(high * (.74 * len(number) + .5), high * 1.6, high * .2, 2), .014, y=-.014, tint=back, back=False)
        if kind != "tile":
            return raised(m, "plastic", lay(number, font, high), .008, -deep, tint)
        for k, c in enumerate((np.arange(len(number)) - (len(number) - 1) / 2) * high * 1.5):
            box(m, "plastic", (c - high * .74, -.014, -high * .9), (c + high * .74, 0, high * .9), bevel=.004, hide="f", tint="white")
            with m.at(c, 0, 0):
                raised(m, "plastic", lay(number[::-1][k] if turned() else number[k], font, high), .004, -deep, "royal")


def doorbell(m, x=0., y=0., z=1.2, tint="gold"):
    """A bell push on its plate. 66 triangles."""
    y = proud(m, x, z, .04, .1, y)
    box(m, "brass" if tint == "gold" else "plastic", (x - .022, y - .01, z - .05), (x + .022, y, z + .05), bevel=.004, hide="f", tint=tint)
    with _off(m, x, y - .01, z):
        lathe(m, "plastic", [(.012, 0), (.011, .006), (0, .008)], seg=8, limit=70, tint="white")


def _cowl(m, w, h, tint):
    """A sheet of tin bent over a hole, open below, with an inside and a rim."""
    p = [[(s * w / 2, *v) for v in ((0, -h / 2), (0, h / 2), (-.03, h / 2), (-.16, -h / 2))] for s in (-1, 1)]
    q = np.array([p[0][::-1], p[1], [p[0][3], p[1][3], p[1][2], p[0][2]], [p[0][2], p[1][2], p[1][1], p[0][1]]])
    edge, thin = np.array([p[0][0], p[0][3], p[1][3], p[1][0]]), np.array([.97, .96, 1])
    m.quads("steel", np.concatenate([q, q[:, ::-1] * thin, [[a * thin, b * thin, b, a] for a, b in zip(edge, edge[1:])]]), tint=tint)


def vent(m, x=0., y=0., z=.4, w=.36, h=.26, kind="louvre", tint="white", age=.5):
    """What covers a hole in a wall, its middle at x, z. kind: louvre (slats), grille (iron bars), hood (a cowl open below, 22 triangles), round. 150 to 180."""
    _weep(m, x, y, z - h * .45, w * .9, .5, age, "drip")
    with m.at(x, y, z):
        if kind == "hood":
            return _cowl(m, w, h, tint)
        if kind == "round":
            with _off(m, 0, 0, 0):
                lathe(m, "steel", [(w * .55, 0), (w * .52, .02), (w * .42, .02), (w * .4, .003), (0, .003)], seg=14, tint=tint)
        else:
            box(m, "steel", (-w / 2 + .01, -.006, -h / 2 + .01), (w / 2 - .01, 0, h / 2 - .01), bevel=0, hide="f", tint="umber")
            for s in (-1, 1):
                beam(m, "steel", (s * (w / 2 - .012), -.014, -h / 2), (s * (w / 2 - .012), -.014, h / 2), .028, .024, up=(1, 0, 0), bevel=.003, tint=tint)
                beam(m, "steel", (-w / 2, -.0145, s * (h / 2 - .012)), (w / 2, -.0145, s * (h / 2 - .012)), .024, .028, bevel=.003, tint=tint)
        for c in np.linspace(-.5, .5, max(4, round((w if kind == "grille" else h) / .05)) + 1)[1:-1]:
            if kind == "grille":
                rod(m, "iron", (c * w, -.014, -h / 2), (c * w, -.014, h / 2), .006, 5, end="none", tint=tint)
            else:
                half, tall = {"louvre": (w / 2 - .02, h), "round": (w * .42 * math.sqrt(1 - 3.4 * c * c), w * .84)}[kind]
                beam(m, "steel", (-half, -.013, c * tall), (half, -.013, c * tall), .03, .003, up=(0, -.7, .7), bevel=0, tint=tint)


def box_bracket(m, x=0., y=0., z=.8, out=.24, tint="black"):
    """A scrolled iron bracket under a window box or a shelf, whose underside is at z. 150 triangles."""
    with m.at(x, y, z):
        beam(m, "iron", (0, -.003, 0), (0, -.003, -out * 1.05), .025, .005, up=(0, 1, 0), bevel=0, tint=tint), beam(m, "iron", (0, 0, -.004), (0, -out, -.004), .025, .006, bevel=0, tint=tint)
        t = np.linspace(0, 1, 13)
        far, a = out * (.5 - .32 * np.maximum(t - .55, 0) / .45), np.pi * (1. + 1.5 * t)
        tube(m, "iron", np.stack([0 * t, -out * .55 - far * .9 * np.cos(a) * .9, -out * .52 + far * np.sin(a)], -1), .006, 5, tint=tint)


def handrail(m, points=((0, 0, 1.), (1.6, 0, 1.)), r=.02, out=.07, tint="varnish", gap=.9):
    """A rail on brackets along a wall, through points on the wall. tint="varnish" makes it timber. 200 triangles a metre."""
    p = np.asarray(points, float)
    line = bend(np.concatenate([[p[0]], p - (0, out, 0), [p[-1]]]), .05)
    tube(m, "varnish" if tint == "varnish" else "steel", line, r, 8, tint=None if tint == "varnish" else tint)
    for c in spaced(p, gap, True):
        tube(m, "iron", bend([c - (0, 0, .07), c - (0, out, .07), c - (0, out, r)], .03), .007, 5, tint="black")
        with _off(m, *(c - (0, 0, .07))):
            lathe(m, "iron", [(.024, 0), (.02, .008), (0, .01)], seg=8, tint="black")


def pipe_rail(m, points=((-1.5, 0, 0), (1.5, 0, 0)), high=1.05, rails=2, r=.022, gap=1.5, tint="yellow", feet=True, seg=8):
    """A railing of welded pipe along points at floor level, its posts on bolted feet. 250 triangles a metre, 20 with feet=False and seg=5."""
    look, p = dict(tint=tint, vary=.03), np.asarray(points, float)
    for k in range(rails):
        tube(m, "steel", bend(p + (0, 0, high * (1 - k / (rails + .15))), .08), r, seg, **look)
    posts, cut = spaced(p, gap), {tuple(b): bend([a, b, c], .08, 2)[2] - b for a, b, c in zip(p, p[1:], p[2:])}              # the rail cuts a corner, and its post stands under it
    for k, q in enumerate(posts):
        off = cut.get(tuple(q), np.zeros(3))
        q = q + off * (1, 1, 0)
        rod(m, "steel", q, q + (0, 0, high + off[2] - r * .5), r * .95, seg, end="none" if 0 < k < len(posts) - 1 else "flat", **look)
        if feet:
            box(m, "steel", q - (.055, .055, 0), q + (.055, .055, .01), bevel=.002, hide="b", **look)
            bolts(m, [q + (a, b, .01) for a in (-.038, .038) for b in (-.038, .038)], (0, 0, 1), .008)


def _banded(m, r, high, tint, band):
    """A steel post with two bands. They are paint and not rings round it, so it comes in five pieces; but it throws the dice of three, as it did when they were
    rings, and what a model draws after it stays as it was."""
    stops = (-.15, .52 * high - .05, .52 * high + .05, .72 * high - .05, .72 * high + .05, high - .03)
    for k, (a, b, paint) in enumerate(zip(stops, stops[1:], (tint, band) * 3)):
        kept = m.dice.bit_generator.state
        lathe(m, "steel", [(r, a), (r, b)] + [(r * .8, high - .008), (0, high)] * (b == stops[-1]), seg=12, limit=35, tint=paint)
        if k > 2:
            m.dice.bit_generator.state = kept


def bollard(m, x=0., y=0., z=0., kind="pipe", high=.95, tint="yellow", r=.07):
    """A bollard. kind: pipe (filled steel, banded), cast (a harbour's iron mushroom), timber (a pile end with rope round it), stone. 190, 240, 440 and 50 triangles."""
    plain = tint == "yellow"
    with m.at(x, y, z, tip=m.rnd(-2, 2), lean=m.rnd(-2, 2)):
        if kind == "pipe":
            _banded(m, r, high, tint, "black" if plain else "white")
            lathe(m, "concrete", [(r * 2.1, 0), (r * 1.9, .03), (0, .035)], seg=12)
        elif kind == "cast":
            shape = [(1.7, -.04), (1.7, .08), (1.25, .14), (.9, .3), (.88, .55), (1.1, .72), (1.45, .84), (1.4, .95), (.9, 1.), (0, 1.02)]
            lathe(m, "iron", [(r * 1.35 * a, high * .55 * b) for a, b in shape], seg=14, limit=45, tint="black" if plain else tint)
        elif kind == "timber":
            lathe(m, "dock", [(r * 1.5, -.3), (r * 1.55, high * .5), (r * 1.45, high - .03), (r * 1.3, high), (0, high + .004)], seg=11, limit=50, tint="grey")
            a = np.linspace(0, 8 * math.pi, 37)
            rope(m, np.stack([r * 1.68 * np.cos(a), r * 1.68 * np.sin(a), high * .62 + .021 * a / math.pi], -1), .013, 5)
        else:
            lathe(m, "stone", [(r * 1.9, -.1), (r * 1.7, high * .78), (r * 1.3, high * .9), (0, high * .95)], seg=10, limit=50, tint="keystone" if plain else tint)


def cleat(m, x=0., y=0., z=0., size=.3, turn=0., tint="silver", line=True):
    """A horned dock cleat along x, with a few turns of rope on it. 170 triangles, 450 with its line."""
    with m.at(x, y, z, turn=turn, size=size / .3):
        box(m, "zinc", (-.07, -.03, 0), (.07, .03, .01), bevel=.003, hide="b", tint=tint)
        rod(m, "zinc", (-.035, 0, 0), (-.035, 0, .05), .012, 6, end="none", tint=tint), rod(m, "zinc", (.035, 0, 0), (.035, 0, .05), .012, 6, end="none", tint=tint)
        t = np.linspace(-1, 1, 9)
        tube(m, "zinc", np.stack([t * .15, 0 * t, .055 + .018 * t ** 2], -1), .014 * (1 - .62 * np.abs(t) ** 2.5), 6, tint=tint)
        if line:
            a = np.linspace(0, 4 * math.pi, 33)
            rope(m, np.concatenate([np.stack([.085 * np.sin(a), .032 * np.sin(2 * a), .03 + .011 * a / math.pi + .012 * np.cos(2 * a)], -1), [(.06, -.07, .03), (.02, -.16, .012), (.05, -.3, .01)]]), .009, 4)


def hook(m, x=0., y=0., z=1.7, kind="coat", tint="black", age=0.):
    """Something to hang things on: coat (two prongs), cup (under a beam or ceiling at z), eye (a ring on a screw). 100 to 180 triangles."""
    wires = dict(coat=([(0, 0, .03), (0, -.05, .025), (0, -.075, .07)], [(0, 0, -.025), (0, -.035, -.045), (0, -.045, -.01)]),
                 cup=([(0, 0, 0), (0, 0, -.022), (0, -.022, -.03), (0, -.022, -.06), (0, .018, -.06), (0, .02, -.04)],), eye=([(0, 0, 0), (0, -.015, 0), (0, -.03, 0)],))
    with m.at(x, y, z):
        for wire in wires[kind]:
            tube(m, "iron", bend(wire, .03), .006 if kind != "cup" else .003, 5, tint=tint)
        if kind == "coat":
            box(m, "iron", (-.014, -.005, -.05), (.014, 0, .05), bevel=0, hide="f", tint=tint), _weep(m, 0, 0, -.045, .03, .2, age, foot=-z)
        if kind == "eye":
            hoop(m, (0, -.05, 0), (1, 0, 0), .022, .006, "iron", 8, tint)


def bolts(m, spots=((0, 0, 0),), out=(0, -1, 0), r=.011, stuff="zinc", tint=None, plain=False, foot=False):
    """Hexagon bolt heads on washers at each of spots, standing out that way. 42 triangles each, plain 18. foot=True closes them behind, where one looks past what they
    sit on: 6 more."""
    out = unit(out)
    side = unit(np.cross(out, (0, 0, 1) if abs(out[2]) < .9 else (0, 1, 0)))
    shape = [(r, 0), (r, r * .8), (0, r * .85)] if plain else [(r * 1.8, 0), (r * 1.75, r * .25), (r, r * .27), (r, r), (0, r * 1.05)]
    for p in spots:
        with m.facing(p, side, np.cross(out, side)):
            lathe(m, stuff, [(0, 0)] * foot + shape, seg=6, first=m.rnd(0, 60), limit=20, tint=tint)


def post_shoe(m, x=0., y=0., z=0., w=.1, t=None, high=.15, tint="charcoal", turn=0.):
    """A steel shoe bolted round the foot of a timber post w by t standing at x, y, z + .02. 320 triangles."""
    t = t or w
    with m.at(x, y, z, turn=turn):
        box(m, "steel", (-w / 2 - .05, -t / 2 - .03, 0), (w / 2 + .05, t / 2 + .03, .01), bevel=.002, hide="b", tint=tint)
        for s in (-1, 1):
            beam(m, "steel", (0, s * (t / 2 + .005), .01), (0, s * (t / 2 + .005), high), w * .8, .006, up=(0, 1, 0), bevel=0, tint=tint)
            bolts(m, [(c, s * (t / 2 + .008), high * .65) for c in (-w * .2, w * .2)], (0, s, 0), .009)
            bolts(m, [(s * (w / 2 + .03), 0, .01)], (0, 0, 1), .01)


def tie_strap(m, x=0., y=0., z=2.6, up=.16, down=.22, w=.032):
    """A hurricane strap: galvanised steel nailed from the wall's top plate at x, z up the side of a rafter, which runs along y. 100 triangles."""
    beam(m, "zinc", (x, y - .002, z - down), (x, y - .002, z), w, .003, up=(0, 1, 0), bevel=0)
    q = np.array([(x - w / 2, y - .004, z), (x + w / 2, y - .004, z), (x + .002, y + w / 2 - .02, z + .05), (x + .002, y - w / 2 - .02, z + .05)])
    m.quads("zinc", [q, q[::-1] + (0, .003, 0)])
    beam(m, "zinc", (x + .002, y - .02, z + .05), (x + .002, y - .02, z + .05 + up), w, .003, up=(1, 0, 0), bevel=0)
    bolts(m, [(x + s * w * .25, y - .0035, z - down * c) for s, c in ((-1, .3), (1, .5), (-1, .7), (1, .9))], r=.005, plain=True)

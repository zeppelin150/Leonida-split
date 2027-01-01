"""Glass for the offshore banks: panes in any colour, whole walls of them, strips that run round corners, glass blocks.

In a wall's own frame, as in parts/modern.py: x along, z up, outside is -y. The shared glass walls come in clear glass only; these are bronze, blue
and sea green, and one has a side that the window cleaners have not reached yet.
"""
import dataclasses
import math

import numpy as np

from parts import modern, rooms, wear
from parts.modern import bars
from shop.colour import tint as light
from shop.solids import box, lathe

BRONZE, MIRROR, SEA, CLEAR = (.78, .58, .40), (.50, .68, .92), (.62, .86, .80), (1., 1., 1.)


@dataclasses.dataclass
class Skin:
    """How a building's glass looks, the same on all its sides. fin is how far the posts stand out, flange the width of the strip on their front (0 for a
    plain blade), wide the thickness of the blade, rail the height of the level bars, drawn how often there is a blind."""
    glass: tuple = CLEAR
    panel: str = "#2f4f4c"
    metal: str = "steel"
    tint: str = "silver"
    fin: float = .14
    flange: float = 0.
    wide: float = .06
    rail: float = .07
    drawn: float = .35


def pane(m, place, x0, z0, x1, z1, frame, y=0., tone=1., glass=CLEAR, bow=.01):
    """rooms.pane in coloured glass: one sheet that shows its part of a room, a little out of true so that the sky breaks up in it."""
    u0, v0, u1, v1 = place
    u = [u0 + (u1 - u0) * (x - frame[0]) / (frame[2] - frame[0]) for x in (x0, x1)]
    v = [v0 + (v1 - v0) * (z - frame[1]) / (frame[3] - frame[1]) for z in (z0, z1)]
    lean, nod = m.dice.normal(0, .004, 2)
    n = np.array([(bow * s + lean, -1., bow * t + nod) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    m.quads("atlas_rooms", [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])],
            [n / np.linalg.norm(n, axis=1, keepdims=True)], tint=tuple(tone * c for c in glass), fade=rooms.lot(m, frame))


def dust(m, x0, z0, x1, z1, y, much):
    """The film that salt and traffic leave on glass nobody has washed, and the lines rain has drawn in it. The plain heart of a splash of mud does for a film."""
    u, v = m.rnd(.925, .935), m.rnd(.19, .23)
    m.quads("atlas_grime", [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], [(u, v), (u + .012, v), (u + .012, v + .04), (u, v + .04)], fade=[.85 * much, .85 * much, .62 * much, .62 * much])


def office(m, lights, whole, skin, place, tone, y=0., askew=False):
    """One office behind some lights. Where the blinds are down, each hangs at a height of its own; askew gives the last light one that hangs crooked."""
    kind, usual = m.pick(("blind", "blind", "shade", "sheer")), m.pick((.2, .35, .5, .8)) if m.chance(skin.drawn) else 0
    cover, full = rooms.cell(m, kind), .62 if kind == "shade" else 1.           # the cloth of a roller blind fills only the top of its picture
    with rooms.one_room(m, whole):
        for k, (x0, z0, x1, z1) in enumerate(lights):
            if askew and k == len(lights) - 1:
                pane(m, rooms.cell(m, "halfblind"), x0, z0, x1, z1, (x0, z0, x1, z1), y, .95, skin.glass)
                continue
            down = usual and np.clip(usual + m.dice.normal(0, .06), .08, 1) * (z1 - z0)
            if z1 - down - z0 > .02:
                pane(m, place, x0, z0, x1, z1 - down, whole, y, tone, skin.glass)
            if down:
                pane(m, cover, x0, z1 - down, x1, z1, (x0, z1 - max(1.35, down / full), x1, z1), y, tone, skin.glass)


def panels(m, rects, y, paint, vary=.07):
    """Sheets of opaque coloured glass or metal, each a shade of its own."""
    r = np.reshape(rects, (-1, 4))
    if not len(r):
        return
    tones = np.repeat(light(paint) * (1 + m.dice.normal(0, vary, (len(r), 1))) * (1 + m.dice.normal(0, vary * .25, (len(r), 3))), 4, 0)
    m.quads("coloured", [[(a, y, b), (c, y, b), (c, y, d), (a, y, d)] for a, b, c, d in r], tint=np.clip(tones, 0, 1))


def wall(m, w, n, floors, skin, room="tower", haze=None, skip=(), askew=None, ends=""):
    """A wall of glass from x = 0 to w in n bays. floors has (foot, sill, head, top) for each: coloured panels from foot to sill and from head to top.

    haze(bay, floor) says how dusty a light is, 0 to 1. skip lists (bay, floor) to leave open. askew: the (bay, floor) with the crooked blind.
    ends: which ends have a post of their own (l, r); leave them out where corner() stands.
    """
    step = w / n
    for k, floor in enumerate(floors):
        shut = [i for i in range(n) if (i, k) not in skip]
        _spandrels(m, step, floor, shut, skin, k == 0)
        _rooms(m, n, step, floor, shut, skin, room, askew[0] if askew and askew[1] == k else None)
        _dirt(m, step, floor, [(i, haze(i, k)) for i in shut if haze])
    posts(m, np.arange("l" not in ends, n + ("r" in ends)) * step, [f[0] for f in floors] + [floors[-1][3]], skin)


def _spandrels(m, step, floor, shut, skin, lowest):
    """The coloured panels of one floor, under its windows and over them, and the level bars that hold them."""
    foot, sill, head, top = floor
    rails(m, [(z, i * step, (i + 1) * step) for z in [foot + skin.rail / 2] * lowest + [sill, head] for i in shut], skin)
    panels(m, [(i * step, a, (i + 1) * step, b) for a, b in ((foot, sill), (head, top)) if b - a > .05 for i in shut], .02, skin.panel)


def _rooms(m, n, step, floor, shut, skin, room, crooked):
    """The windows of one floor, a few lights to an office. crooked is the bay whose blind hangs askew."""
    sill, head = floor[1:3]
    for a, b, place, tone in modern.rooms_along(m, n, room):
        lights = [(i * step, sill, (i + 1) * step, head) for i in range(a, b) if i in shut]
        office(m, lights, (a * step, sill, b * step, head), skin, place, tone, askew=crooked is not None and a <= crooked < b)


def _dirt(m, step, floor, spots):
    """Dust and the runs in it on the lights of one floor: (bay, how much)."""
    sill, head = floor[1:3]
    for i, much in spots:
        if much > .02:
            dust(m, i * step, sill, (i + 1) * step, head, -.006, much)
            wear.band(m, "streaks", i * step, (i + 1) * step, head, (head - sill) * .9, .5 * much, -.006)


def corner(m, x, y, floors, skin, size=.0):
    """The post where two walls of glass meet, at a building's corner x, y."""
    reach, levels = size or skin.fin * .8, [f[0] for f in floors] + [floors[-1][3]]
    a, b = (min(x - math.copysign(.07, x), x + math.copysign(reach, x)), max(x - math.copysign(.07, x), x + math.copysign(reach, x)))
    c, d = (min(y - math.copysign(.07, y), y + math.copysign(reach, y)), max(y - math.copysign(.07, y), y + math.copysign(reach, y)))
    for k, (low, top) in enumerate(zip(levels, levels[1:])):
        box(m, skin.metal, (a, c, low), (b, d, top), 0, 9., "" if k in (0, len(levels) - 2) else "tb", tint=skin.tint)


def rails(m, lines, skin):
    """Level bars at a height from x to x."""
    bars(m, skin.metal, [(a, z - skin.rail / 2, b, z + skin.rail / 2) for z, a, b in lines], -.045, .02, "lr", tint=skin.tint, vary=.03)


def posts(m, xs, levels, skin):
    """The upright members of a glass wall, cut at every floor so that shade can settle on them: a blade, or a rolled section with its flange."""
    look = dict(tint=skin.tint, vary=.03)
    cuts = [(x, a, b) for x in xs for a, b in zip(levels, levels[1:])]
    half = max(skin.flange, skin.wide) / 2
    if skin.flange:
        _flanges(m, cuts, half, skin, look)
    face, hide = (-skin.fin + .02, "ktb") if skin.flange else (-skin.fin, "tb")
    bars(m, skin.metal, [(x - skin.wide / 2, a, x + skin.wide / 2, b) for x, a, b in cuts], face, .02, hide, **look)
    for a, b, other in ((levels[0] - .004, levels[0], "klrt"), (levels[-1], levels[-1] + .004, "klrb")):       # the cut ends; behind a flange one sees both sides of them
        bars(m, skin.metal, [(x - half, a, x + half, b) for x in xs], -skin.fin, .02, "" if skin.flange else other, **look)


def _flanges(m, cuts, f, skin, look):
    """The strips on the front of rolled posts, with their backs: one sees them from a roof."""
    y = -skin.fin + .02
    bars(m, skin.metal, [(x - f, a, x + f, b) for x, a, b in cuts], -skin.fin, y, "tb", **look)
    m.quads(skin.metal, [[(x + f, y, a), (x - f, y, a), (x - f, y, b), (x + f, y, b)] for x, a, b in cuts], **look)


def frame(m, w, stuff, rects, half, hide="", **look):
    """Bars one can walk round, in a wall w wide: as modern.bars from -half to half, with a back for whoever stands inside."""
    bars(m, stuff, rects, -half, half, hide, **look)
    with m.at(w, 0, 0, turn=180):
        bars(m, stuff, [(w - c, b, w - a, d) for a, b, c, d in rects], -half, half, "lrtb", **look)


# strips and blocks along a path -------------------------------------------------------------------------------

def measured(path, every):
    """A path in plan cut into bays about so long: (from, to, metres from the start to both), corners kept."""
    out, at = [], 0.
    for a, b in zip(np.array(path, float), np.array(path[1:], float)):
        long = float(np.hypot(*(b - a)))
        for k in range(n := max(1, round(long / every))):
            out.append((a + (b - a) * k / n, a + (b - a) * (k + 1) / n, at + long * k / n, at + long * (k + 1) / n))
        at += long
    return out


def strip(m, path, z0, z1, skin, every=1.3, room="work", deep=.1, askew=False):
    """A strip of windows along a path in plan, round corners and all: glass set back by deep between two rails, a post at every joint."""
    bays = measured(path, every)
    for a, b, place, tone in modern.rooms_along(m, len(bays), room):
        whole = (bays[a][2], z0, bays[b - 1][2] + bays[b - 1][3] - bays[b - 1][2], z1)
        with rooms.one_room(m, whole):
            for p, q, s0, s1 in bays[a:b]:
                with m.along(p, q):
                    office(m, [(0, z0, s1 - s0, z1)], (whole[0] - s0, z0, whole[2] - s0, z1), skin, place, tone, deep, askew and a <= len(bays) // 2 < b)
    for p, q, s0, s1 in bays:
        with m.along(p, q):
            bars(m, skin.metal, [(0, z0, s1 - s0, z0 + skin.rail), (0, z1 - skin.rail, s1 - s0, z1)], deep - .05, deep, "lr", tint=skin.tint)
            bars(m, skin.metal, [(-skin.wide / 2, z0, skin.wide / 2, z1)], deep - skin.fin, deep, "tb", tint=skin.tint)
    with m.along(*bays[-1][:2]):
        end = bays[-1][3] - bays[-1][2]
        bars(m, skin.metal, [(end - skin.wide / 2, z0, end + skin.wide / 2, z1)], deep - skin.fin, deep, "tb", tint=skin.tint)


def blocks(m, path, z0, z1, size=.25, glass=(.62, .95, .92), joint=.012, face=.0):
    """A wall of glass blocks along a path in plan: each a small cushion of its own in pale mortar. Lit from behind they glow as one. 2 triangles a block."""
    u0, v0, u1, v1 = rooms.cell(m, "shade")
    rows = max(1, round((z1 - z0) / size))
    zs = np.linspace(z0, z1, rows + 1)
    with rooms.one_room(m, (path[0][0], z0, path[-1][1], z1)):
        for p, q, s0, s1 in measured(path, size):
            with m.along(p, q):
                w = s1 - s0
                m.quads("smooth", [[(0, face + .006, a), (w, face + .006, a), (w, face + .006, b), (0, face + .006, b)] for a, b in zip(zs[::4], list(zs[4::4]) + [z1])], tint="chalk")
                for a, b in zip(zs, zs[1:]):
                    u, v = m.rnd(u0 + .02, u1 - .04), m.rnd(v0 + (v1 - v0) * .45, v0 + (v1 - v0) * .9)
                    pane(m, (u, v, u + .012, v + .02), joint / 2, a + joint / 2, w - joint / 2, b - joint / 2, (0, a, w, b), face, m.rnd(.8, 1.1), glass, .22)


def porthole(m, x, z, r, glass=MIRROR, y=0., kind="blind", tint="white"):
    """A round window on a wall's face, no hole needed: glass in a deep turned ring. 130 triangles."""
    u0, v0, u1, v1 = rooms.cell(m, kind)
    t = np.linspace(0, 2 * np.pi, 21)[:-1]
    c, s = np.cos(t), np.sin(t)
    p = np.stack([x + c * r, np.full(20, y - .012), z + s * r], -1)
    uv = np.stack([u0 + (u1 - u0) * (c + 1) / 2, v0 + (v1 - v0) * (s + 1) / 2], -1)
    m.put("atlas_rooms", p, [(0, k, k + 1) for k in range(1, 19)], np.repeat([[.0, -1, 0]], 20, 0), uv, tint=glass, fade=rooms.lot(m, (x - r, z - r, x + r, z + r)))
    with m.at(x, y, z, tip=90):
        lathe(m, "steel", [(r + .1, 0), (r + .1, .07), (r + .06, .1), (r, .1), (r - .01, .01)], seg=20, tint=tint)


def arc(x, y, r, a, b, steps):
    """Points on a round corner about x, y, from angle a to b in degrees, as a path in plan."""
    return [(x + r * math.cos(math.radians(t)), y + r * math.sin(math.radians(t))) for t in np.linspace(a, b, steps + 1)]

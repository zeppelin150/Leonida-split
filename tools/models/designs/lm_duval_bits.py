"""Small things the three famous fronts of the main street share: neon bent along letters, mouldings that run round an arch, glazed cases for menus and posters,
newspaper boxes, lettering fat enough to be read from the next corner."""
import math

import numpy as np

from parts.fittings import bolts
from parts.signs import NEONS
from parts.signs_more import notice
from parts.wear import stain
from parts.windows import slats
from shop import letters as writing
from shop.colour import to_eye
from shop.letters import grown, lay, moved
from shop.mesh import unit
from shop.outline import oblong
from shop.solids import beam, box, lathe, panel, plate, rod, sweep, tube

OUT = (0., -1., 0.)


def louvred(m, w, h, tint, both=True, pitch=.08):
    """A louvred leaf standing on its foot, its left edge at 0, face out. The slats stay within the thickness of the frame and run into it, so that nothing gapes where
    they end, however one comes by. both draws the back too."""
    look, hide, s, deep = dict(tint=tint, vary=.04, up=OUT), "" if both else "b", min(.05, w * .15), .032
    for x in (s / 2, w - s / 2):
        beam(m, "gloss", (x, -deep / 2, 0), (x, -deep / 2, h), s, deep, bevel=.004, hide=hide, **look)
    rails = [(0, .08), (h * .52, .06), (h - .06, .06)]
    for z, high in rails:
        beam(m, "gloss", (s - .005, -deep / 2, z + high / 2), (w - s + .005, -deep / 2, z + high / 2), high, deep - .003, bevel=.004, end="none", hide=hide, **look)
    for (z, high), (to, _) in zip(rails, rails[1:]):
        slats(m, s - .004, w - s + .004, z + high, to, tint, pitch, deep=.028, back=both)


# paint --------------------------------------------------------------------------------------------------------------

def coat(m, outline, holes=(), left=.84, tint="white", y=-.0016, step=1.):
    """Paint laid on brick so often that it has filled the joints, and gone again in places, so that one sees the courses only here and there. left: how much of it is
    still on (.7 leaves a third of the brick bare, 1 none). holes are outlines of any shape. 2 triangles for every step by step of wall."""
    outline, some = np.asarray(outline, float), m.dice.uniform(0, 6, 3)
    (x0, z0), (x1, z1) = outline.min(0), outline.max(0)
    nets = [[(x, z0 - 1), (x, z1 + 1)] for x in np.arange(x0 + step, x1 - .2, step)] + [[(x0 - 1, z), (x1 + 1, z)] for z in np.arange(z0 + step, z1 - .2, step)]
    lumps = lambda q: np.sin(q[:, 0] * 1.7 + some[0]) * np.sin(q[:, 1] * 2.3 + some[1]) + .4 * np.sin(q[:, 0] * 4.9 + q[:, 1] + some[2])
    bare = [("-", [[np.asarray(q, float)] for q in holes])] * bool(len(holes))
    writing.flat(m, "wallpaint", [(tint, [[outline]])] + bare, y, nets, fade=lambda q: np.clip(left + .12 * lumps(q), 0, 1))


# lines on a wall --------------------------------------------------------------------------------------------------

def slices(*arches, n=6):
    """Round arches as upright strips, left, bottom, right, top, for dirt to stop at: band and patches only know rectangles."""
    out = []
    for u in arches:
        x = np.linspace(-u.r, u.r, n + 1)
        top = u.spring + u.flat * np.sqrt(np.maximum(u.r ** 2 - x ** 2, 0))
        out += [(u.x + a, u.foot - .2, u.x + b, max(s, t)) for a, b, s, t in zip(x, x[1:], top, top[1:])]
    return out


def upright(q, y=0.):
    """Flat points stood up in a wall's frame, at a depth."""
    q = np.asarray(q, float)
    return np.stack([q[:, 0], np.full(len(q), float(y)), q[:, 1]], -1)


def thinned(q, step):
    """A line with fewer points: none nearer to the last than step unless the line bends sharply there. Where it all but turns back, glass takes two bends."""
    q = np.asarray(q, float)
    keep = [q[0]]
    for k in range(1, len(q) - 1):
        a, b = q[k] - keep[-1], q[k + 1] - q[k]
        bend = abs(math.atan2(a[0] * b[1] - a[1] * b[0], a @ b))
        if np.hypot(*a) > (.03 if bend > .6 else step):
            keep += [q[k] - unit(a) * .012, q[k] + unit(b) * .012] if bend > 1.9 else [q[k]]
    return np.array(keep + [q[-1]])


def gas(m, lines, colour="neon_red", y=-.05, r=.011, step=.07, closed=True, seg=5):
    """Neon: glass tube along flat lines in front of a wall. closed lines come home again. 10 triangles for each piece of a line. "neon_red" throws its light on
    what is round it, of which the walkthrough can bear a dozen to a house; plain "red" looks the same and only glows."""
    colour, tint = shine(colour) if colour in NEONS else (colour, None)
    for q in lines:
        q = thinned(q, step)
        p = upright(np.concatenate([q, q[:1]]) if closed else q, y)
        tube(m, colour, p, r, seg, end="none" if closed else "flat", tint=tint)


def shine(colour):
    """Stuff and tint of something that glows in the colour of a neon tube and lights nothing round it."""
    return "led", tuple(to_eye(NEONS[colour]))


def strip_light(m, x, y, z, long=1.5):
    """A fluorescent tube on its batten under a ceiling at z, that glows and lights nothing round it. 40 triangles."""
    box(m, "steel", (x - long / 2, y - .03, z - .045), (x + long / 2, y + .03, z + .005), bevel=0, hide="t", tint="white")
    rod(m, "led", (x - long / 2 + .04, y, z - .076), (x + long / 2 - .04, y, z - .076), .014, 6, tint="#f2f4e6")


def lit(m, text, x, z, high, font="roman", fat=.05, ink="oxblood", edge="black", colour="neon_red", fit=None, y=0., left=.94, r=.011, space=.1):
    """A word painted on a wall with a tube bent along the inside of every letter, as sign makers did when the tube was to trace the letter and not write it.
    330 triangles a letter."""
    thin = moved(lay(text, font, high, fit, space=space, fine=.011), x, z)
    some = m.dice.uniform(0, 6, 2)
    worn = lambda q: np.clip(left + .1 * np.sin(q[:, 0] * 2.1 + some[0]) * np.sin(q[:, 1] * 3.3 + some[1]), 0, 1)
    writing.flat(m, "wallpaint", [(edge, grown(thin, fat * 1.55)), (ink, grown(thin, fat))], y - .006, fade=worn)
    if colour:
        gas(m, [q for word in thin for q in word], colour, y - .045, r, seg=4)
        for word in thin:
            posts(m, word, y)


def posts(m, word, y, gap=.8):
    """The little glass stand-offs that hold a tube to the wall, and the feed that goes back through it."""
    for q in word:
        long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        for s in np.arange(gap * .4, long[-1], gap):
            a, b = (float(np.interp(s, long, q[:, k])) for k in (0, 1))
            rod(m, "plastic", (a, y - .001, b), (a, y - .045, b), .006, 4, end="none", tint="chalk")


def follow(m, edge, stuff, section, tint=None, feet=False, **look):
    """A moulding that runs round an opening's edge. edge(by) gives the line so far out from it, from the right foot over the top to the left one; section
    lists (how far out, how deep: below 0 stands out of the wall) from the inner side to the outer. feet closes its two ends, where they stop above eye height."""
    ring = edge(0.)
    for k in (0, -1) if feet else ():
        _foot(m, stuff, np.array([upright(edge(g)[[k]], y)[0] for g, y in section]), tint)
    way = np.gradient(ring, axis=0)
    out = unit(np.stack([way[:, 1], -way[:, 0]], -1))
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
    for (g0, y0), (g1, y1) in zip(section, section[1:]):
        net, slide = np.array([upright(edge(g1), y1), upright(edge(g0), y0)]), m.dice.uniform(0, 5, 2)
        long = math.hypot(g1 - g0, y1 - y0)
        n = np.stack([out[:, 0] * (y1 - y0), np.full(len(ring), g0 - g1), out[:, 1] * (y1 - y0)], -1) / long
        uv = np.stack(np.broadcast_arrays(run, np.array([[long], [0.]])), -1) + slide
        if np.cross(net[0, 1] - net[0, 0], net[1, 0] - net[0, 0]) @ n[0] < 0:
            net, uv = net[::-1], uv[::-1]
        m.grid(stuff, net, np.stack([n, n]), uv, tint=tint, **look)


def _foot(m, stuff, ring, tint):
    """A moulding's end seen from below: a fan from its outer edge, without the sliver that a hollow in it turns over."""
    turn = np.cross(ring[:-2] - ring[-1], ring[1:-1] - ring[-1])[:, 2]
    way = -1 if turn.sum() > 0 else 1
    t = [(len(ring) - 1, j, j + 1)[::way] for j in np.flatnonzero(turn * turn.sum() > 1e-9)]
    m.put(stuff, ring, np.array(t), np.repeat([[0., 0, -1]], len(ring), 0), ring[:, :2], tint=tint)


# on walls ---------------------------------------------------------------------------------------------------------

def case(m, piece, x, z, w=.62, h=.95, y=0., roof=.16, stuff="varnish", tint=None, lamp=True):
    """A glazed case screwed to a wall, x and z the middle of its foot: a piece of the signs picture behind glass, a gilt line round it, and with roof a little
    pagoda on top that keeps the rain off. 260 triangles."""
    with m.at(x, y, z):
        box(m, stuff, (-w / 2, -.05, 0), (w / 2, 0, h), bevel=.006, hide="f", tint=tint)
        notice(m, piece, 0, h / 2, w - .16, hold="stuck", lean=0., y=-.052)
        for s in (-1, 1):
            beam(m, stuff, (s * (w / 2 - .035), -.068, 0), (s * (w / 2 - .035), -.068, h), .07, .04, up=OUT, bevel=.006, tint=tint)
        for v in (.035, h - .035):
            beam(m, stuff, (.07 - w / 2, -.066, v), (w / 2 - .07, -.066, v), .07, .036, up=OUT, bevel=.006, end="none", tint=tint)
        m.quads("glass", [[(.07 - w / 2, -.07, .07), (w / 2 - .07, -.07, .07), (w / 2 - .07, -.07, h - .07), (.07 - w / 2, -.07, h - .07)]], tint=(.6, .7, .7), fade=.13)
        if roof:
            _pagoda(m, w, h, roof, stuff, tint)
        if lamp:
            box(m, "led", (-w * .3, -.066, h - .088), (w * .3, -.052, h - .074), bevel=0, tint="white")
        bolts(m, [(s * (w / 2 - .035), -.088, v) for s in (-1, 1) for v in (.035, h - .035)], OUT, .007, "brass", "gold", plain=True)
        stain(m, "drip", 0, 0, w * .7, .35, .5)


def _pagoda(m, w, h, rise, stuff, tint):
    """A board with swept-up ends over a case, and a narrower one standing on it."""
    u = np.linspace(-1, 1, 9)
    low = np.stack([u * (w / 2 + .09), h + .03 + .05 * np.abs(u) ** 3], -1)
    top = np.stack([u[::-1] * (w / 2 + .05), h + .065 + (rise - .035) * np.cos(u[::-1] * 1.5) ** .8], -1)
    plate(m, stuff, np.concatenate([low, top]), .05, y=-.055, tint=tint)
    edge = np.array([upright(low, -.17) + (0, 0, v) for v in (-.014, .014)])
    back = np.array([upright(low, 0.) + (0, 0, v) for v in (-.014, .014)])
    m.grid(stuff, edge, tint=tint), m.grid(stuff, np.array([edge[1], back[1]]), tint=tint), m.grid(stuff, np.array([back[0], edge[0]]), tint=tint)
    m.quads(stuff, [[back[0, 0], edge[0, 0], edge[1, 0], back[1, 0]], [edge[0, -1], back[0, -1], back[1, -1], edge[1, -1]]], tint=tint)


def tall(m, text, x, z0, z1, wide=.28, font="heavy", ink="oxblood", left=.9, y=0.):
    """A word written downwards, a letter under a letter, on a narrow strip of wall."""
    spot = m.dice.uniform(0, 6, 2)
    worn = lambda q: np.clip(left + .13 * np.sin(q[:, 0] * 9 + spot[0]) * np.sin(q[:, 1] * 2.9 + spot[1]), 0, 1)
    writing.flat(m, "wallpaint", [(ink, moved(lay("|".join(text), font, fit=(wide, z1 - z0), lead=1.16), x, (z0 + z1) / 2))], y - .0055, fade=worn)


# on the pavement ----------------------------------------------------------------------------------------------------

def newsbox(m, x, y, z=0., turn=0., tint="magenta", title="EL PELÍCANO", ink="white", free=False, base=True):
    """A paper box: a sheet-steel cabinet with a window in its door, a coin head unless the paper is free, on a post with a cast foot. Front to +y. 420 triangles."""
    with m.at(x, y, z, turn=turn + 180):
        if base:
            lathe(m, "iron", [(.21, 0), (.21, .03), (.16, .06), (.07, .09), (.055, .5)], 0, 0, 0, 12, tint=tint)
        foot, top, w, d = .46 if base else .04, 1.08, .24, .2
        box(m, "steel", (-w, -d, foot), (w, d, top), bevel=.02, tint=tint, vary=.03)
        line = [(-w - .006, top - .02), (w + .006, top - .02), (w + .006, top + .03), (w * .55, top + .16), (-w * .55, top + .16), (-w - .006, top + .03)]
        plate(m, "steel", line, 2 * d + .012, y=-d - .006, tint=tint)
        box(m, "steel", (.03 - w, -d - .014, foot + .05), (w - .03, -d, top - .09), bevel=.006, hide="f", tint=tint)
        notice(m, "newspaper", 0, foot + .36, .31, hold="stuck", lean=0., y=-d - .012)
        m.quads("glass", [[(-.17, -d - .019, foot + .15), (.17, -d - .019, foot + .15), (.17, -d - .019, top - .12), (-.17, -d - .019, top - .12)]], tint=(.6, .7, .7), fade=.2)
        writing.flat(m, "steel", [(ink, moved(lay(title, "heavy", fit=(.3, .07)), -.05, top + .065))], -d - .01)
        writing.flat(m, "steel", [(ink, moved(lay("GRATIS" if free else "TWO COINS", "heavy", fit=(.26, .045)), 0, foot + .1))], -d - .018)
        beam(m, "chrome", (-.11, -d - .035, top - .1), (.11, -d - .035, top - .1), .02, .03, up=OUT, bevel=.003, tint="silver")
        if not free:
            box(m, "chrome", (.125, -d - .03, top - .05), (.215, -d + .05, top + .13), bevel=.01, tint="silver")
        for _ in range(3):
            stain(m, "rustrun", m.rnd(-w, w) * .9, foot + m.rnd(.02, .3), .07, .2, .7, -d - .014)
    stain(m, "blot", x, y, .8, .8, .5, z, flat=True)


def framed(m, x, z, w, h, paper="bone", wood="varnish", y=0., piece=None):
    """A picture on a wall: one of the sign painter's pieces, or a print nobody can make out. 30 triangles."""
    box(m, wood, (x - w / 2, y - .025, z - h / 2), (x + w / 2, y, z + h / 2), bevel=.004, hide="f", vary=.1)
    if piece:
        return notice(m, piece, x, z, w - .05, hold="stuck", lean=0., y=y - .026)
    panel(m, "smooth", oblong(w - .05, h - .05, x, z), y=y - .027, cut=9., tint=paper)
    for share, ink in ((.34, "slate"), (.2, "tan"), (.26, "umber")):
        u, v = x + m.rnd(-.15, .15) * w, z + m.rnd(-.2, .2) * h
        panel(m, "smooth", oblong(w * share * m.rnd(.8, 1.6), h * share, u, v), y=y - .0285 - share * .02, cut=9., tint=ink)
    return None


def sitters(people, s=1., coat="#231f1d", hat=None):
    """People in an old photograph, as layers for writing.flat: people is [(x, z of the face)], the front row last; s their size, hat the colour of their hats."""
    a = np.linspace(0, 2 * np.pi, 8)[:-1]
    face = lambda x, z: [np.stack([x + np.cos(a) * .05 * s, z + np.sin(a) * .062 * s], -1)]
    body = lambda x, z: [np.array([(-.1, -.3), (.1, -.3), (.085, -.1), (.03, -.05), (-.03, -.05), (-.085, -.1)]) * s + (x, z)]
    shirt = lambda x, z: [np.array([(-.025, -.2), (.025, -.2), (0, -.06)]) * s + (x, z)]
    brim = lambda x, z: [np.array([(-.085, .035), (.085, .035), (.085, .05), (.05, .055), (.042, .105), (-.042, .105), (-.05, .055), (-.085, .05)]) * s + (x, z)]
    out = [(coat, [body(*p) for p in people]), ("#d8c8a8", [shirt(*p) for p in people]), ("#c99b76", [face(*p) for p in people])]
    return out + ([(hat, [brim(*p) for p in people])] if hat else [])


def photograph(m, x, z, w, h, many=4, y=0.):
    """A brown photograph in a frame: people in straw hats before a wall with a door in it. 150 to 250 triangles."""
    box(m, "varnish", (x - w / 2, y - .025, z - h / 2), (x + w / 2, y, z + h / 2), bevel=.004, hide="f", tint="#3a2a1e")
    block = lambda a, b, c, d: [[np.array([(a, b), (c, b), (c, d), (a, d)])]]
    u, v, s = w / 2 - .03, h / 2 - .03, h * .9
    spots = [(x + (k - (many - 1) / 2) * 1.7 * u / many, z - h * .05 + m.rnd(-.02, .02) * h * 2) for k in range(many)]
    door = m.rnd(-.5, .3) * u
    writing.flat(m, "smooth", [("#e4d6b4", block(x - u, z - v, x + u, z + v)), ("#b59f76", block(x - u + .03, z - v + .03, x + u - .03, z + v - .03)), ("#8a744f", block(x - u + .03, z - v + .03, x + u - .03, z - v * .45)),
                               ("#6d5a3e", block(x + door, z - v * .45, x + door + .28 * u, z + v * .55))] + sitters(spots, s, "#4a3a2a", "#e9dcb6"), y - .0262)


def lace(m, x0, x1, z0, z1, y=0., deep=.07, cell=.36, stuff="smooth", tint="white", **look):
    """A breast wall of cast cement, pierced between straps that swing round one another: a four-pointed hole in every cell and two slim ones on each joint.
    100 triangles a cell."""
    count, h, mid = max(1, round((x1 - x0) / cell)), z1 - z0, (z0 + z1) / 2
    w, holes, a = (x1 - x0) / count, [], np.linspace(0, 2 * np.pi, 13)[:-1]
    star = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 2.1 * w * .43, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 2.1 * h * .44], -1)
    leaf = np.array([(0, -1), (.8, -.35), (.8, .35), (0, 1), (-.8, .35), (-.8, -.35)])
    for k in range(count):
        at = x0 + (k + .5) * w
        holes.append(star + (at, mid))
        if k:
            holes += [leaf * (w * .1, h * .17) + (at - w / 2, mid + s * h * .25) for s in (-1, 1)]
    plate(m, stuff, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], deep, holes, y=y, tint=tint, **look)


def walls(m, path, courses, cut=.8):
    """Plain walls along a path walked with the open air on the right hand. courses lists (foot, head, stuff, tint)."""
    for a, b in zip(path, path[1:]):
        with m.along(a, b):
            for z0, z1, stuff, tint in courses:
                panel(m, stuff, oblong(math.hypot(b[0] - a[0], b[1] - a[1]), z1 - z0, math.hypot(b[0] - a[0], b[1] - a[1]) / 2, (z0 + z1) / 2), cut=cut, tint=tint)


def sheet(m, stuff, q, thick=.02, tint=None, **look):
    """A thin flat thing with all six of its sides: a tin roof over a door, a strip of lead. q: the corners of its upper side, counter-clockwise as seen from above."""
    top = np.asarray(q, float)
    low = top - (0, 0, thick)
    sides = [[low[k], low[(k + 1) % 4], top[(k + 1) % 4], top[k]] for k in range(4)]
    m.quads(stuff, [top, low[::-1]] + sides, tint=tint, **look)


def showcase(m, x, z, w, h, y, art, corner=.07):
    """A flat glass case in a frame of bright metal with cut corners, a lamp along its top. art(w, h) draws what is in it about 0, 0 on a face at 0."""
    with m.at(x, y, z):
        box(m, "steel", (-w / 2 + .03, -.03, .03), (w / 2 - .03, 0, h - .03), bevel=0, hide="f", tint="#3b3d3f")
        with m.at(0, -.032, h / 2):
            art(w - .17, h - .17)
        line = [(corner - w / 2, 0), (w / 2 - corner, 0), (w / 2, corner), (w / 2, h - corner), (w / 2 - corner, h), (corner - w / 2, h), (-w / 2, h - corner), (-w / 2, corner)]
        sweep(m, "chrome", [(0, 0), (0, .05), (-.015, .07), (-.04, .07), (-.05, .06), (-.065, .06), (-.08, .035), (-.08, .022)], [(a, 0, b) for a, b in line], up=OUT, closed=True, ring_closed=False, tint="#cfd2d2")
        m.quads("glass", [[(.06 - w / 2, -.045, .06), (w / 2 - .06, -.045, .06), (w / 2 - .06, -.045, h - .06), (.06 - w / 2, -.045, h - .06)]], tint=(.6, .7, .7), fade=.12)
        stain(m, "drip", 0, 0, w * .7, .4, .5)

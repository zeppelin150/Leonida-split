"""The three slides that have been here from the start, half a tube of fibreglass each, on posts, from the shrine down into the lagoon; and the serpent the yellow one comes out of."""
import math

import numpy as np

from parts import rocks, site
from parts.wear import stain
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, plate, rod, sweep, tube

from .resort_temple_plan import SLIDES, WATER, height, slide_line, turned
from .resort_temple_water import outfall, rush

TROUGH = np.array([(1.13, .93), (1.12, .6), (1.02, .33), (.8, .15), (.45, .06), (0, .03), (-.45, .06), (-.8, .15), (-1.02, .33), (-1.12, .6), (-1.13, .93)])


def slides(m):
    for turn, bend, paint, inside in SLIDES:
        with m.at(turn=turn):
            slide(m, bend, paint, inside, turn)
    with m.at(0, 17.35, 0):
        serpent(m)
    closed(m)


def slide(m, bend, paint, inside, turn):
    line = slide_line(bend)
    net = np.array([[(x + u, y, z + v) for u, v in TROUGH] for x, y, z in line])
    m.both("gloss", net, thick=.035, tint=inside, under=paint)
    lip = lambda s: [(x + s * 1.16, y, z + .93) for x, y, z in line]
    for s in (-1, 1):
        tube(m, "gloss", lip(s), .075, 6, tint=paint)
        tube(m, "led", [(a + s * .09, b, c - .07) for a, b, c in lip(s)[1:]], .028, 4, tint=inside)
    for p, by in ((line[0], -.01), (line[-1], .01)):                     # a bead round both its ends
        tube(m, "gloss", [(p[0] + u, p[1] + by, p[2] + v - .015) for u, v in TROUGH], .035, 5, tint=paint)
    rush(m, line, TROUGH[3:8]), joints(m, line, paint, turn), outfall(m, line[-1])


def joints(m, line, paint, turn):
    """A collar every two metres, posts every three."""
    way = np.cumsum(np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1)])
    at = lambda far: np.array([np.interp(far, way, line[:, k]) for k in range(3)])
    for far in np.arange(1.2, way[-1] - .3, 2.):
        flange(m, at(far), paint)
    for far in np.arange(3.2, way[-1] - 1.2, 3.1):
        legs(m, at(far), turn)


def flange(m, p, paint):
    """Where two lengths are bolted together: a collar round the outside, six bolts."""
    path = [(p[0] + u * 1.03, p[1], p[2] + v - .05) for u, v in TROUGH[1:-1]]
    sweep(m, "gloss", [(-.03, -.045), (.05, -.045), (.05, .045), (-.03, .045)], path, up=(0, 1, 0), caps=True, limit=60, tint=paint, vary=.06)
    for u, v in (TROUGH[2], TROUGH[4], TROUGH[6], TROUGH[8]):
        rod(m, "chrome", (p[0] + u * 1.1, p[1] - .07, p[2] + v - .1), (p[0] + u * 1.1, p[1] + .07, p[2] + v - .1), .022, 5)


def legs(m, p, turn):
    """Two posts and a saddle under it, down to whatever is below; braced where they are long."""
    x, y, z = p
    put = turned(turn)
    feet = [height(*put(x + s * .82, y)) for s in (-1, 1)]
    if z - max(feet) < .25:
        return
    box(m, "steel", (x - .98, y - .06, z - .12), (x + .98, y + .06, z + .02), bevel=.01, tint="white")
    for s, foot in zip((-1, 1), feet):
        foot = foot if foot > WATER else .05
        rod(m, "steel", (x + s * .82, y, foot), (x + s * .82, y, z - .1), .065, 7, end="none", tint="white")
        lathe(m, "steel", [(.17, 0), (.17, .03), (.07, .05)], x + s * .82, y, max(foot, .05), 8, tint="silver")
        if foot > WATER:
            stain(m, "rustwide", x + s * .82, y, .5, .36, .7, foot + .004, flat=True)
    low = max(feet)
    if z - low > 1.6:
        for s in (-1, 1):
            rod(m, "steel", (x + s * .82, y, low + .25), (x - s * .82, y, z - .25), .022, 5, tint="silver")


# the serpent ---------------------------------------------------------------------------------------------------------------------

FANGS = [((s * 1.12, 2.05, 2.72), (s * 1.06, 2.32, 1.72)) for s in (-1, 1)] + [((s * .42, 2.2, 2.62), (s * .42, 2.32, 2.12)) for s in (-1, 1)]


def plates(p):
    """Its scales: 0 in the seams between them, 1 in the middle; none round the eyes and on the gums."""
    row = np.floor(p[:, 1] / .36)
    across = (np.where(np.abs(p[:, 0]) > 1.55, p[:, 2], p[:, 0]) / .44 + .5 * (row % 2)) % 1 - .5
    along = (p[:, 1] / .36) % 1 - .5
    bare = np.linalg.norm(np.column_stack([np.abs(p[:, 0]), p[:, 1:]]) - (1.6, .24, 2.98), axis=1) < .62
    return np.clip(1.25 - 2.4 * np.hypot(across, along), 0, 1) ** .6 * ~bare * (p[:, 1] < 2.35)


def head_shape(p, back=4.):
    """A head 5 m long with the slide between its jaws. +y is the way it looks."""
    q = p * (1, 1, 1)
    side = np.abs(q[:, 0])
    s = np.column_stack([side, q[:, 1], q[:, 2]])
    skull = rocks.slab(s, (0, -.6, 2.3), (1.95, 1.35, 1.5), .6)
    snout = rocks.slab(s - np.column_stack([0 * side, 0 * side, .16 * np.clip(q[:, 1], 0, 3) ** 1.3]), (0, 1.25, 2.72), (1.5, 1.5, .52), .32)
    jaw = rocks.slab(s, (0, 1., .32), (1.62, 1.7, .42), .2)
    f = rocks.join(rocks.join(skull, snout, .5), jaw, .3)
    f = rocks.join(f, rocks.pole(s, [(1.45, .55, 3.15), (1.5, -.5, 3.75), (1.2, -1.6, 3.9)], [.3, .42, .2]), .25)          # the brow
    f = rocks.join(f, rocks.pole(s, [(.55, 2.7, 3.4), (.75, 2.45, 3.95), (.45, 2.05, 4.1), (.3, 2.2, 3.8)], [.24, .22, .18, .12]), .2)       # a curl on its nose
    throat = rocks.slab(s, (0, 4.9 - back, 1.5), (1.24, back, .98), .35)
    f = rocks.cut(f, throat, .12)
    f = rocks.cut(f, rocks.ball(s, (1.72, .28, 3.0), .46), .08)
    f = rocks.join(f, rocks.ball(s, (1.5, .24, 2.98), .4), .03)
    return f - .05 * plates(p) * np.clip((p[:, 2] - .8) * 3, 0, 1)


def scales(s):
    """Blue green with a yellow belly, red gums, white eyes; all of it ten summers old."""
    p, old = s.p, rocks.clouds(s.p, (.7, .7, .5), 5)[:, None]
    mix = lambda a, b, t: a * (1 - t) + b * t
    c = np.tile((.06, .42, .38), (len(p), 1))
    c = mix(c, np.array((.82, .6, .2)), (np.clip((1.05 - p[:, 2]) * 4, 0, 1))[:, None])
    seam = (1 - plates(p))[:, None] * (p[:, 2:3] > .9)
    c = mix(c, np.array((.04, .2, .2)), seam * .85)
    gum = (np.abs(p[:, 0]) < 1.27) & (p[:, 2] > .5) & (p[:, 2] < 2.5)
    c = np.where(gum[:, None], (.62, .16, .14), c)
    eye = np.linalg.norm(np.column_stack([np.abs(p[:, 0]), p[:, 1:]]) - (1.5, .24, 2.98), axis=1)
    c = np.where((eye < .43)[:, None], (.93, .88, .74), c)
    c = mix(c, np.array((.66, .6, .5)), np.clip(old * .7 - .1, 0, .3))
    return c * (1 - .55 * s.hollow[:, None]) + .1 * s.edge[:, None]


def serpent(m):
    rocks.sculpt(m, head_shape, (-2.7, -2.4, -.2), (2.7, 3.3, 4.7), .068, 11000, scales, reach=.8, fine=2., both=("smooth", "smooth"), wide=.22)
    for a, b in FANGS:
        rod(m, "smooth", a, b, .2 if abs(a[0]) > 1 else .12, 8, taper=.15, tint="#f3ead2")
    for s in (-1, 1):
        for k in range(3):
            rod(m, "smooth", (s * 1.42, .9 + .55 * k, .66), (s * 1.42, .95 + .55 * k, 1.12), .13, 7, taper=.2, tint="#f3ead2")
        pupil(m, s)
    for k in range(13):                                                 # feathers, as a collar behind its head
        a = math.radians(-24 + 19 * k)
        with m.at(0, -1.3, 2.45, lean=90 - math.degrees(a)):
            feather(m, 3. if k % 2 else 3.5, ("#b4483a", "#d9a03a", "#2f8f86")[k % 3])


def pupil(m, s):
    a = np.linspace(0, math.tau, 9)[:-1]
    for w, h, far, paint in ((.27, .27, .408, "#ffab1e"), (.09, .23, .416, "#14181a")):
        u, v = np.append(w * np.cos(a), 0) + .42, np.append(h * np.sin(a), 0) + .04              # seen from the side, looking a little ahead
        ball = np.stack([np.sqrt(np.maximum(1 - u ** 2 - v ** 2, 0)) * s, u, v], -1) / 1.
        m.put("led" if w > .2 else "gloss", (s * 1.5, .24, 2.98) + ball * far, [(8, j, (j + 1) % 8)[::s] for j in range(8)], tint=paint)


def feather(m, long, paint):
    """One stiff feather of painted board with its quill."""
    line = [(-.05, 1.7), (-.3, 2.1), (-.36, long - .35), (-.14, long - .04), (0, long), (.14, long - .04), (.36, long - .35), (.3, 2.1), (.05, 1.7)]
    plate(m, "gloss", line[::-1], .07, y=-.035, tint=paint)
    for y in (-.05, .05):
        beam(m, "gloss", (0, y, 1.6), (0, y, long - .15), .05, .03, up=(0, 1, 0), bevel=0, tint="#f0e2c0")


def closed(m):
    """The red one is shut: tape across its mouth, and a board that tells why."""
    with m.at(turn=90):
        site.tape(m, ((-1.25, 4.6, 18.75), (1.25, 4.5, 18.9)), sag=.1)
        site.tape(m, ((-1.3, 18.7, 1.5), (1.3, 18.8, 1.62)), sag=.1)
        with m.along((1.15, 18.9), (-1.15, 18.9)):
            box(m, "bare", (.1, -.05, 1.1), (2.2, 0, 1.98), bevel=.01, tint="#cdb894")
            for z, text, high in ((1.74, "CERRADO", .26), (1.44, "SNAKE", .24), (1.2, "(a real one)", .13)):
                flat(m, "paint", [("#8f2320", moved(lay(text, "hand", high), 1.15, z))], -.056)

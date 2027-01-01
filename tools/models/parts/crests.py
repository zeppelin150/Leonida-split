"""What a front wears for its dignity or on a holiday: a painted coat of arms with its wreath and its motto, drawings carved in relief or sawn out of board, with neon round
their edge or without, pleated fans under a window.

All in a wall's frame: x along, z up, the wall at y = 0, faces looking out to -y. Pictures are names from parts/drawings.py and pictures/signs.py. Arms, shells, masks and
swags all in stone are mouldings.carved.
"""
import math

import numpy as np

from shop.colour import shade
from shop.fonts import thin
from shop.letters import _upright, bowed, fill, flat, inside, lay, moved, raised, rims
from shop.mesh import unit
from shop.outline import area, clip, creased, grow
from shop.solids import beam, box, lathe, plate

from . import household  # noqa: F401 (brings the stuff bottleglass)
from .drawings import drawing
from .fittings import spaced
from .lamps import gas
from .signs import _flaked, _pinned_up

SHIELDS = {                                                            # the right half of each, 1 high, from its foot up
    "heater": ((0, 0), (.15, .08), (.265, .2), (.335, .35), (.37, .52), (.37, .96), (0, 1.)),
    "round": ((0, 0), (.12, .015), (.23, .065), (.32, .16), (.37, .3), (.37, .97), (0, .97)),
    "oval": ((0, 0), (.14, .035), (.26, .13), (.345, .29), (.375, .5), (.345, .71), (.26, .87), (.14, .965), (0, 1.)),
}
# which parts a shield is divided into for so many fields, and for each: the middle of its picture and how large that is
PARTS = {
    1: (((-1, 0, 1, 1), (0, .54, .56)),),
    2: (((-1, 0, 0, 1), (-.175, .62, .29)), ((0, 0, 1, 1), (.175, .62, .29))),
    3: (((-1, .47, 0, 1), (-.18, .71, .31)), ((0, .47, 1, 1), (.18, .71, .31)), ((-1, 0, 1, .47), (0, .26, .34))),
    4: (((-1, .5, 0, 1), (-.18, .72, .3)), ((0, .5, 1, 1), (.18, .72, .3)), ((-1, 0, 0, .5), (-.145, .32, .26)), ((0, 0, 1, .5), (.145, .32, .26))),
}


def arms(m, x=0., z=3., y=0., h=1., fields=(("#a9d2df", "ship"), ("#8f2f2c", "key"), ("#e8dcc0", "palm"), ("#2b6a94", "marlin")), shape="heater", rim="gold",
         crest="crown", wreath="#3f7a45", berry="#b3262b", motto=None, ribbon="cream", ink="oxblood", deep=.05, tilt=4.):
    """A painted coat of arms, the foot of its shield at z and h high, tipped forward by tilt: 1,600 triangles with a crest, a wreath and four pictures, 300 with one picture
    and neither; a motto is 250 more. fields are one to four times (paint, drawing or None), the upper ones first; shape is heater, round or oval."""
    half = np.array(SHIELDS[shape])
    line = np.concatenate([half, (half * (-1, 1))[::-1][1:-1]]) * h
    layers = []
    for (paint, picture), ((x0, z0, x1, z1), (a, b, size)) in zip(fields, PARTS[len(fields)]):
        layers.append((paint, [[clip(line, np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], float) * h)]]))
        layers += _small(picture, a * h, (b - size / 2) * h, size * h) if picture else []
    with m.at(x, y, z, tip=tilt), m.at(0, -math.tan(math.radians(tilt)) * h * .02, 0):
        plate(m, "gloss", grow(line, h * .035), deep, y=-deep, back=tilt > 0, tint=rim)
        flat(m, "gloss", layers, -deep - .003)
        if tilt > 0:
            box(m, "iron", (-.025, -.004, h * .8), (.025, .02 + h * 1.1 * math.tan(math.radians(tilt)), h * .8 + .04), bevel=0, tint="black")
        if crest:
            relief(m, crest, 0, h * 1.2, h * .4, high=deep * .8, soft=0)
        t = np.linspace(0, 1, 9)
        for s in (-1, 1) if wreath else ():
            leaves(m, np.stack([s * h * (.05 + .46 * np.sin(t * 2.2)), h * (-.09 + 1.02 * t ** 1.1)], -1), -.004, h * .18, h * .115, wreath, berry)
        if motto:
            _banderole(m, motto, h, deep, ribbon, ink)


def _small(picture, x, z, size):
    """A drawing at x, z without the corners that nobody would miss in one so small."""
    return [(paint, [[thin(q, .006 * size) for q in word] for word in moved(letters, x, z, size=size)]) for paint, letters in drawing(picture)]


def _banderole(m, words, h, deep, tint, ink):
    """The ribbon under a shield, its ends folded back behind it, and what is written on it."""
    a, r, wide = np.linspace(-.5, .5, 9), h * 1.15, h * .15
    line = np.stack([np.sin(a) * r, r - np.cos(a) * r - h * .13], -1)
    inner = np.stack([np.sin(a) * (r - wide), r - np.cos(a) * (r - wide) - h * .13], -1)
    for s in (-1, 1):
        end = np.array([(.38, -.05), (.66, .03), (.6, .1), (.63, .2), (.38, .12)]) * h * (s, 1)
        plate(m, "gloss", end[::s], .008, y=-deep * .6, tint=shade(tint, .7))
    plate(m, "gloss", np.concatenate([line, inner[::-1]]), .01, y=-deep - .012, tint=tint)
    flat(m, "gloss", [(ink, moved(bowed(lay(words, "slab", fit=(h * .9, wide * .56), fine=.1), -(r - wide / 2)), 0, -h * .13 + wide / 2))], -deep - .015)


def leaves(m, line, y=0., wide=.22, step=.17, tint="#3f7a45", berry="#b3262b", back=False):
    """A garland carved in relief along a flat line of (x, z): a pair of leaves and a berry (None for none) at every step. 8 triangles a step, a berry 8 more.
    back=True draws their other sides too, for a wreath that stands free: 4 more a step, 6 a berry."""
    p = np.asarray(spaced(line, step), float)
    way = unit(np.gradient(p, axis=0))
    side = np.stack([-way[:, 1], way[:, 0]], -1)
    for s in (-1, 1):
        foot, tip = p - way * step * .42 + side * s * wide * .06, p + way * step * .4 + side * s * wide * .46
        mid, across = foot * .45 + tip * .55, unit(tip - foot) @ np.array([[0, 1], [-1, 0]]) * wide * .17
        net = np.stack([np.stack([q[:, 0], np.full(len(q), y - d), q[:, 1]], -1) for q, d in ((foot, .004), (mid - across, .004), (tip, .008), (mid + across, .004), (mid, .12 * wide))], 1)
        m.put("gloss", net.reshape(-1, 3), (np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])[None] + 5 * np.arange(len(p))[:, None, None]).reshape(-1, 3), None, tint=tint, vary=.1)
        if back:
            m.quads("gloss", net[:, [0, 3, 2, 1]], tint=tint)
    if berry:
        studs(m, p - way * step * .36, y, wide * .17, berry, back=back)


def studs(m, spots, y=0., r=.02, tint="#b3262b", deep=.8, back=False):
    """Little domes on a wall at spots (x, z): berries, bulbs that don't light up, bosses. 8 triangles each, 6 more with back=True, which shuts them behind."""
    a, k = np.linspace(0, 2 * math.pi, 9)[:-1], np.arange(8)
    ring = np.stack([np.cos(a), np.sin(a)], -1) * r
    for x, z in spots:
        p = np.concatenate([np.stack([x + ring[:, 0], np.full(8, y), z + ring[:, 1]], -1), [(x, y - r * deep, z)]])
        n = unit(np.concatenate([np.stack([ring[:, 0], np.full(8, -r * .55), ring[:, 1]], -1), [(0, -1., 0)]]))
        m.put("gloss", p, np.stack([k, (k + 1) % 8, np.full(8, 8)], -1), n, tint=tint, vary=.05)
        if back:
            m.put("gloss", p[:8], [(0, j + 1, j) for j in range(1, 7)], np.repeat([(0, 1., 0)], 8, 0), tint=tint)


def relief(m, picture="cock", x=0., z=2., size=.6, y=0., tint=None, swap=None, high=.03, soft=.004, stuff="smooth", disc=None, rim="gold"):
    """A drawing carved in relief, its middle at x, z: painted, or all in one tint as plaster, terracotta or bronze. 500 to 900 triangles, 300 to 600 with soft=0.
    disc is the paint of a round field behind it with a moulded rim, 200 more."""
    if disc:
        with m.at(x, y, z, tip=90):
            r = size * .68
            lathe(m, stuff, [(r + .02, 0), (r + .03, .02), (r + .01, .045), (r - .015, .03)], seg=28, limit=40, tint=rim), lathe(m, stuff, [(r - .012, .02), (0, .02)], seg=28, tint=disc)
        y -= .02
    under = []
    for k, (paint, letters) in enumerate((p, moved(q, x, z - size / 2, size=size)) for p, q in drawing(picture, swap) if p != "-"):
        every = np.concatenate(letters[0])
        foot = high - .001 if under and inside(every * .98 + every.mean(0) * .02, under).mean() > .95 else 0           # what lies on another piece begins there
        raised(m, stuff, letters, high + .0022 * k - foot, y - foot, tint or paint, soft=soft if np.ptp(every, axis=0).min() > 6 * soft else 0, vary=0)
        under += letters[0]


def cutout(m, picture="marlin", x=0., z=2., size=1.2, deep=.03, off=.025, swap=None, neon=None, back=False, plain=False, lights=True):
    """A drawing sawn out of board and painted, standing off a wall on pins. size is across its box. 350 to 1,200 triangles, plain 240 to 970: no chips
    and no pins. neon="pink" lays a tube along its edge, 250 to 750 more; back=True paints the other side too and leaves out the pins, for one on a post or a roof."""
    layers, front = [(p, moved(q, x, z - size / 2, size=size)) for p, q in drawing(picture, swap)], -off - deep - .003
    whole = _sawn(layers)
    p, t, _ = fill([whole])
    loops = [p[loop] for loop in rims(t)]
    _sides(m, loops, -off + .003 * back, front)
    m.dice.normal(0, 1, 4 * (1 + len(loops) * (not plain)))          # it used to have a front of its own and soft edges under the paint: what a model draws after it stays as it was
    flat(m, "gloss", layers, front)
    if not plain:
        _flaked(m, loops, front, .45)
    if back:
        _behind(m, layers, off)
    else:
        m.put("gloss", _upright(-off)(p)[0], t[:, ::-1], np.repeat([(0, 1., 0)], len(p), 0), tint="slate")
    if not (back or plain):
        _pinned_up(m, [whole], off, size * .3)
    if neon:
        gas(m, _edges(loops, size), neon, front - .014, .006 + .003 * size, True, 4, lights)


def _sides(m, loops, near, far):
    """Where the saw went: the edges of a board between y = near and y = far, which its two painted faces share."""
    for q in loops:
        line, n, v, gaps = creased(q, limit=38)
        m.grid("gloss", np.stack([_upright(y)(line)[0] for y in (near, far)]), np.stack([_upright(0)(n)[0]] * 2), np.stack(np.broadcast_arrays(v[None], [[0.], [near - far]]), -1),
               drop=gaps, tint="slate", vary=.02)


def _behind(m, layers, off):
    """The same picture on the other side of its board, which shows it the other way round."""
    with m.at(0, .003 - off, 0, turn=180):
        flat(m, "gloss", [(paint, [[(q * (-1, 1))[::-1] for q in word] for word in letters]) for paint, letters in layers], 0)


def _edges(loops, size):
    """Where a tube runs round a board: a little inside its edge, and not round the smallest pieces."""
    return [thin(grow(q, -.02 * size), size * .005) for q in loops if area(q) > .004 * size * size]


def _sawn(layers):
    """All lines of a drawing in one, as the saw sees them: without what lies under a hole (the paint -)."""
    lines = [[q for word in letters for q in word] for _, letters in layers]
    if all(paint != "-" for paint, _ in layers):
        return sum(lines, [])
    p, t, top = fill(lines)
    return [p[loop] for loop in rims(t[np.array([paint != "-" for paint, _ in layers])[top]])]


def fan(m, x=0., z=1., r=.62, paints=("#3d5488", "#e9e5da", "#b23a35"), y=0., full=False, rail=None):
    """A half round fan of pleated cloth that hangs under a window or on a rail for a holiday, its middle at x, z; full=True is a whole rosette. 190 triangles, 390 whole.
    paints go from its heart outwards; rail is the paint of a batten along its top."""
    n = 64 if full else 32
    a, sides = np.linspace(2 * math.pi, 0 if full else math.pi, n + 1), 2 * len(paints)
    edge = np.linspace(.3, 1, len(paints) + 1)[1:]
    sag = 1 + (0 if full else .03) * np.sin(a * 2 + m.rnd(0, 6))
    fold = np.where(np.arange(n + 1) % 2, -.012, -.05)
    rings = np.stack([np.append(.06, edge[:-1]), edge], -1).ravel() * r
    p = np.array([np.stack([q * np.cos(a) * sag, np.minimum(-.008, fold * (.3 + q / r)) - .05 * (q / r) * (1 if full else np.sin(-a)), q * np.sin(a) * sag], -1) for q in rings])
    way = np.gradient(p[-1][:, 1])
    look = unit(np.stack([np.tile(way * 9, (sides, 1)), np.full((sides, n + 1), -1.), np.zeros((sides, n + 1))], -1))
    uv = np.stack([np.tile(a * r, (sides, 1)), np.repeat(rings[:, None], n + 1, 1)], -1)
    with m.at(x, y, z):
        for k, paint in enumerate(paints):
            m.grid("paint", p[2 * k:2 * k + 2], look[2 * k:2 * k + 2], uv[2 * k:2 * k + 2], tint=paint, vary=.05)
        if full:
            studs(m, [(0, 0)], -.02, r * .12, paints[-1], .4)
        if rail:
            beam(m, "gloss", (-r, -.03, 0), (r, -.03, 0), .05, .03, bevel=0, tint=rail)


def bottle_ends(m, spots, y=0., r=.044, tints=("#3f7a4a", "#5f9a5a", "#b9d8cf", "#7a4a1e", "#9fc9dc")):
    """The bottoms of bottles that a wall was set with while its plaster was wet, at spots (x, z): a name, a star, a garden wall that lets light through. 21 triangles each."""
    for u, v in spots:
        with m.at(u, y, v, tip=90):
            lathe(m, "bottleglass", [(r, -.004), (r * .86, .026), (0, .012)], seg=7, limit=60, tint=m.pick(tints), vary=.08)

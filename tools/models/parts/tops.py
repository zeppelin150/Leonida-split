"""Roofs for streets of houses, at a quarter of the triangles of the finest ones in roofs: barrel tile, whitewashed slabs, hipped and saddle roofs, gable walls with
scrolled or stepped heads, urns, balls and weather vanes. Made for the shops under the arcades.

Roofs stand on walls that end at z and are drawn about the middle of the building, its front to +y. Gables are drawn in a wall's frame: x along, z up,
outside is -y. An edge is a list of points (x, z) about the wall's middle, from its foot at the left over the top and down again.
"""
import math

import numpy as np

from shop import letters
from shop.colour import shade
from shop.finish import noise
from shop.mesh import unit
from shop.outline import lines, span
from shop.solids import beam, box, floor, lathe, plate, rod, sweep

from . import roofs
from .clay import BARREL, COURSE, MORTAR, half_tile, head
from .names import Names
from .roofs import upright, weathered
from .walls import TRIM, aside
from .wear import CLEAR, STREAKS, band, stain


# coverings ----------------------------------------------------------------------------------------------------------

def paletile(m, flat, tint=None, age=.4, pitch=.3, row=3., shut=False):
    """Barrel tile for roofs that many copies have: the picture and the wave of roofs.claytile in a quarter of the triangles. The ends of the covers show at the
    eave, stopped with mortar; shut stops the upper ends too, for a slope one sees from behind or from above, in a Style how=dict(shut=True): 26 triangles a metre."""
    (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
    count, shape = max(1, round((x1 - x0) / pitch)), BARREL[[0, 2, 4, 5, 6]]
    wide = (x1 - x0) / count
    for k in range(count):
        xs = np.minimum(x0 + (k + .3 + shape[:, 0]) * wide, x1)
        ends = np.array([upright(flat, x) for x in xs])
        if (ends[:, 1] - ends[:, 0]).max() < .02:
            continue
        share = np.linspace(0, 1, max(2, math.ceil((y1 - y0) / row) + 1))[:, None]
        y = ends[:, 0] + (ends[:, 1] - ends[:, 0]) * share
        p = np.stack([np.broadcast_to(xs, y.shape), y, np.broadcast_to(shape[:, 1], y.shape)], -1)
        n = np.stack([np.sin(np.radians(shape[:, 2])), 0 * xs, np.cos(np.radians(shape[:, 2]))], -1)
        uv = np.stack([np.broadcast_to(shape[:, 0] * pitch, y.shape), y - y0], -1) + (round(m.rnd(0, 7)) * pitch, round(m.rnd(0, 5)) * COURSE)
        tone = weathered(m, tint, .05) * (.74 + .34 * noise(p.reshape(-1, 3) @ m.turned.T + m.moved, 1.1, 5)[:, None])
        m.grid("claytile", p, np.broadcast_to(n, p.shape), uv, tint=tone)
        if ends[:, 0].max() < y0 + .05:
            high = [(x, y0, h) for x, h in zip(xs, shape[:, 1])]              # right at the wave's own end, or one sees between the two, and no lower than the board's top
            m.put("cement", [(xs[0], y0, -.018), (xs[2], y0, -.018), high[2], high[1], high[0]], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint="#7d6c58")
            m.quads("cement", [[(xs[a], y0, -.018), (xs[a + 1], y0, -.018), high[a + 1], high[a]] for a in (2, 3)], tint="#7d6c58")
    if shut:
        with aside(m):
            head(m, flat, True, pitch)


def stepped(m, flat, tint=None, age=.4, step=.3, rise=.045, under=None):
    """Limestone slabs under many coats of whitewash, each course standing on the one below and closed at its ends. The old houses of the islands drink the rain
    that falls on it, so it is kept white. 680 triangles for a slope ten metres wide. under: True, or a paint, for a smooth underside where one looks up at the
    slabs themselves, as below a veranda or where a slope ends in the open; a roofs.Style lays boards there unless its how says under."""
    y0, y1, sides = flat[:, 1].min(), flat[:, 1].max(), []
    for low in np.arange(y0, y1 - .02, step):
        top = min(low + step, y1)
        ends = np.array([span(flat, y) or (0, 0) for y in (low + 1e-4, top - 1e-4)])
        cuts, tone = lines(0, 1, max(.02, 1.3 / max(ends[0, 1] - ends[0, 0], .1))), weathered(m, tint, .02 + .05 * age)
        foot, head = ends[:, :1] + (ends[:, 1:] - ends[:, :1]) * np.array(cuts)
        rows = [np.stack(np.broadcast_arrays(x, y, h), -1) for x, y, h in ((foot, low, -.01), (foot, low, rise - .012), (foot, low + .014, rise), (head, top, .003))]
        for r, dull in ((0, .66), (1, .86), (2, 1.)):
            net = np.array(rows[r:r + 2])
            m.grid("smooth", net, None, net[..., :2] + (0, r * .3), tint=np.repeat((tone * dull)[None], 2 * len(cuts), 0))
        left, right = (np.array([row[j] for row in rows]) + (by, 0, 0) for j, by in ((0, .0015), (-1, -.0015)))          # its ends, a hair inside the edge, where a strip may lie
        q = np.array([left, right[[0, 3, 2, 1]]])
        m.quads("smooth", q, q[..., 1:], tint=tone * .8)
        sides.append(q)
    if under:
        _ceiling(m, flat, np.array(sides), under, tint)


def _ceiling(m, flat, sides, under, tint, z=-.016):
    """What is seen of a slope from below: one smooth sheet under its slabs and the strips over its edges, closed up to the slabs all round."""
    tint, after = tint if under is True else under, np.roll(flat, -1, 0)
    for part in roofs.pieces(flat):
        floor(m, "smooth", part, z, cut=3., flip=True, tint=tint)
    drop = lambda p: p * (1, 1, 0) + (0, 0, z)
    left, right = sides[:, 0], sides[:, 1]
    shut = [np.stack([left[:, 0], left[:, 3], drop(left[:, 3]), drop(left[:, 0])], 1), np.stack([right[:, 0], drop(right[:, 0]), drop(right[:, 1]), right[:, 1]], 1)]
    level = np.abs(after[:, 1] - flat[:, 1]) < 1e-3          # the eave, whose slabs begin lower, and the head
    low, high = (np.column_stack([p, np.where(p[:, 1] < flat[:, 1].min() + 1e-3, -.01, .003)])[level] for p in (flat, after))
    m.quads("smooth", np.concatenate([*shut, np.stack([drop(low), drop(high), high, low], 1)]), tint=tint)


roofs.COVERS.update(paletile=paletile, stepped=stepped)
roofs.CAPS.update(paletile="claytile", stepped="smooth")


BED = shade(MORTAR, .7)          # what hips and ridges lie in, as dark as the tiles by now: pale lumps are the first thing one would see of such a roof


def ridgetiles(m, a, b, tint=None, r=.12, step=.42, lift=.05, stop=False, mortar=BED):
    """Half-round tiles over a hip or a ridge, from a up to or along to b, bedded in mortar. stop closes the end at a, stop="both" the one at b as
    well. 24 triangles each."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, way = float(np.linalg.norm(b - a)), unit(b - a)
    up = unit(np.cross(np.cross(way, (0, 0, 1.)), way))
    count = max(1, round(long / step))
    for k in range(count):                                              # a little longer or shorter, so that the last one always reaches b
        p = a + way * (k * long / count - .03) + up * lift
        half_tile(m, p, p + way * (long / count + .05) + up * .008, r, tint, up, seg=4, taper=.9)
    bed = [(-.15, -.03), (.15, -.03), (.1, lift + .02), (-.1, lift + .02)]
    ends = [(a - way * .03, way, r, lift), (b + way * .02, -way, r * .9, lift + .008)][:2 if stop == "both" else 1 if stop else 0]
    sweep(m, "cement", bed, [q for q, *_ in ends] + [a, b][len(ends):], caps=False, cut=3., tint=mortar)
    for p, w, r1, high in ends:                                         # mortar in the tile's mouth, as far as its own edge, and the end of the bed below
        flat = np.cross(w, up)
        arch = [p - w * .0036 + flat * r1 * math.cos(t) + up * (high + r1 * .82 * math.sin(t)) for t in np.linspace(-.12, math.pi + .12, 5)]
        m.put("cement", arch, [(0, k, k + 1) for k in (1, 2, 3)], tint=mortar)
        m.quads("cement", [[p + flat * x + up * h for x, h in bed]], tint=mortar)


def peaks(m, tops, finish="paletile", mortar=BED):
    """The lumps of mortar at the tops of hips, where three or four rows of ridge tiles meet: without them one looks into the rows from above. 21 triangles each."""
    with aside(m):
        for x, y, z in {tuple(np.round(p, 3).tolist()) for p in tops} if finish == "paletile" else ():
            lathe(m, "cement", [(.18, -.03), (.145, .16), (0, .215)], x, y, z, 7, tint=mortar)


def verge(m, a, b, tint=None, r=.1):
    """Half-round tiles along the open edge of a slope, from its eave at a up to b: what keeps the wind from getting under the others. 20 triangles a metre."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ring = [(r * math.cos(t), r * .9 * math.sin(t) + .03) for t in np.linspace(-.5, math.pi + .5, 6)]
    sweep(m, "claytile", ring, [a, b], caps=True, cut=1.2, limit=70, tint=tint, vary=.08)


def tails(m, a, b, slope, over, tint="white", gap=.85, drop=.13, hips=None):
    """Rafter ends under an open eave from a to b (left to right from outside), a quarter as dear as roofs.tails: they are seen from a storey below. 10 triangles each."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, way = float(np.linalg.norm(b - a)), unit(b - a)
    back = np.array([-way[1], way[0], 0])
    for s in np.linspace(.14, long - .14, max(2, round(long / gap) + 1)):
        far = min(over + .06, min(s, long - s) * hips - .07 if hips else 9)
        if far > .1:
            p = a + way * s - (0, 0, drop)
            beam(m, "paint", p + back * .035 + (0, 0, .035 * slope), p + back * far + (0, 0, far * slope), .05, .1, bevel=0, cut=9., hide="t", tint=tint, vary=.05)


def under_eaves(m, planes, slope, over, tint):
    """Rafter ends for every level eave of a hipped roof, from its slopes: 320 triangles for 6 by 8 m. slope: how much it rises in a metre."""
    for q in planes:
        tails(m, q[0], q[1], slope, over, tint, hips=1.)


# whole roofs ----------------------------------------------------------------------------------------------------------

def curled(m, w, y0, y1, high, low, tint=None, trim="white", foot=None, side=0.):
    """A gallery's roof of sheet metal, w wide, from the wall at y0, where it is high, out to y1, where it is low, curled over at its edge like a wave. 680
    triangles for ten metres; roofs_more.porch_roof has twice as many, in rafters that the gallery's ceiling hides. foot: boards at side to both sides close its
    ends from that height up."""
    line = (np.array(roofs._later("roofs_more").BENDS["bull"]) * (y1 - y0, low - high) + (y0, high))[::-1]
    out = unit(np.gradient(line, axis=0))[:, ::-1] * (1, -1)
    _bent(m, w, line, out, tint)
    m.grid("paint", np.array([[(x, *(p - o * .03)) for x in np.linspace(-w / 2, w / 2, 4)] for p, o in zip(line, out)]), None, tint=trim)
    for s in (-1, 1):          # the boards that close its ends
        sweep(m, "gloss", [(-.066, -.07), (.03, -.07), (.03, .05), (-.066, .05)], [(s * w / 2, *p) for p in (line - out * .03)[::-1]], up=(1, 0, 0), tint=trim)
    under, over = (line[0] + out[0] * k for k in (-.04, .0006))
    xs = np.linspace(w / 2, -w / 2, 4)
    m.quads("paint", [[(a, *under), (b, *under), (b, *over), (a, *over)] for a, b in zip(xs, xs[1:])], tint=trim)
    if foot:
        _endboards(m, line, foot, side, trim)


def _bent(m, w, line, out, tint):
    """The metal of a curled roof, in strips whose edges stand up where they meet."""
    ends = np.linspace(w / 2, -w / 2, max(1, round(w / .85)) + 1)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    for a, b in zip(ends, ends[1:]):
        xs, h = np.array([a, a - .012, a - .024, b]), np.array([0, .034, 0, 0])
        net = np.concatenate([np.broadcast_to(xs[None, :, None], (len(line), 4, 1)), line[:, None] + out[:, None] * h[:, None]], -1)
        m.grid("seam", net, None, np.stack(np.broadcast_arrays(xs, run[:, None]), -1) + m.slide(), tint=tint, vary=.05)
        m.put("seam", net[0, :3], [(0, 2, 1)], tint=tint)          # the open end of the rib


def _endboards(m, line, foot, side, tint):
    """What closes a curled roof at its two ends, from the timbers on the posts up to its curve."""
    ys = np.linspace(line[-1, 0], line[0, 0] - .3, 6)
    tops = np.maximum(np.interp(ys, line[::-1, 0], line[::-1, 1]) - .03, foot)
    wall = np.stack([np.stack([0 * ys + side, ys, v], -1) for v in (0 * ys + foot, tops)])
    for s in (-1, 1):          # from outside, and from under the roof, where its front stands open a hand's breadth
        m.grid("paint", (wall * (s, 1, 1))[:, ::s], tint=tint), m.grid("paint", ((wall - (.02, 0, 0)) * (s, 1, 1))[:, ::-s], tint=tint)
        (_, y, low), high = wall[0, -1], wall[1, -1, 2]
        m.quads("paint", [[(s * side, y, low), (s * (side - .02), y, low), (s * (side - .02), y, high), (s * side, y, high)][::s],
                          [(s * side, ys[0], low), (s * (side - .02), ys[0], low), (s * (side - .02), y, low), (s * side, y, low)][::s]], tint=tint)          # its front edge and its foot


def slope(m, style, p, over, rakes=(0, 0), high=.19):
    """One slope, its corners from the left end of the eave round: the covering, the board along its eave, high across (0 for none), and its underside as far in
    as it can be seen from below, which is over at the eave and rakes at its right and left ends. roofs.dress closes all of it, for more.
    4 by 3 m: 400 triangles in seam, 350 in paletile, 200 in crimp, 1,600 in corrugated or claytile."""
    roofs.cover(m, style.finish, p, style.tint, age=style.age, **style.how)
    if style.finish != "milky":          # one sees through that, and would look at the backs of the boards
        _boards(m, style, p, over, np.broadcast_to(rakes, 2))
    a, b, tile = np.asarray(p[0], float), np.asarray(p[1], float), style.finish == "paletile"
    out = unit(np.cross(b - a, (0, 0, 1.)))
    if style.gutter or not high:
        return high and roofs.fascia(m, a, b, high, tint=style.trim, gutter=style.gutter, plain=True)
    beam(m, "gloss", a - (0, 0, high / 2 + .004), b - (0, 0, high / 2 + .004), .028, high, bevel=.006, cut=5., tint=style.trim)
    if style.edge["drip"]:
        beam(m, "cement" if tile else "seam", a + out * .02, b + out * .02, .05, .012, bevel=0, cut=9., tint=MORTAR if tile else "silver")


def _boards(m, style, p, over, rakes):
    """The underside of a slope, as far in as it can be seen from below."""
    with roofs.laid(m, np.asarray(p, float) - (0, 0, .03)) as flat:
        top, (x0, x1) = flat[:, 1].max(), (flat[:, 0].min(), flat[:, 0].max())
        deep = min(over * 1.1 + .14, top - 1e-3)
        (a, b), (c, e) = span(flat, 1e-4), span(flat, deep)
        floor(m, "paint", [(a, 0), (b, 0), (e, deep), (c, deep)], 0, cut=3., flip=True, tint=style.under)
        for p0, p1 in ((x1 - rakes[0], x1), (x0, x0 + rakes[1])):
            if p1 - p0 > .01:
                floor(m, "paint", [(p0, deep), (p1, deep), (p1, top), (p0, top)], 0, cut=3., flip=True, tint=style.under)
        _shut(m, style, flat, roofs.normal(p), over, deep, (rakes[1], rakes[0]))


def _shut(m, style, flat, n, over, deep, rakes):
    """What keeps the eye out of a slope, in the frame of its underside: an upright board just inside the face of the wall, whose head lies lower than the
    boards, and strips between those and the covering up both ends of it. 6 triangles."""
    y, down, tile = (over + .034) / n[2], np.array([0, -math.sqrt(1 - n[2] ** 2), -n[2]]), "tile" in style.finish
    if y < flat[:, 1].max() - .01:
        c, e = np.array(span(flat, y)) + (rakes[0], -rakes[1])
        m.quads("paint", [[(c, y, 0) + down * .12, (e, y, 0) + down * .12, (e, y, 0), (c, y, 0)]], tint=style.under)
    lean = -.03 * down[1]                    # the covering lies 3 cm straight above this plane, so seen from it both its edges are a little further up
    for x, side, rake in ((flat[:, 0].min(), -1, rakes[0]), (flat[:, 0].max(), 1, rakes[1])):
        edge = flat[np.abs(flat[:, 0] - x) < .002, 1]
        if np.ptp(edge) > .05:               # an upright edge: a gable's, not a hip
            low, top, high = edge.min() + lean, edge.max() if rake else min(edge.max(), deep), {"paletile": .074, "claytile": .104 + .03 * n[2]}.get(style.finish, .036)
            q = [(x, low, 0), (x, top, 0), (x, top + lean, high), (x, low, high)]
            both = (side, -side)[:1 + (style.finish in ("crimp", "shake"))]          # over these one sees its back: they lie lower here and there than it stands
            m.quads("cement" if tile else "paint", [q[::s] for s in both], tint=MORTAR if tile else style.trim)


def hip(m, w, y0, y1, z, rise, style, over=.45, step=.42):
    """Four slopes over walls w wide that run back from y1 to y0, further than they are wide. Gives the corners of each, the two at the ends second and fourth.
    step: how far apart the tiles over its hips and its ridge are, in clay. 6 by 8 m: 2,500 triangles in seam, 3,700 in paletile, 12,600 in corrugated."""
    k, near, far = rise / (w / 2), y1 - w / 2, y0 + w / 2
    low, top, e = z + style.thick - over * k, z + style.thick + rise, w / 2 + over
    c, tops = [(e, y0 - over, low), (e, y1 + over, low), (-e, y1 + over, low), (-e, y0 - over, low)], [(0, far, top), (0, near, top)]
    planes = [[c[0], c[1], tops[1], tops[0]], [c[1], c[2], tops[1]], [c[2], c[3], tops[0], tops[1]], [c[3], c[0], tops[0]]]
    for q in planes:
        slope(m, style, q, over, high=0 if style.gutter else .19)
    _corners(m, style, c, low)
    lines_ = ((c[1], tops[1], 0, 1), (c[2], tops[1], 1, 2), (c[3], tops[0], 2, 3), (c[0], tops[0], 3, 0), (tops[0], tops[1], 2, 0))
    for j, (a, b, one, two) in enumerate(lines_[:5 if near - far > .05 else 4]):          # a square building has no ridge
        if style.finish == "paletile":
            ridgetiles(m, a, b, style.tint, step=step, stop=True if a[2] < b[2] else "both")
        else:
            up = (0, 0, (0, .003, 0, .003, .006)[j])          # at the top they lie on one another, none quite in the plane of the next
            roofs.cap(m, style.finish, np.add(a, up), np.add(b, up), roofs.normal(planes[one]), roofs.normal(planes[two]), style.cap or style.tint, level=j < 4, under=style.below)
    peaks(m, tops, style.finish)
    return planes


def _corners(m, style, c, low):
    """Where the boards of a hip roof's eaves meet. With a gutter they go round in one run."""
    if style.gutter:
        return roofs.eaves(m, c, tint=style.trim, **{**style.edge, "plain": True})
    with aside(m):
        for x, y, _ in c:
            box(m, "gloss", (x - .016, y - .016, low - .197), (x + .016, y + .016, low - .003), bevel=0, hide="t", tint=style.trim)


def limewashed(m, w, d, z, rise, over=.34, courses=10, tint="white", age=.5):
    """A hipped roof over a building w by d, of stone slabs in steps that go round the whole house, limewashed all over by people who drink the rain that falls
    on it: it runs down slowly, into the cistern. Gives the corners of its four slopes. 7 by 5 m: 950 triangles. For one slope, or thinner slabs: the finish stepped."""
    c, half, high = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)]), np.array([w / 2 + over, d / 2 + over]), rise / courses
    run = (half.min() - .12) / courses
    for k in range(courses):
        step = [(0, -.06 * (k == 0)), (0, high - .03), (-.012, high - .009), (-.035, high), (-run, high + .02)]
        sweep(m, "stucco", step, [(*(p * (half - run * k)), z + high * k) for p in c], closed=True, ring_closed=False, cut=1.9, tint=tint, vary=.05)
    last, inner = half - run * courses, np.array([w / 2 - .02, d / 2 - .02])
    floor(m, "stucco", c * last, z + rise + .02, tint=tint)
    planes = []
    for j, (a, b) in enumerate(zip(c, np.roll(c, -1, 0))):
        m.quads("smooth", [[(*(a * inner), z - .06), (*(b * inner), z - .06), (*(b * half), z - .06), (*(a * half), z - .06)]], tint=tint)
        planes.append([(*(a * half), z), (*(b * half), z), (*(b * last), z + rise), (*(a * last), z + rise)])
        for k in range(min(courses, 5 if j in (1, 2) else 3) if age else 0):          # longest on the sides away from the sun
            _damp(m, a * (half - run * k), b * (half - run * k), z + high * k, high - .035, k, age)
    return planes


def _damp(m, a, b, z, high, k, age):
    """Where each shower dries last: grey runs down the k-th step between a and b, and a little green on the lowest."""
    with m.along(a, b):
        wide, deep = float(np.linalg.norm(b - a)), high + .05 * (k == 0)
        if wide > 1.8:
            band(m, "streaks", m.rnd(.1, .8), wide - m.rnd(.1, .8), z + high, deep, min(1., age * (1.3 - .17 * k)))
            for _ in range(3 if k == 0 else 1):
                stain(m, m.pick(("drip", "moss", "blot")), m.rnd(.6, wide - .6), z + high, m.rnd(.3, .8), deep, age * m.rnd(.6, 1.2), -.002)


def saddle(m, w, y0, y1, z, rise, style, over=.4, back=.3, whole=False):
    """Two slopes whose ridge runs back from the street, from a gable wall at y1 to the back wall at y0, over which they reach by back. whole: their front edge
    is seen too, all the way up. Gives their corners, the slope at +x first. 5 by 8 m: 2,000 triangles in seam, 2,200 in paletile, 6,800 in corrugated."""
    k, e, far = rise / (w / 2), w / 2 + over, y0 - back
    low, top = z + style.thick - over * k, z + style.thick + rise
    planes = [[(e, far, low), (e, y1, low), (0, y1, top), (0, far, top)], [(-e, y1, low), (-e, far, low), (0, far, top), (0, y1, top)]]
    for p, s in zip(planes, (1, -1)):
        slope(m, style, p, over, (.75 * whole, back + .1) if s > 0 else (back + .1, .75 * whole))
    with m.at(turn=90):          # the boards up its edges, in the frame that roofs.gable draws its own in: whole ones behind, the ends of the eaves in front
        for s in (1, -1):
            roofs.barge(m, (far, s * e, low), (far, 0, top), style, -1)
            roofs.barge(m, (y1, s * e, low), (y1, 0, top) if whole else (y1, s * (w / 2 - .1), low + k * (over + .1)), style, 1)
    if style.finish == "paletile":
        ridgetiles(m, (0, far - .004, top), (0, y1, top), style.tint, stop="both" if whole else True)          # its mortar a little in front of the strips on the boards
        for s in (1, -1):
            verge(m, (s * (e - .02), far + .05, low + .02 * k), (s * .06, far + .05, top - .06 * k), style.tint)
    else:
        roofs.cap(m, style.finish, (0, far, top), (0, y1, top), roofs.normal(planes[1]), roofs.normal(planes[0]), style.cap or style.tint, under=style.below)
    return planes


# gables ----------------------------------------------------------------------------------------------------------------

def _sink(p, dx, dz, n=7):
    """A hollow curve from p that sets off level and arrives upright."""
    t = np.linspace(0, math.pi / 2, n)[1:]
    return [(p[0] + dx * math.sin(a), p[1] + dz * (1 - math.cos(a))) for a in t]


def _swell(p, dx, dz, n=7):
    """A full curve from p that sets off upright and arrives level."""
    t = np.linspace(0, math.pi / 2, n)[1:]
    return [(p[0] + dx * (1 - math.cos(a)), p[1] + dz * math.sin(a)) for a in t]


def scrolled(half, z, top):
    """A merchant's gable: a shoulder, a hollow, a swelling and a round head, as the Dutch brought them to these islands."""
    h = top - z
    line = [(-half, z), (-half, z + .17 * h), (-half + .42, z + .17 * h)]
    line += _sink(line[-1], half * .29, .36 * h)
    line += [(line[-1][0] + .15, line[-1][1])]
    line += _swell(line[-1], half * .24, .25 * h)
    line += [(line[-1][0], line[-1][1] + .1)]
    line += _swell(line[-1], -line[-1][0], top - line[-1][1], 8)
    return np.array(line + [(-x, v) for x, v in line[-2::-1]])


def steps(half, z, top, count=4, foot=.35, last=.17):
    """A gable that climbs in steps. last is half the top one's width, as a share of half."""
    xs, zs, line = np.linspace(half, half * last, count + 1), np.linspace(z + foot, top, count + 1), [(-half, z)]
    for k in range(count + 1):
        line += [(-xs[k], zs[k])] + ([(-xs[k + 1], zs[k])] if k < count else [])
    return np.array(line + [(-x, v) for x, v in line[::-1]])


def gablewall(m, edge, z, tint="cream", trim="white", thick=.3, stuff="stucco", wide=.14, out=.05, age=.4, things=(), through=False):
    """A wall standing on z under an edge: both its faces, and the coping all along it. things are (x, z, unit), openings in its face as in any wall. through
    leaves them open behind as well, for bells and for gables that stand free: the units line them, as deep as the wall is thick. 350 triangles
    under steps, 1,100 under scrolled, and up to 230 more for each opening."""
    holes = [u.hole(x, v) for x, v, u in things]
    xs = _stops(edge, holes)
    for a, b in zip(xs, xs[1:]):
        _strip(m, edge, a, b, z, holes, thick, stuff, tint, through)
    for x, v, u in things:
        with m.at(x, 0, v):
            u.draw(m)
    half = thick / 2 + out
    ring = [(-wide * .6, -half), (wide * .2, -half), (wide * .4, .04 - half), (wide * .4, half - .04), (wide * .2, half), (-wide * .6, half)]
    sweep(m, "stone", ring, [(x, thick / 2, v) for x, v in edge[::-1]], up=(0, -1, 0), limit=50, tint=trim, vary=.02)
    if age:
        washed(m, edge, age, holes, foot=z)


def washed(m, edge, age=.4, holes=(), high=1.15, foot=-9e9):
    """What the rain has washed down a gable from its coping, along every bend of it, as far as the next hole and no lower than foot. 2 triangles a bend."""
    (v0, v1), slide = STREAKS, m.rnd()
    for (x0, a), (x1, b) in zip(edge, edge[1:]):
        drop = x1 - x0 > .02 and min([high, a - foot, b - foot, *(_room((x0, x1), (a, b), h) for h in holes if h[0] < x1 and h[2] > x0)])
        if drop > .15:
            u, v = [slide + x / high / 4 for x in (x0, x1)], v1 - .004 - (v1 - v0 - .01) * drop / high
            m.quads("atlas_grime", [[(x0, -CLEAR, a - drop), (x1, -CLEAR, b - drop), (x1, -CLEAR, b), (x0, -CLEAR, a)]],
                    [(u[0], v), (u[1], v), (u[1], v1 - .004), (u[0], v1 - .004)], fade=.25 + .5 * age)


def _room(xs, zs, hole):
    """How much wall there is between a sloping edge and the top of an opening below it."""
    return min(np.interp(np.clip((hole[0], hole[2]), *xs), xs, zs)) - hole[3] - .03


def _stops(edge, holes):
    """Where a gable wall is cut upright: at the bends of its edge, beside its holes, and where their trim ends."""
    sides = [*edge[:, 0], *(v for h in holes for v in h[:4:2])]
    trim = [v for h in holes for v in (h[0] - TRIM, h[2] + TRIM) if np.abs(np.subtract(sides, v)).min() > .04]
    return lines(edge[0, 0], edge[-1, 0], .7, [*sides, *trim])


def _strip(m, edge, a, b, z, holes, thick, stuff, tint, through=False):
    """A gable wall from a to b, where nothing but its height changes: in front round the holes if there are any, and behind."""
    tops = np.array([_height(edge, a, 1), _height(edge, b, -1)])
    steps = lambda *shares: [[z + (tops - z) * t for t in shares]]
    round_ = _round(holes, (a + b) / 2, z, tops) if holes else steps(0, .35, .8, 1)
    _face(m, stuff, tint, (a, b), 0, round_)
    _face(m, stuff, tint, (a, b), thick, round_ if through else steps(0, .5, 1))


def _round(holes, x, z, tops):
    """The pieces of wall at x, above and below the holes there, as levels from low to high. All are cut where the trim ends over and under a hole: a corner
    behind the trim is dark, and that would spread as far as the next one, in a black band from a window's side up to the coping."""
    here = np.sort([v for h in holes if h[0] < x < h[2] for v in h[1:4:2]])
    ends, cuts = [np.broadcast_to(v, 2) for v in (z, *here, tops)], np.sort([v for h in holes for v in (h[1] - TRIM, h[3] + TRIM)])
    return [_levels(low, high, cuts) for low, high in zip(ends[::2], ends[1::2]) if max(high - low) > 1e-3]


def _levels(low, high, cuts):
    """From low to high with the cuts that fall in between, or two of its own, for the dark of the ground and of the coping to stay where they are."""
    inner = [np.full(2, v) for v in cuts if max(low) + .05 < v < min(high) - .05]
    return [low, *(inner or [low + (high - low) * t for t in (.35, .8) if min(high - low) > .5]), high]


def _face(m, stuff, tint, xs, y, pieces):
    """One side of such a strip, in pieces that are lists of levels from low to high; y is 0 for the one in front."""
    for levels in pieces:
        net = np.array([np.stack(np.broadcast_arrays(xs, y, v), -1) for v in levels])
        net = net[:, ::-1] if y else net
        m.grid(stuff, net, None, net[..., (0, 2)], tint=tint)


def vase(m, x, y, z, h=.7, tint="white", stuff="stone", seg=10):
    """An urn on a block, for the end of a parapet or a gable. 250 triangles. The block is closed below: it may stand out over a thin wall."""
    w = h * .34
    box(m, stuff, (x - w, y - w, z), (x + w, y + w, z + h * .16), bevel=.01, tint=tint)
    line = [(.2, .16), (.1, .24), (.09, .3), (.3, .42), (.4, .6), (.4, .68), (.28, .74), (.3, .78), (.3, .82), (.1, .9), (.07, .97), (0, 1.)]
    lathe(m, stuff, [(r * h, v * h) for r, v in line], x, y, z, seg, limit=50, tint=tint)


def ball(m, x, y, z, r=.16, tint="white", stuff="stone", seg=10):
    """A stone ball on a neck. 160 triangles. Its foot is closed below: it may stand out over a thin post."""
    lathe(m, stuff, [(0, 0), (r * .9, 0), (r * .9, r * .25), (r * .45, r * .45)] + [(r * math.cos(a), r * (1.35 + math.sin(a))) for a in np.linspace(-1.1, math.pi / 2, 6)], x, y, z, seg, limit=50, tint=tint)


def _height(edge, x, side):
    """How high an edge is at x, just left (-1) or just right (1) of it."""
    for (x0, z0), (x1, z1) in zip(edge, edge[1:]):
        if x0 <= x + side * 1e-4 <= x1 and x1 - x0 > 1e-6:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return edge[0 if x < 0 else -1, 1]


# weather vanes ------------------------------------------------------------------------------------------------------

VANES = Names("weather vanes", dict(
    fish=[(-.5, .02), (-.42, .1), (-.3, .17), (-.1, .2), (.05, .33), (.1, .19), (.3, .12), (.42, .05), (.62, .2), (.56, .03), (.62, -.16), (.42, -.01), (.2, -.07), (.05, -.16), (0, -.08), (-.3, -.06), (-.44, -.02), (-.78, -.02)],
    arrow=[(-.62, 0), (-.42, .12), (-.42, .025), (.4, .025), (.5, .12), (.64, .12), (.54, 0), (.64, -.12), (.5, -.12), (.4, -.025), (-.42, -.025), (-.42, -.12)],
    ship=[(-.6, .0), (-.5, .02), (-.02, .52), (-.02, .06), (.04, .06), (.04, .56), (.42, .06), (.5, .06), (.42, -.1), (-.4, -.1)],
    rooster=[(-.5, .4), (-.42, .45), (-.43, .5), (-.4, .56), (-.375, .52), (-.34, .6), (-.315, .54), (-.27, .58), (-.25, .48), (-.2, .34), (-.12, .21), (.02, .16), (.11, .2), (.15, .34), (.22, .48), (.34, .57), (.47, .55), (.57, .44), (.45, .47), (.38, .43),
             (.52, .4), (.61, .28), (.49, .32), (.4, .28), (.52, .23), (.57, .11), (.46, .17), (.36, .1), (.25, -.02), (.1, -.1), (.08, -.2), (.16, -.24), (-.03, -.24), (.02, -.2), (.03, -.12), (-.14, -.09), (-.28, .02), (-.36, .15), (-.36, .27), (-.41, .24), (-.43, .33)]))


def vane(m, kind="fish", h=.95, size=.5, tint="black"):
    """A weather vane. kind: fish, arrow, ship, rooster. The crossed arms carry the four points. 700 triangles."""
    lathe(m, "iron", [(.06, -.04), (.06, .01), (.016, .05), (.011, h), (0, h + .02)], seg=7, limit=50, tint=tint)
    for k, name in enumerate("NESW"):
        with m.at(0, 0, h * .45, turn=-90 * k):
            rod(m, "iron", (0, 0, 0), (0, -.24, 0), .007, 5, tint=tint)
            with m.at(0, -.28, -.045):
                letters.raised(m, "iron", letters.lay(name, "slab", .09, fine=.06), .012, .006, tint, back=True)
    lathe(m, "brass", [(.01, -.035), (.035, 0), (.01, .035)], 0, 0, h * .7, 9, limit=100, tint="gold")
    with m.at(0, 0, h + .1 * size, turn=m.rnd(0, 360)):
        plate(m, "iron", np.array(VANES[kind])[::-1] * size, .012, y=-.006, tint=tint)        # they run clockwise, which would turn the edges inwards

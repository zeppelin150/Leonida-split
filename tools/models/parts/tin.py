"""Roofs of stamped tin shingles, as nearly every old house on Cayo Hueso has one, and what goes with them: crests, sawn boards, a hip roof with a flat top.
The shingles are a finish like the others, and every roof in roofs.py and roofs_more.py takes it: roofs.Style("tin", "#a9aba6", cap="white", age=.6), for a
spire finish="tin". With plain=True a slope costs a third. Hips and ridges get a cap with a round rib, in cap's paint or the roof's own."""
import math

import numpy as np

from shop import stuffs
from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import fill, span
from shop.solids import floor

from . import roofs
from .names import Names

stuffs.add("tinshingle", "plates", 1., gain=1.1, dirt=.35)          # pressed sheets with their joints, their dents and a little rust
# The sheets in that picture, as left, bottom, right, top. Those of its middle course are all but equally wide, so that one face can carry several of them.
SHEETS = np.array([(.032, 0, .594, .333), (.594, 0, 1.032, .333), (.487, .333, .973, .667), (.973, .333, 1.487, .667), (.305, .667, .625, 1), (.625, .667, 1.305, 1)])
GREY, OCHRE, BROWN = "#a9aba6", "#b27a48", "#70462f"


# shingles -----------------------------------------------------------------------------------------------------

def shingles(m, flat, tint=None, age=.5, step=.28, wide=.36, high=.012, plain=False):
    """Stamped tin in courses, each lapping the one below and half a sheet along from it, every sheet of its own grey, with rust that starts at the laps and
    along the eave. age: how much of it. 27 triangles a square metre; plain 9: several sheets to a face, for houses that stand by the hundred."""
    (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
    faces, parts, lips = [], [], []
    for k, low in enumerate(np.arange(y0, y1 - .02, step)):
        top = min(low + step, y1)
        foot, head = (span(flat, y) or (x0, x0) for y in (low + 1e-4, top - 1e-4))
        at, part = _joints(m, x0 - wide * (.5 * (k % 2) + .01), x1, wide, plain)
        p, r = np.clip(at, *foot), np.clip(at, *head)
        for i in np.flatnonzero(np.diff(p) + np.diff(r) > .012):
            u0, v0, u1, v1 = part[i]
            x, v = np.array([p[i], p[i + 1], r[i + 1], r[i]]), v0 + (v1 - v0) * (top - low) / step
            faces.append([(x[0], low, high), (x[1], low, high), (x[2], top, .001), (x[3], top, .001)])
            parts.append(np.stack([u0 + (x - at[i]) / (at[i + 1] - at[i]) * (u1 - u0), (v0, v0, v, v)], -1))
        cuts = np.linspace(*foot, 2 if plain else max(1, round((foot[1] - foot[0]) / wide / 3)) + 1)
        lips += [[(a, low, 0), (b, low, 0), (b, low, high), (a, low, high)] for a, b in zip(cuts, cuts[1:])]
    faces, lips = np.array(faces), np.array(lips)
    way = np.repeat(unit(np.array([0, high / step, 1.]) + m.dice.normal(0, .02, (len(faces), 3)) * (1, 1, 0))[:, None], 4, 1)          # no two lie quite flat: they glint by turns
    tone, much = _aged(m, flat, faces, tint, age)
    m.quads("tinshingle", faces, parts, way, tint=tone.reshape(-1, 3))
    m.quads("tinshingle", lips, lips[..., ::2] * .3 + .05, tint=_aged(m, flat, lips, tint, age)[0].reshape(-1, 3) * .55)
    if not plain:
        _eaten(m, faces, way, much)


def _joints(m, x, end, wide, plain):
    """Where the faces of one course begin, and which piece of the picture each of them wears: one sheet, or for the light form up to four in a row, of which
    each course begins elsewhere and every other runs backwards, or one would see the picture's rust return."""
    if not plain:
        many = np.arange(math.ceil((end - x) / wide) + 1)
        return x + many * wide, SHEETS[m.dice.integers(0, len(SHEETS), len(many))]
    many = np.cumsum(np.r_[0, m.dice.integers(1, 5, int((end - x) / wide) + 2)])
    many = many[:int(np.searchsorted(x + many * wide, end)) + 1]
    way, line = m.pick((1, -1)), lambda k: .487 + k // 2 + .486 * (k % 2)
    u = way * np.array([line(k) for k in way * many + int(m.rnd(0, 9))])
    return x + many * wide, [(a, .333, b, .667) for a, b in zip(u, u[1:])]


def _aged(m, flat, q, tint, age):
    """A light value for every corner of every sheet, and how far rust has got there. The whole roof is one paint, faded and dulled in broad patches, and each
    sheet is a little off the next; rust starts where the water stands."""
    x, y, a = q[..., 0], q[..., 1], m.dice.uniform(0, 6.3, 3)
    broad = .5 + .27 * np.sin(x * 1.1 + a[0]) * np.sin(y * 1.3 + a[1]) + .23 * np.sin(x * .5 - y * .8 + a[2])
    own, late = m.dice.normal(0, 1, (len(q), 1)), m.dice.random((len(q), 1))
    faded = 1 + (.03 + .05 * age) * own + (.1 + .16 * age) * (broad.mean(1, keepdims=True) - .5)
    tone = light(tint or GREY) * (faded * (1, 1, .9, .9))[..., None]
    wet = .5 * np.exp(-(y - flat[:, 1].min()) / .5)
    much = np.clip((broad + wet + .5 * late - 1.9 + 1.1 * age) * 1.9, 0, 1) * (1, 1, .3, .3) * min(1, age * 1.6)
    rust = light(OCHRE) + (light(BROWN) - light(OCHRE)) * m.dice.random((len(q), 1, 1))
    return tone + (rust - tone) * much[..., None], much


def _eaten(m, faces, way, much):
    """Rust in flakes on the sheets that have most of it, growing up from the lap."""
    bad = much[:, :2].max(1) > .4
    if bad.any():
        a, slide = m.rnd(.4, 1.1), m.dice.uniform(0, 5, (int(bad.sum()), 1, 2))
        uv = faces[bad][..., :2] @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) + slide
        m.quads("rustspots", faces[bad] + way[bad] * .003, uv, way[bad], fade=(.2 + much[bad] * .75).ravel())


# along the top ------------------------------------------------------------------------------------------------

CRESTS = Names("crests", dict(crown=(.34, [(.07, 0), (.055, .48), (.11, .6), (.11, .88), (.06, 1)], [(.06, 0), (.1, .85), (.05, 1)]),          # how far apart, and one half of the
              shell=(.3, [(.035, 0), (.03, .26), (.13, .58), (.125, .8), (.07, .96), (0, 1)], [(.03, 0), (.13, .7), (0, 1)]),          # outline, finer and plain
              spear=(.24, [(.06, 0), (.02, .2), (.06, .42), (.045, .62), (0, 1)], [(.05, 0), (.05, .5), (0, 1)])))


def cresting(m, a, b, kind="crown", tint="white", high=.18, lift=.05, plain=False):
    """Little pressed ornaments in a row along a ridge from a to b: crown, shell or spear, standing on its cap. 32 to 36 triangles each, plain 6 to 8."""
    gap, *halves = CRESTS[kind]
    right = np.array(halves[plain]) * (1, high)
    left = (right * (-1, 1))[::-1]
    p, t = fill(np.concatenate([right, left[1:] if right[-1, 0] == 0 else left]))
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, thick = float(np.linalg.norm(b - a)), 0 if plain else .03          # a plain one is one sheet seen from both sides
    with m.along(a, b, a[2] + lift):
        for x in np.linspace(.14, long - .14, max(2, round((long - .28) / gap) + 1)):
            front, back = (np.stack([p[:, 0] + x, np.full(len(p), y), p[:, 1]], -1) for y in (-thick / 2, thick / 2))
            m.put("seam", front, t, tint=tint), m.put("seam", back, t[:, ::-1], tint=tint)
            if not plain:
                m.quads("seam", np.stack([np.roll(front, -1, 0), front, back, np.roll(back, -1, 0)], 1)[np.arange(len(p)) != len(p) - 1], tint=tint)


def ridges(planes):
    """The level top edges of a roof's slopes, as roofs.hip or hipped gives them back, each once."""
    top, out = max(z for p in planes for *_, z in p), []
    for p in planes:
        a, b = np.array(p[-2], float), np.array(p[-1], float)
        if len(p) == 4 and min(a[2], b[2]) > top - .02 and np.linalg.norm(b - a) > .4 and not any(np.abs(a + b - c - d).sum() < .02 for c, d in out):
            out.append((a, b))
    return out


def crests(m, planes, kind="crown", tint="white", high=.18, plain=False):
    """Cresting along every ridge of a roof, from its slopes. 100 triangles a metre."""
    for a, b in ridges(planes):
        cresting(m, a, b, kind, tint, high, plain=plain)


# a hip roof with a bend and a flat top ------------------------------------------------------------------------

def hipped(m, w, d, z, rise, style=None, over=.5, deck=None, bend=0., flat=.5, crest=None):
    """Four slopes over a building w by d whose walls end at z, up to a flat top, deck (wide, deep), where a widow's walk can stand, or else to a ridge as in
    roofs.hip. bend: so far in from the walls the slopes lie flatter, rising flat times as steeply as above, as old roofs do that sweep out to their eaves.
    Gives back the corners of its slopes, the four upper ones first. 9 by 8 m in tin: 4,000 triangles, plain 2,200,
    with a flat top, a swept foot and crests 5,400."""
    style = style or roofs.Style("tin", GREY, cap="#c9cac4", open_=False)
    top = deck or (max(w - d, 0), max(d - w, 0))
    rings, slant = _rings(w, d, z + style.thick, rise, top, over, bend, flat)
    tiers = [_tier(m, style, np.array(a), np.array(b), .2 * (k < len(rings) - 2)) for k, (a, b) in enumerate(zip(rings, rings[1:]))]
    _foot(m, style, rings[0], slant, over, (w - top[0]) / (d - top[1]))
    (_flat if min(top) > .05 else _ridge)(m, style, rings[-1], [roofs.normal(p) for p in tiers[-1]], style.cap or style.tint)
    if crest:
        crests(m, tiers[-1], crest, style.cap or style.tint, plain=style.plain)
    return tiers[-1] + tiers[0] * (len(tiers) - 1)


def _rings(w, d, z, rise, top, over, bend, flat):
    """The corners of a hip roof at its eaves, at its bend and at its top, whose edges are top long, and how steeply it rises at the eaves in front."""
    in_ = np.array([w - top[0], d - top[1]]) / 2
    steep = rise / (bend * flat + in_[1] - bend)
    slant = steep * (flat if bend else 1)
    ring = lambda far, high: [(sx * (w / 2 - far * in_[0] / in_[1]), sy * (d / 2 - far), high) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    return [ring(-over, z - over * slant)] + ([ring(bend, z + bend * slant)] if bend else []) + [ring(in_[1], z + rise)], slant


def _tier(m, style, low, high, on):
    """Four slopes between two rings of corners, and the caps up their edges, which run on metres past their heads, under the feet of those above."""
    planes = [[low[j], low[(j + 1) % 4], high[(j + 1) % 4], high[j]][:3 if math.dist(high[j], high[(j + 1) % 4]) < .01 else 4] for j in range(4)]
    for j, p in enumerate(planes):
        style.lay(m, p)
        up = (0, 0, .003 * (j % 2))          # where they meet at the top none lies quite in the plane of the next
        roofs.cap(m, style.finish, low[j] + up, high[j] + up + unit(high[j] - low[j]) * on, roofs.normal(planes[j - 1]), roofs.normal(p), style.cap or style.tint, level=True)
    return planes


def _foot(m, style, eave, slant, over, wider):
    """The board round the eaves in one run, and the rafters' ends. wider: how much further the hips go in along the front than along the sides."""
    roofs.eaves(m, eave, tint=style.trim, **style.edge)
    for j in range(4 * style.open):
        k = wider if j % 2 else 1 / wider
        roofs.tails(m, eave[j], eave[(j + 1) % 4], slant * (1 if j % 2 == 0 else 1 / wider), over, .9 if style.plain else .6, tint=style.under, hips=k, plain=style.plain)


def _ridge(m, style, head, n, paint):
    """The cap along a hip roof's ridge, if it has one: its two ends lie twice among the corners of its top."""
    for j in range(2):
        if math.dist(head[j], head[j + 1]) > .01:
            roofs.cap(m, style.finish, head[j + 1], head[j], n[j], n[j + 2], paint)


def _flat(m, style, head, n, paint):
    """The metal on a flat top, boards below it, and the caps round it."""
    roofs.cover(m, "seam", [(x, y, z + .004) for x, y, z in head], style.tint, age=style.age, plain=True)
    floor(m, "paint", [p[:2] for p in head], head[0][2] - .03, cut=4., flip=True, tint=style.under)
    for j in range(4):          # each a little higher than the next, for they meet at the corners
        a, b = (np.add(head[k % 4], (0, 0, .004 + .003 * (j % 2))) for k in (j, j + 1))
        roofs.cap(m, style.finish, a, b, n[j], np.array([0, 0, 1.]), paint)


# sawn boards --------------------------------------------------------------------------------------------------

SAWN = Names("sawn boards", dict(scallop=(.2, [(.5 - .5 * math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi, 5)]), teeth=(.17, [(0, 0), (0, 1), (.55, 1), (.55, 0), (1, 0)]),
            drops=(.16, [(0, 0), (.3, .12), (.5, 1), (.7, .12), (1, 0)])))          # the length of a repeat, and its foot: along it, and down


def verge(m, a, b, kind="scallop", tint="white", deep=.24, cut=.35, thick=.028, plain=False):
    """A sawn board hanging from the line a to b, which runs left to right seen from outside: up one edge of a gable and down the other, or level under an eave
    or a porch beam. kind: scallop, teeth or drops; cut is the share of its depth that the saw has taken. 110 triangles a metre, seen from all sides;
    plain 45, as thin as paper."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, (repeat, foot), thick = float(np.linalg.norm(b - a)), SAWN[kind], 0. if plain else thick
    way, count = (b - a) / long, max(1, round(long / repeat / (1 + .5 * plain)))
    down = unit(way * way[2] - (0, 0, 1.))
    at = np.concatenate([[(k + x, y) for x, y in foot[k > 0:]] for k in range(count)]) * (long / count, deep * cut)
    out = unit(np.cross(way, -down)) * thick / 2
    head, tip = a + way * at[:, :1], a + way * at[:, :1] + down * (deep * (1 - cut) + at[:, 1:])
    face = lambda p, q: np.stack([p[:-1], p[1:], q[1:], q[:-1]], 1)
    wide = np.diff(at[:, 0]) > 1e-4
    lids = [[head[0] + out, head[-1] + out, head[-1] - out, head[0] - out], [tip[0] - out, tip[0] + out, head[0] + out, head[0] - out],
            [tip[-1] + out, tip[-1] - out, head[-1] - out, head[-1] + out]]          # its upper edge and its ends
    for q in (face(tip + out, head + out)[wide], face(head - out, tip - out)[wide], face(tip - out, tip + out), lids)[:4 - 2 * plain]:
        m.quads("gloss", q, tint=tint)

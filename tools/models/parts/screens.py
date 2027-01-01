"""Things you can see through: breeze blocks, clay grilles, pierced and turned wooden screens, and wrought iron.

All are drawn in a wall's own frame: x along, z up, outside is -y. Screens start at x, z and are w wide and h high, and the holes are real.
Plain crossed laths are in porch.py (lattice).
"""
import numpy as np

from shop.colour import mix, tint as light
from shop.mesh import Model, unit
from shop.outline import creased, fill, oblong, rounded
from shop.solids import beam, box, lathe, sweep, tube

from .mouldings import blocks, walk
from .porch import lattice  # noqa: F401, so that every kind of screen can be had from here

# The holes of a block, in hundredths of its side: how many times each is repeated round the middle, then its corners (x, z), counter-clockwise,
# each with how far the side that follows swells outwards as a share of its length.
HOLES = dict(
    petals=[(4, [(95, 5, .17), (55, 45, .17)]), (4, [(94, 32, 0), (94, 68, -.06), (73, 50, -.06)])],
    circles=[(4, [(94, 6, 0), (94, 32, -.1), (68, 6, 0)]), (1, [(50, 12, .21), (88, 50, .21), (50, 88, .21), (12, 50, .21)])],
    star=[(4, [(94, 6, 0), (94, 45, .17), (55, 6, 0)]), (1, [(50, 23, -.09), (77, 50, -.09), (50, 77, -.09), (23, 50, -.09)])],
    squares=[(4, [(94, 87, 0), (79, 72, 0), (79, 28, 0), (94, 13, 0)]), (1, [(31, 31, 0), (69, 31, 0), (69, 69, 0), (31, 69, 0)])],
    diamonds=[(4, [(94, 37, 0), (63, 6, 0), (94, 6, 0)]), (4, [(55, 12, 0), (88, 45, 0), (77, 45, 0), (55, 23, 0)]), (1, [(50, 32, 0), (68, 50, 0), (50, 68, 0), (32, 50, 0)])],
    leaves=[(2, [(94, 6, 0), (94, 54, -.08), (46, 6, 0)]), (2, [(94, 87, 0), (13, 6, .17)])],
    stepped=[(4, [(67, 6, 0), (94, 6, 0), (94, 33, 0), (80, 33, 0), (80, 20, 0), (67, 20, 0)]),
             (1, [(x, z, 0) for x, z in ((43, 18), (57, 18), (57, 30), (70, 30), (70, 43), (82, 43), (82, 57), (70, 57), (70, 70), (57, 70), (57, 82), (43, 82), (43, 70), (30, 70), (30, 57), (18, 57), (18, 43), (30, 43), (30, 30), (43, 30))])],
    bows=[(2, [(83, 94, .16), (83, 6, 0), (94, 6, 0), (94, 94, 0)]), (1, [(29, 6, 0), (71, 6, -.14), (71, 94, 0), (29, 94, -.14)])],
    sunrise=[(1, [(6, 6, 0), (28, 6, .15), (6, 28, 0)]), (1, [(39, 6, 0), (62, 6, .08), (47, 40, 0), (31, 24, -.06)]), (1, [(24, 31, 0), (40, 47, .08), (6, 62, 0), (6, 39, -.06)]),
             (1, [(72, 6, 0), (94, 6, .09), (71, 63, 0), (54, 47, -.08)]), (1, [(47, 54, 0), (63, 71, .09), (6, 94, 0), (6, 72, -.08)]), (1, [(94, 46, 0), (94, 94, 0), (46, 94, -.08)])],
    # the cheap ones, for whole walls of them
    diamond=[(1, [(50, 6, 0), (94, 50, 0), (50, 94, 0), (6, 50, 0)])],
    square=[(1, [(20, 20, 0), (80, 20, 0), (80, 80, 0), (20, 80, 0)])],
    wide=[(1, [(10, 27, 0), (90, 27, 0), (90, 73, 0), (10, 73, 0)])],
    slots=[(2, [(12, 14, 0), (88, 14, 0), (88, 43, 0), (12, 43, 0)])],
    round=[(1, [(50, 11, .2), (89, 50, .2), (50, 89, .2), (11, 50, .2)])],
)
TURNS = ("leaves", "sunrise")        # these are laid left and right handed by turns, and join into bigger figures


def _holes(pattern, steps):
    """The holes of a block one unit wide, about its middle."""
    out = []
    for times, corners in HOLES[pattern]:
        ring = []
        for (x, z, swell), (p, q, _) in zip(corners, corners[1:] + corners[:1]):
            a, b = np.array([x, z]) / 100 - .5, np.array([p, q]) / 100 - .5
            t = np.linspace(0, 1, steps + 1 if swell else 2)[:-1, None]
            ring += list(a + (b - a) * t + np.array([b[1] - a[1], a[0] - b[0]]) * 4 * swell * t * (1 - t))
        for k in range(times):
            c, s = np.cos(2 * np.pi * k / times), np.sin(2 * np.pi * k / times)
            out.append(np.array(ring) @ np.array([[c, s], [-s, c]]))
    return out


def pierced(m, holes, w, h, deep, chamfer=.006, back=True, stuff="concrete", tint="butter", outline=None):
    """One pierced slab about 0, 0 with its face at y = 0: a chamfered rim, the inside of every hole, and the back if anyone can see it. outline: another shape than
    w by h, without a rim."""
    at = lambda p, y: np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], -1)
    pts, t = fill(oblong(w - 2 * chamfer, h - 2 * chamfer) if outline is None else outline, holes)
    for y, way in ((0., -1), (deep, 1))[:2 if back else 1]:
        m.put(stuff, at(pts, y), t[:, ::-way], np.repeat([[0., way, 0]], len(pts), 0), pts * (-way, 1), tint=tint)
        if chamfer:          # the rims of neighbours run a little into each other, so no light comes through the joints
            a, b = at(oblong(w + .006, h + .006), y - way * (chamfer + .003)), at(oblong(w - 2 * chamfer, h - 2 * chamfer), y)
            m.quads(stuff, np.array([[a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]] for k in range(4)])[:, ::-way], tint=tint)
    for hole in holes:
        p, n, v, gaps = creased(hole[::-1], limit=40)
        net = np.stack([at(p, deep), at(p, 0.)])
        dust = light(tint) * (1 - .34 * np.clip(n[:, 1:], 0, 1) * (1.15, 1.2, 1.3) / 1.2)        # dirt lies on whatever looks up
        m.grid(stuff, net, np.repeat(np.stack([n[:, 0], 0 * n[:, 0], n[:, 1]], -1)[None], 2, 0), np.stack(np.broadcast_arrays(v[None], [[deep], [0.]]), -1), drop=gaps, tint=np.tile(dust, (2, 1)))


def breeze(m, w=2.4, h=2.1, x=0., z=0., pattern="petals", size=.3, deep=.1, y=0., tint="butter", stuff="concrete", back=True, plain=False, vary=.05, joint=.006, worn=.22):
    """A wall of pierced blocks, its face at y, fitted to whole blocks about size wide. joint=0 makes one board of them.

    pattern: petals, circles, star, squares, diamonds, leaves, stepped, bows, sunrise. worn: the share of blocks whose paint has gone grey.
    Triangles a block: squares 120, star 170, petals 260; plain (fewer corners) 90 to 220. back=False saves a third where nobody gets behind it.
    Cheap ones for whole walls, with one hole or two in a block: diamond, square, wide 40, without a back 24; slots 60 and 38; round 72 and 48, if plain 56 and 36.
    """
    cols, rows = max(1, round(w / size)), max(1, round(h / size))
    a, b = w / cols, h / rows
    i, j = (v.ravel() for v in np.meshgrid(np.arange(cols), np.arange(rows)))
    sunk = m.dice.normal(0, .25, len(i)) * joint * ((i > 0) & (i < cols - 1) & (j < rows - 1))          # no two lie quite even, but for the outermost, which the sides must meet
    at = np.stack([x + (i + .5) * a, y + sunk, z + (j + .5) * b], -1)
    twin, old = ((i + j) % 2 == 1) & (pattern in TURNS), (m.dice.random(len(i)) < worn) & (joint > 0)
    holes = [p * (a, b) for p in _holes(pattern, 2 if plain else 5 if pattern == "circles" else 3)]
    for k in range(4):
        spots = at[twin + 2 * old == k]
        if len(spots):
            m.place(_block(k, holes, a, b, deep, joint, back, stuff, tint), spots, vary=vary)
    e, f = (.003, joint + .003) if joint else (0., 0.)          # where the rims of the blocks end
    blocks(m, stuff, (x - e, y + f, z - e), (x + w + e, y + deep - f, z + h + e), "tlrb", tint, 0)


def _block(k, holes, a, b, deep, joint, back, stuff, tint):
    """One block to stamp out. 1 and 3 are turned over, 2 and 3 have lost some of their paint to the sun."""
    kit = Model("block", 2 + k)
    pierced(kit, [(p * (-1, 1))[::-1] for p in holes] if k & 1 else holes, a, b, deep, joint, back, stuff, mix(tint or "clean", "grey", .22) if k & 2 else tint)
    return kit


def breezewall(m, w=5., h=1.5, pattern="star", size=.38, tint="butter", cap="teal", piers=2.4, foot=.2, pier_tint=None, brick="whitebrick", plain=False, back=True):
    """A garden or porch wall of pierced blocks between brick piers with pointed caps, under a round coping, from x = 0 to w. 5,400 triangles, 4,400 plain, 3,100 with back=False too."""
    from .stone import coping, finial
    count, half = max(1, round(w / piers)), .2
    at = np.linspace(half, w - half, count + 1)
    box(m, "concrete", (.02, -.08, 0), (w - .02, .18, foot), bevel=.012, hide="b", tint=tint)          # its ends stand in the piers
    for a, b in zip(at, at[1:]):
        breeze(m, b - a - 2 * half, h - foot - .12, a + half, foot, pattern, size, tint=tint, plain=plain, back=back)
        coping(m, [(a + half - .01, .05), (b - half + .01, .05)], h - .12, .24, .13, "round", stone=2.4, stuff="concrete", tint=cap)
    for p in at:
        box(m, brick, (p - half, .05 - half, 0), (p + half, .05 + half, h + .12), bevel=.008, hide="b", tint=pier_tint or tint)
        finial(m, p, .05, h + .12, .42, "pyramid", stuff="concrete", tint=pier_tint or tint)


# breast walls -----------------------------------------------------------------------------------------------------

def _egg(w, h, n, p=1., q=1., x=0., z=0.):
    """A hole with n corners: a round one, or with p above 1 drawn to a point above and below, with q above 1 to the left and right."""
    u = np.pi / 2 + np.arange(n) * 2 * np.pi / n
    return np.stack([x + w / 2 * np.sign(np.cos(u)) * np.abs(np.cos(u)).round(9) ** p, z + h / 2 * np.sin(u).round(9) * np.abs(np.sin(u)) ** (q - 1)], -1)


def _clover(d, z, n):
    """A hole like a leaf of clover with four rounds, d across."""
    u = np.arange(2 * n) * np.pi / n
    off = (u + np.pi / 4) % (np.pi / 2) - np.pi / 4
    r = d * .263 * (.9 * np.cos(off) + np.sqrt(1 - .81 * np.sin(off) ** 2))
    return np.stack([r * np.cos(u), z + r * np.sin(u)], -1)


def _rows(w, h):
    """How many round figures stand over one another in a cell: the width of one, and the heights of their middles."""
    n = max(1, round(h / w))
    return min(w, h / n), (np.arange(n) + .5) * h / n - h / 2


# the figures of breast walls: how wide a cell is, its holes about its middle, and the small ones on the joint to the next. n: the corners of a hole
FIGURES = dict(
    star=(.36, lambda w, h, n: [_egg(w * .86, h * .88, n, 2.1, 2.1)], lambda w, h: [_egg(w * .18, h * .34, 6, 1.3, z=s * h * .25) for s in (-1, 1)]),
    leaves=(.27, lambda w, h, n: [_egg(w * .68, h * .88, n, 1.5)], lambda w, h: [_egg(w * .3, w * .45, 4, z=s * (h / 2 - w * .38)) for s in (-1, 1)]),
    clover=(.42, lambda w, h, n: [_clover(_rows(w, h)[0] * .84, z, n * 2 // 3) for z in _rows(w, h)[1]], lambda w, h: [_egg(w * .17, w * .17, 4, z=z) for z in _rows(w, h)[1][1:] - h / len(_rows(w, h)[1]) / 2]),
    rings=(.4, lambda w, h, n: [_egg(_rows(w, h)[0] * .78, _rows(w, h)[0] * .78, n - 2, z=z) for z in _rows(w, h)[1]], lambda w, h: []),
    slots=(.85, lambda w, h, n: [rounded(w * .84, h * .17, h * .08, n // 5, y=z) for z in (-h * .28, 0, h * .28)], lambda w, h: []),
)


def breast(m, path=3., h=.95, z=0., figure="star", cell=None, deep=.07, posts=.16, bay=2.6, stuff="smooth", tint="white", cap=None, closed=False, plain=False):
    """A breast wall of cast cement for a balcony, a gallery or a flat roof, pierced from post to post under a flat coping. 190 to 340 triangles a metre, plain 100 to 190.

    path is its middle line, a length or points; where that bends gently, as round a bow, the wall bends with it at every point: one each .5 m (450 to 650 triangles a
    metre, plain 260 to 470) is enough for a wide bow, one each .3 m (600 to 950, plain 350 to 700) for a narrow one.
    figure: star (with slim leaves between), leaves, clover, rings, or slots, the long round-ended ones of the thirties. posts is how thick they are, 0 for none: for
    one that ends at walls. bay is how far apart they stand at most. cap is the coping's paint, if it has another."""
    w, high, half, look = walk(path, z, closed), h - .06, max(0., posts / 2 - .012), dict(stuff=stuff, tint=tint)
    ends = [0., *w.corners, w.long]
    stops = [v for a, b in zip(ends, ends[1:]) for v in np.linspace(a, b, int(np.ceil((b - a) / bay)) + 1)[:-1]] + [w.long]
    for a, b in zip(stops, stops[1:]):
        _breast_bay(m, w.part(a + half, b - half), high, deep, _cut(figure, b - a - 2 * half, high, cell, plain), look, not posts)
    for s in stops[:len(stops) - closed] if posts else ():
        with m.at(*w.at(s), turn=_stands(w, s, closed)):
            box(m, stuff, (-posts / 2, -posts / 2, 0), (posts / 2, posts / 2, high + .01), bevel=0 if plain else .008, hide="tb", tint=tint)
    _flat_cap(m, w, high, (max(posts, deep) + .05) / 2, closed, bool(posts), plain, stuff, cap or tint)


def _flat_cap(m, w, z, out, closed, on, plain, stuff, tint):
    """The coping on top, out to either side of the path; on: it goes on over the posts at the two ends."""
    line, soft = w.part(0, w.long) + (0, 0, z), .012
    if on and not closed:
        line[[0, -1]] += unit(line[[0, -1]] - line[[1, -2]]) * out
    top = [(out, .06), (-out, .06)] if plain else [(out, .06 - soft), (out - soft, .06), (soft - out, .06), (-out, .06 - soft)]
    sweep(m, stuff, [(-out, 0), (out, 0), *top], line[:-1] if closed else line, closed=closed, limit=30, cut=2.5, tint=tint)


def _stands(w, s, closed):
    """Which way a post stands: with the path, halfway round where that bends a little, and square to what follows at a sharp corner."""
    before, after = w.turn(w.long if closed and not s else s - .01), w.turn(s + .01)
    bend = (after - before + 180) % 360 - 180
    return before + bend / 2 if abs(bend) < 60 else after


def _cut(figure, long, high, cell, plain):
    """The holes along a slab from 0 to long."""
    usual, holes, between = FIGURES[figure]
    count = max(1, round(long / (cell or usual)))
    w = long / count
    cells = [p + ((k + .5) * w, 0) for k in range(count) for p in holes(w, high, 8 if plain else 12)]
    return cells + [p + (k * w, 0) for k in range(1, 1 if plain else count) for p in between(w, high)]


def _breast_bay(m, line, high, deep, cut, look, ends):
    """The pierced slab between two posts, along a line that may bend: cut out flat, then laid along it."""
    run, kit, half = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]), Model("breast", 3), high / 2
    with kit.at(0, -deep / 2, half):
        pierced(kit, cut, 0, 0, deep, 0., outline=[(0, -half), (run[-1], -half), (run[-1], half), (0, half)], **look)
        kit.quads(look["stuff"], [[(0, deep, -half), (run[-1], deep, -half), (run[-1], 0, -half), (0, 0, -half)]], tint=look["tint"])
        if ends:
            blocks(kit, look["stuff"], (0, 0, -half), (run[-1], deep, half), "lr", look["tint"])
    _laid(m, kit, line, run)


def _laid(m, kit, line, run):
    """Puts down what was drawn flat, x along from 0 and y to the left, so that it follows a line; run tells how far along it each of its points is."""
    way, up = np.gradient(line, run, axis=0) * (1, 1, 0), np.array([0, 0, 1.])
    for stuff, pile in kit.piles.items():
        *look, t = pile.whole()
        corners, t = np.hstack(look), np.asarray(t)
        for x in run[1:-1]:
            corners, t = _sawn(corners, t, x)
        p, n, uv, c = np.split(corners, np.cumsum([v.shape[1] for v in look])[:-1], 1)
        at, u = (np.stack([np.interp(p[:, 0], run, v[:, k]) for k in range(3)], -1) for v in (line, way))
        u = unit(u)
        left = np.cross(up, u)
        m.put(stuff, at + left * p[:, 1:2] + up * p[:, 2:], t, u * n[:, :1] + left * n[:, 1:2] + up * n[:, 2:], uv + m.slide(), tint=c[:, :3])


def _sawn(corners, t, x):
    """Every triangle that reaches over the line x cut in two or three along it, so that a flat piece can bend there. corners: x first, and all else that changes over a face."""
    off = corners[t, 0] - x
    over = (off.min(1) < -1e-6) & (off.max(1) > 1e-6)
    if not over.any():
        return corners, t
    side = np.where(np.abs(off) < 1e-6, 0, np.sign(off))[over]
    lone = np.argmax(np.where(side.sum(1) < 0, 1, -1)[:, None] * side, 1)          # the corner that has one side of the line to itself
    a, b, c = (t[over][np.arange(len(lone)), (lone + k) % 3] for k in range(3))
    at = lambda u, v: corners[u] + (corners[v] - corners[u]) * ((x - corners[u, 0]) / (corners[v, 0] - corners[u, 0]))[:, None]
    p, q = (len(corners) + len(a) * k + np.arange(len(a)) for k in (0, 1))
    corners, bits = np.vstack([corners, at(a, b), at(a, c)]), np.vstack([np.column_stack(v) for v in ((a, p, q), (p, b, c), (p, c, q))])
    u, v, w = (corners[bits[:, k], :3] for k in range(3))
    return corners, np.vstack([t[~over], bits[np.linalg.norm(np.cross(v - u, w - u), axis=1) > 1e-9]])


# clay and wood ----------------------------------------------------------------------------------------------------

def _hoop(m, r0, r1, a0, a1, n, deep, stuff, tint):
    """Part of a clay pipe lying on its side, its mouth at y = 0."""
    a = np.radians(np.linspace(a0, a1, n + 1))
    ring = lambda r, y: np.stack([r * np.cos(a), 0 * a + y, r * np.sin(a)], -1)
    low, high = ring(r0, 0), ring(r1, 0)
    m.quads(stuff, [[low[k], high[k], high[k + 1], low[k + 1]] for k in range(n)], tint=tint)
    if a1 - a0 < 360:          # the feet it stands on
        d = (0, deep, 0)
        m.quads(stuff, [[low[0], low[0] + d, high[0] + d, high[0]], [high[-1], high[-1] + d, low[-1] + d, low[-1]]], tint=tint)
    for front, back in ((ring(r0, deep), low), (high, ring(r1, deep))):          # inside and outside, their angles running right to left
        m.grid(stuff, np.stack([front, back])[:, ::-1], tint=tint)


def claywork(m, w=1.2, h=1.5, x=0., z=0., y=0., pattern="scales", size=.17, deep=.13, tint=None, plain=False, stuff="terracotta"):
    """A grille of clay: scales (roof tiles stacked on edge) or pipes (drain pipes laid in a honeycomb). 40 triangles a tile, 28 plain. Set it in a hole in a wall."""
    cols, scales = max(1, round(w / size)), pattern == "scales"
    r, sides = w / cols / 2, 4 if plain else 6          # sides to each half round
    lift = r if scales else r * 3 ** .5
    rows = int((h if scales else h - 2 * r) / lift) + (not scales)
    lift = h / rows if scales else (h - 2 * r) / max(1, rows - 1)
    up = z + np.arange(rows) * lift + (0 if scales else r)
    for (a, b), spots in zip(((0, 180), (0, 90), (90, 180)) if scales else ((0, 360), (-90, 90), (90, 270)), _honeycomb(x, w, r, cols, up)):
        kit = Model("tile", 7)
        _hoop(kit, r - .016, r - .001, a, b, sides * (b - a) // 180, deep, stuff, tint)
        m.place(kit, [(p, y + m.dice.normal(0, .002), q) for p, q in spots], vary=.09)


def _honeycomb(x, w, r, cols, up):
    """Places for round things in rows, every second row half a step along: the whole ones, and the halves at its left and right ends."""
    whole = [(x + (2 * i + 1 + j % 2) * r, q) for j, q in enumerate(up) for i in range(cols - j % 2)]
    return whole, [(x, q) for q in up[1::2]], [(x + w, q) for q in up[1::2]]


def fretwork(m, w=.9, h=1.8, x=0., z=0., y=0., pattern="star", size=.18, tint=None, stuff="varnish", frame=.07, deep=.028, back=False):
    """A sawn wooden screen in a frame, for a window, a door or a gallery. Patterns as for breeze. 85 triangles a repeat."""
    a, b = w - 2 * frame, h - 2 * frame
    breeze(m, a, b, x + frame, z + frame, pattern, size, deep, y + .012, tint, stuff, back, plain=not back, vary=0, joint=0)
    _wooden_frame(m, w, h, x, z, y, frame, stuff, tint)


def _wooden_frame(m, w, h, x, z, y, c, stuff, tint):
    look, mid = dict(up=(0, -1, 0), bevel=.006, tint=tint), y + .028
    for p in (x + c / 2, x + w - c / 2):
        beam(m, stuff, (p, mid, z), (p, mid, z + h), c, .056, **look)
    for q in (z + c / 2, z + h - c / 2):
        beam(m, stuff, (x + c - .01, mid, q), (x + w - c + .01, mid, q), c, .056, end="none", **look)


SPINDLE = [(.55, 0), (.55, .05), (1, .06), (1, .08), (.5, .1), (.9, .27), (.5, .44), (1, .47), (1, .53), (.5, .56), (.9, .73), (.5, .9), (1, .92), (1, .94), (.55, .95), (.55, 1)]


def spindles(m, w=1.1, h=1.7, x=0., z=0., y=0., gap=.12, r=.024, tint=None, stuff="varnish", frame=.07, rails=1):
    """Turned wooden bars in a frame, as over the windows of old Spanish houses. 180 triangles for each length of bar between rails."""
    kit, tall = Model("spindle", 6), (h - 2 * frame) / (rails + 1)
    lathe(kit, stuff, np.array(SPINDLE) * (r, tall), seg=6, limit=50, tint=tint)
    count = max(2, round((w - 2 * frame) / gap))
    at = x + frame + (w - 2 * frame) * (np.arange(count) + .5) / count
    m.place(kit, [(p, y + .028, z + frame + k * tall) for p in at for k in range(rails + 1)], vary=.06)
    for k in range(1, rails + 1):
        beam(m, stuff, (x + frame - .01, y + .028, z + frame + k * tall), (x + w - frame + .01, y + .028, z + frame + k * tall), .05, .05, bevel=.005, end="none", tint=tint)
    _wooden_frame(m, w, h, x, z, y, frame, stuff, tint)


# wrought iron -------------------------------------------------------------------------------------------------------

def curl(kind="S", loops=1., count=30):
    """The line of an iron scroll, one metre from top to bottom about 0, 0, as a smith bends it: tighter and tighter towards its ends. kind: S or C."""
    t = np.linspace(-1, 1, 601)
    step = t[1] - t[0]
    bend = 2 * np.pi * loops * 2.3 * np.abs(t) ** 1.3 * (np.sign(t) if kind == "S" else 1) + (.9 if kind == "C" else 0)
    turn = np.cumsum(bend) * step
    turn -= turn[300]
    p = np.cumsum(np.stack([np.sin(turn), np.cos(turn)], -1), 0) * step
    run = np.concatenate([[0], np.cumsum((np.abs(bend[1:]) + 1.5) ** .65)])        # more corners where it bends more
    low, high = p.min(0), p.max(0)
    p = np.stack([np.interp(np.linspace(0, run[-1], count), run, p[:, k]) for k in (0, 1)], -1)
    return (p - (low + high) / 2) / (high[1] - low[1])


def _strap(m, line, side, thick, deep, tint="black", back=True):
    """An iron bar along a line, rounded in front: thick towards side (a unit vector, or one for each corner) and deep from front to back. back=False leaves out the face nobody sees."""
    line, side = np.asarray(line, float), np.broadcast_to(np.asarray(side, float), np.shape(line))
    front = unit(np.cross(side, np.gradient(line, axis=0)))
    a, b = side * np.broadcast_to(thick, len(line))[:, None] / 2, front * deep / 2
    left, top, right = line - a - b, line + b, line + a - b
    ring, round_ = [left, top, right], [unit(front * .3 - side), front, unit(front * .3 + side)]
    m.grid("iron", np.stack(ring + [right, left] * back, 1), np.stack(round_ + [-front, -front] * back, 1), drop={2}, tint=tint)
    m.put("iron", [p[0] for p in ring] + [p[-1] for p in ring], [(2, 1, 0), (3, 4, 5)], tint=tint)


def scroll(m, x=0., z=0., h=.5, kind="S", flip=False, flat=False, y=0., r=.007, tint="black", count=None, back=True):
    """One iron scroll h long, its middle at x, z: upright, or lying along x when flat. It is a flat bar 2 r thick, its tips beaten into small knobs.

    count is its corners; left out, it follows from h so that big ones look as round as small ones. 130 triangles at .2 m, 210 at .5, 250 at .7.
    """
    p = curl(kind, count=count or max(13, round(50 * h ** .5))) * (-h if flip else h, h)
    p = p[:, ::-1] if flat else p
    way, thick = unit(np.gradient(p, axis=0)), np.full(len(p), 2. * r)
    thick[[1, -2]], thick[[0, -1]] = r * 3.2, r * .6
    _strap(m, np.stack([x + p[:, 0], np.full(len(p), y), z + p[:, 1]], -1), np.stack([way[:, 1], 0 * way[:, 0], -way[:, 0]], -1), thick, 3 * r, tint, back)


def _bars(m, x, low, high, t=.014, y=0., tint="black", knuckles=0., back=True, top=""):
    """Square upright bars, with a collar on every second one at the height knuckles. top="t" closes those that end in the open."""
    x, low, high = (np.broadcast_to(np.asarray(v, float), np.shape(x)) for v in (x, low, high))
    at = lambda a, b, c: np.stack([a, np.broadcast_to(b, np.shape(a)), c], -1)
    blocks(m, "iron", at(x - t / 2, y - t / 2, low), at(x + t / 2, y + t / 2, high), ("klrf" if back else "klr") + top, tint)
    if knuckles and len(x) > 1:
        x = x[1::2]
        for z, e in ((knuckles - .022, 1.), (knuckles, 1.35), (knuckles + .022, 1.)):
            blocks(m, "iron", at(x - t * e, y - t * e, z + 0 * x - .009), at(x + t * e, y + t * e, z + 0 * x + .009), "klrftb", tint)


def _knot(m, x, z0, z1, half, tint="black", y=0., back=True):
    """Two big scrolls back to back, tied to a middle bar, a small one in the arms of each; repeated upwards where there is room. 820 triangles a turn, 560 without backs."""
    times = max(1, round((z1 - z0) / half / 2.3))
    tall = (z1 - z0) / times
    h = min(tall * .92, half * 1.96)
    _bars(m, np.array([x]), z0, z1, y=y, tint=tint, back=back)
    for mid in z0 + tall * (np.arange(times) + .5):
        blocks(m, "iron", (x - .024, y - .014, mid - .013), (x + .024, y + .014, mid + .013), "klrtb" + "f" * back, tint)
        for s in (-1, 1):
            scroll(m, x + s * (h * .245 + .006), mid, h, "C", s < 0, y=y, tint=tint, back=back)
            scroll(m, x + s * (h * .245 + .006) * 1.55, mid, h * .42, "C", s > 0, y=y, tint=tint, r=.006, back=back)


def _stretch(m, w, a, b, h, gap, room, tint):
    """Flat rails and bars along a path from a to b. A straight one can keep room in its middle for a panel of scrolls."""
    line, count = w.part(a, b), max(1, round((b - a) / gap))
    for up, wide, thick in ((h, .05, .016), (h - .12, .03, .01), (.1, .034, .012)):
        sweep(m, "iron", oblong(wide, thick), line + (0, 0, up), smooth=len(line) > 2, tint=tint)
    at = (np.arange(count) + .5) / count * (b - a)
    if len(line) == 2:
        with m.along(line[0], line[1], line[0][2]):
            _rail_field(m, at, (b - a) / 2, room, h, tint)
        return
    for s in at:
        with m.at(*w.at(a + s), turn=w.turn(a + s)):
            _bars(m, np.zeros(1), .1, h - .12, tint=tint)


def railing(m, path=3., h=1., z=0., style="scrolls", gap=.115, closed=False, tint="black", posts=True, panel=1.5):
    """An iron balcony rail along a path: square bars with collars between flat rails, and a post at each corner. style: plain, or scrolls for a panel of them in
    the middle of every stretch longer than panel.

    300 triangles a metre of plain rail, 630 more for each panel.
    """
    w = walk(path, z, closed)
    stops = [0., *w.corners, w.long]
    for a, b in zip(stops, stops[1:]):
        room = .38 * (h - .22) / .78 if style == "scrolls" and b - a > panel else 0.
        _stretch(m, w, a, b, h, gap, room, tint)
    for s in stops[:len(stops) - closed] if posts else ():
        p = w.at(s)
        blocks(m, "iron", p - (.016, .016, .02), p + (.016, .016, h + .03), "klrf", tint)
        lathe(m, "iron", [(.012, h + .03), (.03, h + .05), (.03, h + .07), (0, h + .095)], *p[:2], p[2], seg=7, limit=70, tint=tint)


def _rail_field(m, at, mid, room, h, tint):
    """The bars of one straight stretch, set aside for a panel of scrolls in the middle."""
    clear = at[np.abs(at - mid) >= room + .03] if room else at
    _bars(m, clear, .1, h - .12, tint=tint, knuckles=h * .52)
    _bars(m, at[::2], h - .12, h - .005, .012, tint=tint)
    if room:
        _bars(m, np.array([mid - room, mid + room]), .1, h - .12, tint=tint)
        _knot(m, mid, .1, h - .12, room - .01, tint)


def grille(belly=.2, style="scrolls", gap=.13, out=.07, tint="black", crest=False, inside=False):
    """An iron window grille, to give a Window, Louvre or Arch as extra=: bars that swell out at the foot by belly, rails turned back into the wall, a knot of scrolls
    in the middle and a row of them along the top. style: scrolls or plain. crest puts two more and a spear on top. inside closes
    the backs of the bars too, for a window one can look out of. 1,700 triangles, 860 plain; 400 fewer without a belly."""
    def draw(m, u):
        half, low, high = u.w / 2 + .07, -.05, u.h + .05
        fancy = style == "scrolls" and u.h > 1.1
        mid, stop = low + (high - low) * .48, high - .03 - (.24 if fancy else 0)
        bow = lambda z: -out - belly * np.sin(np.pi * np.clip((np.asarray(z) - low) / (mid - low), 0, 1)) ** 1.5
        x, room = np.linspace(-half + .02, half - .02, 2 * max(2, round(half / gap)) + 1), min(half * .62, (stop - mid) * .48)
        if belly:
            z = low + (mid - low) * np.array([0, .12, .25, .4, .6, .75, .88, 1.])
            for p in x:
                _strap(m, np.stack([0 * z + p, bow(z), z], -1), (1., 0, 0), .016, .014, tint)
        else:
            _bars(m, x, low, mid, y=-out, tint=tint, back=inside)
        clear = x[np.abs(x) > room + .01] if fancy else x
        _bars(m, clear, mid, stop, y=-out, tint=tint, knuckles=mid + (stop - mid) * .5, back=inside)
        for z in [low + .03, low + .5 * (mid - low), mid, stop] + [high - .03] * fancy:
            _turned_back(m, half, z, float(bow(z)) - .012, tint)
        if fancy:
            _knot(m, 0, mid, stop, room, tint, -out, back=inside)
            _scroll_row(m, half, (stop + high - .03) / 2, .22, -out, tint, back=inside)
        if crest:
            _crest(m, high, -out, tint)
    return draw


def _turned_back(m, half, z, y, tint):
    sweep(m, "iron", oblong(.008, .032), [(-half, .01, z), (-half, y, z), (half, y, z), (half, .01, z)], caps=False, tint=tint)


def _scroll_row(m, half, z, tall, y, tint, back=True):
    """Scrolls lying end to end between two rails, every second one turned over."""
    count = max(2, round(2 * half / tall / 2.05))
    for k in range(count):
        scroll(m, -half + 2 * half * (k + .5) / count, z, min(2 * half / count * .97, tall * 1.95), "C", k % 2 == 0, True, y, .0065, tint, None, back)


def _crest(m, z, y, tint):
    """Two scrolls leaning on a stem with a spear head, on top of a grille or a gate."""
    _bars(m, np.zeros(1), z - .03, z + .28, y=y, tint=tint)
    _spears(m, np.zeros(1), z + .28, y, tint, 1.3)
    for s in (-1, 1):
        scroll(m, s * .068, z + .125, .25, "C", s < 0, y=y, tint=tint, r=.006)


def _spears(m, x, z, y=0., tint="black", size=1.):
    """Spear heads on bars that end at z (one height, or one for each)."""
    for p, q in zip(x, np.broadcast_to(z, len(x))):
        lathe(m, "iron", np.array([(.0125, 0), (.018, .01), (.008, .022), (.022, .05), (0, .125)]) * size, p, y, q, seg=4, limit=20, first=45, tint=tint)


def gate(m, w=3., h=2.1, rise=.45, ajar=0., x=0., y=0., z=0., turn=0., tint="black", gap=.125):
    """A pair of wrought iron gates w wide between their posts, arched up by rise in the middle, with spear heads and scrolls. ajar opens them inwards, in degrees. 4,500 triangles."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            with m.at(s * w / 2, 0, 0, turn=-s * ajar, mirror=s > 0):
                _gate_leaf(m, w / 2 - .02, h, rise, tint, gap)


def _gate_leaf(m, w, h, rise, tint, gap):
    """One leaf, hung at x = 0."""
    top = lambda u: h + rise * (1 - ((w - u) / w) ** 2)
    for p, e in ((.025, .05), (w - .015, .03)):
        _bars(m, np.array([p]), .05, top(p) + .05, e, tint=tint, top="t")
    for z, e in ((.09, .05), (.9, .036), (1.14, .036)):
        sweep(m, "iron", oblong(.03, e), [(.05, 0, z), (w - .03, 0, z)], caps=False, tint=tint)
    u = np.linspace(.05, w - .03, 8)
    sweep(m, "iron", oblong(.034, .03), np.stack([u, 0 * u, top(u)], -1), smooth=True, caps=False, tint=tint)
    at, mid, half = np.linspace(0, w, round(w / gap) + 1)[1:-1], w / 2, min(.46, w * .3)
    clear = np.abs(at - mid) > half + .03
    _bars(m, at, .09, .9, .016, tint=tint)
    _bars(m, at[:-1] + gap / 2, .09, .5, .012, tint=tint), _spears(m, at[:-1] + gap / 2, .5, tint=tint, size=.9)
    _bars(m, at[clear], 1.14, top(at[clear]) + .1, .016, tint=tint, knuckles=1.14 + (h - 1.14) * .5), _spears(m, at[clear], top(at[clear]) + .1, tint=tint)
    with m.at(w / 2 + .01, 0, 0):
        _scroll_row(m, w / 2 - .04, 1.02, .2, 0., tint)
    frame = np.array([mid - half, mid, mid + half])
    _bars(m, frame, 1.14, top(frame), tint=tint)
    _knot(m, mid, 1.14, float(top(mid - half)), half - .01, tint)


def lantern_bracket(m, x=0., z=2.6, out=.6, h=.55, y=0., tint="black", hang=None):
    """A scrolled iron arm on a wall with a hook at its end. hang(m, x, y, z) puts something on the hook, such as a lantern. 570 triangles."""
    with m.at(x, y, z, turn=-90):
        blocks(m, "iron", [(0, -.022, -h * 1.12), (.008, -.009, -.012)], [(.012, .022, h * .25), (out * .98, .009, .012)], "klrftb", tint)
        with m.at(out * .295, 0, -h * .655, lean=float(np.degrees(np.arctan2(out, h)))):
            scroll(m, 0, 0, .74 * float(np.hypot(out, h)), "S", True, tint=tint, r=.009)
        scroll(m, out * .22, h * .1, out * .36, "C", False, True, tint=tint)
        scroll(m, out * .84, -h * .13, h * .24, "C", True, tint=tint, r=.006)
        a = np.radians(np.linspace(95, -215, 10))
        tube(m, "iron", np.stack([out * .97 + .032 * np.cos(a), 0 * a, .034 * np.sin(a) - .036], -1), .006, 4, tint=tint)
    if hang:
        hang(m, x, y - out * .97, z - .064)

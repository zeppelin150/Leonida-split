"""Cloth that hangs as cloth does: washing, tarpaulins, sails, curtains, towels, swags, flags, cushions, nets and sacks; and cloth that lies: dropped, folded, rolled up.

Washing is worked out once by a small cloth solver and kept as moulds, then stamped in other colours. Everything wears one picture, "cloths": what= is a name from CELLS, tint= colours the ones that are near white. Fronts look out to -y, as walls do.
A solid of your own that should be cloth takes the stuff "canvas", which any box, beam or lathe can wear in any tint.
"""
import math

import numpy as np

from shop import stuffs
from shop.colour import tint as light
from shop.mesh import unit
from shop.solids import beam, box, lathe, post, rod, tube

from .cloth_moulds import SHEETS, hung, sewn
from .fittings import bend, hang, hoop, rope
from .names import Names

CLOTH, SACK = "atlas_cloths", "atlas_sacks"                          # the same picture twice: you can walk through washing, but not through sandbags
for name in (CLOTH, SACK):
    stuffs.add(name, "cloths", 1., gain=1.08, two=True, dirt=.6)


class _Patterns(dict):
    def __missing__(self, what):
        raise KeyError(f"cloth has no pattern {what!r}; it has {', '.join(self)}. What a box or a beam wears goes by the name of a stuff: canvas")


# name: which cell of the picture, metres across one repeat (None: the cell is one whole thing)
CELLS = _Patterns(plain=(0, .9), tee=(1, None), jeans=(2, None), aloha=(3, .5), palms=(4, .7), roses=(5, .55), flowers=(6, .45), gingham=(7, .5), bluecheck=(8, .5),
                  madras=(9, .45), burlap=(10, .4), tarp=(11, 1.4), kilim=(12, None), ragrug=(13, .8), quilt=(14, 1.3), flags=(15, None))
TINTED = ("plain", "tee", "jeans", "aloha", "palms", "burlap", "tarp")
FADED = ("white", "cream", "sky", "pink", "butter", "seafoam", "coral", "haint", "lilac", "peach")
STRONG = ("red", "royal", "teal", "mustard", "navy", "orange", "bottle", "magenta", "charcoal", "aqua")


def _quads(rows, cols):
    """A net numbered row by row, the top row first, seen from -y."""
    a = (np.arange(rows - 1)[:, None] * cols + np.arange(cols - 1)).ravel()
    return np.stack([a, a + cols, a + cols + 1, a + 1], -1)


def _smooth(p, quads):
    """Normals that run smoothly over a net."""
    q = p[quads]
    face = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])
    return unit(np.stack([np.bincount(quads.ravel(), np.repeat(face[:, k], 4), len(p)) for k in range(3)], -1) + 1e-12)


def _folds(p, n, quads, deep):
    """Paler on the crest of a fold, where the sun gets at it, and darker in the hollow."""
    a, b = quads.ravel(), np.roll(quads, -1, 1).ravel()
    a, b = np.concatenate([a, b]), np.concatenate([b, a])
    count = np.maximum(np.bincount(a, minlength=len(p)), 1)
    off = p - np.stack([np.bincount(a, p[b, k], len(p)) for k in range(3)], -1) / count[:, None]
    far = np.bincount(a, np.linalg.norm(p[a] - p[b], axis=1), len(p)) / count
    return 1 + deep * np.clip((off * n).sum(1) / np.maximum(far * .22, 1e-6), -1, 1)


def lay(m, p, quads, at, what="plain", tint=None, second=None, where=None, fold=.13, vary=.05, stuff=CLOTH):
    """Quads of cloth. at says where each point is on the pattern, counted in repeats: no quad may reach from one repeat into the next.

    second is another paint, for the quads that where (true or false for each) picks out.
    """
    p, at, corner = np.asarray(p, float).reshape(-1, 3), np.asarray(at, float).reshape(-1, 2), quads.ravel()
    n, (k, tile) = _smooth(p, quads), CELLS[what]
    uv = at[corner].reshape(-1, 4, 2)
    uv = (uv - np.floor(uv.mean(1, keepdims=True) + 1e-9)).reshape(-1, 2)
    rim = (.5 if tile is None else 8) / 512
    uv = (np.clip(uv, 0, 1) * (1 - 2 * rim) + rim + (k % 4, 3 - k // 4)) / 4
    odd = np.zeros(len(corner)) if where is None else np.repeat(np.asarray(where, float), 4)
    gone = .5 + .5 * np.sin(at[corner, :1] * 9. + 2 * np.sin(at[corner, :1] * 4.1 + m.rnd(0, 6)))      # the sun fades it in stripes
    rgb = light(tint) * (1 - odd[:, None]) + light(second or tint) * odd[:, None]
    rgb = (rgb * (1 - .1 * gone) + .055 * gone) * _folds(p, n, quads, fold)[corner][:, None]
    _, one, back = np.unique(np.column_stack([corner, np.round(uv * 4096), odd]), axis=0, return_index=True, return_inverse=True)
    t = back.reshape(-1, 4)
    m.put(stuff, p[corner[one]], np.concatenate([t[:, :3], t[:, (0, 2, 3)]]), n[corner[one]], uv[one], tint=rgb[one], vary=vary)


def sheet(m, p, what="plain", tint=None, second=None, stripes=None, tile=None, turned=False, **look):
    """A net of points p[i][j], the top row first and left to right seen from the front, as cloth.

    stripes: "down" (columns take turns), "across" (rows do), "ends" (bands near both ends), in the paint second. turned lays the pattern sideways.
    """
    p = np.asarray(p, float)
    rows, cols = p.shape[:2]
    size = tile or CELLS[what][1]
    wide, tall = (max(float(np.linalg.norm(np.diff(p, axis=k), axis=-1).mean()), 1e-6) for k in (1, 0))
    each = (cols - 1, rows - 1) if size is None else (max(1, round(size / wide)), max(1, round(size / tall)))
    slide = (0, 0) if size is None else (m.dice.integers(each[0]), m.dice.integers(each[1]))
    i, j = np.meshgrid(np.arange(rows), np.arange(cols), indexing="ij")
    at = np.stack([(j + slide[0]) / each[0], 1 - (i + slide[1]) / each[1]], -1)
    i, j = i[1:, 1:].ravel() - 1, j[1:, 1:].ravel() - 1
    where = {None: None, "down": j % 2, "across": i % 2, "ends": (i == 1) | (i == rows - 3)}[stripes]
    lay(m, p, _quads(rows, cols), at[..., ::-1] if turned else at, what, tint, second, where, **look)


WIDE = Names("garments", {"shirt": .62, "trousers": .48, "shorts": .52, "dress": .56, **{k: v[0] * .9 for k, v in SHEETS.items()}})
LIKELY = Names("garments", {"shirt": ("aloha aloha palms madras tee tee tee", STRONG + FADED[:4]), "trousers": ("jeans", ("blue", "royal", "navy", "sky", "sand", "charcoal")),
          "shorts": ("aloha palms bluecheck jeans", STRONG + FADED[:3]), "dress": ("flowers roses palms plain gingham", FADED + STRONG[:6]),
          "towel": ("plain plain plain aloha", FADED + STRONG), "sheet": ("plain plain plain roses flowers bluecheck", FADED),
          "case": ("plain plain roses flowers", FADED), "cloth": ("gingham bluecheck plain roses", FADED)})


def _likely(m, kind, what, tint):
    """A pattern, a colour and stripes such a thing might well have, where none are given."""
    what = what or m.pick(LIKELY[kind][0].split())
    bands = m.pick(("down", "ends", "across", None)) if kind == "towel" and what == "plain" else None
    return what, tint or (m.pick(LIKELY[kind][1]) if what in TINTED else None), bands


def garment(m, kind="shirt", what=None, tint=None, take=None, second=None, stripes=None):
    """One piece of washing hanging from a line along x at 0, 0, 0. Returns where its pegs are. 60 to 200 triangles.

    kind: shirt, trousers, shorts, dress (two layers, sewn, open at the ends), sheet, cloth, towel, case. take picks one of four ways to hang.
    """
    take, (what, tint, bands) = int(m.dice.integers(4)) if take is None else take, _likely(m, kind, what, tint)
    if kind in SHEETS:
        sheet(m, hung(kind, take)[0], what, tint, second or "cream", stripes or bands)
        return hung(kind, take)[1]
    p, quads, at, whole, pegs = sewn(kind, take)
    lay(m, p, quads, whole if CELLS[what][1] is None else at, what, tint)
    for s in (-1, 1) if kind == "dress" else ():
        strap = hang((s * .1, .012, -.01), (s * .1, -.012, -.01), -.06, 4)
        sheet(m, np.stack([strap - (.014, 0, 0), strap + (.014, 0, 0)], 1), "plain", tint)
    return pegs


def washing(m, a=(-2.6, 0, 1.95), b=(2.6, 0, 1.95), sag=.16, what=("sheet", "shirt", "towel", "trousers", "shorts", "dress", "shirt", "case"), full=1., posts=False, order=False, hangers=False):
    """A line from a to b with washing pegged along it, chosen from what, whose first always hangs. 800 to 1,100 triangles for five metres.
    what may also say how each piece looks, as (kind, pattern, paint). full is how much of the line is used. posts puts a T of timber at each end.
    order hangs exactly these pieces, one after the other, with the same room between them. hangers: on wooden hangers instead of pegs, as before a shop."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, way = float(np.linalg.norm(b - a)), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    tube(m, "plastic", hang(a, b, sag, 16), .0035, 4, end="none", tint="white")
    for x, piece in (_in_order if order else _strewn)(m, what, long * full):
        t, look = x / long, (piece,) if isinstance(piece, str) else piece
        slope = (b[2] - a[2] - 4 * sag * (1 - 2 * t)) / long
        with m.at(*(a + (b - a) * t - (0, 0, 4 * sag * t * (1 - t))), turn=way, lean=-math.degrees(math.atan(slope)), mirror=m.chance(.5)):
            (_on_hanger if hangers else _on_pegs)(m, look)
    for x, y, z in (a, b) if posts else ():
        with m.at(x, y, z, turn=way):
            post(m, "dock", 0, 0, -z - .3, .1, .09), beam(m, "dock", (0, -.5, 0), (0, .5, 0), .07, .07)
            for s in (-1, 1):
                beam(m, "dock", (0, s * .04, -.32), (0, s * .34, -.03), .04, .045, bevel=0)


def _strewn(m, what, long):
    """Pieces as they come out of the basket, and where the middle of each is."""
    wide = lambda piece: WIDE[piece if isinstance(piece, str) else piece[0]]
    x, piece = m.rnd(.12, .35), what[0]
    while x + wide(piece) < long - .1:
        yield x + wide(piece) / 2, piece
        x, piece = x + wide(piece) + m.rnd(.05, .22), m.pick(what)


def _in_order(m, what, long):
    """Every piece once, with the same room between all of them."""
    wide = np.array([WIDE[piece if isinstance(piece, str) else piece[0]] for piece in what])
    free = (long - .3 - wide.sum()) / max(1, len(what) - 1)
    return zip(.15 + np.cumsum(wide) - wide / 2 + free * np.arange(len(what)), what)


def _on_pegs(m, look):
    for peg in garment(m, *look):
        with m.at(peg, 0, 0, turn=m.rnd(-12, 12), lean=m.rnd(-10, 10)):
            beam(m, "plastic", (0, 0, -.045), (0, 0, .03), .011, .02, up=(0, 1, 0), bevel=0, tint=m.pick(("sand", "sand", "sky", "red", "yellow", "white")))


def _on_hanger(m, look):
    with m.at(0, 0, -.1, turn=m.rnd(-25, 25)):
        for s in (-1, 1):
            rod(m, "varnish", (0, 0, .03), (s * .17, 0, -.01), .008, 4, tint="tan")
        rod(m, "iron", (0, 0, .03), (0, 0, .104), .003, 3, end="none", tint="silver")
        with m.at(0, 0, .035 if look[0] == "shirt" else 0):
            garment(m, *look[:3], take=int(m.rnd(0, 2.99)))          # not the fourth way, which is upside down


def _film(corners, n, load, edge):
    """A net pulled between four held corners. Each thread pulls in proportion to its length, which makes it one set of linear equations."""
    at = np.arange((n + 1) ** 2).reshape(n + 1, n + 1)
    pull = np.zeros((at.size, at.size))
    for a, b in ((at[:, :-1], at[:, 1:]), (at[:-1].T, at[1:].T)):
        firm = np.ones(a.shape)
        firm[[0, -1]] = edge
        pull[a, b] = pull[b, a] = firm
    whole, held = np.diag(pull.sum(1)) - pull, at[(0, 0, -1, -1), (0, -1, -1, 0)]
    free, out = np.setdiff1d(at, held), np.zeros((at.size, 3))
    out[held] = corners
    out[free] = np.linalg.solve(whole[np.ix_(free, free)], np.array([0, 0, -load / at.size]) - whole[np.ix_(free, held)] @ out[held])
    return out.reshape(n + 1, n + 1, 3)


def tarp(m, corners=((-1.5, 1, 2.1), (1.5, 1, 2.1), (1.5, -1, 1.8), (-1.5, -1, 1.8)), sag=.2, tint="royal", what="tarp", n=9, edge=6., ties=None, cord="white", second=None, stripes=None):
    """A tarpaulin or sail stretched between four corners, given in order round its edge, clockwise from above. 550 triangles, 390 with n=6.

    sag is how far its middle sinks. edge is how tight its borders are: 2.5 curves them in like a shade sail (what="plain"), 12 keeps them nearly straight.
    ties: the points a rope goes to from each corner, or None. second and stripes ("down", "across" or "ends") as in sheet: a stripe is as wide as one of the n
    fields, so a striped sail wants n=12.
    """
    c = np.asarray(corners, float)
    tight, loose = _film(c, n, 0., edge), _film(c, n, 1., edge)
    p, t = tight + (loose - tight) * sag / float((tight - loose)[..., 2].max()), np.linspace(0, 1, n + 1)
    for u, v in ((0, 0), (0, 1), (1, 0), (1, 1)):                   # creases run out from every corner
        i, j = np.abs(t - u)[:, None], np.abs(t - v)[None]
        far = np.hypot(i, j)
        p[..., 2] += sag * .16 * np.cos(np.arctan2(i, j) * 12 + u + 2 * v) * np.minimum(far * 6, 1) * np.exp(-far * 3.2)
    sheet(m, p, what, tint, second, stripes, fold=.1)
    hem = np.concatenate([p[0], p[1:, -1], p[-1, -2::-1], p[-2::-1, 0]])          # in the middle of its cord, whose three sides would lie in the cloth's plane if that hung lower
    round_ = [np.concatenate([hem[k - n + 1:k], bend(hem[k - 1:k + 2], .03, 2)[1:-1]]) for k in (n, 2 * n, 3 * n)]          # a cord bent sharply would turn inside out
    rope(m, np.concatenate([hem[:1], *round_, hem[3 * n + 1:]]), .006, 3, cord if what == "tarp" else tint)
    for k in range(4):
        out = unit(c[k] - c.mean(0))
        hoop(m, c[k] - out * .05, np.cross(c[k] - c[k - 1], c[(k + 1) % 4] - c[k]), .016, .006)
        if ties and ties[k] is not None:
            rope(m, hang(c[k] - out * .04, ties[k], .02, 4), .005, 4, cord)
    return p


def drape(m, w=.6, h=2.1, cloth=1.3, tied=0., side=1, what="plain", tint="cream", cord="cream", blow=0., rows=9, plain=False, **look):
    """A curtain hanging in pleats from a line along x at height h, its foot near 0, drawn about its middle. 430 triangles, 460 tied back, plain 220.

    cloth is how wide it lies flat. tied is the share of its height where a sash (cord) pulls it to one side, 1 right, -1 left. blow: how far the breeze brings it.
    """
    folds, lo = max(3, round(cloth / .2)), 1 - tied if tied else 1.
    u, s = np.meshgrid(np.linspace(0, 1, rows + 1), np.linspace(0, 1, folds * (2 if plain else 4) + 1), indexing="ij")
    span = np.where(u < lo, lo, max(1 - lo, .01))
    t = lo + np.sign(u - lo) * span * (np.abs(u - lo) / span) ** (1.3 if tied else 1)           # the rows lie closer round the sash
    pinch = np.where(t < lo, np.exp(-((t - lo) / .17) ** 2), 1 - .44 * np.sin((t - lo) / span * math.pi / 2)) * bool(tied)
    wide = w * (1 - .78 * pinch)
    mid = side * (w - wide) / 2 * np.clip(t / lo, 0, 1) ** 1.6
    turn = 2 * math.pi * (s * folds + .125 * (not plain) + .1 * np.sin(s * 11 + m.rnd(0, 6)) + .07 * np.sin(t * 4 + s * 5))   # points beside a crest, not on it, make it round
    deep = np.minimum(np.sqrt(np.maximum(cloth ** 2 - wide ** 2, 0)) / folds / 3.6, .055)
    y = -blow * np.sin(t * 1.95) ** 2 * (1 + .3 * np.sin(s * 5)) - deep * (1 if plain else 1.35) * np.cos(turn) * (.55 + .45 * np.minimum(t * 5, 1)) * (1 - .35 * pinch)
    z = h * (1 - t) + .012 + .012 * np.sin(s * 9 + 1) * t + .1 * pinch * np.abs(s - (side > 0))
    sheet(m, np.stack([mid + (s - .5) * wide, y, z], -1), what, tint, fold=.16, **look)
    if tied:
        k, a = int(round(lo * rows)), np.linspace(0, 2 * math.pi, 13)
        band = np.stack([mid[k, 0] + (wide[k, 0] / 2 + .016) * np.cos(a), (.016 + np.ptp(y[k]) / 2) * np.sin(a) + y[k].mean(), z[k].mean() + .025 * side * np.cos(a)], -1)
        sheet(m, [band + (0, 0, .028), band - (0, 0, .028)], "plain", cord, tile=.3)


def curtains(m, w=1.1, h=2.1, tint="cream", what="plain", tied=.55, drawn=.42, stuff="varnish", blow=.05, plain=False, cord="cream"):
    """A pair of curtains in an open doorway w wide, on a pole with rings. drawn is each one's share of the width. 1,300 triangles, plain 530."""
    rod(m, stuff, (-w / 2 - .12, 0, h + .045), (w / 2 + .12, 0, h + .045), .014, 8)
    for s in (-1, 1):
        lathe(m, stuff, [(0, -.03), (.024, -.018), (.03, 0), (.02, .022), (0, .03)], s * (w / 2 + .13), 0, h + .045, 8, limit=80)
        with m.at(s * w * (.5 - drawn / 2), 0, 0):
            drape(m, w * drawn, h, w * .95, tied, s, what, tint, cord, blow * m.rnd(.4, 1.4), plain=plain)
        for k in range(0 if plain else 5):
            hoop(m, (s * w * (.5 - drawn * (k + .5) / 5), 0, h + .04), (1, 0, 0), .024, .005)


def over(m, w=.62, front=.55, back=.45, r=.03, rows=5, cols=8, bunch=.16):
    """A net of points for a cloth hung over a rail of radius r that runs along x at 0, 0: the front hem first. bunch is how far it is gathered on the rail."""
    down, turn = np.linspace(1, 1 / rows, rows), np.linspace(-.1, math.pi + .1, 5)
    y = np.concatenate([-r - .012 * (1 - down), -r * np.cos(turn), r + .012 * (1 - down[::-1])])[:, None]
    z = np.concatenate([-front * down, r * np.sin(turn), -back * down[::-1]])[:, None]
    s, low, phase, slip = np.linspace(-.5, .5, cols)[None], np.clip(-z / max(front, back), 0, 1), m.rnd(0, 6), m.rnd(.06, .13) * m.pick((-1, 1))
    wave = (.018 + .016 * np.sin(s * 12 + phase) + .01 * np.sin(s * 19 + phase * 2 + low)) * np.minimum(low * 6, .6 + .7 * low)
    return np.stack([s * w * (1 - bunch * (1 - low) ** 2) + .03 * low * math.sin(phase), y + wave * np.sign(y), z + slip * s * low * np.sign(y) + .004], -1)


def towel(m, x=0., y=0., z=.95, turn=0., w=.62, front=.55, back=.45, r=.03, what="plain", tint="red", second="white", stripes="ends", **look):
    """A towel over a rail of radius r along x whose middle is at x, y, z. 200 triangles."""
    with m.at(x, y, z, turn=turn):
        sheet(m, over(m, w, front, back, r)[::-1], what, tint, second, stripes, **look)


def swag(m, a, b, drop=.7, tint="royal", trim="gold", folds=5, out=.16, gather=.1, plain=False):
    """One loop of cloth between two hooks, in folds that hang like ropes, edged and fringed in another paint. Seen from -y. 500 triangles, plain 160."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rows, cols = (folds * 2, 8) if plain else (folds * 3, 14)
    v, u = np.meshgrid(np.linspace(0, 1, rows + 1), np.linspace(0, 1, cols + 1), indexing="ij")
    hump, fold = np.sin(math.pi * u).clip(0) ** .85, np.cos(2 * math.pi * (v * folds + .12 * np.sin(u * 5 + folds)))
    sink = gather * v + (drop - gather) * hump * (.12 + .88 * v) + .02 * fold * hump
    reach = out * hump * np.sin(math.pi * (v * .8 + .1)) + (.032 * hump + .012) * fold + .03
    p = a + (b - a) * u[..., None] + unit(np.array([b[1] - a[1], a[0] - b[0], 0.])) * reach[..., None] - (0, 0, 1) * sink[..., None]
    lay(m, p, _quads(rows + 1, cols + 1), np.stack([u * 2, 1 - v], -1), "plain", tint, trim, np.arange(rows * cols) >= (rows - 1) * cols, fold=.2)
    if not plain:                                                   # cords hanging from the edge, as a strip with a ragged foot
        t = np.linspace(0, cols, cols * 3 + 1)
        edge = np.stack([np.interp(t, np.arange(cols + 1), p[-1, :, k]) for k in range(3)], -1)
        sheet(m, np.stack([edge, edge - (0, 0, 1) * (.05 - .018 * (np.arange(len(t)) % 2))[:, None]]), "plain", trim, fold=0., tile=.3)


def tail(m, x=0., y=0., z=0., w=.3, h=1., side=1, tint="royal", trim="gold", folds=3):
    """The pleated end of a swag, longer on its outer side. 120 triangles."""
    t, s = np.meshgrid(np.linspace(0, 1, 6), np.linspace(0, 1, folds * 4 + 1), indexing="ij")
    step, long = np.abs((s * folds * 2) % 2 - 1), h * (.35 + .65 * np.abs(s - (side < 0)))
    p = np.stack([x + (s - .5) * w * (.45 + .55 * t), y - .03 - .05 * step * (.5 + .5 * t), z - t * long], -1)
    lay(m, p, _quads(*t.shape), np.stack([s, 1 - t], -1), "plain", tint, trim, np.arange(20 * folds) >= 16 * folds, fold=.2)


def swags(m, hooks=((-1.8, 0, 3.9), (-.6, 0, 4.25), (.6, 0, 4.25), (1.8, 0, 3.9)), drop=.75, tint="royal", trim="gold", tails=1.1, plain=False):
    """Loops of cloth from hook to hook along the head of an arch or between columns, seen from -y, with a tail at each end. 500 triangles a loop, plain 160, and 220 a tail."""
    hooks = [np.asarray(h, float) for h in hooks]
    for k, (a, b) in enumerate(zip(hooks, hooks[1:])):
        swag(m, a, b, drop * m.rnd(.93, 1.05), tint, trim, out=.15 + .02 * (k % 2), plain=plain)
    for x, y, z in hooks:
        lathe(m, "brass", [(0, -.03), (.03, -.02), (.035, 0), (.03, .02), (0, .03)], x, y - .05, z - .02, 8, limit=80, tint="gold")
    for h, side in ((hooks[0], -1), (hooks[-1], 1)) if tails else ():
        tail(m, *(h + (side * .05, -.02, .01)), h=tails, side=side, tint=tint, trim=trim)


FLAGS = {"stripes": (0, .5, 1, 1, 1.9), "sun": (0, 0, .406, .5, 1.5), "skull": (.406, 0, .75, .5, 1.5), "dive": (.75, 0, 1, .5, 1.25)}   # its part of the cell, its shape


def flag(m, x=0., y=0., z=2., kind="stripes", high=.75, pole=0., tint=None):
    """A flag hung on a wall by its top edge, whose middle is x, z. With pole it hangs instead from a pole that long, standing out of the wall at x, y, z.

    kind: stripes (stars and stripes), sun (the islands' own), skull, dive, or the name of a paint. 120 triangles, 180 with its pole.
    """
    u0, v0, u1, v1, shape = FLAGS.get(kind, (0, 0, 1, 1, 1.5))
    t, s = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 11), indexing="ij")
    with m.at(x, y, z):
        if pole:
            way = np.array([0, -.73, .68])
            rod(m, "steel", (0, 0, 0), way * pole, .012, 7, tint="white")
            lathe(m, "brass", [(0, -.02), (.022, 0), (0, .025)], *(way * pole), 8, limit=100, tint="gold")
            lathe(m, "iron", [(0, -.05), (.03, -.03), (.02, .06), (0, .06)], 0, -.01, 0, 8, limit=60, tint="black")
            drop = s * high * shape
            p = way * (pole * .97 - t * high)[..., None] + np.stack([.06 * np.sin(s * 9 + t * 3) * s + .1 * s, -.1 * s * t + .05 * np.sin(s * 11) * s, -drop * (.95 - .1 * t)], -1)
        else:
            wave = np.minimum(.018 * np.sin(s * 15 + m.rnd(0, 6)) * t + .012 * np.sin(s * 7 + t * 5), .012)
            p = np.stack([(s - .5) * high * shape, wave - .03, -t * high - .035 * np.sin(s * math.pi) * (1 - .5 * t)], -1)
        at = np.stack([u0 + (u1 - u0) * s, v1 + (v0 - v1) * t], -1)
        lay(m, p, _quads(7, 11), at, "flags" if kind in FLAGS else "plain", tint if kind in FLAGS else kind)


def cushion(m, x=0., y=0., z=0., w=.45, d=.45, t=.15, what="plain", tint="coral", turn=0., tip=0., soft=.5, pinch=.07, second=None, stripes=None, plain=False):
    """A stuffed cushion lying at x, y with its underside at z. soft=.18, pinch=0 makes a seat pad or a mattress. 144 triangles, plain 64."""
    n, size = 5 if plain else 7, CELLS[what][1]
    v, u = np.meshgrid(*[np.sin(np.linspace(-1, 1, n) * math.pi / 2)] * 2, indexing="ij")
    full = ((1 - u ** 4) * (1 - v ** 4)).clip(0) ** soft * (1 + .05 * np.sin(u * 5 + m.rnd(0, 6)) * np.cos(v * 4)) * t / 2
    flat = np.stack([u * w / 2 * (1 - pinch * (1 - v * v)), v * d / 2 * (1 - pinch * (1 - u * u)), 0 * u + t / 2], -1)
    both = np.concatenate([flat + (0, 0, 1) * full[..., None], flat - (0, 0, 1) * full[..., None]]).reshape(-1, 3)
    back = np.where(np.maximum(np.abs(u), np.abs(v)).ravel() > 1 - 1e-9, 0, n * n) + np.arange(n * n)
    i, j = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    each = [n - 1 if size is None else max(1, round(size * (n - 1) / length)) for length in (w, d)]
    at, q = np.stack([j / each[0], i / each[1]], -1).reshape(-1, 2), _quads(n, n)[:, ::-1]
    where = None if stripes is None else np.tile((j if stripes == "down" else i)[1:, 1:].ravel() % 2, 2)
    with m.at(x, y, z, turn=turn, tip=tip):
        lay(m, both, np.concatenate([q, back[q][:, ::-1]]), np.tile(at, (2, 1)), what, tint, second, where, fold=.05)


def tablecloth(m, w=1.5, d=.8, z=.76, drop=.3, what="gingham", tint=None, round_=False, plain=False, **look):
    """A square cloth over a table top w by d (or a round one w across) at height z, its corners hanging in points. 220 triangles, round 290, a table of three
    metres 320. plain: 70, 98 and 120, with folds that run straight from the table's edge to the hem."""
    def marks(size):
        side = size / 2 + drop * (np.ones(1) if plain else np.arange(1, 4) / 3)
        return np.concatenate([-side[::-1], np.linspace(-size / 2, size / 2, max(2, round(size / (.29 if plain else .25))) + 1), side])
    y, x = np.meshgrid(marks(w if round_ else d)[::-1], marks(w), indexing="ij")
    flat = np.stack([x, y], -1)
    if round_:
        c, way, ripple = np.maximum(np.abs(x), np.abs(y)), unit(flat), np.cos(8 * np.arctan2(y, x))
        rim, far = way * np.minimum(c, w / 2)[..., None], np.maximum(c - w / 2, 0) * np.hypot(x, y) / np.maximum(c, 1e-9)
    else:
        rim = np.clip(flat, (-w / 2, -d / 2), (w / 2, d / 2))
        way, far, ripple = unit(flat - rim), np.linalg.norm(flat - rim, axis=-1), np.sin(9 * (x - y) + m.rnd(0, 6)) * .5
    skew = np.abs(way[..., 0] * way[..., 1])
    far = far * np.minimum(1, (z - .02) / max(drop * 1.42, .01)) ** (2 * skew)          # a corner hangs lower than the hem, but not through the floor
    stand = (far > 1e-9) * .008 + far * (.12 + .1 * ripple + .8 * min(1, .3 / max(drop, .01)) * skew * (not round_))
    sheet(m, np.concatenate([rim + way * stand[..., None], (z + .006 - np.sqrt(np.maximum(far ** 2 - stand ** 2, 0)))[..., None]], -1), what, tint, **look)


def _upon(under, x, y, a, b):
    """How high a cloth lies there: as high as what is below it, and close to a step as high as the step. An even slope has none."""
    high = mid = under(x, y)
    for dx, dy in ((a, 0), (0, b), (a, b), (a, -b)):
        one, two = under(x + dx, y + dy), under(x - dx, y - dy)
        top, step = np.maximum(one, two), np.abs(one - two) > 4 * math.hypot(dx, dy)
        high = np.maximum(high, np.where(step, top, np.minimum(top, one + two - mid)))
    return high + .015


def laid(m, w=2.2, d=1.6, under=lambda x, y: np.where((np.abs(x) < .7) & (np.abs(y) < .45), .7, 0), what="tarp", tint="royal", n=14, rounds=60, **look):
    """A cloth w by d thrown over something: under(x, y) is its height there, for whole arrays. It rests on that and sags between, and where it goes down steeply
    it reaches less far. 2 n n triangles."""
    y, x = np.meshgrid(np.linspace(d / 2, -d / 2, n + 1), np.linspace(-w / 2, w / 2, n + 1), indexing="ij")
    floor = z = _upon(under, x, y, .4 * w / n, .4 * d / n)
    for _ in range(rounds):
        pad = np.pad(z, 1, mode="reflect", reflect_type="odd")
        z = np.maximum(floor, (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:]) / 4 - .012)
    steep = 1 - .05 * np.minimum(np.hypot(*np.gradient(z, d / n, w / n)), 2)
    wrinkle = np.maximum(.012 * np.sin(x * 13 + y * 7) + .01 * np.sin(y * 17 - x * 5), -.01) + .01
    here = _upon(under, x * steep, y * steep, .4 * w / n, .4 * d / n)                          # drawn in, it lies over another place, which on a slope is higher
    z = np.where(z < floor + .002, here, np.maximum(z, here))
    sheet(m, np.stack([x * steep, y * steep, z + wrinkle], -1), what, tint, **look)


def dropped(m, x=0., y=0., z=0., w=.45, d=.4, what="plain", tint="white", turn=0., crumpled=.6, second=None, stripes=None, n=8, **look):
    """A cloth that lies on something level, its underside at z: a rag thrown on a bench at crumpled=.6 to 1, a beach towel on the sand or a small rug at .1 (w=.8,
    d=1.6, stripes="ends", second="white"). 130 triangles, 2 n n."""
    v, u = np.meshgrid(np.linspace(.5, -.5, n + 1), np.linspace(-.5, .5, n + 1), indexing="ij")
    size, rise, push = min(w, d), 0 * u, np.zeros((*u.shape, 2))
    for k in range(4):                                         # ridges across it, each another way, which draw the cloth together
        a, f = m.rnd(0, math.pi), m.rnd(3.5, 8.)
        phase = (u * math.cos(a) + v * math.sin(a)) * f + m.rnd(0, 6.3)
        rise += np.abs(np.sin(phase)) ** 2.5 / (1.5 + .5 * k)
        push += np.stack([np.cos(a) * np.sin(2 * phase), np.sin(a) * np.sin(2 * phase)], -1) * .028
    edge = 1 - .75 * np.maximum(np.abs(u), np.abs(v)) * 2 * (1 - .3 * crumpled)
    flat = np.stack([u * w, v * d], -1) * (1 - .38 * crumpled * (1 - .3 * edge[..., None])) + push * size * (.5 + .8 * crumpled)
    with m.at(x, y, z, turn=turn):
        sheet(m, np.concatenate([flat, (.003 + .17 * size * crumpled * rise * edge.clip(.12))[..., None]], -1), what, tint, second, stripes, **look)


def folded(m, x=0., y=0., z=0., w=.3, d=.24, count=4, tints=FADED, what="plain", turn=0., thick=.042, plain=False):
    """A pile of folded towels, shirts or sheets, the round fold to the front, none quite square on the one below. what: one pattern or a few to pick from. 30
    triangles a piece, 8 if plain. Returns how high the pile is."""
    for k in range(count):
        h, paint, print_ = thick * m.rnd(.85, 1.15), m.pick(tints), what if isinstance(what, str) else m.pick(what)
        with m.at(x + m.rnd(-.008, .008), y + m.rnd(-.008, .008), z, turn=turn + m.rnd(-2.5, 2.5)):
            if plain:
                box(m, "canvas", (-w / 2, -d / 2, 0), (w / 2, d / 2, h), bevel=0, hide="bf", tint=paint)
            else:
                _fold(m, w, d, h, print_, paint)
        z += h * .97
    return z


def _fold(m, w, d, h, what, tint):
    """One cloth folded over and over: round at the front, its layers showing at the sides."""
    line = np.array([(.35, 0), (.07, .2), (0, .5), (.07, .8), (.35, 1.)]) * h + (-d / 2, 0)
    line = np.concatenate([line, [(.1 * d, 1.05 * h), (d / 2 - .1 * h, .97 * h), (d / 2, 0)]])
    sheet(m, np.stack([np.column_stack([np.full(len(line), s * w / 2), line]) for s in (-1, 1)], 1)[::-1, ::-1], what, tint, fold=0.)
    for s in (-1, 1):
        end = np.column_stack([np.full(len(line), s * w / 2), line])
        m.put("canvas", end, [(0, k, k + 1)[::-s] for k in range(1, len(line) - 1)], np.tile((float(s), 0, 0), (len(line), 1)), line, tint=tint, vary=.03)
        slit = np.array([(s * (w / 2 + .0015), a, b) for a, b in ((-d / 2 + .35 * h, .46 * h), (d / 2 - .004, .46 * h), (d / 2 - .004, .56 * h), (-d / 2 + .35 * h, .56 * h))])
        m.quads("canvas", [slit[::s]], tint=light(tint) * .5)


def rolled(m, x=0., y=0., z=0., cols=5, rows=2, r=.06, long=.3, tints=("white",), turn=0., plain=False):
    """Towels rolled up and laid on each other, as by a pool or on a washstand, their ends to the front; x is the middle of the lowest row. 52 triangles each, 24 if
    plain. What nobody sees, at the back, is left open."""
    a, s = np.linspace(0, 2 * math.pi, 9), np.linspace(.6, 4.4 * math.pi, 15)
    with m.at(x, y, z, turn=turn):
        for i in range(rows):
            for k in range(cols - i % 2):
                mid = np.array([(k - (cols - 1) / 2 + .5 * (i % 2)) * 2 * r, 0, r + i * r * 1.76])
                ring, tint, first = mid + r * .98 * np.stack([np.cos(a), 0 * a, np.sin(a)], -1), tints[(i + k) % len(tints)], m.rnd(0, 6.3)
                m.grid("canvas", [ring + (0, long, 0), ring], tint=tint)
                m.put("canvas", np.concatenate([[mid + (0, .01, 0)], ring[:-1]]), [(0, j + 1, (j + 1) % 8 + 1) for j in range(8)], np.tile((0., -1, 0), (9, 1)), tint=tint, vary=.05)
                if not plain:                                  # the dark line between its layers, wound up
                    far = [(s / s[-1] * .86 * r + b)[:, None] * np.stack([np.cos(s + first), 0 * s, np.sin(s + first)], -1) + mid - (0, .0012, 0) for b in (.005, 0)]
                    m.grid("canvas", far, np.tile((0., -1, 0), (2, 15, 1)), tint=light(tint) * .62)


def netting(m, a=(-1.4, 0, .95), b=(1.4, 0, .95), front=.75, back=.45, r=.05, tint=None, floats="orange", gap=.34):
    """A fishing net thrown over a rail from a to b, bunched and uneven, with a rope and floats along its front edge. 1,100 triangles, 760 without floats."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long = math.dist(a, b)
    s = np.linspace(0, 1, max(5, int(long / .2)) + 1)
    with m.at(*((a + b) / 2), turn=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        p = over(m, long, front, back, r, 4, len(s), .04)
        low = p[..., 2] < -.05
        p += np.stack([0 * low, .03 * np.sin(s * long * 17) * low, p[..., 2] * low * (.22 * np.sin(s * long * 4 + m.rnd(0, 6)) + .12 * np.sin(s * long * 9))], -1)
        for lift in (0, .02):                                       # two thicknesses: a net is never one
            m.grid("net", p + (.07 * (lift > 0), 0, lift) + np.sign(p[..., 1:2]) * (0, lift, 0), tint=tint, vary=.06)
        foot = p[0] + (0, -.012, 0)
        rope(m, foot, .007, 5)
        for t in (np.arange(int(long / gap)) + .5) / int(long / gap) if floats else ():
            with m.at(*(np.interp(t, s, foot[:, c]) for c in range(3)), lean=90 + m.rnd(-20, 20), turn=m.rnd(-20, 20)):
                lathe(m, "plastic", [(0, -.06), (.03, -.045), (.042, 0), (.03, .045), (0, .06)], seg=7, limit=80, tint=floats, vary=.1)


def sack(m, x=0., y=0., z=0., w=.5, d=.3, t=.14, turn=0., tint="sand", what="burlap", plain=False):
    """A filled sack lying on its side with its neck tied: sandbags, feed, cement. 100 triangles, plain 48."""
    seg, rings = (6, 4) if plain else (8, 6)
    s, a = np.sin(np.linspace(-1.5, 1.5, rings + 1))[:, None], np.linspace(0, 2 * math.pi, seg + 1)[None] + math.pi / seg
    lump = 1 + .06 * np.sin(s * 5 + a * 2 + m.rnd(0, 6))            # its ends are flat seams nearly as wide as the sack
    across, up = (np.sign(v) * np.abs(v) ** k * lump for v, k in ((np.cos(a), .75), (np.sin(a), .6)))
    p = np.stack([s * w / 2 * np.ones(seg + 1), (1 - .25 * s ** 4) * d / 2 * across, t / 2 + ((1 - s ** 4) ** .5 + .03) * t / 2 * up - .15 * t * s ** 4], -1)
    with m.at(x, y, z, turn=turn):
        at = np.stack(np.broadcast_arrays((s + 1) / 2, a / math.pi), -1)
        lay(m, p, _quads(rings + 1, seg + 1)[:, ::-1], at, what, tint, fold=.08, vary=.08, stuff=SACK)
        if not plain:
            sheet(m, [[(w * .47, -.04, t * .6), (w * .47, .04, t * .6)], [(w * .62, -.1, t * .3), (w * .62, .1, t * .35)]], what, tint, stuff=SACK)


def sandbags(m, a=(-1.2, 0), b=(1.2, 0), rows=4, z=0., tint="sand", plain=True, deep=1):
    """A wall of sandbags from a to b, laid like bricks, every one a little askew. deep is how many bags thick its foot is. 48 triangles a bag."""
    long, turn = math.dist(a, b), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    count = max(2, round(long / .46))
    with m.at(*a, z, turn=turn):
        for row in range(rows):
            for line in range(max(1, deep - row // 2)):
                for k in range(count - row % 2):
                    x, y = (k + .5 + .5 * (row % 2)) * long / count + m.rnd(-.02, .02), line * .27 + m.rnd(-.025, .025)
                    sack(m, x, y, row * .115, turn=m.rnd(-7, 7) + 180 * m.chance(.5), tint=tint, plain=plain)

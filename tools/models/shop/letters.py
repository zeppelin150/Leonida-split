"""Writing as shapes. The letters themselves come from fonts.py.

lay() says where the letters go. flat() makes them paint, raised() makes them solid, strokes() finds the line a neon tube follows.
Everything is in a wall's frame: x along, z up, faces looking out to -y. Closed lines run counter-clockwise, holes the other way.
"""
import functools
import math

import numpy as np

from .colour import tint as colour
from .fonts import JOINED, WOBBLY, face, file, letter, thin  # noqa: F401
from .instead import WORDS, turned
from .mesh import unit
from .outline import area, circle, creased, grow


# laying out ---------------------------------------------------------------------------------------------------

def lay(text, font="slab", high=.3, fit=None, space=0., lead=1.35, arch=0., fine=None):
    """The closed lines of every letter in metres, the middle of the writing at 0, 0: a list of letters, each a list of lines.

    high is the height of a capital. fit=(wide, tall) makes the writing as big as will go in there instead. A bar | starts a new line.
    space widens the gaps, in capitals. arch bows each line: so many capitals higher in the middle than at its ends.
    fine is how far the lines may stray from the font's curves, in capitals; left out, it is about 3 mm. From .05 up each letter keeps only the corners
    that carry its shape: 17 triangles a letter at .05, 14 at .1, 11 at .2, which will do for small print.
    """
    text = WORDS.of(text)
    rough = _rows(text, font, space, lead, arch, fine or .02)
    size = high if fit is None else min(np.array(fit) / size_of(rough))
    drawn = rough if fine else _rows(text, font, space, lead, arch, min(max(.003 / size, .005), .022))
    mid = _middle(drawn)
    if fit is None and not arch:
        mid[1] = (1 - text.count("|") * lead) / 2
    lines = [[(q - mid) * size for q in word] for word in drawn]
    return _mirrored(lines) if turned() else lines


def _mirrored(lines):
    """In a mirror writing has to stand the wrong way round to read right."""
    return [[(q * (-1, 1))[::-1] for q in word] for word in lines]


def _middle(drawn):
    every = np.concatenate([q for word in drawn for q in word])
    return (every.min(0) + every.max(0)) / 2


def _rows(text, font, space, lead, arch, fine):
    return [[q - (0, k * lead) for q in word] for k, row in enumerate(str(text).split("|")) if row.strip() for word in _line(row, font, space, arch, fine * WOBBLY.get(font, 1))]


def _line(row, font, space, arch, fine):
    """One line's letters, its middle at x = 0. In a joined hand each word is a single piece."""
    f = face(font)
    row = [f.letters.get(ord(c), 0) for c in row]
    x = np.cumsum([0] + [(f.wide(a) + f.kern(a, b)) / f.cap + space for a, b in zip(row, row[1:])])
    drawn = [[q + (v, 0) for q in (letter if fine < .047 else _few)(font, g, fine)] for g, v in zip(row, x)]
    every = np.concatenate(sum(drawn, []))[:, 0]
    mid, half = (every.min() + every.max()) / 2, float(np.ptp(every)) / 2
    return _words([_bow([q - (mid, 0) for q in loops], arch, half) for loops in drawn], font in JOINED)


@functools.lru_cache(None)
def _few(font, g, fine):
    """A glyph with few corners: about as many as letter() gives it, but the ones that carry its shape.

    letter() asks how far a line strays. Above a twentieth of a capital that makes a V of a U and loses the hole in an O. Here the corner whose going takes
    the least off the letter goes first, until enough are gone or the next one would be missed.
    """
    loops, most = letter(font, g, .016), sum(len(q) for q in letter(font, g, fine))
    missed = max(.012, min(fine * .12, .08 * abs(sum(area(q) for q in loops))))               # thin writing has less to lose
    while sum(map(len, loops)) > most:
        every = np.concatenate(loops)
        spare = [(*_spare(q, every, missed), k) for k, q in enumerate(loops)]
        off, corner, which = min(spare)
        if off > missed:
            break
        loops = [np.delete(q, corner, 0) if k == which else q for k, q in enumerate(loops)]
    return loops


def _spare(q, every, missed):
    """How much the letter loses with the corner that a closed line can spare most easily, and which that is. Four stay, and so does a corner with
    something else of the letter in the piece that it would take along.
    """
    a, b = np.roll(q, 1, 0), np.roll(q, -1, 0)
    off = np.abs(_cross(a - q, b - q))
    for k in np.argsort(off, kind="stable") if len(q) > 4 else ():
        side = np.stack([_cross(t - s, every - s) for s, t in ((a[k], q[k]), (q[k], b[k]), (b[k], a[k]))])
        if off[k] > missed or not (np.abs(np.sign(np.round(side, 9)).sum(0)) == 3).any():
            return float(off[k]), int(k)
    return math.inf, 0


def _cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def _words(letters, joined):
    """Without the spaces, and with the letters between them put together if they run into each other."""
    out, fresh = [], True
    for loops in letters:
        if loops and (fresh or not joined):
            out.append(loops)
        elif loops:
            out[-1] = out[-1] + loops
        fresh = not loops
    return out


def _bow(loops, arch, half):
    """A letter moved and turned to stand on an arch."""
    if not arch or not loops:
        return loops
    r = (half * half + arch * arch) / (2 * arch)
    x = (min(q[:, 0].min() for q in loops) + max(q[:, 0].max() for q in loops)) / 2
    return [q @ spin(-x / r) + (r * math.sin(x / r), r * math.cos(x / r) - r) for q in moved([loops], -x)[0]]


def spin(a):
    return np.array([(math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))])


def size_of(letters):
    """How wide and how tall some writing is."""
    every = np.concatenate([q for word in letters for q in word])
    return tuple(every.max(0) - every.min(0))


def moved(letters, x=0., z=0., turn=0., size=1.):
    """The same writing somewhere else, turned so many degrees to the left."""
    return [[q @ spin(math.radians(turn)) * size + (x, z) for q in word] for word in letters]


def bowed(letters, r):
    """One line of writing, its foot line at z = 0, stood on a circle of radius r whose top is at 0, 0. However steep: lay(arch=) ends where a word is wider than r."""
    out = []
    for word in letters:
        x = (min(q[:, 0].min() for q in word) + max(q[:, 0].max() for q in word)) / 2 if word else 0
        out.append([(q - (x, 0)) @ spin(-x / r) + (r * math.sin(x / r), r * math.cos(x / r) - r) for q in word])
    return out


def grown(letters, by):
    """The same writing drawn fatter, for an outline behind it."""
    return [[grow(q, by) for q in word] for word in letters]


def shapes(orders, swap=None):
    """Drawings in the same form, as [(paint, letters), ...] in a box 1 wide and 1 high standing on 0. orders: paint/how and numbers, split by ;, from 0 to 100.

    The numbers are points on a smooth closed line; one given twice is a corner. how: ! straight lines, o a dot (x y r sides), * a star (x y points far near
    twist), x or y also mirrored that way. swap={'red': 'blue'} changes paints.
    """
    out = []
    for order in orders.split(";"):
        head, *rest = order.split()
        paint, _, how = head.partition("/")
        p = _shape(np.array(rest, float), how)
        for q in [p] + [p * s + t for k, s, t in (("x", (-1, 1), (100, 0)), ("y", (1, -1), (0, 100))) if k in how]:
            out.append(((swap or {}).get(paint, paint), [[(q if area(q) > 0 else q[::-1]) / 100 - (.5, 0)]]))
    return out


def _shape(v, how):
    if "o" in how:
        return circle(v[2], int(v[3]) if len(v) > 3 else 12, v[0], v[1])
    if "*" in how:
        x, y, n, far, near, twist = v
        return np.array([(x, y) + r * np.array((math.cos(a), math.sin(a))) for k in range(int(n)) for r, a in ((far, k * 2 * math.pi / n), (near, (k + .5 + twist) * 2 * math.pi / n))])
    b = v.reshape(-1, 2)
    if "!" in how:
        return b
    (a, c, d), s = (np.roll(b, k, 0) for k in (1, -1, -2)), (np.arange(6) / 6)[:, None, None]
    q = .5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s ** 2 + (3 * b - a - 3 * c + d) * s ** 3)
    return thin(q[:, np.linalg.norm(c - b, axis=1) > 0].transpose(1, 0, 2).reshape(-1, 2), .3)


# filling ------------------------------------------------------------------------------------------------------

def inside(spots, loops):
    """Which spots lie within closed lines that may run over each other."""
    a, b = np.concatenate(loops), np.concatenate([np.roll(q, -1, 0) for q in loops])
    x, y = spots[:, None, 0], spots[:, None, 1]
    side = (b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])
    up, down = (a[:, 1] <= y) & (b[:, 1] > y) & (side > 0), (b[:, 1] <= y) & (a[:, 1] > y) & (side < 0)
    return up.sum(1) != down.sum(1)


def fill(layers, cuts=()):
    """Triangles over flat shapes, the last layer on top: points, triangles and the layer each one shows. cuts are lines to break them along."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    pts, edges = _net([(q, 1) for layer in layers for q in layer] + [(q, 0) for q in cuts])
    v, _, t, *_ = delaunay_2d_cdt([Vector(q) for q in pts], edges, [], 0, 1e-5, False)
    p, t = np.array([tuple(q) for q in v]), np.array(t, np.int64).reshape(-1, 3)
    top = np.full(len(t), -1)
    for k, layer in enumerate(layers):
        top[inside(p[t].mean(1), layer)] = k
    return p, t[top >= 0], top[top >= 0]


def _net(loops):
    """Lines as points and pairs of points: each with a 1 if it closes on itself."""
    pts, edges = [], []
    for loop, closed in loops:
        first = len(pts)
        pts += [tuple(map(float, q)) for q in loop]
        edges += [(first + k, first + (k + 1) % len(loop)) for k in range(len(loop) - 1 + closed)]
    return pts, edges


def _borders(t):
    """For each corner, the corners that follow it along an edge with a triangle on one side only."""
    edges, after = {(int(a), int(b)) for a, b in np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])}, {}
    for a, b in sorted(edges):
        if (b, a) not in edges:
            after.setdefault(a, []).append(b)
    return after


def rims(t):
    """The closed lines round a set of triangles, as corner numbers."""
    after, out = _borders(t), []
    while after:
        loop = [next(iter(after))]
        while len(loop) < 2 or loop[-1] != loop[0]:                # every corner has as many lines in as out, so this always comes home
            loop.append(after[loop[-1]].pop())
            if not after[loop[-2]]:
                del after[loop[-2]]
        out.append(loop[:-1])
    return [q for q in out if len(q) > 2]


def flat(m, stuff, layers, y=0., cuts=(), over=None, fade=1., vary=0., tone=None):
    """Paint on a wall, all in one plane: layers is [(paint, letters), ...], later ones on top; the paint - is a hole.
    stuff: "paint" has the grain of boards; tin, cloth and glass take "smooth"; "wallpaint" (signs_more.py) flakes off by fade, down to what is left of it.

    over, fade and tone may be functions of the flat points: where they go in space and which way they look (onto() is one), how much paint is left, how bright it is (one
    number each, or three for red, green and blue).
    """
    lines = [[q for word in letters for q in word] for _, letters in layers]
    (p, t, top), slide = fill(lines, _broken(lines, cuts, over)), m.dice.uniform(0, 5, 2)
    for k, (paint, _) in enumerate(layers):
        if paint == "-" or not (top == k).any():
            continue
        used, back = np.unique(t[top == k], return_inverse=True)
        q = p[used]
        xyz, n = (over or _upright(y))(q)
        m.put(stuff, xyz, back.reshape(-1, 3), n, q + slide, tint=_toned(q, paint, tone), vary=vary, fade=fade(q) if callable(fade) else fade)


def _broken(lines, cuts, over):
    """cuts, or without any those that writing needs to follow what it is laid on, if over knows them."""
    loops = [q for line in lines for q in line]
    return over.creases(np.concatenate(loops)) if loops and not len(cuts) and hasattr(over, "creases") else cuts


def _toned(q, paint, tone):
    return np.reshape(tone(q), (len(q), -1)) * colour(paint) if tone else paint


def _upright(y):
    """Flat points set up in a wall's frame: their places and their normals."""
    return lambda q: (np.stack([q[:, 0], np.full(len(q), y), q[:, 1]], -1), np.repeat([[0., -1, 0]], len(q), 0))


def skin(m, spots, y=0., reach=.1):
    """How far out the model stands at spots (x, z) in a wall's frame: for each the outermost y of all that has been drawn there so far and looks this way, from y
    to reach before it, and y where there is nothing. So a thin plate can lie on lapped boards, and paint on folded cloth. Dirt doesn't count."""
    return _face(m, spots, y, reach)[0]


def _face(m, spots, y, reach):
    """skin, and which way that looks at each of the spots."""
    q = np.asarray(spots, float).reshape(-1, 2)
    out, way = np.full(len(q), float(y)), np.repeat([[0., -1, 0]], len(q), 0)
    for a, b, c, n in _near(m, q.min(0) - 1e-6, q.max(0) + 1e-6, y, reach):
        at, which, share = _before(q, a, b, c, y, reach)
        out, way = np.where(at < out, at, out), np.where((at < out)[:, None], unit((n[which] * share[..., None]).sum(1)), way)
    return out, way


def _near(m, low, high, y, reach):
    """The triangles that stand between y and reach before it in a wall's frame, from low to high (x, z): the corners a, b and c of those of each stuff, and their normals."""
    back, way = np.linalg.inv(m.turned).T, 1 if np.linalg.det(m.turned) > 0 else -1                       # in a mirrored frame faces run the other way round
    for stuff, pile in m.piles.items():
        if stuff in ("atlas_grime", "chips"):
            continue
        p, n, _, _, t = pile.whole()
        p = (p - m.moved) @ back
        a, b, c = (p[t[:, k]] for k in range(3)[::way])
        most, least = np.maximum(np.maximum(a, b), c), np.minimum(np.minimum(a, b), c)
        near = np.nonzero((most[:, 0] > low[0]) & (least[:, 0] < high[0]) & (most[:, 2] > low[1]) & (least[:, 2] < high[1]) & (most[:, 1] > y - reach) & (least[:, 1] < y))[0]
        if len(near):
            yield a[near], b[near], c[near], (n @ m.turned)[t[near][:, ::way]]


def _before(q, a, b, c, y, reach):
    """The outermost y at each spot among these triangles, if it lies between y and reach before it; on which of them, and the share its three corners have there."""
    (u, v), (e, f), (g, h) = ((s[:, 0], s[:, 2]) for s in (a, b - a, c - a))
    area = e * h - g * f
    with np.errstate(divide="ignore", invalid="ignore"):
        r, s = ((q[:, :1] - u) * h - (q[:, 1:] - v) * g) / area, ((q[:, 1:] - v) * e - (q[:, :1] - u) * f) / area
        at = np.where((area > 1e-12) & (r > -1e-4) & (s > -1e-4) & (r + s < 1.0001), a[:, 1] + r * (b - a)[:, 1] + s * (c - a)[:, 1], y)
        at = np.where(at > y - reach, np.minimum(at, y), y)
        which = np.arange(len(q)), at.argmin(1)
        share = np.clip(np.nan_to_num(np.stack([1 - r[which] - s[which], r[which], s[which]], -1)), 0, 1)
    return at[which], which[1], share


def creases(m, spots, y=0., reach=.1, least=8., step=.001):
    """Lines along which what stands in a wall's frame bends by least degrees or breaks off, round spots (x, z): cuts for flat, so that paint goes into every fold.
    Where one thing ends before another there are two, a step apart: paint goes up to the edge and on from there."""
    q = np.asarray(spots, float).reshape(-1, 2)
    found = [np.stack(near[:3], 1) for near in _near(m, q.min(0) - .01, q.max(0) + .01, y, reach)]
    if not found:
        return []
    line, side = _bends(np.concatenate(found), least)
    at = line[:, None, 0] + np.array([.1, .5, .9])[None, :, None] * (line[:, None, 1] - line[:, None, 0])   # three spots on each, and how deep it is on either side there
    deep = lambda off: skin(m, (at[..., (0, 2)] + off * side[:, None]).reshape(-1, 2), y, reach).reshape(-1, 3)
    seen, rise = (at[..., 1] < deep(0) + .0015).any(1), deep(step) - deep(-step)
    rise = np.take_along_axis(rise, np.abs(rise).argmax(1)[:, None], 1)[:, 0]
    flat = line[..., (0, 2)]
    return [*flat[seen], *(flat + (np.sign(rise)[:, None] * step * side)[:, None])[seen & (np.abs(rise) > .002)]]


def _bends(t, least):
    """Of triangles in a wall's frame those edges that one sees, with a bend of least degrees or nothing on their other side: both ends, and the way across."""
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    t, n = t[n[:, 1] < -1e-9], unit(n[n[:, 1] < -1e-9])
    ends, n = np.concatenate([t[:, (k, (k + 1) % 3)] for k in range(3)]), np.concatenate([n] * 3)
    key = np.round(ends, 4)
    first = (key[:, 0] @ (1., 1e3, 1e6) > key[:, 1] @ (1., 1e3, 1e6))[:, None, None]
    _, one, same, many = np.unique(np.where(first, key[:, ::-1], key).reshape(-1, 6), axis=0, return_index=True, return_inverse=True, return_counts=True)
    bend = np.ones(len(one))
    np.minimum.at(bend, same.ravel(), (n * n[one][same.ravel()]).sum(1))
    line = ends[one][(many == 1) | (bend < np.cos(np.radians(least)))]
    along = (line[:, 1] - line[:, 0])[:, (0, 2)]
    line, along = line[np.hypot(*along.T) > 1e-3], along[np.hypot(*along.T) > 1e-3]
    return line, unit(np.stack([-along[:, 1], along[:, 0]], -1))


def onto(m, lift=.004, y=0., reach=.1):
    """For flat(..., over=onto(m)): lays writing on what has been drawn behind it, folded cloth, ribbed tin, lapped boards, lift in front of it. It breaks along
    every fold there and takes the light as that does: 15 triangles a letter more on lapped boards, 70 on folded cloth, 40 to 160 on ribbed tin. flat with cuts of your
    own, lines along the folds, costs less, but between two of them a stroke goes straight and may dive under a crest."""
    def over(q):
        at, way = _face(m, q, y, reach)
        return np.stack([q[:, 0], at - lift, q[:, 1]], -1), way
    over.creases = lambda q: creases(m, q, y, reach)
    return over


def raised(m, stuff, letters, deep=.04, y=0., tint="white", edge=None, soft=.005, back=False, loose=0., vary=.02):
    """Solid letters with edges softened by soft (0 is square and a third cheaper), their backs at y and their faces at y - deep. edge is the paint on their
    sides. loose lets each slip a little."""
    for word in letters:
        p, t, _ = fill([word])
        loops = rims(t)
        mid = (p.min(0) + p.max(0)) / 2
        slip = m.dice.normal(0, loose, 2) * (.004, .4) if loose else (0, 0)
        with m.at(mid[0], y, mid[1] + slip[0], lean=slip[1]):
            _solid(m, stuff, p - mid, t, loops, deep, soft, back, tint, edge or tint, vary)


def _solid(m, stuff, p, t, loops, deep, soft, back, tint, edge, vary):
    for _ in range(4):
        q = p.copy()
        for loop in loops:
            q[loop] = grow(p[loop], -soft)
        a, b, c = (q[t[:, k]] for k in range(3))
        if ((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]).min() > 0:
            break
        soft /= 2
    upright = lambda v, d: np.stack([v[:, 0], np.full(len(v), float(d)), v[:, 1]], -1)
    out = np.repeat([[0., -1, 0]], len(p), 0)
    m.put(stuff, upright(q, -deep), t, out, tint=tint, vary=vary)
    if back:
        m.put(stuff, upright(p, 0), t[:, ::-1], -out, tint=edge)
    for loop in loops:
        line, n, v, gaps = creased(p[loop], limit=38)
        near = np.linalg.norm(line[:, None] - p[loop][None], axis=2).argmin(1)
        net = np.stack([upright(line, 0), upright(line, soft - deep), upright(q[loop][near], -deep)])
        side = upright(n, 0)
        uv = np.stack(np.broadcast_arrays(v[None], np.array([[0], [deep], [deep + soft]])), -1)
        m.grid(stuff, net[:2], np.stack([side, side]), uv[:2], drop=gaps, tint=edge, vary=vary)
        if soft:
            m.grid(stuff, net[1:], np.stack([side, upright(n * 0, -1)]), uv[1:], drop=gaps, tint=tint, vary=vary)


# a line for neon ----------------------------------------------------------------------------------------------

def strokes(letters, high, step=.01):
    """The middle line of thin writing, as the glass bender bends it: a list of open lines of points."""
    loops = [q for word in letters for q in word]
    low, dot = np.concatenate(loops).min(0) - high * .05, high / 84
    return [thin(q, step * high, False) * 1. + low for q in _trace(_worn(_ink([(q - low) / dot for q in loops])), 84 * .09, dot)]


def _ink(loops):
    """Filled outlines as a picture, one dot for each unit; rows run up."""
    wide, tall = (np.concatenate(loops).max(0) + 5).astype(int)
    a = np.zeros((tall, wide + 1), int)
    for q in loops:
        for (x0, y0), (x1, y1) in zip(q, np.roll(q, -1, 0)):
            rows = np.arange(math.ceil(min(y0, y1) - .5), math.ceil(max(y0, y1) - .5))
            if len(rows):
                np.add.at(a, (rows, np.ceil(x0 + (rows + .5 - y0) * (x1 - x0) / (y1 - y0) - .5).astype(int)), 1 if y1 > y0 else -1)
    return np.cumsum(a, 1)[:, :-1] != 0


def _worn(a):
    """Strokes worn down from both sides until they are one dot wide (Zhang and Suen's way)."""
    a, gone = np.pad(a, 1).astype(np.int8), True
    while gone:
        gone = False
        for first in (0, 2):
            n = np.array([np.roll(a, s, (0, 1)) for s in ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))])
            turns, count = ((n == 0) & (np.roll(n, -1, 0) == 1)).sum(0), n.sum(0)
            kill = (a == 1) & (count > 1) & (count < 7) & (turns == 1) & (n[0] * n[2] * n[4 + first] == 0) & (n[2 - first] * n[4] * n[6] == 0)
            a[kill], gone = 0, gone or bool(kill.any())
    return a[1:-1, 1:-1]


def _trace(bone, short, dot):
    """Lines of dots from every end or fork to the next, smoothed. Spurs under so many dots long are left out."""
    dots = {(int(y), int(x)) for y, x in np.argwhere(bone)}
    near = {d: _next_to(d, dots) for d in dots}
    done, out = set(), []
    for start in sorted(dots, key=lambda d: (len(near[d]) == 2, d)):
        for line in (_walk([start, to], near) for to in near[start] if (start, to) not in done):      # asked one at a time, as done fills up
            done.update(zip(line, line[1:])), done.update(zip(line[1:], line))
            if len(line) > short or min(len(near[line[0]]), len(near[line[-1]])) > 1:
                out.append(_smoothed(np.array(line, float)[:, ::-1] + .5) * dot)
    return out


def _walk(line, near):
    """On from two dots to the next end or fork, or all the way round."""
    while len(near[line[-1]]) == 2 and line[-1] != line[0]:
        line.append(next(d for d in near[line[-1]] if d != line[-2]))
    return line


def _next_to(d, dots):
    """Dots touching this one; corner to corner counts only where there is no way round."""
    y, x = d
    side = [(y + j, x + i) for j, i in ((0, 1), (0, -1), (1, 0), (-1, 0)) if (y + j, x + i) in dots]
    return side + [(y + j, x + i) for j in (-1, 1) for i in (-1, 1) if (y + j, x + i) in dots and (y + j, x) not in dots and (y, x + i) not in dots]


def _smoothed(p, r=2.5):
    k = np.arange(-7, 8)
    w = np.exp(-(k / r) ** 2 / 2)
    ends = np.concatenate([2 * p[0] - p[7:0:-1] if len(p) > 7 else np.repeat(p[:1], 7, 0), p, 2 * p[-1] - p[-2:-9:-1] if len(p) > 8 else np.repeat(p[-1:], 7, 0)])
    return np.stack([np.convolve(ends[:, i], w / w.sum(), "valid") for i in (0, 1)], -1)

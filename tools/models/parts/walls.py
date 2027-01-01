"""Wall faces. Draw inside m.along(a, b): x along the wall, z up, outside is -y.

outline is a convex shape in x and z (slab and gable make the usual two); siding, planks and battened also take a top that sags, has steps or goes down and up
again. holes are the openings, as (x0, z0, x1, z1). corner draws the boards at the ends of a wall.
"""
from contextlib import contextmanager

import numpy as np

from shop.outline import clip, lines, span
from shop.solids import beam, panel

from .wear import band, free, patches, weathered

TRIM = .17          # how far the boards round an opening reach beyond it, sill and all, and a little more


@contextmanager
def aside(m):
    """What is drawn in here takes no chance away from what comes after it. So an old part can be given something more, and finished models stay as they are."""
    state = m.dice.bit_generator.state
    yield
    m.dice.bit_generator.state = state


def slab(w, h, z=0.):
    """The outline of a plain wall: w wide, h high, its foot at z."""
    return np.array([(0, z), (w, z), (w, z + h), (0, z + h)], float)


def gable(w, h, rise, z=0., at=.5):
    """A wall with a pointed top: h at the sides, rise more at the peak."""
    return np.array([(0, z), (w, z), (w, z + h), (w * at, z + h + rise), (0, z + h)], float)


def siding(m, outline, holes=(), tint="white", rise=.115, proud=.02, stuff="paint", age=.5, vary=.045, bare=None, cut=.8, spots=0):
    """Lapped boards, every one of them real. age 0 is fresh paint, 1 has lost a good part of it.

    Every board loses its paint by chance, so the flakes lie evenly over the wall. With spots the boards stay sounder, and so many patches are weathered down to the wood;
    or say where they are, as a list of (x, z) or (x, z, half as wide, half as high).
    """
    whole = np.asarray(outline, float)
    z0, faces, edges, chips, patch = whole[:, 1].min(), [], [], [], _places(m, whole, spots)
    for k, low, shape, full in _courses(whole, rise):
        z1 = shape[:, 1].max()
        for a, b in _boards(m, shape, low, rise):
            tone, slide, slip = weathered(m, tint, vary), m.dice.uniform(0, 5, 2), m.dice.normal(0, .0015)
            lost = _loss(m, _sound(age, spots), low - z0, k)
            foot, top = low + slip, low + slip + rise + .008 if low + rise < z1 - .01 else z1 + .003          # a little way up behind the next one, or into the roof
            for piece in _pieces(full, holes, a - .002, b, foot, top, cut, _beside(holes, foot, top, z0)):          # and sideways over the last, or light shows in the joint
                _board(piece, foot, rise, proud, tone, slide, faces, edges)
            if lost:
                chips += [(piece, foot, rise, proud, slide, lost, .0015) for piece in _flakes(shape, holes, a, b, foot, min(top, z1), cut)]
            chips += [(piece, foot, rise, proud, slide, *how) for piece, *how in _worn(m, patch, full, holes, a, b, foot, top)]
    _lay(m, stuff, faces), _lay(m, stuff, edges)
    _chip(m, chips, bare)


def _courses(whole, rise):
    """The courses of a wall from its foot up: number, height, and the outline its boards are cut to, as given and a little way into the roof.
    Where the top goes down and up again, each part that stands up has courses of its own."""
    full, dips = _into_the_roof(whole), _dips(whole)
    marks, sill = [-99, *[x for x, _ in dips], 99], min([z for _, z in dips], default=np.inf)
    towers = [(_slice(whole, a, b), _slice(full, a, b)) for a, b in zip(marks, marks[1:])]
    for k, low in enumerate(np.arange(whole[:, 1].min(), whole[:, 1].max() - .01, rise)):
        for part, longer in towers if low + rise > sill else [(whole, full)]:
            if low < part[:, 1].max() - .01:
                yield k, low, part, longer


def _slice(shape, a, b):
    return clip(shape, np.array([(a, -99), (b, -99), (b, 99), (a, 99)], float)) if min(-a, b) < 99 else shape


def _dips(shape):
    """Where the top of a wall goes down and up again: (x, z) of the lowest place between every two parts that stand up, from left to right."""
    x = np.sort(np.concatenate([shape[:, 0] - 1e-5, shape[:, 0] + 1e-5]))[2:-2]
    if _convex(shape) or not len(x):
        return []
    top = np.array([_height(shape, v) for v in x])
    deep = np.minimum(np.maximum.accumulate(top), np.maximum.accumulate(top[::-1])[::-1]) - top
    k = int(deep.argmax())
    if deep[k] < .02:
        return []
    at = (x[k] + x[k + 1]) / 2 if abs(top[k + 1] - top[k]) < .001 else x[k]          # the middle of a level stretch
    return _dips(_slice(shape, -99, at)) + [(at, top[k])] + _dips(_slice(shape, at, 99))


def _height(shape, x):
    return (span(shape[:, ::-1], x) or (0, 0))[1]


def _into_the_roof(shape, by=.003):
    """The same wall with its upper edges a little higher: a roof or a beam laid on it exactly would leave a hairline."""
    (x, z), low = shape.T, shape[:, 1].min()
    (a, b), side = (x.min(), x.max()), lambda v: np.append(z[np.abs(x - v) < 1e-6], low)[:2].mean()          # half-way up that side, or up to its point
    return shape + np.outer(shape[:, 1] > np.interp(x, (a, b), (side(a), side(b))) + 1e-6, (0, by))


def _sound(age, spots):
    """How worn the rest of a wall is that has patches."""
    return age * .45 if spots else age


def _places(m, shape, count):
    """Where the weather has got at the paint: (x, z, half as wide, half as high) of so many patches, or of those that are named."""
    if not isinstance(count, int):
        return [(*spot, .9, .55)[:4] for spot in count]
    (x0, z0), (x1, z1) = shape.min(0), shape.max(0)
    size = [(min(m.rnd(.55, 1.2), (x1 - x0) * .4), min(m.rnd(.35, .75), (z1 - z0) * .3)) for _ in range(count)]
    return [(m.rnd(x0 + .6 * a, x1 - .6 * a), m.rnd(z0 + b, z1 - b), a, b) for a, b in size]


def _worn(m, places, shape, holes, a, b, low, top):
    """The parts of a board that lie in such a patch, how much paint each corner of them has lost, and how far before the board that lies: each patch on a sheet of its own."""
    for k, (x, z, wide, high) in enumerate(places):
        off = ((low + top) / 2 - z) / high
        if abs(off) < 1:
            r, c = wide * (1 - off * off) ** .5 * m.rnd(.75, 1.25), x + wide * m.rnd(-.15, .15)
            p, q = max(a, c - r), min(b, c + r)
            for piece in _pieces(shape, holes, p, q, low, top, .3) if q > p + .05 else ():
                yield piece, 1.3 * np.clip((1 - np.abs(np.array(piece)[:, 0] - c) / r) * 2.5, 0, 1), .0034 + .0012 * k          # a millimetre before painted words


def _boards(m, shape, low, rise):
    """One course cut into boards about four metres long, joints where they happen to fall."""
    high = shape[:, 1].max() - 1e-4
    ends = [span(shape, min(z, high)) or (0, 0) for z in (low + 1e-4, low + rise + .012)]          # over a foot that slopes a board is longer at its top
    a, b = min(ends[0][0], ends[1][0]), max(ends[0][1], ends[1][1])
    at, out = a, []
    while at < b - 1e-6:
        to = b if b - at < 4.6 else at + m.rnd(2., 4.4)
        out.append((at, to))
        at = to
    return out


def _loss(m, age, height, k):
    """How much paint a board has lost: the lowest ones most."""
    wet = max(0., 1 - height / .55)
    worn = age * (.34 + .5 * wet) if m.chance(age * (.35 + .6 * wet)) else 0.
    return worn * m.rnd(.6, 1.2)


def _beside(holes, low, top, foot):
    """Cuts just outside the trim, for a board at the height of a window's head or sill. Its ends there are half hidden, which the shading takes for a dark
    corner, and with nothing between them a short board between two windows would be dark from end to end."""
    level = lambda h: low < h[3] + .15 and top > h[3] - .03 or h[1] > foot + .1 and low < h[1] + .03 and top > h[1] - TRIM
    return [v for h in holes if level(h) for v in (h[0] - TRIM, h[2] + TRIM)]


def _pieces(shape, holes, a, b, low, top, cut, more=()):
    """Parts of a board clear of the openings, each as its corners (x, z) from the left foot on. more: other places to cut it at."""
    near = _near(holes, a, low, b, top)
    sides = [v for h in near for v in (h[0], h[2])]
    stops = _whole_ends(lines(a, b, cut, [*sides, *more]), shape, low, top, sides)
    for stretch in _bends(shape, _stretches(near, stops, low, top)):
        yield from (c for c in _within(shape, *stretch) if max(c[1][0] - c[0][0], c[2][0] - c[3][0]) > 1e-4)


def _flakes(shape, holes, a, b, low, top, cut):
    """The same for the paint a board has lost, None where there is hardly any board: how many they are decides over the chances of all that is drawn later."""
    near = _near(holes, a, low, b, top)
    for x0, x1, p, q in _stretches(near, lines(a, b, cut, [v for h in near for v in (h[0], h[2])]), low, top):
        foot = _ends(shape, p, q)[0]
        if min(x1, foot[1]) - max(x0, foot[0]) > 1e-4:
            yield max(_within(shape, x0, x1, p, q), key=lambda c: c[1][0] - c[0][0], default=None)


def _stretches(near, stops, low, top):
    for x0, x1 in zip(stops, stops[1:]):
        mid = (x0 + x1) / 2
        for p, q in free(low, top, [(h[1], h[3]) for h in near if h[0] < mid < h[2]]):
            yield x0, x1, p, q


def _bends(shape, stretches):
    """Stretches of board, cut once more where a corner of the wall lies beside them."""
    for x0, x1, p, q in stretches:
        corners = sorted({float(z) for x, z in shape if x0 - .01 < x < x1 + .01 and p + .004 < z < q - .004})
        for low, top in zip([p, *corners], [*corners, q]):
            yield x0, x1, low, top


def _whole_ends(stops, shape, low, top, sides):
    """No cut where the wall's edge slopes through a board, or the wedge beyond it would be missing. sides are those of openings, which stay."""
    slopes = [sorted(ends) for ends in zip(*_ends(shape, low, top))]
    return [stops[0], *(x for x in stops[1:-1] if np.min(np.abs(x - np.array([*sides, 1e9]))) < 1e-5 or not any(a < x < b for a, b in slopes)), stops[-1]]


def _ends(shape, p, q):
    """From where to where the wall goes at height p and at height q."""
    z0, z1 = shape[:, 1].min(), shape[:, 1].max()          # a board that slipped a little below the wall's foot is still a board
    return span(shape, max(p, z0) + 1e-5) or (0, 0), span(shape, min(q, z1) - 1e-5) or (0, 0)


def _within(shape, x0, x1, p, q):
    """A stretch of board between heights p and q, cut off where the wall's outline ends. In one piece, or if the wall's edge runs out through one of its sides, in some
    whose own sides are upright."""
    under, over = _ends(shape, p, q)
    out = [min(a, b) < x - .02 and max(a, b) > x + .02 for a, b, x in zip(under, over, (x0, x1))]
    if any(out) or max(under[0], over[0]) >= x1 or min(under[1], over[1]) <= x0:
        return _upright(shape, max(x0, shape[:, 0].min()), min(x1, shape[:, 0].max()), p, q, [*under, *over, *shape[:, 0]])
    return [[(max(x0, under[0]), p), (min(x1, under[1]), p), (min(x1, over[1]), q), (max(x0, over[0]), q)]]


def _upright(shape, x0, x1, p, q, turns):
    """The same cut at every place from x0 to x1 where the wall's edge turns or passes p or q."""
    stops, out = sorted({x0, x1, *(float(x) for x in turns if x0 < x < x1)}), []
    for a, b in zip(stops, stops[1:]):
        (low, top), (foot, head) = (span(shape[:, ::-1], x) or (0, 0) for x in (a + 1e-5, b - 1e-5))
        c = [(a, max(p, low)), (b, max(p, foot)), (b, min(q, head)), (a, min(q, top))]
        left, right = c[3][1] - c[0][1], c[2][1] - c[1][1]
        if min(left, right) > -1e-4 and max(left, right) > .002:
            out.append(c)
    return out


def _near(holes, x0, z0, x1, z1):
    return [h for h in holes if h[0] < x1 and h[2] > x0 and h[1] < z1 and h[3] > z0]


def _board(piece, low, rise, proud, tone, slide, faces, edges, out=0.):
    front = [(x, -proud + (proud - .004) * (z - low) / rise - out, z) for x, z in piece]
    faces.append((front, piece + slide, tone))
    (a, p), (b, q) = piece[:2]
    if max(p, q) - low < 1e-4 and not out:
        edges.append(([(a, 0, p), (b, 0, q), front[1], front[0]], [(a, 0), (b, 0), (b, proud), (a, proud)] + slide, tone * .9))


def _lay(m, stuff, faces, fade=1.):
    if faces:
        q, uv, tone = zip(*faces)
        m.quads(stuff, q, np.array(uv), tint=np.repeat(np.array(tone), 4, 0), fade=fade)


def _chip(m, chips, bare):
    faces, fades = [], []
    for piece, low, rise, proud, slide, lost, out in chips:
        tone, fade = weathered(m, bare or "clean", .08), np.clip(.47 + lost * m.dice.uniform(.25, .75, 4) * (1.15, 1.15, .8, .8), 0, 1)
        if piece:
            _board(piece, low, rise, proud, tone, slide, faces, [], out)
            fades.append(fade)
    if faces:
        _lay(m, "chips", faces, np.concatenate(fades))


def planks(m, outline, holes=(), tint="white", wide=.19, thick=.018, batten=0., gap=.004, stuff="paint", age=.4, vary=.05, ragged=0., cut=.9, back=False, spots=0):
    """Upright boards, 13 triangles each at 2.6 m; with battens over the joints, if batten is their width, 50: battened does those for 28. ragged leaves the feet
    uneven. back draws what a wall would hide, for a fence: 2 triangles a board. Round an opening a casing has to cover the boards' ends.

    The outline may sag or have steps, as long as an upright line crosses it once. spots is how many patches the weather has got at, as in siding.
    """
    shape = np.asarray(outline, float)
    stops, boards, patch, age = _joints(shape, wide), [], _places(m, shape, spots), _sound(age, spots)
    under = _covered(stops, holes, 0 if back or ragged else batten, gap)
    for a, b, *hidden in zip(stops, stops[1:], under, under[1:]):
        foot = shape[:, 1].min() - (m.rnd(0, ragged) if ragged else 0)
        strip = _between(shape, a + gap / 2, b - gap / 2)
        strip[:, 1] = np.where(strip[:, 1] <= shape[:, 1].min() + 1e-6, foot, strip[:, 1])
        tone = weathered(m, tint, vary)
        out = -thick + m.dice.normal(0, .0015)
        _plank(m, stuff, strip, holes, out, cut, tone, age, 0 if back or gap > .006 else gap / 2, hidden)
        _stripped(m, patch, shape, a + gap / 2, b - gap / 2, out, holes)
        boards.append((strip, tone))
    if batten:
        _battens(m, shape, holes, stops, batten, thick, tint, stuff, cut, back)
    if back:
        _backs(m, stuff, shape, holes, boards, thick, cut, tint)


def _joints(shape, wide):
    """Where one board ends and the next begins; where the top of a wall sags or has steps, also at its corners."""
    x0, x1 = shape[:, 0].min(), shape[:, 0].max()
    at = np.array([x0, x1])
    if not _convex(shape):
        way = np.diff(np.concatenate([shape[-1:], shape, shape[:1]]), axis=0)
        turn = np.abs(np.diff(np.degrees(np.unwrap(np.arctan2(way[:, 1], way[:, 0])))))
        at = np.unique(np.concatenate([at, shape[turn > 12][:, 0]]).round(6))
    return np.concatenate([np.linspace(a, b, max(1, round((b - a) / wide)) + 1)[:-1] for a, b in zip(at, at[1:])] + [at[-1:]])


def _convex(shape):
    way = np.diff(np.concatenate([shape, shape[:2]]), axis=0)
    return bool((way[:-1, 0] * way[1:, 1] - way[:-1, 1] * way[1:, 0] > -1e-9).all())


def _between(shape, a, b):
    """The part of a wall between two upright lines."""
    if _convex(shape):
        return clip(np.array([(a, -99), (b, -99), (b, 99), (a, 99)]), shape)
    (low, left), (foot, right) = (span(shape[:, ::-1], x) for x in (a, b))
    return np.array([(a, low), (b, foot), (b, right), (a, left)])


def _covered(stops, holes, batten, gap):
    """Where a batten lies over the joint and hides the sides of both boards: its middle there, None for the ends of the wall and beside an opening."""
    free_ = [batten > gap and 0 < k < len(stops) - 1 and not any(h[0] - batten / 2 < x < h[2] + batten / 2 for h in holes) for k, x in enumerate(stops)]
    return [x if f else None for x, f in zip(stops, free_)]


def _backs(m, stuff, shape, holes, boards, thick, cut, tint):
    """What a wall would hide: the boards from behind, and a strip along their tops."""
    from shop.colour import to_eye
    for strip, tone in boards:
        panel(m, stuff, strip, _touching(strip, holes), 0, cut, flip=True, upright=True, tint=tuple(to_eye(tone)))
    for (b, z), (a, y) in zip(shape, np.roll(shape, -1, 0)):
        if a < b - 1e-6:                                                     # an outline runs to the left along its top
            m.quads(stuff, [[(a, -thick, y), (b, -thick, z), (b, 0, z), (a, 0, y)]], tint=tint)


def _touching(strip, holes):
    """The openings a board runs into. One further along would only cut it into more pieces."""
    x0, x1 = strip[:, 0].min(), strip[:, 0].max()
    return [h for h in holes if h[0] < x1 - 1e-4 and h[2] > x0 + 1e-4]


def _plank(m, stuff, strip, holes, out, cut, tone, age, seam, hidden):
    from shop.colour import to_eye
    paint, mine = tuple(to_eye(tone)), _touching(strip, holes)
    panel(m, stuff, strip, mine, out, cut, upright=True, tint=paint)
    m.quads(stuff, _thickness(strip, mine, out, seam, hidden), tint=paint)
    x0, x1, z0, z1 = strip[:, 0].min(), strip[:, 0].max(), strip[:, 1].min(), strip[:, 1].max()
    if m.chance(age * .7):
        _upright_chips(m, strip, z0, z1, out, age, holes)


def _thickness(strip, holes, out, seam, hidden=(None, None)):
    """The narrow faces of an upright board: both sides, its foot, and its lower end over an opening. seam is how far the sides slant towards the next board, so that the
    joint ends in a groove and no daylight comes through it. A side hidden under a batten is left out, and the foot goes on to the batten's middle."""
    x0, x1, z0, z1 = strip[:, 0].min(), strip[:, 0].max(), strip[:, 1].min(), strip[:, 1].max()
    l, r = (x if h is None else h for x, h in zip((x0, x1), hidden))
    foot = _edge(strip, x0)[0], _edge(strip, x1)[0]          # on a slope one corner is higher than the other
    feet = [foot if a < z0 + .01 else (a + .002,) * 2 for a, _ in free(z0, z1, [(h[1], h[3]) for h in holes])]          # over an opening a hair up, out of the plane of its casing
    faces = [[(l, 0, a), (r, 0, b), (r, out, b), (l, out, a)] for a, b in feet]
    for x, way, under in ((x0, 1, hidden[0]), (x1, -1, hidden[1])):
        if under is None:
            faces += _side(strip, holes, out, seam, x, way)
    return faces


def _edge(strip, x):
    """How low and how high a board goes at one of its sides: under a slope one side is longer than the other."""
    z = strip[np.abs(strip[:, 0] - x) < 1e-6][:, 1]
    return z.min(), z.max()


def _side(strip, holes, out, seam, x, way):
    """One narrow side of a board."""
    beside = [(h[1], h[3]) for h in holes if h[0] - .001 < x < h[2] + .001]
    return [[(x - way * seam, 0, a), (x, out, a), (x, out, b), (x - way * seam, 0, b)][::way] for a, b in free(*_edge(strip, x), beside)]


def _upright_chips(m, strip, z0, z1, out, age, holes):
    """Paint lost from the foot of an upright board, no farther than that reaches on a slope."""
    x0, x1 = strip[:, 0].min(), strip[:, 0].max()
    top, left, right = min(z1, z0 + m.rnd(.4, 1.4) * (.5 + age)), _edge(strip, x0), _edge(strip, x1)
    for a, b in free(z0, top, [(h[1], h[3]) for h in holes if h[0] < x1 and h[2] > x0]):
        slide, fade = m.dice.uniform(0, 5, 2), np.array([1, 1, 0, 0]) * (.2 + age * m.rnd(0, .5)) + .46          # nothing at the top, or it ends in a line
        q = np.array([(x, out - .0015, np.clip(z, *ends)) for x, z, ends in ((x0, a, left), (x1, a, right), (x1, b, right), (x0, b, left))])
        if (q[2:, 2] - q[1::-1, 2]).max() > .002:
            m.quads("chips", [q], q[:, (2, 0)] + slide, fade=fade)


def _stripped(m, places, shape, x0, x1, y, holes):
    """What an upright board has lost where it crosses a patch the weather has got at: most in the middle of the patch, nothing at its ends."""
    (low, a), (foot, b) = (span(shape[:, ::-1], x) or (0, 0) for x in (x0, x1))
    for k, (x, z, wide, high) in enumerate(places):
        off = ((x0 + x1) / 2 - x) / wide
        if abs(off) < 1:
            r, c, slide = 1.4 * high * (1 - off * off) ** .5 * m.rnd(.7, 1.25), z + high * m.rnd(-.25, .25), m.dice.uniform(0, 5, 2)
            at = np.linspace(c - r, c + r, 6)
            gone = .45 + np.clip(2 * (1 - np.abs(at - c) / r), 0, 1) * m.dice.uniform(.2, .65, 6)
            inner = np.unique(np.clip(at, max(low, foot), max(low, foot, min(a, b))))          # as far as the wall goes
            for p, q in zip(inner, inner[1:]):
                _bare(m, x0, x1, free(p, q, [(h[1], h[3]) for h in holes if h[0] < x1 and h[2] > x0]), y - .0028 - .0012 * k, slide, lambda z: np.interp(z, at, gone))


def _bare(m, x0, x1, pieces, y, slide, gone):
    """Lost paint on pieces of an upright board, as much as gone says for each height."""
    for a, b in pieces:
        q = [(x0, y, a), (x1, y, a), (x1, y, b), (x0, y, b)]
        m.quads("chips", [q], np.array([(a, x0), (a, x1), (b, x1), (b, x0)]) + slide, fade=np.clip(gone(np.array([a, a, b, b])), 0, 1))


def _battens(m, shape, holes, stops, wide, thick, tint, stuff, cut, back):
    hide = "s" if back else "bs"                       # a fence shows their backs through its joints
    for x in stops:
        x = min(max(x, shape[:, 0].min() + wide / 2), shape[:, 0].max() - wide / 2)
        ends = span(shape[:, ::-1], x)
        for a, b in free(*ends, [(h[1], h[3]) for h in holes if h[0] - wide / 2 < x < h[2] + wide / 2]) if ends else ():
            beam(m, stuff, (x, -thick - .009, a), (x, -thick - .009, b), wide, .02, up=(0, -1, 0), bevel=.003, cut=cut, hide=hide, tint=tint, vary=.05)


def battened(m, outline, holes=(), tint="white", wide=.3, batten=.05, stuff="paint", age=.4, vary=.07, cut=1., spots=0):
    """Board and batten: wide upright boards with a strip over every joint. 28 triangles a board 3 m high, a third of planks(batten=.05), and evenly lit.

    Corners that lie under a batten would be taken for shaded and darken the whole board. So the boards end beside the battens, over a strip that closes the joint.
    The boards have no thickness: casings and corner boards cover their ends, the eaves or a rake their tops. spots: as in siding.
    """
    shape = np.asarray(outline, float)
    patch, age = _places(m, shape, spots), _sound(age, spots)
    (x0, z0), (x1, z1) = shape.min(0), shape.max(0)
    stops, near = _joints(shape, wide), batten / 2 + .02
    for a, b in zip(stops, stops[1:]):
        _sheet(m, stuff, shape, holes, a + near, b - near, -.014, cut, tint=tint, vary=vary)
        if m.chance(age * .6):
            _upright_chips(m, _between(shape, a + near, b - near), z0, z1, -.014, age, holes)
        _stripped(m, patch, shape, a + near, b - near, -.014, holes)
    for last, x, after in zip([x0, *stops], stops, [*stops[1:], x1]):
        for a, b in _halves(shape, max(x - near - .01, last), x, min(x + near + .01, after)):
            _sheet(m, stuff, shape, holes, a, b, -.012, cut * 1.6, tint=tint)
        _batten(m, stuff, shape, holes, min(max(x + _step(shape, x) * batten / 2, x0 + batten / 2), x1 - batten / 2), batten, tint=tint, vary=.05)
    foot = shape[shape[:, 1] < z0 + 1e-4][:, 0]          # what one sees from below, where a house stands on posts
    gaps = free(foot.min(), foot.max(), [(h[0], h[2]) for h in holes if h[1] < z0 + .01])
    m.quads(stuff, [[(a, 0, z0), (b, 0, z0), (b, -.014, z0), (a, -.014, z0)] for a, b in gaps], tint=tint)


def _halves(shape, a, x, b):
    """The strip from a to b under the joint at x; in two where the top may have a corner there."""
    return [(p, q) for p, q in ((a, x - 1e-5), (x + 1e-5, b)) if q > p] if not _convex(shape) else [(a, b)]


def _step(shape, x):
    """1 where the top of a wall goes up at x, -1 where it goes down: a batten there belongs to the higher side."""
    left, right = _height(shape, x - 1e-5), _height(shape, x + 1e-5)
    return 0 if _convex(shape) or abs(right - left) < .02 else np.sign(right - left)


def _sheet(m, stuff, shape, holes, a, b, y, cut, **look):
    """The part of a wall between a and b, clear of the openings."""
    if b - a > .002:
        strip = _between(shape, a, b)
        panel(m, stuff, strip, _touching(strip, holes), y, cut, upright=True, **look)


def _batten(m, stuff, shape, holes, x, wide, **look):
    ends = span(shape[:, ::-1], x) or (0, 0)
    for a, b in free(*ends, [(h[1] - .004, h[3] + .004) for h in holes if h[0] - wide / 2 < x < h[2] + wide / 2]):          # clear of the edge of a casing
        beam(m, stuff, (x, -.0225, a), (x, -.0225, b), wide, .017, up=(0, -1, 0), bevel=0, cut=1.6, hide="b", **look)


def render(m, outline, holes=(), tint="stucco", stuff="stucco", age=.4, cut=.7):
    """Stucco, render, brick, block or stone: one skin cut round the openings, with what has fallen off it."""
    panel(m, stuff, outline, holes, 0, cut, tint=tint)
    shape = np.asarray(outline, float)
    _remember(m, stuff, shape)
    (x0, z0), (x1, z1) = shape.min(0), shape.max(0)
    side = shape[np.abs(shape[:, 0] - x0) < 1e-6][:, 1].max()
    if stuff in ("stucco", "smooth") and age:
        patches(m, "spall", x0, x1, z0, z1 if len(shape) == 4 else side, age * .52, holes=holes, low=age * .45, big=1.)
    band(m, "splash", x0, x1, z0, .7, .55 + .4 * age, holes=holes)
    band(m, "streaks", x0, x1, side, min(1.6, (side - z0) * .6), .25 + .5 * age, holes=holes)


def _remember(m, stuff, shape):
    """Keeps how the picture lies on the wall just drawn, for what will fill a corner of it later."""
    pile, back = m.piles[stuff], np.linalg.inv(m.turned)
    if len(pile.p[-1]):
        x, _, z = back @ (pile.p[-1][0] - m.moved)
        m.__dict__.setdefault("skins", []).append((stuff, back, m.moved, pile.uv[-1][0] - (x, z), shape.min(0) - .02, shape.max(0) + .02))


def carried(m, stuff, p):
    """Picture coordinates that carry on those of the wall which points p lie in, if render has drawn one there; else their own x and z."""
    p = np.asarray(p, float)
    at = p @ m.turned.T + m.moved
    for kind, back, moved, slide, low, high in reversed(getattr(m, "skins", ())):
        q = (at - moved) @ back.T
        if kind == stuff and np.abs(q[:, 1]).max() < .01 and (q[:, (0, 2)] > low).all() and (q[:, (0, 2)] < high).all():
            return q[:, (0, 2)] + slide
    return p[:, (0, 2)]


def reveals(m, holes, deep=.12, stuff="paint", tint=None, sides="lrtb"):
    """The inner faces of openings, going back from the wall's face, and their backs for whoever looks into the wall or past its inner face. 8 triangles a side."""
    for x0, z0, x1, z1 in holes:
        faces = dict(l=[(x0, 0, z0), (x0, deep, z0), (x0, deep, z1), (x0, 0, z1)], r=[(x1, deep, z0), (x1, 0, z0), (x1, 0, z1), (x1, deep, z1)],
                     t=[(x0, 0, z1), (x0, deep, z1), (x1, deep, z1), (x1, 0, z1)], b=[(x0, 0, z0), (x1, 0, z0), (x1, deep, z0), (x0, deep, z0)])
        ring = lambda by, y: [(x0 - by, y, z0 - by), (x1 + by, y, z0 - by), (x1 + by, y, z1 + by), (x0 - by, y, z1 + by)]
        rings = ring(0, 0), ring(.00075, .001), ring(.00075, deep - .001), ring(0, deep)          # a back meets its face at both edges, and between them keeps clear of frames that stand in the face's plane or are let 1.5 mm and more into the wall
        backs = [[far[i], far[j], near[j], near[i]] for near, far in zip(rings, rings[1:]) for i, j in (dict(b=(0, 1), r=(1, 2), t=(2, 3), l=(3, 0))[s] for s in sides)]
        m.quads(stuff, [faces[s] for s in sides] + backs, tint=tint)


def corner(m, x, z0, z1, wide=.1, thick=.024, tint="white", age=.4, side=1):
    """A corner board on this wall's face, its outer edge at x. side 1 runs right from x, -1 runs left."""
    mid, y, more = x + side * (wide / 2 - thick * .5), -thick / 2 - .004, .002 - side * .001
    beam(m, "paint", (mid, y, z0 - more - .004), (mid, y, z1 + more), wide + thick, thick + .008, up=(0, -1, 0), bevel=.004, hide="b",
         cut=1.2 * (1 + (2 * more + .004) / (z1 - z0)), tint=tint)          # a hair longer than the boards, and than the one round the corner, so that no two ends share a plane
    a, b = sorted((x, x - side * thick))          # its back where it goes on past the wall: the lapped boards round the corner leave wedges open there
    m.quads("paint", [[(b, 0, z0 - more - .004), (a, 0, z0 - more - .004), (a, 0, z1 + more), (b, 0, z1 + more)]], tint=tint)
    if age:
        top = z0 + (z1 - z0) * m.rnd(.15, .4) * (.5 + age)
        face = -thick - .0095
        q = [(mid - wide / 2, face, z0), (mid + wide / 2, face, z0), (mid + wide / 2, face, top), (mid - wide / 2, face, top)]
        m.quads("chips", [q], np.array([(z0, 0), (z0, wide), (top, wide), (top, 0)]) + m.dice.uniform(0, 5, 2), fade=np.array([.5 + .35 * age] * 2 + [.48] * 2))

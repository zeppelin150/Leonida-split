"""Fewer stuffs and fewer faces for the same house. These shops stand by the hundred, and each stuff is one more thing to draw for every one of them. So whatever there
is little of, or what looks the same to begin with, is made of something the house has anyway, in the colour it had before. And what nobody can see is left out."""
import numpy as np

from shop.rays import Rays
from shop.stuffs import look as looks_of

from .shops_shell import BACK, DECK, FRONT, HALF, WALL

# what it was; what it becomes; how the colours of their two pictures differ; up to how many triangles it isn't worth a stuff of its own
LIKE = (
    ("iron", "steel", (1, 1, 1), 1e6), ("chrome", "brass", (1, 1, 1), 1e6), ("zinc", "duct", (1, 1, 1), 1e6), ("varnish", "dark", (1, 1, 1), 300),
    ("whitebrick", "block", (1, 1, 1), 20), ("rubber", "plastic", (.04, .04, .05), 1e6), ("cement", "concrete", (.5, .46, .39), 1e6), ("soil", "dark", (1.05, .76, .62), 200),
    ("dock", "paint", (.33, .3, .25), 180), ("bare", "paint", (.28, .27, .25), 240), ("ply", "paint", (.23, .13, .06), 90), ("marble", "stone", (1.08, 1.08, 1.09), 260),
    ("ashlar", "stone", (.57, .48, .39), 60), ("coral", "stone", (.54, .47, .33), 60), ("sand", "smooth", (.66, .53, .32), 200), ("terracotta", "smooth", (.31, .11, .06), 120),
    ("cinder", "concrete", (.33, .33, .33), 20), ("smooth", "paint", (1, 1, 1), 50), ("concrete", "stone", (1.09, 1.09, 1.1), 46), ("asphalt", "concrete", (.21, .2, .2), 60), ("thatch", "wicker", (.72, .8, .97), 140), ("thatch", "canvas", (.28, .22, .16), 70),
    ("rope", "wicker", (.55, .62, .64), 140), ("rope", "canvas", (.21, .17, .1), 60), ("water", "glass", (.5, .5, .5), 40), ("screen", "glass", (.06, .06, .07), 10),
    ("rust", "steel", (.163, .067, .044), 130), ("canvas", "smooth", (1, 1, 1), 80), ("felt", "concrete", (.5, .46, .39), 200), ("felt", "smooth", (.5, .46, .39), 200))
SCRAPS = (("rustspots", 90), ("atlas_signs_cut", 4))          # some specks of rust, two corners of a torn poster: nobody will miss them


def thrift(m, look):
    """Goes through a finished house. What its floors are made of stays, and so does what the look wants to keep."""
    for old, new, tone, most in LIKE:
        if old in m.piles and new in m.piles and old not in (look.paving, look.tiles, *look.keep) and _count(m, old) <= most:
            _move(m, old, new, np.array([*tone, 1.]))
    for name, few in SCRAPS:
        if name in m.piles and _count(m, name) <= few:
            del m.piles[name]
    unseen(m, look)


# faces that nobody can see ------------------------------------------------------------------------------------------------------

LOOKS, LONGEST, OFF = 32, 1.05, .0008          # how many ways a spot looks; faces longer than this stay in any case; how far before its face a spot lies
SHARE, WIDE = .004, .02                        # so many of a face's looks have to get away: a slit of a louvre lets through ten times that, a crack between two boards less.
                                               # For a face of more than WIDE / 2 square metres two are enough: where only its corner shows, one would see a hole
TURN = np.pi * (1 + 5 ** .5)                   # a step round the half dome that never comes back to the same place
GROUND = [(x, y, -.02) for x, y in ((-HALF - 1, BACK - 1), (HALF + 1, BACK - 1), (HALF + 1, WALL), (-HALF - 1, WALL))]          # or looks would get out through the bottom
STANDING = ([(x, y, z) for x in (-4.2, -2.1, 0, 2.1, 4.2) for y in (WALL + .9, FRONT - .7) for z in (1., 1.7)] +          # under the arcade
            [(far * np.cos(a), far * np.sin(a) + 1, 1.7) for far in (9.5, 14) for a in np.arange(0, 2 * np.pi, np.pi / 7)])          # and round the house
INSIDE = [(x, WALL - y, 1.6) for x in (-.4, 0, .4) for y in (.9, .5)]          # and in an open door, looking back
UPSTAIRS = dict(gallery=(-4, -2, 0, 2, 4), garden=(-4, -2, 0, 2, 4), closed=(-4, -2, 0, 2, 4), halved=(-4, -2))          # and on a gallery, if there is one


def unseen(m, look):
    """Takes out the ends of beams inside their posts, the backs of frames, what one basket hides of the next. A face stays if some of the looks from spots all
    over it get out into the open, or one meets the eye of somebody who stands under the arcade or near the house. The more it measures, the more spots are asked."""
    names = sorted(m.piles, key=_clear)          # dirt and glass come last: they hide nothing, but go with what they lie on
    whole = [m.piles[k].whole() for k in names]
    first, last = np.cumsum([0] + [len(w[0]) for w in whole]), np.cumsum([0] + [len(w[4]) for w in whole])
    p, t = np.concatenate([w[0] for w in whole]), np.concatenate([w[4] + f for w, f in zip(whole, first)])
    solid = t[:last[len(names) - sum(map(_clear, names))]]
    rays = Rays(np.concatenate([p, GROUND]), np.concatenate([solid, [(0, 1, 2), (0, 2, 3)] + first[-1]]))
    got = _free(rays, _eyes(look), p[t], np.repeat([bool(looks_of(k)["two"]) for k in names], np.diff(last)))
    for name, a, b in zip(names, last, last[1:]):
        _keep(m, name, got[a:b] > .999)


def _eyes(look):
    """Where people look from: under the arcade, round the house, on a gallery upstairs in the middle and at the wall, in the door of a bar."""
    above = [(x, WALL + out, DECK + 1.6) for x in UPSTAIRS.get(look.upper, ()) for out in (1.3, .4)]
    return np.array(STANDING + above + INSIDE * (look.trade in ("bar", "cafe")))


def _clear(name):
    """Whether one sees through a stuff, at least in places."""
    return bool(looks_of(name)["alpha"])


def _free(rays, eyes, corner, both):
    """For each face how much of what it takes to stay, 1 or more, it has got."""
    out = np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0])
    size = np.linalg.norm(out, axis=1)
    out /= np.maximum(size, 1e-12)[:, None]
    long = np.where(size > 1e-9, np.linalg.norm(corner - np.roll(corner, 1, 1), axis=2).max(1), -1)          # without any area it goes
    got = np.where(long > LONGEST, 1., 0.)
    for some, parts in (((long >= 0) & (long < .15), 3), ((long >= .15) & (long < .5), 6), (long >= .5, 8)):
        spots = _spots(parts)
        each = 1 / np.where(size > WIDE, 2, max(2, SHARE * LOOKS * len(spots)))
        _looked(rays, eyes, corner, out, got, some, spots, each), _looked(rays, eyes, corner, -out, got, some & both, spots, each)
    return got


def _spots(parts):
    """A net over a face, its corners and edges too, drawn in by a hair."""
    net = np.array([(i, j, parts - i - j) for i in range(parts + 1) for j in range(parts + 1 - i)]) / parts
    return net * .975 + .025 / 3


def _looked(rays, eyes, corner, out, got, some, spots, each):
    """Adds up in got how many looks get away from each of some faces, each of them worth each: 1 is as many as it takes, and there it stops asking."""
    for k, spot in enumerate(spots):
        up = (np.arange(LOOKS) + k * .618 % 1) / LOOKS          # every spot looks other ways than the last, or none would find the slits of a louvre
        turn = TURN * (up * LOOKS + k * .31)
        dome = np.stack([np.sqrt(1 - up ** 2) * np.cos(turn), np.sqrt(1 - up ** 2) * np.sin(turn), up], -1)
        rest = np.flatnonzero(some & (got < .999))
        way = out[rest]
        at, side = np.einsum("ijk,j->ik", corner[rest], spot) + way * OFF, np.cross(way, np.where(abs(way[:, 2:]) > .9, [[1., 0, 0]], [[0., 0, 1]]))
        side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
        every = dome[None, :, :1] * side[:, None] + dome[None, :, 1:2] * np.cross(way, side)[:, None] + dome[None, :, 2:] * way[:, None]
        got[rest] += np.isinf(rays.first(at, every)[0]).sum(1) * each[rest]
        if spot.min() > .01 and k % 3:          # people look for a corner that shows, and at some of the spots between: this is what takes the time
            continue
        to = eyes[None] - at[:, None]
        far = np.linalg.norm(to, axis=2)
        got[rest] += ((rays.first(at, to / far[..., None])[0] > far) & ((to * way[:, None]).sum(2) > .02 * far)).any(1)


def _keep(m, name, free):
    """Only the faces marked free, and the corners they need."""
    p, n, uv, c, t = m.piles[name].whole()
    used, t = np.unique(t[free], return_inverse=True)
    m.piles[name].p, m.piles[name].n, m.piles[name].uv, m.piles[name].c, m.piles[name].t = [p[used]], [n[used]], [uv[used]], [c[used]], [t.reshape(-1, 3)]
    m.piles[name].count = len(used)
    if hasattr(m, "made"):
        before = np.concatenate([[0], np.cumsum(free)])
        m.made[name], m.many[name] = [(int(before[first]), line) for first, line in m.made[name]], int(before[-1])


def _count(m, name):
    return sum(len(t) for t in m.piles[name].t)


def _move(m, old, new, tone):
    """All that is made of one stuff, made of another. made and many are the forge's own book of which line drew what, when it looks for faults."""
    had = _count(m, new)
    p, n, uv, c, t = m.piles.pop(old).whole()
    m.piles[new].add(p, n, uv, c * tone, t)
    if hasattr(m, "made"):
        m.made[new] = m.made[new] + [(had + first, line) for first, line in m.made.pop(old)]
        m.many[new] = had + m.many.pop(old)

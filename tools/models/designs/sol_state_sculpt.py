"""How the bronze man on the square and the stone woman on the Law Courts are modelled: every piece is a shape given by how far a point lies outside it, such shapes
are melted into each other or cut out of each other as a sculptor would do it in clay, and one thin skin is drawn round the whole piece.

People stand 1.83 m tall here, look to +y, and have their right hand at +x; whoever places them makes them larger.
"""
import numpy as np

from parts import bodies
from parts.bodies import noise, soft
from shop.colour import tint
from shop.mesh import unit


# clay --------------------------------------------------------------------------------------------------------------------------

def join(k, *ds):
    """Shapes melted together, the seams as wide as k."""
    d = ds[0]
    for e in ds[1:]:
        h = np.clip(.5 + .5 * (e - d) / k, 0, 1)
        d = e + (d - e) * h - k * h * (1 - h)
    return d


def cut(d, e, k=.004):
    """What is left of a shape when another is pressed into it."""
    return -join(k, -d, e)


def ball(q, at, r):
    """An egg: its middle and its three half widths."""
    v, r = q - np.asarray(at, float), np.broadcast_to(np.asarray(r, float), 3)
    return (np.linalg.norm(v / r, axis=1) - 1) * r.min()


def stick(q, a, b, ra, rb=None):
    """A round stick from a to b, as thick as said at either end."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(q - a - t[:, None] * (b - a), axis=1) - (ra + (((rb if rb is not None else ra) - ra) * t))


def chain(q, points, rs, k=.01):
    """Sticks end to end: a limb, a finger, a lock of hair."""
    return join(k, *[stick(q, a, b, r, s) for a, b, r, s in zip(points, points[1:], rs, rs[1:])])


def block(q, lo, hi, r=.003):
    """A box with edges rounded by r."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    v = np.abs(q - (lo + hi) / 2) - (hi - lo) / 2 + r
    return np.linalg.norm(np.maximum(v, 0), axis=1) + np.minimum(v.max(1), 0) - r


def flip(q, s):
    """The points as they lie in a shape made for the right side, if s is -1."""
    return q * (s, 1, 1)


CAST = 5          # finished pieces are kept in a store that only knows the file of whoever asked for them: raise this when a shape in this file changes


# a skin --------------------------------------------------------------------------------------------------------------------------

def skin(far, low, high, step, count, coat, care=None):
    """A thin skin round a shape inside a box: points, normals, colours, triangles. coat(p, n, hollow) gives linear colours; hollow is 1 deep in a fold."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    inside = lambda q: np.maximum(far(q), block(q, low + 2 * step, high - 2 * step, 0))
    p, t = parted(*bodies._wrapped(inside, low, high, step))
    p, n = bodies.onto(p, inside)
    c = np.clip(coat(p, n, hollow(far, p, n)), 0, 1) ** (1 / 2.2)
    x, t = bodies.thinned(np.concatenate([p, c * .03], 1), t, count, np.ones(len(p)) if care is None else care(p))
    p = x[:, :3]
    return p, faced(p, bodies.onto(p, inside, 2)[1], t), np.clip(x[:, 3:] / .03, 0, 1) ** 2.2, t


def faced(p, n, t):
    """In a sharp fold a thinned triangle may face away from what the shape says at its corners, and is then lit as if inside out. There the triangles have the say."""
    flat = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    bad = np.unique(t[(flat * n[t].sum(1)).sum(1) < 0])
    sums = np.zeros_like(p)
    for k in range(3):
        np.add.at(sums, t[:, k], flat)
    n = n.copy()
    n[bad] = sums[bad] / np.maximum(np.linalg.norm(sums[bad], axis=1, keepdims=True), 1e-12)
    return n


def parted(p, t):
    """Where two sheets of cloth run through the same cell of the grid they share a corner, and thinning such a skin fails. Here every triangle gets one partner across
    each of its edges, and every ring of partners round a corner a corner of its own."""
    a, b = t[:, [0, 1, 2]].T.ravel(), t[:, [1, 2, 0]].T.ravel()          # edge k of triangle f is number k * len(t) + f
    there, back = np.lexsort((b, a)), np.lexsort((a, b))
    f, n = np.arange(len(a)) % len(t), len(t)
    k = np.arange(len(a)) // n
    one, two = there, back
    ends = np.concatenate([[one, ((k[two] + 1) % 3) * n + f[two]], [((k[one] + 1) % 3) * n + f[one], two]], 1)
    ring = np.arange(3 * n)
    while True:
        low = ring.copy()
        np.minimum.at(low, ends[0], ring[ends[1]]), np.minimum.at(low, ends[1], ring[ends[0]])
        low = low[low]
        if (low == ring).all():
            break
        ring = low
    first, number = np.unique(ring, return_inverse=True)
    return p[a[first]], number.reshape(3, n).T


def hollow(far, p, n, reach=.03):
    return np.clip(1 - far(p + n * reach) / reach, 0, 1)


def bronze(p, n, deep):
    """A hundred and forty years of rain on bronze: brown where the wet doesn't stay, green where it lies and where it has run down."""
    run = noise(p * (1, 1, .12), .11, 2.) + .6 * noise(p * (1, 1, .2), .05, 5.)
    wet = .42 + .3 * soft(n[:, 2], -.3, .8) + .15 * deep + .3 * run + .12 * noise(p, .5, 1.)
    c = bodies.mix(tint("#5a4c38") * np.ones((len(p), 1)), tint("#6fa08f"), soft(wet, .1, .5))
    c = bodies.mix(c, tint("#b3d2c0"), .8 * soft(wet, .55, 1.1))
    return c * (1 - .62 * deep)[:, None]


def gulls(p, n, deep):
    """The same bronze where birds sit: white on top, and white runs down from there."""
    top = soft(n[:, 2], .45, .9) * soft(noise(p, .09, 4.) + .5 * noise(p, .035, 1.), -.1, .35) * soft(p[:, 2], .06, .1)
    run = soft(noise(p * (1, 1, .06), .035, 7.), .55, .75) * soft(p[:, 2], -.02, .07) * .8
    return bodies.mix(bronze(p, n, deep), tint("#dedccf"), np.maximum(top, run))


def limestone(p, n, deep):
    """Soft pale stone: black where it is sheltered from the rain, washed white where it isn't."""
    soot = .75 * deep + .5 * soft(-n[:, 2], 0, .7) + .25 * noise(p * (1, 1, .2), .12, 3.)
    return bodies.mix(tint("#efe9da") * np.ones((len(p), 1)), tint("#8a8474"), soft(soot, .2, 1.1))


def put(m, stuff, skin_):
    bodies.put(m, stuff, skin_)


# heads and hands -------------------------------------------------------------------------------------------------------------------

def face(q):
    """A head about its middle, without hair: a strong brow, eyes set deep under it, a straight nose, a closed mouth, a jaw with corners."""
    a = np.abs(q * (1, 0, 0)) + q * (0, 1, 1)          # both sides are the same
    d = join(.03, ball(q, (0, -.012, .035), (.074, .094, .088)), ball(q, (0, .022, -.045), (.053, .064, .068)), stick(q, (0, -.02, -.05), (0, -.035, -.18), .05, .056))
    d = join(.018, d, ball(q, (0, .046, -.03), (.034, .044, .055)), ball(a, (.044, .05, -.017), (.021, .022, .017)), chain(a, ((.056, .0, -.055), (.043, .04, -.086), (.007, .074, -.097)), (.013, .013, .014), .01))
    d = join(.006, _eyes(d, a), _nose(q, a))
    d = join(.004, d, chain(a, ((.003, .0885, -.0505), (.021, .0785, -.0565)), (.0052, .0028)), chain(a, ((0, .0865, -.0635), (.016, .0795, -.0615)), (.0062, .0036)))
    d = cut(cut(d, chain(a, ((0, .0955, -.0565), (.0245, .081, -.0585)), (.003, .002)), .002), ball(q, (0, .096, -.077), (.018, .009, .0055)), .007)
    return join(.005, d, cut(ball(a, (.077, -.006, -.004), (.011, .02, .031)), ball(a, (.087, .0, -.002), (.008, .011, .018)), .005))


def _eyes(d, a):
    """Hollows pressed into the skull under the ridge of the brows, a ball in each and lids over it."""
    d = cut(d, ball(a, (.032, .079, .004), (.021, .0185, .0135)), .01)
    d = join(.008, d, chain(a, ((.009, .0795, .024), (.034, .0735, .0305), (.057, .053, .021)), (.0085, .0082, .006)))
    lids = chain(a, ((.014, .066, .0045), (.031, .0705, .0125), (.047, .0595, .005)), (.003, .0036, .003)), chain(a, ((.014, .0655, -.0005), (.031, .0672, -.0085), (.045, .0585, -.003)), (.0024, .0028, .0024))
    return join(.0025, d, ball(a, (.0305, .0565, .002), .0132), *lids)


def _nose(q, a):
    d = join(.007, chain(q, ((0, .077, .022), (0, .0885, .0), (0, .101, -.0215)), (.0085, .0088, .0108)), ball(a, (.0125, .0895, -.027), (.0085, .011, .0078)))
    return cut(d, ball(a, (.0075, .096, -.0365), (.004, .006, .004)), .002)


def hand(q, curl, spread=.0, wide=1.):
    """A hand from its wrist at 0, its fingers along +y, its palm down, its thumb at -x. curl has four numbers, 0 for a straight finger and 1 for one in the palm."""
    d = join(.014, stick(q, (0, -.03, 0), (0, .01, 0), .024, .027), ball(q, (0, .045, 0), (.041, .052, .018)), ball(q, (-.026, .03, -.008), (.019, .034, .016)))
    for k, c in enumerate(curl):
        x = (-.029 + .0195 * k) * wide
        at, way, pts = np.array([x, .084 - .006 * abs(k - 1), 0.]), np.radians(-12 * (k == 0) * spread + 9 * (k - 1.2) * spread), []
        for j, long in enumerate((.044, .027, .021)):
            tip = np.radians(12 + 88 * c * (j + 1) * (.6 if j else .75))
            pts.append(at.copy())
            at = at + long * (1. if k != 3 else .8) * np.array([np.sin(way) * np.cos(tip), np.cos(way) * np.cos(tip), -np.sin(tip)])
        d = join(.006, d, chain(q, [*pts, at], (.0102, .0092, .0085, .007), .003))
    return join(.008, d, chain(q, ((-.03, .03, -.01), (-.052, .06, -.018), (-.056, .09, -.02 - .02 * min(curl))), (.014, .011, .0085), .004))


def turned(q, at, along, up):
    """The points as a hand sees them whose wrist is at a place, its fingers along one way and the back of it up another."""
    y = unit(np.asarray(along, float))
    z = unit(np.asarray(up, float) - np.dot(up, y) * y)
    return (q - np.asarray(at, float)) @ np.stack([np.cross(y, z), y, z], -1)

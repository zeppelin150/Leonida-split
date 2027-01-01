"""Plants with body: bushes, hedges, climbers, palms, bananas and spiky things, the green that belongs to a building.

Leaves are cards cut out of one picture; CELLS in pictures/foliage.py says what there is. The corners of a card do not face the way the card
does but outwards from the middle of the plant, so that a bush takes the light like one round thing, and they are darker further in. Every
plant stands at the frame's origin. plain=True gives a light form for models with many copies. Pots, beds and weeds are in gardens.py.
"""
import numpy as np

from parts import porch
from parts.leaves import UP, _net, _ring, blooms, bow, cards, cell, stalk  # noqa: F401 (all of them are asked for here by others too)
from parts.names import Names
from shop.mesh import net_normals, unit


# bushes and hedges --------------------------------------------------------------------------------------------

BUSHES = Names("bushes", {                                                     # cell, length of a spray, how wild, flowers and how many to a square metre
    "buttonwood": ("button", .34, .5), "twiggy": ("twiggy", .4, .9), "ficus": ("glossy", .36, .4), "hibiscus": ("hibiscus", .4, .7, "redflower pinkflower yellowflower", 6),
    "croton": ("croton", .42, .5), "seagrape": ("seagrape", .5, .5), "oleander": ("oleander", .46, 1.), "ixora": ("glossy", .32, .3, "ixora", 16),
    "jasmine": ("button", .34, .6, "whitehead", 10), "schefflera": ("schefflera", .46, .6), "periwinkle": ("periwinkle", .34, .4), "ivy": ("ivy", .36, .5),
    "magenta": ("magenta", .38, 1.), "pink": ("pink", .38, 1.), "orange": ("orange", .38, 1.), "white": ("white", .38, 1.),
})
BRACTS = ("magenta", "pink", "orange", "white")


def _heaps(m, wide, deep, high):
    """A bush's outline: round heaps grown into each other, each as x, y, z and radius. Every third one sits on the ground, the first on top."""
    small, out = min(wide, deep, high * 1.1), []
    for k in range(int(np.clip(8 * wide * deep / small ** 2 * max(1, .85 * high / small), 8, 20))):
        r = small * (.34 if k == 0 else m.rnd(.2, .31))
        a, far = k * 2.4 + m.rnd(-.4, .4), m.rnd(.8, 1.08) * (k > 0)
        z = high - r if k == 0 else r * .7 if k % 3 == 1 else m.rnd(r * 1.4, high - r * 1.15)
        slim = 1. if k % 3 == 1 else 1.1 - .35 * z / high                                        # drawn in a little towards the top
        out.append(((wide / 2 - r) * far * slim * np.cos(a), (deep / 2 - r) * far * slim * np.sin(a), z, r))
    return np.array(out)


def _shell(m, heaps, each, wall, low, back):
    """Spots spread evenly over the outside of some heaps, each to hold about that many square metres: place, way out, and its heap's middle.

    wall leaves out what would be inside a wall, in the wall's own frame; low is where the ground is; back is how far round to +y to go.
    """
    r = heaps[:, 3]
    k = m.dice.choice(len(heaps), 2400, p=r ** 2 / (r ** 2).sum())
    d = unit(m.dice.normal(0, 1, (2400, 3)))
    p = heaps[k, :3] + d * r[k, None]
    free = (np.linalg.norm(p[:, None] - heaps[None, :, :3], axis=-1) > r * .9).all(1) & (p[:, 2] > low + .05) & (d[:, 2] > -.5) & (d[:, 1] < back)
    if wall:
        free &= p[:, 1] < -.03
    area = 4 * np.pi * (r ** 2).sum() * free.mean()
    p, d, c = p[free], d[free], heaps[k, :3][free]
    near, take, at = np.full(len(p), np.inf), [], 0
    for _ in range(min(len(p), max(4, int(area / each)))):                                     # always the spot farthest from all those taken
        take.append(at)
        near = np.minimum(near, ((p - p[at]) ** 2).sum(1))
        at = int(near.argmax())
    return p[take], d[take], c[take], area


def _gloom(heaps, high=None, dark=.42):
    """How light a leaf is by where it is: dark deep inside, and near the ground if high says how tall the plant is."""
    def tone(p):
        far = (np.linalg.norm(p[..., None, :] - heaps[:, :3], axis=-1) / heaps[:, 3]).min(-1)
        return (dark + (1 - dark) * np.clip((far - .35) / .75, 0, 1) ** 1.2) * (.72 + .28 * np.clip(p[..., 2] / high, 0, 1) if high else 1.)
    return tone


def bush(m, kind="buttonwood", wide=1.1, high=1., deep=None, flowers=None, wild=None, against=False, plain=False, tint=None, green=0.):
    """A bush with stems inside, lumps outside and shoots growing out of it; BUSHES has the kinds. wild is how many shoots, 0 for a clipped one.
    against is for one that stands close to a wall on its +y side: nothing grows there, which saves a quarter. tint: red, green and blue from 0 to 1, what
    the sun or the dust leaves of its colour. green: the share of leafy sprays in one that is all flowers (magenta, pink, orange, white). 500 to 1,200
    triangles for one a metre wide, about 120 if plain. A plain one is a round clump for a bed or the distance: one that stands by itself is
    plants_more.shrub, 250 to 350 triangles and 90 to 140 if plain.
    """
    name, long, free, bloom, many = (*BUSHES[kind], None, 9)[:5]
    bloom, deep = flowers or bloom, deep or wide * .9
    long *= np.clip(min(wide, deep, high) / .9, .8, 1.25) * (1.25 if plain else 1)               # leaves stay near their own size on a small one
    heaps = _heaps(m, wide, deep, high)
    p, d, c, area = _clothe(m, {name: 1 - green, "vine": green}, heaps, long, free if wild is None else wild, _gloom(heaps, high), plain, back=.35 if against else 2., tint=tint)
    if not plain:
        _stems(m, heaps, high)
    if bloom:
        _flowers(m, bloom.split(), p, d, c, int(area * many * (.5 if plain else 1)), plain)


def _stems(m, heaps, high):
    """A woody stem from the foot of a bush to each of its heaps."""
    for x, y, z, _ in heaps:
        stalk(m, "bark", bow((x * .1 + m.rnd(-.03, .03), y * .1 + m.rnd(-.03, .03), -.05), (x, y, z), -.1, 4), .009 + .014 * high, seg=4, tone=.8)


def _clothe(m, names, heaps, long, wild, tone, plain=False, wall=False, hang=.5, low=0., back=2., along=None, tint=None):
    """Covers heaps with sprays long metres long: a layer lying on them, a darker one inside and shoots standing out. names gives each cell its share.
    along: which way a path runs at each heap. A big spray that looked that way would be seen on edge from either side, so in the light form all look past it."""
    p, d, c, area = _shell(m, heaps, long ** 2 / (2.7 if plain else 3.), wall, low, back)
    if thin := plain and along is not None:
        way = along[((c[:, None] - heaps[:, :3]) ** 2).sum(-1).argmin(1)]
        d = unit(d - .9 * way * (d * way).sum(1, keepdims=True))
    which = m.dice.choice(len(names), len(p), p=list(names.values()))
    for k, name in enumerate(names):
        mine = which == k
        if mine.any():
            _skin(m, name, p[mine], d[mine], c[mine], long, tone, plain, wall, low, thin, tint)
            if not plain:
                _shoots(m, name, p[mine], d[mine], c[mine], long, wild, tone, hang, wall, tint)
    return p, d, c, area


def _skin(m, name, p, d, c, long, tone, plain, wall, low, thin=False, tint=None):
    """Sprays lying on a heap, growing up and outwards, and behind them some big dark ones to look into."""
    count, loose = len(p), .55 if plain else 1.                                                # the few big cards of a light one lie closer
    way = unit(.5 * d + .55 * (UP - d * d[:, 2:]) + m.dice.normal(0, .5 * loose, d.shape))
    way[:, 2] = np.where(p[:, 2] < low + long * .7, np.abs(way[:, 2]) + .1, way[:, 2])         # nothing grows into the ground
    size = long * m.dice.uniform(.75, 1.15, count)
    root = p - way * size[:, None] * .6
    root[:, 2] = np.maximum(root[:, 2], low + .01)
    face = (d * .7 + (0, -.75, .2) if wall else d) + m.dice.normal(0, .3 * loose, d.shape)             # on a wall all are seen from one side
    droop, fold = m.dice.uniform(.1, .6, count), -m.dice.uniform(.3, .7, count)
    if plain:
        lay = dict(droop=droop, fold=fold) if thin else dict(droop=droop, both=not wall)
    elif wall or name in BRACTS:                                                               # bent both ways like a cushion, or it looks like crumpled paper
        lay = dict(droop=droop + .5, fold=fold, rows=2)
    else:
        lay = dict(droop=droop, fold=fold, both=True)
    cards(m, name, root, way, face, size, tone=tone, centre=c, tint=tint, **lay)
    few, big = m.dice.choice(count, (count + 2) // 3, replace=False), long * (1.4 if plain else 1.15)
    root = c[few] + d[few] * .1 * long - UP * big * .4
    root[:, 2] = np.maximum(root[:, 2], low + .01)
    cards(m, name, root, unit(d[few] * .4 + UP), d[few], big, tone=tone, centre=c[few], tint=tint)


def _shoots(m, name, p, d, c, long, wild, tone, hang, wall, tint=None):
    """Young growth standing out all over, most of it upwards, so that the outline is never smooth. Two cards crossed make one shoot.
    Bracts, and whatever grows on a wall, take one that looks outwards and is bent like a cushion: on edge their flowers would run together."""
    k = np.flatnonzero(m.dice.random(len(p)) < wild * (.14 + .28 * d[:, 2].clip(0)))
    if not len(k):
        return
    way = unit(d[k] * .7 + UP * .7 + m.dice.normal(0, .25, (len(k), 3)))
    size, droop = long * m.dice.uniform(.8, 1.25, len(k)) * (1 + .25 * hang * (hang > .6)), hang * m.dice.uniform(.4, 1.6, len(k))
    face = np.cross(way, np.cross(UP, way + 1e-6)) * (-1 if hang > .6 else 1) + m.dice.normal(0, .5, way.shape)
    face = np.array([0, -1., .25]) + .35 * m.dice.normal(0, 1, way.shape) if wall else face
    face = unit(face - way * (face * way).sum(1, keepdims=True))
    look = dict(rows=2, tone=tone, rise=(.8, 1.), centre=c[k], bent=.5, tint=tint)
    root = p[k] - way * size[:, None] * .42
    if wall or name in BRACTS:
        return cards(m, name, root, way, face, size, droop=droop, fold=-.6, **look)
    for side, wide in ((face, .95), (np.cross(way, face), .8)):
        cards(m, name, root, way, side, size, wide=size * wide, droop=droop * (wide > .9), both=True, **look)


def _flowers(m, names, p, d, c, count, plain, size=.12):
    """Flowers on the outside of a bush, most of them where the sun gets at them: heads are domes and single ones funnels, or all flat if plain."""
    order = np.argsort(m.dice.uniform(0, 1, len(p)) - .5 * d[:, 2])
    k = np.resize(order, count)
    at = p[k] + d[k] * m.dice.uniform(0, .05, (count, 1)) + m.dice.normal(0, .07, (count, 3)) * (np.arange(count) >= len(p))[:, None]
    for j, name in enumerate(names):
        mine = np.arange(count) % len(names) == j
        long, face = size * m.dice.uniform(.8, 1.15, mine.sum()), d[k][mine] + (0, 0, .3) + m.dice.normal(0, .25, (mine.sum(), 3))
        if plain:
            way = np.cross(face, m.dice.normal(0, 1, face.shape))
            cards(m, name, at[mine] - unit(way) * long[:, None] / 2, way, face, long, centre=c[k][mine], bent=.4)
        else:
            blooms(m, name, at[mine], face, long * .53, .5 if name in ("ixora", "whitehead", "redhead") else -.4)


def hedge(m, a=(-1.5, 0), b=(1.5, 0), high=1., deep=.6, kind="glossy", plain=False):
    """A clipped hedge from a to b in plan: a soft-edged block of leaves with sprays breaking its edges and standing out of its faces. About 480 triangles a
    metre, 120 if plain."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long = float(np.linalg.norm(b - a))
    edge = np.array([(.5, 0), (.5, .12), (.5, .5), (.49, .88), (.44, .97), (.38, 1), (0, 1.01), (-.38, 1), (-.44, .97), (-.49, .88), (-.5, .5), (-.5, .12), (-.5, 0)]) * (deep, high)
    round_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))])
    lip, near = min(.03, long * .1), min(.15, long * .4)
    xs = np.concatenate([[0, lip], np.linspace(near, long - near, max(2, int(long / (1.2 if plain else .4)) + 1)), [long - lip, long]])
    draw = np.where((xs < lip / 3) | (xs > long - lip / 3), .94, 1.)[:, None]
    with m.at(a[0], a[1], 0, turn=np.degrees(np.arctan2(*(b - a)[::-1]))):
        p = np.stack([np.repeat(xs[:, None], len(edge), 1), edge[None, :, 0] * draw, edge[None, :, 1] * (.5 + draw / 2)], -1)
        n = net_normals(p)
        n[0], n[-1] = unit(n[0] + (-.8, 0, 0)), unit(n[-1] + (.8, 0, 0))
        p = p + n * m.dice.normal(0, .012, p.shape[:2])[..., None]
        light = lambda q: np.repeat((.62 + .38 * np.clip(q[..., 2] / high, 0, 1) ** .7).reshape(-1, 1), 3, 1)
        m.grid("leaves", p, n, np.stack(np.broadcast_arrays(xs[:, None], round_[None]), -1), tint=light(p))
        for end, out in ((p[0][::-1], -1.), (p[-1], 1.)):
            end = np.concatenate([[(end[0] + end[-1]) / 2], end])                               # from the middle of its foot: from a corner it would be slivers
            fan = np.array([(0, k, k + 1) for k in range(1, len(end) - 1)])
            m.put("leaves", end, fan, np.repeat([[out, 0, 0]], len(end), 0), end[:, 1:] + .37, tint=light(end))
        _trim(m, kind, long, deep, high, plain)
        kept = m.dice.bit_generator.state
        _coat(m, kind, long, deep, high, plain)
        m.dice.bit_generator.state = kept                                                       # what a model draws after a hedge stays as it was


PUSHED = np.array([(0, 1, 0), (0, 0, 1), (1, 0, 0), (0, 1, 1), (1, 1, 0), (1, 0, 1), (0, 1, -1), (1, 0, -1)])   # the sides of a block its sprays stand on


def _trim(m, kind, long, deep, high, plain):
    """Sprays growing out of a hedge: some all over its faces, more along its edges, its corners and its foot."""
    box, edge = np.array([long, deep, high]), np.abs(PUSHED).sum(1) > 1
    odds = np.prod(np.where(PUSHED, 1, box), 1) * 2. ** np.abs(PUSHED[:, :2]).sum(1)
    which = m.dice.choice(len(PUSHED), int(long * (6 if plain else 46) + 8), p=odds / odds.sum())
    push, side = PUSHED[which], m.dice.uniform(-1, 1, (len(which), 3))
    sign = np.where(push == 0, 0, np.sign(side) * (1, 1, 0) + push * (0, 0, 1))
    spot, out = np.where(push == 0, side * .97, sign * (.985, .97, .95)), unit(sign * (1, 1, .6) + (0, 0, .12))
    way = unit(out * .7 + UP * .8 + m.dice.normal(0, .35, out.shape))
    size = m.dice.uniform(.11, .19, len(which)) * (1.5 if plain else 1)
    at = spot * box / 2 + (long / 2, 0, high / 2) - way * size[:, None] * .5
    at[:, 2] = np.maximum(at[:, 2], .004)
    face, tone = out + m.dice.normal(0, .45, out.shape), .8 + .2 * np.clip(at[:, 2] / high, 0, 1)
    for mine, both in ((edge[which], not plain), (~edge[which], False)):                       # only those on an edge are ever seen from behind
        cards(m, kind, at[mine], way[mine], face[mine], size[mine], fold=.3, tone=tone[mine], rise=(.6, 1), centre=(at - out * .3)[mine], bent=.6,
              part=(.42, 1), both=both)                                                        # only the tip of a spray, so that its leaves are as big as the hedge's


def _coat(m, kind, long, deep, high, plain):
    """Whole sprays lying against the faces of a hedge with their tips standing out. Without them the leaves in its picture look painted on from close by."""
    x, y = np.eye(3)[:2]
    for out, up, wide, tall in ((-y, UP, long, high), (y, UP, long, high), (UP, y, long, deep), (-x, UP, deep, high), (x, UP, deep, high)):
        size = min(.42 if plain else .36, .8 * wide, .8 * tall) * m.dice.uniform(.8, 1.1, max(1, round(wide * tall * (5 if plain else 8))))
        k, a = np.arange(len(size)) + m.rnd(0, 99), m.dice.normal(0, .6, len(size)) + (out is UP) * np.pi * (m.dice.random(len(size)) < .5)
        u, v = ((np.outer(k, (.75488, .56984)) % 1) * (wide - .5 * size.max(), tall - .9 * size.max()) + (.25 * size.max(), .5 * size.max())).T     # spread evenly
        along = np.cos(a)[:, None] * up + np.sin(a)[:, None] * np.cross(up, out)
        middle = (long / 2, 0, high / 2) + out * (.985 * np.abs(out @ (long, deep, high)) / 2) + (u - wide / 2)[:, None] * np.cross(up, out) + (v - tall / 2)[:, None] * up
        root = middle - along * size[:, None] / 2
        root[:, 2] = np.maximum(root[:, 2], .004)
        cards(m, kind, root, along + out * .2, out + up * .2 + m.dice.normal(0, .25, root.shape), size, tone=.78 + .22 * np.clip(middle[:, 2] / high, 0, 1),
              rise=(.55, 1), centre=middle - out * .5, bent=.5)


# climbers -----------------------------------------------------------------------------------------------------

def _even(path, step=.12):
    """A path with points at even steps, and the way it heads at each."""
    q = np.asarray(path, float)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    at = np.linspace(0, run[-1], max(3, int(run[-1] / step) + 1))
    p = np.stack([np.interp(at, run, q[:, c]) for c in range(3)], -1)
    soft = p.copy()
    soft[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    return soft, unit(np.gradient(soft, axis=0)), run[-1]


def bougainvillea(m, path=None, wall=None, colour="magenta", thick=.3, hang=1.2, green=.25, foot=True, plain=False, fade=0.):
    """A sweep of bougainvillea along a path of points (up a post, along a rail, over an arch), or over part of a wall.
    wall is (x0, z0, x1, z1) in the wall's own frame, where outside is -y: it climbs from the ground at the left and spreads along the top;
    swap x0 and x1 to start at the right. hang is how far its shoots arch over, green the share of leafy ones. foot=False leaves out the
    trunk, for one that starts on a balcony. fade: how much it thins out towards the far end of a wall, where else it stops with a full edge; .8 is a lot.
    About 2,200 triangles for a sweep three metres wide, 300 if plain.
    """
    against = path is None
    canes, heaps, along = _on_wall(m, wall or (0., 0., 3., 2.6), thick, fade) if against else ([np.asarray(path, float)], *_beads(m, path, thick, .12 if foot else 0))
    if foot:
        _canes(m, canes, 4 if plain else 5)
    _clothe(m, {colour: 1 - green, "vine": green}, heaps, .48 if plain else .29, 1.3 - .4 * against, _gloom(heaps), plain, against, hang,
            float(min(run[0][2] for run in canes)), .4 if against else 2., along)


def _canes(m, canes, seg):
    """The bare wood of a climber, the first cane twice as thick as the rest."""
    for k, run in enumerate(canes):
        stalk(m, "bark", _even(run + m.dice.normal(0, .012, run.shape), .4)[0], .03 if k == 0 else .016, .35, seg, .85)


def _beads(m, path, thick, bare):
    """Heaps strung along a path, smaller towards its end, and which way it runs at each. bare is the share of it that has no leaves, at the start."""
    line, way, _ = _even(path, thick * .9)
    share = np.linspace(0, 1, len(line))
    r = thick * m.dice.uniform(.62, 1.2, len(line)) * (1 - .3 * share ** 3)
    return np.column_stack([line + m.dice.normal(0, .25 * thick, line.shape), r])[share >= bare], way[share >= bare]


def _on_wall(m, wall, thick, fade=0.):
    """One on a wall: its canes, and heaps that lie thick along the top, hang lower here and there and thin out towards the far end."""
    x0, z0, x1, z1 = wall
    wide, tall, first = x1 - x0, z1 - z0, m.rnd(0, 6)
    place = lambda across, up, out=-.08: (x0 + wide * across, out, z0 + tall * up)
    main = np.array([place(.06, 0), place(.05, .35), place(.1, .68), place(.24, .84)])
    canes = [main] + [np.array([main[1] + (main[2] - main[1]) * m.rnd(), place(far * .5, up - .12), place(far, up + .17 * fade)]) for far, up in ((.42, .7), (.72, .78))]
    heaps = []
    for t in np.linspace(.04, .96, max(3, int(abs(wide) / thick / 1.05))):
        low = tall * np.clip(.38 + .13 * np.sin(t * 8 + first) + .1 * np.sin(t * 19 + 2 * first) - .16 * t, .1, .7)
        low *= 1 - fade * t
        z = z1 - thick * m.rnd(.1, .6)
        while z > z1 - low - .05:
            r = thick * m.rnd(.66, 1.15) * (1 - .5 * fade * t ** 3)
            heaps.append((x0 + wide * t + m.rnd(-.35, .35) * thick, -r * m.rnd(.15, .5), z, r))
            z -= thick * m.rnd(.85, 1.25)
    return canes, np.array(heaps), None


def climber(m, wide=1.2, high=2.2, kind="ivy", cover=.85, thick=.1, lattice=None, plain=False, green=0., foot=None):
    """A climber on a lattice or wall, in the wall's own frame: x from 0 to wide, outside is -y, growing up from z = 0.
    kind: ivy, vine, or a colour of bougainvillea. cover is how much of the area it has taken. lattice is the paint of one to draw behind it. green: the
    share of leafy sprays among coloured ones. foot, from 0 to 1 across: it fans out from one root there; None for one that comes up all along the wall.
    About 250 triangles a square metre, 55 if plain: then every spray hangs on a flat twig.
    """
    if lattice:
        porch.lattice(m, 0, .05, wide, high, lattice, y=-.02, frame=True)
        with m.at(0, -.045, 0):
            return climber(m, wide, high, kind, cover, thick, None, plain, green, foot)
    long, root = .34 * (1.4 if plain else 1), None if foot is None else wide * foot
    x, z, out, far = _taken(m, wide, high, cover, thick, plain, root)
    count = len(x)
    way = unit(np.stack([m.dice.normal(0, .55, count), -m.dice.uniform(.1, .5, count), np.ones(count)], -1))
    size = long * m.dice.uniform(.7, 1.15, count) * (1 - .25 * far)
    at = np.stack([np.clip(x, .05, wide - .05), -.02 - out, z], -1) - way * size[:, None] * .5
    at[:, 1], at[:, 2] = np.minimum(at[:, 1], -.015), np.maximum(at[:, 2], .01)
    face = np.stack([m.dice.normal(0, .35, count), -np.ones(count), m.dice.uniform(-.1, .5, count)], -1)
    droop, tone = m.dice.uniform(-.2, .5, count), (.5 + .5 * np.clip(out / thick * 1.5, 0, 1)) * (.78 + .22 * far)
    leafy, middle = np.arange(count) % 20 < 20 * green, np.stack([x, out * 0 + .22, z - .1], -1)
    for name, on in ((kind, ~leafy), ("vine", leafy)):
        if on.any():
            cards(m, name, at[on], way[on], face[on], size[on], droop=droop[on], rows=1 if plain else 2, tone=tone[on], centre=middle[on], bent=.6)
    if plain:
        _twigs(m, at + way * size[:, None] * .3, root)
    else:
        _leaders(m, wide, high * cover, root)


def _taken(m, wide, high, cover, thick, plain, root):
    """Where the sprays of a climber sit: x, z, how far off the wall, and how near to its upper edge, which wanders up and down."""
    count = int(wide * high * cover * (17 if plain else 62)) + 4
    x, z = m.dice.uniform(0, wide, count), high * m.dice.uniform(0, 1, count) ** 1.15
    edge = high * cover * (1.12 + .16 * np.sin(x / wide * 7 + m.rnd(0, 6)) + .1 * np.sin(x / wide * 17 + m.rnd(0, 6)))
    keep = z < edge
    x, z, far = x[keep], z[keep], np.clip(z[keep] / edge[keep], 0, 1)
    if root is not None:
        x = root + (x - root) * np.clip(z / high * 1.25 + .06, 0, 1) ** .7
    lump = .5 + .5 * np.sin(x * 9 + 2 * np.sin(z * 6)) * np.cos(z * 7)
    return x, z, thick * (.25 + .75 * lump) * (1 - .5 * far) * m.dice.uniform(.4, 1, len(x)), far


def _leaders(m, wide, high, root):
    """The stems behind a climber's leaves, each straight up from the ground or all out of one root."""
    for _ in range(max(2, int(wide * 2.5))):
        x0 = m.rnd(.1, .9) * wide
        rise = np.linspace(0, high * m.rnd(.6, .95), 7)
        x = np.clip(x0 + .09 * np.sin(rise * 4 + x0 * 9) + m.rnd(-.15, .15) * rise, .03, wide - .03)
        x = x if root is None else root + (x - root) * np.linspace(0, 1, 7) ** .7
        stalk(m, "bark", np.stack([x, np.full(7, -.018), rise], -1), .011, .4, 4, .75)


def _twigs(m, at, root=None):
    """Flat twigs on a wall, from every spray at these spots to the nearest one below it and so down to the ground, thicker the more there is on them. root: where
    they all come out of the ground. 2 triangles a spray."""
    p = at[np.argsort(at[:, 2])][:, (0, 2)]
    count, load, low = len(p), np.ones(len(p)), np.zeros(len(p), int)
    for k in range(count):
        gap = np.hypot(*((p[:k] - p[k]) * (1.5, 1.)).T)
        low[k] = gap.argmin() if k and gap.min() < p[k, 1] + (0 if root is None else 2 * abs(p[k, 0] - root)) else -1
    for k in range(count - 1, -1, -1):
        load[low[k]] += load[k] * (low[k] >= 0)
    ground = np.stack([p[:, 0] if root is None else np.full(count, root), np.full(count, -.03)], -1)
    a, b = np.where(low[:, None] < 0, ground, p[low]), p
    side = unit(np.stack([a[:, 1] - b[:, 1], b[:, 0] - a[:, 0]], -1)) * (.004 + .0021 * np.sqrt(load))[:, None]
    flat = np.stack([a - side, a + side, b + side * .8, b - side * .8], 1)
    y = np.broadcast_to(-.005 - .0009 * (np.arange(count) % 9)[:, None], (count, 4))          # each on its own level, or they would flicker where they meet
    u0, v0, u1, v1 = cell("bark", 10)
    uv = np.broadcast_to([(u0, v0), (u1, v0), (u1, v0 + (v1 - v0) * .3), (u0, v0 + (v1 - v0) * .3)], (count, 4, 2))
    net = (np.array([(0, 2, 1), (0, 3, 2)]) + 4 * np.arange(count)[:, None, None]).reshape(-1, 3)
    m.put("atlas_leaves", np.stack([flat[..., 0], y, flat[..., 1]], -1).reshape(-1, 3), net, np.tile((0., -1, 0), (4 * count, 1)), uv.reshape(-1, 2), tint=(.8, .8, .8))


# palms and bananas --------------------------------------------------------------------------------------------

def _arch(at, way, long, droop, n):
    """A leaf stalk that starts out one way and sinks to the ground as it goes: points, headings, and the ways its top faces."""
    flat = unit(np.array([way[0], way[1], 0.]) + 1e-9)
    a = np.arctan2(way[2], np.hypot(way[0], way[1])) - droop * np.linspace(0, 1, n) ** 1.25
    head = flat * np.cos(a)[:, None] + UP * np.sin(a)[:, None]
    p = np.asarray(at, float) + np.concatenate([np.zeros((1, 3)), np.cumsum((head[:-1] + head[1:]) / 2, 0)]) * long / (n - 1)
    return p, head, UP * np.cos(a)[:, None] - flat * np.sin(a)[:, None]


def frond(m, at, way, long=1.3, wide=None, droop=1.2, tone=1., dry=False, plain=False):
    """One feather of a palm leaf from at, starting out along way, its two halves raised in a V. 48 triangles, 12 if plain."""
    way = unit(np.asarray(way, float))
    flat = unit(np.array([way[0], way[1], 0.]) + 1e-9)
    cards(m, "dryfrond" if dry else "frond", [at], [way], [UP * 1.2 - flat * .4], [long], wide=wide or long * .5, droop=droop, fold=-.38, rows=3 if plain else 6, tone=tone, rise=(.7, 1.),
          centre=np.asarray(at, float) - UP * long * .8 + flat * long * .3, bent=.25, both=not plain)


def areca(m, high=2.1, canes=6, plain=False):
    """An areca palm: a clump of ringed canes, each with some arching feathers, a few of them dead. About 2,100 triangles, 480 if plain."""
    for k, out in enumerate(_ring(m, canes)):
        tall = high * (.42 if k == 0 else m.rnd(.12, .36))
        foot = out * m.rnd(.05, .16) * (k > 0)
        top = foot + out * m.rnd(.05, .2) + UP * tall
        stalk(m, "cane", bow(foot - UP * .05, top, .02, 4), .026, .75, 4 if plain else 6)
        stalk(m, "stem", [top - UP * .02, top + UP * .14 + out * .02], .027, .5, 4 if plain else 6)
        _crown(m, top, out, high, plain)


def _crown(m, top, out, high, plain):
    """The feathers of one cane: the newest stands straight up, and sometimes a dead one hangs below."""
    for j, way in enumerate(_ring(m, 4 if plain else 6, .15)):
        steep = m.rnd(.7, 1.7) if j else 3.2
        frond(m, top + UP * .1, way + out * .4 + UP * steep, high * m.rnd(.46, .68), high * m.rnd(.24, .32), m.rnd(.9, 1.7), m.rnd(.74, 1), plain=plain)
    if not plain and m.chance(.35):
        frond(m, top, out + UP * .15, high * .42, droop=1.7, tone=.9, dry=True)


def banana(m, high=3., stems=3, fruit=False, plain=False):
    """A clump of bananas: thick stems of old leaf bases, big leaves torn by the wind, dead ones hanging. About 1,700 triangles, 500 if plain.
    fruit hangs a bunch on the tallest, for 600 more.
    """
    for k, out in enumerate(_ring(m, stems)):
        tall = high * (.55 if k == 0 else m.rnd(.22, .46))
        foot = out * m.rnd(.18, .34) * (k > 0)
        top = foot + out * tall * .08 + UP * tall
        stalk(m, "trunk", bow(foot - UP * .1, top, 0, 4), .05 + .03 * tall, .6, 5 if plain else 8)
        _paddles(m, top, max(.5, high - tall), plain)
        for way in _ring(m, 1 if plain else 3):                                                # dead ones, folded and hanging down the stem
            cards(m, "torn", [top - UP * .1], [way + UP * .3], [UP + way * .3], [tall * .8], droop=2.5, fold=-.5, rows=4, tone=.8, tint=(1., .62, .5))
        if fruit and k == 0 and not plain:
            _bunch(m, top, unit(out + (.01, 0, 0)))


def _paddles(m, top, size, plain):
    """The leaves of one banana, each on its stalk, folded along the middle and arching over. The newest stands straight up."""
    for j, way in enumerate(_ring(m, 5 if plain else 7, .2)):
        long = size * m.rnd(.85, 1.1)
        p, head, face = _arch(top - UP * .06, unit(way + UP * (m.rnd(1.1, 2.6) if j else 6.)), .22 * long, .2, 3)
        stalk(m, "stem", p, .02, .6, 3 if plain else 4, .9)
        cards(m, m.pick(("banana", "torn", "torn")), [p[-1]], [head[-1]], [face[-1]], [long], wide=long * .29, droop=m.rnd(.9, 1.7) if j else .35, fold=-.28, rows=3 if plain else 6,
              tone=m.rnd(.75, 1), rise=(.72, 1), part=(.05, 1), centre=p[-1] - UP * long, bent=.3, both=not plain)


def _bunch(m, top, out):
    """A bunch of green bananas on its bent stalk, with the purple bud below."""
    end = top + out * .42 - UP * .75
    stalk(m, "stem", bow(top, end + UP * .1, .3, 6), .022, .8, 5)
    for k in range(5):
        for way in _ring(m, 9 - k, .08):
            a = end + UP * (.42 - .1 * k) + way * .05
            stalk(m, "stem", [a, a + way * .07 + UP * .02, a + way * .09 + UP * .11], .016, .5, 4, 1.)
    stalk(m, "trunk", [end + UP * .1, end - UP * .02, end - UP * .1], .045, .1, 6, .45)


def traveller(m, high=4.2, leaves=15, plain=False):
    """A traveller's palm: paddles in one flat fan like a peacock's tail, facing the front. About 580 triangles, 330 if plain."""
    trunk, leaves = high * .24, int(leaves * .75) if plain else leaves
    stalk(m, "bark", [(0, 0, -.1), (0, 0, trunk * .5), (0, 0, trunk)], .13, .95, 6 if plain else 9)
    stalk(m, "bark", [(0, 0, trunk - .002), (0, 0, trunk + .09)], .1235, .05, 6 if plain else 9, .6)          # or one looks down into it
    for k in range(leaves):
        a = np.radians(-82 + 164 * (k + .5) / leaves + m.rnd(-2, 2))
        way = np.array([np.sin(a), m.rnd(-.06, .06), np.cos(a)])
        long = high * m.rnd(.36, .42)
        foot = np.array([np.sin(a) * .1, 0, trunk - .05 + .12 * np.cos(a)])
        elbow = foot + way * high * .36
        stalk(m, "stem", [foot, (foot + elbow) / 2, elbow], .045, .4, 4, .95)
        cards(m, "torn" if k % 3 == 1 else "banana", [elbow], [way], [(m.rnd(-.3, .3), 1, .35)], [long], wide=long * .33, droop=m.rnd(.25, .7), fold=-.25,
              rows=3 if plain else 5, rise=(.75, 1), part=(.05, 1), centre=(0, -1.2, high * .3), bent=.3)


def fanpalm(m, high=1.4, leaves=22, silver=False, trunk=0., plain=False, lean=(0., 0.)):
    """A palmetto or thatch palm: round folded leaves on long stalks out of one foot, or off a short trunk. high is how high all of it is, its trunk with it.
    lean: how far the trunk's head stands off its foot. silver only gives it a darker, bluer green; the one with silver leaves is plants_more.bismarck. About
    1,200 triangles, 360 if plain."""
    head = np.array([*lean, trunk], float)
    if trunk:
        stalk(m, "bark", [(0, 0, -.1), head * (.45, .45, .6), head], .07, .9, 7)
    high -= trunk
    for k, way in enumerate(_ring(m, int(leaves * .65) if plain else leaves)):
        steep = m.rnd(.25, .8) if k % 3 else m.rnd(1.2, 3.)
        long = high * m.rnd(.4, .62)
        p, ahead, top = _arch(head + UP * .02, unit(way + UP * steep), long, m.rnd(.1, .5), 4)
        stalk(m, "stem", p, .011, .7, 3 if plain else 4, .85)
        size = high * m.rnd(.5, .62)
        cards(m, "fan", [p[-1] - ahead[-1] * size * .42], [ahead[-1]], [top[-1] + way * .25], [size], wide=size, droop=m.rnd(.4, .9), fold=.3, rows=2 if plain else 4, part=(.05, 1),
              tone=m.rnd(.72, 1), rise=(.8, 1), tint=(.72, .86, 1) if silver else None, centre=head - UP * .2, bent=.3, both=not plain)

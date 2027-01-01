"""Trees for gardens and streets: five palms, small trees with a trunk one sees, and shrubs that nobody has cut.

Every plant stands at x, y, z, or at the frame's origin if they are not told. plain=True is the light form, for models with many copies and for plants a
few metres away. Bushes with body, hedges, climbers, bananas and arecas are in plants.py, pots and low plants in gardens.py, whole beds in planting.py.
"""
import math

import numpy as np

from parts import cloth, plants
from parts.names import Names
from parts.plants import UP, _arch, cards, cell, stalk
from shop.colour import tint as light
from shop.mesh import unit
from shop.solids import beam, lathe
from shop.stuffs import look as made_of

GOLDEN = 2.39996                                               # the turn from one leaf to the next, in radians: no two stand over each other
WHITE = (1., 1., 1.)
DEAD = (1., .52, .8)                                           # what makes brown out of the green in the picture


def toward(turn, up):
    """A way round the compass and up, both in radians."""
    return np.array([math.cos(turn) * math.cos(up), math.sin(turn) * math.cos(up), math.sin(up)])


# what palms are made of ---------------------------------------------------------------------------------------

def feather(m, at, way, long=2.4, wide=None, droop=1.2, hang=.9, name="frond", tone=1., tint=WHITE, plain=False):
    """One leaf of a tall palm from at, starting out along way: its leaflets go out level from the rib and then hang, by hang in radians; below 0 they stand
    up in a V. name: frond or dryfrond. 48 triangles, 12 if plain."""
    steps, rows, wide = 3 if plain else 6, 1 if plain else 2, wide or long * .5
    p, head, top = _arch(at, unit(np.asarray(way, float)), long, droop, steps + 1)
    side, t, (u0, v0, u1, v1) = np.cross(head, top), np.linspace(0, 1, steps + 1), cell(name)
    rgb = np.clip(np.broadcast_to(tone * (.7 + .3 * t)[None, :, None] * tint, (rows + 1, steps + 1, 3)), 0, 1)
    for s in (-1, 1):
        net, n = [p], [top]
        for j in range(rows):                                  # from the rib out, each half steeper than the one before
            a = hang * ((j + .5) / rows) * (1 + .25 * np.sin(t * 9 + 2 * s + at[0] * 7))[:, None]
            net.append(net[-1] + (s * side * np.cos(a) - top * np.sin(a)) * wide / 2 / rows), n.append(top * np.cos(a) + s * side * np.sin(a))
        v, order = np.linspace(0, 1, rows + 1)[:, None], slice(None, None, -s)
        uv = np.stack(np.broadcast_arrays((u0 + u1) / 2 + s * v * (u1 - u0) / 2, v0 + (v1 - v0) * t[None]), -1)
        m.grid("atlas_leaves", np.array(net)[:, order], np.array(n)[:, order], uv[:, order], tint=rgb[:, order].reshape(-1, 3))


def fan(m, foot, way, far, size, droop=.6, tone=1., tint=WHITE, plain=False):
    """A round leaf of a fan palm, size across, at the end of a stalk that runs far from foot along way. 24 triangles, 8 if plain: then the stalk is the one in the picture."""
    way, foot = unit(np.asarray(way, float)), np.asarray(foot, float)
    end, face = foot + way * far - UP * .08 * far, UP - way * way[2] * .98
    look = dict(droop=droop, fold=.32, tone=tone, tint=[tint], centre=foot - UP * size * .6 - way * size * .2, bent=.35, rise=(.72, 1.))
    if plain:
        return cards(m, "fan", [foot], [way], [face], [far + size * .66], wide=size * 1.1, rows=2, **look)
    stalk(m, "stem", [foot, (foot + end) / 2 + UP * .03 * far, end], .012 + .008 * size, .6, 3, tone)
    cards(m, "fan", [end - way * size * .42], [way], [face], [size], wide=size, rows=3, part=(.05, 1), **look)


def trunk(m, line, r, tint="#c6beb0", seg=8, rings=.17, knobs=0., stuff="palmbark", sawn=False, shut=False):
    """A trunk through points, r wide at each of them (or the same all along), ringed by the leaves it has dropped. knobs: how far the stubs of old leaves
    stand out at each point, which draws a net of diamonds round it. stuff: "bark" for a tree that is no palm. sawn: both its ends are cut through, for a log that lies about.
    shut closes its foot with bark, for a limb that may stand out of the stem it grows from. 16 triangles from one point to the next."""
    line, tint, seg = np.asarray(line, float), light(tint), seg + seg % 2                           # an even number, or the net does not close
    count, run = len(line), np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    way, a = unit(np.gradient(line, axis=0)), np.linspace(0, 2 * math.pi, seg + 1)[None, :, None]
    side = unit(np.cross((0, 1., 0), way))
    n = np.cos(a) * side[:, None] + np.sin(a) * np.cross(way, side)[:, None]
    odd = (-1.) ** np.arange(count)[:, None]
    stub = np.broadcast_to(knobs, count)[:, None] * odd * (-1.) ** np.arange(seg + 1)[None]
    net = line[:, None] + n * (np.broadcast_to(r, count)[:, None] * (1 + rings * .2 * odd + stub))[..., None]
    tone = tint * (1 + .5 * rings * odd * m.dice.uniform(.5, 1.2, (count, 1))) * (1 - .45 * np.exp(-run / .6)[:, None])      # dark at its foot, where the rain splashes
    round_, tile = math.tau * float(np.mean(r)), made_of(stuff)["tile"]
    round_ = tile * max(1, round(round_ / tile)) if round_ > tile / 2 else round_                   # whole pictures, or the rings don't meet at the back
    uv = np.stack(np.broadcast_arrays(run[:, None] + m.slide()[0], np.linspace(0, round_, seg + 1)[None]), -1)
    m.grid(stuff, net, n, uv, tint=(tone[:, None] * (1 + 2 * stub[..., None])).reshape(-1, 3).clip(0, 1))
    wood, skin = ("bare", light("#d9c39a")), (stuff, tone[0])
    for ring, out, (what, paint) in [(net[0, -2::-1], -way[0], wood), (net[-1, :-1], way[-1], wood)] if sawn else [(net[0, -2::-1], -way[0], skin)] * shut:
        uv = np.stack([ring @ side[0], ring @ np.cross(way[0], side[0])], -1)
        m.put(what, ring, [(0, k, k + 1) for k in range(1, seg - 1)], np.tile(out, (seg, 1)), uv, tint=np.tile(paint, (seg, 1)))


def leaning(high, lean=(.9, .3), count=20, foot=.15):
    """Points up a trunk that leans out and then rises to the light: closer together where one stands beside them."""
    t = np.linspace(0, 1, count) ** 1.35
    bend = np.sin(t * 1.9) + .09 * np.sin(t * 5.5)
    return np.stack([lean[0] * bend, lean[1] * bend, t * (high + foot) - foot], -1)


# palms --------------------------------------------------------------------------------------------------------

def palm(m, high=8., lean=(.9, .3), leaves=21, long=2.6, r=.12, old=7, nuts=5, x=0., y=0., z=0., turn=0., plain=False):
    """A coconut palm with a slim trunk that leans out and bends up to the light, its old fronds hanging yellow and brown under the crown. lean: how far
    out its top stands; old: how many of its leaves are dead or dying. 1,800 triangles, 310 if plain."""
    points, seg, rings = (7, 6, 0.) if plain else (20, 8, .17)
    with m.at(x, y, z, turn=turn):
        line = leaning(high, lean, points)
        up = (line[:, 2] / high).clip(0, 1)
        thick = r * (1.05 - .35 * up + 1.1 * np.exp(-up * high / .35))
        trunk(m, line, thick, seg=seg, rings=rings)
        top, neck = line[-1], thick[-1]
        lathe(m, "bare", [(neck * .98, -.3), (neck * 1.7, -.05), (.05, .2), (0, .26)], *top, seg, limit=80, tint="#8d8452")
        if plain:
            return _feathers(m, top, int(leaves * .7), old // 2, long, True)
        _feathers(m, top, leaves, old, long)
        for k in range(nuts):
            out = top + toward(k * 1.3, 0) * .2 - UP * (.1 + .07 * (k % 2))
            lathe(m, "leaves", [(0, -.14), (.085, -.07), (.1, .02), (0, .11)], *out, 6, limit=80, tint=m.pick(("#a8a05c", "#c0a860", "#98a05c")))


def _feathers(m, top, leaves, old, long, plain=False):
    """The crown of a coconut palm: the youngest leaf upright in the middle, the older the lower; under them the yellow ones, then the dead ones along the trunk."""
    for k in range(leaves):
        age = k / leaves
        size = long * m.rnd(.86, 1.06) * (.8 + .2 * min(1, age * 4))
        way = toward(k * GOLDEN + m.rnd(-.2, .2), math.radians(78 - 92 * age ** .8) + m.rnd(-.08, .08))
        feather(m, top + way * .1, way, size, size * .42, m.rnd(1.1, 1.5), .5 + .5 * age, tone=m.rnd(.8, 1.), tint=(1., 1. - .1 * age, 1 - .4 * age), plain=plain)
    for k in range(old):
        age, dead = (k + 1) / old, k >= old * .35
        size, way = long * m.rnd(.86, 1.06), toward((leaves + k) * GOLDEN + m.rnd(-.2, .2), math.radians(-12 - 46 * age))
        feather(m, top + way * .1, way, size, size * (.36 if dead else .42), m.rnd(.6, .8), 1.1, "dryfrond" if dead else "frond", m.rnd(.8, 1.), WHITE if dead else (1., .7, .3), plain)


def royal(m, high=8., leaves=14, long=2.6, r=.2, lean=.1, x=0., y=0., z=0., turn=0., plain=False):
    """A royal palm: a smooth pale trunk, thicker in the middle, a long green neck and leaves as full as feather dusters. With high=3.2, leaves=8, long=1.3
    and r=.07 it is the small Christmas palm of pools and car parks. 950 triangles, 280 if plain."""
    points, seg = (7, 6) if plain else (13, 8)
    with m.at(x, y, z, turn=turn):
        line = leaning(high, (lean, 0), points)
        up = (line[:, 2] / high).clip(0, 1)
        trunk(m, line, r * (.95 + .22 * np.sin(up * math.pi) ** 2 - .2 * up + .45 * np.exp(-up * high / .25)), "#dcd8ce", seg, .08 * (not plain))
        top, neck = line[-1], r * .8
        lathe(m, "gloss", [(neck * .86, -.06), (neck, -.01), (neck * 1.12, .1 * long), (neck * .8, .34 * long), (.03, .5 * long), (0, .52 * long)], *top, seg, limit=60, tint="#7f9a52")
        for k in range(leaves):
            age = k / leaves
            way, size = toward(k * GOLDEN + m.rnd(-.2, .2), math.radians(74 - 88 * age ** .9)), long * m.rnd(.9, 1.06)
            feather(m, top + UP * .36 * long + way * .04, way, size, size * .46, m.rnd(1.1, 1.6), 1.25, tone=m.rnd(.78, 1.), tint=(.9, 1., .9), plain=plain)


def datepalm(m, high=4.5, leaves=40, long=2.5, r=.26, fruit=6, x=0., y=0., z=0., turn=0., plain=False):
    """An old date palm: a trunk as thick as a barrel in a net of leaf scars, and a dense round head of stiff feathers with orange fruit stalks in it. It
    stands in front of villas and hotels. 1,830 triangles, 460 if plain."""
    with m.at(x, y, z, turn=turn):
        line = leaning(high, (.06, .03), 7 if plain else 20, .1)
        under = high - line[:, 2]
        swell = np.exp(-((under - .3) / .34) ** 2)
        seg = 8 if plain else 14
        trunk(m, line, r * (1 + .5 * np.exp(-line[:, 2].clip(0) / .22) + .45 * swell), "#b8a78c", seg, .1, .06 + .05 * swell)
        top, count = line[-1], int(leaves * .7) if plain else leaves
        lathe(m, "bare", [(r * .9, -.1), (r * 1.35, -.14), (r * 1.1, .1), (0, .42)], *top, seg, limit=90, tint="#8d7a4e")
        for k in range(count + (0 if plain else fruit)):
            age, ripe = k / count, k >= count
            way = toward(k * GOLDEN, math.radians(76 - 104 * min(age, 1) ** .85 + m.rnd(-4, 4)) if not ripe else .35)
            size = long * m.rnd(.9, 1.06) * (.8 + .2 * min(1., age * 4))
            if ripe:
                feather(m, top + way * .2, way, long * .5, long * .14, 2.1, .6, "dryfrond", 1., (1., .7, .3), True)
            else:
                feather(m, top + way * .14, way, size, size * .3, m.rnd(.5, .85) + .45 * age, -.35, tone=m.rnd(.78, 1.), tint=(.86, .95, .9), plain=plain or k % 2 == 1)


def cabbage(m, high=5., lean=(.25, .1), leaves=26, size=1.15, r=.15, skirt=7, x=0., y=0., z=0., turn=0., plain=False):
    """A cabbage palm: a stout grey trunk, its upper part still wearing the stubs of old leaves, a round head of fans and a skirt of dead ones folded down
    against the trunk. size: one fan from edge to edge; skirt: how many dead ones. 1,060 triangles, 230 if plain."""
    points, seg, rings = (6, 6, 0.) if plain else (16, 8, .12)
    with m.at(x, y, z, turn=turn):
        line = leaning(high, lean, points)
        up = (line[:, 2] / high).clip(0, 1)
        boots = np.clip((up - .66) / .2, 0, 1)
        trunk(m, line, r * (1 + .5 * np.exp(-up * high / .3) + .35 * boots), "#b4aca0", seg, rings, .13 * boots)
        top, count = line[-1], int(leaves * .62) if plain else leaves
        lathe(m, "bare", [(r, -.03), (r * 1.42, -.04), (r * .8, .14), (0, .24)], *top, seg, limit=90, tint="#7d6a4c")
        for k in range(count):                                 # every third one is short and fills the heart of the head
            way = toward(k * GOLDEN + m.rnd(-.2, .2), math.radians(80 - 112 * (k / count) ** .85 + m.rnd(-7, 7)))
            fan(m, top + way * r, way, size * (.32 if k % 3 == 1 else m.rnd(.62, .9)), size * m.rnd(.88, 1.1), m.rnd(.5, 1.), m.rnd(.76, 1.), (.9, .97, .9), plain)
        for k in range(skirt // 2 if plain else skirt):
            way = toward(k * GOLDEN + 1, math.radians(-66 + m.rnd(-9, 9)))
            fan(m, top + way * r - UP * .1, way, size * .25, size * m.rnd(.88, 1.1), m.rnd(1., 1.5), m.rnd(.76, 1.), DEAD, plain)


def bismarck(m, high=2.2, trunk=.55, leaves=17, tint="#b4c8c6", x=0., y=0., z=0., turn=0., plain=False):
    """A silver fan palm, the sort that stands in front of every good house: stiff blue-white fans, pleated, on long stalks out of a stout trunk. high is how high
    all of it is, trunk how much of that is trunk; as it stands it is three metres across. 1,130 triangles, 310 if plain. The leaves are cut out of plain cloth,
    for the green ones in the picture of leaves can only be made darker."""
    size, seg, leaves = (high - trunk) / 1.65, 6 if plain else 8, int(leaves * .6) if plain else leaves
    with m.at(x, y, z, turn=turn):
        lathe(m, "stucco", [(.2 * size, -.05), (.15 * size, trunk * .5), (.19 * size, trunk), (0, trunk + .1)], seg=seg, limit=40, tint="#857a68")
        for k in range(leaves):
            way = toward(k * GOLDEN + m.rnd(-.2, .2), np.interp(k / (leaves - 1), (0, .3, 1), (1.4, .95, -.02)) + m.rnd(-.07, .07))
            level, far = math.hypot(way[0], way[1]), size * m.rnd(.72, .95)
            foot, end = UP * (trunk - .03), UP * (trunk - .1 * far * level) + way * far
            beam(m, "stucco", tuple(foot), tuple(end + way * .03 * size), .05 * size, .022 * size, bevel=0, cut=9., end="b", tint="#9fb09a")
            _pleated(m, end, unit(way - UP * .42 * level), size * m.rnd(.62, .76), tint, m.rnd(.8, 1.04), 8 if plain else 13, not plain)


def _pleated(m, at, ahead, r, tint, tone, fingers, both=True):
    """One leaf, folded like a paper fan round the end of its stalk, light on one side of every fold and dark on the other, its tips hanging. 4 triangles a finger;
    2 if not both, but then it is dark from below, where a real one lets the light through."""
    spot = (np.array([cloth.CELLS["plain"][0] % 4, 3 - cloth.CELLS["plain"][0] // 4]) + .5) / 4
    side = unit(np.cross(ahead, UP) + (1e-6, 0, 0))
    up, t = np.cross(side, ahead), np.radians(np.linspace(-142, 142, 2 * fingers + 1))
    tips, back, k = np.arange(len(t)) % 2, (t / t[-1]) ** 2, np.arange(2 * fingers)
    far = r * np.where(tips, 1 + m.dice.uniform(-.07, .05, len(t)), .74) * (1 - .22 * back)
    lift = r * (np.where(tips, -.1, .05) - .2 * np.cos(t) ** 2 - .1 * np.sin(t) ** 2 * (1 - back))
    rim = at + far[:, None] * (np.outer(np.cos(t), ahead) + np.outer(np.sin(t), side)) + np.outer(lift, up)
    p = np.stack([np.broadcast_to(at, (len(k), 3)), rim[1:], rim[:-1]], 1)
    lean = np.where(k % 2, .5, -.5)[:, None] * (np.outer(-np.sin(t), ahead) + np.outer(np.cos(t), side))[:-1]
    dark = np.stack([np.full(len(k), .42), np.where(k % 2, .78, 1.04), np.where(k % 2, 1.04, .78)], 1) * np.where(k % 2, .86, 1.)[:, None]
    uv = np.tile(spot + .02 * np.array([(0, 0), (1, 0), (0, 1)]), (len(k), 1))
    net, rgb = np.arange(3 * len(k)).reshape(-1, 3), light(tint) * (dark * tone).reshape(-1, 1)
    m.put("atlas_cloths", p.reshape(-1, 3), net, unit(up + lean).repeat(3, 0), uv, tint=rgb.clip(0, 1))
    if both:
        m.put("atlas_cloths", (p - up * .003).reshape(-1, 3), net[:, ::-1], unit(UP * .5 - up * .7 - lean * .6).repeat(3, 0), uv, tint=(rgb * 1.1).clip(0, 1))


def palmetto(m, wide=1.8, high=1.1, heads=None, silver=False, x=0., y=0., z=0., turn=0., plain=False):
    """A clump of saw palmetto: heads of stiff fans on thin stalks out of trunks that creep along the ground, a few leaves dead. 850 triangles for one
    1.8 m wide, 160 if plain."""
    heads, green = heads or max(1, int(round(2.6 * wide))), (.74, .9, 1.) if silver else (.92, 1., .9)
    with m.at(x, y, z, turn=turn):
        for j in range(heads):
            a, far = j * GOLDEN, wide * .4 * math.sqrt(j / heads)
            foot, tall = toward(a, 0) * far, high * (1 - .3 * far / wide) * m.rnd(.85, 1.05)
            if j and not plain:                                # the creeping trunk, in the coat of its old leaves
                stalk(m, "bark", [foot * .55 - UP * .03, foot * .8 + UP * .05, foot + UP * .1], .055, .8, 5, .7)
                if m.chance(.6):
                    fan(m, foot + UP * .08, toward(a + m.rnd(-1, 1), .25), tall * .35, tall * .6, .6, m.rnd(.74, 1.), DEAD)
            for k, up in enumerate((74, 52, 38, 60, 28, 46)[:4 if plain else 6]):
                way = toward(a + k * GOLDEN + m.rnd(-.25, .25), math.radians(up + m.rnd(-6, 6))) + foot * .35 / wide
                fan(m, foot + UP * .08, way, tall * m.rnd(.5, .68), tall * m.rnd(.55, .7), m.rnd(.25, .6), m.rnd(.74, 1.), green, plain)


# leaves on heaps ----------------------------------------------------------------------------------------------

def spread(m, heaps, each, low=0., clear=None):
    """Spots all over the outside of round heaps (x, y, z, radius) that have grown into each other, each to hold so many square metres: place, way out and
    the heap it is on. clear tells of points whether they are still in front of the wall behind them."""
    k = np.repeat(np.arange(len(heaps)), np.maximum(3, 4 * np.pi * heaps[:, 3] ** 2 / each).astype(int))
    i = np.arange(len(k)) - np.searchsorted(k, k)
    up = (1 - 2 * (i + .5) / np.bincount(k)[k] + m.dice.normal(0, .04, len(k))).clip(-1, 1)
    a, flat = i * GOLDEN + m.dice.uniform(0, 6.3, len(heaps))[k], np.sqrt(1 - up ** 2)
    d = np.stack([np.cos(a) * flat, np.sin(a) * flat, up], -1)
    p = heaps[k, :3] + d * heaps[k, 3, None]
    free = (np.linalg.norm(p[:, None] - heaps[None, :, :3], axis=-1) > heaps[:, 3] * .9).all(1) & (p[:, 2] > low + .04) & (up > -.5)
    if clear is not None:
        free &= clear(p)
    return p[free], d[free], k[free]


def sprays(m, name, p, d, c, long, tone, low=0., tint=None, plain=False):
    """Sprays long metres long on spots p of round heaps, growing up and out along d, each bent a little; c: the middle of its heap. 4 triangles each, 2 if plain."""
    way = unit(.55 * d + .6 * (UP - d * d[:, 2:]) + m.dice.normal(0, .42, d.shape))
    way[:, 2] = np.where(p[:, 2] < low + long * .7, np.abs(way[:, 2]) + .15, way[:, 2])            # nothing grows into the ground
    size = long * m.dice.uniform(.72, 1.18, len(p))
    root = p - way * size[:, None] * .55
    root[:, 2] = np.maximum(root[:, 2], low + .01)
    face = d + .5 * unit(d * (1, 1, 0) + 1e-6) + m.dice.normal(0, .3, d.shape)                      # those on top look outwards too, or one would see their edges
    cards(m, name, root, way, face, size, droop=m.dice.uniform(.1, .7, len(p)), fold=0. if plain else -m.dice.uniform(.25, .7, len(p)), tone=tone,
          centre=c, tint=tint)


def shoots(m, name, p, d, c, long, tone, share=.12, tint=None):
    """Young growth on some of those spots, standing out so that the outline is not as round as if it had been cut: two sprays crossed. 8 triangles each."""
    k = m.dice.choice(len(p), int(len(p) * share), replace=False)
    way = unit(d[k] * .7 + UP * .7 + m.dice.normal(0, .25, (len(k), 3)))
    size, face = long * m.dice.uniform(.75, 1.1, len(k)), np.cross(way, m.dice.normal(0, 1, way.shape))
    for side, wide in ((face, 1.), (np.cross(way, unit(face)), .85)):
        cards(m, name, p[k] - way * size[:, None] * .25, way, side, size, wide=size * wide, droop=m.dice.uniform(.1, .6, len(k)), tone=tone, centre=c[k], bent=.5, both=True,
              tint=tint)


# small trees --------------------------------------------------------------------------------------------------

TREES = Names("trees", {          # cell, length of a spray, bark, how many stems, how high up the first leaves hang, flowers, and how many to a square metre or what share of it all
    "seagrape": ("seagrape", .52, "#b9ab96", 3, .3), "buttonwood": ("button", .44, "#8f8476", 3, .3), "gumbo": ("glossy", .5, "#c9a083", 1, .42),
    "poinciana": ("vine", .5, "#a79c8c", 1, .45, "orange", .6), "bougainvillea": ("vine", .42, "#9a8f7e", 2, .36, "magenta", .7), "oleander": ("oleander", .5, "#a39a88", 5, .22),
    "hibiscus": ("hibiscus", .42, "#9a8f7e", 2, .35, "redflower", 2), "frangipani": ("schefflera", .46, "#a8a294", 1, .36, "whitehead", 4),
    "cordia": ("glossy", .5, "#b3a895", 1, .34, "ixora", 2.2), "silver": ("white", .44, "#8f8476", 3, .3), "mango": ("glossy", .62, "#8f8476", 2, .36),
})
SCARLET = (1., .42, .6)                                        # what makes a poinciana's red out of the orange in the picture
TINTS = dict(silver=(.39, .5, .44))                            # and a silver buttonwood out of the white, for no tint makes a green leaf paler
BROAD = dict(mango=11)                                         # which of them have more heads than eight


def tree(m, kind="seagrape", high=3.2, wide=3., deep=None, clear=None, r=None, flowers=None, x=0., y=0., z=0., turn=0., plain=False, tint=None, bark=None, heads=None):
    """A small tree whose trunk one sees, with twisted limbs and round heads of leaves; TREES has the kinds: seagrape, buttonwood, silver (a buttonwood with leaves
    the colour of old felt), gumbo, poinciana (red all over), bougainvillea, oleander, hibiscus, frangipani, cordia (a few orange heads all year), and mango, the broad
    low one of back yards, which wants high=4.5, wide=6.5. clear: how high its lowest leaves hang. tint: a paint over its leaves, bark: that of its trunk, heads:
    how many round ones its crown has. 900 to 1,400 triangles, 200 to 270 if plain; the mango 2,200 and 420."""
    name, long, own, stems, share, bloom, many = (*TREES[kind], None, 0)[:7]
    bark, tint, heads = bark or own, tint or TINTS.get(kind), (heads or BROAD.get(kind, 8)) - 3 * plain
    clear, r, long = clear or high * share, r or .03 + .022 * high, long * min(1.15, .6 + .2 * wide)
    with m.at(x, y, z, turn=turn):
        heaps = _heads(m, wide, deep or wide * .9, clear, high, heads)
        _limbs(m, heaps, _stems(m, clear, stems, r, bark, plain), r, bark, plain)
        _leaves(m, name, heaps, long * (1 + .45 * plain), clear, flowers or bloom, many, plain, tint)


def _heads(m, wide, deep, low, high, count):
    """The round heads of a tree, one on top and the others about it in a ring that is lower on one side than on the other."""
    size, out, first = min(wide, deep, (high - low) * 1.5), [], m.rnd(0, 6.3)
    for k in range(count):
        r = size * (m.rnd(.2, .28) if k else .3)
        out_, far = toward(first + k * GOLDEN, 0), m.rnd(.75, 1.) if k else 0.
        z = low + r + (high - low - 2 * r) * m.rnd(.0, .62) * (1.2 - .5 * (k % 2)) if k else high - r
        out.append(((wide / 2 - r) * far * out_[0], (deep / 2 - r) * far * out_[1], z, r))
    return np.array(out)


def _stems(m, clear, stems, r, bark, plain):
    """The stems of a tree, leaning out of one foot. Gives the fork at the top of each, and where in the stem below it the limbs begin."""
    forks, many = [], stems > 1
    for j in range(stems):
        out = toward(j * GOLDEN * 1.3 + m.rnd(-.3, .3), 0)
        lean, foot = out * clear * (.28 if many else .08), out * r * 1.1 * many - UP * .08
        knee = foot * .5 + lean * .35 + UP * clear * .45 + m.dice.normal(0, .05 * clear, 3) * (1, 1, 0)
        fork = lean + UP * clear * m.rnd(.85, 1.05)
        forks.append((fork, fork + (knee - fork) * min(.9, 1.5 * r / math.dist(fork, knee))))          # limbs begin inside the stem, so that no foot stands out of its side
        line = [foot, (foot + knee) / 2 - lean * .08, knee, fork, fork + UP * .7 * r]
        trunk(m, line, r * np.array([1.35, 1., .88, .76, .02]) * (.72 if j else 1), bark, 6 if plain else 8, .05, stuff="bark", shut=True)          # somebody may look up at its foot
    return forks


def _limbs(m, heaps, forks, r, bark, plain):
    """A limb from the nearest fork to every head of leaves."""
    for k, (x, y, z, size) in enumerate(heaps):
        b = np.array([x, y, z])
        j = min(range(len(forks)), key=lambda i: math.dist(forks[i][0], b))
        (a, root), thick = forks[j], r * (.5 if k else .6) * (.8 if j else 1)
        line = [root, a * (.72, .72, .68) + b * (.28, .28, .32) - UP * .03 * math.dist(a, b), a * .36 + b * .64 + m.dice.normal(0, .12, 3) * size, b]
        step = 3 if plain else 1
        trunk(m, line[::step], np.array([1.05, .95, .7, .03])[::step] * thick, bark, 3 if plain else 5, 0., stuff="bark")          # its foot is hidden, its other end a point


def _leaves(m, name, heaps, long, clear, bloom, many, plain, tint=None):
    """The leaves of a tree all over its heads, whole sprays of flowers among them or single ones on them, and shoots that stand out."""
    gloom, each, low = plants._gloom(heaps, dark=.36), long ** 2 / (2.3 if plain else 2.7), clear - .5
    p, d, k = spread(m, heaps, each, clear - .3)
    c, red = heaps[k, :3], np.zeros(len(p), bool)
    if bloom in plants.BRACTS:                                 # most of them where the sun gets at them
        red = m.dice.random(len(p)) < many * np.clip(.9 + .8 * d[:, 2], 0, 1.2)
        sprays(m, bloom, p[red], d[red], c[red], long, gloom, low, SCARLET if bloom == "orange" else None, plain)
    elif bloom:
        plants._flowers(m, [bloom], p, d, c, int(len(p) * each * many), plain, .13)
    sprays(m, name, p[~red], d[~red], c[~red], long, gloom, low, tint, plain)
    if not plain:
        shoots(m, name, p, d, c, long, gloom, tint=tint)


# shrubs -------------------------------------------------------------------------------------------------------

SHRUBS = Names("shrubs", {          # cell, canes, sprays on each, how long those are, flowers, and what the sun has done to its green
    "hibiscus": ("hibiscus", 6, 4, .42, "redflower pinkflower"), "croton": ("croton", 5, 4, .42), "wild": ("vine", 7, 4, .44, None, (1., .9, .5)),
    "seagrape": ("seagrape", 5, 4, .5), "oleander": ("oleander", 5, 4, .52), "silver": ("button", 6, 4, .42, None, (1., 1., .9)), "twiggy": ("twiggy", 7, 3, .46, None, (1., .95, .7)),
    "ixora": ("glossy", 6, 4, .37, "ixora"), "jasmine": ("vine", 6, 4, .42, "whitehead"), "schefflera": ("schefflera", 5, 4, .44),
})


def shrub(m, kind="hibiscus", wide=1.1, high=1., deep=None, x=0., y=0., z=0., turn=0., plain=False):
    """A loose bush that nobody has cut: canes leaning out of one foot, bare at the bottom and leafy towards their ends, so that one sees the wall through
    them. SHRUBS has the kinds: hibiscus, croton, wild, seagrape, oleander, silver, twiggy, ixora, jasmine, schefflera. 330 triangles, 110 if plain."""
    name, canes, each, size, flowers, tint = (*SHRUBS[kind], None, None)[:6]
    reach, size, canes = np.array([wide, deep or wide, 0]) / 2, size * min(1.15, .55 + .45 * high) * (1.2 if plain else 1), canes - 2 * plain
    roots, ways, mids = [], [], []
    with m.at(x, y, z, turn=turn):
        for k, a in enumerate((np.arange(canes) + m.dice.normal(0, .22, canes)) * 2 * math.pi / canes + m.rnd(0, 6.3)):
            out, far = toward(a, 0) * reach, 1. if k else .35                                     # the first one stands upright in the middle
            tip = out * m.rnd(.45, .8) * far + UP * high * m.rnd(.55, .85) * (1.15 - .15 * far)
            line = plants.bow(-UP * .05, tip, -.12, 3 if plain else 4)
            stalk(m, "bark", line, .011 + .007 * high, seg=3, tone=.75)
            t = np.linspace(.36, 1., each) + m.dice.normal(0, .04, each)
            way = unit(out * .9 + UP * .75 + m.dice.normal(0, .5, (each, 3)) * (1, 1, .35))
            way[-1] = unit(out * .5 + UP)
            roots.append(np.stack([np.interp(t, np.linspace(0, 1, len(line)), line[:, c]) for c in range(3)], -1)), ways.append(way)
            mids.append(np.repeat([out * .2 + UP * high * .35], each, 0))
        _foliage(m, name, *map(np.concatenate, (roots, ways, mids)), size, high, (flowers or "").split(), tint, plain)


def _foliage(m, name, roots, ways, mids, size, high, flowers, tint, plain):
    """The sprays of a shrub, each facing away from its middle, and flowers at the ends of some. They are folded like an open book, so that none is a
    blade when it is seen from its edge."""
    n = len(roots)
    face, long = np.cross(ways, m.dice.normal(0, 1, (n, 3))), size * m.dice.uniform(.75, 1.25, n)
    face = np.where(((face * (roots - mids)).sum(1) < 0)[:, None], -face, face) + UP * .3
    cards(m, name, roots, ways, face, long, droop=m.dice.uniform(.1, .6, n), fold=.5, both=not plain, tone=lambda p: .58 + .42 * np.clip(p[..., 2] / high, 0, 1) ** .8,
          centre=mids, bent=.75, tint=None if tint is None else np.tile(tint, (n, 1)))
    some = m.dice.choice(n, min(n, 4 if plain else 9), replace=False)
    for j, flower in enumerate(flowers):
        i = some[j::len(flowers)]
        plants.blooms(m, flower, roots[i] + ways[i] * long[i, None] * .8, ways[i] + unit(roots[i] - mids[i]), .055, -.4 if flower.endswith("flower") else .5)

"""The ground the villas of Islas del Sol stand on: the walls that hold the terrace up where the hill falls away, the steps from the street, pools, flower beds and what
grows in them. Everything stands on the terrace or goes down with its walls, for on a slope there is no ground beside it to stand on."""
import math

import numpy as np

from parts import cloth, furniture, gardens, mouldings, plants, walls
from parts.wear import band, stain
from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import arc, rounded
from shop.solids import beam, box, floor, lathe, sweep

from .villas_shell import EDGE, FLOOR, FOOT, LOT, sides

# the terrace wall -------------------------------------------------------------------------------------------------------


def retaining(m, stuff="coral", tint=None, ring=LOT, top=FLOOR, coping="chalk", piers=0., pier=None, weeps=2.4, rust=False, age=.5, damp="moss"):
    """The wall round the terrace, from under its coping down to where any hill has caught up with it. piers: how far apart its buttresses stand, pier their paint.
    weeps: how far apart the holes are that let the rain out, each with the streak it leaves; rust makes the streak brown. 1,300 triangles round a whole lot."""
    for a, b in sides(ring):
        long = math.dist(a, b)
        with m.along(a, b):
            walls.render(m, walls.slab(long, top - FOOT - .1, FOOT), (), tint, stuff, age, 1.7)
            if weeps:
                drains(m, long, top, weeps, rust, age, damp)
            for x in _marks(long, piers) if piers else ():
                buttress(m, x, min(top - .1, -.06), stuff=stuff if stuff != "coral" else "stone", tint=pier or tint)
    if coping:
        shape = [(0, 0), (1, 0), (1, .84), (.7, 1), (-4., 1), (-4., .6), (0, .06)]          # back to the wall, or what closes it behind hangs down before the wall
        mouldings.moulding(m, list(ring), shape, top - .15, .15, .07, closed=True, tint=coping, joint=1.5)


def rough_edge(m, stuff, tint=None, ring=LOT, top=FLOOR, out=.06):
    """The same wall's own stones along its top, for a terrace without a coping. 10 triangles for every two metres."""
    sweep(m, stuff, [(0, -.16), (out, -.13), (out, -.03), (out * .5, 0), (-.28, 0), (-.28, -.06)], [(x, y, top) for x, y in ring], closed=True, ring_closed=False, cut=2., limit=30, tint=tint)


def _marks(long, gap):
    count = max(1, round(long / gap))
    return (np.arange(count + 1) * (long - .7) / count + .35).tolist()


def drains(m, long, top, gap, rust, age, damp):
    """Two rows of holes, the lower ones between the upper ones, dark inside and streaked below."""
    for row, z in enumerate((top - .95, top - 2.1)):
        for x in np.arange(gap * (.5 + .5 * row), long - .3, gap) + m.rnd(-.3, .3):
            if m.chance(.15 + .3 * row):
                continue
            x = min(long - .3, x + m.rnd(-.3, .3) * gap * .5)
            m.quads("stone", [[(x - .05, -.006, z), (x + .05, -.006, z), (x + .05, -.006, z + .07), (x - .05, -.006, z + .07)]], tint="#14120f")
            stain(m, "rustrun" if rust and m.chance(.6) else "drip", x, z + .01, m.rnd(.2, .34), m.rnd(.6, 1.1), .5 + .45 * age, -.003)
            if damp and m.chance(.3 * age):
                stain(m, damp, x, z + .12, m.rnd(.5, .9), m.rnd(.6, 1.), .8 * age, -.005)


def buttress(m, x, top, wide=.5, head=.1, foot=.42, stuff="stone", tint="stone"):
    """A pier against the terrace wall, leaning into the hill. Its head stays under the street, where it would look like a loose block. 14 triangles."""
    sweep(m, stuff, [(0, FOOT), (foot, FOOT), (head, top - .3), (0, top)], [(x - wide / 2, 0, 0), (x + wide / 2, 0, 0)], ring_closed=False, caps="all", cut=3., limit=20, tint=tint)


def way_up(m, wide, x=0., y=EDGE, going=.3, splay=.0, stuff="stone", tint="stone", treads=(.165, .03, -.11, -.25), bevel=.014):
    """Broad steps from the street up to the floor. They go on down under the grass, and their sides to the foot of the wall, for on a slope the ground may lie lower there."""
    for k, z in enumerate(treads):
        half = wide / 2 + (splay + .006) * (k + 1)                 # each a little wider than the one above, or their sides would lie in one plane
        box(m, stuff, (x - half, y + k * going - (.05 if k else .0), FOOT + .05), (x + half, y + (k + 1) * going, z), bevel=bevel if z > 0 else 0, hide="bk", cut=9., tint=tint)


# pools ------------------------------------------------------------------------------------------------------------------

BED = .045                                                       # a pool's floor: the ground runs on through the podium at about zero, and nobody wants a lawn in his water


def pool_in(m, outline, x0, y0, x1, y1, ground="paving", paint=None, rise=0., z=FLOOR, gap=1.2, riser="chalk", riser_stuff=None, level=.05, wet="#5fd0d4", deep=("#c9f5ec", "#2f9fb8"),
            share=None, steps=None, **how):
    """A pool and the floor round it, from x0, y0 to x1, y1. rise lifts its edge that far over the floor, as a step to sit on. deep are the paints of its bottom where it is
    shallow and where it is deep, share(points) says which is where, and how goes on to furniture.pool. Gives back the outer edge of its coping."""
    top = z + rise
    with m.at(0, 0, top):
        edge = furniture.pool(m, outline, depth=top - BED + .01, shallow=top - BED + .01, level=level, wet=wet, **how)
    bottom(m, outline, deep, share)
    if steps:
        _wading(m, np.asarray(outline, float), steps, top - level, deep[0])
    if rise:
        way = np.roll(edge, -1, 0) - np.roll(edge, 1, 0)
        out = np.stack([way[:, 1], -way[:, 0]], -1) / np.linalg.norm(way, axis=1)[:, None]
        under = edge - out * .016                                # a little back, where it shows between the stones
        foot, head = (np.column_stack([under, np.full(len(edge), v)]) for v in (z - .01, z + rise + .008))
        m.quads(riser_stuff or how.get("coping", "stone"), np.stack([foot, np.roll(foot, -1, 0), np.roll(head, -1, 0), head], 1), tint=riser)
    furniture.surround(m, edge - out * .05 if rise else edge, x0, y0, x1, y1, z, ground, paint, gap)
    return edge


def _spread(outline, more=(), gap=.8):
    """Corners and triangles of a flat shape of any outline, with points all over it so that its paint can change on the way; more are points it must have."""
    from mathutils.geometry import delaunay_2d_cdt
    edge = np.asarray(outline, float)
    (x0, y0), (x1, y1) = edge.min(0), edge.max(0)
    grid = np.stack(np.meshgrid(np.arange(x0 + gap / 2, x1, gap), np.arange(y0 + gap / 2, y1, gap)), -1).reshape(-1, 2)
    p, _, t, *_ = delaunay_2d_cdt([tuple(q) for q in np.concatenate([edge, grid, np.reshape(more, (-1, 2))])], [], [list(range(len(edge)))], 1, 1e-5)
    return np.array(p), t


def bottom(m, outline, paints, share=None):
    """A pool's floor, a hand under the water and painted as if it went down: from left to right, or as share(points) says with a number from 0 to 1 for each. 120 triangles."""
    p, t = _spread(outline)
    far = (p[:, 0] - p[:, 0].min()) / np.ptp(p[:, 0]) * 1.4 - .2 if share is None else share(p)
    m.put("pooltiles", np.column_stack([p, np.full(len(p), BED)]), t, uv=p, tint=light(paints[0]) + (light(paints[1]) - light(paints[0])) * np.clip(far, 0, 1)[:, None])


def dark_water(m, outline, x, y, r, z, wet="#5fd0d4", dark="#082c4a"):
    """A pool's water again, for one with a shaft in its floor at x, y: there it is so deep that one sees nothing. It takes the place of what the shared pool drew. 400 triangles."""
    m.piles.pop("water")
    a = np.radians(np.arange(0, 360, 20))
    p, t = _spread(outline, [(x + r * s * np.cos(u), y + r * s * np.sin(u)) for s in (.55, .85, 1.1, 1.5) for u in a])
    s = np.clip(1.5 - np.hypot(p[:, 0] - x, p[:, 1] - y) / r, 0, 1) ** .7
    m.put("water", np.column_stack([p, np.full(len(p), z)]), t, np.repeat([(0, 0, 1.)], len(p), 0), p, tint=light(wet) + (light(dark) - light(wet)) * s[:, None], fade=.6 + .37 * s)


def _wading(m, edge, spot, water, paint):
    """Two round steps into the water at that spot of a pool's side. 90 triangles."""
    k = int(np.argmin(np.linalg.norm(edge - spot, axis=1)))
    way = edge[(k + 1) % len(edge)] - edge[k - 1]
    lathe(m, "pooltiles", [(1.2, BED), (1.2, water - .13), (.72, water - .13), (.72, water - .06), (0, water - .06)], *spot, 0, 16, limit=30,
          first=math.degrees(math.atan2(way[1], way[0])) - 10, sweep=200, tint=paint)


def rose(m, x, y, r, paints=("white", "navy"), points=8, inner=.32, turn=0., hoop=True):
    """A star laid in a pool's floor, each ray half light and half dark and every other one shorter, in a ring. 2 triangles a ray, the ring 48."""
    a, k = np.radians(turn + np.arange(points * 2) * 180 / points), np.arange(points * 2)
    far, z = r * np.where(k % 2, inner, np.where(k % 4, .66, 1.)), BED + .004
    p, n = np.array([(x, y, z), *np.column_stack([x + far * np.cos(a), y + far * np.sin(a), np.full(len(a), z)])]), points * 2
    for paint, tris in zip(paints, ([(0, 1 + (i - 1) % n, 1 + i) for i in range(0, n, 2)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(0, n, 2)])):
        m.put("pooltiles", p, tris, uv=p[:, :2], tint=paint)
    if hoop:
        b = np.radians(np.linspace(0, 360, 25))
        near, out = (np.column_stack([x + r * s * np.cos(b), y + r * s * np.sin(b), np.full(25, z)]) for s in (1.08, 1.2))
        m.quads("pooltiles", np.stack([near[:-1], out[:-1], out[1:], near[1:]], 1), tint=paints[1])


def stadium(long, wide, x=0., y=0., steps=8):
    """A pool with round ends."""
    r, half = wide / 2, (long - wide) / 2
    return np.concatenate([arc(r, -90, 90, steps, x + half, y), arc(r, 90, 270, steps, x - half, y)])


def kidney(long=10., wide=4., x=0., y=0., waist=.34, steps=36):
    """A pool like a kidney or a bean, its hollow side towards the house."""
    a = np.linspace(0, 2 * math.pi, steps, endpoint=False)
    px, py = np.cos(a) * long / 2, np.sin(a) * wide / 2
    return np.stack([x + px * (1 + .06 * np.sin(a)), y + py - waist * wide * np.cos(px / long * math.pi * .95) ** 2 * (np.sin(a) * .5 + .5)], -1)


def pool_lamps(m, spots):
    """Round lights in a pool's side under water: (x, y, which way they shine in degrees from +y)."""
    for x, y, turn in spots:
        with m.at(x, y, BED + .09, turn=turn), m.at(tip=-90):
            lathe(m, "lamp", [(.06, .02), (0, .035)], seg=10, tint="#d8f4f0"), lathe(m, "steel", [(0, 0), (.08, 0), (.08, .02), (.06, .025)], seg=10, tint="silver")


# beds and what grows in them --------------------------------------------------------------------------------------------

def bed(m, x0, y0, x1, y1, high=.16, stuff="stone", tint="chalk", edge=.12, z=FLOOR, open_=""):
    """A flower bed on the terrace: a kerb round it and earth in it. open_ names sides without a kerb, where it ends at a wall: l, r, f (+y), k."""
    for side, lo, hi in (("l", (x0, y0), (x0 + edge, y1)), ("r", (x1 - edge, y0), (x1, y1)), ("k", (x0 + edge, y0), (x1 - edge, y0 + edge)), ("f", (x0 + edge, y1 - edge), (x1 - edge, y1))):
        if side not in open_:
            box(m, stuff, (*lo, z - .04), (*hi, z + high), bevel=.012, cut=2.5, hide="b", tint=tint)      # a little in the floor, or one sees in under its edge
    floor(m, "soil", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z + high * .7, cut=1.)


def bismarck(m, size=1., leaves=17, tint="#a2b7b0", trunk=.55):
    """A silver fan palm, the sort that stands in front of every good house on the islands: folded blue-white fans on long stalks. They are cut out of cloth, for the
    shared palms can only be made darker. 850 triangles, three metres across."""
    k = cloth.CELLS["plain"][0]
    spot, foot = np.array([(k % 4 + .5) / 4, (3.5 - k // 4) / 4]), np.array([0, 0, trunk * size])
    lathe(m, "stucco", [(.2 * size, 0), (.15 * size, trunk * size * .5), (.19 * size, trunk * size), (0, trunk * size + .1)], seg=8, limit=40, tint="#857a68")
    for j in range(leaves):
        a, high = math.radians(137.5 * j + m.rnd(-12, 12)), np.interp(j / (leaves - 1), (0, .3, 1), (1.4, .95, -.02)) + m.rnd(-.07, .07)
        way, long = np.array([math.cos(a) * math.cos(high), math.sin(a) * math.cos(high), math.sin(high)]), size * m.rnd(.72, .95)
        tip = foot + way * long - (0, 0, .1 * long * math.cos(high))
        beam(m, "stucco", tuple(foot), tuple(tip), .05 * size, .022 * size, bevel=0, cut=9., end="none", tint="#9fb09a")
        _fan(m, tip, unit(way - (0, 0, .42 * math.cos(high))), size * m.rnd(.62, .76), spot, tint, m.rnd(.8, 1.04))


def _fan(m, at, head, r, spot, tint, tone, fingers=17):
    """One leaf, pleated like a paper fan: a fold for each finger round the end of its stalk, light on one side and dark on the other, the tips hanging. 34 triangles."""
    side = unit(np.cross(head, (0, 0, 1.)) + (1e-6, 0, 0))
    up = np.cross(side, head)
    t = np.radians(np.linspace(-142, 142, 2 * fingers + 1))
    tips, back = np.arange(len(t)) % 2, (t / t[-1]) ** 2
    far = r * np.where(tips, 1 + m.dice.uniform(-.07, .05, len(t)), .74) * (1 - .22 * back)
    lift = r * (np.where(tips, -.1, .05) - .2 * np.cos(t) ** 2 - .1 * np.sin(t) ** 2 * (1 - back))
    round_ = np.outer(np.cos(t), head) + np.outer(np.sin(t), side)
    rim = at + far[:, None] * round_ + np.outer(lift, up)
    k = np.arange(2 * fingers)
    p = np.stack([np.broadcast_to(at, (len(k), 3)), rim[1:], rim[:-1]], 1)
    lean = np.where(k % 2, .5, -.5)[:, None] * (np.outer(-np.sin(t), head) + np.outer(np.cos(t), side))[:-1]
    n = unit(up + lean)[:, None].repeat(3, 1)
    dark = np.stack([np.full(len(k), .42), np.where(k % 2, .78, 1.04), np.where(k % 2, 1.04, .78)], 1) * np.where(k % 2, .86, 1.)[:, None]
    m.put("atlas_cloths", p.reshape(-1, 3), np.arange(3 * len(k)).reshape(-1, 3), n.reshape(-1, 3), np.tile(spot, (3 * len(k), 1)) + .02 * np.tile([(0, 0), (1, 0), (0, 1)], (len(k), 1)),
          tint=light(tint) * (dark * tone).reshape(-1, 1))


GREEN = {
    "bismarck": lambda m, s, p: bismarck(m, s),
    "areca": lambda m, s, p: plants.areca(m, 2.2 * s, 7 if s > 1 else 6, plain=p), "banana": lambda m, s, p: plants.banana(m, 2.9 * s, plain=p),
    "traveller": lambda m, s, p: plants.traveller(m, 4.2 * s, plain=p), "silver": lambda m, s, p: plants.fanpalm(m, 1.5 * s, silver=True, trunk=.5 * s, plain=p),
    "fan": lambda m, s, p: plants.fanpalm(m, 1.3 * s, plain=p), "fern": lambda m, s, p: gardens.fern(m, 1.1 * s, plain=p), "monstera": lambda m, s, p: gardens.leafy(m, "monstera", .8 * s, plain=p),
    "heart": lambda m, s, p: gardens.leafy(m, "heart", 1. * s, 10, .46 * s, plain=p), "agave": lambda m, s, p: gardens.spiky(m, "agave", 1.1 * s, plain=p),
    "ti": lambda m, s, p: gardens.spiky(m, "ti", .8 * s, .25 * s, plain=p), "aloe": lambda m, s, p: gardens.spiky(m, "aloe", .6 * s, plain=p), "yucca": lambda m, s, p: gardens.spiky(m, "yucca", 1. * s, .8 * s, plain=p),
    "snake": lambda m, s, p: gardens.spiky(m, "snake", .7 * s, plain=p), "bromeliad": lambda m, s, p: gardens.spiky(m, "bromeliad", .6 * s, plain=p),
}


def grow(m, *spots, z=FLOOR + .1, full=()):
    """Plants where they stand: (kind, x, y, size). Kinds are those of GREEN, any bush of plants.BUSHES, or a pot's plant as pot:geranium. full lists those, counted
    from 0, that get all their leaves, for the ones people walk past."""
    for k, (kind, x, y, size) in enumerate(spots):
        plain = k not in full
        with m.at(x, y, z, turn=0 if kind == "traveller" else m.rnd(0, 360)):
            if kind in GREEN:
                GREEN[kind](m, size, plain)
            else:
                plants.bush(m, kind, 1.1 * size, size, plain=plain)


def boulder(m, x, y, s, z=FLOOR - .2, high=1., tint="#8a857c", rough=.05, stuff="stone", seg=12):
    """A stone: a ball from which the sea or a crowbar has struck a dozen flat pieces, none of them quite even. 130 triangles."""
    up, a = np.meshgrid(np.radians((-14, 8, 28, 48, 68, 90)), np.linspace(0, 2 * math.pi, seg + 1), indexing="ij")
    way = np.stack([np.cos(up) * np.cos(a), np.cos(up) * np.sin(a), np.sin(up)], -1)
    flats = m.dice.normal(0, 1, (12, 3)) * (1, 1, .8)
    flats /= np.linalg.norm(flats, axis=1, keepdims=True)
    cut = m.dice.uniform(.82, 1.02, 12) / np.clip(way @ flats.T, .3, None)
    far = np.minimum(-np.log(np.exp(-16 * cut).sum(-1)) / 16, 1.1)
    far = far * (1 + rough * np.sin(way @ m.dice.normal(0, 3., (3, 4)) + m.dice.uniform(0, 6.28, 4)).sum(-1))
    far[:, -1] = far[:, 0]
    skin = np.stack([np.cos(a), np.sin(a)], -1) * (math.pi / 2 - up)[..., None] * s
    with m.at(x, y, z, turn=m.rnd(0, 360), tip=m.rnd(-9, 9)):
        m.grid(stuff, way * far[..., None] * s * (m.rnd(1., 1.25), 1., high), uv=skin + m.dice.uniform(0, 5, 2), tint=tint, vary=.12)


def turf(m, name, x0, y0, x1, y1, count, size=.25, z=FLOOR + .1):
    """Low plants scattered over a bed: grass, geranium, periwinkle and the like."""
    gardens.tuft(m, name, np.column_stack([m.dice.uniform(x0, x1, count), m.dice.uniform(y0, y1, count), np.full(count, z)]), size, 3)


def pot(m, x, y, plant="areca", size=1., kind="bowl", wide=.62, high=.5, tint=None, z=FLOOR, full=False):
    """A big pot with a plant in it."""
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        top, _ = gardens.pot(m, kind, wide, high, tint, plain=not full)
        with m.at(0, 0, top):
            if plant in GREEN:
                GREEN[plant](m, size, not full)
            elif plant in ("geranium", "periwinkle", "grass"):
                gardens.tuft(m, plant, np.column_stack([m.dice.normal(0, wide * .17, (5, 2)), np.zeros(5)]), .34 * size, 4)
            else:
                plants.bush(m, plant, .95 * size, .8 * size, plain=not full)


def trough(m, x, y, plants_=("fan",), size=1., w=.55, d=.55, high=.55, tint="#c4663a", z=FLOOR, turn=0., stuff="stone", full=False):
    """A square planter, or a long one with several plants in a row. 40 triangles and what grows in it."""
    with m.at(x, y, z, turn=turn):
        for lo, hi, hide in (((-w / 2, -d / 2), (w / 2, d / 2), "bt"), ((-w / 2 - .02, -d / 2 - .02), (w / 2 + .02, d / 2 + .02), "")):
            box(m, stuff, (*lo, 0 if hide == "bt" else high - .07), (*hi, high - .07 if hide == "bt" else high), bevel=.008, cut=2., hide=hide, tint=tint)
        m.quads("soil", [[(.05 - w / 2, .05 - d / 2, high + .004), (w / 2 - .05, .05 - d / 2, high + .004), (w / 2 - .05, d / 2 - .05, high + .004), (.05 - w / 2, d / 2 - .05, high + .004)]], tint="#8a7862")
        for k, kind in enumerate(plants_):
            with m.at((k + .5) * w / len(plants_) - w / 2, 0, high, turn=m.rnd(0, 360)):
                GREEN[kind](m, size, not full) if kind in GREEN else plants.bush(m, kind, .95 * size, .85 * size, plain=not full)


def hedge(m, a, b, high=.8, deep=.5, z=FLOOR, kind="glossy", plain=True):
    with m.at(0, 0, z):
        plants.hedge(m, a, b, high, deep, kind, plain)


def fig(m, a, b, spots, plain=True):
    """Creeping fig on the terrace wall from a to b: (metres from a, height of its foot, wide, high, how much it covers)."""
    with m.along(a, b):
        for x, z, wide, high, cover in spots:
            with m.at(x, -.01, z):
                gardens.fig(m, wide, high, cover, plain)


def splashed(m, a, b, strength=.5, z=0., high=.5):
    """Rain splash and dust up a terrace wall, at the height the ground has by the street."""
    with m.along(a, b):
        band(m, "splash", 0, math.dist(a, b), z, high, strength)


def oblong_pool(x0, y0, x1, y1, r=.3, steps=2):
    return rounded(x1 - x0, y1 - y0, r, steps, (x0 + x1) / 2, (y0 + y1) / 2)

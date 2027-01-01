"""What keeps boats away from Cayo Secreto: crossed rails standing in the shallows, and a fence that floats outside them.

Both stand there more than a hundred times, so what is on them has to bear being seen twice.
"""
import numpy as np

from parts import docks, fittings, gardens, lamps, signs, steel, yard_fences
from shop.mesh import unit
from shop.order import model
from shop.outline import creased
from shop.solids import extrude, lathe, rod

# crossed rails -------------------------------------------------------------------------------------------------

SEA = 1.36                                                  # most of them stand in so much water; they all stand on the bed
TIP, TOP = 1.58, 3.38                                       # how far out and how high the points reach
RAIL = [(-.075, -.08), (.075, -.08), (.075, -.066), (.012, -.045), (.012, .035), (.038, .045), (.038, .075), (.028, .085), (-.028, .085), (-.038, .075),
        (-.038, .045), (-.012, .035), (-.012, -.045), (-.075, -.066)]          # a railway rail: foot, web and head


@model("sol_secreto_boat_trap_01", dirt=1., ground=None)
def boat_trap(m, n):
    """Three lengths of old railway set crosswise in a lump of concrete, their ends burnt to points."""
    with docks.weedy(m, .52, .5):
        lump(m)
    with docks.weedy(m, SEA, .36):
        for k in range(3):
            with m.at(turn=120 * k + 8):
                rail(m, k)
        collar(m)
    wires(m)
    weed(m)


def lump(m):
    """Cast in a box of boards on a beach and dropped over the side: its corners are broken, its top is rough."""
    rings = []
    for half, z in ((1.16, -.6), (1.1, .34), (1.0, .46)):
        c = .2 if z < .4 else .3
        ring = np.array([(half, -half + c), (half, half - c), (half - c, half), (c - half, half), (-half, half - c), (-half, c - half), (c - half, -half), (half - c, -half)])
        rings.append(np.column_stack([ring, np.full(8, z)]) + m.dice.normal(0, .022, (8, 3)))
    for low, up in zip(rings, rings[1:]):
        for j in range(8):
            i = (j + 1) % 8
            m.quads("form", [[low[j], low[i], up[i], up[j]]], tint="#b3ada0", vary=.05)
    top = np.append(rings[-1], [[.1, -.05, .6]], 0)
    m.put("cement", top, [(j, (j + 1) % 8, 8) for j in range(8)], tint="#a9a496")
    for x, y, turn in ((.55, .74, 20), (-.7, -.5, 75)):                       # the loops it hung by
        with m.at(x, y, .42, turn=turn):
            a = np.linspace(0, np.pi, 6)
            steel_loop = np.stack([.13 * np.cos(a), 0 * a, .2 * np.sin(a) - .02], -1)
            for p, q in zip(steel_loop, steel_loop[1:]):
                more = unit(q - p) * .0055                                # they run into one another, or the bends gape
                rod(m, "rust", p - more, q + more, .014, 5, end="none")


def rail(m, k):
    """One rail, leaning over the middle and past it. They miss each other by a hand, so that they lie in each other's arms. The last one a boat has bent."""
    look, up = dict(tint=("#ffe0c8", "#dfc0ac", "#ffe8d2")[k], vary=.03), (0, 1, 0) if k == 1 else None
    way = [along(k, s) for s in (0, .62, .86, 1)]
    shape = creased(np.array(RAIL), limit=30)
    for j, (a, b) in enumerate(zip(way, way[1:])):
        last = j == 2
        if k == 2 and not last:                                                # where the boat bent it, so that the joint doesn't gape
            b = b + (b - a) / np.linalg.norm(b - a) * .045
        extrude(m, "rust", shape, a, b, up=up, cut=1.3, end="flat" if last else "none", taper=.2 if last else 1., **look)
    for a, b, up_to in ((along(k, .66), way[2], 1.), (way[2], way[3], .24)):                                      # gulls sit on two of them, and a boat has left its paint on the third
        extrude(m, "wallpaint", creased(np.array(RAIL) * 1.07, limit=30), a, b, up=up, cut=.6, end="none", taper=up_to, tint=("chalk", "sky", "chalk")[k])
        thinned(m.piles["wallpaint"], along(k, .64), along(k, .9), (.62, .8, .6)[k])


def thinned(pile, low, high, much):
    """Lets the last thing laid down fade out towards its lower end."""
    share = (pile.p[-1][:, 2] - low[2]) / (high[2] - low[2])
    pile.c[-1][:, 3] = np.clip(share, 0, 1) * much


def along(k, s):
    """Where a rail is at a share of its length, in its own frame."""
    bend = (0, 0, .34)[k] * max(s - .62, 0)
    return np.array([-.98 + s * (TIP - .07 * k + .98), .1 + bend * 1.2, .32 + s * (TOP - .14 * k - .32) - bend * .5])


def collar(m):
    """Where they cross they are welded to bent plates and wound with chain."""
    z = 1.66
    for k in range(3):
        with m.at(0, 0, z, turn=120 * k + 68):
            steel.gusset(m, (0, -.2, .02), (1, 0, 0), (0, -1, .25), .34, .3, .016, tint="#8a4a2c", plain=True)
    for dz, r in ((-.17, .25), (-.03, .235)):
        a = np.linspace(0, 2 * np.pi, 5)
        ring = np.stack([r * np.cos(a), r * np.sin(a), z + dz + .03 * np.sin(a + dz * 20)], -1)
        for p, q in zip(ring, ring[1:]):
            fittings.chain(m, p, q, .01, .017, "rust", "#cfae98")


def points_at(share):
    """Where the three rails are at a share of their length, in the model's frame."""
    a, p = np.radians(120 * np.arange(3) + 8), np.array([along(k, share) for k in range(3)])
    return np.stack([p[:, 0] * np.cos(a) - p[:, 1] * np.sin(a), p[:, 0] * np.sin(a) + p[:, 1] * np.cos(a), p[:, 2]], -1)


def wires(m):
    """Barbed wire from point to point, and what it has caught: a rag of fishing net."""
    for share, sag in ((.91, .05), (.8, .09), (.72, .03)):
        p = points_at(share)
        yard_fences.barbed(m, [*p, p[0]], sag, "#8e7463", thread=share > .9)
    a, b = points_at(.91)[:2]
    s, d = np.meshgrid(np.linspace(.12, .78, 6), np.linspace(0, 1, 4))
    drop = (.5 + .34 * np.sin(s * 9) + .2 * s) * d
    p = a + (b - a) * s[..., None] + np.stack([.07 * np.sin(s * 14) * d, .07 * np.cos(s * 11) * d, -drop - .05 * np.sin(s * np.pi)], -1)
    m.grid("net", p, tint="#9fb9ae")


def weed(m):
    """Long weed on the concrete and on the rails just under the surface."""
    for k in range(3):
        with m.at(turn=120 * k + 8):
            s = m.dice.uniform(.06, .32, 7)
            at = np.array([along(k, v) for v in s]) + np.outer(m.dice.choice((-.05, .05), 7), (0, 1, 0))
            gardens.seaweed(m, at, np.column_stack([m.dice.normal(0, .3, 7), np.sign(at[:, 1] - .1), 0 * s]), .34, m.pick(("wrack", "gutweed")), .1)
    a = m.dice.uniform(0, 2 * np.pi, 12)
    edge = 1.02 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a)))
    edge = np.minimum(edge, 1.25)
    gardens.seaweed(m, np.stack([edge * np.cos(a), edge * np.sin(a), 0 * a + .4], -1), np.stack([np.cos(a), np.sin(a), 0 * a], -1), .4, "wrack", 1., plain=True)


# the floating fence ----------------------------------------------------------------------------------------------

LONG, R = 1.2, .42                                          # half a float's length and how thick it is
FLOATS = (("gloss", "#cf5f22", .04, 2., 9), ("steel", "#9b9d99", -.03, -3., 40), ("plastic", "#dd8448", .07, 1., -14), ("steel", "#777c7c", 0., -1.5, 70))          # stuff, paint, how high it rides, how it pitches and how far it has rolled
SPOTS = (-4.5, -1.5, 1.5, 4.5)


@model("sol_secreto_boom_01", dirt=1.1, ground=None)
def boom(m, n):
    """Twelve metres of it. Out to sea is +y, and the next length hangs on at either end."""
    with docks.weedy(m, 0., .17):
        for x, (stuff, tint, up, tip, roll) in zip(SPOTS, FLOATS):
            with m.at(x, 0, up, lean=tip):
                hull(m, stuff, tint, roll)
    for k, (x, (*_, up, tip, _)) in enumerate(zip(SPOTS, FLOATS)):
        with m.at(x, 0, up, lean=tip):
            saddle(m, k)
            droppings(m)
            skirt(m)
    couplings(m)
    fence(m)


def hull(m, stuff, tint, roll):
    """A float: two dished ends, two raised hoops, a seam, and where the paint has gone."""
    line = [(0, 0), (.2, .0), (.34, .05), (.405, .12), (R, .2), (R, .74), (.445, .76), (.445, .81), (R, .83), (R, 1.57), (.445, 1.59), (.445, 1.64), (R, 1.66), (R, 2.2), (.405, 2.28), (.34, 2.35), (.2, 2.4), (0, 2.4)]
    with m.at(-LONG, 0, 0, lean=90), m.at(turn=roll):
        lathe(m, stuff, line, seg=12, limit=50, tint=tint, vary=.03)
        for a, b in ((.15, .75), (.82, 1.58), (1.65, 2.25)) if stuff != "plastic" else ():
            lathe(m, "rustspots", [(R + .004, a), (R + .004, b)], seg=12, limit=90, fade=.5 if stuff == "gloss" else .58)


def droppings(m):
    """What the gulls leave runs down both sides from the top, thick under the spikes and the wires where they sit, and thins out."""
    for x, wide in ((m.rnd(-.9, -.72), .5), (m.rnd(-.15, .2), .62), (m.rnd(.72, .9), .46)):
        u, a = np.meshgrid(np.linspace(-1, 1, 4), np.linspace(-1, 1, 6))
        reach = m.rnd(.7, 1.05)
        p = np.stack([x + u * wide / 2, (R + .006) * np.sin(a * reach + .12), (R + .006) * np.cos(a * reach + .12)], -1)
        fade = np.clip(1.05 - .55 * u ** 2 - .62 * np.abs(a) + m.dice.uniform(-.2, .2, a.shape), 0, 1)
        fade[[0, -1]] *= .3
        fade[:, [0, -1]] = 0
        m.grid("wallpaint", p, uv=np.stack([p[..., 0] * 4, a * 1.1], -1) + m.dice.uniform(0, 5, 2), tint="chalk", fade=fade.ravel())


def saddle(m, k):
    """Two straps round the float carry a channel, and that carries the post, its stays and the spikes to seaward."""
    for x in (-.62, .62):
        with m.at(x, 0, 0, lean=90), m.at(turn=FLOATS[k][-1]):          # its corners over the float's own, so that it lies close all round
            lathe(m, "rust", [(R + .007, -.045), (R + .007, .045)], seg=12, limit=90, tint="#d6bfae")
    steel.bar(m, (-.8, 0, R + .035), (.8, 0, R + .035), "u", .05, .11, .008, roll=90, tint="#cdb8aa", stuff="rust")
    rod(m, "steel", (0, 0, R), (0, 0, 1.9), .032, 7, tint="#8b8f8d")
    for x in (-.62, .62):
        rod(m, "steel", (x, 0, R + .06), (0, 0, 1.3), .016, 5, end="none", tint="#8b8f8d")
    for x in (-.62, .62) if k % 2 else (0,):
        rod(m, "rust", (x, 0, R + .02), (x * 1.1, 1.26, 1.16), .045, 6, taper=.12, tint="#c4ac9c")
        rod(m, "rust", (x, .36, .2), (x * 1.05, .74, .85), .022, 5, tint="#c4ac9c")


def skirt(m):
    """Weed hanging under the float, longer than anything that has to look clean would allow."""
    x, side = m.dice.uniform(-1.05, 1.05, 12), np.where(np.arange(12) % 2, 1, -1)
    down = m.dice.uniform(.05, .3, 12)
    out = np.sqrt(R * R - down * down)
    gardens.seaweed(m, np.stack([x, side * out, -down], -1), np.stack([0 * x, side * out / R, -down / R], -1), .5, "wrack", R, plain=True)
    gardens.seaweed(m, np.stack([x[:4] + .1, side[:4] * R, 0 * x[:4]], -1), np.stack([0 * x[:4], side[:4], 0 * x[:4]], -1), .26, "gutweed", R, plain=True)


def couplings(m):
    """Chain from float to float, a ring at each end for the next length."""
    for a, b in ((-6.02, -5.66), (-3.34, -2.66), (-.34, .34), (2.66, 3.34), (5.66, 6.02)):
        fittings.chain(m, (a, 0, .04), (b, 0, .04), .05 if b - a > .5 else .0, .019, "rust", "#a58d7e")
    for x in SPOTS:
        for s in (-1, 1):
            fittings.hoop(m, (x + s * 1.22, 0, .04), (0, 1, 0), .07, .016, "rust", 7, "#a58d7e")


def fence(m):
    """Chain-link from post to post, pushed about by seas and boats, between a wire rope and a barbed one."""
    x = np.linspace(-6, 6, 13)
    top, sway = 1.82 - .05 * np.sin((x + 6) / 3 * np.pi + np.pi / 2) ** 2, .05 * np.sin(x * 1.9) * np.cos((x + 4.5) / 3 * np.pi / 2) ** 2
    up = np.linspace(0, 1, 4)[:, None]
    p = np.stack(np.broadcast_arrays(x, sway * np.sin(up * np.pi) * 2.2, .5 + (top - .5) * up), -1)
    m.grid("mesh", p, tint="#8d877a")
    for z, tone in ((1.83, "#8f8f88"), (1.4, "#8f8f88"), (.95, "#8f8f88"), (.5, "#8f8f88")):
        for a, b in zip((-6, *SPOTS), (*SPOTS, 6)):
            fittings.cable(m, (a, 0, z), (b, 0, z), .05 if z > 1 else .02, .009, tone, n=3 if z > 1 else 2)
    yard_fences.barbed(m, [(v, 0, 1.96) for v in (-6, *SPOTS, 6)], .05, "#8e7463")
    with m.at(-3., .03, 1.34, turn=180, lean=2.5):
        signs.lettered(m, (("ZONA", "block", "red", 0, .1, .5, .12), ("MILITAR", "block", "red", 0, -.07, .5, .12)), .62, .44, tint="chalk", age=.2, back=True)
    lathe(m, "iron", [(0, 1.88), (.08, 1.88), (.08, 1.91), (0, 1.91)], 1.5, 0, 0, 7, tint="black")
    lamps.beacon(m, 1.5, 0, 1.91, .06, "red", lights=False)

"""The fourth has no hut at all: sacks, drums and the mainsail of something that sank. Its keeper sits in a barber's chair, which he has had painted gold,
under a lamp from the ballroom of the old hotel, and one pays him on one's feet."""
import math

import numpy as np

from parts import birds, cloth, fittings, military, props, yard_more
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, rod, tube

from . import fights_fire as fires
from . import fights_post as base
from . import fights_round as rounds

X0, X1, BACK, FRONT = -4.05, -1.45, -1.95, .72
GOLD, RED, SAIL = "#d0a63c", "#9a3830", "#d2c5a2"


def post(m):
    """All of it: the hut, what is in it, the yard, the pole."""
    walls(m), sail(m), throne(m, -2.75, -.75, 8), court(m), yard(m)
    base.pole(m, ("#d0a63c", "#2b2826"), 79, "sack", "PAGUE", "rags")


def walls(m):
    """Sacks on three sides, breast-high to the road and higher behind, drums at the corners, rails and ply for a counter."""
    rounds.wall(m, ((X1 - .1, BACK), (X0, BACK), (X0, FRONT - .3)), 1.5, worn=.15, much=0), rounds.wall(m, ((X0 + .35, FRONT), (X1 - .15, FRONT)), .82, worn=.05)
    for x, y, tint in ((X0 - .02, FRONT - .02, "#3f6f63"), (X1 + .08, FRONT - .05, RED), (X1 + .1, BACK + .1, "#4c5358")):
        rounds.drum(m, x, y, 0, tint=tint, fill="concrete", rusty=.6, seg=16)
    beam(m, "dock", (X0 - .1, FRONT - .06, .915), (X1 + .25, FRONT - .05, .915), .36, .045, None, .006)
    with m.at(-2.75, FRONT + .58, .0, turn=180, tip=-15):
        box(m, "paint", (-.82, 0, 0), (.82, .025, .66), .004, tint="#2b2826"), flat(m, "gloss", [(GOLD, moved(lay("PEAJE REAL", "western", fit=(1.4, .2)), 0, .44)), ("#dcd3bd", moved(lay("De rodillas: mitad de precio", "script", fit=(1.3, .12)), 0, .17))], -.0015)


def sail(m):
    """A gaff sail on five poles: seams, a patch, a number of four figures, its ropes made fast to drums and pegs."""
    posts = ((X0 - .1, BACK - .05, 2.75), (X1 + .15, BACK - .05, 2.66), (X1 + .2, FRONT + .15, 2.36), (X0 - .1, FRONT + .15, 2.44))
    for x, y, z in posts:
        rod(m, "bare", (x, y, 0), (x, y, z + .12), .042, 8, taper=0.81, tint="#8f7c62")
        fittings.hoop(m, (x, y, z), (0, 0, 1), .05, .012, "rope", 8, "#b0a587")
    u, v = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 13))
    c = np.array(posts)
    flat_ = ((1 - u) * (1 - v))[..., None] * c[0] + (u * (1 - v))[..., None] * c[1] + (u * v)[..., None] * c[2] + ((1 - u) * v)[..., None] * c[3]
    sag = .36 * np.sin(np.pi * u) ** .8 * np.sin(np.pi * v) ** .8 - .05 * np.sin(u * 21) * np.sin(np.pi * v)
    flat_[..., 2] -= sag
    for a, b, k in ((v, u, 1), (1 - v, u, -1)):                                    # the edges draw in between the poles
        flat_[..., 1] += k * .2 * np.sin(np.pi * b) * np.clip(1 - a * 4, 0, 1)
    cloth.sheet(m, flat_, "plain", SAIL)
    for k in (3, 7, 11):
        tube(m, "canvas", flat_[:, k] + (0, 0, .004), .006, 4, end="none", tint="#a89b78")
    tube(m, "rope", np.concatenate([flat_[0], flat_[1:, -1], flat_[-1, -2::-1], flat_[-2::-1, 0]]), .012, 5, end="none", tint="#b0a587")
    flat(m, "gloss", [(RED, lay("R 27", "stencil", fit=(1.2, .42)))], over=lambda q: (_on(flat_, .5 - q[:, 0] / 2.7, .5 - q[:, 1] / 2.7) + (0, 0, .012), np.repeat([[0, 0, 1.]], len(q), 0)))
    drop = np.array([[(X0 - .1 + (X1 - X0 + .25) * t, BACK - .1 + .05 * np.sin(t * 22) * (1 - s * .5), 2.7 - .09 * t - 1.35 * s) for t in np.linspace(0, 1, 17)] for s in np.linspace(0, 1, 5)])
    cloth.sheet(m, drop, "roses", "#b99ab0")


def _on(net, u, v):
    """Places on a net of points, between its knots."""
    rows, cols = net.shape[:2]
    a, b = np.clip(u, 0, 1) * (cols - 1), np.clip(v, 0, 1) * (rows - 1)
    i, j = np.minimum(a.astype(int), cols - 2), np.minimum(b.astype(int), rows - 2)
    s, t = (a - i)[:, None], (b - j)[:, None]
    return (net[j, i] * (1 - s) + net[j, i + 1] * s) * (1 - t) + (net[j + 1, i] * (1 - s) + net[j + 1, i + 1] * s) * t


def throne(m, x, y, turn):
    """A barber's chair: a dish of iron, a pump column, a seat and back of split leather, arms with porcelain ends, a foot rest with its maker's name worn off."""
    with m.at(x, y, .1, turn=turn):
        lathe(m, "chrome", [(.34, 0), (.34, .03), (.26, .06), (.11, .1), (.08, .14), (.08, .36), (.13, .4), (0, .4)], seg=20, limit=45, tint=GOLD)
        box(m, "chrome", (-.27, -.25, .4), (.27, .27, .46), .02, tint=GOLD), cloth.cushion(m, 0, .02, .47, .52, .5, .13, what="plain", tint=RED)
        with m.at(0, -.25, .5, tip=12):
            box(m, "chrome", (-.27, -.06, 0), (.27, -.02, .72), .02, tint=GOLD), box(m, "chrome", (-.13, -.05, .7), (.13, -.01, .98), .02, tint=GOLD)
            with m.at(0, .0, .36, tip=90):
                cloth.cushion(m, 0, 0, -.03, .48, .6, .1, what="plain", tint=RED)
            with m.at(0, .0, .9, tip=90):
                cloth.cushion(m, 0, 0, -.03, .26, .17, .08, what="plain", tint=RED)
        for s in (1, -1):
            tube(m, "chrome", fittings.bend([(s * .3, -.24, .46), (s * .31, -.24, .72), (s * .31, .2, .72), (s * .3, .2, .44)], .07, 3), .022, 8, tint=GOLD)
            box(m, "canvas", (s * .31 - .045, -.2, .735), (s * .31 + .045, .17, .78), .02, tint=RED)
            beam(m, "chrome", (s * .2, .26, .42), (s * .2, .5, .14), .03, .03, None, .004, tint=GOLD)
        box(m, "chrome", (-.25, .42, .1), (.25, .62, .13), .012, tint=GOLD), box(m, "rubber", (-.21, .44, .13), (.21, .6, .137), 0)
        rod(m, "chrome", (.1, 0, .3), (.42, .05, .42), .014, 7, tint=GOLD), rod(m, "gloss", (.42, .05, .42), (.47, .058, .44), .026, 9, tint="#e6dfca")


def court(m):
    """Carpets on pallets, the lamp from the ballroom, a radio, crates for those who have business."""
    with m.at(-2.75, -.7, 0, turn=2):
        yard_more.pallets(m, 1, -.6, .35, 0, 0, loose=0), yard_more.pallets(m, 1, .62, .35, 0, 0, loose=0), yard_more.pallets(m, 1, -.6, -.62, 0, 0, loose=0), yard_more.pallets(m, 1, .62, -.62, 0, 0, loose=0)
    u, v = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(1, -1, 9))
    top = np.where((np.abs(u) < .93), .152, .152 - .9 * np.clip(np.abs(u) - .93, 0, 1)) + .006 * np.sin(u * 9 + v * 4)
    cloth.sheet(m, np.stack([-2.75 + u * 1.25, -.55 + v * .85, top], -1), "roses", "#c98a7a")
    lamp(m, -2.75, -.1, 2.12)
    props.prop(m, "crate_army", X0 + .55, -1.35, 0, 90), props.prop(m, "crate_army", X0 + .55, -1.35, .3, 84, light=True), props.prop(m, "radio", X0 + .55, -1.3, .6, 290, light=True, size=.9)
    props.prop(m, "stool_white", X1 - .4, -.3, 0, 20, light=True), props.prop(m, "ammo_box", X1 - .55, FRONT - .08, .94, 20), props.prop(m, "jug", X0 + .8, FRONT - .06, .94, 70, light=True)
    base.cards(m, -2.5, FRONT - .05, .939, 6, .12)


def lamp(m, x, y, z):
    """Six brass arms with glass drops, two of them without a bulb, on a ship's chain."""
    with m.at(x, y, z):
        lathe(m, "chrome", [(0, -.42), (.03, -.4), (.05, -.34), (.02, -.3), (.03, -.18), (.055, -.14), (.02, -.08), (.015, .0), (0, .0)], seg=12, limit=50, tint=GOLD)
        for k in range(6):
            a = math.tau * k / 6
            way = np.array([math.cos(a), math.sin(a), 0])
            tube(m, "chrome", fittings.bend([way * .03 + (0, 0, -.3), way * .2 + (0, 0, -.38), way * .32 + (0, 0, -.34), way * .32 + (0, 0, -.22)], .07, 3), .009, 6, tint=GOLD)
            lathe(m, "chrome", [(.008, 0), (.04, .015), (.042, .02), (.0, .018)], *(way * .32 + (0, 0, -.22)), seg=10, tint=GOLD)
            if k % 3:
                rod(m, "lamp", way * .32 + (0, 0, -.2), way * .32 + (0, 0, -.13), .016, 7, taper=0.25)
            for t in (.14, .24, .32):
                rod(m, "chrome", way * t + (0, 0, np.interp(t, (.03, .2, .32), (-.28, -.34, -.33))), way * t + (0, 0, -.455), .002, 4, taper=6.0, tint="#dfe6e6")
    fittings.rope(m, [(x, y, z), (x, y, z + .06), (x + .01, y, z + .12)], .008, 5)


def yard(m):
    """Sacks for those who wait, the fire, two school chairs in front of the king, a net thrown over the spare drums, a hen that has run of the place."""
    rounds.wall(m, ((-.95, 1.06), (1.66, 1.06)), .82, worn=.35, tints=("#8f8a66", "#a39a72", "#7d7a58"))
    fires.fire(m, -.4, -.2, "tub", 5)
    for x, y, turn in ((.6, -.5, 78), (1.4, -.8, 20)):
        props.prop(m, "chair_cafe", x, y, 0, turn, light=True)
    with m.at(1.1, -1.7, 0):
        military.crates(m, 2, 1, 2, tins=1)
    rounds.tyres(m, 2, 2.35, -.6, 0, tread=False), birds.hen(m, .9, .2, 0, 120)
    with m.at(.35, -2.0, 0, turn=180):
        rod(m, "bare", (-1.0, 0, 0), (-1.0, 0, 2.2), .035, 7, taper=0.8, tint="#8f7c62"), rod(m, "bare", (1.0, 0, 0), (1.0, 0, 2.15), .035, 7, taper=0.8, tint="#8f7c62")
        cloth.sheet(m, np.array([[(-.95 + 1.9 * t, .04 * np.sin(t * 15 + s * 2) * (.3 + s), 2.08 - .06 * np.sin(np.pi * t) - 1.0 * s) for t in np.linspace(0, 1, 15)] for s in np.linspace(0, 1, 5)]), "palms", "#dcd3bd")

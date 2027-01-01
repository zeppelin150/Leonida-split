"""The town was going to have a new clinic. Its mixer, its blocks and its sign stand in the road now, and the sign still asks to be excused."""
import math

import numpy as np

from parts import props, wheels
from shop.colour import tint as light
from shop.finish import noise
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, rod, sweep, tube

from . import fights_gear as gear
from . import fights_fire as fires
from . import fights_heap as heap
from . import fights_round as rounds
from .fights_skin import sheet

ORANGE = "#c96a2c"


def street(m):
    """All of it, from the left to the right."""
    with m.at(-4.95, .12, 0, turn=-1.5):
        heap.blockwork(m, 2.6, lambda x: np.where(x < 1.9, 1.4, np.where(x < 2.3, 1.2, .8)), slots=((.8, 4), (1.6, 4)))
    beam(m, "dock", (-4.75, .12, .985), (-2.95, .08, .985), .16, .03, None, .003)
    with m.at(-1.72, -.02, 0, turn=184):
        mixer(m)
    sacks(m), sign(m), stores(m)
    heap.lumps(m, [(-.2, 1.2, .08), (.5, 1.55, .1), (-3.4, 1.1, .09), (2.3, 1.5, .07), (-4.4, 1.4, .06)])
    ready = heap.kits(m, 1)[0]
    m.place(ready, [(-4.2, 1.0, 0, 24), (-3.7, .85, 0, -50), (-2.9, 1.5, 0, 70)], vary=.06)
    with m.at(-3.0, .95, 0):                                                     # mortar that set where it was mixed
        puddle(m)
        props.prop(m, "spade", .15, .0, .52, 20, lean=62)
    props.prop(m, "bucket", -4.5, -.5, 0, 50, light=True), props.prop(m, "crate_army", -3.7, -.45, 0, 4, light=True)


def puddle(m):
    """A batch nobody used: a low heap with a crater for the water, run out further on one side than on the other, standing in its own grey stain."""
    a = np.linspace(0, math.tau, 27)
    way = np.stack([np.cos(a), np.sin(a)], -1)
    net = []
    for r, high in ((1, -.01), (.93, .035), (.72, .07), (.5, .15), (.36, .17), (.22, .1), (.0, .085)):
        q = way * r
        far = .58 + .3 * noise(np.column_stack([way * 1.3, 0 * a]), .8, 4) * r
        net.append(np.column_stack([q * far[:, None], high * (.7 + .6 * noise(np.column_stack([q * .6, 0 * a]), .16, 9)) * (r < 1) - .01 * (r == 1)]))
    m.grid("cement", np.array(net), tint="#d6d2c8")


def mixer(m):
    """A site mixer to tow: a pear-shaped drum tipped to one side in its yoke, its toothed ring, an engine under a tin hood, two car wheels and a tow bar.
    1.95 long, its mouth towards +y. 3,400 triangles."""
    for s in (-1, 1):
        beam(m, "steel", (-.78, s * .32, .46), (.78, s * .32, .46), .07, .09, None, .005, tint="#8a4f2a")
    for x in (-.75, .1, .75):
        beam(m, "steel", (x, -.36, .46), (x, .36, .46), .07, .07, None, .005, tint="#8a4f2a")
    with m.at(-.05, 0, 0, turn=90):
        for s in (1, -1):
            gear.wheel(m, s * .5, 0, .29, s, .29, .16, "#c9b25a", 6, lugs=False, seg=16)
        rod(m, "iron", (-.45, 0, .29), (.45, 0, .29), .03, 7, tint="#3a3530"), beam(m, "iron", (-.33, 0, .29), (-.33, 0, .45), .06, .05, (0, 1, 0), 0, tint="#3a3530"), beam(m, "iron", (.33, 0, .29), (.33, 0, .45), .06, .05, (0, 1, 0), 0, tint="#3a3530")
    tube(m, "steel", [(.7, 0, .46), (1.02, 0, .44), (1.1, 0, .4), (1.24, 0, .36)], .035, 8, tint="#8a4f2a"), rod(m, "iron", (.98, 0, .42), (.98, 0, .0), .022, 6, tint="#4a443c")
    for x in (.62, -.02):                                                              # the yoke
        beam(m, "steel", (x, -.24, .5), (x, 0, .98), .07, .05, (1, 0, 0), .005, tint=ORANGE), beam(m, "steel", (x, .24, .5), (x, 0, .98), .07, .05, (1, 0, 0), .005, tint=ORANGE)
    with m.at(.3, .0, .94, tip=-48):
        pear = [(0, -.42), (.2, -.42), (.3, -.36), (.42, -.1), (.425, .06), (.38, .2), (.27, .42), (.275, .44), (.25, .44), (.255, .42), (.36, .19), (.39, .02), (.25, -.3), (0, -.34)]
        lathe(m, "steel", pear, seg=22, limit=40, tint=ORANGE)
        low, high = np.array(pear[2:7]).T[::-1]
        sheet(m, lambda a, z: np.stack([(np.interp(z, low, high) + .003) * np.cos(a), (np.interp(z, low, high) + .003) * np.sin(a), z], -1), np.linspace(0, math.tau, 23), np.array([-.36, -.1, .06, .2, .31, .42]), (0, 0, 0),
              tint=splashed, lip=0)
        ring = [(.43, -.05), (.475, -.05), (.475, .0), (.43, .0)]
        lathe(m, "iron", ring, seg=22, limit=30, tint="#4a423a")
        for k in range(30):
            a = math.tau * k / 30
            beam(m, "iron", (.47 * math.cos(a), .47 * math.sin(a), -.025), (.5 * math.cos(a), .5 * math.sin(a), -.025), .04, .035, (0, 0, 1), 0, tint="#4a423a")
    hood(m), crank(m)


def splashed(p):
    """Orange paint under years of spilt concrete."""
    return np.where((.5 * noise(p, .3, 5) + .5 * noise(p, .1, 6))[:, None] > .5, np.asarray(light(ORANGE)), np.asarray(light("#a9a497")))


def hood(m):
    """The engine's house with its louvres, its tank and the chimney."""
    with m.at(-.5, 0, .5):
        shape = np.array([(-.24, 0), (.24, 0), (.24, .38), (.14, .5), (-.14, .5), (-.24, .38)])
        sweep(m, "steel", shape, [(.27, 0, 0), (-.24, 0, 0)], limit=20, tint=ORANGE)
        for s in (1, -1):
            for k in range(5):
                box(m, "iron", (-.16, min(s * .241, s * .252), .08 + .055 * k), (.18, max(s * .241, s * .252), .105 + .055 * k), 0, tint="#241f1b")
        flat(m, "steel", [("#2b2724", moved(lay("TRIUNFO 180", "block", fit=(.36, .055)), .02, .345))], -.2445)
        tube(m, "rust", [(-.1, .1, .48), (-.1, .1, .62), (-.16, .1, .7)], .02, 7, tint="#9c8272")


def crank(m):
    """The wheel that tips the drum."""
    with m.at(.78, -.1, .98, turn=90, tip=90):
        tube(m, "steel", [(.24 * math.cos(a), .24 * math.sin(a), 0) for a in np.linspace(0, math.tau, 19)], .012, 6, tint="#c9b25a", end="none")
        for k in range(3):
            a = math.tau * k / 3
            rod(m, "steel", (0, 0, 0), (.24 * math.cos(a), .24 * math.sin(a), 0), .009, 5, tint="#c9b25a")
        rod(m, "iron", (0, 0, 0), (0, 0, -.2), .02, 6, tint="#4a443c")


def sacks(m):
    """Cement that got rained on: the paper peels, the bag inside stays for ever."""
    for k, (x, y, z, turn) in enumerate(((.95, .05, 0, 88), (1.66, .1, 0, 93), (2.38, .05, 0, 90), (3.0, .12, 0, 84), (1.3, .08, .175, 90), (2.02, .04, .175, 94), (2.7, .1, .175, 87), (1.68, .05, .35, 92), (2.3, .08, .35, 86), (.95, -.42, 0, 90), (1.66, -.42, 0, 90), (2.4, -.4, 0, 92), (1.3, -.38, .175, 87), (2.0, -.4, .175, 90))):
        props.prop(m, "sack_cement", x, y, z, turn, light=True, tint="#c9c2b2" if k % 3 else "#a7a093")


def sign(m):
    """The site's board on the front of the sacks, and a smaller one by the gap."""
    with m.at(1.6, .78, 0, turn=180, tip=-19):
        box(m, "paint", (-1.0, 0, 0), (1.0, .03, .95), .004, tint="#ddd6c2"), box(m, "paint", (-1.0, -.006, .8), (1.0, 0, .95), 0, tint="#3a6a9e")
        flat(m, "gloss", [("#e6dfca", moved(lay("PROYECTO MUNICIPAL: CLÍNICA NUEVA", "block", fit=(1.8, .07)), 0, .875)), ("#2b3a4a", moved(lay("PERDONE LAS|MOLESTIAS", "block", fit=(1.5, .38)), 0, .5)), ("#6f6a5e", moved(lay("Fecha de entrega: pronto", "plain", fit=(1.2, .07)), 0, .16))], -.0085)
        heap.painted(m, "?", .84, .3, (.2, .3), "#a8332b", y=-.0095, runs=2)
        heap.patches(m, "chips", -.98, .98, .02, .78, .2, y=-.0105, cut=.3, low=.7)


def stores(m):
    """The right end: pipes of concrete full of earth, rods for reinforcing stuck in them, a wheelbarrow, shuttering."""
    for x in (4.15, 5.0):
        lathe(m, "concrete", [(.36, 0), (.4, .0), (.4, .12), (.37, .13), (.37, .78), (.31, .78), (.31, .68), (0, .72)], x, -.1, 0, seg=20, limit=40, tint="#aaa499")
        for k in range(7):
            a = k * 2.4
            rod(m, "rust", (x + .2 * math.cos(a), -.1 + .2 * math.sin(a), .65), (x + .28 * math.cos(a) + m.rnd(-.1, .1), -.1 + .3 * math.sin(a), m.rnd(1.05, 1.5)), .009, 5, tint="#a5796a")
    for k in range(3):
        beam(m, "dock", (3.55 + .02 * k, .42 + .06 * k, .1 + .2 * k), (5.45 + .03 * k, .46 + .06 * k, .11 + .2 * k), .19, .03, (0, 1, 0), .004, vary=.1)
    rounds.bags(m, [(4.0, .78, 0), (4.5, .8, 0), (5.0, .77, 0)], turn=3)
    with m.at(3.75, 1.6, 0, turn=170, tip=-27):
        heap.tin(m, 1.8, 1.6, "#8fa09a", kind="wave")
    wheels.wheelbarrow(m, 3.75, -1.3, 0, 30, tint=ORANGE, load="sand")
    fires.warning(m, 5.2, 1.8, "#c9702f"), props.prop(m, "barrel", 2.95, -1.45, 0, 20, light=True)

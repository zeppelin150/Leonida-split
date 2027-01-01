"""The taxi: it burned where it stood, and the street has been shut behind it ever since. Somebody brought a sofa."""
import numpy as np

from parts import furniture, military, props
from parts.yard_fences import razor
from shop.letters import flat, lay
from shop.solids import beam, box

from . import fights_fire as fires
from . import fights_heap as heap
from . import fights_round as rounds
from .fights_wreck import burnt


def street(m):
    """All of it, from the left to the right."""
    with m.at(-2.95, -.02, 0, turn=92):
        burnt(m)
    military.scorch(m, -2.9, .1, 5.2, 3., .004, .95, flat=True)
    with m.at(-3.5, 1.16, 0, turn=12, tip=12):            # the sign off its roof
        box(m, "plastic", (-.3, -.08, .01), (.3, .08, .2), .02, tint="#d8cba0"), flat(m, "plastic", [("#2b2724", lay("TAXI", "block", fit=(.4, .1)))], over=lambda q: (np.stack([-q[:, 0], 0 * q[:, 0] + .083, q[:, 1] + .1], -1), np.repeat([[0, 1., 0]], len(q), 0)))
    with m.at(1.56, -.12, 0, turn=183):
        furniture.sofa(m, 0, 0, 0, 1.75, tint="#6f5137", pillows=("#b5803c",))
        props.prop(m, "radio", -.72, .1, .58, 10, size=.7, light=True), props.prop(m, "crate_plastic", -1.15, .3, 0, 12, tint="#2f5f9e", light=True), props.prop(m, "ammo_box", -1.15, .3, .2, 40)
    with m.at(1.5, .72, 0, turn=178, tip=-14), m.at(-.02, 0, .47, lean=90), m.at(0, 0, -.98):
        heap.leaf(m, None, tint="#4f8580", age=.6)
    with m.at(1.5, .72, 0, turn=178, tip=-14):
        heap.painted(m, "NO PASE", 0, .46, (1.5, .42), "#e5dcc4", y=-.036)
    guard(m)
    rounds.tyres(m, 2, 3.02, .2, 0), rounds.tyres(m, 1, -5.1, 1.35, 0), rounds.tyres(m, 3, -5.15, -.95, 0)
    heap.scraps(m, -5, 2.5, 1, 2.1, 16), heap.lumps(m, [(-.9, 1.5, .1), (-1.3, 1.75, .07), (.5, 1.3, .08), (-4.1, 1.8, .12), (2.1, 1.6, .06), (.1, -1.1, .07)])


def guard(m):
    """The right end: two road blocks, a sheet of tin from the customs shed, sandbags, and wire over it all."""
    military.block(m, 1.45, .62, .78, 4.5, -.12, 0, 2, hazard=True), rounds.bags(m, [(3.72 + .5 * k, .5 + .03 * k, 0) for k in range(4)], turn=4), rounds.bags(m, [(3.97 + .5 * k, .52, .18) for k in range(3)], turn=-3)
    with m.at(3.72, 1.62, 0, turn=172, tip=-32):
        heap.tin(m, 1.75, 1.55, "#a08a72")
    beam(m, "dock", (3.0, 1.0, 0), (3.1, .15, 1.1), .09, .05, None, .004), beam(m, "dock", (3.8, .9, 0), (3.75, .2, 1.1), .09, .05, None, .004)
    razor(m, [(3.8, -.1, .78), (5.25, -.16, .78)], .24), fires.fire(m, 5.2, 1.75)

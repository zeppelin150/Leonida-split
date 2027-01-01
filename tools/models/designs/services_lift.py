"""A forklift, for yards and quays: the old kind with a round back, its paint gone where hands and pallets have been. 1,300 triangles."""
import numpy as np

from parts import household, wear
from parts.lamps import beacon
from shop.solids import beam, box, lathe, plate, rod, tube


def forklift(m, x=0., y=0., z=0., turn=0., tint="#e0a526", lift=.12, load=None):
    """Front at +x, 2.3 m long without its forks, which stand lift off the ground. load draws what lies on them, about 0, 0, 0 on the forks."""
    with m.at(x, y, z, turn=turn):
        for a, r, wide in ((.62, .31, .22), (-.72, .24, .18)):
            for s in (-1, 1):
                wheel(m, a, s * (.44 if a > 0 else .4), r, wide, tint)
        hull(m, tint)
        cage(m)
        mast(m, lift, load)


def wheel(m, x, y, r, wide, tint):
    with m.at(x, y, r, tip=90), m.at(0, 0, -wide / 2):
        lathe(m, "rubber", [(r * .6, .0), (r * .9, .0), (r, .03), (r, wide - .03), (r * .9, wide), (r * .6, wide)], seg=14, tint="#26272a")
        rod(m, "steel", (0, 0, .001), (0, 0, wide - .001), r * .605, 12, tint=tint)


def hull(m, tint):
    """The body: a floor pan, a hood with the seat on it, and the iron that keeps the back wheels down."""
    side = [(-1.18, .34), (-1.05, .26), (.3, .2), (.9, .24), (.94, .62), (.35, .62), (.3, .5), (.02, .5), (-.02, 1.02), (-.78, 1.04), (-1.1, .96), (-1.2, .8)]
    with m.at(0, -.5, 0):
        plate(m, "gloss", side, 1., tint=tint)
    box(m, "gloss", (-1.24, -.52, .32), (-.86, .52, .98), .07, tint="#3a3d40")
    for s in (-1, 1):
        with m.along((-.9, -.5), (.3, -.5)) if s < 0 else m.along((.3, .5), (-.9, .5)):
            a = .05 if s < 0 else .37
            wear.patches(m, "rustspots", a, a + .78, .36, .94, .5, -.003), wear.stain(m, "soot", a + .39, .9, .7, .5, .6, -.006)
    for k in range(4):
        box(m, "gloss", (-1.246, -.4 + .22 * k, .42), (-1.238, -.3 + .22 * k, .6), 0, hide="r", tint="yellow")
    box(m, "rubber", (-.66, -.25, 1.03), (-.16, .25, 1.14), .03, tint="#222326"), box(m, "rubber", (-.74, -.24, 1.1), (-.62, .24, 1.56), .03, tint="#222326")
    tube(m, "steel", [(.66, 0, .6), (.42, 0, 1.05), (.34, 0, 1.18)], .03, 6, tint="charcoal")
    a = np.linspace(0, 2 * np.pi + .15, 13)          # a little past its start, or light shows in the joint
    tube(m, "rubber", [(.33 + .09 * np.cos(t), .17 * np.sin(t), 1.2 + .14 * np.cos(t)) for t in a], .013, 5, end="none", tint="black")
    for y in (-.33, -.4):
        rod(m, "steel", (.45, y, .6), (.4, y, 1.02), .01, 5, tint="charcoal")
    household.gas_bottles(m, -1.02, 0, .98, 1, tall=False, cage=False, plain=True)


def cage(m):
    """Four posts and a grid, so that what falls off the top pallet lands beside the driver."""
    for s in (-1, 1):
        beam(m, "steel", (.62, s * .42, .6), (.32, s * .42, 2.06), .05, .05, tint="charcoal"), beam(m, "steel", (-.86, s * .42, .95), (-.72, s * .42, 2.06), .05, .05, tint="charcoal")
        beam(m, "steel", (-.76, s * .42, 2.08), (.36, s * .42, 2.08), .05, .05, tint="charcoal")
    for x in np.linspace(-.74, .34, 7):
        beam(m, "steel", (x, -.42, 2.09), (x, .42, 2.09), .03, .03, bevel=0, tint="charcoal")
    beacon(m, -.66, .3, 2.1, tint="#e8862e", lights=False)


def mast(m, lift, load):
    for s in (-1, 1):
        beam(m, "steel", (.98, s * .3, .08), (.98, s * .3, 2.15), .1, .07, tint="#4a4f52"), beam(m, "steel", (1.05, s * .2, .08 + lift), (1.05, s * .2, 1.9 + lift), .06, .05, tint="silver")
        box(m, "steel", (1.12, s * .28 - .06, lift), (1.17, s * .28 + .06, lift + .5), 0, tint="#55595c"), box(m, "steel", (1.12, s * .28 - .06, lift - .035), (2.15, s * .28 + .06, lift), 0, tint="#8d9193")
    for a in (.5, 1.3, 2.1):
        beam(m, "steel", (.98, -.3, a), (.98, .3, a), .06, .05, tint="#4a4f52")
    for a in (.12, .42, 1.1):
        beam(m, "steel", (1.1, -.5, lift + a), (1.1, .5, lift + a), .035, .07, up=(1, 0, 0), tint="#3a3d40")
    for y in np.linspace(-.46, .46, 6):
        beam(m, "steel", (1.1, y, lift + .12), (1.1, y, lift + 1.1), .025, .025, bevel=0, tint="#3a3d40")
    rod(m, "chrome", (.98, 0, .1), (.98, 0, 1.6), .035, 7, tint="silver")
    if load:
        with m.at(1.72, 0, lift):
            load(m)

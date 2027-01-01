"""What the gang welds and lashes on the back of a truck: plates with their seams, a deck to stand on, the gun and its shield, cans, belts, chains."""
import math

import numpy as np

from parts import military_more
from parts.fittings import bolts, chain
from parts.steel_more import mark
from parts.wear import band, patches, stain
from shop.outline import circle, clip, oblong
from shop.solids import beam, box, plate, rod, tube

from . import fights_round as rounds
from .fights_skin import bead

GUN = (0., -1.296)          # where the post stands, and how high the barrel is: as in the blocks it replaces
AXIS = 2.27
DECK = 1.078          # what the gunner stands on


def armour(m, a, b, low, high, tint="#6d6a63", cut=0., slit=None, rust=.5, shots=0, tilt=0., weld=True, thick=.012, stuff="steel"):
    """A steel plate along a wall's frame from a to b, cut with a torch, one corner gone (cut metres), bolted or welded on. slit is (x0, z0, x1, z1)."""
    x0, x1, z0, z1 = a, b, low, high
    shape = np.array([(x0, z0), (x1, z0), (x1, z1 - cut * .6), (x1 - cut, z1), (x0 + .03, z1 - m.rnd(0, .015)), (x0, z1 - .03)])
    holes = [clip(np.array([(slit[0], slit[1]), (slit[2], slit[1]), (slit[2], slit[3]), (slit[0], slit[3])]), shape)] if slit else []
    with m.at((a + b) / 2, 0, low, lean=tilt), m.at(-(a + b) / 2, 0, -low):
        plate(m, stuff, shape, thick, holes=holes, y=-thick, tint=tint, vary=.05)
        patches(m, "rustspots", x0 + .01, x1 - .01, z0 + .01, z1 - max(.03, cut * .6), rust, y=-thick, cut=.2, low=.5, holes=[slit] if slit else ())
        band(m, "streaks", x0 + .02, x1 - .02 - cut, z1 - .035, (z1 - z0) * .8, .45, y=-thick, holes=[slit] if slit else ())
        if weld:
            for x in np.arange(x0 + .12, x1 - .05, m.rnd(.34, .5)):
                bead(m, [(x, -thick - .002, z0 + .004), (x + .09, -thick - .002, z0 + .002)], .008)
        bolts(m, [(x, -thick, z) for x in (x0 + .05, x1 - .05) for z in (z0 + .06, z1 - .07 - cut * .6)], (0, -1, 0), .013)
        for _ in range(shots):
            shot(m, m.rnd(x0 + .1, x1 - .15), m.rnd(z0 + .1, z1 - .15), -thick)


def shot(m, x, z, y=0., size=.1):
    """A bullet's mark in steel, its edges torn bright."""
    mark(m, f"steel{int(m.dice.integers(4))}", x, z, size * m.rnd(.7, 1.2), y=y - .002, flip=m.chance(.5))


def planks(m, x0, x1, y0, y1, top=DECK, thick=.038, wide=.2, stuff="dock", odd=None, tint=None):
    """Boards laid across a bed, no two the same length. odd is the paint of one that came off a house."""
    count = max(1, round((y1 - y0) / wide))
    for k in range(count):
        p, q, z = y0 + (y1 - y0) * k / count + .005, y0 + (y1 - y0) * (k + 1) / count - .005, top - thick / 2 + m.rnd(-.004, 0)
        painted = odd and k == count // 2
        beam(m, "paint" if painted else stuff, (x0 + m.rnd(-.03, .03), (p + q) / 2, z), (x1 + m.rnd(-.03, .03), (p + q) / 2, z), q - p, thick, None, .005, .5, "bevel",
             vary=.1, tint=odd if painted else tint)


def brace(m, y=.012, x=.24, high=.28):
    """What holds a shield up from behind: two lengths of angle iron with their bolts, and a strut from each to the cradle of the gun."""
    for s in (-1, 1):
        beam(m, "iron", (s * x, y + .004, -.32), (s * x, y + .004, high), .045, .008, (0, 1, 0), 0, tint="#57504a"), beam(m, "iron", (s * (x + .018), y + .02, -.32), (s * (x + .018), y + .02, high), .008, .034, (0, 1, 0), 0, tint="#57504a")
        bolts(m, [(s * x - s * .008, y + .008, z) for z in (-.27, -.08, high - .05)], (0, 1, 0), .012)
        tube(m, "steel", [(s * (x + .012), y + .03, -.24), (s * .15, .2, -.17), (s * .06, .33, -.1)], .011, 6, tint="#3a3834")


def gun(m, floor, shield=None, turn=0., tint="gunmetal", back=None):
    """The gun on its post, where the gunner's hands expect it; shield draws what stands before him, in a wall's frame with the barrel through 0, 0. back is what brace
    is told about its rear."""
    x, y = GUN
    military_more.machine_gun(m, x, y, floor, turn, "post", AXIS - floor, tint=tint)
    for a in (40, 160, 280):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        rod(m, "steel", (x + c * .05, y + s * .05, floor + .62), (x + c * .34, y + s * .34, floor + .02), .018, 6, tint="#3a3834")
        box(m, "steel", (x + c * .34 - .05, y + s * .34 - .05, floor), (x + c * .34 + .05, y + s * .34 + .05, floor + .012), .002, tint="#3a3834")
    if shield:
        with m.at(x, y, AXIS, turn=turn + 180), m.at(0, -.36, 0):
            shield(m), brace(m, **(back or {}))
        with m.at(x, y, AXIS, turn=turn):
            for s in (-1, 1):
                beam(m, "steel", (s * .05, .05, -.02), (s * .17, .345, -.1), .025, .012, None, 0, tint="#3a3834")


def octagon(r):
    """A road sign's outline."""
    return circle(r, 8, first=22.5)


def slotted(shape, wide=.07, low=-.06, high=.1):
    """The two halves of a shield's outline on either side of the barrel."""
    far = 9.
    return [clip(shape, np.array([(-far, -far), (-wide / 2, -far), (-wide / 2, far), (-far, far)])), clip(shape, np.array([(wide / 2, -far), (far, -far), (far, far), (wide / 2, far)])),
            clip(shape, oblong(wide, far) + (0, high + far / 2)), clip(shape, oblong(wide, far) + (0, low - far / 2))]


def strap(m, a, b, tint="#a33a2c"):
    """A lashing strap with its ratchet."""
    beam(m, "canvas", a, b, .035, .004, None, 0, .5, tint=tint)
    mid = (np.array(a) + b) / 2
    box(m, "steel", mid - (.03, .03, .02), mid + (.03, .03, .03), .004, tint="#6e6a60")


def hung_chain(m, a, b, sag=.15, r=.011):
    """A chain that hangs between two points."""
    chain(m, a, b, sag, r, tint="#55504a")


def sacks(m, spots, **how):
    """Sandbags at some spots (x, y, z)."""
    rounds.bags(m, spots, **how)


def drip(m, x, z, w, h, strength=.5, y=0.):
    """Rust that has run down from a hole or a bolt."""
    stain(m, "rustrun", x, z, w, h, strength, y)


def wear(m, shape, rust=.4, y=0.):
    """Rust over a flat piece, as far as the largest square that fits in it reaches."""
    (x0, z0), (x1, z1) = np.min(shape, 0), np.max(shape, 0)
    a, b = (x1 - x0) * .15, (z1 - z0) * .15
    if x1 - x0 > .1 and z1 - z0 > .1:
        patches(m, "rustspots", x0 + a, x1 - a, z0 + b, z1 - b, rust, y=y, cut=.15)

"""The flat roofs of the two wings, with the machines that keep the hall cold, and what stands before the building: beds of green and the flags."""
import numpy as np

from parts import fittings, modern, planting, rooftop, signs_more, wear
from shop.solids import box, floor, panel, rod

from .airport_plan import CORAL, DEEP, GLASS, HALF, HALL, LOW, TEAL, WHITE, members, vault
from .airport_wings import TOP

TAR = TOP + .06


def roofs(m):
    for s in (1, -1):
        flat_roof(m, s)
        above(m, s)
        machines_on(m, s)
    flags(m)
    beds(m)


def flat_roof(m, s):
    """Tar with its patches inside a low wall with a coping."""
    near = s * (HALL + .01)
    q = [(near, -s * DEEP), (s * HALF, -s * DEEP), (s * HALF, s * DEEP), (near, s * DEEP)]
    floor(m, "membrane", q, TAR, cut=2.0, tint="#d2cdbf", vary=.05)
    modern.parapet(m, q, TOP, LOW + .2 - TOP, .24, "#dda596", "chalk", closed=False, spouts=3.8, age=.6)
    for k in range(7):
        x, y = s * m.rnd(24.5, 40), m.rnd(-10, 10)
        wear.stain(m, m.pick(("blot", "mud")), x, y, m.rnd(1, 3), m.rnd(1, 2.4), .5, y=TAR + .004, flat=True)


def above(m, s):
    """Where the hall looks over the roof of the wing: a strip of louvres between white posts under the eaves."""
    for y in (-1, 1):          # the hall's own walls stand up over the roofs as far as the glass reaches
        box(m, "stucco", (min(s * 19.332, s * 19.5), min(y * GLASS, y * 11.99), TAR - .02), (max(s * 19.332, s * 19.5), max(y * GLASS, y * 11.99), vault(HALL)), bevel=0, hide="b", tint=WHITE)
    a, b = ((HALL, -GLASS), (HALL, GLASS)) if s > 0 else ((-HALL, GLASS), (-HALL, -GLASS))
    with m.along(a, b):
        long, top = 2 * GLASS, vault(HALL)
        panel(m, "seam", [(0, TOP), (long, TOP), (long, top), (0, top)], cut=3, y=-.02, tint="#dcd8cc")
        xs = np.linspace(.06, long - .06, 13)
        members(m, "gloss", [(x - .05, TAR, x + .05, top) for x in xs], -.07, 0, "fb", tint=WHITE)
        for z in np.arange(8.5, 9.6, .16):
            m.quads("seam", [[(.1, -.06, z), (long - .1, -.06, z), (long - .1, -.005, z + .12), (.1, -.005, z + .12)]], tint="#b4b3a8")


def machines_on(m, s):
    """Big coolers for the hall on steel, small ones for the offices, a hatch with a ladder, ducts that go in through the wall."""
    for k, y in enumerate((-7., 0., 6.4) if s > 0 else (-6.6, 1.)):
        with m.at(s * 27.2, y, TAR, turn=90 * s):
            rooftop.packaged(m, 3.4, 2.0, 1.7, ("chalk", "#cfc8b6", "chalk")[k])
            box(m, "seam", (-.6, .95, .3), (.6, 7.85, 1.0), bevel=.02, cut=1.3, tint="#b9b7ab")
            for d in (2.3, 4.2, 6.1):
                box(m, "seam", (-.64, d + .9, .26), (.64, d + .96, 1.04), bevel=0, hide="b", tint="#8f8e86")
                box(m, "dock", (-.8, d, 0), (.8, d + .16, .3), bevel=.01, tint="#6f6152")
    for k in range(4):
        with m.at(s * 36.5, -5.5 + 1.7 * k, TAR, turn=90):
            rooftop.condenser(m, .9, .9, .85)
    with m.at(s * 33., 9.3, TAR):
        rooftop.hatch(m, 1., 1., ajar=0 if s > 0 else 52)
    with m.at(s * 32.5, -9.2, TAR):
        rooftop.tank(m, "poly" if s > 0 else "steel", .9, 1.5, .5)
    if s < 0:
        with m.at(-36., 6.5, TAR):
            rooftop.solar(m, 4, 2, on="tar")
    fittings.conduit(m, [(s * 28.8, y + .3, TAR + .05) for y in (-7, 0, 5)] + [(s * 36., 5.3, TAR + .05)], .025)


def flags(m):
    """Three masts on the roof over the hire cars, where the wind from the sea gets at them: the islands' own flag between two of plain cloth."""
    for k, paint in enumerate((TEAL, None, CORAL)):
        with m.at(-24.6 - k * 2.6, DEEP - .8, TAR):
            if paint:
                streamer(m, 4.7, 1.15, 1.9, paint)
            else:
                signs_more.flag(m, "flag_sol", 1.35, pole=5.3, mast=True, wind=.5)


def streamer(m, pole, high, long, paint):
    """A flag of three stripes that droops a little and folds as it blows."""
    t, u = np.meshgrid(np.linspace(0, 1, 4), np.linspace(0, 1, 12), indexing="ij")
    net = np.stack([u * long * .93, .16 * u ** .7 * np.sin(u * 9 + t * 1.5), pole - .06 - t * high - .38 * u ** 1.5], -1)
    for k, tint in enumerate((paint, WHITE, paint)):
        m.both("canvas", net[k:k + 2][::-1], under=tint, tint=tint)
    rod(m, "gloss", (0, 0, 0), (0, 0, pole), .03, 7, tint=WHITE)


def beds(m):
    """Green at the foot of the walls to the road, in low white kerbs."""
    for x0, x1 in ((26.6, 41.4), (20.2, 24.6), (-26.3, -20.4)):
        a, b = DEEP + .12, DEEP + .86
        for c, d in (((x0 - .1, b), (x1 + .1, b + .1)), ((x0 - .1, a), (x0, b)), ((x1, a), (x1 + .1, b))):
            box(m, "stone", (*c, .1), (*d, .42), bevel=.012, cut=2, hide="b", tint="#ddd6c6")
        with m.at(0, 0, .3):
            planting.thicket(m, [(x0, a), (x1, a), (x1, b), (x0, b)], "show", .62, back=(0,), standing=.25, plain=True)

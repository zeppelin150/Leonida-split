"""The great arch of The Stranded: a ring of leaves and berries, a deep white hollow, a rainbow along the back of it, and in its shade three little arches
on twisted columns with a white window in the middle one, out of which somebody once sang."""
import numpy as np

from parts import mouldings
from parts.wear import band
from shop import letters as writing
from shop.solids import beam, box, lathe, panel, rod

from .lm_duval_bits import OUT, follow
from .lm_duval_strand import AQUA, BIG, DECK, GOLD, MID, PLUM, SKY, WHITE, Ring, garland, studs

BACK = MID + .95                                                    # the plane at the back of the hollow
SPRING, SILL = 5.98, 4.06                                           # of the three little arches: where their curves start, where their columns stand
ARCHES = (Ring(.93, SPRING, SILL, 0., 16), Ring(.37, SPRING, SILL, -1.6, 12), Ring(.37, SPRING, SILL, 1.6, 12))
BOW = ("#d9662b", "#d8b32f", "#4f9b57", "#3e6fb0", "#6c4a86")


def arch(m):
    """From the wall's face to the back of the hollow."""
    with m.at(0, MID, 0):
        follow(m, BIG.line, "smooth", [(0., 0.), (0., -.05), (.03, -.08), (.07, -.06), (.3, -.06), (.34, -.085), (.37, -.05), (.37, 0.)], WHITE)
        garland(m, BIG.line(.185), -.062, .22, .165)
        follow(m, BIG.line, "smooth", [(-.3, .95), (-.3, .7), (-.27, .42), (-.18, .17), (-.07, .03), (0., 0.)], WHITE)
    far = Ring(BIG.r - .3, BIG.spring, DECK, 0., BIG.steps)
    shape = far.line(0.)[::-1]
    nets = [[(x, 0), (x, 12)] for x in np.arange(-1.8, 1.9, .6)] + [[(-4, z), (4, z)] for z in np.arange(4.4, 9., .7)]
    writing.flat(m, "stucco", [(SKY, [[shape]])], BACK, nets)
    for k, paint in enumerate(BOW):
        out = .03 + .062 * (k + 1)
        follow(m, lambda by, out=out: far.line(by - out, jambs=False), "gloss", [(0., BACK), (.012, BACK - .03), (.045, BACK - .03), (.06, BACK)], paint)
    floor_(m)
    three(m)
    window(m)


def floor_(m):
    """The ledge the little columns stand on, and the lead behind the letters."""
    box(m, "smooth", (-2.2, BACK - .42, DECK - .1), (2.2, BACK, SILL), bevel=.015, cut=.8, hide="bf", tint=WHITE)
    box(m, "smooth", (-2.2, BACK - .46, SILL - .09), (2.2, BACK, SILL - .02), bevel=.01, cut=.8, hide="bf", tint=WHITE)
    band(m, "splash", -2.2, 2.2, DECK, .3, .8, y=BACK - .421)


def three(m):
    """Three arches with plum bands and gold edges, turquoise inside, on four twisted columns."""
    for u in ARCHES:
        inner = u.line(-.0)[::-1]
        writing.flat(m, "stucco", [(AQUA, [[inner]])], BACK - .012, [[(-2, z), (2, z)] for z in (4.6, 5.2, 5.8, 6.3)])
        mid = Ring(u.r, u.spring, u.spring - .0, u.x, u.steps)
        with m.at(0, BACK, 0):
            follow(m, mid.line, "smooth", [(-.05, -.012), (-.05, -.06), (-.02, -.12), (0, -.13)], WHITE)
            follow(m, mid.line, "gloss", [(0., -.13), (.012, -.15), (.03, -.13)], GOLD)
            follow(m, mid.line, "gloss", [(.03, -.13), (.13, -.13)], PLUM)
            follow(m, mid.line, "gloss", [(.13, -.13), (.148, -.155), (.17, -.13), (.17, 0.)], GOLD)
            spots = mid.line(.08, jambs=False)[1:-1:2 if u.r < .5 else 1]
            studs(m, spots, -.131, .021, "#efe4d0", .9)
        with m.at(u.x, BACK - .07, u.spring + u.r + .17):
            pot(m, .34 if u.r > .5 else .25)
    for x in (-2.06, -1.13, 1.13, 2.06):
        twist(m, x, BACK - .13, SILL, SPRING)


def pot(m, high):
    """A little gilt urn that stands on the crown of an arch. 130 triangles."""
    k = high / .34
    box(m, "gloss", (-.05 * k, -.05 * k, -.03), (.05 * k, .05 * k, .04 * k), bevel=.006, hide="b", tint=WHITE)
    lathe(m, "gloss", [(.03 * k, .04 * k), (.035 * k, .07 * k), (.1 * k, .13 * k), (.115 * k, .2 * k)], seg=10, tint=GOLD)
    lathe(m, "gloss", [(.115 * k, .2 * k), (.125 * k, .22 * k), (.07 * k, .25 * k), (.05 * k, .3 * k), (0, .34 * k)], seg=10, tint="#4f7f4c")


def twist(m, x, y, z0, z1, r=.082, turns=3.2):
    """A column of barley sugar, white with a rose-coloured groove, under a small leafy capital. 800 triangles."""
    from shop.colour import tint
    a, v = np.meshgrid(np.linspace(0, 2 * np.pi, 13), np.linspace(0, 1, 24))
    wave = np.cos(3 * (a - v * turns * 2 * np.pi))
    rad = r * (1 + .13 * wave) * (1 - .12 * v)
    foot, head = z0 + .13, z1 - .2
    p = np.stack([x + rad * np.cos(a), y + rad * np.sin(a), foot + v * (head - foot)], -1)
    share = np.clip(.5 - .9 * wave, 0, 1)[..., None]
    m.grid("gloss", p, None, None, tint=(np.asarray(tint(WHITE)) * (1 - share) + np.asarray(tint("#d67f86")) * share).reshape(-1, 3))
    box(m, "smooth", (x - r * 1.5, y - r * 1.5, z0), (x + r * 1.5, y + r * 1.5, z0 + .06), bevel=.008, hide="b", tint=WHITE)
    lathe(m, "smooth", [(r * 1.4, .06), (r * 1.45, .085), (r * 1.15, .11), (r * 1.2, .13), (r, .14)], x, y, z0, 12, tint=WHITE)
    lathe(m, "smooth", [(r * .9, -.2), (r * 1.1, -.19), (r * .95, -.175), (r * 1.0, -.12), (r * 1.5, -.035)], x, y, z1, 12, tint=WHITE)
    box(m, "smooth", (x - r * 1.55, y - r * 1.55, z1 - .035), (x + r * 1.55, y + r * 1.55, z1 + .005), bevel=.008, tint=WHITE)
    for k in range(6):
        b = k * np.pi / 3 + np.pi / 6
        out = np.array([np.cos(b), np.sin(b), 0])
        line = [np.array([x, y, z1]) + out * r * f + (0, 0, w) for f, w in ((1.06, -.175), (1.14, -.11), (1.5, -.06), (1.66, -.085))]
        mouldings.carved_strip(m, "acanthus", line, [r * .9, r * .95, r * .8, r * .4], (-out[1], out[0], 0), .01, tint=WHITE)


def window(m):
    """A white pair of casements with small panes, a wide white board round them, and a gold rosette over it."""
    w, z0, z1, y = .42, 4.5, 5.62, BACK - .03
    panel(m, "smooth", [(-w - .2, SILL), (w + .2, SILL), (w + .2, z1 + .2), (-w - .2, z1 + .2)], [(-w, z0, w, z1)], y=y, cut=.9, tint=WHITE)
    m.quads("glass", [[(-w, y + .008, z0), (w, y + .008, z0), (w, y + .008, z1), (-w, y + .008, z1)]], tint=(.05, .07, .09), fade=.85)
    look = dict(up=OUT, bevel=.004, tint=WHITE)
    for x in (-w, -.025, .025, w):
        beam(m, "gloss", (x, y - .01, z0), (x, y - .01, z1), .05, .04, **look)
    for z in (z0, z0 + .4, z1):
        beam(m, "gloss", (-w, y - .01, z), (w, y - .01, z), .05 if z != z0 + .4 else .035, .035, **look)
    for s in (-1, 1):
        for x in (.14, .28):
            beam(m, "gloss", (s * x, y, z0 + .4), (s * x, y, z1), .02, .02, **look)
    box(m, "smooth", (-w - .24, y - .07, z0 - .1), (w + .24, y, z0 - .02), bevel=.01, hide="f", tint=WHITE)
    with m.at(0, BACK - .012, 6.32, tip=90):
        lathe(m, "gloss", [(.13, 0), (.13, .02), (.1, .035), (.08, .02)], seg=14, tint=WHITE), lathe(m, "gloss", [(.08, .02), (.05, .045), (0, .05)], seg=10, tint="#8e9a3c")
    for s in (-1, 1):
        rod(m, "gloss", (s * .78, BACK - .03, SILL), (s * .78, BACK - .03, SPRING), .02, 6, tint=WHITE)

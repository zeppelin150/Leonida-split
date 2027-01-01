"""The black top of the Cayo Hueso light: an iron gallery on brackets, the watch room, a narrower gallery over it, and the lantern with its lens."""
import math

import numpy as np

from parts import birds, fittings, rooftop
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, rod

from .lm_houses3_lens import lens

INK, SHINE = "#25282b", "#2f3336"
SIDES, GLASS = 10, 1.12                                          # of the lantern, and how wide it is
DECK, UPPER, WATCH = 2.2, 1.72, 1.36                             # how far out the two galleries go, and the watch room
STOREY = 1.72                                                    # from one gallery to the other


def lantern(m):
    """Standing on the brick at 0."""
    gallery(m, DECK, 0, 1.02, 20, True)
    watch(m)
    gallery(m, UPPER, STOREY, .92, 15, False)
    with m.at(0, 0, STOREY + .06):
        glazing(m)
        with m.at(0, 0, .42):
            lens(m, .46, 1.12, 14, 6)
        lathe(m, "iron", [(.34, 0), (.34, .05), (.2, .08), (.18, .36), (.42, .42)], seg=12, limit=40, tint=INK)
        roof(m)


def gallery(m, r, z, high, posts, brackets):
    """An iron floor with a rim, and a rail of three hoops and thin uprights."""
    lathe(m, "iron", [(1.1, z - .06), (r - .05, z - .06), (r, z - .05), (r, z + .05), (r - .04, z + .06)], seg=40, limit=30, tint=INK)
    lathe(m, "tread", [(r - .04, z + .06), (1.1, z + .07)], seg=40, tint=INK)
    for k in range(20 * brackets):
        with m.at(0, 0, z - .06, turn=k * 18 + 9):
            a, b = np.array([0, -r + .1, 0]), np.array([0, -r + .42, -.3])
            beam(m, "iron", a, b, .05, .05, bevel=0, end="none", tint=INK)
            beam(m, "iron", (0, -r + .42, -.34), (0, -r + .42, 0), .05, .05, up=(0, 1, 0), bevel=0, tint=INK)
    rail(m, r - .07, z + .05, high, posts)


def rail(m, r, z, high, posts, seg=40):
    for h, fat in ((high, .024), (high * .66, .013), (high * .34, .013)):
        lathe(m, "iron", [(r - fat, h - fat), (r + fat, h - fat), (r + fat, h + fat), (r - fat, h + fat), (r - fat, h - fat)], 0, 0, z, seg, limit=100, tint=SHINE)
    thin = posts * 3
    for k in range(thin):
        a = 2 * math.pi * k / thin
        x, y = r * math.cos(a), r * math.sin(a)
        if k % 3 == 0:
            rod(m, "iron", (x, y, z), (x, y, z + high + .05), .02, 6, end="none", tint=SHINE)
            lathe(m, "iron", [(.02, 0), (.034, .03), (0, .065)], x, y, z + high + .03, 6, limit=70, tint=SHINE)
        else:
            rod(m, "iron", (x, y, z), (x, y, z + high), .009, 4, end="none", tint=SHINE)


def watch(m):
    """A drum of iron plates with a door to the gallery. The keeper's oil can and the glass he looks at the reef with still stand by it."""
    lathe(m, "iron", [(WATCH + .06, .06), (WATCH + .06, .2), (WATCH, .22), (WATCH, STOREY - .3), (WATCH + .05, STOREY - .28), (WATCH + .12, STOREY - .14), (WATCH + .12, STOREY - .05)], seg=40, limit=30, tint=INK)
    for k in range(20):
        a = 2 * math.pi * k / 20
        x, y = (WATCH + .008) * math.cos(a), (WATCH + .008) * math.sin(a)
        beam(m, "iron", (x, y, .2), (x, y, STOREY - .3), .05, .016, up=(x, y, 0), bevel=0, end="none", tint=INK)
    with m.at(0, 0, 0, turn=195):
        for lo, hi, paint in (((-.36, -WATCH - .05, .1), (.36, -WATCH + .2, 1.4), INK), ((-.3, -WATCH - .07, .14), (.3, -WATCH + .2, 1.36), "#3c4347")):
            box(m, "iron", lo, hi, bevel=.01, hide="b", tint=paint)
        rod(m, "brass", (.22, -WATCH - .11, .7), (.22, -WATCH - .11, .85), .012, 6, tint="gold")
    t = math.radians(118)
    birds.pelican(m, (DECK - .07) * math.cos(t), (DECK - .07) * math.sin(t), 1.1, math.degrees(t) - 90)


def ring(r, z):
    return [np.array([r * math.cos(a), r * math.sin(a), z]) for a in np.arange(SIDES + 1) * 2 * math.pi / SIDES + math.pi / SIDES]


def glazing(m, sill=.34, high=1.72):
    """Ten sides of glass between iron bars, over a low iron wall. Two lower panes on the side of the reef are red."""
    lathe(m, "iron", [(GLASS + .06, 0), (GLASS + .06, sill - .04), (GLASS + .1, sill - .02), (GLASS + .1, sill + .02), (GLASS - .04, sill + .02), (GLASS - .04, 0)], seg=SIDES, limit=10, first=180 / SIDES, tint=INK)
    floor(m, "iron", [p[:2] for p in ring(GLASS, 0)[:-1]], .01, tint=INK)
    mid = sill + (high - sill) * .46
    foot, waist, head = ring(GLASS, sill), ring(GLASS, mid), ring(GLASS, high)
    for k in range(SIDES):
        a, b = k, k + 1
        out = foot[a] + foot[b]
        beam(m, "iron", foot[a], head[a], .055, .055, up=foot[a] * (1, 1, 0), bevel=0, end="none", tint=INK)
        for p in (waist, head):
            beam(m, "iron", p[a], p[b], .035 if p is waist else .07, .03 if p is waist else .09, bevel=0, end="none", tint=INK)
        for lo, hi, paint, fade in ((foot, waist, "#a5302a" if k in (4, 5) else "#a9c0c0", .62 if k in (4, 5) else .22), (waist, head, "#a9c0c0", .22)):
            m.quads("glass", [[lo[a], lo[b], hi[b], hi[a]]], [(0, 0), (.7, 0), (.7, .6), (0, .6)], np.repeat([out / np.linalg.norm(out) * (1, 1, 0)], 4, 0), tint=paint, fade=fade)


def roof(m, z=1.72):
    """A pointed iron hat with a ball on it to let the heat out, and a rod for the lightning."""
    lathe(m, "iron", [(GLASS - .06, z), (GLASS + .26, z - .02), (GLASS + .28, z + .05), (.8, z + .42), (.3, z + .64), (.2, z + .68)], seg=SIDES, limit=12, first=180 / SIDES, tint=INK)
    floor(m, "iron", [p[:2] for p in ring(GLASS + .255, 0)[:-1]], z - .02, flip=True, tint="#5a5f60")
    for p, q in zip(ring(GLASS + .27, z + .055), ring(.25, z + .67)):
        beam(m, "iron", p, q, .035, .03, bevel=0, end="none", tint=SHINE)
    lathe(m, "iron", [(.2, .66), (.13, .7), (.13, .76), (.2, .84), (.23, .95), (.19, 1.06), (.1, 1.14), (.03, 1.17), (0, 1.17)], 0, 0, z, 14, limit=60, tint=INK)
    rod(m, "iron", (0, 0, z + 1.15), (0, 0, z + 2.05), .012, 5, taper=.4, tint=SHINE)

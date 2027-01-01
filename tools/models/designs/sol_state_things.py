"""What a small state puts before its front doors and what it keeps behind them: clocks, sentry boxes, old guns, lamps, and the coolers, bins and meters at the back."""
import math

import numpy as np

from parts import fittings, furniture_light, lamps, rooftop, street, wear
from parts.plants_more import royal
from shop.letters import flat, lay, moved
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .sol_state_shell import BOTTLE, IRON, STONE, WHITE

CORAL, NAVY, GOLD = "#cf6a54", "#2b3f63", "#c99a3a"
GUN = [(0, -.98), (.035, -.97), (.055, -.92), (.04, -.87), (.1, -.84), (.165, -.78), (.17, -.66), (.155, -.64), (.15, -.3), (.135, -.27), (.13, .1), (.12, .13), (.095, .72), (.11, .8), (.125, .86), (.115, .9), (.06, .9), (.055, .5), (0, .5)]


def clock(m, x, z, r, hour, minute, rim=WHITE, lost=False):
    """A clock on a wall: a turned rim, twelve strokes, two hands that say what they like. lost: the long one has fallen off. 330 triangles."""
    with m.at(x, 0, z, tip=90):
        lathe(m, "gloss", [(r * 1.14, 0), (r * 1.1, .08), (r * 1.03, .11), (r * .95, .09), (r * .93, .05), (0, .05)], seg=20, limit=35, tint=rim)
    with m.at(x, -.05, z):
        for k in range(12):
            a = math.radians(30 * k)
            at = lambda q: (q * r * math.sin(a), -.006, q * r * math.cos(a))
            beam(m, "gloss", at(.72 if k % 3 else .66), at(.88), .05 * r * (1 if k % 3 else 1.9), .012, up=(0, -1, 0), bevel=0, end="none", tint=IRON)
        for turn, long, wide in ((30 * hour + minute / 2, .5, .085), (6 * minute, .8, .06))[:1 if lost else 2]:
            a = math.radians(turn)
            beam(m, "gloss", (-.14 * r * math.sin(a), -.022, -.14 * r * math.cos(a)), (long * r * math.sin(a), -.022, long * r * math.cos(a)), wide * r * 1.3, .012, up=(0, -1, 0), bevel=0, taper=.45, tint=IRON)
        with m.at(0, 0, 0, tip=90):
            lathe(m, "gloss", [(.07 * r, 0), (.06 * r, .03), (0, .034)], seg=8, tint=IRON)


def sentry_box(m, x, y, turn=0., tint=WHITE, stripe=CORAL, left=None):
    """A box of boards for a man who stands guard, open to +y, painted in broad slanting stripes; 2.5 m with its pointed roof. left(m) is what he left in it. 700 triangles."""
    w, d, h = .46, .44, 2.02
    with m.at(x, y, 0, turn=turn):
        box(m, "stone", (-w - .09, -d - .09, -.3), (w + .09, d + .12, .1), .02, hide="b", tint=STONE)
        for a, b, ends in (((w, -d), (w, d), "l"), ((-w, d), (-w, -d), "r"), ((-w, -d), (w, -d), "lr")):          # at a corner each wall covers the end of the other
            long = math.dist(a, b)
            with m.along(a, b, .1):
                box(m, "gloss", (0, 0, 0), (long, .03, h), 0, hide="b" + ends, tint=tint)          # sharp edges: where the end is left out, a rounded one shows its back
                for k in range(6):
                    low, cut = -.3 + k * .42, long * .8
                    q = [(.02, low), (long - .02, low + cut), (long - .02, low + cut + .2), (.02, low + .2)]          # not round the corners, where one would see them from behind
                    q = [(u, min(max(v, .03), h - .03)) for u, v in q]
                    if q[1][1] - q[2][1] < -.02:
                        m.quads("gloss", [[(u, -.0014, v) for u, v in q]], tint=stripe)
        for s in (-1, 1):
            box(m, "gloss", (s * w - .05, d - .03, .1), (s * w + .05, d + .035, h + .1), .008, tint=tint)
        box(m, "gloss", (-w + .03, -d + .03, .1), (w - .03, d, .13), 0, tint="#6b5a48")
        t = np.linspace(0, math.pi, 9)
        arch = [(w - .05, h + .1), *[((w - .05) * math.cos(a), h - .28 + .3 * math.sin(a)) for a in t], (-w + .05, h + .1)]
        plate(m, "gloss", np.array(arch), .04, y=d - .02, tint=tint)
        box(m, "gloss", (-w - .09, -d - .09, h + .1), (w + .09, d + .09, h + .2), .015, tint=tint)
        lathe(m, "seam", [(.74, -.014), (.74, 0), (.5, .2), (.22, .46), (.05, .62), (0, .62)], z=h + .2, seg=4, first=45, limit=30, tint=stripe)
        lathe(m, "gloss", [(.05, 0), (.09, .08), (.05, .17), (0, .19)], z=h + .8, seg=8, tint=GOLD)
        if left:
            left(m)


def small_gun(m, x, y, turn=0., cup=False):
    """A ship's gun on its four wooden wheels, tarred black once a year, its muzzle to +y. cup: what people do with a hole in front of a parliament. 560 triangles."""
    with m.at(x, y, 0, turn=turn):
        with m.at(0, 0, .74, tip=-86):
            lathe(m, "iron", GUN, seg=14, limit=35, tint="#26282a")
        rod(m, "iron", (-.3, -.05, .72), (.3, -.05, .72), .045, 8, tint="#26282a")
        for s in (-1, 1):
            q = [(-.85, .3), (.42, .3), (.42, .62), (.1, .76), (-.16, .76), (-.3, .6), (-.48, .6), (-.52, .48), (-.72, .48), (-.76, .38), (-.85, .38)]
            with m.at(s * .22, 0, 0, turn=90):
                plate(m, "gloss", np.array(q), .075, y=-.0375, tint="#6e2f28")
            for y0 in (-.62, .24):
                rod(m, "gloss", (s * .27, y0, .17), (s * .36, y0, .17), .17, 14, tint="#4f241f"), rod(m, "iron", (s * .36, y0, .17), (s * .39, y0, .17), .04, 6, tint=IRON)
        for y0 in (-.62, .24):
            beam(m, "gloss", (-.27, y0, .22), (.27, y0, .22), .13, .14, tint="#5e2a24")
        box(m, "gloss", (-.1, -.72, .42), (.1, -.35, .55), .01, tint="#5e2a24")
        if cup:
            with m.at(0, .93, .795, tip=-86):
                lathe(m, "plastic", [(0, -.05), (.035, -.05), (.05, .1), (.045, .1), (.03, -.03), (0, -.03)], seg=10, tint="#e8e2d4"), rod(m, "plastic", (.01, 0, 0), (.03, .01, .19), .006, 5, tint="#c9473c")


def uplight(m, size, tilt, tint=IRON):
    """A floodlight that stands on the floor or a rail instead of hanging on a wall, looking up towards -y, on a bracket that one sees from behind."""
    lamps.floodlight(m, 0, 0, .12, size, tilt=tilt, tint=tint)
    box(m, "steel", (-.06, 0, 0), (.06, .014, .18), 0, tint=tint), box(m, "steel", (-.06, -.1, 0), (.06, 0, .012), 0, tint=tint)


def plates(m, x, z, lines, w=.62, h=.4):
    """One large brass plate beside a door, engraved."""
    box(m, "brass", (x - w / 2, -.02, z - h / 2), (x + w / 2, 0, z + h / 2), .006, hide="f", tint=GOLD)
    flat(m, "gloss", [("#4a3a22", moved(lay(text, font, fit=(w * .84, size), fine=.11), x, z + up)) for text, font, size, up in lines], -.0225)
    for s in (-1, 1):
        for v in (-1, 1):
            rod(m, "brass", (x + s * (w / 2 - .03), -.026, z + v * (h / 2 - .03)), (x + s * (w / 2 - .03), -.018, z + v * (h / 2 - .03)), .009, 6, tint="#8a6a2e")


def avenue(m, spots, high=8.5):
    """Royal palms in rings of whitewashed stones, their trunks painted white as high as a man reaches."""
    for x, y, tall in spots:
        royal(m, high * tall, 13, 2.5, .2, .12, x, y, 0, m.rnd(0, 360))
        lathe(m, "smooth", [(.252, .0), (.238, .6), (.24, 1.24), (.19, 1.28), (.13, 1.27)], x, y, seg=12, limit=60, tint="#f2ede0")
        for k in range(11):
            a = math.tau * k / 11
            box_at(m, x + .62 * math.cos(a), y + .62 * math.sin(a), m.rnd(.11, .15), m.rnd(0, 90))
        floor(m, "grit", circle(.6, 14) + (x, y), .045, tint="#c9b79a")


def box_at(m, x, y, r, turn):
    with m.at(x, y, 0, turn=turn):
        box(m, "smooth", (-r, -r * .8, -.1), (r, r * .8, r * 1.1), r * .35, hide="b", tint="#ece6d8")


# at the back --------------------------------------------------------------------------------------------------------------------------

def cooler(m, x, z, **how):
    """A split cooler on the wall with its pipes, the drip it leaves and the stains of its brackets."""
    rooftop.split(m, x, z, **how)
    wear.stain(m, "drip", x + .2, z - .1, .22, 1.3, .7), wear.stain(m, "rustrun", x - .3, z - .05, .14, .8, .6)


def downpipe(m, x, top=7.7, foot=.2, y=-.1):
    """A pipe from the gutter down a wall, with a box at its head, three straps, and a shoe that throws the water clear."""
    lathe(m, "gloss", [(.055, foot + .1), (.055, top), (0, top)], x, y, 0, 6, limit=70, tint=WHITE)
    box(m, "gloss", (x - .13, y - .1, top - .34), (x + .13, 0, top - .1), .01, hide="f", tint=WHITE)
    rod(m, "gloss", (x, y, foot + .13), (x, y - .15, foot), .056, 6, tint=WHITE)
    for z in np.linspace(foot + .9, top - .8, 3) if top - foot > 3 else (foot + .35,):
        box(m, "gloss", (x - .08, y - .06, z), (x + .08, 0, z + .06), 0, hide="f", tint=WHITE)


def barrel(m, x, y, r=.28, h=.8):
    """An oil drum with its lid cut out, painted once, full of rain."""
    lathe(m, "gloss", [(r, 0), (r, h * .33), (r + .012, h * .35), (r, h * .37), (r, h * .64), (r + .012, h * .66), (r, h * .68), (r, h), (r - .015, h), (r - .02, h * .86)], x, y, 0, 14, limit=40, tint="#3f6f9a")
    floor(m, "smooth", circle(r - .01, 14) + (x, y), h * .86, tint="#2c3836")


def service(m, x, sill, tint=BOTTLE, lit=True):
    """Round a back door: a lamp, a bell, a cable that was never clipped, a bucket for cigarette ends and two chairs for those who throw them in."""
    if lit:
        lamps.bulkhead(m, x - .85, 0, sill + 2.0, age=.5)
    fittings.conduit(m, ((x - .85, 0, sill + 2.12), (x - .85, 0, sill + 2.7), (x - 2.4, 0, sill + 2.7), (x - 2.4, 0, .9)), boxes=(1,), tint="#cfcabd")
    street.intercom(m, x + .78, 0, sill + 1.3, slot=False)


def bins(m, x, y, count=3, turn=180.):
    for k in range(count):
        street.wheelie_bin(m, x + k * .72, y, 0, turn + m.rnd(-9, 9), m.pick(("#3b5a46", "#2f4a63", "#4a4c48")), ajar=m.pick((4., 4., 28.)))


def smokers(m, x, y, turn=0.):
    with m.at(x, y, 0, turn=turn):
        furniture_light.chair(m, 0, 0, 0, 18, "#e6e1d3", "shell"), furniture_light.chair(m, .95, .1, 0, -24, "#4b6d8a", "folding")
        lathe(m, "zinc", [(0, 0), (.13, 0), (.16, .26), (.15, .26), (.12, .05), (0, .05)], .5, .45, 0, 12, tint="grey"), floor(m, "sand", circle(.145, 10) + (.5, .45), .2)
        for _ in range(7):
            a, u, v = m.rnd(0, 6.3), .5 + m.rnd(-.12, .12), .45 + m.rnd(-.1, .1)
            rod(m, "smooth", (u, v, .2), (u + .03 * math.cos(a), v + .03 * math.sin(a), .225), .005, 4, tint="#e4d5b0")


def wires(m, points, n=3, tint="#2c2c2c"):
    """Cable stapled along a moulding by somebody who was told to hide it: it sags from staple to staple."""
    p = np.array(points, float)
    for a, b in zip(p, p[1:]):
        count = max(2, int(np.linalg.norm(b - a) / .9))
        at = np.linspace(0, 1, count * n + 1)
        sag = -.035 * np.sin(np.pi * (at * count % 1)) * (abs(b - a)[2] < .5)
        line = a + (b - a) * at[:, None] + np.stack([0 * at, 0 * at, sag], -1)
        tube(m, "plastic", line, .011, 4, tint=tint)

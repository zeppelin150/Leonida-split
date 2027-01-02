"""What a cutter carries: the islands' arms in paint, a gun in a canvas coat, orange boats in cradles under davits, steel doors with dogs, mushroom vents,
hose boxes, safety nets."""
import math

import numpy as np

from parts import marine, wear
from shop import letters
from shop.outline import rounded, wound
from shop.solids import box, lathe, rod, tube

from . import yachts_form as form
from . import yachts_things as things

WHITE, GREY, RED, BLUE, BUFF = "#e9eae6", "#8d9896", "#d8452a", "#1f4f8c", "#c79a6c"          # buff: everything on a navy's deck that is turned or hauled on


def _round(r, n=28, x=0., z=0., squash=1.):
    t = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    return np.stack([x + r * np.cos(t), z + r * squash * np.sin(t)], -1)


def arms(s, x, z, r, y=-.004):
    """The islands' badge, flat: a white ring, a blue field, a sun going down behind a key and two lines of sea."""
    sun = [np.array([(0, .1), (r * .42 * math.cos(a), .1 + r * .42 * math.sin(a))] + [(r * .42 * math.cos(b), .1 + r * .42 * math.sin(b)) for b in np.linspace(a, a + .2, 3)[1:]]) for a in np.linspace(.1, math.pi - .3, 7)]
    half = np.array([(r * .26 * math.cos(a), .1 + r * .26 * math.sin(a)) for a in np.linspace(0, math.pi, 13)])
    k = np.linspace(-.66, .66, 15)
    wave = lambda v: np.concatenate([np.stack([k * r, v + .035 * r * np.sin(k * 16)], -1), np.stack([k * r, v - .09 * r + .035 * r * np.sin(k * 16)], -1)[::-1]])
    palm = [np.array([(-.03 * r, .1), (.03 * r, .1), (.05 * r, .42 * r), (.01 * r, .42 * r)])]
    layers = [("white", [[_round(r)]]), (RED, [[_round(r * .95)]]), ("white", [[_round(r * .88)]]), (BLUE, [[_round(r * .82)]]), ("#f0b93a", [[wound(q)] for q in sun]),
              ("#f0b93a", [[wound(half)]]), ("#2b6b45", [[wound(q)] for q in palm]), ("white", [[wound(wave(v * r))] for v in (.1, -.14, -.38)])]
    letters.flat(s, "paint", [(ink, letters.moved(w, x, z)) for ink, w in layers], y)


def gun(m, x, y, z, long=3.):
    """A deck gun put to bed: a ring bolted to the deck, and a canvas coat over mount and breech, laced down, its barrel in a sleeve. 900 triangles."""
    tint = "#a79f86"
    with m.at(x, y, z):
        lathe(m, "steel", [(1.25, -.1), (1.25, .1), (1.1, .14), (1.0, .14), (1.0, .5)], seg=24, tint=GREY)
        for a in np.linspace(0, 2 * math.pi, 17)[:-1]:
            lathe(m, "steel", [(.035, .1), (.035, .14), (0, .145)], 1.18 * math.cos(a), 1.18 * math.sin(a), 0, 6, tint="charcoal")
        a = np.linspace(0, 2 * math.pi, 33)
        rows = []
        for h, wide, front, back, soft in ((.32, 1.08, 1.05, 1.15, 2.), (.46, 1.02, 1.05, 1.15, 2.2), (.9, .92, 1.12, 1.2, 3.), (1.3, .84, 1.2, 1.2, 3.4), (1.56, .68, 1.08, 1.05, 3.2), (1.68, .4, .7, .7, 2.6), (1.71, 0., 0., 0., 2.)):
            c, s = (np.sign(f) * np.abs(f) ** (2 / soft) for f in (np.cos(a), np.sin(a)))
            fold = 1 + .035 * np.sin(a * 11 + h * 2) * (1.5 - h) * (wide > 0)
            rows.append(np.stack([c * wide * fold, np.where(s > 0, front, back) * s * fold, h + .03 * np.sin(a * 7) * (h > .4) * (h < 1.6) - .05 * (h < .4) * np.abs(np.sin(a * 5))], -1))
        m.grid("canvas", np.array(rows), tint=tint)
        ring = np.array(rows[1]) * (1.02, 1.02, 1)
        tube(m, "rope", ring, .018, 5, tint="white")
        for k in range(0, 32, 2):
            rod(m, "rope", ring[k], (1.02 * math.cos(a[k]), 1.02 * math.sin(a[k]), .2), .008, 4, end="none")
        v = np.linspace(.9, .9 + long, 9)
        line = np.stack([0 * v, v, 1.2 + (v - .9) * .1 - .035 * np.sin((v - .9) * 5)], -1)
        tube(m, "canvas", line, np.array([.3, .22, .15, .125, .13, .12, .125, .15, .15]), 10, tint=tint)
        for k in (2, 4, 7):
            lathe_at(m, line[k], .15, "#5b5648")


def lathe_at(m, p, r, tint):
    """A strap round the barrel's sleeve."""
    with m.at(*p, tip=-84):
        lathe(m, "canvas", [(r, -.03), (r + .012, 0), (r, .03)], seg=10, tint=tint)


def boat(m, x, y, z, side, cover=False, long=5.6):
    """An orange boat in her cradle, clear of the rail, and behind her the crane that swings her out over the side."""
    for v in (-long * .3, long * .26):
        for a in (-.95, .95):
            form.beam(m, "steel", (x + a, y + v, z), (x + a * .5, y + v, z + .75), .08, .08, tint=WHITE, vary=0)
        box(m, "steel", (x - 1.05, y + v - .07, z), (x + 1.05, y + v + .07, z + .1), .01, hide="b", tint=WHITE)
        box(m, "steel", (x - .6, y + v - .07, z + .66), (x + .6, y + v + .07, z + .78), .01, tint=WHITE), box(m, "rubber", (x - .55, y + v - .06, z + .78), (x + .55, y + v + .06, z + .86), .01, hide="b")
    things.rib(m, x, y, z + .84, 0, long, "#dc5a22", "#3a4146", "#2b2f33", True, "CENTINELA" if not cover else "", "#c65a24" if cover else None)
    with m.at(side * 4.15, y - long * .5 - 1.15, z, 90):
        lathe(m, "steel", [(.3, 0), (.3, .05), (.2, .1), (.19, 2.5), (.25, 2.55), (.25, 2.75), (0, 2.8)], seg=14, tint=BUFF)
        form.beam(m, "steel", (-.45, 0, 2.6), (3.4, 0, 3.35), .2, .28, bevel=.02, tint=BUFF, vary=0)
        rod(m, "chrome", (.14, 0, 1.3), (1.5, 0, 2.9), .055, 8, tint="silver")
        box(m, "steel", (-.8, -.24, 2.35), (-.3, .24, 2.95), .03, tint=GREY)
        rod(m, "steel", (3.3, 0, 3.3), (3.24, 0, 2.3), .012, 4), marine.pulley(m, 3.24, 0, 2.35, .1)


def door(m, x, z=.18, tint=WHITE, open_=False, h=1.72, w=.78):
    """A steel door in a wall's frame: round corners, a rim to step over, six dogs, a wheel, the rust under its hinges. 420 triangles."""
    with m.at(x, 0, z):
        shape = rounded(w + .12, h + .12, .2, 4, 0, h / 2)
        marine.trim(m, "steel", [(0, 0), (.0, .05), (-.05, .05), (-.05, 0)], np.insert(shape, 1, 0., 1), closed=True, up=(0, -1, 0), tint=tint)
        p, t = form.fill(rounded(w, h, .17, 4, 0, h / 2))
        m.put("steel", np.insert(p, 1, -.03, 1), t, np.tile((0., -1, 0), (len(p), 1)), p, tint=tint)
        for s in (-1, 1):
            for v in (.3, h * .5, h - .3):
                box(m, "steel", (s * (w / 2 - .06) - .09, -.075, v - .018), (s * (w / 2 - .06) + .05, -.045, v + .018), .004, tint="#7d8683")
        lathe_ring = [(.13 * math.cos(a), -.085, h * .55 + .13 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]
        tube(m, "steel", lathe_ring, .012, 5, tint="#7d8683")
        wear.stain(m, "rustrun", -w / 2 + .03, .28, .12, .5, .7, y=-.04), wear.stain(m, "rustwide", w * .2, 0., .5, .3, .5)


def mushroom(m, x, y, z, high=.75, r=.24):
    """A mushroom vent. 130 triangles."""
    lathe(m, "steel", [(r * .6, -.05), (r * .6, high - .2), (r * .6, high - .12), (r, high - .16), (r, high - .1), (r * .7, high), (0, high + .03)], x, y, z, 12, tint=WHITE)
    for s in (-1, 1):
        box(m, "steel", (x + s * r * .6 - .02, y - .02, z + high * .4), (x + s * r * .6 + .02, y + .02, z + high * .5), .004, tint=RED)


def hosebox(m, x, z):
    """A red box with a hose in it, in a wall's frame."""
    box(m, "steel", (x - .3, -.2, z), (x + .3, 0, z + .62), .02, hide="f", tint=RED)
    box(m, "steel", (x - .25, -.215, z + .05), (x + .25, -.2, z + .57), .008, hide="f", tint=RED)
    box(m, "chrome", (x + .16, -.235, z + .28), (x + .2, -.21, z + .36), .003, tint="silver")


def net(m, h, side, y, long):
    """A frame of pipe with a net in it, folded out level with the flight deck."""
    half, z = h.rail(y)[0], h.rail(y)[1] - .02
    a, b = half - .05, half + .0
    q = [(a, y, z), (a + .6, y, z + .2), (b + .6, y + long, z + .2), (b, y + long, z)]
    q = [(side * c, v, w) for c, v, w in q]
    tube(m, "steel", np.array([*q, q[0]]), .022, 5, tint=WHITE)
    g = np.array([[q[0], q[1]], [q[3], q[2]]])
    m.both("net", g, uv=np.array([[(0, 0), (.8, 0)], [(0, long), (.8, long)]]), tint="#4c5457")

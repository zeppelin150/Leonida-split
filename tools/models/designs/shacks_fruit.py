"""Mangoes and what grows beside them, for the stand on Cayo Hueso: single fruit in every shade of ripe, sloping trays of them, hands of plantains, seedlings in tins.

Fruit in a heap shows only its upper side, so that is all there is of it: 21 triangles each, with the blush painted on corner by corner.
"""
import math

import numpy as np

from parts.plants import cards
from shop.colour import tint as light
from shop.letters import flat, lay, moved, size_of
from shop.mesh import Model
from shop.solids import beam, box, lathe, rod, tube

# what it is: how long, wide and high in metres, how many sides, then its paints: the body, the cheek the sun was on, the side by the stem
KINDS = {
    "red": (.15, .108, .1, 7, "#eda024", "#c2301f", "#a9a93a"),
    "gold": (.145, .1, .095, 7, "#f4b92c", "#ef8b1f", "#dcc24a"),
    "green": (.155, .11, .1, 7, "#86a33c", "#b9503a", "#5f8a35"),
    "avocado": (.16, .1, .095, 7, "#4f7f2e", "#6c9a3a", "#3c6527"),
    "papaya": (.29, .135, .125, 8, "#e0a632", "#e8882c", "#7f9a3c"),
    "lime": (.078, .07, .066, 5, "#8fb13c", "#a9c24a", "#6f9634"),
    "passion": (.078, .075, .07, 5, "#6a3247", "#874a5c", "#55293a"),
    "coconut": (.22, .2, .19, 11, "#7a9a45", "#a9a04c", "#8d7a4a"),
}


def kits(m, kind, n=4):
    """A few of one fruit, each with its blush on another side."""
    return [_fruit(m, *KINDS[kind]) for _ in range(n)]


def _fruit(m, long, wide, high, seg, body, cheek, stem):
    kit = Model("fruit", int(m.dice.integers(1 << 30)))
    a = np.arange(seg) * 2 * math.pi / seg
    up = np.radians([-20, 40])[:, None]
    ring = np.stack([np.cos(up) * np.cos(a), np.cos(up) * np.sin(a), np.sin(up) * np.ones(seg)], -1).reshape(-1, 3)
    ball = np.concatenate([ring, [(0, 0, 1)]])
    p = ball * (long / 2, wide / 2, high / 2) * np.stack([np.ones(len(ball)), 1 + .16 * ball[:, 0], np.ones(len(ball))], -1) + (0, 0, high / 2)
    n = ball / (long, wide, high)
    k = np.arange(seg)
    t = np.concatenate([np.stack([k, (k + 1) % seg, seg + (k + 1) % seg], -1), np.stack([k, seg + (k + 1) % seg, seg + k], -1), np.stack([seg + k, seg + (k + 1) % seg, np.full(seg, 2 * seg)], -1)])
    way = m.rnd(-1.2, 1.2)
    sun = np.clip(.35 + .9 * (ball @ (math.cos(way) * .5, math.sin(way) * .8, .45)), 0, 1)[:, None]
    near = np.clip(-1.3 * ball[:, :1] - .25, 0, 1)
    tone = (light(body) * (1 - sun) + light(cheek) * sun) * (1 - near) + light(stem) * near
    kit.put("smooth", p, t, n / np.linalg.norm(n, axis=1, keepdims=True), p[:, :2] * 3, tint=tone * np.where(ball[:, 2:] < 0, .42, 1.))           # anything shinier draws a bright line round each of them
    return kit


def lay_in(m, ready, w, d, step, top, loose=20., outline=None):
    """One layer of fruit over w by d about the frame's origin, every other row moved half a step. top(u, v) is how high it lies, u and v from -1 to 1;
    outline(u, v) says where there is none."""
    rows = max(1, round(d / step[1]))
    for j in range(rows):
        many = max(1, round(w / step[0] - .5 * (j % 2)))
        for i in range(many):
            x, y = ((i + .5) / many - .5) * w * (1 - .5 * (j % 2) * step[0] / w), ((j + .5) / rows - .5) * d
            u, v = 2 * x / w, 2 * y / d
            if outline and not outline(u, v):
                continue
            spot = (x + m.rnd(-.1, .1) * step[0], y + m.rnd(-.1, .1) * step[1], top(u, v) + m.rnd(-.008, .008), m.rnd(-loose, loose) + 180 * m.chance(.5), m.rnd(.92, 1.08))
            m.place(m.pick(ready), [spot], vary=.07)


def tray(m, x, y, z, w, d, kind, slope=20., heap=.05, step=None, tint="sand", loose=22.):
    """A shallow box of old boards that leans towards the road, heaped with one kind of fruit. x, y, z is the middle of its floor."""
    long, wide, *_ = KINDS[kind]
    step = step or (long * .97, wide * .96)
    with m.at(x, y, z, tip=-slope):
        box(m, "bare", (-w / 2, -d / 2, -.018), (w / 2, d / 2, 0), bevel=0, tint="tan")
        for s in (-1, 1):
            box(m, "bare", (s * (w / 2 - .01) - .01, -d / 2, 0), (s * (w / 2 - .01) + .01, d / 2, .085 + m.rnd(0, .01)), bevel=0, cut=2, hide="b", tint=tint, vary=.1)
            box(m, "bare", (-w / 2 - .01, s * (d / 2 + .01) - .01, -.018), (w / 2 + .01, s * (d / 2 + .01) + .01, .1 + m.rnd(0, .015)), bevel=.004 * (s > 0), cut=2, tint=tint, vary=.1)
        m.quads("plastic", [[(-w / 2 + .02, -d / 2, .04), (w / 2 - .02, -d / 2, .04), (w / 2 - .02, d / 2, .04), (-w / 2 + .02, d / 2, .04)]], tint=tuple(light(KINDS[kind][4]) * .4))
        lay_in(m, kits(m, kind), w - .04, d - .02, step, lambda u, v: .022 + heap * (1 - u ** 4) * (1 - v ** 4), loose)


def pineapple(m, x, y, z, size=1.):
    """A pineapple standing up. 85 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 90), lean=m.rnd(-6, 6), size=size):
        lathe(m, "plastic", [(.04, 0), (.064, .035), (.068, .1), (.056, .165), (.02, .195)], seg=7, limit=70, tint=m.pick(("#d99a2c", "#c98a2c", "#b6963a")), vary=.1)
        for k in range(9):
            a, out, high = k * 2.4, .03 + .009 * k, .19 - .012 * k
            side = np.array([-math.sin(a), math.cos(a), 0]) * .016
            foot, tip = np.array([math.cos(a) * .012, math.sin(a) * .012, .18]), np.array([math.cos(a) * (.02 + out), math.sin(a) * (.02 + out), .19 + high])
            for s in (1, -1):
                m.quads("plastic", [[foot - s * side, foot + s * side, tip + s * side * .15, tip - s * side * .15]], tint=("#5f8a4a", "#4b7a45")[k % 2])


def plantains(m, x, y, z, tiers=4, size=1., tint="#9db544"):
    """A stem of green plantains hung by its foot, every hand curling up. 120 triangles a hand."""
    with m.at(x, y, z, turn=m.rnd(0, 360), size=size):
        rod(m, "rope", (0, 0, 0), (0, 0, -.16), .006, 4, end="none")
        tube(m, "bare", [(0, 0, -.14), (.01, 0, -.3 - .16 * tiers), (.03, 0, -.46 - .16 * tiers)], (.024, .018, .01), 5, tint="#7d8a4a")
        for k in range(tiers):
            for i in range(6):
                a, low = i * math.pi / 3 + k * .5, -.27 - .16 * k
                out = np.array([math.cos(a), math.sin(a), 0])
                line = [out * .02 + (0, 0, low), out * .095 + (0, 0, low - .01), out * .13 + (0, 0, low + .1)]
                tube(m, "plastic", line, (.014, .022, .008), 4, tint=tint, vary=.14)


def seedling(m, x, y, z, high=.5, wide=.15):
    """A young mango in a tin or a nursery pot. 90 triangles."""
    paint, stuff = m.pick((("#2b2a28", "rubber"), ("#2b2a28", "rubber"), ("#b9543a", "smooth"), ("#c9c4b4", "zinc"), ("#4f7f8a", "steel")))
    with m.at(x, y, z, turn=m.rnd(0, 360), lean=m.rnd(-3, 3)):
        lathe(m, stuff, [(.36 * wide, 0), (.5 * wide, .95 * wide), (.43 * wide, .95 * wide), (.42 * wide, .84 * wide)], seg=6, limit=60, tint=paint, vary=.1)
        lathe(m, "soil", [(.43 * wide, .85 * wide), (0, .88 * wide)], seg=6, limit=60, tint="#a89a86")
        rod(m, "bare", (0, 0, .8 * wide), (.01, .01, .62 * high), .006, 3, end="none", tint="#7d6a4a")
        a = np.arange(4) * 1.57
        side = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
        cards(m, "schefflera", side * .01 + (0, 0, .55 * wide), side * .42 + (0, 0, 1.), side, high * m.dice.uniform(.75, 1.05, 4), droop=-.45, rows=2, tone=m.rnd(.95, 1.25), centre=(0, 0, high * .3))


def card(m, x, y, z, words, price, tint="#f6ecd4", inks=("navy", "red"), w=.27, h=.2, turn=0., tip=0.):
    """A price on a stick, hand-lettered."""
    with m.at(x, y, z, turn=180 + turn, tip=tip, lean=m.rnd(-5, 5)):
        box(m, "bare", (-.011, .004, -.2), (.011, .016, h * .8), bevel=0, hide="b", tint="tan")
        box(m, "paint", (-w / 2, -.008, 0), (w / 2, .004, h), bevel=.002, tint=tint)
        for text, font, high, at, ink in ((words, "marker", h * .24, h * .77, inks[0]), (price, "marker", h * .44, h * .34, inks[1])):
            word = lay(text, font, high, fine=.045)
            flat(m, "paint", [(ink, moved(word, 0, at, m.rnd(-2, 2), min(1., (w - .04) / size_of(word)[0])))], -.0095)


def crate(m, x, y, z, turn=0., w=.5, d=.36, h=.28, kind=None, tint="sand", tip=0., ends=None):
    """An old slatted picking crate, its ends solid, sometimes with fruit in it. 100 triangles, and 21 for each fruit."""
    with m.at(x, y, z, turn=turn, tip=tip):
        box(m, "bare", (-w / 2, -d / 2, .01), (w / 2, d / 2, .025), bevel=0, tint="tan")
        for s in (-1, 1):
            box(m, "bare", (s * (w / 2 - .009) - .009, -d / 2, .025), (s * (w / 2 - .009) + .009, d / 2, h), bevel=0, hide="b", tint=ends or tint, vary=.08)
            for k in range(3):
                beam(m, "bare", (-w / 2, s * (d / 2 + .005), .055 + k * (h - .07) / 2.35), (w / 2, s * (d / 2 + .005), .055 + k * (h - .07) / 2.35), .01, .068, bevel=0, tint=tint, vary=.12)
        if kind:
            long, wide, *_ = KINDS[kind]
            m.quads("plastic", [[(-w / 2 + .02, -d / 2, h * .68), (w / 2 - .02, -d / 2, h * .68), (w / 2 - .02, d / 2, h * .68), (-w / 2 + .02, d / 2, h * .68)]], tint=tuple(light(KINDS[kind][4]) * .22))
            lay_in(m, kits(m, kind, 3), w - .04, d - .02, (long * .95, wide * .95), lambda u, v: h * .7 + .05 * (1 - u ** 4) * (1 - v ** 4))


def upturned(m, x, y, z, turn=0., w=.62, d=.42, h=.35, tint="sand", ends=None):
    """Such a crate upside down, to sit on or to put things on."""
    with m.at(x, y, z + h, turn, lean=180):
        crate(m, 0, 0, 0, 0, w, d, h, tint=tint, ends=ends)

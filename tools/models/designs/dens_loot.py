"""What the pickpockets of Duval Street bring home: wallets, cards, watches, phones, by the handful. The pile on the table is a model of its own, which the game
takes away when the player does; the trailer has more of the same in crates and suitcases."""
import math

import numpy as np

from shop.solids import box, lathe, rod, tube

LEATHER = ("#5a3a26", "#2b2422", "#7a4e2e", "#8c6a46", "#3a2a2c", "#a33a4a", "#3f5a4a", "#c9a06a")
CARDS = ("#2f5f93", "#c9a23a", "#b33a2c", "#d8d4c8", "#3f8f7a", "#3a3d4a", "#d07a9a", "#8a9aa8")


class Heap:
    """Lets things fall on a heap: it remembers how high the heap is in every square centimetre, and lays each new thing flat on what is already there."""
    step, half = .01, .46

    def __init__(self, m, high=.1, wide=.3):
        self.m, n = m, int(2 * self.half / self.step) + 1
        self.x, self.y = np.meshgrid(np.linspace(-self.half, self.half, n), np.linspace(-self.half, self.half, n))
        self.h = self.mound(self.x, self.y, high, wide)

    @staticmethod
    def mound(x, y, high=.1, wide=.3):
        """The bag it was all tipped out of, flat and crumpled, which lies under it."""
        r = np.hypot(x - .02, y + .03) / (wide * (1 + .07 * np.sin(3 * np.arctan2(y, x))))
        return high * np.clip(1 - r ** 1.8, 0, 1)

    def lay(self, w, d, thick, far, draw):
        """One thing, w by d and so thick, somewhere within far of the middle."""
        m, a, r = self.m, self.m.rnd(0, 6.283), far * math.sqrt(self.m.rnd(0, 1))
        x, y, t = .02 + r * math.cos(a), -.03 + r * math.sin(a), m.rnd(0, 6.283)
        ax, ay = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        u, v = (self.x - x) * ax[0] + (self.y - y) * ax[1], (self.x - x) * ay[0] + (self.y - y) * ay[1]
        under = (abs(u) < w / 2) & (abs(v) < d / 2)
        su, sv, z = np.linalg.lstsq(np.column_stack([u[under], v[under], np.ones(under.sum())]), self.h[under], rcond=None)[0]
        su, sv = np.clip([su, sv], -.45, .45)
        low = max(z + .8 * (self.h[under] - z - su * u[under] - sv * v[under]).max(), abs(su) * w / 2 + abs(sv) * d / 2 + .001)          # nothing goes through the table
        with m.facing((x, y, low), (*ax, su), (*ay, sv)):
            draw()
        self.h[under] = np.maximum(self.h[under], low + su * u[under] + sv * v[under] + thick)


def pile(m, wallets=33, phones=8, cards=14, watches=4, notes=8):
    """The heap: wallets lie as they fell, phones have slid to the edge, cards and a few small notes lie on them."""
    heap, a = Heap(m), np.linspace(0, 2 * math.pi, 19)
    rows = [[(x, y, float(Heap.mound(x, y)) - .003 * k) for x, y in zip(.02 + r * np.cos(a), -.03 + r * np.sin(a))] for k, r in enumerate((.25, .2, .12, .01))]
    m.grid("canvas", rows, tint="#2f2a26")
    for k in range(wallets):
        heap.lay(.112, .09, .014, .31, lambda: wallet(m, k % 7 == 3))
    for k in range(phones):
        heap.lay(.074, .154, .0095, .33, lambda: phone(m, k))
    for k in range(cards + notes):
        heap.lay(.086, .054, .001, .3, lambda: card(m, k)) if k % 3 else heap.lay(.15, .066, .002, .31, lambda: note(m))
    for k in range(watches):
        heap.lay(.05, .07, .03, .2, lambda: watch(m, k))


def wallet(m, opened=False):
    """A folded wallet with a strip of card looking out; or one that lies open and empty."""
    tint = m.pick(LEATHER)
    if opened:
        for s in (-1, 1):
            with m.at(lean=-s * 9):
                box(m, "canvas", (0, -.045, 0), (s * .098, .045, .009), bevel=0, tint=tint)
        return box(m, "smooth", (.012, -.03, .009), (.08, .03, .0105), bevel=0, hide="b", tint="#d9d2c0")
    w, d, h = m.rnd(.05, .062), m.rnd(.04, .05), m.rnd(.012, .019)
    box(m, "canvas", (-w, -d, 0), (w, d, h), bevel=.005, tint=tint)
    box(m, "smooth", (-w * .8, d - .004, h * .4), (w * .8, d + .004, h * .6), bevel=0, tint=m.pick(CARDS))


def phone(m, k):
    """A phone, face up with a cracked or a lit glass, or face down in its case."""
    down = k % 3 == 1
    box(m, "plastic", (-.037, -.077, 0), (.037, .077, .0095), bevel=.003, tint=m.pick(("#22252a", "#d8d9db", "#d0a0a8", "#3f6f8f")) if down else "#1c1e21")
    if down:
        return [lathe(m, "gloss", [(.008, .0095), (.008, .0115), (0, .0115)], -.02, .06 - .02 * j, seg=6, tint="#111214") for j in range(2)]
    m.quads("led" if k % 4 == 0 else "gloss", [[(-.034, -.07, .0108), (.034, -.07, .0108), (.034, .07, .0108), (-.034, .07, .0108)]], tint="#4f7ea8" if k % 4 == 0 else "#14171b")


def card(m, k):
    """A bank card or a driving licence: a colour, a stripe, a small square."""
    q = [(-.043, -.027, 0), (.043, -.027, 0), (.043, .027, 0), (-.043, .027, 0)]
    m.quads("gloss", [q, q[::-1]], tint=CARDS[k % len(CARDS)])
    m.quads("gloss", [[(-.03, -.004, .0008), (-.016, -.004, .0008), (-.016, .008, .0008), (-.03, .008, .0008)]] if k % 2 else [[(-.043, .01, .0008), (.043, .01, .0008), (.043, .02, .0008), (-.043, .02, .0008)]],
            tint="#d9b44a" if k % 2 else "#26221f")


def note(m):
    """A note with a bend in it."""
    b = m.rnd(.002, .01)
    line = [(x, b * math.sin(math.pi * u)) for x, u in zip((-.078, -.026, .026, .078), (0, .33, .67, 1))]
    q = [[(a, -.033, h), (c, -.033, g), (c, .033, g), (a, .033, h)] for (a, h), (c, g) in zip(line, line[1:])]
    m.quads("smooth", q + [v[::-1] for v in q], tint=m.pick(("#a9b893", "#b9c2a0", "#c4b394")))


def watch(m, k):
    """A wrist watch on its closed strap."""
    metal = "#d9b44a" if k % 2 else "#c9cdd0"
    a = np.linspace(-1.35, 4.5, 9)
    tube(m, "chrome" if k % 3 else "canvas", np.stack([.0 * a, .03 * np.cos(a), .016 + .024 * np.sin(a) * .6 + .0], -1), .0065, 4, tint=metal if k % 3 else "#4a2f22")
    with m.at(0, 0, .03):
        lathe(m, "gloss", [(.019, -.004), (.02, .004), (.016, .007)], seg=9, tint=metal), lathe(m, "smooth", [(.017, .0055), (0, .0055)], seg=9, tint="#f0ede2" if k % 2 else "#1c2733")
        rod(m, "plastic", (0, 0, .0065), (.009, .008, .0065), .001, 3, end="none", tint="#1c1c1c")

"""What the straw market sells, piece by piece: hats, bags, baskets, fans, mats, dolls, drums, shakers and wooden turtles, plaited out of palm leaf or cut out of driftwood.

Each is a small model of its own that is stamped many times over (Model.place). Things that stand are drawn on z = 0 with their front to +y, things that hang
have their back at y = 0 and their middle at z = 0. Ready(m) makes a few of each once; the stalls take from it.
"""
import math

import numpy as np

from shop.mesh import Model, unit
from shop.outline import circle
from shop.solids import beam, box, lathe, rod, tube

RAFFIA = ("#c8453a", "#e0a02e", "#2f8f8c", "#d9608c", "#3d6fa8", "#5b9a4a", "#e07a35", "#7d4f8f")          # what raffia is dyed here
STRAWS = ("#f4e2b4", "#e6cf9a", "#fbeecb", "#d6bb82")
PLAITS = ("canvas", "wicker", "canvas", "rope")                     # palm leaf woven fine, split cane, which is browner, and leaf sewn in braids
PALES = {"rope": "#fff6df", "canvas": "#dcc48c", "wicker": "#ffffff"}


def kit(m, draw, *how, **more):
    """A piece as a model of its own, thrown with the big one's dice."""
    k = Model("goods", int(m.dice.integers(1 << 30)))
    draw(k, *how, **more)
    return k


def hat(m, band="#c8453a", plait="rope", r=.21, crown=.11, hung=False):
    """A sun hat with a ribbon; hung, its crown looks out from the wall. 70 triangles."""
    seg, rise = 10, [(r, .012), (r * .5, .034), (r * .468, .05), (r * .42, crown), (0, crown + .022)]
    with m.at(0, .0, 0, tip=-90) if hung else m.at():
        straw = PALES[plait]
        lathe(m, plait, rise[:2], seg=seg, limit=60, tint=straw)
        lathe(m, "canvas", [(r * .502, .033), (r * .458, .062)], seg=seg, limit=60, tint=band)
        lathe(m, plait, rise[2:], seg=seg, limit=60, tint=straw)
        if not hung:
            lathe(m, "wicker", [(0, .03), (r, .012)], seg=seg, limit=60, tint="#c9a878")
        else:                                                                            # its back shows where it hangs over the edge of a screen
            m.put("wicker", [*((a, b, .0115) for a, b in circle(r, seg)), (0, 0, .018)], [(seg, (k + 1) % seg, k) for k in range(seg)], tint="#c9a878")


def pile_of_hats(m, n=5, band="#2f8f8c", plait="canvas"):
    """Hats one on the other, as they come out of the boat. 40 triangles each."""
    for k in range(n - 1):
        with m.at(m.rnd(-.012, .012), m.rnd(-.012, .012), .045 * k):
            lathe(m, plait, [(.2, .004), (.21, .014), (.1, .034)][k > 0:], seg=10, limit=60, tint=PALES[plait], vary=.07)
    lathe(m, "wicker", [(.12, 0), (.12, .045 * n)], seg=7, limit=70, tint="#a98a5a")
    with m.at(0, 0, .045 * (n - 1)):
        hat(m, band, plait)


def _sack(m, w, h, d, stuff, tint, lip=None):
    """The body of a bag: an oval that is fuller at its foot, open on top with the dark inside."""
    a = np.linspace(0, 2 * math.pi, 11)
    rows = [(.9, 0.), (1., .3), (.9, 1.)]
    p = np.array([[(w / 2 * s * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)), d / 2 * (1 if k < 2 else .74) * s * math.sin(t), h * z) for t in a] for k, (s, z) in enumerate(rows)])
    m.grid(stuff, p, tint=tint), m.put(stuff, p[0, :-1], [(0, k + 1, k) for k in range(1, 9)], tint=tint)          # it hangs: one sees its bottom
    m.grid("canvas", p[-1:] * (1.02, 1.03, 1) + np.array([(0, 0, -h * .09), (0, 0, .004)])[:, None], tint=lip or tint)
    top = p[-1, :-1] - (0, 0, .02)
    m.put("dark", np.concatenate([top, [top.mean(0)]]), [(k, (k + 1) % 10, 10) for k in range(10)], tint="#4a3a26")


def _daisy(m, x, z, r, paint, y, heart="#f2d15a"):
    """A flower of raffia sewn on: petals and a heart, flat. 10 triangles."""
    for size, tint, out, seg, notch in ((r, paint, .004, 10, .55), (r * .36, heart, .008, 5, 1.)):
        q = [(x, y + out, z), *((x + a * size * (notch if j % 2 else 1), y + out, z + b * size * (notch if j % 2 else 1)) for j, (a, b) in enumerate(circle(1., seg)))]
        m.put("canvas", q, [(0, 1 + (j + 1) % seg, 1 + j) for j in range(seg)], [(0, 1, 0)] * (seg + 1), tint=tint)


def bag(m, paint="#c8453a", second="#e0a02e", w=.38, h=.3, plait="canvas", dyed=None):
    """A tote with flowers of raffia on it and two soft handles; hung, it hangs by them. dyed paints the whole bag. 150 triangles."""
    d = w * .36
    _sack(m, w, h, d, plait, dyed or PALES[plait], paint)
    for x, z, r, t in ((-.28, .5, .2, paint), (.06, .62, .24, second), (.3, .38, .17, paint)):
        _daisy(m, x * w, z * h, r * w, t, d * .47, "#f2d15a" if t != "#e0a02e" else "#7a4a2a")
    for s in (-1, 1):
        t = np.linspace(0, math.pi, 5)
        tube(m, "canvas", [(w * .24 * math.cos(a), s * d * .36, h * .97 + h * .55 * math.sin(a)) for a in t], .011, 3, end="none", tint=paint)


def basket(m, r=.17, h=.2, straw=STRAWS[1], band="#2f8f8c", handle=True):
    """A round basket with a dyed band and a hoop to carry it by. 140 triangles."""
    seg, g = 11, (1.1, 1.16)
    lathe(m, "wicker", [(0, 0), (r * .78, 0), (r, h * .42)], seg=seg, limit=60, tint=straw)
    lathe(m, "wicker", [(r, h * .42), (r * 1.06, h * .68)], seg=seg, limit=60, tint=band)
    lathe(m, "wicker", [(r * 1.06, h * .68), (r * g[0], h), (r * g[1], h + .012), (r * g[0], h + .02), (r * 1.02, h)], seg=seg, limit=60, tint=straw)
    lathe(m, "dark", [(r * 1.02, h), (0, h * .55)], seg=seg, limit=60, tint="#6a5230")
    if handle:
        tube(m, "wicker", [(r * 1.08 * math.cos(a), 0, h + r * 1.25 * math.sin(a)) for a in np.linspace(0, math.pi, 7)], .013, 3, end="none", tint=straw)


def hamper(m, r=.2, h=.5, paints=("#c8453a", "#f4e2b4", "#2f8f8c")):
    """A tall basket with its lid, in hoops of colour. 150 triangles."""
    edge = [.84, .98, 1.04, 1.04, .96, .84]
    for k, (a, b) in enumerate(zip(edge, edge[1:])):
        lathe(m, "wicker", [(r * a, h * k / 5), (r * b, h * (k + 1) / 5)], seg=12, limit=60, tint=paints[(k + 1) % 3])
    lathe(m, "wicker", [(r * .92, h), (r * .92, h + .035), (r * .55, h + .09), (.03, h + .11), (.035, h + .14), (0, h + .15)], seg=12, limit=60, tint=paints[0])


def fan(m, paint="#d9608c", r=.15):
    """A plaited hand fan on a wall, a ring of dye in it. 40 triangles."""
    ring = np.array(circle(1., 12))
    for size, tint, out in ((r, "#dcc48c", .012), (r * .74, paint, .016), (r * .5, "#dcc48c", .02)):
        m.put("canvas", [(a * size, out, b * size) for a, b in ring[::-1]], [(0, j, j + 1) for j in range(1, 11)], [(0, 1, 0)] * 12, tint=tint)
    box(m, "bare", (-.011, .003, -r - .15), (.011, .013, -r * .5), bevel=0, hide="k", tint="tan")


def mat(m, w=.9, h=1.3, paints=("#c8453a", "#e0a02e", "#2f8f8c"), straw=STRAWS[0]):
    """A plaited floor mat hung by its top edge, with dyed stripes and a fringe. 50 triangles."""
    edge = np.array([0, .05, .13, .17, .21, .3, .7, .79, .83, .87, .95, 1.])
    for k, (a, b) in enumerate(zip(edge, edge[1:])):
        x = np.linspace(-w / 2, w / 2, 3)
        y = lambda z: .02 + .02 * math.sin(z * 7)
        m.grid("wicker", [[(u, y(z), -z * h) for u in x[::-1]] for z in (b, a)], tint=straw if k % 2 == 0 else paints[k // 2 % 3])
    for u in np.linspace(-w / 2, w / 2, 16)[:-1]:
        m.quads("canvas", [[(u + .05, .02, -h), (u, .02, -h), (u + .012, .025, -h - .09), (u + .03, .025, -h - .09)]], n=[[(0, 1, 0)] * 4], tint=straw)


def doll(m, dress="#3d6fa8", shawl="#e0a02e", h=.3):
    """A straw doll in a wide skirt with a tray of fruit on her head. 100 triangles."""
    k = h / .3
    lathe(m, "canvas", [(.085 * k, 0), (.06 * k, .07 * k), (.024 * k, .15 * k)], seg=7, limit=70, tint=dress)
    lathe(m, "canvas", [(.026 * k, .14 * k), (.036 * k, .175 * k), (.012 * k, .2 * k)], seg=6, limit=70, tint=shawl)
    lathe(m, "canvas", [(0, .195 * k), (.026 * k, .212 * k), (.022 * k, .243 * k)], seg=6, limit=70, tint="#5a3824")
    lathe(m, "wicker", [(.02 * k, .243 * k), (.055 * k, .26 * k), (0, .256 * k)], seg=7, limit=70, tint=STRAWS[1])
    for a, t in enumerate(("#c8453a", "#e0a02e", "#5b9a4a", "#c8453a")):
        x, y = .026 * k * math.cos(a * 1.57), .026 * k * math.sin(a * 1.57)
        lathe(m, "canvas", [(.016 * k, .256 * k), (0, .285 * k)], x, y, seg=5, limit=90, tint=t)


def drum(m, r=.13, h=.42, paints=("#c8453a", "#f2d15a", "#2f6f4a")):
    """A goatskin drum: staves painted in hoops, rope in a zigzag, the skin with a dark heart. 100 triangles."""
    edge = ((.82, 0), (1., .3), (1.02, .62), (.94, .92))
    for k, (a, b) in enumerate(zip(edge, edge[1:])):
        lathe(m, "gloss", [(r * a[0], h * a[1]), (r * b[0], h * b[1])], seg=10, limit=60, upright=True, tint=paints[k])
    lathe(m, "rope", [(r * .99, h * .9), (r * .96, h * .97)], seg=10, limit=60)
    lathe(m, "canvas", [(r * .95, h * .94), (r * .93, h), (r * .34, h + .001)], seg=10, limit=60, tint="#ead9b8"), lathe(m, "canvas", [(r * .34, h + .001), (0, h + .002)], seg=10, tint="#9a7248")
    _cords(m, r, h)


def _cords(m, r, h):
    """The zigzag as flat strips that lie on the staves and bend with them. Where the drum curves away one sees them from behind too."""
    a = np.linspace(0, 2 * math.pi, 11)
    for s, e, k in zip(a, a[1:], range(10)):
        ends, mid = [(r * 1.015, h * .32), (r * .965, h * .9)], (s + e) / 2
        (p, low), (q, top) = ends if k % 2 else ends[::-1]
        side, out = np.array([-math.sin(s), math.cos(s), 0]) * .008, np.array([math.cos(mid), math.sin(mid), 0])
        line = [np.array([d * math.cos(t), d * math.sin(t), z]) for d, t, z in ((p, s, low), (r * .98, mid, h * .61), (q, e, top))]
        quads = [[b - side, b + side, c + side, c - side][::1 if k % 2 else -1] for b, c in zip(line, line[1:])]
        m.quads("rope", quads, n=[[out] * 4] * 2)
        if h > .5:          # one that stands on the floor; the small ones hang and lie in rows
            m.quads("rope", [[c - out * .0004 for c in q[::-1]] for q in quads], n=[[-out] * 4] * 2)


def shaker(m, paint="#e07a35", second="#f6ecd4"):
    """A calabash with seeds in it, on a stick, lying on its side. 60 triangles."""
    with m.at(0, 0, .045, lean=84):
        lathe(m, "bare", [(.009, -.12), (.01, 0)], seg=5, limit=90, tint="tan")
        for a, b, t in (((.012, -.005), (.045, .03), paint), ((.045, .03), (.045, .06), second), ((.045, .06), (0, .098), paint)):
            lathe(m, "gloss", [a, ((a[0] + b[0]) / 2 + .006, (a[1] + b[1]) / 2), b], seg=7, limit=70, tint=t)


def turtle(m, shell="#4a7a5a", skin="#9a7a4a", size=1.):
    """A turtle whittled from driftwood, painted by a child. 70 triangles."""
    with m.at(size=size):
        lathe(m, "gloss", [(.1, .018), (.085, .05), (.045, .075), (0, .082)], seg=8, limit=60, tint=shell)
        lathe(m, "gloss", [(.047, .0745), (.02, .0835), (0, .086)], seg=6, limit=60, tint="#e0a02e")
        lathe(m, "gloss", [(.022, .02), (.028, .04), (.015, .058), (0, .06)], 0, .12, 0, seg=6, limit=90, tint=skin)
        for x, y, t in ((.085, .07, -50), (-.085, .07, 50), (.075, -.07, -130), (-.075, -.07, 130)):
            with m.at(x, y, .012, turn=t):
                m.quads("gloss", [[(-.022, -.01, .01), (.022, -.01, .01), (.012, .07, .0), (-.012, .07, .0)]], tint=skin)


def pigeon(m, grey="#8f979d", neck="#4f6f6c", pecking=False, asleep=False):
    """A pigeon, 30 cm from beak to tail, looking to +y. 120 triangles."""
    dip = -.09 if pecking else -.03 if asleep else 0
    line = [(0, -.14, .085), (0, -.07, .085), (0, .0, .1), (0, .05, .125), (0, .075, .165 + dip * .5), (0, .09, .2 + dip), (0, .105, .207 + dip * 1.2)]
    tube(m, "plume", line, (.018, .05, .062, .052, .032, .027, .01), 8, tint=grey)
    tube(m, "plume", [(0, .03, .119), (0, .074, .164 + dip * .5), (0, .088, .197 + dip)], (.0625, .0385, .0305), 8, end="none", tint=neck)
    m.quads("plume", [[(-.022, -.12, .094), (.022, -.12, .094), (.032, -.24, .07), (-.032, -.24, .07)]], tint="#6a7278")
    for s in (-1, 1):
        q = [(s * .05, .03, .125), (s * .064, -.03, .1), (s * .03, -.17, .096), (s * .03, -.05, .145)]
        m.quads("plume", [q[::s]], tint="#a9b0b3"), m.quads("plume", [[(s * .0635, -.045, .1035), (s * .0655, -.03, .104), (s * .047, -.1, .1185), (s * .046, -.118, .114)][::s]], tint="#3a3f44")
        rod(m, "plastic", (s * .02, 0, 0), (s * .02, .005, .05), .004, 3, end="none", tint="#c8603a"), m.quads("plastic", [[(s * .02 - .012, -.01, .003), (s * .02 + .012, -.01, .003), (s * .02 + .014, .03, .003), (s * .02 - .014, .03, .003)]], tint="#c8603a")
    rod(m, "plastic", (0, .105, .2 + dip * 1.2), (0, .135, .192 + dip * 1.35), .006, 4, taper=.3, tint="#4a4a48")


class Ready:
    """A few of everything, each made once in several colours. A name gives a list of kits."""

    def __init__(self, m):
        dye = lambda k: RAFFIA[k % 8]
        self._woven(m, dye), self._made(m, dye)
        self.pigeons = [kit(m, pigeon), kit(m, pigeon, "#a5a9a8", "#6f5f74"), kit(m, pigeon, "#6f767c", "#40585a", asleep=True), kit(m, pigeon, "#d8d6cf", "#a9a39a", pecking=True)]

    def _woven(self, m, dye):
        self.hats = [kit(m, hat, dye(k), PLAITS[k % 4], .2 + .02 * (k % 3)) for k in range(4)]
        self.hung_hats = [kit(m, hat, dye(k + 2), PLAITS[k % 4], .19 + .03 * (k % 2), hung=True) for k in range(5)]
        self.hat_piles = [kit(m, pile_of_hats, 4 + k, dye(k + 1), PLAITS[k % 4]) for k in range(3)]
        self.bags = [kit(m, bag, dye(k), dye(k + 3), .36 + .04 * (k % 3), .28 + .03 * (k % 2), ("canvas", "wicker", "canvas")[k % 3], (None, None, dye(k + 5), None, dye(k + 1))[k % 5]) for k in range(6)]
        self.baskets = [kit(m, basket, .14 + .025 * k, .16 + .03 * (k % 3), STRAWS[k % 4], dye(k + 2), k != 1) for k in range(5)]
        self.hampers = [kit(m, hamper, .17 + .03 * k, .4 + .1 * k, (dye(k), STRAWS[k], dye(k + 2))) for k in range(3)]

    def _made(self, m, dye):
        self.fans = [kit(m, fan, dye(k), .13 + .02 * (k % 2)) for k in range(4)]
        self.mats = [kit(m, mat, .8 + .1 * k, 1.05 + .1 * k, (dye(k), dye(k + 3), dye(k + 5)), STRAWS[k]) for k in range(3)]
        self.dolls = [kit(m, doll, dye(k), dye(k + 3), .28 + .03 * (k % 2)) for k in range(5)]
        self.drums = [kit(m, drum, .1 + .03 * k, .3 + .1 * k, (dye(k), "#f2d15a", dye(k + 3))) for k in range(4)]
        self.shakers = [kit(m, shaker, dye(k)) for k in range(4)]
        self.turtles = [kit(m, turtle, ("#4a7a5a", "#3d6fa8", "#c8603a")[k], size=.9 + .25 * k) for k in range(3)]

    def put(self, m, kinds, spots, vary=.06):
        """One of kinds at each (x, y, z, turn, size)."""
        for s in spots:
            m.place(m.pick(kinds), [s], vary=vary)

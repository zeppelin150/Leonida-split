"""Two houses that live off a shell: a bakery called after a bun, with the bun in its gable and the oven pushing out through its end wall, and a jeweller's
with four columns as tall as the house, a pediment on them, and an oyster in it that has never shut.

Fronts are drawn in the frame of rows_house.street, arcades in the world's.
"""
import math

import numpy as np

from parts.fittings import hang
from parts.mouldings import blocks, cornice
from parts.orders import column
from parts.wear import stain
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, rod, tube

from .rows_arcades import overhead
from .rows_fronts import cheeks
from .rows_gables import gable
from .rows_goods import crate
from .rows_house import DECK, JOINT, RISE, WALK, WALL, flank, opened, sheet, street
from .rows_wear import band

BRICK = "#c48a68"


# sweet dough ------------------------------------------------------------------------------------------------------------------------------

def pastry(m, x, z, r=.9, y=0., tint="#c8893c", glaze="#f6ecd9", turns=2.7):
    """A caracola as big as a cartwheel: a coil of sweet dough with its icing, on a dish of chocolate. 1,000 triangles."""
    t = np.linspace(0, 1, 42)
    a, far = .9 - 2 * math.pi * turns * t, r * (.04 + .82 * t ** .86)
    thick = r * (.085 + .062 * t) * np.clip((1.03 - t) * 9, .25, 1)
    plate(m, "gloss", circle(r * 1.06, 26, x, z), .06, y=y - .06, back=False, tint="#5b3626")
    tube(m, "gloss", np.stack([x + far * np.cos(a), y - .06 - thick * .7, z + far * np.sin(a)], -1), thick, 7, tint=tint)
    u = np.linspace(.03, .97, 96)          # the icing, poured along the coil by somebody whose hand shook: wide here, narrow there
    a, far, thick = .9 - 2 * math.pi * turns * u, r * (.04 + .82 * u ** .86), r * (.085 + .062 * u)
    wave, wide = thick * .2 * np.sin(u * 61), thick * (.42 + .2 * np.sin(u * 83 + 1))
    at = lambda d, lift: np.stack([x + (far + d) * np.cos(a), y - .06 - thick * .7 - np.sqrt(thick ** 2 - d ** 2) - lift, z + (far + d) * np.sin(a)], -1)
    m.grid("gloss", np.stack([at(wave + wide * s, lift) for s, lift in ((-1, -.006), (-.6, .016), (.6, .016), (1, -.006))]), None, None, tint=glaze)


def oven(m, x, h, r=1.02, high=1.72, top=9.4):
    """The back of the baker's oven, which pushes out through the end wall like a beehive, and its chimney. 260 triangles. In the frame of the end."""
    lathe(m, "oldbrick", [(r + .05, 0), (r + .05, .5), (r, .53)], x, 0, 0, 14, limit=50, first=180, sweep=180, tint=BRICK)
    lathe(m, "stucco", [(r, .53), (r * .97, .8), (r * .84, 1.15), (r * .6, 1.45), (r * .3, high - .05), (0, high)], x, 0, 0, 14, limit=60, first=180, sweep=180, tint="#e8dfca")
    lathe(m, "iron", [(r * .985, .78), (r * .99, .8), (r * .965, .84)], x, 0, 0, 14, limit=60, first=180, sweep=180, tint="black")
    box(m, "oldbrick", (x - .27, -.4, 1.2), (x + .27, 0, h.eave + .1), bevel=.01, cut=1.2, hide="fb", tint=BRICK)
    box(m, "oldbrick", (x - .27, -.4, h.eave + .1), (x + .27, .14, top), bevel=.01, cut=1.2, hide="b", tint=BRICK)
    box(m, "stone", (x - .33, -.46, 1.5), (x + .33, 0, 1.6), bevel=.016, hide="f", tint="#e8dfca")
    # where the ashes come out
    for a, b, v0, v1, e, stuff, paint in ((-.2, .2, .1, .42, .045, "iron", "#3a3634"), (-.15, .15, .14, .38, .06, "iron", "black"), (.11, .17, .24, .28, .08, "iron", "grey")):
        box(m, stuff, (x + a, -r - e, v0), (x + b, -r + .05, v1), bevel=.006, hide="f", tint=paint)
    box(m, "stone", (x - .34, -.47, top), (x + .34, .21, top + .1), bevel=.014, tint=h.trim), box(m, "dark", (x - .2, -.33, top + .09), (x + .2, .07, top + .13), bevel=0, hide="b")
    for dx, z, w, high_ in ((0, top - .9, .9, 2.4), (.2, 2.3, 1.6, 2.6), (-.3, 1.9, 1.3, 1.9)):
        stain(m, "soot", x + dx, z, w, high_, .75, -.006)


def woodpile(m, x0, x1, high=1.1, r=.098, deep=.5):
    """Logs for it, stacked between two stakes. 20 triangles a log."""
    wide, rows = 2 * r, max(2, round(high / (1.8 * r)))
    for k in range(rows):
        for i in range(int((x1 - x0) / wide) - k % 2):
            x = x0 + r + wide * (i + .5 * (k % 2))
            rod(m, "bare", (x, -m.rnd(deep - .08, deep), r + 1.72 * r * k), (x, -.04, r + 1.72 * r * k), r * m.rnd(.84, 1.), 5, tint=m.pick(("#a8825c", "#8f6c4c", "#b8936a")))
    for x in (x0 - .03, x1 + .03):
        beam(m, "bare", (x, -deep * .5, 0), (x, -deep * .5, high + .2), .05, .05, up=(0, 1, 0), bevel=0)


def trolley(m, x, y=-.3, z=WALK, w=.72, high=1.62, kinds=("#eba85a", "#b97440", "#f3d49a", "#dd9a50")):
    """A baker's rack on wheels, every tray another kind. 420 triangles."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam(m, "steel", (x + sx * w / 2, y + sy * .2, z + .08), (x + sx * w / 2, y + sy * .2, z + high), .03, .03, bevel=0, tint="silver")
            lathe(m, "rubber", [(0, 0), (.04, .01), (.04, .07), (0, .08)], x + sx * w / 2, y + sy * .2, z, 6, tint="black")
    for k, tint in enumerate(kinds):
        v = z + .3 + (high - .42) * k / (len(kinds) - 1)
        box(m, "steel", (x - w / 2, y - .22, v - .02), (x + w / 2, y + .22, v), bevel=0, tint="silver")
        baked(m, x - w / 2 + .03, x + w / 2 - .03, y, v, (4, 3, 2, 3)[k % 4], .36, tint)


def loaf(m, x, y, z, long=.2, wide=.2, high=.1, tint="#c98a45", turn=0.):
    """One loaf, risen and baked. 24 triangles."""
    u, v = np.meshgrid((-1, -.72, 0, .72, 1), (-1, -.55, .55, 1))
    a, b = long / 2 * u * np.sqrt(1 - .38 * v ** 2), wide / 2 * v * np.sqrt(1 - .38 * u ** 2)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    m.grid("foam", np.stack([x + a * c - b * s, y + a * s + b * c, z - .003 + high * np.sqrt(np.clip((1 - u ** 4) * (1 - v ** 4), 0, 1))], -1), None, None, tint=tint, vary=.08)


def baked(m, x0, x1, y, z, n=5, deep=.3, tint="#c98a45", high=.09):
    """A row of them on a shelf, their ends to the street if there are many."""
    step = (x1 - x0) / n
    for k in range(n):
        loaf(m, x0 + step * (k + .5), y + m.rnd(-.01, .01), z, step * .92, deep, high * m.rnd(.9, 1.15), tint, m.rnd(-5, 5))


def crusty(m, x, y, z=WALK, n=3):
    """Flat crates of round bread, one on the other. 150 triangles each."""
    for k in range(n):
        crate(m, x + m.rnd(-.03, .03), y, z + .2 * k, .62, .42, .17, turn=m.rnd(-4, 4), slats=1)
    for s in (-1, 1):
        loaf(m, x + s * .14, y, z + .2 * n - .1, .29, .34, .17, "#dd9a50", m.rnd(-9, 9))


# four columns ----------------------------------------------------------------------------------------------------------------------------

def giant(m, h, xs=(-.925, -.34, .34, .925), r=.29, z=7., foot=.66, style="ionic", low=3.06):
    """Columns as tall as the house, on blocks, at the street's edge; the rooms stand just behind them on a beam from wall to wall. 2,000 triangles."""
    y, half = h.face - .35, h.half
    for share in xs:
        x = share * half
        box(m, "stone", (x - .38, y - .33, WALK - .01), (x + .38, y + .33, WALK + foot - .1), bevel=.02, cut=.9, hide="b", tint=h.trim)
        box(m, "stone", (x - .43, y - .34, WALK + foot - .1), (x + .43, y + .345, WALK + foot), bevel=.02, tint=h.trim)
        box(m, "stone", (x - .43, y - .34, WALK - .01), (x + .43, y + .345, WALK + .12), bevel=.02, hide="b", tint=h.trim)
        with street(m, h.face):
            band(m, "splash", -x - .38, -x + .38, WALK, .5, h.age, -.006)
        column(m, x, y, WALK + foot, z, style, r, tint=h.trim, plain=True, seg=13)
    with street(m, h.back):
        box(m, "stone", (-half, 0, low), (half, .34, DECK), bevel=.012, cut=1.2, hide="t", tint=h.trim)
        for a, b, e in ((low + .3, low + .36, .03), (DECK - .12, DECK + .02, .05)):
            box(m, "stone", (-half, -e, a), (half, .01, b), bevel=.01, cut=2., hide="f", tint=h.trim)
        band(m, "streaks", -half, half, DECK, .7, h.age, -.004)
    for s in (-1, 1):
        x0, x1 = sorted((s * (half - .002 * (s != h.way)), s * (half - .24)))          # not in the plane of that beam's end
        box(m, "stone", (x0, WALL - .02, low + .04), (x1, h.back - .33 * (s == h.way), DECK), bevel=.012, cut=1., hide="tkf", tint=h.inside)
    overhead(m, h, h.back - .34)


def portico(m, h, z=7., top=10.2, frieze="#27406b", things=(), more=()):
    """What they carry: a beam, a frieze in another colour with room for a name, a cornice, and the pediment. 900 triangles."""
    deep, mid = h.face - h.back, h.eave - .1
    with street(m, h.face):
        box(m, "stone", (-h.half, .036, z), (h.half, deep + .02, z + .22), bevel=.012, cut=1.2, hide="t", tint=h.trim)
        box(m, "stone", (-h.half, 0, z + .17), (h.half, .05, z + .26), bevel=.01, cut=2., hide="f", tint=h.trim)
        box(m, "stucco", (-h.half, .05, z + .22), (h.half, deep + .02, h.eave + .01), bevel=0, cut=1.2, hide="tbf", tint=frieze)
        cornice(m, (-h.half, h.half), mid, .24, .2, None, tint=h.trim, age=h.age, steps=1)
        xs = np.arange(-h.half + .1, h.half - .1, .24)
        blocks(m, "stone", [(x, -.09, mid - .07) for x in xs], [(x + .12, .06, mid + .03) for x in xs], "lrkbt", h.trim)
    cheeks(m, h, mid)
    gable(m, h, "temple", top, things=things, more=more, wide=.24)
    if h.way:          # the parapet over the open end goes on as far as the pediment
        a, b = sorted((h.way * (h.back - .02), h.way * (h.face - .2)))
        with flank(m, h.way * h.half, h.way):
            box(m, "stucco", (a, 0, h.eave + .012), (b, 2 * JOINT, h.eave + RISE), bevel=0, cut=1.2, hide="b", tint=h.body)
            box(m, "stone", (a, -.05, h.eave + RISE), (b, 2 * JOINT + .05, h.eave + RISE + .1), bevel=.02, cut=1.5, tint=h.trim)


# pearls ------------------------------------------------------------------------------------------------------------------------------------

def oyster(m, x, z, r=.8, y=0., nacre="#f0e3ea", shell="#a8a096", pearl="#fffaf0"):
    """An oyster that stands open against a wall, and what is in it. 430 triangles."""
    n = 24
    a = np.linspace(-.28, math.pi + .28, n + 1)
    edge = r * (1 + .05 * np.cos(a * 15))
    line = lambda share, out: [(x + math.cos(p) * e * share, y - out - .035 * share * (k % 2), z + math.sin(p) * e * share * .95) for k, (p, e) in enumerate(zip(a, edge))][::-1]
    inner = [line(.06, .03), line(.45, .05), line(.8, .13), line(1., .26)]
    m.grid("gloss", inner, None, None, tint=nacre, vary=.03)
    m.grid("smooth", [line(1., .26), line(1.02, .25), line(1.0, 0)], None, None, tint=shell)
    for k, way in ((0, 1), (-1, -1)):          # where its edge ends, beside the lower half
        rim = [row[k] for row in inner]
        m.quads("smooth", [[p, q, (q[0], y + .01, q[2]), (p[0], y + .01, p[2])][::way] for p, q in zip(rim, rim[1:])], tint=shell)
    lathe(m, "smooth", [(r * .2, -r * .46), (r * .55, -r * .34), (r * .8, -r * .12), (r * .86, 0), (r * .8, .01), (0, -.05)], x, y, z - r * .06, 14, limit=50, first=180,
          sweep=180, tint=shell)
    with m.at(x, y - r * .42, z + r * .2):
        t = np.linspace(-math.pi / 2, math.pi / 2, 8)
        lathe(m, "lamp", [(r * .29 * math.cos(v), r * .29 * math.sin(v)) for v in t], seg=12, limit=80, tint=pearl)


def pearls(m, a, b, sag=.45, n=9, r=.085, tint="#fffaf0"):
    """Lamps like pearls on a cord between two columns, the largest in the middle. 45 triangles each."""
    tube(m, "rubber", hang(a, b, sag, 7), .006, 3, "none", tint="grey")
    t = np.linspace(-math.pi / 2, math.pi / 2, 5)
    for k in range(n):
        u = (k + 1) / (n + 1)
        x, y, z = (p + (q - p) * u for p, q in zip(a, b))
        q = r * (.7 + .6 * math.sin(math.pi * u))
        lathe(m, "lamp", [(q * math.cos(v), q * math.sin(v)) for v in t], x, y, z - 4 * sag * u * (1 - u) - q * .8, 7, limit=90, tint=tint)


def heap(m, x, w=2.4, high=.72, deep=.95, n=140):
    """What is left of some thousand oysters: a heap of opened shells against a wall, and those that have slid off it. 650 triangles."""
    top = lambda u, v: high * max(0., 1 - u * u) ** .8 * max(0., 1 - v * v) ** .9
    at = lambda u, v: np.array([x + u * w / 2, -v * deep, top(u, v)])
    net = np.array([[at(u, v) * (1, 1, m.rnd(.88, 1.02)) for u in np.linspace(-1, 1, 10)] for v in np.linspace(1, 0, 5)])
    m.grid("coral", net, None, net[..., :2] * 1.5, tint="#e4ddd0", vary=.1)
    for _ in range(n):
        u, v = m.rnd(-1.1, 1.1), min(1.2, m.rnd(.02, 1.04) + .2 * m.chance(.1))
        spot, out = at(u, v), np.array([0, 0, 1.])
        if abs(u) < 1 and v < 1:          # on the net itself, which is flatter than the curve it was drawn after
            i, k = (1 - v) * 4, (u + 1) * 4.5
            a, b, c = net[int(i), int(k)], net[int(i), int(k) + 1], net[int(i) + 1, int(k)]
            spot, out = a + (b - a) * (k % 1) + (c - a) * (i % 1), np.cross(b - a, c - a)
        out = out / np.linalg.norm(out) + m.dice.normal(0, .1, 3)
        _valve(m, spot, out / np.linalg.norm(out), m.rnd(.65, 1.45))


def _valve(m, at, out, size):
    """Half an oyster on such a heap, its mother-of-pearl to the sky or its rough back. 4 to 6 triangles, no underside."""
    one = np.cross(out, m.dice.normal(0, 1, 3))
    one = one / np.linalg.norm(one) * size
    two, a = np.cross(out, one), np.linspace(0, 2 * math.pi, 6, endpoint=False)
    rim = [at + out * .012 + (one * .066 * math.cos(t) * (1.3 if k == 0 else 1) + two * .046 * math.sin(t)) * m.rnd(.78, 1.12) for k, t in enumerate(a)]
    if m.chance(.72):
        m.quads("gloss", [rim[:4], [rim[0], rim[3], rim[4], rim[5]]], tint=m.pick(("#f4ece6", "#e6d3da", "#d6dadb", "#e9dcc4", "#c9bfae")))
    else:
        m.put("gloss", [*rim, at + out * .045], [(k, (k + 1) % 6, 6) for k in range(6)], tint=m.pick(("#8f8b81", "#a39c8c", "#77797b")))


NECK = np.array([(0, .25, .1), (.1, .41, .17), (.38, .43, .165), (.58, .22, .135), (.7, .15, .125), (.94, .14, .12), (1., .155, .13)])          # height, half its width, depth


def bust(m, x, y, z, high=.44, cloth="#2b3f63", lows=(.36,), tint="#fffaf0"):
    """Neck and shoulders of velvet, the front of them, with a string of pearls down to each of the heights in lows. 80 triangles and 75 a string."""
    turns = np.radians(np.linspace(-90, 90, 7))
    on = lambda a, v, out=0.: np.array([x + np.interp(v, *NECK.T[[0, 1]]) * high * math.sin(a), y - (np.interp(v, *NECK.T[[0, 2]]) * high + out) * math.cos(a), z + v * high])
    m.grid("canvas", np.array([[on(a, v) for a in turns] for v in NECK[:, 0]]), tint=cloth)
    m.put("canvas", [on(a, 1.) for a in turns], [(0, k, k + 1) for k in range(1, 6)], np.repeat([(0, 0, 1.)], 7, 0), tint=cloth)
    for low in lows:
        for s in np.linspace(-1, 1, 15):
            at, out = on(s * 1.5, low + (.66 - low) * abs(s) ** 1.7, .004), np.array([.8 * math.sin(s * 1.5), -math.cos(s * 1.5), .25])
            _pearl(m, at, out / np.linalg.norm(out), high * (.025 + .013 * (1 - abs(s))), tint)


def _pearl(m, at, out, r, tint):
    """Half a pearl that lies on something. 5 triangles."""
    one = np.cross(out, (0, 0, 1.))
    one = one / np.linalg.norm(one)
    ring = [one * math.cos(t) + np.cross(out, one) * math.sin(t) for t in np.linspace(0, 2 * math.pi, 5, endpoint=False)]
    m.put("gloss", [at + out * r, *(at + w * r for w in ring)], [(0, k + 1, (k + 1) % 5 + 1) for k in range(5)], np.array([out, *ring]), tint=tint)


def jewels(m, w=2., h=1.7, deep=.7):
    """What lies in such a window under a strip of light: two necks, a large one behind, boxes that stand open with a pearl each."""
    for k, (x, up, back) in enumerate(((-.6, .0, 0), (0, .3, .1), (.6, .0, 0))):
        box(m, "canvas", (x - .24, back - deep + .06, 0), (x + .24, back - deep + .44, .12 + up), bevel=0, hide="b", tint="#e9e2d6")
        bust(m, x, back - deep + .25, .12 + up, .44 + .12 * (k == 1), ("#2b3f63", "#6d2437", "#2b3f63")[k], ((.34,), (.22, .42), (.34,))[k])
    for x in (-.31, .31):
        box(m, "canvas", (x - .08, -deep + .05, 0), (x + .08, -deep + .2, .05), bevel=0, hide="b", tint="#6d2437")
        lathe(m, "gloss", [(0, 0), (.025, .02), (.018, .045), (0, .05)], x, -deep + .12, .05, 7, tint="#fffaf0")
    box(m, "led", (-w / 2 + .1, .1 - deep, h - .05), (w / 2 - .1, .15 - deep, h - .01), bevel=0, tint="#fff1d6")


def rooms(m, h, more=()):
    """Rooms that stand back behind columns as tall as the house."""
    with street(m, h.back):
        opened(m, h, sheet(-h.half, h.half, DECK, h.eave), h.front)
        for what in more:
            what(m, h)


def glazing(m, w, h, deep, tint="brass", bars=(0.,)):
    """Plate glass before an alcove, in a frame of metal. 60 triangles. Its origin is the alcove's back wall, as for all that stands in one."""
    y = -deep - .03
    m.quads("glass", [[(-w / 2, y, .02), (w / 2, y, .02), (w / 2, y, h - .02), (-w / 2, y, h - .02)]], tint=(.55, .68, .68), fade=.16)
    for a, b in (((-w / 2, 0), (w / 2, 0)), ((-w / 2, h), (w / 2, h)), ((-w / 2, 0), (-w / 2, h)), ((w / 2, 0), (w / 2, h)), *(((x * w, 0), (x * w, h)) for x in bars)):
        beam(m, "brass", (a[0], y, a[1]), (b[0], y, b[1]), .055, .05, up=(0, -1, 0), bevel=0, tint=None if tint == "brass" else tint)


def breadwall(m, w=2.3, deep=.85):
    """A hatch full of bread: a counter, three shelves that lean to the street, and what was baked at four in the morning."""
    box(m, "bare", (-w / 2 - .12, -deep - .28, .006), (w / 2 + .12, -deep + .42, .05), bevel=.012, cut=1.2, tint="#c08c50")
    for k, (z, n, tint) in enumerate(((.38, 5, "#dd9a50"), (.8, 9, "#f0c27c"), (1.2, 4, "#b97440"))):
        with m.at(0, -.2, z, tip=14):
            box(m, "bare", (-w / 2 - .2, -.19, -.03), (w / 2 + .2, .19, 0), bevel=0, cut=1.5, tint="#c08c50")
            baked(m, -w / 2 - .1, w / 2 + .1, 0, 0, n, .33, tint, (.14, .08, .15)[k])
    for x, n, tint in ((-w * .34, 3, "#e5a355"), (0, 2, "#f3d49a"), (w * .34, 4, "#c17d45")):
        box(m, "steel", (x - w * .15, -deep - .2, .05), (x + w * .15, -deep + .16, .066), bevel=0, hide="b", tint="silver")
        baked(m, x - w * .14, x + w * .14, -deep - .02, .066, n, .3, tint, .08)


def runner(m, x, y0, y1, w=1.4, tint="#27406b", edge="gold"):
    """A runner from the kerb to the door, held down by rods of brass. In the frame of the shop's wall. 10 triangles."""
    z = WALK + .012
    for a, b, v, paint in ((-w / 2, w / 2, z, edge), (-w / 2 + .07, w / 2 - .07, z + .004, tint)):
        m.quads("canvas", [[(x + a, -y1, v), (x + b, -y1, v), (x + b, -y0, v), (x + a, -y0, v)]], tint=paint)

"""More of what stands or hangs along the walk of the rows: tables and freezers, jukeboxes, books, frames, washing machines, shoes, bread.

As in rows_goods, everything is in the frame of a shop's wall: x along, z up, outside is -y, the pavement at WALK.
"""
import math

import numpy as np

from parts.props import prop
from parts.wear import stain
from pictures.signs import place
from shop import letters as writing
from shop.colour import shade
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, rod, tube

from .rows_goods import basket, crate, knobs
from .rows_house import WALK
from .rows_signs import fitted


# to sit at, to eat from ------------------------------------------------------------------------------------------------------

def tabled(m, x, y=-.42, top="white", chair="chair_white", chairs=2, r=.34, tint=None, things=("glass",), z=WALK):
    """A round table on one leg with a chair on each side, along the wall. 80 triangles and the chairs."""
    lathe(m, "iron", [(.2, 0), (.19, .03), (.03, .07), (.026, .7)], x, y, z, 10, limit=50, tint="black")
    lathe(m, "gloss", [(.04, .7), (r, .7), (r + .005, .715), (r, .73), (0, .731)], x, y, z, 14, limit=50, tint=top)
    for k in range(chairs):
        s = (-1, 1)[k % 2]
        prop(m, chair, x + s * (r + .26), y + m.rnd(-.06, .06), z, s * 90 + 180 * (s < 0) + 180 + m.rnd(-14, 14), tint=tint, light=True)
    for k, kind in enumerate(things):
        a = k * 2.3 + 1
        tankard(m, x + .17 * math.cos(a), y + .13 * math.sin(a), z + .731, kind)


def tankard(m, x, y, z, kind="glass"):
    """A glass, a bottle, or a cup. 30 to 45 triangles."""
    line, stuff, tint = dict(glass=([(.028, 0), (.036, .13), (.03, .125), (.026, .01)], "plastic", "#c98b2e"),
                             bottle=([(.032, 0), (.032, .14), (.012, .19), (.012, .25), (0, .25)], "gloss", "#4a2f18"),
                             cup=([(.03, 0), (.042, .06), (.036, .058), (0, .05)], "gloss", "white"))[kind]
    lathe(m, stuff, line, x, y, z, 7, limit=60, tint=tint)


def freezer(m, x, piece="ice_ad", w=1.25, d=.62, h=.86, tint="white", lid="#9fc4cf", y=-.03, z=WALK):
    """A chest freezer with a sliding lid of glass and a picture on its front. 60 triangles."""
    (u0, v0, u1, v1), wide, tall, _ = place(piece)
    box(m, "steel", (x - w / 2, y - d, z + .06), (x + w / 2, y, z + h), bevel=.03, hide="f", tint=tint)
    box(m, "dark", (x - w / 2 + .05, y - d + .05, z), (x + w / 2 - .05, y, z + .07), bevel=0)
    box(m, "chrome", (x - w / 2 - .01, y - d - .01, z + h - .09), (x + w / 2 + .01, y, z + h - .05), bevel=0, hide="f")
    box(m, "gloss", (x - w / 2 + .06, y - d + .06, z + h), (x + w / 2 - .06, y - .06, z + h + .03), bevel=.008, tint=lid)
    s = min(.5 * w, (h - .22) * wide / tall)
    q = [(x - s / 2, y - d - .004, z + .12), (x + s / 2, y - d - .004, z + .12), (x + s / 2, y - d - .004, z + .12 + s * tall / wide),
         (x - s / 2, y - d - .004, z + .12 + s * tall / wide)]
    m.quads("atlas_signs", [q], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def jukebox(m, x, y=-.004, z=WALK, tint="red", glow="orange", w=.82, h=1.5, d=.5):
    """A jukebox with its bow of light. 250 triangles."""
    shape = np.array([(x - w / 2, z), (x + w / 2, z), *[(x + w / 2 * math.cos(a), z + h - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 11)]])
    plate(m, "gloss", shape, d, y=y - d, back=False, tint=tint)
    for r, stuff, paint in ((.44, "chrome", None), (.37, "neon", glow), (.3, "chrome", None)):
        bow = [(x - r * w, y - d, z + .2), *[(x - r * w * math.cos(a), y - d - .01, z + h - w / 2 + r * w * math.sin(a)) for a in np.linspace(0, math.pi, 9)],
               (x + r * w, y - d, z + .2)]
        tube(m, stuff, bow, .022 if stuff == "chrome" else .03, 5, end="none", tint=paint)
    box(m, "lamp", (x - .2, y - d - .012, z + .72), (x + .2, y - d, z + h - .34), bevel=0, hide="f", tint="#ffd9a0")
    _titles(m, x, y - d - .013, z + .735, .37, h - .34 - .72 - .03)
    box(m, "chrome", (x - .24, y - d - .06, z + .6), (x + .24, y - d, z + .66), bevel=.01, hide="f")
    for k in range(5):
        box(m, "chrome", (x - .2 + .09 * k, y - d - .014, z + .12), (x - .15 + .09 * k, y - d, z + .54), bevel=0, hide="f")


def _titles(m, x, y, z, w, h, n=7):
    """What one can choose: two columns of paper strips, each with a line of typing. 8 triangles a row."""
    step, slips, typed = h / n, [], []
    for k in range(n):
        for s in (-1, 1):
            a, b, c = x + s * w / 4 - w * .22, x + s * w / 4 + w * .22, z + step * k
            slips.append([(a, y, c + .1 * step), (b, y, c + .1 * step), (b, y, c + .9 * step), (a, y, c + .9 * step)])
            typed.append([(a + .012, y - .001, c + .42 * step), (b - m.rnd(.015, .07), y - .001, c + .42 * step)])
            typed[-1] += [(q, y - .001, c + .62 * step) for q, _, _ in typed[-1][::-1]]
    m.quads("smooth", slips, tint="#fbf3dc"), m.quads("gloss", typed, tint="#7c2b25")


def loaves(m, x, y=-.3, z=WALK, n=5, tint="#b9793a"):
    """A tall basket of long loaves. 40 triangles each."""
    lathe(m, "wicker", [(.17, 0), (.22, .4), (.24, .42), (.2, .4), (.15, .06)], x, y, z, 10, limit=60)
    for k in range(n):
        a = math.radians(360 * k / n)
        foot, head = np.array([x + .1 * math.cos(a), y + .1 * math.sin(a), z + .12]), np.array([x + .17 * math.cos(a), y + .14 * math.sin(a), z + m.rnd(.68, .84)])
        rod(m, "foam", foot, head, .045, 7, taper=.7, tint=tint, vary=.12)


def cakes(m, x, y=-.3, z=WALK + .9, w=1.1, d=.4, tints=("#c98a45", "#8a4f2a", "#e7c98c")):
    """A tray on a stand with buns, each row another kind. 200 triangles."""
    box(m, "dark", (x - w / 2, y - d / 2, z - .05), (x + w / 2, y + d / 2, z), bevel=.008)
    for s in (-1, 1):
        beam(m, "dark", (x + s * (w / 2 - .05), y, WALK), (x + s * (w / 2 - .05), y, z - .05), .05, d * .8, up=(0, 1, 0), bevel=0)
    for k, tint in enumerate(tints):
        knobs(m, x - w / 2 + w * (k + .5) / len(tints), y, z + .01, w / len(tints) - .06, d - .06, tint, .11, .03)


# to look at ---------------------------------------------------------------------------------------------------------------------------

def portraits(m, x, z, n=3, rows=2, size=.34, gap=.1, tints=("#e9dcc0", "#cfd8d6", "#e3cdb9"), frame="gold", y=0.):
    """Framed portraits of people nobody knows any more: an oval card, shoulders, a head, and hair or a hat. 50 triangles each."""
    w, h = size, size * 1.3
    for k in range(n * rows):
        cx, cz = x + (k % n - (n - 1) / 2) * (w + gap), z - (k // n - (rows - 1) / 2) * (h + gap)
        box(m, "gloss", (cx - w / 2, y - .03, cz - h / 2), (cx + w / 2, y, cz + h / 2), bevel=.006, hide="f", tint=m.pick((frame, "brown", "black")))
        box(m, "smooth", (cx - w / 2 + .035, y - .033, cz - h / 2 + .035), (cx + w / 2 - .035, y - .028, cz + h / 2 - .035), bevel=0, hide="flrtb", tint=m.pick(tints))
        at = lambda q, a, b, sx=1., sz=1.: np.asarray(q) * (sx * w, sz * w) + (cx + a * w, cz + b * w)
        skin, dress, hair = m.pick(("#b98462", "#8a5a3c", "#d9ab86", "#6b4530")), m.pick(("#3f4a5c", "#7a3a3a", "#40614f", "#8a7a52", "#c7bca0")), m.pick(("#2a211c", "#4a3424",
            "#7d7468"))
        bust = [(.3 * math.cos(a), .34 * math.sin(a) - .45) for a in np.linspace(0, math.pi, 7)]
        layers = [(dress, [[at(bust, 0, 0)]]), (hair, [[at(circle(.16, 9), 0, .08, 1., 1.15)]]), (skin, [[at(circle(.12, 9), m.rnd(-.02, .02), .03, 1., 1.25)]])]
        writing.flat(m, "gloss", layers, y - .036)


def books(m, x0, x1, z, y=-.2, deep=.16, high=.24, tints=("oxblood", "navy", "bottle", "mustard", "cream", "royal", "coral", "black")):
    """A row of books with their backs to you, some fallen over. 10 triangles each."""
    x = x0
    while x < x1 - .05:
        w, h = m.rnd(.025, .06), high * m.rnd(.7, 1.)
        box(m, "gloss", (x, y, z), (min(x + w, x1), y + deep, z + h), bevel=0, hide="fb", tint=m.pick(tints))
        x += w + (.002 if m.chance(.9) else .09)


def bookstall(m, x, w=1.2, y=-.24, z=WALK):
    """Two shelves of books on a trestle, and a pile of them under it. 400 triangles."""
    for s in (-1, 1):
        beam(m, "dark", (x + s * (w / 2 - .03), y, z), (x + s * (w / 2 - .03), y, z + 1.42), .05, .34, up=(0, 1, 0), bevel=0)
    for v in (.58, 1.0):
        box(m, "dark", (x - w / 2, y - .17, z + v - .03), (x + w / 2, y + .17, z + v), bevel=0), books(m, x - w / 2 + .07, x + w / 2 - .07, z + v, y - .08)
    for k in range(4):
        with m.at(x - .1, y, z + .02 + .05 * k, turn=m.rnd(-25, 25)):
            box(m, "gloss", (-.16, -.11, 0), (.16, .11, .045), bevel=0, tint=m.pick(("oxblood", "navy", "bottle", "mustard", "cream")))


def newsrack(m, x, w=1.5, high=1.5, rows=3, y=0., tint="varnish", z=WALK):
    """Papers and magazines on sloping shelves against a wall: blocks of colour with a title. 20 triangles a shelf and 4 a paper."""
    for s in (-1, 1):
        box(m, tint, (x + s * w / 2 - .02, y - .4, z), (x + s * w / 2 + .02, y, z + high), bevel=0, hide="fb")
    for r in range(rows):
        foot, back = z + .25 + (high - .3) * r / rows, y - .34 + .1 * r
        box(m, tint, (x - w / 2, back - .05, foot - .03), (x + w / 2, back + .16, foot), bevel=0)
        box(m, tint, (x - w / 2, back - .05, foot), (x + w / 2, back - .035, foot + .06), bevel=0, hide="b")
        for k in range(n := max(2, round(w / .24))):
            at = x - w / 2 + w * (k + .5) / n
            with m.at(at, back - .03, foot + .004, tip=-18, lean=m.rnd(-2, 2)):
                paint = m.pick(("cream", "white", "red", "royal", "yellow", "aqua", "pink", "cream"))
                m.quads("smooth", [[(-.1, 0, 0), (.1, 0, 0), (.1, 0, .29), (-.1, 0, .29)]], tint=paint)
                m.quads("smooth", [[(-.085, -.003, .2), (.085, -.003, .2), (.085, -.003, .265), (-.085, -.003, .265)],
                                   [(-.085, -.003, .03), (m.rnd(-.02, .085), -.003, .03), (m.rnd(-.02, .085), -.003, .17), (-.085, -.003, .17)]],
                        tint=shade(m.pick(("black", "navy", "oxblood", "bottle")), 1.))


def washer(m, x, y=-.02, z=WALK, w=.62, h=.88, d=.58, tint="white", door="chrome", drum="#2f3f4a", suds=True):
    """A washing machine with a round door. 110 triangles."""
    box(m, "gloss", (x - w / 2, y - d, z), (x + w / 2, y, z + h), bevel=.02, hide="fb", tint=tint)
    box(m, "gloss", (x - w / 2 + .03, y - d - .004, z + h - .16), (x + w / 2 - .03, y - d, z + h - .04), bevel=0, hide="f", tint="teal")
    with m.at(x, y - d, z + h * .44, tip=90):
        lathe(m, door, [(.21, 0), (.215, .03), (.17, .045), (.155, .02)], seg=14, limit=50)
        lathe(m, "gloss", [(.16, .02), (.1, .045), (0, .05)], seg=14, limit=60, tint=m.pick(("#c9dbe2", "#d98f8a", "#8fb0cf")) if suds else drum)
    for k in range(2):
        with m.at(x + .1 + .1 * k, y - d - .004, z + h - .1, tip=90):
            lathe(m, door, [(.025, 0), (.02, .02), (0, .022)], seg=6, limit=60)


def folding(m, x, y=-1.35, z=0., w=1.25, d=.62, linen=("#f3efe4", "#8fb6c4", "#e6b9a6", "#d8cfa0", "#c9d6d8")):
    """A table to fold on, what somebody has folded, and the basket he has gone to fetch more with. 330 triangles."""
    box(m, "gloss", (x - w / 2, y - d / 2, z + .82), (x + w / 2, y + d / 2, z + .86), bevel=.006, tint="white")
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        beam(m, "steel", (x + a * (w / 2 - .06), y + b * (d / 2 - .06), z), (x + a * (w / 2 - .06), y + b * (d / 2 - .06), z + .82), .035, .035, bevel=0, tint="#9aa3a6")
    for k in range(3):
        at, high = x - w * .32 + k * w * .32, z + .86
        for _ in range(m.pick((2, 3, 4))):
            thick, slip = m.rnd(.03, .055), m.rnd(-.012, .012)
            box(m, "canvas", (at - .15 + slip, y - .2 + slip, high), (at + .15 + slip, y + .16 + slip, high + thick - .003), bevel=.01, hide="b", tint=m.pick(linen))
            high += thick
    basket(m, x - w * .2, y - .05, z, .26, .34, m.pick(linen))


LAST = np.array([(0, .09, .3), (.05, .135, .42), (.2, .14, .43), (.4, .13, .37), (.56, .16, .27), (.78, .18, .21), (.93, .14, .18), (1.01, .07, .13)])


def shoe(m, x, y, z, long=.27, tint="brown", turn=90., heel=.0, sole="black"):
    """A shoe with its toe to +x: a skin over a last (how far from the heel, half the width, the height, in lengths of the shoe), a hole for the foot, a sole.
    110 triangles."""
    a = np.radians([-12, 25, 58, 90, 122, 155, 192])
    up = lambda t, h: .02 + heel * .5 * (1 - t) + h * long          # cut off flat on top, where the foot goes in
    row = lambda t, w, h: [((t - .5) * long, w * long * np.sign(c) * abs(c) ** .7, up(t, h * min(max(0., v), .86))) for c, v in zip(np.cos(a), np.sin(a))]
    with m.at(x, y, z, turn=turn):
        net = np.array([row(*p) for p in LAST])
        m.grid("gloss", net, None, None, tint=tint)
        for end, way in ((net[0], -1), (net[-1], 1)):          # heel and toe are closed by a flat piece
            m.quads("gloss", [[end[k], end[k + 1], end[5 - k], end[6 - k]][::way] for k in (0, 1)] + [[end[2], end[3], end[3], end[4]][::way]], tint=tint)
        b = np.linspace(0, 2 * math.pi, 8, endpoint=False)
        hole = [(.2 + .145 * math.cos(v), .07 * math.sin(v)) for v in b]
        plate_ = [((t - .5) * long, w * long, up(t, .86 * np.interp(t, LAST[:, 0], LAST[:, 2])) + .003) for t, w in hole]
        m.quads("dark", [[plate_[0], plate_[1], plate_[2], plate_[3]], [plate_[0], plate_[3], plate_[4], plate_[7]], [plate_[4], plate_[5], plate_[6], plate_[7]]])
        box(m, "rubber", (-long * .5, -long * .15, 0), (-long * .2, long * .15, .02 + heel * .5), bevel=0, hide="t", tint=sole)
        box(m, "rubber", (-long * .22, -long * .17, heel * .25), (long * .5, long * .17, heel * .25 + .02), bevel=0, tint=sole)


def frames(m, x, z=WALK, n=4, tints=("gold", "brown", "white", "black"), y=-.08):
    """Empty picture frames leaning against a wall, one before the other. 50 triangles each."""
    for k in range(n):
        w, h, t = m.rnd(.45, .75), m.rnd(.55, 1.), .07
        with m.at(x + m.rnd(-.1, .1), y - .06 * k, z, tip=-8 - k):
            for a, b, c, d in ((-w / 2, w / 2, 0, t), (-w / 2, w / 2, h - t, h), (-w / 2, t - w / 2, t, h - t), (w / 2 - t, w / 2, t, h - t)):
                box(m, "gloss", (a, -.02, c), (b, .02, d), bevel=.008, tint=tints[k % len(tints)])


def drum(m, x, y=-.36, z=WALK, r=.28, h=.3, tint="red", hoop="gold"):
    """A drum on its side is a table, this one stands. 90 triangles."""
    lathe(m, "gloss", [(r, 0), (r, h)], x, y, z, 14, tint=tint)
    lathe(m, "brass", [(r + .015, 0), (r + .02, .03), (r, .045)], x, y, z, 14, tint=hoop)
    lathe(m, "brass", [(r, h - .045), (r + .02, h - .03), (r + .015, h)], x, y, z, 14, tint=hoop)
    lathe(m, "smooth", [(r + .01, h), (0, h + .004)], x, y, z, 14, tint="cream")


def debris(m, x, y=-.4, w=1.6, d=.7, h=.45, z=WALK, kind="brick"):
    """A heap of what has fallen down, with charred timbers in it. 200 triangles."""
    n, k = 9, 5
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, k))
    top = h * np.clip(1 - u ** 2, 0, 1) ** .7 * np.clip(1 - v ** 2, 0, 1) ** .6 * m.dice.uniform(.65, 1.1, u.shape)
    p = np.stack([x + u * w / 2, y + v * d / 2, z + top], -1)
    m.grid("gravel", p, None, p[..., :2], tint="#8d7566", vary=.1)
    for _ in range(8):
        a, b = m.rnd(-.7, .7), m.rnd(-.6, .6)
        with m.at(x + a * w / 2, y + b * d / 2, z + h * (1 - a * a) * .75, turn=m.rnd(0, 180), tip=m.rnd(-30, 30), lean=m.rnd(-30, 30)):
            box(m, kind, (-.11, -.05, -.03), (.11, .05, .04), bevel=.006)
    for _ in range(3):
        a = m.rnd(-.5, .5) * w
        beam(m, "dark", (x + a, y, z + h * .4), (x + a + m.rnd(-.7, .7), y - .1, z + h + m.rnd(.1, .5)), .08, .1, bevel=.01)


def board(m, x, z, w, h, text, second=None, ink="white", tint="red", trim="white", font="heavy", y=-.02, nails=True, lean=0.):
    """A plain sheet with two lines on it, as an agent, a bank or a lottery nails up. 30 triangles and 15 a letter."""
    with m.at(x, y, z, lean=lean):
        box(m, "gloss", (-w / 2, -.012, -h / 2), (w / 2, .012, h / 2), bevel=0, hide="f", tint=tint)
        rows = [(ink, fitted(text, font, w * .88, h * (.42 if second else .6), 0, h * .16 if second else 0, .035))] + ([(trim,
            fitted(second, "block", w * .8, h * .2, 0, -h * .27, .04))] if second else [])
        writing.flat(m, "gloss", rows, -.016)
        for sx in (-1, 1) if nails else ():
            stain(m, "rustrun", sx * (w / 2 - .06), h / 2 - .05, .08, h * .7, .6, -.0125)


def crates(m, x, names=("#b06a3a", None, "#5f7f54"), y=-.34, w=.52):
    """Crates in a pile, each a little askew."""
    for k, tint in enumerate(names):
        crate(m, x + m.rnd(-.04, .04), y, WALK + .27 * k, w=w, turn=m.rnd(-8, 8), tint=tint)


def slate(m, x, lines, y=-.42, w=.62, h=1.02, turn=0., font="hand", tint="varnish"):
    """A board on the pavement that the shopkeeper chalks himself. lines: (paint, words) from the top down, each line as large as its share of the board
    allows. 70 triangles and 20 a letter; its back is bare."""
    deep = (h * .93 - .1) / len(lines)
    with m.at(x, y, WALK + h * .97, turn=turn):
        for side in (0, 180):
            with m.at(turn=side), m.at(0, -.012, 0, tip=-12):
                box(m, tint, (-w / 2, -.012, -h), (w / 2, .012, 0), bevel=0)
                m.quads("paint", [[(-w / 2 + .04, -.016, -h * .93), (w / 2 - .04, -.016, -h * .93), (w / 2 - .04, -.016, -.04), (-w / 2 + .04, -.016, -.04)]], tint="#25302b")
                if side == 0:
                    writing.flat(m, "paint", [(ink, fitted(words, font, w * .8, deep * .62, 0, -.07 - deep * (k + .5), .06)) for k, (ink, words) in enumerate(lines)], -.02)

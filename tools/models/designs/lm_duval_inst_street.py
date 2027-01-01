"""What the Instituto puts on its walls and out on the pavement: the reader in tiles, a flag from the balcony, tonight's board, a cart with shaved ice, paper
boxes, the firemen's pipes. reader() is drawn in the frame of a wall, the rest in the frame of the front.
"""
import numpy as np

from parts.fittings import loop
from shop import letters as writing
from shop.letters import lay, moved, shapes
from shop.solids import beam, box, lathe, rod, tube

from .lm_duval_bits import newsbox
from .lm_duval_inst import FLOOR, PAVE

BLUE, DEEPBLUE, GLAZE = "#3f6fa8", "#1f3f6e", "#eef0ea"


def reader(m, x, z, w=2.64, h=1.98, size=.22):
    """Cigar makers at their benches, and over them on his platform a man with a newspaper: blue on white, in tiles, with a yellow border. 900 triangles."""
    orders = (f"{GLAZE}/! 0 0 100 0 100 100 0 100; #b3cbdf/! 0 34 100 34 100 100 0 100; #9db9d2/! 0 92 100 92 100 100 0 100; #7fa3c6/! 0 0 100 0 100 20 0 20; #b9cfe0/! 0 20 100 20 100 34 0 34; "
              f"{GLAZE}/! 7 50 29 50 29 90 7 90; #f0b93a/* 18 78 9 7 4.5 0; #6fae57/! 9 50 27 50 27 58 20 62 14 56 9 60; {BLUE}/! 17 50 19 50 19 90 17 90; {BLUE}/! 7 69 29 69 29 71 7 71; "
              f"{BLUE}/! 56 20 92 20 92 40 56 40; {DEEPBLUE}/! 54 40 94 40 94 43 54 43; {DEEPBLUE}/! 60 43 62 43 62 58 60 58; {DEEPBLUE}/! 88 43 90 43 90 58 88 58; {DEEPBLUE}/! 58 57 92 57 92 59 58 59")
    people = [(8 + 15 * k, 12, .9, m.pick((BLUE, DEEPBLUE, "#8a4a26", "#c98f3a"))) for k in range(6)]
    for u, v, s, coat in people:
        orders += (f"; {coat}/ {u - 5} {v} {u - 5} {v + 13} {u} {v + 17} {u + 5} {v + 13} {u + 5} {v}; #c99b76/o {u} {v + 21} 3.1 9; {DEEPBLUE}/! {u - 3.4} {v + 23} {u + 3.4} {v + 23} {u + 2.4} {v + 26.5} {u - 2.4} {v + 26.5}")
    orders += "; #7d4a1e/! 0 7 100 7 100 14 0 14; #5d3616/! 0 5.5 100 5.5 100 7 0 7" + "".join(f"; #c98f3a/! {5 + 9.3 * k} 14 {11 + 9.3 * k} 14 {11 + 9.3 * k} 15.8 {5 + 9.3 * k} 15.8" for k in range(10))
    orders += (f"; {DEEPBLUE}/ 69 43 68 60 71 69 76 72 81 69 84 60 83 43; #c99b76/o 76 78 4 10; #f0e4c2/! 71.5 81 80.5 81 79.3 86.5 72.7 86.5; {DEEPBLUE}/! 71.5 81 80.5 81 80.2 83 71.8 83; #f0e4c2/! 67.5 79.6 84.5 79.6 84.5 81.2 67.5 81.2; {GLAZE}/! 62 58 75 61 75 75 62 72; {GLAZE}/! 75 61 88 58 88 72 75 75; "
               f"{BLUE}/! 64 69 73 71 73 72 64 70; {BLUE}/! 64 66 73 68 73 68.8 64 66.8; {BLUE}/! 64 63 73 65 73 65.8 64 63.8; {BLUE}/! 77 71 86 69 86 70 77 72; {BLUE}/! 77 68 86 66 86 66.8 77 68.8; {BLUE}/! 77 65 86 63 86 63.8 77 65.8")
    nets = [[(x + (k / 12 - .5) * w, z - 2), (x + (k / 12 - .5) * w, z + 2)] for k in range(3, 12, 3)]
    writing.flat(m, "gloss", [(paint, [[q * (w, h) + (x - w / 2, z - h / 2) for q in letter] for letter in some]) for paint, some in _standing(shapes(orders))], -.022, nets)
    box(m, "cement", (x - w / 2, -.02, z - h / 2), (x + w / 2, 0, z + h / 2), bevel=0, hide="kf", tint="#b9b5a8")
    joints(m, x, z, w, h, size, -.0235)
    for a, b, c, d in ((-w / 2 - .12, w / 2 + .12, -h / 2 - .12, -h / 2), (-w / 2 - .12, w / 2 + .12, h / 2, h / 2 + .12), (-w / 2 - .12, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + .12, -h / 2, h / 2)):
        box(m, "gloss", (x + a, -.035, z + c), (x + b, 0, z + d), bevel=.006, hide="f", tint="#d9a23c")
    writing.flat(m, "gloss", [(DEEPBLUE, moved(lay("el lector lee, la casa oye", "script", fit=(1.9, .17), fine=.05), x, z - h / 2 - .29))], -.003)


def _standing(layers):
    """shapes() draws in a box that stands on 0 with its middle at 0; this moves it to one whose left foot is at 0, 0."""
    return [(paint, [[np.asarray(q) + (.5, 0) for q in letter] for letter in some]) for paint, some in layers]


def joints(m, x, z, w, h, size, y, tint="#a9a79c", half=.0018):
    """The grey lines between tiles."""
    across = [x - w / 2 + size * k for k in range(1, round(w / size))]
    up = [z - h / 2 + size * k for k in range(1, round(h / size))]
    m.quads("cement", [[(u - half, y, z - h / 2), (u + half, y, z - h / 2), (u + half, y, z + h / 2), (u - half, y, z + h / 2)] for u in across] + [[(x - w / 2, y, v - half), (x + w / 2, y, v - half), (x + w / 2, y, v + half), (x - w / 2, y, v + half)] for v in up], tint=tint)


# on the pavement, and over it --------------------------------------------------------------------------------------------------

def street(m):
    """In the frame of the front: what is carried out in the morning and taken in at night, and what nobody takes in."""
    flag(m, -1.55, 1.5, 5.74, 2.95)
    newsbox(m, -8.38, -.8, PAVE, 176, "#2d6f6a", "EL MANGLAR"), newsbox(m, -7.74, -.86, PAVE, 183, "#d9a23c", "GACETA", "#3a2c20", free=True)
    tonight(m, 1.3, -.72)
    firemen(m)
    ices(m, 5.75, 1.1)


def _cloth(x, z, w, h):
    """Where a point of the flag hangs, u and v from the middle of its top edge, and which way it looks there."""
    def spot(q):
        u, v = q[:, 0], q[:, 1]
        fall = np.clip(-v / h, 0, 1)
        lift = lambda u, v: -1.41 - .075 * (.35 + .65 * np.clip(-v / h, 0, 1)) * (1 + np.sin(u * 8.5 + .9 * np.sin(v * 1.3))) - .12 * np.clip(-v / h, 0, 1) ** 2
        e = .01
        n = np.stack([(lift(u + e, v) - lift(u - e, v)) / (2 * e), -np.ones(len(u)), (lift(u, v + e) - lift(u, v - e)) / (2 * e)], -1)
        return np.stack([x + u * (1 - .07 * fall) + .05 * fall ** 2, lift(u, v), z + v], -1), n / np.linalg.norm(n, axis=1)[:, None]
    return spot


def flag(m, x, w, z, h):
    """The school's own flag, hung over the balcony's edge: stripes of sea green and cream, a half sun rising the wrong way up because that is how it was sewn."""
    a = np.linspace(np.pi, 2 * np.pi, 17)
    half = lambda r: [np.stack([np.cos(a) * r, np.sin(a) * r], -1)]
    t = np.linspace(np.pi, 2 * np.pi, 19)
    rays = [np.stack([np.cos(t) * np.where(np.arange(19) % 2, .33, .5), np.sin(t) * np.where(np.arange(19) % 2, .33, .5)], -1)]
    stripe = lambda k: [np.array([((k / 7 - .5) * w, -h), (((k + 1) / 7 - .5) * w, -h), (((k + 1) / 7 - .5) * w, 0), ((k / 7 - .5) * w, 0)])]
    layers = [("#eee6cf", [stripe(k) for k in (1, 3, 5)]), ("#2f7d78", [stripe(k) for k in (0, 2, 4, 6)]), ("#8f2f2c", [half(.7)]), ("#e7b93f", [rays]), ("#8f2f2c", [half(.27)]), ("#e7b93f", [half(.22)])]
    place = _cloth(x, z, w, h)
    for side, across, down in ((1, 11, 8), (-1, 7, 6)):
        nets = [[((k / across - .5) * w, -h - 1), ((k / across - .5) * w, 1)] for k in range(1, across)] + [[(-w, -k * h / down), (w, -k * h / down)] for k in range(1, down)]
        over = place if side > 0 else lambda q: (place(q * (-1, 1))[0] + (0, .006, 0), -place(q * (-1, 1))[1])
        writing.flat(m, "canvas", layers, 0., nets, over=over, vary=.02)
    turn = np.linspace(0, 2 * np.pi, 11)                               # one cord goes round the big column, the other to an eye in the wall
    tube(m, "rope", np.stack([.297 * np.cos(turn) - 2.56, .297 * np.sin(turn) - .3, 1.62 + .012 * np.sin(turn * 2)], -1), .009, 4, end="none")
    rod(m, "iron", (-1.72, 0, 1.7), (-1.72, -.05, 1.7), .009, 5, tint="#1b1c1e")
    for s, foot in ((-1, (-2.48, -.594, 1.62)), (1, (-1.72, -.045, 1.7))):
        top, low = place(np.array([(s * w * .48, -.02)]))[0][0], place(np.array([(s * w * .48, -h + .02)]))[0][0]
        tube(m, "rope", [top, (top[0], -1.2, 5.9)], .006, 4, end="none"), tube(m, "rope", [low, (low + foot) / 2 - (0, 0, .05), foot], .005, 4, end="none")


def tonight(m, x, y):
    """A folding board with what is on tonight, written by somebody who ran out of room. 560 triangles."""
    with m.at(x, y, PAVE, turn=-14):
        for s in (1, -1):
            with m.at(0, -.02 * s, 1.08, turn=0 if s > 0 else 180, tip=-13):
                box(m, "varnish", (-.36, -.02, -1.1), (.36, .01, 0), bevel=.006, tint="#6b4128"), box(m, "smooth", (-.31, -.026, -.95), (.31, -.018, -.05), bevel=0, hide="f", tint="#22302c")
                if s > 0:
                    say = [("#efe8d4", "ESTA NOCHE", "slab", .52, .12, -.15), ("#e7b93f", "DANZÓN", "lobster", .54, .2, -.35), ("#efe8d4", "con la orquesta", "script", .46, .09, -.5), ("#efe8d4", "de siempre", "script", .36, .09, -.6), ("#e08a5a", "8 PM", "block", .3, .13, -.76)]
                    writing.flat(m, "smooth", [(ink, moved(lay(text, font, fit=(wide, high), fine=.06), 0, v)) for ink, text, font, wide, high, v in say], -.0277)
        beam(m, "zinc", (-.3, .2, .42), (-.3, -.2, .42), .01, .01, bevel=0, tint="silver"), beam(m, "zinc", (.3, .2, .42), (.3, -.2, .42), .01, .01, bevel=0, tint="silver")


def firemen(m):
    """Two red pipes for the fire engine at the corner, painted every year whether they need it or not, and the plate that goes with them."""
    for x, y, high in ((6.55, -.72, .82), (7.95, -.62, .95)):
        lathe(m, "iron", [(.1, 0), (.1, .03), (.06, .05), (.055, high - .2), (.085, high - .18), (.085, high - .02), (.06, high + .03), (.03, high + .05), (.03, high + .09), (0, high + .1)], x, y, PAVE, 9, tint="#a3211f")
        for turn in (-35, 35):
            with m.at(x, y, PAVE + high - .1, turn=turn):
                rod(m, "iron", (0, -.06, 0), (0, -.15, 0), .05, 8, tint="#a3211f"), rod(m, "chrome", (0, -.15, 0), (0, -.19, 0), .056, 8, tint="silver")
    box(m, "gloss", (6.5, -.012, 1.72), (6.94, 0, 1.98), bevel=0, hide="f", tint="#9c2320")
    writing.flat(m, "gloss", [("#f3ead6", moved(lay("FDC", "block", fit=(.33, .15), space=.1, fine=.1), 6.72, 1.85))], -.0135)
    box(m, "iron", (3.0, -1.02, PAVE), (3.9, -.72, PAVE + .006), bevel=0, hide="b", tint="#4a4742")


def ices(m, x, y):
    """A cart for shaved ice, parked in the shade: five bottles of syrup in colours no fruit has, a block of ice under a cloth. 800 triangles."""
    with m.at(x, y, FLOOR, turn=-16):
        box(m, "gloss", (-.5, -.28, .38), (.5, .28, .86), bevel=.012, tint="#2f7d78"), box(m, "gloss", (-.46, -.288, .43), (.46, -.27, .8), bevel=0, hide="f", tint="#efe6cb"), box(m, "zinc", (-.54, -.32, .86), (.54, .32, .9), bevel=.006, tint="silver")
        writing.flat(m, "gloss", [("#a3322c", moved(lay("GRANIZADO", "western", fit=(.84, .15), space=.06, fine=.05), 0, .68)), ("#2c5b94", moved(lay("coco · mango · anís", "script", fit=(.7, .09), fine=.09), 0, .52))], -.2895)
        for s in (-1, 1):
            a = np.linspace(0, 2 * np.pi, 15)
            ring_ = np.stack([.18 + .3 * np.cos(a), 0 * a + s * .33, .31 + .3 * np.sin(a)], -1)
            loop(m, "rubber", ring_, .022, 5, tint="#3a3833")
            for k in range(4):
                d = np.array([np.cos(k * np.pi / 4), 0, np.sin(k * np.pi / 4)]) * .29
                rod(m, "gloss", np.array([.18, s * .33, .31]) - d, np.array([.18, s * .33, .31]) + d, .008, 3, end="none", tint="#d9a23c")
        rod(m, "zinc", (.18, -.34, .31), (.18, .34, .31), .02, 6, tint="silver"), box(m, "varnish", (-.45, -.03, 0), (-.39, .03, .4), bevel=0, tint="#6b4128")
        tube(m, "chrome", [(-.5, -.22, .8), (-.78, -.22, .9), (-.78, .22, .9), (-.5, .22, .8)], .014, 5, tint="silver")
        for k, tint in enumerate(("#c9302c", "#e7a13a", "#3f9a4e", "#2f6fb0", "#c94f8a")):
            lathe(m, "gloss", [(.036, 0), (.04, .02), (.04, .16), (.014, .21), (.013, .26), (0, .265)], -.4 + k * .1, .18, .9, 7, tint=tint)
        box(m, "gloss", (.16, -.14, .9), (.42, .12, 1.08), bevel=.02, tint="#dfeef0"), box(m, "canvas", (.13, -.17, 1.06), (.4, .14, 1.1), bevel=.015, tint="#e6dcc0")
        lathe(m, "zinc", [(.05, 0), (.07, .12), (.065, .12), (.045, .01), (0, .01)], -.08, -.12, .9, 8, tint="silver")

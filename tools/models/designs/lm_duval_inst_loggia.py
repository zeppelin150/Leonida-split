"""The open hall behind the arches of the Instituto: a marble floor with a star in it, a ceiling on two beams, the glass doors to the stair, a tall iron gate either
side, bronze and marble on the walls with names nobody reads any more, and the corner where the old men play dominoes until somebody locks up.

In the frame of the front: u to the right, the street at -y.
"""
import numpy as np

from parts import fittings, gardens, mouldings, rooms, signs_more
from parts.walls import slab
from parts.wear import band, patches, stain
from shop import letters as writing
from shop.letters import lay, moved
from shop.solids import beam, box, floor, panel, plate, rod, tube

from .lm_duval_bits import OUT, follow, photograph, showcase, slices
from .lm_duval_inst import BAY, CHALK, COLUMN, CREAM, DEEP, FLOOR, HALF, KERB, OCHRE, PAVE, RED, SPRING, THICK, face
from .lm_duval_iron import INK, lace, lantern, line
from .lm_duval_strand import Ring
from .lm_duval_strand_door import level

CEIL, INSIDE = 4.93, HALF - THICK                                   # the ceiling, the inner faces of the side walls
DOOR = Ring(1.24, 2.72, FLOOR, 0., 16)
GATE = .76, 3.3                                                     # half a gate's opening, and its head
WOOD, BRONZE, SHADE = "#5a3520", "#4a3b28", "#fbdcb4"


def loggia(m):
    """Everything between the front wall and the back wall."""
    ground(m)
    shell(m)
    door(m)
    for s in (-1, 1):
        with m.at(s * BAY, DEEP, 0):
            gate(m, s > 0)
    for x in (-BAY, 0., BAY):
        lantern(m, x, 1.95, CEIL, 3.45 if x else 3.6, 4, .25)
    walls_(m)
    dominoes(m, -5.35, 2.0)
    corner(m)


def ground(m):
    """Cream and sea-green marble in squares set cornerwise, a dark border, a star with the year before the door, and the pavement with its yellow kerb."""
    w, near, far = HALF - .02, -.05, DEEP
    block = lambda by: np.array([(by - w, near + by), (w - by, near + by), (w - by, far - by), (by - w, far - by)])
    small = lambda x, y, r: [np.array([(x, y - r), (x + r, y), (x, y + r), (x - r, y)])]
    spots = [(x, y) for x in np.arange(-7, 7.1, .7) for y in np.arange(.8, 3.2, .7) if abs(x) > 1.5]
    a = np.linspace(0, 2 * np.pi, 33)[:-1] + np.pi / 2
    star = lambda r, inner: [np.stack([np.cos(a[::2]) * np.where(np.arange(16) % 2, inner, 1) * r, 1.95 + np.sin(a[::2]) * np.where(np.arange(16) % 2, inner, 1) * r], -1)]
    disc = lambda r: [np.stack([np.cos(a) * r, 1.95 + np.sin(a) * r], -1)]
    nets = [[(x, -1), (x, 5)] for x in np.arange(-7, 7.5, 1.)] + [[(-9, y), (9, y)] for y in (.9, 1.9, 2.9)]
    writing.flat(m, "marble", [("#e5dcc6", [[block(0.)]]), ("#5b6a60", [[block(.3)]]), ("#e5dcc6", [[block(.38)]]), (RED, [[block(.46)]]), ("#e5dcc6", [[block(.5)]]),
                               ("#7d9488", [small(x, y, .16) for x, y in spots]), ("#5b6a60", [disc(1.16)]), ("#e5dcc6", [disc(1.08)]), ("#b3603f", [star(1.04, .36)]), ("#33473f", [star(.72, .4)]), ("#d9b25e", [disc(.2)])], over=level(FLOOR), cuts=nets)
    box(m, "marble", (-w, near - .02, -.3), (w, near + .02, FLOOR - .003), bevel=.008, cut=1.2, hide="bflr", tint="#d8cdb4")
    floor(m, "paving", [(-9., KERB + .2), (9., KERB + .2), (9., near + .03), (-9., near + .03)], PAVE, cut=.8, tint="#c3bbab")
    box(m, "concrete", (-9.004, KERB, -.6), (9.004, KERB + .22, PAVE + .004), bevel=.015, cut=1.2, hide="bf", tint="#d59a35")
    patches(m, "chips", -9., 9., -.2, PAVE, .35, y=KERB - .002, tint="#a9a498", cut=.4)
    trodden(m, w, near, far)


def trodden(m, w, near, far):
    """What a hundred years of ices and wet shoes have left on the marble and on the pavement before it."""
    for _ in range(26):
        x, y = m.rnd(-8.6, 8.6), m.rnd(KERB + .2, 3.2)
        kind, wide, deep = m.pick(("blot", "mud", "blot", "oil")), m.rnd(.3, 1.2), m.rnd(.2, .7)
        out = y < near                                                  # on the pavement, or on the marble, but never over the edge between them
        x, y = np.clip(x, wide / 2 - w, w - wide / 2), np.clip(y, *((KERB + .25 + deep / 2, near - .03 - deep / 2) if out else (near + .03 + deep / 2, far - deep / 2)))
        stain(m, kind, x, y, wide, deep, m.rnd(.2, .55), (PAVE if out else FLOOR) + .005, flat=True)


def shell(m):
    """The back wall, the ceiling and two beams from the big columns to the flat ones behind them."""
    gates = [slab(2 * GATE[0], GATE[1] - FLOOR + .1, FLOOR - .1) + (s * BAY - GATE[0], 0) for s in (-1, 1)]
    low = FLOOR - .06
    shape = np.concatenate([[(-INSIDE, low), (-DOOR.r, low)], DOOR.line(0.)[::-1], [(DOOR.r, low), (INSIDE, low), (INSIDE, CEIL + .02), (-INSIDE, CEIL + .02)]])
    face(m, shape, DEEP, [np.array(g) for g in gates], SHADE)
    floor(m, "smooth", [(-INSIDE, THICK - .02), (INSIDE, THICK - .02), (INSIDE, DEEP), (-INSIDE, DEEP)], CEIL, cut=1.1, flip=True, tint="#f0e9d4")
    for x in (-COLUMN, COLUMN):
        box(m, "smooth", (x - .2, THICK - .02, CEIL - .24), (x + .2, DEEP, CEIL), bevel=.015, cut=1., hide="tkf", tint="#efe6cc")
    for x in (-INSIDE + .2, -COLUMN, COLUMN, INSIDE - .2):
        flat_pier(m, x, .2 if abs(x) > 5 else .3)
    holes = slices(DOOR) + [(s * BAY - GATE[0], 0, s * BAY + GATE[0], GATE[1]) for s in (-1, 1)]
    band(m, "streaks", -INSIDE, INSIDE, CEIL, 1.3, .35, y=DEEP, holes=holes), band(m, "splash", -INSIDE, INSIDE, FLOOR, .5, .5, y=DEEP, holes=holes)
    with m.at(0, DEEP, 0):
        mouldings.moulding(m, [(-INSIDE, 0), (INSIDE, 0)], "shelf", z=CEIL - .16, h=.16, out=.12, stuff="smooth", tint=CHALK, joint=0)


def flat_pier(m, x, half):
    """A flat column on the back wall, its foot and its head like those outside."""
    with m.at(x, DEEP, 0):
        box(m, "stucco", (-half, -.14, FLOOR), (half, 0, CEIL - .24), bevel=.02, hide="tbf", tint=CREAM, cut=.9)
        path = [(-half, 0), (-half, -.14), (half, -.14), (half, 0)]
        mouldings.moulding(m, path, "foot", z=FLOOR - .02, h=.7, out=.06, stuff="stucco", tint=OCHRE, joint=0)
        mouldings.moulding(m, path, "cap", z=SPRING + .55, h=.18, out=.09, stuff="smooth", tint=OCHRE, joint=0)
        mouldings.moulding(m, path, "string", z=SPRING + .42, h=.05, out=.03, stuff="smooth", tint=OCHRE, joint=0)


# doors ------------------------------------------------------------------------------------------------------------------------------

def door(m):
    """The way in: an arch of varnished wood and glass, one leaf of it folded back, a fan of iron over both."""
    follow(m, DOOR.line, "stucco", [(0., DEEP + .26), (0., DEEP)], SHADE)
    follow(m, DOOR.line, "smooth", [(0., DEEP), (0., DEEP - .05), (.05, DEEP - .07), (.15, DEEP - .07), (.18, DEEP - .03), (.18, DEEP)], CHALK)
    y, head, half = DEEP + .2, 2.56, DOOR.r
    look = dict(up=OUT, bevel=.006, tint=WOOD)
    for x in (-half + .05, half - .05):
        beam(m, "varnish", (x, y, FLOOR), (x, y, DOOR.spring), .1, .12, **look)
    beam(m, "varnish", (-half, y - .01, head + .07), (half, y - .01, head + .07), .14, .14, **look)
    hood = np.concatenate([DOOR.line(0., jambs=False), DOOR.line(-.1, jambs=False)[::-1]])
    plate(m, "varnish", hood, .1, y=y - .05, tint=WOOD)
    fan(m, head + .14, y)
    for s, turn in ((-1, 0), (1, 82)):
        with m.at(s * (half - .1), y + .02 * (turn > 0), FLOOR + .02, turn=s * turn, mirror=s > 0):
            leaf(m, half - .105, head - FLOOR - .03)
    signs_more.notice(m, "open", -.62, 1.72, .3, hold="stuck", lean=0., y=y - .012), signs_more.notice(m, "poster_music", -.62, 1.2, .36, hold="stuck", lean=0., y=y - .012)
    for z, w, h in ((1.72, .3, .15), (1.2, .36, .54)):
        x0, x1, back = -.62 - w / 2, -.62 + w / 2, y - .0162
        m.quads("smooth", [[(x1, back, z - h / 2), (x0, back, z - h / 2), (x0, back, z + h / 2), (x1, back, z + h / 2)]], tint="#e6dfcc")


def fan(m, z0, y):
    """Dark glass over the doors, seven wooden rays and a hoop."""
    bow = DOOR.line(-.09, jambs=False)
    shape = np.concatenate([[(-DOOR.r + .09, z0 - .02), (DOOR.r - .09, z0 - .02)], bow[bow[:, 1] > z0]])
    writing.flat(m, "glass", [((.05, .06, .06), [[shape]])], y + .01, fade=.55)
    high = DOOR.spring - z0
    for a in np.radians(np.linspace(16, 164, 7)):
        c, s, r = np.cos(a), np.sin(a), DOOR.r - .08
        far = -s * -high * 0 + (high * s + np.sqrt((high * s) ** 2 + r * r - high * high)) if r > high else r
        beam(m, "varnish", (c * .16, y, z0 + s * .16), (c * far, y, z0 + s * far), .03, .03, up=OUT, bevel=0, tint=WOOD)
    for r in (.17, .62):
        t = np.radians(np.linspace(0, 180, 11))
        tube(m, "varnish", np.stack([np.cos(t) * r, 0 * t + y - .01, z0 + np.sin(t) * r], -1), .014, 4, end="none", tint=WOOD)


def leaf(m, w, h):
    """A leaf of the glass doors, hinged at 0: a panel below, three lights above, a long brass handle."""
    look = dict(bevel=.006, tint=WOOD)
    for lo, hi, hide in (((0, -.025, 0), (.11, .025, h), "b"), ((w - .11, -.025, 0), (w, .025, h), "b"), ((.11, -.022, 0), (w - .11, .022, .18), "lrb"), ((.11, -.022, .62), (w - .11, .022, .74), "lr"),
                         ((.11, -.022, h - .12), (w - .11, .022, h), "lr"), ((.11, -.012, .18), (w - .11, .012, .62), "lrtb"), ((w / 2 - .018, -.016, .74), (w / 2 + .018, .016, h - .12), "tb"), ((.11, -.016, 1.5), (w - .11, .016, 1.535), "lr")):
        box(m, "varnish", lo, hi, hide=hide, **look)
    m.quads("glass", [[(.11, 0, .74), (w - .11, 0, .74), (w - .11, 0, h - .12), (.11, 0, h - .12)]], tint=(.5, .6, .58), fade=.16)
    tube(m, "brass", [(w - .055, -.022, .9), (w - .055, -.08, .94), (w - .055, -.08, 1.3), (w - .055, -.022, 1.34)], .012, 6, tint="gold")
    box(m, "brass", (.02, -.03, .02), (w - .02, -.022, .17), bevel=.002, hide="f", tint="gold")


def gate(m, right):
    """A tall iron gate in a border of scrolls, and the doors behind it: white panels on one side, on the other the glass of the library."""
    half, head, y = GATE[0], GATE[1], .04
    for x0, x1, flip in ((-half, -half, 1), (half, half, 0)):
        m.quads("stucco", [[(x0, 0, FLOOR), (x0, .3, FLOOR), (x0, .3, head), (x0, 0, head)] if flip else [(x0, .3, FLOOR), (x0, 0, FLOOR), (x0, 0, head), (x0, .3, head)]], tint=SHADE)
    m.quads("stucco", [[(-half, 0, head), (-half, .3, head), (half, .3, head), (half, 0, head)]], tint=SHADE)
    for a, b in (((half, FLOOR + .04), (half, head - .0)), ((half - .16, head), (.16 - half, head)), ((.16 - half, FLOOR + .04), (.16 - half, head))):
        lace(m, a, b, .15 if a[0] != b[0] else .15, y)
    top, inner = head - .17, half - .17
    for x in np.linspace(-inner, inner, 11):
        rod(m, "iron", (x, y, FLOOR + .03), (x, y, top), .0095, 4, end="none", tint=INK)
    for z, h in ((FLOOR + .06, .04), (1.02, .03), (1.2, .03), (2.3, .03), (top, .03)):
        box(m, "iron", (-inner, y - .012, z - h / 2), (inner, y + .012, z + h / 2), bevel=0, tint=INK)
    for x in np.linspace(-inner + .06, inner - .06, 10):
        line(m, [(x - .055, 1.11), (x, 1.19), (x + .055, 1.11), (x, 1.03), (x - .055, 1.11)], .006, y=y)
    box(m, "iron", (-.06, y - .05, 1.28), (.07, y + .02, 1.46), bevel=.006, tint=INK), rod(m, "brass", (.03, y - .05, 1.37), (.03, y - .09, 1.37), .018, 8, tint="gold")
    (library if right else folding)(m, half, head)


def folding(m, half, head):
    """White doors in four leaves with long panels, shut since the last recital."""
    y, w = .22, half / 2
    m.quads("dark", [[(-half, .295, FLOOR), (half, .295, FLOOR), (half, .295, head), (-half, .295, head)]], tint="#3a332a")
    for k in range(4):
        x = -half + (k + .5) * w
        with m.at(x, y + .012 * (k % 2), 0):
            panel(m, "gloss", slab(w - .008, head - FLOOR, FLOOR) - (w / 2 - .004, 0), cut=1.2, tint="#e6e2d6")
            for z0, z1 in ((FLOOR + .14, 1.05), (1.18, head - .14)):
                with m.at(0, -.0, 0):
                    mouldings.sunk(m, .07 - w / 2, z0, w / 2 - .07, z1, edge=.03, deep=-.014, y=-.002, stuff="gloss", tint="#e6e2d6")


def library(m, half, head):
    """Glass with a word in gold leaf on it, and the shelves one can just make out."""
    y = .24
    for x in (-half + .04, 0., half - .04):
        beam(m, "varnish", (x, y, FLOOR), (x, y, head), .08, .05, up=OUT, bevel=.005, tint=WOOD)
    for z, h in ((FLOOR + .2, .4), (1.02, .09), (2.34, .1), (head - .04, .08)):
        beam(m, "varnish", (-half, y + .004, z), (half, y + .004, z), h, .045, up=OUT, bevel=.005, tint=WOOD)
    m.quads("glass", [[(-half, y + .02, FLOOR), (half, y + .02, FLOOR), (half, y + .02, head), (-half, y + .02, head)]], tint=(.2, .24, .22), fade=.3)
    writing.flat(m, "gloss", [("gold", moved(lay("BIBLIOTECA", "roman", fit=(1.1, .15), space=.1, fine=.08), 0, 2.56)), ("gold", moved(lay("silencio, por favor", "script", fit=(.5, .08), fine=.09), -.36, 1.72))], y + .014)
    m.quads("dark", [[(-half, .95, FLOOR), (half, .95, FLOOR), (half, .95, head), (-half, .95, head)]], tint="#3a2c20")
    for s in (-1, 1):
        q = [(s * (half - .004), .25, FLOOR), (s * (half - .004), .95, FLOOR), (s * (half - .004), .95, head), (s * (half - .004), .25, head)]
        m.quads("dark", [q if s < 0 else q[::-1]], tint="#4a3828")
    m.quads("dark", [[(-half, .25, FLOOR + .002), (half, .25, FLOOR + .002), (half, .95, FLOOR + .002), (-half, .95, FLOOR + .002)]], tint="#3a2c20")
    m.quads("dark", [[(-half, .95, head - .002), (half, .95, head - .002), (half, .25, head - .002), (-half, .25, head - .002)]], tint="#3a2c20")
    for z in np.arange(.5, 3.1, .38):
        box(m, "varnish", (-half, .7, z - .03), (half, .95, z), bevel=0, hide="lrf", tint=WOOD)
        for x in np.arange(-half + .06, half - .05, .085):
            if m.chance(.86):
                h = m.rnd(.2, .3)
                box(m, "smooth", (x - .035, .74, z), (x + .035, .93, z + h), bevel=0, hide="bf", tint=m.pick(("#7a2f2a", "#3f5a4a", "#c9b27a", "#2f4560", "#8a5a34", "#d9d0b8")))


# on the walls --------------------------------------------------------------------------------------------------------------------------

def tablet(m, x, z, w, h, lines, stuff, tint, ink, frame=None):
    """A slab on a wall with words cut in it: lines is [(text, font, width, height, how far down)]. 300 to 900 triangles."""
    box(m, stuff, (x - w / 2, -.03, z - h / 2), (x + w / 2, 0, z + h / 2), bevel=.006, hide="f", tint=tint)
    if frame:
        for s in (-1, 1):
            box(m, stuff, (x - w / 2 - .02, -.045, z + s * (h / 2) - .02), (x + w / 2 + .02, 0, z + s * (h / 2) + .02), bevel=.005, hide="f", tint=frame), box(m, stuff, (x + s * (w / 2) - .02, -.045, z - h / 2), (x + s * (w / 2) + .02, 0, z + h / 2), bevel=.005, hide="ftb", tint=frame)
    writing.flat(m, "gloss", [(ink, moved(lay(text, font, fit=(wide, high), fine=.08), x, z + h / 2 - down)) for text, font, wide, high, down in lines], -.0315)
    for s in (-1, 1):
        for v in (-1, 1):
            rod(m, "brass", (x + s * (w / 2 - .045), -.03, z + v * (h / 2 - .045)), (x + s * (w / 2 - .045), -.042, z + v * (h / 2 - .045)), .012, 6, tint="gold")
    stain(m, "drip", x, z - h / 2, w * .6, .5, .5)


def walls_(m):
    """Bronze for those who paid, marble for those who read aloud, a case for what is on, tiles for the saint's ship, and photographs of people in hats."""
    with m.at(0, DEEP, 0):
        tablet(m, 3.42, 2.25, .62, .78, [("INSTITUTO", "roman", .46, .07, .14), ("SAN MARCOS", "roman", .5, .08, .25), ("A LOS TABAQUEROS", "block", .5, .045, .38), ("QUE PAGARON ESTA CASA", "block", .5, .045, .46), ("MONEDA A MONEDA", "block", .46, .045, .54), ("1924", "roman", .2, .07, .67)], "brass", BRONZE, "#c9a65a", "#7d6238")
        tablet(m, 3.42, 1.36, .66, .74, [("AL LECTOR", "roman", .44, .08, .15), ("que nos leyó novelas", "script", .5, .06, .28), ("seis horas al día", "script", .44, .06, .37), ("y el periódico", "script", .36, .06, .46), ("sin una queja", "script", .36, .06, .55)], "marble", "#d9d4c8", "#4a4640")
        showcase(m, -3.45, 1.2, .82, 1.25, 0., lambda w, h: programme(m, w, h))
        for x, z, w, h, many in ((6.2, 2.32, .56, .4, 4), (6.84, 2.36, .46, .5, 2), (6.5, 1.77, .74, .46, 6)):
            photograph(m, x, z, w, h, many)
        majolica(m, -6.62, 2.15)
        rod(m, "brass", (1.72, -.0, 1.45), (1.72, -.03, 1.45), .035, 8, tint="gold"), rod(m, "plastic", (1.72, -.03, 1.45), (1.72, -.04, 1.45), .014, 6, tint="white")
        signs_more.number(m, "24", 1.72, 1.95, .12)
        box(m, "steel", (-1.95, -.12, 1.28), (-1.6, 0, 1.56), bevel=.01, hide="f", tint="#26282a"), box(m, "steel", (-1.96, -.135, 1.5), (-1.59, 0, 1.53), bevel=.004, hide="f", tint="#26282a")
        fittings.conduit(m, [(2.1, 0, 4.7), (2.1, 0, 2.9), (1.95, 0, 2.9)], tint="#d9cfae", boxes=(2,), straps=1.)


def programme(m, w, h):
    """What is on this week, set by somebody who owns three typefaces. 700 triangles."""
    block = lambda x0, z0, x1, z1: [[np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])]]
    say = lambda text, font, wide, high, v: moved(lay(text, font, fit=(wide, high), fine=.08), 0, v)
    half = w / 2
    writing.flat(m, "smooth", [("#f0e8d2", block(-half, -h / 2, half, h / 2)), ("#8f2f2c", block(-half, h / 2 - .26, half, h / 2)), ("#f0e8d2", say("ESTA SEMANA", "slab", w * .84, .14, h / 2 - .13)),
                               ("#2b3f4a", say("LUNES ajedrez", "block", w * .8, .07, .2)), ("#2b3f4a", say("MARTES el piano, si abre", "block", w * .8, .06, .09)), ("#2b3f4a", say("JUEVES poesía con ventilador", "block", w * .84, .055, -.02)),
                               ("#8f2f2c", say("SÁBADO DANZÓN", "heavy", w * .84, .12, -.18)), ("#2b3f4a", say("trae abanico", "script", w * .5, .08, -.32)), ("#d3a33e", block(-half, -h / 2, half, .05 - h / 2))], -.002)


def majolica(m, x, z, n=5, size=.19):
    """Thirty tiles with one picture over them all: a ship under full sail, in blue, the sun in yellow, in a border of leaves."""
    from shop.letters import shapes
    w, h = n * size, (n + 1) * size
    orders = ("#e9eef0/! 0 0 100 0 100 100 0 100; #f0b93a/* 74 74 16 13 8.5 0; #e58f2c/o 74 74 7 12; #7fa9c9 0 30 20 34 40 30 60 34 80 30 100 33 100 0 0 0; #2c5b94 0 18 15 23 30 18 50 23 70 17 85 22 100 18 100 0 0 0;"
              "#8a4a26/! 18 34 26 20 66 20 78 38 60 32 30 32; #1f3f6e/! 42 30 44 30 44 90 42 90; #1f3f6e/! 60 30 62 30 62 76 60 76; white 22 40 42 42 44 62 40 84 26 62; white 46 42 60 42 58 64 46 82 50 60; white 63 42 80 44 72 58 63 72 66 56; #c9392f/! 43 90 54 87 43 84")
    writing.flat(m, "gloss", [(paint, [[q * (w, h) + (x, z - h / 2) for q in letter] for letter in some]) for paint, some in shapes(orders)], -.012, [[(x + (k / n - .5) * w, z - 1), (x + (k / n - .5) * w, z + 1)] for k in range(1, n)])
    for k in range(1, n):
        m.quads("cement", [[(x + (k / n - .5) * w - .002, -.0132, z - h / 2), (x + (k / n - .5) * w + .002, -.0132, z - h / 2), (x + (k / n - .5) * w + .002, -.0132, z + h / 2), (x + (k / n - .5) * w - .002, -.0132, z + h / 2)]], tint="#b9b5a8")
    for k in range(1, n + 1):
        v = z + (k / (n + 1) - .5) * h
        m.quads("cement", [[(x - w / 2, -.0132, v - .002), (x + w / 2, -.0132, v - .002), (x + w / 2, -.0132, v + .002), (x - w / 2, -.0132, v + .002)]], tint="#b9b5a8")
    for a, b, c, d in ((-w / 2 - .1, w / 2 + .1, -h / 2 - .1, -h / 2), (-w / 2 - .1, w / 2 + .1, h / 2, h / 2 + .1), (-w / 2 - .1, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + .1, -h / 2, h / 2)):
        box(m, "azulejoband", (x + a, -.02, z + c), (x + b, 0, z + d), bevel=.004, hide="f")


# things that stand there ----------------------------------------------------------------------------------------------------------------------

def dominoes(m, x, y):
    """A table with a game on it, four chairs that do not match, one pushed back for good."""
    with m.at(x, y, FLOOR, turn=12):
        rooms.table(m, 0, 0, .84, .84, .73, tint="#8a5a34")
        for u, v, turn in ((0, -.74, 180), (.78, .05, 270), (-.86, -.1, 84), (.16, .98, 14)):
            rooms.chair(m, u, v, turn, tint=m.pick(("#3f6b5a", "#8a5a34", "#b98a4a", "#7a3a30")))
        u, v = -.2, .04
        for k in range(11):
            long = k % 4 != 3
            a, b = (.058, .029) if long else (.029, .058)
            box(m, "plastic", (u, v - b / 2, .73), (u + a, v + b / 2, .741), bevel=0, hide="b", tint="#efe9d8")
            u, v = u + a * .98, v + m.rnd(-.003, .003)
        for k in range(9):
            a, b = m.rnd(-.36, .34), m.pick((-.33, .31)) + m.rnd(-.03, .03)
            box(m, "plastic", (a, b - .012, .73), (a + .029, b + .012, .788), bevel=0, hide="b", tint="#efe9d8")
        rooms.cups(m, .3, -.1, .73, .12, 6)


def corner(m):
    """A bench under the photographs, palms in pots at the door."""
    from parts.stone import bench
    bench(m, 6.5, DEEP - .34, FLOOR, 1.5, tint="#cfc8b6")
    for x in (-2.0, 2.02):
        with m.at(x, DEEP - .42, FLOOR):
            gardens.potted(m, "areca", "glazed", tint="#2c6a6a" if x < 0 else "#a04a2c", plain=True)
    rod(m, "varnish", (7.2, DEEP - .1, FLOOR), (7.28, DEEP - .02, FLOOR + 1.35), .014, 5, tint="#c9a673")

"""What tells the shops of the port apart from behind, from the side and on the roof: things that only one trade would leave about, each drawn for one house."""
import math

import numpy as np

from parts import gardens, props
from parts.wear import stain
from shop import letters as writing
from shop.colour import tint as coloured
from shop.outline import circle, oblong
from shop.solids import beam, box, lathe, panel, plate, rod, tube

from .shops_goods import mannequin
from .shops_shell import DECK, FRONT, street
from .shops_signs import fitted, onwall, words
from .shops_wares import crock, wetsuit

RAIL = FRONT - .12


# behind the house ------------------------------------------------------------------------------------------------------

def still(m, x, y, copper="#c07048"):
    """What the bodega sells best never saw a ship: a copper pot on a ring of bricks, its neck bent over into a barrel of cold water. 560 triangles."""
    with m.at(x, y):
        lathe(m, "oldbrick", [(.38, 0), (.38, .36), (.26, .4)], seg=10, limit=50, tint="#b98f7c")
        m.quads("dark", [[(-.1, -.366, .02), (.1, -.366, .02), (.085, -.366, .24), (-.085, -.366, .24)]], tint="black")
        lathe(m, "brass", [(.26, .39), (.35, .47), (.385, .66), (.33, .88), (.17, .97), (.12, 1.02), (.2, 1.13), (.19, 1.26), (.09, 1.37), (.05, 1.42)], seg=12, limit=60, tint=copper)
        lathe(m, "brass", [(.392, .62), (.392, .67), (.376, .674)], seg=12, tint="#7a4630"), lathe(m, "brass", [(.138, .99), (.138, 1.05)], seg=12, tint="#7a4630")
        neck = [(0, 0, 1.38), (.01, 0, 1.5), (.07, 0, 1.6), (.18, 0, 1.65), (.33, 0, 1.63), (.6, 0, 1.46), (.85, 0, 1.22), (.99, 0, 1.03), (1.05, 0, .84)]
        tube(m, "brass", neck, np.linspace(.056, .03, 9), 6, tint=copper)
        props.prop(m, "barrel", 1.05, 0, 0, size=.92, light=True)
        rod(m, "brass", (1.3, .0, .24), (1.5, 0, .2), .016, 5, tint=copper), crock(m, 1.42, 0, 0, .3)
        for k in range(3):
            rod(m, "varnish", (-.62 + .11 * k, -.2 + .04 * k, .05), (-.5 + .08 * k, .22, .05), .045, 6, tint="umber")


def bottles(m, x, z, r=.82, gap=.136):
    """Three generations of cough syrup, set in mortar with their bottoms to the yard: a sun going down in the sea. On a wall. 7 triangles a bottle."""
    plate(m, "stucco", np.array(circle(r, 18)) * m.dice.uniform(.96, 1.04, (18, 1)) + (x, z), .03, y=-.03, back=False, tint="#a8a08e")
    spots = [(u + gap / 2 * (row % 2), v) for row, v in enumerate(np.arange(-r, r, gap * .87)) for u in np.arange(-r, r, gap)]
    _lenses(m, [(x + u + m.rnd(-.01, .01), z + v + m.rnd(-.01, .01), _glass(m, u, v - .06)) for u, v in spots if math.hypot(u, v) < r - .085])


def _glass(m, u, v):
    """Which bottle goes where: brown ones for the sun, clear and green for the sky, blue for the sea."""
    far, turn = math.hypot(u, v), math.atan2(u, v)
    if v < -.2:
        return m.pick(("#28508f", "#2f5fa8", "#3f7fa8"))
    if far < .27:
        return m.pick(("#a8541a", "#8f4416"))
    return "#d29a2e" if far < .56 and math.cos(turn * 9) > .1 else m.pick(("#9cc7bd", "#c3d8cd", "#5f9c74", "#9cc7bd"))


def _lenses(m, spots, r=.057, seg=7):
    """Round bottoms of glass, light in the middle and dark at the rim as thick glass is."""
    ring = np.array(circle(1., seg))
    p, n, t, tone = [], [], [], []
    for x, z, tint in spots:
        k, s, paint = len(p), r * m.rnd(.85, 1.08), np.asarray(coloured(tint), float)[:3]
        p += [(x, -.052, z), *((x + a * s, -.033, z + b * s) for a, b in ring)]
        n += [(0, -1, 0), *((a * .6, -.8, b * .6) for a, b in ring)]
        t += [(k, k + 1 + j, k + 1 + (j + 1) % seg) for j in range(seg)]
        tone += [paint * 1.15, *[paint * .42] * seg]
    m.put("gloss", p, t, n, tint=np.clip(np.array(tone), 0, 1))


def retired(m, x, y, tint="bone", turn=180., plant="fern"):
    """A dummy that has gone out of fashion and grows a fern for a head. 330 triangles."""
    mannequin(m, x, y, 0, tint, 1.36, turn)
    with m.at(x, y, 1.34, size=.56):
        gardens.potted(m, plant, "clay", plain=True)


def flood(m, x, w=1.35):
    """How high the sea came in, and which year, painted by whoever had to mop it up. On a wall."""
    xs, layers = np.linspace(-w / 2, w / 2, 13), []
    for z, year in ((.66, "1960"), (1.2, "1919"), (1.78, "1846")):
        wave = lambda up: [(x + p, z + up + .028 * math.sin(p * 11 + z * 5)) for p in xs]
        layers += [[np.array(wave(-.03) + wave(.022)[::-1])]] + words(year, "block", .17, x + w * .5 - .24, z + .17, .04)
    onwall(m, [("white", layers + fitted("AQUÍ LLEGÓ EL MAR", "block", w, .15, x, 2.2, .04))], 1., swing=.02)


# on the side walls -------------------------------------------------------------------------------------------------------

def tape(m, x, far, z=3.24, half=.13):
    """The tailor's tape, painted along the whole house and down its corner to the ground, where children are stood against it to see what they have grown."""
    line = [(x - half, .1), (x + half, .1), (x + half, z - half), (far, z - half), (far, z + half), (x - half, z + half)]
    marks = _ticks(x, far, z, half)
    told = [(f"{50 * k}", x + .03, .5 * k + .066, .088) for k in range(1, 6)] + [(f"{400 + 100 * k}", x + .95 + k, z - .045, .13) for k in range(int(far - x - 1))]
    figures = [q for text, a, b, high in told for q in words(text, "block", high, a, b, .05)]
    onwall(m, [("#dcb63c", [[np.array(line)]]), ("black", [[q] for q in marks] + figures), ("silver", [[oblong(2 * half, .1, x, .12)]])], .97, 1.6, base=1, swing=.06)


def _ticks(x, far, z, half):
    """A tape's strokes: up the corner every fourth across the whole of it, along the top every second a long one."""
    up = [oblong(w, .02, x - half + w / 2, .125 * k) for k in range(2, int((z - .2) / .125)) for w in (.08 if k % 4 else .26,)]
    return up + [oblong(.022, h, x + .385 + .125 * k, z + half - h / 2) for k in range(int((far - x - .5) / .125)) for h in (.13 if k % 2 else .08,)]


def saint(m, u):
    """Our Lady of the Drying Wind, to whom the sisters owe a great many good Mondays; the lamp at her feet has never been out. An Arch's fillin. 330 triangles."""
    half = u.w / 2
    panel(m, "stucco", [(half, 0), *u.line(), (-half, 0)], y=u.deep, cut=1., tint="sky")
    box(m, "stone", (-half - .16, -.14, -.07), (half + .16, u.deep, .004), bevel=.012, hide="b", tint="white")
    with m.at(0, u.deep * .55, .004, turn=m.rnd(-4, 4)):
        lathe(m, "gloss", [(.1, 0), (.1, .05), (.075, .07), (.095, .2), (.085, .4), (.105, .5), (.05, .58), (.062, .64), (.045, .7), (0, .715)], seg=9, limit=60, tint="#3f6fb0")
        lathe(m, "gloss", [(.085, .07), (.08, .3), (.06, .5), (.03, .56)], 0, -.035, 0, 7, limit=70, tint="white"), lathe(m, "gloss", [(0, .575), (.036, .6), (.036, .65), (0, .675)], 0, -.036, 0, 7, limit=70, tint="#c99c78")
    for s in (-1, 1):
        beam(m, "gloss", (s * .05, u.deep * .55 - .085, .33), (0, u.deep * .55 - .13, .43), .035, .03, bevel=0, tint="#c99c78")          # her hands
    lathe(m, "gloss", [(.04, 0), (.045, .05), (.034, .055)], half * .55, -.03, .004, 7, tint="oxblood"), lathe(m, "lamp", [(.034, .05), (.03, .11), (0, .13)], half * .55, -.03, .004, 7, tint="#ffb46a")
    with m.at(-half * .5, -.04, .004, size=.42):
        gardens.potted(m, "periwinkle", "clay", plain=True)
    stain(m, "soot", half * .5, u.spring + .1, .22, .55, .5, u.deep - .002)


# on the galleries ----------------------------------------------------------------------------------------------------------

def hatrow(m, x0, x1, y, z, n=7):
    """New hats put out along a rail to dry, one size after the other. 80 triangles each."""
    for k, x in enumerate(np.linspace(x0, x1, n)):
        r = .15 + .006 * ((k * 3) % 5)
        with m.at(x + m.rnd(-.05, .05), y, z + .012, turn=m.rnd(0, 360), tip=m.rnd(-9, 9), lean=m.rnd(-9, 9)):
            lathe(m, "canvas", [(0, -.01), (r, -.006), (r * .57, .012), (r * .5, .1), (0, .115)], seg=10, limit=50, tint=("#ecd9a4", "#f3ead2", "#dcc08a")[k % 3], vary=.05)
            lathe(m, "canvas", [(r * .58, .014), (r * .555, .044)], seg=10, tint=("navy", "coral", "teal", "oxblood")[k % 4])


def banner(m, x, w, lines, high=.74, tint="#ece3cd"):
    """A bed sheet tied between two posts with the news painted on it: lines are (text, font, height of the field, z under the rail, paint). It hangs through in
    the middle, and the paint with it."""
    top, out = DECK + .98, -.1
    sag = lambda p, r: top + r * (1 - .05 * (2 * p / w) ** 2) - .075 * (1 - (2 * p / w) ** 2)
    with street(m, RAIL):
        rows, xs = (-high, -high * .5, 0.), np.linspace(-w / 2, w / 2, 9)
        m.grid("canvas", np.array([[(x + p * (1 - .04 * (r == -high * .5)), out, sag(p, r)) for p in xs] for r in rows]), tint=tint)
        painted = [(paint, [[np.stack([loop[:, 0] + x, sag(loop[:, 0], loop[:, 1])], -1) for loop in map(np.asarray, loops)] for loops in fitted(text, font, w * .84, tall, 0, z, .03)]) for text, font, tall, z, paint in lines]
        writing.flat(m, "canvas", painted, out - .004)
        for s in (-1, 1):
            for r in (0., -high):
                rod(m, "canvas", (x + s * (w / 2 - .01), out, sag(w / 2, r) - .01), (x + s * (w / 2 + .1), -.02, sag(w / 2, r) + .05), .008, 4, end="none", tint="tan")


def suits(m, a, b, each=((.18, "slate", "yellow"), (.4, "royal", "white"), (.62, "slate", "red"), (.84, "#2c6f6a", "orange"))):
    """Wetsuits on hangers along a rope from a to b: from the street four men seem to be hanging about up there."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rod(m, "rope", a, b, .008, 4, end="none")
    for t, tint, second in each:
        wetsuit(m, *(a + (b - a) * t - (0, 0, .13)), tint, second, 180 + m.rnd(-24, 24))


# on the roof -----------------------------------------------------------------------------------------------------------------

FLOCK = ((-.55, .2, 1.36, 200, "white"), (.1, -.15, 1.3, 20, "#8f98a3"), (.5, .05, 1.34, 160, "#b9bdc2"), (-.1, -.55, .79, 30, "white"), (.42, -.55, .79, -40, "#6f7a86"))
ENTRY = ((-1, .82), (1, .82), (1, .98), (.6, 1.05), (-.6, 1.05), (-1, .98))          # a pigeon's front door


def loft(m, x, y, z, turn=0.):
    """Racing pigeons, who live better up here than the lodgers do below. 420 triangles with five of them."""
    with m.at(x, y, z, turn=turn):
        for s, d in ((-.72, -.36), (-.72, .36), (.72, -.36), (.72, .36)):
            beam(m, "paint", (s, d, 0), (s, d, .5), .07, .07, bevel=0, tint="chalk")
        box(m, "paint", (-.85, -.45, .45), (.85, .45, 1.2), bevel=.008, cut=1., tint="turquoise")
        for c in (-.6, -.3, 0., .3, .6):
            m.put("dark", [(s * .1 + c, -.454, h) for s, h in ENTRY], [(0, j, j + 1) for j in range(1, 5)], tint="black")
        box(m, "paint", (-.85, -.62, .76), (.85, -.45, .79), bevel=0, hide="f", tint="yellow")
        box(m, "paint", (-.5, .45, .55), (.12, .468, 1.1), bevel=0, hide="b", tint="chalk"), box(m, "paint", (-.44, .468, .76), (-.3, .48, .86), bevel=0, tint="charcoal")          # where the corn goes in
        beam(m, "seam", (-1., -.06, 1.3), (1., -.06, 1.3), 1.25, .03, up=(0, -.2, 1), bevel=0, cut=1.1, tint="silver")
        for px, py, pz, way, tint in FLOCK:
            pigeon(m, px, py, pz, way, tint)


def pigeon(m, x, y, z, turn=0., tint="white"):
    """A pigeon at rest. 50 triangles."""
    with m.at(x, y, z, turn=turn):
        with m.at(0, -.11, .03, tip=-72):
            lathe(m, "smooth", [(0, 0), (.03, .03), (.05, .13), (.052, .2), (.03, .26), (0, .268)], seg=6, limit=80, tint=tint)
        lathe(m, "smooth", [(.035, .09), (.026, .15), (.024, .18), (0, .2)], 0, .1, 0, 6, limit=80, tint=tint)
        rod(m, "smooth", (0, .115, .17), (0, .15, .163), .006, 3, tint="charcoal")

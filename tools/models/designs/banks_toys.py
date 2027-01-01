"""Things the newest of the offshore banks bought itself: a shoal of metal fish, a golf cart, a windsock, sliding doors; and what has caught on it, a child's kite."""
import math

import numpy as np

from parts import fittings
from parts.modern import bars
from shop import letters
from shop.colour import tint as light
from shop.solids import box, lathe, plate, rod, tube

from .banks_crate import monogram
from .banks_shell import script
from .banks_street import sheet


def dusk(t, tones=("#4b3a9e", "#b23a8e", "#ff7d5a", "#ffb26a")):
    """The colours of the evening sky as linear rgb: 0 is the violet at the bottom, 1 the apricot at the top. t may be many numbers."""
    stops = np.array([light(c) for c in tones])
    at = np.linspace(0, 1, len(stops))
    return np.stack([np.interp(t, at, stops[:, k]) for k in range(3)], -1)


# the shoal ----------------------------------------------------------------------------------------------------

def shoal(m, x, y, z, top, n=150, r=1.75, thick=.8):
    """Thin metal fish on wires from a ceiling at top, swimming round and round in a ring about x, y, z. 8 triangles each."""
    draw = m.dice.uniform
    a, b, far = draw(0, 2 * math.pi, n), draw(0, 2 * math.pi, n), thick * np.sqrt(draw(0, 1, n))
    out = r + far * np.cos(b)
    at = np.stack([x + out * np.cos(a), y + out * np.sin(a) * .7, z + 1.5 * far * np.sin(b)], -1)
    way = np.stack([-np.sin(a), np.cos(a) * .7, .25 * np.sin(2 * a)], -1) + m.dice.normal(0, .12, (n, 3))
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    side = np.cross(way, (0, 0, 1.))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up, long = np.cross(side, way), draw(.3, .5, n)[:, None]
    shape = np.array([(.5, 0), (.12, .2), (-.3, .0), (.12, -.2), (-.52, .18), (-.52, -.18)])
    flat = at[:, None] + long[:, None] * (shape[None, :, :1] * way[:, None] + shape[None, :, 1:] * up[:, None])
    faces = np.array([(0, 1, 3), (1, 2, 3), (2, 4, 5)])
    paint = np.repeat(light("white") * .45 + dusk(draw(.1, 1, n)) * .6, 6, 0)
    for s, order in ((1, faces), (-1, faces[:, ::-1])):
        p = (flat + s * .0004 * side[:, None]).reshape(-1, 3)
        m.put("gloss", p, (order[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3), np.repeat(s * side, 6, 0), tint=paint)
    w = (.0035, 0, 0)
    m.quads("canvas", [[q - w, q + w, (q[0] + w[0], q[1], top), (q[0] - w[0], q[1], top)] for q in at], tint="silver")


# on the building ----------------------------------------------------------------------------------------------

def kite(m, x, z, y=-.6):
    """A child's kite caught on a wall, in the wall's own frame: nobody in the building can open a window to get at it. 300 triangles."""
    with m.at(x, y, z, lean=-24, size=1.25):
        p = [(0, 0, .7), (-.45, -.03, .16), (0, 0, .16), (.45, -.03, .16), (0, 0, -.66)]
        for (a, b, c), paint in (((0, 1, 2), "#f2c12e"), ((0, 2, 3), "#2f8fd0"), ((1, 4, 2), "#2f8fd0"), ((2, 4, 3), "#f2c12e")):
            m.put("canvas", [p[a], p[b], p[c]], [(0, 1, 2)], tint=paint)
        rod(m, "dock", p[0], p[4], .008, 4)
        rod(m, "dock", p[1], p[3], .007, 4)
    t = np.linspace(0, 1, 15)
    line = np.stack([x + .25 + .5 * t + .2 * np.sin(t * 9), y - .03 + .05 * np.sin(t * 7), z - .8 - 2.3 * t], -1)
    tube(m, "rope", [tuple(q) for q in line], .006, 4, tint="white")
    for k, q in enumerate(line[2::2]):
        w = .11 if k % 2 else .09
        m.quads("canvas", [[q + (-w, 0, .05), q + (-w, .01, -.05), q + (0, 0, 0), q + (0, 0, .01)], [q + (0, 0, 0), q + (w, .01, -.05), q + (w, 0, .05), q + (0, 0, .01)]], tint=("#d4402f", "#f2c12e")[k % 2])


def windsock(m, x, y, z, high=2.1, turn=-50., droop=28.):
    """Orange and white, for a helicopter that comes twice a year. 190 triangles."""
    rod(m, "gloss", (x, y, z), (x, y, z + high + .12), .03, 7, tint="white")
    with m.at(x, y, z + high, turn, tip=90 + droop):
        fittings.hoop(m, (0, 0, .1), (0, 0, 1), .24, .014, "steel", 12, "charcoal")
        for k in range(5):
            a, b = (.24 - .028 * k, .1 + .3 * k), (.24 - .028 * (k + 1), .1 + .3 * (k + 1))
            lathe(m, "canvas", [a, b], seg=12, tint=("#ef6a1f", "white")[k % 2])


def valves(m, x, tint="#b3261e"):
    """Where the fire brigade couples its hoses: red pipes up a wall, two brass caps, a wheel no one has turned. In the wall's frame. 600 triangles."""
    tube(m, "gloss", fittings.bend([(x, -.16, -.1), (x, -.16, 2.5), (x, .05, 2.5)], .12, 3), .06, 9, tint=tint)
    tube(m, "gloss", fittings.bend([(x, -.16, .95), (x + .62, -.16, .95), (x + .62, -.16, .3), (x + .62, .05, .3)], .09, 3), .05, 9, tint=tint)
    for a in (x + .2, x + .46):
        rod(m, "gloss", (a, -.16, .95), (a, -.34, .9), .045, 9, tint=tint)
        rod(m, "brass", (a, -.34, .9), (a, -.4, .883), .06, 9, tint="gold")
    for z in (.5, 2.1):
        lathe(m, "gloss", [(.06, -.03), (.1, -.03), (.1, .03), (.06, .03)], x, -.16, z, seg=10, tint=tint)
    low = 1.19                                                             # where a hand finds it, and under the plate: in front of that it hid the word
    rod(m, "steel", (x, -.16, low), (x, -.36, low), .016, 6, tint="silver")
    fittings.hoop(m, (x, -.36, low), (0, -1, 0), .14, .013, "gloss", 14, tint)
    for a in (30, 150, 270):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        rod(m, "gloss", (x, -.36, low), (x + .135 * c, -.36, low + .135 * s), .009, 4, tint=tint)
    box(m, "gloss", (x + .12, -.02, 1.35), (x + .78, .01, 1.75), .004, 2., "f", tint=tint)
    script(m, "BOMBEROS", .1, x + .45, 1.62, -.022, "heavy", "white", fit=(.56, .1))
    script(m, "toma de agua", .06, x + .45, 1.46, -.022, "plain", "white")


# at the door --------------------------------------------------------------------------------------------------

def slider(m, w=4.2, h=3.2, open_=.55, metal="gloss", tint="white", glass=(.74, .82, .86), mark="TT"):
    """Glass doors that slide, about the middle of their foot in a wall's frame: a fixed light at each side, two leaves between them, one stuck half open. 400 triangles."""
    q = w / 4
    box(m, metal, (-w / 2, -.13, h - .26), (w / 2, .13, h), .012, 3., tint=tint)
    box(m, "steel", (-w / 2, -.09, 0), (w / 2, .09, .02), 0, 3., "b", tint="silver")
    box(m, "plastic", (-.05, -.14, h - .16), (.05, -.13, h - .1), 0, 9., "f", tint="#8dffb0")
    for x0, y in ((-2 * q, .04), (q, .04), (-q - open_ * q, -.04), (0, -.04)):
        a, b = x0 + .004, x0 + q - .004
        for lo, hi in (((a, .02), (b, .13)), ((a, h - .34), (b, h - .26)), ((a, .13), (a + .045, h - .34)), ((b - .045, .13), (b, h - .34))):
            box(m, metal, (lo[0], y - .03, lo[1]), (hi[0], y + .03, hi[1]), 0, 9., tint=tint)
        sheet(m, [[(a + .045, y, .13), (b - .045, y, .13), (b - .045, y, h - .34), (a + .045, y, h - .34)]], glass)
        if y < 0:
            script(m, mark, .2, (a + b) / 2, 1.5, y - .001, "slab", "white")
            with m.at((a + b) / 2, y, 0, 180):
                script(m, mark, .2, 0, 1.5, -.001, "slab", "white")


def totem(m, x, y, z, names, w=.95, h=2.7, tint="white", ink="#3a3350"):
    """A white blade at the kerb with the trust's mark and everybody who has an address here and no office. It looks to +y. 500 triangles."""
    box(m, "gloss", (x - w / 2, y - .08, z + .06), (x + w / 2, y + .08, z + h), .02, .9, "b", tint=tint)
    box(m, "steel", (x - w / 2 + .04, y - .05, z - .1), (x + w / 2 - .04, y + .05, z + .07), 0, 2., "tb", tint="charcoal")
    with m.along((x + w / 2, y + .125), (x - w / 2, y + .125)):
        monogram(m, w / 2, z + h - .5, .3, ink, "white")
    with m.along((x + w / 2, y + .08), (x - w / 2, y + .08)):
        bars(m, "gloss", [(.1, z + h - .97, w - .1, z + h - .955)], -.004, 0, "", tint=ink)
        for k, text in enumerate(names):
            script(m, text, .075, w / 2, z + h - 1.12 - .17 * k, -.003, "plain", ink, fit=(w - .2, .075))


def letters_on(m, text, high, x, z, font="plain", tint="white", side="#c93a86", halo="neon_pink", space=.16, deep=.09):
    """A name standing on the edge of a roof with air behind it: solid letters, closed at the back, on a thin bar."""
    word = letters.moved(letters.lay(text, font, high, space=space), x, z + high / 2 + .05)
    letters.raised(m, "gloss", word, deep, -deep / 2, tint, side, back=True)
    wide = letters.size_of(word)[0]
    box(m, "steel", (x - wide / 2 - .05, -.02, z), (x + wide / 2 + .05, .02, z + .05), 0, 3., "b", tint="white")
    box(m, halo, (x - wide / 2, .03, z + .004), (x + wide / 2, .05, z + .03), 0, 9., "b")
    return wide


# on wheels ----------------------------------------------------------------------------------------------------

def buggy(m, x, y, z=.05, turn=0., seat="#b23a8e"):
    """The bank's golf cart, its front to +y: for clients who shouldn't be seen walking. 900 triangles."""
    with m.at(x, y, z, turn):
        with m.at(turn=90):                                                 # profiles from the side: x forward
            for profile, half, paint in (([(.5, .3), (1.2, .3), (1.27, .55), (1.1, .82), (.76, .94), (.62, .6), (.5, .42)], .56, "white"),
                                         ([(-.5, .3), (.52, .3), (.52, .37), (-.5, .37)], .5, "charcoal"),
                                         ([(-1.22, .36), (-.02, .32), (-.02, .72), (-1.1, .74), (-1.26, .62)], .58, "white")):
                plate(m, "gelcoat", profile, 2 * half, y=-half, tint=paint)
        box(m, "foam", (-.55, -.64, .735), (.55, -.06, .87), .04, 1., "b", tint=seat)
        with m.at(0, -.66, .88, tip=-10):
            box(m, "foam", (-.55, -.1, 0), (.55, 0, .45), .04, 1., "b", tint=seat)
        box(m, "gelcoat", (-.64, -1.05, 1.86), (.64, .86, 1.93), .025, 1.2, tint="white")
        for s in (-1, 1):
            rod(m, "steel", (s * .54, -.98, .72), (s * .56, -.92, 1.87), .02, 6, tint="charcoal")
            rod(m, "steel", (s * .5, .84, .9), (s * .53, .62, 1.87), .02, 6, tint="charcoal")
            with m.at(s * .36, 1.17, .68, tip=-78):
                lathe(m, "plastic", [(.085, -.03), (.08, .03), (.06, .04), (0, .045)], seg=9, tint="chalk")
            for b in (.84, -.8):
                with m.at(s * .5, b, .22, lean=90 * s):
                    lathe(m, "rubber", [(0, -.085), (.19, -.09), (.225, -.05), (.225, .05), (.19, .09), (.105, .061)], seg=14, tint="charcoal")
                    lathe(m, "steel", [(.118, .056), (.05, .08), (0, .08)], seg=8, tint="silver")
            with m.along(*[((.535, -1.1), (.535, 0)), ((-.535, 0), (-.535, -1.1))][s < 0]):
                monogram(m, .55, .53, .13, "#3a3350", "white")
        sheet(m, [[(-.48, .82, .96), (.48, .82, .96), (.5, .66, 1.8), (-.5, .66, 1.8)]], (.8, .86, .88))
        rod(m, "steel", (-.25, .68, .66), (-.25, .42, 1.02), .018, 6, tint="charcoal")
        fittings.hoop(m, (-.25, .41, 1.03), (0, -.58, .81), .17, .014, "plastic", 12, "black")

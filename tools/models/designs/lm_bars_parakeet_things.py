"""What makes the Green Parakeet what it is: the bird on its hoop over the corner, the parachute under the rafters, the tinsel, a pool table, chairs with long legs."""
import math

import numpy as np

from parts.fittings import loop
from parts.signs_more import mural
from shop import letters as writing
from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import oblong
from shop.solids import beam, box, lathe, plate, rod, tube

from .lm_bars_bits import body, fin, sized

GREEN_BIRD = dict(red="#3f9a3c", green="#b7d046", royal="#1f6f8a", navy="#2c7a34")          # what makes a parakeet out of the macaw among our drawings


# the bird ------------------------------------------------------------------------------------------------------------

def parakeet(m, high=1.3):
    """A parakeet of painted cement sitting up on a perch, its claws at 0, looking to +x. 900 triangles."""
    s = high / 1.3
    back, belly, face, brow = light("#2f8a36"), light("#9cc63d"), light("#e58a2a"), light("#e9c63a")

    def paint(t, up, _):
        base = belly * np.clip(.5 - up, 0, 1) + back * np.clip(.5 + up, 0, 1)
        base = base * (1 + .16 * math.sin(t * 60) * (up > -.2))
        mask = np.clip((t - .84) / .05, 0, 1)
        hot = brow if up > .25 else face
        return base * (1 - mask) + hot * mask

    rows = [(-.5, .0, .03, .03), (-.38, .0, .1, .085), (-.2, .0, .175, .15), (.0, .0, .215, .185), (.18, .01, .2, .175), (.32, .03, .165, .15), (.42, .045, .16, .15), (.53, .05, .165, .155), (.62, .045, .135, .13), (.68, .03, .08, .08)]
    with m.at(0, 0, .0, size=s):
        with m.at(0, 0, .42, lean=-62):
            body(m, "gloss", rows, paint, 14)
            for k in (-1, 1):
                wing(m, k)
                with m.at(.545, k * .142, .085, tip=-k * 80):
                    lathe(m, "gloss", [(.04, -.01), (.036, .008), (0, .014)], seg=10, tint="white"), lathe(m, "gloss", [(.022, .01), (0, .02)], seg=8, tint="black")
            beak(m)
            for k, (long, y, tint) in enumerate(((.62, 0, "#1f6f8a"), (.55, .05, "#2c7a34"), (.55, -.05, "#2c7a34"), (.42, .09, "#58ad3f"), (.42, -.09, "#58ad3f"))):
                fin(m, [(0, -.04), (0, .04), (-long * .8, .03), (-long, 0), (-long * .8, -.03)], tint, -.4, y, .03 - .012 * k, thick=.02, tip=90 + y * 240)
        for k in (-1, 1):
            tube(m, "gloss", [(.02, k * .08, .16), (.05, k * .085, .05), (.0, k * .085, .045)], .03, 6, tint="#8a7f74")
            for a in (-.035, 0, .035):
                tube(m, "gloss", [(-.02, k * .085 + a, .045), (.05, k * .085 + a, .05), (.075, k * .085 + a, -.01), (.045, k * .085 + a, -.06)], .013, 5, tint="#6d645c")


def wing(m, k):
    """A folded wing of three rows of feathers, each row its own green, the last nearly blue."""
    for n, (a, b, z, tint) in enumerate((("s", -.34, .0, "#1f6f8a"), ("m", -.2, .03, "#2c7a34"), ("l", -.04, .06, "#58ad3f"))):
        line = [(.26, .11), (.2, -.08), (.05, -.13), (b - .12, -.08), (b - .2, .0), (b, .08), (.1, .15)]
        fin(m, line, tint, 0, k * (.176 + .012 * n), z, thick=.018, turn=k * 6, tip=-k * 12)


def beak(m):
    """A hooked beak, the upper half over the lower."""
    for z, r, drop, tint in ((.05, .062, .13, "#e6dcc0"), (-.012, .04, .05, "#b9a98a")):
        line = [(.64, 0, z), (.73, 0, z + .01), (.79, 0, z - drop * .45), (.785, 0, z - drop)]
        tube(m, "gloss", line, [r, r * .85, r * .55, .006], 8, tint=tint)


def hoop_bird(m, x, y, z, turn=0.):
    """The bird on a swing in an iron hoop as tall as a man, standing on top of a bracket; ropes of bulbs round the hoop."""
    with m.at(x, y, z, turn=turn):
        a = np.linspace(0, 2 * np.pi, 33)
        r = .92
        loop(m, "iron", np.stack([r * np.cos(a), 0 * a, r + r * np.sin(a)], -1), .028, 8, tint="#3a3f3c")
        for t in np.linspace(0, 2 * np.pi, 25)[:-1]:
            lathe(m, "led", [(0, -.03), (.03, 0), (0, .03)], (r + .05) * math.cos(t), 0, r + (r + .05) * math.sin(t), 6, limit=90, tint=("#ffd27a", "#8fe07a")[int(round(t * 24 / 6.283)) % 2])
        half = r * math.cos(.62)
        rod(m, "varnish", (-half, 0, r - r * math.sin(.62)), (half, 0, r - r * math.sin(.62)), .034, 8)
        with m.at(-.05, 0, r - r * math.sin(.62) + .035):
            parakeet(m, 1.25)


# cloth and glitter ----------------------------------------------------------------------------------------------------------

CHUTE = ("white", "white", "#e4642a", "#e4642a", "#e4642a", "white", "tan", "#6f7a4a", "white", "white", "tan", "#6f7a4a", "#e4642a", "#e4642a", "white", "white")


def parachute(m, x0, y0, x1, y1, eave=3.12, high=4.15, mid=3.3, gores=16):
    """A cargo parachute under the whole roof: its crown drawn down to a hook over the bar, its skirt nailed to the walls, every gore a belly between two cords.
    Green fairy lights run down the seams. 3,600 triangles and 8 a light."""
    c = np.array([(x0 + x1) / 2, (y0 + y1) / 2 + .6])
    half = lambda a: _edge(a, c, x0, y0, x1, y1)
    for k in range(gores):
        u, s = np.linspace(0, 1, 7)[None], np.linspace(.03, 1, 13)[:, None]
        a = (k + u) / gores * 2 * np.pi + .2
        far = np.array([half(v) for v in a[0]])[None]
        way = np.stack([np.cos(a[0]), np.sin(a[0])], -1)[None]
        flat = c + way * (far * s)[..., None]
        belly = np.sin(np.pi * u) ** .8 * np.sin(np.pi * np.clip(s, 0, 1)) ** .6 * m.rnd(.34, .5)
        z = eave * s + mid * (1 - s) + (high - eave) * np.sin(np.pi * s) ** .9 - belly + .03 * np.sin(u * 9 + s * 14 + k) * np.sin(np.pi * s)
        net = np.concatenate([flat, z[..., None]], -1)
        m.grid("canvas", net[:, ::-1], tint=CHUTE[k % len(CHUTE)], vary=.02)
        seam = net[:, 0]
        tube(m, "rope", seam - (0, 0, .01), .007, 4, end="none", tint="white")
        for t in np.linspace(.12, .97, 11):
            j = t * (len(seam) - 1)
            p = seam[int(j)] * (1 - j % 1) + seam[min(int(j) + 1, len(seam) - 1)] * (j % 1)
            lathe(m, "led", [(0, -.05), (.016, -.03), (0, -.01)], *p, 4, limit=180, tint="#79f07a")


def _edge(a, c, x0, y0, x1, y1):
    """How far it is from c to the walls, going the way a."""
    dx, dy = math.cos(a), math.sin(a)
    return min(((x1 if dx > 0 else x0) - c[0]) / dx if abs(dx) > 1e-9 else 99, ((y1 if dy > 0 else y0) - c[1]) / dy if abs(dy) > 1e-9 else 99)


def tinsel(m, a, b, z, long=.36, gap=.032, tints=("#1c7a3c", "#1f8a45", "#187036", "#4a2673")):
    """A fringe of foil along an eave from a to b, left since some carnival. 8 triangles a ribbon."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n, way = int(math.dist(a, b) / gap), unit(np.append(b - a, 0))
    out = np.array([way[1], -way[0], 0.])
    at = np.append(a, z) + np.linspace(0, 1, n)[:, None] * np.append(b - a, 0)
    drop, blow = long * m.dice.uniform(.6, 1.05, n), m.dice.uniform(-.1, .1, (n, 2))
    half, run = way * .012, np.arange(n) * gap / 1.3 % len(tints)
    knee = at - np.stack([0 * drop, 0 * drop, drop * .5], -1) + blow[:, :1] * .4 * out + blow[:, 1:] * .3 * way
    foot = at - np.stack([0 * drop, 0 * drop, drop], -1) + blow[:, :1] * out + blow[:, 1:] * way
    for k, tint in enumerate(tints):
        mine = (run.astype(int) == k) & (m.dice.random(n) < .93)
        for p, q in ((knee, at), (foot, knee)):
            face = np.stack([p - half, p + half, q + half, q - half], 1)[mine]
            m.quads("chrome", face, tint=tint, vary=.25), m.quads("chrome", face[:, ::-1] - out * .0008, tint=tint, vary=.25)


# furniture -----------------------------------------------------------------------------------------------------------------

def highchair(m, tint="#6e2a1d"):
    """A bar chair with a slatted back, its front to +y. 200 triangles."""
    look = dict(bevel=0, end="none", tint=tint)
    for s in (-1, 1):
        beam(m, "varnish", (s * .2, .19, 0), (s * .18, .17, .72), .04, .04, **look)
        beam(m, "varnish", (s * .2, -.2, 0), (s * .18, -.18, .74), .04, .04, **look)
        beam(m, "varnish", (s * .18, -.18, .74), (s * .17, -.27, 1.18), .04, .03, **look)
        beam(m, "varnish", (s * .19, -.19, .3), (s * .19, .18, .3), .025, .03, **look)
    beam(m, "varnish", (-.19, .18, .24), (.19, .18, .24), .03, .035, **look), beam(m, "varnish", (-.19, -.19, .38), (.19, -.19, .38), .03, .03, **look)
    box(m, "varnish", (-.215, -.21, .72), (.215, .22, .76), bevel=.012, tint=tint)
    for z in (.88, .97, 1.06):
        beam(m, "varnish", (-.18, -.18 - (z - .74) * .205, z), (.18, -.18 - (z - .74) * .205, z), .018, .045, **look)
    box(m, "varnish", (-.2, -.285, 1.12), (.2, -.25, 1.22), bevel=.008, tint=tint)


BALLS = ("yellow", "royal", "red", "plum", "orange", "bottle", "oxblood", "black")


def pool_table(m, x=0., y=0., z=0., turn=0.):
    """A coin table along x, a game left half played. 700 triangles."""
    w, d, h = 1.05, .58, .8
    with m.at(x, y, z, turn=turn):
        for u in (-.78, .78):
            for v in (-.38, .38):
                box(m, "varnish", (u - .07, v - .07, 0), (u + .07, v + .07, .5), bevel=.012, tint="#4a2a1c")
        box(m, "varnish", (-w + .04, -d + .04, .48), (w - .04, d - .04, h - .03), bevel=.01, hide="t", tint="#5a3322")
        for a, b, c, e in ((-w, -d, w, -d + .11), (-w, d - .11, w, d), (-w, -d + .11, -w + .11, d - .11), (w - .11, -d + .11, w, d - .11)):
            box(m, "varnish", (a, b, h - .06), (c, e, h + .035), bevel=.012, tint="#6b3a22")
        m.quads("canvas", [[(-w + .1, -d + .1, h), (w - .1, -d + .1, h), (w - .1, d - .1, h), (-w + .1, d - .1, h)]], tint="#2f7a4a")
        for u in (-w + .12, 0, w - .12):
            for v in (-d + .12, d - .12):
                lathe(m, "smooth", [(.058, 0), (0, .001)], u, v, h + .004, 10, tint="#0c0b0b")
        for k in range(9):
            lathe(m, "gloss", [(0, 0), (.02, .008), (.028, .028), (.02, .048), (0, .056)], m.rnd(-.8, .8), m.rnd(-.35, .35), h, 8, limit=90, tint=(*BALLS, "white")[k])
        rod(m, "varnish", (-.6, -.2, h + .05), (.75, .5, h + .07), .012, 6, tint="#c99a5a")


def trophies(m, x0, x1, y, z):
    """A shelf of cups for pool, darts and a fishing year nobody believes."""
    box(m, "ply", (x0 - .1, y - .02, z - .04), (x1 + .1, y + .24, z), bevel=.004)
    for x in np.arange(x0, x1, .17):
        high, tint = m.rnd(.2, .42), m.pick(("gold", "silver", "gold", "#b9824a"))
        box(m, "gloss", (x - .05, y + .05, z), (x + .05, y + .15, z + .06), bevel=.004, tint="#2a211c")
        lathe(m, "brass", [(.02, .06), (.012, high * .5), (.02, high * .55), (.055, high), (.045, high), (0, high * .62)], x, y + .1, z, 8, limit=60, tint=tint)


# paint ---------------------------------------------------------------------------------------------------------------------

def wave(x0, x1, z, high, low, n=24, turn=0.):
    """A strip of sea or sand with a soft upper edge."""
    x = np.linspace(x0, x1, n)
    return [[np.concatenate([[(x0, low), (x1, low)], np.stack([x, z + high * np.sin(x * 3.1 + turn) + high * .6 * np.sin(x * 7.3 + turn * 2)], -1)[::-1]])]]


def seaside(m, w, h):
    """The mural on the side wall: sunset behind the quay, and the parakeet who owns the place, larger than any boat. Its foot is at 0, its middle at x = 0."""
    a, b = -w / 2, w / 2
    plate(m, "paint", oblong(w, h, 0, h / 2), .02, y=-.02, tint="#f0c04f")
    for x in np.linspace(a, b, max(2, round(w / 1.2)) + 1):
        box(m, "paint", (x - .012, -.026, 0), (x + .012, -.02, h), bevel=0, hide="f", tint="#d9a93f")
    sky = [("#e8843c", wave(a, b, h * .8, .05, h * .62)), ("#d85a44", wave(a, b, h * .64, .04, h * .38, turn=1.)), ("#a8406a", wave(a, b, h * .5, .03, h * .3, turn=2.))]
    ring = lambda r, n=28: [[np.stack([w * .12 + r * np.cos(t), h * .44 + r * np.sin(t)], -1) for t in [np.linspace(0, 2 * np.pi, n + 1)[:-1]]]]
    sea = [("#1f6f86", wave(a, b, h * .36, .012, 0)), ("#2f95a0", wave(a, b, h * .24, .03, 0, turn=2.)), ("#63bdb2", wave(a, b, h * .13, .03, 0, turn=4.)), ("#ecd9a0", wave(a, b, h * .05, .03, 0, turn=1.))]
    glint = [("#f6cf6a", [[oblong(h * (.5 - .09 * k), .025, w * .12 + .05 * (-1) ** k, h * (.33 - .05 * k))] for k in range(5)])]
    writing.flat(m, "paint", sky + [("#f7e08a", ring(h * .3)), ("#fbf0bd", ring(h * .24))] + sea + glint, -.029)
    mural(m, "palm", -w * .36, h * .5, h * .9, left=.96, y=-.033), mural(m, "parrot", w * .3, h * .52, h * .82, left=.97, y=-.033, swap=GREEN_BIRD)
    mural(m, "sail", -w * .1, h * .42, h * .3, left=.97, y=-.033)
    writing.flat(m, "paint", [("#7a2230", writing.moved(sized("WISH YOU WERE BEER", w * .6, h * .12, "lobster"), .02 - w * .08, h * .86 - .02)), ("white", sized("WISH YOU WERE BEER", w * .6, h * .12, "lobster", -w * .08, h * .86))], -.045)


def along_arc(words, gap, r, size, font="slab"):
    """Two words on one arc with a gap between them, as letters for writing.raised; the top of the arc is at 0, 0."""
    left, right = (writing.lay(w, font, size) for w in words)
    wide = [float(np.ptp(np.concatenate([q for letter in w for q in letter])[:, 0])) for w in (left, right)]
    both = writing.moved(left, -gap / 2 - wide[0] / 2) + writing.moved(right, gap / 2 + wide[1] / 2)
    out = []
    for letter in both:
        mid = np.concatenate(letter)[:, 0]
        x = (mid.min() + mid.max()) / 2
        a = x / r
        c, s = math.cos(a), math.sin(a)
        out.append([np.stack([r * s + (q[:, 0] - x) * c + q[:, 1] * s, r * (c - 1) - (q[:, 0] - x) * s + q[:, 1] * c], -1) for q in letter])
    return out



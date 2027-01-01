"""The raised pavement before the Old Coast Guard Offices, on both sides of the path to the door: two old date palms, benches, a man's steel drums, bicycles, the boards that
say which shop is where, and the newspaper boxes at the kerb."""
import math

import numpy as np

from parts import plants
from parts.props import prop
from parts.signs_more import notice, sandwich
from parts.wear import stain
from shop import letters
from shop.colour import tint as light
from shop.mesh import unit
from shop.solids import beam, box, lathe, plate, rod, tube

from .lm_brick_guard_market import spinner
from .lm_brick_guard_palms import bicycle, datepalm
from .lm_brick_guard_plan import IRON, TERRACE, XL, XR, YF
from .lm_brick_guard_skin import paved
from .lm_brick_work import streetlamp

MIDDLE, EDGE, PATH = (XL + XR) / 2, 6.2, 2.75                # the axis of the gable, where the raised pavement ends, half the width of the path to the door
BALL = .339                                                  # a steel drum is hollowed out like a piece of a ball of this radius


def street(m):
    for x0, x1 in ((XL - .3, MIDDLE - PATH), (MIDDLE + PATH, XR + .6)):
        raised(m, x0, x1)
    paved(m, MIDDLE - PATH, YF - .1, MIDDLE + PATH, EDGE + .9, .088, lambda x, y: .8 - np.abs(x - MIDDLE) / 2.2, 35)
    box(m, "concrete", (MIDDLE - PATH - .1, EDGE + .88, -.3), (MIDDLE + PATH + .1, EDGE + 1.06, .1), bevel=.02, cut=.9, hide="b", tint="#cdb26a")          # once painted yellow
    for k in range(5):
        stain(m, m.pick(("blot", "mud")), MIDDLE + 1.25 * (k - 2), EDGE + .97, 1., .17, .7, .102, flat=True)
    for x, high, lean in ((4.1, 7.7, 1.), (-3.5, 6.3, -1.1)):          # so that one can read the board in the gable between them
        with m.at(MIDDLE + x, 4.75, TERRACE):
            datepalm(m, high, lean)
    left(m), right(m), kerb(m)


def raised(m, x0, x1, wide=.34):
    """A pavement of old bricks held in by a low wall of rough concrete, broken at its corners."""
    paved(m, x0 + .1, YF - .05, x1 - .1, EDGE - .1, TERRACE, lambda x, y: .5 - np.abs(y - 4.9), 41)
    runs = [((x1, YF), (x1, EDGE - .03)), ((x1, EDGE), (x0, EDGE)), ((x0, EDGE - .03), (x0, YF))]          # the long one goes round the corners
    for a, b in runs:
        with m.along(a, b):
            long, x = math.dist(a, b), 0
            while x < long - .05:
                to = long if long - x < 2.6 else x + m.rnd(1.4, 2.2)
                box(m, "concrete", (x, -m.rnd(.004, .02), -.3), (to, wide, TERRACE + m.rnd(.05, .08)), bevel=.035, cut=1.1, hide="b", tint=m.pick(("#b5ae9f", "#a9a294", "#bcb6a8")))
                x = to
            for _ in range(int(long / 1.7)):
                stain(m, m.pick(("drip", "moss", "drip")), m.rnd(.2, long - .2), TERRACE, m.rnd(.3, .7), m.rnd(.25, .4), m.rnd(.5, .9), y=-.026)


# to the left of the path as one looks at the door ------------------------------------------------------------------------------

def left(m):
    """Benches under the barred windows, steel drums with a tin for tips, a bush, and bicycles at the corner."""
    for x, turn in ((4.2, 2), (1.0, -3)):
        bench(m, x, YF + .75, TERRACE, turn)
    pan(m, 2.35, 5.15, TERRACE, 12, "teal"), pan(m, 3.05, 5.15, TERRACE, -14, "mustard")
    prop(m, "bucket", 2.7, 5.42, TERRACE + .005, 20, light=True)
    with m.at(2.66, 5.67, TERRACE, turn=176, tip=-9):
        box(m, "ply", (-.21, 0, 0), (.21, .012, .26), bevel=.003, tint="#e8dcc0")
        letters.flat(m, "paint", [("black", letters.moved(letters.lay("TIPS|(LOUDLY)", "marker", fit=(.34, .17)), 0, .135))], -.0025)
    with m.at(2.6, YF + .5, TERRACE):
        plants.bush(m, "buttonwood", 1.05, .95, plain=True)
    with m.at(6.35, YF + .55, TERRACE):
        plants.bush(m, "hibiscus", 1.15, 1.25)
    for k, tint in enumerate(("red", "teal", "black")):
        with m.at(5.1 + .55 * k, 5.04 + m.rnd(-.05, .05), TERRACE, turn=90 + m.rnd(-6, 6), lean=m.rnd(-4, 4)):
            bicycle(m, tint, k == 1)
    rack(m, 5.65, 5.5, TERRACE)


def right(m):
    """Two spinners with postcards by the man with the sunglasses, a bench, a bush, and a lamp."""
    spinner(m, -9.62, 5.02, TERRACE), spinner(m, -10.35, 4.35, TERRACE)          # both on the far side of his window: on the near one stands the palm
    bench(m, -12.0, YF + .75, TERRACE, 1)
    with m.at(-14.05, YF + .6, TERRACE):
        plants.bush(m, "croton", 1.1, 1.1)
    with m.at(-10.2, 5.6, TERRACE):
        plants.bush(m, "buttonwood", .9, .7, plain=True)
    prop(m, "bin", -13.5, 5.6, TERRACE + .005, 10, light=True)
    sandwich(m, "chalk_specials", "chalk_happy", x=-8.6, y=5.6, turn=180 + 8)


def kerb(m):
    """What stands along the street: the two boards, the newspaper boxes, a lamp, a hydrant."""
    for s, title, names in ((1, "MARKET DIRECTORY", "T-Shirts|Other T-Shirts|Cigars, Hand Rolled|Shells (Imported)|Hot Sauce & Regret|T-Shirts Again"),
                            (-1, "HARBOR MARKET", "Parrot Photos|Real Gold Doubloons|T-Shirts|Ship in a Bottle|Bottle in a Ship|Restrooms: No")):
        with m.at(MIDDLE + s * (PATH + .75), EDGE + .2, 0, turn=180 - s * 9):
            directory(m, title, names)
    for k, (tint, name) in enumerate((("yellow", "BUGLE"), ("sky", "HOMES"), ("royal", "FREE"))):
        newsbox(m, .55 + .62 * k, EDGE + .42, tint, name)
    streetlamp(m, 3.1, EDGE + .5, light=False)
    prop(m, "hydrant", -12.6, EDGE + .5, 0, turn=180, light=True)


# the things themselves -----------------------------------------------------------------------------------------------------------

def bench(m, x, y, z, turn, tint="#1f5a43"):
    """A park bench of green slats on iron ends."""
    with m.at(x, y, z, turn=180 + turn):
        for s in (-.78, .78):
            tube(m, "iron", [(s, .3, 0), (s, .16, .43), (s, .27, .88)], .022, 5, tint=IRON)
            tube(m, "iron", [(s, -.26, 0), (s, -.2, .43), (s, -.24, .62), (s, .2, .64)], .02, 5, tint=IRON)
            rod(m, "iron", (s, -.2, .425), (s, .17, .425), .018, 5, tint=IRON)
        seat, back = (0, 0, 1), (0, -1, .4)
        for v, h, up in ((-.19, .45, seat), (-.09, .455, seat), (.01, .455, seat), (.11, .45, seat), (.19, .57, back), (.225, .68, back), (.26, .79, back)):
            beam(m, "paint", (-.9, v, h), (.9, v, h), .085, .028, up=up, bevel=.005, tint=tint, vary=.08)


def pan(m, x, y, z, turn, tint):
    """A steel drum beaten into a hollow with notes, on a stand of three rods, and the two sticks that play it."""
    ball = lambda r: .74 + BALL - math.sqrt(BALL ** 2 - r ** 2)
    with m.at(x, y, z, turn=turn):
        lathe(m, "gloss", [(.285, .87), (.285, .66), (.3, .66), (.3, .893)], seg=18, tint=tint)
        lathe(m, "chrome", [(.305, .893), (.305, .902), (.288, ball(.288))] + [(r, ball(r)) for r in (.2, .1, 0)], seg=18, limit=50, tint="#8d9294")
        notes(m)
        for s in (-1, 1):
            rod(m, "varnish", (.31, s * .05, .915), (-.02, s * .09 - .02, .93), .007, 5, tint="sand"), rod(m, "rubber", (.0, s * .088 - .016, .93), (-.06, s * .096 - .024, .932), .014, 6, tint="oxblood")
        for k in range(3):
            a = k * 2 * math.pi / 3 + .4
            rod(m, "iron", (.288 * math.cos(a), .288 * math.sin(a), .672), (.34 * math.cos(a + 1.6), .34 * math.sin(a + 1.6), 0), .012, 5, tint=IRON)


def notes(m):
    """The fields hammered out of a drum's hollow, large ones outside and small ones in the middle: each a dark groove round a bright dome. 440 triangles."""
    p, n, tone, t = [], [], [], []
    for count, far, size, seg in ((11, .212, .057, 8), (7, .118, .044, 6), (3, .042, .03, 6)):
        for a in np.arange(count) * 2 * np.pi / count:
            deep = math.sqrt(BALL ** 2 - far ** 2)
            up, side = np.array([-far * math.cos(a), -far * math.sin(a), deep]) / BALL, np.array([-math.sin(a), math.cos(a), 0])
            b, first = np.arange(seg) * 2 * np.pi / seg, len(tone)
            ring = np.cos(b)[:, None] * side + .85 * np.sin(b)[:, None] * np.cross(up, side)
            at = (far * math.cos(a), far * math.sin(a), .74 + BALL - deep)
            p += [at + ring * size + up * .003, at + ring * size * .82 + up * .006, [at + up * .012]]
            n += [ring * 0 + up, ring * .35 + up, [up]]
            tone += [.03] * seg + [.8] * seg + [1.]
            j, i = first + np.arange(seg), first + (np.arange(seg) + 1) % seg
            t += [np.stack(q, -1) for q in ((j, i, i + seg), (j, i + seg, j + seg), (j + seg, i + seg, 0 * j + first + 2 * seg))]
    m.put("chrome", np.concatenate(p), np.concatenate(t), unit(np.concatenate(n)), tint=np.array(tone)[:, None] * light("#c9ced0"))


def rack(m, x, y, z):
    """A bent pipe to chain bicycles to."""
    for k in range(4):
        a = x - .85 + .55 * k
        tube(m, "zinc", [(a, y, 0 + z), (a, y, .68 + z), (a + .1, y, .8 + z), (a + .32, y, .8 + z), (a + .42, y, .68 + z), (a + .42, y, z)], .022, 6, tint="silver")


def newsbox(m, x, y, tint, name):
    """A newspaper box: a door with a window, a slot for coins, yesterday's front page."""
    with m.at(x, y, 0, turn=180 + m.rnd(-5, 5)):
        box(m, "gloss", (-.22, -.2, .36), (.22, .2, 1.06), bevel=.02, tint=tint)
        box(m, "gloss", (-.06, -.06, 0), (.06, .06, .36), bevel=.006, hide="tb", tint=tint), box(m, "gloss", (-.2, -.17, 0), (.2, .17, .04), bevel=.01, hide="b", tint=tint)
        notice(m, "newspaper", -.01, .66, .34, "stuck", y=-.203)
        box(m, "steel", (.02, -.13, 1.06), (.19, .1, 1.24), bevel=.012, hide="b", tint=tint), box(m, "steel", (.07, -.145, 1.1), (.14, -.13, 1.19), bevel=.004, hide="k", tint="#565b5d")
        letters.flat(m, "paint", [("white" if tint != "yellow" else "black", letters.moved(letters.lay(name, "heavy", fit=(.34, .1)), 0, .97))], -.2035)
        stain(m, "drip", .1, .6, .2, .3, .6, y=-.206)


def directory(m, title, names, w=1.5, h=1.65):
    """A white board of slats between green posts with a rounded head, one shop to a slat."""
    for s in (-1, 1):
        box(m, "gloss", (s * (w / 2 + .05) - .05, -.05, -.2), (s * (w / 2 + .05) + .05, .05, .42 + h), bevel=.01, tint="#1f5a43")
        lathe(m, "gloss", [(0, 0), (.075, 0), (.075, .03), (.04, .05), (.055, .1), (0, .15)], s * (w / 2 + .05), 0, .42 + h, 8, tint="#1f5a43")
    lines = names.split("|")
    each = (h - .42) / len(lines)
    for k, text in enumerate(lines):
        z = .42 + (len(lines) - 1 - k) * each
        box(m, "paint", (-w / 2, -.02, z + .012), (w / 2, .02, z + each - .006), bevel=.004, hide="lr", tint="#e6e2d6")
        letters.flat(m, "paint", [("#1d3a63", letters.moved(letters.lay(text, "block", fit=(w - .24, each * .52)), 0, z + each / 2))], -.0235)
    low = h
    shape = [(-w / 2, low), (w / 2, low), *[(w / 2 * math.cos(k * math.pi / 10), low + .17 + .24 * math.sin(k * math.pi / 10)) for k in range(11)]]
    plate(m, "paint", shape, .04, y=-.02, tint="#e6e2d6", back=True)
    letters.flat(m, "paint", [("#1f5a43", letters.moved(letters.lay(title, "slab", fit=(w - .3, .13)), 0, low + .2))], -.0235)
    with m.at(0, 0, 0, turn=180):
        for text, k in (("MARKET", 4), ("THIS WAY", 3), ("NO, THIS WAY", 2)):
            letters.flat(m, "paint", [("#1f5a43", letters.moved(letters.lay(text, "slab", fit=(w - .5, each * .6)), 0, .42 + each * (k + .5)))], -.0235)

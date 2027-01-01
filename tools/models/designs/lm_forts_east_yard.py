"""The yard of Fort East Martini: a ring of old brick round the tower, palms, benches, and the people and beasts that a junkman of the island welded together."""
import math

import numpy as np

from parts import animals, furniture_light, gardens, lamps, plants_more, signs
from parts.fittings import loop
from parts.props import prop
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .lm_forts_ground import bald, turf
from .lm_forts_east_plan import BACK, FLOOR, FRONT, LEFT, RIGHT, SIDES, TOWER

RUSTS = ("#b98a72", "#a5745e", "#c29c86", "#8f6a5b", "#7c6a62")


def draw(m):
    ground(m)
    for work, x, y, turn in ((lady, -4.6, 10.3, 192), (rooster, 5.4, 10.2, 250), (grouper, -11.5, 3.4, -80), (rider, -11.5, -5.2, -72), (drunkard, 11.9, 3.6, 75), (pelican, 11.9, -5.0, 104)):
        with m.at(x, y, .05, turn=turn):
            box(m, "concrete", (-.75, -.6, -.3), (.75, .6, .14), .02, hide="b", tint="#bab2a3")
            with m.at(0, 0, .14):
                work(m)
            with m.at(0, .63, .03):
                label(m, work)
    growing(m)
    exhibits(m)
    for x, y, turn in ((-9.35, -1., -90), (9.75, -.8, 90), (2.9, -10.2, 180)):
        furniture_light.bench(m, x, y, .07, 1.6, turn, "#4f6b57")
    animals.cat(m, -6.6, -11.2, .07, 40)


def ground(m):
    """Brick round the tower and to each gallery, thin grass and sand in the corners."""
    yard = [tuple(s.ia) for s in SIDES]
    (x0, y0), (x1, y1) = np.min(yard, 0), np.max(yard, 0)
    a, b, c, d = TOWER[1][0], TOWER[2][1], TOWER[0][0], TOWER[0][1]
    w, bare = 1.7, ((-12.4, 8.9, 1.), (12.6, 8.6, 1.2), (-12., -11.6, 1.3), (11.6, .8, .8))
    turf(m, yard, .03, [([(-12., 11.), (-11.8, -12.)], .4), ([(12.3, 11.), (12.2, -12.4)], .4)], bare, [(a, b, c, d)], dry=.5)
    for q in ((a - w, d, c + w, d + w), (a - w, b - w, c + w, b), (a - w, b, a, d), (c, b, c + w, d), (-1.2, d + w, 1.6, y1), (x0, -1.9, a - w, -.3), (c + w, -1.9, x1, -.3), (-1.2, y0, 1.6, b - w)):
        floor(m, "brickfloor", [(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])], .06, cut=1.5, tint="#a98d82")
    for side in SIDES:
        flags(m, side)
    for x, y, r in bare:
        bald(m, x, y, r, r * .8, .042)
    gardens.tuft(m, "grass", [(*p, .03) for p in around(m, 90)], .18, 2), gardens.tuft(m, "straw", [(*p, .03) for p in around(m, 30)], .24, 2)


def flags(m, side):
    """A row of stones along the foot of one gallery, but not before the breach."""
    n = round(side.inner / 1.3)
    with side.yard(m):
        for j in range(n):
            if side is not BACK or abs((j + .5) / n - .5) >= .23:
                box(m, "stone", (side.inner * j / n + .005 + .42 * (j == 0), -.42, -.1), (side.inner * (j + 1) / n - .005, .02, FLOOR - .01), .01, hide="fb", tint="#a59d92", vary=.1)


def around(m, n):
    """Places in the grass between the path and the galleries."""
    out = []
    while len(out) < n:
        x, y = m.rnd(-14, 14.4), m.rnd(-13.6, 12)
        if not (-10.1 < x < 10.5 and -11.1 < y < 9.5) and not -1.4 < x < 1.8 and not -2.1 < y < -.1:
            out.append((x, y))
    return out


def rubble(m, x, y, r):
    """A heap of fallen brick and lime with weeds in it, in the frame at hand."""
    gardens.stone(m, (x, y, .05), r * .5, plain=True)
    for _ in range(round(46 * r)):
        a, d = m.rnd(0, 6.3), r * m.rnd(.05, 1) ** .7
        z = .1 + max(0, .42 * r * (1 - d / r))
        with m.at(x + d * math.cos(a), y + d * math.sin(a), z, turn=m.rnd(0, 360), tip=m.rnd(-35, 35)):
            s = m.pick([.5, 1, 1, 1.])
            box(m, "redbrick", (-.11 * s, -.052, -.03), (.11 * s, .052, .03), 0, tint=m.pick(["#c9a39b", "#b0857f", "#d9c0b6"]), vary=.15)
    gardens.tuft(m, "weed", [(x + m.rnd(-r, r), y + m.rnd(-r, r), .1) for _ in range(5)], .32, 3)


# the junkman's people ------------------------------------------------------------------------------------------------------------

NAMES = {"lady": ("DONA CALDERA", "BOILER, BEDSPRING"), "rooster": ("REVEILLE", "PLOUGH, SICKLES"), "grouper": ("THE ONE THAT GOT AWAY", "CAR DOORS"), "rider": ("SUNDAY MORNING", "TWO BICYCLES"),
         "drunkard": ("COUSIN ELMO", "KEG, GAS PIPE"), "pelican": ("HARBOUR MASTER", "A BUOY, AN OAR")}


def label(m, work):
    """A tin plate on a short stake before each of them."""
    name, of = NAMES[work.__name__]
    rod(m, "iron", (0, 0, -.1), (0, 0, .42), .014, 5, tint="#2a2625")
    with m.at(0, .03, .46, turn=180, tip=-35):
        signs.lettered(m, [(name, "block", "#2b2b2b", 0, .035, .4, .06), (of, "typed", "#2b2b2b", 0, -.045, .4, .038)], .46, .18, tint="#d9d4c4", thick=.006, back=True)


def steel(m):
    return dict(tint=m.pick(RUSTS), vary=.05)


def limb(m, pts, r=.045, seg=7):
    """Gas pipe through points, a nut at every bend."""
    tube(m, "rust", pts, r, seg, **steel(m))
    for p in pts[1:-1]:
        nut(m, p, r * 1.7)


def nut(m, at, r):
    lathe(m, "rust", [(0, -r * .7), (r, -r * .5), (r, r * .5), (0, r * .7)], *at, seg=6, **steel(m))


def wheel(m, at, r, spokes=10, turn=0., tyre=.022, tint="#6a4f45"):
    """A spoked wheel standing in the x-z plane of its own frame."""
    with m.at(*at, turn=turn):
        t = np.linspace(0, 2 * math.pi, 19)
        loop(m, "rust", [(r * math.cos(a), 0, r * math.sin(a)) for a in t], tyre, 5, tint=tint)
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            rod(m, "rust", (.03 * math.cos(a), 0, .03 * math.sin(a)), (r * math.cos(a), 0, r * math.sin(a)), .006, 3, end="none", tint=tint)
        rod(m, "rust", (0, -.05, 0), (0, .05, 0), .035, 7, tint=tint)


def cog(m, at, r, teeth=10, thick=.04, turn=0., tip=0.):
    """A gear wheel facing out of its frame."""
    a = np.linspace(0, 2 * math.pi, teeth * 4 + 1)[:-1]
    q = np.where(np.arange(teeth * 4) % 4 < 2, r, r * .82)
    with m.at(*at, turn=turn, tip=tip):
        plate(m, "rust", np.stack([q * np.cos(a), q * np.sin(a)], -1), thick, holes=[circle(r * .28, 9)], **steel(m))


def lady(m):
    """A boiler for a skirt, a keg for a waist, pipes for arms that hold a tray of cogs over her head, and springs for hair."""
    lathe(m, "rust", [(.56, 0), (.58, .04), (.56, .08), (.5, .5), (.38, .95), (.3, 1.1), (.0, 1.12)], seg=16, limit=40, tint="#b98a72")
    for z, r in ((.3, .535), (.72, .445)):
        lathe(m, "rust", [(r - .02, 0), (r + .025, .02), (r - .02, .05)], z=z, seg=16, tint="#7c6a62")
        for k in range(14):
            a = 2 * math.pi * k / 14
            nut(m, ((r + .02) * math.cos(a), (r + .02) * math.sin(a), z + .025), .02)
    lathe(m, "rust", [(.24, 0), (.2, .15), (.27, .42), (.24, .52), (.07, .6), (.06, .72)], z=1.1, seg=12, limit=40, tint="#a5745e")
    for s in (-1, 1):
        nut(m, (s * .27, 0, 1.6), .075), limb(m, [(s * .27, 0, 1.6), (s * .6, .05, 1.85), (s * .42, .08, 2.35)], .04)
    lathe(m, "rust", [(0, -.15), (.11, -.1), (.14, 0), (.11, .11), (0, .15)], z=1.95, seg=12, tint="#c29c86")
    for s in (-1, 1):
        rod(m, "chrome", (s * .05, .115, 1.98), (s * .05, .15, 1.98), .026, 8, tint="#c9c9c4")
    box(m, "rust", (-.05, .115, 1.88), (.05, .145, 1.895), 0, tint="#8f3a33")
    for k in range(9):                                                                      # bedsprings
        a = math.pi * (k / 8) + math.pi
        t = np.linspace(0, 1, 13)
        tube(m, "rust", [(.12 * math.cos(a) * (1 + 1.3 * u) + .025 * math.cos(18 * u), .1 * math.sin(a) * (1 + 1.3 * u) + .025 * math.sin(18 * u), 2.02 - .1 * u) for u in t], .007, 3, end="none", tint="#7c6a62")
    lathe(m, "rust", [(0, 0), (.5, .0), (.54, .05), (.5, .05), (.46, .02), (0, .02)], z=2.37, seg=18, tint="#8f6a5b")
    for x, y, r in ((-.2, .1, .17), (.18, -.08, .2), (.05, .22, .12)):
        with m.at(x, y, 2.4, tip=-90):
            cog(m, (0, 0, 0), r)


def rooster(m):
    """A ball of plough iron on reinforcing bar, a tail of seven sickles, a comb cut out of a saw."""
    for s in (-1, 1):
        limb(m, [(s * .16, .02, 0), (s * .14, -.05, .42), (s * .13, .06, 1.12)], .03)
        for a in (-.5, 0, .5, 3.1):
            rod(m, "rust", (s * .16, .02, .02), (s * .16 + .2 * math.sin(a), .02 + .2 * math.cos(a), .015), .016, 4, tint="#7c6a62")
    hoops(m)
    limb(m, [(0, .45, 1.5), (0, .6, 1.75), (0, .62, 2.0)], .1, 9)
    lathe(m, "rust", [(0, -.13), (.1, -.08), (.13, 0), (.1, .09), (0, .13)], 0, .64, 2.08, 10, tint="#c29c86")
    m.put("brass", [(0, .95, 2.04), (-.05, .74, 2.0), (.05, .74, 2.0), (0, .74, 2.12)], [(0, 2, 1), (0, 3, 2), (0, 1, 3)], tint="#c9a04a", vary=.02)
    with m.at(0, .64, 2.16, turn=90):
        plate(m, "gloss", np.array([(-.2, 0), (.16, 0), (.22, .2), (.1, .1), (.06, .28), (-.02, .12), (-.08, .26), (-.13, .1), (-.24, .16)]), .012, tint="#a33a2c")
    for s in (-1, 1):
        rod(m, "chrome", (s * .1, .7, 2.1), (s * .14, .7, 2.1), .025, 8, tint="#d8d2c0")
        for j in range(4):
            with m.at(s * (.38 + .012 * j), -.05 - .1 * j, 1.35 - .06 * j, turn=90):
                plate(m, "rust", np.array([(-.05, -.28), (.06, -.22), (.1, .1), (-.08, .12)]), .01, **steel(m))
    for k in range(7):
        sickle(m, k)


def hoops(m):
    """The rooster's body: hoops with plates between them."""
    t = np.linspace(0, 2 * math.pi, 13)
    around_ = lambda r, y, z: np.stack([r * np.cos(t), np.full(13, y), z + r * np.sin(t)], -1)
    for k, r in enumerate((.2, .32, .38, .37, .3, .2)):
        loop(m, "rust", around_(r, -.42 + .17 * k, 1.1 + .07 * k), .02, 4, tint="#7c6a62")
    rows = np.array([around_(r * .96, -.5 + .17 * k, 1.07 + .07 * k) for k, r in enumerate((.02, .26, .36, .38, .34, .25, .02))])[::-1]
    m.grid("rust", rows, None, rows[..., (0, 2)], tint="#b98a72")


def sickle(m, k):
    """One of the seven blades of his tail, seen from both sides."""
    b, lift, u = math.radians(-36 + 12 * k), .2 + .05 * (3 - abs(k - 3)), np.linspace(0, 1, 7)
    line = np.stack([math.sin(b) * (.1 + .75 * u), -.45 - .75 * u + .25 * u * u - .003 * k, 1.15 + (1.25 + lift) * u - .95 * u ** 3], -1)
    wide = np.array([.05, .09, .1, .1, .08, .05, .005])[:, None] * np.array([[math.cos(b), .0, .15]])
    p = np.stack([line - wide, line + wide])
    m.both("steel", p, None, p[..., (0, 2)], thick=.003, tint=("#9aa09c", "#6f8a86", "#a3745c")[k % 3])


def grouper(m):
    """A fish as long as a man, its scales cut from the doors of one blue and one red car, hung on two posts."""
    for x in (-.45, .45):
        rod(m, "rust", (x, 0, 0), (x, 0, 1.25), .04, 7, tint="#7c6a62")
    skin(m)
    for f, way in zip(FINS, (-1, -1, 1)):
        plate(m, "gloss", np.array(f)[::way], .015, tint="#a8473a")
    for s in (-1, 1):
        with m.at(-.72, s * .17, 1.5, turn=0 if s < 0 else 180):
            cog(m, (0, 0, 0), .1, 9, .03)
            rod(m, "chrome", (0, -.02, 0), (0, -.05, 0), .045, 9, tint="#e4e0d0")
    for y in np.linspace(-.12, .12, 7):                                                     # teeth of nails
        rod(m, "chrome", (-1.03, y, 1.33), (-1.05, y, 1.24), .009, 4, tint="#c9c9c4")


FINS = [(.62, 1.4), (1.1, 1.85), (1.02, 1.38), (1.12, .9), (.62, 1.24)], [(-.5, 1.8), (-.35, 2.15), (-.05, 2.2), (.35, 1.98), (.4, 1.72)], [(-.25, .88), (-.05, .55), (.15, .6), (.1, .9)]


def skin(m):
    """The fish's body of rusty sheet, and the scales on it."""
    u, t = np.linspace(0, 1, 11), np.linspace(0, 2 * math.pi, 15)
    r = .5 * np.sin(math.pi * (u * .86 + .1)) ** .8 * np.array([.003] + [1] * 9 + [.003])
    p = np.stack([np.repeat(-1. + 1.7 * u[:, None], 15, 1), .42 * np.outer(r, np.cos(t)), 1.35 + np.outer(r, np.sin(t))], -1)
    m.grid("rust", p, None, p[..., (0, 2)], tint="#8f6a5b")
    bare = [(k, j) for k in range(11) for j in (3, 10)] + [(k, j) for k in (1, 2) for j in (0, 6, 7, 13)]          # his back, his belly and his face
    for k, j in np.ndindex(9, 14):
        if k and (k, j) not in bare:
            scale(m, p[k, j], p[k + 1, j], p[k + 1, j + 1], p[k, j + 1])


def scale(m, a, b, c, d):
    """A plate over the corners a to d of the fish, standing off it at its front edge."""
    mid = (a + b + c + d) / 4
    out = (mid - (mid[0], 0, 1.35)) * np.array([0, 1.9, 1.])
    out = out / (np.linalg.norm(out) + 1e-9)
    q = np.array([a, b, c, d]) * .98 + mid * .02 + np.outer([.062, .012, .012, .062], out)
    q = q[::-1] if np.cross(q[1] - q[0], q[2] - q[1]) @ out < 0 else q
    m.both("gloss", [[q[0], q[1]], [q[3], q[2]]], under="#8f6a5b", thick=.0008, tint=m.pick(("#4f7d8e", "#4f7d8e", "#a8473a", "#8f6a5b", "#c9c2b0", "#5f8f9a")), vary=.1)


def rider(m):
    """A man of pipe on a bicycle that is all wheel, his scarf a strip of roof tin."""
    for x, r in ((-.5, .34), (.52, .34)):
        wheel(m, (x, 0, r), r, 12)
    limb(m, [(-.5, 0, .34), (-.2, 0, .8), (.35, 0, .82), (.52, 0, .34)], .022, 6), limb(m, [(-.5, 0, .34), (.02, 0, .32), (.35, 0, .82)], .02, 6)
    limb(m, [(.35, 0, .82), (.3, 0, 1.05), (.42, 0, 1.1)], .018, 6), rod(m, "rust", (.42, -.26, 1.1), (.42, .26, 1.1), .018, 6, tint="#7c6a62")
    box(m, "rust", (-.34, -.08, .86), (-.08, .08, .91), .01, tint="#7c6a62")
    cog(m, (.02, -.03, .32), .11, 12, .02)
    for s in (-1, 1):
        limb(m, [(-.2, s * .08, .95), (.15, s * .12, .72 + .1 * s), (.02 + .08 * s, s * .12, .26 + .12 * s)], .035)
        limb(m, [(-.02, s * .16, 1.45), (.2, s * .24, 1.2), (.42, s * .22, 1.12)], .03)
        box(m, "rust", (-.02 + .08 * s, s * .12 - .04, .2 + .12 * s), (.18 + .08 * s, s * .12 + .04, .25 + .12 * s), .01, tint="#7c6a62")
    limb(m, [(-.2, 0, .93), (-.14, 0, 1.2), (0, 0, 1.5)], .1, 10), rod(m, "rust", (-.02, -.18, 1.47), (-.02, .18, 1.47), .05, 8, tint="#a5745e")
    lathe(m, "rust", [(0, -.14), (.1, -.1), (.12, 0), (.12, .08), (.16, .08), (.16, .1), (.1, .13), (0, .15)], .08, 0, 1.72, 12, tint="#c29c86")
    for s in (-1, 1):
        rod(m, "chrome", (.18, s * .045, 1.74), (.215, s * .045, 1.74), .03, 8, tint="#c9c9c4")
    t = np.linspace(0, 1, 9)
    line = np.array([(-.04 - .75 * u, .05 * math.sin(7 * u), 1.58 + .1 * math.sin(9 * u)) for u in t])
    p = np.stack([line - (0, 0, .06), line + (0, 0, .06)])
    m.both("gloss", p, None, p[..., (0, 2)], thick=.003, tint="#b8452f")


def drunkard(m):
    """A beer keg on two crooked pipes, leaning on a lamp post, his hat a ship's screw."""
    lathe(m, "steel", [(.0, 0), (.24, .02), (.27, .06), (.27, .1), (.25, .14), (.27, .32), (.25, .5), (.27, .54), (.27, .58), (.24, .62), (0, .64)], .05, 0, .85, 16, limit=40, tint="#a9aaa4")
    for s in (-1, 1):
        limb(m, [(.05 + s * .13, 0, .9), (.02 + s * .22, .1, .48), (.05 + s * .15, .0, .06)], .045), box(m, "rust", (.05 + s * .15 - .07, -.06, 0), (.05 + s * .15 + .07, .24, .08), .015, tint="#7c6a62")
    limb(m, [(.3, 0, 1.38), (.5, .14, 1.3), (.56, .05, 1.72)], .035), limb(m, [(-.2, 0, 1.38), (-.42, .2, 1.15), (-.25, .38, 1.28)], .035)
    lathe(m, "glass", [(.03, 0), (.035, .12), (.014, .17), (.014, .24)], -.23, .4, 1.26, 9, tint="#5f7a4a", fade=.75)
    rod(m, "rust", (.05, 0, 1.48), (.0, .03, 1.6), .05, 8, tint="#a5745e")
    with m.at(-.02, .04, 1.74, lean=-14):
        lathe(m, "rust", [(0, -.16), (.1, -.13), (.14, -.02), (.13, .1), (0, .13)], seg=12, tint="#b98a72")
        for s in (-1, 1):
            nut(m, (s * .055, .13, .02), .03)
        rod(m, "gloss", (0, .12, -.03), (0, .2, -.045), .03, 8, tint="#b8302f")
        limb(m, [(-.07, .12, -.08), (0, .145, -.1), (.07, .12, -.07)], .01, 4)
        for k in range(3):                                                                 # the screw
            a = 2 * math.pi * k / 3
            t = [(0, .04, .0), (.1, .1, .015), (.28, .1, .03), (.36, .02, .02), (.28, -.08, -.02), (.08, -.06, -.01)]
            q = np.array([(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), .15 + z) for x, y, z in t])
            m.put("brass", q, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], tint="#a98a4c"), m.put("brass", q, [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 5, 4)], tint="#a98a4c")
        rod(m, "brass", (0, 0, .11), (0, 0, .24), .06, 9, tint="#a98a4c")
    rod(m, "iron", (.6, .04, 0), (.6, .04, 2.35), .035, 8, tint="#39413f"), lathe(m, "iron", [(.12, 0), (.1, .1), (.05, .16)], .6, .04, 0, 9, tint="#39413f")
    lathe(m, "iron", [(.02, 0), (.16, .02), (.03, .16)], .6, .04, 2.35, 10, tint="#39413f")


def pelican(m):
    """A harbour buoy with the blades of an oar for a beak, on one leg."""
    limb(m, [(0, 0, 0), (.05, .02, .5), (0, 0, .95)], .05)
    for a in (-.5, 0, .5):
        rod(m, "rust", (0, 0, .03), (.34 * math.sin(a), .34 * math.cos(a), .02), .025, 5, tint="#7c6a62")
    with m.at(0, 0, 1.2, tip=-28):
        lathe(m, "gloss", [(0, -.42), (.2, -.36), (.34, -.14), (.36, .06), (.28, .26), (.12, .42), (0, .44)], seg=16, limit=60, tint="#a8473a")
        lathe(m, "gloss", [(.34, -.061), (.362, -.06), (.372, 0), (.362, .06), (.34, .061)], z=.0, seg=16, tint="#d9d4c4")
    limb(m, [(0, .18, 1.5), (0, .42, 1.62), (0, .36, 1.95), (0, .4, 2.14)], .055, 9)
    lathe(m, "rust", [(0, -.12), (.1, -.06), (.11, .04), (0, .12)], 0, .44, 2.2, 10, tint="#c29c86")
    for lift, w in ((0., .07), (-.07, .06)):
        q = np.array([(-w, .5, 2.2 + lift), (w, .5, 2.2 + lift), (w * .8, .95, 1.98 + lift * 1.6), (0, 1.1, 1.86 + lift), (-w * .8, .95, 1.98 + lift * 1.6)])
        m.put("bare", q, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint="#c9a870"), m.put("bare", q, [(0, 2, 1), (0, 3, 2), (0, 4, 3)], tint="#c9a870")
    for s in (-1, 1):
        nut(m, (s * .1, .5, 2.24), .03)
        for j in range(5):
            x = s * (.34 + .02 * (j % 2))
            q = np.array([(x, .1 - .1 * j, 1.5 - .06 * j), (x, -.02 - .1 * j, 1.52 - .06 * j), (x * 1.05, -.16 - .12 * j, 1.0 - .03 * j), (x * 1.05, -.03 - .1 * j, .95 - .03 * j)])
            m.both("steel", q[[0, 1, 3, 2]].reshape(2, 2, 3), thick=.003, tint=("#8f9a97", "#a3745c")[j % 2])


# what grows, and what the rooms show --------------------------------------------------------------------------------------------

def growing(m):
    for x, y, h in ((-12.7, 10.6, 6.), (12.9, -12.2, 6.8), (-12.9, -12.6, 5.2)):
        plants_more.palm(m, h, (m.rnd(-.6, .6), m.rnd(-.5, .5)), x=x, y=y, z=.03, plain=True)
    plants_more.tree(m, "gumbo", 4.6, 4., 3.6, clear=1.9, x=12.3, y=9.9, z=.03)
    for x, y, kind, w in ((-7.6, 11.6, "ixora", .9), (-8.9, 11.5, "croton", 1.), (8.6, 11.5, "hibiscus", 1.1), (-13.5, .9, "schefflera", 1.), (13.7, 6., "croton", 1.), (13.8, -8.6, "ixora", 1.), (-5.6, -13., "wild", 1.2)):
        plants_more.shrub(m, kind, w, w, x=x, y=y, z=.03)


def exhibits(m):
    """The rooms: the ticket desk, a sponge diver's gear, a cigar maker's table, the island's old fire bell, crates nobody has opened."""
    with FRONT.yard(m, FLOOR):
        mids = [x for x, _ in FRONT.mids(7)]
        with m.at(mids[2], 2.2, 0):                                                          # the desk
            box(m, "varnish", (-1., -.35, 0), (.9, .35, 1.02), .012, hide="b", tint="#6b4630"), box(m, "varnish", (-1.06, -.41, 1.02), (.96, .41, 1.07), .01, tint="#4a2f22")
            with m.at(0, -.36, .62):
                signs.lettered(m, [("TICKETS", "slab", "#f0e2bd", 0, .08, 1.2, .18), ("THE DOLL IS INCLUDED", "hand", "#f0e2bd", 0, -.13, 1.2, .1)], 1.5, .46, tint="#27406b", rim="#f0e2bd")
            lamps.bulb(m, 0, -.2, 2.72, .05, .5)
        with m.at(mids[4], 2.4, 0):
            cases(m)
            lamps.bulb(m, 0, -.2, 2.72, .05, .5)
    with LEFT.yard(m, FLOOR):
        mids = [x for x, _ in LEFT.mids(6)]
        with m.at(mids[1], 2.3, 0):
            diver(m)
            lamps.bulb(m, 0, -.3, 2.72, .05, .45)
        for x, y, t in ((-.6, 2.9, 10), (.5, 3., -15), (-.5, 1.7, 60)):
            prop(m, "crate_wood", mids[3] + x, y, 0, t, light=True)
        prop(m, "barrel", mids[3] + .8, 1.9, 0, 30, light=True)
    with RIGHT.yard(m, FLOOR):
        mids = [x for x, _ in RIGHT.mids(6)]
        with m.at(mids[2], 2.3, 0):
            cases(m)
        for j in (0, 4):
            furniture_light.bench(m, mids[j], 3., 0, 1.6, 180, "#6a4f3c")
        lamps.bulb(m, mids[3], 2.2, 2.72, .05, .4)


def cases(m):
    """Two glass cases with what the sand gave back: shot, bottles, buttons."""
    for x in (-.75, .75):
        box(m, "varnish", (x - .55, -.3, 0), (x + .55, .3, .82), .012, hide="b", tint="#5b3b29")
        for a, b in (((-.53, -.28), (.53, -.28)), ((.53, -.28), (.53, .28)), ((.53, .28), (-.53, .28)), ((-.53, .28), (-.53, -.28))):
            m.quads("glass", [[(x + a[0], a[1], .82), (x + b[0], b[1], .82), (x + b[0], b[1], 1.14), (x + a[0], a[1], 1.14)]], tint="#dfeaea", fade=.07)
        box(m, "varnish", (x - .55, -.3, 1.14), (x + .55, .3, 1.16), 0, tint="#5b3b29")
        m.quads("glass", [[(x - .53, -.28, 1.165), (x + .53, -.28, 1.165), (x + .53, .28, 1.165), (x - .53, .28, 1.165)]], tint="#dfeaea", fade=.1)
        m.quads("canvas", [[(x - .52, -.27, .826), (x + .52, -.27, .826), (x + .52, .27, .826), (x - .52, .27, .826)]], tint="#7a2a2e")
        for _ in range(5):
            u, v = x + m.rnd(-.42, .42), m.rnd(-.16, .16)
            if m.chance(.5):
                lathe(m, "iron", [(0, -.05), (.05, 0), (0, .05)], u, v, .88, 8, limit=90, tint="#3a3532")
            else:
                lathe(m, "gloss", [(.03, 0), (.032, .1), (.012, .15), (.012, .19)], u, v, .83, 8, tint=m.pick(["#5f7a4a", "#7a5a3a", "#6fa0a0"]))


def diver(m):
    """A sponge diver's suit on a stand: copper helmet with three windows, canvas, lead boots."""
    box(m, "varnish", (-.5, -.4, 0), (.5, .4, .12), .01, hide="b", tint="#5b3b29")
    for s in (-1, 1):
        beam(m, "canvas", (s * .13, 0, .2), (s * .12, 0, .95), .2, .22, bevel=.05, tint="#a89c7e"), box(m, "iron", (s * .13 - .09, -.22, .12), (s * .13 + .09, .12, .24), .02, tint="#4a4642")
        beam(m, "canvas", (s * .25, 0, 1.42), (s * .38, -.05, .95), .15, .15, bevel=.04, tint="#a89c7e")
    lathe(m, "canvas", [(.25, 0), (.27, .2), (.29, .45), (.2, .62), (0, .64)], z=.88, seg=14, tint="#a89c7e")
    lathe(m, "brass", [(.31, 0), (.3, .06), (.2, .12), (.17, .14), (.21, .22), (.225, .33), (.18, .47), (.08, .54), (0, .55)], z=1.42, seg=18, limit=40, tint="#a9663e")
    for a in (-90, -165, -15):
        with m.at(.2 * math.cos(math.radians(a)), .2 * math.sin(math.radians(a)), 1.74, turn=a + 90):
            lathe_ = [(.085, 0), (.095, .02), (.085, .045), (.07, .045), (.07, .018)]
            with m.at(0, 0, 0, tip=90):
                lathe(m, "brass", lathe_, seg=12, tint="#b98a4c"), lathe(m, "dark", [(.07, .02), (0, .02)], seg=12)

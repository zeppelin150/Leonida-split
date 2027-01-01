"""The Liberator: a bronze man in a frock coat on a plinth of stone. He points out to sea, whence the ships that were to help him never came, and holds his hat in his
other hand; a gull has been sitting in it since March.
"""
import math

import numpy as np

from parts import birds, cloth, crests, fittings, gardens, wear
from parts.bodies import limb, outside
from parts.mouldings import moulding
from parts.orders import pedestal
from shop.colour import tint
from shop.kept import kept
from shop.letters import flat, lay, moved
from shop.mesh import unit
from shop.solids import beam, box, lathe, rod, sweep, tube

from . import sol_state_sculpt as clay, sol_state_things as things
from .sol_state_sculpt import ball, block, chain, cut, flip, join, stick
from .sol_state_shell import IRON, box_of, gilt

SIZE, FOOT, LINK = 1.66, 4.28, .0135          # how much larger than life he is, where he stands, and how thick the chain round him
TORSO = dict(body=limb([(0, 0, .9), (0, 0, 1.0), (0, .005, 1.1), (0, .0, 1.25), (0, -.01, 1.38), (0, -.02, 1.47), (0, -.02, 1.53)], (.15, .16, .148, .168, .186, .15, .07), (.115, .118, .108, .124, .125, .085, .06), up=(0, 1., 0)))
RIGHT, LEFT = ((.17, -.02, 1.455), (.33, .06, 1.565), (.43, .285, 1.72)), ((-.175, -.03, 1.45), (-.315, -.1, 1.215), (-.325, .1, 1.06))
LEGS = (((.095, 0, .93), (.13, .125, .51), (.155, .075, .1)), ((-.095, 0, .93), (-.115, .04, .5), (-.125, -.03, .1)))


# the man ----------------------------------------------------------------------------------------------------------------------------

def _legs(q):
    """Breeches with creases at the knee, boots with turned-down tops."""
    d = None
    for hip, knee, ankle in LEGS:
        hip, knee, ankle = map(np.array, (hip, knee, ankle))
        crease = .004 * np.sin(q[:, 2] * 95 + 14 * q[:, 0]) * np.exp(-((q[:, 2] - .58) / .09) ** 2)
        one = chain(q, (hip, (hip + knee) / 2 + (0, .012, 0), knee), (.098, .084, .066), .03) + crease
        shin = ankle + (knee - ankle) * .62
        boot = chain(q, (knee - (0, 0, .07), shin - (0, .016, 0), ankle + (0, 0, .06), ankle), (.067, .071, .052, .05), .02)
        boot = join(.003, boot, cut(chain(q, (knee - (0, .004, .1), knee - (0, .004, .035)), (.076, .083)), block(q, knee + (-.2, -.2, -.035), knee + (.2, .2, .2)), .006))
        toe = ankle + (.035 * np.sign(ankle[0]), .185, -.062)
        sole = np.maximum(join(.02, chain(q, (ankle + (0, -.035, -.05), ankle + (0, .07, -.05), toe), (.045, .048, .037), .02), boot), .012 - q[:, 2])
        heel = block(q, (ankle[0] - .036, ankle[1] - .075, 0), (ankle[0] + .036, ankle[1] - .005, .03), .006)
        one = join(.003, one, sole, heel, stick(q, (*(ankle[:2] + (0, .03)), .01), (*toe[:2], .01), .05, .04) + 1e3 * (q[:, 2] > .024) * (q[:, 2] - .024))
        d = one if d is None else join(.02, d, one)
    return d


def _opening(q):
    """How far a point lies beside the gap down the front of the coat, which widens below the waist, more on the side of the forward leg."""
    z = q[:, 2]
    half = np.interp(z, (.4, .8, 1.0, 1.08, 1.2, 1.4, 1.5), (.24, .16, .085, .05, .052, .045, .035))
    mid = np.interp(z, (.4, 1.0, 1.2), (.05, .015, 0))
    return np.where(q[:, 1] > -.03, np.abs(q[:, 0] - mid) - half, 9.)


def _skirts(q):
    """From the waist to the knees: deep folds that open downwards, blown back and a little to his left."""
    t = np.clip((1.07 - q[:, 2]) / .6, 0, 1.15)
    x, y = q[:, 0] + .05 * t * t, q[:, 1] + .02 + .1 * t ** 1.4
    a = np.arctan2(y, x)
    wave = np.cos(9 * a + 2.2 * np.sin(2.3 * a) + 1.4 * t) + .45 * np.cos(15 * a - 2 * t + 1) - 1.6 * np.exp(-((a + np.pi / 2) / .12) ** 2)
    rx, ry = .168 + .115 * t, .132 + .12 * t
    r = np.hypot(x / rx, y / ry)
    far = (r - 1) * np.minimum(rx, ry) * 1.05 - .021 * t ** .8 * wave
    hem = .475 + .02 * np.cos(3 * a + .6) + .035 * np.sin(a)
    return np.maximum(np.maximum(np.abs(far) - .011, (hem - q[:, 2]) * .8), q[:, 2] - 1.075)


def _sleeve(q, arm, folds):
    """A sleeve with its creases gathered at the elbow, and a deep cuff turned back over it."""
    a, b, c = map(np.array, arm)
    along = np.clip(np.linalg.norm(q - b, axis=1) / .16, 0, 1)
    crease = .0055 * np.sin((q @ (c - a) / np.linalg.norm(c - a)) * folds + 9 * q[:, 0]) * (1 - along) ** .6
    way = (c - b) / np.linalg.norm(c - b)
    cuff = np.maximum(stick(q, c - way * .1, c + way * .03, .056, .062), np.maximum((q - c) @ way - .008, -((q - c) @ way) - .088))
    return join(.003, chain(q, (a, (a + b) / 2, b, c - way * .02), (.076, .066, .058, .045), .02) + crease, cuff)


def _coat(q):
    body = outside(TORSO, .01, None)(q)
    gap = _opening(q)
    lapel = .011 * np.clip(1 - np.abs(gap - .03) / .034, 0, 1) ** .4 * (q[:, 2] > 1.13) * (q[:, 1] > 0)
    shell = np.maximum(body - .02 - lapel, 1.02 - q[:, 2])
    drag = .005 * np.sin(38 * q[:, 2] + 26 * q[:, 0]) * np.exp(-((q[:, 2] - 1.12) / .07) ** 2)          # pulled in at the waist
    coat = join(.022, join(.045, shell + drag, _sleeve(q, RIGHT, 88), _sleeve(q, LEFT, 80)), _skirts(q))
    coat = np.maximum(coat, .0 - gap)
    flaps = [cut(ball(flip(q, s), (.178, .035, .985), (.03, .07, .034)), block(flip(q, s), (0, -.3, .99), (.4, .3, 1.2)), .004) for s in (1, -1)]
    collar = np.maximum(np.maximum(np.abs(np.hypot(q[:, 0], q[:, 1] + .028) - .078 - .22 * (q[:, 2] - 1.5)) - .009, np.abs(q[:, 2] - 1.525) - .045), .055 - np.hypot(q[:, 0], q[:, 1] - .07))
    return join(.004, coat, *flaps, collar)


def _vest(q):
    """What shows in the gap: a waistcoat, its two points, and a neckcloth wound high and tied in front."""
    body = outside(TORSO, .01, None)(q)
    points = np.maximum(body - .007, .965 + .7 * np.abs(np.abs(q[:, 0] - .005) - .032) - q[:, 2])
    knot = join(.008, chain(q, ((-.05, .035, 1.535), (0, .07, 1.515), (.05, .035, 1.535)), (.022, .026, .022)), ball(q, (0, .085, 1.5), (.02, .016, .017)),
                chain(q, ((0, .088, 1.49), (-.018, .108, 1.44), (-.02, .118, 1.39)), (.012, .02, .014)), chain(q, ((0, .088, 1.49), (.02, .106, 1.45), (.027, .116, 1.41)), (.012, .018, .012)))
    return join(.004, np.maximum(points, q[:, 2] - 1.5), knot + .003 * np.sin(150 * q[:, 0] + 40 * q[:, 2]), stick(q, (0, -.03, 1.47), (0, -.02, 1.57), .06, .057))


SKULL, WIDE = np.array((0, -.02, .034)), np.array((.084, .099, .093))


def _hairline(q):
    """How low the hair comes: high over the brow with a point in the middle, down before the ears, low on the neck."""
    x = np.abs(q[:, 0])
    return np.interp(q[:, 1], (-.09, -.035, -.002, .012, .03, .05, .08), (-.085, -.07, -.03, .03, .062, .078, .083)) - .011 * np.exp(-(x / .016) ** 2) + .008 * np.exp(-((x - .038) / .014) ** 2)


def _hair(q):
    """Hair combed back off the brow in long locks and brushed over the collar, a parting on his left. The locks run from front to back; what one sees of them is
    the furrows between."""
    v = q - (0, .0, -.05)          # the locks run in circles about a place under the ears, where no hair is left to show it
    across, back = np.arctan2(v[:, 0], np.hypot(v[:, 1], v[:, 2])) * 1.25, np.arctan2(-v[:, 1], v[:, 2])
    quiff = .011 * np.exp(-((back + .42) / .25) ** 2) * np.exp(-((across - .12) / .5) ** 2)
    d = join(.02, ball(q, SKULL, WIDE), ball(q, (0, -.082, -.038), (.066, .034, .05)), ball(np.abs(q * (1, 0, 0)) + q * (0, 1, 1), (.062, -.02, .042), (.021, .046, .03)))
    lock = across * 8.5 + .55 * np.sin(2.6 * back + 2 * across) + .3 * np.sin(5 * back)
    furrow = 1 - np.abs(np.sin(lock)) ** .55
    fine = 1 - np.abs(np.sin(3 * lock + 1.1 * np.sin(4 * back)))
    parting = np.exp(-((across + .42) / .045) ** 2) * (back < .5)
    d = d - quiff + .0105 * furrow + .0024 * fine + .006 * parting
    return np.maximum(d, (_hairline(q) - q[:, 2]) * .75)


def _head(q):
    """Clean about the chin, with whiskers down to the jaw, so that the planes of the face stay to be seen from the square."""
    a = np.abs(q * (1, 0, 0)) + q * (0, 1, 1)
    hairs = .0016 * np.sin(300 * q[:, 1] + 120 * q[:, 2])
    whiskers = chain(a, ((.069, .012, .03), (.066, .02, -.02), (.058, .03, -.055), (.046, .045, -.074)), (.007, .0105, .0105, .004), .004) + hairs
    return join(.003, clay.face(q), _hair(q), whiskers)


def _pointing(q):
    c, b = np.array(RIGHT[2]), np.array(RIGHT[1])
    return clay.hand(clay.turned(q, c + (c - b) * .1, c - b + (0, .02, -.02), (-.25, -.35, 1)), (.0, .12, .2, .3), .8)


def _holding(q):
    c, b = np.array(LEFT[2]), np.array(LEFT[1])
    return clay.hand(clay.turned(q, c + (c - b) * .08, (-.12, 1, -.25), (.75, -.1, .7)), (.42, .46, .5, .55), .1)


PIECES = dict(legs=(_legs, (-.3, -.25, -.018), (.3, .36, 1.05), .009, 2400), coat=(_coat, (-.52, -.42, .4), (.56, .42, 1.84), .0088, 5200), vest=(_vest, (-.16, -.1, .9), (.16, .2, 1.62), .007, 1500),
              head=(_head, (-.13, -.16, -.19), (.13, .15, .16), .0033, 5400), pointing=(_pointing, (.3, .2, 1.6), (.66, .62, 2.0), .0038, 1180), holding=(_holding, (-.5, .0, .85), (-.2, .36, 1.2), .0038, 1000))


def _made(name, cast):
    far, low, high, step, count = PIECES[name]
    return clay.skin(far, low, high, step, count, clay.gulls if name == "head" else clay.bronze)


def man(m):
    """19,000 triangles of him."""
    for name in PIECES:
        with m.at(0, .012, 1.682, turn=-14, tip=7) if name == "head" else m.at():
            clay.put(m, "iron", kept(_made, name, clay.CAST))
    _sword(m), _buttons(m)
    with m.at(-.455, .285, .985, tip=-6, lean=7):
        _hat(m)


def _sword(m):
    """A straight sword in its scabbard, hung low on his left and lifting the coat, and two straps."""
    a, b = np.array((-.19, .06, 1.0)), np.array((-.3, -.52, .5))
    look = dict(tint="#5d7d68")
    way = (b - a) / np.linalg.norm(b - a)
    beam(m, "iron", a, b, .018, .036, bevel=.005, cut=.2, taper=.6, tint="#64907f"), beam(m, "iron", b - way * .05, b + way * .012, .022, .032, bevel=.004, tint="#8a8a52")
    rod(m, "iron", a, a - way * .02, .026, 10, **look), rod(m, "iron", a - way * .02, a - way * .13, .0125, 8, tint="#3f3a2c")
    with m.facing(a - way * .145, (1, 0, 0), np.cross(way, (1, 0, 0))):
        lathe(m, "iron", [(0, -.02), (.016, -.012), (.019, 0), (.012, .016), (0, .019)], seg=8, limit=70, **look)
    tube(m, "iron", [a - way * .012 + (.0, -.028, -.02), a - way * .05 + (0, .03, .035), a - way * .1 + (0, .028, .03), a - way * .142], .005, 5, **look)
    for s in (.1, .3):
        tube(m, "iron", [a + way * s, a + way * s + (.05, .02, .09 + .1 * s), (-.15, -.02 - .2 * s, 1.03)], .006, 4, tint="#47604f")


def _buttons(m):
    """Two rows on the coat and one on the waistcoat."""
    from parts.bodies import bead
    far, vest = lambda q: _coat(q), lambda q: _vest(q)
    for k in range(5):
        for s in (-1, 1):
            bead(m, far, (s * (.082 + .004 * k), .3, 1.15 + .055 * k), (0, -1, 0), .0095, .0095, ("#a9ab74", "#5f7a5c"), stuff="iron")
    for k in range(6):
        bead(m, vest, (.0, .3, 1.02 + .05 * k), (0, -1, 0), .007, .007, ("#8fb59d", "#4c6b58"), stuff="iron")


def _hat(m):
    """A planter's hat, upside down, its brim curled; twigs and weed in it, two eggs, and the owner."""
    brim = lambda a: .019 * math.cos(2 * a)
    ring = np.linspace(0, math.tau, 25)
    rows = [(.0, -.115, 0), (.07, -.115, 0), (.088, -.1, 0), (.094, -.012, 0), (.1, 0, .2), (.13, .002, .7), (.158, .01, 1.)]
    net = np.array([[(r * math.cos(a), 1.12 * r * math.sin(a), z + w * brim(a)) for a in ring] for r, z, w in rows])
    shade = np.array([[tint("#6a9c8a") * (.75 + .25 * math.sin(5 * a + 9 * r)) for a in ring] for r, *_ in rows]).reshape(-1, 3)
    m.both("iron", net, tint=shade, thick=.006, under="#5c8a79")
    tube(m, "iron", net[-1] - (0, 0, .003), .0095, 5, end="none", tint="#5d8f7c")
    for _ in range(24):
        a, r, t = m.rnd(0, 6.28), m.rnd(.05, .1), m.rnd(-.9, .9)
        p = np.array((r * math.cos(a), r * math.sin(a), m.rnd(-.015, .03)))
        rod(m, "bare", p, p + .075 * np.array((-math.sin(a + t), math.cos(a + t), m.rnd(-.15, .25))), .0035, 3, tint=m.pick(("#b89a66", "#8f7a52", "#6e6a45")))
    for x, y in ((.055, -.02), (.04, .03)):
        lathe(m, "smooth", [(0, -.016), (.012, -.011), (.016, 0), (.011, .014), (0, .021)], x, y, .022, 8, limit=90, tint="#c9c3a4")
    with m.at(-.012, 0, -.015, turn=60, size=.56):
        birds.gull(m)


# what he stands on ------------------------------------------------------------------------------------------------------------------------

def plinth(m):
    """Three steps, a die with a moulded foot and cap, his word in front, bronze pictures at the sides, the bill at the back."""
    stone = "#ddd5c1"
    for k, (half, z0, z1) in enumerate(((2.5, -.4, 0.02), (2., -.2, .3), (1.5, .2, .6))):
        for a, b in zip(*(lambda c: (c, c[1:]))(np.array((-1, -.36, .3, 1)) * half)):
            for lo, hi in ((-half, 0), (0, half)):
                box(m, "stone", (a + .002, lo + .002, z0), (b - .002, hi - .002, z1), .025, hide="b", cut=1., tint=stone, vary=.06)
    box(m, "stone", (-1.16, -1.16, .6), (1.16, 1.16, .86), .03, hide="b", tint=stone)
    pedestal(m, 0, 0, .86, 3.92, 1.9, out=.12, base=.34, cap=.3, panel=False, tint=stone)
    moulding(m, box_of(-.95, -.95, .95, .95), "string", 3.3, .16, .07, True, tint=stone)
    box(m, "stone", (-.8, -.8, 3.9), (.8, .8, 4.2), .03, hide="b", tint=stone), box(m, "iron", (-.56, -.56, 4.2), (.56, .56, FOOT + .002), .012, hide="b", tint="#4f7f6c")
    ring = box_of(-.95, -.95, .95, .95)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        with m.along(a, b):
            wear.band(m, "streaks", 0, 1.9, 3.3, 1.9, .8), wear.band(m, "splash", 0, 1.9, 1.2, .5, .6)
            wear.band(m, "streaks", .3, 1.6, 3.3, 1.6, .9, tint="#4f8f78")
    _plaques(m)


def _plaques(m):
    for turn in (90, -90, 0, 180):
        with m.at(turn=turn), m.at(0, -.95, 0):
            box(m, "iron", (-.66, -.035, 1.72), (.66, 0, 2.98), .01, hide="f", tint="#56735f")
            for x in (-.6, .6):
                for z in (1.78, 2.92):
                    lathe_bolt(m, x, z)
    with m.at(turn=180), m.at(0, -.985, 0):
        gilt(m, "LIBERTAD", .185, 0, 2.5, 0, "#d2a23c", deep=.025)
        flat(m, "gloss", [("#c9b27a", moved(lay("O CASI|1838", "roman", fit=(.8, .36), fine=.06), 0, 2.08))], -.003)
    with m.at(turn=0), m.at(0, -.985, 0):
        flat(m, "gloss", [("#e6d49a", moved(lay("ERIGIDO POR|SUSCRIPCION POPULAR|1884|PAGADO EN 1931", "roman", fit=(1.1, .95), fine=.09), 0, 2.35))], -.003)
    for turn, picture in ((90, "ship"), (-90, "palm")):
        with m.at(turn=turn), m.at(0, -.985, 0):
            crests.relief(m, picture, 0, 2.35, .98, tint="#6f9a84", high=.035)


def lathe_bolt(m, x, z):
    with m.at(x, -.035, z, tip=90):
        lathe(m, "iron", [(.03, 0), (.025, .012), (0, .018)], seg=8, tint="#7d9a84")


def round_about(m):
    """Iron posts and a chain that children swing on, one length of it unhooked; a new wreath and an old one; two lamps; what the gulls leave."""
    spots = [(2.22, 2.22), (-2.22, 2.22), (-2.22, -2.22), (2.22, -2.22), (-2.22, 0), (2.22, 0), (0, -2.22)]
    for x, y in spots:
        lathe(m, "iron", [(.13, 0), (.13, .07), (.085, .1), (.06, .16), (.055, .66), (.085, .7), (.085, .74), (.05, .78), (.075, .85), (.055, .93), (0, .96)], x, y, .02, 10, limit=40, tint=IRON)
    for a, b in ((1, 4), (4, 2), (2, 6), (6, 3), (3, 5)):
        fittings.chain(m, (*spots[a], .66), (*spots[b], .66), .2, LINK)
    fittings.chain(m, (*spots[5], .66), (2.28, .55, .06), .0, LINK), fittings.chain(m, (2.28, .55, .06), (2.2, 1.5, .05), 0., LINK)
    with m.at(.62, 1.37, .6, turn=180, tip=-9):          # they stand on the step and lean on the foot of the stone
        wreath(m, .42, "#35623b", "#a8352b"), cloth.tail(m, .02, -.1, .2, .17, .3, 1, "#cf6a54", "#2b3f63")
    with m.at(-.72, 1.36, .6, turn=176, tip=-9):
        wreath(m, .34, "#8a6b3c", "#6b4a30")
    for x in (-1.75, 1.75):
        with m.at(x, 1.78, .3, turn=-math.copysign(38, x)):
            things.uplight(m, .26, -58)
        with m.at(x * .5, 1.07, 3.92, turn=-math.copysign(34, x)):          # the town's own idea, for his birthday: two more on the ledge, or he would stand in the dark
            things.uplight(m, .24, -64)
    for x, y, z, w in ((.27, .4, 4.285, .3), (-.38, .05, 4.285, .26), (-.67, .3, 4.205, .2), (1.3, .9, .605, .5), (-1.1, 1.2, .605, .35), (-.9, 1.8, .305, .4)):
        wear.splat(m, x, y, z, w, w * .7)
    with m.at(0, .955, 0, turn=180):
        for x, h in ((-.42, .7), (.55, .5), (.62, .9)):
            wear.runs(m, x, 3.9, .1, h, -.03)
    with m.at(1.9, -2.1, .02):
        gardens.tuft(m, "weed", ((0, 0, 0), (-.5, .05, 0), (.25, .2, 0)), .2)


def wreath(m, r, leaf, berry):
    """Leaves on a ring of straw, its flat back of cardboard, which one sees from behind the plinth."""
    ring = [(r * math.sin(a), r + .1 + r * -math.cos(a)) for a in np.linspace(.15, math.tau - .15, 19)]
    rims = [np.array([(x * k, -.088, r + .1 + (z - r - .1) * k) for x, z in ring]) for k in (1 + .075 / r, 1 - .075 / r)]
    m.both("leaves", np.stack(rims), uv=np.stack([p[:, [0, 2]] for p in rims]), thick=.003, tint=leaf)
    sweep(m, "leaves", [(-.045, -.04), (.045, -.04), (.045, .04), (-.045, .04)], [(x, -.045, z) for x, z in ring], smooth=True, caps="all", tint=leaf)
    for k in range(3):
        line = [(x * (.9 + .1 * k) + .004 * k, r + .1 + (z - r - .1) * (.9 + .1 * k)) for x, z in ring]
        crests.leaves(m, line, -.09 - .012 * k, .135, .12, leaf, berry if k == 1 else None)
        undersides(m, line, -.09 - .012 * k, .135, .12, leaf)


def undersides(m, line, y, wide, step, leaf):
    """The backs of the leaves that crests.leaves lays along a line, where they stand out over the ring."""
    p = np.asarray(fittings.spaced(line, step), float)
    way = unit(np.gradient(p, axis=0))
    side = np.stack([-way[:, 1], way[:, 0]], -1)
    for s in (-1, 1):
        foot, tip = p - way * step * .42 + side * s * wide * .06, p + way * step * .4 + side * s * wide * .46
        mid, across = foot * .45 + tip * .55, unit(tip - foot) @ np.array([[0, 1], [-1, 0]]) * wide * .17
        m.quads("gloss", np.stack([np.stack([q[:, 0], np.full(len(q), y - d), q[:, 1]], -1) for q, d in ((foot, .004), (mid + across, .004), (tip, .008), (mid - across, .004))], 1), tint=leaf)


def draw(m):
    plinth(m), round_about(m)
    with m.at(0, 0, FOOT, size=SIZE):
        man(m)
    with m.at(.37 * SIZE, .1 * SIZE, FOOT + 1.625 * SIZE, turn=150):
        birds.gull(m)




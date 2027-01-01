"""The ammunition store: a Spanish powder house that the boss's people buried. Earth and turf on its sides, old coral round its door, a wall of concrete in front.
It has the only good lawn in the fortress and, next to the door, everything that should not be there."""
import math

import numpy as np

from parts import animals, fittings, gardens, military, props, steel_more
from parts.wear import band, stain
from shop.colour import tint as light
from shop.letters import flat, lay, moved
from shop.mesh import net_normals
from shop.solids import beam, box, lathe, panel, rod, tube

from . import fights_round as rounds
from . import fortress_walls as w
from . import fortress_yard as yard

FRONT, TURF = 3.4, 3.2          # the face of the front wall, and where the earth behind it begins
DOOR = (3.9, 0., 6.1, 2.2)      # in the wall's own frame, x from 0 to 10


def store(m):
    m.under = "spallraw"
    earth(m)
    with m.along((5, FRONT), (-5, FRONT)):
        wall(m)
        portal(m)
        blast_door(m)
        signs(m)
    dangerous(m)
    smoker(m)
    above(m)


# earth --------------------------------------------------------------------------------------------------------

def height(x, y):
    """How high the earth lies: level on the roof, down to the ground on three sides, its edges rounded by rain."""
    a, b = np.clip((5. - np.abs(x)) / 1.45, 0, 1), np.clip((y + 4.) / 1.25, 0, 1)
    s = 1 - np.hypot(1 - a, 1 - b)
    lumps = .07 * np.sin(x * 2.1 + y * 1.3) + .05 * np.sin(y * 3.1 - x) + .04 * np.sin(x * 4.7)
    return np.maximum(3.02 * s, -.12) - .12 + lumps * np.clip(s * 3, 0, 1)


def earth(m):
    """Turf in one skin, greener where the water runs to, worn to the soil where the guards cut across it."""
    xs = np.array([-5., -4.7, -4.35, -4., -3.7, -3.4, *np.linspace(-2.9, 2.9, 11), 3.4, 3.7, 4., 4.35, 4.7, 5.])
    ys = np.array([-4., -3.75, -3.45, -3.1, -2.8, -2.4, *np.linspace(-1.9, 2.7, 9), TURF])
    u, v = np.meshgrid(xs, ys)
    p = np.stack([u, v, height(u, v)], -1)
    dry = .5 + .3 * np.sin(u * .9 + 1.4) * np.sin(v * 1.1 + .4) + .2 * np.sin(u * 2.3 + v * 1.7) + m.dice.uniform(-.12, .12, u.shape)
    track = np.exp(-((u - path(v)) / .42) ** 2)
    green, straw, bare = (light(c) for c in ("#5f7a3c", "#98985a", "#94844c"))
    tint = green + (straw - green) * (np.clip(dry, 0, 1) ** 1.2)[..., None]
    tint = tint + (bare - tint) * (track * .95)[..., None]
    m.grid("mown", p, uv=np.stack([u, v * 1.15], -1), tint=tint.reshape(-1, 3))
    worn = .85 * track
    for x, y, wide in ((-3.1, .6, .9), (4.3, -.9, .5), (-4.35, 1.5, .45), (-1.5, -3.2, .5)):
        worn = np.maximum(worn, .72 * np.exp(-((u - x) ** 2 + (v - y) ** 2) / wide))
    worn += .1 * np.sin(u * 3.7 + v * 2.9) + m.dice.uniform(-.08, .08, u.shape)
    n = net_normals(p)
    m.grid("spallraw", p + n * .008, n, np.stack([u, v * 1.15], -1), tint="#94724e", fade=np.clip(worn + .08, 0, .74).ravel())          # earth showing through, ragged at its rim
    unmown(m)
    with m.along((-5, -4), (5, -4)):
        gardens.weeds(m, 10., .5)
    for s in (-1, 1):
        for y, r in ((-2.9, .2), (-1.2, .15), (1.1, .22), (2.4, .14)):
            gardens.stone(m, (s * (4.9 - r * .5), y, .04), r, "coral", "#c9c2b6")


def path(y):
    """Where the guards cut across, whatever the board says."""
    return .55 * np.sin(y * .9) + 2.3


def unmown(m):
    """What grows out of a lawn that nobody cuts: long grass where the dew runs to, dry stalks on the sunny edge, a fringe hanging over the coping."""
    def strew(kind, many, size, area, **look):
        x, y = (m.dice.uniform(*area[k:k + 2], many) for k in (0, 2))
        ok = (np.abs(x - path(y)) > .5) & ((np.abs(x) > .95) | (y > -2.5))
        gardens.tuft(m, kind, np.stack([x, y, height(x, y) - .02], -1)[ok], size, **look)
    strew("grass", 90, .28, (-4.9, 4.9, -3.9, 3.1), ways=3), strew("straw", 130, .3, (-4.9, 4.9, -3.9, 3.1), ways=3), strew("tuft", 80, .24, (-4.9, 4.9, -3.9, 3.1), ways=3)
    strew("oats", 14, .62, (-4.8, -2.6, -3.6, 2.8), ways=3, lean=.3), strew("weed", 12, .26, (-4.6, 4.6, -3.6, 2.8), ways=3)
    edge = [x for x in np.arange(-3.5, 3.55, .24) if abs(x - path(TURF)) > .5]
    gardens.tuft(m, "grass", [(x, TURF - .03, 2.93) for x in edge[::2]], .34, ways=3, lean=.9), gardens.tuft(m, "straw", [(x, TURF - .03, 2.95) for x in edge[1::2]], .32, ways=3, lean=.9)


# front --------------------------------------------------------------------------------------------------------

def wall(m):
    """The front: cast concrete stepping down with the earth on both sides, an old coral foot, a coping with grass hanging over it."""
    top = [(0, .55), (1.35, 3.1), (8.65, 3.1), (10, .55)]
    panel(m, "form", [(0, 0), (10, 0), *top[::-1]], [DOOR], 0, .7, tint=w.CAST)
    panel(m, "form", [(1.2, 2.5), (8.8, 2.5), (8.65, 3.1), (1.35, 3.1)], (), .22, 1., True, tint="#b9b2a4")
    for s in (0, 1):
        x0, x1 = ((0, 1.35), (8.65, 10))[s]
        panel(m, "form", [(x0, .0), (x1, 0), (x1, (3.1, .55)[s]), (x0, (.55, 3.1)[s])], (), .24, 1., True, tint="#b9b2a4")
    panel(m, "form", [(0, -1.), (10, -1.), (10, 0), (0, 0)], (), 0, 2., tint="#b9b2a4")
    for a, b in zip(top, top[1:]):
        beam(m, "concrete", (a[0], .13, a[1]), (b[0], .13, b[1]), .42, .14, (0, 0, 1) if a[1] == b[1] else None, .015, end="flat", tint="#c9c1b2")
    for x, s in ((0, -1), (10, 1)):
        box(m, "form", (x - .09 if s > 0 else x, -.05, -1.), (x if s > 0 else x + .09, .34, .58), .015, hide="b", tint=w.CAST)
    for a, b in ((.12, 3.62), (6.38, 9.88)):
        with m.at(a, 0, 0):
            w.coral(m, [(0, -.02), (b - a, -.02)], .62, -.12, size=(.42, .28))
            box(m, "form", (0, -.07, .5), (b - a, .0, .56), .012, hide="f", tint="#c9c1b2")
    w.ties(m, 10, .6, 3.0, 0, [DOOR, (3.3, 0, 6.7, 2.8), (-.5, 1.6, 1.25, 4), (8.75, 1.6, 10.5, 4), (0, .0, .9, 1.2), (9.1, 0, 10, 1.2)], rusty=.6)
    band(m, "streaks", 1.4, 8.6, 3.04, 1.4, .8, 0, [DOOR]), band(m, "splash", .1, 9.9, .55, .5, .6, 0, [DOOR])
    w.raw(m, 1.5, 3.3, .7, 2.9, 0, .5), w.raw(m, 6.7, 8.5, .7, 2.9, 0, .4)
    w.stencil(m, "POLVORIN", 2.35, 2.05, (1.75, .36), w.BLACK, fade=.97), w.stencil(m, "C-4", 7.75, 2.1, (1., .5), w.BLACK, fade=.97)


def portal(m):
    """What is left of the powder house: jambs and lintel of cut coral, with the year on the middle stone."""
    for x in (DOOR[0] - .36, DOOR[2]):
        z = 0.
        for k, h in enumerate((.5, .34, .46, .36, .54)):
            out = .1 if k % 2 else .16
            box(m, "coral", (x if x > 5 else x - (out - .1) * 2, -out, z + .004), (x + .36 + (out - .1) * 2 * (x > 5), .24, z + h - .006), .018, cut=.5, hide="b" if not k else "", tint=m.pick(("#e6dfd2", "#d2cabb", "#c4bdb0")), vary=.06)
            z += h
    cuts = (DOOR[0] - .42, 4.3, 4.74, 5.26, 5.7, DOOR[2] + .42)
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        key = k == 2
        box(m, "coral", (a + .004, -.24 if key else -.16, 2.2 - .0), (b - .004, .24, 2.62 + .1 * key), .02, cut=.5, tint=("#e6dfd2", "#cfc7b8", "#ece6da")[k % 3], vary=.05)
    flat(m, "iron", [("#55483a", moved(lay("1742", "slab", fit=(.4, .15)), 5., 2.56))], -.2415)
    panel(m, "cement", [(DOOR[0], 0), (DOOR[2], 0), (DOOR[2], 2.45), (DOOR[0], 2.45)], (), .22, 1., tint="#6f6a62")
    box(m, "cement", (DOOR[0] - .5, -1.0, -.6), (DOOR[2] + .5, .3, .03), .02, hide="fb", tint="#c2bbad"), stain(m, "oil", 5.2, -.5, 1., .7, .6, .03, flat=True)


def blast_door(m):
    """Two leaves of ship's plate on hinges as thick as an arm, a wheel that draws the bolts, a chain with a padlock in case the wheel forgets."""
    x0, _, x1, z1 = DOOR
    for s, a, b in ((-1, x0 + .03, 4.985), (1, 5.015, x1 - .03)):
        box(m, "steel", (a, .0, .05), (b, .1, z1 - .03), .012, cut=.5, tint="#62705f")
        for z in (.09, .74, 1.42, z1 - .08):
            beam(m, "steel", (a, -.012, z), (b, -.012, z), .07, .03, (0, 0, 1), .004, tint="#62705f")
        for x in (a + .045, b - .045):
            beam(m, "steel", (x, -.012, .05), (x, -.012, z1 - .03), .07, .03, (1, 0, 0), .004, tint="#62705f")
        hung(m, a if s < 0 else b, s)
        w.rusty(m, a + .09, b - .09, .1, .72, .6, -.001), w.rusty(m, a + .09, b - .09, 1.46, 2.1, .3, -.001), band(m, "streaks", a, b, z1 - .05, 1.1, .5, -.0005)
    wheel(m)


def hung(m, hinge, s):
    """The two straps of a leaf and the pins they turn on."""
    for z in (.42, 1.75):
        beam(m, "iron", (hinge, -.03, z), (hinge - s * .75, -.03, z), .13, .03, (0, 0, 1), .005, tint="#4c4a44"), rod(m, "iron", (hinge, -.05, z - .13), (hinge, -.05, z + .13), .05, 10, tint="#4c4a44")
        fittings.bolts(m, [(hinge - s * d, -.046, z + e) for d in (.16, .4, .64) for e in (-.035, .035)], (0, -1, 0), .014)


def wheel(m):
    """What draws the bolts, and the chain."""
    with m.at(5.34, -.05, 1.08):
        rod(m, "iron", (0, .06, 0), (0, -.07, 0), .035, 10, tint="#4c4a44")
        ring = [(.2 * math.cos(t), -.06, .2 * math.sin(t)) for t in np.linspace(0, math.tau, 19)[:-1]]
        fittings.loop(m, "steel", ring, .015, 6, tint=w.RED)
        for k in range(0, 18, 6):
            rod(m, "steel", (0, -.06, 0), ring[k], .011, 6, tint=w.RED)
    for z in (1.02, 1.14):
        fittings.loop(m, "iron", [(4.9 + .035 * math.cos(t), -.06 + .035 * math.sin(t), z) for t in np.linspace(0, math.tau, 9)[:-1]], .009, 5)
    fittings.chain(m, (4.9, -.07, 1.02), (5.14, -.07, 1.04), .16, .008, "iron", "#77786f"), box(m, "brass", (4.98, -.1, .78), (5.06, -.065, .87), .008, tint="#b08c3e")


def signs(m):
    """The yellow board over the door, a flame, and the one rule that matters here."""
    box(m, "steel", (3.45, -.3, 2.74), (6.55, -.27, 3.02), .004, tint=w.YELLOW), flat(m, "gloss", [(w.BLACK, moved(lay("PELIGRO EXPLOSIVOS", "block", fit=(2.3, .16)), 5., 2.88))], -.3015)
    for s in (-1, 1):
        flat(m, "gloss", [(w.BLACK, [[np.array([(a, 2.755), (a + .09, 2.755), (a + .19, 3.005), (a + .1, 3.005)])] for a in ((3.47, 3.67) if s < 0 else (6.13, 6.33))])], -.3015)
        box(m, "iron", (5 + s * 1.2 - .02, -.27, 2.8), (5 + s * 1.2 + .02, .02, 2.84), .003)
    w.rusty(m, 3.5, 6.5, 2.75, 3.0, .15, -.3)
    with m.at(3.02, -.02, 1.45):
        box(m, "steel", (-.24, -.015, -.3), (.24, 0, .3), .004, tint="#e6e1d2")
        ring = np.stack([np.cos(np.linspace(0, math.tau, 25)[:-1]), np.sin(np.linspace(0, math.tau, 25)[:-1])], -1)
        bar = np.array([(-.02, -.17), (.02, -.17), (.02, .17), (-.02, .17)])
        turned = bar @ np.array([(.7071, .7071), (-.7071, .7071)])
        flat(m, "gloss", [(w.BLACK, [[np.array([(-.12, .06), (.07, .06), (.07, .1), (-.12, .1)])]]), ("#c98a4a", [[np.array([(.078, .06), (.12, .06), (.12, .1), (.078, .1)])]]),
                          (w.RED, [[ring * .19 + (0, .08), (ring * .155 + (0, .08))[::-1]], [turned + (0, .08)]]), (w.BLACK, moved(lay("NO FUMAR|(MAS)", "block", fit=(.36, .13), fine=.06), 0, -.2))], -.0165)
    w.lamp(m, 6.95, 2.55), w.lamp(m, 1.75, 2.72)
    w.cable(m, [(1.75, -.02, 2.97), (1.75, -.02, 3.0), (6.95, -.02, 3.0), (6.95, -.02, 2.8)]), w.cable(m, [(6.95, -.02, 3.0), (8.5, -.02, 3.0), (8.5, -.02, .6), (9.7, -.02, .6)])


# what stands about --------------------------------------------------------------------------------------------

def dangerous(m):
    """Petrol in red drums beside the explosives, crates nobody signed for, sandbags between the two, in case."""
    for k in range(7):
        x, y = -3.1 + k % 4 * .66, 4.1 + .62 * (k // 4)
        with m.at(x + m.rnd(-.03, .03), y + m.rnd(-.03, .03), 0, turn=m.rnd(0, 360)):
            rounds.drum(m, 0, 0, 0, ("#7d3a33", "#8c5246", "#733630", "#84463a")[k * 3 % 4], "lid", .6, seg=18)
            lathe(m, "steel", [(.2965, .36), (.2965, .53)], seg=18, tint=("#c9bfa6", "#b8ad93")[k % 2])
            yard.grime_round(m, .2985, .88), yard.rust_round(m, .2975, .88, .7)
    drip_tray(m, -1.0, 4.85)
    military.crates(m, 2, 1, 2, 2.25, 4.38, 0, 0, open=True, tins=2, plain=False)
    props.prop(m, "handtruck", 3.62, 4.25, 0, 200, light=True), props.prop(m, "jerrycan", -3.72, 4.15, 0, 75, light=True)
    military.sandbag_wall(m, [(1.02, 3.95), (1.02, 4.75)], .62)
    for s in (-1, 1):
        cannon(m, s * 4.62, 3.85, s)


def drip_tray(m, x, y):
    """A hand pump in an open tray, which somebody left dripping."""
    with m.at(x, y, 0, turn=14):
        box(m, "rust", (-.3, -.2, 0), (.3, .2, .02), .003), stain(m, "oil", .1, .1, 1.1, .8, .8, .004, flat=True)
        for a, b in (((-.3, -.2), (.3, -.2)), ((.3, -.2), (.3, .2)), ((.3, .2), (-.3, .2)), ((-.3, .2), (-.3, -.2))):
            beam(m, "rust", (*a, .04), (*b, .04), .012, .08, None, 0)
        tube(m, "rubber", [(.0, 0, .05), (.25, .12, .06), (.4, -.1, .03), (.15, -.45, .03), (-.3, -.35, .03), (-.5, -.1, .2)], .014, 6, tint="#2b2a28")


def cannon(m, x, y, s):
    """One of the fort's old guns, buried muzzle up at the corner to keep lorries off the wall, as harbours do. It serves as an ashtray."""
    with m.at(x, y, 0, tip=3 * s, lean=5 * s):
        lathe(m, "iron", [(.25, -.3), (.235, .1), (.255, .11), (.255, .17), (.23, .18), (.215, .4), (.235, .41), (.235, .46), (.205, .47), (.185, .72), (.2, .73), (.2, .77), (.18, .78), (.165, .96), (.185, 1.03), (.215, 1.1), (.215, 1.13), (.19, 1.15),
                          (.1, 1.15), (.092, 1.05), (0, 1.05)], seg=18, limit=35, tint="#4b4843")
        rod(m, "iron", (-.31, 0, .3), (.31, 0, .3), .055, 10, tint="#4b4843"), lathe(m, "sand", [(.095, 1.07), (0, 1.09)], seg=12)
        rounds._rust(m, .222, .7, .8, 18)
        for k in range(5):
            a, r = m.rnd(0, 6.2), m.rnd(.01, .07)
            rod(m, "gloss", (r * math.cos(a), r * math.sin(a), 1.06), (r * math.cos(a) + .01, r * math.sin(a), 1.11), .005, 5, tint="#e6d9bd")


def smoker(m):
    """Under the sign: a chair, a tin of ends, a radio. He is only gone for a light."""
    props.prop(m, "stool_white", 1.62, 3.8, 0, 20, light=True)
    with m.at(1.36, 3.72, 0):
        lathe(m, "steel", [(.06, 0), (.06, .15), (.055, .15), (.055, .11), (0, .11)], seg=12, limit=40, tint="#c9b27a")
    for _ in range(9):
        a, b = m.rnd(1.25, 1.95), m.rnd(3.95, 4.1)
        rod(m, "gloss", (a, b, .006), (a + m.rnd(-.03, .03), b + .02, .006), .005, 4, tint="#e6d9bd")


def above(m):
    """Vents, a rod against lightning, a board to keep off the grass and the one who never could read it."""
    for x, y in ((-2.1, .6), (.9, -1.2)):
        with m.at(x, y, float(height(x, y))):
            lathe(m, "steel", [(.13, -.1), (.13, .5), (.302, .521), (.31, .56), (.26, .66), (.1, .72), (0, .73)], seg=16, limit=40, tint="#7f8a7c")
            box(m, "cement", (-.24, -.24, -.15), (.24, .24, .08), .02, tint="#bdb6a8")
    with m.at(-1.66, 2.3, float(height(-1.66, 2.3)) - .02):          # a rod against lightning; its strap goes down beside the door
        rod(m, "zinc", (0, 0, 0), (0, 0, 1.3), .018, 7), rod(m, "brass", (0, 0, 1.3), (0, 0, 1.6), .01, 6)
        tube(m, "brass", [(0, .02, .1), (0, .7, .12), (0, 1.06, .26), (0, 1.16, .2), (0, 1.16, .02), (0, 1.13, -.1), (0, 1.125, -2.85)], .009, 5)
    with m.at(1.25, 2.75, float(height(1.25, 2.75)), turn=4):
        for s in (-.3, .3):
            beam(m, "bare", (s, -.02, -.1), (s, -.02, .75), .05, .04, (0, 1, 0), 0)
        with m.at(0, 0, .6, turn=180):
            box(m, "paint", (-.42, -.03, -.17), (.42, -.01, .17), .003, tint="#dfe4d2"), flat(m, "gloss", [("#38583a", lay("NO PISAR|EL CESPED", "block", fit=(.66, .25), fine=.06))], -.0315)
    animals.iguana(m, -1.1, 2.2, float(height(-1.1, 2.2)) + .01, 200)
    hatch(m)
    with m.at(-3.0, -1.2, float(height(-3.0, -1.2)), turn=30):
        props.prop(m, "ball", 0, 0, 0, 0, light=True)


def hatch(m):
    """The way out at the back, which the plans call an exit and the padlock does not."""
    box(m, "form", (-.72, -3.92, -.6), (.72, -2.6, 1.62), .02, hide="b", tint=w.CAST), box(m, "concrete", (-.84, -4.04, 1.62), (.84, -2.6, 1.74), .02, tint="#c9c1b2")
    for s in (-1, 1):
        w.coral(m, [(s * .74, -3.1), (s * .74, -3.95), (s * 1.5, -3.95)][::s], .5, -.1, size=(.34, .25), plain=True)
        a, b = sorted((s * .7, s * 1.54))
        box(m, "stone", (a, -3.99, .395), (b, -3.5, .47), .02, tint="#bdb29a", vary=.06)
        a, b = sorted((s * 1.49, s * 1.535))
        box(m, "stone", (a, -3.985, -.2), (b, -3.3, .4), .01, tint="#a99e88")
    with m.along((-.72, -3.92), (.72, -3.92)):
        steel_more.steel_door(m, .72, .04, .86, 1.45, 0, "#62705f", "#4c4a44", sign=False)
        band(m, "streaks", .02, 1.42, 1.62, .7, .7), band(m, "splash", .02, 1.42, 0, .5, .6), w.stencil(m, "SALIDA|(NO)", .72, .95, (.6, .3), w.CREAM, -.055, fade=.95)

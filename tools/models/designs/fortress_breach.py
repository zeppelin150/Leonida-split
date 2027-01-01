"""The stretch of wall that a storm brought down with a palm tree. They mean to see to it: the sign says when, three times over. Until then there is wire, tin, three
courses of new block that somebody began, and a ladder with planks on it from one end of the wall walk to the other.

Drawn in the wall's own frame: x from 0 to 12 as one sees it from outside, y into the yard, the face at y = 0. One gets through in the middle, between 5 and 6.9.
"""
import math

import numpy as np

from parts import fittings, gardens, household, lamps, plants_more, props, ruins, steel, steel_more, yard_fences
from parts.wear import band, stain
from shop.colour import tint as light
from shop.letters import flat, lay, moved
from shop.solids import beam, box, rod, tube

from . import fights_round as rounds
from . import fortress_walls as w

THICK, TOP, WALK, BACK = .6, 4.3, 2.9, 2.8          # the wall, and the ledge behind it that the guards walk on
CREST = ((0, TOP), (2.45, TOP), (2.75, 3.4), (3.45, 2.85), (3.75, 1.5), (4.3, .5), (5.4, .24), (7.2, .24), (8.05, .6), (8.35, 1.8), (8.7, 2.45), (9.35, 2.75), (9.6, TOP), (12, TOP))


def breach(m):
    with m.along((6, 1.4), (-6, 1.4)):
        standing(m)
        for x0, x1, s in ((0, 2.4, 1), (9.7, 12, -1)):
            walk(m, x0, x1, s)
        fallen(m)
        trunk(m)
        closed(m)
        mending(m)
        bridge(m)
        green(m)
        watch(m)


# the wall -----------------------------------------------------------------------------------------------------

def standing(m):
    """What still stands: old stone inside, the concrete jacket broken off round it, its bars bent over the edge."""
    ruins.ruin(m, CREST, THICK, .34, .55, "form", w.CAST, "coral", "#d6d0c6", age=.5)
    for x, s in ((.003, 1), (11.997, -1)):          # its ends from within: through the gap one looks along between the two jackets
        m.quads("coral", [[(x, .03, 0), (x, THICK - .03, 0), (x, THICK - .03, TOP - .06), (x, .03, TOP - .06)][::s]], tint="#5b564e")
    for x0, x1 in ((.02, 4.02), (8.2, 11.98)):
        foot(m, x0, x1)
    for x0, x1, ragged in ((0, 2.3, 1), (9.75, 12, 0)):
        box(m, "concrete", (x0, -.12, TOP), (x1, THICK + .1, TOP + .2), .02, cut=.6, tint="#c6bfb1")
        for k in range(2):
            a = (x1 + .0, x1 + .22 - .1 * k) if ragged else (x0 - .2 + .1 * k, x0)
            box(m, "concrete", (a[0], -.1 + .42 * k, TOP + .004), (a[1], .26 + .4 * k, TOP + .185), .03, tint="#b8b0a1")
    w.ties(m, 2.3, 1.1, TOP, 0., rusty=.5)
    with m.at(9.9):
        w.ties(m, 2.1, 1.1, TOP, 0., rusty=.7)
    w.stencil(m, "17", 1.1, 2.9, (.9, .7), w.BLACK, fade=.95), w.stencil(m, "18", 10.95, 2.9, (.9, .7), w.BLACK, fade=.95)
    w.wire(m, (.1, .3), (2.2, .3), TOP + .18, r=.27), w.wire(m, (9.8, .3), (11.9, .3), TOP + .18, r=.27)
    for x in (.8, 10.2, 11.4):
        stain(m, "rustwide", x, TOP - .02, .5, 1.7, .5)
    torn(m)


def torn(m):
    """The bars of the jacket, standing out of both broken edges."""
    edges = [(2.78, 3.95), (2.78, 3.6), (3.3, 3.05), (3.66, 2.6), (3.8, 2.1), (3.9, 1.6)]
    w.bars(m, [(x - .1, y, z) for x, z in edges for y in (.1, .48)], (1, 0, -.25), (.3, .75), .5)
    edges = [(9.5, 3.9), (9.45, 3.5), (9.3, 2.95), (8.6, 2.55), (8.4, 2.0), (8.25, 1.4)]
    w.bars(m, [(x + .1, y, z) for x, z in edges for y in (.1, .48)], (-1, 0, -.25), (.3, .75), .5)


def foot(m, x0, x1):
    """The sloping foot of the old wall, which the concrete was set on."""
    with m.at(0, -.17, 0, tip=-9.5):
        w.coral(m, [(x0, 0), (x1, 0)], 1.2, -.22)
        box(m, "coral", (x0 + .01, .03, -1.9), (x1 - .01, .3, -.2), 0, hide="ftb")
        for x in (x0 - .012, x1 - .05):          # squared stones at both ends, or one looks in behind the others
            for k, tint in enumerate(("#b0a58d", "#cdc3ac", "#bdb198")):
                box(m, "stone", (x, -.056, -.22 + .395 * k), (x + .062, .25, .165 + .395 * k), .014, hide="f", tint=tint, vary=.06)
        for x in np.arange(x0, x1 - .1, .62):
            box(m, "stone", (x + .008, -.05, .96), (min(x + .612, x1), .25, 1.07), .02, hide="f", tint=("#c2b79f", "#b0a58d", "#cdc3ac")[int(x * 7) % 3], vary=.06)
        band(m, "splash", x0 + .05, x1 - .05, -.1, .7, .75, -.0)


def walk(m, x0, x1, s):
    """The ledge the guards walk on, its broken end in strips with the bars out, a pier under it, a rail that ends in the air."""
    for k, (a, b) in enumerate(((.6, 1.3), (1.3, 2.1), (2.1, BACK))):
        out = (.42, .12, .3)[k] * s
        box(m, "form", (min(x0, x0 + min(out, 0)), a, WALK - .22), (max(x1, x1 + max(out, 0)), b, WALK), .012, cut=.7, tint=("#d8d1c2", "#cfc8b8", "#dbd4c6")[k], hide="k" if not k else "")
        end = (x1 if s > 0 else x0) + out - .03 * s
        w.bars(m, [(end, y, WALK - .12) for y in np.arange(a + .15, b, .28)], (s, 0, -.12), (.2, .6), .45)
    x = (x0 + x1) / 2
    w.coral(m, [(x + .24, BACK - .1), (x + .24, BACK - .56), (x - .24, BACK - .56), (x - .24, BACK - .1)][::-1], WALK - .22 + .2, -.2, closed=True, size=(.3, .25))
    box(m, "coral", (x - .22, BACK - .54, -2.), (x + .22, BACK - .12, -.15), 0, hide="t")
    for z in (.5, 1.):
        far, end = (x0 + .03, x1 - .05) if s > 0 else (x1 - .03, x0 + .05)
        tube(m, "steel", [(far, BACK - .06, WALK + z), (end, BACK - .06, WALK + z), (end + s * .3, BACK - .02, WALK + z - .1), (end + s * .5, BACK + .1, WALK + z - .36)], .02, 7, tint="#a98c3c")
    for p in (x0 + .1, (x0 + x1) / 2, x1 - .12):
        rod(m, "steel", (p, BACK - .06, WALK), (p, BACK - .06, WALK + 1.), .02, 7, tint="#a98c3c")


# what came down -----------------------------------------------------------------------------------------------

def fallen(m):
    """Blocks of old stone, slabs of the jacket with their bars, low enough in the middle to climb over."""
    ruins.rubble(m, 4.55, -.5, -.02, 1.15, .5, 9, .46, "coral", "#d2ccc2", "coral")
    ruins.rubble(m, 7.65, -.3, -.02, 1.2, .5, 9, .5, "coral", "#d2ccc2", "coral")
    ruins.rubble(m, 6.1, .6, -.04, 1.5, .34, 8, .36, "coral", "#c9c3b9", "coral")
    for x, y, z, size, turn, tip, lean in ((4.15, -1.05, .22, (1.1, .8, .16), 24, 24, 9), (7.3, -1.0, .12, (.9, 1.1, .16), -32, -9, 14), (8.0, 1.3, .2, (1.2, .8, .17), 12, 18, -20),
                                           (5.1, 1.7, .05, (.8, .6, .17), 50, 4, 8)):
        with m.at(x, y, z, turn=turn, tip=tip, lean=lean):
            a, b, c = (v / 2 for v in size)
            box(m, "form", (-a, -b, -c), (a, b, c), .02, tint=w.CAST, vary=.08)
            box(m, "coral", (-a + .06, -b + .08, c - .01), (a - .1, b - .05, c + .07), .03, tint="#c2bcb2")
            w.bars(m, [(a - .02, y_, -c * .2) for y_ in (-b * .6, 0, b * .6)], (1, 0, .2), (.15, .45), .6)
            w.bars(m, [(-a + .02, y_, -c * .2) for y_ in (-b * .3, b * .5)], (-1, 0, .1), (.15, .35), .6)
    stain(m, "mud", 6., -.9, 1.5, 2.0, .6, .0, flat=True)


def trunk(m):
    """The palm that did it, still leaning in the notch it made. They sawed off its head, which was as far as the saw went."""
    foot, head = np.array((5.35, -1.2, .1)), np.array((3.0, .42, 3.68))
    cut = bark(m, foot, head)          # it grew with a bend, so it doesn't end quite where it was going
    roots(m, foot)
    way = (head - foot) / np.linalg.norm(head - foot)
    rod(m, "bare", cut - way * .01, cut + way * .012, .128, 12, tint="#dcc59c")
    for k in range(3):
        fittings.loop(m, "bare", [cut + way * .013 + .036 * (k + .6) * (np.cos(t) * np.array([0, 1, 0]) + np.sin(t) * np.cross(way, (0, 1, 0))) for t in np.linspace(0, math.tau, 11)[:-1]], .003, 4, tint="#a9875a")
    rope = foot + (head - foot) * .78
    tube(m, "rope", [rope + (0, -.15, .02), rope + (.1, 0, .22), rope + (0, .18, .1), (3.1, .7, 2.5), (2.9, 1.0, 2.95)], .012, 5)
    crown(m)


def bark(m, foot, head):
    """A coconut palm's bark: one scar above another where its leaves fell, each a lip that goes half round and then slips, grey where the sun was, dark in between.
    Gives the middle of its upper end."""
    run, rings = np.linalg.norm(head - foot), 36
    way = (head - foot) / run
    side = np.cross(way, (0, 0, 1.)) / np.linalg.norm(np.cross(way, (0, 0, 1.)))
    up, a = np.cross(side, way), np.linspace(0, math.tau, 13)
    steps = np.sort(np.clip(np.linspace(0, 1, rings) + m.dice.uniform(-.006, .006, rings), 0, 1))
    steps[0], steps[-1] = 0, 1
    net, paint, tilt = [], [], m.dice.uniform(0, math.tau, rings)
    for k, t in enumerate(steps):
        lip = .016 * np.cos(a - tilt[k])[:, None] * way if 0 < k < rings - 1 else 0 * a[:, None] * way
        for wide, tone in (((1.075, .98), (.97, .5)) if k else ((1., .5),)):
            r = (.128 + .034 * (1 - t) + .13 * max(0, 1 - t / .16) ** 2) * wide * (1 + .02 * np.sin(a * 3 + k))
            middle = foot + (head - foot) * t + (0, 0, .15 * math.sin(math.pi * t)) + .05 * math.sin(t * 7) * side
            net.append(middle + lip + r[:, None] * (np.cos(a)[:, None] * side + np.sin(a)[:, None] * up)), paint.append(np.full((13, 3), tone * m.rnd(.86, 1.)) * light("#c9beae"))
    net = np.array(net)
    m.grid("palmbark", net[:, ::-1], None, np.stack(np.broadcast_arrays(np.linspace(0, run, len(net))[:, None], np.linspace(0, .85, 13)[None]), -1), tint=np.array(paint).reshape(-1, 3))
    return middle


def crown(m):
    """The head of the palm where it rolled to, brown by now, with the nuts nobody bothered to pick up; a few leaves hang on the broken edge above."""
    with m.at(1.75, -1.15, .22, tip=66, lean=-24):
        tube(m, "bare", [(0, 0, -.42), (0, 0, -.1), (0, 0, .12)], [.12, .13, .07], 9, tint="#8f7c62")
        for k in range(14):
            a = math.tau * k / 14 + m.rnd(-.2, .2)
            up, old = math.cos(a - math.pi / 2), k % 5 != 2          # those on the upper side have gone limp and fallen back over the rest
            plants_more.feather(m, (.07 * math.cos(a), .07 * math.sin(a), .05), (math.cos(a), math.sin(a), .25 + .9 * max(up, 0)), m.rnd(1., 1.5) - .25 * max(up, 0), .55, .7 + 1.9 * max(up, 0), .6,
                                "dryfrond" if old else "frond", m.rnd(.75, 1.), light("#c9a878") if old else light("#c9a55a"))
    for x, y, r in ((2.5, -1.15, .11), (2.72, -1.45, .1), (1.1, -1.75, .105)):
        gardens.stone(m, (x, y, r * .8), r, "bare", "#8a6f4e")
    for x, y, z, way, long in ((3.0, .1, 3.55, (-.5, -.7, .3), 1.3), (3.2, .0, 3.3, (.3, -.8, .25), 1.1)):
        plants_more.feather(m, (x, y, z), way, long, .5, 1.9, .9, "dryfrond", .9, light("#c9a878"))


def roots(m, at):
    """The plate of roots it tore out of the ground, with the soil still in it."""
    way = np.array((2.35, -1.62, -3.4)) / 4.44
    side = np.cross(way, (0, 0, 1.))
    side /= np.linalg.norm(side)
    up = np.cross(side, way)
    with m.facing(at - way * .05, side, up):
        for k in range(7):
            a = math.tau * k / 6
            gardens.stone(m, (.2 * math.cos(a) * (k < 6), .2 * math.sin(a) * (k < 6), -.02 - .05 * (k % 2)), m.rnd(.2, .29), "soil", "#a08a6c")
        for k in range(44):
            a, far, lift = math.tau * k / 44 + m.rnd(-.1, .1), m.rnd(.3, .6), m.rnd(-.22, .2)
            c, n = math.cos(a), math.sin(a)
            tube(m, "bare", [(c * .2, n * .2, .0), (c * .38, n * .38, lift * .3 + .03), (c * (far * .6 + .2), n * (far * .6 + .2), lift), (c * (far + .05) - n * .12, n * (far + .05) + c * .12, lift - .16)], [.02, .016, .011, .004], 4,
                 tint=("#9c8567", "#7a6650", "#b8a585")[k % 3])


# what they did about it ---------------------------------------------------------------------------------------

def closed(m):
    """Chain link from one side and tin from the other, a strand or two between them. Lower down somebody has been through often enough to bend it."""
    posts = ((3.95, 2.3, 0), (4.95, 2.15, 4), (6.95, 2.0, -5), (8.2, 2.2, 0))
    for x, h, lean in posts:
        with m.at(x, .3, 0, lean=lean):
            steel.bar(m, (0, 0, -.3), (0, 0, h), "l", .05, .05, .006, (0, 1, 0), tint="#7a5f4c")
    s, t = np.meshgrid(np.linspace(0, 1, 8), np.linspace(1, 0, 6))
    curl = np.clip((s - .55) / .45, 0, 1) ** 2 * (1 - t) ** 1.2
    net = np.stack([3.95 + 1.1 * s - .25 * curl, .27 - .05 * np.sin(5 * s + 3 * t) - .75 * curl, .18 + 1.9 * t + .5 * curl], -1)
    m.grid("mesh", net, None, np.stack([s * 1.2, t * 2.0], -1), tint="#8d8375")
    for edge, r in ((net[0], .006), (net[:, -1], .006), (net[3], .004)):
        tube(m, "iron", edge, r, 4, tint="#7a5f4c")
    fence = [(x, .27, z) for x, z in ((3.95, 2.1), (4.95 + .15, 2.1), (6.8, 1.98), (8.2, 2.12))]
    yard_fences.barbed(m, fence), yard_fences.barbed(m, [(5.05, .27, 1.62), (5.5, .1, .95), (5.55, -.3, .5)]), yard_fences.barbed(m, [(6.85, .27, 1.5), (6.62, .2, .9), (6.7, -.25, .42)])
    tin(m)
    notice(m)
    lamps.hurricane(m, 7.4, .02, 1.78, 20, "red", hung=True)
    for x, y, rows in ((3.9, 1.05, (3, 2, 1)), (7.25, 1.0, (4, 3, 3))):
        at = [(x + .51 * (k + .25 * r), y, .165 * r) for r, n in enumerate(rows) for k in range(n)]
        rounds.bags(m, at, [m.rnd(-7, 7) for _ in at], much=1)


def tin(m):
    """Two roofing sheets on battens, one rusted through and one newer."""
    with m.at(0, .22, 0):
        steel_more.sheeting(m, 6.88, 8.35, .28, 1.74, "wave", y=0, tint="#9b6a4c", stuff="seam", age=.95, dents=.8, back="flat")
        steel_more.sheeting(m, 7.45, 8.5, .5, 2.12, "wave", y=.07, tint="#7f8f92", stuff="seam", age=.9, dents=.8)
        for x, lo, hi, y in ((6.89, .27, 1.75, .01), (8.34, .27, 1.75, .01), (7.46, .49, 2.13, .08), (8.49, .49, 2.13, .08)):
            beam(m, "dock", (x, y - .022, lo), (x, y - .022, hi), .06, .1, (0, 1, 0), .004)
        for a, b, y, z in ((6.86, 8.37, -.002, 1.764), (7.43, 8.52, .068, 2.144)):
            beam(m, "dock", (a, y - .01, z), (b, y - .01, z), .1, .045, (0, 0, 1), .004, tint="#cfc3ad")


def notice(m):
    """EN OBRAS, and the day it will be done: two months struck out, and then one that is always true."""
    with m.at(7.62, .1, 1.02, lean=-3):
        box(m, "paint", (-.52, -.02, -.36), (.52, 0, .36), .004, tint="#dfd5b6")
        band(m, "streaks", -.5, .5, .34, .4, .5, -.02)
        ink = "#28323a"
        flat(m, "gloss", [(w.RED, moved(lay("EN OBRAS", "heavy", fit=(.9, .17)), 0, .22)), (ink, moved(lay("terminado en:", "plain", .055, fine=.1), -.2, .06)),
                          (ink, moved(lay("MARZO", "marker", .085, fine=.08), -.26, -.06)), (ink, moved(lay("JULIO", "marker", .085, fine=.08), .2, -.05)), (w.RED, moved(lay("MAÑANA", "marker", .14, fine=.06), 0, -.23))], -.0225)
        for x, z in ((-.26, -.06), (.2, -.05)):
            beam(m, "gloss", (x - .17, -.0235, z - .03), (x + .17, -.0235, z + .025), .002, .016, (0, 0, 1), 0, tint=w.RED)


def mending(m):
    """A beginning: new block on a bed of mortar, a line stretched for the next course, cement gone hard in its sacks, a trowel standing in the bucket."""
    with m.at(3.72, .12, .38):
        for r, n in ((0, 3), (1, 2), (2, 1)):
            for k in range(n):
                x = .2 * (r % 2) + .405 * k
                box(m, "cinder", (x, 0, .205 * r), (x + .395, .2, .205 * r + .195), .006, tint="#d5d2cc", vary=.06)
                box(m, "cement", (x, .012, .205 * r + .194), (x + .4, .188, .205 * r + .206), .002, tint="#c9c4ba")
        tube(m, "rope", [(.0, -.02, .64), (1.3, -.02, .62)], .003, 4, tint="#d9a33a")
    for k, (x, y, z, turn) in enumerate(((8.9, 1.45, 0, 8), (8.95, 1.5, .15, 14), (9.4, 1.95, 0, 75))):
        props.prop(m, "sack_cement", x, y, z, turn, light=True)
    household.pail(m, 8.35, 1.95, 0, 40, "#d8d2c2", full="#9a958a")
    beam(m, "iron", (8.33, 1.94, .3), (8.27, 1.9, .5), .05, .006, None, 0, tint="#6a6862"), rod(m, "varnish", (8.27, 1.9, .5), (8.235, 1.875, .6), .014, 6)
    props.prop(m, "spade", 9.25, .78, 0, 0, light=True, tip=10)


def bridge(m):
    """Nobody waits for the builders: two ladders lashed end to end from ledge to ledge, planks on them, a rope at the height of a hand."""
    a, b, y = 2.45, 9.55, 1.75
    z = lambda x: WALK + .03 - .2 * (1 - ((x - 6) / 3.6) ** 2)
    xs = np.linspace(a, b, 12)
    for s in (-.2, .2):
        for p, q in zip(xs, xs[1:]):
            beam(m, "steel", (p, y + s, z(p)), (q, y + s, z(q)), .03, .075, None, 0, end="none" if p != xs[0] else "flat", tint="#c9cccb")
    for x in np.arange(a + .15, b, .3):
        rod(m, "steel", (x, y - .2, z(x)), (x, y + .2, z(x)), .014, 6, end="none", tint="#c9cccb")
    for k, (p, q) in enumerate(((2.15, 4.9), (4.55, 7.3), (7.1, 9.95))):
        for s in (-.115, .12):
            lift = .065 + .035 * (k % 2)
            mid = (p + q) / 2
            pts = [(p, y + s, z(max(p, a)) + lift), (mid, y + s + m.rnd(-.02, .02), z(mid) + lift), (q, y + s, z(min(q, b)) + lift)]
            for u, v in zip(pts, pts[1:]):
                beam(m, "dock", u, v, .21, .035, None, .004, vary=.1, tint=("#e8decb", None, "#cfc3ad")[k])
    for x in (4.72, 7.2):
        fittings.loop(m, "rope", [(x, y - .25, z(x) - .06), (x, y + .25, z(x) - .06), (x, y + .25, z(x) + .12), (x, y - .25, z(x) + .12)], .012, 5)
    tube(m, "rope", fittings.hang((2.35, 2.35, WALK + 1.), (9.7, 2.35, WALK + 1.), .28, 14), .011, 5)


def green(m):
    """Weeds in the stones, a fig on the old foot and a sea grape that nobody has cut, since this is the one place where nobody looks."""
    gardens.weeds(m, 3.4, .55)
    with m.at(8.9):
        gardens.weeds(m, 3., .7)
    with m.at(9.9, -.2, 0, tip=-9):
        gardens.fig(m, 2.0, 1.5, .7)
    plants_more.shrub(m, "seagrape", 1.3, 1.25, x=10.9, y=-.6)
    gardens.tuft(m, "grass", [(5.0, -.6, .12), (6.9, -1.3, .02), (6.2, -1.5, .0), (4.4, .1, .4), (7.9, .25, .4), (5.6, 1.5, .0), (8.6, 2.2, 0), (3.0, 1.2, 0), (6.9, 1.9, 0)], .32)
    with m.at(3.35, .2, 2.95):
        gardens.fern(m, .7, 20, plain=True)
    with m.at(8.75, .25, 2.55):
        gardens.fern(m, .6, 18, plain=True)
    with m.along((12, THICK), (0, THICK)):
        for x in (1.2, 10.7):
            stain(m, "moss", x, 1.2, 1.2, 1.1, .6)
    w.lamp(m, 11.6, 3.55)
    w.cable(m, [(11.6, -.02, 3.7), (11.6, -.02, TOP - .02)])


def watch(m):
    """Whoever is told to watch the hole sits under the ledge, out of the rain, with the radio on."""
    props.prop(m, "chair_plastic", 10.35, 1.25, 0, 155, light=True, tint="#a9c0b6")
    props.prop(m, "crate_wood", 11.0, 1.35, 0, 8, light=True)
    props.prop(m, "radio", 10.95, 1.35, props.top("crate_wood"), 170, light=True)
    household.bottles(m, 11.3, 1.0, 0, 4, .3, light=True)
    with m.along((12, THICK), (0, THICK)):
        w.lamp(m, 1.9, 2.25, 0)
        w.cable(m, [(1.9, -.02, 2.4), (1.9, -.02, 2.64)])
        w.stencil(m, "AQUI NO HAY|NINGUN HUECO", 1.1, 1.45, (1.45, .42), w.RED, 0, fade=.95)
        band(m, "streaks", .1, 2.2, 2.66, 1.2, .5), band(m, "splash", .05, 2.3, 0, .7, .7), band(m, "streaks", 9.9, 11.9, 2.66, 1.2, .5), band(m, "splash", 9.7, 11.9, 0, .7, .7)
        fittings.hook(m, 11.2, 0, 1.8), fittings.hook(m, 10.9, 0, 1.8)
        w.stencil(m, "NO SALTAR", 10.9, 2.15, (1.1, .2), w.BLACK, 0, fade=.95)

"""What was on the Vandenbilt: her mast, winches and boiler, the boat nobody got away in, and the household she was moving: a piano, bath tubs, a car in a crate."""
import math

import numpy as np

from parts import barroom, cars, fittings, furniture_light, gardens, hulls_more, marine, marine_more, resort
from shop.finish import noise
from shop.mesh import unit
from shop.solids import beam, box, lathe, rod, tube

from .wrecks_skin import Look, skin
from .wrecks_subs import drift

OLD = "steel"          # painted once, all rust now


def rigging(m, a, b, sag, r=.03, weed=8):
    """A wire from a to b with weed hanging in it."""
    line = np.array(fittings.hang(a, b, sag, 12))
    tube(m, "rope", line, r, 5, tint="#7d725a")
    k = m.dice.integers(1, 11, weed)
    out = unit(m.dice.normal(0, 1, (weed, 3)) * (1, 1, .1))
    gardens.seaweed(m, line[k], out, size=.7, kind="wrack", r=.5, plain=True)


def fallen_mast(m):
    """It went when she broke, and lies from the bow's deck down across the gap to the sand beside her stern."""
    foot, tip = np.array((5.2, 15.5, 5.4)), np.array((6.6, -9.5, .5))
    at = lambda s: foot + (tip - foot) * s
    rod(m, "rust", foot, tip, .34, 12, 3., taper=.5, tint="#c9a890")
    for s, wide in ((.55, 1.8), (.8, 1.1)):
        beam(m, OLD, at(s) + (-wide, 0, .25), at(s) + (wide, 0, -.25), .16, .2, tint="#6e442f")
    lathe(m, "rust", [(0, 0), (.62, .05), (.72, .9), (.66, .9), (.56, .1), (0, .1)], *(at(.62)), 12, tint="#80503a")          # the lookout's barrel
    for s, end in ((.55, (3.2, 7., 7.6)), (.8, (3.1, -12., 5.2)), (.97, (2.2, -4., 1.5)), (.55, (8.8, 3.4, .05))):
        rigging(m, at(s), end, .8)
    with m.at(*at(.06)):
        rod(m, OLD, (0, 0, .2), (-4.5, -6.5, .9), .13, 8, 3., taper=.6, tint="#80503a")
    marine.pulley(m, *(at(.8) + (-1., 0, -.7)), r=.2)


def cowl(m, x, y, z, turn, high=1.5, r=.34):
    """A ventilator: a pipe that ends in a wide mouth."""
    with m.at(x, y, z, turn=turn):
        lathe(m, OLD, [(0, 0), (r, 0), (r, high * .6 + .06)], seg=12, tint="#8c5a40")          # closed below, where the deck has gone from under it
        bends = [(0, 0, high * .6), (0, .03, high * .8), (0, .2, high), (0, .5, high * 1.1), (0, .78, high * 1.12)]
        tube(m, OLD, bends, [r, r * 1.05, r * 1.25, r * 1.6, r * 1.9], 12, end="none", tint="#8c5a40")
        way, turn = np.gradient(np.array(bends), axis=0), np.linspace(0, math.tau, 13)
        up = unit(np.cross(way, (1., 0, 0)))
        net = np.array([[np.array(p) + (math.cos(a) * np.array((1., 0, 0)) + math.sin(a) * u) * w for a in turn] for p, u, w in zip(bends, up, (r * .01, r * .97, r * 1.18, r * 1.53, r * 1.9))])
        m.grid(OLD, net.swapaxes(0, 1), tint="#573520")          # its throat, closed at the bottom; swapped and not turned round, so that its faces fold as the outer ones do

def bow_gear(m):
    """Winches beside the hatches, the windlass, one anchor still home and the other run out over the sand."""
    for x, y, turn in ((-4.4, 11.8, 90), (-1.4, 11.8, 0), (1.6, 11.8, 0)):
        with m.at(x, y, 7.75, turn=turn):
            marine_more.winch(m, 0, 0, 0, 1.7, .36, 2, tint="#8d8a72")
    for x, y, turn in ((-4.9, 2.4, 30), (4.6, 12.2, 160), (-4.6, 21.6, -40)):
        cowl(m, x, y, 7.75, turn)
    with m.at(0, 30.6, 10.2):
        marine_more.winch(m, 0, 0, 0, 2.4, .5, 2, tint="#8d8a72")
    for x in (-2.6, 2.6):
        marine_more.bitts(m, x, 29.2, 10.1, .8, .16, "#80502f")
    marine_more.anchor(m, -3.15, 31.3, 7.8, 2., "ship")
    stanchions(m, [(-4.9, 27.6, 10.05), (4.9, 27.6, 10.05)], (2, 3))
    rod(m, OLD, (0, 24.5, 7.8), (.5, 24.8, 10.9), .2, 9, 2., tint="#80503a")
    hanging(m, [(-5.9, 5., 8.1), (-5.95, 9., 8.1), (-5.5, 20., 8.3), (-5.2, 24., 8.6)])


def hanging(m, spots):
    """Mooring lines washed over her side, grown thick, hanging from the rail."""
    for x, y, z in spots:
        way = math.copysign(1, x)
        end = m.rnd(-.4, .4)
        line = [(x - way * .7, y, z - .3), (x, y, z + .05), (x + way * .5, y + .1, z - .6), (x + way * .75, y + .1 + end * .5, z - 2.4), (x + way * .7, y + end, z - 4.2)]
        tube(m, "rope", fittings.bend(line, .3, 3), .05, 6, tint="#857a58")
        k = np.array(line)[2:]
        spots_ = np.concatenate([k, k + (0, 0, .5)])
        gardens.seaweed(m, spots_, np.tile((way, 0, 0.), (6, 1)), size=.75, kind="wrack", r=.3)


def stanchions(m, line, skip=()):
    """What is left of a railing: posts at slants and lengths of pipe between some."""
    a, b = np.array(line[0], float), np.array(line[1], float)
    n = max(3, int(np.linalg.norm(b - a) / 1.3))
    tops = []
    for k in range(n + 1):
        p = a + (b - a) * k / n
        top = p + (m.rnd(-.12, .12), m.rnd(-.12, .12), m.rnd(.85, 1.))
        tops.append(top)
        rod(m, OLD, p, top, .032, 5, tint="#8c5a40")
    for k in range(n):
        if k not in skip:
            rod(m, OLD, tops[k], tops[k + 1], .028, 5, tint="#8c5a40")
            rod(m, OLD, tops[k] - (0, 0, .45), tops[k + 1] - (0, 0, .45), .02, 5, tint="#80503a")


def engine_room(m):
    """A boiler with its fire doors, the cylinders and the shaft: seen through the hole in her side and from the hold."""
    with m.at(0, -22.4, 2.6, tip=90):
        lathe(m, OLD, [(0, -2.4), (1.8, -2.4), (1.95, -2.3), (1.95, 2.3), (1.8, 2.4), (0, 2.4)], seg=20, tint="#8f5f45")
        for z in (-1.2, 0, 1.2):
            lathe(m, OLD, [(1.95, z - .1), (2.0, z - .1), (2.0, z + .1), (1.95, z + .1)], seg=20, tint="#754a33")
        for x in (-.85, .85):
            lathe(m, "iron", [(.48, -2.38), (.48, -2.52), (.4, -2.56), (0, -2.56)][::-1], x, .5, 0, 12, tint="#3c3632")
    for x, y, r in ((-.9, -27.3, .62), (.1, -28.4, .8), (.9, -29.6, .95)):
        rod(m, OLD, (x * .3, y, 1.), (x * .3, y, 4.2), r, 14, tint="#855a42")
        rod(m, "iron", (x * .3, y, 4.2), (x * .3, y, 4.35), r + .1, 14, tint="#5f564c")
    for a, b in (((1., -22.4, 4.5), (1.2, -27., 4.9)), ((-1.3, -23., 4.4), (-1.6, -30., 3.9))):
        tube(m, OLD, fittings.bend([a, (a[0], a[1], 5.4), (b[0], b[1], 5.4), b], .5, 4), .16, 9, tint="#966042")


def davits(m, y):
    """A pair of them, each foot closed below, for the deck it stands on has rusted away."""
    for side in (-1, 1):
        marine_more.davit(m, side * 4.75, y, 10.15, 2.5, 1.7, .085, "#a89a80", 0 if side > 0 else 180, .9)
        foot = [(side * 4.75 + .204 * np.cos(a), y + .204 * np.sin(a), 10.152) for a in np.radians(range(0, 360, 45))]
        m.quads(OLD, [[foot[k] for k in q] for q in ((3, 2, 1, 0), (7, 4, 3, 0), (7, 6, 5, 4))], tint="#a89a80")


def stern_gear(m):
    """Propeller and rudder, rails, the boat that stuck in its falls, the docking bridge's wheel."""
    marine_more.propeller(m, 0, -34.6, 2.2, 2.05, 4)
    rod(m, OLD, (0, -34.4, 2.2), (0, -30.5, 2.1), .28, 10, tint="#80502f")
    marine_more.rudder(m, 0, -35.3, .15, 4.9, 2.4, .22, "#8a5a3c", OLD, 14)
    for x in (-5.5, 5.5):
        stanchions(m, [(x, -20.5, 7.6), (x, -6.5, 7.45)], (1, 4, 5, 8))
    for x, y, turn in ((-3.9, -8.6, 0), (3.6, -18.9, 90), (-3.6, -18.9, 90)):
        with m.at(x, y, 7.55, turn=turn):
            marine_more.winch(m, 0, 0, 0, 1.6, .34, 2, tint="#8d8a72")
    for y in (-31.2, -25.2):
        davits(m, y)
    with m.at(6.2, -28.2, 9.0, tip=-24, lean=12):
        hulls_more.skiff(m, long=6.2)
    cowl(m, 3.1, -19.9, 7.5, 20, 2.)
    cowl(m, -3.1, -19.9, 7.5, -50, 2.)
    for x in (-3.3, 3.3):
        cowl(m, x, -31., 12.55, 180, 1.3, .3)
    hanging(m, [(6.35, -12., 7.6), (6.3, -17., 7.7), (-6.3, -9., 7.6), (-6.25, -16., 7.7)])


def lined(m, body, thin=.012):
    """The inner side of a car's pillars and window frames, which one sees once its glass is gone: each of their four-cornered faces as a thin board."""
    p, n, _, _, t = m.piles["bodywork"].whole()
    q, n = (p - m.moved) @ m.turned, n @ m.turned
    low, high = (body.glasshouse(v, 0)[2] for v in (-.05, 1))
    f = np.intersect1d(t[(np.diff(t) == (1, 1)).all(1), 0], t[(np.diff(t) == (2, 1)).all(1), 0])[:, None] + np.arange(4)          # as Model.quads lays them
    f = f[(q[f, 2].min(1) > low) & (q[f, 2].max(1) < high + .001)]
    front, back = q[f], q[f] - n[f] * thin
    m.quads("smooth", back[:, [0, 3, 2, 1]], tint="#3d332c")
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
        free = front[:, (i, j), 2].min(1) < high - .01          # not along the roof, which hangs on this edge with more corners than it has
        m.quads("smooth", np.stack([front[:, j], front[:, i], back[:, i], back[:, j]], 1)[free], tint="#3d332c")
    (rear, a, z), (fore, b, _) = (body.glasshouse(0, k) for k in (0, 1))
    ring = np.array([(a - .02, rear + .02, z - .01), (b - .02, fore - .02, z - .01), (.02 - b, fore - .02, z - .01), (.02 - a, rear + .02, z - .01)])
    m.both("smooth", np.array([ring, ring - (0, 0, .2)])[:, [0, 1, 2, 3, 0]], thick=.0003, tint="#3d332c")          # and below the belt, down to the seats


def household(m):
    """What slid out of hold two when she broke: it was meant for a house with a ballroom."""
    with m.at(-1.2, -1.6, .02, turn=24, lean=-7):
        barroom.piano(m, 0, 0, 0, tint="#3a261c", stool=False, music=False)
    with m.at(.4, -2.6, .02, tip=78):
        furniture_light.stool(m, high=.5, tint="#5a3a28")
    resort.bathtub(m, 2.6, .6, -.05, 35, feet="gold", tap=False)
    with m.at(3.9, -1.9, .08, turn=-20, lean=22):
        resort.bathtub(m, 0, 0, 0, feet="gold", tap=False)
    with m.at(-3.3, -.4, .55, turn=70, tip=180):
        resort.bathtub(m, 0, 0, 0, feet="gold", tap=False)
    with m.at(7.9, 4.4, -.14, turn=58, lean=5):
        cars.car(m, kind="wagon", tint="#7d3a34", rust=1., stands="flat", glass=False, seats="#4a3a30")
        lined(m, cars.KINDS["wagon"])
        (rear, a, high), (fore, b, _) = (cars.KINDS["wagon"].glasshouse(1., k) for k in (0, 1))
        m.both("smooth", np.array([[(-b, fore, high - .06), (b, fore, high - .06)], [(-a, rear, high - .06), (a, rear, high - .06)]]), thick=.0003, tint="#3d332c")          # a ceiling: a diver looks up at it
    chandelier(m, -4.6, -3.3, .05)
    for x, y, turn, open_ in ((-3.6, 2.3, 20, False), (5.4, -4.4, 50, True), (-5.6, -.9, -30, True), (1.2, 2., 75, False)):
        trunk(m, x, y, turn, open_)


def trunk(m, x, y, turn, opened):
    """A steamer trunk with brass corners."""
    with m.at(x, y, -.04, turn=turn, tip=m.rnd(-6, 6)):
        box(m, "varnish", (-.5, -.3, 0), (.5, .3, .42), bevel=.02, tint="#a08a70")
        if opened:
            box(m, "dark", (-.46, -.26, .02), (.46, .26, .435), bevel=0, tint="#4a4036")
        with m.at(0, .3, .42, tip=-105 if opened else 0):
            box(m, "varnish", (-.5, -.6, 0), (.5, 0, .14), bevel=.03, tint="#a08a70")
        for side in (-.3, .3):
            box(m, "dark", (side - .03, -.31, 0), (side + .03, .31, .43), bevel=0, hide="t", tint="#8a6a4a")
        for px in (-.5, .5):
            box(m, "brass", (px - .03, -.315, .34), (px + .03, -.27, .42), bevel=0, tint="#a89258")


def chandelier(m, x, y, z):
    """It lies where it fell, arms up."""
    with m.at(x, y, z, tip=24):
        rod(m, "brass", (0, 0, .1), (0, 0, 1.1), .03, 7, tint="#a89258")
        lathe(m, "brass", [(0, .1), (.09, .16), (.12, .26), (.04, .36)], seg=10, tint="#a89258")
        for k in range(8):
            a = k * math.tau / 8
            c, s = math.cos(a), math.sin(a)
            tube(m, "brass", [(.05 * c, .05 * s, .3), (.3 * c, .3 * s, .14), (.52 * c, .52 * s, .2), (.56 * c, .56 * s, .36)], .014, 5, tint="#a89258")
            lathe(m, "brass", [(.01, .36), (.06, .38), (.065, .4), (.056, .388), (.012, .37)], .56 * c, .56 * s, 0, 8, tint="#a89258")
            rod(m, "plastic", (.56 * c, .56 * s, .38), (.56 * c, .56 * s, .5), .014, 5, tint="#e2dcc8")


def scattered(m):
    """Plates, pipe and boards that broke off her, and the anchor chain."""
    for x, y, w, d, turn in ((-5.2, 5.4, 2.4, 1.6, 20), (8.6, -3.2, 1.9, 1.3, 65), (-4.4, 12.6, 1.5, 2.2, 100), (7.4, 12.5, 2., 1.2, 10), (-7.1, -7.2, 1.7, 1.3, 40)):
        with m.at(x, y, .12, turn=turn, tip=m.rnd(-9, 9), lean=m.rnd(-9, 9)):
            u, v = np.meshgrid(np.linspace(-w / 2, w / 2, 7), np.linspace(-d / 2, d / 2, 5))
            net = np.stack([u, v, .08 * np.sin(u * 3 + v * 2)], -1)
            edge = lambda p, w=w, d=d, x=x: np.minimum(w / 2 - np.abs(p[:, 0]), d / 2 - np.abs(p[:, 1])) + .5 * noise(p, .8, x) - .42
            skin(m, net, Look(OLD, "#80543c", crust=.4, thick=.05, scrap=.2, lump=.05), edge, refine=1)
    for a, b in (((-6.3, 2, .1), (-3.9, 6.5, .14)), ((6.8, -11.5, .1), (8.4, -7.2, .12)), ((-2.2, 3.4, .1), (.9, 5.2, .5))):
        rod(m, OLD, a, b, .1, 8, tint="#966042")
    line = [(5.6, 30.2, 2.6), (6., 30., .9), (6.3, 29.4, .12), (6.9, 27.2, .1), (6.2, 25., .1), (7., 22.8, .1), (6.8, 21., .1)]
    marine_more.chain(m, line, .2)
    with m.at(6.8, 20.4, .25, turn=10, tip=-82):
        marine_more.anchor(m, 0, 0, 0, 2.2, "ship")


def sand(m):
    """Sand drifted against her, higher on the side the current comes from."""
    for x, y, r, high in ((6.5, 9, 3.2, .8), (5.4, 19, 3., .6), (4.6, 29, 2.4, .5), (-6., -14, 2.6, .5), (-5.4, -26, 3., .6), (6., -22, 2.4, .35), (0, -1.5, 4., .22), (1.5, -36, 2., .4)):
        drift(m, x, y, r, high)

"""Birds that keep still: hens and cocks, a pelican, a gull. Made like the animals in animals.py, and called from there."""
import functools
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import Model, unit
from shop.solids import rod, tube

from .bodies import bead, draw, flow, limb, mix, noise, outside, put, soft, toes

CHICKENS = {  # breast, back, neck, tail, the dark in the feathers
    "brown": ("#9a7350", "#7a5638", "#a87c48", "#3a2f28", "#4a3526"), "buff": ("#c49a62", "#b98a52", "#b5823f", "#8a6238", "#99703f"), "white": ("#e4dfd2",) * 4 + ("#cfc8b8",),
    "black": ("#25272a", "#1e2023", "#24261f", "#1a1b1d", "#141517"), "barred": ("#a8a7a2", "#a09f9a", "#a8a7a2", "#8f8e89", "#3c3d3f"),
    "red": ("#2b2a27", "#8f3a1e", "#c8822f", "#1b2a28", "#5c2a18"),
}
HEADS = {  # the neck's two upper points and the head's two, for each way a chicken holds itself
    "standing": ((.125, .268), (.137, .32), (.14, .338), (.166, .342)), "pecking": ((.15, .112), (.178, .066), (.186, .048), (.2, .024)),
    "crowing": ((.118, .29), (.124, .35), (.129, .37), (.148, .386)), "sitting": ((.085, .15), (.09, .19), (.092, .205), (.118, .208)),
}


def _chicken(pose, big, low):
    """The limbs of a hen, or of a cock: higher, slimmer, its breast out. One that pecks dips its breast and lifts its tail."""
    rise, dip = -.115 if low else .045 * big, math.radians(20 if pose == "pecking" else 0)
    turned = lambda x, y, z: (x, y * math.cos(dip) + (z - .17) * math.sin(dip), .17 + (z - .17) * math.cos(dip) - y * math.sin(dip) + rise)
    at = lambda *p: [turned(*q) for q in p]
    a, b, c, d = ((0, y, z + (.05 * big if pose in ("standing", "crowing") else 0)) for y, z in HEADS[pose])
    limbs = dict(
        body=limb(at((0, -.13, .235), (0, -.06, .2), (0, .02, .18), (0, .085, .2 + .012 * big)), (.02, .066, .077, .04), (.026, .066 - .008 * big, .075, .05)),
        neck=limb(at((0, .05, .2), (0, .095, .222)) + [a, b], (.05, .039, .026, .018), (.054, .041, .028, .02), (0, -1, .5)),
        head=limb([c, d], (.0185, .0125), (.02, .013), n=3),
        tail=limb(at((0, -.1, .225), (0, -.15, .272), (0, -.185, .318)), (.028, .016, .007), (.034, .046, .03), (0, 1, 1.)))
    for s, side in ((-1, "left"), (1, "right")):
        limbs[side + " wing"] = limb(at((s * .052, .075, .205), (s * .073, .0, .19), (s * .065, -.08, .192), (s * .042, -.155, .212)), (.014, .018, .014, .006), (.026, .05, .038, .01))
        if not low:
            limbs[side + " thigh"] = limb([(s * .04, .0, .15 + rise), (s * .042, .012, .1 + rise)], (.03, .0135), n=4)
    return limbs, np.array(c), np.array(d), turned


def _plumage(kind, big):
    """A chicken's colours: pale below, darker above, gold on the neck, a dark tail, and every feather edged a little."""
    breast, back, neck, tail, dark = (light(c) for c in CHICKENS[kind])

    def coat(p, n, limbs):
        body, throat, wings = limbs["body"], limbs["neck"], limbs["left wing"][1] + limbs["right wing"][1]
        c = mix(np.broadcast_to(breast, p.shape), back, soft(body[2], -.1, .4) * body[1] + wings)
        c = mix(c, tail, limbs["tail"][1] * soft(limbs["tail"][0], .15, .45) + (soft(wings, .5, .8) * soft(-p[:, 1], .0, .05) * .8 if big else 0))
        ragged = throat[1] + limbs["head"][1] + .22 * np.sin(np.arctan2(p[:, 0], .03 + np.abs(p[:, 2] - .25)) * 16)
        c = mix(c, neck, soft(ragged, .42, .6) + (soft(body[2] + .15 * noise(p * (2.5, .6, 1), .05), .55, .7) * body[1] * soft(-p[:, 1], .02, .05) if big else 0))
        bars = np.sin(p[:, 1] * 2 * math.pi / .034 + np.sin(p[:, 2] * 60)) if kind == "barred" else noise(p, .045) * .9
        c = mix(c, dark, soft(bars, .1, .7) * (.75 if kind == "barred" else .4) * (1 - limbs["head"][1]))
        return mix(c, light("#8e2a20" if big else "#9c4a3c"), soft(limbs["head"][1], .55, .8) * .9)
    return coat


def _blade(m, line, wide, tint, n=6, flat=(1., 0, 0)):
    """One long feather, seen from both sides: 2 triangles for each of its n - 1 pieces."""
    line, wide = flow(line, n), np.maximum(flow(wide, n), .0006)[:, None]
    way = np.gradient(line, axis=0)
    off = unit(np.cross(way, flat)) * wide
    m.grid("plume", np.stack([line - off, line + off], 1), tint=tint)


def _tail(m, at, tint):
    """A cock's tail: long sickles that arch up, back and down, and shorter ones inside them. at says where a point of the body is."""
    for s, lift, back, wide in ((-1, 0., 0., .014), (1, .012, .012, .014), (-1, -.03, -.035, .013), (1, -.025, -.03, .013), (-1, -.07, -.05, .012), (1, -.065, -.045, .012), (1, -.1, -.03, .011), (-1, -.105, -.03, .011)):
        x = s * (.006 - lift * .12)
        line = [(x * .5, -.14, .285), (x * 1.6, -.2, .395 + lift * .6), (x * 2.6, -.29 - back * .6, .425 + lift), (x * 3.2, -.365 - back, .345 + lift * 1.1), (x * 3.4, -.385 - back, .245 + lift * .9)]
        _blade(m, [at(*p) for p in line], (.008, wide, wide, wide * .8, .002), tint)


def _leg(m, s, top, tint):
    foot = np.array((s * .043, top[1] - .008, .006))
    tube(m, "plastic", [top, foot + (0, -.004, .022), foot], .0052, seg=5, end="none", tint=tint)
    way = [(math.radians(a + s * 6), long) for a, long in ((-28, .045), (4, .055), (32, .045), (180, .024))]
    toes(m, foot, [(math.sin(b) * long, math.cos(b) * long, -.004) for b, long in way], .005, tint)


def _face(m, far, at, tip, big):
    """Beak, eyes, comb and wattles on a head that runs from at to tip."""
    way = unit(tip - at)
    up = np.array((0, -way[2], way[1]))
    spot = lambda y, z, x=0.: at + way * y + up * z + np.array((x, 0, 0))
    a, b = spot(.028, .0), spot(.052, -.008)
    ring = [spot(.028, .007), spot(.028, 0, -.0065), spot(.028, -.007), spot(.028, 0, .0065)]
    m.quads("plastic", [[ring[(k + 1) % 4], ring[k], b, b] for k in range(4)], tint="#b08a4e")
    for s in (-1, 1):
        bead(m, far, spot(.008, .005, s * .05), (-s, 0, 0), .0048, .0046, ("#0c0a08", "#1a120c", "#b86a22"), up=up)
    size = 1. if big else .5
    edge = [(.026, .004), (.03, .018), (.021, .03), (.016, .02), (.006, .038), (.001, .024), (-.009, .04), (-.014, .025), (-.024, .033), (-.03, .018), (-.022, .004)]
    edge = [spot(y if size == 1 else y * .8, .014 + z * size) for y, z in edge]
    low = [spot(.02, .01), spot(.008, .012), spot(-.008, .012), spot(-.018, .008)]
    m.put("plume", np.array(edge + low), _comb(), tint="#a82a1f")
    for s in (-1, 1):
        drop = [(.024, -.008), (.03, -.02 - .016 * size), (.022, -.028 - .024 * size), (.013, -.02 - .016 * size), (.012, -.008)]
        m.put("plume", np.array([spot(y, z, s * (.005 + .004 * (z < -.02))) for y, z in drop]), np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4)]), tint="#a82a1f")


def _comb():
    """Which corners of a comb's outline make its triangles: eleven along the points and four along the skull."""
    return np.array([(0, 1, 11), (1, 2, 3), (1, 3, 11), (3, 4, 5), (3, 5, 11), (11, 5, 12), (5, 6, 7), (5, 7, 12), (12, 7, 13), (7, 8, 9), (7, 9, 13), (13, 9, 14), (9, 10, 14)])


@functools.lru_cache(None)
def _hen(pose, kind, big, count=520):
    kit, low = Model("chicken", 1), pose == "sitting"
    limbs, at, tip, turned = _chicken(pose, big, low)
    far = outside(limbs, .009)
    put(kit, "fur", draw(limbs, _plumage(kind, big), count, .009))
    _face(kit, far, at, tip, big)
    if big:
        _tail(kit, turned, CHICKENS[kind][3])
    for x, y, h in ((-.014, -.235, .345), (.012, -.215, .375), (-.006, -.19, .39), (.016, -.24, .315)) if not big else ():
        _blade(kit, [turned(x * .4, -.14, .262), turned(x, (y - .14) / 2, (h + .262) / 2), turned(x * 1.3, y, h)], (.018, .02, .006), CHICKENS[kind][3], 4)
    for s in (-1, 1) if not low else ():
        _leg(kit, s, np.array((s * .042, .012, .105 + .045 * big)), "#a08a5c")
    return kit


def hen(m, x=0., y=0., z=0., turn=0., pose="standing", kind="brown", size=1.):
    """A hen, 37 cm high. 700 triangles. pose: standing, pecking or sitting; kind: brown, buff, white, black or barred."""
    m.place(_hen(pose, kind, False), [(x, y, z, turn, size)], shift=False)


def cock(m, x=0., y=0., z=0., turn=0., pose="standing", kind="red", size=1.):
    """A cock with a long tail, 50 cm high. 760 triangles. pose: standing, crowing or pecking; kind: red like the wild ones, or a hen's."""
    m.place(_hen(pose, kind, True), [(x, y, z, turn, size)], shift=False)


# on the waterfront ----------------------------------------------------------------------------------------------

GULLS = {  # head, back, wing tips, bill, legs
    "laughing": ("#1e2022", "#5d6469", "#17181a", "#6e2420", "#5c2622"), "herring": ("#e6e4dc", "#a3a9ad", "#1d1e20", "#c9a03a", "#c19a92"),
    "young": ("#8d8578", "#857a6b", "#2c2926", "#3a3430", "#9c8880"),
}


def _webbed(m, s, top, tint, wide=.03, thick=.0045):
    """A leg with a webbed foot, its sole at z = 0."""
    foot = np.array((top[0], top[1] + .004, .004))
    tube(m, "plastic", [top, foot], thick, seg=4, end="none", tint=tint)
    a, b = foot + (-wide * .8 + s * .004, wide * 1.5, -.002), foot + (wide * .8 + s * .004, wide * 1.5, -.002)
    heel, tip = foot + (0, -thick * 2, -.002), foot + (s * .004, wide * 1.8, -.002)
    up = foot + (0, 0, .006)
    m.quads("plastic", [[a, heel, up, up], [heel, b, up, up], [tip, a, up, up], [b, tip, up, up], [a, tip, b, heel]], tint=tint)          # the last is the sole, for a bird on a beam overhead


def _perch(m, h, r):
    """A weathered piling under a bird's feet, from z = -h to 0, white with droppings. 70 triangles."""
    rod(m, "dock", (0, 0, -h), (0, 0, -.003), r, seg=10, end="bevel", tint="#a39a8a")
    a = np.linspace(0, 2 * math.pi, 10)[:-1]
    for x, y, k in ((-.15, -.3, .5), (.4, .25, .34)):
        far = r * k * (1 + .28 * np.sin(a * 3 + x * 9) + .15 * np.sin(a * 2))
        p = np.concatenate([np.stack([x * r + np.cos(a) * far, y * r + np.sin(a) * far, 0 * a], -1), [(x * r, y * r, 0)]])
        m.put("smooth", p, np.array([(j, (j + 1) % 9, 9) for j in range(9)]), np.tile((0, 0, 1.), (10, 1)), p[:, :2], tint="#cbc7ba")


def _gull_coat(kind):
    head, back, tips = (light(c) for c in GULLS[kind][:3])

    def coat(p, n, limbs):
        wings = limbs["left wing"], limbs["right wing"]
        c = np.broadcast_to(light("#e6e4dc") if kind != "young" else light("#b3aa9c"), p.shape) * (1 + .04 * noise(p, .05))[:, None]
        c = mix(c, back, sum(w[1] for w in wings) * 1.3 + soft(limbs["body"][2], .55, .8) * limbs["body"][1] * soft(-p[:, 1], -.06, -.03))
        c = mix(c, tips, sum(w[1] * soft(w[0], .66, .74) for w in wings) * 1.5)
        hood = limbs["head"][1] + limbs["neck"][1] * soft(limbs["neck"][0], .55, .75)
        return mix(c, head, soft(hood, .35, .5))
    return coat


@functools.lru_cache(None)
def _gull(kind, count=430):
    kit = Model("gull", 1)
    limbs = dict(body=limb([(0, -.15, .125), (0, -.06, .122), (0, .03, .138), (0, .075, .165)], (.014, .047, .054, .036), (.014, .044, .052, .042)),
                 neck=limb([(0, .055, .155), (0, .085, .19), (0, .1, .218)], (.04, .028, .024), (.042, .03, .026), (0, -1, .5)), head=limb([(0, .098, .224), (0, .122, .228)], (.0265, .019), (.027, .019), n=3),
                 tail=limb([(0, -.13, .127), (0, -.2, .125)], (.018, .024), (.011, .006), n=3))
    for s, side in ((-1, "left"), (1, "right")):
        limbs[side + " wing"] = limb([(s * .04, .06, .158), (s * .052, -.02, .145), (s * .037, -.13, .137), (s * .008, -.255, .142)], (.014, .016, .012, .005), (.026, .038, .026, .008))
    far = outside(limbs, .008)
    put(kit, "fur", draw(limbs, _gull_coat(kind), count, .008, .006))
    a, b, c = np.array((0, .136, .227)), np.array((0, .172, .223)), np.array((0, .186, .21))
    rings = [[a + (0, 0, .009), a - (.006, 0, 0), a - (0, 0, .008), a + (.006, 0, 0)], [b + (0, 0, .006), b - (.004, 0, 0), b - (0, 0, .007), b + (.004, 0, 0)]]
    m = kit
    m.quads("plastic", [[rings[0][(k + 1) % 4], rings[0][k], rings[1][k], rings[1][(k + 1) % 4]] for k in range(4)] + [[rings[1][(k + 1) % 4], rings[1][k], c, c] for k in range(4)], tint=GULLS[kind][3])
    for s in (-1, 1):
        bead(kit, far, (s * .06, .114, .231), (-s, 0, 0), .0046, .0044, ("#0c0a08", "#d8d2c4" if kind == "laughing" else "#26211c"))
        _webbed(kit, s, np.array((s * .022, .005, .1)), GULLS[kind][4])
    return kit


def gull(m, x=0., y=0., z=0., turn=0., kind="laughing", post=0., size=1.):
    """A gull standing, 25 cm high. 520 triangles. kind: laughing, with a black hood, herring or young; post: how long a piling to draw under its feet, which
    are at z."""
    m.place(_gull(kind), [(x, y, z, turn, size)], shift=False)
    if post:
        with m.at(x, y, z, turn):
            _perch(m, post, .11)


def _pelican_coat(p, n, limbs):
    wings = limbs["left wing"], limbs["right wing"]
    c = np.broadcast_to(light("#4a423a"), p.shape) * (1 + .12 * noise(p, .05))[:, None]
    c = mix(c, light("#837c70"), soft(limbs["body"][2], .0, .5) * limbs["body"][1] + sum(w[1] for w in wings) * (1 + .25 * noise(p * (1, .4, 1), .05)))
    c = mix(c, light("#37312b"), sum(w[1] * soft(w[0], .72, .85) for w in wings))
    neck, head, bill = limbs["neck"], limbs["head"], limbs["bill"]
    c = mix(c, light("#5b3a28"), soft(neck[1] * soft(neck[0], .12, .2), .4, .6) * soft(-n[:, 1], -.3, .1))
    c = mix(c, light("#d9d2bf"), soft(neck[1] * soft(neck[0], .1, .2), .4, .6) * soft(n[:, 1], -.2, .2))
    c = mix(c, light("#dccb94"), soft(head[1] + neck[1] * soft(neck[0], .8, .9), .45, .6))
    return mix(c, mix(np.broadcast_to(light("#9a927e"), p.shape), light("#6a5f52"), soft(-n[:, 2] - n[:, 1] * .8, .2, .6)), soft(bill[1], .4, .6))


@functools.lru_cache(None)
def _pelican(count=700):
    kit = Model("pelican", 1)
    limbs = dict(body=limb([(0, -.2, .2), (0, -.1, .23), (0, .01, .285), (0, .07, .345)], (.035, .1, .115, .075), (.03, .085, .11, .08)),
                 neck=limb([(0, .05, .35), (0, .095, .43), (0, .06, .52), (0, .035, .6), (0, .055, .655)], (.062, .037, .03, .029, .033), (.062, .04, .032, .03, .032), (0, -1, .2)),
                 head=limb([(0, .05, .665), (0, .1, .668)], (.036, .024), (.034, .024), n=3),
                 bill=limb([(0, .11, .658), (0, .162, .56), (0, .195, .46), (0, .207, .395)], (.02, .0175, .016, .009), (.018, .02, .017, .009), (0, 1, .4)),
                 tail=limb([(0, -.19, .2), (0, -.27, .165)], (.035, .045), (.014, .009), n=3))
    for s, side in ((-1, "left"), (1, "right")):
        limbs[side + " wing"] = limb([(s * .07, .085, .345), (s * .113, .0, .295), (s * .092, -.13, .225), (s * .03, -.28, .175)], (.02, .028, .024, .01), (.03, .09, .06, .018))
        limbs[side + " thigh"] = limb([(s * .05, .01, .2), (s * .05, .02, .13)], (.04, .018), n=4)
    far = outside(limbs, .012)
    put(kit, "fur", draw(limbs, _pelican_coat, count, .012, .01))
    for s in (-1, 1):
        bead(kit, far, (s * .08, .085, .675), (-s, 0, 0), .0075, .007, ("#0c0a08", "#3a3028", "#b9b08a"))
        _webbed(kit, s, np.array((s * .05, .022, .14)), "#3b3833", .05, .009)
    return kit


def pelican(m, x=0., y=0., z=0., turn=0., post=0., size=1.):
    """A brown pelican at rest, its bill on its breast, 70 cm high. 770 triangles. post: how long a piling to draw under its feet, which are at z."""
    m.place(_pelican(), [(x, y, z, turn, size)], shift=False)
    if post:
        with m.at(x, y, z, turn):
            _perch(m, post, .15)

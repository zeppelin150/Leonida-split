"""Animals that keep still: a cat, a dog, an iguana; chickens and sea birds are in birds.py (animals.hen() and so on work too).

Each stands or lies on z = 0 with its middle at the origin and its face to +y, and is believable from a metre away. The skins come from bodies.py; the first
of a kind takes a second or two to draw, the next ones nothing.
"""
import functools
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import Model, spin, unit

from .birds import cock, gull, hen, pelican                                           # noqa: F401
from .bodies import bead, draw, flow, limb, mix, noise, outside, put, soft, toes

# cats ---------------------------------------------------------------------------------------------------------

COATS = {                       # the coat, its stripes or patches, and where it is white: 0 nowhere, 1 the muzzle and the paws, 2 the chest and the belly too
    "tabby": ("#8b7d67", "#463b2f", 1.3), "ginger": ("#ab8660", "#80573a", 2.), "grey": ("#75777b", "#5f6165", 0.), "black": ("#242221", "#1a1918", 0.),
    "tuxedo": ("#262423", "#1d1c1b", 2.), "calico": ("#d9d2c4", "#8c6345", 2.), "siamese": ("#d8c8aa", "#4a3a30", 0.),
}


def _head(place, turn=0., tip=0., lean=0.):
    """The limbs of a cat's head, its nose to +y before it turns, and the frame they are drawn in."""
    way, place = spin(turn, tip, lean), np.asarray(place, float)
    at = lambda *p: np.array(p) @ way.T + place
    up = way[:, 2]
    limbs = dict(skull=limb(at((0, -.03, .002), (0, 0, .004), (0, .028, -.002)), (.034, .044, .033), (.031, .037, .028), up, 5),
                 cheeks=limb(at((-.022, .016, -.012), (0, .022, -.013), (.022, .016, -.012)), (.018, .021, .018), None, up, 5),
                 muzzle=limb(at((0, .03, -.011), (0, .05, -.0135)), (.019, .0145), (.016, .0115), up, 3))
    for s, side in ((-1, "left"), (1, "right")):
        limbs[side + " ear"] = limb(at((s * .022, -.008, .024), (s * .029, -.01, .047), (s * .036, -.013, .072)), (.021, .0155, .002), (.011, .006, .002), way @ (s * .5, 1., .1), 5)
    return limbs, at, way


MELT = .009                     # how wide the limbs of a cat flow together
EYE = .0185, .006               # how far a cat's eyes are from the middle of its face, and how high
EYES = dict(siamese="#5f8299", black="#94803a", grey="#94803a")


def _cat_coat(kind, at, way):
    """What a cat of this kind looks like at any point of it, whichever way it lies."""
    paints, white = [light(c) for c in COATS[kind][:2]], COATS[kind][2]

    def coat(p, n, limbs):
        face = (p - at) @ way
        back, tail = limbs["back"], limbs["tail"]
        legs = [limbs[k] for k in limbs if "leg" in k]
        head = sum(limbs[k][1] for k in ("skull", "cheeks", "muzzle"))
        ears = limbs["left ear"][1] + limbs["right ear"][1]
        c = np.broadcast_to(paints[0], p.shape) * (1 + .1 * noise(p, .09))[:, None]
        c = mix(c, paints[1], MARKS.get(kind, _plain)(p, face, back, tail, legs, head, ears))
        if kind == "calico":
            c = mix(c, light("#2a2625"), soft(noise(p, .2, 4.), .3, .42) * (1 - soft(back[2], -.3, -.5)) * (1 - head * soft(face[:, 1], .015, .03)))
        pale = soft(-np.linalg.norm(face - (0, .046, -.022), axis=1), -.027, -.019) * head * (white > 0)
        pale = pale + sum(soft(leg[0], .72, .84) * leg[1] for leg in legs) * (white > 0)
        pale = pale + (soft(-back[2], .45, .75) * (white > 1.5) + soft(back[0], .8, .9) * soft(-back[2], .1, .4) * (white > 1)) * back[1] * soft(-n[:, 2], -.5, 0)
        c = mix(c, light("#e9e2d4"), pale)
        inner = soft(n @ way[:, 1], .1, .5) * soft(ears, .5, .8)
        c = mix(c, light("#a88274") * (.35 if kind in ("black", "tuxedo", "grey") else 1.), inner * .7)
        lids = np.linalg.norm(np.abs(face) - (EYE[0], .034, EYE[1]), axis=1)
        return mix(c, light("#1d1916"), soft(-lids, -.0135, -.0095) * head * .85)
    return coat


def _plain(p, face, back, tail, legs, head, ears):
    return np.zeros(len(p))


def _striped(p, face, back, tail, legs, head, ears):
    """Crooked bands over the back that fade towards the belly, a dark line along the spine, rings on tail and legs, and the letter M over the eyes."""
    wave = lambda v, much, seed=0.: soft(np.sin(v * 2 * math.pi + 1.1 * noise(p, .11, seed)), .15, .6) * much
    out = wave(back[0] * 9, soft(back[2], -.75, -.2) * back[1]) + soft(back[2], .9, .97) * back[1] * .7 + wave(tail[0] * 7, tail[1]) + soft(tail[0], .9, .95) * tail[1]
    out = out + sum(wave(leg[0] * 5, leg[1] * .8) for leg in legs)
    return out + head * soft(face[:, 2], .005, .02) * soft(np.cos(np.abs(face[:, 0]) * 2 * math.pi / .019), .2, .7) * .9 + ears * .25


def _patched(p, face, back, tail, legs, head, ears):
    return soft(noise(p, .24, 1.), -.05, .05) * (1 - soft(back[2], -.3, -.5) * back[1])


def _pointed(p, face, back, tail, legs, head, ears):
    """A Siamese: dark wherever it is cool."""
    mask = head * soft(face[:, 1] + .02 - .8 * np.maximum(face[:, 2] - .01, 0), .015, .05)
    return ears + tail[1] + mask + sum(soft(leg[0], .35, .8) * leg[1] for leg in legs) + .25 * soft(back[2], .3, 1)


MARKS = dict(tabby=_striped, ginger=_striped, calico=_patched, siamese=_pointed)


def _sitting():
    """Upright on its haunches with its tail round its feet."""
    spine = [(0, -.105, .05), (0, -.1, .09), (0, -.06, .16), (0, -.008, .222), (0, .032, .262), (0, .058, .292)]
    out = (0, -1., .0), (0, -1., .25), (0, -.9, .45), (0, -.75, .65), (0, -.7, .7), (0, -.7, .7)
    limbs = dict(back=limb(spine, (.05, .074, .07, .06, .047, .038), (.045, .066, .07, .066, .05, .04), out),
                 tail=limb([(0, -.15, .03), (.06, -.17, .018), (.125, -.115, .017), (.152, -.03, .016), (.15, .05, .015), (.112, .112, .0135)], (.02, .0185, .017, .016, .015, .011)))
    for s, side in ((-1, "left"), (1, "right")):
        limbs[side + " foreleg"] = limb([(s * .036, .022, .2), (s * .034, .048, .12), (s * .03, .062, .05), (s * .031, .07, .016), (s * .032, .092, .011)], (.03, .0195, .0148, .0165, .016),
                                        (.036, .024, .016, .015, .012), (0, 1, .3))
        limbs[side + " haunch"] = limb([(s * .052, -.07, .085), (s * .062, -.02, .065), (s * .06, .018, .05)], (.036, .038, .024), (.06, .05, .034))
        limbs[side + " hind leg"] = limb([(s * .06, -.03, .02), (s * .066, .03, .014), (s * .066, .062, .012)], (.02, .017, .016), (.018, .014, .012), n=4)
    return limbs, dict(place=(0, .083, .322), turn=14, tip=-6)


def _curled():
    """A ring of cat with its nose under its tail."""
    a = np.radians(np.linspace(-205, 70, 9))
    out = np.stack([np.cos(a), np.sin(a), .35 + 0 * a], -1)
    ring = out * (.094, .088, 0) + np.stack([0 * a, 0 * a, .064 + .016 * np.sin(np.linspace(.3, 2.6, 9))], -1)
    limbs = dict(back=limb(ring, (.046, .07, .076, .074, .07, .072, .074, .064, .046), (.05, .08, .086, .082, .078, .078, .076, .064, .046), out),
                 tail=limb([(-.09, .055, .03), (-.13, .105, .021), (-.1, .158, .019), (-.035, .19, .0185), (.035, .197, .018), (.095, .187, .016), (.145, .155, .014)],
                           (.022, .02, .018, .017, .016, .015, .011)))
    limbs["flank"] = limb([(0, -.04, .05), (-.01, .05, .045)], (.06, .06), (.052, .045))
    limbs["haunch"] = limb([(-.1, .01, .075), (-.07, .07, .062), (-.02, .1, .04)], (.05, .05, .03), (.045, .045, .028))
    limbs["hind leg"] = limb([(-.06, .1, .03), (.0, .135, .018), (.055, .135, .014)], (.022, .017, .016), (.02, .016, .012))
    limbs["foreleg"] = limb([(.11, .03, .05), (.115, .09, .03), (.085, .14, .018), (.045, .155, .015)], (.032, .022, .0165, .017), (.032, .022, .015, .013))
    return limbs, dict(place=(.03, .11, .082), turn=80, tip=-20, lean=-20)


def _stretched():
    """On its side with its legs out, along x."""
    x = np.array([-.205, -.15, -.07, .03, .11, .165, .205])
    spine = np.stack([x, .03 - .05 * np.cos(x * 6.8), (.045, .054, .054, .058, .054, .048, .046)], -1)
    limbs = dict(back=limb(spine, (.036, .05, .05, .056, .05, .038, .032), (.04, .062, .054, .064, .058, .042, .034), (0, -1., .15)),
                 tail=limb([(-.225, .0, .03), (-.29, -.03, .018), (-.36, -.035, .016), (-.42, .0, .015), (-.45, .055, .0125)], (.021, .0185, .017, .016, .011)))
    for name, line, r in (("upper foreleg", [(.12, .045, .06), (.135, .1, .05), (.165, .17, .03), (.185, .215, .016), (.2, .235, .014)], 1.), ("lower foreleg", [(.1, .05, .025), (.1, .12, .02), (.115, .2, .0165), (.13, .24, .014)], .92),
                          ("upper hind leg", [(-.14, .03, .06), (-.1, .095, .05), (-.145, .17, .032), (-.16, .23, .018), (-.145, .26, .014)], 1.15), ("lower hind leg", [(-.15, .03, .03), (-.12, .1, .024), (-.18, .18, .018), (-.205, .24, .014)], 1.)):
        wide = np.interp(np.linspace(0, 1, len(line)), (0, .35, .7, 1), (.04, .026, .0165, .0155)) * r
        limbs[name] = limb(line, wide, wide * (1, *[.9] * (len(line) - 2), .8))
    return limbs, dict(place=(.258, .035, .05), turn=-52, lean=58, tip=0)


CATS = dict(curled=_curled, sitting=_sitting, stretched=_stretched)


@functools.lru_cache(None)
def _cat(pose, coat, count=660):
    kit = Model("cat", 1)
    limbs, where = CATS[pose]()
    head, at, way = _head(**where)
    limbs.update(head)
    far, awake = outside(limbs, MELT), pose == "sitting"
    face = lambda p: 1 + 4 * soft(-np.linalg.norm(p - at(0, .01, .02), axis=1), -.09, -.06)
    put(kit, "fur", draw(limbs, _cat_coat(coat, np.asarray(where["place"]), way), count, MELT, care=face))
    for s in (-1, 1):
        bead(kit, far, at(s * EYE[0], .09, EYE[1]), -way[:, 1], .0096, .0082 if awake else .0016, ("#0a0909", "#1d1916", EYES.get(coat, "#7f7a40")) if awake else ("#14110f",) * 2, s * 14, way[:, 2])
    bead(kit, far, at(0, .09, -.0085), -way[:, 1], .0056, .0042, ("#a8746a", "#8a5c54"), 0, way[:, 2], "fur")
    return kit


def cat(m, x=0., y=0., z=0., turn=0., pose="curled", coat="tabby", size=1.):
    """A cat. 720 triangles. pose: curled up asleep (40 cm across), sitting (40 cm high) or stretched out on its side along x (70 cm with its tail); coat:
    tabby, ginger, grey, black, tuxedo, calico or siamese."""
    m.place(_cat(pose, coat), [(x, y, z, turn, size)], shift=False)


# a dog --------------------------------------------------------------------------------------------------------

DOGS = {                        # back, sides and legs, belly and paws, muzzle and ears
    "tan": ("#836849", "#a08762", "#d0c4aa", "#3a2f28"), "black": ("#211f1e", "#262322", "#d9d3c6", "#1a1817"), "brown": ("#513827", "#5e4230", "#7a5a42", "#35261c"),
    "spotted": ("#ddd6c8", "#ddd6c8", "#e2dccf", "#4a3526"),
}


def _dog_head(place, turn=0., tip=0., lean=0.):
    """The limbs of a hound's head, its nose to +y before it turns, and the frame they are drawn in. The ears hang."""
    way, place = spin(turn, tip, lean), np.asarray(place, float)
    at = lambda *p: np.array(p) @ way.T + place
    up = way[:, 2]
    limbs = dict(skull=limb(at((0, -.07, .01), (0, -.005, .016), (0, .045, .006)), (.046, .06, .046), (.046, .054, .042), up, 6),
                 muzzle=limb(at((0, .045, -.018), (0, .1, -.022), (0, .142, -.021)), (.037, .033, .031), (.033, .031, .029), up, 5))
    for s, side in ((-1, "left"), (1, "right")):
        limbs[side + " ear"] = limb(at((s * .04, -.018, .052), (s * .07, -.012, .032), (s * .086, -.002, -.012), (s * .085, .008, -.04)), (.028, .034, .031, .012), (.011, .0105, .0095, .008),
                                    way @ (s * .8, .1, .6), 7)
    return limbs, at, way


def _chin_down():
    """On its belly with its chin on the floor between its forelegs."""
    limbs = dict(back=limb([(0, -.3, .085), (0, -.21, .125), (0, -.05, .135), (0, .1, .135), (0, .19, .112), (0, .27, .078)], (.06, .092, .1, .088, .058, .044), (.065, .105, .118, .105, .068, .046)),
                 tail=limb([(0, -.33, .07), (.03, -.41, .03), (.1, -.46, .019), (.18, -.455, .017), (.24, -.42, .015)], (.028, .021, .017, .015, .011)))
    for s, side in ((-1, "left"), (1, "right")):
        limbs[side + " haunch"] = limb([(s * .065, -.25, .12), (s * .1, -.17, .1), (s * .115, -.08, .06)], (.05, .052, .03), (.07, .075, .04))
        limbs[side + " hind leg"] = limb([(s * .11, -.07, .05), (s * .125, -.16, .03), (s * .135, -.09, .021), (s * .14, -.02, .019)], (.03, .022, .021, .022), (.03, .024, .019, .016))
        limbs[side + " foreleg"] = limb([(s * .07, .12, .12), (s * .1, .05, .05), (s * .108, .14, .03), (s * .115, .26, .024), (s * .117, .31, .021)], (.045, .03, .024, .022, .025), (.06, .036, .024, .02, .017))
    return limbs, dict(place=(0, .335, .058), turn=7, tip=0)


def _on_its_side():
    """Flat out in the shade on its side, legs to +y, along x."""
    spine = [(-.29, .0, .07), (-.2, -.02, .09), (-.06, -.045, .1), (.1, -.04, .1), (.19, -.015, .08), (.25, .005, .062)]
    limbs = dict(back=limb(spine, (.055, .084, .09, .092, .065, .05), (.06, .1, .105, .118, .078, .056), (0, -1., .1)),
                 tail=limb([(-.33, .0, .06), (-.42, .0, .025), (-.51, .03, .018), (-.58, .085, .014)], (.027, .02, .016, .011)))
    for name, line, r in (("upper foreleg", [(.13, .04, .12), (.11, .12, .09), (.17, .22, .05), (.21, .33, .028), (.225, .37, .022)], 1.), ("lower foreleg", [(.1, .05, .045), (.07, .13, .032), (.1, .25, .025), (.11, .36, .022), (.12, .4, .021)], .95),
                          ("upper hind leg", [(-.23, .03, .11), (-.16, .13, .09), (-.25, .22, .055), (-.24, .34, .028), (-.22, .38, .022)], 1.2), ("lower hind leg", [(-.24, .04, .045), (-.21, .15, .034), (-.32, .23, .027), (-.34, .33, .022), (-.32, .38, .021)], 1.05)):
        wide = np.interp(np.linspace(0, 1, 5), (0, .3, .6, 1), (.055, .036, .024, .024)) * r
        limbs[name] = limb(line, wide, wide * (1, 1, .95, .9, .75))
    return limbs, dict(place=(.305, .03, .062), turn=-66, lean=68, tip=2)


def _dog_coat(kind, at, way):
    """A mutt's coat: darker along the back, pale below and on the paws, a dark mask."""
    back, side, pale, mask = (light(c) for c in DOGS[kind])

    def coat(p, n, limbs):
        face, spine, legs = (p - at) @ way, limbs["back"], [limbs[k] for k in limbs if "leg" in k]
        head, ears = limbs["skull"][1] + limbs["muzzle"][1], limbs["left ear"][1] + limbs["right ear"][1]
        c = mix(np.broadcast_to(side, p.shape), back, soft(spine[2] + .2 * noise(p, .2), .2, .75) * spine[1] + limbs["tail"][1] * .8) * (1 + .1 * noise(p, .12))[:, None]
        if kind == "spotted":
            c = mix(c, light("#6a4a33"), soft(noise(p, .42, 2.), .12, .2) * (1 - head))
        under = soft(-spine[2], .4, .8) * spine[1] + sum(soft(leg[0], .6, .8) * leg[1] for leg in legs)
        c = mix(c, pale, under * soft(-n[:, 2], -.9, -.3) + soft(face[:, 1] + .9 * np.abs(face[:, 0]) * -1, .02, .05) * head * .25)
        c = mix(c, mask, limbs["muzzle"][1] * soft(face[:, 1], .05, .09) * (.8 if kind in ("tan", "brown") else 0) + ears * .85)
        return mix(c, light("#1a1614"), soft(-np.linalg.norm(np.abs(face) - (EYES_APART, .04, .024), axis=1), -.016, -.011) * .7)
    return coat


EYES_APART = .031               # half the way between a dog's eyes


@functools.lru_cache(None)
def _dog(pose, coat, count=720):
    kit = Model("dog", 1)
    limbs, where = (_chin_down if pose == "chin" else _on_its_side)()
    head, at, way = _dog_head(**where)
    limbs.update(head)
    far = outside(limbs, .014)
    face = lambda p: 1 + 3 * soft(-np.linalg.norm(p - at(0, .04, 0), axis=1), -.15, -.1)
    put(kit, "fur", draw(limbs, _dog_coat(coat, np.asarray(where["place"]), way), count, .014, .011, care=face))
    for s in (-1, 1):
        bead(kit, far, at(s * EYES_APART, .16, .02), -way[:, 1], .012, .0022, ("#14110f",) * 2, s * 12, way[:, 2])
    bead(kit, far, at(0, .22, -.014), -way[:, 1], .0135, .0105, ("#15120f", "#1d1916"), 0, way[:, 2])
    return kit


def dog(m, x=0., y=0., z=0., turn=0., pose="chin", coat="tan", size=1.):
    """A dog asleep, a hound-like mutt 80 cm long. 800 triangles. pose: chin, on its belly with its chin on the floor, or side, flat out along x with its legs to
    +y; coat: tan, black, brown or spotted."""
    m.place(_dog(pose, coat), [(x, y, z, turn, size)], shift=False)


# an iguana ----------------------------------------------------------------------------------------------------

LIZARDS = {"green": ("#66744c", "#353d2a", "#989c76"), "grey": ("#74766c", "#3d3e38", "#a09d8c"), "orange": ("#946e48", "#4a3a2b", "#a9926c")}            # its skin, its bands, its belly


def _scales(kind):
    skin, band, belly = (light(c) for c in LIZARDS[kind])

    def coat(p, n, limbs):
        back, tail = limbs["back"], limbs["tail"]
        c = np.broadcast_to(skin, p.shape) * (1 + .22 * noise(p, .05))[:, None]
        c = mix(c, light("#8a6a40") if kind == "green" else skin * 1.2, sum(soft(limbs[k][0], .1, .5) * limbs[k][1] for k in limbs if "leg" in k) * .45)
        c = mix(c, band, tail[1] * soft(np.sin(tail[0] * 2 * math.pi * 8.5), .0, .5) * .9)
        c = mix(c, band, back[1] * soft(np.sin(back[0] * 2 * math.pi * 5.5 + .9 * noise(p, .07)), .45, .8) * soft(back[2], -.6, 0) * .6)
        return mix(c, belly, soft(-back[2], .35, .8) * back[1] + limbs["head"][1] * soft(-n[:, 2], -.2, .5) * .7)
    return coat


def _crest(m, line, high, tint):
    """Spines along a lizard's back, seen from both sides: one triangle each."""
    way = unit(np.gradient(line, axis=0))
    up = unit(np.cross(np.cross(way, (0, 0, 1.)), way))
    tip = line + (up * .9 - way * .6) * np.asarray(high)[:, None]
    base = line - up * .006
    p = np.concatenate([base, tip])
    j, n = np.arange(len(line) - 1), len(line)
    m.put("plume", p, np.stack([j, j + 1, j + n], 1), tint=tint)


@functools.lru_cache(None)
def _iguana(kind, count=620):
    kit = Model("iguana", 1)
    spine = [(.02, -.2, .05), (.008, -.1, .062), (0, .02, .078), (0, .12, .112), (.006, .175, .14)]
    limbs = dict(back=limb(spine, (.034, .052, .054, .038, .026), (.034, .05, .05, .042, .03)),
                 tail=limb([(.02, -.19, .046), (.055, -.32, .026), (.06, -.46, .016), (.0, -.6, .012), (-.1, -.7, .01), (-.2, -.74, .008)], (.032, .022, .0155, .012, .009, .007), (.034, .025, .018, .013, .01, .007)),
                 head=limb([(.006, .17, .146), (.01, .205, .156), (.014, .245, .15)], (.027, .026, .014), (.03, .026, .0135)))
    for s, side in ((-1, "left"), (1, "right")):
        k = .03 if s > 0 else 0.                                                          # one foot before the other
        limbs[side + " foreleg"] = limb([(s * .035, .1, .1), (s * .092, .075, .078), (s * .1, .115 + k, .02), (s * .112, .155 + k, .008)], (.022, .0145, .0105, .01), (.024, .0145, .0105, .007))
        limbs[side + " hind leg"] = limb([(s * .035, -.15, .06), (s * .115, -.1 - k, .07), (s * .12, -.17 - k, .02), (s * .145, -.1 - k, .008)], (.03, .021, .012, .011), (.03, .022, .0125, .007))
    far = outside(limbs, .009)
    put(kit, "fur", draw(limbs, _scales(kind), count, .009, .0075))
    tint = LIZARDS[kind][2]
    line = flow([(.006, .165, .168), (0, .11, .152), (0, .02, .128), (.008, -.1, .112), (.022, -.2, .083), (.05, -.3, .052)], 27)
    _crest(kit, line, np.interp(np.linspace(0, 1, 27), (0, .2, .6, 1), (.02, .034, .024, .008)) * (1 + .2 * np.sin(np.arange(27) * 5.)), tint)
    flap = np.array([(.01, .215, .134), (.005, .165, .112), (.002, .135, .075), (.008, .178, .066), (.012, .212, .1)])
    kit.put("plume", flap, np.array([(0, 1, 4), (1, 3, 4), (1, 2, 3)]), tint=tint)
    for s in (-1, 1):
        for x, y in ((s * .114, .155 + (.03 if s > 0 else 0)), (s * .147, -.1 - (.03 if s > 0 else 0))):
            fan = [math.radians(s * v + 14 * s) for v in (-50, -22, 4, 34)]
            toes(kit, (x, y, .009), [(math.sin(b) * .045, math.cos(b) * .045 * (1 + .3 * (k == 2)), -.006) for k, b in enumerate(fan)], .005, LIZARDS[kind][1], "fur")
        bead(kit, far, (.01 + s * .06, .214, .163), (-s, 0, 0), .0056, .005, ("#0c0a08", "#2a2318", "#b08a3c"))
        bead(kit, far, (.008 + s * .06, .19, .14), (-s, 0, 0), .0105, .0095, (tint, tint), stuff="fur")
    return kit


def iguana(m, x=0., y=0., z=0., turn=0., kind="green", size=1.):
    """An iguana in the sun with its head up, 1.2 m long with its tail along -y. 830 triangles. kind: green, grey or orange."""
    m.place(_iguana(kind), [(x, y, z, turn, size)], shift=False)

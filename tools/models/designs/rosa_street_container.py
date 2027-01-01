"""The end of a shipping container, cut off and turned into a shop: the box of it, its doors folded back, and what hangs on them."""
import numpy as np

from parts.fittings import hang
from parts.wear import patches, stain
from shop.colour import mix, shade
from shop.solids import beam, box, rod, tube

from . import rosa_street_bits as bits

LOW = -.06


def ribbed(m, long, z0, z1, tint, deep=.032, pitch=.28, inner=True):
    """A container's folded side in a wall's frame, seen from both sides, its faces between 0 and -deep."""
    n = max(1, round(long / pitch))
    step = long / n
    line = [(0., 0.)]
    for k in range(n):
        line += [((k + .12) * step, 0), ((k + .3) * step, -deep), ((k + .7) * step, -deep), ((k + .88) * step, 0)]
    line += [(long, 0.)]
    p = np.array([[(x, y, z) for x, y in line] for z in (z0, z1)])
    m.grid("seam", p, tint=tint)
    if inner:
        m.grid("seam", (p + (0, .004, 0))[:, ::-1], tint=mix(tint, "#e4dcc0", .55))          # whitewashed inside, for the light


def shell(m, tint, half, front, back, top):
    """Frame, sides, floor, roof and back; the doors lie back along the sides with things on them."""
    dark = shade(tint, .8)
    for s in (-1, 1):
        for y in (front - .05, back + .05):
            box(m, "steel", (s * half - .05 if s < 0 else half - .05, y - .05, LOW), (s * half + .05 if s < 0 else half + .05, y + .05, top), bevel=.006, tint=dark)
        for z in (.06, top - .05):
            beam(m, "steel", (s * half, back, z), (s * half, front, z), .09, .11, bevel=0, tint=dark)
    for y in (front - .05, back + .05):
        beam(m, "steel", (-half, y, top - .05), (half, y, top - .05), .08, .1, bevel=0, tint=dark)
    box(m, "steel", (-half + .02, back + .02, LOW + .01), (half - .02, front - .02, .03), bevel=0, tint="#4a4038")
    with m.along((-half, front), (-half, back)):
        ribbed(m, front - back, .1, top - .1, tint)
    with m.along((half, back), (half, front)):
        ribbed(m, front - back, .1, top - .1, tint)
    box(m, "seam", (-half + .03, back + .04, top - .04), (half - .03, front - .04, top - .012), bevel=0, tint=tint)
    _back(m, half, back, top), _doors(m, tint, half, front, top)


def _back(m, half, back, top):
    """Where the grinder went through: ply on battens, a doorway, and the burnt edge."""
    with m.along((-half + .05, back + .03), (half - .05, back + .03)):
        box(m, "ply", (0, -.018, .03), (1.05, 0, top - .1), bevel=0), box(m, "ply", (1.05, -.02, 2.0), (2 * half - .1, 0, top - .1), bevel=0, tint="tan")
        for x in (.03, 1.03):
            beam(m, "bare", (x, -.04, .03), (x, -.04, top - .1), .05, .04, bevel=0, tint="tan")
        beam(m, "bare", (.03, -.04, 1.15), (1.03, -.04, 1.15), .05, .04, bevel=0, tint="tan")
        bits.words(m, "PRIMO", .55, 1.72, .8, .2, "#f2c84a", "stencil", -.0195, "wallpaint", -3), bits.words(m, "toca 2 veces", .55, 1.42, .8, .12, "cream", "marker", -.0195, "wallpaint", 2)
        stain(m, "drip", .5, top - .1, .9, .6, .7, -.022)


def _doors(m, tint, half, front, top):
    """Both leaves swung right round against the sides; cases for telephones hang on the face one sees from the road."""
    for s in (-1, 1):
        run = ((-half - .09, front - .02), (-half - .09, front - 1.14)) if s < 0 else ((half + .09, front - 1.14), (half + .09, front - .02))
        with m.along(*run):
            box(m, "seam", (0, -.03, .14), (1.12, .03, top - .14), bevel=.004, tint=tint)
            _leaf(m, tint, top, s)
            for x in (.3, .82):
                rod(m, "steel", (x, -.055, .1), (x, -.055, top - .1), .017, 6, tint="silver")
                for z in (.3, 1.2, top - .35):
                    box(m, "steel", (x - .04, -.07, z - .03), (x + .04, -.03, z + .03), bevel=0, tint="charcoal")
            patches(m, "rustspots", .02, 1.1, .15, top - .3, .6, -.0435, low=.8), stain(m, "rustwide", .56, top - .45, .9, 1.1, .5, -.043)
            _cases(m) if s > 0 else _chalk(m)
    tube(m, "rubber", hang((-half, front - .1, top), (half, front - .9, top), .0, 4), .008, 4, end="none", tint="black")


def _leaf(m, tint, top, s):
    """What makes a slab a container's door: folds across it, a seal of rubber round it, hinges, and its number and weights in white."""
    _folds(m, tint, top)
    for a, b in (((.0, -.034, .14), (.022, -.029, top - .14)), ((1.098, -.034, .14), (1.12, -.029, top - .14)), ((.0, -.034, .14), (1.12, -.029, .165)), ((.0, -.034, top - .165), (1.12, -.029, top - .14))):
        box(m, "rubber", a, b, bevel=0, tint="charcoal")
    for z in (.4, 1.15, 1.9):                                           # the hinges, at the edge that hangs on the frame
        x = -.01 if s < 0 else 1.13
        rod(m, "steel", (x, .0, z - .06), (x, .0, z + .06), .022, 6, tint="charcoal")
    for k, text in enumerate(("RSOU 307", "411 · 8", "22G1") if s < 0 else ("RSOU 307", "411 · 8")):
        bits.words(m, text, .56, top - .22 - .085 * k, .42, .065, "clean", "block", -.044, "wallpaint", fade=.9)


def _folds(m, tint, top):
    """The folds that stiffen a door, left out where its bars run."""
    for z in np.arange(.36, top - .4, .3):
        for x0, x1 in ((.05, .255), (.345, .775), (.865, 1.07)):
            m.grid("seam", np.array([[(x, y, z + up) for x in (x0, x1)] for up, y in ((0, -.0305), (.05, -.042), (.17, -.042), (.22, -.0305))]), tint=tint)


def _cases(m):
    """A net of wire with cases for telephones in every paint."""
    for z in (.9, 1.25, 1.6, 1.95):
        rod(m, "chrome", (.06, -.09, z), (1.06, -.09, z), .005, 4)
    for k in range(28):
        x, z = .13 + .145 * (k % 7), 1.92 - .35 * (k // 7)
        if (k * 7) % 11 != 3:
            box(m, "gloss", (x - .04, -.108, z - .19), (x + .04, -.094, z - .02), bevel=0, tint=("#d9487a", "#3f9f95", "charcoal", "#f2c84a", "#3f6f9f", "#e9e4d6", "#b3372c")[(k * 5 + k // 7) % 7])
            m.quads("smooth", [[(x + .008, -.1105, z - .065), (x + .03, -.1105, z - .065), (x + .03, -.1105, z - .035), (x + .008, -.1105, z - .035)]], tint="black")


def _chalk(m):
    """The numbers that came out last week, for people to be sorry about."""
    box(m, "smooth", (.1, -.1, .95), (1.02, -.072, 1.95), bevel=.003, tint="#20302a")
    for k, (text, ink) in enumerate((("SALIO:", "#f2dc8a"), ("07 · 31 · 88", "#f4f0e4"), ("casi:", "#f2dc8a"), ("06 · 32 · 87", "#e0a8b8"))):
        bits.words(m, text, .56, 1.82 - .235 * k, .8, .13, ink, "marker", -.1035)

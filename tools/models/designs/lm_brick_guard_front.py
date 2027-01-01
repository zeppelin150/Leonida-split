"""The gable of the Old Coast Guard Offices: two kinds of old brick under render that has come off in sheets, a great round arch with a shop in it, four round-headed
windows, a lighthouse in a niche, and the boards of the people who used to sit here."""
import math

import numpy as np

from parts.fittings import floodlight
from parts.gardens import stone
from parts.rooms import cell, pane
from parts.signs import over_arch
from parts.wear import band, stain
from parts.windows import slats
from shop import letters
from shop.colour import tint as light
from shop.outline import fill
from shop.solids import beam, box, lathe, rod

from .lm_brick_guard_plan import BAND, BATTER, EAVE, FLARE, FRONT, LONG, MID, PEAK, RED, SILL, TAN, WHITE, flared, under_roof
from .lm_brick_guard_skin import coat, film, lumps, near, scores
from .lm_brick_work import Round, face, follow, slab, square, wall

CHANGE = 5.4                                                 # where the red brick starts
NICHE = (MID, 6.42, .95, 1.25)                               # the middle and the size of the niche
LOST = [(3.7, 6.1, 2.2, 1.), (6.7, 3.6, 1.4, 2.2), (5.2, 5., 2.4, .8), (8.9, 6.3, 1.5, 1.05), (12.5, 6.45, 1.4, .7), (14.4, 4.5, 1.1, 1.6), (17.3, 6., 2.4, .8),
        (16.2, 4.95, 1.9, .65), (20., 4.5, .7, .6), (4.3, 2.8, .6, 1.1), (1.05, .7, .7, .5), (20.3, 1.1, .5, .8), (13.9, .5, .6, .45), (10.5, 8.6, 1., .4)]
MENDED = [(1.6, 4.2, .9, .7), (8.1, 7.6, .8, .5), (19., 3.7, .5, .7), (13.6, 7.6, .9, .5), (7.9, 1.3, .35, .6)]


def front(m, shop):
    """shop(m, u) fills the great arch."""
    with m.along(*FRONT):
        things = openings(shop)
        wall(m, TAN, slab(LONG, -.6, CHANGE), things)
        x, z, w, h = NICHE
        face(m, RED, [(0, CHANGE), (LONG, CHANGE), (LONG, EAVE + .08), (MID, PEAK + .08), (0, EAVE + .08)], [(x - w / 2, z - h / 2, x + w / 2, z + h / 2)])
        for s, x in ((-1, 0), (1, LONG)):
            face(m, TAN, [(x, 0), (x + s * FLARE, 0), (x, BATTER)][::s]), face(m, TAN, slab(FLARE, -.6, 0, min(x, x + s * FLARE)))
        render(m, things)
        for x, z, u in things:
            collar(m, x, z, u, .3 if u.w > 3 else .22)
        niche(m), boards(m), lamps(m)
        with m.at(MID, -.05):
            over_arch(m, "OLD COAST GUARD OFFICES", 5.3, 1.66, .265, "slab", "gold", "bottle", "olive", "#5d4420", z=3.78, feet=.0, age=.35)


def openings(shop):
    great = Round(4.6, 4.7, 2.3, ((.5, 0.),), None, .55, 28, shop, TAN, feet=False)
    small = lambda fill_: Round(1.7, 3.1, .85, ((.36, 0.),), None, .36, 16, fill_, TAN)
    return [(MID, .08, great)] + [(MID + x, SILL, small(f)) for x, f in ((-7.95, louvred), (-4.75, louvred), (4.75, shades), (7.95, shuttered))]


# the render ------------------------------------------------------------------------------------------------------------------

def beyond(u, x, z):
    """How far a place lies outside an opening, measured from the middle of its foot."""
    side, rise = np.abs(x) - u.w / 2, u.rise
    head = np.hypot(x, (z - u.spring) * u.w / 2 / rise) - u.w / 2
    return np.where(z > u.spring, head, np.maximum(side, -z))


def beyond_all(things, x, z):
    return np.min([beyond(u, x - a, z - b) for a, b, u in things], 0) - .12


def held(things):
    """Where the render still holds."""
    def field(x, z):
        f = .16 - np.maximum(near(x, z, LOST), -.32) + .74 * lumps(x * .62, z, 1.9, 3, .92)
        for a, b, u in things:
            f = np.minimum(f, 3 * (beyond(u, x - a, z - b) - .12))
        f = np.minimum(f, 3 * (np.maximum(np.abs(x - NICHE[0]) - NICHE[2] / 2, np.abs(z - NICHE[1]) - NICHE[3] / 2) - .05))
        return np.minimum(f, 4 * np.minimum(under_roof(x) - z, np.minimum(x, LONG - x) + flared(z)))
    return field


def render(m, things):
    """Grey render scored like stone, newer patches of cement, and what is left of a coat of cream paint."""
    f, span, rise = held(things), (-FLARE, LONG + FLARE), (0., PEAK)
    lump = lambda x, z, size, seed: np.clip(lumps(x, z, size, seed) * .5 + .5, 0, 1)[:, None]

    def grey(x, z):
        high = np.clip((z - 3.6) / 3.2 + .45 * lumps(x, z, 2., 11), 0, 1)[:, None]
        return (light("#c6bda5") * (1 - high) + light("#a0988a") * high) * (1 - .3 * lump(x, z, .9, 13))

    coat(m, f, span, rise, .105, -.022, "stucco", grey, .022)
    scores(m, lambda x, z: np.minimum(f(x, z), .3 * lumps(x, z, 1.7, 77) + .05), span, (.16, PEAK), -.0245, thin=.007, tint="#8a8276")
    patch = lambda x, z: np.minimum(f(x, z) - .05, .8 * near(x, z, MENDED) + .45 * lumps(x, z, .7, 31, .8))
    coat(m, patch, span, (0., 9.), .12, -.0275, "cement", lambda x, z: light("#b4b6b1") * (1 - .2 * lump(x, z, .7, 17)))
    inside = lambda x, z: (under_roof(x) - z > .22) & (x > .1 - flared(z)) & (x < LONG - .1 + flared(z))
    cream = lambda x, z: np.where((f(x, z) > .03) & inside(x, z), .66 - .055 * z + .45 * lumps(x * .62, z, 1.5, 21, .6), 0)
    film(m, cream, span, (0., PEAK), .29, -.03, "wallpaint", lambda x, z: light("#d3c8a7") * (1 - .25 * lump(x, z, .8, 5)))
    film(m, lambda x, z: np.where((f(x, z) > 0) & inside(x, z), .76 - 1.9 * f(x, z), 0), span, (0., PEAK), .28, -.0325, "spallbrick", lambda x, z: np.ones((len(x), 3)))
    left = lambda x, z: np.where(f(x, z) < .05, .4 + .5 * lumps(x * .62, z, .8, 31) + .5 * np.clip(f(x, z) + .5, 0, .5), 0) * (beyond_all(things, x, z) > 0) * inside(x, z)
    film(m, left, (0, LONG), (0., EAVE + 1.6), .25, -.004, "wallpaint", lambda x, z: light("#b9ad92") * (1 - .2 * lump(x, z, .6, 7)))
    for x0, x1, z in ((.2, 3.2, 5.55), (MID - 2.2, MID + 2.2, 7.35), (17.4, LONG - .2, 5.9)):
        band(m, "streaks", x0, x1, z, 1.1, .6, y=-.04)
    band(m, "splash", -.3, MID - 2.8, .0, 1.1, .7, y=-.04), band(m, "splash", MID + 2.8, LONG + .3, 0, 1.1, .7, y=-.04)


def collar(m, x, z, u, wide):
    """The smooth band round an opening, and under a window its sill with the rain's marks."""
    with m.at(x, 0, z):
        follow(m, u, u.clay, [(wide, 0), (wide, -.048), (-.004, -.048), (-.004, .06)], BAND, stuff="cement")
        worn = lambda a, b: np.where((beyond(u, a, b) > .03) & (beyond(u, a, b) < wide - .02), .5 + .55 * lumps(a + x, b, .5, 71, .8), 0)
        film(m, worn, (-u.w / 2 - wide, u.w / 2 + wide), (0, u.h + wide), .11, -.0495, "wallpaint", lambda a, b: np.ones((len(a), 3)) * light("#d9cfb2"))
        if u.w < 3:
            half = u.w / 2 + wide
            box(m, "cement", (-half - .05, -.1, -.13), (half + .05, u.deep, .026), bevel=.015, hide="f", tint="#aca48f")
            for s in (-1, 1):
                stain(m, "drip", s * half * .9, -.1, .3, m.rnd(.5, .9), .7, y=-.041)
            stain(m, "rustrun", m.rnd(-.5, .5), -.12, .2, .6, .5, y=-.042)


# what fills the windows ----------------------------------------------------------------------------------------------------------

def across(u, z):
    """Half the width of an opening at a height."""
    t = np.clip((z - u.spring) / u.rise, 0, .999)
    return u.w / 2 * math.sqrt(1 - t * t)


def planks(m, u, z0, y, pitch=.19, tint=WHITE, inset=.06):
    """Wide slats across the head of an opening, cut to its curve: 6 triangles each, with a back, because whoever stands at the wall looks up between them."""
    q = []
    for z in np.arange(z0, u.h - inset - pitch * .6, pitch):
        a, b = across(u, z) - inset, across(u, z + pitch) - inset
        b = max(b, .02)
        q += [[(-a, y, z), (a, y, z), (b, y + .09, z + pitch * .96), (-b, y + .09, z + pitch * .96)], [(-a, y + .02, z - .004), (a, y + .02, z - .004), (a, y, z), (-a, y, z)],
              [(a, y + .02, z - .004), (-a, y + .02, z - .004), (-b, y + .095, z + pitch * .96), (b, y + .095, z + pitch * .96)]]
    m.quads("paint", q, tint=tint, vary=.1)


def head(m, u, z0, y, stuff, tint):
    """A flat sheet over the whole head of an opening from z0 up."""
    a = [(x, z) for x, z in u.edge(0) if z > z0 + .01]
    shape = np.array([(u.w / 2, z0), *a, (-u.w / 2, z0)])
    pts, t = fill(shape)
    m.put(stuff, np.insert(pts, 1, y, axis=1), t, np.repeat([(0., -1, 0)], len(pts), 0), pts, tint=tint)


def louvred(m, u):
    """Wide white slats nailed fast in the head; below them bars, and behind those a room nobody has tidied since the harbour was sold."""
    half, y, low = u.w / 2, .14, u.spring - .28
    follow(m, u, u.clay, [(0., y), (-.075, y), (-.075, y + .2)], WHITE, stuff="paint")
    head(m, u, low - .06, y + .17, "dark", (.07, .07, .07)), planks(m, u, low + .02, y + .03)          # the dark hangs down before the top of the room, or one sees in between them
    place = cell(m, m.pick(("boxes", "shade")))
    pane(m, place, -half, 0, half, low, (-half, 0, half, u.h), y + .18, 1.1)
    beam(m, "paint", (-half + .05, y + .03, low), (half - .05, y + .03, low), .09, .08, up=(0, -1, 0), bevel=.008, end="none", tint=WHITE)
    for x in (-half * .34, half * .34):
        beam(m, "paint", (x, y + .03, 0), (x, y + .03, low), .05, .05, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=WHITE)
    for z in np.arange(.14, low - .05, .165):
        rod(m, "iron", (-half + .05, y - .01, z), (half - .05, y - .01, z), .011, 5, tint="#d3cfc4")
    bleeding(m, u, low + .02, y + .03)


def bleeding(m, u, z0, y, pitch=.19):
    """Rust from the nails in three of the slats that planks lays, running down the face of its own slat."""
    rows = np.arange(z0, u.h - .17, pitch)[:-1]                          # not on the topmost, which is short
    for _ in range(3):
        z = rows[int(m.rnd(0, len(rows) - .01))]
        reach = across(u, z + pitch) - .16
        with m.at(m.rnd(-reach, reach), y, z, tip=math.degrees(math.atan2(.09, pitch * .96))):
            stain(m, "rustrun", 0, pitch * .98, .1, pitch * .96, .9)


def shuttered(m, u):
    """Two tall leaves of white louvres, shut for good."""
    half, y = u.w / 2, .12
    follow(m, u, u.clay, [(0., y), (-.06, y), (-.06, y + .1)], WHITE, stuff="paint")
    head(m, u, 0, y + .1, "dark", (.1, .1, .1)), planks(m, u, u.spring + .03, y + .01, .075)
    for a, b in ((-half + .06, -.01), (.01, half - .06)):
        square(m, "paint", a, .02, b, u.spring + .02, .075, y, .05, WHITE, .12)
        slats(m, a + .075, b - .075, .14, u.spring - .06, WHITE, .075, y=y + .03, deep=.05)
    for x, s in ((-.01, 1), (.01, -1)):          # the edges of the two where they meet: one looks in between them
        m.quads("paint", [[(x, y, .02), (x, y + .05, .02), (x, y + .05, u.spring + .02), (x, y, u.spring + .02)][::s]], tint="#b9b6ab")
    m.quads("dark", [[(-half + .03, y + .085, .02), (half - .03, y + .085, .02), (half - .03, y + .085, u.spring + .04), (-half + .03, y + .085, u.spring + .04)]], tint=(.1, .1, .1))
    beam(m, "iron", (-half + .1, y - .015, 1.15), (half - .1, y - .015, 1.15), .05, .012, up=(0, -1, 0), bevel=0, tint="rust")
    stain(m, "rustrun", 0, 1.1, .2, .7, .8, y=y - .004)


def shades(m, u):
    """A window let to a man who sells sunglasses: his leaves folded back, his posters behind glass."""
    half, y, top = u.w / 2, .13, u.spring - .1
    head(m, u, top, y, "paint", WHITE)
    follow(m, u, u.clay, [(0., y - .02), (-.05, y - .02), (-.05, y)], WHITE, stuff="paint")
    m.quads("dark", [[(-half, y + .14, 0), (half, y + .14, 0), (half, y + .14, top + .1), (-half, y + .14, top + .1)],
                       [(-half, y + .14, top + .02), (half, y + .14, top + .02), (half, y, top + .02), (-half, y, top + .02)]], tint=(.16, .15, .15))          # and above it, where one looks up past the bar
    beam(m, "paint", (-half, y, top), (half, y, top), .07, .08, up=(0, -1, 0), bevel=.004, end="none", tint=WHITE)
    box(m, "gloss", (-half + .1, y + .08, .08), (half - .08, y + .11, top - .06), bevel=.006, hide="f", tint="#a92a5c")
    for words, high, z, ink in (("SHADY", .25, top - .26, "black"), ("DEALS", .25, top - .55, "black"), ("SUNGLASSES", .12, top - .79, "white")):
        letters.flat(m, "gloss", [(ink, letters.moved(letters.lay(words, "heavy", fit=(u.w - .3, high)), .01, z))], y + .0765)
    glasses(m, .01, .62, y + .07)
    for s, turn in ((-1, -161), (1, -63)):
        with m.at(s * (half + .02), -.075, .02, turn=turn):
            door_leaf(m, half - .06, top)


def glasses(m, x, z, y, r=.235):
    """A pair of sunglasses as large as a window lets them be."""
    for s in (-1, 1):
        a = np.linspace(0, 2 * np.pi, 15)[:-1]
        lens = np.stack([x + s * (r * 1.16) + r * np.cos(a) * (1.08 + .06 * np.sin(a)), z + r * .82 * np.sin(a) - .03 * np.cos(a) * s], -1)
        pts, t = fill(lens)
        m.put("gloss", np.insert(pts, 1, y - .004, axis=1), t, np.repeat([(0., -1, 0)], len(pts), 0), pts, tint=(.02, .02, .025))
        rim = np.insert(lens, 1, y - .01, axis=1)
        for p, q in zip(rim, np.roll(rim, -1, 0)):
            beam(m, "gloss", p, q, .035, .018, up=(0, -1, 0), bevel=0, end="none", hide="b", tint="yellow")
    beam(m, "gloss", (x - .06, y - .01, z + .07), (x + .06, y - .01, z + .07), .035, .018, up=(0, -1, 0), bevel=0, tint="yellow")


def door_leaf(m, w, h):
    """A leaf of two panels, seen from both sides, its hinge at the origin and the rest of it to the right."""
    box(m, "paint", (0, -.02, 0), (w, .02, h), bevel=.005, tint=WHITE)
    for x, turn in ((0, 0), (w, 180)):
        with m.at(x, turn=turn):
            for z0, z1 in ((.14, h * .42), (h * .42 + .12, h - .12)):
                square(m, "paint", .1, z0, w - .1, z1, .03, -.0232, .0, "#b5b1a5")


# the niche and the boards -----------------------------------------------------------------------------------------------------------

def niche(m):
    """A lighthouse no taller than a child, on a heap of coral, in a white frame against rusted tin."""
    x, mid, w, h = NICHE
    with m.at(x, 0, mid - h / 2):
        half, back = w / 2, .36
        m.quads("smooth", [[(-half, back, 0), (half, back, 0), (half, back, h), (-half, back, h)]], [[(-half, 0), (half, 0), (half, h), (-half, h)]], tint="#b4563c")
        for q in ([(-half, 0, 0), (-half, back, 0), (-half, back, h), (-half, 0, h)], [(half, back, 0), (half, 0, 0), (half, 0, h), (half, back, h)],
                  [(-half, 0, 0), (half, 0, 0), (half, back, 0), (-half, back, 0)], [(-half, back, h), (half, back, h), (half, 0, h), (-half, 0, h)]):
            m.quads("cement", [q], tint=BAND)
        for a, b in (((-half, 0), (half, 0)), ((half, 0), (half, h)), ((half, h), (-half, h)), ((-half, h), (-half, 0))):
            beam(m, "paint", (a[0], -.045, a[1]), (b[0], -.045, b[1]), .1, .05, up=(0, -1, 0), bevel=.008, tint=WHITE)
        for k in range(5):
            stone(m, ((k - 2) * .15 + m.rnd(-.03, .03), .14 + .05 * (k % 2), .06), m.rnd(.1, .14), plain=True)
        lighthouse(m, 0, .16, .15)
        stain(m, "rustwide", 0, -.06, .8, .7, .6, y=-.041)


def lighthouse(m, x, y, z):
    """Black at the foot, white above, a black gallery and lantern with a light that has never been lit."""
    for a, b, tint in (((0, 0), (.165, 0), "black"), ((.165, 0), (.15, .24), "black"), ((.15, .24), (.115, .68), "white"), ((.115, .68), (.11, .74), "black")):
        lathe(m, "gloss", [a, b], x, y, z, 14, tint=tint)
    lathe(m, "gloss", [(.11, .74), (.16, .745), (.16, .77), (0, .77)], x, y, z, 14, tint="black")
    lathe(m, "lamp", [(.065, .77), (.065, .88)], x, y, z, 8, tint="butter")
    lathe(m, "gloss", [(0, .88), (.09, .88), (.06, .94), (.015, .98), (.01, 1.03), (0, 1.03)], x, y, z, 10, tint="black")
    for k in range(6):
        a = k * math.pi / 3
        rod(m, "iron", (x + .07 * math.cos(a), y + .07 * math.sin(a), z + .77), (x + .07 * math.cos(a), y + .07 * math.sin(a), z + .88), .006, 4, tint="black")
    for h in (.36, .55):
        box(m, "dark", (x - .025, y - .155 + h * .07, z + h), (x + .025, y, z + h + .07), bevel=0, hide="f", tint=(.05, .05, .05))


def boards(m):
    """The coast guard's own long grey board, and the smaller one that says who sits here now."""
    plank(m, MID, 7.92, 4.5, .46, "COAST GUARD", .33, 1.)
    plank(m, MID, 7.52, 3.3, .27, "CAPTAIN OF THE GIFT SHOP", .15, .95)


def plank(m, x, z, w, h, words, high, left):
    """A weathered board on two battens with its letters worn thin."""
    for s in (-1, 1):
        box(m, "bare", (x + s * w * .4 - .04, -.06, z - h / 2 - .1), (x + s * w * .4 + .04, -.026, z + h / 2 + .06), bevel=.004, hide="f", tint="#8b867c")
    for k in range(2):
        box(m, "bare", (x - w / 2 + m.rnd(0, .05), -.095, z - h / 2 + h / 2 * k + .003), (x + w / 2 - m.rnd(0, .05), -.06, z + h / 2 * k - .003), bevel=.004, tint="#77756f")
    letters.flat(m, "wallpaint", [("white", letters.moved(letters.lay(words, "block", fit=(w - .35, high)), x, z))], -.0985, fade=left)
    stain(m, "drip", x + m.rnd(-1, 1), z - h / 2, .5, .6, .5, y=-.041)


def lamps(m):
    """Two small floodlights by the arch, black, on cable that has been painted over."""
    for x, turn in ((MID - 3.35, 30), (MID + 3.35, -30)):
        floodlight(m, x, -.03, 3.15, turn=turn)
        rod(m, "gloss", (x, -.045, 3.2), (x, -.045, 5.1), .009, 5, tint=BAND)

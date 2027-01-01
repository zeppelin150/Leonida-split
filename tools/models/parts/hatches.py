"""Serving hatches, and the kitchens one sees through them: a board on brackets, a flap propped open, and along the far wall whatever that cook has.

A hatch is drawn like the other openings of shopfront.py, about the middle of its foot: x along, z up, outside is -y. What stands in a kitchen stands along its
far wall, from x0 to x1 and out towards -y, the top of the hatch's counter at z = 0. PIECES are those a hatch knows by name.
"""
import math
from types import SimpleNamespace

import numpy as np

from shop.colour import shade as darker
from shop.outline import arc
from shop.solids import beam, box, lathe, panel, rod, tube

from .household import ENAMEL
from .rooms import menu, pendant, row, shelves
from .rooms import sheet as paper
from .walls import planks, reveals
from .windows import casing


def padlock(m, x=0., y=0., z=0., hasp=True):
    """A brass padlock hanging from a hasp: x, z its shackle, y the face the hasp is screwed to. hasp=False: the lock alone. 180 triangles."""
    if hasp:
        box(m, "steel", (x - .05, y - .003, z - .018), (x + .05, y + .012, z + .018), bevel=.003, tint="silver")
    bow = arc(.014, 0, 180, 6) + (x, z + .004)
    with m.at(0, y - .012, 0):
        tube(m, "steel", [(x + .014, 0, z - .028)] + [(a, 0, b) for a, b in bow] + [(x - .014, 0, z - .028)], .0035, 6, end="none", tint="silver")
        box(m, "steel", (x - .022, -.01, z - .065), (x + .022, .01, z - .026), bevel=.004, tint="gold")


# serving hatches ----------------------------------------------------------------------------------------------

def hatch(m, w=2.4, h=1.1, deep=.8, counter=.42, flap=98., tint="teal", trim="white", inside="cream", top="varnish", goods=("bottle", "jar", "carton", "cups"), lamps=None, steel=False, spare=.3, back=None, plain=False):
    """A serving hatch, its foot the counter's top: a board on brackets, a flap propped open, a real dark kitchen with shelves, bottles, cups and lamps.

    flap is how far the flap is raised in degrees; 0 shuts and locks it. deep is the room behind, and spare how far it reaches past the hatch on either
    side: give a small kiosk less. steel suits food trucks. back is what stands along the far wall, if it isn't to be the usual shelves, blackboard and fridge:
    names out of shelf, fryer, stove, fridge, cooler, pans, chalk and doorway, which stand side by side as far as there is room, or (name or your own function,
    from, to, its words). The room is then 1.9 m deep. 2,500 to 4,500 triangles, 1,300 to 2,600 with plain=True.
    """
    casing(m, SimpleNamespace(w=w, h=h, wide=.09, trim=trim, hood=None), sill=False), reveals(m, [(-w / 2, 0, w / 2, h)], .1, "gloss", trim)
    soft = 0 if plain else .004
    _flap(m, w + .05, h + .05, flap, tint, trim, steel, soft), _board(m, w, counter, top, trim, steel, soft)
    if flap > 5:
        if back:
            kitchen(m, w, h, back, max(deep, 1.9), spare, inside)
        else:
            _kitchen(m, w, h, deep, inside, goods, steel, spare, plain)
        for x in np.linspace(-w / 2, w / 2, (lamps if lamps is not None else max(1, round(w / 1.6))) + 2)[1:-1]:
            pendant(m, x + m.rnd(-.05, .05), .42, h - .3, .38, .12, m.pick((tint, "red", "white")), seg=8 if plain else 12)
        _on_it(m, w, plain)


def _on_it(m, w, plain):
    """What stands about on the counter: jars and bottles, paper napkins, two squeeze bottles."""
    row(m, w * .18, w * .46, .02, .008, ("jar", "bottle", "cups"), .2, plain=plain)
    box(m, "chrome", (-w * .42, -.12, .008), (-w * .42 + .13, .04, .12), bevel=0 if plain else .006, tint="silver")
    for k, ink in enumerate(("red", "mustard")):
        lathe(m, "plastic", [(.03, 0), (.03, .11), (.012, .135), (.006, .18), (0, .18)], -w * .42 + .2 + k * .07, -.04, .008, 5 if plain else 8, tint=ink)


def _board(m, w, out, top, trim, steel, soft):
    """The counter outside a hatch and what holds it up. It laps a few millimetres over the cut edge of the wall."""
    box(m, "zinc" if steel else top, (-w / 2 - .12, -out, -.045), (w / 2 + .12, -.03, .008), bevel=soft * 3, cut=1.)
    box(m, "zinc" if steel else top, (-w / 2, -.045, -.043), (w / 2, .3, .005), bevel=soft)
    xs = np.linspace(-w / 2, w / 2, max(2, round(w / 1.1) + 1))
    for x in xs:
        t, look = (.02, ("steel", "silver")) if steel else (.06, ("gloss", trim))
        beam(m, look[0], (x, -.02 - t / 2, -.05), (x, -.02 - t / 2, -.05 - out * .9), t * 1.2, t, up=(0, -1, 0), bevel=soft, tint=look[1])
        beam(m, look[0], (x, 0, -.05 - t / 2), (x, -out * .88, -.05 - t / 2), t * (1.2 if soft else 1.1), t, bevel=soft, tint=look[1])
        beam(m, look[0], (x, -.05, -.05 - out * .78), (x, -out * .84, -.05 - t * .6), t, t, bevel=soft, end="none", tint=look[1])


def _flap(m, w, h, up, tint, trim, steel, soft):
    """The leaf hinged along the head: boards outside, battens beneath, and two props."""
    with m.at(0, -.045, h + .03, tip=-up):
        if steel:
            box(m, "steel", (-w / 2, -.02, -h), (w / 2, .0, 0), bevel=.006, cut=.8, tint=tint)
        else:
            with m.at(0, .003, 0):                                       # so that they meet their lining
                planks(m, [(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)], tint=tint, wide=.16 if soft else .3, thick=.02, age=.35 if soft else 0)
            panel(m, "gloss", [(-w / 2 + .002, -h), (w / 2 - .002, -h), (w / 2 - .002, 0), (-w / 2 + .002, 0)], y=.003, flip=True, upright=True, tint=trim)
        for z in (-h + .07, -.09):
            beam(m, "gloss", (-w / 2 + .03, .014, z), (w / 2 - .03, .014, z), .08, .022, up=(0, 1, 0), bevel=soft * .75, tint=trim)
        for x in np.linspace(-w / 2 + .05, w / 2 - .05, max(2, round(w / 1.2) + 1)):
            beam(m, "gloss", (x, .013, -h + .11), (x, .013, -.13), .07, .02, up=(0, 1, 0), bevel=soft * .75, end="none", tint=trim)
    a, z0 = math.radians(up), h * .42
    for s in (-1, 1) if up > 5 else ():
        x, reach = s * (w / 2 - .02), h * .78
        rod(m, "steel", (x, -.05, z0), (x, -.05 - math.sin(a) * reach + math.cos(a) * .03, h + .03 - math.cos(a) * reach - .02), .009, 6, tint="charcoal")
    if up <= 5:
        padlock(m, 0, -.077, .08)


def _kitchen(m, w, h, deep, inside, goods, steel, spare, plain):
    """The room behind a hatch, wider than it so that you don't see where it ends."""
    a, b, y, far, low, high, tone = -w / 2 - spare, w / 2 + spare, .1, .1 + deep, -.42, h + .22, darker(inside, .62)
    m.quads("smooth", [[(a, far, low), (b, far, low), (b, far, high), (a, far, high)], [(a, y, low), (a, far, low), (a, far, high), (a, y, high)], [(b, far, low), (b, y, low), (b, y, high), (b, far, high)]], tint=tone)
    m.quads("smooth", [[(a, y, high), (a, far, high), (b, far, high), (b, y, high)], [(a, y, low), (b, y, low), (b, far, low), (a, far, low)]], tint=darker(inside, .4))
    mid, kinds = w * m.rnd(-.06, .1), [(g,) for g in goods]
    box(m, "zinc" if steel else "ply", (a, far - .42, low), (b, far - .01, -.1), bevel=.006, hide="flrb", tint="silver" if steel else None)
    shelves(m, a + .05, mid - .1, .2, h + .02, far - .23, [kinds[k % len(kinds)] for k in range(max(2, round(h / .36)))], .21, "ply", back=False, seg=6, plain=plain)
    menu(m, mid, far - .02, .32, min(.95, w * .3), h * .62)
    for z0, z1 in ((low, h * .5), (h * .5 + .012, h * .92)):                                              # a fridge with two doors
        box(m, "plastic", (b - .75, far - .5, z0), (b - .15, far - .02, z1), bevel=.025, hide="fb", tint="chalk")
        box(m, "chrome", (b - .7, far - .54, (z0 + z1) / 2 - .1), (b - .675, far - .5, (z0 + z1) / 2 + .12), bevel=0, hide="f", tint="silver")
    if b - .85 > mid + .1:
        row(m, mid, b - .85, far - .2, -.1, goods[::-1], .24, 6, plain=plain)


# a kitchen of one's own ---------------------------------------------------------------------------------------

def kitchen(m, w=2.4, h=1.1, back=("shelf", "fryer", "fridge"), deep=1.9, spare=.36, wall="haint", dado=None, low=-1.):
    """The room behind a hatch w by h, darker than the street, with the pieces of back along its far wall: names, or (name or function, from, to, its words).
    Names stand side by side, shelves and pans stretched into what room is left. 50 triangles without them."""
    half, near, far, high = w / 2 + spare, .1, .1 + deep, max(h + .24, 1.25)
    for z0, z1, tint in ((low, .1, dado or darker(wall, .55)), (.1, high, darker(wall, .8))):
        m.quads("smooth", [[(-half, far, z0), (half, far, z0), (half, far, z1), (-half, far, z1)], [(-half, near, z0), (-half, far, z0), (-half, far, z1), (-half, near, z1)],
                           [(half, far, z0), (half, near, z0), (half, near, z1), (half, far, z1)]], tint=tint)
    m.quads("ply", [[(-half, near, high), (-half, far, high), (half, far, high), (half, near, high)]], tint=darker(wall, .6))
    m.quads("concrete", [[(-half, near, low), (half, near, low), (half, far, low), (-half, far, low)]], tint="grey")
    for x in np.linspace(-half + .5, half - .5, max(2, round(half * 1.4))):
        beam(m, "bare", (x, near, high - .05), (x, far, high - .05), .05, .1, bevel=0, end="none", tint="tan")
    with m.at(0, far):
        for what, x0, x1, words in _placed(back, .06 - half, half - .06):
            what(m, x0, x1, **{"low": low, "high": high, **words})


def _placed(back, a, b):
    """Each piece with its place between a and b: those that came with one, and the names in their order."""
    given = [(PIECES.get(p[0], p[0]), p[1], p[2], dict(*p[3:])) for p in back if isinstance(p, tuple)]
    return given + _in_order([p for p in back if not isinstance(p, tuple)], a, b)


def _in_order(names, a, b, gap=.07):
    """Side by side. Shelves and pans share what room is left over; what doesn't fit any more is left out."""
    while names and sum(WIDE[p] + gap for p in names) > b - a + gap:
        names = names[:-1]
    left, soft, out = b - a + gap - sum(WIDE[p] + gap for p in names), sum(p in ("shelf", "pans") for p in names), []
    x = a if soft else a + left / 2
    for p in names:
        wide = WIDE[p] + (left / soft if p in ("shelf", "pans") else 0)
        out.append((PIECES[p], x, x + wide, {}))
        x += wide + gap
    return out


def shelf(m, x0, x1, low=-1., high=1.35, rows=("bottle", "packet", "crock"), deep=.24, stuff="ply", tint=None, foot=.06):
    """Boards on brackets with what the kitchen needs on them, in the kinds rooms.row() knows, from the bottom up. 800 triangles a metre."""
    step = (high - .08 - foot) / len(rows)
    for k, kinds in enumerate(rows):
        z = foot + k * step
        box(m, stuff, (x0, -deep, z - .025), (x1, -.005, z), bevel=0, hide="f", tint=tint)
        for x in (x0 + .08, x1 - .1):
            box(m, stuff, (x, -deep + .03, z - .14), (x + .025, -.005, z - .025), bevel=0, hide="ft", tint=tint)
        row(m, x0 + .03, x1 - .02, -deep / 2, z + .001, (kinds,) if isinstance(kinds, str) else kinds, min(step - .07, .3), plain=True)


def fryer(m, x0, x1, low=-1., high=1.35, hood="silver", baskets=None):
    """Basins of hot oil, their baskets hung up to drip, white tiles behind them and a hood above. 250 triangles, and 130 a basin."""
    n = baskets or max(1, round((x1 - x0) / .55))
    m.quads("tiles", [[(x0, -.006, low), (x1, -.006, low), (x1, -.006, high - .6), (x0, -.006, high - .6)]], tint="white")
    wide = (x1 - x0) / n
    for k in range(n):
        a, b = x0 + k * wide, x0 + (k + 1) * wide
        box(m, "steel", (a + .01, -.66, low), (b - .01, -.02, -.16), bevel=.008, hide="bf", tint="silver")
        box(m, "steel", (a + .01, -.1, -.16), (b - .01, -.02, .2), bevel=0, hide="bf", tint="silver")
        m.quads("glass", [[(a + .07, -.6, -.155), (b - .07, -.6, -.155), (b - .07, -.15, -.155), (a + .07, -.15, -.155)]], tint="#6b3d10")
        rod(m, "plastic", (a + wide * .3, -.655, -.36), (a + wide * .3, -.69, -.36), .025, 6, tint="red")
        _basket(m, (a + b) / 2, -.16 - .1 * (k % 2), .03, wide * .6, k % 2 == 0)
    _hood(m, x0 - .04, x1 + .04, hood, high)


def _basket(m, x, y, z, w, full):
    """A wire basket on a long handle; a full one is heaped with something fried brown."""
    for lo, hi in (((x - w / 2, y - .3), (x - w / 2 + .008, y)), ((x + w / 2 - .008, y - .3), (x + w / 2, y)), ((x - w / 2, y - .3), (x + w / 2, y - .292))):
        box(m, "steel", (*lo, z), (*hi, z + .13), bevel=0, tint="#7d7a70")
    rod(m, "chrome", (x, y - .3, z + .12), (x, y - .58, z + .2), .008, 4, end="none", tint="silver")
    rod(m, "plastic", (x, y - .52, z + .182), (x, y - .66, z + .222), .016, 5, tint="black")
    for _ in range(7 if full else 0):
        lathe(m, "smooth", [(.028, 0), (.036, .02), (.022, .045), (0, .048)], x + m.rnd(-.36, .36) * w, y - m.rnd(.05, .26), z + .09 + m.rnd(0, .04), 5, limit=100, tint=m.pick(("#b06a22", "#9a5519", "#c07f33")))


def _hood(m, x0, x1, tint, high, deep=.72):
    """A steel hood with a lit tube under its lip, up to the ceiling."""
    z = high - .56
    top, a, b, foot = z + .36, x0 + (x1 - x0) * .14, x1 - (x1 - x0) * .14, z + .083          # its slopes begin below the rounded edge of the lip
    box(m, "steel", (x0, -deep, z), (x1, -.004, z + .09), bevel=.006, hide="f", tint=tint)
    m.quads("steel", [[(x0, -deep, foot), (x1, -deep, foot), (b, -.3, top), (a, -.3, top)], [(x0, 0, foot), (x0, -deep, foot), (a, -.3, top), (a, 0, top)],
                      [(x1, -deep, foot), (x1, 0, foot), (b, 0, top), (b, -.3, top)]], tint=tint)
    box(m, "steel", (a, -.3, top), (b, -.004, high), bevel=0, hide="fbt", tint=tint)
    rod(m, "led", (x0 + .12, -deep + .1, z - .018), (x1 - .12, -deep + .1, z - .018), .016, 5, tint="white")


def stove(m, x0, x1, low=-1., high=1.35, tint="white", hood="silver"):
    """An old range with two pots and a frying pan on it, under a hood. 830 triangles."""
    mid = (x0 + x1) / 2
    box(m, ENAMEL, (x0, -.62, low + .06), (x1, -.02, -.1), bevel=.012, hide="bf", tint=tint)
    box(m, ENAMEL, (x0, -.07, -.1), (x1, -.02, .14), bevel=0, hide="bf", tint=tint)
    box(m, "gloss", (x0 + .08, -.626, low + .2), (x1 - .08, -.618, -.34), bevel=0, hide="f", tint="charcoal")
    rod(m, "chrome", (x0 + .08, -.65, -.29), (x1 - .08, -.65, -.29), .012, 5, tint="silver")
    for k, (dx, y) in enumerate(((-.17, -.2), (.17, -.2), (-.17, -.46), (.17, -.46))):
        lathe(m, "iron", [(.1, .0), (.1, .012), (0, .012)], mid + dx, y, -.099, 12, limit=60, tint="charcoal")
        rod(m, "plastic", (mid + (k - 1.5) * .13, -.62, -.16), (mid + (k - 1.5) * .13, -.645, -.16), .02, 6, tint="black")
    for x, y, r, tall, paint in ((mid - .17, -.2, .12, .2, "silver"), (mid + .18, -.21, .1, .15, "red")):
        lathe(m, "chrome" if paint == "silver" else ENAMEL, [(r * .96, 0), (r, tall), (r * 1.03, tall), (r * .3, tall + .03), (.02, tall + .03), (.02, tall + .055), (0, tall + .055)], x, y, -.085, 16, limit=40, tint=paint)
    _frying(m, "iron", mid - .17, -.46, -.08, .12, "charcoal")
    _hood(m, x0 - .04, x1 + .04, hood, high)


def _frying(m, stuff, x, y, z, r, tint):
    """A frying pan that stands on z, its handle towards -y."""
    lathe(m, stuff, [(r * .86, 0), (r, .035), (r * .95, .035), (r * .82, .006), (0, .006)], x, y, z, 14, limit=40, tint=tint)
    rod(m, stuff, (x, y - r * .95, z + .03), (x, y - r * 2.1, z + .055), .009, 5, tint=tint)


def fridge(m, x0, x1, low=-1., high=1.35, tint="white"):
    """An old fridge with round shoulders, notes on its door and packets on its head. 180 triangles, the packets 70."""
    for a, b in ((low + .06, .2), (.215, .74)):
        box(m, ENAMEL, (x0, -.62, a), (x1, -.02, b), bevel=.035, hide="bf", tint=tint)
        rod(m, "chrome", (x1 - .07, -.65, b - .3), (x1 - .07, -.65, b - .1), .014, 5, tint="silver")
    for _ in range(4):
        x, z = m.rnd(x0 + .08, x1 - .24), m.rnd(-.3, .55)
        paper(m, "smooth", x, x + m.rnd(.06, .13), z, z + m.rnd(.06, .14), -.624, m.pick(("butter", "chalk", "pink", "aqua")))
    if high > .92:
        row(m, x0 + .05, x1 - .05, -.3, .7405, ("packet",), min(.28, high - .8), plain=True)


def cooler(m, x0, x1, low=-1., high=1.35, tint="red", goods=("spirit",)):
    """A fridge with a glass door, lit from inside, rows of cold bottles behind it. 800 triangles a metre."""
    top = min(1.15, high - .08)
    box(m, "gloss", (x0, -.58, low), (x1, -.02, top), bevel=.02, hide="bf", tint=tint)
    m.quads("led", [[(x0 + .05, -.583, low + .25), (x1 - .05, -.583, low + .25), (x1 - .05, -.583, top - .26), (x0 + .05, -.583, top - .26)]], tint="#94aab1")
    for z in np.linspace(-.3, top - .55, 3):
        box(m, "chrome", (x0 + .05, -.66, z - .012), (x1 - .05, -.58, z), bevel=0, hide="f", tint="silver")
        row(m, x0 + .07, x1 - .05, -.62, z, goods, .22, plain=True)
    paper(m, "smooth", x0 + .05, x1 - .05, top - .22, top - .04, -.584, "white")


def pans(m, x0, x1, low=-1., high=1.35, z=None):
    """A rail with what the cook uses hanging from it: pans of three sizes and a string of onions. 350 triangles a metre."""
    z = z or min(1.1, high - .2)
    rod(m, "chrome", (x0, -.06, z), (x1, -.06, z), .01, 5, tint="silver")
    for k, x in enumerate(np.arange(x0 + .14, x1 - .1, .27)):
        if k % 4 == 3:
            for j in range(6):
                lathe(m, "smooth", [(0, -.045), (.04, -.01), (.03, .025), (0, .045)], x + .025 * (-1) ** j, -.06, z - .1 - j * .055, 5, limit=100, tint=("#c98f4a", "#a8543e")[j % 2])
            continue
        r, look = (.13, .1, .115)[k % 3], ("iron", "charcoal") if k % 2 else ("chrome", "silver")
        with m.at(x, -.02, z - 2.1 * r, tip=90), m.at(turn=180):                               # flat on the wall, its handle up
            _frying(m, look[0], 0, 0, 0, r, look[1])


def chalk(m, x0, x1, low=-1., high=1.35):
    """A blackboard nobody can read from here. 60 triangles."""
    menu(m, x0, -.006, .25, x1 - x0, high - .4)


def doorway(m, x0, x1, low=-1., high=1.35, tints=("red", "butter", "teal")):
    """The way to the back, with strings of beads across it and daylight behind them. 240 triangles."""
    top = min(1.05, high - .15)
    m.quads("led", [[(x0 + .04, -.005, low), (x1 - .04, -.005, low), (x1 - .04, -.005, top), (x0 + .04, -.005, top)]], tint="#5f6d5c")
    for x in (x0 + .03, x1 - .03):
        beam(m, "paint", (x, -.02, low), (x, -.02, top + .03), .07, .04, up=(0, -1, 0), bevel=0, end="none", tint="white")
    beam(m, "paint", (x0 - .02, -.02, top + .04), (x1 + .02, -.02, top + .04), .09, .044, up=(0, -1, 0), bevel=.004, tint="white")
    beads(m, x0 + .06, x1 - .06, top - .01, top - low - .06, tints, -.045)


def beads(m, x0, x1, top=2., long=1.9, tints=("red", "butter", "teal"), y=0., gap=.06, parted=0.):
    """A curtain of beads on strings across a doorway, hanging from top, some still swinging. 16 triangles a string, 270 a metre. parted is the share of them that
    somebody has hooked back to the side of x1, 24 triangles each."""
    for k, x in enumerate(np.arange(x0 + gap / 2, x1, gap)):
        slip = m.rnd(-.02, .02)
        if x > x1 - parted * (x1 - x0):
            hook = x1 - .05 - .02 * (k % 3) + slip * .5, y - .012 * (k % 2), top - long * .55
            tube(m, "plastic", [(x, y, top), (x * .7 + hook[0] * .3, y, top - long * .27), hook, (hook[0] - .035 * (k % 4) * .5 + slip, y, top - long * .97)], .009, 4, end="none", tint=tints[(k // 2) % len(tints)], vary=.1)
            continue
        tube(m, "plastic", [(x, y, top), (x + slip * .4, y, top - long * .5), (x + slip, y + m.rnd(-.02, .02), top - long * m.rnd(.93, 1.))], .009, 4, end="none", tint=tints[(k // 2) % len(tints)], vary=.1)


PIECES = dict(shelf=shelf, fryer=fryer, stove=stove, fridge=fridge, cooler=cooler, pans=pans, chalk=chalk, doorway=doorway)
WIDE = dict(shelf=.7, fryer=1.05, stove=.75, fridge=.68, cooler=.72, pans=.6, chalk=.62, doorway=.78)           # how much wall each of them wants

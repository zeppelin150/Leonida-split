"""What the rooms of the places one can buy are made of: walls seen from inside, boards round their windows, pictures, books, lamps and plates.

A room's wall has a frame of its own: x runs along it, z goes up, and the room is at -y, so that everything that hangs on a wall is drawn as on an outer one.
"""
import math
from contextlib import contextmanager

import numpy as np

from parts import cloth, lamps
from parts.mouldings import blocks
from parts.walls import planks, slab
from shop import stuffs
from shop.colour import tint as light
from shop.outline import circle
from shop.solids import box, lathe, panel, rod

# Two shared files each have a stuff called "tin", parts/tin.py the stamped plates of a roof and parts/household.py thin painted sheet, and whichever is loaded last
# wins. What is drawn with it here gets a name that says which of the two is meant.
stuffs.add("owned_plates", "plates", 1., gain=1.1, dirt=.35)
stuffs.add("owned_sheet", "metal_paint", 1., rough=.8, two=True)
SIDES = ("front", "left", "back", "right")


@contextmanager
def tin_is(m, name):
    """All that is drawn in "tin" in here gets the stuff of that name instead."""
    before = m.piles.pop("tin", None)
    try:
        yield
    finally:
        if "tin" in m.piles:
            mine = m.piles.pop("tin")
            if name in m.piles:
                raise ValueError(f"{name} has been drawn with already")
            m.piles[name] = mine
        if before is not None:
            m.piles["tin"] = before


class Shell:
    """A rectangular building: where its walls stand, and the frame of each from outside and from the room."""

    def __init__(self, x0, x1, y0, y1, thick):
        self.box, self.thick = (x0, x1, y0, y1), thick
        t = thick
        self.ins = (x0 + t, x1 - t, y0 + t, y1 - t)

    def line(self, side, inner=False):
        """From where to where a wall runs, left to right for somebody who looks at it."""
        x0, x1, y0, y1 = self.ins if inner else self.box
        a, b = dict(front=((x1, y1), (x0, y1)), left=((x0, y1), (x0, y0)), back=((x0, y0), (x1, y0)), right=((x1, y0), (x1, y1)))[side]
        return (b, a) if inner else (a, b)

    def spot(self, side, u, inner=False):
        """Where a place on a wall, given as the house's own x or y, lies along its frame."""
        return abs(u - self.line(side, inner)[0][0 if side in ("front", "back") else 1])

    def holes(self, side, things, inner=False, more=0.):
        """The openings of a wall in its frame: things are (x or y, height, window)."""
        out = []
        for u, z, thing in things:
            at = self.spot(side, u, inner)
            a, b, c, d = thing.hole(at, z)
            out.append((a - more, b - more * (b > .9), c + more, d + more))
        return out


def boarded(m, long, z0, z1, holes=(), tint="white", wide=.17, age=0., skirt=.17, crown=.12, trim=None, x0=0., broken=()):
    """A wall of upright boards from floor to ceiling, with a skirting board and a moulding under the ceiling."""
    planks(m, slab(long - x0, z1 - z0, z0) + (x0, 0), holes, tint, wide, .012, gap=.003, stuff="smooth", age=age, vary=.016, cut=3.)
    edges(m, x0, long, z0, z1, holes, trim or tint, skirt, crown, .012, broken)


def plain(m, long, z0, z1, holes=(), tint="white", stuff="smooth", cut=1., skirt=.1, crown=0., trim=None, x0=0.):
    """A smooth wall, the same way."""
    panel(m, stuff, slab(long - x0, z1 - z0, z0) + (x0, 0), holes, cut=cut, tint=tint)
    edges(m, x0, long, z0, z1, holes, trim or tint, skirt, crown, 0.)


def edges(m, x0, x1, z0, z1, holes, tint, skirt, crown, off, broken=()):
    """Skirting between the doors, and a moulding of three steps under the ceiling, which stops where broken says (from, to)."""
    runs = between(x0, x1, [(a, c) for a, b, c, _ in holes if b <= z0 + .05])
    if skirt:
        strips(m, runs, off + .018, z0 - .03, z0 + skirt, tint), strips(m, runs, off + .03, z0 - .03, z0 + .03, tint)          # down past the floor, or one sees in under them
    if crown:
        runs = between(x0, x1, [broken] if broken else [])
        for out, low, top in ((.022, crown, crown * .55), (.05, crown * .55, .03), (.075, .03, 0)):
            strips(m, runs, off + out, z1 - low, z1 - top, tint, "klrb")


def strips(m, runs, out, z0, z1, tint, faces="klrt"):
    """Boards along a wall, one for each (from, to)."""
    if runs:
        blocks(m, "gloss", [(a, -out, z0) for a, _ in runs], [(b, 0, z1) for _, b in runs], faces, tint, .01)


def between(x0, x1, gaps):
    """What is left of a run from x0 to x1 beside the gaps in it."""
    stops = [x0, *(v for pair in sorted(gaps) for v in pair), x1]
    return [(a, b) for a, b in zip(stops[::2], stops[1::2]) if b - a > .03]


def casing(m, hole, tint="white", wide=.11, sill=True, off=.012, out=.022, deep=.06):
    """Boards round an opening as one sees them from the room, over the cut ends of the wall, and the jambs behind them."""
    a, b, c, d = hole
    jambs(m, (a + .006, b + .006, c - .006, d - .006), -off - out, deep, tint, "lrt")
    lo = [(a - wide, -off - out, b), (c - .009, -off - out, b), (a - wide - .015, -off - out - .006, d - .004)]
    hi = [(a + .009, 0, d), (c + wide, 0, d), (c + wide + .015, 0, d + wide)]
    blocks(m, "gloss", lo, hi, "klrtb", tint, .01)
    if sill:
        blocks(m, "gloss", [(a - wide - .03, -off - .075, b - .03), (a - wide, -off - out, b - .11)], [(c + wide + .03, deep, b + .004), (c + wide, 0, b - .03)], "klrtb", tint, .01)


def jambs(m, hole, y0, y1, tint="white", sides="lrt", stuff="gloss"):
    """The inside of an opening from y0 to y1."""
    a, b, c, d = hole
    faces = dict(l=((a, y0, b), (a, y1, b), (a, y1, d), (a, y0, d)), r=((c, y1, b), (c, y0, b), (c, y0, d), (c, y1, d)), t=((a, y0, d), (a, y1, d), (c, y1, d), (c, y0, d)), b=((a, y1, b), (a, y0, b), (c, y0, b), (c, y1, b)))
    m.quads(stuff, [faces[s] for s in sides], tint=tint)


def tin_hood(m, x, z, w, out=.95, tint="#8f9c94", iron="#2f3b38"):
    """A little roof of ribbed tin over a door, on two brackets of angle iron."""
    with m.at(x, 0, z):
        xs, rise = np.linspace(-w / 2, w / 2, 2 * round(w / .17) + 1), .3
        net = [[(u, -y, rise * (1 - y / out) + .012 * (k % 2)) for k, u in enumerate(xs)] for y in (out, 0)]
        m.both("seam", net, tint=tint, under="#7d857f"), box(m, "seam", (-w / 2, -.03, rise - .01), (w / 2, 0, rise + .1), bevel=0, hide="f", tint="#7d857f")
        for s in (-w / 2 + .15, w / 2 - .15):
            rod(m, "iron", (s, -.02, -.5), (s, -out + .08, .01), .018, 5, tint=iron), rod(m, "iron", (s, -.02, rise - .03), (s, -out + .04, .0), .018, 5, tint=iron), rod(m, "iron", (s, -.03, -.55), (s, -.03, rise), .018, 5, tint=iron)


# on the walls -------------------------------------------------------------------------------------------------

def framed(m, x, z, w, h, draw=None, wood="teak", tint=None, mat="#e9e4d6", bar=.03, y=-.013, margin=.05):
    """A picture in a frame: draw(m, w, h) paints it about its middle on flat shapes that lie one in front of the other."""
    with m.at(x, y, z):
        box(m, "smooth", (-w / 2, -.008, -h / 2), (w / 2, 0, h / 2), bevel=0, hide="f", tint=mat)
        lo = [(-w / 2 - bar, -.034, -h / 2 - bar), (-w / 2 - bar, -.034, h / 2), (-w / 2 - bar, -.034, -h / 2), (w / 2, -.034, -h / 2)]
        hi = [(w / 2 + bar, 0, -h / 2), (w / 2 + bar, 0, h / 2 + bar), (-w / 2, 0, h / 2), (w / 2 + bar, 0, h / 2)]
        blocks(m, wood, lo, hi, "klrtb", tint or "white", .02)
        if draw:
            draw(m, w - 2 * margin, h - 2 * margin)


def layer(y):
    """How far a shape lies in front of the wall: the painters count in half millimetres, which is too little for a game."""
    return -.011 + (y + .02) * 5


def flat(m, outline, tint, y=-.02, stuff="smooth"):
    """One flat shape of a picture, its corners (x, z) counter-clockwise as one sees it."""
    p, y = np.asarray(outline, float), layer(y)
    q = np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], -1)
    m.put(stuff, q, [(0, k, k + 1) for k in range(1, len(q) - 1)], np.repeat([[0., -1, 0]], len(q), 0), p, tint=tint)


def band(m, w, z0, z1, tint, y=-.02, wave=0., turns=2., phase=0.):
    """A strip of a picture from edge to edge, its upper edge straight or waving."""
    u, y = np.linspace(-w / 2, w / 2, 2 if not wave else 13), layer(y)
    top = z1 + wave * np.sin(u / w * turns * 2 * math.pi + phase)
    m.grid("smooth", [[(x, y, z0) for x in u], [(x, y, z) for x, z in zip(u, top)]], tint=tint)


def disc(m, x, z, r, tint, y=-.021, n=16, squash=1.):
    flat(m, circle(r, n, x, z) * (1, squash) + (0, z * (1 - squash)), tint, y)


def harbour(m, w, h, sky="#d9b98c", sea="#5f8f93", sail="#e9e2cf"):
    """Three boats in the evening, as the Sunday painters on the quay sell them."""
    band(m, w, -h / 2, h / 2, sky), band(m, w, .1 * h, .32 * h, "#e3cba4", -.0205, .03 * h, 1.3), disc(m, .22 * w, .16 * h, .075 * h, "#e08a55", -.021)
    band(m, w, -h / 2, .02 * h, sea, -.0215), band(m, w, -h / 2, -.2 * h, "#3f6f78", -.022, .02 * h, 3)
    for x, s in ((-.27, 1.), (.02, .7), (.34, .5)):
        for side, paint in ((1, sail), (-1, "#c9786a")):
            flat(m, np.array([(0, 0), (.13 * side, 0), (0, .36)])[::side] * s * h + (x * w, -.02 * h - .1 * h * (s - .5)), paint, -.0225)
        flat(m, np.array([(-.12, -.01), (-.08, -.06), (.1, -.06), (.15, -.01)]) * s * h + (x * w, -.02 * h - .1 * h * (s - .5)), "#4a3326", -.023)


def leafy(m, w, h, ground="#e6e0cc", green="#4f7a5a"):
    """A pressed fan palm on old paper."""
    band(m, w, -h / 2, h / 2, ground)
    for k, a in enumerate(np.linspace(-1.25, 1.25, 11)):
        tip = np.array([math.sin(a), math.cos(a)]) * h * (.5 - .09 * abs(a))
        side = np.array([tip[1], -tip[0]]) * .09
        flat(m, np.array([(0, 0), tip * .6 + side, tip, tip * .6 - side]) - (0, .1 * h), (green, "#678f5c")[k % 2], -.0205 - .0002 * k)
    flat(m, [(-.008, -.45 * h), (.008, -.45 * h), (.006, -.08 * h), (-.006, -.08 * h)], "#7a6a45", -.0235)


def bird(m, w, h):
    """A pink spoonbill wading."""
    band(m, w, -h / 2, h / 2, "#dfe3d6"), band(m, w, -h / 2, -.28 * h, "#9fb9b0", -.0205, .015 * h, 2)
    body = circle(1, 14) * (.19 * h, .12 * h) + (0, -.02 * h)
    flat(m, body, "#d98f93", -.021), flat(m, circle(1, 12) * (.13 * h, .065 * h) + (-.05 * h, -.01 * h), "#b9596a", -.0215)
    line = [(.13, .03), (.2, .1), (.17, .2), (.21, .27), (.28, .26), (.25, .2), (.27, .1), (.18, -.02)]
    for piece in ((0, 7, 6, 1), (1, 6, 5, 2), (2, 5, 4, 3)):          # the neck in pieces that are not hollow, or parts of it would turn their backs
        flat(m, np.array([line[k] for k in piece]) * h, "#e6c3bd", -.0217)
    flat(m, np.array([(.27, .255), (.4, .12), (.42, .15), (.29, .28)]) * h, "#8a8a7c", -.022)
    for x in (-.02, .05):
        flat(m, np.array([(x, -.36), (x + .012, -.36), (x + .012, -.1), (x, -.1)]) * h, "#8f4a4f", -.0208)


def books(m, x0, x1, y, z, high=.27):
    """A row of books with their backs to the room, here and there a gap. 8 triangles each."""
    at = x0
    while at < x1 - .05:
        w, h, d = m.rnd(.03, .075), high * m.rnd(.68, 1.), m.rnd(.12, .17)
        if m.chance(.04):
            at += m.rnd(.05, .14)
            continue
        paint = m.pick(("#7c3b33", "#33506a", "#c9b98f", "#3d5b46", "#8d8f8c", "#b98a34", "#e0d8c2", "#5f3d57", "#a9583c", "#2f2f33"))
        blocks(m, "smooth", [(at, y - d, z)], [(at + w, y, z + h)], "klrt", paint, .03)
        at += w + .002


def bookcase(m, x0, x1, z0, z1, deep, n, stuff="gloss", tint="white", t=.022):
    """An empty case of n shelves against a wall, in the wall's frame. Gives the heights its shelves lie at."""
    step = (z1 - z0) / n
    lo = [(x0, -deep, z0), (x1 - t, -deep, z0)] + [(x0 + t, -deep, z0 + step * k) for k in range(n + 1)]
    hi = [(x0 + t, 0, z1 + t), (x1, 0, z1 + t)] + [(x1 - t, 0, z0 + step * k + t) for k in range(n + 1)]
    blocks(m, stuff, lo, hi, "klrtb", tint, .015)
    m.quads(stuff, [[(x0, -.006, z0), (x1, -.006, z0), (x1, -.006, z1), (x0, -.006, z1)]], tint=tint)
    return [z0 + step * k + t for k in range(n)]


# lamps, plates, cloths ----------------------------------------------------------------------------------------

def standard_lamp(m, x, y, z=0., high=1.55, shade="#e9d9b0", stem="brass", lights=True, r=.2):
    """A lamp on a stand beside a chair."""
    lathe(m, stem, [(.15, 0), (.15, .015), (.03, .03), (.012, .05), (.012, high - .1), (0, high - .1)], x, y, z, 12, tint="gold" if stem == "brass" else "charcoal")
    glass(m, x, y, z + high - .2, r, .24, shade, lights)


def glass(m, x, y, z, r, high, shade="#e9d9b0", lights=True):
    """A lampshade that shines: cloth outside, the bulb a small lump of light in it."""
    lathe(m, "led", [(r * .72, high), (r, 0)], x, y, z, 16, tint=shade, fade=1.)
    lathe(m, "led", [(r * 1.01, 0), (r * .73, high)], x, y, z, 16, tint=shade)
    stuff, paint = lamps.glow(lights, "#ffe2ad")
    lathe(m, stuff, [(0, .03), (.045, .07), (.03, .13), (0, .15)], x, y, z, 8, tint=paint)


def flame(m, x, y, z, h, turn=0.):
    """One tongue of fire: two bent blades through one another, pale at the foot and red at the tip, and a shorter one inside."""
    c, s, lean = math.cos(math.radians(turn)), math.sin(math.radians(turn)), m.rnd(-.12, .12)
    wide, up = (.16, .24, .2, .1, .012), (0, .2, .45, .75, 1.)
    paint = np.array([light(v) for v in ("#ffc86a", "#ffa640", "#f07a22", "#c9481a", "#8f2a12")])
    for a, b in ((c, s), (-s, c)):
        rows = [[(x + (side * w * h + bend) * a, y + (side * w * h + bend) * b, z + v * h) for side in (-.5, .5)] for w, v, bend in zip(wide, up, (0, .1 * lean * h, .9 * lean * h, .4 * lean * h, 1.6 * lean * h))]
        m.both("led", rows, thick=.0003, tint=np.repeat(paint, 2, 0))


def bowl(m, x, y, z, r=.15, high=.07, tint="white", full=None, stuff="gloss"):
    """A bowl or a dish; full paints what lies in it."""
    lathe(m, stuff, [(0, .004), (r * .45, 0), (r * .8, high * .55), (r, high), (r * .95, high), (r * .72, high * .55), (r * .4, .012), (0, .012)], x, y, z, 16, tint=tint)
    for k in range(7 if full else 0):
        a = k * 1.05
        far = r * .48 * (k > 0)
        lathe(m, "smooth", [(0, -.036), (.03, -.02), (.037, .002), (.027, .026), (0, .035)], x + far * math.cos(a), y + far * math.sin(a), z + high * .9 + .02 * (k == 0), 7, tint=full if isinstance(full, str) else full[k % len(full)])


def vase(m, x, y, z, high=.3, r=.09, tint="sky", sprays=None, stuff="gloss"):
    lathe(m, stuff, [(0, 0), (r * .6, 0), (r, high * .35), (r * .85, high * .6), (r * .4, high * .85), (r * .5, high), (r * .4, high), (r * .3, high * .85), (0, high * .8)], x, y, z, 14, tint=tint)
    if sprays:
        with m.at(x, y, z + high * .85):
            sprays(m)


def plate(m, x, y, z, r=.13, tint="white"):
    lathe(m, "gloss", [(0, 0), (r * .6, 0), (r, .018), (r * .97, .022), (r * .62, .006), (0, .006)], x, y, z, 11, limit=70, tint=tint)


def round_rug(m, x, y, z, r, tints):
    """A braided rug of rings, each ring two fingers wide."""
    for k, paint in enumerate(tints):
        a, b = r * (1 - k / len(tints)), r * (1 - (k + 1) / len(tints))
        lathe(m, "canvas", [(a, .0), (a - .01, .012 + .0006 * k), (b, .012 + .0006 * k)], x, y, z, 30, limit=70, tint=paint)


def cushion(m, x, y, z, tint, size=.45, what="plain", turn=0., tip=-62., **rest):
    cloth.cushion(m, x, y, z, size, size, .14, what, tint, turn, tip, plain=True, **rest)


def records(m, x, y, z, turn=0., playing="#2b2b2d"):
    """A record player with its lid up and a sleeve leaning on it."""
    with m.at(x, y, z, turn=turn):
        box(m, "teak", (-.23, -.18, 0), (.23, .18, .11), bevel=.008)
        lathe(m, "rubber", [(.15, .112), (.15, .124), (.05, .125)], -.04, 0, 0, 20, tint=playing), lathe(m, "smooth", [(.05, .1255), (0, .1255)], -.04, 0, 0, 12, tint="#b9452f")
        rod(m, "chrome", (.17, .12, .14), (.06, -.05, .135), .005, 5, tint="silver"), lathe(m, "chrome", [(.025, .11), (.025, .145), (0, .145)], .17, .12, 0, 8, tint="silver")
        m.quads("glass", [[(-.23, .18, .11), (.23, .18, .11), (.23, .27, .44), (-.23, .27, .44)], [(.23, .18, .11), (-.23, .18, .11), (-.23, .27, .44), (.23, .27, .44)]], tint=(.5, .55, .6), fade=.3)


def sleeve(m, x, y, z, turn=0., tip=-12., paint=0):
    """A record's sleeve stood up against something."""
    back, sun, low = (("#d9a441", "#a5402c", "#2c4a5a"), ("#28656b", "#e8c98e", "#123a42"), ("#c9574c", "#f0e2c0", "#5a2333"))[paint % 3]
    with m.at(x, y, z, turn=turn, tip=tip):
        box(m, "smooth", (-.155, -.004, 0), (.155, .004, .31), bevel=0, tint=back)
        with m.at(0, 0, .155):
            disc(m, 0, .02, .08, sun, -.0055), band(m, .31, -.155, -.03, low, -.006, .012, 2.)


def tv(m, x, y, z, w=1.3, tint="#16181b", screen="#2b4a5c"):
    """A flat screen on a wall or a stand, its face to -y."""
    h = w * .57
    box(m, "plastic", (x - w / 2, y - .04, z), (x + w / 2, y, z + h), bevel=.006, tint=tint)
    m.quads("led", [[(x - w / 2 + .015, y - .0415, z + .02), (x + w / 2 - .015, y - .0415, z + .02), (x + w / 2 - .015, y - .0415, z + h - .015), (x - w / 2 + .015, y - .0415, z + h - .015)]], tint=screen)


def curtains(m, hole, floor_, tint="#efe9da", rod_stuff="brass", wide=.34, off=-.1, tied=.5):
    """A pair of linen curtains on a rod, tied back beside a window, in the frame of the wall it is in."""
    a, _, c, d = hole
    high = d + .14 - floor_
    rod(m, rod_stuff, (a - wide - .05, off, floor_ + high), (c + wide + .05, off, floor_ + high), .011, 6, tint="gold" if rod_stuff == "brass" else "charcoal")
    for s, x in ((-1, a - wide / 2 + .06), (1, c + wide / 2 - .06)):
        with m.at(x, off, floor_):
            cloth.drape(m, wide + .1, high - .01, .9, tied, s, tint=tint, cord=tint, rows=7, plain=True)

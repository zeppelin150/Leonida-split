"""What is seen through windows: pictures of curtains, blinds and rooms on the back of the glass. And the real thing, for openings you can look into:
curtains, blinds, shelves of bottles, tables, lamps, bar stools, shirts.

There are two pictures of 4096 x 2048. On the first, sixteen tall cells fill the top three quarters, two rows of eight, and four wide ones the rest
(pictures/rooms.py makes it). The second has sixteen wide ones, four across and four down (pictures/halls.py); places on it begin at 1 instead of 0.
"""
import contextlib
import math

import numpy as np

from shop.colour import shade as darker
from shop.mesh import net_normals
from shop.solids import beam, box, lathe, rod, tube

from .fittings import loop
from .lamps import glow
from .names import Names

TALL = ["sheer", "blind", "halfblind", "lamp", "drapes", "gap", "sill", "bamboo", "dark", "office", "kitchen", "papered", "boxes", "shade", "floral", "glow"]
WIDE = ["shop", "desks", "bar", "lobby"]
UNLIT = .3076, .6172, .3672, .7363          # a stretch of bare wall in the darkest of the pictures, for a house where nobody is
SHINES = .874, 1 - .375 - .371, 1., 1 - .375 - .004      # where the room called glow is
HALLS = ["grocer", "pharmacy", "dive", "jewels", "gallery", "cigars", "cafe", "icecream", "dining", "club", "barber", "clinic", "counter", "workshop", "suite", "living"]
GROUPS = dict(
    home=["sheer", "blind", "halfblind", "lamp", "drapes", "gap", "sill", "bamboo", "dark", "kitchen", "shade", "floral", "glow", "gap", "sheer", "halfblind"],
    poor=["sheer", "drapes", "papered", "boxes", "dark", "gap", "glow", "floral", "dark", "shade"],
    work=["office", "blind", "halfblind", "dark", "office"],
    hotel=["sheer", "drapes", "gap", "sheer", "lamp", "dark", "gap", "shade", "sheer", "glow"],
    tower=["desks", "desks", "office", "desks", "blind", "desks", "dark"])


def cell(m, room):
    """A room's place in its picture as left, bottom, right, top. room is a name out of TALL, WIDE or HALLS, or one of home, poor, work, hotel, tower, or a
    place found before; unlit is black with soot and dust and nothing in it, by night too (dark has furniture in it)."""
    if not isinstance(room, str):
        return room
    if room == "unlit":
        return UNLIT
    name = m.pick(GROUPS.get(room, [room]))
    if name in HALLS:
        row, col = divmod(HALLS.index(name), 4)
        return 1 + col / 4 + .002, 1 - row / 4 - .246, 1 + (col + 1) / 4 - .002, 1 - row / 4 - .004
    if name in WIDE:
        k = WIDE.index(name)
        return k / 4 + .002, .004, (k + 1) / 4 - .002, .246
    k = TALL.index(name)
    row, col = divmod(k, 8)
    top = 1 - row * .375
    return col / 8 + .002, top - .371, (col + 1) / 8 - .002, top - .004


def slice_of(place, a, b):
    """The part of a cell from a to b of its width, for a row of windows that look into one wide room."""
    u0, v0, u1, v1 = place
    return u0 + (u1 - u0) * a, v0, u0 + (u1 - u0) * b, v1


def glimpse(m, room, w, h):
    """What an ordinary window w by h shows: a tall picture whole, but of one from HALLS only as much as keeps its proportions."""
    place = cell(m, room)
    if place[0] < 1 or not isinstance(room, str):
        return place
    share = min(1., w / h / 2)
    at = m.rnd(0, 1 - share)
    return slice_of(place, at, at + share)


def seen(m, room, w, part=None, wide=3.4):
    """What a window w metres across shows of a room: part of a wide one (from, to, as shares of its width), or if that isn't given a share to suit w,
    half the time mirrored.
    """
    place = cell(m, room)
    if part is None:
        long = min(1., w / wide) if place[2] - place[0] > .2 else 1.
        part = (at := m.rnd(0, 1 - long), at + long)
        part = part if m.chance(.5) else part[::-1]
    return slice_of(place, *part)


def pane(m, place, x0, z0, x1, z1, frame, y=0., tone=1., tip=0., bow=.01):
    """One sheet of glass. frame is the whole window (x0, z0, x1, z1), so that neighbouring panes show one room. Its colour comes from glazed().

    No two sheets sit quite alike, and large ones belly out a little (bow): that is what breaks up the sky in them.
    """
    page, left = ("atlas_halls", 1) if min(place[0], place[2]) >= 1 else ("atlas_rooms", 0)
    u0, v0, u1, v1 = place[0] - left, place[1], place[2] - left, place[3]
    tone *= .3 if (v0, v1) == UNLIT[1::2] else 1.
    glass = np.asarray(getattr(m, "glass", (1., 1., 1.)), float)
    if (v0, v1) == SHINES[1::2] and min(u0, u1) > SHINES[0]:
        glass = glass / glass.max()                     # a lamp is on in there: the glass colours its light, but doesn't put it out
    fx, fz = lambda x: u0 + (u1 - u0) * (x - frame[0]) / (frame[2] - frame[0]), lambda z: v0 + (v1 - v0) * (z - frame[1]) / (frame[3] - frame[1])
    q = [(x0, y, z0), (x1, y, z0), (x1, y + tip, z1), (x0, y + tip, z1)]
    up = math.hypot(z1 - z0, tip) or 1.
    flat, side, rise = np.array([0, -(z1 - z0), tip]) / up, np.array([1., 0, 0]), np.array([0, tip, z1 - z0]) / up
    lean, nod = m.dice.normal(0, .004, 2)
    n = [flat + side * (bow * s + lean) + rise * (bow * t + nod) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.quads(page, [q], [(fx(x0), fz(z0)), (fx(x1), fz(z0)), (fx(x1), fz(z1)), (fx(x0), fz(z1))], [[v / np.linalg.norm(v) for v in n]], tint=tuple(tone * glass), fade=lot(m, frame))


GLASS = dict(bronze=(.78, .58, .40), blue=(.50, .68, .92), sea=(.62, .86, .80), smoke=(.50, .49, .47), rose=(.95, .66, .62))


@contextlib.contextmanager
def glazed(m, glass="bronze"):
    """Gives a colour to all panes drawn inside this: windows, doors, shop fronts, the office walls of modern.py. glass: bronze, blue, sea, smoke, rose, or
    how much of red, green and blue it lets through."""
    before, m.glass = getattr(m, "glass", (1., 1., 1.)), GLASS.get(glass, glass)
    yield
    m.glass = before


def lot(m, frame):
    """A window's own number from where it stands, the same for all its panes. The walkthrough lights some numbers at night."""
    if getattr(m, "number", None):
        return m.number
    at = m.turned @ np.array([(frame[0] + frame[2]) / 2, 0, (frame[1] + frame[3]) / 2]) + m.moved
    return .02 + .96 * (abs(math.sin(np.round(at, 2) @ (12.9898, 78.233, 37.719))) * 43758.5453 % 1)


@contextlib.contextmanager
def one_room(m, frame):
    """All glass drawn inside this is lit or dark together at night, as the windows of one shop are. Of several, one in the other, the outermost counts."""
    before, m.number = getattr(m, "number", None), lot(m, frame)
    yield
    m.number = before


# curtains and blinds ------------------------------------------------------------------------------------------

def cloth(m, x0, x1, z0, z1, y=.09, tint="white", folds=6, deep=.03, stuff="canvas", tie=None, out=-1, fine=(8, 7), thin=None, paint=None):
    """A curtain in real folds, 580 triangles with six of them. tie is the height where it is held back, out the side it is held to. fine: cuts across each fold, and up.

    thin lets light through, more where the cloth faces you; paint(u, v) gives the light values of a pattern.
    """
    u, v = np.meshgrid(np.linspace(0, 1, folds * fine[0] + 1), np.linspace(0, 1, fine[1]))
    bend = lambda how: np.interp(u, np.linspace(0, 1, folds + 2), m.dice.normal(0, how, folds + 2))
    a = 2 * np.pi * folds * u + bend(.8) + bend(1.1) * (1 - v) ** 1.5
    way = deep * np.exp(bend(.28)) * (.65 + .6 * (1 - v)) * (np.sin(a) + .35 * np.sin(2 * a + 1.1 + bend(.6)) * (1 - v) + .25 * np.sin(a * .37 + 2))
    s, z = u + .13 / folds * np.sin(2 * a), z0 + (z1 - z0) * v
    if tie:
        narrow = np.where(z > tie, 1 - .64 * np.sin(np.clip((z1 - z) / max(z1 - tie, .05), 0, 1) * np.pi / 2) ** 1.7, .36 + .2 * np.clip((tie - z) / .5, 0, 1) ** .7)
        s, way = (s * narrow if out < 0 else 1 - (1 - s) * narrow), way * (.5 + .5 * narrow)
    p = np.stack([x0 + (x1 - x0) * s, y + way, z], -1)
    look = dict(tint=tint if paint is None else paint(u * (x1 - x0) * 1.7, z).reshape(-1, 3))
    if thin:
        hem = np.where((z < z0 + .09) | (u < .012) | (u > .988), .5, 1.)
        look["fade"] = (1 - ((1 - thin) ** (1 / np.clip(np.abs(net_normals(p)[..., 1]), .12, 1))) * hem).ravel()
    m.grid(stuff, p, **look)


def blind(m, x0, x1, z0, z1, y=.07, tint="white", tip=54, pitch=.05, wide=.055, skew=0., bent=.04, fine=(3, 2), stuff="plastic", cords=True):
    """A venetian blind hanging from z1 down to z0, 200 triangles at 1 by 1.2 m. skew lets one end hang lower, bent is the share of kinked slats. fine: cuts along a slat and across it."""
    xs, count = np.linspace(x0, x1, fine[0]), int((z1 - z0 - .05) / pitch)
    c = np.linspace(-.5, .5, fine[1]) * wide
    for k in range(count):
        t, drop = math.radians(tip + m.dice.normal(0, 1.6)), skew * k / count * (xs - x0) / (x1 - x0)
        kink = m.rnd(.3, .8) * pitch * np.maximum(0, 1 - np.abs(xs - m.rnd(x0, x1)) / .07) if m.chance(bent) else 0
        up = .07 * wide * (1 - (2 * c / wide) ** 2)
        m.grid(stuff, np.array([np.stack([xs, y + d * math.cos(t) - h * math.sin(t) + 0 * xs, z1 - .04 - k * pitch + d * math.sin(t) + h * math.cos(t) - drop - kink], -1)
                                for d, h in zip(c, up)]), tint=tint, vary=.02)
    box(m, stuff, (x0, y - wide * .6, z1 - .035), (x1, y + wide * .6, z1), bevel=.004, tint=tint)
    with m.at(x0, y, z0, lean=math.degrees(skew / (x1 - x0))):
        box(m, stuff, (0, -wide / 2, 0), (x1 - x0, wide / 2, .02), bevel=.004, tint=tint)
    if cords:
        for x in np.linspace(x0 + .1, x1 - .1, 2 if x1 - x0 < 1.2 else 4):
            beam(m, "canvas", (x, y - wide * .55, z0), (x, y - wide * .55, z1), .003, .0015, up=(0, -1, 0), bevel=0, tint="chalk", cut=9)


# things on shelves: each stands with its left end at x and says how much room it took --------------------------

INKS = ("oxblood", "navy", "olive", "tan", "slate", "bone", "brick", "teal", "mustard", "charcoal", "chalk")
GLASSES = ("#20402c", "#6b3f16", "#8a5a1c", "#2c4a52", "#a9b9b4", "#3a1a12", "#1b2a22")
LABELS = ("bone", "cream", "chalk", "mustard", "brick", "bone", "navy")
THIN = .001                                            # how far a label stands out from its bottle: enough not to flicker, too little to look behind
SHIRTS = ("aqua", "coral", "white", "navy", "butter", "conch", "seafoam", "orange", "sky", "white")


def bottle(m, x, y, z, high=.28, seg=7, tint=None):
    """A bottle with a label. 90 triangles; flask() is the light one."""
    r, k = high * m.rnd(.13, .17), m.rnd(.5, .62)
    lathe(m, "plastic", [(r, 0), (r, high * k), (r * .36, high * (k + .18)), (r * .33, high * .94), (r * .45, high * .94), (r * .45, high), (0, high)], x + r, y, z, seg, tint=tint or m.pick(GLASSES))
    lathe(m, "smooth", [(r + THIN, high * .16), (r + THIN, high * .42)], x + r, y, z, seg, tint=m.pick(LABELS))
    return r * 2 + m.rnd(.008, .03)


def jar(m, x, y, z, high=.28, seg=7):
    """A jar or a tin with a lid. 63 triangles; crock() is the light one."""
    r, h = m.rnd(.035, .06), high * m.rnd(.35, .75)
    lathe(m, "plastic", [(r, 0), (r, h * .82), (r * .92, h * .84), (r * .96, h * .85), (r * .96, h), (0, h)], x + r, y, z, seg, tint=m.pick(LABELS))
    return r * 2 + m.rnd(.01, .05)


def cups(m, x, y, z, high=.28, seg=8):
    """Paper cups, one pile upside down. 100 to 180 triangles; pile() is the light one."""
    at, r, tint = z, .043, m.pick(("white", "chalk", "aqua", "brick"))
    for k in range(max(1, int((high * m.rnd(.5, .95) - .07) / .016))):
        lathe(m, "smooth", [(r, 0), (r * .97, .016)], x + r, y, at, seg, tint=tint, vary=.04)
        at += .016
    lathe(m, "smooth", [(r, 0), (r * .7, .09), (0, .09)], x + r, y, at, seg, tint=tint)
    return r * 2 + m.rnd(.01, .03)


def book(m, x, y, z, high=.28, seg=0):
    """A book, its back to the front. 38 triangles; spine() is the light one."""
    wide = m.rnd(.018, .045)
    box(m, "canvas", (x, y - .08, z), (x + wide, y + .05, z + high * m.rnd(.72, .98)), bevel=.003, hide="fb", tint=m.pick(INKS), vary=.1)
    return wide + (.05 if m.chance(.06) else .001)


def carton(m, x, y, z, high=.28, seg=0):
    """A packet or a tin box with a label. 44 triangles; packet() is the light one."""
    wide, h = m.rnd(.08, .22), high * m.rnd(.5, .95)
    box(m, "smooth", (x, y - .1, z), (x + wide, y + .08, z + h), bevel=.003, hide="b", tint=m.pick(INKS), vary=.1)
    m.quads("smooth", [[(x + wide * .15, y - .103, z + h * .3), (x + wide * .85, y - .103, z + h * .3), (x + wide * .85, y - .103, z + h * .7), (x + wide * .15, y - .103, z + h * .7)]], tint=m.pick(LABELS))
    return wide + m.rnd(.005, .03)


def shirts(m, x, y, z, high=.28, seg=0):
    """A pile of folded shirts. 38 triangles each; folded() is the light one."""
    for at in np.arange(z, z + high * m.rnd(.5, .85), .033):
        box(m, "canvas", (x + m.rnd(0, .01), y - .14, at), (x + .25 - m.rnd(0, .01), y + .1, at + .032), bevel=.01, hide="fb", tint=m.pick(SHIRTS), vary=.05)
    return .29


def binder(m, x, y, z, high=.28, seg=0):
    """An office file with a label on its back. 40 triangles."""
    box(m, "plastic", (x, y - .1, z), (x + .07, y + .1, z + .3), bevel=.003, hide="fb", tint=m.pick(("charcoal", "navy", "white", "oxblood")), vary=.08)
    m.quads("smooth", [[(x + a, y - .103, z + b) for a, b in ((.015, .14), (.055, .14), (.055, .24), (.015, .24))]], tint="white")
    return .073


# and the same for rows of many, seen across a counter or through a window ---------------------------------------

def flask(m, x, y, z, high=.28, seg=5):
    """A light bottle(). 45 triangles for 90."""
    r, k = high * m.rnd(.13, .17), m.rnd(.5, .62)
    lathe(m, "plastic", [(r, 0), (r, high * k), (r * .38, high * (k + .2)), (r * .38, high), (0, high)], x + r, y, z, 5, limit=85, tint=m.pick(GLASSES))
    lathe(m, "smooth", [(r + THIN, high * .15), (r + THIN, high * .42)], x + r, y, z, 5, tint=m.pick(LABELS))
    return r * 2 + m.rnd(.008, .03)


def crock(m, x, y, z, high=.28, seg=6):
    """A light jar(). 40 triangles for 60."""
    r, h = m.rnd(.035, .06), high * m.rnd(.35, .75)
    lathe(m, "plastic", [(r, 0), (r, h * .82), (r * .88, h * .86), (r * .88, h), (0, h)], x + r, y, z, 6, limit=70, tint=m.pick(LABELS))
    return r * 2 + m.rnd(.01, .05)


def pile(m, x, y, z, high=.28, seg=6):
    """Light cups(). 30 triangles for 130."""
    r, h = .043, high * m.rnd(.5, .95)
    lathe(m, "smooth", [(r, 0), (r, h - .09), (r * .7, h), (0, h)], x + r, y, z, 6, limit=60, tint=m.pick(("white", "chalk", "aqua", "brick")))
    return r * 2 + m.rnd(.01, .03)


def packet(m, x, y, z, high=.28, seg=0):
    """A light carton(). 12 triangles for 40."""
    w, h = m.rnd(.08, .22), high * m.rnd(.5, .95)
    box(m, "smooth", (x, y - .1, z), (x + w, y + .08, z + h), bevel=0, hide="b", tint=m.pick(INKS), vary=.1)
    m.quads("smooth", [[(x + w * .15, y - .103, z + h * .3), (x + w * .85, y - .103, z + h * .3), (x + w * .85, y - .103, z + h * .7), (x + w * .15, y - .103, z + h * .7)]], tint=m.pick(LABELS))
    return w + m.rnd(.005, .03)


def folded(m, x, y, z, high=.28, seg=0):
    """Light shirts(). 8 triangles each for 40."""
    for at in np.arange(z, z + high * m.rnd(.5, .85), .045):
        box(m, "canvas", (x + m.rnd(0, .01), y - .14, at), (x + .25 - m.rnd(0, .01), y + .1, at + .043), bevel=0, hide="fb", tint=m.pick(SHIRTS), vary=.05)
    return .29


def spine(m, x, y, z, high=.28, seg=0):
    """A light book(). 8 triangles for 30."""
    wide = m.rnd(.025, .055)
    box(m, "canvas", (x, y - .08, z), (x + wide, y + .05, z + high * m.rnd(.72, .98)), bevel=0, hide="fb", tint=m.pick(INKS), vary=.1)
    return wide + (.05 if m.chance(.06) else .001)


SPIRITS = ("#8a5524", "#2f5a38", "#cfdad6", "#b06a2c", "#93332c", "#dcc678", "#3f6f9a", "#ece7da")


def spirit(m, x, y, z, high=.28, seg=0):
    """The front half of a bottle, for the wall behind a bar where nobody sees its back. 24 triangles."""
    r, h, k = high * m.rnd(.12, .15), high * m.rnd(.8, 1.), m.rnd(.5, .66)
    lathe(m, "plastic", [(r, 0), (r, h * k), (r * .36, h * (k + .16)), (r * .36, h)], x + r, y, z, 4, limit=70, first=180, sweep=180, tint=m.pick(SPIRITS), vary=.1)
    return r * 2 + m.rnd(.008, .03)


LIGHT = dict(bottle=flask, jar=crock, cups=pile, book=spine, carton=packet, shirts=folded)
THINGS = Names("goods", dict(bottle=bottle, jar=jar, cups=cups, book=book, carton=carton, shirts=shirts, binder=binder, flask=flask, crock=crock, pile=pile, packet=packet, folded=folded, spine=spine, spirit=spirit))


def row(m, x0, x1, y, z, kinds=("bottle",), high=.28, seg=7, gaps=.08, plain=False):
    """Things side by side from x0 to x1, standing on z. 250 (cartons) to 1,200 (cups) triangles a metre, plain 80 to 450. kinds: bottle, jar, cups, book (970 a
    metre), carton, shirts, binder; spine: books at 175 a metre; spirit: half bottles with their backs to a wall, 250; of trades.GOODS bread, buns, cake, record,
    magazine, pencils, shoes, sunhat, necklace, watch, vase, radio, 30 to 600. gaps is how often one is missing."""
    from .trades import GOODS, ROOM, stood                       # it is made of this file's parts, so it can't be loaded before them
    x, k, things = x0, 0, Names("goods", GOODS | THINGS | (LIGHT if plain else {}))
    while x < x1 - ROOM.get(kinds[k % len(kinds)], .06):
        x += stood(m, things[kinds[k % len(kinds)]], x, x1, y, z, high, seg) + (.1 if m.chance(gaps) else 0)
        k += 1


def shelves(m, x0, x1, z0, z1, y=0., rows=(("bottle",), ("jar", "carton")), deep=.28, stuff="varnish", tint=None, back=True, seg=7, plain=False):
    """A case of shelves, its front edge at y. rows says what stands on each shelf, from the bottom up, in the kinds row() knows. 1,500 triangles with two
    rows 1.2 m long, plain 700."""
    soft = 0 if plain else .003
    for x in (x0, x1):
        box(m, stuff, (x - .012, y, z0), (x + .012, y + deep, z1), bevel=soft, tint=tint)
    if back:
        far = y + deep + .002                                                                         # 2 mm behind the edges of its shelves
        board = [(x0, far, z0), (x1, far, z0), (x1, far, z1), (x0, far, z1)]
        m.quads(stuff, [board, board[::-1]], tint=tint)
    step = (z1 - z0) / max(1, len(rows))
    for k in range(len(rows) + 1):
        box(m, stuff, (x0, y, z0 + k * step - .012), (x1, y + deep, z0 + k * step + .012), bevel=soft, tint=tint)
    for k, kinds in enumerate(rows):
        row(m, x0 + .03, x1, y + .13, z0 + k * step + .012, kinds, min(step - .05, .34), seg, plain=plain)


def pendant(m, x, y, z, drop=.4, r=.14, tint="teal", lit=True, seg=12, lights=True):
    """A lamp on a cord, its rim at z: a tin shade with a bulb in it. lit=False: it is out; lights=False: it only glows. 220 triangles."""
    stuff, paint = glow(lights, "white") if lit else ("plastic", "white")
    rod(m, "plastic", (x, y, z + r), (x, y, z + r + drop), .004, 5, end="none", tint="charcoal")
    lathe(m, "steel", [(r, 0), (r * 1.02, .01), (r * .8, r * .45), (r * .3, r * .8), (r * .26, r * 1.15), (0, r * 1.2)], x, y, z, seg, tint=tint)
    lathe(m, "steel", [(0, r * .76), (r * .28, r * .76), (r * .77, r * .42), (r, 0)], x, y, z, seg, tint="white")
    lathe(m, stuff, [(0, -.01), (r * .22, r * .06), (r * .26, r * .22), (r * .14, r * .6)], x, y, z, 8, tint=paint)


# furniture ----------------------------------------------------------------------------------------------------

def sheet(m, stuff, x0, x1, z0, z1, y, tint=None):
    """A flat thing facing -y: a poster, a label, a lit panel. 2 triangles."""
    m.quads(stuff, [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], tint=tint)


def frame(m, x, z, wide=.5, high=.4, y=0., wood="varnish"):
    """A picture on a wall: a few soft shapes under glass. 50 triangles."""
    box(m, wood, (x - wide / 2, y - .03, z - high / 2), (x + wide / 2, y, z + high / 2), hide="f")
    sheet(m, "smooth", x - wide / 2 + .025, x + wide / 2 - .025, z - high / 2 + .025, z + high / 2 - .025, y - .033, "bone")
    low = z - high / 2 + .06
    for share, ink in ((.3, "slate"), (.2, "sand"), (.28, "sky")):
        sheet(m, "smooth", x - wide / 2 + .06, x + wide / 2 - .06, low, low + share * high, y - .036, ink)
        low += share * high


def menu(m, x, y, z, w, h):
    """A blackboard on a wall with lines of chalk on it, no letter of which can be read; x, z is its left bottom corner. 50 to 70 triangles."""
    box(m, "varnish", (x, y - .02, z), (x + w, y, z + h), bevel=.004, hide="f")
    sheet(m, "smooth", x + .03, x + w - .03, z + .03, z + h - .03, y - .024, "#22302b")
    sheet(m, "smooth", x + w * .25, x + w * .75, z + h - .13, z + h - .085, y - .027, "butter")
    for k, at in enumerate(np.arange(z + .07, z + h - .17, .065)):
        sheet(m, "smooth", x + .07, x + .07 + w * m.rnd(.3, .55), at, at + .018, y - .027, m.pick(("chalk", "chalk", "aqua", "conch")))
        sheet(m, "smooth", x + w - .16, x + w - .07, at, at + .018, y - .027, "chalk")


def legs(m, x, y, wide, deep, high, t=.045, stuff="varnish", tint=None):
    """Four square legs under a top. 110 triangles."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = x + sx * (wide / 2 - t), y + sy * (deep / 2 - t)
            beam(m, stuff, (*at, 0), (*at, high), t, t, bevel=.003, cut=9, tint=tint)


def table(m, x=0., y=0., wide=.9, deep=.5, high=.72, stuff="varnish", tint=None):
    """A plain table. 156 triangles; furniture_light.table takes 86."""
    box(m, stuff, (x - wide / 2, y - deep / 2, high - .035), (x + wide / 2, y + deep / 2, high), bevel=.008, tint=tint)
    legs(m, x, y, wide, deep, high - .03, stuff=stuff, tint=tint)


def chair(m, x=0., y=0., turn=0., stuff="varnish", tint=None):
    """A slat-backed chair facing -y. 300 triangles; furniture_light.chair has cheaper ones."""
    with m.at(x, y, 0, turn=turn):
        table(m, 0, 0, .43, .43, .46, stuff, tint)
        for s in (-1, 1):
            beam(m, stuff, (s * .18, .18, .4), (s * .18, .25, .95), .035, .035, cut=9, tint=tint)
        for z in (.62, .76, .9):
            beam(m, stuff, (-.18, .2 + z * .05, z), (.18, .2 + z * .05, z), .07, .015, up=(0, -1, 0), bevel=.003, tint=tint)


def sofa(m, x=0., y=0., wide=1.8, tint="teal", turn=0., pillow="mustard"):
    """A settee facing -y, with one cushion lying askew. 410 triangles; furniture_light.sofa is cheaper."""
    half = wide / 2
    blocks = [(.03 - half, -.42, .1, half - .03, .41, .36, .05), (.04 - half, .14, .3, half - .04, .44, .88, .09), (-half, -.45, .1, .2 - half, .4, .62, .08), (half - .2, -.45, .1, half, .4, .62, .08)]
    for a, b in ((.205 - half, -.004), (.004, half - .205)):                     # clear of the arms
        blocks += [(a, -.44, .34, b, .2, .5, .05), (a, .02, .48, b, .24, .9, .07)]
    with m.at(x, y, 0, turn=turn):
        for x0, y0, z0, x1, y1, z1, soft in blocks:
            box(m, "canvas", (x0, y0, z0), (x1, y1, z1), bevel=soft, tint=tint, vary=.02)
        with m.at(-wide * .28, -.02, .68, tip=-18, lean=14):
            box(m, "canvas", (-.2, -.06, -.18), (.2, .06, .2), bevel=.06, tint=pillow)


def lamp(m, x=0., y=0., z=0., high=.55, tint="teal", r=.16, glow=None, seg=16):
    """A table lamp. glow names the stuff of its shade when it is on: "lamp", or "led" if it lights nothing round it. 350 triangles."""
    lathe(m, "gloss", [(.07, 0), (.075, .012), (.03, .03), (.06, .09), (.082, .17), (.05, .26), (.014, .3), (.011, high * .7)], x, y, z, seg, tint=tint)
    lathe(m, glow or "canvas", [(r, high * .55), (r * .66, high)], x, y, z, seg, tint="cream")
    lathe(m, glow or "canvas", [(r * .66, high), (r * .64, high - .004), (r * .98, high * .555), (r, high * .55)], x, y, z, seg, tint="white")


def fan(m, x=0., y=0., z=2.2, r=.62, turn=18, drop=.6, wood="varnish", tint=None):
    """A ceiling fan with a glass bowl under it, hanging drop below the ceiling. 400 triangles."""
    rod(m, "brass", (x, y, z), (x, y, z + drop), .012, 8, end="none", tint="gold")
    lathe(m, "brass", [(.03, 0), (.09, .02), (.1, .07), (.05, .11), (0, .115)], x, y, z, 14, tint="gold")
    lathe(m, "plastic", [(0, -.1), (.06, -.085), (.085, -.03), (.06, .01)], x, y, z, 14, tint="white")
    for k in range(5):
        with m.at(x, y, z + .05, turn=turn + k * 72):
            with m.at(.12, 0, 0, tip=12):
                box(m, wood, (0, -.06, -.004), (r, .06, .004), bevel=.002, cut=9, tint=tint)


def desk(m, x=0., y=0., wide=1.5, screens=1, glow="plastic"):
    """An office desk seen over the worker's shoulder: screens, paper, a chair. 440 triangles. glow names the stuff of a screen that is on: led."""
    with m.at(x, y):
        table(m, 0, 0, wide, .75, .74, "ply", "bone")
        box(m, "plastic", (.04 - wide / 2, -.34, .1), (.42 - wide / 2, .34, .7), tint="silver")
        for k in range(screens):
            c = (k - (screens - 1) / 2) * .6 + .12
            box(m, "plastic", (c - .27, .1, .88), (c + .27, .13, 1.22), bevel=.004, tint="charcoal")
            sheet(m, glow, c - .255, c + .255, .9, 1.205, .0988, "slate" if glow == "plastic" else "gunmetal")
            box(m, "plastic", (c - .03, .11, .74), (c + .03, .15, .9), bevel=0, tint="charcoal")
            for z, x0, x1 in ((1.15, -.23, .1), (1.1, -.23, -.02), (1.05, -.23, .05), (1., -.23, -.08), (.95, -.23, .02)):
                sheet(m, "plastic", c + x0, c + x1, z, z + .016, .0976, "charcoal")
            sheet(m, "plastic", c + .13, c + .23, .93, 1.17, .0976, "charcoal")
        box(m, "smooth", (-.5, -.2, .74), (-.28, .1, .74 + m.rnd(.01, .08)), bevel=.002, tint="white")
        with m.at(m.rnd(0, .3), -.5, turn=m.rnd(-25, 25)):
            box(m, "canvas", (-.23, -.22, .42), (.23, .22, .5), bevel=.03, tint="charcoal")
            box(m, "canvas", (-.21, -.27, .56), (.21, -.21, 1.02), bevel=.03, tint="charcoal")
            lathe(m, "plastic", [(.26, .05), (.05, .09), (.03, .42)], 0, 0, 0, 10, tint="charcoal")


def stool(m, x=0., y=0., high=.76, kind="wood", tint=None, turn=None):
    """A bar stool. kind: wood (four splayed legs and rungs), chrome (a padded seat on a pillar), drum (an upturned keg). 350, 730 and 610 triangles."""
    with m.at(x, y, 0, turn=m.rnd(0, 360) if turn is None else turn):
        STOOLS[kind](m, high, tint)


def _wooden(m, high, tint):
    stuff = "gloss" if tint else "varnish"
    lathe(m, stuff, [(0, high - .04), (.155, high - .04), (.172, high - .03), (.175, high - .012), (.16, high), (.1, high - .006), (0, high - .01)], seg=16, tint=tint)
    spot = lambda k, z: (np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)][k % 4]) * (.17 - .07 * z / high)).tolist() + [z]
    for k in range(4):
        rod(m, stuff, spot(k, 0), spot(k, high - .035), .0165, 7, tint=tint)
        for z in (.2 + .05 * (k % 2), .46 + .05 * (k % 2))[:1 + (high > .6)]:
            rod(m, stuff, spot(k, z), spot(k + 1, z), .011, 6, end="none", tint=tint)


def _chromed(m, high, tint):
    lathe(m, "chrome", [(.2, 0), (.2, .008), (.17, .022), (.05, .04), (.03, .06), (.03, high - .13), (.05, high - .1)], seg=18, tint="silver")
    foot = min(.26, high * .45)
    loop(m, "chrome", [(.17 * math.cos(a), .17 * math.sin(a), foot) for a in np.linspace(0, 2 * math.pi, 19)], .011, 6, "silver")
    for k in range(3):
        rod(m, "chrome", (0, 0, foot - .02), (.17 * math.cos(k * 2.1), .17 * math.sin(k * 2.1), foot), .008, 5, end="none", tint="silver")
    lathe(m, "chrome", [(.05, high - .1), (.17, high - .09), (.178, high - .075), (.178, high - .055), (.17, high - .05)], seg=18, tint="silver")
    lathe(m, "plastic", [(.172, high - .055), (.182, high - .035), (.172, high - .012), (.14, high), (0, high + .004)], seg=18, limit=60, tint=tint or "brick")


def _keg(m, high, tint):
    """A steel keg with a round of wood on it."""
    h = high - .04
    hoops = [(.195, h * .3), (.205, h * .33), (.195, h * .36), (.195, h * .64), (.205, h * .67), (.195, h * .7)]
    lathe(m, "chrome", [(.15, 0), (.17, .01), (.17, .06), (.19, .1), *hoops, (.19, h - .1), (.17, h - .06), (.17, h - .01), (.15, h)], seg=18, tint="#9a9d9b")
    lathe(m, "gloss" if tint else "varnish", [(0, h), (.19, h), (.2, h + .008), (.2, h + .034), (.19, h + .04), (0, h + .04)], seg=18, tint=tint)


STOOLS = dict(wood=_wooden, chrome=_chromed, drum=_keg)


def tee(m, x=0., y=0., z=1.3, tint="aqua", stand=None, turn=None):
    """A shirt on a dummy, its front to -y. z is the middle of its chest, stand how far below that the foot is. 380 triangles, its stand 80 more."""
    hoop = lambda a, at, n, wide, deep, k: [(at[0] + wide * n[0] * math.cos(t), deep * math.sin(t), at[1] + wide * n[1] * math.cos(t)) for t in a + .12 * np.sin(5 * a + k)]
    around, arm = np.linspace(0, 2 * np.pi, 15), np.linspace(0, 2 * np.pi, 10)
    body = [(-.35, .225, .115), (-.33, .24, .12), (-.1, .215, .12), (.1, .235, .13), (.22, .225, .11), (.285, .16, .08), (.325, .085, .06)]
    sleeve = [((.283, .03), .06, .055), ((.29, .0), .085, .08), ((.232, .15), .08, .086), ((.145, .205), .06, .08)]
    with m.at(x, y, z, turn=m.rnd(-22, 22) if turn is None else turn):
        m.grid("canvas", np.array([hoop(around, (0, h), (1, 0), w, d, h * 9) for h, w, d in body]), tint=tint, vary=.04)
        m.grid("canvas", np.array([hoop(around, (0, h), (1, 0), w, d, 3) for h, w, d in ((.312, .1, .07), (.342, .076, .056))]), tint=darker(tint, .72))
        for flip in (False, True):
            with m.at(mirror=flip):
                m.grid("canvas", np.array([hoop(arm, at, (.9, .44), w, d, flip) for at, w, d in sleeve]), tint=tint, vary=.04)
        lathe(m, "plastic", [(.06, .28), (.05, .36), (.045, .43), (0, .44)], 0, 0, 0, 10, tint="bone")
        _print(m)
        if stand:
            rod(m, "chrome", (0, 0, -stand), (0, 0, -.33), .014, 7, end="none")
            lathe(m, "chrome", [(.13, 0), (.13, .01), (.03, .025), (0, .03)], 0, 0, -stand, 14)


def _print(m):
    """A sun going down in the sea, across the chest and bent round it, or one would see behind it from the side."""
    ink = m.pick(("white", "navy", "mustard", "brick"))
    for xs, low, top in (([-.075, -.066, -.038, 0, .038, .066, .075], .05, .075), (np.linspace(-.09, .09, 5), .027, 0), (np.linspace(-.07, .07, 5), .007, 0)):
        y, high = -.135 * np.sqrt(1 - (np.array(xs) / .225) ** 2), low + (np.sqrt(np.maximum(top ** 2 - np.square(xs), 0)) if top else .01 + 0 * xs)
        m.grid("smooth", np.stack([np.stack([xs, y, 0 * y + z], -1) for z in (low, high)]), np.broadcast_to((0., -1, 0), (2, len(xs), 3)), tint=ink)


def hat(m, x=0., y=0., z=1., tint="straw", seg=16, stuff="wicker"):
    """A straw hat on a stand, its brim at z. 200 triangles."""
    lathe(m, stuff, [(0, 0), (.2, 0), (.13, .015), (.095, .02), (.085, .1), (.05, .125), (0, .125)], x, y, z, seg, tint=tint)
    lathe(m, "canvas", [(.097, .024), (.094, .05)], x, y, z, seg, tint=m.pick(("navy", "coral", "teal")))
    rod(m, "chrome", (x, y, 0), (x, y, z), .012, 6, end="none")

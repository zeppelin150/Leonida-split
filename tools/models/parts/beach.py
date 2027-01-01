"""What people take to the water and what the water leaves behind: surfboards, kayaks, paddles, masks, fins and air tanks, things to lie on in the sea, a slide, a shower; bleached
trunks, glass floats in their net, sand blown over the boards.

Boards, boats and inflatable birds lie along y, their bow or beak to +y, their bottom at z. rise turns a board or a boat up on its stern, which then stands at x, y, z:
90 is upright with the deck to -y, 78 leans on a wall behind it, as things do in a wall's own frame.
"""
import math

import numpy as np

from shop.colour import shade, tint as light
from shop.mesh import net_normals, unit
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, plate, rod, sweep, tube

from . import marine  # noqa: F401 (brings the stuffs gelcoat and smoked)
from .fittings import bend, hoop

PALE = "#f4ecdf"                                                                          # wood the sun has bleached
LOOKS = {  # where a board wears its second paint: in stripes along it, or in bands across; both counted from -1 to 1
    "plain": (True, ()), "line": (True, ((-.06, .06),)), "stripe": (True, ((-.56, -.4), (-.2, .2), (.4, .56))),
    "dipped": (False, ((-1., -.76), (.44, 1.))), "bands": (False, ((-.34, -.22), (-.08, .08), (.22, .34))),
}


# boards and boats ------------------------------------------------------------------------------------------------

def _hull(s, t, long, half, thick, rocker, blunt, belly, sink=0.):
    """Deck and bottom of a board or a small boat as two nets with their normals: s are the places along it, t those across the deck, from -1 to 1. sink hollows it."""
    for t, way in ((t, 1), (np.linspace(-1, 1, 5), -1)):
        u, v = np.meshgrid(s, t, indexing="ij")
        wide, lift = half * (1 - np.abs(u) ** np.where(u < 0, *blunt)).clip(0) ** .62, rocker * np.abs(u) ** 2.6
        up = lift + thick * (.55 + .45 * (1 - v ** 2) * (1 - np.abs(u) ** 6)) - sink if way > 0 else lift + thick * .55 * np.abs(v) ** (1 + 1 / belly)
        p = np.stack([v * wide, u * long / 2, up], -1)[:, ::way]
        n = net_normals(p)
        n[0], n[-1] = n[1], n[-2]                                                         # its ends are points, where a net has no normal
        yield p, n


def _parted(places, bands, tint, second):
    """Places with those added where the paint changes, and a list of (first, last, paint)."""
    edges = np.unique([-1., 1., *np.ravel(bands)])
    places = np.unique([*places[np.abs(places[:, None] - edges[1:-1]).min(1, initial=1) > .07], *edges])
    at, inside = np.searchsorted(places, edges), lambda a, b: any(lo <= a and b <= hi for lo, hi in bands)
    return places, [(i, j, second if inside(a, b) else tint) for a, b, i, j in zip(edges, edges[1:], at, at[1:])]


def surfboard(m, x=0., y=0., z=0., turn=0., long=2.1, tint="cream", second="coral", kind="stripe", under="white", rise=0., half=.27, fin=None):
    """A surfboard. kind: stripe, line, dipped (nose and tail), bands or plain. A wider and longer one (long=3.2, half=.4) is a paddle board. Its fin is only there
    when it stands, unless fin says so. 200 to 290 triangles."""
    along, bands = LOOKS[kind]
    s, t = np.array([-1, -.99, -.95, -.86, -.68, -.4, 0, .4, .68, .86, .95, .99, 1]), np.linspace(-1, 1, 5)
    if along:
        t, parts = _parted(t, bands, tint, second)
    else:
        s, parts = _parted(s, bands, tint, second)
    with m.at(x, y, z, turn, rise), m.at(0, long / 2 * bool(rise), 0):
        (deck, up), (keel, down) = _hull(s, t, long, half, .075, long * .05, (4.5, 2.6), .3)
        for a, b, paint in parts:
            some = np.s_[:, a:b + 1] if along else np.s_[a:b + 1]
            m.grid("gelcoat", deck[some], up[some], tint=paint)
        m.grid("gelcoat", keel, down, tint=under)
        if rise if fin is None else fin:
            with m.at(0, -long / 2 + .28, .02, turn=90):
                plate(m, "gelcoat", [(-.08, -.2), (0., -.18), (.08, 0), (-.07, 0)], .01, y=-.005, tint="charcoal")


def board_rack(m, x=0., y=0., z=0., turn=0., looks=(("cream", "coral", "stripe"), ("aqua", "white", "dipped"), ("yellow", "#a8713c", "line"), ("white", "royal", "bands")), gap=.62, tint="white", long=2.3):
    """Boards to hire, leaning side by side in a rack of painted timber, their decks to +y. looks: (paint, second paint, kind) for each. 330 triangles a board."""
    w = gap * len(looks) + .1
    with m.at(x, y, z, turn + 180):
        for s in (-1, 1):
            beam(m, "gloss", (s * w / 2, 0, .02), (s * w / 2, 0, 1.15), .07, .07, up=(0, 1, 0), tint=tint), beam(m, "gloss", (s * w / 2, -.62, .03), (s * w / 2, .1, .03), .09, .06, tint=tint)
        for a, v in ((0, 1.1), (-.5, .085), (-.3, .085)):
            beam(m, "gloss", (-w / 2, a, v), (w / 2, a, v), .07, .05, tint=tint)
        for k, (paint, second, kind) in enumerate(looks):
            surfboard(m, gap * (k - (len(looks) - 1) / 2), -.42, .12, m.rnd(-3, 3), long * m.rnd(.92, 1.06), paint, second, kind, rise=72)


def kayak(m, x=0., y=0., z=0., turn=0., long=3.3, tint="yellow", second="orange", seats=1, rise=0., strap="charcoal"):
    """A kayak one sits on, moulded in one piece, its paint running into the second towards the ends: wells for seats (1 or 2), feet and bags, a hatch, a handle at
    either end. 500 triangles, with two seats 660."""
    wells = {1: ((-.12, .15, .13), (.21, .11, .08), (-.7, .12, .07)), 2: ((-.42, .13, .13), (-.14, .09, .08), (.16, .13, .13), (.44, .09, .08), (-.77, .08, .07))}[seats]
    s = np.unique([-1, -.985, -.94, .7, .88, .97, 1, *(c + e for c, h, _ in wells for e in (-h - .03, -h, h, h + .03))])
    t = np.array([-1, -.76, -.62, 0, .62, .76, 1.])
    sink = np.sum([deep * ((np.abs(s - c) < h + 1e-6)[:, None] & (np.abs(t) < .63)) for c, h, deep in wells], 0)
    a, b = light(tint), light(second)
    tone = (a + (b - a) * np.clip(np.abs(s) * 2.6 - 1.35, 0, 1)[:, None, None]) * (1 - 1.6 * sink[..., None])
    with m.at(x, y, z, turn, rise), m.at(0, long / 2 * bool(rise), 0):
        for (p, n), paint in zip(_hull(s, t, long, .37, .3, .15, (2.2, 2.), .45, sink), (tone.reshape(-1, 3), tint)):
            m.grid("plastic", p, n, tint=paint)
        for c, _, deep in wells:
            if deep > .1:
                with m.at(0, (c - .15) * long / 2, .2, tip=14):
                    box(m, "canvas", (-.2, -.025, 0), (.2, .02, .3), bevel=.02, cut=3., tint=strap)
        lathe(m, "plastic", [(.11, .3), (.11, .325), (.08, .34), (0, .34)], 0, .63 * long / 2, 0, 9, tint=strap)
        for e in (-1, 1):
            v = e * long * .482
            tube(m, "rope", [(-.05, v - e * .09, .315), (-.05, v, .46), (.05, v, .46), (.05, v - e * .09, .315)], .01, 4, end="none", tint=strap)


def paddle(m, a=(0, -1.1, .05), b=(0, 1.1, .05), tint="charcoal", blade="yellow", both=True, up=(0, 0, 1)):
    """A paddle from tip to tip, for kayaks, or with both=False for boards: a handle at a, one blade at b. up is the way its blades face. 70 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, long = unit(b - a), math.dist(a, b)
    leaf = np.array([(-.018, 0), (-.085, .15), (-.095, .38), (-.05, .48), (.05, .48), (.095, .38), (.085, .15), (.018, 0)])
    with m.facing(a, unit(np.cross(way, up)), way):
        rod(m, "plastic", (0, .1, 0), (0, long - .1, 0), .015, 6, cut=9, end="none", tint=tint)
        for foot, s in ((long - .48, 1), (.48, -1))[:1 + both]:
            with m.at(0, foot, 0, tip=-90):
                plate(m, "plastic", (leaf * (1, s))[::s], .012, y=-.006, tint=blade)
        if not both:
            rod(m, "plastic", (-.06, .09, 0), (.06, .09, 0), .016, 6, tint=tint)


def mask(m, x=0., z=1.5, y=0., tint="aqua", lens="#26343c"):
    """A diving mask and its snorkel hung up by the strap on a wall, x, z the nail. 120 triangles."""
    with m.at(x, y, z):
        box(m, "gelcoat", (-.085, -.08, -.2), (.085, -.01, -.1), bevel=.02, cut=1., tint=tint), box(m, "smoked", (-.07, -.084, -.187), (.07, -.075, -.115), bevel=0, hide="f", tint=lens)
        tube(m, "rubber", [(-.08, -.03, -.15), (-.03, -.015, -.03), (0, -.01, 0), (.03, -.015, -.03), (.08, -.03, -.15)], .006, 3, end="none", tint="black")
        tube(m, "gelcoat", [(.11, -.04, .14), (.11, -.04, -.18), (.08, -.05, -.24), (.02, -.06, -.23)], .012, 5, tint=tint)


def fins(m, x=0., z=1., y=0., tint="aqua", foot="charcoal"):
    """A pair of fins on a wall, hung by their heels from x, z. 130 triangles."""
    for s in (-1, 1):
        with m.at(x + s * .125, y - .03, z, lean=s * 1.5):
            plate(m, "plastic", [(-.095, -.62), (0, -.585), (.095, -.62), (.05, -.25), (.045, -.02), (-.045, -.02), (-.05, -.25)], .014, y=-.02, tint=tint)
            box(m, "plastic", (-.045, -.06, -.25), (.045, -.005, -.02), bevel=.018, tint=foot)


# to lie on in the water --------------------------------------------------------------------------------------------

def _round(r, fat, n=7):
    """The line round a blown-up ring, for lathe."""
    return [(r + fat * math.cos(t), fat + fat * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)]


def swim_ring(m, x=0., y=0., z=0., turn=0., r=.36, fat=.11, tints=("coral", "white"), parts=8, tip=0.):
    """A ring to swim in, in two paints by turns, lying at z; tip=90 hangs it on a wall by y, its middle at z. 220 triangles."""
    with m.at(x, y, z, turn, tip):
        for k in range(parts):
            lathe(m, "plastic", _round(r, fat), seg=max(1, 16 // parts), limit=90, first=k * 360 / parts, sweep=360 / parts, tint=tints[k % len(tints)])


BIRDS = {  # their paints, the line of the neck and how thick it is, the eyes (how far out, which way, y, z), and the pieces of the bill: a line, how thick, its paint
    "flamingo": ("pink", "conch", ((.48, .25), (.66, .5), (.64, .84), (.49, 1.1), (.5, 1.34), (.66, 1.46), (.82, 1.42), (.9, 1.36)), (.17, .13, .1, .09, .09, .1, .12, .08),
                 (.112, 0, .8, 1.47), ((((.84, 1.4), (.94, 1.34), (1.01, 1.26)), (.1, .083, .064), "white"), (((.98, 1.3), (1.03, 1.19), (1.01, 1.1)), (.06, .046, .006), "black"))),
    "duck": ("yellow", "butter", ((.42, .26), (.48, .5), (.47, .64), (.48, .74), (.5, .9), (.5, 1.04), (.5, 1.13)), (.2, .17, .18, .25, .28, .2, .05),
             (.255, 40, .5, .98), ((((.7, .93), (.82, .94), (.93, .97)), (.1, .085, .03), "orange"), (((.7, .85), (.84, .82)), (.085, .02), "orange"))),
}


def inflatable(m, x=0., y=0., z=0., turn=0., kind="flamingo", tint=None, second=None, size=1.):
    """A bird as big as a bath to ride on in the water: kind flamingo or duck. 670 triangles, the duck 880."""
    body, wings, neck, thick, (out, way, at, up), bill = BIRDS[kind]
    with m.at(x, y, z, turn, size=size):
        lathe(m, "plastic", _round(.47, .19), seg=16, limit=90, tint=tint or body)
        for line, r, paint in ((neck, thick, tint or body), *bill):
            _blown(m, line, r, paint)
        for s in (-1, 1):
            with m.at(0, at, up, turn=90 - s * (90 - way)), m.at(out, 0, 0, lean=90):
                lathe(m, "gloss", [(0, -.01), (.026, -.01), (.02, .008), (0, .012)], seg=6, limit=90, tint="black")
            with m.at(s * .53, -.06, .3, turn=90, tip=24 * s):
                _pad(m, np.array([(-.5, .34), (-.28, .02), (.02, -.07), (.3, .0), (.38, .14), (.2, .27), (-.06, .32), (-.3, .42)]), .07, second or wings)
        with m.at(0, -.6, .3, tip=46):
            lathe(m, "plastic", [(.1, -.1), (.17, .0), (.19, .12), (.11, .3), (0, .4)], seg=8, limit=80, tint=second or wings)


def _blown(m, line, r, tint):
    """A neck or a piece of a bill, a tube along a line in y and z. The duck's head is as big as a football and needs more corners."""
    fat = max(r) > .2
    line, r = _between(line, r) if fat else (line, r)
    tube(m, "plastic", [(0, *q) for q in line], np.array(r), 14 if fat else 9 if len(r) > 3 else 7, tint=tint)


def _between(line, r):
    """The same neck with a point more between every two, on a curve through them all."""
    q = np.concatenate([line, np.reshape(r, (-1, 1))], 1)
    wide = np.concatenate([2 * q[:1] - q[1:2], q, 2 * q[-1:] - q[-2:-1]])
    out = np.empty((2 * len(q) - 1, 3))
    out[::2], out[1::2] = q, (9 * (wide[1:-2] + wide[2:-1]) - wide[:-3] - wide[3:]) / 16
    return out[:, :2], out[:, 2].clip(.02)


def _pad(m, edge, fat, tint):
    """A blown-up cushion of any outline, counter-clockwise in x and z, as thick to either side as fat. 6 triangles a corner."""
    mid = edge.mean(0)
    for side in (1, -1):
        net = np.array([[(u, -side * y, v) for u, v in np.concatenate([q, q[:1]])[::side]] for q, y in ((edge, 0), (mid + (edge - mid) * .6, fat), (mid + (edge - mid) * .001, fat * 1.15))])
        m.grid("plastic", net, net_normals(np.concatenate([net[:, -2:-1], net, net[:, 1:2]], 1))[:, 1:-1], tint=tint)          # shaded round, also across the seam


def lilo(m, x=0., y=0., z=0., turn=0., long=1.85, wide=.72, tints=("aqua", "white"), tubes=5):
    """An air bed of tubes side by side with a pillow at its +y end. 250 triangles."""
    r, a = wide / tubes / 2, np.linspace(math.pi, 0, 5)
    ends = np.array([0, 1, 1, 0])[:, None]                                                  # where a tube is round and where its ends are welded flat
    with m.at(x, y, z, turn):
        for k in range(tubes):
            net = lambda across, up: np.stack(np.broadcast_arrays((2 * k + 1 - tubes) * r + r * across, np.array([[0], [.06], [long - .06], [long]]) - long / 2, r * up), -1)
            m.grid("plastic", net(np.cos(a), .8 + ends * np.sin(a)), tint=tints[k % len(tints)])
            m.grid("plastic", net(np.array([1, 0, -1]), .8 - ends * np.array([0, .8, 0])), tint=tints[k % len(tints)])
        tube(m, "plastic", [(a * wide, long / 2 - .16, r * 1.9) for a in (-.49, -.42, .42, .49)], np.array([.03, .085, .085, .03]), 8, tint=tints[0])


def beach_ball(m, x=0., y=0., z=0., r=.2, paints=("red", "white", "royal", "white", "yellow", "white")):
    """A ball of coloured gores lying at z, turned any way. 100 triangles."""
    a = np.linspace(-math.pi / 2, math.pi / 2, 6)
    with m.at(x, y, z + r, m.rnd(0, 360), m.rnd(20, 70)):
        for k, paint in enumerate(paints):
            lathe(m, "plastic", np.column_stack([r * np.cos(a).clip(0), r * np.sin(a)]), seg=2, limit=90, first=k * 360 / len(paints), sweep=360 / len(paints), tint=paint)


def paddling_pool(m, x=0., y=0., z=0., r=1.1, paints=("aqua", "yellow", "coral"), level=.3):
    """A paddling pool of blown-up rings, one for each paint from the ground up, with water in it. 700 triangles."""
    fat = .11
    for k, paint in enumerate(paints):
        up = z + fat * (1 + 1.75 * k)
        for side, n in ((1, 4), (-1, 3)):
            lathe(m, "plastic", [(r + side * fat * math.cos(t), up + fat * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, n)[::side]], x, y, 0, 18, limit=90, tint=paint)
    ring = circle(r - .02, 18, x, y)
    floor(m, "plastic", ring, z + .02, cut=9, tint="sky"), floor(m, "water", ring, z + level, cut=9, tint="aqua", fade=.45)


# the slide and the shower --------------------------------------------------------------------------------------------

def water_slide(m, x=0., y=0., z=0., turn=0., high=1.7, reach=3.4, end=.35, deep=0., tint="yellow", frame="aqua", rail="white"):
    """A slide into a pool or the sea: a platform high above x, y, z with a ladder behind, and the trough running out to +y; its mouth is so far out as reach and
    so high as end. The hoop near its mouth stands on the floor of the pool, deep below z. 800 triangles."""
    w, d = .76, .7
    with m.at(x, y, z, turn + 180):
        for a in (-w / 2, w / 2):
            for b in (-d / 2, d / 2):
                beam(m, "gloss", (a, b, 0), (a, b, high + .92), .07, .07, up=(0, 1, 0), tint=frame)
            for up in (.45, .88):
                rod(m, "gloss", (a, -d / 2, high + up), (a, d / 2, high + up), .022, 5, tint=rail)
            beam(m, "gloss", (a * .8, d / 2 + .5, 0), (a * .8, d / 2 + .02, high + .02), .05, .1, tint=frame)
        box(m, "gloss", (-w / 2, -d / 2, high - .05), (w / 2, d / 2, high), bevel=.006, tint=rail)
        for t in np.linspace(0, 1, max(3, round(high / .28)) + 1)[1:-1]:
            beam(m, "gloss", (-w * .4, d / 2 + .5 - .48 * t, high * t), (w * .4, d / 2 + .5 - .48 * t, high * t), .1, .035, bevel=0, tint=rail)
        trough = [(-.34, .25), (-.37, .24), (-.35, 0), (-.24, -.06), (.24, -.06), (.35, 0), (.37, .24), (.34, .25), (.3, .07), (.2, 0), (-.2, 0), (-.3, .07)]
        way = [(-d * .4, high + .07), (-d * .5 - .3, high), (-d * .5 - .7, high - .22), (.9 - reach, end + .34), (.4 - reach, end + .07), (-reach, end)]
        sweep(m, "plastic", trough, [(0, a, v) for a, v in way], smooth=True, limit=60, cut=9., tint=tint)
        for a, v, foot in ((.55 - reach, end + .05, -deep), (-d / 2 - .7 - (reach - 1.95) / 2, (high + end) / 2 - .04, 0)):
            tube(m, "steel", bend([(-.4, a, foot), (-.4, a, v), (.4, a, v), (.4, a, foot)], .06, 2), .025, 6, end="none", tint=frame)


def shower(m, x=0., y=0., z=0., turn=0., kind="post", high=2.15, tint=None, tray=True, board=("aqua", "white", "bands")):
    """An outdoor shower whose rose hangs out to +y over a tray of slats. kind: post (timber), pipe (stands by itself), wall (the pipe alone, for a wall behind it)
    or board (on a surfboard stood on end, in the looks of board_rack). 370 triangles, with a board 630, without the tray 110 less."""
    post = dict(post=high - .02, board=1.5).get(kind)
    with m.at(x, y, z, turn):
        if post:
            beam(m, "gloss" if tint else "dock", (0, -.07, 0), (0, -.07, post), .13, .07, up=(0, 1, 0), bevel=.01, tint=tint)
        if kind == "board":
            with m.at(0, -.02, 0, turn=180):
                surfboard(m, 0, 0, .02, 0, 2.3, *board, rise=90, half=.3, fin=False)
        _pipe(m, high, kind == "pipe")
        if tray:
            _slats(m)


def _pipe(m, high, alone, metal="chrome", tint="silver"):
    """The riser of a shower with its rose and its tap, held by clips to what stands behind it, or alone on a foot."""
    tube(m, metal, bend([(0, .03, .3 * (not alone)), (0, .03, high + .06), (0, .44, high + .06), (0, .44, high - .02)], .1, 2), .0135, 6, tint=tint)
    lathe(m, metal, [(0, -.03), (.1, -.03), (.105, -.02), (.03, .012), (.018, .04)], 0, .44, high - .05, 10, tint=tint)
    rod(m, metal, (0, .03, 1.05), (0, .1, 1.05), .018, 6, tint=tint), rod(m, metal, (-.045, .095, 1.05), (.045, .095, 1.05), .009, 5, tint=tint)
    if alone:
        return lathe(m, metal, [(.11, 0), (.11, .015), (.03, .03)], 0, .03, 0, 9, tint=tint)
    for v in (.42, high - .15):
        box(m, metal, (-.03, -.035, v - .012), (.03, .045, v + .012), bevel=0, tint=tint)


def _slats(m):
    """What one stands on under a shower, so that the sand runs off."""
    for a in np.linspace(-.36, .36, 7):
        beam(m, "dock", (a, .08, .037), (a, .84, .037), .085, .024, bevel=0, vary=.08)
    for b in (.2, .72):
        beam(m, "dock", (-.4, b, .0125), (.4, b, .0125), .05, .025, bevel=0)


# what the sea leaves -------------------------------------------------------------------------------------------------

def driftwood(m, a=(-1., 0, .12), b=(1., .2, .12), r=.13, crook=.14, forks=2, tint=PALE, stuff="bare"):
    """A bleached trunk from a to b, bent and knotted, thinner towards b, with the stubs of its branches: to sit on, or upright to hold up a roof. 90 triangles and 30 a
    stub."""
    a, b = np.array(a, float), np.array(b, float)
    long, way, t = math.dist(a, b), unit(b - a), np.linspace(0, 1, 7)
    side = unit(np.cross(way, (.3, .9, .2)))
    off = np.sin(t * math.pi)[:, None] * m.dice.uniform(-crook, crook, 2) + np.sin(t * 2 * math.pi)[:, None] * m.dice.uniform(-crook, crook, 2) * .7
    line = a + (b - a) * t[:, None] + side * off[:, :1] + np.cross(way, side) * off[:, 1:]
    tube(m, stuff, line, r * np.interp(t, (0, .1, 1), (1.35, 1.08, .8)) * m.dice.uniform(.88, 1.12, 7), 7, tint=tint, vary=.08)
    for _ in range(forks):
        k, turn, reach = m.rnd(.3, .85), m.rnd(0, 2 * math.pi), long * m.rnd(.08, .16)
        root = np.array([np.interp(k, t, line[:, j]) for j in range(3)])
        out = unit(side * math.cos(turn) + np.cross(way, side) * math.sin(turn) + way * m.rnd(.4, 1.1))
        tube(m, stuff, [root, root + out * reach * .6, root + out * reach + way * reach * .3], np.array([r * .62, r * .45, r * .22]), 5, tint=tint, vary=.08)


def glass_float(m, x=0., y=0., z=1., r=.13, tint="aqua", drop=0., net=True):
    """A glass float off a fishing net, its middle at x, y, z, in a mesh of cord, and with drop on a line that long. 170 triangles, without the mesh 70."""
    a = np.linspace(-math.pi / 2, math.pi / 2, 6)
    lathe(m, "gloss", np.column_stack([r * np.cos(a).clip(0), r * np.sin(a)]), x, y, z, 8, limit=90, tint=tint)
    for turn in (20, 110) if net else ():
        hoop(m, (x, y, z), (math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0), r + .004, .007, "rope", 8, "cream")
    if drop:
        rod(m, "rope", (x, y, z + r), (x, y, z + r + drop), .006, 4, cut=9, end="none", tint="cream")


def hung_net(m, a=(-1.5, 0, 2.5), b=(1.5, 0, 2.5), drop=1.1, sag=.35, tint="#9aa88a", floats=("aqua", "green", "sky"), n=6):
    """A fishing net swagged from a to b before a wall or under a roof, n glass floats caught in it. 100 triangles and 60 a float."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u, v = np.meshgrid(np.linspace(0, 1, 13), np.linspace(1, 0, 5))
    low = sag * np.sin(u * math.pi) * (.45 + .55 * v) + drop * v * (.55 + .45 * np.cos(u * math.pi * 4) ** 2)
    p = a + (b - a) * u[..., None] - np.array([0, 0, 1.]) * low[..., None] - unit(np.cross((0, 0, 1.), b - a)) * (.03 + .09 * (1 + np.sin(u * 17 + v * 4)) * v)[..., None]
    m.grid("net", p, uv=np.stack([u * math.dist(a, b), v * drop], -1) * 1.1, tint=tint)
    for k in range(n):
        q = p[m.pick((1, 2, 3)), 1 + (k * 2 + 1) % 11]
        glass_float(m, *(q - (0, 0, .05)), m.rnd(.08, .14), m.pick(floats), net=False)


def blown_sand(m, x=0., y=0., z=0., turn=0., wide=1.8, deep=.8, high=.035, tint="#f7e8cc"):
    """Sand the wind has blown onto boards or tiles at z: a low heap that runs out to nothing. 120 triangles."""
    a, r = np.linspace(0, 2 * math.pi, 16), np.array([1.1, .8, .5, .2, 0])
    wave = 1 + .22 * np.sin(a * 2 + m.rnd(0, 6)) + .13 * np.sin(a * 5 + m.rnd(0, 6))
    rows = np.array([np.column_stack([wide / 2 * k * wave * np.cos(a), deep / 2 * k * wave * np.sin(a), np.full(16, high * (1 - k ** 1.5) - .004)]) for k in r])
    with m.at(x, y, z, turn):
        m.grid("sand", rows, uv=rows[..., :2] * .5, tint=tint)


def lawn_flamingo(m, x=0., y=0., z=0., turn=0., feeding=False, tint="#e58a9a"):
    """A plastic flamingo on two wires, looking to +y or picking at the lawn. 140 triangles."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            rod(m, "steel", (s * .03, 0, -.05), (s * .025, .02, .5), .005, 3, end="none", tint="black")
        with m.at(0, .03, .58, tip=-68):
            lathe(m, "plastic", [(0, -.26), (.05, -.2), (.1, -.05), (.1, .06), (.05, .16), (0, .19)], seg=8, limit=80, tint=tint)
        neck = [(0, .18, .64), (0, .27, .78), (0, .22, .92), (0, .29, 1.), (0, .36, .97)] if not feeding else [(0, .18, .62), (0, .3, .62), (0, .36, .45), (0, .33, .25), (0, .36, .15)]
        tube(m, "plastic", neck, [.03, .022, .02, .03, .022], 6, tint=tint)
        (_, y0, z0), (_, y1, z1) = neck[-2:]
        rod(m, "plastic", (0, y1, z1), (0, y1 + (y1 - y0) * .8, z1 + (z1 - z0) * .8 - .03), .014, 5, taper=.3, tint=shade("black", 1.))


def wetsuit(m, x=0., z=1.9, y=0., tint="#33383f", second="#2f66b8", long=False):
    """A wetsuit hung on a wall or a rail to drip, in the wall's frame, its shoulders at z, short in arm and leg or long. 160 triangles."""
    low, arm = (-1.42, -.62) if long else (-1.0, -.36)
    half = [(.03, .0), (.1, -.03), (.2, -.07), (.33 if not long else .3, arm + .06), (.25 if not long else .22, arm), (.16, -.2), (.15, -.45), (.19, -.66), (.18 if long else .21, low + .02), (.08, low), (.0, -.72)]
    with m.at(x, y - .035, z, lean=m.rnd(-2, 2)):
        plate(m, "plastic", ([(a, b) for a, b in half] + [(-a, b) for a, b in half[-2::-1]])[::-1], .03, back=True, tint=tint)
        for s in (-1, 1):
            plate(m, "plastic", [(s * .1, -.16), (s * .144, -.45), (s * .18, -.66), (s * .16, low + .1), (s * .12, -.66), (s * .08, -.4)][::-s], .034, y=-.002, back=True, tint=second)
        tube(m, "iron", [(-.16, .015, -.04), (0, .015, .03), (.16, .015, -.04)], .008, 4, tint="silver"), tube(m, "iron", [(0, .015, .03), (.01, .025, .1), (.0, .033, .12)], .005, 4, tint="silver")


def air_tanks(m, x=0., y=0., z=0., turn=0., tints=("yellow", "silver", "yellow", "aqua"), rack=True, h=.62, r=.088):
    """Divers' air tanks in a row along x, one for each of tints, a rubber boot at the foot of each: dive shops and their boats. 110 triangles a tank, the rack that
    keeps them from falling 70 more."""
    gap = 2 * r + .05
    wide = gap * len(tints) / 2 + .02
    with m.at(x, y, z, turn):
        for k, tint in enumerate(tints):
            with m.at((k - (len(tints) - 1) / 2) * gap, 0, 0, turn=m.rnd(-25, 25)):
                lathe(m, "rubber", [(r * 1.08, 0), (r * 1.08, .09), (r, .1)], seg=8, tint="charcoal")
                lathe(m, "gloss", [(r, .1), (r, h - .1), (r * .76, h - .03), (min(r * .25, .022), h)], seg=8, limit=40, tint=tint)
                lathe(m, "chrome", [(.02, h - .01), (.02, h + .08), (0, h + .085)], seg=5, tint="silver")
                rod(m, "plastic", (-.06, 0, h + .05), (.045, 0, h + .05), .015, 5, tint="charcoal")
        for z0 in (.16, .44) if rack else ():
            for v in (-r - .032, r + .012):
                box(m, "bare", (-wide, v, z0), (wide, v + .02, z0 + .07), 0, tint="tan")
        for s in (-1, 1) if rack else ():
            box(m, "bare", (s * (wide + .012) - .012, -r - .032, 0), (s * (wide + .012) + .012, r + .032, .52), 0, hide="b", tint="tan")

"""Old guns: on a ship's wooden truck, on a field carriage, on the iron carriages of a fort, lying about, and buried as bollards; the rails they swung on, and their shot.

All muzzles look to -y, which in a wall's frame is out through the wall. long is a barrel's length from its button to its muzzle, and the whole gun grows with it: 1.6 for a
boat's gun, 2.4 a six-pounder, 3.3 a fort's great one. plain=True is for a wall that nobody gets to, and for guns in rows.
"""
import functools
import math

import numpy as np

from shop.mesh import Model
from shop.solids import beam, box, lathe, plate, rod, tube

from .fittings import bend

BLACK, RUST, SLIDE, WORN = "#2f3130", "#8d7f76", "#57382b", "#4a3a33"
OXIDE, WOOD = "#7c3a2c", "#8a6f52"

# (radius, how far along) from the breech to the muzzle and back into the bore; the trunnions are at 0; each about 3.26 m long
BARRELS = dict(
    slim=[(0, -1.72), (.07, -1.7), (.1, -1.62), (.08, -1.53), (.2, -1.48), (.31, -1.38), (.32, -1.15), (.3, -1.12), (.3, -.45), (.265, -.4), (.255, .15), (.225, .2), (.175, 1.25),
          (.2, 1.4), (.215, 1.48), (.2, 1.54), (.1, 1.54), (.095, 1.0), (0, 1.0)],
    bottle=[(0, -1.62), (.16, -1.6), (.3, -1.5), (.38, -1.3), (.405, -1.0), (.4, -.6), (.35, -.2), (.27, .3), (.215, .9), (.19, 1.6), (.19, 1.68), (.175, 1.7), (.1, 1.7),
            (.095, 1.1), (0, 1.1)],
    short=[(0, -1.0), (.08, -.98), (.11, -.9), (.09, -.8), (.24, -.74), (.33, -.62), (.33, -.3), (.3, -.26), (.28, .3), (.25, .34), (.24, .72), (.28, .76), (.28, .84), (.17, .84),
           (.16, .4), (0, .4)])
LIGHT = dict(slim=(0, 4, 6, 8, 12, 14, 15, 16, 18), bottle=(0, 2, 4, 6, 8, 10, 12, 14), short=(0, 4, 6, 8, 11, 12, 13, 15))          # the corners that a plain one keeps


def barrel(m, long=2.4, kind="slim", up=2., stuff="iron", tint=BLACK, seg=14, plain=False, x=0., y=0., z=0., turn=0.):
    """A gun's barrel by itself, its trunnions at x, y, z, the muzzle up by so many degrees. 530 triangles, plain 150. kind: slim with its rings is the oldest, bottle from the
    time of the iron carriages, short a carronade from a ship's upper deck."""
    with m.at(x, y, z, turn), m.at(tip=90 - up, size=long / 3.26):
        _barrel(m, kind, stuff, tint, seg, plain)


def _barrel(m, kind, stuff, tint, seg, plain, arm=.46):
    shape = BARRELS[kind]
    lathe(m, stuff, [shape[k] for k in LIGHT[kind]] if plain else shape, seg=8 if plain else seg, limit=35, tint=tint)
    for s in (-1, 1):
        rod(m, stuff, (s * .2, 0, 0), (s * arm, 0, 0), .07, 5 if plain else 8, tint=tint)


def _kept(draw):
    """Guns come in rows: each kind is drawn once and then copied."""
    return functools.lru_cache(32)(draw)


# on wheels ------------------------------------------------------------------------------------------------------

def ship_gun(m, long=2.4, kind="slim", tint=BLACK, truck=OXIDE, wheels=WOOD, ropes=True, plain=False, x=0., y=0., z=0., turn=0.):
    """A ship's gun on its stepped wooden truck with four small wheels, as they stood in forts as well, its breech rope slack. 1,300 triangles, 1,080 without ropes, plain 340."""
    m.place(_truck(kind, tint, truck, wheels, ropes, plain), [(x, y, z, turn, long / 3.26)], shift=False, vary=.05)


@_kept
def _truck(kind, tint, truck, wheels, ropes, plain):
    m = Model("ship gun", 5)
    with m.at(0, -.05, .93, tip=88.5):
        _barrel(m, kind, "iron", tint, 14, plain)
    for s in (-1, 1):
        _flank(m, s, truck, wheels, plain)
        if ropes and not plain:
            tube(m, "rope", bend([(s * .08, 1.52, .88), (s * .5, 1.3, .45), (s * .85, .5, .04), (s * .76, -.5, .04), (s * .62, -1.3, .04)], .3, 3), .022, 4)
    for y, r in ((-.7, .24), (.72, .2)):
        beam(m, "paint", (-.52, y, r), (.52, y, r), .14, .16, bevel=0, tint=truck)
    beam(m, "bare", (0, .35, .6), (0, 1.1, .62), .2, .1, bevel=0 if plain else .01, tint=wheels)          # the wedge that lifts the breech, and what it lies on
    box(m, "bare", (-.42, .62, .44), (.42, .76, .57), bevel=0 if plain else .01, tint=wheels)
    return m


def _flank(m, s, truck, wheels, plain):
    """One side of a ship's truck: a cheek cut in steps, for the handspikes that lift the breech, its two wheels and the strap over the trunnion."""
    low, high = [(-.95, .24), (1.05, .24)], [(.2, .87), (-.7, .83), (-.95, .6)]
    steps = [(1.05, .5), *high] if plain else [(1.05, .42), (.78, .42), (.78, .56), (.48, .56), (.48, .7), (.2, .7), (.2, .85), (.12, .93), (-.14, .93), *high[1:]]
    with m.at(s * .4, 0, 0, turn=90):
        plate(m, "paint", low + steps, .11, y=-.055, tint=truck)
    for y, r in ((-.7, .24), (.72, .2)):
        rod(m, "bare", (s * .5, y, r), (s * .64, y, r), r, 8 if plain else 14, tint=wheels)
        if not plain:
            rod(m, "iron", (s * .63, y, r), (s * .67, y, r), .05, 6, tint="black")
    if not plain:
        tube(m, "iron", [(s * .4, -.05 + .1 * math.cos(t), .94 + .09 * math.sin(t)) for t in np.radians(np.linspace(8, 172, 5))], .02, 4, tint="black")


def field_gun(m, long=1.9, kind="slim", tint=BLACK, paint="#4f5b46", plain=False, x=0., y=0., z=0., turn=0.):
    """A gun on two tall spoked wheels with its trail on the ground behind it, for a square or in front of an armoury. Its axle is at x, y. 1,470 triangles, plain 680.
    The scanned prop "cannon" is another, with more of its years on it."""
    m.place(_field(kind, tint, paint, plain), [(x, y, z, turn, long / 3.26)], shift=False, vary=.05)


@_kept
def _field(kind, tint, paint, plain):
    m = Model("field gun", 5)
    axis, r, seg = 1.62, 1.2, 12 if plain else 20
    with m.at(0, -.12, axis, tip=88):
        _barrel(m, kind, "iron", tint, 14, plain)
    for s in (-1, 1):
        beam(m, "paint", (s * .36, -.3, axis - .16), (s * .2, 1.3, .95), .13, .38, bevel=0 if plain else .012, tint=paint)
        with m.at(s * 1.15, 0, r, turn=90 * s):
            _wheel(m, r, seg, paint, plain)
    beam(m, "paint", (0, 1.05, 1.08), (0, 3.1, .12), .3, .3, bevel=0 if plain else .015, tint=paint, taper=.7)
    beam(m, "iron", (-1.35, 0, r), (1.35, 0, r), .13, .15, bevel=0, tint="black")
    if not plain:
        rod(m, "iron", (0, .95, 1.1), (0, .95, axis - .24), .05, 8, tint="black")
        tube(m, "iron", [(0, 3.05, .2), (-.09, 3.22, .2), (0, 3.36, .2), (.09, 3.22, .2), (0, 3.05, .2)], .022, 5, tint="black")
    return m


def _wheel(m, r, seg, paint, plain):
    """A spoked wheel in x and z, its outside to -y: an iron tyre, a wooden ring, twelve spokes and a hub."""
    rim = [(r - .14, -.05), (r, -.05), (r, .05), (r - .14, .05), (r - .14, -.05)]
    with m.at(tip=90):
        lathe(m, "paint", rim, seg=seg, limit=35, tint=paint)
        lathe(m, "paint", [(0, -.16), (.1, -.16), (.15, -.05), (.15, .05), (.1, .22), (0, .22)], seg=8 if plain else 12, limit=35, tint=paint)
    for t in np.arange(8 if plain else 12) * math.tau / (8 if plain else 12):
        way = np.array([math.cos(t), 0, math.sin(t)])
        beam(m, "paint", way * .12, way * (r - .12), .07, .05, up=(0, 1, 0), bevel=0, end="none", tint=paint)


# on iron --------------------------------------------------------------------------------------------------------

def fort_gun(m, long=3.3, kind="bottle", mount="barbette", tint=BLACK, slide=SLIDE, plain=False, x=0., y=0., z=0., turn=0.):
    """A fort's gun on a carriage of riveted iron, which runs back on two long beams and swings on rollers over rails. mount: barbette is high enough to fire over a wall, its
    axis 1.7 up, casemate low enough for a gun room, 1.3 up. 1,800 triangles, plain 460. rails() draws what it rolls on."""
    m.place(_mounted(kind, mount, tint, slide, plain), [(x, y, z, turn, long / 3.3)], shift=False, vary=.05)


@_kept
def _mounted(kind, mount, tint, slide, plain):
    m = Model(f"gun {mount}", 5)
    axis, base = (1.72, .52) if mount == "barbette" else (1.28, .3)
    with m.at(0, .25, axis, tip=87):
        _barrel(m, kind, "iron", tint, 14, plain, .52)
    for s in (-1, 1):
        _cheek(m, s * .44, s, base, axis, plain)
        _runner(m, s, base, slide, plain)
    for y in (-1.15, .6, 2.45):
        beam(m, "iron", (-.44, y, base + .12), (.44, y, base + .12), .16, .14, bevel=0, tint=slide)
    if not plain:
        rod(m, "iron", (-.62, .85, base + .42), (.62, .85, base + .42), .035, 7, tint=WORN), rod(m, "iron", (0, 1.22, base + .2), (0, 1.22, axis - .3), .045, 8, tint=WORN)
    return m


def _runner(m, s, base, slide, plain):
    """One of the two long beams that an iron carriage runs back on, with a roller under each end."""
    x = s * .44
    beam(m, "iron", (x, -1.25, base + .14), (x, 2.55, base + .3), .12, .26, bevel=0 if plain else .012, tint=slide)
    for y in (-1.0, 2.35):
        rod(m, "iron", (x * .9 - .06, y, base * .5), (x * .9 + .06, y, base * .5), base * .5 - .01, 8 if plain else 16, tint=WORN)
        box(m, "iron", (x + s * .03 - .02, y - .08, base * .5 - .07), (x + s * .03 + .02, y + .08, base + .1), 0, tint=slide)
        if not plain:
            rod(m, "iron", (x * .9 - .075, y, base * .5), (x * .9 + .075, y, base * .5), base * .17, 8, tint=slide)
    for y in () if plain else (-.9, .1, 1.1, 2.1):
        _bolt(m, x + s * .06, y, base + .2 + .042 * y, s, .028)


def _bolt(m, x, y, z, s, r):
    """The head of a bolt on an upright face that looks along x to s."""
    rod(m, "iron", (x - s * .004, y, z), (x + s * .016, y, z), r, 6, tint="#5a483e")


def _cheek(m, x, s, base, axis, plain):
    """One side of an iron carriage: a plate that climbs in a curve to the trunnion, a flange all round it, two ribs and the strap over the trunnion."""
    back = [(1.25 - .8 * a, base + .52 + (axis - .5 - base) * a ** 1.7) for a in np.linspace(0, 1, 4)]
    q = [(-.55, base + .3), (1.35, base + .3), *back, (.32, axis + .12), (.16, axis + .12), (.03, axis + .02), (-.16, axis - .3), (-.42, base + .55)]
    with m.at(x, 0, 0, turn=90):
        plate(m, "iron", np.array(q), .035, y=-.0175, tint="#37322f")
    if plain:
        return
    t = np.radians(np.linspace(0, 180, 5))
    strap = [(x + s * .02, .25 + .1 * math.cos(a), axis + .02 + .1 * math.sin(a)) for a in t]
    edges = [((x + s * .028, *a), (x + s * .028, *b), .07, .03) for a, b in zip(q, q[1:] + q[:1])] + [(a, b, .06, .025) for a, b in zip(strap, strap[1:])]
    edges += [((x + s * .03, y0, axis - .14), (x + s * .03, y1, base + .36), .05, .035) for y0, y1 in ((.24, .1), (.24, .85))]
    for a, b, w, d in edges:
        beam(m, "iron", a, b, w, d, bevel=0, cut=9, tint="#45403c")
    for y in (-.3, .25, .8):
        _bolt(m, x + s * .018, y, base + .42, s, .03)


def rails(m, radii=(1.1, 2.45), a=20., b=160., wide=.11, bed=True, tint="#6a4433", stone="#a39e94", x=0., y=0., z=0., turn=0.):
    """Iron rails let into stone on which a fort's gun swung: parts of circles about x, y, from a to b degrees, and the pin in the middle. 30 triangles a metre, twice that with the
    bed of stone under them."""
    with m.at(x, y, z, turn):
        for r in radii:
            n = max(5, round(r * math.radians(b - a) / .35))
            for lo, hi, h, more, stuff, paint in ((r - .28, r + .28, .02, 3 / r, "stone", stone), (r - wide / 2, r + wide / 2, .045, 0, "iron", tint))[1 - bed:]:
                t = np.radians(np.linspace(a - more, b + more, n + 1))                      # the bed goes on a little under the rail's ends
                _arc(m, np.stack([np.cos(t), np.sin(t)], -1), lo, hi, h, stuff, paint)
        rod(m, "iron", (0, 0, -.02), (0, 0, .16), .09, 9, tint=tint)


def _arc(m, c, lo, hi, h, stuff, tint):
    """A flat bar bent round in a part of a ring, from radius lo to hi and h high, closed at both ends. c: where it runs, on a circle of 1."""
    p = np.array([np.insert(c * s, 2, d, axis=1) for s, d in ((hi, 0), (hi, h), (lo, h), (lo, 0))])
    for i, way in ((0, 1), (1, 0), (2, -1)):
        n = np.broadcast_to((0., 0, 1) if way == 0 else np.insert(c * way, 2, 0, axis=1), (2, len(c), 3))
        m.grid(stuff, p[i:i + 2], n, p[i:i + 2, :, :2], tint=tint, vary=.05)
    for e, s in ((0, 1), (-1, -1)):
        m.quads(stuff, [[(*c[e] * lo, 0), (*c[e] * hi, 0), (*c[e] * hi, h), (*c[e] * lo, h)][::s]], tint=tint)


# off duty -------------------------------------------------------------------------------------------------------

def lying(m, long=2.4, kind="slim", on="timbers", plain=False, x=0., y=0., z=0., turn=0.):
    """A rusted barrel on the ground, on two timbers, on stone blocks (on="blocks") or half sunk into the grass (on=None). 720 triangles, plain 230."""
    s = long / 3.26
    with m.at(x, y, z, turn, size=s):
        axis = {"timbers": .52, "blocks": .66}.get(on, .12)
        with m.at(0, 0, axis, tip=90, lean=m.rnd(-25, 25)):
            _barrel(m, kind, "rust", RUST, 16, plain)
        for y0, fat in ((-.9, .25), (.8, .32)) if on else ():
            _rest(m, y0, axis - fat * .8, on == "timbers", plain)


def _rest(m, y, top, wood, plain):
    """What a barrel lies on: a timber with two chocks, or it would roll, or a block of stone."""
    (wide, deep), look = ((.55, .1), dict(stuff="bare", tint=WOOD)) if wood else ((.34, .2), dict(stuff="stone", tint="stone"))
    box(m, lo=(-wide, y - deep, 0), hi=(wide, y + deep, top), bevel=0 if plain else .02, hide="b", **look)
    for k in (-1, 1) if wood else ():
        box(m, lo=(k * .36 - .07, y - .08, top), hi=(k * .36 + .07, y + .08, top + .1), bevel=0, hide="b", **look)


def post_gun(m, high=1.05, kind="slim", tint="#4b4843", fill="sand", plain=False, x=0., y=0., z=0., tip=0., lean=0.):
    """A gun buried to its trunnions, muzzle up, as harbours use them for bollards and to keep carts off a corner. fill: what its bore is full of, or None. 400 triangles,
    plain 210."""
    shape = [(r, h) for r, h in BARRELS[kind] if h > -.5 or r == .3]
    top = max(h for _, h in shape)
    with m.at(x, y, z, tip=tip, lean=lean, size=high / (top + .2)), m.at(0, 0, .2):
        lathe(m, "iron", [(shape[0][0], -.6), *shape[1:]], seg=8 if plain else 16, limit=35, tint=tint)
        for s in (-1, 1):
            rod(m, "iron", (s * .2, 0, 0), (s * .42, 0, 0), .07, 5 if plain else 8, tint=tint)
        if fill:
            lathe(m, fill, [(.099, top - .06), (0, top - .03)], seg=8)


def balls(m, n=4, r=.09, row=False, tint=BLACK, frame=True, plain=False, x=0., y=0., z=0., turn=0.):
    """Shot: a heap n balls wide at its foot in a frame of boards, or n in a row. 1,100 triangles for a heap of four, plain 680. Only the balls one sees are there."""
    with m.at(x, y, z, turn):
        for i, j, k in [((i - (n - 1) / 2), 0, 0) for i in range(n)] if row else _heaped(n):
            _ball(m, i * 2 * r, j * 2 * r, r + k * r * math.sqrt(2), r, tint, plain)
        if not row:
            _framed(m, n, r, frame)


def _framed(m, n, r, frame):
    """The boards that keep a heap of shot together, and the dark between the balls, for there are none inside."""
    e, top = (n - 1) * r, (0, 0, r + (n - 1) * r * math.sqrt(2))
    foot = [(-e, -e, r), (e, -e, r), (e, e, r), (-e, e, r)]
    m.put("dark", [p for k in range(4) for p in (foot[k], foot[(k + 1) % 4], top)], np.arange(12), tint="black")
    e, h = n * r + .02, .09
    for s in (-1, 1) if frame else ():
        beam(m, "bare", (s * e, -e - .03, h / 2), (s * e, e + .03, h / 2), .05, h, bevel=0), beam(m, "bare", (-e + .025, s * e, h / 2), (e - .025, s * e, h / 2), .05, h, bevel=0)


def _heaped(n):
    """Where the outermost balls of a heap lie, in balls' widths, and in which layer."""
    for k in range(n):
        line = np.arange(n - k) - (n - k - 1) / 2
        yield from ((i, j, k) for i in line for j in line if max(abs(i), abs(j)) > (n - k) / 2 - 1)


def _ball(m, x, y, z, r, tint, plain):
    shape = [(.8, -.6), (1, .1), (.6, .8), (0, 1)] if plain else [(0, -1), (.71, -.71), (1, 0), (.71, .71), (0, 1)]
    lathe(m, "iron", [(a * r, b * r) for a, b in shape], x, y, z, 5 if plain else 7, limit=90, tint=tint, vary=.1)

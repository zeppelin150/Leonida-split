"""What works on deck: windlasses, mooring winches, bollards, the breakwater, the foremast, the funnel with its casing, pipes along the hatches, the feeder's cranes."""
import numpy as np

from parts import marine, rooftop, wear
from parts.lamps import floodlight
from parts.machines import louvres
from shop import letters
from shop.mesh import unit
from shop.solids import box, lathe

from . import freighters_bits as bits

ROPES = ("#c9b98e", "#7f9a86", "#b9b4a4")


def winch(m, x, y, z, turn=0., wide=3.6, drums=2, tint="green", r=.62):
    """A mooring winch: drums full of rope between round cheeks, a gearbox, a warping head at each end, on a bed of channels. Ropes lead off to -y."""
    with m.at(x, y, z, turn):
        for e in (-.7, .7):
            box(m, "steel", (-wide / 2, e - .1, 0), (wide / 2, e + .1, .22), 0, 9., hide="b", tint=tint)
        mid, step = r + .45, (wide - 1.) / drums
        with m.at(-wide / 2, 0, mid, lean=90):
            lathe(m, "steel", [(.1, 0), (.1, wide)], seg=6, tint="silver")
            for k in range(drums):
                a = .1 + k * step
                lathe(m, "rope", [(r * .72, a + .06), (r * .8, a + step * .5), (r * .7, a + step - .1)], seg=16, limit=80, tint=m.pick(ROPES))
                for e in (a, a + step - .07):
                    lathe(m, "steel", [(.1, e), (r, e), (r, e + .07), (.1, e + .07)], seg=18, tint=tint)
            for e in (-.45, wide + .05):
                lathe(m, "steel", [(0, e), (.3, e), (.2, e + .12), (.2, e + .28), (.3, e + .4), (0, e + .4)], seg=10, tint="silver")
        box(m, "steel", (wide / 2 - .78, -.62, .1), (wide / 2 - .1, .62, mid + .42), .06, tint=tint)
        box(m, "steel", (wide / 2 - .7, .62, .5), (wide / 2 - .2, 1.3, 1.), .05, tint="grey")
        for s in np.linspace(-wide / 2 + .05, wide / 2 - 1., drums + 1):
            box(m, "steel", (s, -.55, .2), (s + .09, .55, mid), 0, 9., tint=tint)


def windlass(m, x, y, z, hole, tint="green"):
    """One anchor's windlass: a wheel for the chain, its brake, a drum beside it, and the chain running forward to the hole in the deck."""
    winch(m, x, y, z, 180, 3.2, 1, tint, .8)
    with m.at(x + .9, y, z + 1.25, lean=90):
        lathe(m, "steel", [(.1, -.3), (.95, -.3), (.95, -.2), (.55, -.12), (.55, .12), (.95, .2), (.95, .3), (.1, .3)], seg=14, tint=tint)
    a, b = np.array([x + .9, y + .2, z + 1.85]), np.array([*hole, z + .25])
    _chain(m, [a, (a + b) / 2 - (0, 0, .25), b])
    lathe(m, "steel", [(.85, 0), (.85, .3), (.7, .36), (.5, .3), (.5, .04)], *hole, z, seg=14, tint=tint)
    lathe(m, "rubber", [(.5, .09), (0, .09)], *hole, z, seg=10, tint="black")


def _chain(m, points, size=.34):
    """A ship's chain: fat flat links set crosswise by turns, 24 triangles each."""
    q = np.asarray(points, float)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    at = np.arange(0, far[-1], size * .8)
    p = np.stack([np.interp(at, far, q[:, k]) for k in range(3)], -1)
    way = unit(np.gradient(p, axis=0))
    for k, (c, w) in enumerate(zip(p, way)):
        side = unit(np.cross(w, (0, 0, 1))) if k % 2 else unit(np.cross(w, (1., 0, 0)))
        for s in (-1, 1):
            bits.sticks(m, "rust", [c - w * size * .5 + side * s * size * .22], [c + w * size * .5 + side * s * size * .22], size * .14, "#8f6a55", 4)


def bitts(m, x, y, z, turn=0., tint="charcoal", r=.24):
    """A pair of bollards as thick as a man's waist, one with a rope round it now and then."""
    with m.at(x, y, z, turn):
        box(m, "steel", (-1.1, -.4, 0), (1.1, .4, .08), 0, 9., hide="b", tint=tint)
        for s in (-.65, .65):
            lathe(m, "steel", [(r, .08), (r, .78), (r * 1.25, .8), (r * 1.25, .9), (0, .92)], s, 0, 0, seg=10, tint=tint)
        if m.chance(.5):
            for k in range(4):
                lathe(m, "rope", [(r + .01, .2 + k * .09), (r + .08, .245 + k * .09), (r + .01, .29 + k * .09)], .65, 0, 0, seg=9, limit=80, tint=ROPES[0])


def chock(m, x, y, z, turn=0., tint="charcoal"):
    """A roller fairlead at the ship's side: two upright rollers and one lying, in a heavy frame."""
    with m.at(x, y, z, turn):
        box(m, "steel", (-.9, -.25, 0), (.9, .25, .12), 0, 9., hide="b", tint=tint)
        for s in (-.55, .55):
            lathe(m, "steel", [(.16, .12), (.13, .4), (.16, .68), (0, .7)], s, 0, 0, seg=8, tint="silver")
        box(m, "steel", (-.9, -.2, .7), (.9, .2, .8), .02, 9., tint=tint)
        for s in (-.85, .85):
            box(m, "steel", (s - .05, -.2, .1), (s + .05, .2, .72), 0, 9., tint=tint)


def coil(m, x, y, z, r=.6, tint=None):
    """A mooring rope flaked down in rings."""
    tint = tint or m.pick(ROPES)
    for lay, out in enumerate((r, r * .78)):                      # two layers, each rope a round ridge beside the next
        w, z0 = .13, z + .11 * lay
        line = [(out, -.1), (out, .04)] + [p for k in range(4 - lay) for p in ((out - (k + .5) * w, .11), (out - (k + 1) * w, .04))] + [(max(.02, out - (4 - lay) * w), -.1)]
        lathe(m, "rope", [p for p in line if p[0] > 0], x + .05 * lay, y, z0, seg=14, limit=40, tint=tint)


def breakwater(m, x, y, z, high, wide, tint, sweep=3.):
    """A plate wall across the foredeck, swept back to the sides, that throws green seas overboard. Brackets hold it from behind."""
    line = [(x + wide, y - sweep), (x, y), (x - wide, y - sweep)]
    for a, b in zip(line, line[1:]):
        long = float(np.hypot(*np.subtract(b, a)))
        with m.along(a, b, z):
            box(m, "steel", (0, 0, 0), (long, .1, high), 0, 3., hide="b", tint=tint)
            box(m, "steel", (-.05, -.1, high), (long + .05, .2, high + .1), .02, 9., tint=tint)
            for k in np.arange(.8, long, 1.9):
                bits.sheets(m, "steel", [[(k, .1, 0), (k, 1.2, 0), (k, .2, high * .9), (k, .1, high * .9)]], .05, tint=tint)
            bits.drips(m, long, high - .05, high * .8, .7)


def foremast(m, x, y, z, high, tint="white", lamps=True):
    """The mast at the bow: a tapering tube on struts, a ladder, a small top with the lamp every ship must show, a bell, a horn and two floodlights."""
    lathe(m, "steel", [(.48, 0), (.36, .1), (.16, high), (0, high + .02)], x, y, z, seg=10, tint=tint)
    bits.sticks(m, "steel", [(x - 1.5, y - 1.6, z), (x + 1.5, y - 1.6, z)], [(x, y, z + high * .5)] * 2, .09, tint, 4)
    bits.rungs(m, (x, y - .52, z + .2), (x, y - .3, z + high - .4), .4, .33, tint)
    top = z + high * .74
    box(m, "steel", (x - .9, y - .9, top - .06), (x + .9, y + .7, top), 0, tint=tint)
    bits.rail(m, [(x - .85, y - .85, top), (x - .85, y + .65, top), (x + .85, y + .65, top), (x + .85, y - .85, top)], 1., 1.2, 2, tint)
    for s in (-1, 1) if lamps else ():
        with m.at(x + s * .6, y - .9, top):
            floodlight(m, 0, 0, .5, .5, 40., tint="charcoal", lights=s > 0)
    with m.at(x, y, z + high, size=3.):
        marine.light(m)


def funnel(m, c, y, deck, casing, half, top, badge, reach=5.):
    """The engine casing and the funnel on it. casing and top are heights over the deck, half is half the casing's width, reach half its length; badge(m) draws on a side, in its
    wall's frame."""
    bits.block(m, bits.square(-half, y - reach, half, y + reach), deck, casing, c.house, c.decks_up)
    for a, b, sides in (((half, y - reach), (half, y + reach), 1), ((-half, y + reach), (-half, y - reach), 1), ((-half, y - reach), (half, y - reach), 0)):
        long = abs(a[0] - b[0]) + abs(a[1] - b[1])
        with m.along(a, b, deck):
            for k in range(1, int(casing / 3)):
                box(m, "steel", (-.05, -.05, k * 3 - .05), (long + .05, 0, k * 3 + .05), 0, 30., hide="f", tint=c.house)
            spots = [(1.3, casing - 4.), (long - 3.6, casing - 4.)] if sides else [(long / 2 - 5.4, casing - 4.4), (long / 2 + 3.1, casing - 4.4)]
            for x, z in spots:
                louvres(m, x, z, x + 2.3, z + 2.3, -.137, c.house, pitch=.23, blade=.16)
            bits.drips(m, long, casing - .05, 2.4, c.age, holes=[(x - .2, z, x + 2.6, z + 2.5) for x, z in spots])
            bits.door(m, long * .5, 0, c.house, lit=not sides, leaf=c.trim)
            _plumbing(m, long, casing, c.house)
    up = deck + casing + .08
    bits.rail(m, [(x, v, up) for x, v in bits.square(.1 - half, y - reach + .1, half - .1, y + reach - .1)], tint=c.house, closed=True)
    _stack(m, c, y, up, deck + top, badge)


def _plumbing(m, long, high, tint):
    """What breaks up a casing's wall: air pipes that climb it in clips, and the words every ship has there."""
    for x, top in ((.22, high - 1.), (.44, high * .6), (long - .3, high - .4)):
        bits.sticks(m, "steel", [(x, -.14, 0)], [(x, -.14, top)], .09, tint, 5)
        bits.sticks(m, "steel", [(x - .15, -.07, z) for z in np.arange(1.5, top, 3.)], [(x + .15, -.07, z) for z in np.arange(1.5, top, 3.)], .06, tint, 4)
    mid = long * .5
    for x in (mid - 1.5, mid + 1.6):
        marine.lifebuoy(m, x, 1.55, r=.38, plain=True)
    box(m, "gloss", (mid + 2.4, -.24, .9), (mid + 3.1, 0, 1.7), .03, hide="b", tint="red")                    # the fire hose
    for k in range(2 * (high > 10)):
        rooftop.split(m, long * .7 + k * 1.25, 4.4, drop=.9)
    if high > 10:
        letters.flat(m, "paint", [("#a5352b", letters.moved(letters.lay("NO SMOKING", "heavy", .95, fine=.04), long * .53, 3 * round(high * .14) + 1.5))], -.012)        # between two ledges


def _stack(m, c, y, z, top, badge):
    """The funnel itself: a round-cornered shaft in the line's paint, black at its head, pipes sticking out of it."""
    q, band = bits.square(-2.7, y - 3.5, 2.7, y + 2.5), .18 * (top - z)
    bits.block(m, q, z, top - z - band, c.funnel, lid=False, soft=.9, stuff="shipside")
    bits.block(m, q, top - band, band, "charcoal", "black", .03, soft=.9)
    for a, b, flip in (((2.7, y - 3.5), (2.7, y + 2.5), 0), ((-2.7, y + 2.5), (-2.7, y - 3.5), 1)):
        with m.along(a, b, z):
            badge(m, 3., top - z - band)
            wear.band(m, "streaks", .9, 5.1, top - z - band, 1.8, .8, y=-.02)
    for k, (x, e, r, high) in enumerate(((-1.1, -1.6, .55, 2.), (1.1, -1.6, .55, 1.8), (-.9, .6, .3, 1.4), (.1, .7, .22, 1.7), (1., .5, .3, 1.2))):
        with m.at(x, y + e, top, tip=12):
            lathe(m, "steel", [(r, -.2), (r, high), (r * .82, high), (r * .82, high - .4), (0, high - .4)], seg=10, tint="black")
    bits.rungs(m, (1.9, y - 3.62, z), (1.9, y - 3.62, top + .6), .42, .33, "white", stand=0.)


def pipes(m, h, y0, y1, half, z=1.1, tint="#9c5a3e"):
    """Pipes and the cable tray that run the length of the hatches on both sides, with the red boxes of the fire hoses."""
    for s in (-1, 1):
        for k, (r, paint) in enumerate(((.11, tint), (.07, "silver"), (.05, "green"))):
            deck = h.deck(0, 9)
            bits.sticks(m, "steel", [(s * (half + .1 + k * .2), y0, deck + .3)], [(s * (half + .1 + k * .2), y1, h.deck(y1, 9) + .3)], r, paint, 5)
        for y in np.arange(y0 + 9, y1, 27.2):
            x, d = s * (half + .55), h.deck(y, 9)
            box(m, "gloss", (x - .14, y - .4, d + .5), (x + .14, y + .4, d + 1.3), .02, tint="red")
            bits.sticks(m, "steel", [(x, y, d)], [(x, y, d + .5)], .05, "red", 4)
            with m.at(x, y + .9, d):
                lathe(m, "gloss", [(.08, 0), (.08, .8), (.13, .82), (.13, .9), (0, .95)], seg=7, tint="red")


def foredeck(m, h, c, y_winch, tint):
    """Two windlasses, two mooring winches, bollards, rollers and ropes, in the narrowing bow."""
    z = h.deck(y_winch) + .02
    for s in (-1, 1):
        windlass(m, s * .11 * c.wide, y_winch, z, (s * .11 * c.wide + .9, y_winch + 4.6), tint)
    for s in (-1, 1):
        y = y_winch - 5.2
        winch(m, s * .2 * c.wide, y, h.deck(y) + .02, s * 62, 3.2, 2, tint)
    moorings(m, h, [y_winch - 7, y_winch - 1, y_winch + 4.5])
    coil(m, .5, y_winch - 4., z), coil(m, -2.2, y_winch - 6.5, z, .5)
    for x, y in ((-3.4, -7.5), (2.6, -7.2), (0, 3.4)):
        bits.mushroom(m, x, y_winch + y, z, .36, 1.2, "white")


def moorings(m, h, ys):
    """Bollards and roller leads along both sides at ys."""
    for y in ys:
        for s in (-1, 1):
            x, a = h.rail(y)[0], h.rail(y + 1.)[0]
            turn = np.degrees(np.arctan2(1., -(x - a))) * s
            bitts(m, s * (x - 1.9), y - 1.6, h.deck(y, x - 1.9), 90)
            chock(m, s * (x - .5), y + .6, h.deck(y, x - .5), turn)


def sterndeck(m, h, c, y, tint):
    """Winches, bollards and ropes at the after end."""
    z = h.deck(y) + .02
    for s in (-1, 1):
        winch(m, s * .24 * c.wide, y, z, 0, 4., 2, tint)
        bitts(m, s * .4 * c.wide, max(y - 1.2, h.net[-1, 0, 1] + 1.6), h.deck(y, .4 * c.wide), 90)
        chock(m, s * .18 * c.wide, h.net[-1, 0, 1] + .6 - h.tuck * .9, h.deck(y, .18 * c.wide), 0)
    coil(m, 1.2, y + .6, z, .7), coil(m, -1.6, y - .3, z, .55)


# cranes -------------------------------------------------------------------------------------------------------

def crane(m, x, y, z, tall, reach, way, tint="yellow", number="1"):
    """A deck crane at rest: a fat post, the house that turns on it with the driver's glass cab, and the jib laid down along way degrees over the boxes. 1,500 triangles."""
    lathe(m, "steel", [(1.45, 0), (1.45, .2), (1.15, .5), (1.05, tall - .6), (1.45, tall - .3), (1.45, tall), (0, tall)], x, y, z, seg=16, limit=50, tint="white")
    _post(m, x, y, z, tall, tint, number)
    with m.at(x, y, z + tall, way):                                    # the jib points to +y here
        box(m, "steel", (-1.35, -1.9, .05), (1.35, 1.3, 2.9), .1, tint=tint)
        box(m, "steel", (-1.1, -2.9, .5), (1.1, -1.9, 1.9), .06, tint="charcoal")
        bits.sticks(m, "steel", [(-1., -1.6, 2.9), (1., -1.6, 2.9)], [(-.5, -.7, 6.2), (.5, -.7, 6.2)], .16, tint, 4)
        bits.sticks(m, "steel", [(-1., .9, 2.9), (1., .9, 2.9), (-.5, -.7, 6.2)], [(-.5, -.7, 6.2), (.5, -.7, 6.2), (.5, -.7, 6.2)], .12, tint, 4)
        marine.house(m, bits.square(1.4, -.2, 2.7, 1.9), .6, 2.1, {2: -.3}, {1: [(.5, 1.9, .08, .92, 2)], 2: [(.3, 1.9, .06, .94, 1)], 3: [(.9, 1.9, .5, .95, 1)]}, tint="white", stuff="steel")
        marine.slab(m, "steel", bits.square(1.35, -.3, 2.75, 2.3), 2.78, .1, .02, tint="white")
        _jib(m, reach, tint)
        bits.sticks(m, "steel", [(-.4, -.7, 6.1), (.4, -.7, 6.1)], [(-.35, reach - .8, 1.9), (.35, reach - .8, 1.9)], .035, "charcoal")
        for s in (-1, 1):
            with m.along((0, 1.3), (0, -1.9)) if s < 0 else m.along((0, -1.9), (0, 1.3)):
                with m.at(1.6, -1.355, 1.1):
                    word(m, number, 1.)


def _post(m, x, y, z, tall, tint, number):
    """What is bolted to a crane's post: a ladder, a platform round its head, cables, weld rings, a warning band."""
    bits.rungs(m, (x, y - 1.2, z + .3), (x, y - 1.2, z + tall - .3), .44, .33, tint)
    for v in (.34, .62):
        lathe(m, "steel", [(1.05, -.06), (1.14, -.06), (1.14, .06), (1.05, .06)], x, y, z + tall * v, seg=16, tint="white")
    for v, paint in ((1.5, "#d9a53a"), (1.7, "charcoal"), (1.9, "#d9a53a"), (2.1, "charcoal")):
        lathe(m, "paint", [(1.155, 0), (1.15, .2)], x, y, z + v, seg=16, limit=50, tint=paint)
    at, a = z + tall - 1.9, np.linspace(0, 2 * np.pi, 11)[:-1] + np.pi / 10
    lathe(m, "steel", [(1., -.08), (1.7, -.08), (1.7, 0), (1., 0)], x, y, at, seg=10, tint=tint)
    bits.rail(m, [(x + 1.64 * np.cos(v), y + 1.64 * np.sin(v), at) for v in a if abs(v - 1.5 * np.pi) > .4], 1.05, 1.3, 2, tint)
    cable = [(x + 1.12 * np.cos(v), y + 1.12 * np.sin(v)) for v in (3.9, 4.04, 4.2)]
    bits.sticks(m, "rubber", [(*p, z) for p in cable], [(*p, at) for p in cable], .045, "charcoal", 4)
    _foot(m, x, y, z, tint, number)


def _foot(m, x, y, z, tint, number):
    """A door to starboard, a switch box to port, and the crane's number over both."""
    for s in (-1, 1):
        with m.along((x + s * 1.2, y - s), (x + s * 1.2, y + s), z):
            if s > 0:
                box(m, "steel", (.45, 0, 0), (1.55, .5, 2.3), .03, hide="b", tint="white")
                bits.door(m, 1, .05, "white", leaf=tint)
            else:
                box(m, "steel", (.7, -.1, .9), (1.3, .3, 1.8), .03, tint="grey")
            letters.flat(m, "paint", [("charcoal", letters.moved(letters.lay(number, "heavy", 1.3, fine=.03), 1, 4.2))], over=lambda q: _round(q, 1.14))


def _round(q, r):
    """Flat letters laid round a post of radius r whose middle stands 1.2 behind the wall's plane at x = 1."""
    a = (q[:, 0] - 1) / r
    n = np.stack([np.sin(a), -np.cos(a), 0 * a], -1)
    return n * r + np.stack([1 + 0 * a, 1.2 + 0 * a, q[:, 1]], -1), n


def word(m, words, high, ink="charcoal"):
    letters.flat(m, "paint", [(ink, letters.lay(words, "heavy", high, fine=.03))], -.006)


def _jib(m, reach, tint):
    """A lattice arm of four pipes, narrower at both ends, with a hook block under its tip."""
    ys = np.linspace(1.2, reach, 9)
    w, t = np.interp(ys, [1.2, 4, reach], [.95, .8, .3]), np.interp(ys, [1.2, 4, reach - 3, reach], [.25, .7, .6, .2])
    ring = np.stack([np.stack([a * w, ys, 1.4 + b * t], -1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for line in ring:
        bits.sticks(m, "steel", line[:-1], line[1:], .1, tint, 4)
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        bits.sticks(m, "steel", a[1:-1], b[1:-1], .05, tint)
        bits.sticks(m, "steel", a[:-1], b[1:], .045, tint)
    box(m, "steel", (-.4, reach - .5, 1.1), (.4, reach + .4, 1.8), .05, tint=tint)
    box(m, "steel", (-.3, reach - .35, .1), (.3, reach + .2, .9), .06, tint="charcoal")
    lathe(m, "steel", [(.05, -.1), (.16, .05), (.05, .2)], 0, reach - .08, -.1, seg=8, tint="charcoal")

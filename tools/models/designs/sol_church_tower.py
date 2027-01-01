"""The tower of the cathedral of the shipwrecked: the west door with ships carved in its doors, a figurehead in a niche over it who is prayed to as Our Lady, a clock that keeps the
time of a ship's chronometer which stopped, the bells in their open room, and four pinnacles that pilots steer by."""
import math

import numpy as np

from parts import birds, fittings, lamps, mouldings, ramparts, roofs, signs, wear
from parts.crests import relief

from parts.ramparts import Lancet
from shop.solids import beam, box, floor, lathe, panel, plate, rod

from . import sol_church as church
from .lm_churches import robed
from .sol_church import COPPER, STONE, TRIM, Glass, scene, stonework, tired

MID, HALF, TOP = 19., 4.4, 27.                     # the tower's middle along y, half its width, where its walls end
STAGES = (9.6, 17.92)                              # the two ledges that go round it
RING = [(-HALF, MID - HALF), (HALF, MID - HALF), (HALF, MID + HALF), (-HALF, MID + HALF)]
DOOR = "#3f8790"                                   # the doors are painted with what is left over from the boats
BELL = Lancet(1.2, 4.7, tint=TRIM, stuff="stone", wall=STONE, lights=0, deep=.5, splay=0., steps=6)


def draw(m):
    door = Gate(2.6, 5., spring=3.6, deep=.62, carved=True)
    views = {2: [(HALF, 0., door), (HALF, 10.9, Glass(1.5, 4.7, scene(m, "ship", 13, 39, .8, .33), .13, lights=2))],
             1: [(HALF, 10.9, Glass(1.4, 4.7, scene(m, "anchor", 11, 37, .8, .3), .13))], 3: [(HALF, 10.9, Glass(1.4, 4.7, scene(m, "cross", 11, 37, .7, .35), .13))], 0: []}
    for k in range(4):
        side(m, k, views[k])
    corners(m)
    ledges(m)
    crown(m)
    belfry(m)
    front(m)


def side(m, k, things):
    """One of its four walls, from the back one round against the clock: big stones above, two openings for the bells."""
    a, b = RING[k], RING[(k + 1) % 4]
    wide, low = 2 * HALF, 11. if k == 0 else 0
    stonework(m, a, b, [(0, low), (wide, low), (wide, STAGES[0]), (0, STAGES[0])], things[:1] if k == 2 else (), (.66, .54), 1.7) if not low else None
    stonework(m, a, b, [(0, STAGES[0]), (wide, STAGES[0]), (wide, STAGES[1]), (0, STAGES[1])], [t for t in things if t[1] > 9], (.8, .66), 2.1)
    bells = [(HALF + s * 1.6, 19.2, BELL) for s in (-1, 1)]
    stonework(m, a, b, [(0, STAGES[1]), (wide, STAGES[1]), (wide, TOP), (0, TOP)], bells, (.9, .76), 2.35)
    with m.along(a, b):
        _old(m, wide, low, church.boxes(things + bells))
        church.bled(m, wide, TOP - .45, 3, (1.5, 4.))
        _droppings(m, bells)
    if not low:
        church.foot(m, [a, b], high=.6 if k != 2 else .1)


def corners(m):
    """Square piers that clasp the corners: broad ones up to the bells, slimmer ones beside them."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z0, z1, out, w in ((0, STAGES[1] - .1, .24, 1.35), (STAGES[1], TOP - .25, .12, 1.05)):
                x, y = sx * (HALF + out), MID + sy * (HALF + out)
                _clasp(m, x, y, -sx * w, -sy * w, z0, z1, out)


def _clasp(m, x, y, dx, dy, z0, z1, out):
    """Two faces of cut stones round a corner at x, y, the sides that show of it, and a sloping stone on its head."""
    square = [(x, y), (x + dx, y), (x + dx, y + dy), (x, y + dy)]
    square = square if dx * dy > 0 else square[::-1]
    for k, (a, b) in enumerate(zip(square, square[1:] + square[:1])):
        wide = math.dist(a, b)
        mid = np.add(a, b) / 2
        if abs(mid[0] - x) < 1e-6 or abs(mid[1] - y) < 1e-6:
            stonework(m, a, b, [(0, z0), (wide, z0), (wide, z1), (0, z1)], (), (.8, .62), 1.5, "#e9e1d0", start=k % 2)
            with m.along(a, b):
                wear.band(m, "streaks", .01, wide - .01, z1, 2.2, .55, -.03)
                if z0 == 0:
                    wear.band(m, "splash", .01, wide - .01, 0, 1.3, .6, -.03)
        else:
            with m.along(a, b):
                panel(m, "stone", [(0, z0), (wide, z0), (wide, z1), (0, z1)], cut=2., tint=STONE)
    lo, hi = np.min(square, 0), np.max(square, 0)
    box(m, "stone", (*(lo - .05), z1 - .02), (*(hi + .05), z1 + .1), bevel=.03, tint=TRIM)
    if z0 == 0:
        box(m, "stone", (*(lo - .1), -1.), (*(hi + .1), .5), bevel=.03, hide="b", tint=TRIM)


def ledges(m):
    for z in STAGES:                                                   # the lower one stops at the nave, whose roof hides the wall behind it
        mouldings.course(m, [*RING[1:], *RING[:1 if z < 11 else 2]], z - .3, .3, .3, tint=TRIM, age=.6)
    wide = [(x * 1.005, MID + (y - MID) * 1.005) for x, y in RING]                          # a finger out from the blocks, or the two would flicker
    mouldings.cornice(m, [*wide, wide[0]], TOP - .42, .42, .36, None, tint=TRIM, age=.6)


def crown(m):
    """Battlements, a pinnacle at every corner, a low copper roof between them, spouts that throw the rain clear, and a rod for the lightning that found the third pinnacle."""
    out = .2
    ring = [(x + math.copysign(out, x), y + math.copysign(out, y - MID)) for x, y in RING]
    ramparts.battlements(m, ring, TOP, .75, .5, .95, .62, .42, closed=True, stuff="stone", tint=STONE, cap=TRIM)
    for k, (x, y) in enumerate(RING):
        sx, sy = math.copysign(1, x), math.copysign(1, y - MID)
        x, y = x - sx * .25, y - sy * .25
        box(m, "stone", (x - .58, y - .58, TOP - .02), (x + .58, y + .58, TOP + 1.45), bevel=.02, hide="b", tint=STONE)
        mouldings.moulding(m, [(x - .58, y - .58), (x + .58, y - .58), (x + .58, y + .58), (x - .58, y + .58)], "cap", TOP + 1.42, .2, .1, True, tint=TRIM)
        box(m, "stone", (x - .59, y - .59, TOP + 1.47), (x + .59, y + .59, TOP + 1.612), 0, hide="b", tint=TRIM)                  # fills the moulding
        ramparts.pinnacle(m, x, y, TOP + 1.63, 3.4, .8, tint="#d9cfb6" if k == 2 else TRIM)
        with m.at(x + sx * .5, y + sy * .5, TOP - .1, turn=math.degrees(math.atan2(-sx, sy)) + 180):
            _spout(m)
    with m.at(0, MID):
        tip, e = (0, 0, TOP + 1.7), HALF - .1
        sq = [(-e, -e, TOP + .25), (e, -e, TOP + .25), (e, e, TOP + .25), (-e, e, TOP + .25)]
        for a, b in zip(sq, sq[1:] + sq[:1]):
            roofs.cover(m, "seam", [a, b, tip], tint=COPPER, gap=.7, plain=True, rusts=False, age=.2)
        for a, before, after in zip(sq, sq[-1:] + sq[:-1], sq[1:] + sq[:1]):
            roofs.cap(m, "copper", a, tip, roofs.normal([before, a, tip]), roofs.normal([a, after, tip]), COPPER)
        lathe(m, "seam", [(.3, 0), (.2, .25), (.1, .4), (0, .42)], z=TOP + 1.55, seg=10, tint=COPPER)
        rod(m, "iron", (0, 0, TOP + 1.9), (0, 0, TOP + 4.3), .025, 6, taper=.4, tint="black")
    birds.gull(m, HALF - .25, MID + 1.6, TOP + 1.28, 200), birds.gull(m, -1.2, MID + HALF - .05, TOP + 1.28, 250)


def _spout(m):
    """A stone fish with its mouth open, looking out to -y."""
    plate_ = [(0, -.14), (.5, -.1), (.86, .0), (.8, .09), (.9, .12), (.82, .2), (.4, .2), (0, .14)]
    with m.at(0, 0, 0, turn=-90):
        plate(m, "stone", plate_, .2, y=-.1, tint="#b9b29e")
        for s in (-1, 1):
            plate(m, "stone", [(.3, 0), (.56, -.02), (.42, .1)], .05, y=s * .12 - .025, tint="#a59d88")


# the bells -----------------------------------------------------------------------------------------------------------

def belfry(m):
    """A whitewashed room with eight openings; the great bell, cast from a ship's four brass guns, and the ship's own bell beside her."""
    r, z0, z1 = HALF - .5, 18.5, 26.5
    for a, b in zip([(r, MID - r), (-r, MID - r), (-r, MID + r), (r, MID + r)], [(-r, MID - r), (-r, MID + r), (r, MID + r), (r, MID - r)]):
        with m.along(a, b):
            panel(m, "stone", [(0, z0), (2 * r, z0), (2 * r, z1), (0, z1)], [BELL.hole(r + s * 1.6, 19.2) for s in (-1, 1)], cut=2., tint="#cfc8b6")
            for s in (-1, 1):
                with m.at(r + s * 1.6, 0, 19.2):
                    m.quads("stone", [[(-.6, 0, 0), (.6, 0, 0), (.6, .5, 0), (-.6, .5, 0)]], tint=TRIM)
    floor(m, "dock", [(-r, MID - r), (r, MID - r), (r, MID + r), (-r, MID + r)], z0), floor(m, "dark", [(-r, MID - r), (r, MID - r), (r, MID + r), (-r, MID + r)], z1, flip=True)
    with m.at(0, MID):
        for s in (-1, 1):
            beam(m, "dark", (s * .95, -r, 22.9), (s * .95, r, 22.9), .28, .34, tint="#8a7357")
            for y in (-1.8, 1.8):
                beam(m, "dark", (s * .95, y, z0), (s * .95, y, 22.75), .24, .24, tint="#8a7357")
        rod(m, "iron", (-1.1, 0, 23.15), (1.1, 0, 23.15), .06, 8, tint="black")
        box(m, "dark", (-.75, -.16, 22.9), (.75, .16, 23.3), bevel=.02, tint="#6f5a43")
        _bell(m, 0, 0, 22.95, 1.)
        rod(m, "iron", (-.9, 2.6, 22.6), (.9, 2.6, 22.6), .05, 6, tint="black")
        _bell(m, 0, 2.6, 22.55, .5, "#b08d3e")
        lamps.bulb(m, 0, -2.4, 24.6, .05, cord=1.9, lights=True)


def _bell(m, x, y, z, size, tint="#6f9a86"):
    with m.at(x, y, z, size=size):
        shape = [(.84, -1.5), (.86, -1.44), (.78, -1.3), (.62, -1.0), (.54, -.6), (.5, -.3), (.42, -.14), (.2, -.04), (0, 0)]
        lathe(m, "iron", shape, seg=20, limit=40, tint=tint), lathe(m, "iron", [(0, -.2), (.4, -.3), (.5, -1.0), (.84, -1.5)], seg=20, limit=60, tint="#3f4a42")
        rod(m, "iron", (0, 0, -.3), (.05, 0, -1.55), .04, 6, tint="black"), lathe(m, "iron", [(0, -.1), (.1, 0), (0, .1)], .05, 0, -1.5, 8, limit=90, tint="black")


# the west front --------------------------------------------------------------------------------------------------------

class Gate(Lancet):
    """A door under a pointed arch: two leaves of painted planks in a splayed stone frame, on long iron hinges. carved gives them their ships, and the arch its rows of mouldings."""

    def __init__(self, w=1.5, h=3.1, spring=None, deep=.42, carved=False):
        super().__init__(w, h, spring=spring, lights=0, tint=TRIM, stuff="stone", wall=STONE, deep=deep, sill=False)
        self.carved = carved

    def draw(self, m):
        super().draw(m)
        y, half = self.deep - .07, self.w / 2
        line = self.line()
        mid = len(line) // 2
        for s in (-1, 1):
            edge = [(0, .03)] + [(s * half, .03)] + [tuple(p) for p in (line[:mid + 1] if s > 0 else line[mid:][::-1])]
            edge = edge if s > 0 else edge[::-1]
            plate(m, "paint", edge, .07, y=y, back=False, tint=DOOR)
            _leaf(m, s, half, self.spring, y, self.carved)
        box(m, "paint", (-.05, y - .05, .03), (.05, y, self.h - .12), bevel=.008, hide="f", tint="#245a66")
        wear.patches(m, "chips", -half + .1, half - .1, .05, .8, .5, y - .006, cut=.3, low=.5)
        box(m, "stone", (-half - .05, -.1, -.3), (half + .05, self.deep, .035), bevel=.02, hide="fb", tint="#bdb5a2")
        if self.carved:
            _orders(m, self)


def _droppings(m, bells):
    """Below the two openings, where the pigeons sit."""
    for x, z, _ in bells:
        wear.stain(m, "soot", x, z + .1, 1.3, 1.8, .6, -.03), wear.stain(m, "drip", x + .3, z - .1, .7, 1.2, .7, -.031)


def _old(m, wide, low, clear):
    """Dirt on each of the three storeys by itself, clear of the corner buttresses."""
    with m.at(.9):
        inner = [(p - .9, q, r - .9, t) for p, q, r, t in clear]
        if not low:
            tired(m, wide - 1.8, STAGES[0] - .3, .6, inner, .55)
        tired(m, wide - 1.8, STAGES[1] - .3, max(low, STAGES[0]), inner, .55), tired(m, wide - 1.8, TOP - .3, STAGES[1], inner, .65)


def _leaf(m, s, half, spring, y, carved):
    for x in np.linspace(.2, half - .1, 6 if carved else 4)[:-1]:                    # the joints between its planks
        m.quads("dark", [[(s * x - .006, y - .002, .05), (s * x + .006, y - .002, .05), (s * x + .006, y - .002, spring), (s * x - .006, y - .002, spring)]], tint="black")
    for z in (.45, spring - .25) if not carved else (.42, spring + .02):
        with m.at(s * half, y, z, mirror=s > 0):
            beam(m, "iron", (.02, -.012, 0), (half * .78, -.012, 0), .075, .024, up=(0, -1, 0), bevel=.004, tint="black")
            for a in (-1, 1):
                beam(m, "iron", (half * .5, -.012, 0), (half * .68, -.012, a * .16), .04, .02, up=(0, -1, 0), bevel=0, taper=.5, tint="black")
    lathe_ring(m, s * .2, y, 1.15)
    (_panels if carved else _studs)(m, s, half, spring, y)


def lathe_ring(m, x, y, z, r=.085):
    """A drop handle: a ring through a boss."""
    with m.at(x, y, z):
        box(m, "iron", (-.045, -.02, -.02), (.045, 0, .1), bevel=.006, hide="f", tint="black")
        fittings.loop(m, "iron", [(r * math.sin(a), -.045, r * math.cos(a) - r + .04) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], .012, 5, tint="black")


def _studs(m, s, half, spring, y):
    """Two rows of nails, clenched on the inside."""
    fittings.bolts(m, [(s * x, y - .01, z) for z in (.9, 1.5) for x in np.linspace(.2, half - .15, 4)], r=.018, stuff="iron", tint="black", plain=True)


def _panels(m, s, half, spring, y):
    """Carved fields, three to a leaf: a ship leaves, a storm, a hand on a plank."""
    names = (("anchor", "ship", "wheel"), ("fish", "lighthouse", "star"))[s > 0]
    for k, name in enumerate(names):
        z = .86 + k * .96
        x = s * (half / 2 + .02)
        w, h = .8, .74
        for a, b in (((x - w / 2, z - .1), (x + w / 2, z - .1)), ((x - w / 2, z - .1 + h), (x + w / 2, z - .1 + h)), ((x - w / 2, z - .1), (x - w / 2, z - .1 + h)), ((x + w / 2, z - .1), (x + w / 2, z - .1 + h))):
            beam(m, "paint", (a[0], y - .02, a[1]), (b[0], y - .02, b[1]), .07, .04, up=(0, -1, 0), bevel=.01, tint="#5aa0a6")
        relief(m, name, x, z + .27, .62, y - .002, tint="#e4d3a4", high=.05, stuff="paint", soft=.004)


def _orders(m, u):
    """Three mouldings that step out round the door, each on a thin shaft, and a hood with a knot of rope at its point."""
    from parts.mouldings import trace
    from shop.solids import sweep
    for by, wide, out in ((.2, .15, .1), (.4, .15, .17), (.62, .2, .26)):
        over = u.line(by)[::-1]
        path = [(over[0][0], 0, .1), *[(x, 0, z) for x, z in over], (over[-1][0], 0, .1)]
        sweep(m, "stone", trace([(.5, 0), (.5, .4), (.2, 1, "round"), (-.3, .8, "round"), (-.5, .3), (-.5, 0)], wide, out), path, up=(0, -1, 0), smooth=True, limit=50, ring_closed=False, tint=TRIM)
        for x in (over[0][0], over[-1][0]):
            box(m, "stone", (x - wide * .7, -out - .05, u.spring - .1), (x + wide * .7, 0, u.spring + .1), bevel=.02, hide="f", tint=TRIM)
            box(m, "stone", (x - wide * .7, -out - .05, 0), (x + wide * .7, 0, .34), bevel=.02, hide="fb", tint="#cfc6b2")


def front(m):
    """What hangs and stands on the west front: the lady from the bow of the Santa Rita in her blue niche, ship's lanterns, the clock, the year, and broad steps worn hollow."""
    with m.along((HALF, MID + HALF), (-HALF, MID + HALF)), m.at(HALF):
        _lady(m)
        for s in (-1, 1):
            lamps.onion_lantern(m, s * 2.35, 0, 4.1, drop=.25, size=1.5, bracket=.45, tint="#2b2620")
            fittings.hook(m, s * 2.35, 0, 3.4, "eye")
        _clock(m)
        with m.at(0, 0, 10.2):
            signs.lettered(m, [("DEL MAR VINIMOS", "roman", "#4f4637", 0, 0, 2.9, .22)], 3.26, .4, tint=TRIM, stuff="stone", thick=.07)
        fittings.conduit(m, [(-3.0, 0, 9.2), (-3.0, 0, 4.2), (-2.5, 0, 4.2)], tint="#b9b2a2")
    box(m, "stone", (-2.5, MID + HALF - .3, -.6), (2.5, MID + HALF + .6, .03), bevel=.02, hide="bk", tint="#c9c1ad")


def _lady(m, z=6.3):
    """Carved for the bow of a brig, not for a church; she looks down at whoever stands in the door."""
    with m.at(0, 0, z):
        box(m, "stone", (-.72, -.5, -.3), (.72, 0, 0), bevel=.03, hide="f", tint=TRIM)
        mouldings.console(m, 0, -.3, .5, .55, .42, leaf=True, tint=TRIM)
        box(m, "smooth", (-.62, -.05, 0), (.62, .02, 2.2), bevel=.01, hide="f", tint="#5f8fb5")
        for s in (-1, 1):
            box(m, "stone", (s * .68 - .1, -.36, 0), (s * .68 + .1, 0, 2.0), bevel=.02, hide="f", tint=TRIM)
        for a, b in (((-.86, 1.95), (0, 2.62)), ((0, 2.62), (.86, 1.95))):
            beam(m, "stone", (a[0], -.2, a[1]), (b[0], -.2, b[1]), .5, .13, up=(0, 0, 1), bevel=.015, tint=TRIM)
        m.put("smooth", [(-.66, -.03, 2.0), (.66, -.03, 2.0), (0, -.03, 2.55)], [(0, 1, 2)], tint="#5f8fb5")
        with m.at(0, -.24, .02, tip=7):
            robed(m, 1.72, robe="#e9dfc8", mantle="#2f5b94", skin="#b98a63")
        for x in (-.44, .44):
            lathe(m, "led", [(0, 0), (.04, .01), (.04, .14), (0, .15)], x, -.3, .0, 8, tint="#c0392b")


def _clock(m, z=16.72, r=.82):
    """Its hands are brass and stand at twenty past four, which is when the chronometer went under."""
    with m.at(0, 0, z, tip=90):
        lathe(m, "stone", [(r + .2, 0), (r + .2, .06), (r + .1, .1), (r, .05)], seg=32, limit=50, tint=TRIM)
        lathe(m, "gloss", [(r + .01, .045), (0, .045)], seg=32, tint="#1f3350")
    for k in range(12):
        a = math.radians(30 * k)
        p, q = (np.array([math.sin(a) * v, -.052, z + math.cos(a) * v]) for v in ((.56, .74) if k % 3 else (.5, .76)))
        beam(m, "brass", p, q, .05 if k % 3 else .085, .012, up=(0, -1, 0), bevel=0, tint="#d9b45a")
    for deg, long, w in ((130, .42, .07), (120, .68, .045)):
        a = math.radians(deg)
        beam(m, "brass", (-math.sin(a) * .12, -.066, z - math.cos(a) * .12), (math.sin(a) * long, -.066, z + math.cos(a) * long), w, .012, up=(0, -1, 0), bevel=0, taper=.4, tint="#d9b45a")
    wear.stain(m, "drip", .1, z - r - .15, .6, .5, .5, -.03)

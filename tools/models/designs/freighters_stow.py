"""How the boxes stand: hatch covers, the stacks on them with their lashing rods, the posts that carry the outermost rows over the walkway, and the bridges between the bays.

A bay is one length of 40 foot boxes across the ship. Everything about it follows from where it begins, how many rows fit between her rails there and how high each row is.
"""
import numpy as np

from parts import wear
from parts.yard import container
from shop import letters
from shop.solids import box

from . import freighters_bits as bits

STEP, HIGH, LONG, WIDE = 2.52, 2.596, 12.192, 2.438
LIFT = 2.05                     # the boxes' feet over her deck: a man can walk under the outermost row


class Bay:
    """One bay: y0 its after end, n its rows, high its tiers row by row from port to starboard."""

    def __init__(self, h, y0, top, most=99, steps=()):
        room = 2 * min(h.rail(y0)[0], h.rail(y0 + LONG)[0]) - .5
        self.y0, self.y1, self.n = y0, y0 + LONG, min(most, int(room / STEP))
        self.high = np.full(self.n, top)
        for a, b, less in steps:                                       # shares of her width, and how many tiers fewer stand there
            self.high[int(a * self.n + .5):int(b * self.n + .5)] -= less
        self.high = np.maximum(self.high, 0)
        self.z = h.deck(y0 + LONG / 2) + LIFT
        self.half = self.n * STEP / 2

    def x(self, row):
        return (row - (self.n - 1) / 2) * STEP

    def tall(self, row):
        """How many boxes stand in a row, none beyond the ship's sides."""
        return int(self.high[row]) if 0 <= row < self.n else 0

    def over(self, x, tier):
        """Whether boxes stand so high in front of everything from x - half a box to x + half a box."""
        a, b = (np.floor((v + self.half) / STEP) for v in (x - WIDE / 2 + .05, x + WIDE / 2 - .05))
        return a >= 0 and b < self.n and min(self.high[int(a)], self.high[int(b)]) > tier


def line(h, start, count, tops, steps, gap=1.45, **how):
    """Bays one before the other from start. steps: {number of a bay: its steps}."""
    return [Bay(h, start + k * (LONG + gap), tops[k], steps=steps.get(k, ()), **how) for k in range(count)]


def unseen(bays, k, r, t):
    """Which sides of the box in bay k, row r, tier t stand against others: p(ort), s(tarboard), a(ft), f(ore), t(op).

    A side against a neighbour is a blank sheet, as the gap is a hand wide; at the foot near the rail it is kept, where one looks into the gaps. So are the ends at the height of somebody
    who stands on a lashing bridge.
    """
    bay = bays[k]
    inner, head = 1 < r < bay.n - 2, t >= bay.high[r] - 1
    out = [side for side, row in (("p", r - 1), ("s", r + 1)) if t < bay.tall(row) and (inner or t)]
    if head:
        return out
    out.append("t")
    if not inner or t == 3:
        return out
    return out + ["a"] * _beside(bays, k, k - 1, r, t) + ["f"] * _beside(bays, k, k + 1, r, t)


def _beside(bays, k, other, r, t):
    """Does the next bay stand close before this box, and as high?"""
    bay = bays[k]
    return bool(0 <= other < len(bays) and abs(bays[other].y0 - bay.y0) < 15 and bays[other].over(bay.x(r), t))


def boxes(m, bays, firms, lead=.5, shorts=.12, age=.5, cold=()):
    """All boxes of a block of bays. Each stretch of a bay mostly carries one line's boxes, as they are booked and loaded together; lead is how mostly.

    firms: numbers of lines to choose from; cold: (bay, first row, last row) of the cooled ones.
    """
    for k, bay in enumerate(bays):
        mains = [m.pick(firms) for _ in range(4)]
        for r in range(bay.n):
            for t in range(bay.high[r]):
                iced = t < 3 and any(k == a and b <= r <= c for a, b, c in cold)
                firm = mains[(r * 2 // max(bay.n, 1)) * 2 + (t > 2)] if m.chance(lead) else None
                _one(m, bay, r, t, unseen(bays, k, r, t), firm, iced, shorts)


def _one(m, bay, r, t, gone, firm, iced, shorts):
    turned = m.chance(.5)
    way = dict(p="k", s="f", a="r", f="l", t="t") if turned else dict(p="f", s="k", a="l", f="r", t="t")
    hide = "".join(way[s] for s in gone)
    at = bay.x(r) + m.rnd(-.012, .012), bay.y0 + LONG / 2, bay.z + t * HIGH
    if m.chance(shorts) and not iced:
        _pair(m, at, turned, firm, hide)
    else:
        container(m, *at, -90 if turned else 90, 40, None if iced else firm, plain=True, cooler=iced, hide=hide)


def _pair(m, at, turned, firm, hide):
    """Two short boxes in the place of a long one. Where they meet nobody sees their ends."""
    for s in (-1, 1):
        inner = "r" if (s < 0) != turned else "l"
        container(m, at[0], at[1] + s * (LONG - 6.058) / 2, at[2], -90 if turned else 90, 20, firm, plain=True, hide="".join(sorted(set(hide + inner))))


def rods(m, bays, tiers=2, tint="#8d8a82"):
    """Crossed rods over the ends of the lowest boxes, wherever somebody could see them."""
    a, b = [], []
    for k, bay in enumerate(bays):
        for r in range(bay.n):
            hide = unseen(bays, k, r, 0)
            for side, y, out in (("a", bay.y0, -1), ("f", bay.y1, 1)):
                for t in range(min(tiers, bay.high[r]) if side not in hide else 0):
                    for s in (-1, 1):
                        a.append((bay.x(r) - s * 1.1, y + out * (.32 - .06 * t), bay.z + .05))
                        b.append((bay.x(r) + s * 1.12, y + out * .05, bay.z + (t + 1) * HIGH - .12))
    bits.sticks(m, "steel", a, b, .022, tint, foot=True)


# what they stand on -------------------------------------------------------------------------------------------

def hatch(m, h, bay, tint, side="white", lids=3, ends=(), lit=False):
    """The coaming of a hold with its covers, and posts under the rows that stand outside it. ends: (-1 aft or 1 fore, words) for each end that lies open to the deck. lit: her walkway lamps shine here, elsewhere they only glow."""
    half, deck = bay.half - STEP * (1 if bay.n < 11 else 1.02), h.deck(bay.y0 + 6, 9)
    top = bay.z - .06
    box(m, "steel", (-half + .25, bay.y0 + .1, deck - .1), (half - .25, bay.y1 - .1, top - .42), 0, 4., hide="b", tint=side)          # its top shows in the gaps between the covers
    wide = 2 * half / lids
    for k in range(lids):
        x = -half + k * wide
        box(m, "steel", (x + .05, bay.y0 - .02, top - .42), (x + wide - .05, bay.y1 + .02, top), .03, 3., tint=tint, vary=.05)
    _ribs(m, half - .25, bay, deck, top - .42, side)
    for way, words in ends:
        _front(m, half - .25, bay, deck, top - .42, side, way, words)
    under(m, bay, lit)
    if (bay.high == 0).any():
        _bare(m, bay, half, top, tint)
    posts(m, h, bay, half, tint)


def _ribs(m, half, bay, deck, top, tint):
    """Upright brackets along the coaming, and the ledge over them."""
    for s in (-1, 1):
        bits.sheets(m, "steel", [[(s * half, y, deck), (s * (half + .34), y, deck), (s * (half + .34), y, top), (s * half, y, top)] for y in np.arange(bay.y0 + .8, bay.y1 - .3, 1.77)], .05, tint=tint)
        box(m, "steel", sorted2(s * half, s * (half + .4), bay.y0 + .1, bay.y1 - .1, top - .12, top - .02), sorted2(s * half, s * (half + .4), bay.y0 + .1, bay.y1 - .1, top - .12, top - .02, True), 0, 9.,
            hide="l" if s > 0 else "r", tint=tint)


def _front(m, half, bay, deck, top, tint, way, words):
    """An end of the coaming that one walks along: brackets, a ledge, the number of the hold, rungs up to the covers, a hose box."""
    y = bay.y1 - .1 if way > 0 else bay.y0 + .1
    with m.along((half * way, y), (-half * way, y), deck):
        high, xs = top - deck, np.linspace(1.1, 2 * half - 1.1, max(4, round(half / 1.1)))
        bits.sheets(m, "steel", [[(x, 0, 0), (x, -.3, 0), (x, -.3, high), (x, 0, high)] for x in xs], .05, tint=tint)
        box(m, "steel", (.1, -.34, high - .12), (2 * half - .1, 0, high - .02), 0, 9., hide="f", tint=tint)
        gap = xs[1] - xs[0]
        for k in (1, len(xs) - 3):
            letters.flat(m, "paint", [("charcoal", letters.moved(letters.lay(words, "block", min(.46, 2.9 / len(words)), fine=.04), xs[k] + gap / 2, high * .55))], -.008)
        for k in (0, len(xs) - 2):
            bits.rungs(m, (xs[k] + gap * .5, -.36, .1), (xs[k] + gap * .5, -.36, high + .5), .42, .3, tint)
        box(m, "gloss", (xs[2] + .3, -.26, .55), (xs[2] + .95, 0, 1.3), .03, hide="b", tint="red")
        bits.drips(m, 2 * half, high - .14, high * .7, .8)


def under(m, bay, lit):
    """What one sees overhead on the walkway: the bearers under the outermost boxes, and a lamp on each side."""
    a, b = [], []
    for r in (0, bay.n - 1):
        if bay.high[r]:
            ys = np.linspace(bay.y0 + .7, bay.y1 - .7, 9)
            a += [(bay.x(r) - 1.13, y, bay.z - .01) for y in ys]
            b += [(bay.x(r) + 1.13, y, bay.z - .01) for y in ys]
            bits.lamp(m, bay.x(r), bay.y0 + 4., bay.z - .17, lights=lit)
            a += [(bay.x(r) + s * 1.13, bay.y0 + .03, bay.z) for s in (-1, 1)]
            b += [(bay.x(r) + s * 1.13, bay.y1 - .03, bay.z) for s in (-1, 1)]
    bits.sticks(m, "steel", a, b, .075, "#4b4744", 4)


def sorted2(x0, x1, y0, y1, z0, z1, high=False):
    """One corner of a block whatever the order of its two x."""
    return (max(x0, x1), y1, z1) if high else (min(x0, x1), y0, z0)


def _bare(m, bay, half, top, tint):
    """A hatch cover one can see: seats for the boxes' corners, a stiffened edge, puddles of rust."""
    lid, bare = 2 * half / 3, [r for r in np.nonzero(bay.high == 0)[0] if abs(bay.x(r)) <= half]
    for k in {bay.n: (-1, -1, 0, 0, 1, 1)}.get(len(bare) + 2, (1,)):                             # all over an empty hatch, otherwise on the one cover that lies bare
        w = m.rnd(1, 2.4)
        with m.at(k * lid + m.rnd(-.5, .5) * (lid - w - .3), m.rnd(bay.y0 + 2, bay.y1 - 1.2), top + .006, tip=-90):
            wear.stain(m, m.pick(("blot", "oil")), 0, .5, w, m.rnd(1, 2), .7)
    for r in bare:
        for sx in (-1, 1):
            for y in (bay.y0 + .12, bay.y0 + 5.9, bay.y0 + 6.3, bay.y1 - .12):
                box(m, "steel", (bay.x(r) + sx * 1.13 - .12, y - .1, top), (bay.x(r) + sx * 1.13 + .12, y + .1, top + .05), 0, tint="charcoal")


def posts(m, h, bay, half, tint):
    """What carries the outermost row beside the hatch: a post under each corner, a beam across their heads."""
    for s in (-1, 1):
        x0, x1 = half + .16, bay.half - .08
        for y in (bay.y0 + .12, bay.y0 + LONG / 2, bay.y1 - .12):
            foot = h.deck(y, 9) - .05
            bits.sticks(m, "steel", [(s * (x1 - .12), y, foot)], [(s * (x1 - .12), y, bay.z - .2)], .17, tint, 4)
            bits.sticks(m, "steel", [(s * x0, y, bay.z - .15)], [(s * x1, y, bay.z - .15)], .15, tint, 4)
            bits.sticks(m, "steel", [(s * (x1 - .2), y, bay.z - .9)], [(s * (x1 - .9), y, bay.z - .2)], .07, tint, 4)


def bridge(m, h, y, half, z, tint="white", floors=1, every=2, braced=True):
    """A lashing bridge in the gap between two bays: legs, floors of grating at the head of each tier, rails, a ladder at each end."""
    deck, xs = h.deck(y, 9), np.arange(-half + .1, half, STEP * every)
    xs = np.append(xs, half - .1)
    top = z + floors * HIGH + .1
    for e in (-.42, .42):
        bits.sticks(m, "steel", [(x, y + e, deck) for x in xs], [(x, y + e, top) for x in xs], .12, tint, 4)
    for k in range(floors):
        at = z + (k + 1) * HIGH + .05
        q = np.array([(-half, y - .46, at), (half, y - .46, at), (half, y + .46, at), (-half, y + .46, at)])
        m.quads("grating", [q], q[:, [1, 0]], tint="silver")
        for e in (-.46, .46):
            bits.sticks(m, "steel", [(-half, y + e, at - .1)], [(half, y + e, at - .1)], .11, tint, 4)
        for s in (-1, 1):
            bits.rail(m, [(s * half, y - .46, at), (s * half, y + .46, at)], 1.05, 1., tint=tint)
    for s in (-1, 1):
        x = s * (half - .1)
        if braced:
            bits.sticks(m, "steel", [(x - .04, y - .42, deck + .1), (x + .04, y + .42, deck + .1)], [(x - .04, y + .42, z), (x + .04, y - .42, z)], .05, tint, 4)
        bits.rungs(m, (x + s * .18, y, deck), (x + s * .18, y, top + 1.), .42, .33, tint, (0, 1, 0))


def run_of(m, h, bays, c, holds):
    """Hatches, boxes, rods and bridges of one block of bays. holds: what is written on its after end and on its fore end."""
    n = len(bays)
    for k, bay in enumerate(bays):
        hatch(m, h, bay, c.hatches, c.coaming, ends=[(way, words) for way, words, at in ((-1, holds[0], 0), (1, holds[1], n - 1)) if k == at], lit=k in (min(2, n - 1), 7 if n > 8 else -1))
    for one, two in zip(bays, bays[1:]):
        if two.y0 - one.y1 < 1.6:
            bridge(m, h, (one.y1 + two.y0) / 2, min(one.half, two.half), one.z, c.bridges, c.lash_floors)

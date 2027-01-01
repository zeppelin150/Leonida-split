"""The walls of Hacienda Tapia's moat: the facing, the parapet, the paved strip behind it, the stairs out of the water.

Heights are from the ground of the garden; the sea stands at WATER in here. In a wall's frame the water is at -y and the land at +y. A leg is one
straight length of wall; where the next one turns off, TURN says which way, for that is which way its back has to grow or shrink.
"""
import numpy as np

from parts import docks, fittings, fountains, gardens, mouldings, ramparts, stone, wear
from parts.walls import free
from shop.mesh import Model
from shop.solids import box, lathe, panel, tube

from .hacienda_plan import IRON, PALE, PLASTER, WOOD

WATER, DEEP, TOP, PARAPET, BACK, THICK = -2.4, -7.15, .06, .55, 1.9, .5
LEFT, RIGHT, STOP = -1, 1, 0
SUNK, WALL = "#8f9a86", "#d9ccb2"                        # stone that is always under water, and above it


class Leg:
    """One length of wall from a to b, seen from the water. gaps are where nobody is kept from falling in: (from, to). low is how far down its back is dressed, stair where one runs along it, box whether a sentry box hangs over its first corner."""

    def __init__(self, a, b, turns=(RIGHT, RIGHT), gaps=(), top=PARAPET, low=-.4, every=8., stair=None, box=False):
        self.a, self.b, self.turns, self.gaps, self.top, self.low, self.every = a, b, turns, list(gaps), top, low, every
        self.stair, self.box = stair or (-9., -9.), box
        self.long = float(np.hypot(b[0] - a[0], b[1] - a[1]))

    def ends(self, y):
        """Where it starts and stops, so far behind its face."""
        return -y * self.turns[0], self.long + y * self.turns[1]

    def draw(self, m, kits):
        with m.along(self.a, self.b):
            self.facing(m), self.strip(m)
            for p, q in free(0, self.long, self.gaps):
                self.parapet(m, p, q)
            self.stamped(m, kits)
            if self.box:
                sentry(m, .2, .2)
            elif self.turns[0]:
                corner(m, -.25 * self.turns[0])

    def facing(self, m):
        """Dressed stone down to the bed of the sea, green where the water reaches."""
        m.still = True
        for z0, z1, tint, cut in ((DEEP, WATER - .5, SUNK, 9.), (WATER - .5, TOP - .02, WALL, 2.5)):
            panel(m, "ashlar", [(0, z0), (self.long, z0), (self.long, z1), (0, z1)], cut=cut, tint=tint)
        m.still = False
        docks.tideline(m, 0, self.long, WATER, .8)
        for p in np.arange(0, self.long, 16.):
            wear.band(m, "streaks", p, min(p + 16, self.long), -.1, 1.5, m.rnd(.45, .8))

    def strip(self, m):
        """Slabs behind the parapet, wide enough for a guard, and their outer edge."""
        for p, q, y in [(*self.ends(THICK), THICK)] if not self.gaps else self.pieces():
            far = self.ends(BACK)
            left, right = far[0] if p <= .6 else p, far[1] if q >= self.long - .6 else q
            n = max(1, round((q - p) / 6))
            near, back = np.linspace(p, q, n + 1), np.linspace(left, right, n + 1)
            m.grid("paving", [[(u, y, TOP) for u in near], [(u, BACK, TOP) for u in back]], tint="#d8cdb8")
        (x0, x1), low = self.ends(BACK), self.low
        m.quads("ashlar", [[(x1, BACK, low), (x0, BACK, low), (x0, BACK, TOP), (x1, BACK, TOP)]], tint=WALL)
        for x, t, way in ((0, self.turns[0], 1), (self.long, self.turns[1], -1)):
            if not t:
                q = [(x, BACK, DEEP), (x, 0, DEEP), (x, 0, TOP), (x, BACK, TOP)]
                m.quads("ashlar", [q[::way]], tint=WALL)

    def pieces(self):
        """The strip between the gaps, where it starts behind the parapet, and in them, where it starts at the water."""
        x0, x1 = self.ends(THICK)
        return [(x0 if p == 0 else p, x1 if q == self.long else q, THICK) for p, q in free(0, self.long, self.gaps)] + [(p, q, 0.) for p, q in self.gaps]

    def parapet(self, m, p, q):
        """Plaster between a string of stone and a coping. One can lean on it."""
        x0, x1 = self.ends(THICK)
        x0, x1 = x0 if p == 0 else p, x1 if q == self.long else q
        high = self.top - .1
        look = dict(tint=PLASTER, vary=.02)
        panel(m, "stucco", [(p, TOP), (q, TOP), (q, high), (p, high)], cut=3., **look)
        m.quads("stucco", [[(x1, THICK, TOP), (x0, THICK, TOP), (x0, THICK, high), (x1, THICK, high)]], **look)
        for x, way, inner in ((p, 1, p > 0 or not self.turns[0]), (q, -1, q < self.long or not self.turns[1])):
            if inner:
                m.quads("stone", [[(x, THICK, TOP), (x, 0, TOP), (x, 0, high), (x, THICK, high)][::way]], tint=PALE)
        mouldings.moulding(m, (p, q), [(0, 0), (1, .4), (1, 1), (0, 1)], -.1, .18, .07, tint=PALE, joint=2.6, steps=1, ends=True)
        with m.at(0, THICK / 2, 0):
            mouldings.coping(m, [((x0 if p == 0 else p), 0), ((x1 if q == self.long else q), 0)], high - .015, THICK + .1, .1, "flat", stone=1.7, tint=PALE)

    def clear(self, at, room):
        """Those places of at that no gap and no stair comes near."""
        for p, q in (*self.gaps, self.stair):
            at = at[(at < p - room) | (at > q + room)]
        return at

    def stamped(self, m, kits):
        """Buttresses at even steps with a short pier over each, and between them by turns a spout for the rain and a ring for a boat."""
        n = max(1, round(self.long / self.every))
        step = self.long / n
        at = self.clear(np.arange(1, n) * step, .8)
        m.place(kits["buttress"], [(x, 0, 0) for x in at], vary=.05)
        m.place(kits["pier"], [(x, THICK / 2, self.top - PARAPET) for x in at], vary=.05)
        for k, name in ((2, "planted"), (6, "urn")):
            m.place(kits[name], [(x, THICK / 2, self.top - PARAPET, 37 * x) for x in at[k::8]], vary=.05)
        mids = self.clear((np.arange(n) + .5) * step, 1.)
        m.place(kits["spout"], [(x, 0, 0) for x in mids[::2]], vary=.05)
        m.place(kits["ring"], [(x, 0, 0) for x in mids[1::2]])


def kits():
    """The pieces that stand round the whole estate by the dozen."""
    made = {name: Model(name, k + 5) for k, name in enumerate(("buttress", "pier", "spout", "ring", "urn", "planted"))}
    _buttress(made["buttress"]), _pier(made["pier"]), _spout(made["spout"]), _ring(made["ring"])
    fountains.urn(made["urn"], z=.86, h=.95, style="lidded", plain=True, tint=PALE)
    fountains.urn(made["planted"], z=.86, h=.72, plain=True, tint=PALE)
    with made["planted"].at(0, 0, 1.5):
        gardens.spiky(made["planted"], "agave", .8, plain=True)
    return made


def _buttress(m, half=.55, out=.17):
    """A flat strip of bigger stones with a weathered head."""
    line = [(-half, 0), (-half, -out), (half, -out), (half, 0)]
    for a, b in zip(line, line[1:]):
        for z0, z1, tint in ((DEEP, WATER - .5, SUNK), (WATER - .5, -.5, WALL)):
            m.quads("ashlar", [[(*a, z0), (*b, z0), (*b, z1), (*a, z1)]], tint=tint)
    m.quads("stone", [[(-half, -out, -.5), (half, -out, -.5), (half, 0, -.12), (-half, 0, -.12)]], tint=PALE)
    m.put("stone", [(-half, 0, -.5), (-half, -out, -.5), (-half, 0, -.12), (half, -out, -.5), (half, 0, -.5), (half, 0, -.12)], [(0, 1, 2), (3, 4, 5)], tint=PALE)
    docks.tideline(m, water=WATER, high=.85, folds=line)
    with m.at(0, -out, 0):
        wear.band(m, "streaks", -half, half, -.5, 1.3, .7)


def _pier(m, r=.34):
    """A short stone pier that the coping butts against."""
    box(m, "stone", (-r, -r, TOP - .02), (r, r, .7), bevel=.02, hide="b", tint=PALE)
    rows = [(r, .7), (r + .06, .74), (r + .06, .82), (.001, .965)]
    for (a, z0), (b, z1) in zip(rows, rows[1:]):
        m.quads("stone", [[(-a, -a, z0), (a, -a, z0), (b, -b, z1), (-b, -b, z1)], [(a, -a, z0), (a, a, z0), (b, b, z1), (b, -b, z1)],
                          [(a, a, z0), (-a, a, z0), (-b, b, z1), (b, b, z1)], [(-a, a, z0), (-a, -a, z0), (-b, -b, z1), (-b, b, z1)]], tint=PALE)


def _spout(m):
    """A stone gutter that lets the rain off the paving, and what fifty years of that have done to the wall."""
    box(m, "stone", (-.2, -.34, -.5), (.2, 0, -.36), bevel=.02, hide="f", tint=PALE)
    for s in (-1, 1):
        box(m, "stone", (s * .15 - .05, -.34, -.36), (s * .15 + .05, 0, -.2), bevel=.015, hide="fb", tint=PALE)
    m.quads("paint", [[(-.1, -.006, -.36), (.1, -.006, -.36), (.1, -.006, -.17), (-.1, -.006, -.17)]], tint="#12100e")
    wear.stain(m, "drip", 0, -.52, .55, 1.9, .9, -.008)


def _ring(m):
    """An iron ring to tie a boat to, with its rust."""
    with m.at(0, 0, -1.25):
        box(m, "rust", (-.09, -.03, -.09), (.09, 0, .09), bevel=.008, hide="f")
        fittings.hoop(m, (0, -.06, -.13), (0, 1, .15), .13, .02, "rust", 9)
        wear.stain(m, "rustrun", 0, -.08, .3, .9, .8, -.006)


def corner(m, x):
    """A taller pier with a ball on it where the wall turns."""
    stone.pier(m, x, THICK / 2, TOP - .03, 1.25, .86, "ball", courses=False, tint=PALE)


def sentry(m, x, y, r=.8):
    """A sentry box corbelled out over the corner, older than anything else here, with its door to the garden. The guards keep their umbrellas in it."""
    with m.at(x, y, 0, turn=-45):
        ramparts.turret(m, 0, 0, TOP, r, 2.15, tint=PLASTER, trim=PALE)
        box(m, "paint", (-.3, r - .12, TOP), (.3, r + .015, 1.72), bevel=.006, hide="bk", tint=WOOD)
        for z in (.42, 1.34):
            box(m, "iron", (-.29, r, z), (.2, r + .022, z + .05), bevel=0, hide="k", tint=IRON)
        for s in (-1, 1):
            box(m, "stone", (min(s * .3, s * .42), r - .2, TOP), (max(s * .3, s * .42), r + .05, 1.72), bevel=.01, hide="bk", tint=PALE)
        box(m, "stone", (-.47, r - .2, 1.72), (.47, r + .07, 1.88), bevel=.015, hide="k", tint=PALE)


# the stairs ------------------------------------------------------------------------------------------------------

STEPS, RUN, LOW = 30, 15., -5.


def stairs(m, wide=2., deep=2.2):
    """The only way out of the water: down along the wall towards +x from a landing at the top, a chain to hold on to. In the wall's frame."""
    rise, going = (TOP - LOW) / STEPS, RUN / STEPS
    z = TOP - rise * (np.arange(STEPS) + .5)
    with docks.weedy(m, WATER, .55):
        for k in range(STEPS):
            x, high = k * going, z[k]
            dry = high > WATER - .4
            box(m, "stone", (x - .03, -wide - .04, high - .18), (x + going + .005, 0, high), bevel=.018 if dry else 0, hide="fbl", tint=PALE if dry else SUNK, vary=.06)
        m.still = True
        out = (z[0] - WATER + .5) / rise * going                               # where the line of the steps goes under for good
        panel(m, "ashlar", [(0, WATER - .5), (out, WATER - .5), (0, z[0])], y=-wide, cut=2.5, tint=WALL)
        panel(m, "ashlar", [(0, DEEP), (RUN, DEEP), (RUN, z[-1] - rise), (out, WATER - .5), (0, WATER - .5)], y=-wide, cut=3., tint=SUNK)
        m.quads("ashlar", [[(RUN, -wide, DEEP), (RUN, 0, DEEP), (RUN, 0, z[-1] - .1), (RUN, -wide, z[-1] - .1)], [(0, -wide, -.6), (0, 0, -.6), (0, 0, -.1), (0, -wide, -.1)]], tint=WALL)
        for z0, z1, tint in ((DEEP, WATER - .5, SUNK), (WATER - .5, -.1, WALL)):
            m.quads("ashlar", [[(-deep, 0, z0), (-deep, -wide, z0), (-deep, -wide, z1), (-deep, 0, z1)], [(-deep, -wide, z0), (0, -wide, z0), (0, -wide, z1), (-deep, -wide, z1)]], tint=tint)
        m.still = False
    for x0, x1 in ((-deep, -deep / 2), (-deep / 2, 0)):
        for y0, y1 in ((-wide, -wide / 2), (-wide / 2, 0)):
            box(m, "stone", (x0, y0, -.12), (x1, y1, TOP), bevel=.02, hide="b", tint=PALE, vary=.06)
    docks.tideline(m, water=WATER, high=.75, folds=[(-deep, 0), (-deep, -wide), (.4, -wide)])
    _handhold(m, rise / going)


def _handhold(m, slope):
    spots = [(x, -.07, min(TOP - x * slope + .95, .36)) for x in np.arange(.1, 9.2, 1.8)]           # the first one still on the parapet, not over it
    for x, y, z in spots:
        fittings.hoop(m, (x, y, z), (1, 0, 0), .055, .013, "rust", 7)
    for a, b in zip(spots, spots[1:]):
        tube(m, "rope", fittings.hang(a, b, .12, 5), .024, 6, end="none", tint="tan")
    for x in (-2.05, -.15):
        lathe(m, "iron", [(.1, TOP), (.1, TOP + .03), (.06, TOP + .06), (.055, TOP + .5), (.1, TOP + .56), (.1, TOP + .64), (.04, TOP + .7), (0, TOP + .7)], x, -1.8, 0, 9, tint=IRON)

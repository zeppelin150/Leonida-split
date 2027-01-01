"""How the resort's long buildings are put together out of its rooms: fronts floor by floor, piers that run up them, ends, arcades at their feet, flat roofs."""
import numpy as np

from parts.leaves import cell
from parts.mouldings import blocks
from parts.wear import band

from .palacio_kit import CORAL, TOWELS, WHITE, arched, balcony, belt, chairs, fin, greenery, kit, porthole, room, shelf, stamp, strip, towel, weeps
from .palacio_sea import capital


def _which(plan, kind, letters=None):
    """Floor and place of every room on the plan whose name, or the first letters of it, is kind."""
    return [(f, c) for f, row in enumerate(plan) for c, what in enumerate(row) if what and what[:letters] == kind]


def _first(mine, flats):
    return [(f, c) for f, c in mine if (f, c - 1) not in flats]


def _last(walls, flats, step):
    """Those of the walls (floor, column, x) that have no balcony over them, or with step -1 none under them: their floor and x."""
    return [(f, x) for f, c, x in walls if (f + step, c) not in flats]


class Rooms:
    """Every kind of room of one building, each drawn once however often it is set down. w and h are a bay's width and a floor's height."""

    def __init__(self, tint=WHITE, accent=None, out=1.4, towels=TOWELS, leaf="ivy", plain=False):
        self.tint, self.accent, self.out, self.towels, self.leaf, self.known, self.drawn, self.simple = tint, accent, out, towels, leaf, {}, 0, plain

    def get(self, kind, w, h):
        """kind: a word of room() and a word for its front, as flat/glass, or arch."""
        key = kind, round(w, 3), round(h, 3)
        if key not in self.known:
            what, _, front = kind.partition("/")
            if what == "porthole":
                self.known[key] = [porthole(w, h)]
            elif what == "arch":
                r = min(1.2, w * .3)
                self.known[key] = [arched(w, h, r, min(h - r - .45, 2.1), tint=self.tint)]
            else:
                self.known[key] = [room(w, h, what, front or "glass", s, self.out, self.tint, self.accent, plain=self.simple) for s in (-1, 1)]
        return self.known[key]

    def draw(self, m, plan, w, h, paint, x0=0., z0=0., life=.5):
        """Rooms from x0 to the right and z0 up. plan gives each floor from the lowest up, as a list of kinds, None to leave one out."""
        where, self.drawn = {}, self.drawn + 1
        for f, floor in enumerate(plan):
            for c, kind in enumerate(floor):
                where.setdefault(kind, []).append((x0 + w * (c + .5), 0, z0 + h * f))
        for kind, spots in where.items():
            if kind:
                both, spots = self.get(kind, w, h), np.array(spots)
                side = m.dice.integers(len(both), size=len(spots))
                for j, k in enumerate(both):
                    stamp(m, k, spots[side == j], paint)
                if kind.startswith("flat"):
                    self.sides(m, plan, kind, w, h, paint, x0, z0)
                if life and kind.startswith(("flat", "bow")):
                    self.live(m, spots, w, life, kind, z0)

    def sides(self, m, plan, kind, w, h, paint, x0, z0):
        """A wall at the left of a balcony that has no neighbour there to share one with, and lids on the walls between balconies where the row of them ends."""
        flats = _which(plan, "flat", 4)
        mine = _which(plan, kind)
        bare = _first(mine, flats)
        self.ends(m, [(x0 + w * c, 0, z0 + h * f) for f, c in bare], h, paint)
        walls = [(f, c, x0 + w * (c + 1) - .08) for f, c in mine] + [(f, c, x0 + w * c) for f, c in bare]
        self.lids(m, [(x, z0 + h * (f + 1) - .2) for f, x in _last(walls, flats, 1)], 1, paint)
        drop = .209 + .003 * ((self.drawn + round(self.out * 10)) % 5)
        feet = [(x, z0 + h * f) for f, x in _last(walls, flats, -1)]
        self.lids(m, [(x, z - drop) for x, z in feet], -1, paint)
        self.rims(m, [(x, z - drop, z - .198) for x, z in feet], paint)

    def ends(self, m, spots, h, paint):
        k = self.known.setdefault(("side", h), kit("side"))
        if not k.piles:
            fin(k, .08, h, self.out + .06)
        stamp(m, k, spots, paint)

    def lids(self, m, ends, up, paint):
        y = -self.out - .06
        if ends:
            m.quads("stucco", np.array([[(x, y, z), (x + .16, y, z), (x + .16, 0, z), (x, 0, z)] for x, z in ends])[:, ::up], tint=paint)

    def rims(self, m, ends, paint):
        """What closes the finger's breadth between a lowest wall and the lid under it, which hangs a little lower than the balcony beside it."""
        y = -self.out - .06
        q = [face for x, z, t in ends for face in ([(x, y, z), (x + .16, y, z), (x + .16, y, t), (x, y, t)], [(x, 0, z), (x, y, z), (x, y, t), (x, 0, t)], [(x + .16, y, z), (x + .16, 0, z), (x + .16, 0, t), (x + .16, y, t)])]
        if q:
            m.quads("stucco", q, tint=paint)

    def things(self):
        """Draws what stands about on balconies, the first time it is wanted."""
        if "chairs" in self.known:
            return
        self.known["chairs"], self.known["weep"], self.known["towel"] = chairs(self.tint, self.simple), weeps(.15, 1.9), towel(-self.out)
        for name, box in (("green", None), ("box", "#c98a66")):
            self.known[name] = [greenery(cell(leaf), at, long, box) for leaf, at, long in ((self.leaf, (-1.1, -.3, .6), .8), ("vine", (-.5, .4), 1.25), ("periwinkle", (-.8,), .6), (self.leaf, (.9, .2), 1.0))]

    def live(self, m, spots, w, life, kind, z0):
        """Chairs, towels and troughs of green on some of the balconies, and the marks that rain leaves under their ends."""
        die, far = m.dice.random((len(spots), 4)), .45 if kind.startswith("bow") else 0.
        some = lambda j, share: spots[die[:, j] < share * life]
        shift = lambda p, dx: p + np.column_stack([m.dice.uniform(-dx, dx, len(p)), np.zeros(len(p)), np.zeros(len(p))])
        self.things()
        stamp(m, self.known["chairs"], shift(some(0, .3 if "solid" in kind else .7), .3))          # behind a wall they are seen from above at most
        cloths = shift(some(1, .34), w * .25)
        solid = "solid" in kind                                   # on a wall a box of green stands on top, behind glass on the floor
        if not solid:
            stamp(m, self.known["towel"], cloths - (0, far * .8, 0), paints=self.towels)
        green = some(2, .34 if far == 0 else .15)
        which = m.dice.integers(4, size=len(green))
        for j, k in enumerate(self.known["box" if solid else "green"]):
            stamp(m, k, shift(green[which == j], w * .08) - (0, self.out + far * .95 - .1, -1.02 if solid else -.25))
        if far == 0:
            ends = some(3, .6)
            stamp(m, self.known["weep"], ends[ends[:, 2] > z0 + .1] + (w / 2, -self.out - .062, -.25))


def pier(m, x, z0, z1, out, wide=.6, paint=CORAL, head=True):
    """A pier that runs up between two rows of balconies and stands out past them, with a gilded shell at its head."""
    high = np.linspace(z0, z1, max(2, round((z1 - z0) / 3)) + 1)
    for a, b in zip(high, high[1:]):
        m.quads("stucco", [[(x - wide / 2, -out, a), (x + wide / 2, -out, a), (x + wide / 2, -out, b), (x - wide / 2, -out, b)], [(x + wide / 2, -out, a), (x + wide / 2, 0, a), (x + wide / 2, 0, b), (x + wide / 2, -out, b)],
                           [(x - wide / 2, 0, a), (x - wide / 2, -out, a), (x - wide / 2, -out, b), (x - wide / 2, 0, b)]], tint=paint)
    m.quads("stucco", [[(x - wide / 2, -out, z1), (x + wide / 2, -out, z1), (x + wide / 2, 0, z1), (x - wide / 2, 0, z1)]], tint=paint)
    m.quads("stucco", [[(x - wide / 2, 0, z0), (x + wide / 2, 0, z0), (x + wide / 2, -out, z0), (x - wide / 2, -out, z0)]], tint=paint)
    m.quads("stucco", [[(x + wide / 2, 0, z1 - 1.4), (x - wide / 2, 0, z1 - 1.4), (x - wide / 2, 0, z1), (x + wide / 2, 0, z1)]], tint=paint)        # its back, where it rises over a roof
    if head:
        with m.at(0, -out + .3, 0):
            capital(m, x, z1, wide * 1.5)


def plain(m, long, z0, z1, paint, cut=3.2, holes=()):
    """A bare wall with corners often enough for shade and dirt, cut round square holes."""
    from shop.solids import panel
    panel(m, "stucco", [(0, z0), (long, z0), (long, z1), (0, z1)], holes, cut=cut, tint=paint)


def end(m, rooms, long, z0, floors, h, paint, cols=2, w=3.4, streaks=.35, accent=CORAL):
    """The short end of a building: bare wall at both sides and a few columns of windows in the middle."""
    side, top = (long - cols * w) / 2, z0 + floors * h
    for a, b in ((0, side), (long - side, long)):
        with m.at(a, 0, 0):
            plain(m, b - a, z0, top, paint)
    rooms.draw(m, [["window"] * cols] * floors, w, h, paint, side, z0, 0)
    for x in (side - .1, long - side + .1):
        pier(m, x, z0, top - .35, .16, .55, WHITE, False)
    for f in range(1, floors):                                   # a panel of colour between one window and the next
        for c in range(cols):
            x, z = side + w * (c + .5), z0 + h * f
            m.quads("stucco", [[(x - .9, -.012, z - .5), (x + .9, -.012, z - .5), (x + .9, -.012, z + .7), (x - .9, -.012, z + .7)]], tint=accent)
        for a, b in ((.03, side - .4), (long - side + .4, long - .03)):
            belt(m, [(a, 0), (b, 0)], z0 + h * f - .2, .2, .07, "band", WHITE)
    band(m, "streaks", 0, long, top, 2.2, streaks, holes=[(side, z0, long - side, top)])


def arcade(m, long, high, n, deep=.55, spring=None, paint=WHITE, pier_=.8, back=True, rise=None):
    """Round arches on square piers, in a wall's frame from x = 0: seen from both sides. 150 triangles a bay."""
    from shop.outline import fill
    w = long / n
    r, a = (w - pier_) / 2, np.linspace(0, np.pi, 11)
    spring = spring or high - r - .55
    arc = np.column_stack([r * np.cos(a), spring + (rise or r) * np.sin(a)])
    shape = [(-w / 2, 0), (-r, 0), *arc[::-1], (r, 0), (w / 2, 0), (w / 2, high), (-w / 2, high)]
    k, (p, t) = kit("arch"), fill(shape)
    up = lambda q, y: np.column_stack([q[:, 0], np.full(len(q), float(y)), q[:, 1]])
    k.put("stucco", up(p, 0), t, np.repeat([(0, -1., 0)], len(p), 0), tint="clean")
    if back:
        k.put("stucco", up(p, deep), t[:, ::-1], np.repeat([(0, 1., 0)], len(p), 0), tint="clean")
    way = np.array([(r, 0), *arc, (-r, 0)], float)
    inward = np.array([(-1., 0), *np.column_stack([-np.cos(a), -np.sin(a)]), (1., 0)])
    k.grid("stucco", np.stack([up(way, 0), up(way, deep)]), np.stack([up(inward, 0)] * 2), tint="clean")
    ring = np.column_stack([(r + .2) * np.cos(a), spring + ((rise or r) + .2) * np.sin(a)])
    k.grid("smooth", np.stack([up(ring, -.05), up(arc, -.05)]), np.broadcast_to((0, -1., 0), (2, 11, 3)), tint=WHITE), k.grid("smooth", np.stack([up(ring, 0), up(ring, -.05)]), tint=WHITE), k.grid("smooth", np.stack([up(arc, -.05), up(arc, 0)]), tint=WHITE)
    for s in (-1, 1):                                            # the caps its arches spring from, and its foot
        a0, b0 = sorted((s * (r - .05), s * w / 2))
        blocks(k, "smooth", [(a0, -.06, spring - .16), (a0, -.05, 0)], [(b0, deep + .06, spring), (b0, deep + .05, .5)], "klrtfb", WHITE)
    stamp(m, k, [(w * (j + .5), 0, 0) for j in range(n)], paint)
    m.quads("stucco", [[(0, deep, z), (0, 0, z), (0, 0, t), (0, deep, t)] for z, t in ((.5, spring - .16), (spring, high))] + [[(long, 0, z), (long, deep, z), (long, deep, t), (long, 0, t)] for z, t in ((.5, spring - .16), (spring, high))], tint=paint)


def deck(m, x0, y0, x1, y1, z, stuff="travertine", tint="#efe2cc", cut=4.):
    from shop.solids import floor
    floor(m, stuff, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, cut=cut, tint=tint)


__all__ = ["Rooms", "pier", "plain", "end", "arcade", "deck", "balcony", "belt", "fin", "shelf", "strip"]

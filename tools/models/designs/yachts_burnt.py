"""What the fire leaves of No Refunds. She is drawn by the same hand as the whole yacht, but every piece goes through the fire on its way into the model.

ev_yacht.gd puts her in the white yacht's place once the flames are out: aground, her upper works dry, later lifted and towed away. The fire began in
the engine room, went up through the saloon and left the bow alone. So the stern and both decks are black, with grey patches where the resin has burnt
off the glass cloth; the black top has come down on its port side; panes and cushions are gone; and the great duck has run out over the foredeck.
"""
import numpy as np

from parts import hulls
from shop.mesh import Model, Pile, unit
from shop.order import model
from shop.solids import beam, tube
from shop.stuffs import add

from . import yachts_burnt_room as room
from . import yachts_fast as fast
from .yachts_fast_plan import DECK, FLY, ROOF as TOP

add("char", "canvas", .5)          # the glass cloth a hull is made of, once its resin has burnt: woven, dull, seen from one side like the rest

OUT = ("led", "lamp", "atlas_cloths", "wicker")          # lamps are out, towels and baskets are gone
SHELL = ("gelcoat", "teak")                              # broad faces, cut finer so that the scorch has an edge
PANES, BURST = ("atlas_halls", "atlas_rooms"), ("smoked", "glass", "plastic")
SOOT, CLOTH, CRUST = (.016, .0145, .013), (.3, .28, .25), (.36, .27, .17)          # char, bare glass cloth, and gelcoat that has blistered but not burnt
SCORCH = np.array([(1, 1, 1), (.74, .53, .3), (.24, .14, .07), (.045, .034, .026), SOOT])          # from cold to burnt, in linear light
DUCK, UNDER, ROOF = (0., 10.35), 2.6, TOP - .05


def black(c):
    """The inside of a burnt-out cabin."""
    return c * (0, 0, 0, 1) + (.008, .0075, .007, 0)


@model("cayo_yacht_burnt_01", ground=None)
def burnt(m, n):
    wreck = Burnt("cayo_yacht_01")
    fast.yacht(wreck, party=False)
    rubble(wreck), room.wreckage(wreck)
    m.place(wreck, [(0, 0, 0)], shift=False)


# the fire -----------------------------------------------------------------------------------------------------

def uneven(p, size, seed=0.):
    """Smooth noise in space, about -1 to 1, its lumps about size metres across."""
    x, y, z = (np.asarray(p) / size).T
    return (np.sin(1.7 * x + 2.3 * z + seed) + np.sin(2.1 * y - 1.3 * z + 1.7 * seed) + .7 * np.sin(3.7 * x + 2.9 * y + 3.1 * z + .6 * seed)) / 2.7


def heat(p):
    """How badly each point is burnt, 0 to 1. Aft the scorch reaches down to her waterline; towards the bow it climbs until it only licks the rail."""
    low = np.interp(p[:, 1], (-14, -10, -5, 1, 6, 9.5, 13), (.75, .45, .5, .8, 1.5, 2.5, 4.2))
    return np.clip((p[:, 2] - low + .42 * uneven(p, .8) + .16 * uneven(p, .27, 2.)) / 1.05, 0, 1)


def scorched(p, hot):
    """What the heat makes of a white: brown, then black, here and there with some brown left in it."""
    c = np.stack([np.interp(hot, np.linspace(0, .8, len(SCORCH)), SCORCH[:, k]) for k in range(3)], -1)
    return c * (1 + 1.3 * np.clip(uneven(p, 1.3, 9.), 0, 1)[:, None] * (1., .72, .5) * (hot > .6)[:, None])


def warp(p):
    """Where things end up: the top comes down to port with the mast on it, and the upper deck sags at its after end, less to starboard, where one still gets in under it."""
    x, y, z = np.array(p, float).T
    up, port = np.clip((z - FLY - .2) / 1.75, 0, 1), .5 - .5 * np.tanh((x + .1) / 1.1)
    sag = (.345 - .205 * np.tanh((x - .1) / 1.1)) * np.clip((-7.2 - y) / 3.6, 0, 1) ** 1.6 * np.clip((z - DECK - .05) / 2.1, 0, 1)
    mast = np.maximum(z - 6.55, 0)
    return np.stack([x - .3 * up * port - .42 * mast, y + .12 * up * port, z - up * (.14 + 1.25 * port) - sag - .09 * mast], -1)


def melted(p):
    """The duck: a skin of plastic run out over the deck, with a few lumps where her neck and bill were."""
    off, high = p[:, :2] - DUCK, p[:, 2] - UNDER
    spread = 1.1 + .22 * uneven(p * (1, 1, 0), .6, 7.)
    return np.column_stack([off * spread[:, None] + DUCK, UNDER + .03 + .09 * high + .12 * np.clip(high - 1.1, 0, 1)])


def turned(p, n, way=warp, e=.01):
    """Points after warp, and their normals: a face turns with the ground it lies on."""
    here, steps = way(p), np.eye(3) * e
    bend = np.stack([(way(p + s) - here) / e for s in steps], -1)
    flat = np.abs(np.linalg.det(bend)) < 1e-4
    bend[flat] = np.eye(3)
    return here, unit(np.linalg.solve(bend.swapaxes(1, 2), n[..., None])[..., 0])


def through(p):
    """Where the fire has come out through the black top: whole faces missing, one sees the sky."""
    return (p[:, 2] < 6.58) & (uneven(p * (1, 1, 0), .62, 3.) > .2) & (np.abs(p[:, 0]) < 1.72) & (p[:, 1] < .2)


def rims(t, same):
    """The rings of edges that only one face has, each as corners in the order its faces run. same: for each corner, the first one that lies in its place."""
    k = same[t]
    edges = np.concatenate([k[:, [0, 1]], k[:, [1, 2]], k[:, [2, 0]]])
    both = set(map(tuple, edges))
    after = {a: b for a, b in both if (b, a) not in both and a != b}
    while after:
        ring = [next(iter(after))]
        while ring[-1] in after:
            ring.append(after.pop(ring[-1]))
        if ring[0] == ring[-1]:
            yield ring[:-1]


def lidded(p, n, uv, c, t, moved=.004):
    """A piece with lids on those of its open ends that have moved so far: posts whose rails have sagged away from them, cups that lost their drink, lamps."""
    first, back = np.unique(p.round(4), axis=0, return_index=True, return_inverse=True)[1:]
    for ring in rims(t, first[back.reshape(-1)]):
        q = p[ring]
        out = np.cross(q - q.mean(0), np.roll(q, -1, 0) - q.mean(0)).sum(0)
        out /= -max(np.linalg.norm(out), 1e-9)
        if 4 < len(ring) < 13 and np.ptp(q, 0).max() < .2 and np.ptp(p @ out) > .004 and np.abs(warp(q) - q).max() >= moved:          # not on what is flat itself
            k = np.arange(1, len(ring) - 1)
            t = np.concatenate([t, np.stack([k * 0, k + 1, k], -1) + len(p)])
            p, n, uv, c = (np.concatenate([a, b]) for a, b in ((p, q), (n, np.tile(out, (len(ring), 1))), (uv, uv[ring]), (c, c[ring])))
    return p, n, uv, c, t


def broad(p, t):
    """Whether a piece is a face to speak of and not a strip, which would only cost triangles if it were cut finer."""
    a, b, c = (p[t[:, k]] for k in range(3))
    long = np.max([np.linalg.norm(x - y, axis=1) for x, y in ((a, b), (b, c), (c, a))], 0)
    return np.median(np.linalg.norm(np.cross(b - a, c - a), axis=1) / np.maximum(long, 1e-6)) > .12


class Burnt(Model):
    """A model that burns while it is drawn."""

    def put(self, stuff, p, t, n=None, uv=None, tint=None, vary=0., fade=1.):
        if stuff in OUT:
            return
        before = set(self.piles)
        super().put(stuff, p, t, n, uv, tint, vary, fade)
        pile = self.piles[stuff]
        piece = [x.pop() for x in (pile.p, pile.n, pile.uv, pile.c, pile.t)]
        pile.count -= len(piece[0])
        piece[4] = piece[4] - pile.count
        if stuff not in before:
            del self.piles[stuff]
        self._burn(stuff, *(lidded(*piece) if stuff == "chrome" else piece))

    def _burn(self, stuff, p, n, uv, c, t):
        if room.within(p, n):
            return self._saloon(stuff, p, n, uv, c, t)
        if stuff in SHELL and (broad(p, t) or np.abs(warp(p) - p).max() > .02):          # what bends has to be cut alike, or its edges would part
            p, n, uv, c, t = hulls._finer(p, n, uv, c, t, .8)
        hot = heat(p)
        each = hot[t].mean(1)
        way = self._panes if stuff in PANES else self._burst if stuff in BURST else self._gelcoat if stuff == "gelcoat" else self._rest
        way(stuff, p, n, uv, c, t, hot, each)

    def _panes(self, stuff, p, n, uv, c, t, hot, each):
        """Black holes where the rooms were; forward, where it never got hot, they are still there."""
        self._lay(stuff, p, n, uv, c, t[each <= .35], hot), self._lay("char", p, n, p[:, 1:], black(c), t[each > .35], hot * 0)

    def _saloon(self, stuff, p, n, uv, c, t):
        """The room the fire went up through: nothing in it has kept its colour."""
        if room.gone(stuff, p):
            return
        if broad(p, t) or np.abs(warp(p) - p).max() > .02:
            p, n, uv, c, t = hulls._finer(p, n, uv, c, t, .45)
        self._lay("iron" if stuff == "chrome" else "char", p, n, uv, room.coal(p, n, uneven), t, heat(p) * 0)

    def _burst(self, stuff, p, n, uv, c, t, hot, each):
        """Glass and plastic where they outlasted it, and what has become of the duck."""
        if stuff == "plastic" and np.hypot(*(p[:, :2].mean(0) - DUCK)) < 1.6 and p[:, 2].min() > UNDER - .02:
            self._lay(stuff, p, n, uv, c, t, hot * .4, melted)
        elif stuff != "plastic":
            self._lay(stuff, p, n, uv, c, t[each < .55], hot)
        elif each.mean() < .55:
            self._lay(stuff, p, n, uv, c, t, hot)
        elif np.ptp(p, 0).max() < .32 and np.ptp(n, 0).max() > .01:          # whole or not at all: a toy burns with the ends of its rods, a cup on a table goes black
            p, n, uv, c, t = lidded(p, n, uv, c, t, 0)
            self._lay(stuff, p, n, uv, c, t, heat(p))

    def _gelcoat(self, _, p, n, uv, c, t, hot, each):
        """White where it stayed cold. Where it burnt the cloth it was laid on, black, with flakes of crust near the edge and bald grey patches further in."""
        top, mid = p[:, 2].min() > ROOF - .3, p[t].mean(1)
        burnt = t[(each >= .5) & ~(top & through(mid))]
        self._lay("gelcoat", p, n, uv, c, t[each < .5], hot), self._lay("canvas" if top else "char", p, n, uv, c * 0 + 1, burnt, hot)
        crust = np.clip((.95 - hot) * 1.5, 0, 1)
        bald = np.clip((uneven(p, .7, 4.) + .6 * uneven(p, .25, 1.)) * .55 + .18, 0, .78) * np.clip((hot - .8) * 5, 0, 1)
        tint = np.where((crust > bald)[:, None], CRUST, CLOTH)
        much = np.maximum(crust, bald)
        show = burnt[much[burnt].max(1) > .25]
        self._lay("wallpaint", p + n * .0026, n, uv, np.column_stack([tint, much]), show, hot * 0)

    def _rest(self, stuff, p, n, uv, c, t, hot, each):
        """Everything else goes black. Steel tarnishes, wood chars, and cushions shrink to lumps."""
        if stuff == "gloss" and p[:, 2].min() > ROOF:          # the wood under the black top is gone altogether
            return
        burnt = each.mean() > .5
        if stuff == "teak" and burnt:          # decks burn in patches like the floor inside
            self._lay("char", p, n, uv, room.coal(p, n, uneven), t[each > .6], hot * 0)
            t = t[each <= .6]
        if stuff == "canvas" and burnt:
            if np.ptp(p, 0).max() < .5:          # loose cushions are gone altogether
                return
            p, c = p - (0, 0, .09) + uneven(p, .22)[:, None] * (.03, .03, .05), c * 0 + 1
        self._lay({"chrome": "iron", "gloss": "dark"}.get(stuff, stuff) if burnt else stuff, p, n, uv, c, t, hot)

    def _lay(self, stuff, p, n, uv, c, t, hot, way=warp):
        """What is left of a piece, bent and blackened, into its pile."""
        used, t = np.unique(t, return_inverse=True)
        if not len(used):
            return
        q, n = turned(p[used], n[used], way)
        c = c[used] * np.column_stack([scorched(p[used], hot[used]), np.ones(len(used))])
        self.piles.setdefault(stuff, Pile()).add(q, n, uv[used], c, t.reshape(-1, 3))


# what lies about ----------------------------------------------------------------------------------------------

def rubble(m):
    """Charred ribs on the decks, and cables hanging out of the top."""
    for x, y, z, turn, long in ((-1.2, -8.9, DECK + .04, 20, 1.7), (.9, -9.2, DECK + .04, 110, 1.1), (-.9, -4.2, FLY + .07, 15, 2.1),
                                (.5, -1.2, FLY + .07, 60, 1.6), (-1.3, .6, FLY + .11, -20, 1.4), (.8, 5.9, 2.86, 35, 1.2), (-.7, 6.7, 2.86, 100, 1.5)):
        a = np.radians(turn)
        way = np.array([np.cos(a), np.sin(a), .05]) * long / 2
        beam(m, "dark", np.array([x, y, z + .03]) - way, np.array([x, y, z + .03]) + way, .07, .05, bevel=0, cut=.4)
    for x, y, long in ((-1.7, -3.9, .8), (-1.5, -1.6, 1.1), (.9, -2.4, 1.2), (-.4, -.6, .9)):
        tube(m, "rubber", [(x, y, ROOF), (x + .05, y + .03, ROOF - long * .5), (x + .02, y + .12, ROOF - long)], .014, 5)

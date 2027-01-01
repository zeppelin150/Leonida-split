"""Doors. Drawn about the middle of the opening's foot: x along, z up, outside is -y."""
import numpy as np

from shop.colour import shade as darker
from shop.outline import arc
from shop.solids import beam, box, lathe, rod

from .rooms import glimpse, pane
from .walls import aside, carried, reveals
from .windows import LAP, Window, around, folds, leaf, made, plain_leaf, slats, sticks


class Door(Window):
    """A door in its casing with a step before it. 410 to 750 triangles, plain 100 to 200.

    style: panel, louvre, glass, plank, flush, screen. double has two leaves. transom is the height of glass above.
    ajar opens the leaves by so many degrees (they swing in), so give open doors a room behind them. A shut screen door shows its room through the mesh; if
    you have built a real one there, say through=True or draw it as the door's extra.
    plain: the same door with square edges, for galleries, backs, and wherever doors stand in rows.
    lining is how deep the frame goes into the wall, deep + .02 if nothing is said. In a thin wall or a wall of glass say how thick that is.
    The rest is as for a Window: trim, case, wide, hood, deep, room, through, extra, stuff (case="band", stuff="steel" makes a metal frame).
    """

    def __init__(self, w=.95, h=2.1, style="panel", tint="teal", double=False, transom=0., ajar=0., knob="brass", step=True, lining=None, **rest):
        super().__init__(w, h + transom, **rest)
        self.tall, self.kind, self.tint, self.double, self.transom, self.ajar, self.knob, self.step = h, style, tint, double, transom, ajar, knob, step
        self.lining = self.deep + .02 if lining is None else lining

    def draw(self, m):
        w = self.w
        reveals(m, [(-w / 2, 0, w / 2, self.h)], self.lining, made(self), self.trim, sides="lrt")
        around(m, self, sill=False)
        self.place, self.tone = None if self.through else glimpse(m, self.room, w, self.h), m.rnd(.7, 1.)
        if self.step:
            (a, b), e, stuff = (w / 2 + .04, self.deep), 0 if self.plain else .008, "dock" if self.case == "wood" else "stone"
            box(m, stuff, (-a, -.07, -.04), (a, b, .018), bevel=e, hide="b")
            m.quads(stuff, [[(e - a, b - e, -.039), (a - e, b - e, -.039), (a - e, e - .07, -.039), (e - a, e - .07, -.039)]])          # its underside, for houses on posts, within its bevels
        else:                                                         # or one would look into the house under the leaf of a door upstairs
            m.quads("stone", [[(-w / 2, 0, .003), (w / 2, 0, .003), (w / 2, self.deep, .003), (-w / 2, self.deep, .003)]], tint=self.trim)
        self._leaves(m)
        if not self.ajar:
            self._stops(m, self.trim)
        behind_mesh(m, self, self.kind, self.w / 2, min(self.h, self.tall + .15))
        if self.transom:
            self._light(m)
        if self.extra:
            self.extra(m, self)

    def _leaves(self, m):
        w = self.w
        span = w / 2 if self.double else w
        for s in ((-1, 1) if self.double else (1 if m.chance(.5) else -1,)):
            with m.at(s * w / 2, self.deep * .55, .02, turn=-s * self.ajar, mirror=s > 0):
                (PLAIN if self.plain else LEAVES)[self.kind](m, self, span - .004, self.tall - .025)
                handle(m, span - .07, 1., self.knob, self.plain)
        if self.double and not self.ajar:                                                       # a strip over the crack between the leaves
            y = self.deep * .55 - .027
            beam(m, "gloss", (0, y, .02), (0, y, self.tall - .005), .034, .012, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=self.tint)

    def _stops(self, m, tint):
        """What a shut leaf closes against, or daylight would come through the cracks round it: one over it, and one at each side if no casing covers those."""
        a, h, y = self.w / 2, self.tall, self.deep * .55 + .0235
        at = [(-a, h - .03, a, h + .01)] + [(-a, 0, .022 - a, h), (a - .022, 0, a, h)] * (self.case != "wood")
        for d, way in ((y, 1), (y + .001, -1)) if self.through else ((y, 1),):
            m.quads("gloss", [[(x0, d, z0), (x1, d, z0), (x1, d, z1), (x0, d, z1)][::way] for x0, z0, x1, z1 in at], tint=darker(tint, .7))

    def _light(self, m):
        beam(m, "gloss", (-self.w / 2, .03, self.tall + .025), (self.w / 2, .03, self.tall + .025), .05, .08, up=(0, -1, 0), bevel=0 if self.plain else .005, tint=self.trim)
        (plain_leaf if self.plain else leaf)(m, self, -self.w / 2, self.tall + .05, self.w / 2, self.h, .04, (3 if self.w > .7 else 2, 1), stile=.03, rail=.03, foot=.03)


def behind_mesh(m, u, kind, half, high):
    """The room one sees through the mesh of a shut screen door, half a width to either side; nothing for other doors. Let it reach higher than the leaf if a transom hides that."""
    if kind == "screen" and not (u.through or u.ajar or u.extra):
        with aside(m):
            u.glass(m, -half, 0, half, high, u.deep + .018)


def handle(m, x, z, kind, plain=False):
    """A door's handle, its foot on the leaf's face at x, z: brass (or any other word) is a round knob, lever, pull, None. 60 to 130 triangles, plain 40."""
    if plain and kind:
        _grip(m, x, z, kind)
    elif kind == "lever":
        box(m, "chrome", (x - .02, -.045, z - .08), (x + .02, -.036, z + .08), bevel=.003, tint="silver")
        rod(m, "chrome", (x + .005, -.075, z), (x - .1, -.075, z), .008, 6, tint="silver")
    elif kind == "pull":
        rod(m, "chrome", (x, -.08, z - .3), (x, -.08, z + .4), .013, 8, tint="silver")
        for h in (z - .25, z + .35):
            rod(m, "chrome", (x, -.08, h), (x, -.03, h), .008, 6, tint="silver")
    elif kind:
        with m.at(x, -.022, z, tip=90):
            lathe(m, "brass", [(.032, 0), (.032, .006), (.012, .01), (.012, .035), (.026, .045), (.029, .058), (.02, .07), (0, .073)], seg=10, tint="gold")


def _frame(m, u, w, h, stile=.11, rails=((0, .2), (.9, .13), (-.12, .12)), thick=.044, back=True):
    """Stiles and rails, hinge at x = 0, and the openings left between the rails."""
    look = dict(tint=u.tint, vary=.025, up=(0, -1, 0))
    hide = "" if back else "b"
    for x in (stile / 2, w - stile / 2):
        beam(m, "gloss", (x, 0, 0), (x, 0, h), stile, thick, bevel=.004, hide=hide, **look)
    levels = [(z if z >= 0 else h + z, high) for z, high in rails]
    for z, high in levels:
        beam(m, "gloss", (stile - LAP, 0, z + high / 2), (w - stile + LAP, 0, z + high / 2), high, thick - .002, bevel=.004, end="none", hide=hide, **look)
    return [(stile, a + b, w - stile, c) for (a, b), (c, _) in zip(levels, levels[1:])]


def _panel(m, u, w, h):
    """Raised panels, two across."""
    rails = ((0, .2), (.82, .15), (1.52, .1), (-.11, .11)) if h > 1.85 else ((0, .2), (.9, .13), (-.12, .12))
    for x0, z0, x1, z1 in _frame(m, u, w, h, min(.105, w * .17), rails):
        mid = (x0 + x1) / 2
        if x1 - x0 > .36:
            beam(m, "gloss", (mid, 0, z0 - LAP), (mid, 0, z1 + LAP), .09, .042, up=(0, -1, 0), bevel=.004, end="none", tint=u.tint)
            field(m, u, x0, z0, mid - .045, z1), field(m, u, mid + .045, z0, x1, z1)
        else:
            field(m, u, x0, z0, x1, z1)


def field(m, u, x0, z0, x1, z1, lip=.035):
    """One raised panel: a thin skin with a bevelled middle standing forward of it. lip is how wide the bevel is, less in a small panel."""
    lip = min(lip, .35 * (x1 - x0), .35 * (z1 - z0))
    for y, s in ((-.008, -1), (.008, 1)):
        a = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        b = [(x0 + lip, y + s * .009, z0 + lip), (x1 - lip, y + s * .009, z0 + lip), (x1 - lip, y + s * .009, z1 - lip), (x0 + lip, y + s * .009, z1 - lip)]
        faces = [[a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]] for k in range(4)] + [b]
        q = np.array(faces if s < 0 else [f[::-1] for f in faces])
        m.quads("gloss", q, q[..., (2, 0)], tint=u.tint, vary=.02)


def _louvre(m, u, w, h):
    """Slats all the way up. A shut one has a dark sheet behind them, or one would look up between them into an empty house."""
    for x0, z0, x1, z1 in _frame(m, u, w, h, min(.09, w * .16)):
        slats(m, x0 - LAP, x1 + LAP, z0, z1, u.tint, y=0, back=True)
        if not (u.through or u.ajar):
            a, b, c, d = x0 - LAP, z0 - LAP, x1 + LAP, z1 + LAP                  # up into the rails, whose edges are rounded
            m.quads("gloss", [[(a, .0185, b), (c, .0185, b), (c, .0185, d), (a, .0185, d)]], tint=darker(u.tint, .42))


def _glass(m, u, w, h):
    for x0, z0, x1, z1 in _frame(m, u, w, h, min(.1, w * .16), ((0, .24), (-.11, .11))):
        _lit(m, u, x0, z0, x1, z1)
        across, up = max(1, round((x1 - x0) / .28)), max(1, round((z1 - z0) / .38))
        for k in range(1, across):
            x = x0 + (x1 - x0) * k / across
            beam(m, "gloss", (x, 0, z0 - LAP), (x, 0, z1 + LAP), .022, .034, up=(0, -1, 0), bevel=.004, end="none", tint=u.tint)
        for k in range(1, up):
            z = z0 + (z1 - z0) * k / up
            beam(m, "gloss", (x0 - LAP, 0, z), (x1 + LAP, 0, z), .022, .032, up=(0, -1, 0), bevel=.004, end="none", tint=u.tint)


def _lit(m, u, x0, z0, x1, z1):
    """Glass: clear, or with the room's picture behind it."""
    if u.through:
        m.quads("glass", [[(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)]], tint=(.55, .68, .68), fade=.28)
    else:
        pane(m, u.place, x0, z0, x1, z1, (x0, z0, x1, z1), .004, u.tone)


def _between(m, u, w, h):
    """The dark one sees between a door's boards, from behind too if it stands open."""
    a, b = (.007, w - .007) if _back(u) else (0, w)          # an open one shows its edges too
    m.quads("paint", [[(a, .012, 0), (b, .012, 0), (b, .012, h), (a, .012, h)]], tint="umber")
    if _back(u):
        with aside(m):
            m.quads("paint", [[(b, .0135, 0), (a, .0135, 0), (a, .0135, h), (b, .0135, h)]], tint="umber")


def _plank(m, u, w, h):
    count = max(3, round(w / .15))
    _between(m, u, w, h)
    for k in range(count):
        x = w * (k + .5) / count
        beam(m, "paint", (x, 0, 0), (x, 0, h), w / count - .004, .03, up=(0, -1, 0), bevel=.004, tint=u.tint, vary=.05)
    for z in (.25, h * .5, h - .25):
        beam(m, "paint", (.02, -.025, z), (w - .02, -.025, z), .11, .022, up=(0, -1, 0), bevel=.004, hide="b", tint=u.tint, vary=.04)
    for z in (.25, h - .25):
        beam(m, "iron", (0, -.04, z), (w * .62, -.04, z), .045, .006, up=(0, -1, 0), bevel=0, tint="charcoal")


def _flush(m, u, w, h):
    box(m, "steel", (0, -.022, 0), (w, .022, h), bevel=.004, tint=u.tint)
    for z in (.2, h / 2, h - .2):
        rod(m, "steel", (.0, -.026, z - .05), (.0, -.026, z + .05), .008, 6, tint="silver")


def _screen(m, u, w, h):
    for x0, z0, x1, z1 in _frame(m, u, w, h, .07, ((0, .16), (.95, .07), (-.07, .07)), .028):
        _mesh(m, x0, z0, x1, z1)


def _mesh(m, x0, z0, x1, z1):
    m.quads("screen", [[(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)]], [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], tint="charcoal", fade=.75)


LEAVES = dict(panel=_panel, louvre=_louvre, glass=_glass, plank=_plank, flush=_flush, screen=_screen)


# the light forms: square edges, and a back only for a leaf that stands open -------------------------------------------

def _grip(m, x, z, kind):
    if kind in ("lever", "pull"):
        bits = dict(lever=[(x - .02, z - .08, x + .02, z + .08, -.032, -.02), (x - .1, z - .01, x + .01, z + .01, -.075, -.055), (x - .01, z - .01, x + .01, z + .01, -.055, -.032)],
                    pull=[(x - .012, z - .3, x + .012, z + .4, -.085, -.065), (x - .009, z - .26, x + .009, z - .24, -.065, -.02), (x - .009, z + .34, x + .009, z + .36, -.065, -.02)])
        sticks(m, "chrome", bits[kind], "klrtbf", "silver")
        return
    with m.at(x, -.021, z, tip=90):
        lathe(m, "brass", [(.03, 0), (.012, .012), (.012, .034), (.03, .05), (0, .07)], seg=6, limit=70, tint="gold")


def _back(u):
    return "f" * bool(u.through or u.ajar)


def _sides(m, u, w):
    """The frames in which to draw the front of a leaf w wide and, if it stands open, its back."""
    return [m.at(0, 0, 0), m.at(w, 0, 0, turn=180)][:1 + bool(_back(u))]


def _square(m, u, w, h, stile=.11, rails=((0, .2), (.9, .13), (-.12, .12)), t=.022):
    """Stiles and rails like _frame's."""
    levels = [(z if z >= 0 else h + z, high) for z, high in rails]
    sticks(m, "gloss", [(x, 0, x + stile, h, -t, t) for x in (0, w - stile)], "klrt" + _back(u), u.tint)
    sticks(m, "gloss", [(stile, z, w - stile, z + high, -t, t) for z, high in levels], "ktb" + _back(u), u.tint)
    return [(stile, a + b, w - stile, c) for (a, b), (c, _) in zip(levels, levels[1:])]


def _plain_panel(m, u, w, h):
    """A board with raised panels on it."""
    edge, rows = min(.105, w * .17), ((.2, .82), (.97, 1.52), (1.62, h - .11)) if h > 1.85 else ((.2, .9), (1.03, h - .12))
    two = w - 2 * edge > .36
    wide, lip = (w - 2 * edge - .09 * two) / (1 + two), .024
    sticks(m, "gloss", [(0, 0, w, h, -.021, .021)], "klrt" + _back(u), u.tint)
    foot = np.array([[(x, -.021, a), (x + wide, -.021, a), (x + wide, -.021, b), (x, -.021, b)] for x in (edge, w - edge - wide)[:1 + two] for a, b in rows])
    top = foot + np.array([(lip, -.011, lip), (-lip, -.011, lip), (-lip, -.011, -lip), (lip, -.011, -lip)])
    q = np.concatenate([np.stack([foot[:, k], foot[:, (k + 1) % 4], top[:, (k + 1) % 4], top[:, k]], 1) for k in range(4)] + [top])
    for side in _sides(m, u, w):
        with side:
            m.quads("gloss", q, q[..., (2, 0)], tint=u.tint, vary=.02)


def _plain_louvre(m, u, w, h):
    for x0, z0, x1, z1 in _square(m, u, w, h, min(.09, w * .16)):
        for side in _sides(m, u, w):
            with side:
                folds(m, x0, x1, [z0], [z1], u.tint, .075, -.0005 if _back(u) else .012, -.019)


def _plain_glass(m, u, w, h):
    for x0, z0, x1, z1 in _square(m, u, w, h, min(.1, w * .16), ((0, .24), (-.11, .11))):
        _lit(m, u, x0, z0, x1, z1)
        x, z = np.linspace(x0, x1, max(1, round((x1 - x0) / .28)) + 1)[1:-1], np.linspace(z0, z1, max(1, round((z1 - z0) / .38)) + 1)[1:-1]
        sticks(m, "gloss", [(v - .011, z0, v + .011, z1, -.016, .016) for v in x], "klr" + _back(u), u.tint)
        sticks(m, "gloss", [(x0, v - .011, x1, v + .011, -.014, .014) for v in z], "ktb" + _back(u), u.tint)


def _plain_plank(m, u, w, h):
    n = max(3, round(w / .17))
    _between(m, u, w, h)
    sticks(m, "paint", [(w * k / n + .002, 0, w * (k + 1) / n - .002, h, -.015, .015) for k in range(n)], "klrt" + _back(u), u.tint)
    sticks(m, "paint", [(.02, z - .055, w - .02, z + .055, -.036, -.015) for z in (.25, h * .5, h - .25)], "klrtb", u.tint)
    sticks(m, "iron", [(.02, z - .022, w * .62, z + .022, -.042, -.036) for z in (.25, h - .25)], "krtb", "charcoal")


def _plain_flush(m, u, w, h):
    sticks(m, "steel", [(0, 0, w, h, -.022, .022)], "klrt" + _back(u), u.tint)


def _plain_screen(m, u, w, h):
    for x0, z0, x1, z1 in _square(m, u, w, h, .07, ((0, .16), (.95, .07), (-.07, .07)), .014):
        _mesh(m, x0, z0, x1, z1)


PLAIN = dict(panel=_plain_panel, louvre=_plain_louvre, glass=_plain_glass, plank=_plain_plank, flush=_plain_flush, screen=_plain_screen)


class Arch:
    """An arched opening: the wall's square hole with its corners filled in. spring is where the curve starts."""

    def __init__(self, w=1.2, h=2.6, spring=None, stuff="stucco", tint="stucco", deep=.3, band=None, steps=14, fillin=None):
        self.w, self.h, self.spring = w, h, h - w / 2 if spring is None else spring
        self.stuff, self.tint, self.deep, self.band, self.steps, self.fillin = stuff, tint, deep, band, steps, fillin

    hole = Window.hole

    def line(self, grow=0.):
        rise = self.h - self.spring
        p = arc(1, 0, 180, self.steps) * (self.w / 2 + grow, rise + grow) + (0, self.spring)
        return p

    def draw(self, m):
        spandrels(m, self), self._soffit(m)
        if self.band:
            archivolt(m, self, *self.band)
        if self.fillin:
            self.fillin(m, self)

    def _soffit(self, m):
        p = np.concatenate([[(self.w / 2, 0)], self.line(), [(-self.w / 2, 0)]])
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        for a, b, k in ((0, 2, 0), (1, len(p) - 1, 1), (len(p) - 2, len(p), 0)):
            net = np.array([[(x, 0, z) for x, z in p[a:b]], [(x, self.deep, z) for x, z in p[a:b]]])
            m.grid(self.stuff, net, None, [[(r, y) for r in run[a:b]] for y in (0, self.deep)], tint=self.tint)


def spandrels(m, u, back=True):
    """The two corners between an arch and the square hole round it, front and, if one gets there, back. They carry on the picture of a wall made with walls.render."""
    p = _crowned(u.line(), u.h)
    mid = len(p) // 2
    for y, way in ((0., -1.), (u.deep, 1.))[:2 if back else 1]:
        for half, corner_ in ((p[:mid + 1], (u.w / 2, u.h)), (p[mid:], (-u.w / 2, u.h))):
            flat, t = _spandrel(np.array(corner_), half)
            pts = np.stack([flat[:, 0], np.full(len(flat), y), flat[:, 1]], -1)
            pts[-3:, 1] -= way * .006
            m.put(u.stuff, pts, t if way < 0 else t[:, ::-1], np.repeat([[0, way, 0]], len(pts), 0), carried(m, u.stuff, pts), tint=u.tint)


def _crowned(p, h):
    """The line of an arch with a corner at its very top. An odd number of steps leaves it flat there, and light would come through over the flat."""
    k = len(p) // 2
    top = (p[k - 1] + p[k]) / 2
    return p if len(p) % 2 or h - top[1] < 1e-5 else np.concatenate([p[:k], [top, (top[0], h), top], p[k:]])


def _spandrel(corner_, half):
    """A fan from a corner to its half of the arch, and at the end a lip one centimetre wide along the two straight sides, to go behind the wall: corners
    that only nearly meet let light through."""
    n = len(half)
    over, out = (np.array([d[1], -d[0]]) / max(np.linalg.norm(d), 1e-9) * .01 for d in (half[-1] - corner_, corner_ - half[0]))
    flat = np.concatenate([[corner_], half, [half[0] + out, corner_ + out + over, half[-1] + over]])
    return flat, np.array([(0, k + 1, k) for k in range(1, n)] + [(1, n + 1, n + 2), (1, n + 2, 0), (0, n + 2, n + 3), (0, n + 3, n)])


def archivolt(m, u, wide=.18, out=.04, stuff="stone", tint="stone"):
    """A raised band following the arch and down its sides."""
    inner, outer = (np.concatenate([[(u.w / 2 + grow, 0)], u.line(grow), [(-u.w / 2 - grow, 0)]]) for grow in (-.002, wide))          # just clear of the soffit
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(outer, axis=0), axis=1))])
    for p, q, y0, y1, v0, v1 in ((inner, outer, -out, -out, 0, wide), (outer, outer, -out, .005, wide, wide + out), (inner, inner, .005, -out, -out, 0)):
        net = np.array([[(x, y0, z) for x, z in p], [(x, y1, z) for x, z in q]])
        n = None if y0 != y1 else np.broadcast_to(np.array([0., -1, 0]), net.shape)
        m.grid(stuff, net[::-1], n, np.array([[(r, v) for r in run] for v in (v0, v1)])[::-1], tint=tint)
    for x in (u.w / 2, -u.w / 2 - wide):          # its feet, which one sees from below where an arch stands on columns
        m.quads(stuff, [[(x, -out, 0), (x, .005, 0), (x + wide, .005, 0), (x + wide, -out, 0)]], tint=tint)

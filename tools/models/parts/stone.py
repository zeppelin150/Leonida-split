"""Cut stone for smart buildings and their gardens: corners, surrounds, arch stones, louvres, balustrades, steps and balconies.

Things on a wall are drawn in its own frame: x along, z up, outside is -y. Things that stand free are drawn at x, y, z. Paths, string courses,
cornices and carving are in mouldings.py, columns in orders.py, urns and fountains in fountains.py, forts and churches in ramparts.py, broken walls in
ruins.py; all but the columns can be had from here too.
surround, archring and niche hand back something to give to a Window, Louvre, Door or Arch as its extra= or fillin=.
"""
import numpy as np

from shop.mesh import Model, unit
from shop.outline import circle, lines, oblong
from shop.solids import beam, box, floor, lathe, plate, sweep

from .fountains import finial, fountain, spill, urn, wallfountain  # noqa: F401
from .mouldings import (CELLS, blocks, carved, console, consoles, coping, cornice, course, dentils, face, frieze, long_and_short, moulding,  # noqa: F401
                        ribbon, run, stone_tone, stones, stones_of, trace, walk)
from .orders import pedestal, pediment
from .ramparts import Lancet, Port, Rose, battered, battlements, buttress, corbels, gun_parapet, pinnacle, turret  # noqa: F401
from .ruins import rubble, ruin  # noqa: F401
from .walls import reveals
from .wear import band, free, stain
from .windows import Window, slats



# corners and wall faces ------------------------------------------------------------------------------------------

def quoins(m, x=0., z0=0., z1=3., side=1, long=.8, short=.48, high=.46, out=.07, bevel=.016, plain=False, stuff="stone", tint="stone", age=1.):
    """Corner stones, long and short by turns, wrapped round a building's corner at x. side 1: this wall runs right from there, -1: left. 44 triangles a stone, 12 plain.
    Each is one block with a face on both walls: draw a corner from one of them only, or the stones lie in one another. age: how dark the streaks under them are, 0 is none."""
    count = max(1, round((z1 - z0) / high))
    step = (z1 - z0) / count
    for k in range(count):
        a, b = ((long, short) if k % 2 == 0 else (short, long)) + m.dice.uniform(-.03, .03, 2)
        o, low = out + m.rnd(-.007, .007), z0 + k * step
        lo, hi = (x - o if side > 0 else x - a, -o, low + .005), (x + a if side > 0 else x + o, b, low + step - .005)
        if plain:
            blocks(m, stuff, lo, hi, "klrftb", tint)
            continue
        box(m, stuff, lo, hi, bevel, tint=tuple(stone_tone(m, tint, .085)), vary=0)
        if age:
            band(m, "streaks", lo[0] + bevel, hi[0] - bevel, hi[2] - bevel, (step - 2 * bevel) * m.rnd(.6, .95), m.rnd(.1, .6) * age, -o)


def _courses(x0, x1, z0, z1, near, high, long):
    """Corners of the stones of a wall in courses about high, every other course half a stone along, with openings left out."""
    rows, q = lines(z0, z1, high, [v for h in near for v in (h[1], h[3])]), []
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        at = np.arange(x0 + long * (.5 if k % 2 else 1), x1, long)
        q += _row(a, b, free(x0, x1, [(h[0], h[2]) for h in near if h[1] < (a + b) / 2 < h[3]]), at)
    return q


def rustic(m, x0=0., x1=6., z0=0., z1=2.4, holes=(), high=.42, long=.95, out=.07, bevel=.03, stuff="stone", tint="stone", age=.5):
    """Big blocks with sunken joints over part of a wall, cut round the openings, streaked from above and splashed from below. 18 triangles a block."""
    near = [h for h in holes if h[0] < x1 and h[2] > x0]
    stones(m, _courses(x0, x1, z0, z1, near, high, long), out, bevel, stuff=stuff, tint=tint)
    band(m, "streaks", x0, x1, z1, min(1.2, z1 - z0), age, -out, near), band(m, "splash", x0, x1, z0, .6, age, -out, near)


def _row(a, b, runs, at):
    """One course of blocks between the openings, its joints at the marks that are not too near an end."""
    q = []
    for p, r in runs:
        cuts = [p, *at[(at > p + .25) & (at < r - .25)], r]
        q += [[(c, a), (d, a), (d, b), (c, b)] for c, d in zip(cuts, cuts[1:])]
    return q


# openings -------------------------------------------------------------------------------------------------------

def surround(kind="plain", wide=.2, out=.07, tint="stone", sill=True, carve=None, field="shell", stuff="stone"):
    """A stone frame to give a Window (with case="none"), a Louvre, a Door or an Arch as extra=.

    kind: plain, eared (shouldered), shelf (a moulded hood on brackets), point, round or broken (a small pediment on brackets), blocks (long and short stones).
    carve: a carved band for the frieze under the hood, such as vine. field: what stands in the pediment. 370 triangles plain, 520 eared, 840 with a shelf, 1,100 with a pediment.
    """
    def draw(m, u):
        half = u.w / 2 + wide
        if kind == "blocks":
            long_and_short(m, u, wide, out, tint, stuff)
        else:
            _architrave(m, u, wide, out, tint, stuff, kind != "plain")
        if kind not in ("plain", "eared", "blocks"):
            _hood(m, u.h + wide, half, out, kind, carve, field, tint, stuff)
        if sill:
            _sill(m, half, out, kind not in ("plain", "blocks"), tint, stuff)
    return draw


def _architrave(m, u, wide, out, tint, stuff, ears=False):
    w, look = u.w / 2, dict(up=(0, -1, 0), cut=.9, tint=tint)
    if hasattr(u, "line"):
        sweep(m, stuff, trace("frame", wide, out), [(-w, 0, 0), *[(x, 0, z) for x, z in u.line()[::-1]], (w, 0, 0)], smooth=True, limit=50, ring_closed=False, vary=.03, **look)
        return
    foot, far = [0, u.h * m.rnd(.46, .56)] if u.h > 1.3 else [0], w * m.rnd(.45, .6)       # the stones: two to each side, and a lintel
    run(m, stuff, trace("frame", wide, out), np.array([(-w, 0, z) for z in foot] + [(-w, 0, u.h), (-far, 0, u.h), (far, 0, u.h), (w, 0, u.h)] + [(w, 0, z) for z in foot[::-1]]), vary=.04, **look)
    if ears:
        a, b, z0, z1 = w + wide - .004, w + wide * 1.35, u.h - wide * .8, u.h + wide
        stones(m, [[(s * a, z0), (s * b, z0), (s * b, z1), (s * a, z1)][::s] for s in (1, -1)], out, .01, stuff=stuff, tint=tint)


def _hood(m, foot, half, out, kind, carve, field, tint, stuff):
    rise = .2 if carve else .09
    stones(m, [[(-half, foot), (half, foot), (half, foot + rise), (-half, foot + rise)]], out * .5, .006, stuff=stuff, tint=tint)
    if carve:
        ribbon(m, carve, *[[(x, -out * .5 - .003, z) for x in (-half + .02, half - .02)] for z in (foot + .015, foot + rise - .015)], tint=tint)
    for s in (-1, 1):
        console(m, s * (half + .075), foot + rise, .13, rise + .3, .2, leaf=True, stuff=stuff, tint=tint)
    if kind == "shelf":
        moulding(m, (-half - .15, half + .15), "shelf", foot + rise, .18, .22, stuff=stuff, tint=tint)
    else:
        pediment(m, 2 * half + .3, None, foot + rise, .2, .2, kind, field, tint=tint, stuff=stuff)


def _sill(m, half, out, brackets, tint, stuff):
    moulding(m, (-half - .03, half + .03), "sill", -.13, .13, out + .08, stuff=stuff, tint=tint)
    for s in (-1, 1) if brackets else ():
        console(m, s * (half - .1), -.13, .12, .22, out + .05, stuff=stuff, tint=tint)
    band(m, "streaks", -half, half, -.13, .9, .5)
    for s in (-1, 1):
        stain(m, "drip", s * (half + .02), -.12, .16, m.rnd(.6, 1.1), .6)


def archring(wide=.32, out=.08, key="plain", jambs=True, imposts=True, joints=True, tint="stone", stuff="stone", over=.5):
    """Arch stones with a keystone, to give an Arch as fillin=. key: plain, or a carving such as mask or acanthus, or None. joints=False runs a moulding round instead.

    jambs carries the stones down to the ground; imposts puts a small cap where the curve starts. over: how far the key stands over the ring, in rings' widths, its cap
    a quarter more; with 0 it ends where they do and has no cap, for an arch close under a cornice. 700 triangles.
    """
    def draw(m, u):
        if joints:
            _voussoirs(m, u, wide, out, jambs and u.spring > .2, tint, stuff)
        else:
            _architrave(m, u, wide, out, tint, stuff)
        for s in (-1, 1) if imposts else ():
            _cap(m, *sorted((s * u.w / 2, s * (u.w / 2 + wide * 1.25))), u.spring - .1, .17, out, .05, tint, stuff)
        if key:
            _keystone(m, u.h, wide, out * 2.1, key, tint, stuff, over)
    return draw


def _voussoirs(m, u, wide, out, jambs, tint, stuff):
    """The separate stones of an arch, and of its sides down to the ground."""
    a, b, w = u.line(), u.line(wide), u.w / 2
    q, z = [[a[k], b[k], b[k + 1], a[k + 1]] for k in range(len(a) - 1)], np.linspace(0, u.spring, max(1, round(u.spring / .45)) + 1)
    for k, (p, r) in enumerate(zip(z, z[1:])) if jambs else ():
        far = w + wide * (1. if k % 2 else 1.25)
        q += [[(w, p), (far, p), (far, r), (w, r)], [(-far, p), (-w, p), (-w, r), (-far, r)]]
    stones(m, q, out + m.dice.normal(0, .004, len(q)), .012, stuff=stuff, tint=tint)


def _cap(m, x0, x1, z, h, face_, out, tint, stuff):
    """A small moulded cap round the three free sides of a block standing out from the wall."""
    moulding(m, [(x0, .02), (x0, -face_), (x1, -face_), (x1, .02)], "cap", z, h, out, stuff=stuff, tint=tint)
    m.quads(stuff, [[(x0, -face_, z), (x0, 0, z), (x1, 0, z), (x1, -face_, z)], [(x0, -face_, z + h), (x1, -face_, z + h), (x1, 0, z + h), (x0, 0, z + h)]], tint=tint)


def _keystone(m, foot, wide, out, key, tint, stuff, over=.5):
    top, a = foot + wide * (1 + over), wide * .36
    b = a + wide * .2 * (1 + over) / 1.5
    stones(m, [[(-a, foot), (a, foot), (b, top), (-b, top)]], out, .016, stuff=stuff, tint=tint)
    if over > 0:
        _cap(m, -b, b, top - .01, wide * .25, out, .045, tint, stuff)
    if key in CELLS:
        carved(m, key, 0, (foot + top) / 2, wide * .95, y=-out - .002, bulge=.05, tint=tint)


class Louvre:
    """An opening closed with fixed louvres, stone ones or timber in leaves. Use it like a Window; extra takes a surround. 510 triangles in timber, 210 in stone, without the surround."""

    def __init__(self, w=1.2, h=2., tint="teal", stone=False, leaves=2, deep=.14, extra=None, liner="stone", pitch=None):
        self.w, self.h, self.tint, self.stone, self.leaves, self.deep, self.extra, self.liner = w, h, tint, stone, 1 if stone else leaves, deep, extra, liner
        self.pitch = pitch or (.13 if stone else .062)

    hole = Window.hole

    def draw(self, m):
        half, wide = self.w / 2, self.w / self.leaves
        reveals(m, [(-half, 0, half, self.h)], self.deep + .1, "stone", self.liner)
        face(m, "gloss", -half, 0, half, self.h, self.deep + .095, tint="black")
        for k in range(self.leaves):
            self._leaf(m, -half + k * wide, wide)
        if self.extra:
            self.extra(m, self)

    def _leaf(self, m, x, wide):
        stuff, c, t = ("stone", .07, .09) if self.stone else ("gloss", .075, .045)
        look, mid = dict(up=(0, -1, 0), tint=self.tint, vary=.03, hide="b"), self.deep + t / 2
        for p in (x + c / 2, x + wide - c / 2):
            beam(m, stuff, (p, mid, 0), (p, mid, self.h), c - .004, t, bevel=.006, **look)
        rails = [.06, self.h * .46, self.h - .05] if self.h > 1.3 and not self.stone else [.05, self.h - .05]
        for z in rails:
            beam(m, stuff, (x + c - .012, mid, z), (x + wide - c + .012, mid, z), .1, t, bevel=.006, end="none", **look)
        for a, b in zip(rails, rails[1:]):
            slats(m, x + c, x + wide - c, a + .05, b - .05, self.tint, self.pitch, mid, self.pitch * .8, stuff=stuff)


def niche(shell=True, tint="stone", stuff="stone"):
    """A round-backed recess with a ribbed shell for its roof, to give a narrow Arch (deep=.03) as fillin=. Stand an urn or a figure in it. 740 triangles."""
    def draw(m, u):
        a, r, rise = np.radians(np.linspace(180, 0, 25)), u.w / 2, u.h - u.spring
        m.grid(stuff, np.array([[(r * np.cos(b), u.deep + r * np.sin(b), z) for b in a] for z in lines(0, u.spring, .7)]), tint=tint)
        # the roof: ribs spread from the back of the string course to the edge of the arch, each hollowed out and with a sharp edge between it and the next
        b, turn = np.linspace(0, 1, 5), np.radians([90, 72, 54, 36, 18, 0, 0])
        hollow = .2 * bool(shell) * np.array([0, .6, 1, 1, 1, 1, 0])[:, None] * np.sin(np.pi * b) ** .8
        out, back = np.cos(turn)[:, None] * (1 + hollow), np.sin(turn)[:, None]
        for k in range(8):
            way = np.pi * (1 - (k + b) / 8)
            m.grid(stuff, np.stack([r * out * np.cos(way), u.deep + r * back + 0 * way, u.spring + rise * out * np.sin(way)], -1), tint=tint)
        string = np.array([(-.01, 0), (.027, .014), (.03, .035), (.027, .056), (-.01, .07)])
        sweep(m, stuff, string, [(r * np.cos(b), u.deep + r * np.sin(b), u.spring - .05) for b in a[::2]], smooth=True, limit=50, tint=tint)
        pts = np.stack([r * np.cos(a), u.deep + r * np.sin(a), 0 * a], -1)
        m.put(stuff, pts, [(0, k + 1, k) for k in range(1, len(a) - 1)], np.repeat([[0, 0, 1.]], len(a), 0), tint=tint)
    return draw


# rails, copings and piers ------------------------------------------------------------------------------------------

RAIL = np.array([(-.34, 0), (.34, 0), (.34, .2), (.5, .42), (.5, .74), (.4, .94), (0, 1), (-.4, .94), (-.5, .74), (-.5, .42), (-.34, .2)])
PLINTH = np.array([(.42, 0), (.42, .62), (.32, 1), (-.32, 1), (-.42, .62), (-.42, 0)])
TURNED = dict(vase=[(.72, .09), (.5, .14), (.95, .27), (1, .34), (.78, .5), (.44, .7), (.42, .79), (.72, .85), (.72, .91)], plain=[(.6, .09), (1, .32), (.45, .72), (.62, .91)],
              double=[(.5, .09), (.95, .24), (.9, .34), (.45, .46), (.7, .5), (.45, .54), (.9, .66), (.95, .76), (.5, .91)])


def balustrade(m, path=6., h=.95, gap=.26, pier=2.8, style="vase", ends=True, closed=False, top=None, plain=False, z=0., wide=.3, stuff="stone", tint="stone"):
    """Turned balusters between piers, with a plinth and a coped rail, along points (x, y) or (x, y, z): piers stand at the corners and no more than pier apart.

    style: vase or double. top puts a finial on every pier: ball, urn, pine, pyramid. 550 triangles a metre, 260 plain.
    """
    w, half, look = walk(path, z, closed), wide / 2 + .05, dict(stuff=stuff, tint=tint)
    stops = _stops(w, pier, [0., w.long] * (ends or closed))
    for s in stops[:-1] if closed else stops:
        (x, y, low), high = w.at(s), h + .06 + max(0, half * _climb(w, s - .1, s + .1) - .04)          # the rail of a stair comes in higher on one side
        pedestal(m, x, y, low - .02, low + high, half * 2, out=.03, base=.15, cap=.12, panel=not plain, turn=w.turn(s), **look)
        if top:
            finial(m, x, y, low + high, half * 2, top, **look)
    for a, b in zip(stops, stops[1:]) if len(stops) > 1 else [(-half, w.long + half)]:
        climb, smooth = _climb(w, a + half, b - half), not w.corners
        line = w.part(a + half - .03 - .14 * climb, b - half + .03 + .14 * climb)          # on a slope their ends lean
        sweep(m, stuff, PLINTH * (wide, .14), line, smooth=smooth, ring_closed=False, tint=tint, vary=.04)
        sweep(m, stuff, RAIL * (wide, .14), line + (0, 0, h - .14), smooth=smooth, limit=50, caps=False, tint=tint, vary=.04)
        long = b - a - 2 * half
        count = max(1, round(long / gap))
        kit = Model("baluster", 4)
        _baluster(kit, h - .27, gap * .34, "plain" if plain else style, stuff, tint, climb)
        m.place(kit, [(*(w.at(s) + (0, 0, .135)), w.turn(s)) for s in a + half + long * (np.arange(count) + .5) / count], vary=.06)


def _climb(w, a, b):
    """How much a path goes up or down for a metre of it, where it is steepest between two distances along it."""
    s = np.linspace(max(a, 0), min(b, w.long), 24)
    return float(np.max(np.abs(np.diff(w.at(s)[:, 2])))) / max(s[1] - s[0], 1e-6)


def _stops(w, gap, ends):
    """Where piers stand along a path: at its corners, at its ends if asked, and between them no more than gap apart."""
    marks = np.unique([*ends, *w.corners])
    return np.unique(np.concatenate([marks] + [np.linspace(a, b, max(1, int(np.ceil((b - a) / gap - .15))) + 1) for a, b in zip(marks, marks[1:])]))


def _baluster(m, h, r, style, stuff, tint, climb=0.):
    """A baluster between its two blocks. Where the rail climbs so much for every metre they reach further into it and into the plinth, or a gap shows at their lower corner."""
    e = r * .8
    lathe(m, stuff, np.array(TURNED[style]) * (r, h), seg=5 if style == "plain" else 7, limit=50, tint=tint)
    blocks(m, stuff, [(-e, -e, -climb * e), (-e, -e, h * .91)], [(e, e, h * .09), (e, e, h + climb * e)], "klfr", tint, 0)
    blocks(m, stuff, (-e, -e, h * .91), (e, e, h), "b", tint, 0), blocks(m, stuff, (-e, -e, 0), (e, e, h * .09), "t", tint, 0)          # from below when the rail is high up


def pier(m, x=0., y=0., z=0., h=2.2, w=.6, top="ball", courses=True, turn=0., stuff="stone", tint="stone"):
    """A gate pillar or garden pier, h to the top of its cap. courses lays it in blocks with sunken joints. top: a finial, or None. 600 triangles with a ball."""
    with m.at(x, y, z, turn=turn):
        if courses:
            n, square = max(2, round((h - .42) / .36)), oblong(w, w)
            step = (h - .42) / n
            moulding(m, square, "base", 0, .2, .06, True, stuff=stuff, tint=tint)
            for k in range(n):
                moulding(m, square, [(0, 0), (1, .08), (1, .92), (0, 1)], .2 + k * step, step, .025, True, joint=0, stuff=stuff, tint=tint, vary=.05)
            moulding(m, square, "cap", h - .22, .22, .1, True, stuff=stuff, tint=tint)
            floor(m, stuff, square, h, tint=tint)
        else:
            pedestal(m, 0, 0, 0, h, w, out=.06, base=.22, cap=.2, stuff=stuff, tint=tint)
        if top:
            finial(m, 0, 0, h, w, top, stuff=stuff, tint=tint)


# steps ------------------------------------------------------------------------------------------------------------

NOSE = [(0, 0), (0, -.045), (.026, -.04), (.032, -.02), (.022, -.004), (.012, 0)]


def _edge(shape, w, going, splay, k):
    """The front edge of a step, from left to right as you face the flight. k counts down from the top."""
    d, half = going * (k + 1), w / 2
    if shape == "sides":
        return [(-half - d, 0), (-half - d, -d), (half + d, -d), (half + d, 0)]
    if shape == "round":
        a = np.radians(np.linspace(180, 360, 19))
        return np.stack([(half + going * k) * np.cos(a), (half + going * k) * np.sin(a)], -1)
    half += splay * (k + 1) if shape == "splayed" else 0
    if shape == "curved":
        x = np.linspace(-1, 1, 11)
        return np.stack([x * half, -d - .16 * w * (1 - x ** 2)], -1)
    return [(-half, -d), (half, -d)]


def steps(m, w=3., rise=.64, going=.38, shape="straight", cheeks="wall", top=None, riser=.16, splay=.22, x=0., y=0., z=0., turn=0., stuff="stone", tint="stone"):
    """A flight of stone steps down towards -y from a landing at y, its top step level with it at z + rise.

    shape: straight, splayed (each step wider than the one above), curved (bowed out), sides (steps on three sides), round (half a circle, w across the top).
    cheeks: wall (low sloping walls with a coping and a pier at the foot), block (flat-topped blocks), or None; only for the first three shapes.
    top: a finial for the cheeks. Four steps between walls are 740 triangles, 180 without; splayed 860 and 310, curved 1,120 and 560; on three sides 370, round 860.
    """
    count, sided = max(1, round(rise / riser)), shape in ("straight", "splayed", "curved")
    high, look = rise / count, dict(stuff=stuff, tint=tint)
    with m.at(x, y, z, turn=turn):
        for k in range(count):
            line = np.array(_edge(shape, w, going, splay, k))
            _tread(m, line, rise - (k + 1) * high, high, w / 2 - .01 if shape == "round" and not k else going + .05, shape in ("curved", "round"), look)
            if sided:
                blocks(m, stuff, (-line[-1][0], line[-1][1], rise - (k + 1) * high), (line[-1][0], 0, rise - k * high), "lr", tint)
                _tread_ends(m, line, rise - k * high, going + .05, not cheeks, look)
                _rest(m, shape, line, k, rise - k * high, going, splay, not cheeks, look)
        for s in (-1, 1) if cheeks and sided else ():
            _cheek(m, s, w / 2, splay * count if shape == "splayed" else 0., going * count, rise, high, cheeks, top, stuff, tint)


def _tread(m, line, low, high, deep, bent, look):
    """One step: its upright face, a rounded lip that stands out a little, and its top."""
    lip = np.array([(0, 0)] + [(a, high + b) for a, b in NOSE[1:]] + [(-deep, high)])
    if bent:
        sweep(m, look["stuff"], lip, stones_of(m, line, low, False, 0), smooth=True, limit=50, ring_closed=False, tint=look["tint"], vary=.05)
    else:
        run(m, look["stuff"], lip, stones_of(m, line, low, False, 1.3), tint=look["tint"], vary=.05)
        wide = line[-1][0] - line[0][0]          # and trodden dirt and damp on it
        stain(m, m.pick(("mud", "blot", "moss", "oil")), m.rnd(-.3, .3) * wide, np.min(line, 0)[1] + deep * .45, wide * m.rnd(.2, .6), deep * .8, m.rnd(.1, .6), y=low + high, flat=True)


def _rest(m, shape, line, k, top, going, splay, bare, look):
    """What the tread leaves open of a step's top: behind the bow of the uppermost one, and beside the steps above where a flight without cheeks is splayed."""
    if shape == "curved" and not k:
        z = top - .004
        m.quads(look["stuff"], [[(a, b + .1, z), (c, d + .1, z), (c, 0, z), (a, 0, z)] for (a, b), (c, d) in zip(line, line[1:])], tint=look["tint"])
    if shape == "splayed" and k and bare:
        half, u, v = line[-1][0], line[-1][0] - splay - .01, .05 - k * going
        m.quads(look["stuff"], [[(s * x, y, top) for x, y in ((u, v), (half, v), (half, 0), (u, 0))][::s] for s in (1, -1)], tint=look["tint"])


def _tread_ends(m, line, top, deep, bare, look):
    """What a step lacks at its two ends: the corner behind a bowed edge, which the sweep leaves open, and the end of the lip where no cheek stands beside it. 8 triangles."""
    for way in (1, -1):
        end, last = line[::way][-1], line[::way][-2]
        on = unit(end - last)
        out = way * np.array([on[1], -on[0]])
        inner = end - out * deep
        if abs(on[1]) > .01:
            m.quads(look["stuff"], [[(x, y, top) for x, y in (end, (end[0], end[1] + deep), (inner[0], end[1] + deep), inner)][::way]], tint=look["tint"])
        if bare:
            p = [(*(end + .001 * on + a * out), top + b) for a, b in NOSE]
            m.put(look["stuff"], p, [(0, k, k + 1)[::-way] for k in range(1, len(NOSE) - 1)], tint=look["tint"])


def _cheek(m, s, half, spread, far, rise, high, kind, top, stuff, tint):
    thick, over = .34, .3
    if kind == "block":
        pedestal(m, s * (half + spread / 2 + thick / 2 + .03), -far / 2, 0, rise + .14, thick + .1, far + .1, out=.04, base=.14, cap=.12, stuff=stuff, tint=tint)
        if top:
            finial(m, s * (half + spread / 2 + thick / 2 + .03), -far + .22, rise + .14, thick + .06, top, stuff=stuff, tint=tint)
        return
    a, b = np.array([s * (half + thick / 2), 0.]), np.array([s * (half + spread + thick / 2), -far - .1])
    long, turn = float(np.linalg.norm(b - a)), float(np.degrees(np.arctan2(*(b - a)[::-1])))
    with m.at(*a, 0, turn=turn):
        plate(m, stuff, [(0, -.004), (long, -.004), (long, high + over), (0, rise + over)], thick - .06, y=-thick / 2 + .03, tint=tint, vary=.03)          # its foot not in one plane with the pier's
        band(m, "splash", 0, long, 0, .5, .5, .03 - thick / 2)
    coping(m, [(*a, rise + over - .01), (*b, high + over - .01)], 0., thick + .04, .08, "flat", stuff=stuff, tint=tint)
    pier(m, *(b + unit(b - a) * .2), 0, high + over + .3, .44, top, courses=False, turn=turn, stuff=stuff, tint=tint)


# benches, balconies and carvings ---------------------------------------------------------------------------------------

def bench(m, x=0., y=0., z=0., w=1.7, turn=0., stuff="stone", tint="stone"):
    """A stone bench: a slab on two shaped ends. 140 triangles."""
    side = np.array([(-.5, 0), (.5, 0), (.5, .12), (.34, .2), (.26, .5), (.36, .85), (.5, 1), (-.5, 1), (-.36, .85), (-.26, .5), (-.34, .2), (-.5, .12)]) * (.4, .4)
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            with m.at(s * (w / 2 - .25), 0, 0, turn=90):
                plate(m, stuff, side, .15, y=-.075, tint=tint, vary=.04)
        box(m, stuff, (-w / 2, -.24, .4), (w / 2, .24, .485), bevel=.018, tint=tint)


def cartouche(m, x=0., z=3., w=1., name="arms", y=0., stuff="stone", tint="stone"):
    """A coat of arms, or another carving, on a rounded stone of its own. 100 triangles."""
    h = w * CELLS[name][3] / CELLS[name][2]
    plate(m, stuff, circle(.5, 18) * (w * .74, h * .8) + (x, z - h * .02), .07, y=y - .06, limit=50, back=False, tint=tint)
    carved(m, name, x, z, w, y=y - .065, bulge=.03 * w, tint=tint)


def balcony(m, w=2.6, out=.95, z=0., rail="iron", brackets=3, x=0., thick=.17, stuff="stone", tint="stone", iron="black", **how):
    """A stone slab on scrolled brackets with a rail on three sides, its floor at z. rail: iron, stone, or your own function(m, path, z). how goes on to the rail. 2,500 triangles with an iron rail, 360 bare."""
    with m.at(x, 0, z):
        half, line = w / 2, lambda by: [(-w / 2 + by, 0), (-w / 2 + by, -out + by), (w / 2 - by, -out + by), (w / 2 - by, 0)]
        moulding(m, line(0), "cap", -thick, thick, .07, stuff=stuff, tint=tint)
        slab = [(-half, -out), (half, -out), (half, 0), (-half, 0)]
        floor(m, stuff, slab, 0, tint=tint), floor(m, stuff, slab, -thick, flip=True, tint=tint)
        for p in np.linspace(-half + .22, half - .22, brackets):
            console(m, p, -thick, .17, .46, out * .78, leaf=True, stuff=stuff, tint=tint)
        for s in (-1, 1):
            stain(m, "drip", s * (half + .02), -thick * .5, .26, m.rnd(.8, 1.3), .6)
        if rail == "iron":
            from .screens import railing
            railing(m, line(.05), z=.0, tint=iron, **how)
        elif rail == "stone":
            balustrade(m, [(a, b - .18 * (not b)) for a, b in line(.16)], wide=.24, stuff=stuff, tint=tint, **how)
        elif rail:
            rail(m, line(.05), 0.)

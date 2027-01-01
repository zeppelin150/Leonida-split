"""Shipping containers: one to look at closely, a light one for stacks of hundreds, and blocks of them for yards and ships' decks.

A container lies along x with its doors at the right-hand end (+x), its feet at z = 0. All the firms are invented. Fences are in yard_fences.py, lights, cabins, drums, skips
and the ground of a yard in yard_more.py.
"""
import functools

import numpy as np

from pictures.damage import CODES, spot
from shop import stuffs
from shop.colour import tint as light
from shop.colour import to_eye
from shop.mesh import spin, unit
from shop.outline import circle
from shop.solids import beam, box, rod

from .steel_more import BLOOMS, _dented, _knocks, _sheet, askew, mark, on_ribs, weathered
from .wear import STREAKS, stain

stuffs.add("atlas_boxes", "boxes", 1., gain=1.15)                             # a container's sides, doors and castings as pictures, near white for tinting

LONG, WIDE, HIGH = {20: 6.058, 40: 12.192}, 2.438, 2.591
RAIL, POST, TOP, CAST = .162, .12, .07, (.178, .162, .118)                    # bottom rail, corner post, top rail, corner casting
LEVELS = (.5, .95, 1.42)                                                      # where a dented side has corners; above the last it is flat, for the lettering

# each firm's paint and the colour of its letters, in the order of NAMES; and what the plain ones wear
FIRMS = (("#2d6389", "white"), ("#9c4230", "white"), ("#3f7a60", "white"), ("#c8703a", "white"), ("#7b858b", "#efe6cc"), ("#dfdbce", "#1d4c74"), ("#74434b", "white"), ("#cbab70", "#3d2c20"))
PLAINS = ("#8a4b38", "#3f7c9b", "#979b9a", "#b25a3e", "#548573", "#cfba8b", "#56636c", "#b8503c")


def _livery(m, firm, tint, name):
    """A container's paint, the number of its firm or None, and the colour of its letters."""
    if firm is None and tint is None:
        firm = int(m.rnd(0, 12))                                              # a third of them carry no name
    if firm is None or firm > 7:
        return tint or m.pick(PLAINS), None, "white"
    paint, ink = FIRMS[firm]
    return tint or paint, firm if name else None, ink


def container(m, x=0., y=0., z=0., turn=0., long=20, firm=None, tint=None, open=0., age=.5, dents=.5, name=True, cooler=False, plain=False, hide=""):
    """A shipping container of 20 or 40 feet. 1,200 triangles new and nameless, about 2,000 with its name, dents and rust (2,500 the long one), or 120 with plain=True.
    firm is 0 to 7 (see NAMES in pictures/damage.py), by chance when left out.

    open swings the doors out, degrees up to 265, or a pair of them. cooler: a white one with its cooling machine at the blind end. hide makes one blank sheet of a side
    of the plain one that nobody sees: l and r its blind end and its doors, f and k its long sides at +y and -y, t and b its roof and underside. All six: nothing is drawn.
    """
    paint, firm, ink = _livery(m, firm, tint or ("#e3e1d8" if cooler else None), name)
    tone = m.dice.normal(1, .05)
    with m.at(x, y, z, turn):
        if plain:
            return _light(m, LONG[long], paint, firm, ink, cooler, hide, tone)
        half = LONG[long] / 2
        _shell(m, half, paint, cooler)
        knocks = []
        for side in (0, 180):
            with m.at(0, 0, 0, side), m.at(-half + POST, -WIDE / 2, 0):
                knocks.append(_wall(m, 2 * (half - POST), paint, age, dents, np.any(np.asarray(open) > 0)))
                _lettered(m, 2 * (half - POST), firm, ink, age)
        with m.along((half, -WIDE / 2), (half, WIDE / 2)):
            _door_end(m, paint, ink, np.broadcast_to(open, 2), age)
        if np.any(np.asarray(open) > 0):
            _inside(m, half, paint, knocks)


# the close one ------------------------------------------------------------------------------------------------

def _plain_uv(n):
    """Where the picture of a container shows bare painted steel."""
    u0, v0, u1, v1 = spot("floor", "boxes")
    return np.tile([(u0 + .01, v0 + .05), (u1 - .01, v0 + .05), (u1 - .01, v1 - .01), (u0 + .01, v1 - .01)], (n, 1))


def _shell(m, half, paint, cooler):
    """Corner castings, frame, roof, underside and blind end."""
    look, y = dict(tint=paint, vary=.03), WIDE / 2
    for a, b, c in np.ndindex(2, 2, 2):
        unseen = (1 - b, 5)[:2 - 2 * c]          # the upper ones show their inner sides too, over the roof
        _casting(m, np.array([half - CAST[0] if a else -half, y - CAST[1] if b else -y, HIGH - CAST[2] if c else 0.]), paint, unseen)
    for s in (-1, 1):
        beam(m, "steel", (-half + .1, s * (y - .035), RAIL / 2 + .012), (half - .1, s * (y - .035), RAIL / 2 + .012), .05, RAIL - .02, None, 0, 9., "none", **look)
        beam(m, "steel", (-half + .1, s * (y - .04), HIGH - .045), (half - .1, s * (y - .04), HIGH - .045), .06, .06, None, 0, 9., "none", **look)
        for e in (-half + POST / 2 + .006, half - POST / 2 - .006):
            beam(m, "steel", (e, s * (y - POST / 2 - .006), .1), (e, s * (y - POST / 2 - .006), HIGH - .1), POST, POST, (0, 1, 0), 0, 9., "none", **look)
    for z, high in ((RAIL / 2 + .012, RAIL - .02), (HIGH - .06, .09)):
        beam(m, "steel", (-half + .045, -y + .1, z), (-half + .045, y - .1, z), .06, high, None, 0, end="none", **look)
    with m.along((-half, y), (-half, -y)):
        if cooler:
            _machine(m, paint)
        else:
            _sheet(m, "seam", "box", POST, WIDE - POST, [RAIL, HIGH - .1], .05, weathered(m, paint, RAIL, HIGH, .6))
    u0, v0, u1, v1 = spot("roof", "boxes")
    m.quads("atlas_boxes", [[(-half + .07, -y + .07, HIGH - .024), (half - .07, -y + .07, HIGH - .024), (half - .07, y - .07, HIGH - .024), (-half + .07, y - .07, HIGH - .024)]],
            [(u0, v0 + .003), (u0 + half / 3, v0 + .003), (u0 + half / 3, v1 - .003), (u0, v1 - .003)], **look)
    m.quads("steel", [[(-half + .05, y - .05, .03), (half - .05, y - .05, .03), (half - .05, -y + .05, .03), (-half + .05, -y + .05, .03)]], tint="black")


def _casting(m, lo, paint, unseen):
    """A cast steel corner with the holes that hooks and locks go into. unseen: the faces to leave out, counted as below."""
    u0, v0, u1, v1 = spot("casting", "boxes")
    x, y, z = np.stack([lo, lo + CAST], 1)
    c = lambda i, j, k: (x[i], y[j], z[k])
    q = [[c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], [c(1, 1, 0), c(0, 1, 0), c(0, 1, 1), c(1, 1, 1)], [c(1, 0, 0), c(1, 1, 0), c(1, 1, 1), c(1, 0, 1)],
         [c(0, 1, 0), c(0, 0, 0), c(0, 0, 1), c(0, 1, 1)], [c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], [c(0, 1, 0), c(1, 1, 0), c(1, 0, 0), c(0, 0, 0)]]
    q = [f for k, f in enumerate(q) if k not in unseen]
    m.quads("atlas_boxes", q, np.tile([(u0 + .002, v0 + .002), (u1 - .002, v0 + .002), (u1 - .002, v1 - .002), (u0 + .002, v1 - .002)], (len(q), 1)), tint=paint)


def _wall(m, long, paint, age, dents, open_=False):
    """One long side in its own frame: pressed steel with its dents, rust and streaks, its ribs just inside the frame. Gives back its dents, all below the lettering."""
    knocks = [(a, b, r * 1.15, d * 1.7) for a, b, r, d in _knocks(m, 0, long, RAIL, dents * .8) if .6 < a < long - .6 and b + r < LEVELS[-1] + .1]
    _dented(m, "seam", "box", 0, long, [RAIL - .01, *LEVELS, HIGH - .07], .05, weathered(m, paint, RAIL, HIGH, age), knocks)
    _rusted(m, long, age, knocks)
    for _ in range(round(long * age * .2)):
        a, slide, rise = m.rnd(0, long - 1.7), m.rnd(), np.linspace(STREAKS[0] + .004, STREAKS[1] - .004, 2)[:, None]
        _sheet(m, "atlas_grime", "box", a, a + m.rnd(.8, 1.6), [HIGH - .07 - m.rnd(.6, 1.05), HIGH - .07], .046, None, knocks,
               lambda w: np.stack([slide + w[..., 0] / 6, rise * np.ones(w.shape[1])], -1), lambda w: np.full(w.shape[:2], age * 1.2))
    for a in (.35, long - .5):
        box(m, "steel", (a, -.004, HIGH - .31), (a + .2, .05, HIGH - .22), 0, hide="" if open_ else "f", tint=paint, vary=.05)        # air vents; they come through the sheet
    return knocks


def _rusted(m, long, age, knocks):
    """Rust that climbs a long side from its foot: clouds of it under the paint, and before each the flakes."""
    taken = []
    for k in range(round(long * age * .5)):
        w, much, high = m.rnd(.3, .8), m.rnd(.5, 1.), int(m.dice.integers(1, 3))
        a = knocks[k][0] - w / 2 if k < len(knocks) else m.rnd(.15, long - 1.1)                                     # paint cracks first where the steel was bent
        if any(abs(a - b) < w + v for b, v in taken):                                                               # two in the same place would lie in one plane
            continue
        taken.append((a, w))
        on_ribs(m, m.pick(BLOOMS), "box", max(0, a - w * .5), min(long, a + w * 1.5), [RAIL - .01, *LEVELS][:high + 2], .05, fade=.45 + much * .5, knocks=knocks, cut=.42)
        _dented(m, "rustspots", "box", a, a + w, [RAIL - .01, *LEVELS][:high + 1], .042, None, knocks, askew(m),
                lambda q: .5 / (1 - .46 * much * (1 - (q[..., 1] - RAIL) / (LEVELS[high - 1] - RAIL))))


def _lettered(m, long, firm, ink, age):
    """The firm's name and the number painted over the ribs of one side, and the slots for a fork lift."""
    over = lambda name, x, z, w, h: on_ribs(m, name, "box", x, x + w, [z, z + h], .048, ink, 1 - age * .2)
    if firm is not None:
        wide = min(3.4, long * .55)
        over(f"name{firm}", long * .5 - wide / 2 - .12, 1.42, wide, wide * .175)
    number = firm if firm is not None else m.pick(range(len(CODES)))
    over(f"code{number}", long - 1.5, 2.02, .9, .394)
    for x in (long / 2 - 1.18, long / 2 + .82):
        m.quads("steel", [[(x, .0055, .03), (x + .36, .0055, .03), (x + .36, .0055, .145), (x, .0055, .145)]], tint="black")


def _machine(m, paint):
    """The blind end of a cooled container: its fans, grille and covers."""
    u0, v0, u1, v1 = spot("cooler", "boxes")
    a, b, lo, hi = POST, WIDE - POST, RAIL, HIGH - .1
    m.quads("atlas_boxes", [[(a, .035, lo), (b, .035, lo), (b, .035, hi), (a, .035, hi)]], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], tint=paint)
    for q in (.16, .84):
        beam(m, "steel", (WIDE * q, .02, lo + .05), (WIDE * q, .02, hi - .05), .04, .03, (0, 1, 0), 0, tint=paint)


# doors --------------------------------------------------------------------------------------------------------

def _door_end(m, paint, ink, open_, age):
    """The end with the doors, in its own frame: sill, header, two leaves that open, and what is painted on them."""
    look = dict(tint=paint, vary=.03)
    for z, high in ((RAIL / 2 + .012, RAIL - .03), (HIGH - .065, .1)):
        beam(m, "steel", (.1, .049, z), (WIDE - .1, .049, z), .08, high, None, 0, end="none", **look)
    for k in (0, 1):
        with m.at(WIDE * k, 0, 0, mirror=bool(k)), m.at(POST + .01, .02, 0, turn=-min(float(open_[k]), 263.5)):
            _leaf(m, paint, age, open_[k] > 0)
            mark(m, f"code{m.pick(range(len(CODES)))}", .575, 2.18, .45, y=-.022, tint=ink, flip=bool(k), fade=.9)


def _leaf(m, paint, age, open_):
    """One leaf, hinged at x = 0: its plate pressed into ribs, its bars, three hinges, a rubber seal, what has run down it. Its inside only if it is open."""
    w, lo, hi, look = WIDE / 2 - POST - .016, RAIL + .01, HIGH - .13, dict(tint=paint)
    box(m, "steel", (.006, .003, lo), (w - .006, .053 if open_ else .05, hi), 0, 9., hide="kf", **look)                  # its edges; the plates close it before and behind
    box(m, "rubber", (-.006, .012, lo - .012), (w + .008, .044, hi + .012), 0, 9., hide="" if open_ else "lrftb", tint="black")
    z = lo + (hi - lo) * np.r_[0, (np.arange(5)[:, None] + np.array([.12, .3, .7, .88])).ravel() / 5, 1]
    y = np.r_[.003, np.tile([.003, -.016, -.016, .003], 5), .003]
    net = np.stack([np.stack([np.full(len(z), x), y, z], -1) for x in (w - .006, .006)])
    _plate(m, net, paint, open_)
    if open_:
        _plate(m, (net * (1, -1, 1) + (0, .056, 0))[::-1], paint, True)
        with m.at(w / 2, .076, 0, turn=180):
            stain(m, "rustwide", m.rnd(-.3, .3), hi - .1, .3, .9, age, 0), mark(m, m.pick(BLOOMS), m.rnd(-.15, .15), lo + .3, .8, .62, fade=age)
    _locks(m, w, lo, hi, paint)
    for c in np.linspace(lo + .15, hi - .25, 3):
        box(m, "steel", (-.05, -.0205, c), (.07, .006, c + .11), 0, hide="" if open_ else "f", tint=paint, vary=.06)
    if age:
        stain(m, "drip", m.rnd(.3, .8), m.rnd(1.4, 2.2), .5, .9, age, -.022), stain(m, "soot", w / 2, lo + .5, w, .5, age * .8, -.022)


def _locks(m, w, lo, hi, paint):
    """The two locking bars of a leaf so wide, with their cams, guides and handles."""
    for x in (.3, w - .24):
        rod(m, "steel", (x, -.045, lo - .1), (x, -.045, hi + .08), .017, 6, 9., "none", tint="silver", vary=.05)
        for z, way in ((lo - .1, -1), (hi + .08, 1)):
            m.quads("steel", np.insert(circle(.017, 6)[[(0, 1, 2, 3), (0, 3, 4, 5)]][:, ::way] + (x, -.045), 2, z, 2), tint="silver")
        for c in (lo - .09, hi + .055):
            box(m, "steel", (x - .045, -.066, c - .03), (x + .045, -.012, c + .03), 0, tint="silver")
        for c in (lo + .32, hi - .42):
            box(m, "steel", (x - .05, -.068, c - .022), (x + .05, .0, c + .022), 0, hide="f", tint=paint, vary=.06)
        way, c = (1, 1.16) if x < .5 else (-1, .98)
        beam(m, "steel", (x, -.066, c), (x + way * .4, -.06, c - .03), .012, .045, (0, 0, 1), 0, tint="silver")
        box(m, "steel", (x + way * .28 - .03, -.058, c - .08), (x + way * .28 + .03, 0, c + .04), 0, hide="f", tint=paint)


def _plate(m, net, paint, ends):
    """The pressed plate of a leaf, as flat faces between the two upright rows of points of net. ends shuts its ribs, where an open leaf shows them from the side."""
    a, b = net[:, :-1], net[:, 1:]
    m.quads("seam", np.stack([a[0], b[0], b[1], a[1]], 1), tint=paint)
    if ends:
        ribs = net[:, 1:-1].reshape(2, -1, 4, 3)
        m.quads("seam", np.concatenate([ribs[0][:, ::-1], ribs[1]]), tint=paint)


def _inside(m, half, paint, knocks):
    """What you see through open doors: a plywood floor and the back of the walls."""
    y, e = WIDE / 2 - .045, half - .05
    m.quads("ply", [[(-e, -y, RAIL), (e, -y, RAIL), (e, y, RAIL), (-e, y, RAIL)]], tint="tan")
    m.quads("seam", [[(-e, y, HIGH - .06), (e, y, HIGH - .06), (e, -y, HIGH - .06), (-e, -y, HIGH - .06)]], tint=paint)
    for side, dents in zip((0, 180), knocks):
        with m.at(0, 0, 0, side), m.at(-half + POST, -WIDE / 2, 0):
            _dented(m, "seam", "box", 0, 2 * (half - POST), [RAIL - .01, *LEVELS, HIGH - .07], .064, paint, dents, inner=True)
    with m.along((-half, WIDE / 2), (-half, -WIDE / 2)):
        _sheet(m, "seam", "box", POST, WIDE - POST, [RAIL, HIGH - .06], .055, paint, inner=True)


# the light one ------------------------------------------------------------------------------------------------

def _ring(w, h, cell, reach=1., deep=.034):
    """One side of a light container in its wall frame, as faces and uv: castings, bars, and the panel sunk between them. No deep, no lips."""
    a, b, plain, cast = .15, CAST[2], spot("floor", "boxes"), spot("casting", "boxes")
    (u0, v0, u1, v1), q, uv = spot(cell, "boxes"), [], []
    def face(x0, z0, x1, z1, y, box_, inset=.004):
        q.append([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
        uv.append([(box_[0] + inset, box_[1] + inset), (box_[2] - inset, box_[1] + inset), (box_[2] - inset, box_[3] - inset), (box_[0] + inset, box_[3] - inset)])
    for x, z in ((0, 0), (w - a, 0), (0, h - b), (w - a, h - b)):
        face(x, z, x + a, z + b, 0, cast, .002)
    for bar in ((a, 0, w - a, b), (a, h - b, w - a, h), (0, b, a, h - b), (w - a, b, w, h - b)):
        face(*bar, 0, plain)
    face(a, b, w - a, h - b, deep, (u0, v0, u0 + (u1 - u0) * reach, v1))
    (x0, z0), (x1, z1) = (a, b), (w - a, h - b)
    lips = [[(x0, 0, z0), (x1, 0, z0), (x1, deep, z0), (x0, deep, z0)], [(x0, deep, z1), (x1, deep, z1), (x1, 0, z1), (x0, 0, z1)],
            [(x0, 0, z0), (x0, deep, z0), (x0, deep, z1), (x0, 0, z1)], [(x1, deep, z0), (x1, 0, z0), (x1, 0, z1), (x1, deep, z1)]] if deep else []
    return np.array(q + lips), np.concatenate([np.reshape(uv, (-1, 2)), _plain_uv(len(lips)).reshape(-1, 2)])


def _blank(w, h):
    """A side nobody sees, which still has to stop the eye in the slit between two containers. Any deeper, and one would see its back over its own edge."""
    return np.array([[(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)]]), _plain_uv(1)


@functools.lru_cache(None)
def _light_faces(long, cooler, hide):
    """Every face of a light container: points, normals and uv."""
    y, parts = WIDE / 2, []
    sides = (("k", 0, (-long / 2, -y, 0), long, ("side", long / 6.058)), ("f", 180, (long / 2, y, 0), long, ("side", long / 6.058)),
             ("r", 90, (long / 2, -y, 0), WIDE, ("door", 1, 0)), ("l", -90, (-long / 2, y, 0), WIDE, ("cooler" if cooler else "blind",)))
    for way, turn, at, w, how in sides:
        q, uv = _blank(w, HIGH) if way in hide else _ring(w, HIGH, *how)
        parts.append((q @ spin(turn).T + at, uv))
    q, uv = _blank(long, WIDE) if "t" in hide else _ring(long, WIDE, "roof", long / 6.058, 0)
    parts.append((q @ spin(0, -90).T + (-long / 2, -y, HIGH), uv))
    parts.append((np.array([[(-long / 2, y, .0005), (long / 2, y, .0005), (long / 2, -y, .0005), (-long / 2, -y, .0005)]]), _plain_uv(1)))
    q = np.concatenate([p for p, _ in parts])
    return q, np.repeat(unit(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]))[:, None], 4, 1), np.concatenate([u for _, u in parts])


def _light(m, long, paint, firm, ink, cooler, hide, tone):
    if len(set(hide)) == 6:
        return
    faces = _light_faces(long, cooler, "".join(sorted(hide)))
    m.quads("atlas_boxes", faces[0], faces[2], faces[1], tint=tuple(to_eye(light(paint) * tone)))
    for side, turn in (("k", 0), ("f", 180)):
        if firm is not None and side not in hide:
            with m.at(turn=turn), m.at(y=-WIDE / 2):
                mark(m, f"name{firm}", -.12, 1.72, min(3.4, long * .55), y=.03, tint=ink, fade=.9)


def stack(m, bays=2, rows=5, tiers=4, long=40, x=0., y=0., z=0., turn=0., gaps=(.5, .08), full=.55, firms=None, near=False, mess=.012, shorts=.15, age=.5, lash=False, seen=""):
    """A block of containers, bays along x, rows along y, tiers up, each of its own colour, some named, the heights uneven: full=1 fills it to the top. About 70 triangles each.

    Sides that stand against a neighbour are blank, and what stands inside the block is left out. near puts close ones in the lowest tier where they can be seen (2,000 triangles each).
    gaps lie between bays and between rows. firms: numbers to choose from. shorts: how many of the 40 foot places hold two of 20. lash crosses rods over the ends of the
    lowest two tiers, as on deck. seen: which sides of the block show (l r f k); all when left out.
    """
    high = np.array([[tiers if m.chance(full) else m.dice.integers(max(0, tiers - 3), tiers) + (tiers == 1) for _ in range(rows)] for _ in range(bays)]).reshape(bays, rows)
    step = np.array([LONG[long] + gaps[0], WIDE + gaps[1]])
    with m.at(x, y, z, turn):
        for b, r in np.ndindex(bays, rows):
            at = (np.array([b, r]) - (np.array([bays, rows]) - 1) / 2) * step
            for t in range(high[b, r]):
                hide = _covered(high, b, r, t, gaps, seen)
                close = near and t == 0 and not {"f", "k"} <= set(hide)
                _one(m, at + m.dice.normal(0, mess, 2) * (not hide), t * (HIGH + .004), long, hide, close, firms, shorts, age)
            if lash:
                _lashed(m, at, min(2, high[b, r]), LONG[long] / 2, _covered(high, b, r, 0, gaps, seen))


def _covered(high, b, r, t, gaps, seen):
    """Which sides of the container at bay b, row r, tier t nobody sees."""
    walled, unseen = np.pad(high, 1), _turned_away(high.shape, b, r, seen)
    there = lambda i, j, k=0: bool(walled[i + 1, j + 1] > t + k)
    deep = all((there(b, r - 1), there(b, r + 1), there(b, r, 1)))                                     # inside the block: nobody looks into the gap at its end
    tight = dict(l=gaps[0] < .2 or deep, r=gaps[0] < .2 or deep, f=gaps[1] < .5, k=gaps[1] < .5)
    beside = dict(l=(b - 1, r), r=(b + 1, r), f=(b, r + 1), k=(b, r - 1))
    return "".join(s for s in "lrfk" if s in unseen or tight[s] and there(*beside[s])) + "t" * there(b, r, 1) + "b"


def _turned_away(shape, b, r, seen):
    """Which sides of the containers at bay b, row r lie on a side of the block that does not show."""
    bays, rows = shape
    return {s for s, edge in zip("lrfk", (b == 0, b == bays - 1, r == rows - 1, r == 0)) if seen and edge} - set(seen)


def _one(m, at, z, long, hide, close, firms, shorts, age):
    """What stands in one place of a stack: one long container or two short ones."""
    firm = lambda: m.pick(firms) if firms else None
    back = m.chance(.5)
    swap = str.maketrans("lrfk", "rlkf") if back else {}
    if long == 40 and m.chance(shorts):
        for s in (-1, 1):
            container(m, at[0] + s * 3.06, at[1], z, 0, 20, firm(), plain=not close, hide=hide + ("r" if s < 0 else "l"), age=age)
    else:
        container(m, *at, z, 180 * back, long, firm(), plain=not close, hide=hide.translate(swap), age=age)


def _lashed(m, at, tiers, half, hide):
    """Crossed rods from the deck to the corners of the lowest containers, where their ends show."""
    for s, side in ((-1, "l"), (1, "r")):
        for t in range(tiers) if side not in hide else ():
            e, top = at[0] + s * (half + .05), (t + 1) * (HIGH + .004) - .1
            for a in (-1, 1):
                rod(m, "steel", (e + s * .12, at[1] - a * 1.05, .04), (e, at[1] + a * 1.08, top), .016, 3, 99., "none", tint="silver")

"""What closes the houses of a row at the top: gables, parapets and balustrades towards the street, the roofs behind them, and what stands on those.

line_of says how high a house's roof is along its two sides. The walls between the houses are drawn from it (rows_house.party), so every roof here has to keep to it.
"""
import math

import numpy as np

from parts import rooftop, roofs, tops
from parts.arcades import balusters
from parts.mouldings import blocks, cornice, moulding
from shop.solids import beam, box, floor, panel

from . import rows_gables
from .rows_house import BACK, flank, outward, rear, skin, street, units
from .rows_wear import band, washed
from .rows_signs import onwall, words

THICK = .28          # a parapet


def line_of(h):
    """How high the roof is along the sides of the house, as (y, z) from back to front."""
    y0 = h.rearface
    line = {"ridge": lambda: [(y0, h.ridge[0]), (h.ridge[1], h.ridge[2]), (h.roofto, h.ridge[3])],
            "hipped": lambda: [(y0, h.ridge[0]), (h.ridge[1], h.ridge[2]), (h.roofto, h.ridge[3])],
            "mansard": lambda: _steep(h, **h.roofhow)}.get(h.roof, lambda: [(y0, h.eave), (h.back, h.eave)])()
    return ([(BACK, h.behind[0]), (y0, h.behind[1])] if y0 > BACK else []) + line + list(h.porch)


def _steep(h, rise=2.1, inset=.8, **_):
    return [(h.rearface, h.eave + .1), (h.rearface + inset, h.eave + rise), (h.back - inset, h.eave + rise), (h.back, h.eave + .1)]


# towards the street ---------------------------------------------------------------------------------------------------

def stepgable(m, h, top=10.9, count=4, foot=.6, last=.17, year="1798", font="roman", things=(), stone=None):
    """A gable that climbs in steps, with what it has for windows, and the year its owner could afford it."""
    with street(m, h.face):
        edge = tops.steps(h.half, h.eave, top, count, foot, last)
        tops.gablewall(m, edge, h.eave, h.body, stone or h.trim, age=0, wide=.16, things=things), washed(m, edge, h.age, [u.hole(x, z) for x, z, u in things])
        if year:
            onwall(m, [(h.ink, words(year, font, .3, 0, top - .5))], .9)


def balustrade(m, h, high=.84, raised=(2.2, .55), crest=None, balls=True):
    """A cornice on blocks, a balustrade over it, and in the middle a piece of wall that carries the arms of the house."""
    z, wide = h.eave + .32, raised[0] / 2
    with street(m, h.face):
        box(m, "stucco", (-h.half, .0, h.eave), (h.half, THICK, z), bevel=0, cut=1.2, hide="blr", tint=h.body)
        xs = np.arange(-h.half + .1, h.half - .1, .27)
        blocks(m, "stone", [(x, -.1, h.eave - .17) for x in xs], [(x + .14, .01, h.eave - .04) for x in xs], "lrkb", h.trim)
        cornice(m, (-h.half, h.half), h.eave - .16, .34, .27, None, tint=h.trim, age=h.age, steps=1)
        top = z + high + raised[1]
        box(m, "stucco", (-wide, .0, z), (wide, THICK, top + .03), bevel=.012, cut=.9, hide="b", tint=h.body)
        moulding(m, [(-wide, THICK), (-wide, 0), (wide, 0), (wide, THICK)], "cornice", top, .15, .11, True, tint=h.trim, joint=0, steps=1)
        m.quads("stone", [[(-wide - .06, -.06, top + .147), (wide + .06, -.06, top + .147), (wide + .06, THICK + .06, top + .147), (-wide - .06, THICK + .06, top + .147)]],
                tint=h.trim)
        if crest:
            crest(m, 0, (z + top) / 2)
        for s in (-1, 1):
            with m.at(0, THICK / 2, 0):
                balusters(m, [(s * (wide + .02), 0), (s * (h.half - .12), 0)][::s], z, high, .31, 1.7, h.trim, .22)
            for x in (h.half - .13, (wide + h.half) / 2) if balls else ():
                tops.ball(m, s * x, THICK / 2, z + high + .05, .122, h.trim)
        lead(m, h)


def lead(m, h, z=None):
    """The gutter behind a parapet, in the street's frame."""
    z = h.eave if z is None else z
    m.quads("seam", [[(-h.half, THICK, z + .03), (h.half, THICK, z + .03), (h.half, THICK + .5, z + .05), (-h.half, THICK + .5, z + .05)]], tint="silver")


def eaves(m, h):
    """Nothing: the roof reaches over the wall."""


CROWNS = dict(steps=stepgable, balustrade=balustrade, eaves=eaves, gable=rows_gables.gable, belfry=rows_gables.belfry,
              falsefront=rows_gables.falsefront, heavy=rows_gables.heavy)


def crown(m, h):
    from . import rows_halls, rows_shells
    (CROWNS.get(h.crown) or getattr(rows_halls, h.crown, None) or getattr(rows_shells, h.crown))(m, h, **h.crownhow)


# roofs ------------------------------------------------------------------------------------------------------------------------

def dressed(h, finish=None, **how):
    return roofs.Style(finish or h.tiles, h.tin, h.trim, h.sky, open_=False, age=h.age, how=how)


def _half_of(m, style, s, span, heights, rakes, reach):
    """One slope of a saddle roof, on the side s of the ridge: how far it goes from there and from where to where, its eave and its ridge, how far it reaches
    over before and behind, and over its eave. Gives back its corners."""
    (e, y0, y1), (low, top) = span, heights
    e *= s
    p = [(e, y0, low), (e, y1, low), (0, y1, top), (0, y0, top)]
    plane = p if s > 0 else [p[1], p[0], p[3], p[2]]
    tops.slope(m, style, plane, reach, rakes[::s])
    with m.at(turn=90):
        roofs.barge(m, (y0, -e, low), (y0, 0, top), style, -1)
        if rakes[0]:
            roofs.barge(m, (y1, -e, low), (y1, 0, top), style, 1)
    if style.finish == "paletile":
        for y, side in ((y0, -1), (y1, 1))[:2 if rakes[0] else 1]:
            _bed(m, (e, y + side * .006, low), (0, y + side * .006, top))
    return plane


def _bed(m, a, b):
    """Mortar under the last row of tiles along a gable, where one would look up into them."""
    way = np.subtract(b, a) / math.dist(a, b)
    up = np.array([0, 0, 1.]) - way * way[2]
    up = up / np.linalg.norm(up)
    beam(m, "cement", a + up * .02, b + up * .02, .03, .06, up=up, bevel=0, end="none", tint="#c9bca8")


def _under(m, h, rise, gable, more):
    """The wall under the front of a saddle roof, with what is in it and before it."""
    skin(m, h, [(-h.half, h.eave), (h.half, h.eave), (0, h.eave + rise)], [u.hole(x, z) for x, z, u in gable], kind=h.upskin)
    units(m, gable)
    for what in more:
        what(m, h)


def saddle(m, h, rise=2., over=.45, eave=.36, hidden=True, finish=None, onroof=(), back=.12, gable=None, fore=None, more=(), closed=False, **how):
    """A ridge that runs back from the street, behind a gable of stone (hidden) or with its own over the front. Over an open end without a parapet its eave
    reaches out. gable: the things in the wall under its front, if that has to be drawn here; fore: where that stands, if not over the front of the rooms; more:
    what goes before it; closed: bare boards across its front end, for a false front whose shoulders are lower than the roof. Its back gable belongs to rows_backs."""
    y1, fore = _foremost(h, hidden, over, fore), h.back if fore is None else fore
    style, y0 = dressed(h, finish, **how), h.rearface - back
    k, top, planes = rise / h.half, h.eave + style.thick + rise, []
    for s in (1, -1):
        out = eave if s == h.way and not h.parapet else -.08
        planes.append(_half_of(m, style, s, (h.half + out, y0, y1), (h.eave + style.thick - out * k, top), (.75 * (not hidden), back + .1), max(out, .02)))
    if h.way and not h.parapet:
        _frieze(m, h, h.eave + style.thick - .03 - .045 * k)
    ridge_of(m, style, (0, y0, top), (0, y1, top), planes[1], planes[0])
    if gable is not None:
        with street(m, fore):
            _under(m, h, rise, gable, more)
    _shut(m, h, closed, y1 + .006, top, rise)
    strew(m, planes[1 if h.way < 0 else 0], style.finish, onroof)
    return planes


def _shut(m, h, closed, y, top, rise):
    """Bare boards across the front end of a saddle roof, if it is to be closed."""
    if closed:
        with street(m, y):
            panel(m, "bare", [(-h.half, h.eave), (h.half, h.eave), (h.half, top - rise), (0, top), (-h.half, top - rise)], cut=1.6, upright=True, tint="grey")
            m.quads("bare", [[(b, .003, h.eave), (a, .003, h.eave), (a, .003, top - rise * bool(a)), (b, .003, top - rise * bool(b))] for a, b in ((-h.half, 0), (0, h.half))], tint="grey")


def _foremost(h, hidden, over, fore):
    """How far a ridge runs towards the street: to the back of the gable that hides it, or before the wall under it."""
    if hidden:
        return (h.face if fore is None else fore) - .26
    return (h.back if fore is None else fore) + over


def _frieze(m, h, z):
    """The board at the top of a wall under an eave, up to the boards of that."""
    a, b = sorted((h.way * h.rearface, h.way * h.back))
    with flank(m, h.way * h.half, h.way):
        box(m, "gloss", (a, -.045, z - .15), (b, .01, z), bevel=0, cut=3., hide="ft", tint=h.trim)


def ridge_of(m, style, a, b, one, two):
    """What covers the joint between two slopes."""
    if style.finish == "paletile":
        tops.ridgetiles(m, a, b, style.tint, stop=True)
    else:
        roofs.cap(m, style.finish, a, b, roofs.normal(one), roofs.normal(two), style.tint)


def strew(m, plane, finish, what):
    """What people have put on a slope since."""
    if what:
        rooftop.spread(m, plane, finish if finish in (*rooftop.SUITS, "crimp", "corrugated") else "shingle", what)


def flat(m, h, finish="tar", tone=None, puddles=2, onroof=(), edge=.35, things=()):
    """A flat roof between the walls, with a low parapet behind, puddles, and what stands on it: things are (x, y, draw), draw(m) at that place."""
    x, y0, y1 = h.half - .1, h.rearface + .2, h.back - THICK
    plane = [(x, y0, h.eave), (x, y1, h.eave), (-x, y1, h.eave), (-x, y0, h.eave)]
    if h.corner:
        _rounded(m, h, x, y0, y1 + .04, tone)          # it ends under the front that stands up before it
    else:
        roofs.cover(m, finish, [(-x, y0, h.eave), (x, y0, h.eave), (x, y1, h.eave), (-x, y1, h.eave)], tone)
    with rear(m, h.rearface):
        box(m, "stucco", (-h.half, -.004, h.eave - .05), (h.half, .2, h.eave + edge), bevel=0, cut=1.4, hide="bt" + outward(h), tint=h.body)
        box(m, "stone", (-h.half, -.04, h.eave + edge), (h.half, .24, h.eave + edge + .07), bevel=.016, cut=1.5, tint=h.trim)
        band(m, "streaks", -h.half, h.half, h.eave + edge, 1.1, .5 + .4 * h.age, -.004)
    for _ in range(puddles):
        rooftop.puddle(m, m.rnd(-x + 1, x - 1), m.rnd(y0 + 1, y1 - 1), h.eave + .015, m.rnd(1., 1.9), m.rnd(.7, 1.2))
    if onroof:
        rooftop.spread(m, plane, "tar", onroof, avoid=[(p - 1., q - 1., 2., 2.) for p, q in ((ty - y0, x - tx) for tx, ty, _ in things)])
    for tx, ty, draw in things:
        with m.at(tx, ty, h.eave):
            draw(m)


def _rounded(m, h, x, y0, y1, tone):
    """Felt cut to the round corner of a house of 1938."""
    turn = [(x - h.corner + h.corner * math.cos(a), y1 - h.corner + h.corner * math.sin(a)) for a in np.linspace(0, math.pi / 2, 7)]
    line = [(-x, y0), (x, y0), *turn, (-x, y1)]
    floor(m, "felt", line if h.way > 0 else [(-p, q) for p, q in line[::-1]], h.eave, cut=1.6, tint=tone)


def ridge(m, h, finish=None, over=.4, onroof=(), **how):
    """A ridge that runs along the street from wall to wall. h.ridge gives its eave behind, its place, its height and its eave in front. over below 0 ends it
    behind a parapet."""
    zb, yr, zr, zf = h.ridge
    style, x = dressed(h, finish, **how), h.half - .02
    y0, kf, kb = h.rearface, (zr - zf) / (h.back - yr), (zr - zb) / (yr - h.rearface)
    front = [(x, h.back + over, zf + .1 - kf * over), (-x, h.back + over, zf + .1 - kf * over), (-x, yr, zr + .1), (x, yr, zr + .1)]
    behind = [(-x, y0 - .3, zb + .1 - kb * .3), (x, y0 - .3, zb + .1 - kb * .3), (x, yr, zr + .1), (-x, yr, zr + .1)]
    for plane, far in ((front, over), (behind, .3)):
        tops.slope(m, style, plane, max(far, .02))
        if far > .05:
            _returns(m, style, plane, far)
        if style.finish == "paletile":
            _flashing(m, plane)
    ridge_of(m, style, (x, yr, zr + .1), (-x, yr, zr + .1), front, behind)
    strew(m, front, style.finish, onroof), strew(m, behind, style.finish, onroof[::-1][:2])
    return front, behind


def _returns(m, style, plane, over):
    """A short board at both ends of an eave, where it reaches past the walls beside it and one could look in under its tiles."""
    a, b, c, d = np.asarray(plane, float)
    for low, top in ((a, d), (b, c)):
        high = low + (top - low) * ((over + .14) / math.dist(low, top))
        beam(m, "gloss", low - (0, 0, .045), high - (0, 0, .045), .024, .15, bevel=0, tint=style.trim)


def _flashing(m, plane, wide=.22):
    """Lead along both ends of a slope, where its tiles stop a little before the wall."""
    a, b, c, d = np.asarray(plane, float)
    step, up = (b - a) * wide / math.dist(a, b), (0, 0, .006)
    m.quads("seam", np.array([[a, a + step, d + step, d], [b - step, b, c, c - step]]) + up, tint="grey")


def porchroof(m, h, finish=None, over=.3, tint=None, **how):
    """The roof over a gallery, from the wall of the rooms down to the posts."""
    (y0, z0), (y1, z1) = h.porch[0], h.porch[-1]
    k, x = (z1 - z0) / (y1 - y0), h.half - .02
    style = dressed(h, finish, **how)
    style.tint = tint or style.tint
    low = (y1 + over, z1 + k * over + .06)
    plane = [(x, *low), (-x, *low), (-x, y0, z0 + .06), (x, y0, z0 + .06)]
    tops.slope(m, style, plane, over), _returns(m, style, plane, over)
    if h.way:          # at an open end of the row the space between the tin and the ceiling is boarded up
        e = h.way * (x - .004)
        q = [(e, y0, z1 - .08), (e, y1 - .06, z1 - .08), (e, y1 - .06, z1 + .06 - .06 * k), (e, y0, z0 + .06)]
        m.quads("paint", [q if h.way > 0 else q[::-1]], tint=h.trim)
    ya, yb = y1 - .12, y1 + over - .01          # the boards under the eave, which one sees from the street
    m.quads("paint", [[(-x, yb, z1 + k * (yb - y1) + .04), (x, yb, z1 + k * (yb - y1) + .04), (x, ya, z1 - .12 * k + .04), (-x, ya, z1 - .12 * k + .04)]], tint=h.sky)


def skylight(m, h=None, w=2.4, long=1.6, high=.75, kerb=.3, tint="white"):
    """A lantern of glass on a flat roof, over a stairwell: a kerb, two panes that lean together, bars. 110 triangles."""
    a, b = w / 2, long / 2
    box(m, "stucco", (-a, -b, 0), (a, b, kerb), bevel=.012, hide="b", tint=tint)
    for s in (1, -1):
        m.quads("gloss", [[(a * s, b * s, kerb), (-a * s, b * s, kerb), (-a * s, 0, kerb + high), (a * s, 0, kerb + high)]], tint="#4a626a")
        m.put("gloss", [(a * s, -b * s, kerb), (a * s, b * s, kerb), (a * s, 0, kerb + high)], [(0, 1, 2)], tint=tint)
        for k in range(5):
            x = -a + w * k / 4
            beam(m, "gloss", (x, b * s, kerb + .01), (x, 0, kerb + high + .01), .05, .05, bevel=0, end="none", tint=tint)
        beam(m, "gloss", (-a - .04, b * s, kerb + .02), (a + .04, b * s, kerb + .02), .1, .07, bevel=0, tint=tint)
    beam(m, "zinc", (-a - .05, 0, kerb + high + .03), (a + .05, 0, kerb + high + .03), .16, .05, bevel=.01)


ROOFS = dict(saddle=saddle, flat=flat, ridge=ridge)


def roof(m, h):
    """The roof that the house's entry names, from here or from the files that came later, and what stands on it."""
    from . import rows_empty, rows_grand, rows_halls, rows_site
    (ROOFS.get(h.roof) or next(getattr(f, h.roof) for f in (rows_grand, rows_empty, rows_halls, rows_site) if hasattr(f, h.roof)))(m, h, **h.roofhow)
    if h.porch and h.upper == "gallery":
        porchroof(m, h, **h.porchhow)
    for what in h.roofmore:
        what(m, h)

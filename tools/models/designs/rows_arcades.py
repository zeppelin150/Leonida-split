"""What stands along the street and carries the houses of a row, and what hangs over the walk behind it.

The walk stays free from one end of the row to the other: piers, columns and posts stand at the street edge only, the crossings between the houses are open to a
height of 2.1 m and more, and what is for sale keeps to the shops' walls.
"""
import math

import numpy as np

from parts.arcades import arches, bays, between, boarded, joists, keystone, pier, turned
from parts.doors import Arch
from parts.mouldings import moulding
from parts.orders import CROWN, column
from parts.porch import bracket
from parts.porch import column as post
from parts.stone import rustic
from parts.wear import patches, stain
from shop.colour import tint as light
from shop.outline import lines
from shop.solids import beam, box, floor, rod

from .rows_house import CEILING, CROSS, DECK, DEEP, WALK, WALL, street
from .rows_wear import band



# between the houses ---------------------------------------------------------------------------------------------------

def crossing(m, h, spring=2.2, rise=.86, kind=Arch, band_=None):
    """An arch across the walk at each end of the house: its own half of the wall that its neighbour's rooms stand on too."""
    long = h.face - DEEP - WALL
    for a, b in (((h.half, WALL), (h.half, WALL + long)), ((-h.half, WALL + long), (-h.half, WALL))):
        with m.along(a, b):
            arches(m, long, DECK, [(0., long)], spring, rise, CROSS, kind, h.body, h.inside, band_, steps=12)


def lintels(m, h, z=3.02, stuff="stucco", tint=None, stop=0., back=.02):
    """The same with a straight beam, for houses that carry themselves on posts. It ends so far back from the street: a little within the beam along the front where
    that shows its ends, and stop where the house has a round corner."""
    for s in (-1, 1):
        x0, x1 = sorted((s * h.half, s * (h.half - CROSS)))
        box(m, stuff, (x0, WALL - .02, z), (x1, h.face - (stop if s == h.way and stop else back), DECK), bevel=.012, cut=1., hide="tk", tint=tint or h.body)


def overhead(m, h, y1=None, x=None, z=CEILING):
    """What hangs over the walk: boards on beams, boards alone, plaster, or the naked underside of a concrete floor."""
    half, y1, tint = x or h.half - CROSS, y1 or h.face - DEEP, h.sky
    if h.over in ("plaster", "slab"):
        floor(m, "smooth" if h.over == "plaster" else "form", [(-half, WALL), (half, WALL), (half, y1), (-half, y1)], z, cut=1.2, flip=True, tint=tint)
        with m.at(0, 0, 2 * z), m.at(tip=180):          # turned over, what lies on a floor hangs from a ceiling
            for _ in range(2 + round(3 * h.age)):
                stain(m, m.pick(("blot", "moss", "soot")), m.rnd(.7 - half, half - .7), -m.rnd(WALL + .4, y1 - .4), m.rnd(.6, 1.5), m.rnd(.5, 1.1), .5 * h.age, z, flat=True)
        return
    boarded(m, -half, WALL, half, y1, z, tint, .15 if h.over == "boards" else .21)
    if h.over == "beams":
        joists(m, -half, WALL, half, y1, z, .62, .09, .16, h.beam, "varnish" if h.beam is None else "gloss")


# of stone and render ---------------------------------------------------------------------------------------------------------

def arched(m, h, shares=(1, 1, 1), wide=.56, end=.5, spring=2.1, rise=None, kind=Arch, band_=(.17, .035, "stone"), key=True, steps=16, raw=None, cross=None):
    """Arches on square piers. raw names a stuff for piers that never had any render, or have lost it;
    "cut" gives them blocks with deep joints."""
    gaps, ring = bays(h.w, shares, wide, end), (*band_, h.trim if band_[2] == "stone" else None) if band_ else None
    with street(m, h.face), m.at(-h.half):
        arches(m, h.w, DECK, gaps, spring, rise, DEEP, kind, h.body, h.inside, ring, age=0, steps=steps), under_eave(m, h)
        _piers(m, h, between(h.w, gaps), spring, raw)
        for a, b in gaps if key else ():
            keystone(m, (a + b) / 2, spring + (rise or (b - a) / 2), tint=h.trim)
    crossing(m, h, **(cross or {}))
    overhead(m, h)


def under_eave(m, h):
    """What runs down such a front where no moulding does it (see rows_house.string): from the edge of a gallery's floor."""
    if h.upper != "flush":
        band(m, "streaks", 0, h.w, DECK - .28, .62, h.age)


def _piers(m, h, places, spring, raw):
    for a, b in places:
        if raw == "cut":
            rusticated(m, h, a, b, spring)
        elif raw:
            rough(m, a, b, spring, raw, h)
        else:
            pier(m, a, b, WALK, spring, DEEP, h.body, h.trim, age=h.age)


def rough(m, x0, x1, spring, stuff, h, high=.36):
    """A pier of rough blocks without render: three courses that stand proud and recede by turns, and a slab where the arches spring. 170 triangles."""
    box(m, stuff, (x0, 0, WALK), (x1, DEEP, spring - .16), bevel=0, cut=.7, hide="tb")          # no bevel: a softened corner has no bricks on it
    box(m, stuff, (x0 - .05, -.05, WALK), (x1 + .05, DEEP + .05, WALK + high), bevel=0, hide="b")
    box(m, "stone", (x0 - .05, -.05, spring - .17), (x1 + .05, DEEP + .05, spring), bevel=.02, cut=.9, tint=h.trim)
    for a, b, y in ((x0 - .05, x1 + .05, -.05),):
        band(m, "splash", a, b, WALK, high, .8, y), stain(m, "moss", (a + b) / 2, WALK + .5, x1 - x0, .5, .7, y)
    band(m, "splash", x0, x1, WALK + high, .7, .6)


def rusticated(m, h, x0, x1, top, high=.44):
    """A square pier of cut blocks, its foot and its four faces. 160 triangles."""
    box(m, "stone", (x0 + .004, .004, WALK), (x1 - .004, DEEP - .004, top), bevel=0, cut=1.2, hide="tb", tint=h.trim)          # what the joints at its corners show
    rustic(m, x0, x1, WALK + .3, top, high=high, long=1.2, out=.02, tint=h.trim, age=h.age)
    with m.at(x0 + x1, DEEP, turn=180):
        rustic(m, x0, x1, WALK + .3, top, high=high, long=1.2, out=.02, tint=h.trim, age=h.age)
    for x, a, b in ((x0, DEEP, 0), (x1, 0, DEEP)):
        with m.along((x, a), (x, b)):
            rustic(m, .006, DEEP - .006, WALK + .3, top, high=high, long=1.2, out=.016, tint=h.trim, age=h.age)
    moulding(m, [(x0, 0), (x1, 0), (x1, DEEP), (x0, DEEP)], "foot", WALK, .3, .045, True, tint=h.trim, joint=0, steps=1)


def colonnade(m, h, pairs=2, r=.17, gap=.6, end=.66, z=3.02, style="tuscan", frieze=None):
    """A straight beam of stone on pairs of columns between two heavy piers: what a bank stands on."""
    with street(m, h.face), m.at(-h.half):
        for a, b in ((0, end), (h.w - end, h.w)):
            rusticated(m, h, a, b, z)
        for k in range(pairs):
            x = end + (h.w - 2 * end) * (k + 1) / (pairs + 1)
            box(m, "stone", (x - gap / 2 - 1.7 * r, DEEP / 2 - 1.5 * r, WALK), (x + gap / 2 + 1.7 * r, DEEP / 2 + 1.5 * r, WALK + .34), bevel=.016, hide="b", tint=h.trim)
            for s in (-1, 1):
                column(m, x + s * gap / 2, DEEP / 2, WALK + .34, z, style, r, tint=h.trim, plain=True, seg=14)
        entablature(m, h, z, frieze)
    lintels(m, h, z + .1, tint=h.inside, back=DEEP - .02)
    overhead(m, h)


def entablature(m, h, z, frieze=None):
    """What columns carry: a stepped beam, a plain band that has room for a name, and the cornice that the rooms stand on."""
    mid = z + .3
    box(m, "stone", (0, 0, z), (h.w, DEEP, mid), bevel=.012, cut=1.2, hide="t", tint=h.trim)          # its ends too: the walk next door may be lower or open
    box(m, "stone", (0, -.03, z + .15), (h.w, .01, mid), bevel=.008, cut=2., hide="f", tint=h.trim)
    box(m, "stucco", (0, .004, mid - .02), (h.w, DEEP - .004, DECK), bevel=0, cut=1.2, hide="tb", tint=frieze or h.body)          # down into the beam, whose edges are chamfered
    moulding(m, (0, h.w), "string", mid - .03, .09, .07, tint=h.trim, joint=0, steps=1)
    band(m, "streaks", 0, h.w, DECK - .1, .5, h.age)


def columned(m, h, shares=(1, 1, 1, 1, 1), r=.15, end=.45, spring=2.28, rise=None, style="tuscan", band_=(.1, .025, "stone"), foot=.0, cross=None):
    """Arches that spring from slender columns, as in the courtyards that the first settlers had left behind."""
    gaps = bays(h.w, shares, .36, end)
    with street(m, h.face), m.at(-h.half):
        arches(m, h.w, DECK, gaps, spring, rise, DEEP, Arch, h.body, h.inside, (*band_, h.trim) if band_ else None, age=0, steps=14), under_eave(m, h)
        places = between(h.w, gaps)
        for a, b in (places[0], places[-1]):
            pier(m, a, b, WALK, spring, DEEP, h.body, h.trim, age=h.age)
        for a, b in places[1:-1]:
            x = (a + b) / 2
            box(m, "stone", (x - .19, DEEP / 2 - .22, spring - .1), (x + .19, DEEP / 2 + .22, spring + .003), bevel=.014, tint=h.trim)
            box(m, "stone", (x - .2, DEEP / 2 - .2, WALK - .01), (x + .2, DEEP / 2 + .2, WALK + .12 + foot), bevel=.014, hide="b", tint=h.trim)
            (wound if style == "twisted" else column)(m, x, DEEP / 2, WALK + .12 + foot, spring - .1, style, r, tint=h.trim, plain=True, seg=12)
    crossing(m, h, **(cross or {}))
    overhead(m, h)


def wound(m, x, y, z0, z1, style, r, tint, every=1.1, strands=3, seg=12, **how):
    """A twisted column: three strands of stone that wind round a plain one with leaves at its head. 620 triangles. The shaft of the shared one has six sides, and
    from the walk one counts them."""
    column(m, x, y, z0, z1, "leafy", r, tint=tint, seg=seg, **how)
    low, high = z0 + 1.02 * r, z1 - (CROWN["leafy"] - .1) * r
    n = round((high - low) / every * 12)
    t, a = np.linspace(0, 1, n + 1), np.arange(seg + 1) * 2 * math.pi / seg
    swell = 1 - .16 * np.clip((t - .3) / .7, 0, 1) ** 1.5          # as the plain shaft inside it
    proud = r * swell[:, None] * (1.07 + .1 * np.clip(6 * np.minimum(t, 1 - t), 0, 1)[:, None] * np.cos(strands * a)[None])
    turned_ = a[None] + (t * (high - low) / every * 2 * math.pi)[:, None]
    m.grid("stone", np.stack([x + proud * np.cos(turned_), y + proud * np.sin(turned_), np.broadcast_to((low + (high - low) * t)[:, None], proud.shape)], -1), None, None, tint=tint)


# of timber -------------------------------------------------------------------------------------------------------------------------

def framed(m, h, z, y, high=.24, wide=.16, tint=None, stuff="gloss", back=WALL):
    """A beam along the street at y whose underside is at z, and one from it to the house at each end."""
    look, half = dict(bevel=.01, cut=2., tint=tint or h.trim), h.half - .03
    beam(m, stuff, (-half, y, z + high / 2), (half, y, z + high / 2), wide, high, **look)
    for s in (-1, 1):
        beam(m, stuff, (s * (half - wide / 2), back, z + high / 2), (s * (half - wide / 2), y - wide / 2 + .02, z + high / 2), wide, high, end="none", **look)


def timber(m, h, xs=(-.97, -.5, 0, .5, .97), z=3.1, style="chamfer", wide=.17, reach=.5, kind="curve", drop=0., odd=(), block=.28, stuff="coral"):
    """Posts on blocks of stone under a beam, a sawn bracket on each side of every post. xs are shares of half the house. odd: the posts that were put in
    after the others had rotted, of raw timber, and a little shorter than they should be."""
    y = h.face - .16
    for k, share in enumerate(xs):
        x, raw = share * (h.half - .1), k in odd
        box(m, stuff, (x - .17, y - .17, WALK - .02), (x + .17, y + .17, WALK + block), bevel=.02, hide="b")
        if raw:
            beam(m, "bare", (x, y, WALK + block), (x + .03, y, z), .15, .15, up=(0, 1, 0), bevel=.008)
            box(m, "bare", (x - .2, y - .09, z - .07), (x + .24, y + .09, z), bevel=.006)
            continue
        if style == "turned":
            turned(m, x, y, WALK + block, z, wide + .02, h.trim)
        else:
            post(m, x, y, WALK + block, z, style, wide, h.trim)
        for way in (-1, 1):
            if reach and abs(x + way * .6) < h.half:
                bracket(m, x + way * wide / 2, y, z, (way, 0), reach, kind, h.brackets, .045)
    framed(m, h, z, y)
    if h.over != "none":
        overhead(m, h, h.face - .05, h.half - .03)
    if drop:
        laced(m, (h.half - .03, y + .09), (-h.half + .03, y + .09), z + .2, drop, h.brackets, .14)


def laced(m, a, b, z, high=.3, tint="white", wide=.12, thick=.014):
    """Boards side by side under a beam from a to b, each sawn to a point, short and long in turn. parts.arcades.valance has no edges, and one sees them from
    below. 12 triangles a board."""
    n = max(1, round(math.dist(a, b) / wide))
    step, k = math.dist(a, b) / n, np.arange(n)
    foot = high * np.where(k % 2, 1., .8) + m.dice.normal(0, .004, n)
    line = np.stack([np.stack([(k + .5 + p / 2) * step, 0 * k, -q * foot], -1) for p, q in ((-1, 0), (-1, .7), (0, 1), (1, .7), (1, 0))], 1)
    front, back = line - (0, thick / 2, 0), line + (0, thick / 2, 0)
    tone = light(tint) * (1 + m.dice.normal(0, .04, (n, 1, 1))) * np.ones((1, 5, 1))
    fan = (k[:, None, None] * 5 + np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4)])).reshape(-1, 3)
    with m.along(a, b, z):
        for ring, way in ((front, -1), (back[:, ::-1], 1)):
            m.put("gloss", ring.reshape(-1, 3), fan, np.tile((0, way, 0), (n * 5, 1)), tint=tone.reshape(-1, 3))
        for p, q in ((1, 2), (2, 3)):          # what one sees of them from below
            m.quads("gloss", np.stack([back[:, p], back[:, q], front[:, q], front[:, p]], 1), tint=tone[:, :4].reshape(-1, 3))
        for j, p, q in ((0, 0, 1), (n - 1, 3, 4))[:1 + n % 2]:          # and at the ends of the row, where one of these doesn't close it
            m.quads("gloss", [[back[j, p], back[j, q], front[j, q], front[j, p]]], tint=tone[j, :4])
        for p, q in ((0, 1), (3, 4)):          # and the edges of every other one, which comes down lower than those beside it
            m.quads("gloss", np.stack([back[1::2, p], back[1::2, q], front[1::2, q], front[1::2, p]], 1), tint=tone[1::2, :4].reshape(-1, 3))


def rafters(m, h, y0, z0, y1, z1, gap=.62, tint=None):
    """Rafters under a roof over the walk, from the wall at y0 down to the street, and the boards that lie on them. 10 triangles a rafter."""
    half, n = h.half - .03, max(2, round(h.w / gap))
    for k in range(n + 1):
        x = -half + .04 + (2 * half - .08) * k / n
        beam(m, "paint", (x, y0, z0 - .06), (x, y1, z1 - .06), .06, .12, bevel=0, cut=9., hide="t", tint=tint or h.sky, vary=.05)
    at = lambda t: (y0 + (y1 - y0) * t, z0 + (z1 - z0) * t)
    for k in range(11):          # boards, seen from below only
        p, q = at(k / 11), at((k + 1) / 11)
        m.quads("paint", [[(-h.half, *p), (h.half, *p), (h.half, *q), (-h.half, *q)][::-1]], tint=tint or h.sky, vary=.06)


# of steel and concrete ---------------------------------------------------------------------------------------------------------------

def canopied(m, h, xs=(-.94, -.33, .33, .94), z=3.05, out=.0, thick=.2, lean=.12, tint="white", lamps=6, legs="taper", burning=None):
    """A thin slab of concrete over the walk on a few slender legs: the newest thing in 1961. burning: the numbers of the lamps that still do, all without."""
    y, edge = h.face - .5, h.face + out
    for share in xs:
        LEGS[legs](m, share * (h.half - .12), y, z, lean, h)
    box(m, "concrete", (-h.half + .01, WALL - .02, z), (h.half - .01, edge + .006, z + thick), bevel=.02, cut=1.1, hide="k", tint=tint)
    beam(m, "steel", (-h.half + .01, edge + .01, z + thick - .02), (h.half - .01, edge + .01, z + thick - .02), .012, .07, bevel=0, cut=3., tint="silver")
    m.quads("stucco", [[(x + .05, WALL - .002, z - .03), (x, WALL - .002, z - .03), (x, WALL - .002, z + thick + .03), (x + .05, WALL - .002, z + thick + .03)]
                       for x in (-h.half, h.half - .05)], tint=h.body)          # the wall goes on behind its two ends
    for k in range(lamps):          # lights let into its underside
        x = -h.half + h.w * (k + .5) / lamps
        lit = burning is None or k in burning
        rod(m, "lamp" if lit else "gloss", (x, WALL + 1.15, z + .01), (x, WALL + 1.15, z - .012), .11, 10, tint="white" if lit else "#5d5d55")
    with street(m, edge):
        band(m, "streaks", -h.half, h.half, z + thick, thick * .95, .8, -.004)


def _taper(m, x, y, z, lean, h):
    """A leg that is slender at the foot and broad at the top."""
    box(m, "concrete", (x - .16, y - .16, WALK - .02), (x + .16, y + .16, WALK + .06), bevel=.01, hide="b", tint="grey")
    beam(m, "concrete", (x, y + lean, WALK + .05), (x, y, z), .15, .15, up=(0, 1, 0), bevel=.02, taper=1.9, tint=h.posts)


def _vee(m, x, y, z, lean, h):
    """Two steel pipes that meet in one foot."""
    box(m, "concrete", (x - .17, y - .17, WALK - .02), (x + .17, y + .17, WALK + .1), bevel=.012, hide="b", tint="grey")
    for s in (-1, 1):
        rod(m, "steel", (x + s * .03, y, WALK + .09), (x + s * .52, y, z), .035, 8, end="none", tint=h.posts)


def _pipe(m, x, y, z, lean, h):
    """A steel pipe, sleeved with little tiles as high as a hand reaches."""
    rod(m, "steel", (x, y, WALK), (x, y, z), .05, 10, end="none", tint="silver"), rod(m, "tiles", (x, y, WALK), (x, y, WALK + 1.15), .1, 12, tint=h.posts)


def _trumpet(m, x, y, z, lean, h):
    """A round one that opens into the slab."""
    from .rows_halls import trumpet
    trumpet(m, x, y + .05, z, WALK, h.posts)


LEGS = dict(taper=_taper, vee=_vee, pipe=_pipe, trumpet=_trumpet)


def streamlined(m, h, shares=(1, 1, 1), wide=.62, end=.6, z=2.9, flutes=5):
    """Square openings between piers with rounded edges, with grooves round them: 1938, when everything was to look like an ocean liner."""
    gaps = bays(h.w, shares, wide, end)
    with street(m, h.face), m.at(-h.half):
        for a, b in between(h.w, gaps):
            slick(m, h, max(a, 0), min(b, h.w), z, flutes)
        box(m, "stucco", (0, 0, z), (h.w, DEEP, DECK), bevel=.012, cut=1., hide="t", tint=h.body)
        band(m, "streaks", 0, h.w, DECK, .8, h.age)
    lintels(m, h, z + .06, tint=h.body, back=DEEP - .02)
    overhead(m, h)


def soft(m, stuff, lo, hi, r=.1, steps=3, cut=.9, top=False, **look):
    """A block with round upright edges, all four sides of it. The bevel of a box smears its picture up those edges, which shows from .02 on."""
    z0, z1 = lo[2], hi[2]
    line, way = _softened(lo, hi, r, steps)
    if top:
        floor(m, stuff, line, z1, **look)
    line, way = (np.concatenate([v, v[:1]]) for v in (line, way))
    run, zs = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]), lines(z0, z1, cut)
    net, slide = np.array([[(x, y, z) for x, y in line] for z in zs]), m.dice.uniform(0, 5, 2)
    m.grid(stuff, net, np.tile(np.column_stack([way, 0 * way[:, 0]]), (len(zs), 1)), np.array([(s, z) for z in zs for s in run]) + slide, **look)


def _softened(lo, hi, r, steps):
    """The outline of such a block as seen from above, and which way it faces at each of its points."""
    (a, y0, _), (b, y1, _) = lo, hi
    corners, turn = ((b - r, y0 + r, -90), (b - r, y1 - r, 0), (a + r, y1 - r, 90), (a + r, y0 + r, 180)), np.radians(np.linspace(0, 90, steps + 1))
    way = np.array([(math.cos(math.radians(s) + t), math.sin(math.radians(s) + t)) for _, _, s in corners for t in turn])
    return np.repeat([(x, y) for x, y, _ in corners], steps + 1, 0) + way * r, way


def slick(m, h, a, b, top, flutes):
    """A pier with soft edges and raised bands round its upper part."""
    soft(m, "stucco", (a, 0, WALK), (b, DEEP, top + .02), tint=h.body)
    soft(m, "tiles", (a - .012, -.012, WALK), (b + .012, DEEP + .012, WALK + .62), .11, top=True, tint=h.accent)
    for k in range(flutes):
        box(m, "stucco", (a - .03, -.03, top - .2 - .13 * k), (b + .03, DEEP + .03, top - .13 - .13 * k), bevel=.02, tint=h.trim)
    with m.at():
        patches(m, "spall", a + .1, b - .1, WALK + .62, WALK + 1.6, .5 * h.age, low=.4 * h.age), band(m, "splash", a + .11, b - .11, WALK, .6, .6, -.012)


ARCADES = dict(arched=arched, colonnade=colonnade, columned=columned, timber=timber, canopied=canopied, streamlined=streamlined)


def arcade(m, h):
    from . import rows_deco, rows_grand, rows_shells, rows_site
    (ARCADES.get(h.arcade) or next(getattr(f, h.arcade) for f in (rows_grand, rows_deco, rows_shells, rows_site) if hasattr(f, h.arcade)))(m, h, **h.arcadehow)

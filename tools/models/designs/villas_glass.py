"""Glass walls, slabs and screens for the two modern villas of Islas del Sol. All but slab and disc are drawn in a wall's own frame: x along, z up, outside is -y."""
import math

import numpy as np

from parts.modern import bars, sash
from parts.mouldings import blocks
from parts.walls import reveals
from shop.colour import tint as light
from shop.outline import circle
from shop.solids import floor, lathe, rod, sweep

from .villas_rooms import look, rooms
from .villas_shell import FLOOR

INK = "#24272b"


def glass_wall(m, x0, x1, z0, z1, count, plan, y=.12, tint=INK, cross=(), storey=None, wide=.05, curtains=(), linen="#e9e4d8", jambs="", jamb="white", handle=True):
    """Count sheets of glass between thin frames, looking into the rooms of plan (see villas_rooms.rooms). storey is the floor and the ceiling in there, where the glass doesn't
    reach from one to the other. curtains hang from one place to another, both counted in sheets. jambs are the sides, l or r, where it meets a wall whose thickness shows,
    three centimetres on, in the paint jamb. 35 triangles a sheet."""
    lights, edges = sash(m, x0, z0, x1, z1, y - .07, "steel", tint, count, wide, .08, cross), np.linspace(x0, x1, count + 1)
    if jambs:
        sides = dict(l=(x0 - .029, 0, y), r=(x1 + .029, y, 0))                 # without the backs that reveals gives them: those would lie in the face of the wall next door
        m.quads("stucco", [[(x, near, z0), (x, far, z0), (x, far, z1), (x, near, z1)] for x, near, far in (sides[s] for s in jambs)], tint=jamb)
        m.quads("steel", [[(a, y - .01, z0), (b, y - .01, z0), (b, y - .01, z1), (a, y - .01, z1)] for a, b in ((x0 - .029, x0),) * ("l" in jambs) + ((x1, x1 + .029),) * ("r" in jambs)], tint=tint)
    look(m, lights, rooms(m, plan, edges, *(storey or (z0, z1))), y - .03, len(cross) + 1)
    for a, b in np.interp(curtains, np.arange(count + 1), edges):
        folds(m, a + .03, b - .03, z0 + .05, z1 - .06, y - .036, linen)
    if handle:                                                   # on the sheet that slides
        x = edges[count // 2] + wide / 2 + .03
        m.quads("steel", [[(x, y - .1, z0 + .9), (x + .03, y - .1, z0 + .9), (x + .03, y - .1, z0 + 1.35), (x, y - .1, z0 + 1.35)]], tint="silver")


def low_window(m, x, z, w, h, count, plan, storey, tint=INK, sill="white", deep=.24):
    """A long low window in a wall's frame, set back behind a sill that throws off water: w by h from x on, its foot at z. 30 triangles a sheet and 60 over."""
    reveals(m, [(x, z, x + w, z + h)], deep, "stucco", sill, sides="lrt")
    sweep(m, "stone", [(-deep, -.07), (.07, -.07), (.07, -.045), (.09, -.045), (.09, -.01), (-deep, .035)], [(x - .06, 0, z), (x + w + .06, 0, z)], tint=sill, cut=3.)
    glass_wall(m, x, x + w, z + .03, z + h, count, plan, deep - .03, tint, storey=storey, wide=.055, handle=False)


def folds(m, a, b, z0, z1, y, tint="#e9e4d8", each=.085):
    """A curtain from a to b seen through the glass, both its edges lying against that; drawn aside it hangs in close folds, drawn right across in wider ones. 2 triangles a fold."""
    count = 2 * max(2, round((b - a) / (each if b - a < 1 else 1.6 * each) / 2))
    xs, deep = np.linspace(a, b, count + 1), np.where(np.arange(count + 1) % 2, .022, .0)
    at = lambda z: np.column_stack([xs, y - deep, np.full(count + 1, z)])
    shade = np.repeat(np.where(np.arange(count) % 2, .72, .82), 4)[:, None]
    m.quads("stucco", np.stack([at(z0)[:-1], at(z0)[1:], at(z1)[1:], at(z1)[:-1]], 1), tint=shade * light(tint))


def slab(m, ring, z, thick=.3, tint="white", under="teak", under_tint=None, top=None, top_tint=None, drip="silver", holes=()):
    """A flat roof or floor that reaches out over the glass, its top at z: ring is its outline, counter-clockwise from the front right corner. A metal strip along its
    upper edge throws off the rain. 20 triangles a side."""
    low = z - thick
    sweep(m, "stucco", [(-.3, 0), (-.03, 0), (-.03, .03), (0, .03), (0, thick)], [(x, y, low) for x, y in ring], closed=True, ring_closed=False, cut=3., limit=30, tint=tint)
    sweep(m, "steel", [(0, thick - .07), (.014, thick - .07), (.014, thick + .012), (-.12, thick + .012), (-.12, thick - .02)], [(x, y, low) for x, y in ring], closed=True, ring_closed=False, cut=9., limit=30, tint=drip)
    flat = [tuple(p) for p in ring]
    floor(m, under, _inner(flat, .29), low + .002, holes, cut=2.5, flip=True, tint=under_tint)
    if top:
        floor(m, top, _inner(flat, .11), z + .004, holes, cut=2., tint=top_tint)


def _inner(ring, by):
    """A rectangle's corners moved in by so much."""
    xs, ys = [x for x, _ in ring], [y for _, y in ring]
    return [(max(xs) - by, max(ys) - by), (min(xs) + by, max(ys) - by), (min(xs) + by, min(ys) + by), (max(xs) - by, min(ys) + by)]


def grained(m, stuff, lo, hi, faces="klr", tint=None, vary=.07):
    """Upright timbers from corners lo to corners hi, like mouldings.blocks, but with the grain running up them: teak has it along its u. 2 triangles a face."""
    (x0, y0, z0), (x1, y1, z1) = np.asarray(lo, float).reshape(-1, 3).T, np.asarray(hi, float).reshape(-1, 3).T
    at = dict(k=((x0, y0), (x1, y0)), f=((x1, y1), (x0, y1)), l=((x0, y1), (x0, y0)), r=((x1, y0), (x1, y1)))
    q = np.concatenate([np.stack([np.stack(c, -1) for c in ((*a, z0), (*b, z0), (*b, z1), (*a, z1))], 1) for a, b in (at[f] for f in faces)])
    slide = m.dice.uniform(0, 5, (len(q), 1))
    across = np.linalg.norm(q[:, 1, :2] - q[:, 0, :2], axis=1)[:, None] * np.array([[0, 1, 1, 0]])
    m.quads(stuff, q, np.stack([q[..., 2] + slide, across + slide], -1), tint=tint, vary=vary)


def jointed(m, x0, y0, x1, y1, z=FLOOR, holes=(), step=(1.25, .85), tint="#ebe6db", joint="#8f897d", stuff="stone", bare=False, wide=.012):
    """A floor of large sawn slabs: one sheet, dark lines where they meet, and here and there a slab from another bed. holes are (x0, y0, x1, y1). bare leaves the sheet to somebody
    else, wide is the joint: a broad green one is grass. 4 triangles a slab."""
    if not bare:
        floor(m, stuff, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, holes, cut=2., tint=tint)
    xs, ys = (np.linspace(a, b, max(1, round((b - a) / s)) + 1) for a, b, s in ((x0, x1, step[0]), (y0, y1, step[1])))
    a, b, c, d = (q.ravel() for q in (*np.meshgrid(xs[:-1], ys[:-1]), *np.meshgrid(xs[1:], ys[1:])))
    odd = m.dice.uniform(0, 1, len(a)) < .16
    laid_flat(m, stuff, clear_of(np.column_stack([a, b, c, d])[odd], holes), z + .002, tint=tint, vary=.1)
    lines = np.concatenate([np.column_stack([a - wide / 2, b, a + wide / 2, d])[a > x0], np.column_stack([a, b - wide / 2, c, b + wide / 2])[b > y0]])
    laid_flat(m, stuff, clear_of(lines, holes), z + .004, tint=joint)


def clear_of(r, holes):
    """Those rectangles (x0, y0, x1, y1) that touch no hole."""
    for h in holes:
        r = r[~((r[:, 0] < h[2]) & (r[:, 2] > h[0]) & (r[:, 1] < h[3]) & (r[:, 3] > h[1]))]
    return r


def laid_flat(m, stuff, r, z, **look):
    """Rectangles lying at the height z."""
    (a, b, c, d), h = r.T, np.full(len(r), z)
    m.quads(stuff, np.stack([np.stack(p, -1) for p in ((a, b, h), (c, b, h), (c, d, h), (a, d, h))], 1), **look)


def battens(m, x0, x1, z0, z1, gap=.13, w=.045, deep=.09, y=-.1, tint=None, stuff="teak", back=None, rails=True):
    """A screen of upright timbers, their faces at y. back is the paint of what one sees between them if they stand against a wall. 10 triangles each."""
    xs, deep = np.linspace(x0, x1 - w, max(2, round((x1 - x0) / gap)) + 1), -y - .004 if back else deep
    low, top = np.array([(x, y, z0) for x in xs]), np.array([(x + w, y + deep, z1) for x in xs])
    if back:
        grained(m, stuff, low, top, "klr", tint), m.quads("stucco", [[(x0, -.004, z0), (x1, -.004, z0), (x1, -.004, z1), (x0, -.004, z1)]], tint=back)
        return
    grained(m, stuff, low, top, "klrf", tint), blocks(m, stuff, low + (0, 0, z1 - z0 - .1), top, "t", tint)
    if rails:
        zs = (z0 + .12, z1 - .17)
        blocks(m, "steel", [(x0 + .01, y + deep, z) for z in zs], [(x1 - .01, y + deep + .03, z + .05) for z in zs], "kftblr", INK)


def louvres(m, x0, x1, z0, z1, gap=.16, deep=.14, y=-.2, tint=None, stuff="teak", lean=.05):
    """Level boards set at a slant before a window, on two posts. 8 triangles each."""
    zs = np.linspace(z0, z1, max(2, round((z1 - z0) / gap)) + 1)
    m.quads(stuff, [q for z in zs for q in ([(x0, y, z), (x1, y, z), (x1, y + deep, z + lean), (x0, y + deep, z + lean)], [(x1, y, z - .025), (x0, y, z - .025), (x0, y + deep, z + lean - .025), (x1, y + deep, z + lean - .025)],
                                            [(x0, y, z - .025), (x1, y, z - .025), (x1, y, z), (x0, y, z)])], tint=tint, vary=.06)
    bars(m, "steel", [(x, z0 - .06, x + .05, z1 + .1) for x in (x0 + .1, (x0 + x1) / 2, x1 - .15)], y + deep, y + deep + .05, tint=INK)


def downlights(m, spots, tint="#ffe6bd", r=.07):
    """Small round lamps let into a ceiling: (x, y, z of the ceiling). 20 triangles each."""
    for x, y, z in spots:
        disc(m, "steel", x, y, z - .006, r * 1.5, "silver", down=True), disc(m, "lamp", x, y, z - .012, r, tint, down=True)


def disc(m, stuff, x, y, z, r, tint, down=False, seg=10):
    ring = [(x + a, y + b, z) for a, b in circle(r, seg)]
    m.put(stuff, ring, [(0, k + 1, k) if down else (0, k, k + 1) for k in range(1, seg - 1)], tint=tint)


def bollard(m, x, y, high=.55, tint=INK):
    """A low path light: a dark post with a lit slot under its cap. 30 triangles."""
    blocks(m, "steel", [(x - .06, y - .06, FLOOR), (x - .06, y - .06, FLOOR + high)], [(x + .06, y + .06, FLOOR + high - .12), (x + .06, y + .06, FLOOR + high + .05)], "klrftb", tint)
    blocks(m, "lamp", [(x - .045, y - .045, FLOOR + high - .12)], [(x + .045, y + .045, FLOOR + high)], "klrf", "#ffe2ae")


def basin(m, x0, y0, x1, y1, water=.2, bed="#4a4a44", wet="#55766c", z=FLOOR, edge=None):
    """A shallow pond let into the floor, whose level is z: dark pebbles under still water. 40 triangles."""
    low = z - water - .07
    m.quads("stone", [[(a, b, low), (c, d, low), (c, d, z), (a, b, z)] for a, b, c, d in ((x0, y0, x0, y1), (x0, y1, x1, y1), (x1, y1, x1, y0), (x1, y0, x0, y0))], tint=edge or "#5a5a55")
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    floor(m, "gravel", ring, low, cut=2., tint=bed), floor(m, "water", ring, z - .07, cut=2., tint=wet)


def fire_bowl(m, x, y, z=FLOOR, r=.55, tint="#55534f"):
    """A broad concrete bowl with a fire of driftwood in it. 260 triangles."""
    lathe(m, "stone", [(0, 0), (r * .5, 0), (r * .55, .08), (r * .98, .36), (r, .42), (r * .9, .42), (r * .82, .34), (0, .3)], x, y, z, 16, limit=40, tint=tint)
    embers(m, x, y, z + .32, r * .62)


def embers(m, x, y, z, r=.34):
    """Charred wood laid like a star over its own glow, with a few thin tongues of fire between: by day a fire is mostly smoke and ash, and at night it lights the seats. 170 triangles."""
    lathe(m, "stone", [(r * 1.25, 0), (r * .9, .035), (0, .04)], x, y, z, 12, limit=50, tint="#7d7972")
    lathe(m, "lamp", [(r * .55, .036), (r * .3, .075), (0, .09)], x, y, z, 9, limit=60, tint="#ff7026")
    for k in range(5):
        a = math.radians(72 * k + m.rnd(-14, 14))
        rod(m, "varnish", (x + r * 1.15 * math.cos(a), y + r * 1.15 * math.sin(a), z + .05), (x - .05 * math.cos(a), y - .05 * math.sin(a), z + .2 + .02 * k), .036, 6, taper=.8, tint="#2b2420")
    for k in range(4):
        a, h = math.radians(90 * k + 30), m.rnd(.16, .3)
        net = [[(s * w, lean * h * .25, h * t) for s in (-.5, .5)] for t, w, lean in ((0, .05, 0), (.3, .1, .1), (.65, .06, .5), (1., .004, 1.))]
        with m.at(x + .09 * math.cos(a), y + .09 * math.sin(a), z + .1, turn=m.rnd(0, 180)):
            m.grid("gloss", np.array(net), tint="#ff7a1c"), m.grid("gloss", np.array(net)[:, ::-1], tint="#ff7a1c")

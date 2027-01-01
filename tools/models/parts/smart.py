"""The front doors and halls of smart buildings: a revolving door, glass doors and glass walls one sees through, stone hung in slabs, coffered ceilings, walls of glass blocks,
round windows. For hotels, casinos, banks, the airport, the parliament.

What belongs to a wall is drawn in its own frame (x along, z up, outside is -y); a revolving door stands on the ground, its way through along y. Windows and glass
blocks take their colour from rooms.glazed() too.
"""
import numpy as np

from shop.colour import tint as light
from shop.outline import circle, lines, oblong
from shop.solids import distinct, floor, lathe, panel, tube

from .lamps import downlights
from .modern import bars
from .rooms import cell, glazed, lot, one_room, pane
from .shopfront import beside
from .walls import reveals, slab
from .wear import free

CLEAR = (.58, .68, .66)                      # what a clear pane takes from the light


def sheet(m, corners, glass=CLEAR, fade=.24):
    """Clear glass one sees through from both sides: one pane of four corners, or many. 4 triangles each."""
    q = np.asarray(corners, float).reshape(-1, 4, 3)
    m.quads("glass", np.concatenate([q, q[:, ::-1]]), tint=glass, fade=fade)


# doors and glass walls ----------------------------------------------------------------------------------------

def revolving(m, x=0., y=0., z=0., turn=0., r=1.12, h=2.3, wings=28., metal="brass", tint="gold", cap=.42, glass=CLEAR, top=True, lights=True, plain=False):
    """A revolving door, its way through along y: two curved glass sides, four wings about a post, a round head with lamps in it. 870 triangles, plain 440.

    r is its half width, wings how many degrees they have turned, cap how high its head is. top=False leaves out the lid, which nobody sees under a canopy."""
    steps, seg = (4, 16) if plain else (6, 28)
    with m.at(x, y, z, turn):
        for side in (0, 180):
            _round_side(m, r, h, side, metal, tint, glass, steps)
        for k in range(4):
            with m.at(turn=wings + 90 * k):
                _wing(m, r - .05, h, metal, tint, glass, plain)
        lathe(m, metal, [(.035, 0), (.035, h)], seg=8, tint=tint)
        lathe(m, metal, [(r + .05, h), (r + .06, h + cap)], seg=seg, limit=30, tint=tint)
        if top:
            lathe(m, metal, [(r + .06, h + cap), (0, h + cap + .03)], seg=seg, tint=tint)
        lathe(m, "smooth", [(0, h - .002), (r + .05, h)], seg=seg, tint="chalk"), lathe(m, "rubber", [(r - .02, .008), (0, .01)], seg=seg, tint="#4a4a4a")
        downlights(m, [(s * r * .5, 0, h - .004) for s in (-1, 1)], tint=tint, lights=lights)


def _round_side(m, r, h, side, metal, tint, glass, steps):
    """One of the two curved glass sides of a revolving door, with its rails and the posts at its ends."""
    t = np.radians(side + np.linspace(-44, 44, steps + 1))
    p = np.stack([np.cos(t) * r, np.sin(t) * r], -1)
    sheet(m, [[(*a, .1), (*b, .1), (*b, h - .06), (*a, h - .06)] for a, b in zip(p, p[1:])], glass)
    _hoop(m, metal, p, 0, .1, tint), _hoop(m, metal, p, h, h - .06, tint)
    for end in (p[0], p[-1]):
        lathe(m, metal, [(.034, 0), (.034, h)], *end, seg=steps + 2, tint=tint)


def _hoop(m, stuff, p, low, top, tint, half=.03):
    """The foot or head rail of curved glass, seen from both sides, with the edge that looks up or down into the door: the one at top."""
    way = p / np.linalg.norm(p, axis=1)[:, None]
    near, far = (np.stack([np.column_stack([p + way * s, np.full(len(p), v)]) for v in sorted((low, top))]) for s in (-half, half))
    edge = np.stack([np.column_stack([p + way * s, np.full(len(p), top)]) for s in ((half, -half) if top > low else (-half, half))])
    for net in (far, near[:, ::-1], edge):
        m.grid(stuff, net, tint=tint)


def _wing(m, r, h, metal, tint, glass, plain):
    """One leaf of a revolving door, from its post out along x, a bar on each side to push."""
    bars(m, metal, [(.03, .02, r, .24), (.03, h - .1, r, h - .02)], -.02, .02, back=True, tint=tint)
    bars(m, metal, [(r - .05, .24, r, h - .1)], -.02, .02, "tb", back=True, tint=tint)
    sheet(m, [(.03, 0, .24), (r - .05, 0, .24), (r - .05, 0, h - .1), (.03, 0, h - .1)], glass)
    for s in () if plain else (-1, 1):
        tube(m, metal, [(r * .35, s * .003, 1.05), (r * .35, s * .07, 1.05), (r * .85, s * .07, 1.05), (r * .85, s * .003, 1.05)], .012, 5, tint=tint)          # one sees their ends through the glass


def glassdoors(m, x=0., y=0., z=0., turn=0., w=1.9, h=2.4, leaves=2, ajar=0., metal="steel", tint="charcoal", pull="silver", glass=CLEAR, deep=.06, frame=0., plain=False):
    """Glass doors one sees through, about the middle of their foot: stiles, rails, a kick plate, long handles. 116 triangles a leaf, plain 64.

    ajar opens them inwards by so many degrees, frame sets them in a metal frame so wide (36 triangles). They fit the gap of glassfront()."""
    wide = w / leaves
    with m.at(x, y, z, turn):
        for k in range(leaves):
            side = 1 if k == 0 else -1
            with m.at((k - leaves / 2 + (side < 0)) * wide, turn=ajar * side):
                a, b = (.006, wide - .006) if side > 0 else (-wide + .006, -.006)
                bars(m, metal, [(a, .01, b, .22), (a, h - .09, b, h - .01)], -deep / 2, deep / 2, back=True, tint=tint)
                bars(m, metal, [(a, .22, a + .07, h - .09), (b - .07, .22, b, h - .09)], -deep / 2, deep / 2, "tb", back=True, tint=tint)
                sheet(m, [(a + .07, 0, .22), (b - .07, 0, .22), (b - .07, 0, h - .09), (a + .07, 0, h - .09)], glass)
                _pull(m, b - .035 if side > 0 else a + .035, deep / 2, pull, plain)
        if frame:
            bars(m, metal, [(-w / 2 - frame, 0, -w / 2, h + frame), (w / 2, 0, w / 2 + frame, h + frame), (-w / 2, h, w / 2, h + frame)], -deep / 2 - .02, deep / 2 + .02, back=True, tint=tint)


def _pull(m, x, face, tint, plain):
    """A long upright handle on both sides of a glass door."""
    for s in (-1, 1):
        if plain:
            bars(m, "chrome", [(x - .014, .8, x + .014, 1.5)], *((-face - .05, -face) if s < 0 else (face, face + .05)), back=s > 0, tint=tint)
        else:
            tube(m, "chrome", [(x, s * face, .8), (x, s * (face + .05), .8), (x, s * (face + .05), 1.5), (x, s * face, 1.5)], .013, 6, "none", tint=tint)


def glassfront(m, w=6., h=3.4, gap=None, posts=None, transom=2.5, metal="steel", tint="charcoal", glass=CLEAR, fade=.24, deep=.12, wide=.07, ends=(1, 1)):
    """A glass wall one sees through, from x = 0 to w: posts, rails at the foot, over the doors and under the ceiling. 24 triangles a bay.

    gap is the way in, from x to x: no rail at its foot and no glass under the transom, glassdoors() or revolving() go there. transom is how high the rail over the doors
    lies; with None, or where there is no room for one under the ceiling, the glass is in one piece. posts says where they stand (without it every 1.6 m or so). ends, for
    its left and right end: 1 a post like the others, 2 a square one on the corner that the next wall's rails end in too, 0 nothing."""
    a, b = gap or (0., 0.)
    xs = _posts(w, a, b, posts)
    half, thin = deep / 2, wide / 2
    lone = np.clip(xs, thin, w - thin)[int(ends[0] != 1):len(xs) - int(ends[1] != 1)]
    bars(m, metal, [(x - thin, 0, x + thin, h) for x in lone], -half - .01, half + .01, "tb", back=True, tint=tint)
    for x in np.array((0, w))[np.array(ends) == 2]:
        bars(m, metal, [(x - half - .012, 0, x + half + .012, h)], -half - .012, half + .012, "tb", back=True, tint=tint)
    rails, lights = _rails_and_lights(xs, a, b, h, transom or 0.)
    bars(m, metal, rails, -half, half, "lr", back=True, tint=tint)
    sheet(m, [[(p, 0, low), (q, 0, low), (q, 0, top), (p, 0, top)] for p, low, q, top in lights], glass, fade)


def _rails_and_lights(xs, a, b, h, transom):
    """The level bars of a glass wall and its panes: above the middle bar, if there is room for one, and below it but for the way in from a to b."""
    w, bays = xs[-1], list(zip(xs, xs[1:]))
    over, feet = [z for z in (transom,) if .12 < z < h - .2], [(p, 0, q, .09) for p, q in free(0, w, [(a, b)])]
    lights = [(p, z + .09, q, h - .09) for z in over for p, q in bays] + [(p, .09, q, min([*over, h - .09])) for p, q in bays if not a <= (p + q) / 2 < b]
    return [*feet, *[(0, z, w, z + .09) for z in over], (0, h - .09, w, h)], lights


def _posts(w, a, b, posts):
    """Where the posts of a glass wall stand: at its ends, on both sides of the way in from a to b, and between them as told or every 1.6 m or so."""
    if posts is None:
        posts = [x for p, q in free(0, w, [(a, b)]) for x in lines(p, q, 1.6)]
    return np.unique(np.round([0, w, *(a, b) * (b > a), *posts], 4))


# stone hung in slabs ------------------------------------------------------------------------------------------

def cladding(m, w=4., z0=0., z1=3., holes=(), long=1.2, high=.6, stuff="stone", tint="stone", out=.035, gap=.01, bond=0., proud=0., back="#4a443b", deep=0., ends=(1, 1), vary=.05, stretch=(1., 1.)):
    """Slabs of stone hung on a wall from x = 0 to w, each a shade of its own, with open joints and the dark behind them. 2 triangles a slab and 4 a square metre.

    bond moves every other course by that share of a slab, proud lets so many of them stand out 5 cm, so that the sun finds an edge here and there. deep draws the sides of
    the holes (x0, z0, x1, z1), so far back from the wall. ends: 1 reaches round the corner to the slabs of the next wall, 0 shows their edge. stretch: of the picture."""
    panel(m, "concrete", slab(w, z1 - z0, z0), holes, cut=1.6, tint=back)
    a, b, half = -out * ends[0], w + out * ends[1], gap / 2
    q = np.array(_courses(a, b, z0, z1, holes, long, high, bond, half))
    far = np.array([proud > 0 and a < s[0] and s[2] < b and s[2] - s[0] > .75 * long and m.chance(proud) for s in q])
    _slabs(m, q, stuff, tint, -out - .05 * far, half, vary, stretch)
    bars(m, stuff, q[far] + (half, half, -half, -half), -out - .05, -out + .004, "k", tint=tint)
    _edges(m, stuff, tint, z0, z1, out, holes, a, b), _ends(m, stuff, tint, back, w, z0, z1, out, ends)
    if deep:
        with m.at(0, -out):
            reveals(m, holes, out + deep, stuff, tint)
        m.quads(stuff, [[(x + s, 0, c), (x + s, -out, c), (x + s, -out, d), (x + s, 0, d)][::-int(np.sign(s))] for p, c, r, d in holes for x, s in ((p, -.003), (r, .003))], tint=tint)


def _courses(a, b, z0, z1, holes, long, high, bond, half):
    """Where the slabs of a wall go, round its openings: (x0, z0, x1, z1) for each. They lose half a joint all round, so those at an edge start that much outside it."""
    q, levels = [], lines(z0, z1, high, [v for h in holes for v in (h[1], h[3]) if z0 < v < z1])
    levels[0], levels[-1] = z0 - half, z1 + half
    for k, (low, top) in enumerate(zip(levels, levels[1:])):
        met = [(h[0] + half, h[2] - half) for h in holes if h[1] < (low + top) / 2 < h[3]]
        for p, r in free(a - half, b + half, met):
            q += [(c, low, d, top) for c, d in _cuts(p, r, long, bond * long * (k % 2))]
    return q


def _cuts(a, b, long, slide):
    """A course from a to b in slabs on one grid, without slivers at its ends."""
    at = [a] + [x for x in np.arange(np.floor(a / long) * long + slide, b, long) if a + .28 * long < x < b - .28 * long] + [b]
    return list(zip(at, at[1:]))


def _slabs(m, r, stuff, tint, y, half, vary, stretch):
    """The faces of many slabs, each with a piece of the picture and a shade of its own."""
    a, b, c, d = (r + (half, half, -half, -half)).T
    f = np.zeros(len(r)) + y
    q = np.stack([np.stack(v, -1) for v in ((a, f, b), (c, f, b), (c, f, d), (a, f, d))], 1)
    uv = (q[..., (0, 2)] + m.dice.uniform(0, 7, (len(r), 1, 2))) * stretch
    tones = light(tint) * (1 + m.dice.normal(0, vary, (len(r), 1))) * (1 + m.dice.normal(0, vary * .3, (len(r), 3)))
    m.quads(stuff, q, uv.reshape(-1, 2), tint=np.clip(np.repeat(tones, 4, 0), 0, 1))


def _edges(m, stuff, tint, z0, z1, out, holes, a, b):
    """The cut edges of a wall of slabs along its foot and its top."""
    feet = free(a, b, [(h[0], h[2]) for h in holes if h[1] <= z0])
    m.quads(stuff, [[(p, 0, z0), (q, 0, z0), (q, -out, z0), (p, -out, z0)] for p, q in feet] + [[(a, -out, z1), (b, -out, z1), (b, 0, z1), (a, 0, z1)]], tint=tint)


def _ends(m, stuff, tint, back, w, z0, z1, out, ends):
    """What shuts the space behind the slabs at both ends of a wall, for whoever looks along an open joint: the edge of the last slab with its back, or in a corner that
    the slabs of two walls share a dark face across it."""
    for x, way, met in ((0., 1, ends[0]), (w, -1, ends[1])):
        edge = [(x, 0, z0), (x - way * out * met, -out, z0), (x - way * out * met, -out, z1), (x, 0, z1)]
        if met:
            m.quads("concrete", [edge[::-way]], tint=back)
        else:
            m.quads(stuff, [edge[::way], [(p + .003 * way, q, z) for p, q, z in edge][::-way]], tint=tint)


# ceilings, glass blocks, round windows ------------------------------------------------------------------------

def coffers(m, x0=-2.5, y0=-2.5, x1=2.5, y1=2.5, z=3., step=1.25, deep=.32, wide=.16, stuff="concrete", tint="stone", field=None, lamps=0, lights=True):
    """A coffered ceiling: its fields at z, their ribs hanging deep below them, field another colour for them. 14 triangles a coffer.

    lamps puts one in every second coffer (2), or in every one (1); lights=False makes them only shine."""
    xs, ys = lines(x0, x1, step), lines(y0, y1, step)
    fields = _cells(xs, ys)
    m.quads(stuff, [[(a, d, z), (c, d, z), (c, b, z), (a, b, z)] for a, b, c, d in fields], tint=field or tint, vary=.02)
    with m.at(0, 0, z, tip=90):                                            # lying on its back: what stands out of a wall hangs down here
        _ribs(m, stuff, tint, xs, -ys[::-1], deep, wide)
    if lamps:
        number = np.arange(len(fields))
        here = fields[(number // (len(ys) - 1) + number % (len(ys) - 1)) % lamps == 0]
        downlights(m, np.column_stack([(here[:, :2] + here[:, 2:]) / 2, here[:, 0] * 0 + z - .002]), .09, "chalk", lights)


def _ribs(m, stuff, tint, xs, ys, deep, wide):
    """Ribs that cross at the lines between the first and the last, as on a wall, their two ends closed. One way they stand out a hair less, for their faces cross."""
    half = wide / 2
    bars(m, stuff, [(a, y - half, b, y + half) for y in ys[1:-1] for a, b in zip(xs, xs[1:])], -deep + .006, 0, "lr", tint=tint)
    bars(m, stuff, [(x - half, a, x + half, b) for x in xs[1:-1] for a, b in zip(ys, ys[1:])], -deep, 0, "tb", tint=tint)
    bars(m, stuff, [(xs[0], y - half, xs[-1], y + half) for y in ys[1:-1]], -deep + .006, 0, "ktb", tint=tint)
    bars(m, stuff, [(x - half, ys[0], x + half, ys[-1]) for x in xs[1:-1]], -deep, 0, "klr", tint=tint)


def _cells(xs, ys):
    """The rectangles between lines across and lines along: (x0, y0, x1, y1) for each."""
    return np.array([(a, b, c, d) for a, c in zip(xs, xs[1:]) for b, d in zip(ys, ys[1:])])


def soffit(m, x0=-2., y0=-1., x1=2., y1=1., z=3., holes=(), stuff="smooth", tint="white", lamps=0., cut=1.5, lights=True):
    """The smooth underside of a canopy or a hall's ceiling, cut round holes (x0, y0, x1, y1). lamps lets small ones into it so far apart, 12 triangles each."""
    floor(m, stuff, oblong(x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2), z, holes, cut, True, tint=tint)
    if lamps:
        spots = _cells(*(np.linspace(a, b, max(1, round((b - a) / lamps)) + 1) for a, b in ((x0, x1), (y0, y1)))).reshape(-1, 2, 2).mean(1)
        clear = [s for s in spots if not any(h[0] - .1 < s[0] < h[2] + .1 and h[1] - .1 < s[1] < h[3] + .1 for h in holes)]
        downlights(m, [(*s, z) for s in clear], lights=lights)


def glassblocks(m, path=2., z0=0., z1=2.4, size=.25, glass=(.8, 1., .97), joint=.012, back=False, thick=.09):
    """A wall of glass blocks from x = 0 to path, or along a path in plan, bends and all: small cushions in pale mortar that light up as one at night. 2 triangles a block.

    back=True draws them from inside as well and closes the wall's ends and top, so thick."""
    line = distinct([(0., 0.), (path, 0.)] if np.ndim(path) == 0 else path)
    zs = np.linspace(z0, z1, max(1, round((z1 - z0) / size)) + 1)
    with one_room(m, (*line[0], *line[-1])[::3] + (z0, z1)), glazed(m, glass):
        _blocks(m, line, zs, size, joint)
        if back:
            inner = beside(line, -thick)
            _blocks(m, inner[::-1], zs, size, joint)
            m.quads("smooth", [[(*a, z1), (*b, z1), (*d, z1), (*c, z1)] for a, b, c, d in zip(line, line[1:], inner, inner[1:])]
                    + [[(*p, z0), (*q, z0), (*q, z1), (*p, z1)] for p, q in ((inner[0], line[0]), (line[-1], inner[-1]))], tint="chalk")


def _blocks(m, line, zs, size, joint):
    """One face of a wall of glass blocks: the mortar, and every block showing a speck of a bright room."""
    u0, v0, u1, v1 = cell(m, "shade")
    for p, q in zip(line, line[1:]):
        long = float(np.hypot(*(q - p)))
        xs = np.linspace(0, long, max(1, round(long / size)) + 1)
        with m.along(p, q):
            m.quads("smooth", [[(0, 0, a), (long, 0, a), (long, 0, b), (0, 0, b)] for a, b in zip(zs[:-1:4], [*zs[4:-1:4], zs[-1]])], tint="chalk")
            for a, b in zip(zs, zs[1:]):
                for s, t in zip(xs, xs[1:]):
                    u, v = m.rnd(u0 + .02, u1 - .04), m.rnd(v0 + (v1 - v0) * .45, v0 + (v1 - v0) * .9)
                    pane(m, (u, v, u + .012, v + .02), s + joint / 2, a + joint / 2, t - joint / 2, b - joint / 2, (s, a, t, b), -.004, m.rnd(.8, 1.1), bow=.22)


def roundwindow(m, x=0., z=0., r=.45, y=0., room="blind", tint="white", stuff="steel", wide=.1, out=.1, cross=0, plain=False):
    """A round window on a wall's face, no hole needed: glass in a deep turned ring. 180 triangles, plain 58; z is its middle. cross: 1 an upright and a level bar, 2 two of each."""
    seg, (u0, v0, u1, v1) = 12 if plain else 20, cell(m, room)
    p = circle(1., seg)
    m.put("atlas_rooms", np.column_stack([x + p[:, 0] * r, np.full(seg, y - .012), z + p[:, 1] * r]), [(0, k, k + 1) for k in range(1, seg - 1)], np.repeat([[0., -1, 0]], seg, 0),
          np.column_stack([u0 + (u1 - u0) * (p[:, 0] + 1) / 2, v0 + (v1 - v0) * (p[:, 1] + 1) / 2]), tint=getattr(m, "glass", None), fade=lot(m, (x - r, z - r, x + r, z + r)))
    with m.at(x, y, z, tip=90):
        lathe(m, stuff, [(r + wide, 0), (r + wide, out * .7), (r + wide * .6, out), (r, out), (r - .01, .01)][::2 if plain else 1], seg=seg, tint=tint)
    at = {0: (), 1: (0.,), 2: (-r * .34, r * .34)}[cross]
    reach = [float(np.sqrt(r * r - v * v)) for v in at]
    bars(m, stuff, [(x + v - .016, z - s, x + v + .016, z + s) for v, s in zip(at, reach)], y - .045, y - .012, "tb", tint=tint)
    bars(m, stuff, [(x - s, z + v - .016, x + s, z + v + .016) for v, s in zip(at, reach)], y - .042, y - .012, "lr", tint=tint)

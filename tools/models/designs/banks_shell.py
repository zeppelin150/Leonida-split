"""What the offshore banks are made of behind their glass: stone hung in slabs, the sides of openings, ceilings, paving, letters of real metal, lit lobbies.

Wall pieces are drawn in a wall's own frame (x along, z up, outside is -y), floors and rooms in the building's.
"""
import numpy as np

from parts import rooms, walls, wear
from parts.modern import bars
from parts.shopfront import beside
from shop import letters
from shop.colour import tint as light
from shop.outline import lines, oblong
from shop.solids import box, distinct, floor, lathe, panel, sweep

OUT = .035                                   # how far stone slabs stand off the wall they hang on


def cladding(m, w, z0, z1, holes=(), long=1.2, high=.6, stuff="stone", tint="stone", out=OUT, gap=.01, bond=0., vary=.05, back="#4a443b", stretch=(1., 1.), ends=(1, 1)):
    """Slabs of stone hung on a wall from x = 0 to w, each a shade of its own, with open joints and the dark behind them. bond moves every other course by
    that share of a slab. ends says which ends reach round the corner to meet the slabs of the next wall; the others show their edge. About 2 triangles a slab and 4 a square metre."""
    panel(m, "concrete", walls.slab(w, z1 - z0, z0), holes, cut=1.6, tint=back)
    a, b = -(out + gap / 2) * ends[0], w + (out + gap / 2) * ends[1]
    _slabs(m, np.array(_courses(a, b, z0, z1, holes, long, high, bond, gap / 2)), stuff, tint, -out, gap / 2, vary, stretch)
    for x, way, met in ((a, 1, ends[0]), (b, -1, ends[1])):
        if met:                                                            # in the hollow of a corner the dark stands across, for whoever looks along a joint there
            foot = w if way < 0 else 0
            dark = [(foot, 0), (foot - way * (out - .002) * met, .002 - out)][::-way]
            m.quads("concrete", [[(*dark[0], z0), (*dark[1], z0), (*dark[1], z1), (*dark[0], z1)]], tint=back)
        else:                                                              # the edge, and its back for whoever looks along an open joint: the two meet in front
            edge = [(0, z0), (-out, z0), (-out, z1), (0, z1)][::way]
            m.quads(stuff, [[(x, *p) for p in edge], [(x + .003 * way * (p[0] == 0), *p) for p in edge[::-1]]], tint=tint)


def proud(m, w, z0, z1, holes, long, high, stuff, tint, bond=0., share=.15, far=.05, y=-.04, keep=()):
    """Some slabs of a wall laid by cladding() with the same measures stand out from the rest, so that the sun finds an edge here and there. keep lists rectangles
    to leave alone. 12 triangles each."""
    for a, low, b, top in _courses(0, w, z0, z1, holes, long, high, bond, .005):
        shut = any(a < k[2] and b > k[0] and low < k[3] and top > k[1] for k in keep)
        if b - a > .75 * long and not shut and m.chance(share):
            box(m, stuff, (a + .006, y - far, low + .006), (b - .006, y + .002, top - .006), 0, 3., tint=tint, vary=.05)


def _courses(a, b, z0, z1, holes, long, high, bond, half):
    """Where the slabs of a wall go, round its openings: (x0, z0, x1, z1) for each. They lose half a joint all round, so they start that much inside an opening."""
    q, levels = [], lines(z0, z1, high, [v for h in holes for v in (h[1], h[3]) if z0 < v < z1])
    for k, (low, top) in enumerate(zip(levels, levels[1:])):
        met = [(h[0] + half, h[2] - half) for h in holes if h[1] < (low + top) / 2 < h[3]]
        for p, r in wear.free(a, b, met):
            q += [(c, low, d, top) for c, d in _cuts(p, r, long, bond * long * (k % 2))]
    return q


def _cuts(a, b, long, slide):
    """A course from a to b in slabs on one grid, without slivers at its ends."""
    at = [a] + [x for x in np.arange(np.floor(a / long) * long + slide, b, long) if a + .28 * long < x < b - .28 * long] + [b]
    return list(zip(at, at[1:]))


def _slabs(m, r, stuff, tint, y, half, vary, stretch):
    """Faces of many slabs, each with its own piece of the picture."""
    a, b, c, d = (r + (half, half, -half, -half)).T
    f = np.full(len(r), y)
    q = np.stack([np.stack(v, -1) for v in ((a, f, b), (c, f, b), (c, f, d), (a, f, d))], 1)
    slide = m.dice.uniform(0, 7, (len(r), 1, 2))
    uv = (np.stack([q[..., 0], q[..., 2]], -1) + slide) * stretch
    tones = light(tint) * (1 + m.dice.normal(0, vary, (len(r), 1))) * (1 + m.dice.normal(0, vary * .3, (len(r), 3)))
    m.quads(stuff, q, uv.reshape(-1, 2), tint=np.clip(np.repeat(tones, 4, 0), 0, 1))


def reveal(m, hole, y0=-OUT, y1=.3, stuff="stone", tint="stone", sides="lrtb"):
    """The inner faces of an opening from y0 in front of the wall to y1 behind it, looking into the opening."""
    x0, z0, x1, z1 = hole
    faces = dict(l=((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)), r=((x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)),
                 t=((x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)), b=((x0, y1, z0), (x0, y0, z0), (x1, y0, z0), (x1, y1, z0)))
    m.quads(stuff, [faces[s] for s in sides], tint=tint, vary=.03)
    if y0 < 0:                                                             # the backs of all that, from the same front edge a hair away: open joints beside the opening look at them
        away = dict(l=(-.003, 0), r=(.003, 0), t=(0, .003), b=(0, -.003))
        m.quads(stuff, [[(x + away[s][0] * (y > y0), min(y, 0), z + away[s][1] * (y > y0)) for x, y, z in faces[s]][::-1] for s in sides], tint=tint)


def flags(m, x0, y0, x1, y1, z, long=.9, deep=.6, stuff="stone", tint="stone", gap=.008, bond=.5, vary=.07, joint="#3b3630"):
    """A floor of stone slabs in courses along x, each a shade of its own, the joints a dark floor a hair below."""
    over(m, "concrete", x0, y0, x1, y1, z - .004, cut=1.6, tint=joint)
    rows = lines(y0, y1, deep)
    q = np.array([(c, a, d, b) for k, (a, b) in enumerate(zip(rows, rows[1:])) for c, d in _cuts(x0, x1, long, bond * long * (k % 2))])
    with m.at(0, 0, z, tip=-90):
        _slabs(m, q, stuff, tint, 0., gap / 2, vary, (1., 1.))


def under(m, stuff, x0, y0, x1, y1, z, holes=(), cut=1.5, **look):
    """A ceiling seen from below."""
    floor(m, stuff, oblong(x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2), z, holes, cut, True, **look)


def over(m, stuff, x0, y0, x1, y1, z, holes=(), cut=1.5, **look):
    """A floor seen from above."""
    floor(m, stuff, oblong(x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2), z, holes, cut, **look)


def apron(m, x, y, z=.05, tint="#cfc6b4", stuff="paving", holes=(), deep=-.6):
    """The paving a bank stands on, x and y from the middle: its top at z, its edge a kerb that goes down into the slope."""
    over(m, stuff, -x, -y, x, y, z, holes, 1.3, tint=tint)
    for a, b in (((x, y), (-x, y)), ((-x, y), (-x, -y)), ((-x, -y), (x, -y)), ((x, -y), (x, y))):
        with m.along(a, b):
            panel(m, "concrete", walls.slab(np.hypot(a[0] - b[0], a[1] - b[1]), z - deep, deep), cut=1.6, tint="stone")


def waffle(m, x0, y0, x1, y1, z, step=1.25, deep=.32, wide=.16, stuff="concrete", tint="stone"):
    """The ribs of a coffered concrete ceiling, hanging deep below it at z. 12 triangles a coffer."""
    xs, ys = lines(x0, x1, step), lines(y0, y1, step)
    with m.at(0, 0, z, tip=90):                                        # lying on its back: what stands out of a wall hangs down here
        bars(m, stuff, [(a, -y - wide / 2, b, -y + wide / 2) for y in ys[1:-1] for a, b in zip(xs, xs[1:])], -deep + .006, 0, "lr", tint=tint)
        bars(m, stuff, [(x - wide / 2, -b, x + wide / 2, -a) for x in xs[1:-1] for a, b in zip(ys, ys[1:])], -deep, 0, "tb", tint=tint)


def belt(m, stuff, path, z0, z1, out=0., back=.14, tint=None, closed=False, caps="all", inner=0., **look):
    """A level band of wall along a path in plan, round corners and all, from z0 to z1: its face stands out by out, its top and underside go back by back.
    inner is how far a parapet's back goes down behind it. A tall one gets a row of corners close to each edge: where another band stands out beside it, the
    shade baked into the edge then ends within a hand's breadth, and doesn't run half way up the wall."""
    high = z1 - z0
    near = [(out, .11), (out, high - .11)] if high > .55 else []
    outline = [(-back, 0), (out, 0), *near, (out, high), (-back, high)] + [(-back, high - inner)] * (inner > 0)
    line, soft = _eased(path, closed, max(abs(out), abs(back)) + .03)       # further from a corner than the mitre of its deepest edge reaches
    sweep(m, stuff, outline, [(x, y, z0) for x, y in line], closed=closed, smooth=soft, ring_closed=False, caps=caps if not inner else False, tint=tint, **look)
    if inner and not closed:                                                # its two ends, which the sweep can't shut
        (a, b), (c, d) = path[:2], path[-2:]
        for (p, q), x in (((a, b), 0.), ((c, d), float(np.hypot(d[0] - c[0], d[1] - c[1])))):
            with m.along(p, q):
                face = [(x, back, z0), (x, -out, z0), (x, -out, z1), (x, back, z1)]
                m.quads(stuff, [face if x == 0 else face[::-1]], tint=tint)


def _eased(path, closed, near, square=.77):
    """A path in plan for sweep(), and whether it is to be swept smooth. Smooth takes the light round every corner, and that spoils walls that meet at
    a square one: where a path has both kinds, two more points close to each square corner keep the walls beside it flat."""
    q = distinct(path, closed)
    ways, turns = _turns(q, closed)
    if min(turns) >= square or not any(square <= t < .9999 for t in turns):
        return q, min(turns) >= square
    out = []
    for k, t in enumerate(turns):
        a, b = (w * min(near, .4 * float(np.linalg.norm(w))) / np.linalg.norm(w) for w in (ways[k - 1], ways[k % len(ways)]))
        out += [q[k]] if t >= square else [q[k] - a, q[k], q[k] + b]
    return np.array(out), True


def _turns(q, closed):
    """A path's legs, and how far it goes straight on at each of its points: 1 is straight, 0 a square corner."""
    legs = [b - a for a, b in zip(q, np.roll(q, -1, 0) if closed else q[1:])]
    ways = [v / np.linalg.norm(v) for v in legs]
    return legs, [ways[k - 1] @ ways[k % len(ways)] if closed or 0 < k < len(q) - 1 else 1. for k in range(len(q))]


def runs(m, path, z, fall, much, y=-.004, kind="streaks"):
    """What rain has carried down a wall along a path in plan from a sill at z, or what it splashes up from z: one sheet of it round every bend."""
    (v0, v1), low = (wear.STREAKS, z - fall) if kind == "streaks" else (wear.SPLASH, z)
    q = beside(distinct(path), wear.CLEAR - y)
    u = m.rnd() + np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]) / (4 * fall)
    for (a, b), (c, e) in zip(zip(q, q[1:]), zip(u, u[1:])):
        net = [(*a, low), (*b, low), (*b, low + fall), (*a, low + fall)]
        m.quads("atlas_grime", [net], [(c, v0 + .004), (e, v0 + .004), (e, v1 - .004), (c, v1 - .004)], fade=much)


def prism(m, stuff, x, y, rings, **look):
    """An upright block whose plan changes with height, about x, y: rings has (height, half width, half depth) from the foot up. Its ends are open."""
    p = [[(x + sx * a, y + sy * b, z) for sx, sy in ((-1, 1), (-1, -1), (1, -1), (1, 1))] for z, a, b in rings]
    m.quads(stuff, [[lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]] for lo, hi in zip(p, p[1:]) for k in range(4)], **look)


def downlight(m, x, y, z, r=.07, lit=True):
    """A lamp let into a ceiling at z: a ring with a glowing disc in it. 30 triangles."""
    t = np.linspace(0, 2 * np.pi, 9)[:-1]
    ring = np.stack([x + np.cos(t) * r, y + np.sin(t) * r, np.full(8, z - .004)], -1)
    m.put("lamp" if lit else "plastic", ring, [(0, k + 1, k) for k in range(1, 7)], np.repeat([[0., 0, -1]], 8, 0), tint=None if lit else "chalk")
    lathe(m, "steel", [(r, -.008), (r + .025, -.012), (r + .03, 0)], x, y, z, seg=8, tint="silver")


# letters ------------------------------------------------------------------------------------------------------

def name(m, text, high, x=0., z=0., font="roman", stuff="brass", tint="gold", y=0., deep=.05, off=.04, halo=None, space=.06, loose=0., side=None):
    """A bank's name in letters cut from metal, standing off the wall on pins, its middle at x, z. halo names a glowing stuff behind it. Gives its width."""
    word = letters.moved(letters.lay(text, font, high, space=space), x, z)
    letters.raised(m, stuff, word, deep, y - off, tint, side, loose=loose)
    wide = letters.size_of(word)[0]
    pins = [(x - wide / 2 + wide * k / 6 + .03, z - high * .2) for k in range(7)]
    bars(m, "steel", [(a - .006, b - .006, a + .006, b + .006) for a, b in pins], y - off, y, "k", tint="charcoal")
    if halo:                                                                # a glowing copy hides behind every letter: by day one doesn't see it
        letters.flat(m, halo, [("clean", word)], y - off + .008)
    return wide


def script(m, text, high, x, z, y, font="plain", ink="#2a2118", stuff="paint", fit=None):
    """Small flat writing: engraved, printed or painted on a face at y. 25 to 40 triangles a letter."""
    letters.flat(m, stuff, [(ink, letters.moved(letters.lay(text, font, high, fine=.04, fit=fit), x, z))], y)


# lobbies ------------------------------------------------------------------------------------------------------

def lobby(m, x0, x1, y0, y1, h, wall="#d8cbb2", ground=("marble", "#c8bda8"), back=("varnish", None), z=.055, lit=None, gap=None, sides=(1, 1)):
    """A room to look into from y1, its front, back to y0: floor, three walls and a ceiling with lit pairs of bright bands, one to five metres if not told.
    gap is where its front is glass, from x to x; the rest of it is wall, for whoever stands inside. Furnish it with reception() and the rest."""
    over(m, ground[0], x0, y0, x1, y1, z, cut=1.6, tint=ground[1])
    for a, b in ((x0, gap[0]), (gap[1], x1)) if gap else ():
        if b - a > .02:
            with m.along((a, y1), (b, y1)):
                panel(m, "smooth", walls.slab(b - a, h - z, z), cut=1.5, tint=wall)
    under(m, "smooth", x0, y0, x1, y1, h, cut=1.6, tint="chalk")
    with m.along((x1, y0), (x0, y0)):
        panel(m, back[0], walls.slab(x1 - x0, h - z, z), cut=1.5, upright=True, tint=back[1])
    for on, a, b in ((sides[0], (x0, y0), (x0, y1)), (sides[1], (x1, y1), (x1, y0))):
        if on:
            with m.along(a, b):
                panel(m, "smooth", walls.slab(y1 - y0, h - z, z), cut=1.5, tint=wall)
    n = max(1, round((x1 - x0) / 5)) if lit is None else lit
    for k in range(2 * n):                                                 # two by two, near enough for the walkthrough to hang one real light for both
        x = x0 + (x1 - x0) * (k // 2 + .5) / n + (-.34, .34)[k % 2]
        under(m, "neon_white", x - .08, y0 + .5, x + .08, y1 - .7, h - .006, cut=9., tint="#fff1d8")


def reception(m, x, y, w=2.6, turn=0., z=.055, tint="#5a4632", top="marble", glow="lamp"):
    """A reception desk, its front to +y: a slab on a panelled body, a strip of light under its lip, a screen, a telephone, a vase nobody waters."""
    with m.at(x, y, z, turn):
        box(m, "varnish", (-w / 2, -.35, .08), (w / 2, .3, 1.02), .01, 1., "b", tint=tint)
        box(m, "steel", (-w / 2 + .06, -.3, 0), (w / 2 - .06, .24, .08), 0, 2., "tb", tint="charcoal")
        box(m, top, (-w / 2 - .08, -.45, 1.02), (w / 2 + .08, .42, 1.08), .008, 1.5, tint="white")
        box(m, glow, (-w / 2 + .1, .31, .97), (w / 2 - .1, .33, 1.0), 0, 9., "klrt")
        box(m, "plastic", (-.5, -.2, 1.1), (-.04, -.17, 1.42), .004, 2., tint="charcoal")
        box(m, "plastic", (.3, -.25, 1.08), (.5, -.03, 1.13), .004, 2., tint="charcoal")
        lathe(m, "coloured", [(.05, 0), (.075, .08), (.05, .2), (.035, .27), (.045, .3), (.04, .303), (.028, .27), (0, .25)], w / 2 - .25, 0, 1.08, seg=9, tint="teal")
        rooms.chair(m, 0, -.75, 180, "plastic", "charcoal")


def settee(m, wide=1.8, tint="teal"):
    """A low settee facing -y for a lobby: a plinth, a seat in cushions, one back. Nothing in it touches anything else in one plane. 200 triangles."""
    half, n = wide / 2, max(1, round(wide / .75))
    box(m, "varnish", (-half + .06, -.34, 0), (half - .06, .34, .12), 0, 1., "b", tint="#4b3a2c")
    box(m, "canvas", (-half, .2, .1), (half, .44, .8), .06, 1., tint=tint)
    for s in (-1, 1):
        a, b = sorted((s * half, s * (half - .17)))
        box(m, "canvas", (a, -.43, .105), (b, .22, .58), .05, 1., tint=tint)
    step = (wide - .36) / n
    for k in range(n):
        a = -half + .18 + k * step
        box(m, "canvas", (a + .006, -.41, .11), (a + step - .006, .21, .43), .05, 1., tint=tint, vary=.03)


def lifts(m, w, h=2.25, n=2, tint="silver"):
    """Lift doors in a wall, about the middle of their foot: steel leaves in a frame, a call plate, an amber field for the floor over each."""
    for k in range(n):
        x = (k - (n - 1) / 2) * w
        bars(m, "chrome", [(x - .52, 0, x - .006, h - .1), (x + .006, 0, x + .52, h - .1)], -.02, 0, "b", tint=tint, vary=.04)
        bars(m, "steel", [(x - .6, 0, x - .53, h), (x + .53, 0, x + .6, h), (x - .53, h - .09, x + .53, h)], -.07, 0, "b", tint="charcoal")
        bars(m, "plastic", [(x - .09, h + .07, x + .09, h + .17)], -.03, 0, "t", tint="#ffb454")
    bars(m, "chrome", [(w * (n / 2 - .5) - w / 2 - .05, 1.0, w * (n / 2 - .5) - w / 2 + .05, 1.2)], -.015, 0, "b", tint="gold")

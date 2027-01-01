"""Things the three old bars and the cannery share: glazed leaves folded back from a doorway, rooms one looks into, stools, bodies of fish and birds drawn through
rings, letters that lie on a table, and what people leave on ceilings."""
import math

import numpy as np

from parts.fittings import hang, loop
from parts.walls import slab
from parts.wear import band, stain
from shop import letters as writing
from shop.colour import mix, tint as light
from shop.letters import lay, moved
from shop.mesh import Model, unit
from shop.solids import beam, box, frame, lathe, panel, plate, rod, tube

OUT = (0., -1., 0.)


def capped(m, stuff, a, b, w, t, up=None, hide="", **look):
    """A squared timber with two plain faces over its ends, which take nothing from the dice."""
    beam(m, stuff, a, b, w, t, up=up, bevel=0, end="none", hide=hide, **look)
    _, side, top = frame(a, b, up)
    ring = np.array([side * (i * w / 2) + top * (j * t / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    m.quads(stuff, [np.asarray(b) + ring, np.asarray(a) + ring[::-1]], **look)


# rooms ------------------------------------------------------------------------------------------------------------

def room(m, x0, y0, x1, y1, z0, z1, tint="cream", holes=None, stuff="smooth", dado=None, cut=1.2, smoke=.5):
    """The inner faces of four walls. holes: {"f": [(from, foot, to, head)], ...} for the walls f (front, +y), r (+x), k (back), l, measured along x or y as the room
    lies, whichever way one looks. dado is the paint of the boards below a man's belt."""
    holes = holes or {}
    for key, a, b in (("f", (x0, y1), (x1, y1)), ("r", (x1, y1), (x1, y0)), ("k", (x1, y0), (x0, y0)), ("l", (x0, y0), (x0, y1))):
        if holes.get(key) == "open":
            continue
        k = int(a[0] == b[0])
        s, long = np.sign(b[k] - a[k]), abs(b[k] - a[k])
        gaps = [(*sorted((s * (h[0] - a[k]), s * (h[2] - a[k]))), h[1], h[3]) for h in holes.get(key, ())]
        gaps = [(u, low, v, high) for u, v, low, high in gaps]
        with m.along(a, b):
            panel(m, stuff, slab(long, z1 - z0, z0), gaps, cut=cut, tint=tint)
            if dado:
                _dado(m, long, z0, gaps, dado)
            if smoke:
                band(m, "streaks", 0, long, z1, 1.2, smoke, holes=gaps)


def _dado(m, long, z0, gaps, tint, high=1.05):
    """Boards along the foot of a wall and the rail that the chairs knock against."""
    stops = [0.] + [v for g in sorted(gaps) if g[1] < z0 + high for v in (g[0], g[2])] + [long]
    for a, b in zip(stops[::2], stops[1::2]):
        if b - a > .05:
            panel(m, "paint", slab(b - a, high, z0) + (a, 0), y=-.018, cut=1.3, upright=True, tint=tint)
            beam(m, "gloss", (a, -.026, z0 + high), (b, -.026, z0 + high), .05, .05, up=OUT, bevel=.006, cut=2., tint=mix(tint, "black", .35))
            for v in [v for v in (a + .025, b - .025) if .05 < v < long - .05]:          # its ends beside an opening, seen from the street
                beam(m, "gloss", (v, -.025, z0), (v, -.025, z0 + high + .024), .05, .052, up=OUT, bevel=0, tint=mix(tint, "black", .35))
            beam(m, "gloss", (a, -.022, z0 + .06), (b, -.022, z0 + .06), .12, .024, up=OUT, bevel=0, cut=2., hide="b", tint=mix(tint, "black", .35))


# doors and shutters ------------------------------------------------------------------------------------------------

def glazed(m, w, h, tint="black", bars=(2, 5), foot=.34, glass=(.1, .12, .1), fade=.55, thick=.04):
    """A glazed leaf seen from both sides, its left edge at 0, its foot on 0, its face at y = 0. 20 triangles a bar and 150."""
    look = dict(up=OUT, bevel=.004, tint=tint, cut=2.5, vary=.03)
    s, y = .085, thick / 2
    for x in (s / 2, w - s / 2):
        beam(m, "gloss", (x, y, 0), (x, y, h), s, thick, **look)
    beam(m, "gloss", (s - .006, y, foot / 2), (w - s + .006, y, foot / 2), foot, thick - .004, end="none", **look)          # into the stiles, whose edges are bevelled
    beam(m, "gloss", (s - .006, y, h - s / 2), (w - s + .006, y, h - s / 2), s, thick - .002, end="none", **look)
    a, b, c, d = s, foot, w - s, h - s
    for k in range(1, bars[0]):
        x = a + (c - a) * k / bars[0]
        beam(m, "gloss", (x, y, b - .006), (x, y, d + .006), .028, thick - .012, end="none", **{**look, "bevel": 0})
    for k in range(1, bars[1]):
        z = b + (d - b) * k / bars[1]
        beam(m, "gloss", (a - .006, y, z), (c + .006, y, z), .028, thick - .014, end="none", **{**look, "bevel": 0})
    m.quads("glass", [[(a, y, b), (c, y, b), (c, y, d), (a, y, d)]], tint=glass, fade=fade)
    m.quads("glass", [[(c, y + .002, b), (a, y + .002, b), (a, y + .002, d), (c, y + .002, d)]], tint=glass, fade=fade * .6)
    lathe(m, "brass", [(.0, -.05), (.022, -.04), (.026, -.02), (.01, 0)], w - s / 2, 0, h * .46, 7, tint="gold")


def boarded(m, w, h, tint, n=5, back=True, brace=None, hooks=True):
    """A shutter or a door leaf of upright boards on two ledges, lying in x and z from its foot at 0, its face at y = 0. 10 triangles a board."""
    step = w / n
    for k in range(n):
        box(m, "paint", (k * step + .003, -.022, 0), ((k + 1) * step - .003, 0, h), bevel=0, cut=1.1, hide="" if back else "f", tint=tint, vary=.06)
    for z in (h * .14, h * .86):
        beam(m, "paint", (.02, -.032, z), (w - .02, -.032, z), .1, .02, up=OUT, bevel=.003, tint=tint)
        if back:
            beam(m, "paint", (.02, .01, z), (w - .02, .01, z), .1, .02, up=OUT, bevel=0, tint=tint)
        if hooks:
            box(m, "iron", (0, -.046, z - .016), (min(.3, w * .7), -.042, z + .016), bevel=0, hide="", tint="black")
    if brace:
        beam(m, "paint", (.06, -.032, h * .19), (w - .06, -.032, h * .81), .1, .018, up=OUT, bevel=.003, tint=tint)


# writing that does not hang on a wall ------------------------------------------------------------------------------------

def lying(m, layers, x, y, z, turn=0., stuff="gloss", fade=1.):
    """Paint on something level: the foot of the letters towards -y of the frame unless turned."""
    with m.at(x, y, z, turn=turn):
        with m.at(tip=-90):
            writing.flat(m, stuff, layers, 0., fade=fade)


def perch(m, x, y, z, name=None, tint="#8a5f3c", ink="cream", high=.76, turn=0.):
    """A bar stool of turned wood. The seats of the regulars carry their names. 150 triangles and 17 a letter."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "varnish", [(0, high - .05), (.15, high - .05), (.172, high - .03), (.165, high - .004), (.15, high), (0, high)], seg=12, tint=tint if name else None)
        for k in range(4):
            c, s = math.cos(k * math.pi / 2 + .78), math.sin(k * math.pi / 2 + .78)
            a, b = np.array([c * .12, s * .12, high - .05]), np.array([c * .2, s * .2, 0])
            rod(m, "varnish", b, a, .017, 5, end="none", tint=tint)
            v = .2 + .07 * (k % 2)
            turned = lambda q: np.array([-q[1], q[0], q[2]])
            rod(m, "varnish", b + (a - b) * v / high, turned(b) + (turned(a) - turned(b)) * v / high, .011, 4, end="none", tint=tint)
        if name:
            lying(m, [(ink, lay(name, "marker", fit=(.25, .11), fine=.05))], 0, 0, high + .002, turn=180 + m.rnd(-25, 25) - turn)


# bodies ----------------------------------------------------------------------------------------------------------------

def body(m, stuff, rings, paint, seg=14):
    """A body drawn through rings (x, middle z, half as high, half as wide, and sometimes how far its middle stands aside), its head at the greater x. paint(x share 0 to 1
    from the first ring to the last, height -1 to 1, round 0 to 1) gives a light value for every corner."""
    q = np.array([tuple(r) + (0.,) * (5 - len(r)) for r in rings], float)
    a = np.linspace(0, 2 * np.pi, seg + 1)
    p = np.stack([np.repeat(q[:, :1], seg + 1, 1), q[:, 4:] + q[:, 3:4] * np.sin(a)[None], q[:, 1:2] + q[:, 2:3] * np.cos(a)[None]], -1)
    share, up = np.meshgrid(np.linspace(0, 1, len(q)), np.cos(a), indexing="ij")
    tone = np.array([[paint(s, u, k / seg) for k, u in enumerate(row)] for s, row in zip(share[:, 0], up)])
    if q[-1, 0] > q[0, 0]:                                           # the net has to run from the nose back, or it looks inwards
        p, tone = p[::-1], tone[::-1]
    m.grid(stuff, p, tint=tone.reshape(-1, 3))
    for k, s in ((0, 1.), (-1, -1.)):
        ring = p[k][:-1]
        t = np.array([(0, j, j + 1) for j in range(1, seg - 1)])
        m.put(stuff, ring, t[:, ::-1] if s > 0 else t, np.repeat([[s, 0, 0]], seg, 0), ring[:, 1:], tint=tone[k][:-1])


def fin(m, line, tint, x=0., y=0., z=0., thick=.016, turn=0., tip=0., lean=0., stuff="gloss"):
    """A fin, a wing or a tail feather: a thin plate sawn to a line in x and z, set at a slant."""
    with m.at(x, y, z, turn=turn, tip=tip, lean=lean):
        plate(m, stuff, line, thick, y=-thick / 2, tint=tint, vary=.04)


def grouper(m, long=1.3):
    """The fish everybody is photographed under: a cement grouper, brown with cream bars, its mouth open, its head to +x and its belly on 0. 700 triangles."""
    s = long / 1.3
    brown, cream, dark = light("#5f3623"), light("#d9c3a0"), light("#35201a")

    def paint(t, up, _):
        bar = np.clip(1.6 * np.sin(t * 27 + 1.1 * up) + .9 * np.sin(t * 11 + up * 5) - .7, 0, 1) * (t < .8)
        belly = np.clip(-up * 1.3 - .25, 0, 1)
        return (brown * (1 - .35 * np.clip(up, 0, 1)) * (1 - bar) + cream * bar) * (1 - belly * .6) + cream * .8 * belly * .6

    z = .25 * s
    rows = [(-.62, 0, .052, .018), (-.5, 0, .062, .032), (-.38, 0, .1, .055), (-.24, .0, .155, .085), (-.08, .0, .2, .115), (.08, .0, .225, .135), (.24, -.004, .222, .14),
            (.38, -.016, .195, .132), (.49, -.03, .155, .11), (.57, -.035, .12, .085), (.6, -.035, .125, .088)]
    with m.at(0, 0, z, size=s):
        body(m, "gloss", rows, paint, 16)
        lathe_mouth(m, .6, -.035)
        fin(m, [(-.34, .1), (.3, .2), (.27, .3), (.2, .27), (.16, .33), (.08, .29), (.03, .34), (-.05, .29), (-.1, .33), (-.17, .26), (-.3, .27), (-.38, .2)][::-1], "#4a2a1c", y=0)
        fin(m, [(-.58, -.05), (-.58, .05), (-.72, .17), (-.82, .15), (-.86, .0), (-.82, -.15), (-.72, -.17)], "#6a3d28")
        fin(m, [(-.1, -.16), (-.32, -.1), (-.36, -.19), (-.27, -.29), (-.16, -.28)], "#4a2a1c")
        for k in (-1, 1):
            fin(m, [(0, .05), (-.1, .13), (-.24, .13), (-.3, .02), (-.26, -.1), (-.14, -.13), (0, -.05)], "#7c4a30", .2, k * .135, -.06, turn=k * 28, thick=.02)
            fin(m, [(.0, .0), (-.16, -.16), (-.06, -.17), (.05, -.02)], "#4a2a1c", .2, k * .06, -.19, tip=-k * 24)
            with m.at(.43, k * .116, .05, tip=-k * 78):
                lathe(m, "gloss", [(.036, -.012), (.034, .01), (0, .018)], seg=10, tint="#d6a24a"), lathe(m, "gloss", [(.018, .012), (0, .024)], seg=8, tint="black")
    return dark


def lathe_mouth(m, x, z):
    """Lips round an open mouth, and the dark inside it."""
    a = np.linspace(0, 2 * np.pi, 13)
    loop(m, "gloss", np.stack([np.full(13, x + .004) - .05 * np.abs(np.sin(a)), .088 * np.sin(a), z + .122 * np.cos(a)], -1), .024, 6, tint="#8a5a44")
    ring = np.stack([np.full(12, x + .006), .08 * np.sin(a[:-1]), z + .11 * np.cos(a[:-1])], -1)
    m.put("gloss", ring, [(0, k + 1, k) for k in range(1, 11)], np.repeat([[1., 0, 0]], 12, 0), ring[:, 1:], tint="#160d0b")
    m.put("gloss", ring - (.001, 0, 0), [(0, k, k + 1) for k in range(1, 11)], np.repeat([[-1., 0, 0]], 12, 0), ring[:, 1:], tint="#8a5a44")          # and from behind, past the edge of its skin


# what people leave behind -----------------------------------------------------------------------------------------------------

def cards(m, x0, y0, x1, y1, z, n, tints=("bone", "cream", "chalk", "butter", "#c9b98d", "#b9c9c4"), wide=.1):
    """Business cards, letters and banknotes stapled to a ceiling and hanging from it, each by its own corner. 4 triangles each."""
    x, y, a = m.dice.uniform(x0, x1, n), m.dice.uniform(y0, y1, n), m.dice.uniform(0, 2 * np.pi, n)
    w, h, slant = wide * m.dice.uniform(.7, 1.3, n), wide * m.dice.uniform(.6, 1.7, n), m.dice.uniform(.1, 1.1, n)
    side = np.stack([np.cos(a), np.sin(a), 0 * a], -1) * w[:, None] / 2
    down = np.stack([-np.sin(a) * np.sin(slant), np.cos(a) * np.sin(slant), -np.cos(slant)], -1) * h[:, None]
    top = np.stack([x, y, np.full(n, z - .004)], -1)
    q = np.stack([top + down - side, top + down + side, top + side, top - side], 1)
    behind = (q - unit(np.cross(side, -down))[:, None] * .0004)[:, ::-1]
    for k, tint in enumerate(tints):
        mine = q[k::len(tints)]
        m.quads("smooth", mine, tint=tint, vary=.1), m.quads("smooth", behind[k::len(tints)], tint=tint, vary=.1)


def brassiere(m, x, y, z, turn, tint):
    """A brassiere hung on a line by its straps, left by somebody who had a good evening. 90 triangles."""
    with m.at(x, y, z, turn=turn, lean=m.rnd(-18, 18), size=m.rnd(.9, 1.2)):
        for s in (-1, 1):
            with m.at(s * .082, 0, -.2, tip=68, turn=s * 14):
                lathe(m, "canvas", [(.088, 0), (.08, .04), (.05, .074), (0, .088)], seg=9, limit=70, tint=tint), lathe(m, "canvas", [(0, .07), (.07, .03), (.086, -.002)], seg=9, limit=70, tint=mix(tint, "black", .3))
            strip = np.array([[(s * .11 - .008, 0, -.13), (s * .11 + .008, 0, -.13), (s * .03 + .008, 0, .012), (s * .03 - .008, 0, .012)], [(s * .15, 0, -.25), (s * .2, .02, -.4), (s * .215, .02, -.37), (s * .165, 0, -.18)][::s]])
            m.quads("canvas", strip, tint=tint), m.quads("canvas", strip[:, ::-1], tint=tint)


def laundry(m, a, b, n, sag=.12):
    """A cord from a to b with what the ladies of five decades have left on it."""
    line = hang(a, b, sag, 14)
    tube(m, "rope", line, .006, 4, end="none")
    way = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for t in (np.arange(n) + .5) / n * (len(line) - 1):
        spot = line[int(t)] + (line[int(t) + 1] - line[int(t)]) * (t % 1)
        brassiere(m, *spot, way + m.rnd(-24, 24) + 180 * m.chance(.5), m.pick(("red", "white", "magenta", "black", "pink", "#e8e2d0", "aqua", "oxblood", "lilac", "white")))


def chair(m, x, y, z, turn, tint="#2b2624", seat="#4c1f1d"):
    """A stacking chair of bent pipe with a padded seat. 200 triangles."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            tube(m, "steel", [(s * .2, .2, 0), (s * .19, .2, .42), (s * .19, .17, .45), (s * .19, -.16, .45), (s * .19, -.2, .5), (s * .17, -.25, .86)], .011, 5, end="none", tint=tint)
            rod(m, "steel", (s * .21, -.24, 0), (s * .19, -.12, .44), .011, 5, end="none", tint=tint)
        box(m, "canvas", (-.21, -.2, .45), (.21, .22, .505), bevel=.016, tint=seat), box(m, "canvas", (-.2, -.262, .62), (.2, -.226, .9), bevel=.014, tint=seat)


def pedestal(m, x, y, z, r=.38, high=.74, tint="varnish", things=2):
    """A round table on an iron foot, a menu standing on it, and the glasses of whoever sat there."""
    lathe(m, "iron", [(.24, 0), (.24, .012), (.05, .04), (.03, .08), (.03, high - .05), (.12, high - .03)], x, y, z, 10, tint="black")
    lathe(m, tint, [(0, high - .035), (r - .01, high - .035), (r, high - .02), (r, high - .006), (r - .008, high), (0, high)], x, y, z, 18)
    for _ in range(things):
        u, v = x + m.rnd(-.24, .24), y + m.rnd(-.24, .24)
        lathe(m, "smooth", [(.026, 0), (.036, .13), (.03, .13), (0, .125)], u, v, z + high, 7, limit=50, tint=m.pick(("#d9a13a", "#8f4a1c", "coral", "bone")))
    m.quads("smooth", [[(x - .06, y + s * foot, z + high), (x + .06, y + s * foot, z + high), (x + .06, y, z + high + top), (x - .06, y, z + high + top)][::way]
                       for s, foot, top, way in ((1, .02, .17, -1), (-1, .02, .17, 1), (1, .0186, .158, 1), (-1, .0186, .158, -1))], tint="bone")          # a folded card, and its inner side


def kits(m, draw, *spots):
    """The same thing at several spots (x, y, z, turn, size), drawn once."""
    kit = Model("kit", 7)
    draw(kit)
    m.place(kit, spots, vary=.06)


def dropped(m, kinds, n, x0, y0, x1, y1, z, size=(.3, 1.4), strength=(.3, .8)):
    """Marks on a floor."""
    for _ in range(n):
        stain(m, m.pick(kinds), m.rnd(x0, x1), m.rnd(y0, y1), m.rnd(*size), m.rnd(*size), m.rnd(*strength), z, flat=True)


def along(a, b, gap):
    """Spots from a to b, no further apart than gap, with both ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return [a + (b - a) * t for t in np.linspace(0, 1, max(2, math.ceil(math.dist(a, b) / gap) + 1))]


def sized(word, wide, high, font, x=0., z=0., **how):
    """A word as large as fits, its middle at x, z."""
    return moved(lay(word, font, fit=(wide, high), **how), x, z)


def level(way):
    """A way with its rise taken out, one long."""
    return unit(np.array([way[0], way[1], 0.]))

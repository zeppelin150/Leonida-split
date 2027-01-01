"""The cottages' own roofs: hips, a roof folded more than once, a porch roof that curls over, and what goes with them: rafters, gutters, shingles on a gable."""
import math

import numpy as np

from parts import props, roofs, roofs_more
from parts.fittings import bend
from parts.wear import band, patches, stain
from shop.mesh import unit
from shop.outline import clip, span
from shop.solids import beam, box, rod, sweep, tube


class Worn(roofs.Style):
    """A sheet roof that has aged as they do here, and not in spots all over: dirt runs down it from the ridge, rust sits along the eave where the water stands
    and under a nail here and there. streaks and rust say how much. peel is what shows where the paint has come off, and how much of it has."""

    def __init__(self, finish, tint, streaks=.7, rust=.5, peel=None, gap=.42, **look):
        super().__init__(finish, tint, age=.12, **look)
        self.streaks, self.rust, self.peel, self.gap = streaks, rust, peel, gap

    def lay(self, m, corners):
        super().lay(m, corners)
        with roofs.laid(m, corners) as flat, m.at(tip=-90):
            x0, x1, high = flat[:, 0].min(), flat[:, 0].max(), flat[:, 1].max()
            stops = np.linspace(x0, x1, max(2, round((x1 - x0) / self.gap)) + 1)
            for a, b in zip(stops, stops[1:]):
                low, top = (f(roofs.upright(flat, v)[k] for v in (a + .03, b - .03)) for k, f in ((0, max), (1, min)))
                self._run(m, a, b, low, top)
            a, b = span(flat, min(.5, high * .4))
            if self.peel:
                patches(m, "chips", a + .05, b - .05, .02, high * .96, self.peel[1], -.006, self.peel[0], _slants(flat), big=.8)
            patches(m, "rustspots", a + .05, b - .05, .005, min(.6, high * .5), self.rust * .5, -.006, low=self.rust)

    def _run(self, m, a, b, low, top):
        """What the rain has drawn on one sheet."""
        if top - low > .4:
            for share in (.55, 1.) if m.chance(.4) else (1.,):
                band(m, "streaks", a + .02, b - .02, top, (top - low) * share * m.rnd(.55, 1.), min(1., self.streaks * m.rnd(.3, 1.4)), -.006)
            if m.chance(self.rust * .35) and top - low > .55:          # a short piece has no room for one
                stain(m, "rustrun", m.rnd(a + .05, b - .05), m.rnd(low + .5, top), .16, m.rnd(.3, .6), .8, -.008)


def _slants(flat, step=.5):
    """Blocks over what lies outside a slope that is narrower at its top, for marks that only know squares."""
    out, (x0, x1) = [], (flat[:, 0].min(), flat[:, 0].max())
    for y in np.arange(0, flat[:, 1].max(), step):
        a, b = span(flat, min(y + step, flat[:, 1].max() - 1e-4)) or (x0, x0)
        out += [(x0 - 1, y - .01, a + .01, y + step + .01), (b - .01, y - .01, x1 + 1, y + step + .01)]
    return out


# hips ---------------------------------------------------------------------------------------------------------

def hipcap(m, a, b, left, right, tint, stuff="seam", wide=.13, lift=.036):
    """The strip over a hip from its foot a up to b, cut along the eave. roofs.cap ends square to the hip, and its two wings stand out over the corner like ears."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, top = unit(b - a), unit(left + right)
    ridge = np.array([a, b]) + top * lift * 1.25
    for n in (left, right):
        down = np.cross(n, way) * np.sign(np.cross(n, way) @ (n - top * (n @ top)))
        foot, head = a + (down - way * down[2] / way[2]) * wide + n * lift, b + down * wide + n * lift
        for q, out in (((ridge[0], ridge[1], head, foot), n), ((foot, head, head - n * lift, foot - n * lift), down), ((ridge[0], foot, foot - n * lift, a), -way)):
            m.quads(stuff, [q if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])) @ out > 0 else q[::-1]], tint=tint, vary=.02)
        q = (ridge[1], head, head - n * lift, b)          # its head, which stands a little over the cap of the ridge
        m.quads(stuff, [q if np.cross(q[1] - q[0], q[2] - q[0]) @ way > 0 else q[::-1]], tint=tint)


def hipped(m, w, d, z, rise, style, over=.35):
    """Four slopes over a building w by d, w the longer, as roofs.hip makes them, but with hips that end at the eave. Gives the slopes."""
    k, run = rise / (d / 2), (w - d) / 2
    low, top, ex, ey = z + style.thick - over * k, z + style.thick + rise, w / 2 + over, d / 2 + over
    c, tops = [(ex, ey, low), (-ex, ey, low), (-ex, -ey, low), (ex, -ey, low)], [(run, 0, top), (-run, 0, top)]
    slopes = [[c[j], c[(j + 1) % 4]] + ([tops[0]] if run < .01 else [[tops[1], tops[0]], [tops[1]], [tops[0], tops[1]], [tops[0]]][j]) for j in range(4)]
    for p in slopes:
        roofs.dress(m, style, p, k, over, hips=1.)
    n = [roofs.normal(p) for p in slopes]
    for j, end in enumerate((tops[0], tops[1], tops[1], tops[0])):
        hipcap(m, c[j], end, n[j - 1], n[j], style.tint, *(("bare", .14, .066) if style.finish == "shake" else ()))          # two boards, or a strip of tin
    if run > .01:
        roofs.cap(m, style.finish, tops[1], tops[0], n[0], n[2], style.tint)
    return slopes


def gablet(m, w, d, z, rise, style, over=.35, cut=1.15, lap=.17, slats="white"):
    """A hip roof over w by d (w the longer) whose ends stop short of the ridge at a small louvred gable, which lets the hot air out.
    cut is half that gable's width and lap how far the roof stands over it. Gives its two long slopes, in the frame it is drawn in."""
    k, ex, ey = rise / (d / 2), w / 2 + over, d / 2 + over
    low, top = z + style.thick - over * k, z + style.thick + rise
    rim, back, high = ex - ey + cut, ex - ey + cut - lap, low + (ey - cut) * k
    n = {s: roofs.normal([(s * ex, s * ey, low), (-s * ex, s * ey, low), (0, 0, top)]) for s in (1, -1)}
    for s in (1, -1):
        for p in ([(rim, ey, low), (-rim, ey, low), (-rim, 0, top), (rim, 0, top)], [(ex, ey, low), (rim, ey, low), (rim, cut, high)], [(-rim, ey, low), (-ex, ey, low), (-rim, cut, high)]):
            style.lay(m, [(s * x, s * y, h) for x, y, h in p])
        eave = (s * ex, s * ey, low), (-s * ex, s * ey, low)
        roofs.fascia(m, *eave, tint=style.trim, **style.edge)
        roofs.tails(m, *eave, k, over, tint=style.under, hips=1.)
        end = [(s * ex, -s * ey, low), (s * ex, s * ey, low), (s * back, s * (cut - lap), high + lap * k), (s * back, -s * (cut - lap), high + lap * k)]
        roofs.dress(m, style, end, k, over, hips=1.)
        for t in (1, -1):
            hipcap(m, (s * ex, t * ey, low), (s * rim, t * cut, high), n[t], roofs.normal(end), style.tint)
            roofs.barge(m, (s * rim, t * cut, high), (s * rim, 0, top), style, s, .13)
        with m.along((s * back, -s * (cut - lap)), (s * back, s * (cut - lap)), high + lap * k):
            louvres(m, 2 * (cut - lap), (cut - lap) * k, slats)
    roofs.cap(m, style.finish, (-rim - .02, 0, top), (rim + .02, 0, top), n[1], n[-1], style.tint)
    return [[(s * rim, s * ey, low), (-s * rim, s * ey, low), (-s * rim, 0, top), (s * rim, 0, top)] for s in (1, -1)]


def louvres(m, w, h, tint="white", gap=.075):
    """A triangle of slats w wide and h high, standing on 0 in a wall's frame, with the dark of the loft behind."""
    m.put("dark", [(0, .05, 0), (w, .05, 0), (w / 2, .05, h)], [(0, 1, 2)], tint=(.16, .16, .16))
    for z in np.arange(.05, h - .12, gap):
        half = w / 2 * (1 - (z + .07) / h)          # short of the roof, or their ends come out through it
        beam(m, "gloss", (w / 2 - half, .0, z), (w / 2 + half, .0, z), .075, .012, up=(0, -.6, .8), bevel=0, end="none", tint=tint, vary=.04)
    beam(m, "gloss", (.12, -.01, .015), (w - .12, -.01, .015), .05, .06, bevel=.003, tint=tint)


# folded roofs -------------------------------------------------------------------------------------------------

def folded(m, half, line, style, rake=.34, over=.35, ridge=None):
    """A roof over walls from -half to half along x whose slope changes where line says: the tops of the walls under it as (y, z), from the front to
    the back. It can be steep here and flat there, as people made them who built on twice. ridge is the paint of its cap where that isn't the roof's.
    style may be several, one to a slope. Gives its slopes, the front ones first."""
    styles = style if isinstance(style, tuple) else (style,) * (len(line) - 1)
    style = styles[0]
    y, z = np.array(line, float).T
    k = np.abs(np.diff(z) / np.diff(y))
    y, z = y + np.array([over] + [0] * (len(y) - 2) + [-over]), z + style.thick - np.array([over * k[0]] + [0] * (len(z) - 2) + [over * k[-1]])
    r, slopes = half + rake, []
    for j, (a, b) in enumerate(zip(zip(y, z), zip(y[1:], z[1:]))):
        s = 1 if a[1] < b[1] else -1                 # a slope that looks to the front, or to the back
        low, top = (a, b)[::s]
        slopes.append([(s * r, *low), (-s * r, *low), (-s * r, *top), (s * r, *top)])
        styles[j].lay(m, slopes[-1])
        if j in (0, len(k) - 1):
            roofs.fascia(m, *slopes[-1][:2], tint=style.trim, **style.edge), roofs.tails(m, *slopes[-1][:2], k[j], over, tint=style.under)
        for x in (r, -r):
            roofs.barge(m, (x, *low), (x, *top), styles[j], np.sign(x))
    for at, a, b in zip(zip(y[1:], z[1:]), slopes, slopes[1:]):
        _fold(m, r, at, roofs.normal(a), roofs.normal(b), style, ridge or style.tint)
    return slopes


def facing(p, way):
    """The corners of a plate in the order that makes it look the given way."""
    p = np.asarray(p, float)
    return p if np.cross(p[1] - p[0], p[2] - p[0]) @ way > 0 else p[::-1]


def _fold(m, r, at, left, right, style, tint):
    """What lies over the line where one slope ends and the next begins: a cap on a ridge, a strip of flashing in a hollow."""
    if left[1] > right[1]:
        return ridge(m, r + .02, at, left, right, style.finish, tint)
    if style.finish != "shingle":               # shingles bend, sheets need a strip where the upper ones end
        up = left + right
        beam(m, "seam", np.array([-r, *at]) + up * .012, np.array([r, *at]) + up * .012, .16, .014, up=up, bevel=0, tint=tint)


def ridge(m, r, at, left, right, finish, tint=None, wide=.13):
    """The cap over a ridge from -r to r along x, at is its y and z. It lies clear of the flashing up the gables, and on waved sheets so high that the
    tops of the upper ones, which lie on those below, don't come through it as they do through roofs.cap alone."""
    y, z = at[0], at[1] + (.017 if finish == "corrugated" else .005)
    roofs.cap(m, finish, (-r, y, z), (r, y, z), left, right, tint, wide)


def hollow(m, foot, head, sides, tint, lift=.005):
    """Flat sheet in the hollow where two ribbed roofs meet, from the eave up. It lies on the pans, and the ribs stand out of it. roofs_more.valley goes
    over the ribs, and from the street that looks like a flap of tin. sides are the two roofs: which way each looks, which way it runs level, how wide
    the strip is there. 12 triangles."""
    foot, head = np.array(foot, float), np.array(head, float)
    for n, level, wide in sides:
        inner = [foot + (head - foot) * t + np.multiply(n, lift) for t in (0, .2, .8, 1)]
        outer = [p + np.multiply(level, wide * w) for p, w in zip(inner, (.3, 1, 1, .1))]
        m.quads("seam", [facing((inner[j], outer[j], outer[j + 1], inner[j + 1]), np.asarray(n)) for j in range(3)], tint=tint, vary=.02)


def nested(m, half, front, slope, style, over):
    """A small gable that runs back into the slope of a big roof with the same waved tin and the same pitch. Its sheets go in under those of the big one,
    wave on wave; roofs_more.winged lays a strip as thick as a plank over that line. x runs out to its front, the big slope passes through 0, 0, 0 and falls
    that way. half is from its ridge to its eaves."""
    top = half * slope
    planes = [[(front, half, 0), (0, half, 0), (-half, 0, top), (front, 0, top)], [(0, -half, 0), (front, -half, 0), (front, 0, top), (-half, 0, top)]]
    for s, p in zip((1, -1), planes):
        roofs.dress(m, style, p, slope, over), roofs.barge(m, (front, s * half, 0), (front, 0, top), style, 1, .19)
    roofs.cap(m, style.finish, (-half, 0, top + .008), (front + .02, 0, top + .008), roofs.normal(planes[1]), roofs.normal(planes[0]), style.tint)
    box(m, "gloss", (front + .002, -.05, top - .247), (front + .038, .05, top + .004), bevel=.003, tint=style.trim)          # a block where its two boards meet


def fitted(line, a, b, lift=.06):
    """How wall() is cut to fit under a folded roof where it runs from y = a to y = b: its height left and right, and the corners between."""
    y, z = np.array(line, float).T
    at = lambda v: float(np.interp(v, y[::-1], z[::-1])) + lift
    inner = sorted(((abs(v - a), at(v)) for v in y if min(a, b) + .01 < v < max(a, b) - .01), reverse=True)
    return dict(high=at(a), end=at(b), crown=inner)


def rafters(m, x0, x1, a, b, gap=.75, tint="haint"):
    """The undersides of a porch roof's rafters from a up to b, each (y, z) on the roof's lower face."""
    for x in np.linspace(x0, x1, max(2, round(abs(x1 - x0) / gap) + 1)):
        beam(m, "paint", (x, a[0], a[1] - .045), (x, b[0], b[1] - .045), .045, .09, bevel=0, hide="t", tint=tint, vary=.05)


def bullnose(m, w, d, high, low, tint, under="white", gap=.42, thick=.035):
    """A tin roof over a porch that curls down at its edge. It leaves the wall along y = 0 at height high and comes down to low at y = d. Closed along its
    edge and at its ends, which roofs_more.porch_roof is not. 800 triangles for five metres."""
    line = np.array(roofs_more.BENDS["bull"])[::-1] * (d, low - high) + (0, high)          # from the foot up
    way = unit(np.gradient(line, axis=0))
    out = np.stack([way[:, 1], -way[:, 0]], -1)
    at = lambda xs, lift: np.array([[(x, *(p + o * h)) for x, h in zip(xs, np.broadcast_to(lift, len(xs)))] for p, o in zip(line, out)])
    stops = np.linspace(w / 2, -w / 2, round(w / gap) + 1)
    for a, b in zip(stops, stops[1:]):
        m.grid("seam", at((a, a - .008, a - .016, b), (0, .032, 0, 0)), None, tint=tint, vary=.05)
    m.grid("paint", at(np.linspace(-w / 2, w / 2, 6), -thick), None, tint=under)
    (a, b), (c, d) = line[-1] - out[-1] * thick, line[-1]          # its head is closed too: it stands out past the corners of the house
    m.quads("paint", [[(-w / 2, a, b), (w / 2, a, b), (w / 2, c, d), (-w / 2, c, d)]], tint=under)
    rod(m, "seam", (-w / 2 - .02, *(line[0] - out[0] * thick / 2)), (w / 2 + .02, *(line[0] - out[0] * thick / 2)), thick * .62, 7, tint=tint)
    for x in np.linspace(-w / 2, w / 2, round(w / .8) + 1):
        end = abs(x) > w / 2 - .05          # the two at the ends are boards that close the gap between sheets and ceiling
        a, b = (-.014, .1) if end else (thick - .01, thick + .055)
        sweep(m, "gloss", [(a, -.02), (b, -.02), (b, .02), (a, .02)], [(x, *p) for p in line[::-1]], up=(1, 0, 0), tint=under)


# at their edges -----------------------------------------------------------------------------------------------

def drain(m, x0, x1, z, at, over=.35, foot=.08, tint="white", butt=None):
    """A gutter under an eave, in the frame of the wall below: from x0 to x1, the eave's upper edge at z and standing out by over. Its pipe comes
    down at `at`, if that isn't None, and into a drum if butt names one: nobody here lets rain run away."""
    y, low = -over - .016, props.PROPS[butt][2] if butt else foot
    sweep(m, "seam", [(0, -.1), (.075, -.1), (.105, -.06), (.11, 0), (.1, 0), (.095, -.055), (.07, -.09), (0, -.09)], [(x0, y, z - .03), (x1, y, z - .03)], limit=25, tint=tint)
    if at is None:
        return
    path = [(at, y - .055, z - .125), (at, y - .055, z - .2), (at, -.06, z - .2 - over * .8), (at, -.06, low + .2), (at, -.24, low + .03)]
    tube(m, "steel", bend(path, .06, 2), .034, 6, tint=tint)
    if butt:
        props.prop(m, butt, at, -.36, 0, turn=m.rnd(0, 360), light=True)


def scales(m, outline, tint="white", holes=(), wide=.16, step=.135, age=.5):
    """Shingles with their ends sawn round over a wall or a gable, in a wall's frame. 5 triangles each, 46 to a square metre."""
    shape = np.asarray(outline, float)
    z0, z1 = shape[:, 1].min(), shape[:, 1].max()
    _flat(m, shape, -.002, shape, "#8a7a68")          # the boards they are nailed to, which close the slits between them
    a = np.linspace(math.pi, 2 * math.pi, 5)
    foot = np.stack([np.cos(a) * wide * .485, np.sin(a) * wide * .42 + wide * .42], -1)
    for row, low in enumerate(np.arange(z0, z1 - .03, step)):
        x0, x1 = span(shape, min(low + 1e-3, z1 - 1e-3)) or (0, 0)
        for x in np.arange(x0 + wide * (.5 if row % 2 else 1.), x1 + wide * .5, wide):
            whole = clip(np.concatenate([foot, [(wide * .485, step * 1.5), (-wide * .485, step * 1.5)]]) + (x, low), shape)
            for piece in _beside(whole, [h for h in holes if h[1] - step * .6 < low < h[3] - step * .75]):
                y = -.026 + .02 * (piece[:, 1] - low) / (step * 1.5)
                m.put("paint", np.stack([piece[:, 0], y, piece[:, 1]], -1), [(0, k, k + 1) for k in range(1, len(piece) - 1)], uv=piece[:, ::-1] + m.dice.uniform(0, 5, 2),
                      tint=tint, vary=.07 + .05 * age)


def _beside(piece, holes):
    """What is left of a shingle beside the holes in its row: the part to the left of them and the part to the right."""
    left = [piece]
    for a, _, b, _ in holes:
        left = [clip(p, np.array([(u, -9), (v, -9), (v, 99), (u, 99)], float)) for p in left for u, v in ((-99, a), (b, 99)) if len(p) > 2]
    return [p for p in left if len(p) > 2]


def sunburst(m, wide, rise, x=0., z=0., tints=("royal", "white"), n=13, sun="yellow", y=-.03, age=.5):
    """A sun coming up in a gable, as the carpenters here like to make it: boards that fan out from the middle of its foot. In a wall's frame, its foot
    from x to x + wide. 120 triangles."""
    shape, turns = np.array([(0, 0), (wide, 0), (wide / 2, rise)]), np.linspace(0, math.pi, n + 1)
    disc = np.stack([np.cos(turns), np.sin(turns)], -1)
    for k in range(n):
        way = np.array([math.cos(turns[k:k + 2].mean()), math.sin(turns[k:k + 2].mean())])
        ray = clip(np.concatenate([[(0, 0)], disc[k:k + 2] * wide]) + (wide / 2, 0), shape)
        _flat(m, ray + (x, z), y - .008 * (k % 2), np.stack([ray @ way, ray @ (-way[1], way[0])], -1), tints[k % 2], .07 + .05 * age)
    _flat(m, disc * min(.17 * wide, .42 * rise) + (x + wide / 2, z), y - .016, disc, sun)
    beam(m, "gloss", (x + .1, y - .012, z), (x + wide - .1, y - .012, z), .13, .04, up=(0, -1, 0), bevel=.004, tint=tints[1])


def _flat(m, shape, y, uv, tint, vary=0.):
    """A convex board of no thickness standing in a wall's frame at y."""
    m.put("paint", np.stack([shape[:, 0], np.full(len(shape), y), shape[:, 1]], -1), [(0, k, k + 1) for k in range(1, len(shape) - 1)], uv=uv + m.dice.uniform(0, 5, 2), tint=tint, vary=vary)

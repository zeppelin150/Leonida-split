"""What belongs to small houses' roofs: gablets, roofs folded more than once, a patio's, slats, round shingles and suns for their gables, a gutter that fills a
drum, old tin mended with what was at hand, and canvas on four poles. Gables are drawn in a wall's frame: x along, z up, outside is -y."""
import math

import numpy as np

from shop.colour import shade
from shop.mesh import unit
from shop.outline import clip, oblong, span, upright
from shop.solids import beam, box, rod, sweep, tube

from . import cloth, props, roofs
from .fittings import bend
from .names import Names
from .rooftop import spots, tyre
from .rooftop_foot import EVEN, HIGH, LIES
from .sheets import LEAD
from .walls import aside
from .wear import STREAKS, patches, stain, weathered

POLE = "#d8bd98"                # peeled trunks


# whole roofs --------------------------------------------------------------------------------------------------

def gablet(m, w, d, z, rise, style=None, over=.35, cut=1.15, lap=.17, slats="white"):
    """A hip roof over a building w by d whose ends stop short of the ridge at a small gable with slats, which lets the hot air out. cut is half that gable's
    width, lap how far the roof stands over it. Gives the corners of its slopes, the long ones first. 8 by 6 m: 4,300 triangles in seam, plain 1,500."""
    if w < d:
        with m.at(turn=90):
            return roofs.turned(gablet(m, d, w, z, rise, style, over, cut, lap, slats))
    style = style or roofs.Style("seam", "silver")
    k, ex, ey, c = rise / (d / 2), w / 2 + over, d / 2 + over, cut - lap
    rim, low, top = ex - ey + cut, z + style.thick - over * k, z + style.thick + rise
    high = top - cut * k
    long = [(ex, ey, low), (-ex, ey, low), (-rim, cut, high), (-rim, 0, top), (rim, 0, top), (rim, cut, high)]
    end = [(ex, -ey, low), (ex, ey, low), (rim - lap, c, high + lap * k), (rim - lap, -c, high + lap * k)]
    for turn in (0, 180):
        with m.at(turn=turn):
            style.lay(m, long), style.lay(m, end)
            _gablet_end(m, style, long, end, k, slats)
    _eaves(m, long[:2] + _behind(long[:2]), k, over, style)
    roofs.cap(m, style.finish, (-rim - .02, 0, top), (rim + .02, 0, top), unit((0, k, 1.)), unit((0, -k, 1.)), style.cap or style.tint)
    return [long, _behind(long), end, _behind(end)]


def _behind(points):
    """The same points half a turn round the middle."""
    return [(-x, -y, z) for x, y, z in points]


def _gablet_end(m, style, long, end, k, slats):
    """The caps up two hips, the boards up the small gable over them, and its slats."""
    for t in (1, -1):
        foot, head, top = ((x, t * y, v) for x, y, v in (long[0], long[5], long[4]))
        roofs.cap(m, style.finish, foot, head, unit((0, t * k, 1.)), unit((k, 0, 1.)), style.cap or style.tint, level=True)
        roofs.barge(m, head, top, style, 1, .13)
    (x, half, z), _ = end[2:]
    with m.along((x, -half), (x, half), z):
        louvres(m, 2 * half, half * k, slats, plain=style.plain)


def _eaves(m, corners, k, over, style):
    """The board round the eaves of a roof with hips, in one run, and the rafters' ends."""
    roofs.eaves(m, corners, tint=style.trim, **style.edge)
    for a, b in zip(corners, corners[1:] + corners[:1]):
        if style.open:
            roofs.tails(m, a, b, k, over, .9 if style.plain else .6, tint=style.under, hips=1., plain=style.plain)


def clipped(m, w, d, z, rise, style=None, over=.4, rake=.35, clip=.4, ends=(1, -1)):
    """A gable roof over a building w by d, its ridge along x, whose gables end in a small slope of their own instead of a point, so that no storm gets hold
    of them. clip is how much of the rise is cut off, ends which gables are (1 the one at +x). Gives the corners of its slopes: front, back and the ends. The
    wall below such an end is clipped_wall. 8 by 6 m: 3,900 triangles in seam, plain 1,200."""
    style = style or roofs.Style("shingle", "#8d7f74")
    k, e, r, t = rise / (d / 2), d / 2 + over, w / 2 + rake, d / 2 * clip
    low, top, back = z + style.thick - over * k, z + style.thick + rise, t / CLIPPED          # back: how far in along the ridge a small slope reaches
    at = {s: [(s * r, t, top - rise * clip), (s * (r - back), 0, top)] if s in ends else [(s * r, 0, top)] for s in (1, -1)}
    front = [(r, e, low), (-r, e, low), *at[-1], *at[1][::-1]]
    behind = [(x, -y, h) for x, y, h in front]
    slopes = [front, [behind[1], behind[0], *behind[:1:-1]]]
    for p in slopes:
        roofs.dress(m, style, p, k, over)
    for s, line in at.items():
        x, t, high = line[0]
        for side in (1, -1):
            roofs.rim(m, (x, side * e, low), (x, side * t, high), style, s)
        slopes += _clipped_end(m, style, slopes, line, s)
    roofs.cap(m, style.finish, (*at[-1][-1][:2], top + .008), (*at[1][-1][:2], top + .008), *map(roofs.normal, slopes[:2]), style.cap or style.tint, under=style.below)
    return slopes


CLIPPED = 1.15                # how much steeper the small slopes are than the long ones


def _clipped_end(m, style, slopes, line, s):
    """The small slope over one end, the board at its foot and the strips over its two hips. Where the gable keeps its point, the block there."""
    if len(line) < 2:
        roofs.knot(m, line[0][0], s, line[0][2], style.trim)
        return []
    (x, t, low), head = line
    p = [(x, -s * t, low), (x, s * t, low), head]
    style.lay(m, p)
    roofs.fascia(m, p[0], p[1], .16, tint=style.trim, **{**style.edge, "gutter": None})
    for side, long in ((1, slopes[0]), (-1, slopes[1])):
        up = (0, 0, .004 * (side > 0))
        roofs.cap(m, style.finish, np.add((x, side * t, low), up), np.add(head, up), roofs.normal(long), roofs.normal(p), style.cap or style.tint, level=True, under=style.below)
    return [p]


def clipped_wall(d, rise, clip=.4, rake=.35, into=.06):
    """The corners of the wall below a cut end of clipped, in a wall's frame: x along it from 0 to d, z up from where the roof sits. It goes up into the roof by into."""
    half = max(d / 2 * clip - rake * CLIPPED, 0.)
    return np.array([(0, 0), (d, 0), (d, into), (d / 2 + half, into + rise * (1 - 2 * half / d)), (d / 2 - half, into + rise * (1 - 2 * half / d)), (0, into)])


def folded(m, w, line, style=None, rake=.34, over=.35):
    """A roof over a building w wide whose slope changes where line says: the tops of the walls under it as (y, z), from the front to the back. Steep to the
    street and flat over the porch, or long to the back, as people made them who built on twice. style may be several, one to a slope. Gives the corners of
    its slopes, the front one first. 7 by 10 m in four slopes: 4,100 triangles in seam, plain 1,300."""
    styles = style if isinstance(style, tuple) else (style or roofs.Style("seam", "silver"),) * (len(line) - 1)
    r, (y, z), slopes = w / 2 + rake, np.array(line, float).T, []
    k = np.diff(z) / -np.diff(y)          # how steeply each part rises towards the back
    points = np.stack([y + np.r_[over, 0 * y[2:], -over], z + styles[0].thick + np.r_[-over * k[0], 0 * y[2:], over * k[-1]]], -1)
    for j, look in enumerate(styles):
        s = 1 if k[j] > 0 else -1          # it looks to the front, or to the back
        foot, head = points[j:j + 2][::s]
        slopes.append(_strip(r, s, foot, head))
        under = (s * np.r_[0, k, 0])[j + 1 + s] > abs(k[j])          # it goes in under a steeper one above it
        laid = _strip(r, s, foot, head + unit(head - foot) * .04 * under)
        roofs.dress(m, look, laid, abs(k[j]), over) if j in (0, len(k) - 1) else look.lay(m, laid)
    for at, a, b in zip(points[1:], slopes, slopes[1:]):
        _fold(m, r + .02, at, roofs.normal(a), roofs.normal(b), styles[0])
    for s in (1, -1):
        _verge(m, [(s * r, *p) for p in points[::s]], s, styles[0])
    return slopes


def _strip(r, s, foot, head):
    """The corners of a slope from -r to r that looks to the front (s = 1) or to the back (-1), from its foot (y, z) to its head."""
    return [(s * r, *foot), (-s * r, *foot), (-s * r, *head), (s * r, *head)]


def _fold(m, r, at, front, back, style):
    """What lies over the line where one slope ends and the next begins: a cap on a ridge, a strip of flashing in a hollow."""
    a, b, paint = np.array([-r, *at]), np.array([r, *at]), style.cap or style.tint
    if front[1] > back[1]:
        roofs.cap(m, style.finish, a + (0, 0, .004), b + (0, 0, .004), front, back, paint)
    elif style.finish not in ("shingle", "paleshingle", "shake", "tin"):          # shingles bend, sheets need a strip where the upper ones end
        up = (front + back) * (.02 if style.finish in ("corrugated", "milky") else .012)
        beam(m, "seam", a + up, b + up, .16, .014, up=up, bevel=0, cut=3., hide="b", tint=paint)


def _verge(m, line, s, style, high=.2):
    """The board up one end of a folded roof and the strip of metal over it, each in one run, so that no wedge gapes where the slope changes."""
    if style.finish == "claytile" or style.sawn:
        for a, b in zip(line, line[1:]):
            roofs.barge(m, *((a, b) if a[2] < b[2] else (b, a)), style, s)
        return
    line = np.array(line)
    line[0], line[-1] = line[0] + unit(line[0] - line[1]) * .02, line[-1] + unit(line[-1] - line[-2]) * .02
    board = [(-high, -.015), (-.002, -.015), (-.002, .015), (-high, .015)] if style.plain else [(-high, -.015), (-.002, -.015), (-.002, .015), (-high + .004, .015), (-high, .011)]
    sweep(m, "gloss", board, line, (s, 0, 0), cut=3., tint=style.trim, vary=.03)
    sweep(m, "seam", [(-.006, -.082), (.025, -.082), (.025, .018), (-.006, .018)], line, (s, 0, 0), cut=6., tint=style.metal or "silver")


def patio(m, w=4.2, d=3., high=2.75, low=2.3, finish="milky", tint=None, wood="white", posts=2, age=.5, over=.3, gap=.8, how=None, plain=False):
    """A lean-to roof over a patio, its sheets on rafters and battens with nothing under them: it leaves a wall along y = 0 at height high, comes down to low at
    y = d, and stands out over its posts by over. finish: milky lets the light through; corrugated is tin, and how=dict(mix=(("milky", None, .25),)) puts a few
    skylights in it. wood="bare" is unpainted. posts=0 for brackets or walls of your own. 2,300 triangles, plain 400."""
    if finish not in ("milky", "corrugated"):
        raise ValueError(f"a patio has no boards under its roof, and {finish!r} has no underside: take milky or corrugated, or roofs.shed and a Style of {finish!r}")
    k, far = (high - low) / d, d + over
    corners = [(w / 2, far, high - far * k), (-w / 2, far, high - far * k), (-w / 2, .01, high - .01 * k), (w / 2, .01, high - .01 * k)]
    roofs.cover(m, finish, corners, tint, **{"age": age, "plain": plain, **({} if finish == "milky" else {"under": True}), **(how or {})})
    _laths(m, w, far, high, k, gap * (1 + .5 * plain), wood, plain)
    timber = _timber(m, wood, plain)
    timber((-w / 2, .02, high - .16), (w / 2, .02, high - .16), .04, .14)
    timber((-w / 2, d - .06, low - .19), (w / 2, d - .06, low - .19), .07, .14)
    for x in np.linspace(-w / 2 + .12, w / 2 - .12, posts) if posts else ():
        timber((x, d - .06, 0), (x, d - .06, low - .26), .09, .09, up=(0, 1, 0))
    flap = [(0, .03), (.16, .028 - .16 * k), (.16, .034 - .16 * k), (.005, .07), (0, .07)]          # a strip of lead where the wall begins
    sweep(m, "seam", flap, [(w / 2, 0, high), (-w / 2, 0, high)], cut=9., tint=LEAD)


def _timber(m, wood, plain):
    """What draws one timber in that paint, sharp-edged for a light roof."""
    look = dict(tint=None if wood == "bare" else wood, bevel=0 if plain else .005, cut=9. if plain else 1.2)
    return lambda *at, **how: beam(m, "bare" if wood == "bare" else "paint", *at, **look, **how)


def _laths(m, w, far, high, k, gap, wood, plain):
    """Rafters down a slope that falls by k from high at y = 0, and battens across them, close under its sheets."""
    timber = _timber(m, wood, plain)
    for y in np.linspace(.12, far - .1, max(2, round(far / 1.1) + 1)):
        timber((-w / 2 + .01, y, high - y * k - .02), (w / 2 - .01, y, high - y * k - .02), .045, .035, up=(0, k, 1))
    for x in np.linspace(-w / 2 + .05, w / 2 - .05, max(2, round(w / gap) + 1)):
        timber((x, .012, high - .012 * k - .085), (x, far - .04, high - (far - .04) * k - .085), .045, .095)


class Worn(roofs.Style):
    """A sheet roof that has aged as they do by the sea, and not in spots all over: dirt runs down it from the ridge, rust sits along the eave, where the
    water stands, and under a nail here and there. streaks and rust say how much. peel is what shows where the paint has come off, and how much of it has:
    ("#b9b4a6", .4). Use it wherever a Style is asked for."""

    def __init__(self, finish="seam", tint="silver", streaks=.7, rust=.5, peel=None, **look):
        super().__init__(finish, tint, **{"age": .12, **look})
        self.streaks, self.rust, self.peel = streaks, rust, peel

    def lay(self, m, corners):
        super().lay(m, corners)
        wide, lift = SHEET.get(self.finish, (.42, 0))
        with roofs.laid(m, corners) as flat, m.at(z=lift):
            (x0, _), (x1, high) = flat.min(0), flat.max(0)
            stops = np.linspace(x0, x1, max(2, round((x1 - x0) / wide)) + 1)
            for a, b in zip(stops + .03, stops[1:] - .03):
                self._run(m, a, b, np.array([upright(flat, a), upright(flat, b)]))
            a, b = span(flat, min(.5, high * .4))
            with m.at(tip=-90):
                if self.peel:
                    patches(m, "chips", a + .05, b - .05, .02, high * .96, self.peel[1], -.006, self.peel[0], roofs.beyond(flat), big=.8)
                patches(m, "rustspots", a + .05, b - .05, .005, min(.6, high * .5), self.rust * .5, -.006, low=self.rust)

    def _run(self, m, a, b, ends):
        """What the rain has drawn on one sheet, which goes from a to b and has these ends below and above."""
        low, top = ends[:, 0].max(), ends[:, 1].min()
        for share in (.55, 1.) if m.chance(.4) else (1.,):
            _down(m, a, b, ends, share * m.rnd(.55, 1.), .01 + .001 * (share < 1), m.rnd(), min(1., self.streaks * m.rnd(.3, 1.4)))
        if m.chance(self.rust * .35) and top - low > .55:          # a short piece has no room for one
            with m.at(tip=-90):
                stain(m, "rustrun", m.rnd(a, b), m.rnd(low + .5, top), .16, m.rnd(.3, .6), .8, -.0085)


def rained(m, slopes, on="shingle", much=.5, moss=.25):
    """What years of rain leave on any roof, laid over its slopes when they are done: long dark streaks down from the ridge, soft grey patches that never line
    up with its sheets or its courses, and moss along the foot, which moss makes more of. much says how dark all of it is. on is the covering, one even
    enough to show it (rooftop_foot.EVEN). slopes: what hip, gable and shed give back, in the frame they were drawn in. 2 triangles a mark, 30 a slope."""
    for corners in slopes if on in EVEN else ():
        with roofs.laid(m, corners) as flat, m.at(z=LIES[on]):
            size, high = np.ptp(flat[:, 0]) * flat[:, 1].max(), flat[:, 1].max()
            for k in range(round(size * .1)):
                wide, tall = m.rnd(1., 2.3), m.rnd(.8, 1.9)
                for x, y in filter(None, spots(m, flat, [(wide, min(tall, high * .8))], -.05)):
                    stain(m, "soot", x, y, wide, tall, min(1., much * m.rnd(.5, 1.1)), .0025 * (k % 3), flat=True)
            _streaked(m, flat, much)
            foot = [(x, y * min(1., .9 / high)) for x, y in flat]          # moss grows low down, where it stays wet
            for x, y in filter(None, spots(m, foot, [(1.1, .3)] * round(np.ptp(flat[:, 0]) * moss), -.06)):
                stain(m, "moss", x, y, m.rnd(.7, 1.5), m.rnd(.26, .5), min(1., .2 + much), .0105, flat=True)


def _streaked(m, flat, much):
    """Runs of streaks over a slope, each from the ridge or the hip above it, with gaps between them."""
    stops = np.linspace(flat[:, 0].min(), flat[:, 0].max(), max(2, round(np.ptp(flat[:, 0]) / 1.2)) + 1)
    for a, b in zip(stops + .02, stops[1:] - .02):
        ends = np.array([upright(flat, a), upright(flat, b)])
        if m.chance(.7) and np.ptp(ends, 1).max() > .5:
            _down(m, a, b, ends, m.rnd(.5, 1.), .0085, m.rnd(), min(1., much * m.rnd(.7, 1.9)), (b - a) / 6)


def _down(m, a, b, ends, share, lift, u, strength, wide=.07):
    """Streaks on a strip of a slope from a to b, down from its upper end, however that slants, over share of its length. ends: where the strip begins and
    where it ends, at a and at b."""
    foot, (v0, v1) = ends[:, 1] - (ends[:, 1] - ends[:, 0]) * share, STREAKS
    m.quads("atlas_grime", [[(a, foot[0], lift), (b, foot[1], lift), (b, ends[1, 1], lift), (a, ends[0, 1], lift)]],
            [(u, v0 + .004), (u + wide, v0 + .004), (u + wide, v1 - .004), (u, v1 - .004)], fade=strength)


def reshingled(m, corners, x, y, wide=1.8, rows=6, tint="#a8a196", stuff="asphalt", plain=False):
    """Where a storm took the shingles of a slope and new ones were nailed on in a colour that was nearly right: so many courses, ragged at both ends, in line
    with the old ones. x is its left end from the eave's left end, y how far up the slope. plain and stuff (paleasphalt) as the roof has them. 4 triangles a piece."""
    step, faces, lips = .145 * (1 + plain), [], []
    for low in (round(y / step) + np.arange(rows)) * step - .005:
        cuts = np.linspace(x + .3 * round(m.rnd(0, 2)), x + wide - .3 * round(m.rnd(0, 2)), max(2, round(wide / .9) + 1))
        for a, b in zip(cuts, cuts[1:]):
            faces.append([(a, low, .0165), (b, low, .0165), (b, low + step, .0055), (a, low + step, .0055)])
            lips.append([(a, low, 0), (b, low, 0), (b, low, .0165), (a, low, .0165)])
    faces, tone = np.array(faces), np.repeat([weathered(m, tint, .06) for _ in faces], 4, 0)
    with roofs.laid(m, corners):
        m.quads(stuff, faces, faces[..., :2] * (1, .125 / step) + (m.rnd(0, 5), 0), tint=tone)
        m.quads(stuff, np.array(lips), np.array(lips)[..., ::2], tint=tone * .55)


def tarped(m, corners, x, y, w=2.6, h=1.9, tint="royal", on="shingle", gap=.85, plain=False):
    """A tarpaulin over the place where the rain came in, nailed down under laths, as on many a roof here in the months after a storm. x is its left end from
    the eave's left end, y its foot up the slope, on the covering. Over a ridge lay one on either slope, each up to it. 200 triangles, plain 110."""
    s, t = np.meshgrid(np.linspace(0, 1, 5 if plain else 11), np.linspace(1, 0, 4 if plain else 8))
    inner = (np.abs(s - .5) < .49) & (np.abs(t - .5) < .49)
    flap = m.dice.normal(0, .012, (2, *s.shape)) * ~inner
    high = .006 + inner * (.014 + .012 * np.sin(s * w * 7 + t * 5) * np.sin(t * h * 5) + m.dice.uniform(0, .008, s.shape))
    with roofs.laid(m, corners), m.at(x, y, HIGH.get(on, .02)):
        cloth.sheet(m, np.stack([s * w + flap[0], t * h + flap[1], high], -1), "tarp", tint)
        for v in (.09, h - .09):
            _lath(m, (-.05, v), (w + .06, v), .045)
        for u in np.linspace(.07, w - .07, max(2, round(w / gap) + 1)):
            _lath(m, (u, -.04), (u, h + .05), .041)


def _lath(m, a, b, z):
    """A lath of new wood on a roof, nailed down a little askew."""
    beam(m, "bare", (a[0] + m.rnd(-.02, .02), a[1] + m.rnd(-.02, .02), z), (*b, z), .055, .022, up=(0, 0, 1), bevel=0, cut=3., hide="b", tint="#cbb48f", vary=.1)


SHEET = dict(crimp=(.61, 0), corrugated=(.8, .021), tin=(.72, .007))          # how wide the sheets are, and how far over the slope's plane what lies on them has to be


# in gables ----------------------------------------------------------------------------------------------------

def louvres(m, w, h, tint="white", gap=.075, plain=False):
    """A triangle of slats for the head of a gable, w wide and h high, standing on 0 with its left corner at 0, and the dark of the loft behind. 12 triangles a
    slat. A rectangle of them is machines.louvres, or stone.Louvre as an opening in a wall."""
    for y, order in ((.05, (0, 1, 2)), (.052, (0, 2, 1))):          # from inside too, or a roof over a pavilion would have a hole there
        m.put("dark", [(0, y, 0), (w, y, 0), (w / 2, y, h)], [order], tint=(.16, .16, .16))
    gap *= 1 + .5 * plain
    for z in np.arange(.05, h - .12, gap):
        half = w / 2 * (1 - (z + .07) / h)          # short of the roof, or their ends come out through it
        beam(m, "gloss", (w / 2 - half, 0, z), (w / 2 + half, 0, z), .075, .012, up=(0, -.6, .8), bevel=0, cut=3., tint=tint, vary=.04)
    beam(m, "gloss", (.12, -.01, .015), (w - .12, -.01, .015), .05, .06, bevel=0 if plain else .003, cut=3., tint=tint)


# The sawn ends of shingles: across, in widths from the middle, and up from the foot.
ENDS = Names("ends of shingles", dict(round=[(.485 * math.cos(a), .42 * (1 + math.sin(a))) for a in np.linspace(math.pi, 2 * math.pi, 5)], hex=[(-.485, .42), (-.24, 0), (.24, 0), (.485, .42)],
            point=[(-.485, .5), (0, 0), (.485, .5)], square=[(-.485, 0), (.485, 0)]))


def scales(m, outline, tint="white", holes=(), wide=.16, step=.135, age=.5, kind="round", plain=False):
    """Shingles with sawn ends over a gable or a wall, in its frame. outline is convex, holes (x0, z0, x1, z1) stay free. kind: round, hex, point or square, or
    several, which the courses take by turns, as the old carpenters liked it; tint too may be several. 240 triangles a square metre, plain 90: larger ones."""
    shape, kinds, tints = np.asarray(outline, float), _several(kind), _several(tint)
    if plain:
        wide, step, kinds = wide * 1.5, step * 1.5, ["hex" if k == "round" else k for k in kinds]
    z0, z1 = shape[:, 1].min(), shape[:, 1].max()
    _board(m, shape, -.002, shade(tints[0], .55))          # the boards they are nailed to, which close the slits between them
    for row, low in enumerate(np.arange(z0, z1 - .03, step)):
        whole = np.array(ENDS[kinds[row % len(kinds)]] + [(.485, step * 1.5 / wide), (-.485, step * 1.5 / wide)]) * wide
        x0, x1 = span(shape, min(low + 1e-3, z1 - 1e-3)) or (0, 0)
        for x in np.arange(x0 + wide * .5 * (row % 2), x1 + wide * .5, wide):
            for piece in _beside(clip(whole + (x, low), shape), holes):
                _board(m, piece, -.026 + .02 * (piece[:, 1] - low) / (step * 1.5), tints[row % len(tints)], .07 + .05 * age, (0., 1.))


def _board(m, shape, y, tint, vary=0., grain=(1., 0.), thick=0.):
    """A convex board standing in a wall's frame with its face at y and its grain along (x, z). It has edges if it is thick metres deep."""
    shape, along = np.asarray(shape, float), np.array([grain, (-grain[1], grain[0])]).T
    at = lambda p, by: np.stack([p[:, 0], np.broadcast_to(y + by, len(p)), p[:, 1]], -1)
    look = dict(tint=tint, vary=vary)
    m.put("paint", at(shape, 0), [(0, k, k + 1) for k in range(1, len(shape) - 1)], uv=shape @ along + m.dice.uniform(0, 5, 2), **look)
    if thick:
        to = np.roll(shape, -1, 0)
        m.quads("paint", np.stack([at(shape, thick), at(to, thick), at(to, 0), at(shape, 0)], 1), **look)


def _several(what):
    return what if isinstance(what, (tuple, list)) else (what,)


def _beside(piece, holes):
    """What is left of a shingle round the holes: the parts to the left, to the right, below and above."""
    left = [piece]
    for a, low, b, top in holes:
        if len(piece) > 2 and (piece.min(0) < (b, top)).all() and (piece.max(0) > (a, low)).all():
            x = (a + b) / 2
            around = oblong(200, 400, a - 100), oblong(200, 400, b + 100), oblong(b - a, 200, x, low - 100), oblong(b - a, 200, x, top + 100)
            left = [clip(p, side) for p in left for side in around]
    return [p for p in left if len(p) > 2]


def sunburst(m, outline, at=None, tints=("royal", "white"), n=13, sun="yellow", r=None, y=-.03, age=.5):
    """A sun coming up in a gable, as the carpenters of the islands like to make it: boards that fan out to a convex outline in a wall's frame from the middle
    of its foot, or from at, which may be the corner of a porch. r is the sun's size. 90 triangles."""
    shape = np.asarray(outline, float)
    foot = shape[shape[:, 1] < shape[:, 1].min() + .01, 0]
    at = np.array([foot.mean(), shape[:, 1].min()] if at is None else at, float)
    way = shape[np.linalg.norm(shape - at, axis=1) > .01] - at
    mid = math.atan2(*way.mean(0)[::-1])
    a = (np.arctan2(way[:, 1], way[:, 0]) - mid + math.pi) % (2 * math.pi) - math.pi
    turns, far = mid + np.linspace(a.min(), a.max(), n + 1), 2 * np.abs(way).max() + .1
    r, disc = r or .33 * np.sort(np.linalg.norm(way, axis=1))[0], np.stack([np.cos(turns), np.sin(turns)], -1)
    for k in range(n):
        by, grain = .04 * (k % 2 == 0), (disc[k] + disc[k + 1]) / 2          # the lower ones reach under those beside them
        ray = clip(at + np.array([(0, 0)] + [(math.cos(t) * far, math.sin(t) * far) for t in (turns[k] - by, turns[k + 1] + by)]), shape)
        _board(m, ray, y - .012 * (k % 2), tints[k % 2], .07 + .05 * age, grain / np.linalg.norm(grain), .012 * (k % 2))
    _board(m, clip(np.concatenate([[at], at + disc * r]), shape), y - .03, sun, thick=.024)


# at their eaves -----------------------------------------------------------------------------------------------

def drain(m, x0, x1, z, at=None, over=.35, foot=.08, tint="white", butt=None, ground=0., plain=False):
    """A gutter under an eave, in the frame of the wall below: from x0 to x1, the eave's upper edge at height z and standing out by over. at: where its pipe
    comes down, to foot above the ground, or into what butt names, for nobody on the islands lets rain run away: "drum" is an oil drum full of water (370 triangles,
    plain 72), else a prop such as drum_plastic. The gutter has 40 triangles, its pipe 150, plain 30 and 40."""
    y, ring = -over - .016, roofs.TROUGH[[0, 1, 2, 3, 4, 7]] if plain else roofs.TROUGH
    sweep(m, "seam", ring, [(x0, y, z - .03), (x1, y, z - .03)], limit=25, cut=4., tint=tint)
    if at is None:
        return
    _pipe(m, at, y - .055, z - .125, ground + (foot if not butt else .9 if butt == "drum" else props.PROPS[butt][2] + .03), tint, plain)
    if butt == "drum":
        from .yard_more import drum          # fetched here, because that file builds on this one's neighbours
        drum(m, at, -.36, ground, fill="water", plain=plain)
    elif butt:
        props.prop(m, butt, at, -.36, ground, turn=m.rnd(0, 360), light=True)


def _pipe(m, x, y, top, low, tint, plain):
    """The pipe from a gutter at y back to the wall, down it, and out over what it fills."""
    path = [(x, y, top), (x, y, top - .075), (x, -.06, top - .07 + (y + .06) * .8), (x, -.06, low + .17), (x, -.24, low)]
    tube(m, "steel", path if plain else bend(path, .06, 2), .034, 4 if plain else 6, tint=tint)
    for share in () if plain else (.2, .8):          # straps
        h = low + .25 + (top - low - .8) * share
        box(m, "steel", (x - .042, -.1, h), (x + .042, 0, h + .03), 0, tint=tint)


# old tin and canvas -------------------------------------------------------------------------------------------

def patched(m, flat, tint=None, age=.7, loads=True, tarp="royal", boards=0):
    """Old tin in sheets that never matched, mended with what was at hand: odd sheets on top, tyres and blocks, a tarpaulin roped down, and so many boards of
    new plywood, still yellow, over what the last storm took. In a Style: how=dict(boards=1). 200 triangles a square metre."""
    mix = (("rust", None, .26), ("duct", "#8f8c84", .26), ("seam", "haint", .1), ("seam", "oxblood", .07))
    roofs.corrugated(m, flat, tint, mix=mix, ragged=.09, age=age, under="foot")
    (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
    size, w, h = (x1 - x0) * (y1 - y0), min(2.3, (x1 - x0) * .42), min(1.7, (y1 - y0) * .6)
    taken = [(*at, w, h) for at in spots(m, flat, [(w, h)] if tarp and size > 6 else [], .1) if at]
    for x, y, *_ in taken:
        _blanket(m, x, y, w, h, tarp, y0, y1)
    with aside(m):
        taken += _boards(m, flat, boards, taken)
    sheets = [*filter(None, spots(m, flat, [(.84, 1.2)] * (1 + int(size * .05)), .05, taken))]
    for x, y in sheets:
        with m.at(x, y, .026, turn=m.rnd(-7, 7)):
            roofs.corrugated(m, oblong(.8, m.rnd(.8, 1.15)), None, mix=mix[:2], ragged=.01, age=age)
    for x, y in filter(None, spots(m, flat, [(.62, .62)] * int((1 + size * .07) * loads), .04, taken)):
        with m.at(x, y, .034, turn=m.rnd(0, 180)):
            tyre(m, plain=True) if m.chance(.5) else box(m, "cinder", (-.2, -.1, 0), (.2, .1, .19), bevel=.008)


def _boards(m, flat, count, taken):
    """Half sheets of plywood from the yard, nailed down crooked, each under two laths. Gives back where they lie. 40 triangles each."""
    at = [*filter(None, spots(m, flat, [(1.3, 1.3)] * count, .06, taken))]
    for x, y in at:
        with m.at(x, y, .027, turn=m.rnd(-9, 9)):
            w, h = m.rnd(.9, 1.2), m.rnd(.75, 1.15)
            box(m, "freshply", (-w / 2, -h / 2, 0), (w / 2, h / 2, .016), bevel=0, hide="b", vary=.05)
            for s in (-1, 1):
                box(m, "bare", (-w / 2 - .06, s * h * .32 - .03, .016), (w / 2 + .06, s * h * .32 + .03, .036), bevel=0, hide="b", tint="#cbb48f", vary=.06)
    return [(x, y, 1.3, 1.3) for x, y in at]


def _blanket(m, x, y, w, h, tint, low, top):
    """A tarpaulin spread on a roof in its own frame, tyres on two corners and ropes over it from eave to ridge."""
    s, t = np.meshgrid(np.linspace(-.5, .5, 9), np.linspace(.5, -.5, 7))
    slack = m.dice.uniform(0, .05, s.shape) * (1 - 2 * np.maximum(np.abs(s), np.abs(t)) ** 3)
    cloth.sheet(m, np.stack([x + s * w * (1 - .1 * t ** 2), y + t * h * (1 - .1 * s ** 2) + m.dice.normal(0, .012, t.shape), .045 + slack], -1), "tarp", tint)
    for u in (-.27, .3):
        tube(m, "rope", [(x + u * w, v, z) for v, z in ((low - .03, .034), (y - h * .52, .05), (y - h * .3, .115), (y + h * .3, .115), (y + h * .52, .05), (top - .03, .034))], .012, 5)
    for u, v in ((-.43, .41), (.42, -.4)):
        tyre(m, x + u * w, y + v * h, .05, turn=m.rnd(0, 90), plain=True)


def canvas(m, w=4., d=3., high=2.5, low=2.1, sag=.32, tint="cream", what="plain", poles=True, pegs=.9):
    """A canvas or tarpaulin (what="tarp") roof w by d, low at the front, on four poles with ropes to pegs that far out. 900 triangles."""
    c = np.array([(-w / 2, d / 2, low), (w / 2, d / 2, low), (w / 2, -d / 2, high), (-w / 2, -d / 2, high)])
    cloth.tarp(m, list(c), sag, tint, what, 10, 5., list(c * (1, 1, 0) + unit(c * (1, 1, 0)) * pegs) if pegs else None)
    for p, foot, o in zip(c, c * (1, 1, 0), unit(c * (1, 1, 0))):
        if poles:
            rod(m, "bare", foot - (0, 0, .1), p + (0, 0, .06), .032, 7, taper=.85, tint=POLE, vary=.08)
        if pegs:
            rod(m, "iron", foot + o * pegs * 1.03 + (0, 0, .1), foot + o * pegs * .96 - (0, 0, .12), .01, 5, tint="rust")

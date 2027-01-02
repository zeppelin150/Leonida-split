"""Whole open boats, pontoons and wrecks, and what belongs on a finished hull: her name, stripes, draught marks, anchors, steering gear, fenders.

    h = hulls_more.skiff(m, paint="seafoam", bare=(1, False))        # afloat at z = 0, or standing on sand at the same height
    hulls_more.name(m, hull, "MISS ROSA", "KEY LENTO")               # hull is what hulls.hull() gave back
"""
from contextlib import nullcontext

import numpy as np

from shop import colour, letters
from shop.finish import noise
from shop.mesh import net_normals, unit
from shop.outline import oblong, rounded
from shop.solids import beam, box, lathe, plate, rod, tube

from . import wear
from .docks import weedy
from .hulls import Hull, _ends, _finer, _flaked, _keep, _skins, _soup, _strip, loop
from .marine import slab, trim
from .marine_more import anchor, fender, propeller, rudder


# open boats ---------------------------------------------------------------------------------------------------

def skiff(m, long=6.4, wide=1.75, paint="seafoam", inside="sky", trims="white", strakes=4, thwarts=(.24, .5, .73), ribs=9, age=.75, bare=None, plain=False, **change):
    """A plank-built skiff: lapped strakes, frames, risers, thwarts on knees, bottom boards. 3,800 triangles, plain 1,500 (a dinghy of 2.7 m 1,350), for one that
    hangs in davits or lies far off. bare=(strake, port) leaves one strake unpainted.

    Her floor is just above the sea, so that no water shows in her.
    """
    h = Hull("skiff", long, wide, tones=dict(paint=paint, bottom=paint, stripe=None, sheer=None, trims=trims), age=age, plain=plain, **({"cols": 9} if plain else {}) | change)
    _lapped(m, h, strakes, bare)
    _lining(m, h, ribs // 2 if plain else ribs, inside, strakes)
    _bottom_boards(m, h, 3 if plain else 5)
    for s in thwarts:
        _thwart(m, h, s, trims, .25 if s != thwarts[0] else .36)
    _gunwale(m, h, trims)
    _transom(m, h, paint, inside, trims)
    _worn(m, h)
    return h


def _lapped(m, h, strakes, bare):
    """Strakes from the bottom to the rail, each standing out over the one below."""
    lap, edges, paint = .013, np.linspace(2, 3, strakes + 1), h.tones["paint"]
    for k in range(strakes):
        p = h.skin_at(h.s, [edges[k], (edges[k] + edges[k + 1]) / 2, edges[k + 1]])
        out = net_normals(p) * (1, 0, 0)
        skin, p = (v[::2 if h.plain else 1] for v in (p, p + out / np.maximum(np.abs(out).max(), .5) * np.array([lap, lap * .5, 0])[:, None, None]))
        under, end = np.stack([p[0] - (lap, 0, 0), p[0]]), np.stack([skin[:, 0] - (.004, 0, 0), p[:, 0]], 1)          # end: what stands out past the transom
        for port in (False, True):
            look = ("bare", None) if bare == (k, port) else ("paint", paint)
            with m.at(mirror=port):
                m.grid(look[0], p, uv=np.stack([p[..., 1], p[..., 2] + k * .31], -1), tint=look[1], vary=.05)
                m.grid(look[0], under, tint=look[1]), m.grid(look[0], end, tint=look[1])
                if look[1]:
                    _chipped(m, p, h.age)
    foot = h.skin_at(h.s, [2.])[0]
    m.grid("paint", np.stack([foot * (v, 1, 1) for v in (1, -1)], 1), uv=np.stack([np.stack([foot[:, 1], v * foot[:, 0]], -1) for v in (1, -1)], 1), tint=paint)
    stem = h.skin_at([1.], np.linspace(1, 3, 7))[:, 0] * (0, 1, 1)
    stem = stem[np.r_[True, np.linalg.norm(np.diff(stem, axis=0), axis=1) > .004]]                # a flat bottom has no turn here, only the same point again, which leads nowhere
    size = max(1., (h.nose + .012) / .03)                                                       # as wide as the ends of her strakes stand apart
    trim(m, "paint", np.array([(-.03, -.03), (.045, -.022), (.055, 0), (.045, .022), (-.03, .03)]) * size, [*stem, stem[-1] + unit(stem[-1] - stem[-2]) * .07], up=(1, 0, 0), tint=h.tones["trims"])


def _chipped(m, p, age):
    """Paint gone from one strake, most of it along the lower edge. It has the strake's own corners, or it would dip into it."""
    lumps = m.dice.random(p.shape[1] + 1)
    lumps = (lumps[1:] + lumps[:-1]) / 2
    fade = np.linspace(.5 + age * .42 * (lumps - .2), .34 + age * .3 * lumps, len(p))
    m.grid("chips", p + net_normals(p) * .003, uv=p[..., 1:] + m.dice.uniform(0, 5, 2), fade=np.clip(fade, 0, 1).ravel())


def _inner(h, s, t, by=.022):
    """A point on the inner face of her planking. Her floor is never below the sea, which would show in her."""
    p = h.skin_at([s], [t])[0, 0]
    return np.array([max(p[0] - by, 0), p[1], max(p[2] + .02, .012) if t < 2.05 else p[2]])


def _lining(m, h, ribs, inside, strakes):
    """The inside of the planking, and a frame at every rib: floor timber, two sides, and a riser for the thwarts."""
    p = h.skin_at(h.s, np.linspace(2, 3, strakes + 1))
    p[..., 0] = np.maximum(p[..., 0] - .02, .002)
    p[0, :, 2] = np.maximum(p[0, :, 2] + .02, .012)
    for port in (False, True):
        with m.at(mirror=port):
            m.grid("paint", p[:, ::-1], uv=p[:, ::-1, 1:] + (0, 3.3), tint=inside)
            riser = np.array([_inner(h, a, 2.5, .034) for a in np.linspace(.03, .86, (9, 4)[h.plain])])
            trim(m, "paint", [(.028, .025), (-.011, .025), (-.011, -.025), (.028, -.025)], riser, solid=False, tint=inside)          # well into the planking, which bends
            for a in np.linspace(.06, .9, ribs):
                side = np.array([_inner(h, a, t, .028) for t in ((2., 2.3, 2.65, 3.), (2., 3.))[h.plain]])          # up into the cap
                trim(m, "paint", [(-.024, -.016), (.016, -.016), (.016, .016), (-.024, .016)], side, up=(0, 1, 0), sharp=80, solid=False, tint=inside, vary=.06)
    q = p[0]
    m.grid("paint", np.stack([q * (v, 1, 1) for v in (-1, 1)], 1), uv=np.stack([np.stack([q[:, 1], v * q[:, 0]], -1) for v in (-1, 1)], 1), tint=inside)
    for a in np.linspace(.06, .9, ribs):
        x, y, z = _inner(h, a, 2.)
        beam(m, "paint", (-x, y, z + .014), (x, y, z + .014), .034, .034, hide="b", end="none", tint=inside, vary=.06)


def _bottom_boards(m, h, boards=5):
    """Loose slats to stand on, laid on the floor timbers, none of them quite the same."""
    q, step = np.array([_inner(h, a, 2.) for a in np.linspace(.1, .8, 3 if h.plain else 6)]), .775 * h.by / boards
    half = min(.3 / boards, .47 * step)                                                # a narrow boat's are narrower, or they would lie in one another
    for k in range(boards):
        x = (k - (boards - 1) / 2) * step
        ok = q[:, 0] > abs(x) + .07
        if ok.sum() > 1:
            path = np.column_stack([np.full(ok.sum(), x), q[ok, 1], q[ok, 2] + .046])
            path[[0, -1], 1] += m.dice.uniform(-.06, .06, 2)
            trim(m, "bare" if m.chance(.7) else "paint", [(-half, 0), (half, 0), (half, .014), (half - .005, .018), (.005 - half, .018), (-half, .014)], path, tint=None if m.chance(.5) else "silver", vary=.07)


def _thwart(m, h, s, trims, wide):
    """A seat across her at station s, its ends cut to the planking, on a knee each side; a light one has neither knees nor worn paint."""
    a, b = (_inner(h, s + d * wide / 2 / h.long, 2.56, .024) for d in (-1, 1))
    x, z = (a[0] + b[0]) / 2, max(a[2], b[2]) + .045
    slab(m, "paint", [(-a[0], a[1]), (a[0], a[1]), (b[0], b[1]), (-b[0], b[1])], z, .032, .007, tint=trims, vary=.04)
    if h.plain:
        return
    mid = (a[1] + b[1]) / 2
    out = h.out(mid, z + .13) - h.out(mid, z)                                       # her side leans out, and so do the knees
    for side in (-1, 1):
        with m.facing((side * x, mid + .014 * side, z + .002), (-side, 0, 0), (0, -side, 0)):
            plate(m, "paint", [(-.01, 0), (.15, 0), (.06, .035), (.025 - out * .6, .08), (.012 - out, .13), (-.016 - out, .13)], .028, tint=trims)
    with m.at(0, (a[1] + b[1]) / 2, z + .0025, tip=-90):
        _flaked(m, "chips", -x + .03, x - .03, -wide * .48, wide * .48, h.age * .75, .2)


def _half(q):
    """The part of a loop from the starboard quarter round the stem to the port quarter."""
    return q[:2 * np.argmax(q[:, 0] <= 1e-9) + 1]


def _gunwale(m, h, trims):
    """A cap over the planking and the frames' heads, a rubbing strake outside it, a breasthook at the bow and two oarlocks."""
    q = _half(loop(h, 0., .016))
    trim(m, "paint", [(-.045, -.002), (.028, -.002), (.03, .012), (.022, .02), (-.045, .02)], q, tint=trims)
    trim(m, "chips", [(.022, .0235), (-.043, .0235)], q, solid=False, fade=.4 + .3 * h.age)
    trim(m, "paint", [(-.005, -.022), (.022, -.014), (.022, .014), (-.005, .022)], _half(loop(h, .03)), tint=trims)
    a, b = h.rail(h.net[-1, -1, 1] - .42), h.net[-1, -1]
    slab(m, "paint", [(a[0] - .03, b[1] - .42), (.012, b[1] - .03), (-.012, b[1] - .03), (.03 - a[0], b[1] - .42), (0, b[1] - .36)], a[1] - .012, .03, .006, tint=trims)
    y = h.ahead + h.long * .02
    x, z = h.rail(y)
    for side in () if h.plain else (-1, 1):
        with m.at(side * (x - .01), y, z + .02):
            box(m, "steel", (-.02, -.05, -.005), (.02, .05, .012), .004, tint="silver")
            tube(m, "zinc", [(0, .035, .09), (0, .035, .04), (0, 0, .02), (0, -.035, .04), (0, -.035, .09)], .008, 5)


def _transom(m, h, paint, inside, trims):
    """Her stern: planks across, cut down in the middle for the motor, with a pad for its clamps and knees to the sides."""
    p = h.skin_at([0.], np.linspace(2, 3, 5))[:, 0]
    up = unit((p[-1] - p[0]) * (0, 1, 1))
    high = (p - p[0]) @ up
    with m.facing((0, p[0, 1], p[0, 2]), (1, 0, 0), np.cross(up, (1, 0, 0))):
        crown, half = high[-1] + .05, p[-1, 0]
        edge = [*zip(p[:, 0], high), (.3 * h.by, crown), (.2, crown - .045), (-.2, crown - .045), (-.3 * h.by, crown), *zip(-p[::-1, 0], high[::-1])]
        plate(m, "paint", edge, .032, back=False, tint=paint)
        with m.at(0, .032, 0, turn=180):
            plate(m, "paint", edge, .001, back=False, tint=inside)
        for z in (.33 * high[-1], .66 * high[-1]):
            x = np.interp(z, high, p[:, 0])
            m.quads("paint", [[(-x, -.003, z - .003), (x, -.003, z - .003), (x, -.003, z + .002), (-x, -.003, z + .002)]], tint="charcoal")
        box(m, "bare", (-.17, .034, crown - .29), (.17, .06, crown - .05), .006)
        for s in (-1, 1):
            plate(m, "paint", [(s * (half - .03), crown - .07), (s * (half - .24), crown - .07), (s * (half - .03), crown - .1)][::s], .2, y=.034, tint=trims)


def _worn(m, h):
    """Weed at the waterline outside, old mud and a little oil inside, scum in the corners of the floor."""
    for left in (False, True):
        a, b = _ends(h, left, .05)
        with h.sheet(m, left, cut=h.wide * (.5 if h.plain else .14)) as s, s.at(0, -.005, 0):
            _strip(s, "atlas_tide", a, b, -.09, .07, (.5, .97), 1.2, .3 + .5 * h.age, 10 if h.plain else 26, 1)
    for s in () if h.plain else (.3, .55, .7):
        x, y, z = _inner(h, s, 2.)
        wear.stain(m, m.pick(("mud", "blot", "moss")), m.rnd(-.1, .1), y, x * m.rnd(1., 1.5), m.rnd(.5, .9), .7 * h.age, z + .001, flat=True)
    p = np.stack([[_inner(h, s, t, .0235) for s in np.linspace(.02, .96, 14)] for t in (2.02, 2.45)])
    u = np.stack(np.broadcast_arrays(p[..., 1] / 1.2 + m.rnd(), np.array([[wear.SPLASH[0] + .004], [wear.SPLASH[1] - .004]])), -1)
    for port in (False, True):
        with m.at(mirror=port):
            m.grid("atlas_grime", p[:, ::-1], uv=u[:, ::-1], fade=h.age)


def pontoons(m, long=7.6, wide=2.5, z=.45, r=.32, count=2, tint="silver", deck="grey", edge="white"):
    """A party boat's floats, cross beams and deck, whose top is z: aluminium tubes with turned-up noses. 2,500 triangles for two."""
    for x in np.linspace(-1, 1, count) * (wide / 2 - r * .95):
        with m.at(x):
            _float(m, long, r, z, tint)
    for y in np.arange(-long / 2 + .2, long / 2 - .2, .62):
        beam(m, "steel", (-wide / 2 + .05, y, z - .1), (wide / 2 - .05, y, z - .1), .045, .09, bevel=0, tint=tint)
    slab(m, "canvas", rounded(wide - .02, long - .02, .12, 2), z, .05, .004, tint=deck)
    rim = np.insert(rounded(wide, long, .13, 3), 2, z, 1)
    trim(m, "gelcoat", [(-.02, -.09), (.022, -.09), (.03, -.05), (.03, .0), (.012, .016), (-.02, .016)], rim, closed=True, tint=edge)
    return z


def _float(m, long, r, z, tint):
    """One aluminium tube: welds round it, lifting strakes, brackets up to the cross beams, and the sea's mark along both sides."""
    nose = np.array([(0, 0, 1.), (.5, .05, .9), (.85, .13, .6), (1.02, .19, .25), (1.06, .21, .04)]) * (long * .13, r, r)
    tube(m, "steel", [(0, -long / 2, 0), (0, 0, 0), *((0, long * .36 + a, b * 1.6) for a, b, _ in nose)], np.r_[r, r, nose[:, 2]], 20, tint=tint)
    for y in np.arange(-long / 2 + .1, long * .36, 1.25):
        with m.at(0, y, 0, tip=90):
            lathe(m, "steel", [(r, -.018), (r + .007, -.006), (r + .007, .006), (r, .018)], seg=20, limit=80, tint=tint)
    a, y = np.radians(np.linspace(-38, 22, 4))[:, None], np.linspace(-long / 2, long * .36, 9)
    p = np.stack(np.broadcast_arrays((r + .004) * np.cos(a), y, (r + .004) * np.sin(a)), -1)
    u = np.stack(np.broadcast_arrays(y / 2 + m.rnd(), np.linspace(.6, .97, 4)[:, None]), -1)
    for port in (False, True):
        with m.at(mirror=port):
            m.grid("atlas_tide", p, uv=u, fade=.62)
            beam(m, "steel", (r * .62, -long / 2 + .05, -r * .79), (r * .62, long * .34, -r * .79), .012, .09, up=(.62, 0, -.79), bevel=0, tint=tint)
            for y in np.arange(-long / 2 + .35, long * .34, 1.25):
                beam(m, "steel", (.09, y, r * .8), (.15, y, z - .13), .05, .012, up=(1, 0, 0), bevel=0, tint=tint)


# what belongs on a hull ---------------------------------------------------------------------------------------

def name(m, h, text="MISS ROSA", port="", number="", ink="navy", font="slab", high=None, at=.3, drop=None, cut=None):
    """Her name on both bows, following the flare, and across her stern with her home port under it; number is her registration, in Leonida like LN 4417 SR. 20 triangles a letter, more in script.
    cut: into pieces of what size they are cut to bend with her, in metres. To put words anywhere else: lettering."""
    high, drop, at, back = high or .06 * h.wide, .09 * h.wide if drop is None else drop, h.ahead + at * h.long, .2 * h.long
    for left in (False, True):
        with h.sheet(m, left, hang=True, cut=cut) as s:
            for words, y, size in ((text, at, high), (number, at - back, high * .7)) if number else ((text, at, high),):
                letters.flat(s, "paint", [(ink, letters.moved(letters.lay(words, font, size), -y if left else y, -drop - size))], -.006)
    with h.sheet(m, stern=True) as s:
        x, z = h.net[-1, 0, 0], h.net[-1, 0, 2]
        rows = [(text, z - drop - high * .6, high), (port, z - drop - high * 2., high * .6)]
        for words, up, size in rows if port else rows[:1]:
            letters.flat(s, "paint", [(ink, letters.moved(letters.lay(words, font, size, fit=(x * 1.5, size)), 0, up))], -.003)


def lettering(m, h, text, y=0., drop=.6, high=.18, ink="navy", font="slab", sides="ps", fit=None):
    """Words on her skin, bent with it: a registration, a company, a port. y is their middle, metres forward of hers, drop how far their top lies under the rail. sides: p(ort),
    s(tarboard) and t(ransom), where y is metres to the right as one looks at it. fit: metres to squeeze them into. 20 triangles a letter."""
    for side in sides:
        with h.sheet(m, side == "p", side != "t", side == "t") as s:
            x, z = (y, h.net[-1, 0, 2] - drop - high) if side == "t" else (-y if side == "p" else y, -drop - high)
            letters.flat(s, "paint", [(ink, letters.moved(letters.lay(text, font, high, fit=fit and (fit, high)), x, z))], -.0075)


def stripe(m, h, tint="navy", high=.06, drop=.1, stuff=None):
    """A line of paint along both sides, drop metres under the rail. 100 triangles."""
    for left in (False, True):
        a, b = _ends(h, left, .02)
        with h.sheet(m, left, True) as s:
            _strip(s, stuff or h.skin, a, b, -drop - high, -drop, (0, high + .008), 1.6, 1., rows=1, tint=tint)


def slash(m, h, y=8., wide=3., tint="orange", lean=.5, top=.03, foot=None):
    """A coastguard's band of paint across both bows from boot stripe to rail, its top lean times its height further forward. y is its after edge at the foot. 200 triangles."""
    low = h.boot[1] if foot is None else foot
    for left in (False, True):
        s_ = -1 if left else 1
        with h.sheet(m, left, cut=.07 * h.wide) as s:
            high = h.rail(y + wide)[1] - top - low
            q = [(y, low), (y + wide, low), (y + wide + lean * high, low + high), (y + lean * high, low + high)]
            s.quads("paint", [[(s_ * a, -.005, b) for a, b in q][::s_]], tint=tint)


def draughts(m, h, tint="white"):
    """A ship's draught marks at bow, middle and stern, and her load line. 1,150 triangles. tint: one colour, or two: for her bottom with the boot stripe, and for her side."""
    tints = (tint, tint) if isinstance(tint, str) or len(tint) != 2 else tint
    step = .05 * h.wide
    high, r, z = step * .42, .035 * h.wide, h.boot[1] + .05 * h.wide
    turn = np.linspace(0, 2 * np.pi, 25)
    for left in (False, True):
        with h.sheet(m, left, cut=h.wide * .05) as s:
            for share in (.06, .5, .93):
                _marks(s, h, h.net[0, 0, 1] + share * (h.net[0, -1, 1] - h.net[0, 0, 1]), left, step, high, tints)
            s.grid("paint", np.stack([np.stack([v * np.cos(turn), np.full(25, -.005), z + v * np.sin(turn)], -1) for v in (r, r * .82)]), np.tile((0., -1, 0), (2, 25, 1)), tint=tints[1])
            s.quads("paint", [[(-r * 1.5, -.006, z - r * .09), (r * 1.5, -.006, z - r * .09), (r * 1.5, -.006, z + r * .09), (-r * 1.5, -.006, z + r * .09)]], tint=tints[1])


def _marks(s, h, y, left, step, high, tints):
    """One column of figures up her side: the first tint up to the top of her boot stripe, the second above it."""
    edge = h.boot[1] + h.boot[2] * float(np.interp(y, h.ends, (0, 1))) ** 2.5
    for k in range(-1, int((h.rail(y)[1] - h.wall[1]) / step * .55)):
        for j, c in enumerate(f"{2 * k + 20:02d}"[-2:]):
            _figure(s, c, (-y if left else y) + j * high * .8, k * step, high, tints[int(k * step + high / 2 > edge)])


def _figure(s, c, x, z, high, tint):
    """A painted figure made of straight strokes, as they are cut from plate on real ships."""
    on = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}[c]
    w, t, h = high * .55, high * .16, high / 2
    bars = dict(a=(0, high - t, w, high), b=(w - t, h, w, high), c=(w - t, 0, w, h), d=(0, 0, w, t), e=(0, 0, t, h), f=(0, h, t, high), g=(0, h - t / 2, w, h + t / 2))
    s.quads("paint", [[(x + a, -.005, z + b), (x + e, -.005, z + b), (x + e, -.005, z + d), (x + a, -.005, z + d)] for a, b, e, d in (bars[k] for k in on)], tint=tint)


def hawse(m, h, y=None, z=None, size=None, rust=.8, cut=None):
    """Hawse pipes at the bow with their anchors drawn up, and the rust that runs from them, cut into pieces of cut metres to bend with her. 650 triangles."""
    size = size or .09 * h.wide
    y = h.ahead + h.long * .425 if y is None else y
    z = h.rail(y)[1] - 1.7 * size if z is None else z
    down = max(z - .3 * size - max(0, float(np.interp(y + size * .6, h.net[:, -1, 1], h.net[:, -1, 2]))), size)          # so far her side goes down here: her stem rakes
    for left in (False, True):
        x = -y if left else y
        with h.sheet(m, left, cut=cut) as s:
            for k in range(3):
                wear.stain(s, ("rustwide", "rustrun", "drip")[k], x + size * (k - 1) * .25, z - size * .2, size * m.rnd(.5, .9), min(z * .9, size * m.rnd(2., 4.), down), rust)
        with h.on(m, y, z, left):
            with m.at(tip=90):
                lathe(m, "steel", [(size * .4, 0), (size * .36, size * .1), (size * .26, size * .1), (size * .24, -.02 * size)], seg=14, tint=h.tones["paint"])
                lathe(m, "rubber", [(size * .25, size * .02), (0, size * .02)], seg=14)
            anchor(m, 0, -size * .1, size * .18, size * 1.05, "ship")


def sterngear(m, h, r=None, blades=3, at=.09):
    """Shaft, propeller and rudder under her stern. 350 triangles."""
    r = r or .07 * h.wide
    keel = lambda s: h.skin_at([s], [0.])[0, 0]
    y, z = keel(at)[1], keel(at)[2] - r * 1.15
    rod(m, "steel", (0, y, z), (0, keel(at + .16)[1], keel(at + .16)[2] + r * .3), r * .11, 8, tint="silver")
    propeller(m, 0, y, z, r, blades)
    top = keel(at * .35)
    rudder(m, 0, top[1], z - r * 1.1, (top[2] - z + r * 1.1) * .95, r * 1.7, r * .2, h.tones["bottom"])


def fenders(m, h, ys=(-3., 0., 3.), kind="tyre", low=.55, r=.14, sides=(-1, 1), plain=False, **how):
    """Fenders or old tyres hung along her sides at ys by ropes from the rail, their middles low metres above the sea. 200 triangles each, a tyre 1,100."""
    for y in ys:
        for side in sides:
            x, top = h.rail(y)
            edge = x + (h.cap[0] * h.by - h.thick) / 2 if h.cap else x                       # the rope goes over the rail here
            skin = max(h.out(y, low + v) for v in (-r, 0, r)) + (h.rub[0] * h.by if h.rub else .01) + r * (kind != "tyre")
            with m.along((side * edge, y - side), (side * edge, y + side)):
                fender(m, (1, 0, top + .03), low + m.rnd(-.05, .05), kind, r, plain=plain, out=max(skin - edge, 0), **how)


# wrecks -------------------------------------------------------------------------------------------------------

def wreck(m, form="shrimp", long=None, wide=None, paint="haint", part=(0., 1.), holes=.3, ribs=.7, wood=False, weed=True, decks=.35, water=0., fine=1., **change):
    """What is left of a hull: torn plates bent at the edges, or sprung planks; ribs, a few deck beams, weed. 13,000 triangles, half of them weed; of wood 10,000.

    part cuts her short, 0 stern to 1 bow. holes is 0 to 1. fine=2 tears a big ship's plates into smaller tatters, for four times the triangles.
    Lean her with m.at(lean=14): the weed stays level with the water.
    """
    h = Hull(form, long, wide, tones=dict(paint=paint, bottom="oxblood", stripe=None, sheer=None, trims=paint), age=1., **{"cap": 0, "rub": 0, **change})
    h.s, seeds = np.linspace(*part, max(16, int(h.long * (part[1] - part[0]) / (.14 * h.wide)))), m.dice.uniform(0, 50, 2)
    gone = {"corner": part[0] > .01, "stern": part[0] > .01, "stem": part[1] < .99}
    with weedy(m, water) if weed else nullcontext():
        for kind, strake, (a, t) in _pieces(h, wood):
            *a, t = _finer(a[:, :3], a[:, 3:6], a[:, 6:8], a[:, 8:], t, (.3 if wood else .19) * h.wide / fine)
            for port in () if gone.get(kind) else (0, 1)[:2 if kind in ("side", "corner") else 1]:
                with m.at(mirror=bool(port)):
                    _torn(m, h, np.concatenate(a, 1), t, part, holes, wood, seeds[port], strake)
        _bones(m, h, part, ribs, decks, "bare" if wood else "rust")
    return h


def _pieces(h, wood):
    """Her skin in the pieces it comes apart in: (what it is, number of the strake, triangles). A wooden side goes plank by plank."""
    for kind, p, u, v, *n in _skins(h):
        if wood and kind == "side":
            n = net_normals(p)
            for k in range(len(p) - 1):
                yield kind, k, _soup(h, p[k:k + 2], u[k:k + 2], v[k:k + 2], n[k:k + 2])
        else:
            yield kind, 0, _soup(h, p, u, v, *n)


def _bones(m, h, part, ribs, decks, stuff):
    """Frames, what is left of the deck beams, a few long stringers, and the bar of her stem."""
    for s in np.linspace(part[0] + .03, min(part[1], .97) - .02, max(3, int(h.long * (part[1] - part[0]) / (.2 * h.wide)))):
        _rib(m, h, s, ribs, decks, stuff)
    for side, t in ((-1, 2.35), (-1, 2.75), (1, 2.35), (1, 2.75)):
        a, b = m.rnd(part[0], _between(part, .4)), m.rnd(_between(part, .6), min(part[1], .96))
        q = h.skin_at(np.linspace(a, b, 9), [t])[0] - (.03 * h.wide, 0, 0)
        trim(m, stuff, oblong(.02 * h.wide, .03 * h.wide), q * (side, 1, 1), vary=.08)
    if part[1] > .99:
        trim(m, stuff, oblong(.05 * h.wide, .03 * h.wide), h.skin_at([1.], np.linspace(0, 3, 9))[:, 0] * (0, 1, 1), up=(1, 0, 0), vary=.05)


def _between(part, share):
    return part[0] + (part[1] - part[0]) * share


def _torn(m, h, a, t, part, holes, wood, seed, strake=0):
    """A piece of skin with holes eaten in it. How far a corner is from a hole, in noise, decides what stays and how far its edge is bent."""
    p, grain = a[:, :3], np.array([.6, .6, .6]) if wood else np.ones(3)
    left = noise(p * grain, .22 * h.wide, seed) * .62 + noise(p * grain, .07 * h.wide, seed + 3 + strake * 5) * .38 - (.28 + .42 * holes) - .1 * holes * np.clip(p[:, 2] / h.free, 0, 1)
    along = (p[:, 1] - h.ends[0]) / h.long
    for end in [e for e, cut in ((part[0], part[0] > .01), (part[1], part[1] < .99)) if cut]:
        left = left - .55 * np.clip(1 - np.abs(along - end) / .05, 0, 1) * noise(p, .05 * h.wide, seed + 9)
    a, t = _keep(np.column_stack([a, left]), t, left)
    t = _no_scraps(a, t, (.3 * h.wide) ** 2 * (.3 if wood else 1))
    if not len(t):
        return
    curl = np.clip(1 - a[:, 10] / .05, 0, 1) ** 2 * (noise(a[:, :3], .1 * h.wide, seed + 5) - .12) * .09 * h.wide
    a[:, :3] += a[:, 3:6] * curl[:, None]
    worn = noise(a[:, :3], .2 * h.wide, seed + 1) * .6 + noise(a[:, :3], .05 * h.wide, seed + 2) * .4 - .52 + np.clip(a[:, 10], 0, .2) + .2 * np.clip(a[:, 2] / h.free - .3, -1, 1)
    old, paint = ("bare", "rust")[not wood], h.tones["paint"]
    for stuff, tone, sign, stain in (("strakes" if wood else "plates", paint, 1, ("#8d4a28", "#8b8072")[wood]), (old, None, -1, None)):
        b, q = _keep(np.column_stack([a, worn]), t, worn * sign)
        _put(m, h, stuff, b, q, tone, seed, stain)
    back = np.column_stack([a[:, :3] - a[:, 3:6] * .003 * h.wide, -a[:, 3:6], a[:, 6:]])
    _put(m, h, old, back, t[:, ::-1], None, seed + 20)
    i, j = _rim(a, t).T
    m.quads(old, np.stack([a[j, :3], a[i, :3], back[i, :3], back[j, :3]], 1), tint="silver")


def _put(m, h, stuff, a, t, tone, seed, stain=None):
    """Triangles in one stuff, darker and lighter in clouds. stain runs into the paint from every tear and every bare patch."""
    used, q = np.unique(t, return_inverse=True)
    if len(used):
        b = a[used]
        cloud = .45 + .75 * noise(b[:, :3], .16 * h.wide, seed + 7) ** 1.3
        base = colour.tint(tone) if tone else np.array([.9, .8, .74])
        if stain:
            near = np.clip(1.1 - np.minimum(b[:, 10] / .07, b[:, 11] / .09), 0, 1)[:, None]
            base = base * (1 - near) + colour.tint(stain) * near
        m.put(stuff, b[:, :3], q.reshape(-1, 3), b[:, 3:6], b[:, 6:8] * (1 if tone else min(1, 5 / h.wide)), tint=np.clip(base * cloud[:, None], 0, 1))


def _rim(a, t):
    """The open edges of some triangles, as pairs of corners in the order the triangles have them."""
    _, first, k = np.unique(np.round(a[:, :3], 4), axis=0, return_index=True, return_inverse=True)
    q = k.reshape(-1)[t]
    e = np.concatenate([q[:, (0, 1)], q[:, (1, 2)], q[:, (2, 0)]])
    return first[e[~np.isin(e[:, 0] * len(first) + e[:, 1], e[:, 1] * len(first) + e[:, 0]) & (e[:, 0] != e[:, 1])]]


def _no_scraps(a, t, least):
    """Triangles without the loose scraps: a piece that hangs together must be this many square metres to stay."""
    _, k = np.unique(np.round(a[:, :3], 4), axis=0, return_inverse=True)
    q = k.reshape(-1)[t]
    tag, old = np.arange(k.max() + 1), None
    while old is None or (old != tag).any():
        old = tag.copy()
        np.minimum.at(tag, q.ravel(), np.repeat(tag[q].min(1), 3))
        tag = tag[tag]
    size = np.linalg.norm(np.cross(a[t[:, 1], :3] - a[t[:, 0], :3], a[t[:, 2], :3] - a[t[:, 0], :3]), axis=1) / 2
    return t[np.bincount(tag[q[:, 0]], size, len(tag))[tag[q[:, 0]]] > least]


def _rib(m, h, s, ribs, decks, stuff):
    """A frame, often broken off short, and sometimes the deck beam that sat on it."""
    w = .022 * h.wide
    for side in (-1, 1):
        q = h.skin_at([s], np.linspace(.3, 3. if m.chance(ribs) else m.rnd(1.6, 2.8), 7))[:, 0]
        up = unit(np.gradient(q, axis=0) * (1, 0, 1))
        q += np.stack([-up[:, 2], 0 * up[:, 0], up[:, 0]], -1) * (w * .8 + .014 * h.wide)          # clear of the plates, which bend in as well as out
        q[:, 0] = np.maximum(q[:, 0], .01)
        trim(m, stuff, oblong(w * 1.6, w), q * (side, 1, 1) + (0, side * .003, 0), up=(0, 1, 0), sharp=70, vary=.06)
    if m.chance(decks):
        y = float(h.skin_at([s], [3.])[0, 0, 1])
        x, z = h.rail(y)
        low = z - h.wall[0] - np.array([0, m.rnd(0, .1) * h.wide if m.chance(.3) else 0])
        a, b = np.minimum(h.out(np.full(2, y), low) - .03 * h.wide, x - w)                          # into the ribs: her sides draw in below the rail
        beam(m, stuff, (-a, y, low[0]), (b, y, low[1]), w * 1.2, w * 1.6, vary=.06)

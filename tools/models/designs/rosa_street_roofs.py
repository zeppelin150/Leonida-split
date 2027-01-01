"""What keeps the sun off a stall or a hearth on Isla Rosa: tin with a hole for the smoke, tarpaulins and bedspreads on crooked poles, and the lamps under them."""
import numpy as np

from parts import cloth, roofs
from parts.fittings import hang
from parts.wear import patches
from parts.yard_more import tyres
from shop.colour import shade
from shop.mesh import unit
from shop.solids import beam, box, lathe, rod, tube

from . import rosa_street_bits as bits

TIN = (("rust", None, .34), ("duct", "#8f8c84", .22), ("seam", "#7d9a94", .1), ("seam", "#a8553f", .08))


def tin(m, corners, hole=None, mix=TIN, tint=None, pitch=.14, high=.014, age=.6, sheet=.8, ragged=.05, long=2.1):
    """A plane of odd sheets. corners run counter-clockwise from above, the eave first. hole is x0, y0, x1, y1 on the slope. Every sheet is drawn from above and
    from below with the same corners, so that nothing gapes where people stand under it. 110 triangles a square metre."""
    with roofs.laid(m, corners) as f:
        w, d = f.max(0)
        x0, y0, x1, y1 = hole or (w, 0, w, d)
        for a, b, c, e in ((0, 0, x0, d), (x1, 0, w, d), (x0, 0, x1, y0), (x0, y1, x1, d)):
            cuts = np.linspace(a, c, max(2, round((c - a) / sheet) + 1))
            for k, (left, right) in enumerate(zip(cuts, cuts[1:])) if c - a > .1 and e - b > .1 else ():
                with m.at(0, 0, .008 * (k % 2)):          # every other one over its neighbours
                    _run(m, left, right + .05 * (right < c - .01), b - ragged * m.rnd(-.3, 1) * (b < .01), e, mix, tint, pitch, high, long, ragged)
        with m.at(0, 0, 1.25 * high + .006, tip=-90):
            patches(m, "rustspots", .05, w - .05, .02, d - .03, age * .36, 0, None, [hole] if hole else (), .5, age * .9)


def _run(m, x0, x1, low, top, mix, tint, pitch, high, long, ragged):
    """Sheets one above the other, the upper ones lapping the lower."""
    ends = np.linspace(low, top, max(1, round((top - low) / long)) + 1)
    xs = np.linspace(x0, x1, max(4, round((x1 - x0) / pitch * 4)) + 1)
    lift = m.rnd(0, .006)
    for k, (a, b) in enumerate(zip(ends, ends[1:])):
        ys = np.array([a - .12 * (k > 0), (a + b) / 2, b + ragged * m.rnd(-.5, .8) * (b > top - .01)])
        wave = high * (1 + np.cos(xs * 2 * np.pi / pitch)) + lift + .01 * k
        slope = -high * 2 * np.pi / pitch * np.sin(xs * 2 * np.pi / pitch)
        p = np.stack([np.broadcast_to(xs, (3, len(xs))), np.broadcast_to(ys[:, None], (3, len(xs))), np.broadcast_to(wave, (3, len(xs)))], -1)
        n = unit(np.stack([-slope, 0 * xs, 1 + 0 * xs], -1))
        pick = int((m.rnd() >= np.cumsum([share for *_, share in mix])).sum())
        stuff, tone = mix[pick][:2] if pick < len(mix) else ("duct", tint)
        if stuff == "milky":
            m.grid(stuff, p, np.broadcast_to(n, p.shape), tint=tone, vary=.05, fade=.78)
            continue
        m.grid(stuff, p, np.broadcast_to(n, p.shape), p[..., :2] + m.dice.uniform(0, 5, 2), tint=tone, vary=.06)
        below = p[:, ::-1] - (0, 0, .0001)
        m.grid("rust" if stuff == "rust" else "seam", below, -np.broadcast_to(n, p.shape)[:, ::-1], below[..., :2], tint=shade(tone or "#a3a49e", .62), vary=.08)


def loads(m, corners, spots):
    """What keeps tin from flying: (what, x, y) on the slope."""
    with roofs.laid(m, corners):
        for what, x, y in spots:
            with m.at(x, y, .022, turn=m.rnd(-25, 25)):
                if what == "tyre":
                    tyres(m, 1, 0, 0, 0, .3, .17, seg=10)
                elif what == "block":
                    box(m, "cinder", (-.2, -.1, 0), (.2, .1, .19), bevel=.004)
                else:
                    beam(m, "dock", (-.7, 0, .03), (.7, 0, .03), .1, .05, bevel=0, cut=.7)


def rafters(m, a, b, c, d, n=4, r=.03, tint="tan", stuff="bare", over=.06):
    """Poles from the line a-b to the line c-d, and the two plates they lie on."""
    a, b, c, d = (np.asarray(p, float) for p in (a, b, c, d))
    for p, q in ((a, b), (c, d)):
        way = (q - p) / np.linalg.norm(q - p)
        bits.pole(m, p - way * .18, q + way * .18, r * 1.25, .015, tint, stuff, 6, 1, .9)
    for t in np.linspace(.03, .97, n):
        p, q = a + (b - a) * t, c + (d - c) * t
        way = (q - p) / np.linalg.norm(q - p)
        bits.pole(m, p - way * .24 + (0, 0, r * 2.1), q + way * .24 + (0, 0, r * 2.1), r, .012, tint, stuff, 5, 0, .9)


def bulb(m, x, y, z, cord=.3, tint="#ffd9a0", to=None):
    """A bare bulb on a wire, and the wire on to where it gets its power."""
    rod(m, "rubber", (x, y, z), (x, y, z - cord), .005, 4, end="none"), lathe(m, "plastic", [(0, .0), (.018, 0), (.02, -.05), (.014, -.055)][::-1], x, y, z - cord, 6, limit=60, tint="black")
    lathe(m, "lamp", [(0, -.135), (.022, -.125), (.033, -.1), (.026, -.07), (.014, -.05)], x, y, z - cord, 7, limit=80, tint=tint)
    if to is not None:
        tube(m, "rubber", hang(np.array([x, y, z]), np.asarray(to, float), .06, 6), .005, 4, end="none")


def hurricane(m, x, y, z, tint="#3f6f63", size=1.):
    """A paraffin lamp hanging by its bail from x, y, z. 130 triangles."""
    with m.at(x, y, z - .36 * size, size=size):
        lathe(m, "steel", [(0, 0), (.07, 0), (.075, .02), (.07, .05), (.035, .065)], seg=8, limit=45, tint=tint)
        lathe(m, "lamp", [(.03, .066), (.048, .11), (.03, .18)], seg=7, limit=80, tint="#ffbe6a")
        lathe(m, "steel", [(0, .183), (.05, .18), (.035, .22), (.02, .235), (0, .24)], seg=7, limit=45, tint=tint)
        tube(m, "steel", [(-.07, 0, .03), (-.078, 0, .12), (-.05, 0, .2)], .006, 4, tint=tint), tube(m, "steel", [(.07, 0, .03), (.078, 0, .12), (.05, 0, .2)], .006, 4, tint=tint)
        tube(m, "iron", [(-.06, 0, .2), (-.05, 0, .3), (0, 0, .36), (.05, 0, .3), (.06, 0, .2)], .003, 3, tint="black")


def awning(m, corners, sag=.14, tint="orange", what="tarp", ties=None, n=7, patch=None, edge=8.):
    """A tarpaulin over a stall, with a patch of another sewn on where it tore. 550 triangles."""
    p = cloth.tarp(m, corners, sag, tint, what, n, edge, ties, "white")
    if patch:
        i, j = (n // 3, n // 2)
        cloth.sheet(m, p[i:i + 3, j:j + 3] + (0, 0, .012), patch[0], patch[1])
    return p

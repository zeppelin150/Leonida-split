"""St. Saul's: a church as white as a shirt on Sunday, all its heads folded to a point, with a tower on the corner, a smaller one beside it, and the sailors' graves along
its side. This file has the nave, the front with its deep window and the transept; the towers are in lm_churches_saul_towers.py, porch and churchyard in
lm_churches_saul_yard.py.
"""
import numpy as np

from parts import fittings, lamps, modern, rooftop, roofs, street, walls, wear
from parts.doors import Door, spandrels
from parts.mouldings import moulding
from parts.windows import Window
from shop.mesh import unit
from shop.order import model
from shop.solids import beam, box, floor, panel, sweep

from .lm_churches import JEWEL, Folded, cross, folded, leadlight
from .lm_churches_saul_towers import WHITE, corner_tower, post, scallops, small_tower
from .lm_churches_saul_yard import porch, yard

OXBLOOD, ROOF, LOW = "#6e2f2a", "#aebdcb", -.6
NAVE, EAVE, RIDGE, FRONT, BACK = 5., 6.8, 11., 10.4, -16.
STEEP = (RIDGE - EAVE + .1) / (NAVE + .35)
CROSSING, ARM, REACH = -9., 3.1, 8.6                    # the transept: where its middle lies, half its width, how far out it goes

SUN = (dict(r="#8c1f22", b="#1d3f8c", s="#4a86b8", y="#c9922e", w="#d9d2b8", g="#2a6a52", n="#5a3a22", o="#b4561f"),
       ("rrrrrrrrr", "rbbbybbbr", "rbybybybr", "rbbyyybbr", "ryyywyyyr", "rbbyyybbr", "rbybybybr", "rsssyrssr", "rssswrssr", "rsswwrssr", "rswwwrwsr", "rssssnssr", "rnoooooor", "rgnooongr", "rggggggsr", "rsgsgsgsr", "rrrrrrrrr"))


@model("cayo_st_saul_s", dirt=.4, soil="#9a947f")
def st_saul(m, n):
    """Four of them have stood here; three went in hurricanes. This one is poured, and as far as anybody knows it is staying."""
    facade(m)
    nave(m)
    for s in (-1, 1):
        transept(m, s)
    roof(m)
    back(m)
    corner_tower(m, 6.7, 10.1)
    small_tower(m, -6.5, 9.2)
    porch(m, FRONT)
    yard(m)


def wall(m, a, b, outline, things=(), low=LOW):
    """Smooth render from a to b with what stands in it: outline says where it ends above, from left to right."""
    long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
    with m.along(a, b):
        walls.render(m, [(0, low), (long, low), *outline], [u.hole(x, z) for x, z, u in things], WHITE, "smooth", age=.12)
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)


def stained(w, h, colours=JEWEL, pane=.17, **how):
    return Folded(w, h, kind="light", wall=("smooth", WHITE), case="line", wide=.06, trim=WHITE, sash="#7a4a3c", panes=(2, 3), colours=colours, pane=pane, plain=True, age=.5, **how)


def brow(m, x, z, u, by=.2, out=.07):
    """A raised fold over a head, with short ends."""
    p = folded(u.w, u.rise, by)
    p = [(p[0][0], -.32), *p, (p[-1][0], -.32)]
    sweep(m, "smooth", [(0, -.01), (.1, -.01), (.1, out), (0, out)], [(x + a, 0, z + u.spring + b) for a, b in p[::-1]], up=(0, -1, 0), caps="all", tint=WHITE)


# the front --------------------------------------------------------------------------------------------------------------

def facade(m):
    """Two low wings that climb to the middle, and the middle: a gable of ribs and posts over one deep window."""
    side = stained(1.05, 2.5)
    wall(m, (NAVE, FRONT), (2.5, FRONT), [(2.5, 9.5), (0, 8.1)], [(1.2, 5.0, side)])
    wall(m, (-2.5, FRONT), (-NAVE, FRONT), [(2.5, 8.1), (0, 9.5)], [(1.3, 5.0, side)])
    for s in (-1, 1):
        beam(m, "smooth", (s * 5.05, FRONT - .14, 8.1), (s * 2.5, FRONT - .14, 9.52), .4, .14, up=(0, 0, 1), bevel=.01, tint=WHITE)
        m.quads("smooth", [[(s * 2.5, FRONT - .3, 6.4), (s * 5, FRONT - .3, 6.4), (s * 5, FRONT - .3, 8.1), (s * 2.5, FRONT - .3, 9.5)][::s]], tint=WHITE)
        post(m, s * 4.75, FRONT - .1, 4.15, 9.1, .5)
    with m.along((NAVE, FRONT), (2.5, FRONT)):
        brow(m, 1.2, 5., side)
    with m.along((-2.5, FRONT), (-NAVE, FRONT)):
        brow(m, 1.3, 5., side)
    with m.at(0, .35):
        _middle(m)


def _middle(m):
    wide, x0, top, peak = 5.2, 2.6, 10.2, 12.9
    big = Folded(3.5, 5.3, 1.9, kind="open", wall=("smooth", WHITE), case=None)
    with m.along((x0, FRONT), (-x0, FRONT)):
        walls.render(m, [(0, LOW), (wide, LOW), (wide, top), (x0, peak), (0, top)], [big.hole(x0, 4.5), (x0 - .95, .75, x0 + .95, 3.3)], WHITE, "smooth", age=.12)
        with m.at(x0, 0, 4.5):
            _deep(m, big)
        brow(m, x0, 4.5, big, .16, .11)
        for x in (.95, 1.45, 1.95, 3.25, 3.75, 4.25):
            under = 4.5 + big.spring + np.interp(x, *(folded(big.w, big.rise, .3)[::-1] + (x0, 0)).T)
            beam(m, "smooth", (x, -.03, under), (x, -.03, np.interp(x, (0, x0, wide), (top, peak, top)) - .1), .1, .07, up=(0, -1, 0), bevel=0, tint=WHITE)
    with m.along((-x0, FRONT - .55), (x0, FRONT - .55)):                             # its back over the roof, and its sides
        panel(m, "smooth", [(0, 7.4), (wide, 7.4), (wide, top), (x0, peak), (0, top)], [(x0 - 1.56, 7.3, x0 + 1.56, 9.5)], tint=WHITE)
    for s in (-1, 1):
        m.quads("smooth", [[(s * x0, FRONT, LOW), (s * x0, FRONT - .55, LOW), (s * x0, FRONT - .55, top), (s * x0, FRONT, top)][::-s]], tint=WHITE)
        beam(m, "smooth", (s * (x0 + .05), FRONT - .27, top + .02), (0, FRONT - .27, peak + .05), .72, .13, up=(0, 0, 1), bevel=.01, tint=WHITE)
        post(m, s * 2.38, FRONT - .2, 4.15, 11.5, .66)
        post(m, s * 1.3, FRONT - .25, 11.2, 12.75, .42)
    post(m, 0, FRONT - .275, 12.7, 14.1, .5)                                      # it starts inside the gable
    with m.at(0, FRONT - .22, 14.2):
        cross(m, 1.15, .14, .78, .62, "smooth", WHITE, flare=.05)


def _deep(m, u):
    """The big opening narrows through a metre of wall to the window at its back: the sun on the road, and a man fallen off his horse."""
    spandrels(m, u, back=False)
    near, far = u.edge(), u.edge() * (.74, .8) + (0, .42)
    net = np.array([[(x, 0, z) for x, z in near], [(x, 1.0, z) for x, z in far]])
    for k in range(len(near) - 1):
        m.grid("smooth", net[:, k:k + 2], None, [[(0, k), (.8, k)], [(0, k + 1), (.8, k + 1)]], tint=WHITE)
    a, b = far[0], far[-1]
    m.quads("smooth", [[(near[-1][0], 0, 0), (near[0][0], 0, 0), (a[0], 1., a[1]), (b[0], 1., b[1])]], tint="#dcd9cf")
    w, h, z = a[0] * 2, far[:, 1].max() - a[1], a[1]
    leadlight(m, -w / 2, z, w / 2, z + h, (-w / 2, z, w / 2, z + h), SUN, 1.02, glow=1.25)
    for s in (-1, 1):
        beam(m, "gloss", (s * w / 6, .99, z), (s * w / 6, .99, z + h * .93), .06, .06, up=(0, -1, 0), bevel=0, tint="#7a4a3c")
    for t in (.24, .48, .71):
        beam(m, "gloss", (-w / 2, .985, z + h * t), (w / 2, .985, z + h * t), .05, .06, bevel=0, tint="#7a4a3c")
    sweep(m, "gloss", [(-.07, -.05), (.03, -.05), (.03, .05), (-.07, .05)], [(x, .98, z) for x, z in far[::-1]], up=(0, -1, 0), tint="#7a4a3c")


# the body ----------------------------------------------------------------------------------------------------------------

def nave(m):
    """Four bays with coloured windows on either side, a stepped buttress between each and the next."""
    north, south = CROSSING + ARM, 8.
    for s in (-1, 1):
        a, b = ((NAVE, north), (NAVE, south)) if s > 0 else ((-NAVE, south), (-NAVE, north))
        long, u = south - north, stained(1.55, 3.3)
        at = [long * (k + .5) / 4 for k in range(4)]
        wall(m, a, b, [(long, EAVE - .1), (0, EAVE - .1)], [(x, 2.1, u) for x in at])
        with m.along(a, b):
            for x in at:
                brow(m, x, 2.1, u)
            for k in range(5):
                _prop(m, min(max(long * k / 4, .3), long - .3))
            scallops(m, 0, long, EAVE - .5)
            for k in (1, 3):
                fittings.downpipe(m, long * k / 4 + .42, -.02, .1, EAVE - .05, out=.3, tint="#dcdad2", plain=True)
            wear.band(m, "splash", 0, long, LOW + .5, .8, .5, y=-.004)
        a, b = ((NAVE, BACK), (NAVE, CROSSING - ARM)) if s > 0 else ((-NAVE, CROSSING - ARM), (-NAVE, BACK))
        wall(m, a, b, [(3.9, EAVE - .1), (0, EAVE - .1)], [(1.95, 2.4, Folded(1.2, 2.7, kind="slats", wall=("smooth", WHITE), shade=OXBLOOD, deep=.14))])


def _prop(m, x, w=.52, high=5.5):
    for out, top, w in ((.5, 2.2, w), (.3, high, w - .05)):
        box(m, "smooth", (x - w / 2, -out, LOW), (x + w / 2, 0, top), bevel=.012, hide="ftb", tint=WHITE)
        plate_ = [(x - w / 2 - .04, -out - .05, top), (x + w / 2 + .04, -out - .05, top), (x + w / 2 + .04, 0, top + .3), (x - w / 2 - .04, 0, top + .3)]
        m.quads("smooth", [plate_], tint="#dedbd0")
        m.put("smooth", plate_ + [(x - w / 2 - .04, 0, top), (x + w / 2 + .04, 0, top)], [(0, 3, 4), (1, 5, 2)], tint=WHITE)
        m.quads("smooth", [[plate_[1], plate_[0], (x - w / 2 - .04, 0, top), (x + w / 2 + .04, 0, top)]], tint=WHITE)


def transept(m, s):
    """An arm of the cross: the same front once more, smaller, with a wide window."""
    y0, y1, top, peak, wide = CROSSING - ARM, CROSSING + ARM, 7.5, 9.9, 2 * ARM
    a, b = ((REACH, y0), (REACH, y1)) if s > 0 else ((-REACH, y1), (-REACH, y0))
    u = stained(2.5, 4.3, rise=1.35)
    wall(m, a, b, [(wide, top), (ARM, peak), (0, top)], [(ARM, 2.0, u)])
    with m.along(a, b):
        brow(m, ARM, 2.0, u, .24, .12)
        for x in (.28, wide - .28):
            post(m, x, .12, LOW, 8.7, .6)
        for x in (1.55, wide - 1.55):
            post(m, x, .23, 7.9, 9.6, .4)
        post(m, ARM, .25, 9.5, 10.9, .44)
        with m.at(ARM, .25, 10.9):
            cross(m, .8, .1, .55, .62, "smooth", WHITE, flare=.035)
        for p, q in (((.3, top + .263), (ARM, peak + .03)), ((ARM, peak + .03), (wide - .3, top + .263))):
            beam(m, "smooth", (p[0], .15, p[1]), (q[0], .15, q[1]), .46, .13, up=(0, 0, 1), bevel=.01, tint=WHITE)
        wear.band(m, "splash", .6, wide - .6, LOW + .5, .8, .5, y=-.004)
        for x in np.arange(2.05, 4.3, .42):
            box(m, "smooth", (x - .05, -.06, 6.75), (x + .05, 0, np.interp(x, (0, ARM, wide), (top, peak, top)) - .15), bevel=0, hide="f", tint=WHITE)
    with m.along(b, a):                                                  # the back of the gable
        with m.at(0, -.32):
            panel(m, "smooth", [(0, 6), (wide, 6), (wide, top), (ARM, peak), (0, top)], tint=WHITE)
    for y, way in ((y0, 1), (y1, -1)):
        p, q = (s * NAVE, y), (s * REACH, y)
        p, q = (p, q) if s * way > 0 else (q, p)
        slim = stained(.8, 2.6)
        wall(m, p, q, [(REACH - NAVE, EAVE - .1), (0, EAVE - .1)], [((REACH - NAVE) / 2, 2.4, slim)])
        with m.along(p, q):
            brow(m, (REACH - NAVE) / 2, 2.4, slim)


def roof(m):
    """Blue tin turned chalky: the long roof, and the two short ones that run into it."""
    high = lambda x: RIDGE - STEEP * abs(x)
    e, y0, y1, look = NAVE + .35, BACK + .3, FRONT - .2, dict(tint=ROOF, plain=True, age=.3)
    p = lambda x, y: (x, y, high(x))
    right, left = [p(e, y0), p(e, y1), p(0, y1), p(0, y0)], [p(-e, y1), p(-e, y0), p(0, y0), p(0, y1)]
    roofs.cover(m, "seam", right, **look), roofs.cover(m, "seam", left, **look)
    roofs.cap(m, "seam", p(0, y0), p(0, y1), roofs.normal(left), roofs.normal(right), ROOF)
    for s, q in ((1, right), (-1, left)):
        roofs.eaves(m, [q[0], q[1]], .17, tint=WHITE, gutter="#dcdad2", closed=False, plain=True)
        xs = sorted((s * (NAVE - .05), s * e))
        floor(m, "gloss", [(xs[0], y0), (xs[1], y0), (xs[1], y1), (xs[0], y1)], EAVE - .18, flip=True, cut=3., tint=WHITE)
        for y in (y0, y1):
            _lid(m, [(xs[0], y, EAVE - .18), (xs[1], y, EAVE - .18), (xs[1], y, high(xs[1])), (xs[0], y, high(xs[0]))])
        _arm_roof(m, s, look)
    rooftop.spread(m, right, "seam", ["vent", "patch"], avoid=[(5, 0, 9, 5), (22, 0, 9, 9)]), rooftop.spread(m, left, "seam", ["patch", "stack"], avoid=[(18, 0, 9, 5), (0, 0, 6, 9)])


def _lid(m, q):
    """Closes the end of a boxed eave, seen from either side."""
    q = np.array(q, float)
    off = .004 * unit(np.cross(q[1] - q[0], q[2] - q[0]))
    m.quads("gloss", [q + off, q[::-1] - off], tint=WHITE)


def _arm_roof(m, s, look, top=9.5, e=3.35):
    slope = (top - EAVE + .1) / e
    x = lambda dy: (RIDGE - top + slope * dy) / STEEP
    far = REACH - .2
    for k in (-1, 1):
        q = [(s * x(e), CROSSING + k * e, EAVE - .1), (s * far, CROSSING + k * e, EAVE - .1), (s * far, CROSSING, top), (s * x(0), CROSSING, top)]
        q = q if s * k < 0 else [q[1], q[0], q[3], q[2]]
        roofs.cover(m, "seam", q, **look)
        roofs.eaves(m, [q[0], q[1]], .17, tint=WHITE, gutter="#dcdad2", closed=False, plain=True)
        ys = sorted((CROSSING + k * ARM - .02 * k, CROSSING + k * e))
        xs = sorted((s * NAVE, s * far))
        floor(m, "gloss", [(xs[0], ys[0]), (xs[1], ys[0]), (xs[1], ys[1]), (xs[0], ys[1])], EAVE - .28, flip=True, cut=3., tint=WHITE)
        over = lambda y: top - slope * abs(y - CROSSING) - .004
        _lid(m, [(s * far, ys[0], EAVE - .28), (s * far, ys[1], EAVE - .28), (s * far, ys[1], over(ys[1])), (s * far, ys[0], over(ys[0]))])
    a, b = roofs.normal([(0, 0, 0), (0, -s, 0), (-1, 0, 0)]), (0, 0, 1.)
    n1, n2 = np.array([0, -slope, 1]) / np.hypot(1, slope), np.array([0, slope, 1]) / np.hypot(1, slope)
    first, last = (s * x(0), CROSSING, top), (s * far, CROSSING, top)
    roofs.cap(m, "seam", first, last, n2 if s > 0 else n1, n1 if s > 0 else n2, ROOF)


# behind ------------------------------------------------------------------------------------------------------------------

def back(m):
    """The east end: three tall lights, and the vestry with a flat roof where the flowers, the hymn books and the sherry are kept."""
    wide, tall = 2 * NAVE, (stained(.95, 3.6), stained(.95, 4.3), stained(.95, 3.6))
    wall(m, (-NAVE, BACK), (NAVE, BACK), [(wide, 7.2), (NAVE, 11.45), (0, 7.2)], [(x, 4.2, u) for x, u in zip((3.3, 5., 6.7), tall)])
    with m.along((-NAVE, BACK), (NAVE, BACK)):
        for x, u in zip((3.3, 5., 6.7), tall):
            brow(m, x, 4.2, u)
        for p, q in (((.3, 7.49), (NAVE, 11.5)), ((NAVE, 11.5), (wide - .3, 7.49))):
            beam(m, "smooth", (p[0], .2, p[1]), (q[0], .2, q[1]), .56, .14, up=(0, 0, 1), bevel=.01, tint=WHITE)
        for x in (.28, wide - .28):
            post(m, x, .15, LOW, 8.3, .6)
        post(m, NAVE, .25, 11.2, 12.5, .44)
    with m.along((NAVE, BACK + .42), (-NAVE, BACK + .42)):
        panel(m, "smooth", [(0, 6), (wide, 6), (wide, 7.2), (NAVE, 11.45), (0, 7.2)], tint=WHITE)
    _vestry(m)


def _vestry(m, half=3.6, deep=2.3, high=3.3):
    y = BACK - deep
    w = Window(.95, 1.2, panes=(1, 1), plain=True, room="office", trim=WHITE, case="line", hood=None)
    door = Door(.95, 2.1, "panel", "#a3262a", trim=WHITE, step=False, transom=.35)
    wall(m, (-half, y), (half, y), [(2 * half, high), (0, high)], [(1.3, 1.25, w), (5.9, 1.25, w), (3.5, .35, door)])
    wall(m, (half, y), (half, BACK), [(deep, high), (0, high)], [(deep / 2, 1.25, w)])
    wall(m, (-half, BACK), (-half, y), [(deep, high), (0, high)])
    ring = [(-half, BACK), (-half, y), (half, y), (half, BACK)]
    moulding(m, ring, "cap", high - .18, .24, .16, stuff="smooth", tint=WHITE, joint=0)
    floor(m, "membrane", [(-half - .1, y - .1), (half + .1, y - .1), (half + .1, BACK), (-half - .1, BACK)], high + .05, tint="#c9c9c4")
    with m.along((-half, y), (half, y)):
        for k in range(2):
            box(m, "concrete", (2.7 - .1 * k, -.5 - .32 * k, -.3), (4.3 + .1 * k, 0, .34 - .17 * k), bevel=.012, hide="bf", tint="#b5b0a4")
        lamps.bulkhead(m, 4.45, 0, 2.35, plain=True), street.intercom(m, 4.3, 0, 1.45, slot=True)
        fittings.meter(m, 6.75, -.0, 1.5, top=high - .2, tint="silver", plain=True)
        modern.aircon(m, 1.3, 2.6)
        wear.band(m, "splash", 0, 2 * half, .03, .6, .6, y=-.004, holes=[(2.9, 0, 4.1, 2.5)])

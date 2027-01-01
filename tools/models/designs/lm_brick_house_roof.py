"""The roofs of the Old Costume House: red sheet with a line of dark tiles along every eave, rafters in ochre, two gables and a hipped block crossing them, a dormer
at each end, tall chimneys and the little gablets that air the roof.

Slopes are lists of corners, the eave first and from left to right as seen from outside. Only the half at +x is written down; the other is its mirror image.
"""
import numpy as np

from parts import roofs
from parts.mouldings import moulding
from parts.rooms import cell, pane
from parts.roofs_more import valley
from parts.wear import stain
from shop.mesh import Model, unit
from shop.outline import grow, oblong
from shop.solids import beam, box, floor, lathe, rod, sweep, tube

from .lm_brick_plan import BB, BF, BOARDS, BX, CLAY, DARK, EAVE, GUTTER, LEAN, PB, PEAK, PF, PX, RAFTER, ROOF, SHOULDER, VF, VX
from .lm_brick_work import bloom, face, prism, slab, square

OVER, FLARE, IN = 1.05, .47, 1.6                       # how far the block's eaves reach, how flat they set off, and for how far
LOW = EAVE + .16 - OVER * FLARE                        # the edge of that eave
KNEE, TOP, RIDGE = LOW + IN * FLARE, 19.9, 4.6             # where it turns steep, its ridge, and half the ridge's length
MID = (BF + BB) / 2
HIGH = PEAK - .12                                      # the ridge over the gables; its slopes fall a metre in a metre
REACH, EDGE = .75, 6.22                                # the porch roof: how far it reaches over its walls, and the height of its edge


def roof(m):
    hall_roof(m)
    gable_roof(m)
    porch_roof(m)
    for y, turn in ((VF, 0), (BB, 180)):
        gable_edge(m, abs(y), turn)
    for s in (-1, 1):
        dormer(m, s)
        for x, y, w, d, top, foot in ((5.35, .95, .86, 1.2, 20.7, 13.6), (5.75, -5.3, 1.45, .86, 20., 12.4)):
            chimney(m, s * x, y, w, d, top + .25 * s, foot)


def lay(m, plane, both=True):
    """One slope of sheet, and its mirror image."""
    for p in (plane, mirrored(plane))[:1 + both]:
        roofs.cover(m, "seam", p, ROOF, gap=.5, age=.3, plain=True)


def mirrored(plane):
    """The same slope on the other side of the house, its corners still left to right."""
    q = [(-x, y, z) for x, y, z in plane]
    return [q[1], q[0], *q[:1:-1]]


# the block ---------------------------------------------------------------------------------------------------------------

def hall_roof(m):
    """Hips that set off flat over the eaves and then climb steeply, cut off where the gable roof passes through them."""
    steep = (TOP - KNEE) / (BF + OVER - IN - MID)
    ex, fx = BX + OVER, BX + OVER - IN
    for near, far, s in ((BF, BB, 1), (BB, BF, -1)):          # the front slope, and the back one
        edge, knee = near + s * OVER, near + s * (OVER - IN)
        flat = [(ex, edge, LOW), (VX, edge, LOW), (VX, knee, KNEE), (fx, knee, KNEE)]
        high = [(fx, knee, KNEE), (VX, knee, KNEE), (HIGH - TOP, MID, TOP), (RIDGE, MID, TOP)]          # its edge runs in under the gables' roof
        for p in (flat, high):
            p = p if s > 0 else [p[1], p[0], *p[:1:-1]]
            lay(m, p)
        eave(m, (ex, edge, LOW), (VX, edge, LOW), FLARE, OVER, hips=(1, 0)) if s > 0 else eave(m, (VX, edge, LOW), (ex, edge, LOW), FLARE, OVER, hips=(0, 1))
        eave(m, (-VX, edge, LOW), (-ex, edge, LOW), FLARE, OVER, hips=(0, 1)) if s > 0 else eave(m, (-ex, edge, LOW), (-VX, edge, LOW), FLARE, OVER, hips=(1, 0))
        if s < 0:
            returns(m, edge)
    y0, y1 = BB - OVER, BF + OVER
    flat = [(ex, y0, LOW), (ex, y1, LOW), (fx, y1 - IN, KNEE), (fx, y0 + IN, KNEE)]
    high = [(fx, y0 + IN, KNEE), (fx, y1 - IN, KNEE), (RIDGE, MID, TOP)]
    lay(m, flat), lay(m, high)
    eave(m, flat[0], flat[1], FLARE, OVER, hips=(1, 1)), eave(m, (-ex, y1, LOW), (-ex, y0, LOW), FLARE, OVER, hips=(1, 1))
    for s in (1, -1):
        for y, knee, n in ((y1, y1 - IN, (0, 1)), (y0, y0 + IN, (0, -1))):
            side, front = unit((s * FLARE, 0, 1.)), unit((0, n[1] * FLARE, 1.))
            roofs.cap(m, "seam", (s * ex, y, LOW), (s * fx, knee, KNEE), side, front, ROOF)
            side, front = unit((s * (TOP - KNEE) / (fx - RIDGE), 0, 1.)), unit((0, n[1] * steep, 1.))
            roofs.cap(m, "seam", (s * fx, knee, KNEE), (s * RIDGE, MID, TOP), side, front, ROOF)
        roofs.cap(m, "seam", (s * (HIGH - TOP), MID, TOP), (s * RIDGE, MID, TOP), unit((0, steep, 1.)), unit((0, -steep, 1.)), ROOF)


def returns(m, edge):
    """At the back the eaves stop beside the gable: a board closes each of their ends."""
    for s in (1, -1):
        q = np.array([(s * VX, BB, EAVE - .15), (s * VX, edge, LOW - .26), (s * VX, edge, LOW), (s * VX, BB, EAVE + .15)])
        thick = np.array([s * .02, 0, 0])
        foot = np.array([q[0], q[1], q[1] + thick, q[0] + thick])
        m.quads("gloss", [q[::s], q[::-s] + thick, foot[::-s]], tint=GUTTER)


def gable_roof(m):
    """The roof that runs from the front gable to the one at the back."""
    steep = (TOP - KNEE) / (BF + OVER - IN - MID)
    top, low = HIGH - TOP, HIGH - VX
    meets = [near + s * (OVER - IN) - s * (low - KNEE) / steep for near, s in ((BF, 1), (BB, -1))]
    front, back = VF - .3, BB + .3
    for s, y0, y1 in ((1, meets[0], BF), (1, BB, meets[1]), (-1, meets[0], BF), (-1, BB, meets[1])):          # brick between the two roofs, where the gables' eave stands over the other
        with m.along(*(((s * VX, y0), (s * VX, y1)) if s > 0 else ((s * VX, y1), (s * VX, y0)))):
            face(m, CLAY, slab(y1 - y0, KNEE - 1., low + .02))
    near = [(VX, meets[0], low), (VX, front, low), (0, front, HIGH), (0, MID, HIGH), (top, MID, TOP)]
    far = [(VX, back, low), (VX, meets[1], low), (top, MID, TOP), (0, MID, HIGH), (0, back, HIGH)]
    lay(m, near), lay(m, far)
    n = unit((1., 0, 1.))
    roofs.cap(m, "seam", (0, back, HIGH), (0, front, HIGH), n * (-1, 1, 1), n, ROOF)
    for s in (1, -1):
        for y, way in zip(meets, (1, -1)):
            valley(m, (s * VX, y, low), (s * top, MID, TOP), unit((s, 0, 1.)), unit((0, way * steep, 1.)), "seam", .2, GUTTER)
        a, b = (s * (VX + .1), meets[0] - .1, low - .02), (s * (VX + .1), front, low - .02)
        beam(m, "seam", a, b, .24, .1, bevel=.01, cut=3., tint=GUTTER)
        for y, x in ((5.2, 2.4), (-4.6, 2.9)):
            gablet(m, s * x, y, HIGH - x, 90 * s)


def gablet(m, x, y, z, turn, w=1.15, h=.5, slope=1.):
    """A small three-cornered vent: a dark slatted face looking down the slope under two little slopes of its own."""
    with m.at(x, y, z + .03, turn=turn):
        far = h / slope
        for s in (-1, 1):
            q = np.array([(0, -.01, h + .05), (s * (w / 2 + .1), -.01, -.02), (s * .05, far + .1, h + .05)])
            m.put("seam", q[::s], [(0, 1, 2)], tint=ROOF)
            beam(m, "gloss", (0, -.07, h + .015), (s * (w / 2 + .1), -.07, -.055), .136, .085, bevel=0, cut=9., tint=GUTTER)
        e, low = w / 2 + .09, -.07                                          # wide enough to end behind the barge boards and in the roof
        m.put("dark", [(-e, -.02, low), (e, -.02, low), (e, -.02, -.02), (0, -.02, h + .04), (-e, -.02, -.02)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint=(.25, .2, .18))
        for k in range(3):
            half = w / 2 * (1 - (k * .14 + .1) / h)
            beam(m, "gloss", (-half, -.06, k * .14 + .07), (half, -.06, k * .14 + .07), .05, .012, up=(0, -1, .8), bevel=0, cut=9., end="none", tint=GUTTER)


# the porch's -------------------------------------------------------------------------------------------------------------------

def porch_roof(m):
    """A lean-to all round, its hips running from the corners of the porch to those of the block."""
    ex, front, back = PX + REACH, PF + REACH, PB - REACH
    fore = [(ex, front, EDGE), (VX, front, EDGE), (VX, BF, LEAN), (BX, BF, LEAN)]
    end = [(ex, back, EDGE), (ex, front, EDGE), (BX, BF, LEAN), (BX, BB, LEAN)]
    lay(m, fore), lay(m, end)
    rear = [(-ex, back, EDGE), (ex, back, EDGE), (BX, BB, LEAN), (-BX, BB, LEAN)]
    lay(m, rear, False)
    rise = LEAN - EDGE
    for s in (1, -1):
        for y, wall in ((front, BF), (back, BB)):
            roofs.cap(m, "seam", (s * ex, y, EDGE), (s * BX, wall, LEAN), unit((s * rise / (ex - BX), 0, 1.)), unit((0, rise / (y - wall), 1.)), ROOF)
    near, side, far = (rise / (v - w) for v, w in ((front, BF), (ex, BX), (-back, -BB)))
    eave(m, (ex, front, EDGE), (VX, front, EDGE), near, REACH, (1, 0)), eave(m, (-VX, front, EDGE), (-ex, front, EDGE), near, REACH, (0, 1))
    eave(m, (-ex, front, EDGE), (-ex, back, EDGE), side, REACH, (1, 1)), eave(m, (ex, back, EDGE), (ex, front, EDGE), side, REACH, (1, 1))
    eave(m, (-ex, back, EDGE), (ex, back, EDGE), far, REACH, (1, 1))
    for a, b in (((BX, BF), (VX, BF)), ((-VX, BF), (-BX, BF)), ((-BX, BF), (-BX, BB)), ((-BX, BB), (BX, BB)), ((BX, BB), (BX, BF))):          # lead let into the brick over it
        sweep(m, "seam", [(0, -.01), (.14, -.03), (.14, -.0), (.015, .15), (0, .15)], [(*a, LEAN), (*b, LEAN)], limit=30, cut=3., tint=GUTTER)


# eaves ----------------------------------------------------------------------------------------------------------------------------

def eave(m, a, b, slope, over, hips=(0, 0), gap=.52):
    """Everything along one eave from a to b, left to right from outside: gutter, tiles standing on it, boards under it and the ends of the rafters.
    hips says at which ends the roof turns a corner."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, way = float(np.linalg.norm(b - a)), unit(b - a)
    back, out = np.array([-way[1], way[0], 0]), np.array([way[1], -way[0], 0])
    shape = [(0, -.26), (.03, -.26), (.045, -.2), (.045, -.1), (.1, -.06), (.12, .0), (.12, .03), (0, .03)]
    p, q = a - way * .12 * hips[0], b + way * .12 * hips[1]
    sweep(m, "gloss", shape, [p, q], limit=30, cut=3., tint=GUTTER, vary=.02)
    under = np.array([[a + back * d + way * d * hips[0], b + back * d - way * d * hips[1]] for d in (.0, over + .06)]) + (0, 0, -.08)
    under[1, :, 2] += slope * (over + .06)
    cols = np.linspace(0, 1, max(2, round(long / 2.5)) + 1)[:, None]
    net = np.array([r[0] + (r[1] - r[0]) * cols for r in under])[::-1]
    m.grid("paint", net, None, [[(s * long, d) for s in cols[:, 0]] for d in (0, over)], tint=BOARDS)
    for s in np.linspace(.2, long - .2, max(2, round(long / gap))):
        rafter(m, a + way * s - (0, 0, .15), back, min([over] + [d - .1 for d, h in ((s, hips[0]), (long - s, hips[1])) if h]), slope)
    kit = _tile(slope)
    count = round(long / .29)
    m.place(kit, [(*(a + way * (long * (k + .5) / count) + out * .02 + (0, 0, .03)), np.degrees(np.arctan2(way[1], way[0]))) for k in range(count)], vary=.12)


def rafter(m, at, back, far, slope):
    """The end of one rafter under the boards, as far as the wall or the line of a hip."""
    if far > .15:
        beam(m, "paint", at + back * .05 + (0, 0, .05 * slope), at + back * far + (0, 0, far * slope), .085, .13, bevel=0, cut=9., hide="t", tint=RAFTER, vary=.05)


def _tile(slope):
    """One half-round tile end, as it stands over the gutter and runs back into the roof: 8 triangles."""
    kit = Model("tile end", 5)
    a = np.linspace(0, np.pi, 4)
    ring = np.stack([-.094 * np.cos(a), 0 * a, .088 * np.sin(a)], -1)
    far = ring * (.7, 1, .3) + (0, .4, .4 * slope - .07)
    n = np.stack([-np.cos(a), 0 * a, np.sin(a)], -1)
    kit.grid("claytile", [ring, far], [n, n], [[(x, 0) for x in a * .09], [(x, .4) for x in a * .09]], tint=DARK)
    kit.put("cement", [*ring], [(0, 2, 1), (0, 3, 2)], [(0, -1., 0)] * 4, tint="#5b5048")
    return kit


# what stands on them --------------------------------------------------------------------------------------------------------------

def gable_edge(m, y, turn):
    """The dark metal over a gable's climbing edges, a block at each shoulder and an urn on the point."""
    with m.at(turn=turn):
        for s in (1, -1):
            a, b = np.array([s * (VX + .1), y - .17, SHOULDER - .03]), np.array([0, y - .17, PEAK + .07])
            up = unit((s, 0, 1.))
            beam(m, "seam", a, b, .54, .13, up=up, bevel=.03, cut=3., tint=DARK)
            beam(m, "seam", a + up * .09, b + up * .09, .34, .06, up=up, bevel=.02, cut=3., tint=DARK)
            x = (0, s * VX)[::s]          # between the roof and this metal, which one sees from behind
            m.quads("seam", [[(p, y - .42, HIGH - abs(p) - .04) for p in x] + [(p, y - .42, PEAK - abs(p)) for p in x[::-1]]], tint=DARK)
            x0, x1 = sorted((s * (VX - .42), s * (VX + .14)))
            box(m, "seam", (x0, y - .5, SHOULDER - .34), (x1, y + .12, SHOULDER + .18), bevel=.03, tint=DARK)
            box(m, "seam", (x0 - .05, y - .53, SHOULDER + .18), (x1 + .05, y + .17, SHOULDER + .27), bevel=.025, tint=DARK)
            box(m, "seam", (x0 + .02, y - .5, SHOULDER - .44), (x1 - .04, y + .09, SHOULDER - .34), bevel=.025, tint=DARK)
        box(m, "seam", (-.34, y - .48, PEAK - .2), (.34, y + .12, PEAK + .24), bevel=.04, tint=DARK)
        line = [(.16, 0), (.16, .06), (.09, .12), (.08, .2), (.2, .27), (.23, .36), (.23, .44), (.3, .48), (.3, .55), (.16, .6), (.1, .66), (0, .68)]
        lathe(m, "stone", line, 0, y - .18, PEAK + .24, 14, limit=45, tint=DARK)


def chimney(m, x, y, w, d, top, foot):
    """A tall stack: a belt of moulded courses, a head that steps out, a stone lid, and a hundred years of soot."""
    ring = oblong(w, d, x, y)
    for out, z0, z1 in ((.0, foot, top - 1.1), (.05, top - 1.1, top - .95), (-.02, top - .95, top - .42), (.03, top - .42, top - .32), (.07, top - .32, top - .2), (.11, top - .2, top - .06)):
        prism(m, CLAY, grow(ring, out), z0, z1)
        if out > 0:
            for z, flip in ((z0, True), (z1, False)):
                floor(m, "stone", grow(ring, out), z, flip=flip, tint=CLAY.trim)
    box(m, "stone", (x - w / 2 - .15, y - d / 2 - .15, top - .06), (x + w / 2 + .15, y + d / 2 + .15, top + .06), bevel=.03, tint="#7c7268")
    for k in (-1, 1):
        box(m, "dark", (x + k * w * .22 - w * .15, y - d * .24, top + .03), (x + k * w * .22 + w * .15, y + d * .24, top + .064), bevel=0, hide="b", tint=(.15, .13, .12))
    moulding(m, grow(ring, .0), [(0, 0), (1, 0), (1, .5), (.3, 1), (0, 1)], foot + .7, .2, .05, True, joint=0, tint=GUTTER)
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        with m.along(a, b):
            long = abs(a[0] - b[0]) + abs(a[1] - b[1])
            stain(m, "soot", long / 2, top - .42, long * .96, 1.1, m.rnd(.3, .6), .025)
            bloom(m, CLAY, long / 2, top - 1.1, long * .9, -m.rnd(.5, 1.), m.rnd(.3, .6))


def dormer(m, s):
    """Three little windows under a hipped roof, standing just over the eave at the end of the block."""
    slope = (TOP - KNEE) / (BX + OVER - IN - RIDGE)
    at = lambda z: BX + OVER - IN - (z - KNEE) / slope                       # where the roof has this height
    face_, half, low, high, over, peak = 10.75, 1.7, 13.35, 14.72, .5, 16.1
    with m.at(0, MID, 0, turn=0 if s > 0 else 180):
        with m.along((face_, -half), (face_, half)):
            lights(m, 2 * half, low, high)
        for k in (1, -1):
            tri = np.array([(face_, k * (half - .004), low), (at(high), k * (half - .004), high), (face_, k * (half - .004), high)])
            m.put("paint", tri if k > 0 else tri[::-1], [(0, 1, 2)], [(0, k, 0.)] * 3, tri[:, ::2], tint="#96402f")
        edge, e = high + .06, half + over
        side = [(at(edge), e, edge), (face_ + over, e, edge), (9.6, 0, peak), (at(peak), 0, peak)]
        front = [(face_ + over, -e, edge), (face_ + over, e, edge), (9.6, 0, peak)]
        other = [(x, -y, z) for x, y, z in side]
        for p in ([side[1], side[0], side[3], side[2]], front, other):
            roofs.cover(m, "seam", p, ROOF, gap=.46, age=.2, plain=True)
        for a, b in ((side[1], side[0]), (front[0], front[1]), (other[0], other[1])):
            roofs.fascia(m, a, b, .16, tint=GUTTER, drip=ROOF)
        floor(m, "paint", [(at(edge) - .3, -e), (face_ + over, -e), (face_ + over, e), (at(edge) - .3, e)], edge - .1, flip=True, tint=BOARDS)
        n = [roofs.normal(p) for p in ([side[1], side[0], side[3]], front, other)]
        for a, b, i, j in ((side[1], side[2], 1, 0), (other[1], other[2], 2, 1), (side[3], side[2], 2, 0)):
            roofs.cap(m, "seam", a, b, n[i], n[j], ROOF, .1)


def lights(m, wide, low, high):
    """The dormer's front: red boards, three casements in red frames with a dark line round the glass."""
    gap = .1
    each = (wide - gap * 4) / 3
    m.quads("paint", [[(0, 0, low), (wide, 0, low), (wide, 0, low + .22), (0, 0, low + .22)]], tint="#96402f")
    for k in range(4):
        x = k * (each + gap)
        box(m, "paint", (x, -.03, low + .2), (x + gap, .1, high), bevel=0, hide="bt", tint="#a04835")
    box(m, "paint", (-.06, -.1, low + .18), (wide + .06, .1, low + .24), bevel=.008, tint="#a04835")
    box(m, "paint", (-.004, -.02, high - .1), (wide + .004, .1, high + .1), bevel=0, tint="#96402f")
    for k in range(3):
        x0, place = gap + k * (each + gap), cell(m, "blind")
        square(m, "gloss", x0, low + .24, x0 + each, high - .1, .05, .03, .03, "#c9bda6")
        pane(m, place, x0 + .05, low + .28, x0 + each - .05, high - .14, (x0, low + .2, x0 + each, high - .1), .05, .8)


def downpipe(m, a, b, out, top, foot, reach):
    """A round pipe from the gutter in a swan's neck to the wall and down it. a, b is its place on the wall, out the way off it."""
    o, p = np.array([*out, 0.]), np.array([a, b, 0.])
    near = .1
    line = [p + o * reach + (0, 0, top), p + o * reach + (0, 0, top - .18), p + o * (reach * .8) + (0, 0, top - .34), p + o * (near + .12) + (0, 0, top - .72), p + o * near + (0, 0, top - .9),
            p + o * near + (0, 0, foot)]
    tube(m, "gloss", line, .055, 7, end="none", tint=GUTTER)
    for z in np.linspace(foot + .5, top - 1.1, max(2, round((top - foot) / 2))):
        rod(m, "gloss", p + o * near + (0, 0, z - .03), p + o * near + (0, 0, z + .03), .072, 7, tint=GUTTER)


def pipes(m):
    for s in (1, -1):
        downpipe(m, s * (BX - .35), BF, (0, 1), LOW - .1, LEAN + .1, OVER - .05)
        downpipe(m, s * (BX - .35), BB, (0, -1), LOW - .1, LEAN + .1, OVER - .05)
        downpipe(m, s * (VX + .4), BB, (0, -1), LOW - .1, LEAN + .1, OVER - .05)
        downpipe(m, s * PX, PF - .62, (s, 0), EDGE - .1, .1, REACH - .05)
        downpipe(m, s * (PX - .62), PB, (0, -1), EDGE - .1, .1, REACH - .05)

"""The verandas of the Millionaire's House: two floors of round columns and turned balusters that go round its front corners in a quarter of a circle.

Everything that bends follows one line: so many metres outside the walls of the front block, which at a corner is an arc about it.
"""
import math

import numpy as np

from parts.mouldings import blocks, walk
from parts.wear import stain
from shop.mesh import Model
from shop.solids import beam, box, lathe, plate, sweep

from .lm_houses2_rich import BACK, CEILING, FLOOR, FRONT, GREY, HAINT, HEAD, MID, RX, SOFFIT, STONE, TRIM, UPPER, WX, flat

EDGE, LINE, FOOT, PARTS = 2.35, 2.18, 2.25, 8             # how far out the floor ends, the columns stand, and the stone under them; pieces in a quarter turn
BEAM, RAIL = 4.0, .88                                     # the underside of the lower beam, the height of the rails
STEPS, GOING, FALL = 1.66, .3, .15                        # the steps: half their width, a tread, a riser
LOOK = dict(tint=TRIM, vary=.02)


def bend(out, y=MID, n=PARTS):
    """The line out metres outside the front block, counter-clockwise from y on its +x side round the front to y on the other."""
    a = np.radians(np.linspace(0, 90, n + 1))
    arc = np.stack([out * np.cos(a), out * np.sin(a)], -1)
    right, left = arc + (WX, FRONT), arc[::-1] * (-1, 1) + (-WX, FRONT)
    return np.concatenate([[(WX + out, y)], right, left, [(-WX - out, y)]])


def ring(out):
    """The same line closed round the wider block behind, whose walls are as far out as the columns."""
    return bend(out, BACK + RX - WX - out)


def level(line, z):
    return np.column_stack([line, np.full(len(line), float(z))])


def porches(m):
    foot(m)
    for z, low, high in ((FLOOR, FLOOR, BEAM), (UPPER, UPPER, HEAD - .28)):
        deck(m, z)
        columns(m, low, high, z == FLOOR)
        rails(m, z, z == FLOOR)
    beams(m)
    for z in (CEILING, HEAD):
        deck(m, z, HAINT, up=False)
    steps(m)


# floors and ceilings ------------------------------------------------------------------------------------------------

def deck(m, z, tint=GREY, up=True, wide=.125):
    """Painted boards: straight out from the walls, and at the corners cut to wedges like the staves of a barrel. Seen from above, or from below."""
    far, d = (EDGE - .02, .012) if up else (LINE, -.012)
    for x0, y0, x1, y1, run in ((-WX, FRONT, WX, FRONT + far, "y"), (WX, MID, WX + far, FRONT, "x"), (-WX - far, MID, -WX, FRONT, "x")):
        _strips(m, x0, y0, x1, y1, z, tint, up, run, wide if up else .15)
    for s in (-1, 1):
        _staves(m, s, far, z, tint, up)
    _behind(m, far, z - d, up)


def _behind(m, far, z, up):
    """What one sees between the boards: the dark under a floor or over a ceiling."""
    line = bend(far - .01, n=4)
    for a, b in zip(line, line[1:]):
        p, q = ((min(max(x, -WX), WX), min(y, FRONT)) for x, y in (a, b))
        shape = [(*c, z) for c in ((a, b, q, p) if math.dist(p, q) > .01 else (a, b, p))]
        flat(m, "dark", shape if up else shape[::-1], tint="umber")


def _strips(m, x0, y0, x1, y1, z, tint, up, run, wide):
    a0, a1, b0, b1 = (x0, x1, y0, y1) if run == "y" else (y0, y1, x0, x1)
    rows = np.linspace(a0, a1, round((a1 - a0) / wide) + 1)
    lift = m.dice.normal(0, .001, len(rows) - 1)
    q = np.array([[(a + .002, b0, z + h), (b - .002, b0, z + h), (b - .002, b1, z + h), (a + .002, b1, z + h)] for a, b, h in zip(rows, rows[1:], lift)])
    grain = q[..., (1, 0)]
    q = q if run == "y" else q[..., (1, 0, 2)]
    flip = (run == "y") != up
    m.quads("gloss", q[:, ::-1] if flip else q, grain[:, ::-1] if flip else grain, tint=tint, vary=.05)


def _staves(m, s, far, z, tint, up, count=26, hub=.16):
    a = np.radians(np.linspace(0, 90, count + 1))
    at = lambda r, t: (s * (WX + r * math.cos(t)), FRONT + r * math.sin(t), z)
    gap = .002
    q = [[at(hub, p + gap / hub), at(far, p + gap / far), at(far, r - gap / far), at(hub, r - gap / hub)][::1 if (s > 0) == up else -1] for p, r in zip(a, a[1:])]
    m.quads("gloss", q, [[(0, 0), (far, 0), (far, .12), (0, .12)][::1 if (s > 0) == up else -1]] * count, tint=tint, vary=.05)
    cap = [(s * WX, FRONT, z)] + [at(hub - .004, t) for t in a[::13]]
    m.quads("gloss", [cap if (s > 0) == up else cap[::-1]], tint=tint)


# columns and rails --------------------------------------------------------------------------------------------------

def stops():
    """How far along the columns' line each of them stands: two and two beside the steps."""
    way = walk(bend(LINE))
    side, arc = FRONT - MID, math.hypot(*(bend(LINE)[2] - bend(LINE)[1])) * PARTS
    half = [.22, 2.5, side, side + arc / 2, side + arc] + [side + arc + WX - x for x in (4.3, 2.16, 1.66)]
    return way, half + [way.long - s for s in half[::-1]]


def columns(m, z0, z1, fine):
    kit, (way, spots) = Model("column", 5), stops()
    _column(kit, z1 - z0, .132 if fine else .116, fine)
    m.place(kit, [(*way.at(s)[:2], z0, way.turn(s)) for s in spots], vary=.02)


def _column(m, h, r, fine):
    """Turned from one trunk: a round foot on a square block, a shaft that swells, a ring under its square cap. 330 triangles, upstairs 190."""
    p = r * 1.4
    box(m, "gloss", (-p, -p, -.006), (p, p, .07), bevel=.006 if fine else 0, **LOOK)          # its edge stands a finger out over the floor's
    foot = [(1.34, .07), (1.4, .1), (1.34, .135), (1.12, .145), (1.08, .165), (1., .19)] if fine else [(1.3, .07), (1.3, .13), (1., .16)]
    neck = [(.83, h - .27), (.95, h - .26), (.95, h - .235), (.83, h - .225), (.84, h - .14), (1.2, h - .075)] if fine else [(.84, h - .22), (.95, h - .21), (.84, h - .19), (1.18, h - .075)]
    shaft = [(1., h * .33), (.95, h * .62)]
    lathe(m, "gloss", [(r * a, z) for a, z in foot + shaft + neck], seg=14 if fine else 10, limit=42, **LOOK)
    box(m, "gloss", (-p, -p, h - .08), (p, p, h), bevel=.006 if fine else 0, **LOOK)


def rails(m, z, low):
    """A moulded rail on turned balusters between the columns, but for the way in, and none in the narrow gap between two that stand together."""
    way, spots = stops()
    fine, plain = baluster(.65, True), baluster(.65, False)
    for k, (a, b) in enumerate(zip(spots, spots[1:])):
        if b - a > .7 and not (low and k == len(spots) // 2 - 1):
            run(m, way, a + .12, b - .12, z, fine if 1 < k < len(spots) - 3 else plain)


def baluster(h, fine):
    kit = Model("baluster", 3)
    line = [(.03, 0), (.015, .12), (.036, .32), (.013, .7), (.028, .8), (.027, 1)] if fine else [(.021, 0), (.034, .3), (.013, .7), (.026, 1)]
    lathe(kit, "gloss", [(r, h * t) for r, t in line], seg=6 if fine else 5, limit=80, tint=TRIM)
    return kit


def run(m, way, a, b, z, kit, gap=.172, high=RAIL):
    """One stretch of it along a line from a to b metres."""
    line = way.part(a, b) * (1, 1, 0) + (0, 0, z)
    sweep(m, "gloss", [(-.03, high - .09), (.03, high - .09), (.03, high - .055), (.055, high - .04), (.052, high - .012), (.03, high), (-.03, high), (-.052, high - .012), (-.055, high - .04), (-.03, high - .055)], line,
          limit=50, cut=3., **LOOK)
    sweep(m, "gloss", [(-.03, .1), (.03, .1), (.03, .155), (-.03, .155)], line, cut=3., **LOOK)
    n = max(1, round((b - a) / gap))
    spots = [a + (b - a) * (k + .5) / n for k in range(n)]
    m.place(kit, [(*way.at(s)[:2], z + .15, m.rnd(0, 60)) for s in spots], vary=.02)


# the beams, the stone foot and the steps ----------------------------------------------------------------------------

def beams(m):
    """What lies on the columns: a moulded beam with small square teeth under each floor, and the edge of the floor over it."""
    out = .13
    low = [(-out, BEAM), (out, BEAM), (out, BEAM + .15), (out + .015, BEAM + .15), (out + .015, BEAM + .27), (out + .045, BEAM + .31), (out + .045, UPPER - .06), (-out, UPPER - .06)]
    high = [(-out, HEAD - .28), (out, HEAD - .28), (out, HEAD - .12), (out + .015, HEAD - .12), (out + .015, HEAD + .0), (out + .04, HEAD + .03), (out, HEAD + .05), (out, SOFFIT + .01), (-out, SOFFIT + .01)]
    for shape in (low, high):
        sweep(m, "gloss", shape, level(bend(LINE), 0), limit=30, cut=3., **LOOK)
    for z, t in ((UPPER, .055), (FLOOR, .18)):
        nose = [(-.12, z - t - .03), (-.03, z - t - .03), (-.03, z - .045), (.0, z - .045), (.006, z - .025), (0, z - .004), (-.12, z - .004)]
        sweep(m, "gloss", nose, level(bend(EDGE), 0), limit=35, cut=3., **LOOK)
    way = walk(bend(LINE + out))
    s = np.arange(.1, way.long - .05, .135)
    _teeth(m, way, s, UPPER - .075 - .065, .065, .045 + .03)


def _teeth(m, way, spots, z, size, out):
    for s in spots:
        x, y = way.at(s)[:2]
        with m.at(x, y, z, turn=way.turn(s)):
            blocks(m, "gloss", (-size / 2, -out, 0), (size / 2, .002, size), "klrbt", TRIM)


def foot(m):
    """Blocks of pale stone all round the house, a ledge on them, and iron gratings to let the wind in under the floors."""
    line = level(ring(FOOT), 0)
    sweep(m, "ashlar", [(.0, -.6), (.0, STONE - .09)], line, closed=True, ring_closed=False, cut=2.4, tint="#d8d2c2")
    sweep(m, "stone", [(-.01, STONE - .1), (.03, STONE - .1), (.04, STONE - .08), (.04, STONE - .03), (-.06, STONE), (-.1, STONE)], line, closed=True, ring_closed=False, limit=30, cut=2.4, tint="#e2dccd")
    way = walk(ring(FOOT), closed=True)
    for s in np.arange(1.2, way.long - .6, 2.75):
        x, y = way.at(s)[:2]
        if (abs(x) > STEPS + .5 or y < 0) and way.turn(s - .35) == way.turn(s + .35):        # where it runs straight
            with m.at(x, y, .3, turn=way.turn(s)):
                grating(m)


def grating(m, w=.5, h=.2):
    """An iron grating in a hole of the stone foot."""
    m.quads("dark", [[(-w / 2, -.004, 0), (w / 2, -.004, 0), (w / 2, -.004, h), (-w / 2, -.004, h)]], tint="charcoal")
    for x in np.linspace(-w / 2, w / 2, 7):
        beam(m, "iron", (x, -.01, 0), (x, -.01, h), .014, .012, up=(0, -1, 0), bevel=0, hide="b", end="none", tint="black")
    for z in (0, h):
        beam(m, "iron", (-w / 2 - .02, -.012, z), (w / 2 + .02, -.012, z), .03, .02, up=(0, -1, 0), bevel=0, hide="b", tint="black")
    stain(m, "rustrun", 0, -.02, w * .8, .24, .3, -.003)


def steps(m):
    """Six grey treads on white risers between two walls, with rails that come down to a pair of stout posts."""
    y0, count = FRONT + EDGE, round(FLOOR / FALL)
    for k in range(count):
        z, y = FLOOR - FALL * (k + 1), y0 + GOING * k
        box(m, "gloss", (-STEPS, y - .03, z - .02 if k < count - 1 else -.1), (STEPS, y, z + FALL - .032 if k else FLOOR - .06), bevel=0, hide="kltrb", **LOOK)
        if k < count - 1:
            box(m, "gloss", (-STEPS, y - .02, z - .035), (STEPS, y + GOING + .03, z), bevel=.01, hide="klrb", cut=1.7, tint=GREY, vary=.03)
    for s in (-1, 1):
        _string(m, s, y0, count)


def _string(m, s, y0, count):
    """The wall beside the steps, its rail, and the post at its foot."""
    x, far = s * (STEPS + .09), y0 + GOING * (count - 1) + .1
    slope = FALL / GOING
    side = [(y0, -.3), (far, -.3), (far, .2), (far - .02, .24), (y0, .24 + (far - y0 - .02) * slope)]
    with m.along((x + .09, 0), (x + .09, 1)):
        plate(m, "gloss", side, .18, limit=30, **LOOK)
    a, b = np.array((x, y0 + .02, .24 + (far - y0) * slope)), np.array((x, far - .1, .24 + .09 * slope))
    beam(m, "gloss", a + (0, 0, .02), b + (0, 0, .02), .24, .04, bevel=.006, **LOOK)
    for h, w, t in ((.72, .11, .05), (.67, .05, .06), (.1, .05, .05)):
        beam(m, "gloss", a + (0, 0, h), b + (0, 0, h), w, t, bevel=.006 if h > .7 else 0, **LOOK)
    kit, n = baluster(.57, True), 8
    m.place(kit, [(*(a + (b - a) * (k + .5) / n + (0, 0, .1)), m.rnd(0, 60)) for k in range(n)], vary=.02)
    newel(m, x, far + .02, 1.12)


def newel(m, x, y, high, w=.24, z=-.2):
    """A square post with a panel in each side, a moulded cap and a ball on it."""
    h = w / 2
    box(m, "gloss", (x - h, y - h, z), (x + h, y + h, high), bevel=.008, hide="b", **LOOK)
    for out, a, b in ((.025, z, z + .36), (.02, high - .14, high - .11), (.035, high - .03, high + .02), (.02, high + .02, high + .05)):
        box(m, "gloss", (x - h - out, y - h - out, a), (x + h + out, y + h + out, b), bevel=.006, hide="b" if a < 0 else "", **LOOK)
    lathe(m, "gloss", [(.05, 0), (.035, .03), (.075, .07), (.1, .13), (.1, .17), (.07, .23), (0, .26)], x, y, high + .05, 12, limit=60, **LOOK)

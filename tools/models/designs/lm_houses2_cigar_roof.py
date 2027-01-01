"""The roof of the Cigar Baron's House: a low ring of tin round the court, hipped at its corners, with a louvred box at each of them to let the heat out."""
import math

import numpy as np

from parts import roofs, roofs_more
from parts.mouldings import blocks
from parts.windows import slats
from shop.solids import beam, box, lathe

from .lm_houses2_cigar import BACK, FRONT, HX, MINT, PB, PF, PLATE, PX, TRIM

OVER, K, RUN = .45, .36, 3.                               # how far the eave stands out, how steep the roof is, half its width
EAVE, TOP = PLATE + .1 - OVER * K, PLATE + .1 - OVER * K + RUN * K
OUTER = np.array([(HX + OVER, FRONT + OVER), (-HX - OVER, FRONT + OVER), (-HX - OVER, BACK - OVER), (HX + OVER, BACK - OVER)])      # its corners, counter-clockwise
IN = np.sign(OUTER - (0, (FRONT + BACK) / 2)) * RUN
RIDGE, INNER = OUTER - IN, OUTER - 2 * IN
WIDE, FAR, FALL = 4.33, 9.42, .2                          # the veranda's roof: half its width, where its eave is, how steep it is
TIN = "#dce1df"


def roof(m):
    """Eight slopes. The gutters run round in two pieces, and stop where the veranda's roof goes on."""
    style = roofs.Style("seam", TIN, TRIM, TRIM, False, "#c9cfcc", .1, .55, dict(gap=.5))
    level = lambda ring: [(x, y, EAVE) for x, y in ring]
    planes = []
    for k in range(4):
        j = (k + 1) % 4
        out = [(*OUTER[k], EAVE), (*OUTER[j], EAVE), (*RIDGE[j], TOP), (*RIDGE[k], TOP)]
        inside = [(*INNER[j], EAVE), (*INNER[k], EAVE), (*RIDGE[k], TOP), (*RIDGE[j], TOP)]
        style.how["plain"], style.age = k in (1, 2), .46    # lighter seams where one sees the roof from afar
        style.lay(m, out)
        style.how["plain"], style.age = True, .15           # no rust: a slope that widens upwards would have it past its edges
        style.lay(m, inside)
        planes.append((roofs.normal(out), roofs.normal(inside)))
    roofs.eaves(m, level([(-WIDE, OUTER[1][1]), OUTER[1], OUTER[2], OUTER[3], OUTER[0], (WIDE, OUTER[0][1])]), tint=TRIM, gutter=style.gutter, closed=False)
    roofs.eaves(m, level(INNER[::-1]), .16, tint=TRIM, gutter=style.gutter)
    for k in range(4):
        _meetings(m, k, planes[k], planes[k - 1])
        ventilator(m, *RIDGE[k], TOP)
    _veranda_roof(m, roofs.Style("seam", TIN, TRIM, MINT, False, style.gutter, .1, .55, dict(gap=.5)))
    _cornice(m)
    for x, y, out in ((HX - .12, FRONT, (0, 1)), (-HX + .12, FRONT, (0, 1)), (HX - .12, BACK, (0, -1)), (-HX + .12, BACK, (0, -1))):
        roofs.downpipe(m, x, y + out[1] * .03, EAVE - .02, .12, out, TRIM)


def _meetings(m, k, here, before):
    """The hip, the valley and the ridge that begin at one corner."""
    (out, inside), (last, within), j = here, before, (k + 1) % 4
    way = (RIDGE[j] - RIDGE[k]) / np.linalg.norm(RIDGE[j] - RIDGE[k]) * .05
    roofs.cap(m, "seam", (*OUTER[k], EAVE), (*RIDGE[k], TOP), last, out, TIN, level=True)
    roofs_more.valley(m, (*INNER[k], EAVE), (*RIDGE[k], TOP), within, inside, "seam", .14, TIN)
    roofs.cap(m, "seam", (*(RIDGE[k] - way), TOP), (*(RIDGE[j] + way), TOP), out, inside, TIN)


def _veranda_roof(m, style):
    """The front slope goes on over the veranda, a little flatter, on painted rafters."""
    y0 = FRONT + OVER - .04
    z0, z1 = EAVE + .012, EAVE + .012 - (FAR - y0) * FALL
    style.lay(m, [(WIDE, FAR, z1), (-WIDE, FAR, z1), (-WIDE, y0, z0), (WIDE, y0, z0)])
    roofs.fascia(m, (WIDE, FAR, z1), (-WIDE, FAR, z1), .17, tint=TRIM, gutter=style.gutter)
    for s in (-1, 1):
        beam(m, "gloss", (s * (WIDE - .01), y0 - .3, z0 + .3 * FALL - .11), (s * (WIDE - .01), FAR - .02, z1 - .11), .03, .2, bevel=0, tint=TRIM)
        beam(m, "seam", (s * (WIDE - .005), y0 - .3, z0 + .3 * FALL - .001), (s * (WIDE - .005), FAR, z1 - .001), .05, .024, bevel=0, tint=TIN)      # its flashing
    for x in np.linspace(-WIDE + .2, WIDE - .2, 12):
        beam(m, "gloss", (x, FRONT, z0 - .1 + (y0 - FRONT) * FALL), (x, FAR - .012, z1 - .1), .06, .12, bevel=0, hide="t", end="none", tint=MINT)


def _cornice(m):
    """A box under the eaves with a row of blocks beneath it: along the street and both sides, and smaller ones round the court."""
    veranda = [(HX - WIDE - .1, HX + WIDE + .1)]
    for ring, (x, y0, y1), size, past, gaps in ((OUTER, (HX, FRONT, BACK), .12, .05, (veranda, (), None, ())), (INNER[::-1], (PX, PF, PB), .09, 0, ((),) * 4)):
        line = np.array([(np.sign(a) * x, y0 if b > -1 else y1) for a, b in ring])
        for k, gap in enumerate(gaps):
            pair = [k, (k + 1) % 4]
            _soffit(m, ring[pair], line[pair], past)
            if gap is not None:                             # none behind, where nobody was meant to look
                with m.along(*line[pair]):
                    _teeth(m, math.dist(*line[pair]), EAVE - .24, size, gap)


def _soffit(m, edge, wall, past):
    """The level boards between the eave and the wall, and two more up the wall under them."""
    z, long = EAVE - .14, math.dist(*wall)
    m.quads("gloss", [[(*p, z) for p in (wall[0], wall[1], edge[1], edge[0])]], tint=TRIM)
    with m.along(*wall):
        box(m, "gloss", (0, -.035, z - .34), (long, 0, z), bevel=.006, hide="t" if not past else "ft", tint=TRIM)      # round the court one stands behind it, too
        box(m, "gloss", (-past, -.075, z - .1), (long + past, -.03, z), bevel=.008, hide="ftlr", tint=TRIM)


def _teeth(m, long, z, size, leave=()):
    """Blocks as wide as they are high, as far apart as they are wide."""
    x = np.arange(size, long - size, size * 2)
    x = x[[not any(a < v < b for a, b in leave) for v in x]] if len(leave) else x
    blocks(m, "gloss", np.stack([x, 0 * x - .035 - size * .8, 0 * x + z - size], -1), np.stack([x + size, 0 * x - .03, 0 * x + z], -1), "klrb", TRIM)


def ventilator(m, x, y, z, w=.5, tint=TRIM):
    """A square box of louvres on the ridge under a flared tin hat: the house breathes out through four of them. 330 triangles."""
    with m.at(x, y, z):
        box(m, "gloss", (-w - .05, -w - .05, -.75), (w + .05, w + .05, .16), bevel=.01, hide="b", tint=tint)
        for turn in range(4):
            with m.at(turn=90 * turn), m.at(0, -w, .16):
                box(m, "gloss", (-w, 0, 0), (.1 - w, .1, .86), bevel=0, hide="bt", tint=tint)            # the next side draws the other post
                box(m, "gloss", (-w + .1, .01, .76), (w - .1, .09, .86), bevel=0, hide="tlr", tint=tint)
                m.quads("dark", [[(-w + .1, .09, 0), (w - .1, .09, 0), (w - .1, .09, .8), (-w + .1, .09, .8)]], tint="charcoal")
                slats(m, -w + .1, w - .1, .0, .76, tint, .11, .07, .075)
        lathe(m, "gloss", [(w * 1.2, 1.0), (w * 2.1, .985), (w * 2.1, 1.033)], seg=4, first=45, limit=30, tint=tint)
        lathe(m, "seam", [(w * 2.08, 1.028), (w * 2.14, 1.03), (w * 1.35, 1.12), (w * .7, 1.3), (.05, 1.52), (0, 1.53)], seg=4, first=45, limit=60, tint=TIN)

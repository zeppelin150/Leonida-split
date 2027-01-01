"""The courtyard of Hacienda Tapia: a walk behind arches on three sides under a lean-to of tile, clay and stone underfoot."""
import numpy as np

from parts import mouldings, orders, roofs, roofs_more
from parts.doors import Door
from parts.walls import aside
from parts.windows import Window
from shop.outline import oblong
from shop.solids import beam, box, floor

from .hacienda_plan import BACK, COURT, DEEP, EAVE, INNER, MID, NEAR, PALE, PLASTER, SIDE, WALL, dado, outside

REAR, ARM, THICK = BACK + DEEP, 11.4, .4                 # the back wall of the house; how far out the arches' faces stand, and how thick they are
LINE = REAR + 2.6                                        # the face of the arches along the back
HEAD, EAVES, UP = 3.42, 3.4, 4.42                        # top of the arches' wall; the lean-to's lower and upper edge
OUT = .35


def courtyard(m):
    house(m)
    paving(m)
    arcades(m)
    lean_to(m)


def doorway():
    return Door(1.2, 2.5, "glass", tint="#4a2f1d", double=True, case="band", trim=PALE, wide=.14, deep=.2, room="home", knob="lever", step=False)


def house(m):
    """The walls round the court: doors along the walk, windows over its roof."""
    c = SIDE
    runs = ((((-c, REAR), (-c, INNER)), (2.35, 6.25, 10.15, 14.05), (2.6, 5.8, 9., 12.2, 15.4)), (((c, INNER), (c, REAR)), (3.95, 7.85, 11.75, 15.65), (2.6, 5.8, 9., 12.2, 15.4)),
            (((c, REAR), (-c, REAR)), [c + 3.314 * k for k in range(-3, 4)], [2.625 + 3.25 * k for k in range(8)]))
    for (a, b), doors, windows in runs:
        outside(m, a, b, WALL, [(x, COURT, doorway()) for x in doors] + [(x, 4.75, railless()) for x in windows])
        dado(m, a, b, COURT, COURT + 1.15, [(x - .6, 0, x + .6, 2.7) for x in doors])
        mouldings.moulding(m, [a, b], "shelf", WALL - .32, .3, .16, tint=PALE)


def railless():
    """An upper window over the lean-to."""
    return Window(1., 1.75, "casement", (1, 3), trim=PALE, sash="#3b2a1f", case="band", wide=.12, shutters="louvre", shade="#5a3c27", deep=.18, age=.2, pitch=.085)


# underfoot ------------------------------------------------------------------------------------------------------

def rect(m, stuff, x0, y0, x1, y1, z=COURT, **look):
    floor(m, stuff, oblong(x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2), z, **look)


def paving(m):
    """Clay tiles in panels between bands of stone, and a ring of stone round the fountain."""
    a, y0, y1 = ARM + THICK + .06, LINE - THICK - .06, INNER
    rect(m, "saltillo", -SIDE, REAR, SIDE, y0)
    rect(m, "saltillo", -SIDE, y0, -a, y1)
    rect(m, "saltillo", a, y0, SIDE, y1)
    i, j = ARM - .55, LINE + .55                                # inside the border of stone the arches stand on
    for x0, x1, z0, z1 in ((-a, a, y0, j), (-a, -i, j, y1), (i, a, j, y1)):
        rect(m, "paving", x0, z0, x1, z1, tint="#d8cdb8")
    cross, mid = .45, -2.
    rect(m, "paving", -i, mid - cross, i, mid + cross, tint="#d8cdb8")
    for z0, z1 in ((j, mid - cross), (mid + cross, 4.8)):
        rect(m, "paving", -cross, z0, cross, z1, tint="#d8cdb8")
        for s in (-1, 1):
            x0, x1 = sorted((s * cross, s * i))
            rect(m, "saltillo", x0, z0, x1, z1)
    ring(m, 0, mid, 2.3, 3.5)
    with aside(m):
        for s in (-1, 1):                                           # beside the steps up to the hall
            x0, x1 = sorted((s * (MID - .45), s * i))
            rect(m, "saltillo", x0, 4.8, x1, y1)


def ring(m, x, y, r0, r1, seg=48):
    """Wedges of pale and grey stone round the fountain."""
    a = np.linspace(0, 2 * np.pi, seg + 1)
    for p, q, long in ((r0, r0 + .35, 1), (r0 + .35, r1 - .2, 2), (r1 - .2, r1, 1)):          # the middle stones are two steps long
        for k in range(0, seg, long):
            faces = [[(x + r * np.cos(t), y + r * np.sin(t), COURT + .006) for t, r in ((a[j], p), (a[j], q), (a[j + 1], q), (a[j + 1], p))] for j in range(k, k + long)]
            m.quads("stone", faces, tint="#8d8577" if (k // 2 + (long == 1)) % 2 else PALE, vary=.06)


# the arches -------------------------------------------------------------------------------------------------------

def arcades(m):
    """Seven arches along the back and four a side, on slim columns with leafy heads, and a pier in each corner."""
    high = HEAD - COURT
    for a, b, bays in (((ARM, LINE), (-ARM, LINE), 7), ((-ARM, LINE), (-ARM, INNER), 4), ((ARM, INNER), (ARM, LINE), 4)):
        with m.along(a, b, COURT):
            orders.arcade(m, float(np.hypot(b[0] - a[0], b[1] - a[1])), high, bays, 1.98, .5, THICK, "leafy", .135, tint=PLASTER, stone=PALE, rise=.98, band=(.17, .045))
            mouldings.moulding(m, (0, float(np.hypot(b[0] - a[0], b[1] - a[1]))), "string", high - .3, .14, .07, tint=PALE)
    for s in (-1, 1):
        x0, x1 = sorted((s * ARM, s * (ARM + THICK)))
        box(m, "stucco", (x0, LINE - THICK, COURT + 1.98), (x1, LINE, HEAD), bevel=.01, hide="ft", tint=PLASTER)
        orders.pedestal(m, s * (ARM + THICK / 2), LINE - THICK / 2, COURT, COURT + 1.98, THICK - .05, out=.03, tint=PALE)


def lean_to(m):
    """Tile over the walk, on rafters you can see from below."""
    c, w, back, front = SIDE, ARM - OUT, REAR, LINE + OUT
    planes = [[(w, front, EAVES), (-w, front, EAVES), (-c, back, UP), (c, back, UP)], [(-w, front, EAVES), (-w, INNER, EAVES), (-c, INNER, UP), (-c, back, UP)],
              [(w, INNER, EAVES), (w, front, EAVES), (c, back, UP), (c, INNER, UP)]]
    for p in planes:
        NEAR.lay(m, p)
        roofs.fascia(m, p[0], p[1], .1, tint=EAVE, **NEAR.edge)
    n = [roofs.normal(p) for p in planes]
    for s, side in ((-1, n[1]), (1, n[2])):
        a, b = (s * w, front, EAVES), (s * c, back, UP)
        roofs_more.valley(m, a, b, *((side, n[0]) if s < 0 else (n[0], side)), "claytile")
        beam(m, "varnish", np.subtract(a, (0, 0, .13)), np.subtract(b, (0, 0, .13)), .1, .16, tint=EAVE)
    rafters(m, c, w, back, front)
    for a, b in (((c, back), (-c, back)), ((-c, back), (-c, INNER)), ((c, INNER), (c, back))):
        with m.along(a, b, UP):
            beam(m, "cement", (0, -.05, .05), (float(np.hypot(b[0] - a[0], b[1] - a[1])), -.05, .05), .12, .12, tint=roofs.MORTAR)


def rafters(m, c, w, back, front, gap=.8):
    """Squared timbers from the wall out to the eave, stopping short at the corners."""
    drop, look = .115, dict(bevel=.006, hide="t", tint=EAVE)
    rise = lambda d: EAVES + (UP - EAVES) * d / (c - w) - drop
    for x in np.linspace(-c + .3, c - .3, round(2 * c / gap)):
        cut = max(0., abs(x) - w)
        beam(m, "varnish", (x, front - .03 - cut, rise(cut + .03)), (x, back, rise(c - w)), .08, .14, **look)
    for y in np.linspace(back + .3, INNER - .25, round((INNER - back) / gap)):
        cut = max(0., front - y)
        for s in (-1, 1):
            beam(m, "varnish", (s * (w + .03 + cut), y, rise(cut + .03)), (s * c, y, rise(c - w)), .08, .14, **look)

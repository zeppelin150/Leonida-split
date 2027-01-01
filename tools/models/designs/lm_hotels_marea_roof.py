"""Casa Marea's roofs: one long ridge of barrel tile that bends with the house, two pavilions that stand out of it, three-cornered vents that look like eyebrows, chimneys."""
import numpy as np

from parts import rooftop, roofs, tops
from parts.roofs_small import louvres
from shop.solids import box, lathe

from .lm_hotels_kit import hipped, knob, laid
from .lm_hotels_marea_plan import CROWN, EAVE, HALF, LONG, MID, OUT, OVER, PAV, SLOPE, TILE, TRIM, TURN, WAY, WIDE, corner, mitre, spot

STYLE = roofs.Style("paletile", TILE, TRIM, under="#cfd9d2", age=.5)
THICK = STYLE.thick
RIDGE = EAVE + THICK + HALF * SLOPE
FALL = float(np.degrees(np.arctan(SLOPE)))
LOWEST = EAVE + THICK - OVER * SLOPE


def roof(m):
    """The slopes over the middle, then a wing and its mirror image."""
    near, far, top = corner(HALF + OVER), corner(-HALF - OVER), corner(0)
    front = [(near[0], near[1], LOWEST), (-near[0], near[1], LOWEST), (-top[0], MID, RIDGE), (top[0], MID, RIDGE)]
    back = [(-far[0], far[1], LOWEST), (far[0], far[1], LOWEST), (top[0], MID, RIDGE), (-top[0], MID, RIDGE)]
    for k, p in enumerate((front, back)):
        laid(m, STYLE, p, OVER)
        for x in ((-12.2, 12.2) if k == 0 else (-13, 0, 13)):
            eyebrow(m, p, x)
        rooftop.spread(m, p, "claytile", what=["vent", "vent", "patch", "vent"], much=.5, edge=1.) if k == 0 else None
    tops.ridgetiles(m, (-top[0], MID, RIDGE), (top[0], MID, RIDGE), TILE)
    for left in (False, True):
        with m.at(mirror=left):
            wing(m, left)
    flagpole(m)


def wing(m, left):
    """One wing's two slopes up to its pavilion, the hip where the house bends, and the pavilion's own roof."""
    end, t = LONG - PAV + .02, HALF + OVER
    point = lambda s, across, z: (*spot(s, across), z)
    outer = [point(end, t, LOWEST), point(mitre(t), t, LOWEST), point(0, 0, RIDGE), point(end + 2.6, 0, RIDGE)]
    inner = [point(mitre(-t), -t, LOWEST), point(end, -t, LOWEST), point(end + 2.6, 0, RIDGE), point(0, 0, RIDGE)]
    for p in (outer, inner):
        laid(m, STYLE, p, OVER)
    for s in (-1, 1):                                                       # where an eave runs past the pavilion's corner its end is closed
        low, high = point(end + .01, s * t, LOWEST), point(end + .01, s * (WIDE - .1), LOWEST + (t - WIDE + .1) * SLOPE)
        face = [(*p[:2], p[2] + dz) for p, dz in ((low, -.16), (high, -.16), (high, .2), (low, .16))]
        m.quads("gloss", [face[::-s], [(x - .02 * WAY[0], y - .02 * WAY[1], z) for x, y, z in face[::s]]], tint=TRIM)          # seen from below the eave too
    eyebrow(m, outer, 0), eyebrow(m, inner, -.5)
    tops.ridgetiles(m, outer[1], outer[2], TILE)
    knob(m, outer[1], TILE)
    tops.ridgetiles(m, outer[2], outer[3], TILE)
    mid = spot(LONG - PAV / 2, 0)
    high = hipped(m, PAV, 2 * WIDE, CROWN, SLOPE, STYLE, OVER, *mid, turn=-TURN)
    for s in (-1, 1):
        x, y = mid + OUT * s * (WIDE - PAV / 2)
        lathe(m, "stone", [(.16, -.1), (.16, .04), (.08, .1), (.07, .2), (.17, .34), (.17, .44), (.06, .58), (0, .78)], x, y, high, 10, limit=50, tint=TRIM)
    x, y = spot(2.6, 1.2 if left else -1.3)
    with m.at(x, y, RIDGE - .65, turn=-TURN if left else 180 - TURN):
        rooftop.chimney(m, 1.15, .8, 2., FALL, "claytile", kind="tiles", tint="#eddfb9")
    if left:
        x, y = spot(7.4, 2.5)
        with m.at(x, y, RIDGE - 1.25, turn=-TURN):
            rooftop.stack(m, "cowl", .7, .24, FALL, "claytile")


def eyebrow(m, p, x, w=2.1, h=.78):
    """A three-cornered vent standing in a slope, looking out over its eave: slats in front, two small slopes of tile behind."""
    with roofs.on(m, p, x, 2.3) as k:
        deep = h / k
        louvres_at = -w / 2 + .12
        with m.at(louvres_at, -.02, 0):
            louvres(m, w - .24, h - .1, TRIM, .11)
        for s in (-1, 1):
            a, b, c = (s * (w / 2 + .1), -.14, -.02), (0, -.14, h + .03), (0, deep + .1, h + .03)
            q = [a, c, b] if s > 0 else [b, c, a]
            m.put("claytile", q, [(0, 1, 2)], uv=[(0, 0), (1.2, 0), (0, 1.2)], tint=TILE)
            m.put("paint", np.array(q) - (0, 0, .01), [(0, 2, 1)], tint="#6e6a60")
            u, v = np.array([s * (w / 2 + .12), -.16, -.06]), np.array([0, -.16, h])
            m.quads("gloss", [[u, v, v + (0, 0, .11), u + (0, 0, .11)][::-s], [u, v, v + (0, .16, 0), u + (0, .16, 0)][::s]], tint=TRIM)
            m.quads("gloss", [[u + (0, .015, 0), v + (0, .015, 0), v + (0, .015, .11), u + (0, .015, .11)][::s],
                              [u + (0, 0, .11), v + (0, 0, .11), v + (0, .015, .11), u + (0, .015, .11)][::-s]], tint=TRIM)
        tops.ridgetiles(m, (0, -.16, h - .02), (0, deep, h - .02), TILE, stop=True)


def flagpole(m):
    """A white mast on the ridge over the door, with the flag of nobody in particular."""
    with m.at(0, MID + 1., RIDGE - .5):
        box(m, "stucco", (-.35, -.35, -.3), (.35, .35, .75), bevel=.02, hide="b", tint=TRIM)
        lathe(m, "steel", [(.06, .7), (.035, 4.6), (.1, 4.66), (.1, 4.76), (0, 4.84)], seg=8, limit=40, tint="white")
        hoist(m, 4.55)


def hoist(m, top, high=1.25, long=2.2):
    """The hotel's own flag flying from a mast to +x: blue, with the sun over a white wave."""
    t, s = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 13), indexing="ij")
    p = np.stack([.05 + s * long, .16 * np.sin(s * 8 + t) * s ** .6, top - t * high - .18 * s ** 2], -1)
    for a, b, tint in ((0, 4, "#1f4f8f"), (4, 5, "#eee9da"), (5, 6, "#1f4f8f")):
        m.grid("canvas", p[a:b + 1][::-1], tint=tint)
    middle = p[2, 6]
    with m.at(*middle):
        for y, way in ((-.03, 1), (.03, -1)):
            a = np.linspace(0, 2 * np.pi, 17)[:-1]
            r = np.where(np.arange(16) % 2, .11, .2)
            ring = np.stack([np.cos(a) * r, 0 * a + y, np.sin(a) * r], -1)
            m.put("canvas", np.vstack([[(0, y, 0)], ring]), [(0, 1 + k, 1 + (k + 1) % 16)[::way] for k in range(16)], [(0, -way, 0)] * 17, tint="#d9a53a")

"""What lies on the golf club: whitewashed stone slabs in steps, as the islands have always built them to catch the rain, and the clock on the ridge."""
import math

import numpy as np

from parts import rooftop, roofs, roofs_more, tops, walls, wear
from parts.roofs import Style
from parts.windows import Window
from shop import letters
from shop.outline import circle
from shop.solids import beam, box, floor, sweep

WHITE, GREEN, LIME, LEMON = "#f6f3ec", "#2c5a45", "#f3efe4", "#fae6a6"
EAVE, BREAK, TOP = 3.66, 4.74, 8.77                                        # the veranda's eave, the line where the roof grows steeper, the ridge
OUT, FAR, REAR = 13.75, 8.9, -8.6
RIDGE, MID = 4., -1.5
STEEP = (TOP - BREAK) / 6.5


def roofing(m):
    """The great roof with its break, the portico's gable, dormers, clock, and the two small hips at the sides."""
    upper, lower = _slopes()
    for q in upper + lower:
        roofs.cover(m, "stepped", q, LIME, age=1.5)
    _hips(m, upper, lower), _weather(m, upper, lower)
    eave = [(OUT, REAR, EAVE), (OUT, FAR, EAVE), (-OUT, FAR, EAVE), (-OUT, REAR, EAVE)]
    roofs.eaves(m, eave, .24, tint=WHITE, gutter=GREEN, closed=False)
    back = BREAK - .6 * STEEP
    roofs.eaves(m, [(-11.1, REAR, back), (11.1, REAR, back)], .2, tint=WHITE, gutter=GREEN, closed=False)
    floor(m, "paint", [(-10.6, REAR), (10.6, REAR), (10.6, -7.9), (-10.6, -7.9)], back - .12, flip=True, tint=WHITE)
    for s in (1, -1):                                                       # the cut ends of the veranda's roof
        q = [(s * OUT, REAR + .01, EAVE), (s * 10.45, REAR + .01, BREAK), (s * 10.45, REAR + .01, EAVE - .26), (s * OUT, REAR + .01, EAVE - .26)]
        m.quads("paint", [q[::s], [(x, y + .001, z) for x, y, z in q[::-s]]], tint=LEMON)          # one sees their backs from the veranda
        m.quads("paint", [[(x, REAR, 3.4), (x, -7.98, 3.4), (x, -7.98, 4.742), (x, REAR, 4.742)][::-k] for x, k in ((s * 10.496, s), (s * 10.504, -s))], tint=LEMON)
        (a, b), e = (10.496 * s, 10.504 * s)[::s], (REAR, -7.98)          # and the edges between the two: below, and at either end
        m.quads("paint", [[(a, e[1], 3.4), (b, e[1], 3.4), (b, e[0], 3.4), (a, e[0], 3.4)], [(a, e[0], 3.4), (b, e[0], 3.4), (b, e[0], 4.742), (a, e[0], 4.742)], [(b, e[1], 3.4), (a, e[1], 3.4), (a, e[1], 4.742), (b, e[1], 4.742)]], tint=LEMON)
        beam(m, "gloss", (s * (OUT + .02), REAR - .02, EAVE - .06), (s * 10.4, REAR - .02, BREAK - .04), .05, .3, up=(0, 0, 1), tint=WHITE)
    _portico(m), _dormers(m), _clock(m)
    look = Style("stepped", LIME, WHITE, open_=False, gutter=GREEN, plain=True)
    for s in (1, -1):
        with m.at(s * 17.4, -2.75):
            roofs.hip(m, 5.9, 10.5, 3.3, 2.15, look, .5)
    rooftop.stand(m, upper[2], "vent", -6.3, 2.4, "stepped"), rooftop.stand(m, upper[2], "vent", -5.2, 3.1, "stepped")
    rooftop.stand(m, upper[2], rooftop.dish, 7.2, 1.5, "stepped", aim=30)


def _weather(m, upper, lower):
    """What the last rains washed out of the dormers and off the clock: grey tongues down the whitewash, and a green one where the palm stands over it."""
    for q, many in ((upper[0], 7), (upper[1], 5), (upper[2], 9), (upper[3], 5), (lower[0], 8), (lower[1], 5), (lower[2], 5)):
        with roofs.laid(m, q) as flat:
            high = flat[:, 1].max()
            for k in range(many):
                w, low, h = m.rnd(.35, .9), high * m.rnd(.03, .25), high * m.rnd(.25, .45)
                (a, b), (c, d) = (tops.span(flat, y) for y in (low + .01, low + h))           # clear of the hips all the way up
                left, right = max(a, c) + w / 2 + .3, min(b, d) - w / 2 - .3
                if right > left:
                    wear.stain(m, m.pick(("drip", "drip", "moss", "soot")), left + (right - left) * (k + m.rnd(.2, .8)) / many, low + h / 2, w, max(h, w * 1.05), m.rnd(.4, .7), .048, flat=True)


def _slopes():
    """The planes of the big roof, each from its eave, left to right: four steep ones over the house, three flatter ones over the verandas."""
    e, f, k = 10.5, 5., BREAK
    rear = (e + .6, REAR, BREAK - .6 * STEEP)
    a, b = (RIDGE, MID, TOP), (-RIDGE, MID, TOP)
    upper = [[(e, f, k), (-e, f, k), b, a], [(-e, f, k), (-rear[0], *rear[1:]), b], [(-rear[0], *rear[1:]), rear, a, b], [rear, (e, f, k), a]]
    lower = [[(OUT, FAR, EAVE), (-OUT, FAR, EAVE), (-e, f, k), (e, f, k)], [(-OUT, FAR, EAVE), (-OUT, REAR, EAVE), (-e, REAR, k), (-e, f, k)], [(OUT, REAR, EAVE), (OUT, FAR, EAVE), (e, f, k), (e, REAR, k)]]
    return upper, lower


def _hips(m, upper, lower):
    """Rolls of mortar over the corners and the ridge, all in one white."""
    n, w = [roofs.normal(q) for q in upper], [roofs.normal(q) for q in lower]
    a, b = np.array((RIDGE, MID, TOP)), np.array((-RIDGE, MID, TOP))
    for p, q, u, v in ((upper[0][0], a, n[3], n[0]), (upper[0][1], b, n[0], n[1]), (upper[2][0], b, n[1], n[2]), (upper[2][1], a, n[2], n[3]), (b, a, n[0], n[2]),
                       (lower[0][0], upper[0][0], w[2], w[0]), (lower[0][1], upper[0][1], w[0], w[1])):
        roofs.cap(m, "stepped", np.add(p, (0, 0, .02)), np.add(q, (0, 0, .02)), u, v, LIME, wide=.22, level=abs(p[2] - q[2]) > .1)


def _portico(m):
    """A gable over the way in, its two slopes running back into the big roof."""
    low, high, reach, out, k = 3.7, 5.62, 2.95, 11., 1.92 / 2.95
    meet = lambda z: FAR - (z - EAVE) / ((BREAK - EAVE) / (FAR - 5.)) if z < BREAK else 5. - (z - BREAK) / STEEP
    inner, crown = meet(low) - .1, meet(high) - .15
    for s in (1, -1):
        q = [(s * reach, out, low), (0, out, high), (0, crown, high), (s * reach, inner, low)]
        roofs.cover(m, "stepped", [q[3], q[0], q[1], q[2]] if s > 0 else [q[0], q[3], q[2], q[1]], LIME)
        roofs.fascia(m, *((q[3], q[0]) if s > 0 else (q[0], q[3])), .29, tint=WHITE, gutter=GREEN)
        beam(m, "gloss", (s * (reach + .04), out + .01, low - .1), (0, out + .01, high - .1 + .04 * k), .04, .24, up=(0, 0, 1), bevel=.006, tint=WHITE)
        beam(m, "smooth", (s * (reach - .05), inner + .1, low + .03), (0, crown + .1, high + .02), .34, .07, up=(0, .3, 1), tint=LIME)          # mortar in the valley
        m.quads("paint", [[(s * reach, out, low - .03), (s * reach, 10.6, low - .03), (0, 10.6, high - .03), (0, out, high - .03)][::s]], tint=WHITE)
    with m.at(0, out + .012, high - .16):                                    # the block where its two boards meet
        box(m, "gloss", (-.13, -.02, -.16), (.13, .03, .12), bevel=.01, hide="k", tint=WHITE)
    roofs.cap(m, "stepped", (0, crown, high + .01), (0, out + .03, high + .01), np.array((-k, 0, 1.)) / math.hypot(k, 1), np.array((k, 0, 1.)) / math.hypot(k, 1), LIME, wide=.15)


def _dormers(m):
    """Two to the front, one on either side: louvred eyes that let the heat out of the roof."""
    look = Style("seam", "#9fb7a4", WHITE, open_=False, plain=True)
    pane = Window(.8, .95, style="casement", panes=(2, 3), trim=WHITE, sash=GREEN, room="sheer", plain=True, age=.1)
    z = lambda far: BREAK + far * STEEP
    for x, y, turn, far in ((5.1, 3.9, 180, 1.1), (-5.1, 3.9, 180, 1.1), (9.4, MID, 90, 1.1), (-9.4, MID, -90, 1.1)):
        with m.at(x, y, z(far), turn=turn):
            roofs_more.dormer(m, "gable", 1.25, 1.2, STEEP, look, WHITE, pane, .2)


def _clock(m):
    """A boarded box astride the ridge with a clock on each side, a louvred lantern on it, and a vane."""
    with m.at(0, MID, TOP):
        w = .98
        ring = [(w, w), (-w, w), (-w, -w), (w, -w)]
        for (a, b) in zip(ring, ring[1:] + ring[:1]):
            with m.along(a, b):
                walls.siding(m, walls.slab(2 * w, 1.94, -.85), (), LEMON, .15, .018, age=.2, cut=3.)
                for x, side in ((0, 1), (2 * w, -1)):
                    walls.corner(m, x, -.85, 1.1, .12, .024 if side > 0 else .021, WHITE, side=side)
                with m.at(w, -.05, .5):
                    _dial(m)
        sweep(m, "gloss", [(0, 0), (.08, 0), (.16, .08), (.16, .14), (-.5, .2)], [(x, y, 1.1) for x, y in ring], closed=True, ring_closed=False, caps=False, tint=WHITE)
        with m.at(0, 0, 1.3):
            roofs_more.cupola(m, 1.3, .62, WHITE, Style("seam", "#9fb7a4", WHITE, open_=False), GREEN, "bell", .12, None)
            box(m, "gloss", (-.69, -.69, .715), (.69, .69, .748), bevel=0, hide="t", tint=WHITE)          # between the louvres and the cornice
        with m.at(0, 0, 2.87):
            tops.vane(m, "rooster", .62, .5)


def _dial(m, r=.4):
    """A white dial in a green ring, strokes for the hours, and hands that say ten past ten. 330 triangles."""
    sweep(m, "gloss", [(.05, 0), (.05, .05), (-.03, .05), (-.03, 0)], [(r * x, 0, r * z) for x, z in circle(1., 24)], up=(0, -1, 0), closed=True, caps=False, tint=GREEN)
    marks = []
    for k in range(12):
        t, long, half = k * math.pi / 6, .1 if k % 3 == 0 else .055, .016 if k % 3 == 0 else .01
        out, side = np.array((math.sin(t), math.cos(t))), np.array((math.cos(t), -math.sin(t)))
        marks.append([np.array([out * (r - .05 - long) - side * half, out * (r - .05 - long) + side * half, out * (r - .05) + side * half, out * (r - .05) - side * half])])
    letters.flat(m, "gloss", [("#fbf7ea", [[circle(r - .01, 24)]]), ("#23302a", marks)], y=-.02)
    for t, far, half in ((-55, .2, .018), (62, .3, .012)):
        t = math.radians(t)
        beam(m, "gloss", (-.05 * math.sin(t), -.035, -.05 * math.cos(t)), (far * math.sin(t), -.035, far * math.cos(t)), half * 2, .008, up=(0, -1, 0), bevel=0, tint="#23302a")

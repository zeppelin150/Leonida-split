"""The rafts moored over the oyster beds, where somebody always sleeps beside the lamp, and the plank that leads from one roof to the next.

The sea is at z 0 and the deck at .36. The drums float the raft, poles lie across them both ways, and boards lie on the poles.
"""
import math

import numpy as np

from parts import cloth, furniture_light, household, marine, porch, props, roofs, roofs_more, wear
from parts.fittings import hang
from shop.mesh import net_normals
from shop import letters
from shop.order import model
from shop.solids import beam, box, floor, lathe, rod, tube

from . import pearl_shells as shells
from . import pearl_work as work
from .pearl_roofs import put, underside

DECK, X, Y = .36, 4., 3.2
BLUES, MIXED = ("#4a6b87", "#4a6b87", "#7e4a30"), ("#4a6b87", "#8d4d3a", "#ab8c48", "#577560", "#8a8f88")


def float_(m, rows=(-3.3, -1.1, 1.1, 3.3), along=(-2.83, -.95, .95, 2.83), tints=BLUES, hole=None):
    """Drums under poles under boards. hole: x0, y0, x1, y1 left open in the deck, for hauling baskets up through it."""
    for x, y in [(x, y) for x in rows for y in along if not _wet(x, y, hole)]:
        _drum(m, x + m.rnd(-.05, .05), y + m.rnd(-.06, .06), m.pick(tints))
    for x in rows:
        for s in (-.34, .34):
            rod(m, "bare", (x + s, -Y + m.rnd(-.22, .05), .205), (x + s + m.rnd(-.04, .04), Y + m.rnd(-.05, .22), .205), m.rnd(.048, .06), 7, tint=m.pick(("silver", "tan", None)), vary=.1)
    for y in np.linspace(-Y + .12, Y - .12, 7):
        for a, b in _past(-X, X, y, hole):
            rod(m, "bare", (a + m.rnd(-.2, .03), y, .285), (b + m.rnd(-.03, .2), y + m.rnd(-.03, .03), .285), .045, 6, tint=m.pick(("silver", None)), vary=.1)
    _planked(m, hole)


def _around(hole):
    a, b, c, d = hole
    return (-X, -Y, a, Y), (c, -Y, X, Y), (a, -Y, c, b), (a, d, c, Y)


def _planked(m, hole):
    """The deck round its hole, and the lashings at its corners."""
    for a, b, c, d in _around(hole) if hole else ((-X, -Y, X, Y),):
        porch.deck(m, a, b, c, d, DECK, "x", joists=False, wide=.21, thick=.032, age=1.1)
        floor(m, "dark", [(a + .02, b + .02), (c - .02, b + .02), (c - .02, d - .02), (a + .02, d - .02)], DECK - .024, cut=9.)     # what one sees between the boards
    for x in (-3.64, 3.64):
        for y in (-Y + .12, Y - .12):
            _lashing(m, x, y)
    _trodden(m, hole)


def _trodden(m, hole):
    """Wet where things come aboard, green along the edges, mud from the baskets, a little oil."""
    for kind, x0, x1, y0, y1, w, h, much in (("moss", -3.3, 3.3, -2.95, -2.85, 2.4, .5, .8), ("moss", -3.3, 3.3, 2.8, 2.9, 2.6, .6, .85), ("moss", -3.8, -3.7, -2., 2., .5, 2.2, .7),
                                             ("moss", 3.65, 3.75, -2., 2., .5, 2.4, .8), ("mud", -3., 0., -2.5, 2.5, 2.2, 1.5, .6), ("mud", 0., 3., -2.5, 2.5, 2., 1.7, .6),
                                             ("blot", -2.8, 2.8, -2.2, 2.2, 1.7, 1.4, .7), ("blot", -2.8, 2.8, -2.2, 2.2, 1.3, 1.9, .6), ("oil", -2.8, 2.8, -2.2, 2.2, .7, .6, .6)):
        for _ in range(2):
            x, y = m.rnd(x0, x1), m.rnd(y0, y1)
            x = float(np.clip(x, -X + w / 2 + .05, X - w / 2 - .05))
            if not (hole and hole[0] - w / 2 < x < hole[2] + w / 2 and hole[1] - h / 2 < y < hole[3] + h / 2):
                wear.stain(m, kind, x, y, w, h, much * m.rnd(.7, 1.1), DECK + .002, flat=True)


def _wet(x, y, hole):
    """Whether a drum here would show in the hole."""
    return hole and abs(x) < hole[2] + .5 and hole[1] - .3 < y < hole[3] + .3


def _past(a, b, y, hole):
    """Where a pole along x at y can lie: in two pieces if the hole is in its way."""
    return ((a, hole[0]), (hole[2], b)) if hole and hole[1] < y < hole[3] else ((a, b),)


def _drum(m, x, y, tint):
    """An oil drum lying under the deck with two hoops and a beard of weed. 180 triangles."""
    with m.at(x, y, -.13, turn=90 + m.rnd(-3, 3), tip=0), m.at(0, -.44, 0, tip=-90):
        lathe(m, "steel", [(0, .0), (.28, 0), (.29, .02), (.28, .3), (.292, .31), (.28, .32), (.28, .57), (.292, .58), (.28, .59), (.29, .87), (.28, .89), (0, .89)], seg=10, limit=50, tint=tint, vary=.08)
        for s in (-1, 1):                                          # weed where the sea reaches, rust over it
            for stuff, lo, hi, r, paint in (("canvas", -8, 29, .296, "#39452f"), ("rust", 29, 40, .294, None)):
                a, far = np.radians(np.linspace(lo, hi, 3)), np.linspace(.01, .88, 5)
                wave = np.array([0, .5, 1])[:, None] * m.dice.uniform(-.09, .09, 5)
                # the drum's own frame is tipped over: its y looks down
                p = np.stack([s * r * np.cos(a[:, None] + wave), -r * np.sin(a[:, None] + wave), np.broadcast_to(far, (3, 5))], -1)
                m.grid(stuff, p[:, ::s], None, tint=paint)


def _lashing(m, x, y):
    """Rope wound crosswise where two poles meet, seen at the corners."""
    for s in (-1, 1):
        a = np.linspace(0, 2 * math.pi, 9)
        tube(m, "rope", np.stack([x + s * .075 * np.cos(a), y + .075 * np.cos(a), .25 + .105 * np.sin(a)], -1), .016, 4, end="none")


def basket_line(m, x, y, n=2, far=.95, top=.3):
    """A rope from a pole over the edge, with wire baskets of young oysters on it one under another, and a float to find it by."""
    tube(m, "rope", [(x, y, top), (x + .02, y, -.4), (x, y, -.5 - far * n)], .012, 4, end="none")
    for k in range(n):
        z = -.75 - far * k
        with m.at(x, y, z, turn=m.rnd(0, 360)):
            lathe(m, "mesh", [(.2, -.3), (.22, -.1), (.22, .0)], seg=8, limit=60, tint="grey"), lathe(m, "mesh", [(.214, .0), (.214, -.1), (.194, -.3)], seg=8, limit=60, tint="grey")
            lathe(m, "iron", [(0, -.3), (.2, -.3), (.2, -.285), (0, -.285)], seg=8, tint="umber")
            for a in range(3):
                q = a * 2.1
                rod(m, "rope", (0, 0, .28), (.2 * math.cos(q), .2 * math.sin(q), .0), .006, 3, end="none")
            lathe(m, "stone", [(.19, -.2), (.1, -.14), (0, -.13)], seg=7, tint="#7d7765")
            shells.oysters(m, np.array([(m.rnd(-.12, .12), m.rnd(-.12, .12), -.15) for _ in range(6)]), (0, 0, 1), .12, inside=.0)
    with m.at(x + m.rnd(-.25, .25), y + (.12 if y > 0 else -.12), .025, turn=m.rnd(0, 360), tip=m.rnd(60, 110)):
        lathe(m, "plastic", [(0, -.1), (.06, -.07), (.085, 0), (.06, .07), (0, .1)], seg=8, limit=90, tint=m.pick(("orange", "white", "yellow")))


def heads(m, spots, tint="silver", r=.055, foot=-.1):
    """Round posts standing on the raft: (x, y, top)."""
    for x, y, z in spots:
        rod(m, "bare", (x, y, foot), (x + m.rnd(-.04, .04), y + m.rnd(-.03, .03), z), r * m.rnd(.9, 1.1), 7, tint=tint, vary=.1)


def watch_lamp(m, x, y, high=2.5, arm=.35):
    """The lamp for the night watch on a pole of its own, so that the boats find the raft and the thieves know that somebody is awake."""
    rod(m, "bare", (x, y, -.1), (x + .05, y, high), .038, 7, tint="silver")
    rod(m, "iron", (x + .05, y, high - .05), (x + arm, y, high + .02), .012, 5, tint="charcoal")
    with m.at(x + arm, y, high - .3):
        lathe(m, "gloss", [(0, -.03), (.06, -.03), (.065, .02), (.04, .05)], seg=8, tint="red"), lathe(m, "gloss", [(0, .2), (.075, .2), (.03, .26), (0, .28)], seg=8, tint="red")
        lathe(m, "lamp", [(0, .05), (.036, .06), (.045, .12), (.036, .2), (0, .21)], seg=8, limit=80)
        for a in range(3):
            rod(m, "iron", (.065 * math.cos(a * 2.1), .065 * math.sin(a * 2.1), .02), (.07 * math.cos(a * 2.1), .07 * math.sin(a * 2.1), .21), .005, 3, end="none", tint="red")
        rod(m, "iron", (0, 0, .27), (0, 0, .32), .005, 3, tint="charcoal")


def windlass(m, x, y, turn=0., wide=1.5, high=.95):
    """A log between two crossed stakes, with a crank at its end: twenty turns for a basket."""
    with m.at(x, y, DECK, turn=turn):
        for s in (-1, 1):
            for v in (-1, 1):
                beam(m, "bare", (s * wide / 2, v * .38, -.06), (s * wide / 2, -v * .09, high + .2), .065, .05, up=(1, 0, 0), bevel=.004, cut=3., tint="silver", vary=.1)
            beam(m, "bare", (s * wide / 2, -.3, .22), (s * wide / 2, .3, .22), .05, .07, bevel=0, tint="silver")
        rod(m, "bare", (-wide / 2 - .12, 0, high), (wide / 2 + .1, 0, high), .075, 9, tint="tan")
        with m.at(-.1, 0, high, lean=90):
            lathe(m, "rope", [(.078, -.3), *((.092 + .012 * (k % 2), -.3 + .6 * k / 14) for k in range(15)), (.078, .3)], seg=10, limit=120, tint="sand")
        rod(m, "rust", (wide / 2 + .1, 0, high), (wide / 2 + .2, 0, high), .016, 6), rod(m, "rust", (wide / 2 + .2, 0, high), (wide / 2 + .2, .24, high + .22), .016, 6)
        rod(m, "gloss", (wide / 2 + .2, .24, high + .22), (wide / 2 + .38, .24, high + .22), .021, 7, tint="umber")
    return high + DECK


def air_pump(m, x, y, turn=0., tint="red"):
    """The pump with two cylinders and a wheel on each side that two men turn for the one below. 500 triangles."""
    with m.at(x, y, DECK, turn=turn):
        box(m, "gloss", (-.42, -.3, .0), (.42, .3, .62), bevel=.02, tint=tint)
        for v in (-.301, .301):
            m.quads("gloss", [[(-.32 * (1 if v < 0 else -1), v, .1), (.32 * (1 if v < 0 else -1), v, .1), (.32 * (1 if v < 0 else -1), v, .52), (-.32 * (1 if v < 0 else -1), v, .52)]], tint="cream")
        _plate(m)
        for u in (-.17, .17):
            lathe(m, "brass", [(0, .62), (.11, .62), (.115, .66), (.1, .68), (.1, .98), (.115, 1.), (.1, 1.04), (.03, 1.06), (.03, 1.16), (0, 1.17)], u, 0, 0, seg=10, limit=50)
        box(m, "brass", (-.24, -.03, 1.14), (.24, .03, 1.18), bevel=.006)
        rod(m, "iron", (-.62, 0, .8), (.62, 0, .8), .024, 7, tint="gunmetal")
        for s in (-1, 1):
            with m.at(s * .52, 0, .8, lean=90):
                lathe(m, "iron", [(.46, -.025), (.5, -.025), (.5, .025), (.46, .025), (.46, -.025)], seg=18, limit=50, tint="charcoal")
                for a in range(0, 180, 45):
                    c, q = .47 * math.cos(math.radians(a)), .47 * math.sin(math.radians(a))
                    beam(m, "iron", (-c, -q, 0), (c, q, 0), .035, .02, up=(0, 0, 1), bevel=0, end="none", tint="charcoal")
            rod(m, "gloss", (s * .54, .32, .8 + .32), (s * .78, .32, .8 + .32), .02, 7, tint="umber")
        a = np.linspace(0, 1, 19)
        x, y = .1 + 1.1 * a, -.3 - .42 * np.sin(a * 2.2) - .16 * np.sin(a * 9) * a
        tube(m, "plastic", np.stack([x, y, .016 + .2 * np.clip(1 - a * 6, 0, 1) ** 1.5], -1), .014, 5, tint="yellow")


def _plate(m):
    """The pump's two faces: its name, a gauge, and the valves the hoses go on."""
    for turn in (0, 180):
        with m.at(0, 0, 0, turn=turn):
            letters.flat(m, "wallpaint", [("#7e3022", letters.moved(letters.lay("EL PULMÓN", "slab", .068, fine=.02), 0, .44))], -.3035)
            for u, v, r, stuff in ((-.17, .26, .085, "brass"), (.02, .2, .035, "brass"), (.14, .2, .035, "brass"), (.25, .2, .035, "brass")):
                with m.at(u, -.3, v, tip=90):
                    lathe(m, stuff, [(0, .026), (r * .8, .026), (r, .03), (r, .0)][::-1], seg=12, limit=50)
                    if r > .05:
                        lathe(m, "plastic", [(r * .8, .0265), (0, .0275)], seg=12, tint="chalk")
            beam(m, "iron", (-.17, -.3285, .26), (-.12, -.3285, .31), .008, .003, up=(0, -1, 0), bevel=0, tint="red")
            wear.stain(m, "drip", .05, .42, .5, .3, .5, -.302)


def bunk(m, x, y, turn=0., tint="royal", what="madras"):
    """Where the watchman lies: a low bed of boards, a mat, a pillow and a cover kicked to the foot."""
    with m.at(x, y, DECK, turn=turn):
        for v in np.linspace(-.3, .3, 4):
            beam(m, "bare", (-.95, v, .2), (.95, v, .2), .18, .025, bevel=0, cut=2.4, tint="silver", vary=.12)
        for u in (-.8, .8):
            beam(m, "bare", (u, -.36, .09), (u, .36, .09), .07, .18, bevel=0, cut=3., tint="tan")
        box(m, "canvas", (-.92, -.34, .22), (.92, .34, .3), bevel=.02, hide="b", tint="chalk"), box(m, "canvas", (-.88, -.22, .29), (-.58, .22, .37), bevel=.03, tint=tint)
        s, t = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 6))
        p = np.stack([.1 + .82 * s, -.4 + .8 * t, .315 + .05 * np.sin(s * 9 + t * 4) * np.sin(t * 3.14) + .03 - .1 * (np.abs(t - .5) * 2) ** 6], -1)
        m.grid("canvas", p, None, tint=tint)


def mends(m, spots):
    """Boards nailed over the places where the deck has rotted: (x, y, how long, paint), their heads of nails rusting."""
    for x, y, long, paint in spots:
        with m.at(x, y, DECK, turn=m.rnd(-4, 4)):
            beam(m, "paint" if paint else "dock", (-long / 2, 0, .012), (long / 2, 0, .012), .22, .024, bevel=.003, cut=2., hide="b", tint=paint, vary=.1)
            for u in (-long / 2 + .05, long / 2 - .05):
                for v in (-.07, .07):
                    m.quads("rust", [[(u - .008, v - .008, .0255), (u + .008, v - .008, .0255), (u + .008, v + .008, .0255), (u - .008, v + .008, .0255)]])


def moored(m, x, y):
    """A post at a corner with the anchor rope made fast round it, going down."""
    heads(m, [(x, y, .78)], r=.075), household.coil(m, x - math.copysign(.5, x), y, DECK, .24, 3, .016)
    tube(m, "rope", [(x + .082 * math.cos(a), y + .082 * math.sin(a), .5 + a * .006) for a in np.linspace(0, 6 * math.pi, 25)], .016, 4)
    s = math.copysign(1, x), math.copysign(1, y)
    tube(m, "rope", [(x + s[0] * .08, y, .52), (x + s[0] * .5, y + s[1] * .15, .4), (x + s[0] * .75, y + s[1] * .5, -.3), (x + s[0] * .9, y + s[1] * .6, -2.2)], .016, 4)


def _common(m, bowl):
    """What every raft carries: buckets, knives on a box, and shells everywhere."""
    shells.strewn(m, -3.5, -2.8, 3.5, 2.9, DECK, 46, .12)
    work.pail(m, -2.9, 1.9, DECK, "#a9b7ab"), work.pail(m, 1.9, 2.5, DECK, "#6f6759", bowl)


@model("sol_pearl_raft_{:02d}", (1,), dirt=.7, ground=-9.)
def palma(m, n):
    """A palm roof on crooked poles, a windlass, and the table where the first ones are opened to see whether the bed is ripe."""
    float_(m)
    with m.at(-.9, -1.35):
        heads(m, [(x, y, 2.25) for x in (-2.2, 2.2) for y in (-1.45, 1.45)] + [(0, -1.45, 2.2)])
        for y in (-1.45, 1.45):
            rod(m, "bare", (-2.45, y, 2.2), (2.45, y, 2.24), .05, 7, tint="tan")
        for x in (-2.2, 2.2):
            rod(m, "bare", (x, -1.6, 2.27), (x, 1.6, 2.27), .045, 7, tint="tan")
        roofs_more.thatch(m, 4.5, 3., 2.3, 1.05, "hip", .35, ridge=1.8, plain=True)
    windlass(m, 2.3, 2.35, 180), rod(m, "rope", (2.4, 2.45, 1.38), (2.45, 3.36, .5), .011, 5, end="none")
    for x in (2.2, 2.7):
        beam(m, "bare", (x, 2.7, .42), (x, 3.5, .42), .08, .09, bevel=.004, tint="silver")
    tube(m, "rope", [(2.45, 3.36, .5), (2.45, 3.38, .3), (2.45, 3.38, -.55)], .011, 5, end="none"), basket_line(m, 2.45, 3.38, 1, top=-.2)
    _tray(m, -1.2, -1.2), bunk(m, .55, -2.3, 2, "coral")
    watch_lamp(m, 3.5, -2.7)
    for k, x in enumerate((-3.4, -2.3, -1.2, -.1, 1.)):
        basket_line(m, x, 3.33, 2), basket_line(m, x + .3, -3.33, 2 - k % 2)
    for x in (-3.5, -2.95, -2.4):
        shells.basket(m, x, -2.65 + .1 * (x < -3), DECK, full=m.rnd(.7, .95))
    shells.heap(m, -2.9, .6, DECK, 1.3, 1., .3, 90, .14), _common(m, "red")
    moored(m, 3.6, 2.9), mends(m, ((-2.6, 2.6, 1.9, "#7fb0a4"), (.6, .9, 1.5, None), (2.6, -.6, 2., "#c98a3a"), (-3., -.9, 1.3, "#a5452f")))
    rod(m, "bare", (1.9, 2.0, .45), (-2.4, 2.85, .41), .03, 6, tint="tan"), work.bundle(m, 2.7, -1.6, DECK, 2.2, 7, .035, 84), household.crate(m, 1.7, -.3, DECK, 30)
    furniture_light.stool(m, -.3, -.35, DECK, .45, tint="aqua"), furniture_light.stool(m, -2., -.2, DECK, .45, tint="coral")
    props.prop(m, "jug", .4, -1.35, DECK, light=True), props.prop(m, "lantern", -.45, -1.25, DECK + .5, light=True), work.floats(m, -3.1, .1, 2.2, 5)


def _tray(m, x, y):
    """A low table to open oysters at, kneeling or from a stool."""
    with m.at(x, y, DECK):
        for v in (-.3, 0, .3):
            beam(m, "dock", (-.9, v, .48), (.9, v, .48), .29, .035, bevel=.004, cut=1.4, vary=.12)
        for u in (-.75, .75):
            for v in (-.35, .35):
                beam(m, "bare", (u, v, 0), (u, v, .47), .07, .07, bevel=.004, cut=3., tint="silver")
    with m.at(x, y, DECK + .5 - work.TOP):
        work.openers(m, 0, 0, 34, .9, "yellow")


@model("sol_pearl_raft_{:02d}", (2,), dirt=.9, ground=-9.)
def bomba(m, n):
    """The diving raft: a hole in the deck under a tripod to haul through, and the old air pump under a tin roof, where its handle stays out of the sun."""
    hole = (-.9, .35, .9, 1.75)
    float_(m, tints=MIXED, hole=hole)
    for a, b in (((-.95, .32), (.95, .32)), ((.93, .32), (.93, 1.78)), ((.95, 1.78), (-.95, 1.78)), ((-.93, 1.78), (-.93, .32))):
        beam(m, "dock", (*a, DECK + .02), (*b, DECK + .02), .09, .08, bevel=.006, tint="silver")
    heads(m, [(x, -2.9, 2.35) for x in (-3.6, -1.2, 1.2, 3.6)] + [(x, -.35, 2.75) for x in (-3.6, 0, 3.6)])
    rod(m, "bare", (-3.9, -2.9, 2.33), (3.9, -2.9, 2.36), .05, 7, tint="tan"), rod(m, "bare", (-3.9, -.35, 2.74), (3.9, -.35, 2.72), .05, 7, tint="tan")
    p = [(-4., -3.15, 2.38), (4., -3.15, 2.38), (4., -.05, 2.87), (-4., -.05, 2.87)]
    roofs.cover(m, "corrugated", p, "#a3a49d", stuff="seam", mix=(("rust", None, .4), ("seam", "#c9a23c", .12), ("seam", "#7fb0a4", .12)), pitch=.19, high=.012, sheet=.9, long=3.4, age=1., ragged=.0)
    underside(m, p, .9)
    put(m, p, [("tyre", .16, .4), ("tyre", .83, .55), ("block", .5, .3), ("patch", .62, .6)])
    for z, paint in ((.55, "#7fb0a4"), (.8, None), (1.05, "#c9a23c"), (1.3, None)):
        beam(m, "paint" if paint else "bare", (-3.7, -2.97, z), (.9, -2.97, z + m.rnd(-.02, .02)), .025, .22, bevel=.003, cut=1.6, tint=paint, vary=.1)
    air_pump(m, 2.2, -1.5, 8), work.reel(m, -2.6, -1.7, DECK, 90, r=.4, wide=.5, paint="aqua")
    tripod(m, 0, 1.05, hole)
    watch_lamp(m, -3.6, 2.8, 2.6)
    for x in (-3.5, -2.4, 1.6, 2.7):
        basket_line(m, x, 3.33, 2)
    for y in (-2., .4, 1.6):
        basket_line(m, 4.12, y, 2)
    shells.heap(m, 2.8, 1.3, DECK, 1.3, 1.1, .32, 90, .14), _common(m, "sky")
    moored(m, 3.6, 2.85), mends(m, ((2.1, .2, 1.7, "#4f86a6"), (-2.7, 2.2, 1.8, None), (-1.9, -.7, 1.5, "#c9a23c"), (2.6, -.9, 1.6, None)))
    for x, y in ((-3.2, .5), (-2.6, .7), (-3.3, 1.1), (1.5, 2.1)):
        shells.basket(m, x, y, DECK, full=m.rnd(.6, .95))
    with m.at(-.9, -2.78, 0, turn=180):
        work.suit(m, 0, 2.05, -.03, "charcoal", "orange"), work.lead(m, .75, 1.6)
    props.prop(m, "fuelcan", .7, -2.6, DECK, light=True), furniture_light.stool(m, 1., -1.1, DECK, .5, tint="red"), props.prop(m, "lantern", .1, -2.55, DECK, light=True)
    with m.at(3.6, -.35, 0):
        cloth.flag(m, 0, 0, 2.5, "dive", .45, .8)


def tripod(m, x, y, hole):
    """Three poles tied at the top over the hole, with a block and a basket on its way up."""
    top = np.array([x, y, 3.05])
    for a, b in ((hole[0] - .15, hole[1] - .2), (hole[2] + .15, hole[1] - .2), (x, hole[3] + .25)):
        foot = np.array([a, b, DECK])
        rod(m, "bare", foot, top + (top - foot) * .08, .05, 7, tint="silver", vary=.1)
    tube(m, "rope", [(x + .11 * math.cos(a), y + .11 * math.sin(a), 2.97 + a * .008) for a in np.linspace(0, 6 * math.pi, 25)], .014, 4)
    marine.pulley(m, x, y, 2.82)
    rod(m, "rope", (x - .05, y, 2.75), (x - .02, y, 1.3), .011, 5, end="none"), tube(m, "rope", hang((x + .05, y, 2.75), (hole[2] + .1, hole[3] - .1, DECK + .1), .1, 7), .011, 5, end="none")
    for a in range(3):
        rod(m, "rope", (x, y, 1.32), (x + .24 * math.cos(a * 2.1), y + .24 * math.sin(a * 2.1), .94), .008, 4, end="none")
    shells.basket(m, x, y, .58, full=.95, n=20)


@model("sol_pearl_raft_{:02d}", (3,), dirt=.9, ground=-9.)
def vela(m, n):
    """A raft of whatever floats, under an old sail held up by bent poles; its keeper has a hammock, a stove and a dog's patience."""
    float_(m, (-3.2, -1.05, 1.05, 3.2), (-2.83, 0, 2.83), ("#a8683a", "#4a6b87", "#b9b4a4"))
    for y in (-2.9, -1.3, .3):
        a = np.linspace(0, math.pi, 13)
        tube(m, "bare", np.stack([-1.1 + 2.6 * np.cos(a) * (1 - .08 * np.sin(a)), np.full(13, y), .2 + 2.45 * np.sin(a) ** .55], -1), .034, 6, tint="tan", vary=.08)
    _sail(m)
    furniture_light.hammock(m, (-3.15, -1.35, 1.4), (1.1, -1.35, 1.45), DECK + .38, 1.15, "teal", "cream")
    heads(m, [(-3.2, -1.35, 1.52), (1.15, -1.35, 1.6)], r=.06)
    for k, x in enumerate((-3.5, -2.4, -1.3, -.2)):
        basket_line(m, x, 3.33, 2 - k % 2), basket_line(m, x + .2, -3.33, 1 + k % 2)
    derrick(m, 2.9, 2.1)
    watch_lamp(m, -3.7, 2.9, 2.3)
    _tray(m, .6, 1.5), furniture_light.stool(m, .5, .65, DECK, .45, tint="mustard")
    props.prop(m, "drum_rust", 2.9, -2.4, DECK, size=.7, light=True), lathe(m, "iron", [(0, 0), (.14, 0), (.17, .16), (.16, .16), (.13, .03), (0, .03)], 2.9, -2.4, DECK + .7 * props.top("drum_rust"), seg=10, tint="charcoal")
    shells.heap(m, 2.6, -.5, DECK, 1.5, 1.2, .36, 110, .14), _common(m, "orange")
    work.netpile(m, -2.7, .6, DECK, .55, .34, "#6f8f7e"), household.crate(m, -.9, -2.6, DECK, 4), household.crate(m, -.1, -2.65, DECK, -6, tint="silver"), props.prop(m, "radio", -.9, -2.6, DECK + .335, turn=10, light=True)
    for x, y in ((-3.3, 1.7), (-2.75, 1.5), (1.9, -2.7)):
        shells.basket(m, x, y, DECK, full=m.rnd(.6, .95))
    moored(m, 3.6, -2.9), mends(m, ((-1.2, 2.3, 1.9, "#d6d0bf"), (1.5, -1.9, 1.6, "#4f86a6"), (-3., -.4, 1.4, None), (1.6, .3, 1.8, "#a5452f")))
    for y in (-1.6, .6):
        with m.at(4.13, y, .1, lean=90):
            props.prop(m, "tyre", 0, 0, -.09, light=True)
    work.bundle(m, 1.5, 2.85, DECK, 1.6, 7, .035, 2), work.jar(m, -.35, 2.6, DECK, "geranium", "red")


def _sail(m):
    """The sail over the bows, both its sides, patched, its foot tied down and its front edge loose."""
    s, t = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 9))
    a = math.pi * (.06 + .8 * s)
    y = -3.05 + 3.55 * t
    sag = .1 * np.sin(t * math.pi * 2 - .3) ** 2 * np.sin(s * math.pi)
    p = np.stack([-1.1 + 2.64 * np.cos(a) * (1 - .08 * np.sin(a)), y + .12 * np.sin(s * 7) * (t > .95), .24 + 2.45 * np.sin(a) ** .55 - sag + .035], -1)
    uv = np.stack([s * 5.5, t * 3.5], -1)
    m.grid("canvas", p, None, uv, tint="#d8c6a2"), m.grid("canvas", p[::-1] - (0, 0, .012), None, uv[::-1], tint="#b9a888")
    for rows, cols, paint in ((slice(0, 9), slice(2, 4), "#a5452f"), (slice(3, 7), slice(7, 9), "#4f86a6")):                  # what is left of the boat's colours, and a patch
        m.grid("canvas", p[rows, cols] - net_normals(p)[rows, cols] * .007, None, uv[rows, cols], tint=paint)


def derrick(m, x, y):
    """Two legs over the edge with a boom between them, and the windlass that pulls on it."""
    for s in (-1, 1):
        rod(m, "bare", (x, y + s * .55, DECK - .1), (x + .75, y, 2.5), .05, 7, tint="silver", vary=.1)
    rod(m, "bare", (x + .2, y, 2.05), (x + 1.25, y, 2.75), .045, 7, tint="tan"), marine.pulley(m, x + 1.16, y, 2.6)
    tube(m, "rope", hang((x + .75, y, 2.48), (x - 1.2, y, DECK), .05, 5), .012, 4, end="none")
    windlass(m, x - 1.1, y - .0, 90, 1.1, .8)
    rod(m, "rope", (x - 1.1, y, 1.2), (x + 1.16, y, 2.58), .011, 4, end="none"), rod(m, "rope", (x + 1.18, y, 2.5), (x + 1.18, y, 1.5), .011, 4, end="none")
    for a in range(3):
        rod(m, "rope", (x + 1.18, y, 1.52), (x + 1.18 + .24 * math.cos(a * 2.1), y + .24 * math.sin(a * 2.1), 1.16), .008, 4, end="none")
    shells.basket(m, x + 1.18, y, .8, full=.95)


@model("sol_roof_plank_{:02d}", (1,), dirt=.5, ground=-9.)
def plank(m, n):
    """The way from one roof to the next: three scaffold boards side by side, lashed to two cross poles, with laths nailed on against slipping."""
    sag = lambda y: .07 - .025 * (1 - (y / 3.5) ** 2)
    for x, ends, paint in ((-.27, (-3.5, 3.38), None), (.0, (-3.41, 3.5), "#b9a184"), (.27, (-3.47, 3.44), "#dcd8cc")):
        for a, b in zip(np.linspace(*ends, 5), np.linspace(*ends, 5)[1:]):
            beam(m, "dock", (x, a, sag(a)), (x, b, sag(b)), .25, .042, bevel=.004, cut=2.4, end="none", tint=paint, vary=.06)
        for y, s in zip(ends, (-1, 1)):                                # hoop iron round their ends, against splitting
            beam(m, "iron", (x, y - s * .028, .07), (x, y + s * .003, .07), .253, .045, bevel=0, tint="#6a4a3c")
    for y in (-3., 3.):
        rod(m, "bare", (-.55, y, .0), (.55, y + .03, .0), .045, 7, tint="silver")
        for s in (-1, 1):
            _tie(m, s, y)
    _laths(m, sag)
    beam(m, "bare", (-.42, .03, .02), (.42, -.02, .02), .12, .03, bevel=.003, cut=2., tint="silver")
    for kind, x, y, w, h in (("blot", -.27, -1.7, .22, .9), ("moss", .27, 2.3, .22, 1.1), ("mud", 0, .4, .22, 1.4), ("mud", .27, -2.9, .22, .8), ("oil", -.27, 2.7, .2, .5), ("mud", 0, -2.4, .22, 1.1)):
        wear.stain(m, kind, x, y, w, h, .75, max(sag(y - h / 2), sag(y + h / 2)) + .021, flat=True)
    shells.oysters(m, np.array([(-.3, 1.4, sag(1.4) + .022)]), (0, 0, 1), .1)


def _laths(m, sag):
    """Laths nailed across; one has been replaced with a painted one, one has broken off."""
    for k, y in enumerate(np.arange(-2.45, 2.6, .7)):
        z, stuff, paint = sag(y) + .031, *(("paint", "teal") if k == 2 else ("bare", "tan"))
        beam(m, stuff, (-.4 + m.rnd(-.03, .03), y, z), ((.17 if k == 5 else .4) + m.rnd(-.03, .03), y + m.rnd(-.03, .03), z), .05, .022, up=(0, 0, 1), bevel=.002, cut=3., tint=paint, vary=.15)


def _tie(m, s, y):
    """Rope three times round the outer board and the pole under it, through the gap beside the board, its end hanging."""
    loop = [(.136, .1), (.136, -.05), (.27, -.062), (.405, -.05), (.408, .096), (.27, .1)]
    path = [(s * u, y - .03 + .03 * (k + j / 6), v) for k in range(2) for j, (u, v) in enumerate(loop)]
    tube(m, "rope", [*path, (s * .136, y + .03, .1)], .01, 4)
    tube(m, "rope", [(s * .408, y + .025, .06), (s * .43, y + .04, -.02), (s * .42, y + .06, -.1)], .009, 3)

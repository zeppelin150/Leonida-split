"""The two long sides of the Old Coast Guard Offices. To the yard: limewash that has worn off, sloping buttresses, high windows, shop doors between them. To the lane: bare
yellow brick with a blind arch in every bay, filled by a different hand each time."""
import math

import numpy as np

from parts.doors import Door
from parts.fittings import downpipe, gooseneck
from parts.mouldings import moulding
from parts.rooms import cell, pane
from parts.signs_more import notice
from parts.wear import band, stain
from parts.windows import awning
from shop import letters
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import unit
from shop.outline import fill, lines
from shop.solids import beam, box, tube

from .lm_brick_guard_front import head
from .lm_brick_guard_plan import BATTER, DEEP, EAVE, FLARE, IRON, LEFT, LIME, RED, RIGHT, TAN, WHITE, XL, XR, YB, YF
from .lm_brick_guard_skin import coat, lumps, near
from .lm_brick_work import COURSE, Round, dark, face, follow, gaps, lay, slab, square, wall

BAY = DEEP / 4
CORNICE = EAVE - .56                                         # where the bricks start to step out


def buttress(m, clay, x0, x1, out, high, sides="lr"):
    """A sloping pier against a wall, from x0 to x1, out at the ground and nothing at high."""
    slope, zs = math.hypot(out, high), np.linspace(0, 1, 5)
    p = np.array([[(x, -out * (1 - t), high * t) for x in (x0, x1)] for t in zs])
    m.grid(clay.stuff, p, np.broadcast_to(unit((0, -high, out)), p.shape), clay.uv([[(x, slope * t) for x in (x0, x1)] for t in zs]), tint=clay.tone(m, p))
    for x, s in ((x0, -1), (x1, 1)):
        if "lr"[s > 0] in sides:
            q = np.array([(x, 0, 0), (x, -out, 0), (x, 0, high)])
            m.put(clay.stuff, q, [(0, 1, 2)[::-s]], np.repeat([(s, 0., 0)], 3, 0), clay.uv(q[:, 1:]), tint=clay.tone(m, q))
    for a, b in (((x0, 0), (x0, -out)),) * ("l" in sides) + (((x0, -out), (x1, -out)),) + (((x1, -out), (x1, 0)),) * ("r" in sides):
        with m.along(a, b):
            face(m, clay, slab(math.dist(a, b), -.6, 0))


def cornice(m, side):
    """Bricks that step out under the eaves and turn the corner on to the gables, plastered once and limewashed since."""
    x = XR if side > 0 else XL
    path = [(x - side * 1.15, YB), (x, YB), (x, YF), (x - side * 1.15, YF)][::side]
    recipe = [(0, 0), (.18, 0), (.18, .16), (.4, .16), (.4, .34), (.62, .34), (.62, .5), (.74, .56, "round"), (1, .72), (1, .92), (.94, 1), (-.4, 1)]
    moulding(m, path, recipe, CORNICE, EAVE - CORNICE + .02, .34, joint=0, stuff="stucco", tint="#cdc1a0" if side > 0 else "#b3a07e", ends=True)


# to the yard ------------------------------------------------------------------------------------------------------------------

def yard_side(m):
    """x runs from the back corner to the front one."""
    with m.along(*RIGHT):
        high = [(BAY * (k + .5), 2.95, Round(1.25, 1.78, .625, ((.24, 0.),), None, .3, 16, fanlit if k != 2 else boarded, LIME)) for k in range(4)]
        low = [(BAY * (k + .5), .1, Round(1.1, 2.3, .07, ((.24, 0.),), None, .3, 4, f, LIME, feet=False)) for k, f in enumerate((steel, shop_door("cigars"), posters, shop_door("gallery")))]
        wall(m, LIME, slab(DEEP, -.6, EAVE), high + low)
        worn(m, high + low)
        buttress(m, LIME, 0, .9, FLARE, BATTER, "r"), buttress(m, LIME, DEEP - .9, DEEP, FLARE, BATTER, "l")
        for k in (1, 2, 3):
            buttress(m, LIME, BAY * k - .42, BAY * k + .42, .62, 2.9)
            if k != 2:
                gooseneck(m, BAY * k, 0, 4.25, .5, .2, WHITE, .8)
        for x, z, u in high:
            box(m, "stone", (x - .78, -.07, z - .1), (x + .78, .3, z + .026), bevel=.012, hide="f", tint="#cfc4a6")
            stain(m, "drip", x + m.rnd(-.5, .5), z - .1, .4, m.rnd(.6, 1.2), .6)
        rainpipe(m), shops(m)
        band(m, "streaks", 0, DEEP, CORNICE, .9, .6, holes=gaps(high)), band(m, "splash", 0, DEEP, 0, .8, .8, holes=gaps(low))


def worn(m, things):
    """Where the limewash has gone: the yellow bricks under it, course for course."""
    spots = [(1.2, 4.55, 1.6, .5), (4.8, 4.7, 2., .4), (8.3, 4.3, 1.1, .8), (5.9, 2.5, .3, .5), (3.5, .5, .5, .45), (8., .45, .6, .45)]

    def field(x, z):
        f = np.maximum(near(x, z, spots), -.5) + 1.1 * lumps(x * .6, z, .8, 41, .95) - .22
        for a, b, u in things:
            head = np.hypot(x - a, z - b - u.spring) - u.w / 2 - u.over
            beside = np.where(z > b + u.spring, head, np.abs(x - a) - u.w / 2)
            f = np.minimum(f, 4 * np.where((z > b + u.h + u.over) | (z < b), 1., beside))
        return f
    dust = lambda x, z: light(TAN.tint) * (1 - .3 * noise(np.stack([x, x * 0, z], -1), .5, 3))[:, None]
    coat(m, field, (.0, DEEP), (.05, CORNICE), .085, -.004, TAN.stuff, dust, scale=TAN.scale)


def fanlit(m, u, tint=WHITE):
    """A half-round light in three panes over two small ones, in white wood, looking into a loft full of boxes."""
    half, y, low = u.w / 2, u.deep - .1, u.spring
    place, whole = cell(m, m.pick(("boxes", "dark", "shade"))), (-half, 0, half, u.h)
    follow(m, u, u.clay, [(0., y), (-.08, y), (-.08, y + .1)], tint, stuff="paint")
    beam(m, "paint", (-half + .06, y + .03, low), (half - .06, y + .03, low), .09, .08, up=(0, -1, 0), bevel=.006, end="none", hide="b", tint=tint)
    for a in (60, 120):
        x, z = half * math.cos(math.radians(a)), u.rise * math.sin(math.radians(a))
        beam(m, "paint", (0, y + .04, low), (x * .95, y + .04, low + z * .95), .045, .05, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=tint)
    beam(m, "paint", (0, y + .04, .0), (0, y + .04, low), .06, .06, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=tint)
    beam(m, "paint", (-half, y + .05, .045), (half, y + .05, .045), .09, .07, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=tint)
    for lo, hi, a, b in ((0, low, -half, 0), (0, low, 0, half), (low, u.h, -half, half)):
        pane(m, place, a, lo, b, hi, whole, y + .075, m.rnd(.7, .95))


def boarded(m, u):
    """Closed with planks after a storm, and never opened again."""
    half, y = u.w / 2, u.deep - .1
    dark(m, u)
    for k in range(7):
        a, b = -half + k * u.w / 7 + .008, -half + (k + 1) * u.w / 7 - .008
        top = u.spring + u.rise * math.sqrt(max(0, 1 - (max(abs(a), abs(b)) / half) ** 2))
        box(m, "bare", (a, y + m.rnd(0, .012), m.rnd(0, .05)), (b, y + .04, top), bevel=.004, hide="b", tint=m.pick(("#a39d90", "#8f897d", "#b4ac9c")), vary=.08)
    for z in (.35, 1.05):
        beam(m, "bare", (-half + .02, y - .015, z + m.rnd(-.05, .05)), (half - .02, y - .015, z + m.rnd(-.05, .05)), .12, .03, up=(0, -1, 0), bevel=.004, tint="#8a8478")


def steel(m, u):
    """A flush steel door with a lock that has been drilled. It is a hair larger than its opening, so that no slit is left beside its lining."""
    with m.at(0, u.deep - .1, .02):
        Door(u.w + .01, u.h - .015, "flush", "grey", step=False, case="none", trim="grey", deep=.1, knob="lever").draw(m)
    dark(m, u)


def shop_door(room):
    """A glazed door in white wood, with a light over it and a shop behind."""
    def draw(m, u):
        with m.at(0, u.deep - .14, .02):
            Door(u.w + .01, 2.06, "glass", "white", step=False, case="none", trim="white", deep=.1, transom=.22, knob="lever", room=room).draw(m)
        box(m, "stone", (-u.w / 2 - .12, -.34, -.7), (u.w / 2 + .12, u.deep, .02), bevel=.015, hide="b", tint="#bdb3a0")
        dark(m, u)                                         # behind the cracks round the leaf
    return draw


def posters(m, u):
    """A doorway closed with a sheet of wood, which the market papers over."""
    half, y = u.w / 2, .1
    box(m, "ply", (-half, y, 0), (half, y + .03, u.h), bevel=0, hide="b", tint="#b9b09c")
    papers = (("poster_music", -.25, 1.72, .5), ("poster_regatta", .27, 1.62, .48), ("poster_crab", -.24, 1.0, .47), ("lost_parrot", .25, .95, .34), ("for_rent", .22, .5, .36))
    for k, (piece, x, z, w) in enumerate(papers):
        with m.at(0, y - .003 - .003 * k):                               # the later one lies over the earlier one
            notice(m, piece, x, z, w, "stuck")


def rainpipe(m, z=4.72):
    """The fat white pipe that takes the roof's water along the wall to the back, on straps."""
    tube(m, "plastic", [(DEEP - .5, -.12, z + .12), (DEEP - .6, -.12, z), (.45, -.12, z - .12), (.32, -.12, z - .3), (.32, -.56, .9), (.32, -.66, .25)], .065, 9, tint="#d9d4c6")
    for x in (.62, BAY, BAY * 2, BAY * 3, DEEP - .62):          # where there is wall behind it, between the windows
        box(m, "iron", (x - .02, -.2, z - .2 + .12 * x / DEEP), (x + .02, 0, z + .02 + .1 * x / DEEP), bevel=0, hide="f", tint="#a9a497")
        if .7 < x < DEEP - .7:
            stain(m, "rustrun", x, z - .15, .12, .5, .6)


def shops(m):
    """An awning and a name over the two doors."""
    for k, words, tint, cloth, ink in ((1, "CIGARS|HAND ROLLED, MOSTLY", "#5a2b22", "oxblood", "gold"), (3, "POSTCARDS", "#1f4b55", "teal", "cream")):
        with m.at(BAY * (k + .5)):
            awning(m, 1.5, .8, .34, cloth, "cream", .17, .12, z=2.56, y=-.02)
            box(m, "gloss", (-.62, -.05, 2.58), (.62, -.005, 2.88), bevel=.005, hide="f", tint=tint)
            letters.flat(m, "gloss", [(ink, letters.moved(letters.lay(words, "slab", fit=(1.1, .2)), 0, 2.73))], -.0535)


# to the lane --------------------------------------------------------------------------------------------------------------------

def lane_side(m):
    """x runs from the front corner to the back one."""
    with m.along(*LEFT):
        arches = [(BAY * (k + .5), .0, Round(1.5, 4.35, .75, ((.3, 0.),), None, .24, 20, f, TAN, feet=False)) for k, f in enumerate((lit, lamplit, latticed, blind))]
        wall(m, TAN, slab(DEEP, -.6, EAVE), arches)
        stops = [0, *(v for x, z, u in arches for v in (x - .76, x + .76)), DEEP]
        for a, b in zip(stops[::2], stops[1::2]):
            moulding(m, (a, b), [(0, 0), (.6, 0), (.6, .45), (1, .45), (1, 1), (0, 1)], 3.56, COURSE * 2, .05, joint=0, stuff="stucco", tint="#a98b64")
        buttress(m, TAN, 0, .55, FLARE, BATTER, "r"), buttress(m, TAN, DEEP - .55, DEEP, FLARE, BATTER, "l")
        for x in (BAY, BAY * 3):
            downpipe(m, x, 0, .1, CORNICE, .045, .3, "#cdbf9c")
        band(m, "streaks", 0, DEEP, CORNICE, 1., .8, holes=gaps(arches)), band(m, "splash", 0, DEEP, 0, .9, .8, holes=gaps(arches))
        for x, _, u in arches[:2]:
            band(m, "splash", x - u.w / 2, x + u.w / 2, 0, .9, .8, u.deep)


def tympanum(m, u, z0, clay=RED):
    """Red brick in the head of a blind arch, from z0 up."""
    a = [(x, z) for x, z in u.edge(0) if z > z0 + .01]
    pts, t = fill(np.array([(u.w / 2, z0), *a, (-u.w / 2, z0)]))
    lay(m, clay, pts, t, u.deep)


def pink(m, u, z0, z1, tint="#c9a99f"):
    """A panel of pink plaster with a crack along it."""
    half = u.w / 2
    xs, zs = lines(-half, half, .5), lines(z0, z1, .4)
    p = np.array([[(x, u.deep - .03, z) for x in xs] for z in zs])
    shade = light(tint) * (1 - .3 * noise(p.reshape(-1, 3) @ m.turned.T + m.moved, .7, 5))[:, None]
    m.grid("stucco", p, tint=shade)
    for (y0, za), (y1, zb) in (((u.deep, z0), (u.deep - .03, z0)), ((u.deep - .03, z1), (u.deep, z1))):
        m.quads("stucco", [[(-half, y0, za), (half, y0, za), (half, y1, zb), (-half, y1, zb)]], tint=tint)
    stain(m, "drip", m.rnd(-.4, .4), z1 - .05, .6, (z1 - z0) * .8, .6, y=u.deep - .034)


def small_panes(m, u, z0, z1):
    """Two casements of nine panes each in one white frame."""
    half, y = u.w / 2, u.deep - .12
    place, whole = cell(m, m.pick(("office", "blind", "dark"))), (-half, z0, half, z1)
    for a, b in ((-half, -.03), (.03, half)):
        square(m, "paint", a, z0, b, z1, .075, y, .06, WHITE)
        x0, x1, lo, hi = a + .075, b - .075, z0 + .075, z1 - .075
        for k in (1, 2):
            beam(m, "paint", (x0 + (x1 - x0) * k / 3, y + .03, lo), (x0 + (x1 - x0) * k / 3, y + .03, hi), .024, .03, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=WHITE)
            beam(m, "paint", (x0, y + .034, lo + (hi - lo) * k / 3), (x1, y + .034, lo + (hi - lo) * k / 3), .024, .03, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=WHITE)
        pane(m, place, x0, lo, x1, hi, whole, y + .05, m.rnd(.7, .95))
    beam(m, "paint", (0, y + .01, z0), (0, y + .01, z1), .07, .06, up=(0, -1, 0), bevel=0, hide="b", tint=WHITE)
    box(m, "paint", (-half, y - .015, z1 - .01), (half, u.deep, z1 + .05), bevel=.006, hide="flr", tint=WHITE)


def bricks(m, u, z0, z1, clay=TAN):
    face(m, clay, slab(u.w, z0, z1, -u.w / 2), y=u.deep)


def lit(m, u):
    """A fanlight, pink plaster, and small windows at the foot."""
    bricks(m, u, -.6, 1.0), small_panes(m, u, 1.0, 1.95), pink(m, u, 1.95, u.spring - .08)
    half, y = u.w / 2, u.deep - .1
    head(m, u, u.spring, u.deep + .1, "dark", (.1, .11, .12))
    follow(m, u, u.clay, [(0., y), (-.09, y), (-.09, y + .1)], WHITE, legs=False, stuff="paint")
    beam(m, "paint", (-half, y + .03, u.spring - .03), (half, y + .03, u.spring - .03), .12, .1, up=(0, -1, 0), bevel=.006, end="none", tint=WHITE)
    for a in (60, 120):
        x, z = half * .95 * math.cos(math.radians(a)), u.rise * .95 * math.sin(math.radians(a))
        beam(m, "paint", (0, y + .04, u.spring), (x, y + .04, u.spring + z), .05, .05, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=WHITE)
    pane(m, cell(m, "dark"), -half, u.spring, half, u.h, (-half, 0, half, u.h), y + .09, .7)


def lamplit(m, u):
    """Red brick in the head, and a lamp that hangs in front of it on a bundle of pipes."""
    bricks(m, u, -.6, 1.0), small_panes(m, u, 1.0, 1.95), pink(m, u, 1.95, 2.8), bricks(m, u, 2.8, u.spring, RED), tympanum(m, u, u.spring)
    gooseneck(m, .0, u.deep, 3.95, .75, .24, WHITE, 1.)
    for k in range(3):
        x = u.w / 2 - .06 - .05 * k
        tube(m, "iron", [(x, u.deep - .05, .1), (x, u.deep - .05, 3.3 + .05 * k), (x - .22, u.deep - .05, 3.75 + .04 * k), (.05, u.deep - .05, 3.9 + .03 * k)], .018, 5, tint=IRON)


def latticed(m, u):
    """A fanlight over three panes, cream plaster, and a white lattice before the meters."""
    lit_head = u.spring - .5
    bricks(m, u, -.6, .6), pink(m, u, 2.1, lit_head, "#cdbf9c")
    with m.at(0, u.deep - .06, .6):
        m.quads("dark", [[(-u.w / 2, .055, 0), (u.w / 2, .055, 0), (u.w / 2, .055, 1.5), (-u.w / 2, .055, 1.5)]], tint=(.2, .2, .2))
        for s in (-1, 1):
            q = [(a, s) for a in np.arange(-u.w / 2 - 1.5, u.w / 2 + 1.5, .17)]
            _laths(m, [x for x, _ in q], s, u.w / 2, 1.5)
        square(m, "paint", -u.w / 2, 0, u.w / 2, 1.5, .07, -.02, .03, WHITE)
    half, y = u.w / 2, u.deep - .1
    follow(m, u, u.clay, [(0., y), (-.09, y), (-.09, y + .1)], WHITE, legs=False, stuff="paint"), head(m, u, lit_head, u.deep + .1, "dark", (.1, .11, .12))
    for z in (lit_head, u.spring):
        beam(m, "paint", (-half, y + .03, z), (half, y + .03, z), .09, .09, up=(0, -1, 0), bevel=.006, end="none", tint=WHITE)
    for x in (-.25, .25):
        beam(m, "paint", (x, y + .04, lit_head), (x, y + .04, u.spring), .045, .05, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=WHITE)
        beam(m, "paint", (0, y + .04, u.spring), (x * 1.42, y + .04, u.spring + .62), .045, .05, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=WHITE)
    pane(m, cell(m, "dark"), -half, lit_head, half, u.h, (-half, 0, half, u.h), y + .09, .8)


def _laths(m, starts, s, half, high):
    """Thin laths at forty-five degrees, cut to the frame: one flat strip each."""
    q = []
    for x in starts:
        lo, hi = (max(0, (-half - x)), min(high, half - x)) if s > 0 else (max(0, x - half), min(high, x + half))
        if hi - lo > .05:
            q.append([(x + s * v + side * .016, -.004 * s, v) for v, side in ((lo, -1), (lo, 1), (hi, 1), (hi, -1))])
    m.quads("paint", q, tint="#cfcbbf", vary=.05)


def blind(m, u):
    """Never more than brick, with pink plaster over the lower half and a box nobody has a key to."""
    bricks(m, u, -.6, .3), pink(m, u, .3, 2.75), bricks(m, u, 2.75, u.spring, RED), tympanum(m, u, u.spring)
    box(m, "steel", (-.14, u.deep - .16, 1.35), (.12, u.deep - .03, 1.75), bevel=.01, hide="f", tint="#a2937c")

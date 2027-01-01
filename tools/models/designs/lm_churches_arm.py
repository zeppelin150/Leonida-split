"""The Armory: the drill hall of the island's own rifles, yellow boards and white trim, two lanterns with witches' hats on its shoulders and a bow between them. They drilled
in it on Thursdays and danced in it on Saturdays; now it is let to painters. The yard and what stands about are in lm_churches_arm_yard.py.
"""
import numpy as np

from parts import fittings, gardens, lamps, modern, rooftop, roofs, roofs_more, signs, signs_more, walls, wear
from parts.arched import Arched
from parts.mouldings import moulding, trace
from parts.windows import Window
from shop.order import model
from shop.outline import circle
from shop.solids import beam, box, floor, panel, plate, rod, sweep

from .lm_churches import mended
from .lm_churches_arm_yard import yard
from .lm_churches_wreck_tower import rail

WALL, TRIM, SLATE, STONE = "#f4d697", "#f4f1e8", "#c3ccd1", "#8fa0aa"
MID, HALF, FRONT, BACK, HEAD = -2.9, 6.5, 13.2, -13.4, 10.1           # the head is the taller piece behind the front
FLOOR, EAVE, SHOULDER, FOOT, LAP = .55, 6.95, 8.08, -1.3, .115
ROOF = .19                                                     # how steep the long roof is


@model("cayo_the_armory", dirt=.45, soil="#8d8570")
def the_armory(m, n):
    """Built in 1903 for men who were never called up, which is what everybody had hoped."""
    with m.at(MID):
        front(m)
        for s in (-1, 1):
            side(m, s)
            lantern(m, s)
        back(m)
        head(m)
        roof(m)
        cornice(m)
        entrance(m)
    yard(m)


def boards(m, outline, holes, age=.12):
    walls.siding(m, outline, holes, WALL, LAP, age=age, vary=.02, bare="#9a8a70")


def sash(tall=2.05, room="home", **how):
    return Window(.95, tall, panes=(2, 1), plain=True, room=room, trim=TRIM, wide=.15, age=.3, **how)


def wall(m, a, b, things, top=EAVE - .05, poor=.9, busy=()):
    """The boards of one side, its foot of painted concrete, the corner boards, and whatever stands in it. busy are places where no board was ever replaced."""
    long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
    with m.along(a, b):
        open_ = [h for x, z, u in things for h in holes(u, x, z)]
        boards(m, [(0, FLOOR - .03), (long, FLOOR - .03), (long, top), (0, top)], open_)
        mended(m, long, FLOOR - .03, EAVE - .6, [*open_, *busy], int(long * poor), ("#efd092", "#f7dda2", "#e9c988", "#e4cc9a"), "paint")
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)
        _foot(m, long, top)
        wear.band(m, "splash", .2, long - .2, FLOOR, .5, .45, y=-.026, holes=[u.hole(x, z) for x, z, u in things])


def _foot(m, long, top):
    """Painted concrete, a board over its edge, and the boards at the corners."""
    e = .048 if long < 20 else 0                                                          # the ends turn the corner over the long sides
    box(m, "concrete", (-e, -.05, FOOT), (long + e, .1, FLOOR - .06), bevel=0, hide="bf" if e else "bflr", tint=STONE)
    box(m, "gloss", (-e * 1.4, -.07, FLOOR - .08), (long + e * 1.4, 0, FLOOR - .02), bevel=0, hide="f" if e else "flr", tint=TRIM)
    for x, s in ((0, 1), (long, -1)):
        box(m, "gloss", (min(x - s * .03, x + s * .15), -.035, FLOOR - .02), (max(x - s * .03, x + s * .15), 0, top), bevel=.004, hide="bf", tint=TRIM)


def holes(u, x, z):
    return u.holes(x, z) if isinstance(u, Arched) else [u.hole(x, z)]


# the front ------------------------------------------------------------------------------------------------------------------

def bow(half=2.1, rise=1.12, n=12, grow=0.):
    """The curve in the middle of the cornice, from left to right, over the shoulder's height."""
    r = (half * half + rise * rise) / (2 * rise)
    a = np.arcsin(half / r)
    return np.array([((r + grow) * np.sin(t), (r + grow) * np.cos(t) - r + rise) for t in np.linspace(-a, a, n + 1)])


def front(m):
    """Two windows, the door, two windows; the same above with a balcony; a little one under the bow."""
    wide, mid = 2 * HALF, HALF
    door = Arched(2.2, 3.0, kind="door", rise=.95, wall=None, case="wood", wide=.19, key=False, trim=TRIM, style="panel", tint="#efece2", knob="pull")
    upper = Arched(.95, 2.3, kind="door", rise=.45, wall=None, case="wood", wide=.2, trim=TRIM, style="glass", tint=TRIM, leaves=1, plain=True)
    small = Window(.62, .85, panes=(2, 1), plain=True, trim=TRIM, wide=.12, room="dark")
    things = [(x, 1.05, sash(room="workshop" if k % 2 else "home")) for k, x in enumerate((1.2, 3.0, wide - 3.0, wide - 1.2))] + [(x, 4.2, sash(1.95)) for x in (1.2, 3.0, wide - 3.0, wide - 1.2)]
    wall(m, (HALF, FRONT), (-HALF, FRONT), [*things, (mid, FLOOR, door), (mid, 3.95, upper), (mid, 7.05, small)], SHOULDER, 0)
    curve = bow() + (mid, SHOULDER - .05)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        boards(m, curve[::-1], [])
        _cornice(m, wide, curve)
        with m.at(mid + 1.72, -.03, 2.0):
            signs.lettered(m, [("THE ARMORY", "slab", "chalk", 0, .17, .4, .07), ("STUDIOS", "slab", "chalk", 0, .07, .3, .05), ("UPSTAIRS: KNOCK LOUD", "slab", "chalk", 0, -.08, .42, .035), ("DOWNSTAIRS: KNOCK TWICE", "slab", "chalk", 0, -.16, .42, .035)], .52, .6, tint="#4c565c", rim="silver")
        signs_more.painted(m, "1903", mid, 8.42, .34, "carved", "#7d4a33", left=1, laps=(SHOULDER - .05, LAP))
    _balcony(m)


def _cornice(m, wide, curve):
    """Level, over the bow, level: a deep moulding with brackets in pairs under it, and a white board between them."""
    line = [(-.0, SHOULDER - .05), *[tuple(p) for p in curve], (wide, SHOULDER - .05)]
    deep = FRONT - HEAD                                                                                # it goes on round the whole head in one run, so that its corners are mitred
    ring = [(x, 0, z) for x, z in line] + [(wide, deep, SHOULDER - .05), (0, deep, SHOULDER - .05)]
    sweep(m, "gloss", trace("cornice", .42, .3) + (.03, 0), ring, up=(0, 0, 1), limit=50, closed=True, tint=TRIM)
    sweep(m, "gloss", [(0, -.34), (.05, -.34), (.05, .02), (0, .02)], [(x, 0, z) for x, z in line], caps="all", tint=TRIM)
    for x in (.35, .62, 1.9, 2.17, 3.4, 3.67, wide - 3.67, wide - 3.4, wide - 2.17, wide - 1.9, wide - .62, wide - .35):
        plate_ = [(.05, -.5), (.1, -.5), (.16, -.2), (.34, -.1), (.34, 0), (.05, 0)]
        with m.at(x, 0, SHOULDER - .05, turn=-90):
            plate(m, "gloss", plate_, .09, y=-.045, tint=TRIM)


def _balcony(m, half=1.95, out=1.15, z=3.86):
    y = FRONT + out
    box(m, "gloss", (-half, FRONT, z - .16), (half, y, z), bevel=.012, hide="", tint=TRIM)
    for x in np.arange(-half + .15, half, .3):
        box(m, "gloss", (x - .02, FRONT, z - .19), (x + .02, y - .05, z - .155), bevel=0, hide="tk", tint=TRIM)
    rail(m, [(half - .06, FRONT + .05, z), (half - .06, y - .06, z), (-half + .06, y - .06, z), (-half + .06, FRONT + .05, z)], .92, .125, stuff="gloss", tint=TRIM)
    with m.at(0, y + .03, 0, turn=180):
        signs_more.banner(m, "OPEN STUDIOS", 3.1, .62, 0, z + .78, second="SATURDAY, TILL THE WINE IS GONE", ink="#b3382c", edge="#2f6f7f", tint="cream", pictures=(), sag=.05, reach=.2, out=.03, plain=True)
    for s in (-1, 1):
        x = s * (half - .15)
        arc = [(x, FRONT + .06 + (out - .2) * (1 - np.cos(t)), z - 1.15 + 1.0 * np.sin(t)) for t in np.linspace(0, np.pi / 2, 9)]
        sweep(m, "gloss", [(-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05)], arc, up=(1, 0, 0), smooth=True, tint=TRIM)
        box(m, "gloss", (x - .06, FRONT, z - 1.25), (x + .06, FRONT + .1, z - .16), bevel=.006, tint=TRIM), box(m, "gloss", (x - .06, FRONT, z - .28), (x + .06, y - .1, z - .16), bevel=.006, tint=TRIM)


def entrance(m, half=1.75, out=1.55):
    """A landing in front of the door, white rails, steps going down to the left and to the right."""
    y = FRONT + out
    box(m, "gloss", (-half, FRONT, FLOOR - .13), (half, y, FLOOR - .012), bevel=.01, hide="k", tint="#a9b0b0")
    panel_ = [(-half - .003, FOOT), (half + .003, FOOT), (half + .003, FLOOR - .13), (-half - .003, FLOOR - .13)]
    with m.along((half, y - .06), (-half, y - .06)):
        panel(m, "gloss", [(half - x, z) for x, z in panel_][::-1], tint="#dedad0")
        m.quads("gloss", [[(q, .001, FOOT), (p, .001, FOOT), (p, .001, FLOOR - .13), (q, .001, FLOOR - .13)] for p, q in ((-.0025, .06), (2 * half - .06, 2 * half + .0025))], tint="#dedad0")          # its two ends from behind
    for s in (-1, 1):
        riser = [(s * (half - .01), p, z) for p, z in ((FRONT, .37), (y - .06, .37), (y - .06, .43), (FRONT, .43))]
        m.quads("gloss", [riser[::s]], tint="#a9b0b0")              # between the top step and the landing, or one sees in under it
        for k in range(1, 4):
            a, b = sorted((s * (half + .3 * (k - 1)), s * (half + .3 * k)))
            box(m, "gloss", (a, FRONT, -.3), (b, y, FLOOR - .02 - .14 * k), bevel=.008, hide="bk", tint="#a9b0b0")
        x = s * (half - .06)
        for v in (y - .06, FRONT + .12):
            rail(m, [(x, v, FLOOR), (x + s * .95, v, .02)], .92, .125, stuff="gloss", tint=TRIM)
    rail(m, [(half - .06, y - .06, FLOOR), (-half + .06, y - .06, FLOOR)], .92, .125, posts=False, stuff="gloss", tint=TRIM)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        for x in (HALF - 1.55, HALF + 1.55):
            lamps.coach_lantern(m, x, -.03, 2.45, .36)
    box(m, "canvas", (-.6, FRONT + .2, FLOOR - .03), (.6, FRONT + .85, FLOOR), bevel=0, hide="b", tint="#4b4f45")


# the sides and the back -----------------------------------------------------------------------------------------------------------

def side(m, s):
    """Seven windows below and seven above, the cornice, two pipes."""
    a, b = ((HALF, BACK), (HALF, FRONT)) if s > 0 else ((-HALF, FRONT), (-HALF, BACK))
    long = FRONT - BACK
    at = [1.9 + 3.8 * k for k in range(7)]
    rooms = ("home", "workshop", "office", "gallery", "boxes", "workshop", "home")
    things = [(x, 1.05, sash(room=rooms[k])) for k, x in enumerate(at)] + [(x, 4.2, sash(1.95, rooms[-k])) for k, x in enumerate(at)]
    wall(m, a, b, things, busy=[(0, 3.35, long, 4.15), (long - 5.4, .8, long - 2.4, 2.6)] if s > 0 else [(0, 3.35, long, 4.15), (2.4, .5, 7., 3.3)])
    with m.along(a, b):
        box(m, "gloss", (0, -.045, EAVE - .72), (long, 0, EAVE - .32), bevel=0, hide="f", tint=TRIM)
        for x in (3.8 * 2, 3.8 * 5):
            fittings.downpipe(m, x, -.03, .1, EAVE - .1, out=.3, tint="#f0d59c", plain=True)
        for x in (at[1], at[4]):
            modern.aircon(m, x + 1.25, 4.35, -.03), wear.stain(m, "drip", x + 1.25, 3.6, .3, .75, .6, y=-.036)
        if s < 0:
            signs_more.painted(m, "CAYO HUESO RIFLES. DRILL THURSDAYS, DANCE SATURDAYS", long / 2 - .1, 3.76, .46, "slab", "#8c3b2c", fit=(21, .46), left=.9, laps=(FLOOR - .03, LAP))
            _lane(m, at)
        else:
            _meters(m, long)


def _lane(m, at):
    """The side along the lane, where there is no room for a garden: what the painters did to it, their ladder on its hooks, and weeds."""
    with m.at((at[0] + at[1]) / 2, 0, 1.95):
        signs_more.mural(m, "spoonbill", 0, 0, 2.0, .9, laps=(FLOOR - .03 - 1.95, LAP))
    x0, x1 = at[3] - .9, at[4] + .4
    for z in (.64, .96):
        beam(m, "bare", (x0, -.15, z), (x1, -.15, z), .03, .07, bevel=0, cut=2., tint="#d8c7a2")
    for x in np.arange(x0 + .2, x1, .31):
        rod(m, "bare", (x, -.15, .66), (x, -.15, .94), .016, 5, tint="#c9b88f")
    for x in (x0 + .8, x1 - .8):
        beam(m, "iron", (x, -.02, .62), (x, -.2, .59), .03, .012, bevel=0, tint="#3a3632"), beam(m, "iron", (x, -.02, 1.0), (x, -.02, .56), .04, .012, up=(0, -1, 0), bevel=0, tint="#3a3632")
    for a, much in ((.3, .6), (8.4, .35), (17.5, .7)):
        with m.at(a, -.04, .03):
            gardens.weeds(m, 7.5, much, plain=True)


def _meters(m, long):
    """Three boxes, a meter, and a pipe that goes up to wherever the last electrician thought best."""
    for x, w, h in ((long - 2.95 - .9, .42, .6), (long - 3.5 - .9, .36, .8), (long - 3.3, .3, .35)):
        box(m, "steel", (x - w / 2, -.19, 1.25 if h < .7 else .95), (x + w / 2, -.004, (1.25 if h < .7 else .95) + h), bevel=.008, hide="f", tint="#d8b878")
    fittings.meter(m, 10.0, -.03, 1.5, top=4.6, tint="silver", plain=True)
    fittings.conduit(m, [(long - 3.85, -.05, 1.9), (long - 3.85, -.05, 3.2), (long - 4.9, -.05, 3.2), (long - 4.9, -.05, EAVE - .5)])


def back(m):
    """The end where the guns came in: a board door on a rail wide enough for a field piece, painted over so often that it has gone soft."""
    wide = 2 * HALF
    things = [(x, 4.2, sash(1.95, "workshop")) for x in (1.8, 4.9, 8.1, 11.2)] + [(1.8, 1.05, sash(room="boxes")), (11.2, 1.05, sash(room="home"))]
    wall(m, (-HALF, BACK), (HALF, BACK), things, busy=[(4.2, .4, 10.4, 3.6)])
    with m.along((-HALF, BACK), (HALF, BACK)):
        box(m, "gloss", (0, -.045, EAVE - .72), (wide, 0, EAVE - .32), bevel=0, hide="f", tint=TRIM)
        _slider(m, 6.1)
        for x in (4.2, 9.5):
            lamps.gooseneck(m, x, -.03, 3.75, plain=True)
        with m.at(9.55, -.03, 1.75):
            signs.lettered(m, [("LOADING BY NIGHT", "stencil", "navy", 0, .1, .9, .1), ("IS A HABIT WE KEPT", "stencil", "navy", 0, -.06, .9, .09)], 1.05, .4, tint="#e9e4d4", age=.4)


def _slider(m, x, w=2.9, h=2.75):
    """Behind it, where it stands open by an arm's length, one sees the dark of the hall."""
    z = FLOOR - .02
    m.quads("dark", [[(x - w / 2, -.034, z), (x + w / 2 + .6, -.034, z), (x + w / 2 + .6, -.034, z + h - .1), (x - w / 2, -.034, z + h - .1)]], tint="#14130f")
    for a, b in ((x - w / 2 - .16, x - w / 2), (x + w / 2 + .6, x + w / 2 + .76)):
        box(m, "gloss", (a, -.09, z), (b, 0, z + h), bevel=.006, hide="f", tint=TRIM)
    box(m, "gloss", (x - w / 2 - .25, -.1, z + h - .1), (x + w + 1.2, 0, z + h + .14), bevel=.008, hide="f", tint=TRIM)
    box(m, "iron", (x - w / 2 - .2, -.17, z + h + .0), (x + w + 1.1, -.1, z + h + .07), bevel=0, hide="f", tint="#3a3632")
    with m.at(x + .62, -.13, z + .02):
        n = 14
        for k in range(n):
            a = -w / 2 + k * w / n
            box(m, "paint", (a + .004, -.0, 0), (a + w / n - .004, .05, h - .08), bevel=0, hide="f", tint=m.pick(("#5f7f88", "#64858d", "#5b7a84")))
        for v in (.16, h / 2, h - .22):
            box(m, "paint", (-w / 2, -.03, v - .08), (w / 2, 0, v + .08), bevel=.005, hide="f", tint="#547580")
        for a, b, c, d in ((-w / 2 + .06, .26, w / 2 - .06, h / 2 - .1), (w / 2 - .06, h / 2 + .1, -w / 2 + .06, h - .32)):
            beam(m, "paint", (a, -.014, b), (c, -.014, d), .15, .028, up=(0, -1, 0), bevel=0, tint="#547580")
        for v in (-w / 3, w / 3):
            box(m, "iron", (v - .04, -.06, h - .3), (v + .04, -.03, h + .06), bevel=.004, hide="f", tint="#3a3632")
        box(m, "iron", (-w / 2 + .12, -.07, 1.05), (-w / 2 + .17, -.0, 1.45), bevel=.005, tint="#3a3632")
        wear.band(m, "splash", -w / 2, w / 2, 0, .5, .6, y=-.034)


# above -------------------------------------------------------------------------------------------------------------------------

def cornice(m):
    """Under the eaves of the long roof, all in one run: round the corners at the back, and at the front round the corner and a step further."""
    ring = [(1.05 - HALF, FRONT), (-HALF, FRONT), (-HALF, BACK), (HALF, BACK), (HALF, FRONT), (HALF - 1.05, FRONT)]
    moulding(m, ring, "cornice", EAVE - .32, .34, .34, stuff="gloss", tint=TRIM, joint=0, ends=True, face=.03)


def head(m):
    """The taller piece behind the front: its ends, its back over the roof, its flat top. Its cornice comes with that of the front."""
    deep, top = FRONT - HEAD, SHOULDER
    for a, b in (((HALF, HEAD), (HALF, FRONT)), ((-HALF, FRONT), (-HALF, HEAD)), ((-HALF, HEAD), (HALF, HEAD))):
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        with m.along(a, b):
            boards(m, [(0, EAVE - .05), (long, EAVE - .05), (long, top), (0, top)], [])
            box(m, "gloss", (0, -.05, top - .39), (long, 0, top - .03), bevel=0, hide="f", tint=TRIM)
            for x in (.15, long - .15) if long < 5 else ():          # at the back they reach round the ends of the boards there
                near, far = x - .15 - .035 * (a[1] == HEAD and x < 1), x + .15 + .035 * (b[1] == HEAD and x > 1)
                box(m, "gloss", (near, -.035, EAVE), (far, 0, top - .3), bevel=.004, hide="b", tint=TRIM)
    floor(m, "membrane", [(-HALF - .06, HEAD - .06), (HALF + .06, HEAD - .06), (HALF + .06, FRONT + .012), (-HALF - .06, FRONT + .012)], top + .235, tint="#aeb3b2")
    curve = bow(grow=.24) + (0, top - .03)
    with m.along((-HALF, FRONT - .2), (HALF, FRONT - .2)):
        panel(m, "paint", [(x + HALF, z) for x, z in curve[::-1]], tint=TRIM)
    p = [(x, FRONT, z) for x, z in curve]
    for a, b in zip(p, p[1:]):
        m.quads("zinc", [[b, a, (a[0], FRONT - .2, a[2]), (b[0], FRONT - .2, b[2])]], tint="#c9cdcc")
    rod(m, "gloss", (0, FRONT - .5, top), (0, FRONT - .5, 11.45), .035, 8, tint=TRIM)
    with m.at(0, FRONT - .5, 10.55):
        signs_more.flag(m, "flag_sol", .7, 0, 0, 0, .95, mast=True, wind=.35, plain=True)


def lantern(m, s, r=1.02, high=1.2):
    """Eight sides, a window in each, and a hat that turns up at the brim."""
    z = SHOULDER + .25
    with m.at(s * (HALF - 1.35), FRONT - 1.45, z):
        ring = circle(r / np.cos(np.pi / 8), 8, first=22.5)
        for k in range(8):
            a, b = ring[(k + 1) % 8], ring[k]
            a, b = (b, a)
            with m.along(a, b):
                w = float(np.hypot(*(b - a)))
                walls.siding(m, [(0, 0), (w, 0), (w, high), (0, high)], [(w / 2 - .24, .32, w / 2 + .24, 1.02)], TRIM, .1, age=.2, vary=.02)
                with m.at(w / 2, 0, .32):
                    Window(.48, .7, panes=(2, 1), plain=True, trim=TRIM, wide=.07, hood=None, room="dark").draw(m)
                box(m, "gloss", (-.01, -.03, 0), (.07, .0, high), bevel=0, hide="bf", tint=TRIM), box(m, "gloss", (w - .07, -.03, 0), (w + .01, .0, high), bevel=0, hide="bf", tint=TRIM)
        moulding(m, [tuple(p) for p in ring], "cap", high - .12, .14, .14, stuff="gloss", tint=TRIM, closed=True, joint=0)
        with m.at(0, 0, high):
            roofs_more.spire(m, r, 1.72, 8, "shingle", SLATE, trim=TRIM, over=.2, flare=.75, knob=None, plain=True)
            roofs_more.finial(m, 1.75, "spike", size=.62)


def roof(m):
    """Grey shingles at a slope that only just sheds water, hipped at the back."""
    e, y0 = HALF + .36, BACK - .36
    high = EAVE + ROOF * e
    p = lambda x, y, z: (x, y, z)
    turn = y0 + e
    right = [p(e, y0, EAVE), p(e, HEAD, EAVE), p(0, HEAD, high), p(0, turn, high)]
    left = [p(-e, HEAD, EAVE), p(-e, y0, EAVE), p(0, turn, high), p(0, HEAD, high)]
    end = [p(-e, y0, EAVE), p(e, y0, EAVE), p(0, turn, high)]
    for q in (right, left, end):
        roofs.cover(m, "shingle", q, tint=SLATE, plain=True)
    nr, nl, ne = (roofs.normal(q) for q in (right, left, end))
    roofs.cap(m, "shingle", p(0, turn, high), p(0, HEAD, high), nl, nr, SLATE), roofs.cap(m, "shingle", p(e, y0, EAVE), p(0, turn, high), ne, nr, SLATE), roofs.cap(m, "shingle", p(-e, y0, EAVE), p(0, turn, high), nl, ne, SLATE)
    rooftop.spread(m, right, "shingle", ["vent", "stack", "vent", "patch"]), rooftop.spread(m, left, "shingle", ["vent", "patch"])
    roofs.eaves(m, [p(-e, HEAD, EAVE), p(-e, y0, EAVE), p(e, y0, EAVE), p(e, HEAD, EAVE)], .1, tint=TRIM, gutter=TRIM, closed=False, plain=True)
    for s in (-1, 1):                                                                         # where the eave runs into the head
        x0, x1 = sorted((s * (HALF + .3), s * (e + .125)))
        box(m, "gloss", (x0, HEAD - .03, EAVE - .15), (x1, HEAD + .02, EAVE + .09), bevel=0, tint=TRIM)

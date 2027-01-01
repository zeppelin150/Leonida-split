"""Hacienda Tapia's guest house: a small sister of the big one, with a low tower at one end and a porch on five arches.

A portrait painter was asked here for three weeks, and that is two years ago. His easel stands under the second arch, the pictures the
boss didn't like lean against the wall. Doors, windows and arches are where kit_manor.py has them.
"""
import numpy as np

from parts import fittings, mouldings, orders, roofs, rooftop, stone, tilework, walls, wear
from parts.arched import Arched
from parts.doors import Arch, Door, archivolt
from parts.windows import Window
from shop.order import model
from shop.solids import beam, box, lathe, panel

from . import tapia_guest_life as life
from .hacienda_plan import EAVE, FAR, PALE, outside, rail

X, FRONT, BACK, ARCHES = 9., 3.5, -6.5, 6.5                # half the width, the wall behind the porch, the back wall, the face of the arches
TOWER, LOW, HIGH, MID = -4., 4., 5.85, -1.5                # where the tower ends, how high the walls are, and the line of the ridge
FLOOR, PITCH = .1, .27
PLASTER, SHADE = "#f0dfbd", "#2a5ba3"


@model("cayo_hacienda_guest_01", dirt=.85)
def guest_house(m, n):
    shell(m)
    trim(m)
    back(m)
    porch(m)
    roof(m)
    life.terrace(m)
    life.garden(m)
    life.painter(m)
    life.lights(m)


# walls ----------------------------------------------------------------------------------------------------------

def shuttered(w=1.1, h=1.9, iron=True, room="home"):
    """A window of the big house in the guests' blue."""
    return Window(w, h, "casement", (1, 3), trim=PALE, sash="#e6dcc4", case="band", wide=.13, shutters="louvre", shade=SHADE, deep=.2, age=.35, extra=rail if iron else None, pitch=.18, room=room)


def eye(w=.8, h=1.):
    """A small window of the tower, under a round head."""
    return Arched(w, h, "sash", wall=("stucco", PLASTER), trim=PALE, sash="#e6dcc4", wide=.1, panes=(1, 1), shutters="louvre", shade=SHADE, pitch=.14, plain=True, room="home")


def front_door():
    return Arched(1.3, 2.55, "door", wall=("stucco", PLASTER), case=None, trim=PALE, tint=SHADE, style="panel", deep=.24, room="lamp", extra=stone.archring(.24, .07, "plain", tint=PALE))


def shell(m):
    """Plastered walls all round. Those of the tower go up through the big roof."""
    m.under = "spallbrick"
    look = dict(tint=PLASTER, age=.4)
    outside(m, (X, FRONT), (TOWER, FRONT), LOW + .05, [(X - 3.175, 1., shuttered()), (X + 3.175, 1., shuttered()), (X - 6.725, 1., shuttered()), (X, FLOOR, front_door())], **look)
    outside(m, (TOWER, FRONT), (-X, FRONT), HIGH, [(2.725, 1., shuttered()), (2.5, 4.56, eye())], **look)
    outside(m, (-X, FRONT), (-X, BACK), HIGH, [(2.75, 1., shuttered()), (7.25, 1., shuttered()), (2.75, 4.2, eye()), (7.25, 4.2, eye())], **look)
    outside(m, (-X, BACK), (TOWER, BACK), HIGH, [(2.5, 1.25, shuttered(1., 1.5, False)), (2.5, 4.2, eye())], **look)
    outside(m, (TOWER, BACK), (X, BACK), LOW, [(2.4, 1.05, shuttered(1.1, 1.8)), (6.4, FLOOR, kitchen_door()), (11.7, 1.5, shuttered(.7, 1.1, False, "kitchen"))], **look)
    outside(m, (X, BACK), (X, FRONT), LOW, [(2.75, 1., shuttered()), (7.25, 1., shuttered())], **look)
    outside(m, (TOWER, BACK), (TOWER, FRONT), HIGH, z=LOW - .05, **look)


def kitchen_door():
    return Door(.95, 2.15, "glass", tint=SHADE, case="band", trim=PALE, wide=.12, deep=.16, room="kitchen", knob="lever", step=False)


def trim(m):
    """A stone foot, a course under the tower's small windows, long and short stones up its corners and the family's arms in front."""
    ring = [(X, FRONT), (-X, FRONT), (-X, BACK), (X, BACK)]
    foot = [(1, 0), (1, .84), (.7, 1), (0, 1)]
    for a, b in (((X - .01, FRONT), (.95, FRONT)), ((-.95, FRONT), (.01 - X, FRONT))):          # up to the porch's ends, not into their plane
        mouldings.moulding(m, [a, b], foot, -.05, .7, .09, tint=PALE, joint=1.7, steps=1)
    mouldings.moulding(m, ring[1:3] + [(TOWER + 5.75, BACK)], foot, -.4, 1.05, .09, tint=PALE, joint=1.7, steps=1)
    mouldings.moulding(m, [(TOWER + 7.05, BACK), ring[3], ring[0]], foot, -.4, 1.05, .09, tint=PALE, joint=1.7, steps=1)
    tower = [(TOWER, FRONT), (-X, FRONT), (-X, BACK), (TOWER, BACK)]
    mouldings.moulding(m, tower[1:3] + [(TOWER - .02, BACK)], "string", 3.86, .2, .09, tint=PALE)
    mouldings.moulding(m, tower, "shelf", HIGH - .2, .22, .13, closed=True, tint=PALE)
    mouldings.moulding(m, [(TOWER + .02, BACK), (X, BACK), (X, FRONT)], "shelf", LOW - .24, .22, .12, tint=PALE)
    for a, b in ((ring[1], ring[2]), (ring[2], (TOWER, BACK))):
        with m.along(a, b):
            for z0, z1 in ((.66, 3.84), (4.08, HIGH - .22)):
                stone.quoins(m, 0, z0, z1, 1, .62, .38, .4, .05, tint=PALE, plain=True)
    for a, b, high in ((ring[1], ring[2], HIGH - .2), (ring[2], (TOWER, BACK), HIGH - .2), ((TOWER, BACK), ring[3], LOW - .24), (ring[3], ring[0], LOW - .24)):
        mouldings.weep(m, [a, b], high, .9, .34)
    with m.along(ring[1], ring[2]):
        tilework.tilepicture(m, "ship", 5., 1.98, 1.5, 1.8, mended=3)
        mouldings.weep(m, (1., 9.), 3.84, .7, .3)


# the back --------------------------------------------------------------------------------------------------------

def back(m):
    """The kitchen's side: an oven that bulges out of the wall, firewood, gas, a tap, the meter and the cooling unit."""
    with m.along((TOWER, BACK), (X, BACK)):
        bulge(m, 9.3)
        box(m, "stone", (5.55, -.75, -.3), (7.25, 0, FLOOR), bevel=.02, hide="bf", tint=PALE)
        life.woodpile(m, 7.62, 8.3)
        fittings.meter(m, 4.6, 0, 1.55, 3.77, plain=True, head=False)
        fittings.tap_and_hose(m, 3.9, 0, .55, plain=True)
        fittings.downpipe(m, 12.7, 0, .05, 3.7, out=.42, tint="#6d4c36", plain=True)
        life.gas(m, 10.55)
    with m.along((-X, BACK), (TOWER, BACK)):
        with m.at(3.95, -.5, .02):
            rooftop.condenser(m, .74, .66, .7, on="tar")
        fittings.conduit(m, [(3.95, 0, .5), (3.95, 0, 2.9), (4.5, 0, 2.9)], .025, "#d8ccb0")
        box(m, "gloss", (4.44, -.06, 2.84), (4.58, 0, 2.97), bevel=.008, hide="f", tint="#d8ccb0")
        fittings.downpipe(m, .55, 0, .05, 5.5, out=.42, tint="#6d4c36", plain=True)


def bulge(m, x, r=.78, top=1.5):
    """The back of a bread oven: half a drum on a stone foot, a dome on it, black where its flue leaks."""
    with m.at(x, 0, 0):
        t = np.radians(np.linspace(0, 88, 7))
        dome = [(r, .5), (r, top)] + [(r * np.cos(v) + .0, top + .62 * np.sin(v)) for v in t[1:]]
        lathe(m, "stucco", dome, seg=12, first=180, sweep=180, limit=40, tint="#ead8b4")
        lathe(m, "stone", [(r + .07, -.3), (r + .07, .46), (r, .5)], seg=12, first=180, sweep=180, limit=40, tint=PALE)
        z = top - .04
        lathe(m, "stone", [(r, z), (r + .05, z), (r + .05, z + .09), (r - .03, z + .09)], seg=12, first=180, sweep=180, tint=PALE)
        wear.stain(m, "soot", 0, 3.3, 1.3, 1.4, .55, -.004)


# the porch ---------------------------------------------------------------------------------------------------------

def sill(y):
    """The upper face of the porch's roof over y."""
    return 3.98 - (y - FRONT) * .235


def porch(m):
    """Five arches on square piers, one at each end, rafters from the wall, clay tiles underfoot."""
    arches(m)
    for a, b in (((X, FRONT), (X, ARCHES - .45)), ((-X, ARCHES - .45), (-X, FRONT))):
        end(m, a, b)
    life.underfoot(m)
    for x in np.linspace(-X + .35, X - .35, 21):
        beam(m, "varnish", (x, FRONT + .005, sill(FRONT) - .17), (x, ARCHES + .42, sill(ARCHES + .42) - .17), .09, .15, hide="t", tint=EAVE)
    beam(m, "varnish", (-X + .01, FRONT + .05, 3.62), (X - .01, FRONT + .05, 3.62), .1, .16, hide="t", tint=EAVE)


def arches(m, high=3.16, spring=1.32, pier=.6, deep=.45):
    """The long wall on its piers. Its faces are cut in upright strips that follow the curves, so that the shade of the eaves lies evenly over them."""
    each, rows = 2 * X / 5, np.array([0, .3, .62, .86, 1])[:, None]
    arch = Arch(each - pier, high - .34 - spring, 0, "stucco", PLASTER, deep, band=(.18, .045, "stone", PALE), steps=16)
    curve = arch.line()[::-1]
    u = np.concatenate([[0], *([curve[:, 0] + (k + .5) * each] for k in range(5)), [[2 * X]]], axis=None)
    w = np.concatenate([[0], *([curve[:, 1]] for k in range(5)), [0]], axis=None)
    face = np.stack([np.broadcast_to(u, (5, len(u))), w * (1 - rows) + (high - spring) * rows], -1)
    with m.along((X, ARCHES), (-X, ARCHES), FLOOR + spring):
        for y, way in ((0, 1), (deep, -1)):
            net = np.insert(face, 1, y, 2)[:, ::way]
            m.grid("stucco", net, np.broadcast_to((0., -way, 0), net.shape), net[..., [0, 2]], tint=PLASTER)
        wear.band(m, "streaks", 0, 2 * X, high - spring, .8, .4)
        for k in range(5):
            with m.at((k + .5) * each, 0, 0):
                archivolt(m, arch, *arch.band)
                m.grid("stucco", [[(x, v, z) for x, z in curve[::-1]] for v in (0, deep)], tint=PLASTER)
        for k in range(6):
            lo, hi = max(k * each - pier / 2, 0), min(k * each + pier / 2, 2 * X)
            orders.pedestal(m, (lo + hi) / 2, deep / 2, -spring, 0, hi - lo - .06, deep - .06, out=.03, panel=False, tint=PALE)
        top = high - spring
        m.quads("stucco", [[(0, deep, 0), (0, 0, 0), (0, 0, top), (0, deep, top)], [(2 * X, 0, 0), (2 * X, deep, 0), (2 * X, deep, top), (2 * X, 0, top)]], tint=PLASTER)


def end(m, a, b):
    """The short wall at the end of the porch, with a way through it."""
    wide, arch = 2.55, Arch(1.7, 2.6, 1.75, "stucco", PLASTER, .4, band=(.16, .045, "stone", PALE), steps=12)
    up = [sill(FRONT + s) - .1 for s in ((0, wide) if a[1] < b[1] else (wide, 0))]
    line = [(0, 0), (wide, 0), (wide, up[1]), (0, up[0])]
    with m.along(a, b):
        hole = arch.hole(wide / 2, FLOOR)
        walls.render(m, line, [hole], tint=PLASTER, age=.3)
        panel(m, "stucco", line, [hole], .4, flip=True, tint=PLASTER)
        m.quads("stucco", [[(x, y0, 0), (x, y1, 0), (x, y1, 2.5), (x, y0, 2.5)] for x, y0, y1 in ((0, .4, 0), (wide, 0, .4))], tint=PLASTER)
        with m.at(wide / 2, 0, FLOOR):
            arch.draw(m)


# the roof --------------------------------------------------------------------------------------------------------

def slope(m, p, k, over, hips=(1, 1)):
    """One slope of tile with its board and the rafters' ends."""
    FAR.lay(m, p)
    roofs.fascia(m, p[0], p[1], .15, tint=EAVE, **FAR.edge)
    roofs.tails(m, p[0], p[1], k, over, gap=.8, wide=.09, high=.12, tint=EAVE, hips=hips, plain=True)


def roof(m):
    main_roof(m)
    porch_roof(m)
    tower_roof(m)
    with m.at(5.05, -2.7, LOW + .1 + PITCH * 3.8 - .2):
        rooftop.chimney(m, 1.05, .8, 1.25, np.degrees(np.arctan(PITCH)), "claytile", "tiles", tint=PLASTER)
    with m.at(1.1, -4.6, LOW + .1 + PITCH * 1.9 - .05):
        rooftop.vent(m, .4, on="claytile")


def main_roof(m, over=.55):
    """Its ridge runs into the side of the tower; the other end is hipped."""
    z, low = LOW + .1, LOW + .1 - over * PITCH
    top, tip = z + 5 * PITCH, X - 5
    a, c = (X + over, BACK - over, low), (X + over, FRONT + over, low)
    planes = [[(TOWER, BACK - over, low), a, (tip, MID, top), (TOWER, MID, top)], [a, c, (tip, MID, top)],
              [c, (TOWER, FRONT + over, low), (TOWER, MID, top), (tip, MID, top)]]
    slope(m, planes[0], PITCH, over, None), slope(m, planes[1], PITCH, over, 1)
    for x in (.4, -1.5):                                                      # the painter's light: two panes let into the tiles for him
        rooftop.stand(m, planes[2], rooftop.skylight, x, 2.9, "claytile", w=1.15, d=1.9, tint="#3a3f40")
    FAR.lay(m, planes[2])
    roofs.fascia(m, planes[2][0], planes[2][1], .1, tint=EAVE, **FAR.edge)
    n = [roofs.normal(p) for p in planes]
    for p, q, l, r in ((a, (tip, MID, top), n[0], n[1]), (c, (tip, MID, top), n[1], n[2]), ((tip, MID, top), (TOWER, MID, top), n[0], n[2])):
        roofs.cap(m, "claytile", p, q, l, r)
    for y, end_ in ((BACK, BACK - over), (FRONT, FRONT + over)):
        roofs.barge(m, (TOWER, end_, low), (TOWER, y, z), FAR, -1, .17)
    for p, q in (((TOWER, BACK, z), (TOWER, MID, top)), ((TOWER, MID, top), (TOWER, FRONT, z))):          # mortar where it meets the tower
        beam(m, "cement", np.add(p, (.05, 0, .07)), np.add(q, (.05, 0, .07)), .1, .13, tint=roofs.MORTAR)


def porch_roof(m, side=.4, over=.5):
    """A single slope from under the eaves out past the arches."""
    y = ARCHES + over
    p = [(X + side, y, sill(y)), (-X - side, y, sill(y)), (-X - side, FRONT, sill(FRONT)), (X + side, FRONT, sill(FRONT))]
    FAR.lay(m, p)
    roofs.fascia(m, p[0], p[1], .13, tint=EAVE, **FAR.edge)
    roofs.barge(m, p[1], p[2], FAR, -1, .17), roofs.barge(m, p[0], p[3], FAR, 1, .17)
    for s in (-1, 1):                                                         # the open ends of the last tiles, beside the wall
        beam(m, "cement", (s * (X - .02), FRONT - .02, sill(FRONT) + .02), (s * (X + side + .07), FRONT - .02, sill(FRONT) + .02), .09, .25, tint=roofs.MORTAR)
    beam(m, "cement", (-X, FRONT + .05, sill(FRONT) + .07), (TOWER, FRONT + .05, sill(FRONT) + .07), .12, .13, tint=roofs.MORTAR)


def tower_roof(m, k=.36, over=.55):
    """Four slopes over the low tower, a stone ball at each end of the ridge."""
    z, x0, x1 = HIGH + .1, -X - over, TOWER + over
    low, half, mid = z - over * k, (x1 - x0) / 2, (x0 + x1) / 2
    top, y0, y1 = low + half * k, BACK - over, FRONT + over
    corner = [(x0, y0, low), (x1, y0, low), (x1, y1, low), (x0, y1, low)]
    ends = [(mid, y0 + half, top), (mid, y1 - half, top)]
    planes = [[corner[0], corner[1], ends[0]], [corner[1], corner[2], ends[1], ends[0]], [corner[2], corner[3], ends[1]], [corner[3], corner[0], ends[0], ends[1]]]
    for p in planes:
        slope(m, p, k, over, 1)
    n = [roofs.normal(p) for p in planes]
    for j, e in ((0, 0), (1, 0), (2, 1), (3, 1)):
        roofs.cap(m, "claytile", corner[j], ends[e], n[j - 1], n[j])
    roofs.cap(m, "claytile", *ends, n[3], n[1])
    for e in ends:
        lathe(m, "stone", [(.13, -.05), (.13, .06), (.07, .1), (.06, .15), (.14, .24), (.14, .34), (.07, .43), (0, .45)], *e, seg=10, limit=45, tint=PALE)

"""The gatehouse of Hacienda Tapia: two towers with a guard's lodge in one of them, an arch over the drive, a tiled roof with a bell in it, iron gates."""
import numpy as np

from parts import fittings, furniture_light, lamps, mouldings, roofs, screens, stone
from parts.arched import Arched
from parts.doors import Arch, Door
from parts.windows import Window
from shop.solids import beam, box, lathe, rod

from .hacienda_dressing import camera
from .hacienda_plan import EAVE, FAR, IRON, PALE, PLASTER, WOOD, outside, rail

EAST, WEST, HALF, HIGH, WIDE = 61.2, 58.4, 6.4, 5.6, 6.6
CROWN, SPRING, K, OVER = 5.2, 1.9, .62, .5


def gatehouse(m):
    walls_(m)
    trim(m)
    roof(m)
    bell(m)
    with m.at(WEST - .04, 0, .1, turn=90):
        screens.gate(m, WIDE - .1, 2.75, .4, 91, tint=IRON)
    guard(m)


def barred(w=.8, h=1.3, room="work"):
    return Window(w, h, "casement", (1, 2), trim=PALE, sash=WOOD, case="band", wide=.13, deep=.24, age=.3, extra=screens.grille(0, "plain", .13, .07, IRON), room=room)


def eye(room="dark"):
    return Arched(.66, .95, "sash", wall=("stucco", PLASTER), trim=PALE, sash=WOOD, wide=.1, panes=(1, 1), plain=True, room=room)


def walls_(m):
    """The two long sides with the arch through them, and the short ones."""
    arch = Arch(WIDE, CROWN, SPRING, "stucco", PLASTER, EAST - WEST, steps=20, fillin=stone.archring(.38, .08, None, tint=PALE))
    hole = [arch.hole(HALF, 0)]
    look = dict(age=.35, holes=hole, tint=PLASTER)
    outside(m, (EAST, -HALF), (EAST, HALF), HIGH, [(1.25, 1.2, barred()), (11.55, 1.2, barred(room="dark"))], **look)
    with m.along((EAST, -HALF), (EAST, HALF)), m.at(HALF, 0, 0):
        arch.draw(m)
    lodge = Door(.9, 2.15, "glass", tint=WOOD, case="band", trim=PALE, wide=.12, deep=.2, room="office", knob="lever")
    outside(m, (WEST, HALF), (WEST, -HALF), HIGH, [(1.25, 1.2, barred(room="dark")), (1.25, 3.5, eye()), (11.55, .06, lodge), (11.55, 3.5, eye("office"))], **look)
    with m.along((WEST, HALF), (WEST, -HALF)), m.at(HALF, 0, 0):
        arch.fillin(m, arch)
    for a, b, room in (((WEST, -HALF), (EAST, -HALF), "office"), ((EAST, HALF), (WEST, HALF), "dark")):
        outside(m, a, b, HIGH, [(1.4, 1.1, Window(1., 1.7, "casement", (1, 3), trim=PALE, sash=WOOD, case="band", wide=.13, shutters="louvre", shade="#5d4028", deep=.2, extra=rail, pitch=.11, room=room)), (1.4, 3.5, eye())], tint=PLASTER, age=.35)


def trim(m):
    """A foot, a string and a cornice of stone, long and short stones up the corners, the family's arms on both towers."""
    ring = [(WEST, -HALF), (EAST, -HALF), (EAST, HALF), (WEST, HALF)]
    edge = WIDE / 2 + .5
    foot = [(1, 0), (1, .82), (.6, 1), (0, 1)]
    for path in ([(WEST, -edge), (WEST, -4.66)], [(WEST, -5.64), ring[0], ring[1], (EAST, -edge)], [(EAST, edge), ring[2], ring[3], (WEST, edge)]):
        mouldings.moulding(m, path, foot, -.3, 1., .1, tint=PALE, joint=1.4, steps=1)
    for path in ([(WEST, -4.2), ring[0], ring[1], (EAST, -4.2)], [(EAST, 4.2), ring[2], ring[3], (WEST, 4.2)]):
        mouldings.moulding(m, path, "string", 3.12, .2, .1, tint=PALE)
    mouldings.moulding(m, ring, "cornice", HIGH - .34, .34, .26, closed=True, tint=PALE)
    for s in (-1, 1):                                                         # not over the arch, where there is no wall for it to run down
        mouldings.weep(m, [(x, s * y) for x, y in ((WEST, 3.4), (WEST, HALF), (EAST, HALF), (EAST, 3.4))][::s * -1], HIGH - .34, 1.1, .4)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        with m.along(a, b):
            for z0, z1 in ((.7, 3.1), (3.34, HIGH - .36)):
                stone.quoins(m, 0, z0, z1, 1, .62, .4, .4, .05, tint=PALE)
    with m.along(ring[1], ring[2]):
        for x in (1.25, 11.55):
            stone.cartouche(m, x, 4.25, 1.35, "arms", tint=PALE)
            mouldings.weep(m, (x - .5, x + .5), 3.75, .4, .6)


def roof(m):
    """A hip of old tile; its ridge runs from tower to tower."""
    low = HIGH + .1 - OVER * K
    x0, x1, y0, y1 = WEST - OVER, EAST + OVER, -HALF - OVER, HALF + OVER
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    top = low + half * K
    c, e = [(x0, y0, low), (x1, y0, low), (x1, y1, low), (x0, y1, low)], [(mid, y0 + half, top), (mid, y1 - half, top)]
    planes = [[c[0], c[1], e[0]], [c[1], c[2], e[1], e[0]], [c[2], c[3], e[1]], [c[3], c[0], e[0], e[1]]]
    for p in planes:
        FAR.lay(m, p)
        roofs.fascia(m, p[0], p[1], .15, tint=EAVE, **FAR.edge)
        roofs.tails(m, p[0], p[1], K, OVER, gap=.8, wide=.1, high=.13, tint=EAVE, hips=1, plain=True)
    n = [roofs.normal(p) for p in planes]
    for j, k in ((0, 0), (1, 0), (2, 1), (3, 1)):
        roofs.cap(m, "claytile", c[j], e[k], n[j - 1], n[j])
    roofs.cap(m, "claytile", *e, n[3], n[1])


def bell(m, half=.72, thick=.44):
    """A gable for a bell, astride the ridge. It was for mass. Now it is for feeding time."""
    mid, low = (EAST + WEST) / 2, 5.85
    with m.at(mid, 0, 0, turn=90):
        gable(m, half, thick, low)
        for y in (-thick / 2, thick / 2):
            beam(m, "stone", (-half - .05, y, 6.7), (half + .05, y, 6.7), .1, .1, bevel=.01, tint=PALE)
        rod(m, "dock", (-.3, 0, 7.17), (.3, 0, 7.17), .035, 6)
        lathe(m, "brass", [(0, 6.95), (.13, 6.79), (.15, 6.79), (.12, 6.83), (.085, 6.95), (.075, 7.08), (.05, 7.12), (0, 7.13)], seg=12, limit=50, tint="#8d8a5a")
        rod(m, "rope", (0, 0, 6.9), (0, 0, 6.74), .012, 5)
    for s in (-1, 1):                                                         # mortar where the tiles meet it
        box(m, "cement", (mid - .5, s * .86 - .05, 6.3), (mid + .5, s * .86 + .05, 6.6), bevel=.02, hide="b", tint=roofs.MORTAR)


def gable(m, half, thick, low, spring=7., sill=6.72):
    """The wall it hangs in: two faces with a round-headed hole, the edge round them and the lining of the hole."""
    shoulder = half - .06
    hole = [(.26 * np.cos(t), spring + .26 * np.sin(t)) for t in np.linspace(0, np.pi, 11)]
    crown = [(shoulder, 7.05), (shoulder, 7.16), (.5, 7.22), (.42, 7.36), (.22, 7.5), (0, 7.56), (-.22, 7.5), (-.42, 7.36), (-.5, 7.22), (-shoulder, 7.16), (-shoulder, 7.05)]
    legs = [[(.26, sill), (half, sill), (shoulder, 7.05), (.26, spring)], [(-.26, spring), (-shoulder, 7.05), (-half, sill), (-.26, sill)], [(-half, low), (half, low), (half, sill), (-half, sill)]]
    at = lambda line, y: [(x, y, z) for x, z in line]
    for y, way in ((-thick / 2, 1), (thick / 2, -1)):
        net = np.array([at(hole, y), at(crown, y)])[:, ::-way]
        m.grid("stucco", net, np.broadcast_to((0., -way, 0), net.shape), net[..., [0, 2]], tint=PLASTER)
        m.quads("stucco", [at(q, y)[::way] for q in legs], tint=PLASTER)
    rim = [(half, low), (half, sill), *crown, (-half, sill), (-half, low)]
    m.grid("stucco", [at(rim, thick / 2), at(rim, -thick / 2)], tint=PALE)
    lining = [(-.26, sill), (.26, sill), *hole, (-.26, sill)]
    m.grid("stucco", [at(lining, -thick / 2), at(lining, thick / 2)], tint=PLASTER)


def guard(m):
    """What a man needs who sits here for twelve hours: a chair, a fan of keys, a cooler, a light, and two cameras that do his work."""
    lamps.spanish_lantern(m, (EAST + WEST) / 2, 0, CROWN - .02, .55, 1.3, tint=IRON)
    with m.along((WEST, HALF), (WEST, -HALF)):
        lamps.spanish_lantern(m, 10.45, 0, 2.75, .2, .8, bracket=.36, tint=IRON)
        fittings.meter(m, 2.28, 0, 1.5, 3.1, plain=True, head=False)
        box(m, "stone", (10.95, -.95, -.2), (12.15, -.1, .06), bevel=.015, hide="bf", tint=PALE)
        furniture_light.chair(m, 10.42, -.62, 0., 185, tint="white", kind="garden", pad="cream")
    for y in (-3.95, 3.95):
        with m.along((EAST, -HALF), (EAST, HALF)), m.at(HALF + y, 0, 0):
            camera(m, 0, 0, 3.75)
            lamps.spanish_lantern(m, np.sign(y) * .2, 0, 2.95, .25, 1., bracket=.42, tint=IRON)

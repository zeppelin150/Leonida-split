"""The wheelhouse of Doña Paciencia: varnished all over, windows that lean forward, a door that slides along its after wall and stands open. Inside a wooden wheel, a chart table, a bench
for whoever keeps the other one company, and oilskins on a hook.

Her after door is between x = -1.35 and -.35; one stands at the wheel at (0, 1.4).
"""
import numpy as np

from parts import cloth, furniture_light, gardens, lamps, marine, resort, rooftop
from shop import letters
from shop.mesh import unit
from shop.outline import grow
from shop.solids import box, lathe, plate, rod, tube

from . import yachts_form as form
from . import yachts_inside as inside
from . import yachts_slow_things as things
from .yachts_slow_house import INNER, OUTER, corners
from .yachts_slow_plan import BRASS, CABIN, CREAM, FLY, GREEN, OXIDE, ROOF, WOOD

F, THICK = FLY + .012, .07
SILL, HEAD = .9, 1.74                                             # of her windows, up the wall
LIGHTS = {1: (3, .1), 2: (1, .1), 3: (3, .08), 4: (1, .1), 5: (3, .1)}          # how many windows in each wall, and how far from its ends
DOOR = (.25, -.002, 1.25, 1.95)


def wheelhouse(m):
    cabin = np.array(CABIN)
    head = marine.house(m, cabin, FLY, ROOF - FLY, {2: -.14, 3: -.2, 4: -.14}, {k: None for k in range(6)}, WOOD, "gloss", edge=.02)
    for k in range(6):
        wall(m, k, cabin, head)
    inside.level(m, "teak", grow(cabin, -.03), F, tint="#d9b58a")
    inside.level(m, "gloss", grow(head, -.02), ROOF - .004, down=True, tint="#f3ecd8")
    door(m), steering(m), table(m), company(m), roof(m, head)


def wall(m, k, cabin, head):
    """One of her six walls, a thick board with its windows cut out of it, clear glass in them and a cream sash round each."""
    a, b = (np.array([*cabin[j % 6], FLY]) for j in (k, k + 1))
    d, c = (np.array([*head[j % 6], ROOF]) for j in (k, k + 1))
    way = unit(b - a)
    rise = unit(d - a - way * ((d - a) @ way))
    with m.facing(a, way, np.cross(rise, way)):
        p, q, r, s = (np.array([(v - a) @ way, (v - a) @ rise]) for v in (a, b, c, d))
        slim = np.array([.004 * (k in (0, 1, 5)), 0])            # or the end of one board would lie in the face of the next
        sashes = _sashes(k, p, q, r, s)
        plate(m, "gloss", [p - (0, .004) + slim, q - (0, .004) - slim, r - slim, s + slim], THICK, ([] if k else [corners(*DOOR)]) + sashes, tint=WOOD)
        for ring in sashes:
            marine.trim(m, "gloss", [(-.04, -.02), (.004, -.02), (.004, .012), (-.04, .012)], np.insert(ring, 1, 0, 1), closed=True, up=(0, -1, 0), sharp=30, tint=CREAM)
            inside.glass(m, [(x, .03, z) for x, z in ring], OUTER, INNER)
        if k:
            box(m, "gloss", (.03, -.03, SILL - .16), (q[0] - .03, 0, SILL - .1), .008, hide="f", tint=CREAM)
            box(m, "gloss", (.05, THICK, SILL - .05), (q[0] - .05, THICK + .03, SILL - .015), .006, hide="k", tint="#8f5730")


def _sashes(k, p, q, r, s):
    """The corners of the windows in wall k, which has the corners p, q, r, s. Their sides lean with the wall's own ends."""
    if k == 0:
        return [np.array(corners(2.36, SILL, 2.96, HEAD))]
    (count, edge), ends = LIGHTS[k], []
    for z in (SILL, HEAD):
        a, b = (lo[0] + (hi[0] - lo[0]) * z / hi[1] for lo, hi in ((p, s), (q, r)))
        wide = (b - a - 2 * edge + .09) / count
        ends.append([(a + edge + wide * j, a + edge + wide * (j + 1) - .09) for j in range(count)])
    return [np.array([(a, SILL), (b, SILL), (d, HEAD), (c, HEAD)]) for (a, b), (c, d) in zip(*ends)]


def door(m):
    """Her door, slid open along the after wall on a rail of brass: a panel below, a window above."""
    a, b = 1.3, 2.3
    with m.at(-1.6, -1.5, FLY):
        box(m, "brass", (.2, -.035, 1.975), (2.35, -.02, 2.0), 0, tint=BRASS), box(m, "gloss", (DOOR[0], -.01, -.01), (DOOR[2], THICK, .018), 0, hide="b", tint="#8f5730")
        for lo, hi in (((a, .03), (a + .09, 1.97)), ((b - .09, .03), (b, 1.97)), ((a + .09, 1.87), (b - .09, 1.97)), ((a + .09, .03), (b - .09, .15)), ((a + .09, .8), (b - .09, .9))):
            box(m, "gloss", (lo[0], -.06, lo[1]), (hi[0], -.022, hi[1]), .004, tint="#8f5730")
        box(m, "gloss", (a + .08, -.05, .14), (b - .08, -.03, .82), 0, tint=WOOD)
        inside.glass(m, [(x, -.045, z) for x, z in corners(a + .085, .895, b - .085, 1.875)], OUTER, INNER)
        box(m, "brass", (a + .03, -.085, 1.0), (a + .055, -.06, 1.25), .006, hide="f", tint=BRASS)


def steering(m):
    """The wheel and the panel behind it, a shelf as deep as the windows allow, and what lies on that."""
    inside.helm(m, 0, 2.05, F, 1.7, .8, .5, 2, "#8f5730", GREEN, rim="gloss", wheel="#7a4526")
    for a, b in ((-.8, -.02), (.02, .8)):
        box(m, "gloss", (a, 2.034, F + .08), (b, 2.05, F + .58), .006, tint=WOOD)
    for s in (-1, 1):
        box(m, "gloss", (min(s * .85, s * 1.52), 2.07, F), (max(s * .85, s * 1.52), 2.11, FLY + .9), .004, hide="b", tint=WOOD)
    shelf = [(-1.53, 2.06), (1.53, 2.06), (1.53, 2.3), (.96, 3.13), (-.96, 3.13), (-1.53, 2.3)]
    inside.level(m, "gloss", shelf, FLY + .902, tint="#7a4526")
    top = FLY + .902
    things.binoculars(m, 1.12, 2.3, top, 20), things.wireless(m, -1.1, 2.42, top, 145, .28)
    with m.at(1.02, 2.72, top):
        gardens.potted(m, "geranium", high=.13, wide=.13, plain=True)
    box(m, "smooth", (-.62, 2.6, F + .921), (-.38, 2.82, F + .95), .003, tint="#3d5b46"), box(m, "smooth", (-.6, 2.61, F + .951), (-.4, 2.8, F + .97), .003, tint="#c9b98f")
    resort.fruit_bowl(m, .5, 2.72, F + .921, "lemon", 3, .08)
    furniture_light.stool(m, 0, 1.28, F, .68, tint=GREEN, legs=WOOD, back=True)


def table(m):
    """The chart table along the starboard side: drawers, the chart of today, a lamp on an arm, rolls of other seas in a rack overhead."""
    a, b, front, high = -.95, 1.25, .95, .8
    box(m, "gloss", (front, a, F + .07), (1.53, b, F + high - .03), 0, hide="bt", tint=WOOD), box(m, "dark", (front + .04, a + .02, F), (1.5, b - .02, F + .07), 0, hide="bt")
    box(m, "gloss", (front - .03, a - .02, F + high - .03), (1.53, b + .02, F + high), .008, tint="#8a5a34")
    for i in range(3):
        for j in range(5):
            y, z = a + .03 + .724 * i, F + .1 + .135 * j
            box(m, "gloss", (front - .014, y, z), (front, y + .69, z + .12), .003, hide="r", tint="#9a6238"), box(m, "brass", (front - .03, y + .28, z + .055), (front - .014, y + .41, z + .068), 0, hide="r", tint=BRASS)
    things.chart(m, 1.24, .45, F + high, 90, .95, .5), things.mug(m, 1.05, -.3, F + high, "#c9503e", 60, "#3a2415")
    things.spectacles(m, 1.15, -.1, F + high, -70)
    for y in (-.75, .95):                                         # a rack of slats under the roof
        box(m, "gloss", (1.16, y - .02, ROOF - .13), (1.5, y + .02, ROOF - .005), 0, tint="#7a4526")
    with m.at(1.34, .1, ROOF - .1, turn=90):
        things.rolled(m, 0, 0, .012, 1.95, 4)
    with m.at(1.44, -.62, F + high):
        lathe(m, "brass", [(.06, 0), (.055, .018), (.012, .026), (0, .03)], seg=12, tint=BRASS), tube(m, "brass", [(0, 0, .02), (.01, 0, .3), (-.06, .04, .4), (-.15, .08, .38)], .007, 5, tint=BRASS)
        lathe(m, "gloss", [(.075, .27), (.03, .36), (0, .37)], -.17, .09, 0, 12, tint=GREEN), lathe(m, "led", [(0, .285), (.03, .295), (.03, .33)], -.17, .09, 0, 8, tint="#ffe2ad")


def company(m):
    """A bench to port with a cushion, an oilskin and its hat on their pegs, the licence and a clock; one lamp."""
    with m.along((-1.53, -.2), (-1.53, 1.75), F):
        box(m, "gloss", (0, -.42, 0), (1.95, 0, .36), .004, hide="bf", tint=WOOD)
        for k in range(3):
            box(m, "canvas", (.01 + .645 * k, -.43, .36), (.64 + .645 * k, -.01, .44), .03, hide="b", tint=OXIDE, vary=.03)
            box(m, "gloss", (.05 + .645 * k, -.432, .06), (.6 + .645 * k, -.42, .31), .003, hide="f", tint="#9a6238")
        cloth.cushion(m, .25, -.14, .47, .36, .36, .13, "plain", "#d9a93c", 0, 68, plain=True)
    with m.along((1.53, -1.43), (-1.53, -1.43), F):               # the after wall, seen from within: x runs to port
        things.dial(m, 1.72, 1.52, .09, ((120, .5), (200, .8)))
        box(m, "gloss", (.9, -.022, 1.68), (1.44, 0, 1.75), .005, hide="f", tint="#7a4526")
        for x in (1., 1.32):
            rod(m, "brass", (x, -.02, 1.71), (x, -.1, 1.735), .008, 6, tint=BRASS)
        things.oilskin(m, 1.32, -.085, 1.72)
        with m.at(1., -.045, 1.64, tip=76):                     # the sou'wester that goes with it, hung by its strap
            lathe(m, "canvas", [(.095, .005), (.15, -.035), (.155, -.03), (.097, .012), (.088, .07), (.045, .1), (0, .105)], seg=14, limit=60, tint="#d6a428")
        things.gallery(m, [(1.72, 1.16, .2, .26, things.boat)])
    lamps.downlights(m, ((0, .4, ROOF - .004),), .08, "gold")


def roof(m, head):
    """Cream canvas over boards; on it sun panels, a searchlight, a horn, the radar, and the boards of her side lights."""
    marine.roof(m, head, ROOF, .28, .22, .07, .06, CREAM, WOOD, "gloss", .7)
    top = ROOF + .12
    for x in (-.72, .72):
        with m.at(x, .2, top + .03, turn=90 if x < 0 else -90):
            rooftop.solar(m, 1, 1, tilt=8)
    lathe(m, "brass", [(.05, 0), (.03, .03), (.03, .14)], 0, 2.5, top, 8)
    with m.at(0, 2.4, top + .24, tip=-86):
        lathe(m, "brass", [(0, 0), (.09, .03), (.13, .22), (.11, .22), (0, .17)], seg=12, limit=50)
    marine.radar(m, 0, 1.55, top + .02, .9, 50), marine.whip(m, -1.3, -1.0, top - .03, 2.2, -5), marine.mast(m, 0, -.9, top - .02, 1.2, .025, .6, lamp=False)
    for s, kind in ((1, "green"), (-1, "red")):
        with m.along((s * 1.72, 1.2), (s * 1.72, 2.)) if s > 0 else m.along((s * 1.72, 2.), (s * 1.72, 1.2)):
            box(m, "gloss", (.1, -.05, 1.76 + FLY), (.7, .0, 1.99 + FLY), .006, tint="#2c5a46" if s > 0 else "#9c3026")
        form.light(m, s * 1.79, 1.6, FLY + 1.79, kind)

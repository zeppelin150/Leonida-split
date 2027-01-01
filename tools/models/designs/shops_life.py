"""Who lives over the arcades: what stands on the galleries, hangs over their rails and flies from their walls.

A look names one of these as its life. Galleries are drawn in world frame: x from -5 to 5, y from 5 at the wall to 6.83 at the rail, the boards at DECK.
"""
import numpy as np

from parts import gardens, props
from parts.cloth import washing
from parts.fittings import bulkhead
from shop.outline import circle
from shop.solids import beam, box, lathe, rod, tube

from .shops_goods import baskets, chair, flag, table, tinlamp
from .shops_shell import DECK, EAVE, FRONT, street
from .shops_wares import flask
from .shops_yard import banner, hatrow, loft, pigeon, suits

RAIL, FLOOR = FRONT - .12, DECK + .015


def aerial(m, x, y, z, h=2.1, turn=20.):
    """A television aerial on a pole clamped to a wall, which catches two channels. 80 triangles."""
    with m.at(x, y, z, turn=turn):
        rod(m, "steel", (0, 0, 0), (0, 0, h), .018, 5, tint="silver"), beam(m, "steel", (-.55, 0, h - .12), (.6, 0, h - .12), .02, .02, bevel=0, tint="silver")
        for k, p in enumerate((-.5, -.3, -.1, .15, .4)):
            beam(m, "steel", (p, -.42 + .05 * k, h - .1), (p, .42 - .05 * k, h - .1), .01, .01, bevel=0, end="none", tint="silver")
        for v in (.15, .6):
            beam(m, "iron", (-.09, 0, v), (.04, 0, v), .06, .03, bevel=0, tint="charcoal")


def hammock(m, a, b, low, wide=.52, tint="red", second="cream"):
    """A hammock slung from a to b (x, y, z), its middle at the height low. 230 triangles, furniture.hammock has 900."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, 9)
    share = .24 + .52 * t          # what lies between the cords
    line = a + (b - a) * share[:, None]
    line[:, 2] = low + (min(a[2], b[2]) - low) * (2 * abs(t - .5)) ** 2 * .42
    half = wide * np.sin(np.pi * (.12 + .76 * t)) ** .7
    side = np.array([b[1] - a[1], a[0] - b[0], 0]) / np.hypot(b[0] - a[0], b[1] - a[1])
    across = np.linspace(-1, 1, 6)
    net = np.array([[p + side * h * v + (0, 0, h * .55 * v * v) for v in across] for p, h in zip(line, half)])
    tones = np.array([tint, second])
    for k in range(5):
        strip = net[:, k:k + 2]
        m.grid("canvas", strip, tint=tones[k % 2]), m.grid("canvas", strip[:, ::-1] - (0, 0, .002), tint=tones[k % 2])
    for end, far in ((net[0], a), (net[-1], b)):
        for p in end[::2]:
            beam(m, "rope", p, far, .01, .01, bevel=0, cut=9., end="none")


def flags(m, look):
    """A house that flies the flag of the islands, and looks after its flowers."""
    with street(m):
        flag(m, "flag_sol", .8, .2, 5.6, 1.5)


def plaiters(m, look):
    """The plaiting is done up here, where there is wind: a chair, a heap of finished baskets, ferns that nobody has to water in summer."""
    chair(m, 1.52, 5.4, FLOOR, 14), baskets(m, .92, 5.32, FLOOR, 2, .2, "sand"), baskets(m, -4.35, 5.5, FLOOR, 2, .24)
    for x in (1.94, -1.94):
        gardens.hanging_basket(m, x, RAIL - .1, 6.5, "fern", .36, .3, plain=True)
    with m.at(4.4, 5.45, FLOOR):
        gardens.potted(m, "areca", plain=True)
    hatrow(m, .75, -4.5, RAIL, DECK + .97, 6), tinlamp(m, 1.5, 5.7, 6.1, .5)


def late(m, look):
    """The last guests went at four. Somebody is still asleep."""
    hammock(m, (-4.88, 5.95, 6.2), (-1.5, 5.75, 6.7), 4.62)
    table(m, 1.55, 5.95, FLOOR, things=False), chair(m, .98, 5.9, FLOOR, 78), chair(m, 2.1, 5.85, FLOOR, -104)
    for dx, dy in ((-.1, .05), (.08, -.1), (.12, .1)):
        flask(m, 1.53 + dx, 5.95 + dy, FLOOR + .74, .26)
    with m.at(4.45, 5.45, FLOOR):
        gardens.potted(m, "monstera", plain=True)
    gardens.hanging_basket(m, 1.94, RAIL - .1, 6.66, "fern", .36, .3, plain=True)
    banner(m, 5., 1.62, [("MARTES DE", "block", .15, -.14, "navy"), ("ZURDOS", "heavy", .27, -.38, "red"), ("left-handers half price", "block", .1, -.61, "navy")])


def salt(m, look):
    """This morning's suits, hung up to drip, and the chair of the one who watches the flags on the bar."""
    props.prop(m, "chair_plastic", -2.55, 5.5, FLOOR, turn=18, light=True), aerial(m, -5.09, -4.2, 6.15, 2.9)
    suits(m, (-2.5, RAIL - .14, 6.24), (-4.8, RAIL - .14, 6.24))
    with m.at(-4.45, 5.4, FLOOR):
        gardens.potted(m, "areca", plain=True)
    with street(m, look.back):
        bulkhead(m, 7.5, 0, 5.95, cage=False, age=.5)


def lodgers(m, look):
    """The one bay that is still open belongs to whoever has washing."""
    washing(m, (-2.62, 6.15, 6.3), (-4.78, 6.15, 6.3), .08, ("shirt", "towel", "shorts", "shirt"), 1.)
    props.prop(m, "chair_plastic", -4.3, 5.55, FLOOR, turn=-30, light=True), props.prop(m, "bucket", -2.9, 5.5, FLOOR, light=True)


def parasol(m, x, y, z, r=1.1, high=2.15, tint="red", second="white"):
    """An umbrella that came home from the beach. 110 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 45), tip=5, lean=m.rnd(-5, 5)):
        rod(m, "steel", (0, 0, 0), (0, 0, high + .08), .018, 6, tint="white"), box(m, "cinder", (-.2, -.2, -.02), (.2, .2, .17), bevel=.01, hide="b")
        hem = circle(r, 8)
        for s, top, way in ((r, high, 1), (r - .01, high - .008, -1)):          # the cloth from above, and a finger's breadth under it from below; they meet at the hem
            ring = circle(s, 8)
            for k, (a, b, c, d) in enumerate(zip(ring, np.roll(ring, -1, 0), np.roll(hem, -1, 0), hem)):
                cloth = dict(tint=second if k % 2 else tint)
                m.put("canvas", [(*a, top - .42), (*b, top - .42), (0, 0, top)][::way], [(0, 1, 2)], **cloth)
                m.quads("canvas", [[(*d, high - .57), (*c, high - .57), (*b, top - .42), (*a, top - .42)][::way]], **cloth)


def tinaco(m, x, y, z, r=.52, h=1.06, stand=.4):
    """A black tank for the days without water, on blocks. 290 triangles, rooftop.tank has 900."""
    for s in (-.3, .3):
        box(m, "cinder", (x + s - .1, y - .44, z), (x + s + .1, y + .44, z + stand), bevel=.008, hide="b")
    box(m, "dock", (x - .5, y - .5, z + stand), (x + .5, y + .5, z + stand + .05), bevel=0, hide="b")
    ribs = [(r * (1.03 if k % 2 else .98), .02 + .125 * k) for k in range(7)]
    lathe(m, "plastic", [*ribs, (r * .56, h - .06), (r * .34, h - .03), (r * .34, h + .02), (0, h + .04)], x, y, z + stand + .05, 12, limit=32, tint="charcoal")
    tube(m, "steel", [(x - r * .8, y + .2, z + stand + .12), (x - r - .16, y + .2, z + stand + .12), (x - r - .16, y + .2, z + .03), (x - r - .16, y + 1.6, z + .03)], .018, 5, tint="silver")


def sundays(m, z=EAVE + .02):
    """What a roof is for, before the room that somebody began on it: shade, a table that was a drum for cable, water, and racing pigeons."""
    parasol(m, 2.9, -1., z), chair(m, 2.1, -1.25, z, 70, "varnish"), chair(m, 3.75, -.75, z, -110, "varnish")
    lathe(m, "dock", [(.42, .42), (.42, .5), (0, .5)], 2.92, -.98, z, 10, limit=40), lathe(m, "dock", [(.2, .04), (.2, .42), (.42, .42)], 2.92, -.98, z, 10, limit=40), lathe(m, "dock", [(.42, 0), (.42, .06), (.2, .06)], 2.92, -.98, z, 10, limit=40)
    for dx in (-.14, .1):
        flask(m, 2.9 + dx, -.95 - dx * .6, z + .5, .26)
    tinaco(m, .2, -5.6, z)
    loft(m, -3.3, 3.4, z, 196.)
    for x, way, tint in ((-2.5, 160, "white"), (-2.75, 200, "#8f98a3"), (-3.3, 175, "#b9bdc2")):          # and where they prefer to sit
        pigeon(m, x, FRONT + .13, EAVE + .79, way, tint)
    with m.at(-3.9, 5.6, z):
        gardens.potted(m, "aloe", plain=True)


def sisters(m, look):
    """A pot of something that flowers at each of the doors."""
    for x, plant in ((3.62, "geranium"), (.55, "periwinkle"), (-2.6, "geranium")):
        with m.at(x, FRONT + .33, DECK + .17, size=.8):
            gardens.potted(m, plant, "clay", plain=True)


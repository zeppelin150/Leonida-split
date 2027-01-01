"""The yard beside the Armory, where the painters have their trestles, somebody welds fish, and the company's gun points at the bakery across the street."""
import numpy as np

from parts import fences, furniture_light, gardens, household_more, lamps, masonry, plants_more, planting, props, signs, street, wheels
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .lm_churches_wreck_tower import boards
from .lm_churches_wreck_yard import SHELL

LEFT, RIGHT, WALL = 9.9, -9.95, 3.6
PAINTS = ("#c4362f", "#2f6f9f", "#e0b23a", "#f0ece0", "#3f8a5c", "#d9743a", "#7a4f8f")
# The yard lies between the building's side at 3.6 and the lot's edge.


def yard(m):
    floor(m, "concrete", [(RIGHT, 13.1), (LEFT, 13.1), (LEFT, 16.4), (RIGHT, 16.4)], .04, cut=1.7, tint="#b9b2a3")
    floor(m, "lawn", [(WALL, -14.6), (LEFT, -14.6), (LEFT, 13.1), (WALL, 13.1)], .03, cut=2.4, tint="#dfe0c4")
    floor(m, "sand", [(RIGHT, -14.9), (WALL, -14.9), (WALL, -13.3), (RIGHT, -13.3)], .032, cut=2.4, tint=SHELL)
    floor(m, "sand", [(RIGHT, -13.3), (-9.35, -13.3), (-9.35, 13.1), (RIGHT, 13.1)], .03, cut=2.4, tint=SHELL)
    fence(m)
    gun(m)
    marker(m)
    painters(m)
    fish(m)
    green(m)
    back(m)


def fence(m):
    fences.pickets(m, [(LEFT, -14.3), (LEFT, 12.9), (7.35, 12.9)], style="gothic", high=1.05, plain=True, poor=.03)
    fences.pickets(m, [(6.05, 12.9), (3.72, 12.9)], style="gothic", high=1.05, plain=True)
    fences.gate(m, 6.7, 12.9, .03, turn=180, style="gothic", ajar=62, plain=True)
    masonry.crazy(m, (6.2, 3.2, 7.2, 13.1), .05, .46, plain=True)


def gun(m):
    """Cast in 1861 for somebody else's war."""
    box(m, "concrete", (4.35, 14.0, -.2), (6.15, 16.1, .2), bevel=.02, hide="b", tint="#a9a294")
    props.prop(m, "cannon", 5.25, 15.0, .2, turn=0)
    for x in (4.5, 5.99):
        for k in range(3):
            lathe(m, "iron", [(.075 * np.sin(t), -.075 * np.cos(t)) for t in np.linspace(0, np.pi, 6)], x, 14.25 + .16 * k, .275, 9, tint="#2c2a29")


def marker(m):
    """A cast plate on a post, as the state puts them up, and for once nearly true."""
    with m.at(1.9, 15.9, 0, turn=176):
        tube(m, "steel", [(0, .02, -.4), (0, .02, 1.25)], .045, 8, tint="#4d5a4c")
        shape = [(-.55, 0), (.55, 0), (.55, .92), (.3, .98), *((.2 * np.cos(t), 1.0 + .17 * np.sin(t)) for t in np.linspace(.1, np.pi - .1, 6)), (-.3, .98), (-.55, .92)]
        with m.at(0, 0, 1.2):
            lines = [("THE ARMORY", .85, .11), ("BUILT 1903 FOR THE RIFLES,", .7, .055), ("WHO WERE NEVER CALLED UPON", .6, .055), ("AND MADE NO COMPLAINT.", .5, .055), ("SINCE 1978 HELD BY PAINTERS,", .34, .055),
                     ("WHO HAVE NOT SURRENDERED IT.", .24, .055)]
            signs.lettered(m, [(t, "slab" if k == 0 else "roman", "gold" if k == 0 else "cream", 0, z, .98, h) for k, (t, z, h) in enumerate(lines)], shape=shape, tint="#2f4a3a", rim="gold", thick=.04, back=True)


def painters(m):
    """Trestles, a door for a table, tins, and pictures put out to dry."""
    household_more.sawhorses(m, 5.3, 6.4, .03, turn=84, planks=3, saw=False)
    for k in range(7):
        x, y = 5.3 + m.rnd(-.28, .28), 6.4 + m.rnd(-.85, .85)
        tint = PAINTS[k]
        lathe(m, "steel", [(.055, 0), (.055, .13), (.049, .13), (.049, .117)], x, y, .84, 9, tint="#c9c9c4"), lathe(m, "gloss", [(.05, .118), (0, .12)], x, y, .84, 9, tint=tint)
        run = [(x - .012, y - .056, .87), (x + .016, y - .056, .87), (x + .012, y - .056, .96), (x - .016, y - .056, .96)]
        m.quads("gloss", [run, [(p, q + .0012, z) for p, q, z in run[::-1]]], tint=tint)          # paint that ran down the tin
    for x, y, turn, kind in ((4.6, 8.6, 205, 3), (8.2, 7.4, 120, 2)):
        with m.at(x, y, .03, turn=turn):
            _easel(m, kind)
    CHAIRS = ((5.95, 5.3, 200), (4.4, 7.3, 80))
    for x, y, turn in CHAIRS:
        furniture_light.chair(m, x, y, .03, turn, "#4f7f86", "slats")
    lamps.string_lights(m, [(3.62, 10.4, 3.6), (9.7, 8.2, 3.1), (3.62, 3.9, 3.6)], .5, .7, plain=True)
    beam(m, "bare", (9.75, 8.2, -.3), (9.75, 8.2, 3.2), .1, .1)
    for k, (w, h) in enumerate(((1.1, 1.5), (.9, 1.2), (1.3, .9))):                         # finished canvases against the wall
        with m.at(WALL + .24 + .07 * k, 4.3 + .25 * k, .06, turn=90, tip=-7):
            _canvas(m, w, h, k)


def _easel(m, kind):
    for x in (-.32, .32):
        beam(m, "varnish", (x, 0, 0), (x * .25, .28, 1.75), .04, .03, bevel=0, tint="#b08a5c")
    beam(m, "varnish", (0, .75, 0), (0, .3, 1.6), .04, .03, bevel=0, tint="#b08a5c"), beam(m, "varnish", (-.38, .08, .78), (.38, .08, .78), .07, .04, bevel=0, tint="#b08a5c")
    with m.at(0, .07, .8, tip=-9):
        _canvas(m, .8, .62, kind)


def _canvas(m, w, h, kind):
    """A stretched canvas: sky, sea, land, sun, and one of the three things that sell."""
    sky, sea, land, sun = (("#e9a65c", "#3d7f94", "#d9c48c", "#c4362f"), ("#8fc3d6", "#2d6a8c", "#e6d8a8", "#f2d35a"), ("#40365f", "#1f2c4a", "#6f5a4a", "#f0e6c8"), ("#f0c9a0", "#4f9a94", "#c9a86a", "#e0603a"))[kind]
    box(m, "canvas", (-w / 2, -.025, 0), (w / 2, 0, h), bevel=0, tint="#ece6d6")
    strip = lambda a, b, tint, y: m.quads("paint", [[(-w / 2 + .01, y, a * h), (w / 2 - .01, y, a * h), (w / 2 - .01, y, b * h), (-w / 2 + .01, y, b * h)]], tint=tint)
    strip(.42, .99, sky, -.028), strip(.2, .42, sea, -.028), strip(.01, .2, land, -.028)
    disc = [(w * (.18 + .0) + .09 * w * np.cos(t), -.031, h * .66 + .09 * w * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 13)[:-1]]
    m.put("paint", disc, [(0, k, k + 1) for k in range(1, 11)], tint=sun)
    (_palm, _sloop, _light, _palm)[kind](m, w, h)


def _sloop(m, w, h):
    """A white sail on the sea, a little too large for its boat."""
    m.put("paint", [(x * w, -.033, z * h) for x, z in ((-.32, .3), (.02, .3), (-.13, .78), (-.15, .3), (-.36, .36), (-.17, .7))], [(0, 1, 2), (3, 5, 4)], tint="#f4efe2")
    m.quads("paint", [[(x * w, -.034, z * h) for x, z in ((-.3, .22), (.0, .22), (.08, .29), (-.37, .29))]], tint="#8c3b2c")


def _light(m, w, h):
    """The lighthouse, leaning, and the keeper's house beside it."""
    for k, (x0, x1, z0, z1, tint) in enumerate(((-.24, -.1, .12, .74, "#efe9da"), (-.25, -.09, .74, .77, "#2c2724"), (-.22, -.12, .77, .84, "#f2d35a"), (-.1, .14, .12, .27, "#c97a5a"))):
        m.quads("paint", [[(x * w, -.033 - .001 * k, z * h) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]], tint=tint)
    m.put("paint", [(x * w, -.036, z * h) for x, z in ((-.24, .84), (-.1, .84), (-.17, .92), (-.13, .27), (.17, .27), (.02, .36))], [(0, 1, 2), (3, 4, 5)], tint="#8c3b2c")


def _palm(m, w, h):
    """Either a palm or a feather duster."""
    x = -.2 * w
    m.quads("paint", [[(x - .02 * w, -.031, .12 * h), (x + .02 * w, -.031, .12 * h), (x + .07 * w, -.031, .7 * h), (x + .04 * w, -.031, .7 * h)]], tint="#5a4030")
    for t in np.radians((15, 60, 110, 155, 200, 335)):
        a = np.array([x + .055 * w, -.033, .7 * h])
        d, n = np.array([np.cos(t), 0, np.sin(t)]), np.array([-np.sin(t), 0, np.cos(t)])
        m.quads("paint", [[a, a + d * .12 * w - n * .03 * w, a + d * .24 * w - (0, 0, .05 * h), a + d * .12 * w + n * .03 * w]], tint="#2f6b4a")


def fish(m):
    """Three tarpon welded from the hoods of cars, swimming round nothing on bent pipes."""
    box(m, "concrete", (7.7, .9, -.2), (9.1, 2.3, .22), bevel=.02, hide="b", tint="#a9a294")
    body = [(-.95, .02), (-.7, .17), (-.25, .29), (.1, .3), (.45, .2), (.72, .08), (1.12, .36), (.98, 0), (1.1, -.34), (.72, -.07), (.4, -.17), (.05, -.27), (-.35, -.26), (-.78, -.13)]
    for k, (turn, z, paint) in enumerate(((20, 1.5, "#9fb7bd"), (145, 2.1, "#c9743a"), (262, 2.65, "#4f8a94"))):
        with m.at(8.4, 1.6, 0, turn=turn):
            tube(m, "rust", [(0, 0, .2), (.06, .1, z * .6), (0, .42, z)], .03, 6, tint="#a06a4a")
            with m.at(0, .45, z, lean=-12 + 8 * k):
                plate(m, "steel", body, .03, tint=paint)
                plate(m, "steel", [(-.08, .24), (.22, .24), (.3, .5), (.05, .38)], .02, y=.005, tint=paint)
                for v in np.linspace(-.35, .5, 5):
                    rod(m, "iron", (v, -.008, -.18 * (1 - abs(v))), (v + .06, -.008, .2 * (1 - abs(v))), .012, 5, tint="#4a4038")
                for y, way in ((0, 90), (.03, -90)):                                                     # an eye on either side: a hub cap each
                    with m.at(-.7, y, .04, tip=way):
                        lathe(m, "chrome", [(.055, 0), (.05, .02), (.02, .026), (0, .018)], seg=9)


def green(m):
    plants_more.tree(m, "gumbo", 6.4, 5.6, x=6.9, y=-4.6, clear=2.8)
    plants_more.cabbage(m, 5.4, x=8.9, y=-10.4)
    planting.thicket(m, [(WALL + .2, 10.3), (WALL + 1.9, 10.3), (WALL + 1.9, 12.4), (WALL + .2, 12.4)], "yard", 1.7, back=(3,), plain=True)
    with m.at(8.9, 11.6, .03):
        gardens.spiky(m, "agave", 1.5)
    with m.at(4.5, -8.6, .03):
        plants_more.shrub(m, "croton", 1.1, 1.3, plain=True)
    furniture_light.bench(m, 9.2, 4.6, .03, 1.5, turn=90, tint="#4f7f86")
    for x, tint in ((-8.6, "#3d7f94"), (-6.9, "#c4362f")):
        wheels.bicycle(m, x, 14.2, .04, turn=m.rnd(-4, 4), tint=tint, plain=True)
    props.prop(m, "bin", -5.5, 14.4, .04, light=True)


def back(m):
    for k, x in enumerate((-8.7, -8.0)):
        street.wheelie_bin(m, x, -13.95, .03, turn=180 + 7 * k, ajar=20 * k)
    with m.at(-2.2, -14.0, .03):
        props.prop(m, "crate_wood", light=True)
    boards(m, -5.0, -14.55, -.6, -13.42, .5, "#c6bba6")
    box(m, "dock", (-4.96, -14.5, -.3), (-.64, -13.45, .455), bevel=.012, hide="bt", tint="#a89c86")
    furniture_light.chair(m, -1.3, -13.9, .5, 165, "#c4362f", "slats")                         # where one smokes between two coats
    lathe(m, "steel", [(.055, 0), (.055, .13), (.049, .13), (.049, .02)], -1.75, -14.1, .5, 9, tint="#c9c9c4")
    for k, (w, h) in enumerate(((1.0, 1.2), (1.3, 1.0))):                                      # pictures nobody bought, waiting for a van
        with m.at(-.75 + .95 * k, -13.68 - .06 * k, .5 - .47 * k, turn=3 * k, tip=-8):
            _canvas(m, w, h, 1 - k)
    for n in range(26):                                                                        # the dock has been every colour at least once
        x, y, r = m.rnd(-4.8, -1), m.rnd(-14.4, -13.6), m.rnd(.012, .05)
        m.put("gloss", [(x + r * np.cos(t), y + r * np.sin(t) * 1.2, .504 + .0008 * n) for t in np.linspace(0, 2 * np.pi, 8)[:-1]], [(0, k, k + 1) for k in range(1, 6)], tint=m.pick(PAINTS))
    box(m, "dock", (-5.9, -14.4, -.3), (-5.0, -13.6, .26), bevel=.012, hide="b", tint="#c6bba6")

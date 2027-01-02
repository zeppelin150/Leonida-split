"""What stands round the engines of a boat the player looks after: strainers, fuel filters, batteries, an inverter, a generator, a fire bottle, a panel, and the quiet walls.

Things on a wall are drawn in a wall's own frame, as elsewhere: x along it, z up, the room is at -y. As with engines.py nothing is drawn in the boat at rest unless plain=True
asks for it, and what the player looks after is told to the rig and returned.
"""
import numpy as np

from shop.outline import circle, rounded
from shop.solids import box, lathe, rod, tube

from . import helm_pages as pages
from .engines import BLACK, BRONZE, CAST, ORANGE, STEEL, YELLOW, hose, service
from .helms import screen
from .marine import bent, pod, slab


def _drawn(m, plain):
    return m.live or bool(plain)


def _face(m, x, z, y=0.):
    """A frame on a wall with x to the right, y up and z out of it, for flat drawings."""
    return m.facing((x, y, z), (1, 0, 0), (0, 0, 1))


def strainer(m, x=0., z=.5, side="", plain=None, pipe=True):
    """The sea strainer on a wall: a glass jar between two bronze ends, the basket in it, a big wing nut on top, hoses from below. 1,500 triangles. Service: strainer."""
    with m.at(x, -.13, z):
        if _drawn(m, plain):
            seg = 10 if plain else 24
            box(m, "satin", (-.05, .05, .02), (.05, .13, .24), .008, tint=BLACK)
            lathe(m, "chrome", [(0, -.05), (.04, -.05), (.05, -.03), (.085, -.02), (.085, .02), (.07, .025), (0, .025)], seg=seg, tint=BRONZE), lathe(m, "chrome", [(0, .235), (.07, .235), (.085, .24), (.085, .275), (.06, .29), (0, .29)], seg=seg, tint=BRONZE)
            lathe(m, "chrome", [(.045, .025), (.045, .235)], seg=seg, tint="#8d8f88"), lathe(m, "glass", [(.072, .02), (.072, .24)], seg=seg, tint="#b9d2cf", fade=.22)
            for k in range(4):
                a = np.pi / 4 + np.pi / 2 * k
                rod(m, "chrome", (.08 * np.cos(a), .08 * np.sin(a), 0), (.08 * np.cos(a), .08 * np.sin(a), .29), .005, 6, tint=STEEL)
            lathe(m, "chrome", [(.018, .28), (.018, .31), (.01, .315), (0, .315)], seg=12, tint=BRONZE), box(m, "chrome", (-.05, -.006, .3), (.05, .006, .325), .004, tint=BRONZE)
            if pipe and not plain:
                hose(m, [(-.08, 0, 0), (-.16, 0, 0), (-.16, .02, -z + .02)], .026, seg=10), hose(m, [(.08, 0, 0), (.15, 0, .02), (.17, 0, .2), (.3, .02, .22), (.3, .14, .22)], .026, seg=10)
        return service(m, [("strainer", (0, -.09, .15), "sea strainer")], side)


def fuel_filters(m, x=0., z=.5, count=2, side="", plain=None):
    """Fuel filters with clear bowls on a wall, blue, with a tap between them. 900 triangles each. Service: water_trap."""
    with m.at(x, -.1, z):
        if _drawn(m, plain):
            box(m, "satin", (-.1 * count, .07, .1), (.1 * count, .1, .26), .006, tint=CAST)
            for k in range(count):
                u, seg = (k - (count - 1) / 2) * .18, 8 if plain else 20
                box(m, "satin", (u - .03, -.03, .22), (u + .03, .08, .26), .006, tint="#dfe0dc")
                lathe(m, "satin", [(.055, .06), (.058, .065), (.058, .215), (.064, .22), (.064, .245), (.05, .262), (0, .262)], u, 0, seg=seg, tint="#2f66ab"), lathe(m, "chrome", [(.01, .26), (.01, .275), (.024, .28), (.024, .292), (0, .292)], u, 0, seg=seg, tint=STEEL)
                lathe(m, "glass", [(0, -.01), (.03, -.005), (.05, .02), (.053, .06)], u, 0, seg=seg, tint="#d9c27a", fade=.45), lathe(m, "chrome", [(0, -.035), (.008, -.035), (.008, -.005)], u, 0, seg=6, tint=BRONZE)
            if count > 1 and not plain:
                hose(m, [(-.08, 0, .235), (0, -.03, .24), (.08, 0, .235)], .009, seg=8), box(m, "satin", (-.012, -.07, .228), (.012, -.03, .252), .004, tint="red")
        return service(m, [("water_trap", (0, -.07, .05), "fuel water trap")], side)


def battery_bank(m, x=0., z=.1, cols=3, rows=2, label="Battery bank", plain=None):
    """A bank of lithium batteries in a steel rack before a wall, .3 m wide and .27 high each, .42 deep, with orange cables and lights. 400 triangles each. Service: battery."""
    w, h, d = .3, .27, .42
    wide = cols * w + .08
    with m.at(x, 0, z):
        if _drawn(m, plain):
            for u in (-wide / 2, wide / 2 - .03):
                for v in (-d - .01, -.04):
                    box(m, "satin", (u, v, -z), (u + .03, v + .03, rows * h + .05), .003, hide="b", tint=STEEL)
            for r in range(rows + 1):
                box(m, "satin", (-wide / 2, -d - .01, r * h), (wide / 2, -.01, r * h + .018), .003, tint=STEEL)
            for c in range(cols):
                for r in range(rows):
                    with m.at((c - (cols - 1) / 2) * w, -d + .01, r * h + .018):
                        _battery(m, w - .02, h - .035, d - .05, plain)
            if not plain:
                _leads(m, [(c - (cols - 1) / 2) * w for c in range(cols)], h, rows, -d + .01)
        return service(m, [("battery", (0, -d, rows * h * .6), label)])


def _leads(m, across, h, rows, y):
    """The thick cables before a bank: from each battery to the one over it, and from the topmost up and into the wall."""
    for x in across:
        for s, tint in ((-.05, ORANGE), (.05, BLACK)):
            z = [r * h + .018 + (h - .035) * .4 for r in range(rows)]
            for low, top in zip(z, z[1:]):
                tube(m, "satin", bent([(x + s, y - .03, low), (x + s, y - .07, low), (x + s, y - .07, top), (x + s, y - .03, top)], .04, 4), .011, 8, tint=tint)
            tube(m, "satin", bent([(x + s, y - .03, z[-1]), (x + s, y - .055, z[-1]), (x + s, y - .055, rows * h + .07), (x + s, 0, rows * h + .12)], .05, 4), .011, 8, tint=tint)


def _battery(m, w, h, d, plain):
    box(m, "satin", (-w / 2, 0, 0), (w / 2, d, h), .01, hide="b", tint="#2c3134")
    if plain:
        return
    with _face(m, 0, h / 2):
        slab(m, "satin", rounded(w * .9, h * .82, .012, 3), .006, .008, .002, under=False, tint="#3a4145")
        pages.area(m, rounded(.07, .035, .004, 2, -.07, .055), .0072, "satin", YELLOW), pages.area(m, [(-.083, .044), (-.057, .044), (-.07, .067)], .0079, "satin", BLACK)
        for k in range(5):
            pages.area(m, rounded(.014, .005, .002, 2, .03 + .019 * k, .055), .0072, tint=pages.GREEN if k < 4 else "#16321f")
    for s, tint in ((-.05, ORANGE), (.05, BLACK)):
        rod(m, "satin", (s, 0, h * .4), (s, -.035, h * .4), .018, 10, tint=tint)
    tube(m, "satin", bent([(-.1, -.005, h * .22), (-.1, -.03, h * .2), (.1, -.03, h * .2), (.1, -.005, h * .22)], .02), .006, 6, tint=BLACK)


def inverter(m, x=0., z=.6, name="INVERTER", plain=None):
    """A charger and inverter on a wall, .36 by .46, with its cooling fins, a small display and its cables. 900 triangles. Service: inverter."""
    with m.at(x, 0, z):
        if _drawn(m, plain):
            box(m, "satin", (-.18, -.14, 0), (.18, 0, .46), .016, hide="f", tint="#e2e2dd")
            for s in (-1, 1) if not plain else ():
                for k in range(9):
                    box(m, "satin", (s * .19 - .012, -.125 + .0135 * k, .04), (s * .19 + .012, -.12 + .0135 * k, .42), 0, tint=CAST)
            with _face(m, 0, .3, -.14):
                slab(m, "satin", rounded(.26, .16, .012, 3), .004, .005, .0015, under=False, tint=BLACK), pages.area(m, rounded(.1, .06, .004, 2, -.05, .02), .005, tint="#0d2a38")
                if not plain:
                    pages.words(m, name, 0, -.052, .014, .005, STEEL, "satin"), pages.words(m, "98%", -.05, .02, .026, .006, pages.LIT)
                    for k in range(3):
                        pages.area(m, circle(.006, 10, .045 + .025 * k, .02), .005, tint=(pages.GREEN, pages.GREEN, "#3a2a12")[k])
            for k, tint in enumerate((ORANGE, ORANGE, BLACK, BLACK)) if not plain else ():
                u = -.1 + .066 * k
                lathe(m, "satin", [(.016, -.02), (.018, 0)], u, -.07, seg=10, tint=BLACK), tube(m, "satin", bent([(u, -.07, -.01), (u, -.07, -.12), (u + .02, -.03, -.3)], .06), .011, 7, tint=tint)
        return service(m, [("inverter", (0, -.14, .3), "inverter")])


def generator(m, x=0., y=0., z=0., turn=0., name="GENERATOR 9 KW", plain=None):
    """A generator in its sound-proofed box, 1.0 by .6 and .64 high, its front with the panel to -y. 1,600 triangles. Service: generator."""
    with m.at(x, y, z, turn=turn):
        if _drawn(m, plain):
            box(m, "satin", (-.46, -.26, 0), (.46, .26, .05), .006, hide="b", tint=BLACK), slab(m, "satin", rounded(1., .6, .05, 1 if plain else 5), .64, .59, .03, tint="#e4e4df")
            for u in (-.34, .34) if not plain else ():
                box(m, "satin", (u - .002, -.302, .09), (u + .002, -.29, .56), 0, tint=BLACK)
                for v in (.2, .48):
                    box(m, "chrome", (u - .03, -.315, v), (u + .03, -.298, v + .05), .004, tint=STEEL)
            with _face(m, -.16, .44, -.3):
                slab(m, "satin", rounded(.26, .15, .012, 3), .005, .006, .002, under=False, tint=BLACK), pages.area(m, rounded(.1, .06, .004, 2, -.05, .02), .006, tint="#14343f")
                if not plain:
                    pages.words(m, "230 V", -.05, .03, .016, .0068, pages.LIT), pages.words(m, "50.0 HZ", -.05, .007, .01, .0068, pages.GREEN)
                    lathe(m, "satin", [(.014, .005), (.014, .012), (0, .012)], .05, .02, seg=16, tint="#1f8a48"), lathe(m, "satin", [(.014, .005), (.014, .012), (0, .012)], .09, .02, seg=16, tint="#b3261a"), pages.words(m, name, 0, -.045, .013, .006, STEEL, "satin")
            if not plain:
                for k in range(8):
                    box(m, "satin", (.06, -.306, .12 + .018 * k), (.3, -.296, .127 + .018 * k), .001, tint=BLACK)
                hose(m, [(.5, .1, .2), (.6, .1, .2), (.66, .16, .04)], .03, seg=10)
        return service(m, [("generator", (-.16, -.3, .44), "generator")])


def fire_bottle(m, x=0., z=.9, plain=None):
    """The automatic fire bottle, lying in two clips on a wall. 900 triangles. Service: fire_bottle."""
    with m.at(x, -.1, z):
        if _drawn(m, plain):
            with m.at(-.22, 0, 0, lean=90):
                lathe(m, "satin", [(0, 0), (.04, .004), (.07, .03), (.075, .06), (.075, .34), (.065, .385), (.03, .41), (.022, .42)], seg=10 if plain else 24, limit=50, tint="#b3201a")
                lathe(m, "chrome", [(.022, .415), (.022, .45), (.03, .452), (.03, .475), (0, .475)], seg=14, tint=BRONZE), lathe(m, "satin", [(.0765, .13), (.0765, .25)], seg=24, tint="#e8e6de")
            for u in (-.12, .1):
                q = np.column_stack([np.full(13, u), .079 * np.cos(np.linspace(0, 2 * np.pi, 13)), .079 * np.sin(np.linspace(0, 2 * np.pi, 13))])
                tube(m, "chrome", q, .006, 5, end="none", tint=STEEL), box(m, "chrome", (u - .015, .07, -.03), (u + .015, .1, .03), .002, tint=STEEL)
            lathe(m, "chrome", [(.02, .01), (.02, .03), (0, .03)], .245, 0, seg=14, tint=STEEL), lathe(m, "smooth", [(.017, .0305), (0, .0305)], .245, 0, seg=14, tint="#e9ece4")
        return service(m, [("fire_bottle", (0, -.07, 0), "fire bottle")])


def panel(m, x=0., z=1., side="", plain=None, name=None):
    """An engine's own panel on a wall, .3 by .2: a small screen, start, stop and a red button for trouble. 900 triangles. Service: panel. name: of the screen's part, if it is to be one."""
    with _face(m, x, z):
        if _drawn(m, plain):
            slab(m, "satin", rounded(.32, .2, .014, 1 if plain else 4), .035, .035, .006, under=False, tint="#2a2e31")
            with m.at(-.06, .015, .035):
                if name and not plain:
                    screen(m, name, .155, .09, "engine", "Engine panel", plain=False, keys=False, side=side)
                else:
                    pages.area(m, rounded(.16, .095, .005, 2), .0008, tint="#0a1a22")
            for v, tint in ((.045, "#1f8a48"), (0, "#b3261a")):
                lathe(m, "chrome", [(.016, .034), (.016, .039), (.013, .04)], .08, v, seg=16, tint=STEEL), lathe(m, "satin", [(.0125, .036), (.0125, .043), (0, .043)], .08, v, seg=16, tint=tint)
            lathe(m, "satin", [(.03, .0352), (0, .0352)], .08, -.055, seg=20, tint=YELLOW), lathe(m, "satin", [(.012, .035), (.012, .048), (.022, .05), (.024, .058), (.018, .064), (0, .065)], .08, -.055, seg=20, tint="#c0281a")
            if not plain and side:
                pages.words(m, side.upper(), -.06, -.07, .012, .0357, "#a9b2b4")
        return service(m, [("panel", (-.06, 0, .05), "panel")], side)


# the room itself ----------------------------------------------------------------------------------------------

def quiet(m, x0, x1, z0, z1, y=0., size=.55, tint="#b4b8b8", plain=None):
    """A sound-proofed wall in its own frame: silvery panels size wide with pressed edges, tape over their joints and round clips. 60 triangles a panel, plain 2 a wall.
    Draws in the boat at rest too, as two triangles."""
    if not m.live if plain is None else plain:
        m.quads("satin", [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], tint=tint)
        return
    cols, rows = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size))
    u, v = np.linspace(x0, x1, cols + 1), np.linspace(z0, z1, rows + 1)
    for a, b in zip(u, u[1:]):
        for c, d in zip(v, v[1:]):
            out = np.array([(a, y, c), (b, y, c), (b, y, d), (a, y, d)])
            inner = np.array([(a + .03, y - .018, c + .03), (b - .03, y - .018, c + .03), (b - .03, y - .018, d - .03), (a + .03, y - .018, d - .03)])
            m.quads("satin", [inner, *([out[k], out[(k + 1) % 4], inner[(k + 1) % 4], inner[k]] for k in range(4))], tint=tint)
            for s, t in ((a + .07, c + .07), (b - .07, c + .07), (b - .07, d - .07), (a + .07, d - .07)):
                with _face(m, s, t, y - .018):
                    lathe(m, "satin", [(.018, 0), (.015, .003), (0, .004)], seg=8, tint=BLACK)


def work_lamp(m, x=0., y=0., z=1.3, wide=.5, plain=None):
    """A lamp under the deck of an engine room, along x, and the cabin light that goes with it in the rig. 60 triangles."""
    box(m, "satin", (x - wide / 2, y - .035, z - .03), (x + wide / 2, y + .035, z), .008, hide="t", tint="#dfe0dc")
    m.quads("lamp", [[(x - wide / 2 + .02, y - .022, z - .0312), (x - wide / 2 + .02, y + .022, z - .0312), (x + wide / 2 - .02, y + .022, z - .0312), (x + wide / 2 - .02, y - .022, z - .0312)]], tint="#f4f6f2")
    m.rig(lights=[dict(what="cabin", at=(x, y, z - .08), tint="#f4f0e2")])


def bilge_pump(m, x=0., y=0., z=0., to=(.13, .2, .5), plain=None):
    """The bilge pump with its float, on the lowest floor, and its hose, which ends at to, seen from the pump: take it into a wall. 700 triangles. Service: bilge."""
    with m.at(x, y, z):
        if _drawn(m, plain):
            lathe(m, "satin", [(.055, 0), (.055, .035), (.045, .04), (.045, .1), (.035, .11), (0, .11)], seg=20, tint="#2f66ab"), lathe(m, "satin", [(.056, .008), (.056, .03)], seg=20, tint=BLACK)
            hose(m, [(.05, 0, .025), (.11, 0, .03), (to[0], to[1] * .7, .1), (to[0], to[1] * .7, to[2]), to], .016, seg=8), pod(m, "satin", [(0, .025, .05, .13, 4), (.03, .028, .055, .13, 4), (.045, .018, .04, .13, 4)], 14, tint="#c8452c")
        return service(m, [("bilge", (0, 0, .1), "bilge pump")])

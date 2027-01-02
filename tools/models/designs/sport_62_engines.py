"""The engine room of Dolce Debito, under a hatch in her cockpit: two diesels with their pods, and before them room to stand among generator, batteries and switch cabinets."""
import numpy as np

from parts import engine_room as kit
from parts import engines
from shop.solids import box, lathe, rod

from .sport_62_plan import BILGE, BLACK, DECK, HATCH, UNDER

X, FORE, AFT = 1.68, -3.44, -7.1                 # half her width in there, the forward wall, the after one
TWIN, MIDDLE = 1.0, -5.6                         # how far from the middle the engines stand, and where theirs is


def room(m):
    m.quads("tread", [[(-X, AFT, BILGE), (X, AFT, BILGE), (X, FORE, BILGE), (-X, FORE, BILGE)]], tint="#8f9494")
    hx, w, l, hy = HATCH
    over = UNDER + .01
    for x0, y0, x1, y1 in ((-X, AFT, X, hy), (-X, hy, hx - w / 2, hy + l), (hx + w / 2, hy, X, hy + l), (-X, hy + l, X, FORE)):
        m.quads("gelcoat", [[(x0, y0, over), (x0, y1, over), (x1, y1, over), (x1, y0, over)]], tint="#dfe0dc")
    for name, a, b in (("fore", (-X, FORE), (X, FORE)), ("aft", (X, AFT), (-X, AFT)), ("starboard", (X, FORE), (X, AFT)), ("port", (-X, AFT), (-X, FORE))):
        with m.along(a, b, BILGE):
            long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            kit.quiet(m, 0, long, 0, over - BILGE, size=.62)
            hung(m, name, long)
    for side, s in (("port", -1), ("starboard", 1)):
        engines.diesel(m, s * TWIN, MIDDLE, BILGE, "pod", side)
    kit.generator(m, -1.18, -3.84, BILGE), kit.bilge_pump(m, .55, -4.3, BILGE, (1.19, 0, .5))
    kit.work_lamp(m, .1, -4.1, over), kit.work_lamp(m, 1.05, -5.4, over), kit.work_lamp(m, -1.05, -5.4, over)
    ladder(m), gyro(m) if m.live else None


def hung(m, name, long):
    """What hangs on each wall: switch cabinets and the fire bottle before one's face, tanks outboard, strainers and filters beside the engines they belong to."""
    if name == "fore":
        kit.battery_bank(m, 2.5, .08, 3, 2), kit.panel(m, 1.5, 1.35, "port"), kit.panel(m, 1.95, 1.35, "starboard"), kit.fire_bottle(m, .62, 1.3), kit.inverter(m, 2.95, 1.0)
        if m.live:
            cabinet(m, 2.42, .95), trunk(m, 2.04, 3.14, .67)
    elif name != "aft":
        port = name == "port"
        at = lambda y: (y - AFT) if port else FORE - y
        kit.fuel_filters(m, at(-4.62), 1.0, 2, name), kit.strainer(m, at(-4.62), .35, name)
        if m.live:
            tank(m, at(-5.95))


def trunk(m, a, b, z):
    """A cable trunk on the wall between the batteries and the inverter over them: the thick leads of both end in it."""
    box(m, "satin", (a, -.085, z), (b, 0, z + .095), .006, hide="f", tint="#3a4145")
    box(m, "satin", (a + .02, -.09, z + .012), (b - .02, -.084, z + .083), .002, hide="f", tint="#d9dad6")
    for x in np.linspace(a + .05, b - .05, 5):
        rod(m, "chrome", (x, -.09, z + .047), (x, -.094, z + .047), .007, 8, tint="silver")
    m.quads("satin", [[(a + .1, -.0905, z + .02), (a + .2, -.0905, z + .02), (a + .15, -.0905, z + .078), (a + .15, -.0905, z + .078)]], tint="#e6b422")


def cabinet(m, x, z):
    """A switch cabinet with a clear door and rows of breakers."""
    with m.at(x, 0, z):
        box(m, "satin", (-.26, -.16, 0), (.26, 0, .62), .008, hide="f", tint="#d9dad6")
        for row in range(3):
            for k in range(9):
                box(m, "satin", (-.2 + .044 * k, -.172, .1 + .17 * row), (-.168 + .044 * k, -.16, .19 + .17 * row), 0, hide="f", tint=BLACK if (k + row) % 5 else "#2f66ab")
        m.quads("glass", [[(-.24, -.19, .03), (.24, -.19, .03), (.24, -.19, .59), (-.24, -.19, .59)]], tint="#cfd8da", fade=.14)


def tank(m, x):
    """A steel fuel tank outboard of an engine, with its sight glass."""
    with m.at(x, 0, .95):
        box(m, "steel", (-.85, -.2, 0), (.85, -.02, .8), .02, hide="f", tint="#c6cac9")
        rod(m, "chrome", (.7, -.225, .08), (.7, -.225, .72), .012, 8, tint="silver"), rod(m, "led", (.7, -.232, .1), (.7, -.232, .55), .008, 6, tint="#c8452c")
        for u in (-.4, .1):
            box(m, "satin", (u - .02, -.212, -.02), (u + .02, -.2, .82), 0, hide="f", tint=BLACK)


def ladder(m):
    """Down the port edge of the hatch, rubber on its treads, so that one can walk between the engines beside it."""
    hx, w, l, hy = HATCH
    x, y = hx - w / 2 + .03, hy + l / 2
    for s in (-1, 1):
        rod(m, "chrome", (x, y + s * .2, BILGE), (x, y + s * .2, UNDER - .01), .018, 8, tint="silver")
    for z in np.linspace(BILGE + .24, UNDER - .1, 9):
        box(m, "rubber", (x - .03, y - .2, z - .012), (x + .05, y + .2, z + .012), .004, tint=BLACK)


def gyro(m):
    """The gyro that keeps her from rolling, a ball in a frame between the two drives."""
    with m.at(0, -6.9, BILGE):
        for s in (-1, 1):
            box(m, "satin", (s * .28 - .04, -.24, 0), (s * .28 + .04, .24, .32), .01, hide="b", tint=BLACK)
        lathe(m, "satin", [(0, .04), (.14, .05), (.215, .14), (.23, .27), (.215, .4), (.14, .49), (.05, .52), (.05, .56), (0, .56)], seg=26, limit=50, tint="#e4e4df")

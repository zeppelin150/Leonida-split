"""The bridge of Force Majeure, forward on the guests' deck: a desk of screens from side to side under the long windows, two seats, a chart table, and behind them a sofa from
which guests may watch somebody else work. One comes in from the side deck to starboard, through a door that stands open.
"""
import numpy as np

from parts import marine, resort
from shop import letters
from shop.mesh import unit
from shop.solids import box, lathe, plate, rod, tube

from . import owned_rooms as own
from . import yachts_form as form
from . import yachts_inside as inside
from . import yachts_things as things
from .yachts_mega_plan import B, BRIDGE, CREAM, DOOR, GOLD, LOBBY, LOFT, NAVY, PAD, RED, SKY, TWO, WALNUT, WHITE

INK, DASH = "#1b1e22", 5.81


def bridge(m):
    half = [(LOBBY - .12, SKY + .03), (LOBBY - .1, TWO), (4.3, TWO), (4.42, 5.7), (99., 5.7)]
    BRIDGE.lining(m, CREAM, low=[(-9.6, SKY + .03), *half], top=[(-9.6, SKY + .06), (99., 7.12)])
    BRIDGE.reveals(m, CREAM)
    BRIDGE.panes(m, front=[((s * .76, 5.83), (s * .69, 6.86)) for s in (-1, 1)], bar=.06)
    floor = np.maximum(BRIDGE.inner(B, -.05, 4.75), (-9., LOBBY - .02))
    inside.level(m, "teak", floor, B, tint="#c9a27c")
    box(m, "chrome", (2.84, DOOR[0][0], B - .012), (3.05, DOOR[1][0], B + .003), 0, hide="b", tint="silver")          # the sill
    roof = BRIDGE.inner(SKY, -.03)
    inside.ceiling(m, np.maximum(roof, (-9., LOBBY - .02)), SKY, [(-1.5, 1.4, 1), (1.5, 1.4, 0), (1.5, 3.3, 0), (-1.5, 3.3, 0)], [(.2, "led", "#ffdcae")], tint="white", stuff="gelcoat")
    for s in (1, -1):
        with m.at(mirror=s < 0):
            leaf(m, 0. if s < 0 else -1.02)
    partition(m), desk(m), charts(m), wipers(m)


def leaf(m, slid):
    """The side door, a sheet of white with a window in it, slid so far along its rail on the outside of the house."""
    (a, z0), (b, _), (_, z1), _ = DOOR
    at = lambda y, z: BRIDGE.spot(BRIDGE.side([y + slid], z), z)[0][0]
    foot, far, head = at(a - .04, z0), at(b + .04, z0), at(a - .04, z1)
    along, up = unit(far - foot), unit(head - foot)
    with m.facing(foot, along, np.cross(up, along)):
        w, h = b - a + .08, z1 - z0 + .03
        box(m, "gelcoat", (0, -.055, .02), (w, -.016, h), .01, tint=WHITE)
        m.quads("smoked", [[(.16, -.058, 1.0), (w - .16, -.058, 1.0), (w - .16, -.058, h - .16), (.16, -.058, h - .16)]], tint=form.GLASS)
        marine.pipe(m, [(w - .08, -.055, .85), (w - .08, -.1, .85), (w - .08, -.1, 1.25), (w - .08, -.055, 1.25)], .011)
        box(m, "chrome", (-.05 if slid else -1.1, -.05, h + .01), (w + 1.1 if slid else w + .05, -.004, h + .05), 0, hide="f", tint="silver")


def partition(m):
    """The wall behind the sofa: walnut, a shut door to the captain's cabin, a notice, a clock, and the sofa itself a hand higher than the floor."""
    x = lambda z: LOFT.half(LOBBY, z) - .05
    z = np.array([B - .01, 5.9, SKY + .01])
    with m.at(0, LOBBY, 0, turn=180):
        plate(m, "gloss", [(-x(z[0]), z[0]), (x(z[0]), z[0]), (x(z[1]), z[1]), (x(z[2]), z[2]), (-x(z[2]), z[2]), (-x(z[1]), z[1])], .06, tint=WALNUT, back=False)
        with m.at(0, 0, B):
            box(m, "gloss", (1.85, -.03, .01), (2.6, 0, 2.0), .004, hide="fb", tint="#8a6243")
            lathe(m, "chrome", [(.028, 0), (.028, .01), (.012, .014), (.012, .04)], 1.95, -.05, 1., 8, tint="silver"), rod(m, "chrome", (1.95, -.055, 1.02), (2.08, -.055, 1.02), .009, 6, tint="silver")
            box(m, "gloss", (1.99, -.036, 1.45), (2.46, -.03, 1.6), 0, hide="f", tint=INK)
            letters.flat(m, "smooth", [(GOLD, letters.moved(letters.lay("CAPTAIN|KNOCK TWICE", "plain", fit=(.38, .11), fine=.06), 2.225, 1.525))], -.038)
            own.framed(m, -.02, 1.62, .9, .5, notice, "gloss", "#2a2724", "#efe9da", y=0., margin=0)
            clock(m, -1.3, 1.62)
            box(m, "gloss", (-1.6, -.12, 2.1), (1.6, 0, 2.14), .006, tint=WALNUT)          # a shelf of light that shines at the ceiling
            m.quads("lamp", [[(-1.5, -.09, 2.143), (1.5, -.09, 2.143), (1.5, -.03, 2.143), (-1.5, -.03, 2.143)]], tint="#ffe2b0")
    form.settee(m, (1.55, LOBBY + .78), (-1.55, LOBBY + .78), B, .7, PAD, base=WALNUT, back=.42, pillows=((.4, NAVY), (2.7, RED)))


def notice(m, w, h):
    for text, z, high, paint in (("THE CAPTAIN IS ALWAYS RIGHT", .1, .047, NAVY), ("UNTIL COUNSEL ARRIVES", -.005, .047, RED), ("BY ORDER OF THE OWNER", -.13, .026, INK)):
        letters.flat(m, "smooth", [(paint, letters.moved(letters.lay(text, "roman", fit=(w * .86, high), fine=.06), 0, z))], -.012)


def clock(m, x, z):
    """A ship's clock of brass, at twenty past ten like every clock that is for sale."""
    with m.at(x, 0, z, tip=90):
        lathe(m, "brass", [(.13, 0), (.13, .04), (.115, .05), (.108, .04)], seg=20, limit=50, tint=GOLD), lathe(m, "smooth", [(.11, .035), (0, .036)], seg=20, tint="white")
    for a, r, w in ((50, .055, .008), (-120, .085, .005)):
        u = np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))])
        v = np.array([u[2], 0, -u[0]]) * w
        c = np.array((x, -.041, z))
        m.both("smooth", [[c - v, c + v], [c + u * r - v, c + u * r + v]], tint=INK)


def desk(m):
    """The desk with its five screens, two seats, a dash as deep as the windows are flat, telephones, and a second row of screens under the ceiling."""
    inside.helm(m, 0, 4.25, B, 3.6, .92, .55, 5, INK, CREAM, wheel=WALNUT, rim="gloss")
    dash = BRIDGE.inner(DASH, -.03)
    n = len(dash) // 2
    x = float(np.interp(4.5, dash[:n, 1], dash[:n, 0]))
    inside.level(m, "canvas", np.concatenate([[(x, 4.5)], dash[dash[:, 1] > 4.5], [(-x, 4.5)]]), DASH, tint="#23262a")
    for s in (-1, 1):                                            # the desk runs on to the sides, low cupboards with a top of walnut
        box(m, "gelcoat", (min(s * 1.8, s * 2.6), 4.3, B), (max(s * 1.8, s * 2.6), 4.75, DASH - .03), 0, hide="b", tint=INK), box(m, "gloss", (min(s * 1.79, s * 2.62), 4.27, DASH - .03), (max(s * 1.79, s * 2.62), 4.75, DASH + .004), .008, tint=WALNUT)
        things.captain(m, s * .82, 3.35, B, CREAM, INK, -s * 4)
    for k, x in enumerate((-1.62, 1.62)):                        # handsets on curled leads
        with m.at(x, 4.5, B + 1.045):
            box(m, "plastic", (-.045, -.06, 0), (.045, .06, .05), .012, tint="black")
            a = np.linspace(0, 10 * np.pi, 31)
            tube(m, "rubber", np.column_stack([.05 + .012 * np.cos(a), -.04 - .14 * a / a[-1], .012 + .012 * np.sin(a)]), .003, 3, end="none", tint="black")
    with m.at(0, 4.05, SKY):                                     # the box under the ceiling
        box(m, "gelcoat", (-1.3, -.1, -.26), (1.3, .1, 0), .02, hide="t", tint=INK)
        for k in range(4):
            a = -1.2 + .61 * k
            m.quads("led", [[(a, -.103, -.235), (a + .55, -.103, -.235), (a + .55, -.103, -.03), (a, -.103, -.03)]], tint=("#0a3a55", "#0c2a1e", "#4a2c0c", "#0a3a55")[k])
            letters.flat(m, "led", [("#e6eee8", letters.moved(letters.lay(("WIND 11", "DEPTH 4.2", "BILLABLE 7.5 H", "CCTV  OK")[k], "plain", .07, fit=(.46, .07), fine=.08), a + .275, -.13))], -.106)
    resort.fruit_bowl(m, -2.2, 4.5, DASH + .005, "lime", 5, .12)


def charts(m):
    """A chart table against the port side with a lamp that bends down to it, the course on it in red, and drawers for the rest of the sea."""
    with m.along((-2.78, 1.5), (-2.78, 3.25), B):
        box(m, "gloss", (0, -.78, .04), (1.75, -.02, .86), .008, hide="b", tint=WALNUT)
        for k in range(5):
            box(m, "gloss", (.05, -.795, .1 + .145 * k), (1.7, -.78, .225 + .145 * k), .003, hide="f", tint="#7a5238"), box(m, "chrome", (.8, -.81, .15 + .145 * k), (.95, -.795, .17 + .145 * k), 0, hide="f", tint="gold")
        box(m, "gloss", (-.03, -.83, .86), (1.78, 0, .9), .01, tint=WALNUT)
        box(m, "smooth", (.25, -.72, .9), (1.45, -.08, .903), 0, hide="b", tint="#cfe0dc")
        for q in ([(.35, -.6), (.6, -.68), (.8, -.55), (.68, -.4), (.42, -.42)], [(.95, -.3), (1.2, -.36), (1.35, -.2), (1.1, -.12)]):
            inside.level(m, "smooth", q, .9055, tint="#e2cf9c")
        tube(m, "gloss", [(.4, -.2, .907), (.75, -.3, .907), (.92, -.5, .907), (1.35, -.62, .907)], .003, 3, tint="red")
        for a, b in (((1.05, -.5, .91), (1.18, -.36, .91)), ((1.05, -.5, .91), (1.24, -.44, .91))):
            rod(m, "brass", a, b, .005, 4, tint="gold")
        box(m, "gloss", (1.5, -.5, .9), (1.72, -.18, .94), .004, hide="b", tint=RED)
        lathe(m, "brass", [(.06, 0), (.06, .015), (.012, .02)], .12, -.12, .9, 12, tint=GOLD), marine.pipe(m, [(.12, -.12, .9), (.12, -.12, 1.35), (.5, -.35, 1.42)], .009, "brass", tint=GOLD)
        lathe(m, "brass", [(.085, 0), (.03, .09), (0, .1)], .52, -.36, 1.34, 12, tint=GOLD), m.quads("led", [[(.47, -.41, 1.345), (.47, -.31, 1.345), (.57, -.31, 1.345), (.57, -.41, 1.345)]], tint="#ffd9a0")


def wipers(m):
    """One parked on each front window."""
    for a in (-1.45, -.3, 1.45):
        way = 1 if a < 1 else -1
        z = np.array([5.8, 6.1, 6.12, 6.08])
        p = BRIDGE.spot(BRIDGE.front([a - .05, a + .35 * way, a - .2, a + .66 * way], z), z, np.array([-.03, -.03, -.012, -.012]))[0]
        marine.pipe(m, p[:2], .01, tint=INK), marine.pipe(m, p[2:], .008, tint=INK)

"""Furniture of Dolce Debito: tables and chairs for the saloon, a bed, a bathroom, walls with openings for doors."""
import numpy as np

from parts import marine, resort
from shop import stuffs
from shop.outline import circle, rounded
from shop.solids import box, lathe, plate, rod, tube

from .sport_62_plan import BLACK, COGNAC, LINER, NAVY, SAND, WALNUT

stuffs.add("looking", None, gain=1., rough=.2, metal=.5, dirt=0.)          # a looking-glass: without a grain, and pale by lamplight too, when there is only a dark sky to mirror


def wall(m, a, b, z0, z1, holes=(), thick=.05, stuff="satin", tint=LINER):
    """A bulkhead from a to b, thick to the left of that way; holes are (x0, z0, x1, z1) in its own frame."""
    with m.along(a, b):
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        plate(m, stuff, [(0, z0), (long, z0), (long, z1), (0, z1)], thick, [[(p, q), (r, q), (r, s), (p, s)] for p, q, r, s in holes], tint=tint)


def carcass(m, long, deep, high=.88):
    """Ends and back of a row of cupboards that stands free or before a window."""
    box(m, "satin", (-.006, -deep + .02, .08), (long + .006, .004, high - .002), 0, hide="tk", tint=BLACK)


def ribs(m, a, b, z0, z1, tint=WALNUT, step=.052):
    """A wall clad with upright battens; the room is to the right of the way from a to b."""
    with m.along(a, b):
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        n = max(1, round(long / step))
        for x in (np.arange(n) + .5) * long / n:
            box(m, "gloss", (x - .016, -.022, z0), (x + .016, -.001, z1), 0, hide="btf", tint=tint, vary=.08)


def flight(m, x, y0, y1, z0, z1, wide, count, tint, closed=True):
    """Stairs towards +y, count risers from z0 up to z1. Each tread is one plain board as deep as the step, or the game's collision would leave gaps in them. closed: with risers."""
    go, rise, h = (y1 - y0) / (count - 1), (z1 - z0) / count, wide / 2
    for k in range(count - 1):
        y, z = y0 + k * go, z0 + (k + 1) * rise
        if closed:
            m.quads("teak", [[(x - h, y - .012, z), (x + h, y - .012, z), (x + h, y + go, z), (x - h, y + go, z)]], [(y, -h), (y, h), (y + go, h), (y + go, -h)])
            m.quads("rubber", [[(x - h, y - .012, z - .03), (x + h, y - .012, z - .03), (x + h, y - .012, z), (x - h, y - .012, z)]], tint="#3a3431")
        else:
            box(m, "teak", (x - h, y - .03, z - .045), (x + h, y + go - .01, z), 0)
    for s in (-1, 1) if closed else ():                          # the sides of the lowest step, which stands free
        m.quads("gelcoat", [[(x + s * h, y0, z0), (x + s * h, y0 + .12, z0), (x + s * h, y0 + .12, z0 + rise), (x + s * h, y0, z0 + rise)][::s]], tint=tint)
    for k in range(count if closed else 0):
        y, z = y0 + k * go, z0 + k * rise
        m.quads("gelcoat", [[(x - h, y, z), (x + h, y, z), (x + h, y, z + rise), (x - h, y, z + rise)]], tint=tint)


def shut_door(m, x, w, z, h, tint=WALNUT):
    """A door that stays shut, in a wall's frame: what lies behind it is nobody's business yet."""
    box(m, "gloss", (x, -.012, z), (x + w, 0, z + h), .003, hide="f", tint=tint)
    for a, b, c, d in ((x - .035, z, x, z + h + .035), (x + w, z, x + w + .035, z + h + .035), (x, z + h, x + w, z + h + .035)):
        box(m, "satin", (a, -.02, b), (c, 0, d), 0, hide="f", tint=LINER)
    rod(m, "chrome", (x + w - .06, 0, z + .98), (x + w - .06, -.055, z + .98), .01, 7, tint="silver"), rod(m, "chrome", (x + w - .052, -.055, z + .98), (x + w - .17, -.055, z + .98), .009, 7, tint="silver")


# tables and chairs --------------------------------------------------------------------------------------------

def pedestal(m, x, y, z, w, l, high, stuff="gloss", tint=WALNUT):
    """A small table on one leg of steel."""
    with m.at(x, y, z):
        lathe(m, "chrome", [(0, 0), (.16, 0), (.16, .012), (.045, .03), (.035, .06), (.035, high)], seg=14, limit=50, tint="silver")
        marine.slab(m, stuff, rounded(w, l, .07, 3), high + .035, .035, .008, tint=tint)


def round_table(m, x, y, z, r, high):
    with m.at(x, y, z):
        lathe(m, "gloss", [(0, 0), (r * .52, 0), (r * .5, .03), (r * .2, .1), (r * .16, high * .55), (r * .3, high - .05)], seg=20, limit=60, tint=BLACK)
        marine.slab(m, "marble", circle(r, 30), high, .035, .01, tint="#cfc6ba")


def coffee_table(m, x, y, z):
    """Two long rounds of travertine, one on the other."""
    with m.at(x, y, z):
        marine.slab(m, "travertine", rounded(.34, .8, .17, 6), .31, .31, .02, under=False, tint="#d8cfc0"), marine.slab(m, "travertine", rounded(.48, 1.05, .24, 7), .363, .05, .015, tint="#d8cfc0")


def tub_chair(m, x, y, z, turn, tint=COGNAC):
    """A low round-backed chair in leather; it looks to -y."""
    with m.at(x, y, z, turn):
        lathe(m, "gloss", [(0, 0), (.17, 0), (.17, .012), (.03, .03), (.03, .3)], seg=14, limit=50, tint=BLACK)
        marine.slab(m, "canvas", rounded(.48, .46, .16, 4), .45, .13, .04, .012, tint=SAND)
        a = np.radians(np.linspace(-20, 200, 13))
        high = .5 + .24 * np.clip(np.sin(a) + .2, 0, 1)
        ring = lambda r, v: np.column_stack([r * np.cos(a), r * np.sin(a) * .96, v])
        net = np.stack([ring(.235, high * 0 + .3), ring(.265, high * 0 + .3), ring(.295, high - .03), ring(.28, high), ring(.25, high), ring(.235, high - .03), ring(.215, high * 0 + .4)])
        m.grid("hide", net[:, ::-1][::-1], tint=tint)
        for k, way in ((0, 1), (-1, -1)):                        # the ends of the back
            p = net[:, k]
            m.quads("hide", [q[::way] for q in ([p[0], p[1], p[2], p[5]], [p[2], p[3], p[4], p[5]], [p[0], p[5], p[6], p[6]])], tint=tint)


def bowl_of(m, x, y, z, fruit="lemon"):
    resort.fruit_bowl(m, x, y, z, fruit, 5, .12)


def glasses(m, spots, z):
    for x, y in spots:
        lathe(m, "glass", [(.03, 0), (.032, .004), (.005, .012), (.005, .09), (.035, .13), (.037, .17), (.03, .21)], x, y, z, 10, limit=60, tint="#dfe9ea", fade=.35)


def espresso(m, x, y, z):
    """The one machine aboard that is used every day."""
    with m.at(x, y, z):
        box(m, "chrome", (-.13, -.12, 0), (.13, .14, .03), .008, hide="b", tint="silver"), box(m, "gloss", (-.13, .02, .03), (.13, .14, .34), .012, tint="#a8322a"), box(m, "gloss", (-.13, -.12, .24), (.13, .02, .34), .012, tint="#a8322a")
        rod(m, "chrome", (0, -.05, .24), (0, -.05, .2), .03, 10, tint="silver"), rod(m, "plastic", (0, -.06, .215), (.02, -.2, .21), .012, 7, tint="black")
        lathe(m, "satin", [(0, 0), (.022, 0), (.032, .05), (.028, .05), (.018, .008), (0, .008)], 0, -.05, .03, 10, tint="white")


def evening(m, x, z, y, w, h):
    """What the television shows while nobody watches: a low sun over the sea."""
    a = np.linspace(0, np.pi, 13)
    for k, (z0, z1, tint) in enumerate(((-.5, -.08, "#1b3f57"), (-.08, .1, "#e08a4a"), (.1, .28, "#b85a5a"), (.28, .5, "#4a3c62"))):
        m.quads("led", [[(x - w / 2, y, z + z0 * h), (x + w / 2, y, z + z0 * h), (x + w / 2, y, z + z1 * h), (x - w / 2, y, z + z1 * h)]], tint=tint)
    p = np.column_stack([x - .12 + .09 * np.cos(a), np.full(13, y - .001), z - .08 * h + .09 * np.sin(a)])
    m.put("led", p, [(0, i, i + 1) for i in range(1, 12)], tint="#ffe2a0")


# below decks --------------------------------------------------------------------------------------------------

def bed(m, x, y, z, w=1.6, l=2.02):
    """A bed with its head at y, its foot towards +y: a plinth with a light under it, mattress, duvet, a blue throw, pillows."""
    h = w / 2
    with m.at(x, y, z):
        box(m, "gloss", (-h + .08, .0, 0), (h - .08, l - .1, .1), 0, hide="b", tint=BLACK), box(m, "gloss", (-h - .03, 0, .1), (h + .03, l, .26), .015, tint=WALNUT)
        m.quads("led", [[(s * (h - .02) - .02, .1, .098), (s * (h - .02) - .02, l - .1, .098), (s * (h - .02) + .02, l - .1, .098), (s * (h - .02) + .02, .1, .098)] for s in (-1, 1)], tint="#ffdba6")
        marine.slab(m, "canvas", rounded(w, l - .04, .08, 3, 0, l / 2 - .01), .46, .2, .05, under=False, tint="#f4f1ea")
        u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(.62, l + .005, 13))
        drop = np.clip((np.abs(u) - .86) / .14, 0, 1)
        top = .505 - .2 * drop ** 2 + .008 * np.sin(u * 7 + v * 5) * (1 - drop) - .1 * np.clip((v - l + .12) / .12, 0, 1) ** 2
        m.grid("canvas", np.stack([u * (h + .025), v, top], -1), tint="#f7f4ee")
        k = v[7:11, :]
        m.grid("canvas", np.stack([u[7:11] * (h + .035), k, top[7:11] + .012], -1), tint=NAVY)
        for s in (-1, 1):
            for d, tip, tint, size in ((.1, 62, "#f7f4ee", (.34, .24)), (.27, 52, SAND, (.3, .21))):
                with m.at(s * h * .5, d + .06, .62, tip=tip - 90):
                    box(m, "canvas", (-size[0], -.08, -size[1]), (size[0], .07, size[1]), .07, tint=tint)


def basin(m, w=.8, deep=.42, high=.84):
    """A counter of marble with a round basin on it, in a wall's frame from x = 0 on, and the mirror over it."""
    box(m, "gloss", (0, -deep, .2), (w, 0, high - .04), .006, hide="f", tint=WALNUT), box(m, "marble", (-.0, -deep - .01, high - .04), (w, 0, high), .004, hide="f", tint="#d9d4cb")
    m.quads("led", [[(.04, -deep + .03, .198), (w - .04, -deep + .03, .198), (w - .04, -deep + .06, .198), (.04, -deep + .06, .198)][::-1]], tint="#ffe2b8")
    lathe(m, "satin", [(0, .02), (.1, .025), (.155, .06), (.18, .12), (.19, .12), (.17, .05), (.12, 0), (0, 0)][::-1], w / 2, -deep * .52, high, 20, limit=60, tint="white")
    tube(m, "chrome", [(w / 2, -.06, high), (w / 2, -.06, high + .24), (w / 2, -.16, high + .24), (w / 2, -.18, high + .2)], .012, 8, tint="silver")
    box(m, "gloss", (.05, -.03, high + .16), (w - .05, 0, high + .86), .004, hide="f", tint=BLACK)
    m.quads("looking", [[(.065, -.031, high + .175), (w - .065, -.031, high + .175), (w - .065, -.031, high + .845), (.065, -.031, high + .845)]], tint="#b4bdc0")
    m.quads("led", [[(.05, -.033, high + .865), (w - .05, -.033, high + .865), (w - .05, -.033, high + .885), (.05, -.033, high + .885)]], tint="#fff0d8")


def toilet(m):
    """In a wall's frame, its back against the wall."""
    box(m, "satin", (-.24, -.14, 0), (.24, 0, .86), .008, hide="bf", tint=LINER), box(m, "chrome", (-.06, -.146, .74), (.06, -.14, .8), .003, tint="silver")
    marine.pod(m, "satin", [(.0, .12, .2, -.38, 3), (.2, .14, .23, -.38, 3), (.38, .185, .27, -.4, 2.6), (.41, .185, .27, -.4, 2.6)], 18, tint="white")
    marine.pod(m, "satin", [(.412, .18, .262, -.4, 2.6), (.44, .178, .258, -.4, 2.6), (.445, .15, .23, -.4, 2.6)], 18, tint="#f6f5f1")


def shower(m, w, deep, high=1.9):
    """A shower in a corner, in a wall's frame: a tray, a rose on a pipe, a sheet of glass before it."""
    box(m, "satin", (0, -deep, 0), (w, 0, .03), .006, hide="b", tint="#f2f0ea")
    marine.pipe(m, [(w * .6, -.04, .9), (w * .6, -.04, high - .12), (w * .6, -.3, high - .1)], .011), lathe(m, "chrome", [(0, -.02), (.11, -.02), (.11, -.01), (.02, 0)], w * .6, -.3, high - .1, 16, tint="silver")
    box(m, "chrome", (w * .6 - .11, -.07, .95), (w * .6 + .11, -.02, .99), .01, tint="silver")
    m.both("glass", np.array([[(.5, -deep, .03), (w, -deep, .03)], [(.5, -deep, high - .02), (w, -deep, high - .02)]]), tint="#cfe0e0", fade=.16), box(m, "chrome", (.49, -deep - .008, .03), (.505, -deep + .008, high - .02), 0, tint="silver")

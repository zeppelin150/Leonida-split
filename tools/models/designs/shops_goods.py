"""Goods that the shops of the port put out on the walk, and the signs that say what they sell to people who can't read.

Everything is drawn in a wall's frame: x along, z up, the wall at y = 0 and the street at -y; or on a floor at z with its middle at x, y.
"""
import math

import numpy as np

from parts import rooms, windows
from parts.fittings import chain
from parts.signs_more import notice
from pictures.signs import place
from shop import letters as writing
from shop.mesh import net_normals, unit
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, rod, sweep, tube

from .shops_shell import view
from .shops_wares import CLOTHS

SPICE = ("#d2691e", "#e0a526", "#a33b20", "#7d8f3c", "#6b3f22")


def spices(m, x, y, z, n=3, gap=.48):
    """Sacks rolled open to show what is in them, each with a heap of its own colour. 190 triangles each."""
    for k in range(n):
        r, h = m.rnd(.2, .24), m.rnd(.4, .54)
        with m.at(x + k * gap, y + m.rnd(-.04, .04), z, turn=m.rnd(0, 90), tip=m.rnd(-3, 3)):
            line = [(.84, 0), (1.08, .2), (1.1, .55), (.98, .84), (1.16, .87), (1.22, .95), (1.1, 1.), (.92, .96), (.9, .84)]
            lathe(m, "canvas", [(a * r, b * h) for a, b in line], seg=12, limit=60, tint=m.pick(("#a98f63", "#b59c70", "#9c8459")), vary=.05)
            lathe(m, "sand", [(r * .92, h * .85), (r * .55, h * 1.02), (r * .2, h * 1.17), (0, h * 1.2)], seg=12, limit=80, tint=SPICE[k % 5])


# straw -----------------------------------------------------------------------------------------------------------------

def hat(m, x, z, y=0., r=.17, tint="straw", band="navy"):
    """A straw hat on a peg, its crown to the street. 130 triangles."""
    with m.at(x, y - .01, z, tip=m.rnd(72, 86), lean=m.rnd(-12, 12)):
        lathe(m, "canvas", [(0, -.006), (r, 0), (r * .56, .016), (r * .5, .095), (r * .32, .115), (0, .112)], seg=14, limit=50, tint=tint, vary=.05)
        lathe(m, "canvas", [(r * .575, .02), (r * .55, .05)], seg=14, tint=band)


def bag(m, x, z, y=0., w=.34, h=.3, tint="straw", band="coral"):
    """A plaited bag on a peg, a stripe of colour round it. 50 triangles."""
    with m.at(x, y - .07, z, lean=m.rnd(-4, 4)):
        box(m, "wicker", (-w / 2, -.055, -h - .16), (w / 2, .055, -.16), bevel=.02, tint=tint)
        ring = [(-w / 2 - .003, .035), (-w / 2 - .003, -.035), (.02 - w / 2, -.058), (w / 2 - .02, -.058), (w / 2 + .003, -.035), (w / 2 + .003, .035)]          # round the softened corners
        m.quads("wicker", [[(*p, -h * .6 - .16), (*q, -h * .6 - .16), (*q, -h * .38 - .16), (*p, -h * .38 - .16)] for p, q in zip(ring, ring[1:])], tint=band)
        for dy in (-.03, .03):
            tube(m, "wicker", [(-w * .28, dy, -.17), (-w * .18, dy * .6, -.05), (0, 0, 0), (w * .18, dy * .6, -.05), (w * .28, dy, -.17)], .01, 4, end="none", tint=band)


def baskets(m, x, y, z, n=3, r=.24, tint="straw"):
    """Round baskets, one in the other, leaning as such a pile does. 90 triangles each."""
    for k in range(n):
        with m.at(x + m.rnd(-.015, .015), y, z + k * .1, tip=m.rnd(-3, 3), lean=m.rnd(-3, 3)):
            line = [(r * .7, 0), (r * .96, .2), (r, .24), (r * .94, .24), (r * .68, .03), (0, .03)]
            lathe(m, "wicker", line, seg=13, limit=50, tint=m.pick((tint, "tan", "sand", "straw")), vary=.08)


def pegs(m, x0, x1, z, step, draw):
    """A board on the wall with pegs, and something on each of them: draw gets its place along the wall and its number."""
    beam(m, "varnish", (x0, -.014, z), (x1, -.014, z), .09, .028, up=(0, -1, 0), bevel=.004)
    for k, x in enumerate(np.arange(x0 + step / 2, x1 - step * .3, step)):
        rod(m, "varnish", (x, 0, z), (x, -.08, z + .02), .008, 5)
        draw(x, k)


# sea, cloth, glass --------------------------------------------------------------------------------------------------

def airtank(m, x, y, z=0., tint="yellow", h=.62, r=.088):
    """A diver's air tank with its valve, a rubber boot at its foot. 150 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        lathe(m, "rubber", [(r * 1.08, 0), (r * 1.08, .09), (r, .1)], seg=10, tint="charcoal")
        lathe(m, "gloss", [(r, .09), (r, h - .1), (r * .8, h - .04), (r * .35, h), (r * .25, h + .01)], seg=10, limit=40, tint=tint)
        lathe(m, "gloss", [(r * 1.01, h * .52), (r * 1.01, h * .64)], seg=10, tint="white")
        rod(m, "chrome", (0, 0, h), (0, 0, h + .08), .02, 6)
        rod(m, "chrome", (-.055, 0, h + .05), (.045, 0, h + .05), .013, 6)


def bolts_of_cloth(m, x, y, z, n=7, high=.95):
    """Rolls of cloth on end in a box, a tongue of each hanging over. 50 triangles each."""
    box(m, "varnish", (x, y - .17, z), (x + n * .125 + .05, y + .17, z + .3), bevel=.008, hide="b")
    for k in range(n):
        h, tone = high * m.rnd(.82, 1.08), CLOTHS[(k * 3 + 1) % len(CLOTHS)]
        with m.at(x + .09 + k * .125, y + m.rnd(-.07, .07), z + .04, lean=m.rnd(-4, 4), tip=m.rnd(-5, 5)):
            rod(m, "canvas", (0, 0, 0), (0, 0, h), m.rnd(.045, .06), 8, tint=tone)


def showglobe(m, x, z, y=-.02, tint="#2f8f62", h=.5):
    """A tall glass of coloured water, which means a pharmacy the world over. 100 triangles."""
    lathe(m, "glass", [(.05, 0), (.05, .02), (.02, .05), (.03, .09), (h * .24, h * .32), (h * .22, h * .55), (.03, h * .72), (.03, h * .8)], x, y, z, 10, tint=tint)
    lathe(m, "brass", [(.045, h * .8), (.03, h * .88), (.012, h), (0, h)], x, y, z, 8, tint="gold")


# on the walk -----------------------------------------------------------------------------------------------------------

def cards(m, x, z, w=.5, rows=3, y=0.):
    """A wire rack of postcards on the wall: small copies of the town's posters. 60 triangles."""
    for s in (-1, 1):
        rod(m, "steel", (x + s * w / 2, y - .02, z), (x + s * w / 2, y - .02, z + rows * .3), .006, 4, tint="white")
    names = ("poster_regatta", "poster_marlin", "map", "poster_music", "poster_crab", "tide_table", "lost_parrot", "newspaper")
    for r in range(rows):
        beam(m, "steel", (x - w / 2, y - .05, z + r * .3 + .03), (x + w / 2, y - .05, z + r * .3 + .03), .012, .02, bevel=0, tint="white")
        for c in range(3):
            notice(m, names[(r * 3 + c * 2) % len(names)], x + (c - 1) * w / 3.1, z + r * .3 + .16, .13, hold="stuck", lean=m.rnd(-2, 2), y=y - .028 - .004 * c)


def machine(m, x, piece, w, h, d=.5, tint="bottle", z=0., y=0.):
    """A steel box against a wall with a piece of the signs picture for its face: a telephone, a soda machine. 40 triangles."""
    box(m, "gloss", (x - w / 2, y - d, z), (x + w / 2, y, z + h), bevel=.02, hide="f", tint=tint)
    _, wide, tall, _ = place(piece)
    notice(m, piece, x, z + h / 2, min(w - .05, (h - .05) * wide / tall), hold="stuck", lean=0, y=y - d)


def mannequin(m, x, y, z, tint="white", high=1.45, turn=0.):
    """A tailor's dummy on a turned foot, in a jacket or a dress length. 240 triangles."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "varnish", [(.17, 0), (.15, .03), (.03, .07), (.022, high * .52)], seg=6, limit=70)
        torso = [(.1, .0), (.155, .06), (.15, .16), (.115, .3), (.15, .47), (.165, .56), (.12, .64), (.045, .67), (.04, .72), (0, .73)]
        with m.at(0, 0, high * .5, size=high * .5 / .73):
            lathe(m, "canvas", torso, seg=9, limit=70, tint=tint)
            lathe(m, "varnish", [(.045, .72), (.035, .75), (0, .76)], seg=6, limit=70)


# what the dummies have on, from the hem up: how far from the middle, how high, and how many degrees of the front stay open
JACKET = ((.2, -.1, 13), (.173, .08, 8), (.14, .3, 2), (.177, .47, 17), (.188, .56, 27), (.142, .645, 38), (.068, .675, 62))
SHIRT = ((.2, -.1, 0), (.185, .08, 0), (.165, .3, 0), (.177, .47, 0), (.186, .56, 3), (.142, .645, 14), (.07, .68, 40))


def _coat(m, rows, tint, seg=11):
    """Cloth round a dummy."""
    turns = [np.radians(np.linspace(gap, 360 - gap, seg)) for _, _, gap in rows]
    m.grid("canvas", np.array([np.stack([np.sin(a) * r * 1.14, -np.cos(a) * r, np.full(seg, h)], -1) for a, (r, h, _) in zip(turns, rows)]), tint=tint)


def jacketed(m, x, y, z, tint, tie="oxblood", high=1.42, turn=0., arms=(-1, 1)):
    """A dummy in a shirt, a tie and a jacket; in a guayabera, with tie=None. Its left arm is -1, its right one 1. 330 triangles."""
    mannequin(m, x, y, z, "white", high, turn)
    with m.at(x, y, z + high * .5, turn=turn, size=high * .5 / .73):
        _coat(m, JACKET if tie else SHIRT, tint)
        for s in arms:
            line = [(.17, 0, .595), (.245, 0, .44), (.27, -.02, .2), (.262, -.07, .0)][:4 if tie else 2]
            tube(m, "canvas", [(s * a, b, c) for a, b, c in line], (.06, .054, .05, .046)[:len(line)], 6, tint=tint)
        if tie:
            _lapels(m, tint, tie)
        else:
            for s in (-1, 1):          # a guayabera's pleats
                m.grid("canvas", np.array([[(p * r * 1.14, -r * math.sqrt(1 - p * p) - .005, h) for p in (s * .42 - .09, s * .42 + .09)] for r, h, _ in SHIRT[:5]]), tint="white")


def _lapels(m, tint, tie):
    for s in (-1, 1):
        m.put("canvas", [(s * .012, -.15, .32), (s * .125, -.176, .5), (s * .068, -.15, .63)], [(0, 1, 2) if s > 0 else (0, 2, 1)], tint=tint, vary=.2)
    m.grid("gloss", np.array([[(-w, -r, h), (w, -r, h)] for w, r, h in ((.004, .135, .36), (.026, .149, .42), (.02, .171, .55), (.014, .13, .64))]), tint=tie)


def gowned(m, x, y, z, tint="white", lace="cream", high=1.42, turn=0.):
    """A dummy in a nightdress with lace at its hem, such as nobody under sixty has worn since the wedding. 250 triangles."""
    a = np.linspace(0, 2 * math.pi, 13)
    ring = lambda r, h, w: np.stack([np.sin(a) * r * (1 + w * np.cos(a * 6)), -np.cos(a) * r * (1 + w * np.cos(a * 6)), np.full(13, h)], -1)
    with m.at(x, y, z, turn=turn):
        lathe(m, "varnish", [(.17, 0), (.15, .03), (.03, .07), (.022, .34)], seg=6, limit=70)
        with m.at(0, 0, high * .5, size=high * .5 / .73):
            lathe(m, "canvas", [(.122, .29), (.158, .47), (.172, .56), (.126, .64), (.05, .67), (.04, .72), (0, .73)], seg=9, limit=70, tint=tint)
            m.grid("canvas", np.array([ring(.12, .3, 0), ring(.18, .17, .05), ring(.25, -.3, .09)][::-1]), tint=tint), m.grid("canvas", np.array([ring(.27, -.42, .1), ring(.254, -.29, .09)]), tint=lace)
            m.grid("gloss", np.array([ring(.134, .275, 0), ring(.134, .318, 0)]), tint=lace)          # a ribbon
            for s in (-1, 1):
                lathe(m, "canvas", [(.03, .42), (.075, .46), (.07, .56), (.0, .6)], s * .17, 0, 0, 6, limit=80, tint=tint)


def flag(m, kind, high, x, z, pole=1.5, tint="white"):
    """A flag on a pole that leans out of a wall at x, z. 130 triangles, signs_more.flag has 580."""
    (u0, v0, u1, v1), wide, tall, stuff = place(kind)
    way, droop, a = unit((0, -.75, .66)), 1.02, m.rnd(0, 6)
    fly = np.array([math.cos(droop), 0, -math.sin(droop)])
    t, s = np.meshgrid(np.linspace(0, 1, 4), np.linspace(0, 1, 9), indexing="ij")
    wave = high * s ** .7 * (.1 * np.sin(s * 9 - t * 1.6 + a) + .05 * np.sin(s * 17 + t * 2.5))
    p = way * (pole - .05) - way * (t * high)[..., None] + fly * (s * high * wide / tall * .96)[..., None] + unit(np.cross(way, fly)) * wave[..., None]
    with m.at(x, 0, z):
        m.grid(stuff, p, net_normals(p), np.stack([u0 + (u1 - u0) * s, v1 - (v1 - v0) * t], -1))
        rod(m, "gloss", way * 0, way * pole, .016, 6, tint=tint), rod(m, "gloss", way * pole, way * (pole + .05), .03, 6, tint="gold"), rod(m, "iron", way * 0, way * .14, .03, 6, tint="black")


def barstool(m, x, y, z, high=.76, tint="dark", seat="varnish"):
    """A wooden bar stool. 130 triangles, the prop has 350."""
    with m.at(x, y, z, turn=m.rnd(0, 90)):
        lathe(m, seat, [(.16, high - .045), (.175, high - .03), (.17, high - .004), (0, high)], seg=10, limit=50, tint="umber")
        foot, head = [(sx * .17, sy * .17) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))], [(sx * .1, sy * .1) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        for k in range(4):
            a, b = foot[k], head[k]
            beam(m, tint, (*a, 0), (*b, high - .04), .032, .032, up=(1, 0, 0), bevel=0, end="none")
            for share in (.3, .62):
                p, q = ([a_ + (b_ - a_) * share for a_, b_ in zip(foot[j % 4], head[j % 4])] for j in (k, k + 1))
                beam(m, tint, (*p, high * share), (*q, high * share), .02, .02, bevel=0, end="none")


def chair(m, x, y, z, turn=0., tint="varnish", seat=None):
    """A plain café chair, its back to -y. 130 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, tint if tint == "varnish" else "gloss", (-.2, -.2, .43), (.2, .2, .46), bevel=.008, tint=seat or (None if tint == "varnish" else tint))
        look = dict(bevel=0, end="none", tint=None if tint == "varnish" else tint)
        stuff = tint if tint == "varnish" else "gloss"
        for sx in (-1, 1):
            beam(m, stuff, (sx * .18, .18, 0), (sx * .17, .17, .44), .03, .03, up=(0, 1, 0), **look), beam(m, stuff, (sx * .18, -.2, 0), (sx * .17, -.19, .44), .03, .03, up=(0, 1, 0), **look)
            beam(m, stuff, (sx * .17, -.19, .44), (sx * .165, -.26, .88), .03, .024, up=(0, 1, 0), **{**look, "end": "flat"})
        for v, w in ((.84, .07), (.7, .04), (.58, .04)):
            beam(m, stuff, (-.165, -.19 - .07 * (v - .44) / .44, v), (.165, -.19 - .07 * (v - .44) / .44, v), w, .016, up=(0, -1, 0), **look)


def table(m, x, y, z, r=.33, high=.74, top="marble", tint="charcoal", things=True):
    """A round café table on one foot, with what was left on it. 130 triangles."""
    with m.at(x, y, z):
        lathe(m, top, [(0, high - .03), (r, high - .03), (r, high - .006), (r - .008, high), (0, high)], seg=14, limit=40, tint="white" if top == "marble" else None)
        lathe(m, "iron", [(.2, 0), (.19, .02), (.03, .05), (.025, high - .03)], seg=8, limit=50, tint=tint)
        for _ in range(2 if things else 0):
            a = m.rnd(0, 6)
            lathe(m, "smooth", [(.02, high), (.035, high + .03), (.036, high + .065), (0, high + .05)], .17 * math.cos(a), .17 * math.sin(a), 0, 7, tint="white")


def lantern(m, x, y, z, drop=.35, size=.3, tint="charcoal"):
    """An iron lantern on a rod from a ceiling at z. 150 triangles, fittings.spanish_lantern has 830."""
    r, top = size * .36, z - drop
    rod(m, "iron", (x, y, z), (x, y, top + size * .3), .008, 5, end="none", tint=tint), lathe(m, "iron", [(0, z - .02), (.05, z - .02), (.05, z)], x, y, 0, 8, limit=50, tint=tint)
    with m.at(x, y, top, turn=45 * (m.chance(.5))):
        lathe(m, "iron", [(0, 0), (r * 1.25, 0), (r * 1.1, .03), (.03, size * .28), (.02, size * .34), (0, size * .34)], seg=6, limit=20, tint=tint)
        lathe(m, "lamp", [(r * .62, -size * .96), (r * .95, -.005)], seg=6, limit=20, tint="butter")
        lathe(m, "iron", [(0, -size * 1.12), (.03, -size * 1.04), (r * .7, -size * .98), (r * .7, -size * .94)], seg=6, limit=20, tint=tint)
        for a in np.radians(np.arange(0, 360, 60)):
            beam(m, "iron", (r * .64 * math.cos(a), r * .64 * math.sin(a), -size * .96), (r * .98 * math.cos(a), r * .98 * math.sin(a), 0), .014, .014, up=(0, 0, 1), bevel=0, end="none", tint=tint)


def plaque(m, piece, x, z, w, y=0., tint="white"):
    """A small metal plate with one of the signs on it. 14 triangles, notice(hold="plate") bolts it on with 200."""
    _, wide, tall, _ = place(piece)
    h = w * tall / wide
    box(m, "steel", (x - w / 2 - .012, y - .012, z - h / 2 - .012), (x + w / 2 + .012, y, z + h / 2 + .012), bevel=0, hide="f", tint=tint)
    notice(m, piece, x, z, w, hold="stuck", lean=0, y=y - .013)


def empties(m, x, y, z=0., tint="red", turn=0.):
    """A plastic crate of empty bottles. 110 triangles, the prop has 400."""
    w, deep, h = .46, .32, .27
    with m.at(x, y, z, turn=turn):
        box(m, "plastic", (-w / 2, -deep / 2, 0), (w / 2, deep / 2, h), bevel=0, hide="t", tint=tint, vary=.05)
        box(m, "plastic", (-w / 2 - .012, -deep / 2 - .012, h - .05), (w / 2 + .012, deep / 2 + .012, h), bevel=0, tint=tint)
        slots = [((-w / 2, -deep / 2), (w / 2, -deep / 2)), ((w / 2, -deep / 2), (w / 2, deep / 2)), ((w / 2, deep / 2), (-w / 2, deep / 2)), ((-w / 2, deep / 2), (-w / 2, -deep / 2))]
        for a, b in slots:
            with m.along(a, b):
                long = math.dist(a, b)
                m.quads("dark", [[(p, -.004, .05), (q, -.004, .05), (q, -.004, .17), (p, -.004, .17)] for p, q in ((.05, long / 2 - .02), (long / 2 + .02, long - .05))], tint="charcoal")
        m.quads("dark", [[(-w / 2 + .02, -deep / 2 + .02, h + .002), (w / 2 - .02, -deep / 2 + .02, h + .002), (w / 2 - .02, deep / 2 - .02, h + .002), (-w / 2 + .02, deep / 2 - .02, h + .002)]], tint="charcoal")
        for k in range(6):
            lathe(m, "plastic", [(.017, h), (.017, h + .05), (0, h + .05)], (k % 3 - 1) * .13, (k // 3 - .5) * .13, 0, 5, tint=m.pick(rooms.GLASSES))


def niche(m, half, h, deep, tint):
    """Sides, ceiling and floor of the bit of room behind a counter. The floor begins under the counter's far edge and lies lower than its top."""
    sides = [[(-half, 0, -.012), (-half, deep, -.012), (-half, deep, h), (-half, 0, h)], [(half, deep, -.012), (half, 0, -.012), (half, 0, h), (half, deep, h)]]
    m.quads("smooth", [*sides, [(-half, 0, h), (-half, deep, h), (half, deep, h), (half, 0, h)], [(-half, .28, -.012), (half, .28, -.012), (half, deep, -.012), (-half, deep, -.012)]], tint=tint)


def taproom(m, w, h, tint="teal", trim="cream", out=.4, kinds=("shopflask",)):
    """A bar's window on the street: its flap propped up, a plank to lean on, bottles on a shelf, and the room behind. 1,300 triangles, shopfront.hatch has 4,000."""
    half, deep = w / 2, .95
    niche(m, half, h, deep, "tan")
    place_ = rooms.seen(m, "bar", w)
    rooms.pane(m, place_, -half, -.012, half, h, (-half, -.3, half, h), deep, .95)
    box(m, "varnish", (-half + .1, deep - .3, 0), (half - .1, deep - .01, h * .3), bevel=0), rooms.row(m, -half + .15, half * .1, deep - .14, h * .3, kinds, .3)
    for s in (-1, 1):
        beam(m, "gloss", (s * (half + .05), -.02, -.05), (s * (half + .05), -.02, h + .1), .1, .05, up=(0, -1, 0), bevel=.008, tint=trim)
    beam(m, "gloss", (-half - .1, -.02, h + .05), (half + .1, -.02, h + .05), .1, .05, up=(0, -1, 0), bevel=.008, tint=trim)
    box(m, "varnish", (-half - .14, -out, -.055), (half + .14, .3, 0), bevel=.014, cut=1.5, tint="umber")
    for x in (-half + .15, 0, half - .15):
        beam(m, "gloss", (x, -.01, -.42), (x, -out + .08, -.07), .05, .05, bevel=0, tint=trim), beam(m, "gloss", (x, -.02, -.5), (x, -.02, -.05), .06, .04, up=(0, -1, 0), bevel=0, tint=trim)
    rooms.row(m, half - .75, half - .15, -.02, 0, ("shopflask", "shopcrock"), .27), rooms.row(m, -half + .2, -half + .45, -.06, 0, ("shopcrock",), .2)
    top, far = (0, -.04, h + .02), (0, -h * .99, h + .2)
    for x0, x1 in ((-half, -.01), (.01, half)):
        beam(m, "paint", (x0 + (x1 - x0) / 2, *top[1:]), (x0 + (x1 - x0) / 2, *far[1:]), x1 - x0, .035, bevel=.006, tint=tint)
    for s in (-1, 1):
        rod(m, "iron", (s * (half - .06), -.04, h * .35), (s * (half - .06), -h * .9, h + .17), .009, 5, tint="charcoal")
    tinlamp(m, 0, .35, h - .42, .4, .13, tint, 8)


def tinlamp(m, x, y, z, drop, r=.17, tint="bottle", seg=12):
    """A tin shade on a cord, its rim at z. As rooms.pendant, but white inside right up to the rim: one stands under these and looks up."""
    rod(m, "plastic", (x, y, z + r), (x, y, z + r + drop), .004, 5, end="none", tint="charcoal")
    lathe(m, "steel", [(r, 0), (r * 1.02, .01), (r * .8, r * .45), (r * .3, r * .8), (r * .26, r * 1.15), (0, r * 1.2)], x, y, z, seg, tint=tint)
    lathe(m, "steel", [(0, r * .76), (r * .28, r * .76), (r * .77, r * .42), (r, 0)], x, y, z, seg, tint="white")
    lathe(m, "lamp", [(0, -.01), (r * .22, r * .06), (r * .26, r * .22), (r * .14, r * .6)], x, y, z, 8, tint="white")


def swan(m, x, z, out=.46, tint="bottle"):
    """A tin lamp on a bent arm, over something that is painted on a wall. 110 triangles."""
    tube(m, "iron", [(x, .01, z), (x, -.1, z + .17), (x, -out * .7, z + .2), (x, -out, z + .1)], .012, 5, tint="charcoal")
    tinlamp(m, x, -out, z - .06, .0, .13, tint, 10)


def spot(m, x, z, out=.34, down=False):
    """A lamp in an iron box that lights a wall from below, or a yard from above. 30 triangles."""
    way = .1 if down else -.1
    with m.at(x, -out, z, tip=143 if down else -38):
        box(m, "iron", (-.15, -.07, -.09), (.15, .07, .09), bevel=0, tint="charcoal"), m.quads("lamp", [[(-.125, -.05, .092), (.125, -.05, .092), (.125, .05, .092), (-.125, .05, .092)]], tint="white")
    beam(m, "iron", (x, 0, z + way * 1.4), (x, -out, z + way), .04, .03, bevel=0, tint="charcoal")


def ventanita(m, w, h, tint="bottle", trim="white", out=.36):
    """A coffee window: one of its two panes slid behind the other, a shelf to drink at, cups, napkins, a radio, a small awning. 700 triangles."""
    half, deep, y = w / 2, .9, .07
    niche(m, half, h, deep, "cream")
    place_ = view(m, "cafe", w, h + .3, .4)
    rooms.pane(m, place_, -half, -.012, half, h, (-half, -.3, half, h), deep, .95), rooms.pane(m, place_, .07, .05, half - .05, h - .05, (-half, -.3, half, h), y, .9)
    for x0, x1, out_ in ((0, half, 0), (.05, half - .0, .035)):          # the pane in front, and the edge of the one behind it
        for p, q in (((x0 + .025, 0), (x0 + .025, h)), ((x1 - .025, 0), (x1 - .025, h)), ((x0, h - .025), (x1, h - .025)), ((x0, .025), (x1, .025)))[:1 if out_ else 4]:
            beam(m, "gloss", (p[0], y + out_, p[1]), (q[0], y + out_, q[1]), .05, .03, up=(0, -1, 0), bevel=0, tint=tint)
    for p, q in (((-half - .05, -.05), (-half - .05, h + .1)), ((half + .05, -.05), (half + .05, h + .1)), ((-half - .1, h + .05), (half + .1, h + .05))):
        beam(m, "gloss", (p[0], -.02, p[1]), (q[0], -.02, q[1]), .1, .05, up=(0, -1, 0), bevel=.008, tint=trim)
    box(m, "stone", (-half - .18, -out, -.05), (half + .18, .3, 0), bevel=.012, cut=1.5, tint="white")
    for x in (-half + .1, half - .1):
        beam(m, "iron", (x, -.01, -.3), (x, -out + .06, -.06), .03, .03, bevel=0, tint="charcoal")
    for x in (-half + .2, -half + .36, half * .2):
        lathe(m, "gloss", [(.022, 0), (.036, .055), (.03, .05), (0, .046)], x, m.rnd(-.24, -.12), 0, 7, limit=50, tint="white")
    box(m, "steel", (half - .34, -.24, 0), (half - .18, -.12, .13), bevel=.006, hide="b", tint="silver")
    box(m, "plastic", (-half + .12, .2, 0), (-half + .42, .29, .2), bevel=.01, hide="b", tint="red"), box(m, "varnish", (-half + .55, .45, 0), (half - .1, .85, .32), bevel=0, hide="fb", tint="silver")
    windows.awning(m, w + .5, .44, .34, tint, "white", .2, .13, z=h + .5)


# signs for people in a hurry ----------------------------------------------------------------------------------------------

def watch(m, r=.34, drop=.25, hands="navy"):
    """A gilt pocket watch as big as a tray, hung on a chain from z = 0, a face on either side. 480 triangles."""
    mid = -drop - r - .12
    sweep(m, "brass", [(-.03, -.07), (.03, -.05), (.03, .05), (-.03, .07)], [(p, 0, mid + q) for p, q in circle(r, 20)], up=(0, -1, 0), closed=True, limit=70, tint="gold")
    for way in (0, 180):
        with m.at(turn=way):
            plate(m, "gloss", circle(r, 20, 0, mid), .01, y=-.045, back=False, tint="white")
            marks = [[circle(.016, 5, .84 * r * math.cos(a), mid + .84 * r * math.sin(a))] for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
            hand = [[np.array([(-.014, -.05), (.014, -.05), (.005, far), (-.005, far)]) @ np.array([(math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))]) + (0, mid)] for a, far in ((-1.1, .17), (.5, .26))]
            writing.flat(m, "gloss", [(hands, marks + hand)], -.049)
    lathe(m, "brass", [(.03, 0), (.045, .03), (.045, .07), (.02, .1)], 0, 0, mid + r + .01, 8, tint="gold")
    chain(m, (0, 0, .01), (0, 0, mid + r + .1), r=.009, tint="gold", stuff="brass")


def cross(m, x, z, size=.8, out=.5, tint="green", glow="#48e08a"):
    """A green cross on an arm out of the wall, lit round its edge on both sides by lines that shine themselves and light nothing: neon would paint the whole corner
    green after dark. 190 triangles."""
    k, a = size / 2, size / 6
    shape = np.array([(a, -k), (a, -a), (k, -a), (k, a), (a, a), (a, k), (-a, k), (-a, a), (-k, a), (-k, -a), (-a, -a), (-a, -k)])
    with m.at(x, -out, z, turn=90):
        plate(m, "gloss", shape, .12, y=-.06, tint=tint)
        for way in (0, 180):
            with m.at(turn=way):
                out_, in_ = ([(p, -.064, q) for p, q in np.sign(shape) * (abs(shape) - by)] for by in (.036, .05))
                m.quads("led", [[out_[j - 1], out_[j], in_[j], in_[j - 1]] for j in range(12)], tint=glow)
                box(m, "gloss", (-.025, -.066, -k * .55), (.025, -.058, k * .55), bevel=0, hide="f", tint="white"), box(m, "gloss", (-k * .55, -.066, -.025), (k * .55, -.058, .025), bevel=0, hide="f", tint="white")
    for v in (-.12, .12):
        beam(m, "iron", (x, 0, z + v), (x, -out + k * .8, z + v), .03, .03, bevel=0, tint="charcoal")


def scissors(m, x, z, size=1.1, y=-.05, tint="silver", grip="oxblood"):
    """A tailor's shears cut out of iron and hung open over his door. 300 triangles."""
    for s in (-1, 1):
        with m.at(x, y - .012 * s, z, lean=17 * s, mirror=s < 0):
            plate(m, "steel", [(-.035, 0), (.045, -.02), (.03, size * .55), (-.03, size * .6)], .02, tint=tint)
            line = [(p * .8 - .07, 0, q - size * .27) for p, q in circle(size * .13, 12)]
            sweep(m, "gloss", [(-.028, -.02), (.028, -.02), (.028, .02), (-.028, .02)], line, up=(0, -1, 0), closed=True, limit=50, tint=grip)
            plate(m, "steel", [(-.05, -size * .17), (.02, -size * .17), (.045, .02), (-.035, .02)], .02, tint=tint)
    rod(m, "brass", (x, 0, z), (x, y - .05, z), .035, 8, tint="gold")


def scissorgate(m, w, h, open_=0., tint="silver", side=1):
    """A folding steel gate over a shop front, pushed back to one side by a share open_: upright channels and the lattice between them. 12 triangles a bar."""
    long = w * (1 - open_)
    for z in (.02, h):
        beam(m, "steel", (-w / 2, -.03, z), (w / 2, -.03, z), .05, .03, bevel=0, cut=9., tint=tint)
    with m.at(-side * w / 2, -.035, 0, mirror=side < 0):
        count = max(4, round(w / .15))
        xs = np.linspace(.02, long - .02, count)
        for x in xs:
            beam(m, "steel", (x, 0, .04), (x, 0, h - .02), .016, .016, up=(0, -1, 0), bevel=0, cut=9., end="none", tint=tint)
        half = [(a, b, z) for z in (h * .2, h * .5, h * .8) for a, b in zip(xs, xs[1:])]
        for lean, y in ((.07, -.012), (-.07, .012)):
            q = [[(a, y, z - lean - .011), (b, y, z + lean - .011), (b, y, z + lean + .011), (a, y, z - lean + .011)] for a, b, z in half]
            m.quads("steel", q, tint=tint), m.quads("steel", [[(p, r + .0001, v) for p, r, v in f[::-1]] for f in q], tint=tint)
        beam(m, "steel", (long, 0, .04), (long, 0, h - .02), .05, .03, up=(0, -1, 0), bevel=0, tint=tint)

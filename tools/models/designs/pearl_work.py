"""The work of the pearl divers, which goes on under their houses and on their rafts: opening tables, the scale, baskets, hoses and the compressor nobody
trusts, masks and lead belts, nets and floats. The tables stand where kit_rosa_shore.py has them, because people stand at them."""
import math

import numpy as np

from parts import cloth, gardens, marine, props
from shop.colour import shade
from shop.solids import beam, box, lathe, plate, post, rod, tube

from . import pearl_shells as shells
from .pearl_base import GROUND, UNDER

TABLES = ((-1.85, -.05), (2.15, -.05))          # their middles; whoever works at the first stands behind it, at the second in front of it
TOP = .86


def table(m, x, y, kind="planks", tint=None, z=GROUND, wide=2.1, deep=1., high=TOP, legs="straight"):
    """An opening table. kind: planks, zinc (old tin nailed over), door (somebody's front door), hatch (a ship's hatch cover with its iron rim)."""
    with m.at(x, y, z, turn=m.rnd(-2.5, 2.5)):
        top = high - z
        _legs(m, wide, deep, top - .05, legs)
        if kind == "door":
            _door(m, wide, top, tint or "teal")
        else:
            _boards(m, wide, deep, top, tint)
        if kind in ("zinc", "hatch"):
            box(m, "zinc" if kind == "zinc" else "steel", (-wide / 2 + .05, -deep / 2 + .04, top - .01), (wide / 2 - .05, deep / 2 - .04, top + .006), bevel=.002, hide="b", tint=None if kind == "zinc" else tint or "slate")
            for s in (-1, 1):
                beam(m, "dock", (-wide / 2, s * deep / 2, top + .01), (wide / 2, s * deep / 2, top + .01), .03, .09, bevel=.003, cut=3., tint="silver", vary=.1)


def _door(m, wide, top, tint):
    """A panelled door on its back."""
    box(m, "gloss", (-wide / 2, -.42, top - .045), (wide / 2, .42, top), bevel=.005, tint=tint)
    for a, b in ((-.9, -.5), (-.36, .16), (.3, .84)):
        for v in (-.3, .06):
            plate_at(m, a, v, b, v + .24, top + .006, tint)


def _boards(m, wide, deep, top, tint):
    n = max(3, round(deep / .2))
    for k in range(n):
        v = (k + .5) * deep / n - deep / 2
        beam(m, "dock", (-wide / 2 - m.rnd(0, .05), v, top - .02), (wide / 2 + m.rnd(0, .05), v, top - .02 + m.rnd(-.003, .003)), deep / n - .008, .04, bevel=.004, cut=1.4, tint=tint, vary=.14)


def plate_at(m, x0, y0, x1, y1, z, tint):
    """A raised field on a door that lies on its back."""
    m.quads("gloss", [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]], tint=tint, vary=.04)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        m.quads("gloss", [[(*a, z - .007), (*b, z - .007), (*b, z), (*a, z)]], tint="umber")


def _legs(m, wide, deep, top, kind):
    """Straight legs with a rail, crossed ones like a sawhorse's, or two oil drums."""
    for s in (-1, 1):
        u = s * (wide / 2 - .2)
        if kind == "drums":
            props.prop(m, "drum_rust" if s < 0 else "drum", u * .92, 0, 0, turn=m.rnd(0, 360), size=top / props.top("drum"), tint=None if s < 0 else "royal", light=True)
            continue
        for v in (-1, 1):
            a, b = v * (deep / 2 - .09), v * (deep / 2 - .09) * (-1 if kind == "crossed" else 1)
            beam(m, "bare", (u + v * .03 * (kind == "crossed"), a, -.63), (u + v * .03 * (kind == "crossed"), b, top), .07, .07, up=(1, 0, 0), bevel=.004, cut=3., tint="silver", vary=.1)
        beam(m, "bare", (u, -deep / 2 + .05, top - .04), (u, deep / 2 - .05, top - .04), .05, .09, bevel=0, cut=3., tint="silver", vary=.1)
    if kind != "drums":
        beam(m, "bare", (-wide / 2 + .2, 0, top - .13), (wide / 2 - .2, 0, top - .13), .04, .08, bevel=0, cut=3., tint="silver", vary=.1)


def openers(m, x, y, n=46, wide=1., bowl="sky", by="pail", turn=0.):
    """What lies on such a table: oysters still shut, the opened ones, a bowl with three pearls in it, knives, a cloth, and by:
    a bucket, a basin, jars, or nothing."""
    with m.at(x, y, TOP, turn=turn, mirror=m.chance(.4)):
        shells.heap(m, -.62, .1, 0, wide * .74, .62, .15, n, .12, inside=.15)
        shells.strewn(m, -.2, -.38, .5, .36, .003, 14, .12, inside=.95)
        with m.at(.3, -.02):
            lathe(m, "plastic", [(.05, .004), (.09, .012), (.125, .062), (.131, .064), (.121, .0655), (.08, .02), (0, .014)], seg=12, limit=60, tint=bowl)
            for a, r in ((.3, .03), (2., .045), (4.1, .025)):
                lathe(m, "plastic", [(.0, -.011), (.009, -.007), (.012, 0), (.009, .007), (0, .011)], r * math.cos(a), r * math.sin(a), .029, seg=6, limit=90, tint="#f7efe6")
        knife(m, .08, -.28, 24), knife(m, .58, .06, -50, "red")
        box(m, "canvas", (.56, .16, .0), (.86, .36, .018), bevel=.006, hide="b", tint="chalk")
        SIDES[by](m)


def _basin(m):
    """A wide enamel basin of water, oysters in it."""
    lathe(m, "gloss", [(.1, .003), (.15, .01), (.24, .11), (.262, .115), (.262, .121), (.235, .112), (.2, .08)], .78, -.2, 0, seg=14, limit=60, tint="white")
    lathe(m, "plastic", [(.205, .084), (0, .085)], .78, -.2, 0, seg=14, tint="#7d9488")
    shells.oysters(m, np.array([(.72, -.15, .088), (.86, -.26, .088), (.78, -.3, .088)]), (0, 0, 1), .12)


def _jars(m):
    """Three preserving jars: what is small, what is crooked, what might be worth something."""
    for u, v, paint in ((.92, -.28, "#c9d6cf"), (.94, -.1, "#dfe0cf"), (.8, -.33, "#bccac9")):
        lathe(m, "plastic", [(0, .002), (.045, .002), (.05, .02), (.05, .12), (.036, .14), (.036, .15)], u, v, 0, seg=8, limit=50, tint=paint)
        lathe(m, "brass", [(.041, .145), (.041, .168), (0, .17)], u, v, 0, seg=8, limit=50)


SIDES = dict(pail=lambda m: pail(m, .82, m.pick((-.24, .2)), 0, "#a9b7ab", m.pick(("#d9d4c4", "#a5675a", "#47698a", "#6f8f7e", "#b59a50"))), basin=_basin, jars=_jars, none=lambda m: None)


def mat(m, x, y, turn=0., wide=1.5, deep=1.1, tint="#7d8f94", rows=3, each=6, size=.13, z=GROUND):
    """An old sail cloth on the planks where somebody kneels to sort: shells laid out in rows by size, a knife, a cushion. 60 triangles and 8 a shell."""
    with m.at(x, y, z, turn=turn):
        s, t = np.meshgrid(np.linspace(-.5, .5, 6), np.linspace(-.5, .5, 5))
        lump = m.dice.uniform(.004, .016, s.shape)
        edge = np.minimum(.5 - np.abs(s), .5 - np.abs(t)) < .01
        m.grid("canvas", np.stack([s * wide + edge * m.dice.normal(0, .02, s.shape), t * deep + edge * m.dice.normal(0, .02, s.shape), np.where(edge, .006, lump)], -1), None, tint=tint)
        for k in range(rows):
            v = (k + .5) / rows * deep * .74 - deep * .42
            at = np.array([(wide * ((j + .5) / each * .8 - .42) + m.rnd(-.02, .02), v + m.rnd(-.02, .02), .016) for j in range(each)])
            shells.oysters(m, at, (0, 0, 1), size * (1.25 - .2 * k), inside=(1., .6, .1)[k % 3])
        box(m, "canvas", (wide * .36, -.5 * deep - .28, .004), (wide * .36 + .36, -.5 * deep + .06, .09), bevel=.03, hide="b", tint=m.pick(("coral", "royal", "mustard", "teal")))
        knife(m, wide * .4, deep * .3, 70)


def pail(m, x, y, z, full=None, tint="#d9d4c4"):
    """A plastic bucket, .36 high. 110 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        lathe(m, "plastic", [(0, .004), (.13, .004), (.15, .33), (.158, .34), (.158, .36), (.145, .36), (.14, .27)], seg=10, tint=tint)
        lathe(m, "plastic", [(.141, .27), (0, .28)], seg=10, tint=full or "slate")
        a = np.linspace(0, math.pi, 7)
        tube(m, "iron", np.stack([.158 * np.cos(a), -.03 - .13 * np.sin(a), .345 - .09 * np.sin(a)], -1), .004, 3, end="none")


def knife(m, x, y, turn=0., tint="umber"):
    """An oyster knife: a short blade in a fat wooden grip."""
    with m.at(x, y, .012, turn=turn):
        rod(m, "gloss", (-.11, 0, 0), (0, 0, 0), .012, 6, taper=.8, tint=tint)
        m.quads("chrome", [[(0, -.009, 0), (.085, -.004, -.004), (.085, .004, -.004), (0, .009, 0)]], tint="silver")


def scale(m, x, y, top=UNDER, drop=.75, tint="red"):
    """A dial scale hanging from a beam, a pan on three chains under it."""
    with m.at(x, y):
        rod(m, "iron", (0, 0, top), (0, 0, top - drop), .008, 5, tint="charcoal")
        z = top - drop - .15
        with m.at(0, 0, z, tip=90):
            lathe(m, "steel", [(0, -.05), (.14, -.05), (.15, -.04), (.15, .04), (.14, .05), (.13, .046), (0, .046)], seg=16, tint=tint)
            lathe(m, "plastic", [(.125, .048), (0, .049)], seg=14, tint="#efe9d8")
        for a in range(0, 360, 30):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            beam(m, "iron", (.095 * c, -.0495, z + .095 * s), (.115 * c, -.0495, z + .115 * s), .006, .004, up=(0, -1, 0), bevel=0, end="none", hide="b", tint="black")
        beam(m, "iron", (.02, -.054, z - .03), (-.05, -.054, z + .085), .01, .006, up=(0, -1, 0), bevel=0, tint="red")
        low = z - .62
        for a in (90, 210, 330):
            rod(m, "iron", (0, 0, z - .15), (.2 * math.cos(math.radians(a)), .2 * math.sin(math.radians(a)), low + .05), .005, 4, end="none", tint="charcoal")
        lathe(m, "zinc", [(.0, -.01), (.12, -.005), (.21, .05), (.215, .052), (.2, .048), (.11, .006), (0, .002)], 0, 0, low, seg=14, limit=60)


def bulb(m, x, y, top=UNDER, drop=.5, tint="bottle"):
    """A bulb under an enamel shade, hanging from the beams over the work."""
    rod(m, "rubber", (x, y, top + .34), (x, y, top - drop), .006, 4, end="none", tint="black")
    lathe(m, "gloss", [(0, .066), (.06, .062), (.172, .002), (.185, -.004), (.18, 0), (.07, .07), (.05, .095), (.02, .1)], x, y, top - drop - .06, seg=12, tint=tint)
    lathe(m, "lamp", [(0, -.07), (.03, -.05), (.036, -.02), (.02, .03), (0, .04)], x, y, top - drop - .03, seg=8, limit=90)


def hose_coil(m, x, z, y=-.06, r=.24, turns=5, tint="yellow", tail=None):
    """A diver's air hose hung in loops over a peg, in a wall's frame or a rail's."""
    with m.at(x, y, z):
        rod(m, "bare", (0, .1, 0), (0, -.14, .02), .022, 6)
        for k in range(turns):
            a = np.linspace(-math.pi / 2, 1.5 * math.pi, 15)
            big = r * (1 + .05 * k) + m.rnd(-.01, .01)
            tube(m, "plastic", np.stack([big * .8 * np.cos(a), np.full(15, -.02 - .022 * k) + .01 * np.sin(a * 2), -big * .94 + big * np.sin(a) + .01], -1)[::-1], .012, 5, end="none", tint=tint, vary=.1)
        if tail:
            tube(m, "plastic", [(r * .7, -.06, -r * 1.5), (r * .8, -.07, -r * 2.4), *tail], .012, 5, tint=tint)


def reel(m, x, y, z=GROUND, turn=0., r=.5, wide=.5, tint="yellow", paint="red"):
    """A cable drum on a stand with sixty metres of air hose wound on it."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            u = s * (wide / 2 + .09)
            beam(m, "bare", (u, -.42, 0), (u, -.03, r + .14), .06, .07, up=(1, 0, 0), bevel=.004, cut=3., tint="silver")
            beam(m, "bare", (u + .002, .42, 0), (u + .002, .03, r + .14), .06, .07, up=(1, 0, 0), bevel=.004, cut=3., tint="silver")
            with m.at(s * (wide / 2 + .014) + .016, 0, r + .12, turn=-90), m.at(tip=90):          # 2 mm into the ends of the hose
                lathe(m, "paint", [(0, 0), (r * .86, 0), (r * .86, .032), (0, .032)], seg=18, tint=paint)
        with m.at(-wide / 2, 0, r + .12, lean=90):
            n = 9
            line = [(.33 * r / .5 + .026 * (k % 2), wide * k / (2 * n)) for k in range(2 * n + 1)]
            lathe(m, "plastic", line, seg=18, limit=120, tint=tint)
        rod(m, "rust", (-wide / 2 - .2, 0, r + .12), (wide / 2 + .2, 0, r + .12), .022, 7)
        rod(m, "rust", (wide / 2 + .2, 0, r + .12), (wide / 2 + .2, .16, r + .22), .014, 6)
        rod(m, "gloss", (wide / 2 + .2, .16, r + .22), (wide / 2 + .32, .16, r + .22), .02, 6, tint="umber")


def compressor(m, x, y, z=GROUND, turn=0., tint="orange"):
    """A paint sprayer's compressor and a lawnmower's engine on one frame: what he breathes from."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            beam(m, "steel", (-.55, s * .2, .06), (.55, s * .2, .06), .05, .08, bevel=.004, tint="slate")
        with m.at(-.5, 0, .32, lean=90):
            lathe(m, "gloss", [(0, 0), (.1, .01), (.19, .05), (.21, .12), (.21, .88), (.19, .95), (.1, .99), (0, 1.)], seg=14, limit=60, tint=tint)
        for u in (-.32, .32):
            box(m, "steel", (u - .03, -.2, .1), (u + .03, .2, .2), bevel=.004, tint="slate")
        box(m, "steel", (-.4, -.14, .51), (.42, .14, .54), bevel=.003, tint="slate")
        for k in range(6):
            box(m, "iron", (-.34, -.1, .56 + k * .035), (-.12, .1, .575 + k * .035), bevel=0, tint="gunmetal")
        box(m, "iron", (-.3, -.07, .54), (-.16, .07, .8), bevel=.01, tint="charcoal")
        box(m, "gloss", (.08, -.12, .54), (.36, .12, .74), bevel=.02, tint="red")
        lathe(m, "gloss", [(0, 0), (.11, .0), (.12, .03), (.1, .07), (0, .08)], .22, 0, .74, seg=12, tint="charcoal")
        for u, r in ((-.23, .11), (.2, .06)):
            with m.at(u, -.15, .64, tip=90):
                lathe(m, "iron", [(0, 0), (r, 0), (r, .03), (0, .03)], seg=12, tint="charcoal")
        for s in (-1, 1):
            tube(m, "rubber", [(-.23, -.168, .64 + s * .11), (.2, -.168, .64 + s * .06)], .008, 4, end="none", tint="black")


def lead(m, x, z, y=-.03, n=5):
    """A diver's belt with its leads, hung from a nail."""
    a = np.linspace(.15 * math.pi, 1.85 * math.pi, 9) + math.pi / 2
    p = np.stack([x + .13 * np.cos(a), np.full(9, y), z - .24 + .24 * np.sin(a)], -1)
    tube(m, "rubber", p, .014, 4, tint="black")
    for k in range(1, 1 + n):
        box(m, "iron", p[k + 1] - (.03, .03, .035), p[k + 1] + (.03, .012, .035), bevel=.006, tint="slate")


def suit(m, x, z, y=-.06, tint="charcoal", side="aqua"):
    """A wetsuit hung up by its shoulders, patched at the knees; the frame is a wall's. 90 triangles."""
    with m.at(x, y, z, lean=m.rnd(-3, 3)):
        body = [(-.1, 0), (-.3, -.05), (-.36, -.48), (-.26, -.5), (-.2, -.2), (-.17, -.62), (-.2, -1.3), (-.06, -1.32), (0, -.74), (.06, -1.32), (.2, -1.3), (.17, -.62), (.2, -.2), (.26, -.5), (.36, -.48), (.3, -.05), (.1, 0)]
        plate(m, "canvas", body[::-1], .05, tint=shade(tint, 1.9))
        for s in (-1, 1):
            box(m, "canvas", (s * .13 - .05, -.008, -1.02), (s * .13 + .05, .0, -.84), bevel=.004, hide="f", tint=side)
            m.quads("canvas", [[(s * .3 - .055, -.004, -.47), (s * .3 + .05, -.004, -.47), (s * .255 + .05, -.004, -.1), (s * .255 - .05, -.004, -.1)]], tint=shade(side, .6))
        box(m, "canvas", (-.15, -.008, -.34), (.15, .0, -.22), bevel=.002, hide="f", tint=side)
        beam(m, "iron", (0, -.006, -.02), (0, -.006, -.6), .016, .006, up=(0, -1, 0), bevel=0, hide="b", tint="slate")
        rod(m, "bare", (-.24, .025, -.03), (.24, .025, -.03), .014, 5)
        rod(m, "iron", (0, .025, 0), (0, .05, .1), .006, 4, tint="charcoal")


def floats(m, x, y, top, n=5, tints=("orange", "white", "royal"), drop=.35, lie=False):
    """Net floats strung on a rope that hangs from a beam."""
    tube(m, "rope", [(x, y, top), (x + .01, y, top - drop - n * .14)], .008, 4, end="none")
    for k in range(n):
        a = m.rnd(0, 6)
        with m.at(x + .05 * math.cos(a), y + .05 * math.sin(a), top - drop - k * .15, turn=m.rnd(0, 360), tip=m.rnd(20, 70)):
            lathe(m, "plastic", [(0, -.088), (.06, -.07), (.085, -.02), (.085, .02), (.06, .07), (0, .088)], seg=7, limit=90, tint=m.pick(tints), vary=.1)


def coop(m, x, y, z=GROUND, turn=0., wide=1.3, deep=.75, high=.85, tint=None):
    """A hen house out of crate boards and wire, on legs, with a tin lid."""
    with m.at(x, y, z, turn=turn):
        for u in (-1, 1):
            for v in (-1, 1):
                post(m, "bare", u * wide / 2, v * deep / 2, 0, high + .05 * (v < 0) + .2, .05, bevel=0, tint=tint)
        for h in (.22, high + .17):
            for v in (-1, 1):
                beam(m, "bare", (-wide / 2, v * deep / 2, h), (wide / 2, v * deep / 2, h), .04, .06, bevel=0, cut=3.)
        box(m, "dock", (-wide / 2, -deep / 2, .2), (wide / 2, deep / 2, .225), bevel=0)
        for (ax, ay), (bx, by) in (((-wide / 2, deep / 2), (wide / 2, deep / 2)), ((-wide / 2, -deep / 2), (-wide / 2, deep / 2)), ((wide / 2, -deep / 2), (wide / 2, deep / 2))):
            m.quads("mesh", [[(ax, ay, .24), (bx, by, .24), (bx, by, high + .16), (ax, ay, high + .16)]], [(0, 0), (1.6 * math.dist((ax, ay), (bx, by)), 0), (1.6 * math.dist((ax, ay), (bx, by)), 1.1), (0, 1.1)])
        for k in range(4):
            beam(m, "bare", (-wide / 2, -deep / 2 - .02, .32 + .2 * k), (wide / 2, -deep / 2 - .02, .32 + .2 * k), .02, .17, bevel=0, cut=3., vary=.15)
        box(m, "rust", (-wide / 2 - .1, -deep / 2 - .12, high + .2), (wide / 2 + .1, deep / 2 + .12, high + .215), bevel=.002)
        box(m, "cinder", (.1, -.1, high + .215), (.5, .1, high + .4), bevel=.006)


def bundle(m, x, y, z, long=1.6, n=9, r=.03, turn=0.):
    """Poles or firewood tied together, lying down."""
    with m.at(x, y, z, turn=turn):
        for k in range(n):
            a, d = k * 2.4, r * 1.25 * math.sqrt(k)
            rod(m, "bare", (-long / 2 + m.rnd(-.1, .1), d * math.cos(a) * 1.3, r + .07 + d * math.sin(a)), (long / 2 + m.rnd(-.1, .1), d * math.cos(a) * 1.3, r + .07 + d * math.sin(a)), r * m.rnd(.8, 1.15), 6, tint=m.pick(("silver", None, "tan")), vary=.1)


def netpile(m, x, y, z=GROUND, r=.55, high=.35, tint="#6f8f7e", tints=("orange", "white")):
    """A net dumped in a heap with its floats in it."""
    a, rows = np.linspace(0, 2 * math.pi, 17), ((1., 0), (.96, .3), (.74, .72), (.38, .86), (0, .95))
    wave = 1 + .12 * np.sin(a * 3 + m.rnd(0, 6))
    p = np.array([np.c_[x + r * s * np.cos(a) * wave, y + r * s * np.sin(a) * wave, np.full(17, z + h * high)] for s, h in rows])
    bump = m.dice.normal(0, .05, p.shape[:2])
    bump[:, -1] = bump[:, 0]
    bump[-1] = 0
    p[1:, :, 2] += bump[1:]
    p[1:-1, :, :2] += bump[1:-1, ::-1, None] * .7
    m.grid("canvas", p, None, tint=shade(tint, .45))
    m.grid("net", p * (1, 1, 1) + (0, 0, .03), None, np.stack(np.broadcast_arrays(a[None] * r, np.arange(5)[:, None] * .3), -1) * 2., tint=tint)
    for k in range(6):
        b, d = m.rnd(0, 6.3), r * m.rnd(.3, .85)
        with m.at(x + d * math.cos(b), y + d * math.sin(b), z + high * (1.05 - .55 * (d / r) ** 2), tip=m.rnd(50, 90), turn=m.rnd(0, 360)):
            lathe(m, "plastic", [(.0, -.085), (.05, -.07), (.075, 0), (.05, .07), (0, .085)], seg=7, limit=90, tint=m.pick(tints), vary=.1)


def line(m, a, b, what, sag=.14):
    """Washing between two posts."""
    cloth.washing(m, a, b, sag, what=what, order=True)


def jar(m, x, y, z, plant="geranium", tint="royal", kind="tin"):
    """A plant in an old paint tin."""
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        gardens.potted(m, plant, tint=tint, plain=True)


def drum_of_water(m, x, y, z=GROUND, tint="blue"):
    props.prop(m, "drum_plastic", x, y, z, turn=m.rnd(0, 360), tint=tint, light=True)


def hung_net(m, a, b, drop=1.2, tint="#7f9f8c", tints=("orange", "white"), n=9, every=1):
    """A net hung up to dry from a to b in scallops, its rope and floats along the top. 25 triangles and 40 a float, a metre."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    s, t = np.meshgrid(np.linspace(0, 1, 2 * n + 1), np.linspace(0, 1, 5))
    flat = (b - a)[:2] / math.dist(a[:2], b[:2])
    dip = .07 * np.sin(s * n * math.pi) ** 2
    out = .09 * np.sin(s * n * math.pi * 2) * t + .05 * t
    p = a + (b - a) * s[..., None]
    p = p + np.stack([flat[1] * out, -flat[0] * out, -dip - t * drop * (1 + .18 * np.sin(s * 7 + 1)) * (1 - .1 * np.cos(s * n * 2 * math.pi))], -1)
    m.grid("net", p[::-1], None, np.stack([s * math.dist(a, b), t * drop], -1)[::-1] * 1.4, tint=tint)
    tube(m, "rope", p[0], .012, 4, tint="sand")
    for k in range(0, n, every):
        x, y, z = p[0, 2 * k + 1]
        with m.at(x, y, z, turn=m.rnd(0, 360), tip=m.rnd(60, 95)):
            lathe(m, "plastic", [(0, -.07), (.045, -.05), (.06, 0), (.045, .05), (0, .07)], seg=6, limit=90, tint=m.pick(tints), vary=.1)


def stow(m, x, y0, y1, z=UNDER + .03, n=5):
    """Poles, an oar and a plank kept on the beams under the floor, along y."""
    for k in range(n):
        u = x + k * .085
        rod(m, "bare", (u, y0 + m.rnd(-.3, .2), z + .045 - .03), (u + m.rnd(-.04, .04), y1 + m.rnd(-.2, .3), z + .045 - .03), m.rnd(.022, .036), 6, tint=m.pick(("silver", "tan", None)), vary=.1)


def rope_ladder(m, x, y, top=UNDER + .4, foot=-.4):
    """The divers' way up from a boat: two ropes and rungs of broom handle, hanging from the sill of a back door."""
    n = int((top - foot) / .3)
    for s in (-.19, .19):
        tube(m, "rope", [(x + s, y + .06, top), (x + s, y - .02, top - .05), (x + s * 1.05, y - .05, (top + foot) / 2), (x + s + .04, y - .03, foot)], .012, 4, end="none")
    for k in range(n):
        z = top - .25 - k * .3
        rod(m, "bare", (x - .25 + .02 * (k > n / 2), y - .045, z + m.rnd(-.015, .015)), (x + .25 + .02 * (k > n / 2), y - .045, z + m.rnd(-.015, .015)), .019, 6, tint="tan", vary=.1)


def hoist(m, x, y, top, reach=.75):
    """A beam over a back door with a block on it, and a basket on its way up."""
    beam(m, "bare", (x, y + .05, top), (x, y - reach, top + .03), .08, .12, bevel=.005, cut=3., tint="silver")
    beam(m, "bare", (x, y - .02, top - .42), (x, y - reach * .62, top - .05), .06, .07, bevel=.004, cut=3., tint="silver")
    marine.pulley(m, x, y - reach + .08, top - .16)
    rod(m, "rope", (x + .03, y - reach + .08, top - .25), (x + .03, y - reach + .08, 1.55), .011, 4, end="none")
    tube(m, "rope", [(x - .03, y - reach + .08, top - .25), (x - .2, y - reach * .4, UNDER + 1.1), (x - .38, y - .04, UNDER + 1.25)], .011, 4, end="none")
    for a in range(3):
        rod(m, "rope", (x + .03, y - reach + .08, 1.57), (x + .03 + .24 * math.cos(a * 2.1), y - reach + .08 + .24 * math.sin(a * 2.1), 1.2), .008, 4, end="none")
    shells.basket(m, x + .03, y - reach + .08, .84, full=.9)

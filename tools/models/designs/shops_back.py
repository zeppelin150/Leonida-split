"""What the arcaded shops have at their sides, behind them and on their roofs: pipes, meters, coolers, washing, crates, and paint from better years. One to five.

Long walls are drawn in the frame of shops_shell.side and take world y through shops_shell.at; the back in that of shops_shell.rear, x from 0 to 10.
Nothing stands further from the walls than the lane beside them is wide.
"""
import math

import numpy as np

from parts import gardens, props, roofs
from parts.fittings import bulkhead, conduit, vent
from parts.furniture_light import bench
from parts.mouldings import face
from parts.signs_more import posted
from parts.wear import patches, stain
from shop import letters as writing
from shop.outline import circle, oblong
from shop.solids import beam, box, lathe, rod, sweep, tube

from .shops_ends import ghost, hoist, sundial
from .shops_goods import baskets, chair, empties, plaque, spot, swan, tinlamp
from .shops_lanes import fins, guard, herbs, ladder, mats
from .shops_shell import EAVE, at, rear, side
from .shops_signs import art, field, fitted, onwall, ray, words
from .shops_yard import bottles, still


# pipes, wires, machines -------------------------------------------------------------------------------------------------

def pipes(m, x, z0=.05, z1=EAVE - .1, tint="white", leak=.5):
    """A square downpipe from the gutter and what it has done to the wall. 60 triangles, roofs.downpipe has 280."""
    way = [(x, y, z) for y, z in ((-.32, z1), (-.32, z1 - .12), (-.05, z1 - .45), (-.05, z0 + .2), (-.2, z0 + .06))]
    sweep(m, "seam", [(-.028, -.037), (.028, -.037), (.028, .037), (-.028, .037)], way, up=(1, 0, 0), cut=2.4, tint=tint)
    for z in (z0 + .6, (z0 + z1) / 2, z1 - .8):
        box(m, "seam", (x - .05, -.088, z - .016), (x + .05, 0, z + .016), bevel=0, hide="f", tint=tint)
    stain(m, "moss", x, 1.1, .5, 1.1, leak), stain(m, "drip", x + .05, z1 - .4, .3, 1.6, leak)


def soil(m, x, top, branches=(), tint="slate", foot=0.):
    """A cast-iron waste pipe with its branches: (x along the wall, height) of each bath and sink that empties into it. 200 triangles."""
    tube(m, "iron", [(x, -.07, foot), (x, -.07, top)], .05, 7, tint=tint)
    for z in (foot + .5, (foot + top) / 2, top - .6):
        tube(m, "iron", [(x, -.07, z), (x, -.07, z + .09)], .064, 7, tint=tint)
    for bx, bz in branches:
        tube(m, "iron", [(bx, .02, bz), (bx, -.07, bz), (x, -.07, bz - .22)], .033, 6, tint=tint)
        stain(m, "rustrun", bx, bz - .05, .14, .8, .6)


def cooler(m, x, z, w=.82, h=.56, tint="white", drop=1.):
    """A cooler on brackets, its pipes in a box down the wall, and the wet streak below it. 280 triangles, rooftop.split has one of 460."""
    box(m, "seam", (x - w / 2, -.38, z), (x + w / 2, -.08, z + h), bevel=.014, hide="f", tint=tint)
    guard(m, x - w * .14, z + h / 2, h * .41, -.383, tint), fins(m, x + w * .29, x + w * .46, z + .06, z + h - .06, -.383, tint)
    for s in (-.3, .3):
        beam(m, "iron", (x + s * w, 0, z - .02), (x + s * w, -.38, z - .02), .035, .03, bevel=0, tint="white"), beam(m, "iron", (x + s * w, 0, z - .32), (x + s * w, -.3, z - .03), .025, .025, bevel=0, tint="white")
    box(m, "plastic", (x + w / 2 + .02, -.076, z - drop), (x + w / 2 + .1, 0, z + h * .3), bevel=0, hide="f", tint="chalk")
    beam(m, "rubber", (x + w / 2 - .01, -.2, z + h * .22), (x + w / 2 + .06, -.05, z + h * .22), .045, .045, bevel=0, tint="chalk")
    stain(m, "rustwide", x, z - .3, .8, 1.5, .55), stain(m, "moss", x - .2, z - .6, .4, 1.4, .5), stain(m, "rustrun", x - w * .3, z - .02, .26, 1., .5)


def meterbox(m, x, z=1.45, top=3.5, foot=.0, tint="silver"):
    """An electricity meter behind its glass, and the pipes that bring the wires down to it. 130 triangles, fittings.meter has one of 920."""
    box(m, "steel", (x - .17, -.15, z - .25), (x + .17, 0, z + .25), bevel=.012, hide="f", tint=tint)
    lathe_at = [(.115, 0), (.115, .05), (.09, .085), (0, .09)]
    with m.at(x, -.15, z + .07, tip=90):
        lathe(m, "chrome", lathe_at[:2], seg=10, tint="silver"), lathe(m, "glass", lathe_at[1:], seg=10, limit=60, tint="white")
        m.put("smooth", [(*p, .0495) for p in circle(.1149, 10)], [(0, k, k + 1) for k in range(1, 9)], tint="chalk")
    for z0, z1 in ((z + .25, top), (foot, z - .25)):
        tube(m, "steel", [(x, -.06, z0), (x, -.06, z1)], .024, 6, tint="silver")
    beam(m, "steel", (x - .07, -.05, top - .3), (x + .07, -.05, top - .3), .03, .05, bevel=0, tint="silver"), stain(m, "rustrun", x, z - .25, .24, .9, .5)


def flue(m, x, z0, z1, w=.36, tint="#a3927c"):
    """A kitchen's square duct: out of the wall through a box with a fan in it, up to just under the eave, brown with fat, and the black it breathes there.
    140 triangles."""
    box(m, "duct", (x - w / 2 - .11, -.022, z0 - .1), (x + w / 2 + .11, 0, z0 + w + .15), bevel=0, hide="f", tint="silver")          # the sheet that closes the hole in the wall
    box(m, "duct", (x - w / 2 - .05, -w - .14, z0), (x + w / 2 + .05, -.02, z0 + w + .06), bevel=.012, hide="f", tint=tint)
    rod(m, "iron", (x + w / 2 + .05, -w * .55, z0 + .2), (x + w / 2 + .22, -w * .55, z0 + .2), .085, 9, tint="slate")          # its motor
    box(m, "duct", (x - w / 2, -w - .08, z0 + w + .05), (x + w / 2, -.08, z1), bevel=.008, cut=1.4, hide="tb", tint=tint)
    for z in np.arange(z0 + 1., z1, 1.2):
        beam(m, "duct", (x - w / 2 - .03, -w - .09, z), (x + w / 2 + .03, -w - .09, z), .05, .02, up=(0, -1, 0), bevel=0, tint="grey"), box(m, "iron", (x - w / 2 - .03, -w - .1, z - .02), (x - w / 2, 0, z + .02), bevel=0)
    m.quads("dark", [[(x - w / 2, -w - .08, z1 - .012), (x + w / 2, -w - .08, z1 - .012), (x + w / 2, -.08, z1 - .012), (x - w / 2, -.08, z1 - .012)]], tint="black")
    stain(m, "soot", x, z1 + .5, 1.5, 1.5, .9), stain(m, "drip", x, z0 + .1, .6, 1.6, .8)


# doors, steps, stores ---------------------------------------------------------------------------------------------------

def stoop(m, x, w=1.2, out=.5, high=.1):
    """A worn step at the back door."""
    box(m, "concrete", (x - w / 2, -out, -.2), (x + w / 2, .02, high), bevel=.02, hide="bf", cut=.6)


def hood(m, x, z, w=1.4, out=.62, tint="silver", trim="white", rise=.17):
    """A sheet of tin on brackets over a door, or over half a wall."""
    for a in np.linspace(x - w / 2 + .1, x + w / 2 - .1, max(2, round(w / 2) + 1)):
        beam(m, "gloss", (a, 0, z - .34), (a, -out + .06, z - .02), .045, .045, tint=trim), beam(m, "gloss", (a, 0, z + rise - .05), (a, -out, z - .03), .045, .06, tint=trim)
    roofs.cover(m, "corrugated", [(x - w / 2, -out - .05, z), (x + w / 2, -out - .05, z), (x + w / 2, 0, z + rise), (x - w / 2, 0, z + rise)], tint, ragged=0., pitch=.076 if w < 3 else .15)
    m.quads("steel", [[(x - w / 2, 0, z + rise - .01), (x + w / 2, 0, z + rise - .01), (x + w / 2, -out - .05, z - .01), (x - w / 2, -out - .05, z - .01)]], tint="grey")
    for a, b in (((x - w / 2, 0, z + rise), (x - w / 2, -out - .05, z)), ((x - w / 2, -out - .055, z), (x + w / 2, -out - .055, z)), ((x + w / 2, -out - .05, z), (x + w / 2, 0, z + rise))):
        beam(m, "steel", a, b, .01, .046, bevel=0, cut=9., tint="grey")          # its edges, turned down, as high as the waves: one looks into them from below


def bars(tint="charcoal", gap=.14, out=.07):
    """Iron bars before a window, as its extra. 8 triangles each."""
    def draw(m, u):
        half = u.w / 2 + .05
        for z in (.12, u.h * .5, u.h - .12):
            beam(m, "iron", (-half, -out, z), (half, -out, z), .035, .012, up=(0, -1, 0), bevel=0, tint=tint)
            for s in (-half, half):
                beam(m, "iron", (s, 0, z), (s, -out, z), .03, .012, bevel=0, tint=tint)
        for x in np.arange(-half + .05, half, gap):
            rod(m, "iron", (x, -out, -.04), (x, -out, u.h + .04), .008, 4, tint=tint)
    return draw


def cistern(m, x, w=1.7, out=.68, h=1.25, tint="white"):
    """A walled tank under a downpipe for the rain that the white roof catches, its lid, its tap and the green below that. 130 triangles."""
    box(m, "stucco", (x - w / 2, -out, -.3), (x + w / 2, 0, h), bevel=.02, hide="bf", cut=.7, tint=tint)
    box(m, "concrete", (x - w / 2 - .05, -out - .05, h), (x + w / 2 + .05, 0, h + .08), bevel=.014, hide="f", tint="chalk")
    box(m, "dock", (x - .32, -out * .5 - .28, h + .08), (x + .32, -out * .5 + .28, h + .12), bevel=.006, hide="b")
    with m.at(x - w * .25, -out, .42):
        rod(m, "brass", (0, 0, 0), (0, -.1, 0), .016, 6, tint="gold"), rod(m, "brass", (0, -.09, 0), (0, -.1, -.06), .014, 6, tint="gold"), beam(m, "brass", (-.03, -.06, .035), (.03, -.06, .035), .014, .012, bevel=0, tint="gold")
    with m.at(0, -out):
        patches(m, "spall", x - w / 2 + .05, x + w / 2 - .05, 0, h * .6, .5), stain(m, "moss", x - w * .25, .36, .8, .9, .9), stain(m, "moss", x + w * .2, .5, .9, .9, .6)


def crates(m, x, y, kinds, turn=0.):
    """Crates on one another, from the ground up: a prop's name for each, or the paint of a plastic one for bottles."""
    z = 0.
    for name in kinds:
        if name in props.PROPS:
            props.prop(m, name, x + m.rnd(-.03, .03), y, z, turn=turn + m.rnd(-7, 7), light=True)
        else:
            empties(m, x + m.rnd(-.02, .02), y, z, name, turn + m.rnd(-6, 6))
        z += props.top(name) if name in props.PROPS else .27


def gas(m, x, h=1.15, tint="silver"):
    """A tall gas bottle by the kitchen wall, its valve, and the hose into the house. 120 triangles, fittings.gas_bottles takes 250 for each."""
    lathe(m, "gloss", [(.14, 0), (.17, .03), (.17, h - .22), (.13, h - .09), (.05, h - .03), (.05, h)], x, -.24, 0, 9, limit=50, tint=tint)
    lathe(m, "gloss", [(.085, h - .05), (.085, h + .1), (.06, h + .13), (0, h + .13)], x, -.24, 0, 8, limit=50, tint=tint)
    tube(m, "rubber", [(x, -.24, h + .08), (x + .1, -.14, h + .2), (x + .12, .01, h + .12)], .012, 5, end="none", tint="charcoal")


def keg(m, x, y, z=0., tint="silver"):
    """A steel beer barrel. 110 triangles."""
    line = [(.15, .0), (.19, .02), (.19, .06), (.2, .1), (.2, .3), (.215, .31), (.2, .33), (.2, .5), (.19, .55), (.19, .6), (.15, .6), (.14, .54), (0, .54)]
    lathe(m, "chrome", line[1::2] + [(0, .54)], x, y, z, 10, limit=50, tint=tint)


# paint ---------------------------------------------------------------------------------------------------------------------

def rum_ad(m, x, z):
    """Painted between the windows upstairs when the house still bottled its own, to be read from the harbour, and never painted out."""
    onwall(m, [("oxblood", field(m, 6.3, 2.3, x, z)), ("cream", words("RON", "heavy", .95, x - 1.1, z + .42, .03) + words("TORMENTÍN", "block", .5, x - 1.1, z - .48, .03)),
               ("yellow", words("tres años en roble", "script", .2, x - 1.1, z - .95, .04))] + art("pelican", x + 2.05, z, 1.95), .97, 1.5, swing=.06)


def straw_ad(m, x, z):
    """A hat that has seen more suns than its owner."""
    sun = [[circle(.78, 24, x + 2.35, z + .1)]] + [[ray(x + 2.35, z + .1, .88, 1.16, a)] for a in np.arange(0, 360, 20)]
    hat = [[np.concatenate([_arc(x + 2.35, z - .18, .98, .2, 180, 360), _arc(x + 2.35, z - .18, .98, .09, 0, 180)])], [np.concatenate([_arc(x + 2.35, z - .14, .5, .62, 0, 180), [(x + 1.85, z - .14), (x + 2.85, z - .14)]])]]
    onwall(m, [("teal", field(m, 6.9, 2.35, x, z)), ("yellow", sun), ("cream", hat + fitted("SOMBREROS", "slab", 4.2, .62, x - 1.1, z + .5, .05)), ("coral", [[oblong(1.0, .13, x + 2.35, z - .05)]]),
               ("white", fitted("PALMA Y PAJA", "block", 3.6, .36, x - 1.1, z - .2, .05) + fitted("straw hats · bags · baskets", "block", 4., .2, x - 1.1, z - .78, .09))], .96, 1.7, swing=.05)


def time_ad(m, u):
    """It is always twenty past ten on this wall: what is painted in one of its blind arches."""
    cz, r, half = u.spring + .2, u.w * .315, u.w / 2 - .13
    turn = lambda a, r0, r1, w: ray(0, cz, r0, r1, a, w)
    onwall(m, [("navy", [[np.array([(half, .34), *u.line(-.13), (-half, .34)])]]), ("gold", [[circle(r, 26, 0, cz)]]), ("cream", [[circle(r * .88, 26, 0, cz)]]),
               ("navy", [[turn(a, r * .68, r * .82, .034)] for a in range(0, 360, 30)] + [[turn(145, -.08, r * .5, .05)], [turn(30, -.1, r * .74, .034)]]),
               ("cream", fitted("¿QUÉ HORA ES?", "roman", half * 1.72, .22, 0, 1.17, .03)), ("gold", words("La que diga", "script", .19, 0, .9, .05) + fitted("ALMIRANTE", "roman", half * 1.72, .26, 0, .56, .03))], .985, 1.3, swing=.03)


def marlin_ad(m, x, z):
    """The fish that gave the bar its name, longer than a car and painted straight on the wall: whoever caught it was left-handed, and never said where.
    x is the fish, z the sea it jumps from."""
    a, b = x - 3.95, x + 7.06
    crests = lambda count, high, low: [[np.array([(a, low), (b, low), *((b - (k + t) / count * (b - a), high + .25 * (1 - math.sin(math.pi * t)) ** 1.3) for k in range(count) for t in (0, .1, .26, .5, .74, .9)), (a, high + .1)])]]
    fish = [(p, [[(q * (-1, 1) + (2 * x, 0))[::-1] for q in loops] for loops in word]) for p, word in art("marlin", x, z + 1.5, 3.4)]
    arrow = np.array([(0, -.07), (.5, -.07), (.5, -.18), (.8, 0), (.5, .18), (.5, .07), (0, .07)])
    onwall(m, [("teal", crests(10, z + .28, z)), ("aqua", crests(13, z + .08, z + .004)), *fish, ("cream", fitted("CERVEZA", "retro", 3.9, .78, x + 4.4, z + 2.1, .025) + fitted("FRÍA", "retro", 2., .78, x + 3.45, z + 1.16, .025)),
               ("yellow", words("a la vuelta", "script", .34, x + 5.45, z + 1.3, .04) + [[arrow + (x + 5., z + .93)]])], .93, 1.7, swing=.07, base=2)


def syrup_ad(m, x, z, w=3.9, h=2.1, edge=.15):
    """Doña Inés's own, against coughs and other people's husbands: a picture of glazed tiles that her grandfather had sent from Seville."""
    m.quads("azulejo", [[(x + k * w / 2, -.012, z + v * h / 2) for k, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], [[(0, 0), (w, 0), (w, h), (0, h)]])          # whole tiles all round
    face(m, "tiles", x - w / 2 + edge, z - h / 2 + edge, x + w / 2 - edge, z + h / 2 - edge, -.017, tint="white")
    for a, b in zip(ring := [(x + k * w / 2, z + v * h / 2) for k, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ring[1:] + ring[:1]):
        beam(m, "gloss", (a[0], -.01, a[1]), (b[0], -.01, b[1]), .06, .05, up=(0, -1, 0), bevel=.01, hide="b", end="flat", tint="navy")
    b = x - 1.3
    glass = np.array([(-.27, -.72), (.27, -.72), (.27, .2), (.1, .4), (.1, .58), (-.1, .58), (-.1, .4), (-.27, .2)]) + (b, z)
    cross_ = np.array([(.06, .2), (.06, .06), (.2, .06), (.2, -.06), (.06, -.06), (.06, -.2), (-.06, -.2), (-.06, -.06), (-.2, -.06), (-.2, .06), (-.06, .06), (-.06, .2)])[::-1] * .8 + (b, z - .22)
    writing.flat(m, "gloss", [("#3d5f9e", [[glass]]), ("white", [[oblong(.46, .56, b, z - .22)]]), ("navy", [[oblong(.27, .13, b, z + .645)], [cross_]] + fitted("JARABE", "slab", 2.2, .5, x + .5, z + .46, .03)),
                              ("#3d5f9e", fitted("Doña Inés", "script", 2.1, .5, x + .5, z - .1, .035)), ("navy", fitted("para la tos y el mal de amores", "plain", 2.3, .2, x + .5, z - .62, .045))], -.021)


def _arc(x, z, rx, rz, a0, a1, n=12):
    t = np.radians(np.linspace(a0, a1, n))
    return np.stack([x + rx * np.cos(t), z + rz * np.sin(t)], -1)


# the three sides of each house ------------------------------------------------------------------------------------------

def bodega(m, look):
    """Behind the bodega they roll in barrels, and make what the best ones hold."""
    with side(m, 1):
        rum_ad(m, at(1, 0), 5.5), onwall(m, [("oxblood", fitted("ENTRADA DE BARRILES", "block", 2.5, .2, at(1, .5), 3.08, .05))], .985, swing=.03), swan(m, at(1, .5), 3.5, tint="charcoal"), plaque(m, "no_parking", at(1, -1.1), 1.9, .42)
        pipes(m, at(1, -6.7)), cooler(m, at(1, -6.), 3.1)
        conduit(m, [(at(1, 4.1), 0, 3.4), (at(1, 4.1), 0, 1.35), (at(1, 4.1), 0, .3)], boxes=(1,))
    with side(m, -1):
        pipes(m, at(-1, -6.7))
        vent(m, at(-1, -3.2), 0, 2.9), bulkhead(m, at(-1, .6), 0, 2.6, cage=False, age=.7), hoist(m, at(-1, -1.1))
    with rear(m):
        stoop(m, 2.6), hood(m, 2.6, 2.5), bulkhead(m, 3.5, 0, 2.1, cage=False, age=.6)
        soil(m, 7.2, 7.6, ((7.8, 4.6), (6.7, 1.02)))
        gas(m, 1.5), stain(m, "soot", 3.75, 2.2, 1.1, 1.9, .8), meterbox(m, 9.42, 1.55)
    still(m, -1.3, -7.36)
    for k, (x, y) in enumerate(((1.1, -7.38), (1.9, -7.4), (2.75, -7.36))):
        props.prop(m, "barrel", x, y, 0, turn=40 * k, size=.88, light=True)
    crates(m, 3.75, -7.3, ("crate_wood", "crate_wood"))


def straw(m, look):
    """Palm leaves hang to dry on the back wall before they are plaited."""
    with side(m, -1):
        straw_ad(m, at(-1, .1), 2.3), pipes(m, at(-1, -6.75), z1=EAVE - .25)
    with side(m, 1):
        pipes(m, at(1, -6.75), z1=EAVE - .25), meterbox(m, at(1, 3.7)), vent(m, at(1, -2.2), 0, 3.2), cooler(m, at(1, -3.3), 5.05)
        onwall(m, [("coral", fitted("NO ESTACIONAR", "block", 1.15, .15, at(1, 2.45), 1.85, .05))], .95), swan(m, at(1, 1.9), 3.1), ladder(m, at(1, -2.9), at(1, 1.5), 2.35), mats(m, at(1, -.6), 4)
    with rear(m):
        stoop(m, 7.6, 1.3), hood(m, 4.5, 3.14, 8., .72, "#b9bdb8", rise=.26), tinlamp(m, 6.85, -.42, 2.8, .32, .13)
        palms(m, .5, 4.4, 3.0), soil(m, 6.2, 7., ((5.75, 5.25), (5.9, 1.15)))
    props.prop(m, "crate_wood", -4.3, -7.3, 0, turn=8, light=True)
    baskets(m, -.1, -7.34, .02, 3, .24), baskets(m, -.66, -7.32, .02, 1, .2, "tan")
    props.prop(m, "bin", 4.3, -7.36, 0, turn=4, light=True), chair(m, -1.5, -7.4, .01, 172)
    with m.at(-4.55, -7.33, .35):
        gardens.potted(m, "aloe", plain=True)


def palms(m, x0, x1, z, gap=.4):
    """Sheaves of palm leaf head down on a line, green ones and dry ones. 40 triangles each."""
    rod(m, "rope", (x0, -.16, z), (x1, -.16, z), .008, 4)
    for x in (x0, x1):
        beam(m, "iron", (x, 0, z), (x, -.2, z), .03, .03, bevel=0)
    for x in np.arange(x0 + .25, x1 - .1, gap):
        h, tone = m.rnd(.75, 1.1), m.pick(("#dccb8c", "#b3bd78", "#e6d9a6", "#98a866"))
        with m.at(x, -.16, z, lean=m.rnd(-6, 6)):
            line = [(.06, .02), (.03, -.1), (.11, -h * .5), (.17, -h * .88), (.13, -h), (0, -h * .93)]
            lathe(m, "wicker", [(r, v) for r, v in line[::-1]], seg=5, limit=40, tint=tone, vary=.1)


def jewels(m, look):
    """Bars, a camera, a lamp that never goes out: what the back of a house looks like that has something to lose."""
    with side(m, 1):
        pipes(m, at(1, -6.7), z1=EAVE - .3), plaque(m, "camera", at(1, .85), 1.9, .36), swan(m, at(1, 2.55), 3.32, tint="navy")
        conduit(m, [(at(1, 4.2), 0, 3.5), (at(1, 4.2), 0, 1.6), (at(1, 4.2), 0, .2)], boxes=(1,))
    with side(m, -1):
        pipes(m, at(-1, -6.7), z1=EAVE - .3), meterbox(m, at(-1, 3.5)), cooler(m, at(-1, -1.5), 2.85), cooler(m, at(-1, -2.6), 2.85), sundial(m, at(-1, 0), 5.6)
        spot(m, at(-1, 0), 3.66, .5)          # so that the hour can be read at night
    with rear(m):
        stoop(m, 4.6, 1.5), spot(m, 4.6, 2.85, .2, down=True), plaque(m, "camera", 5.55, 1.7, .4)
        props.prop(m, "camera", 5.55, -.12, 2.75, turn=200, light=True)
        box(m, "steel", (2.2, -.22, 2.5), (2.75, 0, 3.05), bevel=.014, hide="f", tint="white"), stain(m, "rustrun", 2.45, 2.5, .2, .9, .6)          # the alarm, whose bell everyone has learned to ignore
        conduit(m, [(2.5, 0, 2.5), (2.5, 0, .3)])
    props.prop(m, "bin", -3.9, -7.37, 0, turn=-5, light=True), props.prop(m, "bin", -3.3, -7.36, 0, turn=6, light=True), props.prop(m, "chair_cafe", 1.3, -7.35, 0, turn=150, light=True)
    props.prop(m, "carton", -2.6, -7.4, 0, turn=12, light=True)


def bar(m, look):
    """Empties, barrels, a duct black with other people's suppers. The cook sits out here between eleven and twelve."""
    with side(m, 1):
        marlin_ad(m, at(1, -2.5), .99), swan(m, at(1, -.15), 3.62, tint="teal"), pipes(m, at(1, -6.75), z1=EAVE - .25)
    with side(m, -1):
        pipes(m, at(-1, -6.75), z1=EAVE - .25), cooler(m, at(-1, -5.4), 2.75), ghost(m, at(-1, -.75))
        posted(m, at(-1, 3.15), 1.6, 1., .9, 3, ("poster_music", "poster_regatta", "poster_crab"))
    with rear(m):
        stoop(m, 1.9, 1.3), hood(m, 1.9, 2.5, tint="#9c6a4a", trim="teal"), bulkhead(m, 2.85, 0, 2.2, cage=False, age=.9)
        flue(m, 6.6, 2.7, 6.75), soil(m, 6.1, 7., ((5.6, 5.12), (5.6, 1.1))), cooler(m, 3.85, 2.9)
        gas(m, 3.3), gas(m, 3.68, tint="chalk"), meterbox(m, .6, 1.6)
    for x, y in ((3.9, -7.36), (4.4, -7.33), (4.15, -7.36)):
        keg(m, x, y, .6 if x == 4.15 else 0)
    crates(m, 2.9, -7.3, ("red", "yellow")), crates(m, 2.35, -7.33, ("royal",))
    props.prop(m, "bin", 1.3, -7.36, 0, turn=6, light=True), props.prop(m, "binbag", .7, -7.38, 0, light=True), props.prop(m, "chair_plastic", -4.35, -7.38, 0, turn=185, light=True)


def pharmacy(m, look):
    """The white roof fills a cistern, as it did before there were taps, and the patients still say that the water cures more than the syrup."""
    with side(m, 1):
        syrup_ad(m, at(1, 2.25), 2.05), swan(m, at(1, 2.25), 3.2), pipes(m, at(1, -6.72))
    with side(m, -1):
        pipes(m, at(-1, -6.72)), meterbox(m, at(-1, 3.7)), vent(m, at(-1, 2.3), 0, 2.9), cooler(m, at(-1, .85), 4.95), herbs(m, at(-1, -.7), at(-1, -3.8), 1.)
        conduit(m, [(at(-1, 3.1), 0, 3.5), (at(-1, 3.1), 0, .2)])
    with rear(m):
        cistern(m, 1.2), pipes(m, .72, 1.3, EAVE - .1)
        stoop(m, 8.2), hood(m, 8.2, 2.5, tint="white"), bulkhead(m, 7.3, 0, 2.2, cage=False, age=.4)
        bottles(m, 3.12, 1.72), soil(m, 6.9, 7.4, ((6.3, 5.), (5.4, 1.15)))
    for k, plant in enumerate(("aloe", "geranium", "fern")):
        with m.at(1. + k * .5, -7.33):
            gardens.potted(m, plant, plain=True)
    bench(m, -.6, -7.3, 0, 1.4, 180, "white"), props.prop(m, "bin", 4.35, -7.36, 0, light=True)


BACKS = dict(bodega=bodega, straw=straw, jewels=jewels, bar=bar, pharmacy=pharmacy)

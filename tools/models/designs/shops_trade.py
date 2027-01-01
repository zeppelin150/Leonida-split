"""What each shop of the port sells, and how it says so: its front under the arcade, its goods out on the walk, its name on the house. One to five.

The shop's wall is drawn in its own frame: x from 0 at the left to 10, z up from the ground, the walk at .1; outside is -y. Things stand close to it,
so that the walk stays free, and the door is always in the middle, as the stand-in has it.
"""
from parts import props, windows
from parts.doors import Door
from parts.fittings import string_lights
from parts.furniture_light import bench
from parts.rooms import one_room, pane, row
from parts.shopfront import LINE, Opening, front
from parts.signs import neon
from parts.signs_more import notice
from parts.wear import band, stain
from shop import letters as writing
from shop.solids import beam, box, panel

from .shops_goods import bag, barstool, baskets, cards, cross, empties, hat, pegs, plaque, scissorgate, showglobe, spices, taproom, watch
from .shops_openings import brow, showcase
from .shops_shell import CEILING, DECK, FRONT, WALK, WALL, clear, den, opened, part, sealed, street, view
from .shops_signs import cask, field, fitted, letters, nameboard, onwall, pricelist, swinging, words
from .shops_wares import tiers


def wall(m, look, things, age=None, **how):
    """The shop's wall under the arcade with its openings: (x, unit), all standing on the walk, or (x, unit, height over it)."""
    shape = [(0, WALK), (10, WALK), (10, CEILING + .03), (0, CEILING + .03)]
    put = [(t[0], WALK + (t[2] if len(t) > 2 else 0), t[1]) for t in things]
    opened(m, look, shape, put, tint=look.inner, age=look.age * .6 if age is None else age, kind="stucco", damp=look.damp, sound=look.damp == "clean", **how)          # who scrubs his steps mends his plaster too
    for a, b in ((.002, .05), (9.95, 9.998)):          # a bead up its two free ends, past which one would see the tiles and papers on it from behind
        box(m, "stucco", (a, -.036, WALK), (b, 0, CEILING), bevel=0, hide="ftb", tint=look.inner)
    if look.damp == "rising":
        _tide(m, clear(0, 10, 1., [u.hole(x, z) for x, z, u in put]))


def _tide(m, spots):
    """Salt water in the ground climbs highest where no joinery stands before the wall: dark at the foot, with half of each mark hidden below the walk."""
    for a, b in [s for s in spots if s[1] - s[0] > .8]:
        w = min(b - a, m.rnd(.8, 1.3))
        x = m.rnd(a + w / 2, b - w / 2)
        up = m.rnd(.4, .6)
        stain(m, "moss", x, WALK + up, w, up * 1.9, .55), stain(m, "blot", x, WALK + up + .5, w * .95, 1.3, .55)


def shop(w, h=2.75, **how):
    """A whole front as an opening, with a bead under each of its windows where the glass meets the sill, and strips behind the gaps round its door. into says
    which part of the room one sees through the door, 0 at its left end to 1."""
    def draw(m, w, h, rows=(), cloth="oxblood", drape=None, into=.5, **how):
        front(m, w, h, **how)
        _doorglass(m, w, h, into, **how)
        half, door, low = w / 2, (how.get("wide") or (1.7 if how.get("double") else .95)) / 2, how.get("riser", .5) + .045
        for a, b in ((-half, -door), (door, half)):
            beam(m, "gloss", (a + .03, .045, low), (b - .03, .045, low), .045, .07, up=(0, -1, 0), bevel=.006, cut=3., end="none", tint=how.get("trim", "teal"))
            brow(m, a + .03, b - .03, h - how.get("transom", .42) - .035, how.get("trim", "teal"))
            if rows:
                tiers(m, a + .1, b - .1, low + .006, rows, cloth, drape)
        for s, way in ((-1, 1), (-1, -1), (1, 1), (1, -1)):          # over the cheeks of door and windows, which lie back to back in one plane
            x, near = s * door, s * (door - way * .0014)
            m.quads("gloss", [[(p, y, .012), (near, q, .012), (near, q, h), (p, y, h)][::-s * way] for p, y, q in ((x, 0, .003), (near, .003, .13))], tint=how.get("trim", "teal"))
        side, top = door - .07, h - how.get("transom", .42) - .035
        for a, b in (((side, .02), (side, top)), ((-side, .02), (-side, top)), ((-side, top), (side, top)), *([((0, .02), (0, top))] if how.get("double") else ())):
            beam(m, "gloss", (a[0], .085, a[1]), (b[0], .085, b[1]), .05, .012, up=(0, -1, 0), bevel=0, cut=3., end="none", tint=how.get("trim", "teal"))
    return Opening(w, h, draw, **how)


def _doorglass(m, w, h, into, room="shop", wide=None, double=False, riser=.5, transom=.42, **_):
    """The room behind the door's own glass, as large as life. The front stretches one picture over all of its windows, and turns it upside down below their
    sills: behind goods nobody sees that, but the door is where one looks."""
    half, low, top = (wide or (1.7 if double else .95)) / 2, riser + .03, h - transom - .035
    far = half - .14
    with one_room(m, (-w / 2, low, w / 2, h)):
        place = view(m, room, 2 * half, top, into)
        for a, b in ((-far, -.074), (.074, far)) if double else ((-far, far),):
            pane(m, place, a, .137, b, top - .077, (-half, .05, half, top), LINE - .004, .95)


def dado(m, holes, stuff="azulejo", high=1., tint=None, cap="white"):
    """Tiles along the foot of the shop's wall, between its openings, with a rounded row on top."""
    with street(m, WALL):
        stops = [0., *(v for h in holes for v in h), 10.]
        for a, b in zip(stops[::2], stops[1::2]):
            panel(m, stuff, [(a, WALK), (b, WALK), (b, WALK + high), (a, WALK + high)], y=-.014, cut=.9, tint=tint)
            beam(m, "gloss", (a, -.014, WALK + high), (b, -.014, WALK + high), .05, .04, up=(0, -1, 0), bevel=.01, hide="b", tint=cap)
            band(m, "splash", a, b, WALK, .45, .6, -.015)


def over_the_walk(m, x, y=5.5):
    """A hook in the ceiling for a sign that is read from under the arcade; x as along the wall."""
    return m.at(5 - x, y, CEILING - .16, turn=90)


# one: rum and spices -----------------------------------------------------------------------------------------------------

def bodega(m, look):
    """Rum and spices, wholesale and by the glass: barrels at the door, sacks of pepper and turmeric, a champion at dominoes."""
    with street(m, WALL):
        wall(m, look, [(5, shop(6.5, double=True, wide=1.5, room="grocer", into=.04, goods=("shopflask", "shopcrock", "carton"), rows=((("shopflask",), .24, .5), (("shopflask", "shopflask", "shopcrock"), .28, .6)),
                                trim="#467f5f", tint="#467f5f", riser=.62, transom=.46, cards=("open", "poster_music")))])
        onwall(m, [(look.ink, words("RON · ESPECIAS · TABACO · CAFÉ", "block", .2, 5, 3.17, .035))], .98, swing=.04)
        notice(m, "poster_domino", .98, 1.95, hold="paper")
        pricelist(m, 9.08, 2.0, .68, .88, "Hoy", (("ron blanco", "4"), ("ron añejo", "9"), ("pimienta", "1"), ("canela", "2"), ("café", "3")))
        for x, size in ((.62, .86), (1.38, .9)):
            props.prop(m, "barrel", x, -.4, WALK, turn=m.rnd(0, 360), size=size, light=True)
        row(m, 1.14, 1.62, -.42, WALK + .78, ("bottle",), .31)
        spices(m, 8.66, -.32, WALK, 3)
    with over_the_walk(m, 3.05):
        swinging(m, "RON", .86, .5, "añejo", "slab")
    with street(m):
        letters(m, "LA BODEGA", .42, 5, 4.3, "slab", look.ink, "#3d1512"), cask(m, .34, 5.5, "RON")


# two: straw hats and bags ----------------------------------------------------------------------------------------------------

def straw(m, look):
    """Everything here was plaited by hand in the back room, and most of it hangs outside."""
    show = dict(trim=look.shut, tint="white", riser=.55, room="shop", transom=.4)
    with street(m, WALL):
        wall(m, look, [(2.55, Opening(2.5, 2.5, showcase, goods=("shopcloth",), rows=((("shopcloth", "boater"), .12, .2), (("boater",), .42, .3)), cloth="coral", **show)), (5, Door(1.5, 2.5, "glass", look.shut, double=True, transom=.42, step=False, room=part("shop", .655, .82), extra=sealed)),
                       (7.45, Opening(2.5, 2.5, showcase, goods=("shopcloth",), rows=((("boater", "shopcloth", "shopcloth"), .1, .3), (("boater",), .46, .34)), cloth="sky", **show))])
        pegs(m, .12, 1.22, 2.4, .36, lambda x, k: hat(m, x, 2.28, -.05, band=("navy", "coral", "teal")[k]))
        pegs(m, .12, 1.22, 1.62, .36, lambda x, k: bag(m, x, 1.62, -.05, .3, tint=("straw", "tan", "sand")[k], band=("coral", "teal", "navy")[k]))
        pegs(m, 8.8, 9.9, 2.4, .36, lambda x, k: bag(m, x, 2.4, -.05, .28, .25, ("sand", "straw", "tan")[k], ("royal", "coral", "bottle")[k]))
        pegs(m, 8.8, 9.9, 1.5, .36, lambda x, k: hat(m, x, 1.38, -.05, .165, ("bone", "straw", "tan")[k], ("oxblood", "navy", "coral")[k]))
        baskets(m, .5, -.32, WALK, 4, .27), baskets(m, 1.08, -.27, WALK, 2, .2, "tan"), baskets(m, 9.3, -.3, WALK, 3, .25, "sand")
    with over_the_walk(m, 3.9):
        swinging(m, "SOMBREROS", 1.1, .44, "de palma real", "block", "white", look.shut, "cream")
    with street(m, FRONT + .03):
        nameboard(m, "PALMA Y PAJA", 5.6, .58, 5, 3.42, "slab", "navy", "cream", look.shut, None, high=.56, free=True)


# three: watches and jewels -----------------------------------------------------------------------------------------------------

def jewels(m, look):
    """Watches, and the rings of people who had to sell them. Steel gates at noon, and a brass rail that somebody polishes."""
    show = dict(trim="#3a5484", tint="#3a5484", riser=.78, room="jewels", transom=.5)          # navy, as light as it has to be to stay blue in the shade
    with street(m, WALL):
        wall(m, look, [(5, shop(7.1, 2.8, double=True, wide=1.48, goods=("timepiece",), rows=((("timepiece", "timepiece", "shopbox"), .15, .2), (("bust",), .32, .1)),
                                drape="navy", cards=(), **show))], .2)
        for x, side in ((2.85, 1), (7.15, -1)):
            with m.at(x, -.03, WALK):
                scissorgate(m, 2.75, 2.3, .74, "silver", side)
        for x in (.72, 9.28):
            with m.at(x, 0, 0):
                box(m, "marble", (-.42, -.03, WALK), (.42, .02, 2.9), bevel=.012, cut=1., hide="f", tint="white")
                if x > 5:
                    plaque(m, "camera", 0, 1.62, .34, y=-.031)
                else:
                    writing.flat(m, "brass", [("gold", fitted("10 a 1", "roman", .46, .1, 0, 1.78, .05) + fitted("4 a 7", "roman", .46, .1, 0, 1.6, .05))], -.034)
        box(m, "paint", (1.5, -.03, 2.98), (8.5, 0, 3.36), bevel=.006, hide="f", cut=1.4, tint=look.ink)
        writing.flat(m, "gloss", [("#e8cb80", fitted("RELOJES  ·  JOYAS  ·  ORO", "roman", 5.4, .2, 5, 3.17, .02))], -.034)
    with over_the_walk(m, 5.):
        watch(m, hands=look.ink)
    with street(m):
        letters(m, "ALMIRANTE", .38, 5, 4.32, "roman", "gold", "#6e531f", deep=.04, off=.02, run=.2, stuff="brass", fine=.03)


# four: a bar -----------------------------------------------------------------------------------------------------------------------

def bar(m, look):
    """A counter open to the walk, louvred doors that never shut, and a marlin over them who is left-handed."""
    with street(m, WALL):
        wall(m, look, [(2.5, Opening(2.9, 1.25, taproom, tint=look.shut, trim="cream"), 1.08), (5, Door(1.5, 2.45, "panel", look.shut, double=True, step=False, ajar=58., extra=den("bar", more=.15))),
                       (7.6, Opening(2.1, 2.45, showcase, trim=look.shut, tint=look.shut, riser=.95, room="bar", transom=0.))], .8)
        for k, x in enumerate((1.5, 2.5, 3.45)):
            barstool(m, x, -.66 - .06 * (k == 1), WALK)
        notice(m, "bar_menu", 9.42, 1.75, .82, hold="frame", trim="oxblood"), notice(m, "chalk_happy", .5, 1.75, .6, hold="frame")
        notice(m, "poster_marlin", 6.12, 1.85, .44, hold="paper", lean=-2)
        empties(m, 9.3, -.25, WALK, "red", 6), empties(m, 9.28, -.26, WALK + .27, "yellow", -4)
        with m.at(0, 0, 0):
            neon(m, "BAR", .34, "red", "tube", 7.6, 2.95, ring="yellow")
    string_lights(m, [(-4.7, 6.55, 3.3), (-1.6, 6.55, 3.3), (1.6, 6.55, 3.3), (4.7, 6.55, 3.3)], .16, .5, plain=True)
    with street(m, FRONT + .02):
        nameboard(m, "EL MARLÍN ZURDO", 6., .56, 5, DECK - .42, "retro", "yellow", look.shut, "cream", None, high=.58, age=.9, free=True)


# five: a pharmacy -------------------------------------------------------------------------------------------------------------------

def pharmacy(m, look):
    """Doña Inés has the keys, the scales and everybody's secrets."""
    show = dict(trim="white", tint="seafoam", base="tiles", riser=.6, room="pharmacy", transom=.46)
    with street(m, WALL):
        wall(m, look, [(5, shop(7.4, 2.75, goods=("shopbox",), rows=((("shopflask", "shopcrock"), .2, .9), (("shopcrock", "shopflask", "shopflask"), .27, .7)), cloth="seafoam", wide=1.03, cards=("open", "lost_parrot"), **show))], .25)
        onwall(m, [(look.ink, words("RECETAS · PERFUMES · AGUA DE AZAHAR", "plain", .17, 5, 3.13, .035))], .98, swing=.04)
        notice(m, "poster_regatta", .66, 1.9, hold="paper"), cards(m, 9.32, 1.25, .54)
        bench(m, 9.28, -.25, WALK, 1.2, 180, "white")
        for x, tint in ((1.75, "#2f8f62"), (8.25, "#b5532a")):
            showglobe(m, x, WALK + .66, .3, tint, .62)
    dado(m, [(1.3, 8.7)])
    with over_the_walk(m, 3.3):
        swinging(m, "", .74, .74, None, tint="white", trim=look.shut, picture="palm", oval=True)
    with street(m):
        onwall(m, [("bottle", field(m, 9.2, .57, 5, 4.375, .006)), ("cream", words("FARMACIA", "slab", .34, 5, 4.37, .025)),
                   ("yellow", words("Doña Inés", "script", .32, 1.75, 4.39, .03) + words("desde 1891", "script", .28, 8.3, 4.38, .035))], 1.04, 1.1, swing=.09)
        cross(m, 9.3, 5.2, .78, .52)
        for a, b in ((.2, 3.33), (3.33, 6.67), (6.67, 9.8)):          # canvas between the columns against the evening sun
            windows.awning(m, b - a - .24, .8, .42, "white", look.shut, x=(a + b) / 2, z=3.36, y=0)
            box(m, "paint", (a + .1, -.05, 3.335), (b - .1, .01, 3.395), bevel=0, hide="f", cut=2., tint=look.iron)          # the rail it hangs from


TRADES = dict(bodega=bodega, straw=straw, jewels=jewels, bar=bar, pharmacy=pharmacy)

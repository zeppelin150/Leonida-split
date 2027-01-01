"""What each shop of the port sells, and how it says so, continued: six to ten. See shops_trade."""
import math

import numpy as np

from parts import gardens, props
from parts.doors import Door
from parts.fittings import tube_light
from parts.mouldings import face
from parts.rooms import cloth, pane
from parts.shopfront import LINE, Opening, shutter
from parts.signs_more import notice
from parts.wear import band, stain
from shop import letters as writing
from shop.outline import circle, oblong
from shop.solids import beam, box, lathe, plate, rod

from .shops_goods import airtank, bolts_of_cloth, chair, gowned, jacketed, machine, pegs, plaque, scissors, table
from .shops_openings import showcase
from .shops_shell import DECK, FRONT, WALK, WALL, den, part, sealed, street, view
from .shops_signs import fitted, flower, letters, nameboard, onwall, pricelist, swinging
from .shops_trade import over_the_walk, shop, wall
from .shops_wares import tee, wetsuit


# six: a tailor -----------------------------------------------------------------------------------------------------------

def tailor(m, look):
    """Suits for weddings, trials and funerals, ready by Friday."""
    with street(m, WALL):
        wall(m, look, [(5, shop(6.9, 2.75, goods=("shopcloth",), trim="#46609a", tint="#46609a", riser=.5, room="shop", into=.5, transom=.46, double=True, wide=1.5, cards=("notice",)))], .3)
        for x, tint, tie in ((2.2, "navy", "oxblood"), (3.35, "#a8987a", "navy"), (6.7, "#a9c4d6", None), (7.9, "cream", None)):
            jacketed(m, x, .36, WALK + .53, tint, tie, m.rnd(1.36, 1.46), m.rnd(-25, 25))
        bolts_of_cloth(m, .12, -.24, WALK, 9, .95), jacketed(m, 9.25, -.34, WALK, "#8d9199", "gold", 1.5, 12, (1,))          # whose other sleeve has been promised since Easter
        writing.flat(m, "gloss", [("#f1d68c", [q for word, x in (("LANA", 2.24), ("SEDA", 3.56), ("HILO", 6.44), ("PAÑO", 7.76)) for q in fitted(word, "roman", .8, .2, x, 1.56, .03)])], LINE - .004)          # one word to each pane
        onwall(m, [(look.ink, fitted("TRAJES A MEDIDA", "roman", 3.6, .2, 5, 3.14))], .99, swing=.03)
        pricelist(m, 9.16, 2.2, .6, .72, "Arreglos", (("ruedo", "3"), ("mangas", "4"), ("botón", "gratis"), ("milagros", "aparte")), "navy", "cream", "gold")
    with over_the_walk(m, 3.4):
        swinging(m, "SASTRE", .86, .5, "desde 1926", "roman", "cream", look.shut, "gold")
    with street(m):
        letters(m, "EL DEDAL", .44, 6.35, 4.32, "roman", "gold", "#6e531f", deep=.05, off=.02, run=.3, fine=.03, stuff="brass")
        scissors(m, 9.1, 3.86, .95, -.09)


# seven: a café -------------------------------------------------------------------------------------------------------------

def cafe(m, look):
    """Aunt Remedios pours the coffee herself and remembers what you owe."""
    window = dict(trim="#3f7a58", tint="#3f7a58", riser=.72, room="cafe", transom=.4)
    cakes = dict(window, goods=("loaf",))
    with street(m, WALL):
        wall(m, look, [(2.45, Opening(2.7, 2.45, showcase, **window)), (5, Door(1.5, 2.5, "glass", window["trim"], double=True, transom=.4, step=False, ajar=72., extra=den("cafe", at=.42))), (7.55, Opening(2.7, 2.45, showcase, **cakes))], .45)
        writing.flat(m, "gloss", [("cream", [q for word, x in (("CAFÉ", 1.79), ("CHURROS", 3.11), ("PAN", 6.89), ("DULCES", 8.21)) for q in fitted(word, "retro", .98, .24, x, 1.95, .03)])], LINE - .006)          # one word to each pane
        onwall(m, [(look.ink, fitted("pan caliente", "script", .8, .2, .56, 1.9, .03) + fitted("6 AM · 4 PM", "block", .6, .1, .56, 1.68, .05))], .97, swing=.04), notice(m, "chalk_specials", 9.43, 1.78, .6, hold="frame")
        for x in (2.35, 7.7):
            table(m, x, -.44, WALK)
            chair(m, x - .6, -.42, WALK, 90 + m.rnd(-15, 15)), chair(m, x + .6, -.4, WALK, -90 + m.rnd(-15, 15))
        for x, text in ((2.3, "CAFÉ COLADO"), (7.7, "TOSTADAS · JUGOS")):
            onwall(m, [(look.shut, fitted(text, "retro", 2.7, .21, x, 3.1, .05))], .98, swing=.04)
    for x, plant, size in ((-4.5, "areca", .62), (4.45, "croton", 1.)):          # a palm of full size would hang over half the walk
        with m.at(x, WALL + .3, WALK, size=size):
            gardens.potted(m, plant, plain=True)
    with over_the_walk(m, 3.55):
        swinging(m, "CAFÉ", .9, .5, "con leche", "retro", "cream", "oxblood", "yellow")
    with street(m, FRONT + .01):
        nameboard(m, "CAFÉ TÍA REMEDIOS", 4.7, .62, 5, 4.06, "retro", "oxblood", "cream", look.shut, high=.56, free=True)


# eight: a dive shop ------------------------------------------------------------------------------------------------------------

def dives(m, look):
    """Air, hooks and bad advice about the currents. The roller door is half up because the compressor is running."""
    with street(m, WALL):
        wall(m, look, [(2.3, Opening(3.4, 2.5, rack, goods=("shopbox",), metal=True, trim="silver", tint=look.shut, base="tiles", riser=.45, room="dive", transom=0.)),
                       (5, Door(1.1, 2.15, "glass", look.shut, transom=.35, step=False, room=part("dive", .36, .62), extra=sealed)), (7.75, Opening(2.9, 2.5, garage, tint=look.shut))], .7)
        for x, tint in ((5.86, "yellow"), (6.08, "silver"), (9.4, "yellow"), (9.62, "yellow"), (9.84, "orange")):
            airtank(m, x, -.16, WALK, tint)
        pegs(m, 4.04, 4.44, 2.05, .2, lambda x, k: fin(m, x, 2.03, ("yellow", "royal")[k % 2]))
        notice(m, "rentals", .32, 1.75, .5, hold="stuck"), notice(m, "tide_table", 9.4, 1.62, .3, hold="frame"), plaque(m, "restroom", 5.95, 2., .24)
        onwall(m, [("royal", fitted("AIRE · TANQUES · CLASES", "block", 2.75, .22, 1.8, 3.06))], .99, swing=.03)
    with over_the_walk(m, 4.1):
        swinging(m, "AIRE 200 BAR", 1.0, .5, "nitrox los martes", "block", "white", "royal", "yellow")
    with street(m, FRONT):
        flag_red(m, 9.2, 3.62)


def rack(m, w, h, **how):
    """The shop window, with shirts for people who want to say that they have been down, on hangers."""
    showcase(m, w, h, **how)
    for k, x in enumerate(np.linspace(-w / 2 + .5, w / 2 - .5, 5)):
        tint, mark = (("white", ("red", "white")), ("yellow", ("navy", "white")), ("navy", ("red", "white")), ("coral", ("white", "navy")), ("aqua", ("red", "white")))[k]
        tee(m, x, .34, h - .62 - .16 * (k % 2), tint, mark, m.rnd(-22, 22))


def flag_red(m, x, z, w=.9, h=.62):
    """The divers' flag cut out of sheet iron and bolted to the wall."""
    box(m, "gloss", (x - w / 2, -.03, z - h / 2), (x + w / 2, 0, z + h / 2), bevel=.006, hide="f", tint="red")
    k = .09
    m.quads("gloss", [[(x - w / 2 + .01, -.034, z + h / 2 - .01 - k * 1.3), (x + w / 2 - .01 - k * 1.8, -.034, z - h / 2 + .01), (x + w / 2 - .01, -.034, z - h / 2 + .01), (x + w / 2 - .01, -.034, z - h / 2 + .01 + k * 1.3)],
                      [(x - w / 2 + .01, -.034, z + h / 2 - .01 - k * 1.3), (x + w / 2 - .01, -.034, z - h / 2 + .01 + k * 1.3), (x - w / 2 + .01 + k * 1.8, -.034, z + h / 2 - .01), (x - w / 2 + .01, -.034, z + h / 2 - .01)]], tint="white")


def fin(m, x, z, tint):
    """A flipper hung up by its heel."""
    plate(m, "plastic", np.array([(-.085, -.66), (0, -.63), (.085, -.66), (.07, -.36), (.045, -.24), (-.045, -.24), (-.07, -.36)]) + (x, z), .016, y=-.045, tint=tint)
    box(m, "plastic", (x - .05, -.085, z - .27), (x + .05, -.02, z), bevel=.02, tint="charcoal")
    for s in (-1, 1):
        beam(m, "plastic", (x + s * .066, -.046, z - .33), (x + s * .078, -.046, z - .64), .014, .02, up=(0, -1, 0), bevel=0, tint="charcoal")


def garage(m, w, h, tint="teal"):
    """A roller door half up on the filling room: suits on a rail, a compressor, a bench with everything on it, tools on the wall behind. 1,700 triangles."""
    half, deep = w / 2, 1.5
    a, b, c, e = (-half, 0), (half, 0), (half, deep), (-half, deep)
    m.quads("cinder", [[(*a, 0), (*e, 0), (*e, h), (*a, h)], [(*c, 0), (*b, 0), (*b, h), (*c, h)]], tint="chalk")
    m.quads("concrete", [[(*a, .004), (*b, .004), (*c, .004), (*e, .004)], [(*a, h), (*e, h), (*c, h), (*b, h)]], tint="grey")
    pane(m, view(m, "workshop", w, h, .42), -half, 0, half, h, (-half, 0, half, h), deep, 1.)
    shutter(m, w, h, .36, "silver", hood=.28, lock=False), writing.flat(m, "gloss", [("royal", fitted("TALLER", "block", 1.1, .18, -.5, h + .14, .05))], -.366)
    rod(m, "steel", (-half, .7, 1.78), (half, .7, 1.78), .016, 6), box(m, "lamp", (-.5, .5, h - .05), (.6, .58, h - .005), bevel=0, hide="t", tint="white")
    for k, x in enumerate(np.arange(-half + .32, -.1, .33)):
        wetsuit(m, x, .7, 1.64, *(("slate", "yellow"), ("royal", "white"), ("slate", "orange"), ("slate", "aqua"))[k % 4], m.rnd(28, 62))
    box(m, "varnish", (.15, .95, .78), (half, deep, .83), bevel=.006), box(m, "steel", (.3, 1.05, .2), (half - .15, 1.1, .78), bevel=0, tint="grey")
    compressor(m, .78, .62)
    for x in (.35, .58, 1.05):
        airtank(m, x, 1.2, .83, "yellow", .4, .07)
    notice(m, "danger", .9, 1.6, .4, hold="stuck", y=deep - .01)


def compressor(m, x, y):
    """A pump on a tank on two wheels. 130 triangles, the prop has 1,200."""
    with m.at(x, y, 0):
        with m.at(-.45, 0, .36, lean=90):
            lathe(m, "gloss", [(0, 0), (.15, .04), (.17, .1), (.17, .8), (.15, .86), (0, .9)], seg=10, limit=50, tint="red")
        box(m, "steel", (-.2, -.13, .53), (.12, .13, .82), bevel=.02, tint="charcoal"), box(m, "steel", (.16, -.1, .53), (.38, .1, .74), bevel=.02, tint="silver")
        for s in (-1, 1):
            with m.at(-.28, s * .2, .15, tip=90):
                lathe(m, "rubber", [(0, -.03), (.15, -.03), (.15, .03), (0, .03)], seg=10, limit=50, tint="charcoal")


# nine: lottery and telephones ------------------------------------------------------------------------------------------------------

def phones(m, look):
    """Lottery tickets, telephones, credit for telephones, repairs to telephones. The great win was sold here once, and the board still says so."""
    with street(m, WALL):
        wall(m, look, [(2.35, Opening(3.1, 2.45, showcase, goods=("handset",), rows=((("handset", "shopbox", "handset"), .17, .3), (("handset",), .2, .25)), cloth="royal", metal=True, trim="silver", tint="royal", base="brick", riser=.6, room="counter", transom=0.)),
                       (5, Door(1.0, 2.1, "glass", "silver", transom=.35, step=False, room=part("counter", .36, .6), extra=sealed)), (7.55, Opening(2.7, 2.45, rolled, tint="grey", drop=.985, hood=.3, age=.9))], .95)
        machine(m, 9.42, "vending", .84, 1.8, .55, "red", WALK), machine(m, .36, "payphone", .44, .62, .22, "royal", 1.15)
        board(m, 5, 2.92)
        for piece, x, z, wide in (("poster_regatta", 4.14, 1.8, .4), ("for_rent", 4.12, 1.25, .3), ("poster_music", 5.88, 1.84, .42), ("lost_parrot", 5.8, 1.25, .26)):
            notice(m, piece, x, z, wide, hold="paper", lean=m.rnd(-4, 4))          # the strips of wall beside the door are half a metre wide
        notice(m, "tag_b", 7.5, 1.35, 1.5, hold="stuck", y=-.108), notice(m, "tag_c", 8.35, .75, .7, hold="stuck", y=-.108)
        for x, text, paint in ((1.7, "LIBERADOS", "red"), (3.2, "$5 · $10", "royal")):
            writing.flat(m, "plastic", [("yellow", [[circle(.27, 22, x, 1.95)]]), (paint, fitted(text, "block", .42, .13, x, 1.95))], LINE - .006)
        props.prop(m, "chair_plastic", 5.95, -.36, WALK, turn=m.rnd(-20, 20), light=True), props.prop(m, "bin_rusty", 8.72, -.32, WALK, light=True)
    marquee(m, look)


def rolled(m, w, h, **how):
    """A shutter that has been down since the last tenant, in front of a dark sheet: where it is dented its slats part, and one would see through the house."""
    face(m, "dark", -w / 2, 0, w / 2, h, .002, tint="black"), shutter(m, w, h, out=.06, **how)


def board(m, x, z):
    """The winning numbers, in paint."""
    box(m, "paint", (x - 1.1, -.03, z - .22), (x + 1.1, 0, z + .22), bevel=0, hide="f", tint="red")
    layers = [("yellow", fitted("HOY", "block", .5, .2, x - .76, z))]
    for k, number in enumerate(("07", "19", "41")):
        layers += [("white", [[circle(.17, 18, x - .2 + k * .44, z)]]), ("red", fitted(number, "block", .24, .17, x - .2 + k * .44, z))]
    writing.flat(m, "paint", layers, -.034)


def marquee(m, look):
    """Three painted tin boxes along the posts that say in letters half a metre high what the shop lives on."""
    y, z0, z1 = FRONT + .02, 3.02, DECK - .04
    with street(m, y):
        for x0, x1, tint, text, font, ink in ((.12, 4.0, "red", "LOTERÍA", "heavy", "yellow"), (4.03, 6.77, "royal", "LA SUERTE", "block", "white"), (6.8, 9.88, "yellow", "CELULARES", "block", "royal")):
            box(m, "steel", (x0, -.12, z0), (x1, .1, z1), bevel=.01, cut=1.6, tint=tint)
            mid, big = (x0 + x1) / 2, text == "LA SUERTE"
            layers = [(ink, fitted(text, font, x1 - x0 - .3, .36 if big else .56, mid, z0 + (.52 if big else .42)))]
            layers += [("yellow", fitted("recargas · tiempo aire · reparaciones", "plain", x1 - x0 - .4, .12, mid, z0 + .2, .05))] if big else []
            writing.flat(m, "gloss", layers, -.126)
            stain(m, "rustwide", m.rnd(x0 + .5, x1 - .5), z1, 1.3, .5, .5, -.124), stain(m, "rustrun", m.rnd(x0 + .3, x1 - .3), z1, .3, .8, .7, -.124), band(m, "streaks", x0, x1, z1, .7, .8, -.123)
    for x in (-3, 3):
        with m.at(x, y + .2):
            beam(m, "steel", (0, -.2, z1 + .06), (0, .14, z1 + .1), .03, .03, bevel=0, tint="silver"), tube_light(m, 0, .14, z1 + .1, 1.3)
            box(m, "steel", (-.66, .09, z1 + .095), (.66, .19, z1 + .115), bevel=0, tint="white")


# ten: linen and perfume -------------------------------------------------------------------------------------------------------------

def linen(m, look):
    """Linen and lace, soap and jasmine water. Two sisters keep it, and no one has ever seen them hurry."""
    with street(m, WALL):
        wall(m, look, [(5, shop(7., 2.8, double=True, wide=1.5, goods=("shopcloth", "shopbox", "scent", "shopcloth", "shopbox"), trim="white", tint="sage", riser=.52, room="suite", into=.5, transom=.48, cards=()))], .15)
        for x, tint, lace in ((2.2, "white", "#d9c9a3"), (3.3, "conch", "white"), (6.8, "sage", "white"), (7.9, "white", "#d9c9a3")):
            gowned(m, x, .36, WALK + .55, tint, lace, m.rnd(1.34, 1.46), m.rnd(-20, 20))
        for x0, x1, out in ((1.56, 2.0, -1), (8.0, 8.44, 1)):
            cloth(m, x0, x1, WALK + .58, WALK + 2.28, y=.3, folds=4, tie=WALK + 1.25, out=out, fine=(4, 5), tint="white")
        onwall(m, [(look.ink, fitted("SÁBANAS  ·  ENCAJES", "roman", 3.8, .2, 5, 3.2, .06))], .98, swing=.04)
        sampler(m, 9.22, 2.3)
    for x in (-4.3, 4.3):
        with m.at(x, WALL + .32, WALK):
            gardens.potted(m, "hibiscus" if x > 0 else "fern", plain=True)
    with over_the_walk(m, 3.8):
        jasmine(m)


def sampler(m, x, z, w=1.06, h=1.16):
    """What the sisters sew, hung where others would have a board: jasmine, a border, and how it was made."""
    rod(m, "iron", (x - w / 2 - .09, -.05, z + .012), (x + w / 2 + .09, -.05, z + .012), .012, 6, tint="black")
    hem = [(x - w / 2 + w * (k + .5 - .5 * math.cos(a)) / 9, z - h - .06 * math.sin(a)) for k in range(9) for a in (0, 1.05, 2.09)] + [(x + w / 2, z - h)]
    plate(m, "canvas", [*hem, (x + w / 2, z), (x - w / 2, z)], .014, y=-.07, tint="#f0dfbb")
    frame = [oblong(w * f, h * g, x, z - h / 2) for f, g in ((.9, .88), (.87, .85))]
    layers = [(look, word) for dx, dz, r in ((-.3, -.3, .17), (.02, -.24, .12), (.3, -.32, .15)) for look, word in flower(x + dx, z + dz, r, "conch", "yellow", "sage")]
    writing.flat(m, "canvas", [("sage", [[frame[0], frame[1][::-1]]]), *layers, ("#4f6149", fitted("hecho a mano", "script", .74, .22, x, z - .66, .085) + fitted("sin prisa", "script", .46, .17, x, z - .9, .085))], -.073)


def jasmine(m, r=.38, drop=.16):
    """An oval board with a flower on it, which is all the sign that the sisters think proper."""
    mid, t = -drop - r, np.linspace(0, 2 * np.pi, 20, endpoint=False)
    shape = np.stack([r * 1.05 * np.cos(t), mid + r * np.sin(t)], -1)
    inner = np.stack([(r * 1.05 - .035) * np.cos(t), mid + (r - .035) * np.sin(t)], -1)
    face = [("cream", [[inner, ((inner - (0, mid)) * .95 + (0, mid))[::-1]]])] + flower(0, mid, .21)
    plate(m, "paint", shape, .03, y=-.015, tint="sage")
    for way in (0, 180):
        with m.at(turn=way):
            writing.flat(m, "gloss", face, -.019)
    for s in (-1, 1):
        rod(m, "iron", (s * r * .7, 0, .01), (s * r * .7, 0, mid + r * .72), .007, 5, end="none", tint="black")


TRADES = dict(tailor=tailor, cafe=cafe, dives=dives, phones=phones, linen=linen)

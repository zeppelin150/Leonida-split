"""What the arcaded shops have at their sides and behind them, continued: six to ten. See shops_back."""
import numpy as np

from parts import gardens, plants, props, windows
from parts.cloth import washing
from parts.fittings import bulb, bulkhead, coach_lantern, conduit, vent
from parts.furniture_light import bench
from parts.signs_more import notice, posted
from parts.wear import stain
from shop.outline import circle, oblong
from shop.solids import beam, box, lathe, sweep, tube

from .shops_back import _arc, cooler, crates, flue, gas, hood, meterbox, pipes, soil, stoop
from .shops_ends import boat_door, flat_balcony, letterboxes, outlook, stairwell
from .shops_goods import plaque, swan
from .shops_lanes import breast, jasmine, logs
from .shops_shell import EAVE, at, rear, side
from .shops_signs import art, field, fitted, flower, onwall
from .shops_yard import flood, retired, tape


# paint --------------------------------------------------------------------------------------------------------------------

def suit_ad(m, x, z):
    """A gentleman without a head: the sun has had him since 1926, but the suit still fits."""
    s = x - 2.35
    half = [(0, .62), (.17, .66), (.52, .5), (.66, -.28), (.68, -1.05), (.47, -1.05), (.44, -.3), (.42, -1.06), (0, -1.06)]
    coat = np.array([(s + p, z + q) for p, q in half[::-1]] + [(s - p, z + q) for p, q in half[1:-1]])
    shirt = np.array([(s, z - .3), (s + .17, z + .66), (s - .17, z + .66)])
    lapels = [[np.array([(s + k * .02, z - .34), (s + k * .36, z + .3), (s + k * .24, z + .36), (s + k * .2, z + .66)])[::k]] for k in (1, -1)]
    tie = np.array([(s - .05, z + .56), (s - .07, z + .02), (s, z - .2), (s + .07, z + .02), (s + .05, z + .56)])
    onwall(m, [("plum", field(m, 6.6, 2.5, x, z)), ("cream", [[circle(1.14, 30, s, z)]]), ("navy", [[coat]]), ("white", [[shirt]]), ("#3d5476", lapels), ("oxblood", [[tie]]), ("gold", [[circle(.03, 6, s, z - v)] for v in (.5, .72)]),
               ("cream", fitted("TRAJES", "roman", 3., .62, x + 1.05, z + .58)), ("gold", fitted("a la medida", "script", 2.7, .5, x + 1.05, z - .12)), ("cream", fitted("EL DEDAL · SASTRERÍA", "block", 3.2, .22, x + 1.05, z - .8))], .97, 1.7, swing=.05)


def coffee_ad(m, c, z):
    """A cup as big as a bathtub, steaming towards the window where they sell it, and what it costs to stop there."""
    cup = np.concatenate([[(c - .62, z + .28), (c - .56, z - .2)], _arc(c, z - .2, .56, .5, 180, 360)[1:-1], [(c + .56, z - .2), (c + .62, z + .28)]])[::1]
    steam = [[np.concatenate([_wave(c + k * .3, z + .42, .62, .05), _wave(c + k * .3 + .09, z + .42, .62, .05)[::-1]])[::-1]] for k in (-1, 0, 1)]
    ear = [[circle(.27, 16, c + .7, z - .06), circle(.17, 16, c + .7, z - .06)[::-1]]]
    onwall(m, [("bottle", [[circle(1.28, 28, c, z)]]), ("cream", ear + [[cup]] + steam), ("umber", [[oblong(1.16, .1, c, z + .22)]]), ("cream", [[_arc(c, z - .76, .95, .12, 0, 360, 17)[:-1]]])], .96, 2.2, swing=.06)
    onwall(m, [("oxblood", fitted("CAFECITO", "heavy", 2.6, .62, c + 2.85, z + .42, .035)), ("bottle", fitted("colada · cortadito", "script", 2.5, .42, c + 2.85, z - .22, .05) + fitted("PASTELITOS", "block", 2.3, .36, c + 2.85, z - .78, .035))], .99, 2., swing=.04, base=0)


def _wave(x, z, long, swing, n=9):
    t = np.linspace(0, 1, n)
    return np.stack([x + swing * np.sin(t * 7.5), z + long * t], -1)


def sea_ad(m, x0, x1):
    """The whole wall under water, down to the sand: painted by a customer who could not pay for his air."""
    mid, sea = x0 + 3.1, lambda y, k: [[np.concatenate([[(x0, .03), (x1, .03)], [(x1 - (x1 - x0) * t, y + .09 * np.sin(t * k)) for t in np.linspace(0, 1, 30)]])]]
    onwall(m, [("aqua", sea(3.42, 34)), ("#5fa9bd", sea(2.86, 29)), ("blue", sea(2.1, 32)), ("royal", sea(1.25, 26)), ("sand", sea(.4, 12))] + art("turtle", x1 - 1.55, 2.1, 2.2) + art("fish", x0 + .85, 2.95, .55)
           + art("fish", x0 + 5.5, 1.0, .6) + art("fish", x0 + 5.9, 2.5, .42) + art("fish", x0 + .9, .95, .4) + art("crab", x1 - .9, .52, .5) + [("white", fitted("BUCEO", "heavy", 3.5, .85, mid, 2.26)), ("yellow", fitted("DOS TANQUES", "block", 3.5, .36, mid, 1.53)), ("white", fitted("a 20 pasos", "marker", 1.7, .28, mid - .8, 1.02))], .965, 1.7, swing=.05, base=5)


def lottery_ad(m, x, z):
    """Nobody has repainted it since the week the number came out."""
    layers = [("yellow", field(m, 6.4, 2.45, x, z)), ("red", field(m, 6.4, .8, x, z + .83)), ("white", fitted("LA SUERTE ESTÁ AQUÍ", "block", 5.7, .5, x, z + .83))]
    for k, number in enumerate(("07", "19", "41")):
        c = x - 1.9 + k * 1.15
        layers += [("royal", [[circle(.52, 20, c, z - .1)]]), ("white", [[circle(.43, 20, c, z - .1)]]), ("red", fitted(number, "heavy", .6, .46, c, z - .1))]
    layers += [("royal", fitted("$1.000.000", "slab", 1.9, .42, x + 2.05, z + .02)), ("oxblood", fitted("vendido aquí", "marker", 1.7, .28, x + 2.05, z - .4)), ("royal", fitted("LOTERÍA · RECARGAS · CELULARES", "block", 5.6, .24, x, z - .95))]
    onwall(m, layers, .93, 1.5, swing=.08, base=2)


def jasmine_ad(m, x, z):
    """In the evening, when the real one opens beside it, people say that the wall smells of it."""
    egg = lambda w, h: _arc(x, z, w / 2, h / 2, 0, 360, 27)[:-1]
    layers = [("sage", [[egg(5.5, 2.8)]]), ("cream", [[egg(5.1, 2.44), egg(5., 2.34)[::-1]]])]
    for dx, dz, r in ((-2.0, .2, .62), (-1.5, -.62, .4), (1.95, -.55, .36)):
        layers += flower(x + dx, z + dz, r)
    layers += [("white", fitted("AGUA DE", "roman", 1.8, .3, x + .3, z + .66, .12) + fitted("JAZMÍN", "roman", 2.9, .62, x + .35, z + .0, .07))]
    onwall(m, layers, .98, 1.7, swing=.04)
    sweep(m, "stone", [(.06, -.01), (.04, .05), (-.035, .055), (-.05, -.01)], [(a, 0, b) for a, b in egg(5.56, 2.86)], up=(0, -1, 0), closed=True, ring_closed=False, limit=50, tint="white")


# things ---------------------------------------------------------------------------------------------------------------------

def kayak(m, x, z, tint="orange", long=3.9, out=.1):
    """A kayak on its side on two brackets on the wall. 190 triangles."""
    with m.at(x, -out - .2, z, lean=m.rnd(-1.5, 1.5)):
        t = np.linspace(-1, 1, 11)
        wide, tall = .3 * (1 - abs(t) ** 2.6) + .012, .17 * (1 - abs(t) ** 3.5) + .012
        a = np.linspace(0, 2 * np.pi, 9)
        p = np.stack([np.broadcast_to(t[:, None] * long / 2, (11, 9)), -tall[:, None] * np.sin(a), wide[:, None] * np.cos(a) + .1 * (abs(t) ** 3)[:, None]], -1)
        m.grid("gloss", p, tint=tint)
        m.put("dark", [(.42 * np.cos(v), -.172, .17 * np.sin(v)) for v in np.linspace(0, 2 * np.pi, 10, endpoint=False)], [(0, k, k + 1) for k in range(1, 9)], tint="charcoal")
    for s in (-.3, .3):
        beam(m, "iron", (x + s * long, 0, z - .34), (x + s * long, -out - .36, z - .34), .04, .03, bevel=0, tint="grey"), beam(m, "iron", (x + s * long, -out - .36, z - .34), (x + s * long, -out - .36, z - .2), .04, .03, up=(0, -1, 0), bevel=0, tint="grey")


def sheets(m, a, b, z, y, count, sag=.1, full=.97):
    """Sheets on a line, more of them than one house can sleep in."""
    washing(m, (a, y, z), (b, y, z), sag, ("sheet", "case", "sheet", "towel") * (count // 4 + 1), full)


def shower(m, x, h=2.3):
    """A pipe with a rose, where people wash the salt off, and the slab under it. 110 triangles."""
    tube(m, "steel", [(x, -.05, .6), (x, -.05, h), (x, -.12, h + .1), (x, -.42, h + .1), (x, -.48, h + .02)], .016, 6, tint="silver"), lathe(m, "chrome", [(.02, h + .02), (.075, h - .03), (.075, h - .045), (0, h - .045)][::-1], x, -.48, 0, 9, tint="silver")
    beam(m, "brass", (x - .05, -.08, 1.15), (x + .05, -.08, 1.15), .025, .025, bevel=0, tint="gold")
    box(m, "concrete", (x - .5, -.72, -.1), (x + .5, 0, .07), bevel=.016, hide="b", cut=.6), stain(m, "moss", x, .9, .9, 1.4, .8), stain(m, "moss", x, -.36, .8, .6, .8, .0735, flat=True)


def blocks_left(m, x, y):
    """The blocks that were left over when the money was, and a sack of cement that went hard in its paper."""
    for k, (dx, dz, turn) in enumerate(((0, 0, 3), (.42, 0, -5), (.83, 0, 4), (.18, .2, 12), (.62, .2, -3), (.4, .4, 30))):
        with m.at(x + dx, y, dz, turn=turn):
            box(m, "cinder", (-.195, -.095, 0), (.195, .095, .19), bevel=.006, hide="" if dz else "b")
            m.quads("dark", [[(s - .07, -.055, .194), (s + .07, -.055, .194), (s + .07, .055, .194), (s - .07, .055, .194)] for s in (-.09, .09)], tint="charcoal")


# the three sides of each house --------------------------------------------------------------------------------------------------

def tailor(m, look):
    """Steam from the pressing room, a tape down the whole house, and dummies that have gone to seed."""
    with side(m, 1):
        pipes(m, at(1, -6.72)), tape(m, .95, at(1, .05))
    with side(m, -1):
        pipes(m, at(-1, -6.72)), meterbox(m, at(-1, -5.5)), cooler(m, at(-1, -2.6), 2.85), suit_ad(m, at(-1, 0), 5.5), posted(m, at(-1, 2.9), 1.6, 1., .9, 2, ("poster_crab", "poster_domino"))
        stoop(m, at(-1, .5), 1.15, .4), bulkhead(m, at(-1, .5), 0, 2.55, cage=True, age=.5), plaque(m, "private", at(-1, 1.25), 1.6, .3)
    with rear(m):
        stoop(m, 2.2), swan(m, 2.2, 2.98, .4, "navy"), soil(m, 8.9, 7., ((8.2, 4.45), (8.25, 1.2)))
        steam(m, 4.4, 2.)
    retired(m, -1.45, -7.34), retired(m, .7, -7.36, "#8c5a66", 195., "aloe")
    crates(m, 3.9, -7.32, ("crate_wood", "crate_wood")), props.prop(m, "bin", 3.1, -7.37, 0, turn=4, light=True), props.prop(m, "chair_cafe", -4.3, -7.34, 0, turn=170, light=True), props.prop(m, "cat", -.35, -7.3, 0, turn=205, light=True)


def steam(m, x, z):
    """A pipe that hisses out of the pressing room."""
    box(m, "steel", (x - .1, -.012, z - .1), (x + .1, 0, z + .1), bevel=0, hide="f", tint="silver")
    tube(m, "steel", [(x, .02, z), (x, -.12, z), (x, -.17, z + .06), (x, -.17, z + .42)], .045, 7, end="none", tint="silver")
    lathe(m, "steel", [(0, z + .45), (.11, z + .45), (.1, z + .47), (0, z + .53)], x, -.17, 0, 8, limit=50, tint="silver")          # its hat against the rain
    stain(m, "moss", x, z + .5, .7, 1.3, .6), stain(m, "moss", x, z - .1, .3, 1., .6)


def cafe(m, look):
    """Sacks, gas, a duct that smells of bread at five in the morning."""
    with side(m, -1):
        coffee_ad(m, at(-1, .05), 2.15), swan(m, at(-1, -1.3), 3.2), notice(m, "cafe_board", at(-1, 3.95), 1.85, 1.06), pipes(m, at(-1, -6.72), z1=EAVE - .25)
    with side(m, 1):
        pipes(m, at(1, -6.72), z1=EAVE - .25), meterbox(m, at(1, 1.25)), vent(m, at(1, -2.4), 0, 2.9), breast(m, at(1, 3.1)), logs(m, at(1, 1.5), at(1, 2.2))
    with rear(m):
        stoop(m, 6.9, 1.4), windows.awning(m, 1.7, .6, .4, "bottle", "cream", .24, .13, x=6.9, z=2.86), bulkhead(m, 7.98, 0, 2.2, cage=False, age=.5), flue(m, 3.1, 2.6, 6.75), gas(m, 1.3), gas(m, 1.68, tint="chalk"), soil(m, 9.35, 7., ((8.6, 5.0),)), cooler(m, 6.72, 4.95)
    for k, plant in enumerate(("aloe", "fern", "geranium")):
        with m.at(3. + k * .48, -7.34):
            gardens.potted(m, plant, plain=True)
    for k, x in enumerate((-.55, .02, -.28)):
        sack(m, x, -7.34, .24 if k == 2 else 0)
    props.prop(m, "bin", -2.5, -7.36, 0, turn=-5, light=True), props.prop(m, "crate_wood", .9, -7.3, 0, turn=5, light=True)


def sack(m, x, y, z):
    """A sack of coffee lying on its side. 70 triangles."""
    with m.at(x, y, z + .13, turn=m.rnd(-12, 12)):
        t, a = np.linspace(-1, 1, 6), np.linspace(0, 2 * np.pi, 9)
        fat = (1 - abs(t) ** 4) * .9 + .1
        p = np.stack([np.broadcast_to(t[:, None] * .34, (6, 9)), .21 * fat[:, None] * np.cos(a), .13 * fat[:, None] * np.sin(a)], -1)
        m.grid("canvas", p, tint=m.pick(("#a98f63", "#b59c70", "#9c8459")), vary=.05)


def dives(m, look):
    """Kayaks on the wall, a shower for salt, and how high the sea came in."""
    with side(m, 1):
        sea_ad(m, at(1, -6.45), at(1, 2.8)), pipes(m, at(1, -6.72), z1=EAVE - .25)
    with side(m, -1):
        pipes(m, at(-1, -6.72), z1=EAVE - .25), meterbox(m, at(-1, -6.05)), cooler(m, at(-1, -3.3), 4.95), kayak(m, at(-1, .7), 1.25, "orange"), kayak(m, at(-1, .8), 2.25, "yellow")
    with rear(m):
        stoop(m, 6.6, 1.3), hood(m, 6.6, 2.5, tint="#aeb4b1"), bulkhead(m, 7.5, 0, 2.2, cage=False, age=.8), shower(m, 9.1)
        boat_door(m, 2.25), swan(m, 2.25, 3.2, tint="royal"), flood(m, 4.5), soil(m, 5.72, 7., ((6.5, 5.0),))
    props.prop(m, "tub", 3.05, -7.36, 0, light=True), props.prop(m, "bin", -.2, -7.36, 0, light=True), crates(m, -4.55, -7.34, ("royal", "royal"))


def phones(m, look):
    """Where the building work stopped. Three meters, because three families live upstairs, and a wire to each from everywhere."""
    with side(m, 1):
        stairwell(m, at(1, -2.2)), stoop(m, at(1, -2.2), 1.4, .42), letterboxes(m, at(1, -1.15)), cooler(m, at(1, -4.6), 2.9), notice(m, "soda_ad", at(1, 2.5), 2.1, 1.5, hold="frame", trim="silver")
        notice(m, "tag_a", at(1, -5.4), 1.3, 1.5, hold="stuck"), conduit(m, [(at(1, 4.2), 0, 3.6), (at(1, 4.2), 0, .2)])
    with side(m, -1):
        for k in range(3):
            meterbox(m, at(-1, 4.1 - .48 * k), 1.45 + .08 * (k % 2), top=3.6)
        lottery_ad(m, at(-1, -.8), 2.1), cooler(m, at(-1, .25), 4.95), cooler(m, at(-1, -3.45), 4.95), notice(m, "tag_d", at(-1, -5.9), 1.1, 1.3, hold="stuck")
        wires(m, at(-1, 4.1), at(-1, -6.5), 3.5)
    with rear(m):
        stoop(m, 3.1, 1.2), beam(m, "iron", (3.1, 0, 2.62), (3.1, -.2, 2.62), .03, .03, bevel=0, tint="charcoal"), bulb(m, 3.1, -.17, 2.6, .042, .12), flat_balcony(m, 1.45, 5.05), soil(m, 8.1, 7.2, ((7.5, 5.0), (8.7, 5.2), (7.4, 1.2))), soil(m, .55, 7.2, ((1.1, 4.95),)), cooler(m, 5.6, 2.8)
        for x in (1.52, 4.98):
            tube(m, "steel", [(x, -.66, 4.8), (x, -.66, 5.85)], .012, 5, tint="silver")
        washing(m, (1.52, -.66, 5.82), (4.98, -.66, 5.82), .1, full=.97), wires(m, .3, 9.7, 3.62)
    blocks_left(m, 1.7, -7.38), props.prop(m, "sack_cement", 3.05, -7.36, 0, turn=5, light=True)
    for x, name in ((3.9, "bin_rusty"), (4.45, "binbag"), (-.5, "tyre"), (-4.4, "drum_rust")):
        props.prop(m, name, x, -7.36, 0, turn=m.rnd(0, 20), light=True)


def wires(m, x0, x1, z, count=3):
    """Cables that somebody ran along a wall for a week. 20 triangles each."""
    for k in range(count):
        xs = np.linspace(x0, x1, 7)
        line = [(x, -.02 - .008 * k, z - .07 * k - (.05 + .05 * k) * (j % 2) + m.rnd(-.02, .02)) for j, x in enumerate(xs)]
        for a, b in zip(line, line[1:]):
            beam(m, "rubber", a, b, .016, .016, up=(0, -1, 0), bevel=0, cut=9., end="none", tint=("black", "charcoal", "grey")[k % 3])


def linen(m, look):
    """Everything white in the port is washed here, and a jasmine has the back door."""
    with side(m, 1):
        pipes(m, at(1, -6.72), z1=EAVE - .25), outlook(m, at(1, -1.3)), meterbox(m, at(1, -3.3))
    with side(m, -1):
        pipes(m, at(-1, -6.72), z1=EAVE - .25), vent(m, at(-1, -5.9), 0, 2.9), jasmine(m, at(-1, 2.6), 1.45, 6.4, .82)
        with m.at(at(-1, -2.2), 0, 2., size=.62):
            jasmine_ad(m, 0, 0)
        swan(m, at(-1, -2.2), 3.05)
    with rear(m):
        stoop(m, 7.4, 1.3), coach_lantern(m, 8.35, 0, 1.95, tint="charcoal", plain=True), soil(m, 9.4, 7., ((8.7, 5.0),))
        sheets(m, .5, 6.1, 3.25, -.34, 4)
        for x, z, wide, high in ((6.05, .1, .7, 3.1), (6.3, 2.42, 2.5, .85)):          # up beside the door and over it
            with m.at(x, 0, z):
                plants.climber(m, wide, high, "ivy", .9, .12, plain=True), plants.climber(m, wide, high + .05, "white", .85, .18, plain=True)
    for x, plant in ((1.5, "hibiscus"), (4.1, "geranium")):
        with m.at(x, -7.34):
            gardens.potted(m, plant, plain=True)
    props.prop(m, "tub", -4.45, -7.34, 0, light=True), bench(m, -2.2, -7.31, 0, 1.4, 180, "white")


BACKS = dict(tailor=tailor, cafe=cafe, dives=dives, phones=phones, linen=linen)

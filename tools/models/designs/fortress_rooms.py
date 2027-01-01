"""Inside the barracks: the same four bunks, slept in by two kinds of men. What stands on the floor keeps to the back wall and the right end, so that there is a way
from one door to the other."""
import numpy as np

from parts import cloth, fittings, furniture_light, household, household_more, military, props, signs_more
from parts.wear import stain
from shop.solids import beam, box, plate, rod, tube

from . import fights_post
from . import fortress_walls as w

FLOOR, PART = .1, -.8
BEDS = [-4.3 + 2.1 * k for k in range(4)]          # where each bunk begins


def bunk(m, x, tint, neat, k):
    """Two beds of angle iron one over the other, 1.9 long, against the back wall."""
    y0, y1 = PART + .08, .1
    for a in (x + .03, x + 1.87):
        for b in (y0 + .02, y1 - .02):
            beam(m, "steel", (a, b, FLOOR), (a, b, 1.78), .035, .035, (0, 1, 0), 0, tint="#4c5350")
    for z in (.5, 1.4):
        for y in (y0 + .02, y1 - .02):
            beam(m, "steel", (x + .03, y, z), (x + 1.87, y, z), .03, .06, None, 0, tint="#4c5350")
        box(m, "dock", (x + .04, y0 + .03, z + .01), (x + 1.86, y1 - .03, z + .025), 0, tint="#b5aa96")
        for a in (x + .03, x + 1.87):
            rod(m, "steel", (a, y0 + .02, z + .33), (a, y1 - .02, z + .33), .014, 6, tint="#4c5350")
        made(m, x, (y0 + y1) / 2, z + .03, tint) if neat else slept_in(m, x, (y0 + y1) / 2, z + .03, tint, k + z)


def made(m, x, y, z, tint):
    """A bed one could bounce a coin on: blanket stretched, sheet turned down, pillow square, a second blanket folded at the foot."""
    cloth.cushion(m, x + .95, y, z, 1.8, .76, .1, what="plain", tint="#d9d2bf", soft=.18, pinch=0, plain=True)
    box(m, "canvas", (x + .55, y - .385, z + .02), (x + 1.86, y + .385, z + .118), .02, tint=tint), box(m, "canvas", (x + .43, y - .386, z + .03), (x + .56, y + .386, z + .124), .015, tint="#e6e0d0")
    cloth.cushion(m, x + .24, y, z + .09, .34, .55, .1, tint="#e6e0d0", plain=True), cloth.folded(m, x + 1.66, y, z + .118, .3, .5, 2, (tint,), turn=90, plain=True)


def slept_in(m, x, y, z, tint, k):
    """A bed somebody fell out of when the horn went."""
    cloth.cushion(m, x + .95, y, z, 1.8, .74, .11, what="plain", tint=m.pick(("#cfc4a8", "#bfae8c", "#d4c9b4")), soft=.18, pinch=0, plain=True)
    cloth.dropped(m, x + m.rnd(1., 1.3), y - .05, z + .09, 1.1, .7, tint=tint, turn=m.rnd(-14, 14), crumpled=.8, n=7), cloth.cushion(m, x + .3, y + m.rnd(-.1, .1), z + .09, .5, .36, .12, tint=m.pick(("#e0d8c4", "#b9c4c0")), turn=m.rnd(60, 120), plain=True)
    if m.chance(.6):
        cloth.towel(m, x + m.rnd(.7, 1.4), .09, z + .02, w=.45, front=m.rnd(.3, .5), back=.2, tint=m.pick(("coral", "#7fa8ae", "#d4b45a")), stripes=None)


def lockers(m, x, n, tint, open_=()):
    """Steel lockers against the back wall, slots at their heads, one or two that no longer shut."""
    y0, y1 = PART + .02, PART + .5
    for k in range(n):
        a = x + .4 * k
        box(m, "steel", (a, y0, FLOOR), (a + .395, y1, 1.95), .004, hide="k", tint="#8f9791" if k not in open_ else "#3b3f3d")
        with m.at(a + .395, y1, FLOOR, turn=180), m.at(turn=-(62 if k in open_ else 1.5)):
            box(m, "steel", (.01, -.02, .05), (.385, -.002, 1.83), .003, tint=tint, vary=.05)
            for z in (1.55, 1.6, 1.65, .2, .25):
                box(m, "iron", (.12, -.0215, z), (.28, -.0195, z + .012), 0, tint="#2f3331")
            box(m, "iron", (.32, -.035, .9), (.345, -.02, 1.02), .003, tint="#3b3d3c")
            w.stencil(m, str(11 + k), .2, 1.4, (.14, .09), w.BLACK, -.02, fade=.95)


def rack(m, x, count=5):
    """Long guns standing in a rack with a chain through it: shapes of no make."""
    y = PART + .06
    beam(m, "dark", (x, y + .12, FLOOR + .06), (x + .2 * count, y + .12, FLOOR + .06), .24, .1, None, .006), beam(m, "dark", (x, y + .03, 1.02), (x + .2 * count, y + .03, 1.02), .07, .09, None, .006)
    for k in range(count):
        a = x + .1 + .2 * k
        if k == 3:
            continue
        with m.at(a, y + .16, FLOOR + .11, tip=5):
            plate(m, "dark", [(-.05, 0), (.06, 0), (.045, .28), (.03, .36), (-.02, .36)], .035, y=-.0175, tint="#8a6a4c")
            box(m, "iron", (-.022, -.02, .34), (.03, .02, .66), .005, tint="#2b2c2c"), box(m, "dark", (-.02, -.022, .64), (.024, .022, .84), .006, tint="#8a6a4c")
            rod(m, "iron", (.004, 0, .84), (.004, 0, 1.06), .009, 6, tint="#2b2c2c"), box(m, "iron", (.03, -.012, .42), (.085, .012, .58), .004, tint="#2b2c2c")
    fittings.chain(m, (x, y + .2, .72), (x + .2 * count, y + .2, .72), .05, .007, "iron", "#77786f")


def common(m):
    """What both rooms have: a dark corner under the slit to sweep things into, a fan, a row of hooks."""
    for x in (-1.2, .3):
        stain(m, "oil", x, 1.6, .7, .5, .4, FLOOR, flat=True)


def north(m):
    """Everything in line: blankets squared, lockers shut, one gun signed out, a table for the watch book under a map."""
    for k, x in enumerate(BEDS):
        bunk(m, x, "#5f6a4e", True, k)
        props.prop(m, "boots", x + .35, .28, FLOOR, 180, light=True)
        props.prop(m, "chest", x + 1.35, -.33, FLOOR, 180, size=.72, light=True) if k % 2 else military.crates(m, 1, 1, 1, x + 1.3, -.35, FLOOR, 0, open=False, tins=0)
    lockers(m, 4.35, 5, "#66735e")
    rack(m, 6.4, 4)
    common(m)
    furniture_light.table(m, 6.55, 1.5, FLOOR, 1.1, .7, .74, tint="#9a8a68", stuff="bare")
    props.prop(m, "radio", 6.8, 1.6, FLOOR + .74, 200, light=True), props.prop(m, "chair_school", 6.5, .85, FLOOR, 0, light=True)
    box(m, "plastic", (6.2, 1.35, FLOOR + .741), (6.45, 1.68, FLOOR + .765), .003, tint="#3f4f6a")
    with m.along((7.25, 2.15), (7.25, -.8)):
        chart(m, 1.1, 1.75)
    by_the_door(m)


def by_the_door(m):
    """The left end: capes on numbered hooks, the last one missing, a bench with kit bags under it, the rules, and brooms for who broke them."""
    with m.along((7.5, PART), (-7.5, PART)):
        box(m, "varnish", (12.1, -.025, 1.78), (14.5, 0, 1.9), .006, tint="#a08a62")
        for k in range(6):
            x = 12.3 + .4 * k
            rod(m, "iron", (x, -.02, 1.84), (x, -.1, 1.82), .01, 6), rod(m, "iron", (x, -.1, 1.82), (x, -.11, 1.87), .01, 6), w.stencil(m, str(k + 1), x, 1.96, (.06, .08), w.BLACK, fade=.97)
            if k not in (2, 5):
                with m.at(x, -.1, 1.84):
                    cloth.garment(m, "shirt", "plain", tint=("#4f5a42", "#5d6348", "", "#47523d", "#59604a")[k], take=k % 4)
        box(m, "bare", (12.2, -.42, .52), (14.4, -.08, .565), .006, 1.2, tint="#b39a70")
        for x in (12.35, 13.3, 14.25):
            box(m, "steel", (x - .02, -.39, FLOOR), (x + .02, -.11, .52), .003, tint="#4c5350")
        for x, tint in ((12.7, "#6b7053"), (13.15, "#7b7454"), (13.85, "#5d6348")):
            cloth.cushion(m, x, -.27, FLOOR + .01, .42, .3, .3, tint=tint, turn=m.rnd(-8, 8), plain=True)
    with m.along((-7.25, PART), (-7.25, 2.15)):
        rules(m, 1., 1.72)
    household.broom(m, -7.1, -.45, FLOOR, 90, 8, "red"), props.prop(m, "bucket", -6.95, -.1, FLOOR, 0, light=True)


def rules(m, x, z):
    """House rules on a board, the last one added by hand."""
    from shop.letters import flat, lay, moved
    box(m, "paint", (x - .5, -.02, z - .42), (x + .5, 0, z + .42), .004, tint="#e2dcc6")
    lines = [(w.GREEN, moved(lay("NORMAS DEL CUARTEL", "stencil", fit=(.84, .09), fine=.1), x, z + .32))]
    for k, text in enumerate(("1. SILENCIO", "2. MAS SILENCIO", "3. BOTAS LIMPIAS", "4. NO HABLAR DEL HUECO")):
        lines.append(("#28323a", moved(lay(text, "block", .066, fine=.12), x, z + .16 - .11 * k)))
    flat(m, "gloss", [*lines, (w.RED, moved(lay("5. QUE HUECO?", "marker", .07, fine=.12), x, z - .31))], -.0215)


def chart(m, x, z):
    """A map of the island: a wall along the whole coast, pins, and a hole in it drawn in red that has been there for months."""
    from shop.letters import flat, lay, moved
    with m.at(x, 0, z):
        box(m, "paint", (-.6, -.015, -.42), (.6, 0, .42), .003, tint="#d8cfae")
        a = np.linspace(0, 2 * np.pi, 41)[:-1]
        far = .27 + .05 * np.sin(2 * a + .6) + .028 * np.sin(5 * a) + .018 * np.sin(9 * a + 1)
        ring = np.stack([1.35 * far * np.cos(a) - .03, far * np.sin(a)], -1)[::-1]
        flat(m, "gloss", [("#8fb0b0", [[np.array([(-.57, -.39), (.57, -.39), (.57, .39), (-.57, .39)])]]), ("#cdbf92", [[ring[::-1] * (1.25, 1.18)]]), ("#6b5c46", [[ring[::-1]]]), ("#dccfa4", [[ring[::-1] * .95]]), ("#b9bd88", [[ring[::-1] * .6]]), ("#8f9a6a", [[ring[::-1] * .3]]),
                          (w.RED, moved(lay("?", "marker", .12, fine=.1), .33, .12)), ("#28323a", moved(lay("HUECO", "marker", .045, fine=.15), .47, .3))], -.0165)
        for k in range(6):
            a, b = m.rnd(-.35, .3), m.rnd(-.25, .25)
            rod(m, "gloss", (a, -.016, b), (a, -.03, b), .008, 6, tint=(w.RED, w.YELLOW, "#3f6f96")[k % 3])


def south(m):
    """Beds as they were left, lockers forced, a fan that somebody did turn off, a saint with candles, cards on a crate."""
    for k, x in enumerate(BEDS):
        bunk(m, x, ("#8f4b3c", "#4f7f86", "#a98c4a", "#6a5a78")[k], False, k)
        props.prop(m, "boots", x + m.rnd(.3, 1.4), m.rnd(.3, .55), FLOOR, m.rnd(0, 360), light=True)
    lockers(m, 4.35, 4, "#b9803f", open_=(1, 3))
    rack(m, 6.1, 5)
    common(m)
    cloth.dropped(m, 4.9, .25, FLOOR, .6, .5, tint="#c9b9a0", turn=30), household_more.sandals(m, -2.6, .7, FLOOR, 20, "red")
    props.prop(m, "crate_wood", 6.6, 1.35, FLOOR, 12, light=True), fights_post.cards(m, 6.6, 1.35, FLOOR + props.top("crate_wood"), 9, .16)
    household.plastic_crate(m, 6.1, 1.6, FLOOR, 20, "red", bottles=7), props.prop(m, "stool_white", 7.0, .8, FLOOR, 0, light=True), props.prop(m, "stool_white", 6.2, .75, FLOOR, 0, light=True)
    household.bottles(m, 6.9, 1.7, FLOOR, 5, .3, light=True)
    with m.along((7.25, 2.15), (7.25, -.8)):
        box(m, "dock", (.55, -.3, 1.3), (1.3, 0, 1.33), 0)
        with m.at(.92, 0, 1.33):
            fights_post.shrine(m, "SAN DESCANSO", "#4f9a9c")
    with m.along((7.5, PART), (-7.5, PART)):
        signs_more.mural(m, "turtle", 12.9, 1.75, 1.1)
    tube(m, "rope", fittings.hang((-7.2, .2, 2.3), (-4.4, .2, 2.5), .15, 10), .006, 4)
    with m.at(-5.9, .2, 2.28):
        cloth.garment(m, "shirt", tint="#d98a6a")
    with m.at(-5.3, .2, 2.28):
        cloth.garment(m, "trousers", tint="#5b6a72")

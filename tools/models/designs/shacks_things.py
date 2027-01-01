"""What stands on the counters and hangs on the walls of the fry shacks and the conch stands: food, sauce, hand-written menus, speakers, drums."""
import math

import numpy as np

from parts import furniture, props, yard_more
from shop.colour import tint as light
from shop.letters import flat, lay, moved, size_of
from shop.solids import beam, box, lathe, rod, tube

from .shacks_kitchen import fritter

OUT = (0, -1, 0)
FOOD = (("CONCH SALAD", "9"), ("CRACKED CONCH", "12"), ("FRITTERS", "7"), ("SNAPPER", "14"), ("SKY JUICE", "6"), ("COLD BEER", "4"))


# hand-written menus -------------------------------------------------------------------------------------------

def written(m, rows, w, top, high, gap, font="marker", ink="chalk", price="butter", y=-.004, stuff="smooth"):
    """Lines of a menu in one hand, what it is to the left and what it costs to the right, in a wall's frame about x = 0. 17 triangles a letter."""
    for k, (dish, cost) in enumerate(rows):
        z = top - (k + .5) * gap
        for text, side, paint, room in ((dish, -1, ink, .76 if cost else 1.), (cost, 1, price, .18)):
            if text:
                word = lay(text, font, high, fine=.05)
                word = moved(word, size=min(1., w * room / size_of(word)[0]))
                flat(m, stuff, [(paint, moved(word, side * (w - size_of(word)[0]) / 2 * bool(cost), z, m.rnd(-.6, .6)))], y)


def plank_menu(m, x, top, rows=FOOD, w=.72, high=.19, tints=("royal", "cream", "red", "gold"), inks=("cream", "red", "cream", "navy"), font="marker", out=.03):
    """A board for every dish, nailed up one under the other on two battens, in a wall's frame."""
    foot = top - len(rows) * (high + .02)
    for s in (-.3, .3):
        beam(m, "bare", (x + s * w, -out, foot - .05), (x + s * w, -out, top + .05), .05, .03, up=OUT, bevel=.003, tint="tan")
    for k, row in enumerate(rows):
        with m.at(x + m.rnd(-.02, .02), -out - .016, top - (k + .5) * (high + .02), lean=m.rnd(-1.8, 1.8)):
            box(m, "paint", (-w / 2 - m.rnd(0, .03), -.022, -high / 2), (w / 2 + m.rnd(0, .03), 0, high / 2), bevel=.004, cut=2, tint=tints[k % len(tints)], vary=.06)
            written(m, [row], w - .06, high * .36, high * .46, high * .72, font, inks[k % len(inks)], inks[k % len(inks)], -.0255, "paint")


def poster(m, x, z, w, h, lines, tint="butter", lean=0., y=-.03, stuff="ply", edge=None, back=False, fine=.025):
    """A piece of board somebody has painted a message on, nailed to a wall; back if one can get behind it. lines: (words, font, how high a letter, paint),
    from the top down."""
    with m.at(x, y, z, lean=lean):
        box(m, stuff, (-w / 2, 0, -h / 2), (w / 2, .014, h / 2), bevel=.003, hide="" if back else "f", tint=tint)
        for s in (-1, 1) if edge else ():
            box(m, "paint", (-w / 2, -.008, s * (h / 2 - .02) - .018), (w / 2, 0, s * (h / 2 - .02) + .018), bevel=0, hide="f", tint=edge)
        at = h / 2 - .06
        for words, font, high, paint in lines:
            word = lay(words, font, high, fine=fine)
            word = moved(word, size=min(1., (w - .08) / size_of(word)[0]))
            tall = size_of(word)[1]
            flat(m, "paint", [(paint, moved(word, 0, at - tall / 2, m.rnd(-1.2, 1.2)))], -.004)
            at -= tall + .05 + .12 * high


def chalk_menu(m, x, z, w, h, title="TODAY", rows=FOOD, frame="varnish", tint=None, slate="#20302a", font="marker", ink="chalk", price="butter", lean=0.):
    """A framed blackboard with its dishes written out, its middle at x, z on a wall."""
    with m.at(x, 0, z, tip=lean):
        box(m, "smooth", (-w / 2, -.022, -h / 2), (w / 2, -.004, h / 2), bevel=0, tint=slate)
        for s in (-1, 1):
            beam(m, frame, (s * w / 2, -.018, -h / 2 - .02), (s * w / 2, -.018, h / 2 + .02), .05, .034, up=OUT, bevel=.004, tint=tint)
            beam(m, frame, (-w / 2, -.018, s * h / 2), (w / 2, -.018, s * h / 2), .05, .036, up=OUT, bevel=.004, tint=tint)
        gap = (h - .1) / (len(rows) + 1.3)
        written(m, [(title, "")], w - .16, h / 2 - .04, gap * .72, gap * 1.2, font, price, y=-.0245)
        written(m, rows, w - .14, h / 2 - .05 - gap * 1.25, gap * .56, gap, font, ink, price, y=-.0245)


# on a counter: each stands at x, y on 0 -----------------------------------------------------------------------

def napkins(m, x, y):
    box(m, "chrome", (x - .06, y - .05, 0), (x + .06, y + .05, .13), bevel=.008, hide="b", tint="silver")
    box(m, "smooth", (x - .035, y - .053, .02), (x + .035, y - .05, .11), bevel=0, hide="f", tint="white")


def sauces(m, x, y, inks=("red", "mustard", "#3c1a10")):
    """Squeeze bottles and the hot one in a wire carrier."""
    for k, ink in enumerate(inks):
        lathe(m, "plastic", [(.027, 0), (.027, .1), (.01, .125), (.004, .165), (0, .165)], x + (k - 1) * .062, y, .002, 7, limit=60, tint=ink)
    box(m, "varnish", (x - .1, y - .035, 0), (x + .1, y + .035, .03), bevel=0, hide="b")


def eggs(m, x, y):
    """A big jar of pickled eggs, or so they say."""
    lathe(m, "glass", [(.075, 0), (.085, .02), (.085, .17), (.06, .2), (.06, .215)], x, y, .002, 10, limit=60, tint="#d9dfae", fade=.4)
    lathe(m, "gloss", [(.066, .205), (.066, .235), (0, .24)], x, y, .002, 10, limit=60, tint="red")
    for k in range(7):
        a = k * 2.4
        lathe(m, "smooth", [(0, 0), (.022, .012), (.018, .035), (0, .046)], x + .04 * math.cos(a), y + .04 * math.sin(a), .01 + k * .018, 5, limit=100, tint="cream")


def boat(m, x, y, turn=0., tint="red"):
    """A paper tray of fritters with a wedge of lime."""
    with m.at(x, y, .002, turn=turn):
        a, b = [(-.07, -.04), (.07, -.04), (.07, .04), (-.07, .04)], [(-.1, -.065), (.1, -.065), (.1, .065), (-.1, .065)]
        for k in range(4):
            p, q, r, s = a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]
            m.quads("smooth", [[(*p, 0), (*q, 0), (*r, .045), (*s, .045)]], tint=tint if k % 2 else "white")
            m.quads("smooth", [[(*q, .002), (*p, .002), (*s, .045), (*r, .045)]], tint="white")
        for k in range(6):
            fritter(m, (k % 3 - 1) * .055 + m.rnd(-.01, .01), (k // 3 - .5) * .05, .008 + .008 * (k % 2), .027)


def cup(m, x, y, tint="white", straw="red", high=.13):
    """A paper cup with a straw in it."""
    lathe(m, "smooth", [(.028, 0), (.041, high), (.036, high - .012), (0, high - .014)], x, y, .002, 8, limit=60, tint=tint)
    if straw:
        rod(m, "plastic", (x, y, high * .5), (x + m.rnd(-.03, .03), y + .02, high + .09), .004, 4, end="none", tint=straw)


def beer(m, x, y, tint="#4a2a10"):
    lathe(m, "plastic", [(.031, 0), (.031, .13), (.012, .18), (.012, .23), (0, .23)], x, y, .002, 7, limit=60, tint=tint)
    lathe(m, "smooth", [(.0325, .04), (.0325, .1)], x, y, .002, 7, limit=60, tint=m.pick(("butter", "chalk", "red")))


def tips(m, x, y):
    """A pickle jar for tips, with notes in it."""
    lathe(m, "glass", [(.05, 0), (.055, .02), (.055, .12), (.042, .135), (.042, .15)], x, y, .002, 9, limit=60, tint="#dfe8e4", fade=.35)
    for k in range(3):
        with m.at(x + m.rnd(-.01, .01), y, .02, turn=k * 60, lean=m.rnd(-14, 14)):
            box(m, "smooth", (-.018, -.002, 0), (.018, .002, .15 + .02 * k), bevel=0, hide="b", tint="sage")


def limes(m, x, y, n=7, bowl="aqua", r=.03, tint="#8fa53a"):
    """Limes in a bowl, or in no bowl."""
    if bowl:
        lathe(m, "smooth", [(.05, 0), (.12, .055), (.11, .055), (.04, .01), (0, .01)], x, y, .002, 10, limit=60, tint=bowl)
    for k in range(n):
        a, far = k * 2.4, .06 * math.sqrt(k / n)
        fruit(m, x + far * math.cos(a), y + far * math.sin(a), .025 * bool(bowl) + .03 * (k < n // 2) * bool(bowl) + r, r, tint)


def fruit(m, x, y, z, r, tint, seg=6, long=1.12):
    """A round fruit lying down. 36 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 180), lean=90):
        lathe(m, "smooth", [(0, -r * long), (r * .8, -r * .6), (r, 0), (r * .75, r * .65), (0, r * long)], 0, 0, 0, seg, limit=100, tint=tint, vary=.12)


def bell(m, x, y):
    lathe(m, "varnish", [(.05, 0), (.05, .015), (0, .015)], x, y, .002, 10)
    lathe(m, "brass", [(.042, .022), (.036, .045), (.012, .06), (.006, .07), (0, .07)], x, y, .002, 10, limit=60, tint="gold")


def paper(m, x, y, turn=0.):
    """A pile of menus under a shell or a stone."""
    for k in range(3):
        with m.at(x, y, .002 + k * .003, turn=turn + m.rnd(-7, 7)):
            box(m, "smooth", (-.07, -.1, 0), (.07, .1, .0025), bevel=0, hide="b", tint=("butter", "white", "butter")[k])


def board(m, x, y, turn=0., w=.42, d=.27, knife=True, top="plastic", tint="white"):
    """A chopping board, scarred and stained, with a long knife, half a lime and diced conch on it."""
    with m.at(x, y, .002, turn=turn):
        box(m, top, (-w / 2, -d / 2, 0), (w / 2, d / 2, .022), bevel=.006, hide="b", tint=tint)
        for k in range(8):
            u, v = m.rnd(-.03, w * .4), m.rnd(-d * .3, d * .3)
            box(m, "smooth", (u, v, .022), (u + .02, v + .017, .037), bevel=0, hide="b", tint=m.pick(("white", "#efc9bd", "#efc9bd", "#b6443a", "#5f8a3a")))
        fruit(m, -w * .3, d * .2, .045, .026, "#8fa53a")
        if knife:
            with m.at(-w * .1, -d * .28, .024, turn=m.rnd(-12, 12)):
                m.quads("chrome", [[(0, -.018, .002), (.2, -.014, .002), (.24, .012, .002), (0, .012, .002)]], tint="silver")
                box(m, "varnish", (-.12, -.014, 0), (0, .014, .018), bevel=.004, hide="b")


def spread(m, spots, y=-.3):
    """Several of these along a counter: [(x, function, its words), ...]."""
    for x, what, *words in spots:
        what(m, x, y + m.rnd(-.06, .06), **(words[0] if words else {}))


# on the deck --------------------------------------------------------------------------------------------------

def speakers(m, x, y, z, turn=0., tall=2, tint="black", trim="silver"):
    """Home-made speaker boxes on top of each other, their fronts to -y: two big cones each, a horn on top, and the wire that feeds them."""
    with m.at(x, y, z, turn=turn):
        for k in range(tall):
            low, w = k * .74 + .02, .62 - .05 * k
            with m.at(m.rnd(-.03, .03), 0, low, turn=m.rnd(-5, 5)):
                box(m, "paint", (-w / 2, -.24, 0), (w / 2, .24, .72), bevel=.012, hide="b" if k else "", tint=tint)
                for c, r in ((.25, .2), (.56, .1)):
                    _cone(m, c, r, trim)
                for s in (-1, 1):
                    box(m, "steel", (s * (w / 2 + .004) - .006, -.05, .5), (s * (w / 2 + .004) + .006, .05, .54), bevel=0, tint=trim)
        tube(m, "rubber", [(.1, .25, .3), (.16, .33, .05), (.4, .4, .015), (.9, .3, .012)], .008, 5, tint="black")


def _cone(m, z, r, trim):
    with m.at(0, -.241, z, tip=90):
        lathe(m, "chrome", [(r * 1.08, 0), (r * 1.06, .012), (r * .97, .012)], 0, 0, 0, 16, limit=60, tint=trim)
        lathe(m, "rubber", [(r * .97, .01), (r * .86, .018), (r * .8, .004), (r * .3, -.0), (r * .28, .03), (0, .035)], 0, 0, 0, 16, limit=70, tint="charcoal")


def drum_table(m, x, y, z, tint="royal", top="varnish", r=.46):
    """An oil drum with a round of boards bolted on it."""
    with m.at(x, y, z):
        yard_more.drum(m, 0, 0, 0, tint=tint)
        for k in range(5):
            a, b = -r + k * 2 * r / 5, -r + (k + 1) * 2 * r / 5
            long = math.sqrt(max(.02, r * r - min(abs(a), abs(b)) ** 2))
            box(m, top, (-long, a + .003, .9), (long, b - .003, .93), bevel=.005)


def crates(m, x, y, z, high=3, turn=0., tints=("red", "royal", "mustard")):
    """Plastic crates of empty bottles, piled up."""
    with m.at(x, y, z, turn=turn):
        for k in range(high):
            with m.at(m.rnd(-.015, .015), m.rnd(-.015, .015), k * .285, turn=m.rnd(-4, 4)):
                props.prop(m, "crate_plastic", 0, 0, 0, tint=tints[k % len(tints)], light=True)


def plastic_chair(m, x, y, z, turn=0., tint="white"):
    """The light plastic chair, a millimetre fatter all over: its seat is so thin that its two sides would flicker through one another."""
    p, n, uv, t = props.shape("chair_plastic", True)
    with m.at(x, y, z, turn):
        m.put("atlas_props", p + n * .001, t, n, uv, tint=tint)


def meter(m, x, z, top):
    """An electric meter on a wall with its pipe going up to `top`: 130 triangles, a seventh of the one in fittings."""
    box(m, "steel", (x - .11, -.09, z - .17), (x + .11, 0, z + .17), bevel=.008, hide="f", tint="silver")
    with m.at(x, -.09, z + .05, tip=90):
        lathe(m, "chrome", [(.082, 0), (.082, .02), (.07, .026)], seg=10, limit=50, tint="silver")
        lathe(m, "gloss", [(.07, .02), (.066, .05), (0, .07)], seg=10, limit=60, tint="#3a4448")
    for a, b in ((z + .17, top), (-.1, z - .17)):
        rod(m, "steel", (x, -.045, a), (x, -.045, b), .019, 6, end="none", tint="grey")


def cooler(m, x, y, z, turn=0., tint="red"):
    """A picnic cool box."""
    with m.at(x, y, z, turn=turn):
        furniture.cool_box(m, 0, 0, 0, tint=tint)


def bulbs(m, spots, y, tint="#ffd59a", dead=.1, r=.022):
    """Lamps in their sockets on a face at y, at each (x, z) of a wall's frame, the odd one burnt out. 30 triangles each."""
    for x, z in spots:
        out = m.chance(dead)
        with m.facing((x, y, z), (1, 0, 0), (0, 0, 1)):
            lathe(m, "gloss" if out else "lamp", [(r * .8, 0), (r, r * .8), (r * .7, r * 1.6), (0, r * 1.9)], seg=6, limit=100, tint="#8d8778" if out else tint)


def _hanging(a, b, sag, n):
    t = np.linspace(0, 1, n)[:, None]
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t - 4 * sag * t * (1 - t) * (0, 0, 1)


def party_lights(m, points, sag, paints, gap=.42):
    """Coloured bulbs on a black wire from point to point. 29 triangles a bulb."""
    for a, b in zip(points, points[1:]):
        line = _hanging(a, b, sag, max(4, round(math.dist(a, b) / gap) + 1))
        tube(m, "rubber", line, .006, 3, end="none", tint="black")
        for k, (x, y, z) in enumerate((line[1:] + line[:-1]) / 2):
            lathe(m, "lamp", [(0, -.085), (.026, -.06), (.03, -.035), (.014, -.005), (0, .014)], x, y, z, 5, limit=100, tint=paints[k % len(paints)])


def scatter(m, at, paints, long, wide, z=0.):
    """Leaves or petals that lie about, one at each (x, y), folded a little along the middle. Two triangles each."""
    at, n = np.asarray(at, float), len(at)
    a, size = m.dice.uniform(0, 2 * math.pi, n), m.dice.uniform(.75, 1.2, n)[:, None] / 2
    way, side = np.stack([np.cos(a), np.sin(a)], -1) * size * long, np.stack([-np.sin(a), np.cos(a)], -1) * size * wide
    corners = np.stack([at - way, at - side, at + way, at + side], 1)
    high = z + .005 + m.dice.uniform(.05, .22, (n, 4)) * (0, wide, 0, wide)
    m.quads("smooth", np.concatenate([corners, high[..., None]], -1), tint=np.repeat(np.array([light(p) for p in paints])[m.dice.integers(0, len(paints), n)], 4, 0))


def pennants(m, a, b, sag, n, paints, size=.19):
    """Little three-cornered flags on a string."""
    line = _hanging(a, b, sag, n + 1)
    tube(m, "rope", line, .004, 3, end="none")
    for k, (p, q) in enumerate(zip(line, line[1:])):
        u, v, w = p + (q - p) * .08, p + (q - p) * .92, (p + q) / 2 + (m.rnd(-.03, .03), m.rnd(-.04, .04), -size)
        out = np.cross(v - u, w - u)
        out /= np.linalg.norm(out)
        m.put("canvas", np.array([u, v, w]), [(0, 1, 2)], np.repeat(out[None], 3, 0), np.array([(0, 0), (1, 0), (.5, 1)]) * size, tint=paints[k % len(paints)])


def lantern(m, x, z, tint="black"):
    """An iron lantern on a hook, in a wall's frame. 190 triangles."""
    tube(m, "iron", [(x, 0, z + .12), (x, -.1, z + .17), (x, -.16, z + .1)], .009, 5, tint=tint)
    with m.at(x, -.16, z):
        lathe(m, "iron", [(0, .015), (.085, .015), (.085, .03), (.02, .1), (0, .1)], seg=6, limit=20, tint=tint)
        lathe(m, "lamp", [(.045, -.17), (.066, .015)], seg=6, limit=20, tint="#ffdf9e")
        for k in range(6):
            a = math.pi / 3 * k
            rod(m, "iron", (.048 * math.cos(a), .048 * math.sin(a), -.17), (.07 * math.cos(a), .07 * math.sin(a), .02), .005, 4, end="none", tint=tint)
        lathe(m, "iron", [(0, -.21), (.02, -.2), (.052, -.18), (.052, -.165), (0, -.165)], seg=6, limit=20, tint=tint)


def hurricane(m, x, y, z, tint="red"):
    """A storm lantern hanging by its handle from z, or standing if z is .33 above where it stands. 190 triangles."""
    with m.at(x, y, z - .33, turn=m.rnd(0, 90)):
        lathe(m, "gloss", [(0, 0), (.062, 0), (.07, .02), (.066, .05), (.03, .062), (0, .062)], seg=9, limit=50, tint=tint)
        lathe(m, "lamp", [(.028, .06), (.046, .105), (.028, .172)], seg=8, limit=80, tint="#ffdf9e")
        lathe(m, "gloss", [(0, .166), (.036, .168), (.04, .182), (.026, .2), (.03, .225), (0, .235)], seg=9, limit=50, tint=tint)
        for s in (-1, 1):
            tube(m, "gloss", [(s * .06, 0, .03), (s * .072, 0, .1), (s * .066, 0, .18), (s * .02, 0, .215)], .005, 3, end="none", tint=tint)
        tube(m, "iron", [(-.068, 0, .17), (-.045, 0, .28), (0, 0, .33), (.045, 0, .28), (.068, 0, .17)], .0035, 3, end="none", tint="silver")


def knives(m, x, y, turn=0.):
    """Three knives in a block."""
    with m.at(x, y, .002, turn=turn):
        with m.at(0, 0, 0, tip=14):
            box(m, "varnish", (-.06, -.045, 0), (.06, .045, .17), bevel=.005, hide="b")
            for k in range(3):
                box(m, "plastic", (-.045 + .034 * k, -.01, .17), (-.025 + .034 * k, .014, .25 + .02 * (k % 2)), bevel=.003, hide="b", tint=("black", "red", "black")[k])


def greens(m, x, y):
    """Onions, tomatoes and hot peppers for the salad."""
    for k, (r, paint) in enumerate(((.045, "#d9b27a"), (.04, "#e8dccb"), (.042, "#c23a2a"), (.038, "#c23a2a"), (.025, "#4f8a35"), (.024, "#e07a1e"), (.024, "#d9a21e"))):
        a = k * 2.4
        fruit(m, x + .075 * math.sqrt(k) * math.cos(a), y + .055 * math.sqrt(k) * math.sin(a), r + .002, r, paint)


def hot(m, x, y, n=4):
    """Little bottles of the sauce she makes herself."""
    for k in range(n):
        at = x + k * .055, y + .02 * (k % 2), .002
        lathe(m, "plastic", [(.021, 0), (.021, .09), (.009, .115), (.009, .14)], *at, 6, limit=60, tint=("#c8321e", "#d98a1e", "#8f1a10")[k % 3])
        lathe(m, "smooth", [(.0222, .02), (.0222, .07)], *at, 6, limit=60, tint="cream"), lathe(m, "plastic", [(.012, .138), (.012, .165), (0, .166)], *at, 6, limit=60, tint="black")

"""EL PULPO: a low plum-coloured house with a tin porch over its deck, and sprawled across the porch a plaster octopus that does all the cooking."""
import math

import numpy as np

from parts import fittings, porch, rooftop, roofs, roofs_more
from parts.doors import Door
from parts.windows import Window
from shop.colour import tint as light
from shop.letters import flat, lay, moved, raised
from shop.mesh import unit
from shop.solids import beam, box, lathe, rod, tube

from . import shacks_kitchen as kitchen
from . import shacks_things as things
from .shacks_base import DOOR, FLOOR, FRONT, HATCH, MIDDLE, SILL, THING, curve, deck, step, wall

HALF, BACK, TOP = 3.8, -3.1, 3.
SKIN, DARKER, BELLY, TRIM, VIOLET = "#dd6425", "#96300f", "#f2c49a", "turquoise", "#8a4a91"
MENU = (("PULPO PLANCHA", "13"), ("CALDO", "8"), ("FRITURAS", "6"), ("PARGO FRITO", "14"), ("TOSTONES", "4"), ("LIMONADA", "3"))


def draw(m):
    deck(m, -HALF, HALF, BACK, run="x", rim=VIOLET, age=.6)
    step(m, .9, 1.9)
    shell(m)
    front(m)
    roof(m)
    the_porch(m)
    octopus(m)
    on_the_deck(m)
    behind(m)


def shell(m):
    """Upright plum boards with battens, gables at both sides, arms painted reaching up out of the ground."""
    look = dict(clad="batten", tint=VIOLET, trim=TRIM, age=.6, wide=.38, cut=4)
    wall(m, (HALF, BACK), (HALF, FRONT), TOP, top=[(2.15, TOP + .78)], **look)
    wall(m, (-HALF, FRONT), (-HALF, BACK), TOP, top=[(2.15, TOP + .78)], **look)
    wall(m, (-HALF, BACK), (HALF, BACK), TOP, things=[(2.4, 1.1, Window(1.1, .7, "jalousie", trim=TRIM)), (5.9, 0, Door(.84, 2., "flush", TRIM, trim="orange"))], **look)
    for a, b, flip in (((HALF, BACK), (HALF, FRONT), 1), ((-HALF, FRONT), (-HALF, BACK), -1)):
        with m.along(a, b):
            for k, (x, points) in enumerate(ARMS):
                with m.at(2.15 + flip * x, -.041, .36):
                    _painted_arm(m, np.array(points) * (flip, 1), .2 - .02 * k, "orange" if k % 2 else "coral")


# Arms painted on the side walls: where each comes up, and the line it takes.
ARMS = ((-1.45, [(0, 0), (.1, .55), (-.1, 1.1), (.15, 1.65), (.6, 1.7), (.62, 1.35), (.35, 1.3)]), (-.35, [(0, 0), (-.18, .6), (.1, 1.3), (-.05, 2.), (.3, 2.5), (.62, 2.25), (.42, 2.02)]),
        (.75, [(0, 0), (.16, .5), (-.06, .95), (.16, 1.5), (.02, 1.95), (-.32, 1.9), (-.28, 1.62)]), (1.6, [(0, 0), (-.14, .45), (.05, .9), (-.15, 1.25), (-.5, 1.15), (-.42, .9)]))


def _painted_arm(m, points, r, paint):
    """A tapering arm with its suckers, flat on a wall."""
    line = curve(points, 17)
    way = np.gradient(line, axis=0)
    off = np.stack([-way[:, 1], way[:, 0]], -1) / np.linalg.norm(way, axis=1)[:, None] * (r * np.linspace(1, .12, len(line)) ** .8)[:, None]
    loop = np.concatenate([line + off, (line - off)[::-1]])
    ring = np.stack([np.cos(np.arange(6) * math.pi / 3), np.sin(np.arange(6) * math.pi / 3)], -1)
    dots = [line[k] - off[k] * .45 + ring * r * .3 * (1 - k / 19) for k in range(1, 15, 2)]
    flat(m, "wallpaint", [(paint, [[loop]]), ("cream", [[d] for d in dots])], 0, fade=.9)


# the front ----------------------------------------------------------------------------------------------------

def front(m):
    hx, dx = HALF - MIDDLE, HALF - DOOR
    w, h = HATCH
    u = THING(w, h, kitchen.hatch, back=[(kitchen.fridge, -2.5, -1.75, dict(lit=True, tint="red")), (kitchen.fryer, -1.55, -.1, dict(hood="#9a8f7e")), (kitchen.pans, .05, 1.2), (kitchen.shelf, 1.3, 2.5, dict(rows=(kitchen.tins, kitchen.bottles, kitchen.tins)))],
              wall="seafoam", dado="teal", trim="orange", top=("paint", "orange"), legs="post", leg=TRIM, lamps=(kitchen.tubes(-.9, 1.),), goods=(_counter,),
              flap=lambda m: kitchen.raised(m, w, h, 86, kitchen.boarded(w, h, lambda a: "orange", "butter"), props="none"))
    wall(m, (HALF, FRONT), (-HALF, FRONT), TOP, things=[(hx, SILL, u), (dx, 0, Door(1.1, 2.04, "louvre", "orange", trim=TRIM, double=True))], clad="batten", tint=VIOLET, trim=TRIM, age=.35, wide=.38, cut=4)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        with m.at(y=-.026):                                                     # clear of the battens
            things.chalk_menu(m, 7.14, 1.9, .62, 1.15, "HOY", MENU, frame="gloss", tint="orange")
        for x in (hx - w / 2 + .25, hx + w / 2 - .25):
            rod(m, "zinc", (x, -1.2, 2.66), (x, -1.3, 2.86), .008, 5, end="none", tint="silver")


def _counter(m):
    things.spread(m, [(-2., things.beer), (-1.86, things.beer, dict(tint="#23402a")), (-1.3, things.boat, dict(turn=12, tint="orange")), (-.85, things.sauces, dict(inks=("red", "#5f7a2a", "#c9781e"))), (-.2, things.limes, dict(bowl="butter")),
                      (.45, things.bell), (1., things.boat, dict(turn=-20, tint="orange")), (1.5, things.napkins), (2., things.paper, dict(turn=10))])


def roof(m):
    with m.at(0, (FRONT + BACK) / 2):
        slopes = roofs.gable(m, 2 * HALF, FRONT - BACK, TOP, .78, roofs.Style("crimp", tint="#b7a7a2", trim=TRIM, under="haint", age=.8, open_=False), over=.2, rake=.28)
        rooftop.spread(m, slopes[1], "crimp", ["vent", "patch", "aerial"])


def the_porch(m):
    """Tin on four posts, rolled over its front edge, with lamps strung under it."""
    with m.at(0, FRONT + .02):
        roofs_more.porch_roof(m, 7.9, 2.74, 2.96, 2.5, "bull", "seam", tint="#6fa79f", trim="haint", age=.7)
    rod(m, "gloss", (-3.96, FRONT + 2.76, 2.485), (3.96, FRONT + 2.76, 2.485), .024, 6, tint=TRIM)
    for x in (-3.68, -1.35, 1.75, 3.68):
        porch.column(m, x, 3.72, FLOOR, 2.42, "chamfer", .11, tint=TRIM)
        for way in (-1, 1):
            if abs(x + way * .4) < 3.7:
                porch.bracket(m, x + way * .055, 3.72, 2.42, (way, 0), .34, "scroll", tint="orange")
    beam(m, "gloss", (-3.85, 3.72, 2.5), (3.85, 3.72, 2.5), .1, .16, bevel=.008, tint=TRIM)
    porch.rail(m, (-3.62, 3.72, FLOOR), (-1.4, 3.72, FLOOR), "cross", .9, tint=TRIM, top="orange")
    things.party_lights(m, [(-3.6, 3.55, 2.4), (-1.3, 3.5, 2.4), (1.2, 3.5, 2.4), (3.6, 3.55, 2.4)], .17, ("#ffd59a", "#ff8a4a", "#ffd59a", "#63d0c0"), .62)


# the octopus --------------------------------------------------------------------------------------------------

BODY = np.array([-.62, 2.5, 2.95])
PORCH = (1.22, 3.34), (2.95, 2.76)                         # how high the porch's tin is, from the wall to where it begins to roll over
DOWN = np.array([0, 0, -1.])


def octopus(m):
    """Plaster over chicken wire, painted every spring. Two arms hold the name, two have hold of the posts, the others are busy."""
    _head(m)
    for points, r, under, first in LIMBS:
        _arm(m, points, r, under, first)
    with m.at(-.62, 4.03, 2.8):
        sign(m)
    _pan(m, 1.72, 2.62, 4.5)
    with m.at(-2.86, 2.62, 4.12, lean=14, size=2.4):
        things.beer(m, 0, 0), lathe(m, "plastic", [(0, .002), (.031, .002)], seg=7, tint="#4a2a10")


def _round(x, y, z0, z1, r0, r1, turns, start, n=13):
    """Places on a winding line round something upright, closing on it as the arm gets thinner."""
    a = np.linspace(start, start + turns * 2 * math.pi, n)
    return [(x + r * math.cos(t), y + r * math.sin(t), z) for t, z, r in zip(a, np.linspace(z0, z1, n), np.linspace(r0, r1, n))]


LIMBS = (      # the line of an arm from the body out, how thick it starts, which way its suckers look (or the post it has hold of), and how far out they begin
    ([BODY + (.3, .25, .09), (.02, 3.3, 3.04), (.62, 3.85, 3.32), (.92, 4.1, 3.26), (1., 4.16, 2.98), (.9, 4.14, 2.7), (.74, 4.12, 2.66)], .2, (0, -1, -.4), 1),
    ([BODY + (-.3, .25, .09), (-1.2, 3.3, 3.04), (-1.86, 3.85, 3.32), (-2.16, 4.1, 3.26), (-2.24, 4.16, 2.98), (-2.14, 4.14, 2.7), (-1.98, 4.12, 2.66)], .2, (0, -1, -.4), 1),
    ([BODY + (.45, .1, .12), (.9, 2.75, 3.04), (2., 3.1, 2.99), (3., 3.6, 2.94), (3.4, 3.92, 2.84), (3.66, 4.1, 2.56), *_round(3.68, 3.72, 2.3, 1.12, .24, .115, -2.2, 1.35), (3.84, 3.6, 1.02), (3.97, 3.66, .97), (4.06, 3.73, 1.02), (4.07, 3.77, 1.12), (4.01, 3.77, 1.18), (3.95, 3.76, 1.15)], .2, (3.68, 3.72), .42),
    ([BODY + (-.45, .1, .12), (-1.9, 2.75, 3.04), (-2.6, 3.2, 2.98), (-3.05, 3.6, 2.94), (-3.4, 3.92, 2.84), (-3.66, 4.1, 2.56), *_round(-3.68, 3.72, 2.3, 1.5, .24, .12, 1.2, 1.79, 8), (-3.84, 3.6, 1.42), (-3.97, 3.66, 1.37), (-4.06, 3.73, 1.42), (-4.07, 3.77, 1.52), (-4.01, 3.77, 1.58), (-3.95, 3.76, 1.55)], .2, (-3.68, 3.72), .42),
    ([BODY + (.4, -.1, .1), (.45, 2.3, 3.05), (1.15, 2.2, 3.27), (1.62, 2.4, 3.8), (1.5, 2.62, 4.3), (1.72, 2.7, 4.55), (1.95, 2.6, 4.42), (1.86, 2.5, 4.28)], .19, (1, .4, 0), .36),
    ([BODY + (-.4, -.1, .1), (-1.6, 2.3, 3.05), (-2.3, 2.2, 3.22), (-2.85, 2.4, 3.7), (-2.74, 2.66, 4.1), (-2.9, 2.76, 4.34), (-3.05, 2.6, 4.3), (-2.95, 2.48, 4.16)], .19, (-1, .4, 0), .36),
    ([BODY + (.3, -.3, .1), (.1, 1.7, 3.1), (.9, 1.0, 3.34), (1.9, .55, 3.5), (2.6, .2, 3.62), (2.95, .45, 3.52), (2.7, .65, 3.44)], .18, (0, 0, -1), 1),
    ([BODY + (-.3, -.3, .1), (-1.3, 1.7, 3.1), (-1.9, .9, 3.36), (-2.5, .3, 3.58), (-2.75, -.3, 3.78), (-2.4, -.45, 3.86), (-2.3, -.1, 3.7)], .18, (0, 0, -1), 1))


def _arm(m, points, r, under, first, seg=8):
    """One arm, thinner all the way to its tip: dark and blotched on its back, pale below, with two rows of suckers from `first` of its length on."""
    line, thick, far = _places(points, r)
    way = unit(np.gradient(line, axis=0))
    low = _below(line, under)
    side = unit(low - way * (low * way).sum(1, keepdims=True))
    across = np.cross(way, side)
    a = np.linspace(0, 2 * math.pi, seg + 1)
    n = np.cos(a)[None, :, None] * side[:, None] + np.sin(a)[None, :, None] * across[:, None]
    net = line[:, None] + n * thick[:, None, None]
    uv = np.stack(np.broadcast_arrays(far[:, None] * 1., a[None] * r), -1) + m.rnd(0, 5)
    m.grid("stucco", net, n, uv, tint=_skin(m, (1 - np.cos(a)) / 2, len(line)))
    m.put("stucco", np.concatenate([net[-1, :-1], [line[-1] + way[-1] * thick[-1]]]), [(j, (j + 1) % seg, seg) for j in range(seg)], np.concatenate([n[-1, :-1], way[-1:]]), tint=DARKER)
    _knocks(m, net, n, uv, 2 if r > .18 else 0)
    if first < 1:
        _suckers(m, line, thick, far, way, side, across, first)


def _places(points, r, turn=.5, long=.24):
    """Places along an arm, closer together where it bends; how thick it is at each, and how far from the body."""
    fine = curve(points, 400)
    step = np.linalg.norm(np.diff(fine, axis=0), axis=1)
    run = np.concatenate([[0], np.cumsum(step)])
    bend = np.linalg.norm(np.gradient(unit(np.gradient(fine, axis=0)), axis=0), axis=1) / np.gradient(run)
    need = np.hypot(1 / long, bend / turn)
    many = np.concatenate([[0], np.cumsum((need[1:] + need[:-1]) / 2 * step)])
    far = np.interp(np.linspace(0, many[-1], math.ceil(many[-1]) + 1), many, run)
    return np.stack([np.interp(far, run, fine[:, k]) for k in range(3)], -1), r * (1 - .9 * (far / run[-1]) ** 1.3), far


def _below(line, under):
    """Which way the underside looks at each place: one way all along, or, for an arm that has hold of a post, down at first and then in towards the post."""
    if len(under) == 3:
        return np.tile(np.asarray(under, float), (len(line), 1))
    flat_way = np.concatenate([np.asarray(under, float) - line[:, :2], np.zeros((len(line), 1))], 1)
    near = np.clip((2.75 - line[:, 2:]) / .35, 0, 1)
    return DOWN * (1 - .55 * near) + unit(flat_way) * near


def _skin(m, back, rows):
    """Paints for a net of skin: back says for each place round it how far it is from the belly, 0 to 1. The blotches run on over several rows."""
    cols = len(back)
    spots = m.dice.random((rows + 2, cols))
    spots[:, -1] = spots[:, 0]
    spots = (spots[:-2] + spots[1:-1] + spots[2:]) / 3
    pale = np.clip((.34 - back) * 4, 0, 1)[None, :, None] * .8
    dark = np.clip((back - .35) * .5 + (spots - .5) * 2.1, 0, .85)[..., None]
    tone = light(SKIN) * (1 - dark) + light(DARKER) * dark
    return (tone * (1 - pale) + light(BELLY) * pale).reshape(-1, 3)


def _knocks(m, net, n, uv, many):
    """Where ladders, heads and frying pans have knocked the plaster off."""
    rows, cols = net.shape[:2]
    for _ in range(many):
        i, j = int(m.dice.integers(rows // 3, rows - 4)), int(m.dice.integers(cols - 1))
        u, v = np.arange(i - 1, i + 3), (np.arange(j - 1, j + 3) % (cols - 1))
        fade = np.array([[0, .3, .36, 0], [.36, .8, .7, .3], [.3, .7, .78, .36], [0, .3, .36, 0]]) * m.rnd(.9, 1.1)
        m.grid("spallraw", (net + n * .0026)[np.ix_(u, v)], n[np.ix_(u, v)], uv[u][:, :4] + m.dice.uniform(0, 3, 2), fade=fade.ravel())


def _suckers(m, line, thick, far, way, side, across, first):
    """Two rows of cups, each as wide as the arm allows there. Six triangles a cup: a raised rim, dark in the middle."""
    at, stops = first * far[-1], []
    while at < far[-1] * .985:
        stops.append(at)
        at += max(.036, 1.12 * np.interp(at, far, thick))
    at = lambda v: np.stack([np.interp(stops, far, v[:, k]) for k in range(3)], -1)
    mid, t, w, s, c = at(line), np.interp(stops, far, thick)[:, None], *(unit(at(v)) for v in (way, side, across))
    ring = np.arange(6) * math.pi / 3
    for turn in (-.56, .56):
        out, over = s * math.cos(turn) + c * math.sin(turn), c * math.cos(turn) - s * math.sin(turn)
        foot = (mid + out * t * .84)[:, None] + (w[:, None] * np.cos(ring)[None, :, None] + over[:, None] * np.sin(ring)[None, :, None]) * t[:, None] * .44
        p = np.concatenate([foot, (mid + out * t * 1.16)[:, None]], 1)
        n = np.concatenate([unit(foot - (mid + out * t * .8)[:, None]), out[:, None]], 1)
        fan = np.array([((k + 1) % 6, k, 6) for k in range(6)])
        tone = np.tile(np.concatenate([np.tile(light(BELLY), (6, 1)), [light("#a8583a")]]), (len(p), 1))
        m.put("smooth", p.reshape(-1, 3), (fan + 7 * np.arange(len(p))[:, None, None]).reshape(-1, 3), n.reshape(-1, 3), tint=tone)


def _head(m, n=17, seg=22):
    """The bag of its body leaning back, two eyes that follow you along the alley, and the brows over them."""
    line = curve([(0, .05, -.15), (0, .02, .3), (0, -.02, .7), (.03, -.16, 1.1), (.08, -.36, 1.5), (.14, -.52, 1.8)], n) + BODY
    t = np.linspace(0, 1, n)
    thick = np.interp(t, (0, .15, .36, .5, .68, .86, .96, 1), (.56, .5, .4, .46, .57, .46, .24, .0))
    way = unit(np.gradient(line, axis=0))
    a, across = np.linspace(0, 2 * math.pi, seg + 1), np.array([1., 0, 0])
    out = np.cos(a)[None, :, None] * across + np.sin(a)[None, :, None] * np.cross(way, across)[:, None]
    net = line[:, None] + out * (thick[:, None] * (1 + .018 * np.sin(a * 7 + t[:, None] * 9) * (t[:, None] > .4)))[..., None]
    net[0, :, 2] = np.interp(net[0, :, 1], *PORCH)                              # its foot follows the tin it sits on
    normal = unit(out - way[:, None] * np.gradient(thick, 1 / n)[:, None, None] / np.linalg.norm(np.gradient(line, 1 / n, axis=0), axis=1)[:, None, None])
    uv = np.stack(np.broadcast_arrays(t[:, None] * 2.2, a[None] * .5), -1)
    back = .5 + .5 * np.clip(-np.sin(a) * .5 + .4, 0, 1)
    m.grid("stucco", net, normal, uv, tint=_skin(m, back, n).reshape(n, seg + 1, 3).reshape(-1, 3))
    _knocks(m, net[:-3], normal[:-3], uv[:-3], 3)
    for s in (-1, 1):
        with m.at(*(BODY + (s * .29, .26, .72)), turn=s * -16, tip=-84):
            lathe(m, "stucco", [(0, -.14), (.21, -.14), (.225, 0), (.19, .08), (.16, .09)], seg=14, tint=SKIN)          # closed behind, where it stands out of the head
            lathe(m, "gloss", [(.16, .06), (.14, .12), (.075, .165), (0, .18)], seg=14, limit=60, tint="#f3e7b8")
            box(m, "gloss", (-.1, -.03, .1), (.1, .03, .188), bevel=.012, hide="b", tint="black")
        with m.at(*(BODY + (s * .3, .32, .94)), turn=s * -16, tip=10, lean=s * -18):
            tube(m, "stucco", [(-.22, 0, -.03), (-.08, .05, .03), (.1, .05, .03), (.23, 0, -.03)], (.03, .06, .06, .03), 7, tint=DARKER)


def _pan(m, x, y, z):
    """A frying pan with a fish in it, held up for everybody to see."""
    with m.at(x, y, z, turn=35, tip=-32, lean=10):
        rod(m, "iron", (-.1, 0, 0), (.38, 0, .05), .024, 6, tint="charcoal")
        with m.at(.66, 0, .05):
            lathe(m, "iron", [(0, 0), (.26, 0), (.32, .07), (.3, .07), (.25, .015), (0, .015)], seg=14, limit=60, tint="charcoal")
            tube(m, "smooth", [(-.24, 0, .05), (-.1, 0, .06), (.1, 0, .06), (.19, 0, .05), (.27, 0, .05)], (.02, .075, .06, .018, .06), 6, tint="sky")


def sign(m):
    """The name on three planks, where the arms have it."""
    w, h = 3.5, .66
    with m.along((w / 2, .0), (-w / 2, .0)):
        for k in range(3):
            slip = m.rnd(-.05, .05)
            box(m, "paint", (slip, -.03, -h / 2 + k * h / 3 + .003), (w + slip, 0, -h / 2 + (k + 1) * h / 3 - .003), bevel=.005, cut=1.8, tint="royal", vary=.07)
        words = moved(lay("EL PULPO", "retro", fit=(w - .4, h - .16), fine=.03), w / 2)
        flat(m, "paint", [("navy", moved(words, .035, -.035))], -.0335)
        raised(m, "gloss", words, .045, -.03, "butter", edge="orange", loose=.4)


# the deck and the back ----------------------------------------------------------------------------------------

def on_the_deck(m):
    for x in (-2.56, -1.28, 0, 1.28):
        with m.at(x, 2.28 + m.rnd(-.05, .05), FLOOR, turn=m.rnd(0, 360)):
            stool(m)
    with m.at(-2.75, 3.15, FLOOR):
        _table(m)
    for x, y, t, paint in ((-3.4, 3.2, 95, "orange"), (-2.1, 3.3, -80, "turquoise")):
        things.plastic_chair(m, x, y, FLOOR, t, paint)
    for x, y, paint in ((3.45, 2.1, "orange"), (3.52, 2.62, "turquoise")):
        _aloe(m, x, y, paint)


def stool(m):
    """A round of wood on an iron pipe bolted to the deck."""
    lathe(m, "iron", [(.11, 0), (.11, .012), (.026, .04), (.024, .66), (.08, .68)], seg=7, tint="charcoal")
    lathe(m, "gloss", [(.1, .68), (.18, .68), (.185, .71), (.17, .73), (0, .73)], seg=13, limit=50, tint=TRIM)


def _table(m):
    """A cable drum's side on a keg, oilcloth tacked over it."""
    lathe(m, "chrome", [(.19, 0), (.2, .05), (.19, .1), (.19, .6), (.2, .65), (.17, .7)], seg=12, tint="silver")
    lathe(m, "gloss", [(0, .7), (.42, .7), (.43, .715), (.43, .74), (.42, .75), (0, .75)], seg=18, limit=40, tint="orange")
    with m.at(0, 0, .75):
        things.boat(m, .1, .1, 30, "orange"), things.beer(m, -.16, .08), things.beer(m, -.1, -.18, "#23402a")


def _aloe(m, x, y, paint):
    """An aloe in a paint tin."""
    with m.at(x, y, FLOOR):
        lathe(m, "steel", [(.13, 0), (.135, .01), (.13, .26), (.137, .27), (.12, .27), (.12, .23), (0, .23)], seg=12, limit=50, tint=paint)
        for k in range(9):
            a, far = k * 2.4, .1 + .018 * (k % 4)
            tip = np.array([math.cos(a), math.sin(a)]) * far * 1.9
            tube(m, "smooth", [(0, 0, .2), (*tip * .55, .38), (*tip, .46 + .05 * (k % 3))], (.026, .02, .002), 4, tint=m.pick(("sage", "green", "sage")))


def behind(m):
    """Where he beats them soft on a stone, hangs them up to dry and keeps the clay pots they are caught in, strung up by the neck."""
    with m.along((-HALF, BACK), (HALF, BACK)):
        things.poster(m, 4.1, 2.26, 1.16, .52, (("PULPEROS", "marker", .17, "oxblood"), ("aqui atras >", "hand", .12, "navy")), "cream", lean=-2.5, y=-.06, stuff="paint", edge="orange", fine=.05)
        _trough(m, 4.15)
        for x, n in ((.55, 3), (6.72, 2), (7.12, 2)):
            _pots(m, x, 2.42, n)
        fittings.bulkhead(m, 5.12, 0, 2.3, cage=False)
    line = [(-3.7, -3.75, 2.15), (-.6, -3.75, 2.15)]
    for x, *_ in line:
        beam(m, "bare", (x, -3.75, FLOOR - .3), (x, -3.75, 2.25), .07, .07, bevel=.005, tint="tan")
    tube(m, "rope", [line[0], (-2.15, -3.75, 2.06), line[1]], .008, 4, end="none")
    for x in (-3.2, -2.65, -1.75, -1.15):
        _drying(m, x, -3.75, 2.07)


def _trough(m, x):
    """A concrete trough under a tap, with the flat stone at its end where the beating is done, and one that waits its turn."""
    for a, b in ((-.62, -.55), (.0, .07)):
        box(m, "concrete", (x + a, -.56, FLOOR), (x + b, -.06, FLOOR + .72), bevel=.01, cut=.5, tint="silver")
    for lo, hi in (((-.55, -.56, .46), (0, -.49, .72)), ((-.55, -.13, .46), (0, -.06, .72)), ((-.55, -.5, .46), (0, -.12, .52))):
        box(m, "concrete", (x + lo[0], lo[1], FLOOR + lo[2]), (x + hi[0], hi[1], FLOOR + hi[2]), bevel=0, tint="silver")
    m.quads("water", [[(x - .55, -.5, FLOOR + .64), (x, -.5, FLOOR + .64), (x, -.13, FLOOR + .64), (x - .55, -.13, FLOOR + .64)]], tint="#86a7a0", fade=.55)
    box(m, "stone", (x + .07, -.52, FLOOR + .6), (x + .66, -.08, FLOOR + .7), bevel=.02, tint="silver")
    box(m, "cinder", (x + .44, -.5, FLOOR), (x + .62, -.1, FLOOR + .6), bevel=.008, tint="silver")
    tube(m, "zinc", [(x - .28, -.03, FLOOR), (x - .28, -.03, FLOOR + .98), (x - .28, -.1, FLOOR + 1.04), (x - .28, -.2, FLOOR + .95)], .014, 5, tint="silver")
    with m.at(x + .36, -.3, FLOOR + .76, turn=20, tip=88):
        _drying(m, 0, 0, .2)


def _pots(m, x, top, n):
    """The pots an octopus takes for a cave, n of them on one rope down the wall."""
    rod(m, "rope", (x, -.12, top + .02), (x, -.12, top - .42 * n + .2), .009, 4, end="none"), rod(m, "iron", (x, 0, top), (x, -.16, top + .03), .01, 4)
    for k in range(n):
        with m.at(x + m.rnd(-.02, .02), -.15, top - .3 - .42 * k, turn=m.rnd(0, 360), tip=m.rnd(-9, 9), lean=m.rnd(-10, 10)):
            lathe(m, "terracotta", [(0, -.17), (.05, -.17), (.115, -.1), (.13, .0), (.08, .13), (.098, .17), (.075, .17), (0, .05)], seg=8, limit=60, tint=m.pick(("clay", "terracotta", "tan")), vary=.08)


def _drying(m, x, y, z):
    """An octopus hung up to dry by its head."""
    lathe(m, "smooth", [(0, -.19), (.05, -.18), (.055, -.1), (.03, -.02), (0, .01)], x, y, z, 7, limit=90, tint="#9a5a4e")
    for k in range(6):
        a = k * math.pi / 3
        tube(m, "smooth", [(x + .02 * math.cos(a), y + .02 * math.sin(a), z - .17), (x + .06 * math.cos(a), y + .05 * math.sin(a), z - .34), (x + .035 * math.cos(a), y + .03 * math.sin(a), z - .5 - m.rnd(0, .08))], (.018, .013, .004), 4, end="none", tint="#a5655a")

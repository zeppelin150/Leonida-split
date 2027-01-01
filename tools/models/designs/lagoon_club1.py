"""Ola Azul, the first beach club: white and blue, swept twice a day, the chairs in line. A swell of painted waves runs along its kitchen, white sails are
stretched over the bar between raking masts, and two blue ones shade the tables at the sides."""
import math

import numpy as np

from parts import cloth, furniture, gardens, props, roofs_more, rooftop, rooms, shopfront, signs_more
from parts.doors import Door
from parts.porch import deck as boards
from parts.wear import band
from shop import letters
from shop.order import model
from shop.solids import beam, box, floor, lathe, panel, plate, rod

from . import lagoon_club as club
from . import lagoon_craft as craft
from . import lagoon_roofs as tops
from . import lagoon_things as things
from .lagoon_club import BAR, BLOCK, D, FEET, FLOOR, LIE, LONG, POSTS, SHADE, SPOTS, TOP, W

WHITE, BLUE, PALE, SUN = "#f8f6ef", "#1f62b4", "#8cc4e6", "#f3cf45"
MID, NAME = LONG / 2, 7.3                                      # along the kitchen's front: its middle, and where the name stands


@model("sol_beach_club_{:02d}", (1,), dirt=.3)
def ola_azul(m, n):
    """Sails, a long white bar under white slats, loungers in pairs with a rolled towel each, showers on a blue wall, towels for guests."""
    club.base(m, "concrete", "#ece8dd", ("stone", "white"), age=.25)
    ground(m), kitchen(m), swell(m), bar(m), rigging(m), beach(m), flanks(m), roof(m), yard(m)


def ground(m):
    """Pale paving, a line of tiles, and boards bleached by the sun where the loungers stand."""
    x, y, edge = W - .33, D - .33, 5.0
    club.slabs(m, -x, -y, x, edge - .3)
    floor(m, "azulejoband", [(-x, edge - .3), (x, edge - .3), (x, edge), (-x, edge)], FLOOR, cut=2.)
    boards(m, -x, edge, x, y, FLOOR, "x", "dock", "#fff2da", .23, joists=False, age=.15)
    for at, across, wide in ((-2.1, 9.2, 1.5), (7.6, 9.3, 1.9), (-9.5, 9.25, 1.2)):        # the beach comes in with the guests
        club.blown(m, at, across, wide, wide * .32, .045)
    club.flight(m, -1.5, 1.5, "stone", "white")
    club.flight(m, 7.3, 9.8, "concrete", "#ece8dd", -D, -1)                # where deliveries come in
    with m.at(0, D, .145, turn=180):                                       # the name again on the kerb, for those who come along the beach
        for x, text in ((-3.6, "OLA AZUL"), (4.1, "BAR DE PLAYA")):
            with m.at(x, 0, 0):
                letters.raised(m, "gloss", letters.lay(text, "plain", .2, space=.5, fine=.03), .03, tint=BLUE, soft=0)


# the kitchen ---------------------------------------------------------------------------------------------------------

def kitchen(m):
    """White render. In front the doors to the toilets, a hatch, the wall of bottles, the waiters' door and the desk for towels."""
    wc = lambda: Door(.95, 2.1, "louvre", BLUE, trim="white", hood=None, room="dark", step=False)
    hatch = shopfront.Opening(2.5, 1.15, shopfront.hatch, deep=.8, tint=BLUE, trim="white", inside="white", top="varnish", lamps=2, steel=True)
    staff = Door(1.0, 2.1, "glass", "white", trim="white", hood=None, room="kitchen", step=False)
    club.wall(m, *club.side("front"), [(1.15, 0, wc()), (2.55, 0, wc()), (5.2, 1.0, hatch), (17.35, 0, staff)], tint=WHITE)
    with m.along(*club.side("front")):
        for x, picture in ((1.15, "anchor"), (2.55, "sun")):
            signs_more.mural(m, picture, x, FLOOR + 2.42, .36, .98)
        panel(m, "tiles", [(7.2, 1.3), (16.3, 1.3), (16.3, 3.0), (7.2, 3.0)], y=-.006, cut=1.5, tint=PALE)
        for a in (7.5, 10.35, 13.2):
            club.case(m, a, a + 2.75, 1.62, 2.86, 3, "white", "#d8ecf6")
        club.cabinets(m, 7.2, 16.3, "white", ("marble", "white"), 12)
        for x in (8.2, 9.0, 14.9):
            club.drinks(m, [(x + .09 * k, -.2 - .03 * (k % 2)) for k in range(4)], FLOOR + .9, ("white", "sky"))
        towels(m)
    club.wall(m, *club.side("right"), tint=WHITE)
    cabin = lambda tint: Door(.9, 2.1, "louvre", tint, trim="white", hood=None, room="dark", step=False)
    club.wall(m, *club.side("left"), [(1.1, 0, cabin(BLUE)), (2.5, 0, cabin(SUN)), (3.9, 0, cabin(BLUE))], tint=WHITE)
    with m.along(*club.side("left")):
        swash(m, [(x - .56, FLOOR, x + .56, FLOOR + 2.24) for x in (1.1, 2.5, 3.9)], math.dist(*club.side("left")))
    with m.along(*club.side("right")):
        showers(m)


def towels(m):
    """A desk with rolled towels on shelves, where a guest leaves a card and takes two."""
    with m.at(20.9, 0, 0):
        box(m, "gloss", (-1.5, -.02, FLOOR + .98), (1.5, 0, FLOOR + 2.3), bevel=0, hide="f", tint=PALE)
        for x in (-1.5, 0, 1.5):
            box(m, "gloss", (x - .02, -.36, FLOOR + .9), (x + .02, 0, FLOOR + 2.3), bevel=0, hide="f", tint="white")
        for z in (.95, 1.62, 2.3):
            box(m, "gloss", (-1.5, -.36, FLOOR + z - .02), (1.5, 0, FLOOR + z + .02), bevel=0, hide="f", tint="white")
        for x, z, paints in ((-1.46, .97, ("white", BLUE)), (.03, .97, ("white",)), (-1.46, 1.64, ("white",)), (.03, 1.64, (BLUE, "white"))):
            club.rolls(m, x, FLOOR + z, 9, 4, paints, y=-.33)
        box(m, "gloss", (-1.5, -1.5, FLOOR), (1.5, -1.0, FLOOR + .96), bevel=.01, hide="b", tint=BLUE)
        box(m, "marble", (-1.56, -1.58, FLOOR + .96), (1.56, -.94, FLOOR + 1.0), bevel=.008, tint="white")
        things.nameplate(m, "toallas", 1.3, .34, 0, FLOOR + .52, y=-1.53, tint="white", ink=BLUE, font="script")
        club.rolls(m, .6, FLOOR + 1.0, 4, 1, ("white",), y=-1.5, long=.34)
        lathe(m, "brass", [(0, 0), (.05, 0), (.05, .01), (.045, .03), (.02, .05), (0, .055)], -1.0, -1.3, FLOOR + 1.0, 10, limit=60, tint="gold")


def showers(m):
    """Three showers on a field of blue tiles at the end of the house, with pegs and towels between them."""
    panel(m, "tiles", [(.7, FLOOR), (5.3, FLOOR), (5.3, 3.0), (.7, 3.0)], y=-.012, cut=1.2, tint="#3c86c8")
    beam(m, "stone", (.66, -.02, 3.02), (5.34, -.02, 3.02), .06, .06, up=(0, -1, 0), bevel=.004, hide="b", tint="white")
    for k, x in enumerate((1.45, 3.0, 4.55)):
        with m.at(x, -.05, FLOOR):
            craft.shower(m, 2.2, "pipe")
        if k < 2:
            with m.at(x + .78, -.012, FLOOR + 1.62):
                craft.towel_pegs(m, 3, .2, .6)
            cloth.towel(m, x + .68, -.1, FLOOR + 1.6, 0, .36, .7, .6, tint=("white", SUN)[k], second=BLUE if k == 0 else None, stripes="across" if k == 0 else None)


# the waves -----------------------------------------------------------------------------------------------------------

def crest(base, amp, length, phase, rise, lean=.95, n=13, long=LONG):
    """The upper edge of a row of waves that lean over as they run, left to right, and grow towards the name."""
    s = np.linspace(0, long, round(long / length * n) + 1)
    h = (1 - np.abs(np.sin(math.pi * (s / length + phase)))) ** 1.15
    big = np.exp(-((s - NAME) / np.where(s < NAME, 4.6, 6.6)) ** 2)
    return _sawn(np.column_stack([np.clip(s + lean * length * .42 * h ** 2.2, 0, long), base + amp * h * (.75 + .6 * big) + rise * big])), h


def _sawn(top, least=.075, reach=.2):
    """The same line with crests that somebody could saw out: some ran into needles, or folded over themselves where the hill rises behind them. At the root of its
    curl a crest is at least so thick, and its tip reaches no further beyond that."""
    for k in np.flatnonzero((np.diff(top[:-1, 0]) > 0) & (np.diff(top[1:, 0]) < 0)) + 1:
        way = (top[k] - top[k - 1]) / math.dist(top[k], top[k - 1])
        down = np.array([way[1], -way[0]])
        thin = max(least - (top[k + 1] - top[k - 1]) @ down, 0)
        for j, share in zip(range(k + 1, len(top) - 1), (1, .7, .35)):
            top[j] += down * thin * share
        top[k] -= way * max((top[k] - top[k + 1]) @ way - reach, 0)
    return top


def swell(m):
    """Three rows of waves sawn from board, one behind the other, each with its line of foam, over the kitchen's front, and the name on the first."""
    rows = ((.16, 3.74, .6, 3.3, .1, 1.68, "#a9d3ea"), (.09, 3.5, .58, 2.8, .45, 1.6, "#4f9fd8"), (.02, 3.26, .5, 3.05, .88, 1.55, BLUE))
    with m.along(*club.side("front")):
        for back, base, amp, length, phase, rise, tint in rows:
            top, h = crest(base, amp, length, phase, rise)
            plate(m, "gloss", np.concatenate([[(0, 3.06), (LONG, 3.06)], top[::-1]]), .035, y=-.19 + back, tint=tint)
            foam(m, top, h, -.194 + back)
            if back > .1:
                stays(m, top)
        with m.at(NAME, -.2, 4.5):
            letters.raised(m, "gloss", letters.lay("Ola Azul", "script", 1.02), .07, 0, "white", PALE, soft=.006)
        for x in (-2.6, 0, 2.6):
            spot(m, NAME + x)


def stays(m, line):
    """What holds the boards up in the wind, for those who look from the roof or the air: uprights on the parapet, a rail along them, struts behind the tall ones."""
    look, z = dict(bevel=0, tint="sand", vary=.06), np.arange(TOP + .46, 7, .05)
    there = lambda x: below(np.column_stack([np.full(len(z), x), z]), line)
    tall = [(x, z[np.argmin(there(x - .06) & there(x + .06))] - .12) for x in np.arange(1.5, LONG, 1.54)]          # none of them where the mast stands
    tall = [(x, top) for x, top in tall if top > TOP + .7]
    for x, top in tall:
        beam(m, "paint", (x, .052, TOP + .38), (x, .052, top), .09, .09, up=(0, 1, 0), **look)
        if top > TOP + 1.1:
            beam(m, "paint", (x, .09, top - .2), (x, 1.05, TOP + .03), .07, .05, **look)
    beam(m, "paint", (tall[0][0] - .2, .122, TOP + .62), (tall[-1][0] + .2, .122, TOP + .62), .09, .045, **look)


def swash(m, doors, long=LONG):
    """The same water painted along the foot of the walls behind and on the left, long metres of it, so that the side with the bins belongs to the house as well.
    doors: what it leaves open."""
    row = lambda up, *how: [[np.concatenate([[(0, FLOOR), (long, FLOOR)], crest(*how, long)[0][::-1] + (0, up)])]]
    far, near = (1.2, .62, 3.4, .55, 0, .3, 9), (.92, .6, 2.9, .2, 0, .3, 9)
    cuts = [np.array([(x, FLOOR), (x, 2.1)]) for x in np.arange(.5, long, .6)] + [np.array([(0, z), (long, z)]) for z in (.8, 1.2, 1.6)]
    open_ = [[np.array([(a, FLOOR - .1), (b, FLOOR - .1), (b, top), (a, top)])] for a, _, b, top in doors]
    letters.flat(m, "wallpaint", [(PALE, row(0, *far)), ("white", row(.05, *near)), (BLUE, row(0, *near)), ("-", open_)], -.0065, cuts, fade=signs_more._patchy(m, .93, .05), vary=.02)
    band(m, "splash", 0, long, FLOOR + .01, .5, .55, -.0095, doors)


def below(points, line):
    """Which points lie in the board under a line, that is, have an odd number of its pieces above them."""
    a, b = line[:-1, None], line[1:, None]
    across = (a[..., 0] <= points[:, 0]) != (b[..., 0] <= points[:, 0])
    share = (points[:, 0] - a[..., 0]) / np.where(across, b[..., 0] - a[..., 0], 1)
    return (across & (a[..., 1] + (b[..., 1] - a[..., 1]) * share > points[:, 1])).sum(0) % 2 == 1


def foam(m, top, h, y):
    """The white edge of a row of waves, drawn inwards from its line, which runs back where a crest hangs over."""
    way = np.gradient(top, axis=0)
    way /= np.maximum(np.hypot(*way.T), 1e-6)[:, None]
    inward = np.column_stack([way[:, 1], -way[:, 0]])
    low = top + inward * ((.05 + .1 * h ** 1.4) * (1 - h) ** .6 * np.clip(way[:, 0] * 2, .15, 1))[:, None]           # a thread where the crest hangs over
    low = np.where(below(low, top)[:, None], low, top)
    q = np.stack([low[:-1], low[1:], top[1:], top[:-1]], 1)
    flat = lambda i, j, k: np.cross(np.append(q[:, j] - q[:, i], np.zeros((len(q), 1)), 1), np.append(q[:, k] - q[:, i], np.zeros((len(q), 1)), 1))[:, 2]
    q = q[(flat(0, 1, 2) > 1e-6) & (flat(0, 2, 3) > 1e-6)]
    for at, way, down in ((y, 1, 0), (y + .043, -1, .006)):                  # in front of the board, and behind it, a hair lower, for those who look from the roof
        m.quads("gloss", np.stack([q[..., 0], np.full(q.shape[:2], at), q[..., 1] - down], -1)[:, ::way], tint="white")
        q = q[q[:, 2, 0] > q[:, 3, 0]]                                       # not under the curls: from the beach one would see that through


def spot(m, x):
    """A lamp on an arm that lights the name from below."""
    beam(m, "steel", (x, -.2, 3.2), (x, -.62, 3.2), .03, .03, tint="white")
    box(m, "gloss", (x - .13, -.68, 3.17), (x + .13, -.58, 3.24), bevel=.005, tint="white")
    box(m, "lamp", (x - .11, -.665, 3.24), (x + .11, -.595, 3.248), bevel=0, hide="b")


# the bar -------------------------------------------------------------------------------------------------------------

def bar(m):
    """Twelve metres of white bar with a marble top under white slats, ten blue stools, lamps in a row."""
    x0, y0, x1, y1 = BAR
    with m.at(0, 0, FLOOR):
        shopfront.counter(m, ((x1, y1), (x0, y1)), 1.1, .62, "panel", "white", "marble", BLUE, stock=False)
    box(m, "gloss", (x0, y0, FLOOR), (x1, y0 + .55, FLOOR + .86), bevel=0, hide="bt", tint="white")
    box(m, "steel", (x0 - .02, y0 - .02, FLOOR + .86), (x1 + .02, y0 + .57, FLOOR + .9), bevel=.005, tint="silver")
    tops.pergola(m, x0 - .3, y0 - .25, x1 + .3, y1 + .75, 3.05, gap=.22, run="y", tint="white", slat=(.04, .11), over=.2,
                 posts=[(x, y) for x in (x0 - .3, -2.1, 2.1, x1 + .3) for y in (y0 - .2, y1 + .7)], foot=FLOOR)
    for k in range(10):
        club.stool(m, x0 + .7 + k * 1.21, y1 + .5, tint=BLUE if k % 5 else SUN)
    for x in (-4.6, -1.55, 1.55, 4.6):
        globe(m, x, 1.75, 2.45)
    for x in (-2.9, 3.3):
        club.taps(m, x, y1 - .35, FLOOR + 1.1, (BLUE, "white", SUN))
    club.fruit(m, -4.4, 1.72, FLOOR + 1.1, SUN), club.fruit(m, 1.0, 1.72, FLOOR + 1.1, "orange", bowl=BLUE)
    club.drinks(m, [(x, y1 + .05 + .04 * (k % 2)) for k, x in enumerate((-5.3, -5.1, -3.9, -1.7, -1.5, .3, 2.2, 2.4, 4.7, 5.6))], FLOOR + 1.1, ("aqua", "yellow", "white", "sky"))
    with m.along((x0, y0), (x1, y0)):
        club.spirits(m, .3, 4.2, .2, FLOOR + .9, .3, .15, round_=True)
    props.prop(m, "crate_plastic", 4.4, .68, FLOOR + .9, 4, .6, light=True)
    for x in (-3.5, -.4, 2.9, 5.3):
        menu_card(m, x, y1 - .12, FLOOR + 1.1)
    with m.along((x1, y1), (x0, y1)):
        rooms.row(m, 1.0, 1.9, .3, FLOOR + 1.1, ("cups",), .2, 7, 0), rooms.row(m, 9.1, 9.9, .3, FLOOR + 1.1, ("cups",), .2, 7, 0)


def menu_card(m, x, y, z):
    """A folded card with the week's drinks, standing on the bar."""
    for s in (-1, 1):
        with m.at(x, y + s * .035, z, tip=s * 12):
            box(m, "gloss", (-.06, -.002, 0), (.06, .002, .19), bevel=0, hide="b", tint="white" if s > 0 else PALE)
        with m.at(x, y + s * .0375, z, tip=s * 12, turn=0):
            box(m, "gloss", (-.05, -.002, .12), (.05, .002, .17), bevel=0, hide="b", tint=BLUE if s > 0 else "white")


def globe(m, x, y, z, r=.17):
    """A white glass ball on a cord, alight."""
    rod(m, "plastic", (x, y, z + r), (x, y, 2.96), .006, 5, end="none", tint="white")
    a = np.linspace(-math.pi / 2, math.pi / 2, 7)
    lathe(m, "lamp", [(r * math.cos(t) + .002, r * math.sin(t)) for t in a], x, y, z, 12, limit=80)
    lathe(m, "gloss", [(.05, r - .02), (.05, r + .03), (0, r + .04)], x, y, z, 9, limit=50, tint=BLUE)


# masts and sails -----------------------------------------------------------------------------------------------------

def mast(m, foot, top, r=.075, flag=None):
    """A white mast that leans, with a shoe, a cap and a small pennant if flag names its paint."""
    foot, top = np.array(foot, float), np.array(top, float)
    rod(m, "gloss", foot, top, r, 10, taper=.62, tint="white")
    lathe(m, "steel", [(r * 2.2, 0), (r * 2.2, .025), (r * 1.3, .04), (r * 1.28, .2), (r * .7, .21)], *foot, 10, limit=50, tint="silver")
    lathe(m, "gloss", [(.0, -.05), (.07, -.02), (.08, .02), (0, .07)], *top, 8, limit=70, tint=BLUE)
    if flag:
        p = np.array([[(0, 0, .5), (.35, .06, .44), (.8, .02, .36)], [(0, 0, .24), (.35, .05, .28), (.8, .02, .34)]]) + top
        rod(m, "gloss", top, top + (0, 0, .55), .012, 5, tint="white")
        cloth.sheet(m, p, "plain", flag)


def rigging(m):
    """Two white sails like a gull's wings over the bar, and a blue one at each side over the tables."""
    mast(m, (0, FEET, FLOOR), (0, 6.35, 7.95), .09, SUN)
    mast(m, (0, -3.5, TOP), (0, -3.5, 5.95), .06)
    for s in (-1, 1):
        mast(m, (s * POSTS[2], FEET, FLOOR), (s * 8.45, 6.6, 6.35)), mast(m, (s * 8.7, -4.3, TOP), (s * 9.0, -4.5, 7.75), .08, BLUE)
        mast(m, (s * 13.5, -1.9, FLOOR), (s * 13.75, -2.15, 3.75), .06), mast(m, (s * 13.5, 5.4, FLOOR), (s * 13.75, 5.7, 5.15), .06)
        big = [(s * 8.5, -3.7, 7.25), (s * 8.0, 6.1, 5.8), (s * .2, 6.0, 7.45), (s * .2, -3.2, 5.8)]
        to = [(s * 8.97, -4.45, 7.55), (s * 8.4, 6.5, 6.13), (0, 6.32, 7.75), (0, -3.5, 5.9)]
        small = [(s * 9.3, -2.9, 5.5), (s * 8.55, 5.75, 3.75), (s * 13.3, 5.15, 4.7), (s * 13.3, -1.7, 3.35)]
        so = [(s * 8.87, -4.4, 6.0), (s * 8.2, 6.2, 3.95), (s * 13.7, 5.65, 5.0), (s * 13.72, -2.1, 3.6)]
        way = slice(None, None, 1) if s < 0 else slice(None, None, -1)
        tops.sail(m, big[way], .25, "#fbfaf4", PALE, "down", 11, 5.2, to[way], "white", "plastic"), tops.sail(m, small[way], .16, BLUE, None, "down", 9, 3.4, so[way], "white", "plastic")
        for a, b in (((s * 8.44, 6.57, 6.25), (s * 9.41, 9.5, FLOOR)), ((0, 6.33, 7.8), (s * 4.7, 9.5, FLOOR)), ((s * 13.72, 5.7, 5.05), (s * 13.8, 9.3, FLOOR)),
                     ((s * 8.98, -4.48, 7.6), (s * 11.2, -7.9, TOP + .3)), ((s * 13.74, -2.14, 3.7), (s * 13.8, -5.4, FLOOR))):
            tops.guy(m, a, b)


# the beach side ------------------------------------------------------------------------------------------------------

def beach(m):
    """Under each square umbrella a pair of white loungers with a low table between their heads."""
    for i, x in enumerate(SPOTS):
        furniture.umbrella(m, x, SHADE, FLOOR, 1.35, 2.5, "square", ("white", BLUE) if i % 2 else (BLUE, "white"), plain=i in (1, 4))
        for s in (-1, 1):
            away = m.chance(.2)
            furniture.lounger(m, x + s * .43, LIE + .02, FLOOR, 180 * 0, "white", PALE if i % 2 else "white", 30 if m.chance(.5) else 42, plain=True)
            club.rolls(m, x + s * .43 - .16, FLOOR + .42, 2, 1, (BLUE if i % 2 else SUN,), y=LIE + .62, long=.34) if not away else None
    for x, tint in ((SPOTS[4] - .43, "straw"), (SPOTS[1] + .43, "white")):
        rooms.hat(m, x, LIE + .3, FLOOR + .52, tint)
    club.bag(m, SPOTS[4] - .98, LIE - .5, FLOOR, 70, "white", BLUE), club.bag(m, SPOTS[0] + 1.0, LIE - .7, FLOOR, 100, SUN, "white")
    club.sandals(m, SPOTS[4] + .98, LIE + .5, FLOOR, 20, BLUE), club.sandals(m, SPOTS[1] + .95, LIE + .7, FLOOR, -35, SUN)
    props.prop(m, "sign_wet", 9.3, 3.6, FLOOR + .004, 30, light=True)


def flanks(m):
    """At the sides, under the blue sails: tables, glass against the wind, planters, a rack of boards, the ring on its post."""
    for s in (-1, 1):
        club.glass_screen(m, (s * 13.83, -1.2), (s * 13.83, 4.9), 4)
        for x, y, n, turn in ((11.9, .1, 3, 20), (9.5, 1.9, 2, 90), (12.0, 3.4, 4, 45)):
            club.seated(m, s * x, y, n, .36, turn + 30 * s, (BLUE, "white") if s > 0 else (BLUE, SUN), cups=2 if n < 4 else 3)
        for x, y, plant, high in ((11.1, -1.95, "agave", .62), (13.2, 5.6, "areca", .6), (1.95, 9.45, "agave", .5)):
            with m.at(s * x, y, FLOOR):
                gardens.potted(m, plant, "concrete", high, tint="white")
    boards_for_hire(m), ring(m), dunes(m)


def dunes(m):
    """Sea oats and grass that the gardener has given up cutting, along the foot of the terrace at both ends, where the sand blows up against it."""
    for s in (-1, 1):
        for y, long in ((-7.2, 3.2), (-1.4, 2.4), (5.2, 3.6)):
            with m.at(s * (W + .28), y + m.rnd(-.5, .5), -.06, turn=90):
                gardens.reeds(m, long, .45, 1.05, "oats", plain=True), gardens.reeds(m, long * .6, .3, .8, "oats")
                gardens.tuft(m, "grass", [(m.rnd(-.6, .6) * long, m.rnd(-.3, .2), 0) for _ in range(9)], .5, 3)


def boards_for_hire(m):
    """Four paddle boards on end in a rack by the changing cabins."""
    for k, paint in enumerate((("white", BLUE), (SUN, "white"), ("white", "aqua"))):
        with m.at(-13.2, -3.6 - .62 * k, FLOOR + 1.52, turn=-90, tip=90):
            craft.surfboard(m, 2.9, craft.racer(paint[0], paint[1], "white"), half=.36, n=(12, 9))
    for z in (.5, 1.7):
        beam(m, "paint", (-13.05, -3.1, FLOOR + z), (-13.05, -5.3, FLOOR + z), .07, .07, tint="white")
    for y in (-3.1, -5.3):
        beam(m, "paint", (-12.95, y, FLOOR), (-12.95, y, FLOOR + 1.9), .09, .09, up=(0, 1, 0), tint="white")


def ring(m):
    """A lifebuoy on a white post at the front, and the flag that says whether one may swim."""
    with m.at(9.41, 9.25, 0, turn=180):
        beam(m, "gloss", (0, 0, FLOOR), (0, 0, FLOOR + 1.75), .1, .1, up=(0, 1, 0), bevel=.008, tint="white")
        props.hang(m, "lifering", 0, FLOOR + 1.3, light=True)


# above and behind ----------------------------------------------------------------------------------------------------

def roof(m):
    """A white roof with the name painted on it for whoever flies over, water heated by the sun, the kitchen's flue, a tank behind the waves."""
    mid = (BLOCK[1] + BLOCK[3]) / 2
    with m.at(0, mid, 0, turn=180):                                        # turned, so that its only spout is behind and not in the waves
        roofs_more.terrace(m, LONG, BLOCK[3] - BLOCK[1], TOP, .34, WHITE, age=.3, scuppers=1, puddles=1, felt="#e8e6de")
    with m.at(0, mid, 0):
        for x, draw in ((-9.6, None), (-7.6, None), (9.3, lambda: rooftop.packaged(m, 1.8, 1.1, .9))):
            if draw is None:
                club.sun_heater(m, x, .3, TOP + .01, 180)
                continue
            with m.at(x, -.6, TOP + .012):
                draw()
        for x, kind in ((5.9, "mushroom"), (6.9, "cowl")):
            with m.at(x, -1.5, TOP + .012):
                rooftop.stack(m, kind, .9)
        with m.at(.6, -.75, TOP + .016, tip=-90):
            letters.flat(m, "paint", [(BLUE, letters.lay("OLA AZUL", "plain", 1.9, space=.1))], 0)


def yard(m):
    """Behind: the staff's door and what the sea air leaves alone, a line of towels drying, empties, bins that are emptied."""
    club.behind(m, WHITE, BLUE, at=7.2, slits=((2.9, 1.3), (10.6, 1.25), (12.0, 1.25), (13.4, 1.25)), gas=(18.1, "silver"), meter=9.1, pipes=15.9, coolers=(15.1, 16.2), age=.3,
                more=((20.3, 0, Door(1.7, 2.1, "louvre", BLUE, double=True, trim="white", hood=None, room="dark")),))
    club.empties(m, .4, -8.85), club.empties(m, 1.05, -8.82, 2)
    for x in (9.6, 10.35):
        props.prop(m, "bin", x, -8.95, FLOOR + .004, 180, light=True)
    line(m, -11.2, -6.6, -9.25, FLOOR + 1.85)
    with m.along(*club.side("back")):
        swash(m, [(7.2 - .61, FLOOR, 7.2 + .61, FLOOR + 2.24), (20.3 - .96, FLOOR, 20.3 + .96, FLOOR + 2.24)])


def line(m, x0, x1, y, z):
    """Towels on a line between two white posts."""
    for x in (x0, x1):
        beam(m, "gloss", (x, y, FLOOR), (x, y, z + .05), .07, .07, up=(0, 1, 0), bevel=.005, tint="white")
    rod(m, "plastic", (x0, y, z), (x1, y, z), .006, 4, end="none", tint="white")
    for k, x in enumerate(np.linspace(x0 + .6, x1 - .6, 5)):
        cloth.towel(m, x, y, z, 0, .7, .62, .6, tint=("white", BLUE, "white", PALE, SUN)[k], second=(BLUE, None, None, "white", None)[k], stripes=("across", None, None, "across", None)[k])

"""The stage of the Sunset party. Its back wall is the sun itself, sawn into slats with lamps behind them, and a skyline of palms stands in front of it.

Whoever plays stands at 0, .1 on the boards at .7 and looks along +y over the desk, 3.2 wide and a metre high; the loudspeakers stand at x +-4.4, as in kit_waterfront.py.
"""
import math

import numpy as np

from parts import barroom, cloth, fittings, furniture_light, household, lamps, plants_more, signs_more, steel, yard_more
from parts.porch_more import decking
from pictures.signs import drawing
from shop.letters import flat, moved, raised
from shop.order import model
from shop.solids import beam, box, lathe, panel, plate, rod, tube

from .waterfront import ENDS, road_case, solid_words, street, words

DECK, WIDE, DEEP, HIGH = .7, 5.5, 3.0, 5.3
GOLD, ORANGE, CORAL, MAGENTA, PLUM, NIGHT, CREAM, TEAL = "#f6c14a", "#ec7a33", "#dc4b56", "#a92a72", "#5b2169", "#2a1c48", "#fbe9c2", "#157a86"


@model("cayo_dj_stage_01", dirt=.7)
def stage(m, n):
    _boards(m)
    _frame(m)
    _sun(m)
    _skyline(m)
    _from_behind(m)
    _desk(m)
    _sound(m)
    _lamps(m)
    _name(m)
    _leaves(m)
    _left_about(m)


def _boards(m):
    """Black boards on a frame; in front a skirt of slats like rays, and steps up one side, before the back wall, where whoever plays gets in."""
    decking(m, [(WIDE, -DEEP), (WIDE, DEEP), (-WIDE, DEEP), (-WIDE, -DEEP)], DECK, .3, 0, "#3a3436", "ply")
    for a, b in (((WIDE, DEEP), (-WIDE, DEEP)), ((-WIDE, DEEP), (-WIDE, -DEEP)), ((-WIDE, -DEEP), (WIDE, -DEEP)), ((WIDE, -DEEP), (WIDE, DEEP))):
        with m.along(a, b):
            long = math.dist(a, b)
            box(m, "gloss", (0, -.02, DECK - .1), (long, .06, DECK + .003), bevel=.006, hide="f", tint=NIGHT, cut=4)
            panel(m, "ply", [(0, -.3), (long, -.3), (long, DECK - .1), (0, DECK - .1)], y=.05, tint="#1f1a24", cut=2)
    for a in ENDS:
        for b in ENDS:
            box(m, "gloss", (a * 5.47 - .05, b * 2.97 - .05, -.3), (a * 5.47 + .05, b * 2.97 + .05, DECK - .1), bevel=.006, hide="tb", tint=NIGHT)
    with street(m, DEEP):
        _rays(m)
        rod(m, "led", (-5.45, -.03, DECK - .05), (5.45, -.03, DECK - .05), .014, 5, 4, tint="#ffb14a")
    for k in range(2):
        box(m, "ply", (WIDE + .27 * k, -1.55, 0), (WIDE + .27 * (k + 1), -.45, DECK - .233 * (k + 1)), bevel=.006, hide="l", tint="#3a3436")
        box(m, "gloss", (WIDE + .27 * (k + 1) - .04, -1.55, DECK - .233 * (k + 1)), (WIDE + .27 * (k + 1), -.45, DECK - .233 * (k + 1) + .006), bevel=0, hide="b", tint=GOLD)


def _rays(m):
    """Boards fanning out of the middle of the front, sunset colours from side to side."""
    a = np.linspace(0, math.pi, 23)
    reach = np.minimum((WIDE - .02) / np.maximum(abs(np.cos(a)), 1e-6), (DECK - .13) / np.maximum(np.sin(a), 1e-6))
    edge = np.stack([reach * np.cos(a), reach * np.sin(a) + .02], -1)
    paints = (GOLD, CORAL, CREAM, MAGENTA, ORANGE, PLUM)
    for k in range(22):
        corner = [(math.copysign(WIDE - .02, edge[k][0]), DECK - .11)] if abs(edge[k][0]) > 5.47 and edge[k + 1][1] > DECK - .12 or abs(edge[k + 1][0]) > 5.47 and edge[k][1] > DECK - .12 else []
        plate(m, "gloss", [(0, .02), tuple(edge[k]), *corner, tuple(edge[k + 1])], .022, y=-.0 - .004 * (k % 2), back=False, tint=paints[k % 6])


def _frame(m):
    """Truss all round: four legs, a top frame, and a sail for a roof."""
    for a in ENDS:
        for b in ENDS:
            steel.box_truss(m, (a * 5.3, b * 2.75, DECK), (a * 5.3, b * 2.75, HIGH + .15), .3, 10, .02, up=(0, 1, 0))
            box(m, "steel", (a * 5.3 - .2, b * 2.75 - .2, DECK), (a * 5.3 + .2, b * 2.75 + .2, DECK + .03), bevel=.004, tint="charcoal")
        steel.box_truss(m, (-5.15, a * 2.75, HIGH), (5.15, a * 2.75, HIGH), .3, 18, .02)
        steel.box_truss(m, (a * 5.3, -2.6, HIGH), (a * 5.3, 2.6, HIGH), .3, 9, .02)
    for s, paint, second in ((-1, ORANGE, "orange"), (1, MAGENTA, "magenta")):
        cloth.tarp(m, ((s * 5.2, -2.7, HIGH + .2), (s * .2, -2.7, HIGH - .0), (s * .2, 2.6, HIGH + .0), (s * 5.2, 2.6, HIGH + .2))[:: -s], .35, paint, "plain", 7, 3.5)


def _sun(m):
    """Half a sun, slat under slat and the gaps wider towards the sea, each slat edged with a strip of light. Behind it the sky in broad boards."""
    y, foot, r = -2.35, DECK + .25, 2.9
    sky = ((DECK, 1.5, ORANGE), (1.5, 2.3, CORAL), (2.3, 3.2, MAGENTA), (3.2, 4.2, PLUM), (4.2, 5.1, NIGHT))
    with street(m, -2.5):
        for z0, z1, paint in sky:
            box(m, "wallpaint", (-5.1, 0, z0), (5.1, .05, z1), bevel=.0, hide="tb", tint=paint, cut=3, vary=.03)
    with street(m, y):
        z = foot
        for k in range(9):
            high, gap = .17 + .03 * k, .13 - .012 * k
            top = min(z + high, foot + r - .03)
            half = [math.sqrt(max(.02, r * r - (q - foot) ** 2)) for q in (z, top)]
            t = np.linspace(z, top, 4)
            side = [(math.sqrt(max(0, r * r - (q - foot) ** 2)), q) for q in t]
            paint = [CORAL, "#e8623f", ORANGE, "#ef8f38", "#f2a53f", GOLD, "#f7cd62", "#f9d97c", CREAM][k]
            plate(m, "gloss", side + [(-x, q) for x, q in side[::-1]], .05, back=False, tint=paint)
            rod(m, "led", (-half[0] + .05, .03, z - .012), (half[0] - .05, .03, z - .012), .012, 4, 9, tint="#ffd88a")
            z = top + gap


def _skyline(m):
    """The sea in three boards sawn into waves, and the palms of the promenade."""
    for k, (paint, top, y) in enumerate(((TEAL, 1.42, -2.2), ("#0f5670", 1.22, -2.05), (NIGHT, 1.0, -1.9))):
        x = np.linspace(4.95, -4.95, 45)
        line = np.stack([x, top + .07 * np.sin(x * 2.6 + 1.7 * k) + .03 * np.sin(x * 7 + k)], -1)
        with street(m, y):
            p = np.concatenate([[(-4.95, DECK), (4.95, DECK)], line])
            plate(m, "gloss", p, .03, tint=paint)
    for x, size, y in ((-4.0, 3.2, -2.0), (3.35, 2.7, -2.0), (4.35, 3.5, -1.95), (-2.9, 2.2, -2.1)):
        dark = [q for p, letters in drawing("palm") if p != "-" for word in letters for q in word]
        with street(m, y):
            raised(m, "gloss", [[q * size + (x, DECK) for q in dark]], .03, 0, tint="#1b1230", edge="#1b1230", soft=.003, back=True)


def _from_behind(m):
    """What only the crew sees: the boards' other side, props, cases, and where all the cables go."""
    with m.along((-5.1, -2.56), (5.1, -2.56)):
        panel(m, "ply", [(0, DECK), (10.2, DECK), (10.2, 5.1), (0, 5.1)], cut=1.5)
        for x in (0, 10.2):
            box(m, "bare", (x - .012, -.03, DECK), (x + .012, .03, 5.1), bevel=0)
        for x in np.linspace(.1, 10.1, 6):
            beam(m, "bare", (x, -.03, DECK), (x, -.03, 5.1), .09, .05, up=(0, 1, 0), bevel=.004)
        beam(m, "bare", (-.02, -.02, 5.12), (10.22, -.02, 5.12), .1, .05, bevel=.004)
        for z in (1.6, 3.0, 4.6):
            beam(m, "bare", (.1, -.08, z), (10.1, -.08, z), .05, .09, bevel=.004)

        words(m, "ESTE LADO NO", "marker", (1.6, .26), 7.1, 2.3, "#2a2422", -.004, "wallpaint")
        signs_more.posted(m, 3.3, 1.85, 2.9, 1.7, 9, y=-.006)
        for x in np.linspace(.1, 10.1, 6)[1:5]:
            beam(m, "bare", (x, -.06, 3.4), (x, -.4, DECK), .07, .07, bevel=.004)
    _crew(m)
    tube(m, "rubber", [(-3.2, -2.75, .74), (-3.2, -3.0, .7), (-3.25, -3.1, .1), (-3.1, -3.2, .015), (-2.35, -3.25, .015), (-2.3, -3.3, .3)], .018, 5)


def _crew(m):
    """On the ground behind it: the boxes everything came in, a drum of cable, a little generator, water to hold the truss down, two chairs for the wait."""
    road_case(m, 4.3, -3.27, 0, 1.2, .52, .75, 180), road_case(m, 4.35, -3.27, .85, .9, .46, .45, 183, PLUM, False), road_case(m, 2.9, -3.27, 0, 1.0, .5, .6, 178)
    yard_more.reel(m, 1.5, -3.22, 0, .34, .3, turn=0, plain=True)
    with m.at(-2.3, -3.28, 0, turn=180):
        for s in ENDS:
            tube(m, "steel", [(s * .36, -.24, .04), (s * .36, -.24, .5), (s * .36, .24, .5), (s * .36, .24, .04), (s * .36, -.24, .04)], .016, 5, tint="charcoal")
        box(m, "gloss", (-.3, -.2, .12), (.3, .2, .48), bevel=.03, tint=ORANGE), box(m, "iron", (-.2, .2, .16), (.06, .212, .36), bevel=0, hide="k", tint="charcoal")
        for k, paint in enumerate((CORAL, GOLD, "#3f6fa8")):
            box(m, "plastic", (.1 + .065 * k, .2, .2), (.15 + .065 * k, .225, .26), bevel=0, hide="k", tint=paint)
    for s in ENDS:
        with m.at(s * 5.05, -3.28, 0):
            box(m, "milky", (-.3, -.24, .02), (.3, .24, .62), bevel=.05, tint="#e4ebe6"), lathe(m, "plastic", [(.06, .62), (.06, .66), (0, .67)], 0, 0, 0, 9, tint="#2f5f9e")
    furniture_light.chair(m, -.3, -3.28, 0, 174), furniture_light.chair(m, .5, -3.28, 0, 184)


def _desk(m):
    """Two turntables and a mixer on a long desk whose front is a screen: bars of light as high as the music was loud."""
    box(m, "gloss", (-1.6, .42, DECK), (1.6, 1.175, 1.66), bevel=.02, hide="b", tint=NIGHT), box(m, "gloss", (-1.68, .36, 1.66), (1.68, 1.2, 1.7), bevel=.008, tint="charcoal")
    box(m, "plastic", (-1.5, .37, DECK), (1.5, .42, 1.6), bevel=0, tint="#111114")
    barroom.decks(m, 0, .78, .664, 0, 2.0, 1.04, NIGHT, None)
    tall = (3, 5, 4, 7, 6, 8, 5, 9, 7, 9, 6, 8, 9, 7, 5, 8, 6, 4, 7, 5, 3, 4, 2, 3)
    with street(m, 1.175):
        box(m, "plastic", (-1.55, -.03, .76), (1.55, 0, 1.62), bevel=.006, hide="f", tint="#101014")
        for k, n in enumerate(tall):
            x = -1.516 + k * .1275
            for j in range(n):
                z = .8 + j * .088
                m.quads("led", [[(x, -.032, z), (x + .1, -.032, z), (x + .1, -.032, z + .066), (x, -.032, z + .066)]], tint=("#7c1250", "#9c2030", "#a82c26", "#a9480f", "#b0560f", "#b9790f", "#bd8a1c", "#c2a04c", "#c9b57c")[j])
    for s in ENDS:
        with m.at(s * 1.42, .72, 1.7, turn=180 - s * 20):
            barroom.speaker(m, 0, 0, 0, 0, .28, .42, .26)
    barroom.drink(m, -1.15, .95, 1.7, "aqua", fruit="yellow"), box(m, "plastic", (.72, .62, 1.7), (.98, .8, 1.74), bevel=.01, tint="black")
    with m.at(1.12, .6, 1.72, turn=25):                                                                            # headphones
        t = np.linspace(0, math.pi, 7)
        tube(m, "plastic", np.stack([.09 * np.cos(t), .11 * np.sin(t), 0 * t + .02], -1), .01, 5, tint="black")
        for s in ENDS:
            lathe(m, "plastic", [(.0, 0), (.045, .004), (.045, .04), (0, .045)], s * .09, -.01, 0, 9, tint="red")


def _sound(m):
    """Three boxes a side on a platform with a skirt, wedges that face whoever plays, and the wires."""
    for s in ENDS:
        with m.at(s * 4.35, 1.75, DECK, turn=s * 6):
            box(m, "gloss", (-.68, -.5, 0), (.68, .5, .12), bevel=.01, hide="b", tint=NIGHT)
            for k, (w, h, paint) in enumerate(((1.25, 1.1, MAGENTA), (1.12, 1.0, ORANGE), (.95, .85, GOLD))):
                z = .12 + (0, 1.11, 2.12)[k]
                barroom.speaker(m, 0, 0, z, m.rnd(-2, 2), w, h, .85 - .08 * k, "#1a191d", (paint, paint), "#0c0c0e")
        with m.at(s * 1.35, -.75, DECK, turn=s * -24, tip=0):
            barroom.speaker(m, 0, 0, 0, 0, .5, .36, .4)
        tube(m, "rubber", [(s * 4.35, 1.3, DECK + .1), (s * 3.9, .5, DECK + .012), (s * 3.2, -.6, DECK + .012), (s * 1.9, -1.0, DECK + .012), (s * 1.4, .1, DECK + .012), (s * 1.5, .5, DECK + .05)], .012, 4)


def _lamps(m):
    paints = ("pink", "orange", "yellow", "white", "yellow", "orange", "pink")
    for k, paint in enumerate(paints):
        barroom.spotlight(m, -4.5 + 1.5 * k, 2.75, HIGH - .15, 0 if k % 2 else 180, paint, 35, lights=k in (0, 3, 6))
    for k, paint in enumerate(("magenta", "#ffc65c", "#ffc65c", "magenta")):
        barroom.spotlight(m, -3.6 + 2.4 * k, -2.5, HIGH - .2, 0, paint, 48, lights=k in (1, 2))
    lamps.party_lights(m, [(-5.2, 2.95, HIGH - .2), (-2.6, 2.95, HIGH - .2), (0, 2.95, HIGH - .2), (2.6, 2.95, HIGH - .2), (5.2, 2.95, HIGH - .2)], sag=.3, gap=.33, lights=False)
    barroom.mirror_ball(m, 0, 1.6, 4.45, .24, .7)


def _name(m):
    """SUNSET PARTY over the front, on a board cut like a wave, and a long banner down either leg."""
    with street(m, 2.95):
        x = np.linspace(2.75, -2.75, 23)
        line = np.stack([x, HIGH + .62 + .1 * np.cos(x * 1.14) + .04 * np.cos(x * 3.4)], -1)
        plate(m, "gloss", np.concatenate([[(-2.75, HIGH - .28), (2.75, HIGH - .28)], line]), .04, tint=PLUM)
        solid_words(m, "Sunset", "lobster", (2.1, .68), -1.25, HIGH + .22, GOLD, CORAL, .06, -.002, back=False)
        solid_words(m, "PARTY", "motel", (2.0, .42), 1.3, HIGH + .2, CREAM, MAGENTA, .06, -.002, back=False)
    for s in ENDS:
        with street(m, 2.97, s * 5.08):
            for k, paint in enumerate((GOLD, ORANGE, CORAL, MAGENTA, PLUM)):
                lo, hi = 4.85 - .42 * (k + 1), 4.85 - .42 * k
                m.both("canvas", [[(-.26, -.02 - .015 * math.sin(6 * z), z), (.26, -.02 + .015 * math.sin(6 * z), z)] for z in (lo, (lo + hi) / 2, hi)], tint=paint, under=paint)
            rod(m, "iron", (-.3, 0, 4.87), (.3, 0, 4.87), .012, 5, tint="charcoal")


def _leaves(m):
    """Fronds cut this morning and tied to the legs, already curling."""
    for s in ENDS:
        for k, (z, way, long) in enumerate(((4.5, (.25, .04, .9), .95), (4.45, (-.8, .03, .6), 1.5), (4.4, (-.35, .05, .9), 1.35), (4.2, (.25, .05, .4), .65), (4.25, (-.6, .04, .0), 1.3), (4.5, (.0, .02, 1.), 1.1))):
            plants_more.feather(m, (s * 5.3, 2.9, z), (s * way[0], way[1], way[2]), long, None, 1.1, .7, "frond" if k != 3 else "dryfrond")
        for k in range(5):
            plants_more.feather(m, (s * (1.9 + .45 * k), 2.98, .45), (s * (.9 - .4 * k), .02, .5 + .15 * k), .7, None, .8, .5, "frond")
    for s in ENDS:
        with m.at(s * 2.45, 2.55, DECK):
            lathe(m, "gloss", [(.15, 0), (.21, .3), (.22, .34), (.19, .34), (.18, .28), (0, .28)], seg=12, limit=45, tint=TEAL)
            for a in range(7):
                plants_more.fan(m, (0, 0, .28), (math.cos(a * .9), math.sin(a * .9), 1.6), .5, .5, plain=True)


def _left_about(m):
    """A crate of records, water, a towel over the wedge, paper on the boards."""
    household.plastic_crate(m, -1.9, .35, DECK, 12, TEAL)
    for k in range(11):
        box(m, "gloss", (-2.08 + k * .034, .21, DECK + .03), (-2.06 + k * .034, .51, DECK + .33), bevel=0, hide="b", tint=m.pick((CORAL, CREAM, GOLD, TEAL, PLUM, "white")))
    household.coolbox(m, 2.05, .2, DECK, -80, "red")
    barroom.confetti(m, -3.3, 1.25, 3.3, 2.9, DECK + .005, 90)
    fittings.cable(m, (4.6, 2.75, HIGH), (4.9, -2.4, HIGH - .1), .3, .01)

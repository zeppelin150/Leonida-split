"""The second: half a shipping container, cut off with a torch, green where it isn't rust. The side was sawn along the top of the counter and propped up for a
roof; he who sits behind it watches television, and the aerial is better than the hut."""
import numpy as np

from parts import cloth, fittings, household, props, rooftop
from parts.steel_more import sheeting
from shop.letters import flat, lay, moved
from shop.solids import beam, box, rod, tube

from . import fights_gear as gear
from . import fights_fire as fires
from . import fights_heap as heap
from . import fights_post as base
from . import fights_round as rounds
from .fights_beds import shot

X0, X1, BACK, FRONT, HIGH = -4.28, -1.32, -2.06, .86, 2.5
GREEN, DARK, CREAM = "#5d8a63", "#3f5f47", "#e1dac4"


def post(m):
    """All of it: the hut, what is in it, the yard, the pole."""
    shell(m), flap(m), counter(m), inside(m), top(m), yard(m)
    base.pole(m, ("#e4ddc9", "#3f6f96"), 82, "block", "ALTO", "disc")


def shell(m):
    """The frame and three sides of box ribs; the end where it was cut is closed with a blanket."""
    bones(m)
    look = dict(kind="box", tint=GREEN, age=.95, dents=.9, back="ribs", screws=0)
    with m.along((X0, FRONT), (X0, BACK)):
        sheeting(m, .05, 2.87, .1, HIGH - .04, **look | dict(dents=.35))
        flat(m, "steel", [(CREAM, moved(lay("LÍNEAS DEL SOL", "block", fit=(2.2, .24)), 1.46, 1.85)), (CREAM, moved(lay("SOLU 417 220 6", "block", fit=(1.0, .09)), 2.0, 2.2))], -.045)
    with m.along((X0, BACK), (X1, BACK)):
        sheeting(m, .05, 2.91, .1, HIGH - .04, holes=((1.0, 1.25, 1.75, 1.85),), **look)
        for a, b in (((.97, 1.22), (1.78, 1.22)), ((.97, 1.88), (1.78, 1.88)), ((.97, 1.22), (.97, 1.88)), ((1.78, 1.22), (1.78, 1.88))):
            beam(m, "steel", (a[0], -.035, a[1]), (b[0], -.035, b[1]), .06, .05, (0, 1, 0), .004, tint="#7b5a46")          # angle iron round the hole that was cut for air
        for x in (1.0, 1.37, 1.75):
            rod(m, "iron", (x, -.01, 1.2), (x, -.01, 1.9), .01, 5, tint="#4a443c")
    with m.along((X1, BACK), (X1, FRONT)):
        sheeting(m, .05, 1.55, .1, HIGH - .04, **look)
        for x, z in ((.3, 1.5), (.42, 1.44), (.56, 1.52), (.7, 1.35), (1.2, 1.7)):
            shot(m, x, z, -.045, .11)
        wave = np.array([[(1.58 + 1.26 * u, -.02 + .05 * np.sin(u * 17) * (.4 + v), HIGH - .1 - 2.15 * v) for u in np.linspace(0, 1, 15)] for v in np.linspace(0, 1, 6)])
        cloth.sheet(m, wave, "plain", "#9a4a3c", "#cdb88f", stripes="ends"), rod(m, "iron", (1.5, -.02, HIGH - .1), (2.9, -.02, HIGH - .1), .012, 6, tint="#4a443c")


def bones(m):
    """Four corner posts with their castings, and the rails between them."""
    for x in (X0, X1):
        for y in (BACK, FRONT):
            box(m, "steel", (x - .075, y - .075, .0), (x + .075, y + .075, HIGH + .06), .01, hide="b", tint=DARK)
            for z in (0, HIGH - .05):
                box(m, "iron", (x - .09, y - .09, z), (x + .09, y + .09, z + .12), .012, tint="#3b4a3f")
    for z in (.07, HIGH):
        for a, b in (((X0, BACK, z), (X1, BACK, z)), ((X0, FRONT, z), (X1, FRONT, z)), ((X0, BACK, z), (X0, FRONT, z)), ((X1, BACK, z), (X1, FRONT, z))):
            beam(m, "steel", a, b, .1, .12, None, .006, tint=DARK)


def flap(m):
    """The piece that was cut out of the long side, hung on three hinges and held up by two pipes."""
    with m.at((X0 + X1) / 2, FRONT + .06, HIGH - .06, turn=180):
        for x in (-1.1, 0, 1.1):
            rod(m, "iron", (x - .09, -.01, .0), (x + .09, -.01, .0), .02, 7, tint="#4a443c")
        with m.at(tip=-68), m.at(0, 0, -1.3):
            sheeting(m, -1.36, 1.36, 0, 1.28, "box", tint=GREEN, age=.9, dents=.5, back="ribs", screws=0)
            for a, b in (((-1.37, 0), (1.37, 0)), ((-1.37, 1.28), (1.37, 1.28)), ((-1.37, 0), (-1.37, 1.28)), ((1.37, 0), (1.37, 1.28))):
                beam(m, "steel", (a[0], -.02, a[1]), (b[0], -.02, b[1]), .05, .05, (0, 1, 0), .004, tint="#7b5a46")
    for s in (-1, 1):
        rod(m, "steel", ((X0 + X1) / 2 + s * 1.25, FRONT + 1.24, 1.97), ((X0 + X1) / 2 + s * 1.25, FRONT + .07, 1.05), .017, 7, tint="#9a958a")


def counter(m):
    """The low side towards the road and the board on it that one pays over."""
    with m.along((X1, FRONT), (X0, FRONT)):
        sheeting(m, .05, 2.91, .1, .96, "box", tint=GREEN, age=.9, dents=.9, back="ribs", screws=0)
        box(m, "ply", (-.02, -.26, .96), (2.98, .22, 1.0), .004), beam(m, "steel", (.02, -.27, .98), (2.94, -.27, .98), .012, .05, (0, 1, 0), 0, tint="#7b5a46")
        for x in (.49, 2.51):
            beam(m, "iron", (x, -.04, .72), (x, -.22, .95), .03, .01, None, 0, tint="#4a443c")
        with m.at(1.5, -.05, .2):
            box(m, "paint", (-.95, -.02, 0), (.95, 0, .6), .004, tint=CREAM)
            flat(m, "gloss", [("#a8332b", moved(lay("PEAJE", "heavy", fit=(1.3, .26)), 0, .4)), ("#2f4a5c", moved(lay("TOQUE Y ESPERE · NO GRITE", "block", fit=(1.6, .075)), 0, .12))], -.0215)
        with m.at(2.72, -.27, 1.0):                                            # the bell that one rings
            box(m, "chrome", (-.05, -.0, 0), (.05, .1, .01), 0), rod(m, "chrome", (0, .05, .01), (0, .05, .05), .04, 10, taper=0.38)


def inside(m):
    """Ply on the walls, an armchair before the set, a rack of papers, a fan, a bed board at the back."""
    base.floor(m, X0 + .1, X1 - .1, BACK + .1, FRONT - .1, .15, "ply", wide=.72), base.bunk(m, X0 + 1.15, BACK + .45, .15, tint="#3f6f96")
    box(m, "ply", (X0 + .1, -.95, 1.3), (X0 + .45, .2, 1.325), 0), props.prop(m, "tv", X0 + .3, -.4, 1.325, 252), box(m, "led", (X0 + .46, -.56, 1.45), (X0 + .465, -.26, 1.64), 0, tint="#7fa6b8")
    props.prop(m, "fan", -2.4, -.7, HIGH - .62, 20, size=.75, light=True), props.prop(m, "stool_leather", -2.9, .2, .15, 0, light=True), props.prop(m, "jug", -3.9, .62, 1.0, light=True)
    props.prop(m, "gas_small", X1 - .4, -1.6, .15, light=True), props.prop(m, "crate_army", X1 - .5, -.3, .15, 92, light=True)
    with m.at(-2.8, .78, HIGH - .11):                                               # a lamp that hums, and the cable it got
        box(m, "plastic", (-.62, -.05, 0), (.62, .05, .05), .006, tint="#d8d4c6"), rod(m, "lamp", (-.57, 0, -.03), (.57, 0, -.03), .018, 7)
    with m.at(-2.0, .8, 1.0):
        box(m, "gloss", (-.14, -.1, 0), (.14, .1, .07), .01, tint="#8f2018"), base.cards(m, .35, 0, 0, 3, .12)


def top(m):
    """On the roof: the sheet of it, a black tank for the shower, the aerial, sandbags for whoever keeps watch."""
    with m.at(0, BACK, HIGH + .065, tip=-90):
        sheeting(m, X0, X1, 0, FRONT - BACK, "box", tint=DARK, age=.9, dents=.4, back="flat", screws=0)
    for y in (BACK, FRONT):
        beam(m, "steel", (X0, y, HIGH + .09), (X1, y, HIGH + .09), .07, .09, None, .004, tint=DARK)
    for x in (X0, X1):
        beam(m, "steel", (x, BACK, HIGH + .09), (x, FRONT, HIGH + .09), .07, .09, None, .004, tint=DARK)
    with m.at(-3.6, -1.35, HIGH + .11):
        rooftop.aerial(m, .8, guys=False)
    props.prop(m, "drum_plastic", -1.85, -1.5, HIGH + .11, 10, size=.85, tint="#2f3a40", light=True), props.prop(m, "tyre", -3.3, .1, HIGH + .11, light=True)
    tube(m, "plastic", [(-1.6, -1.5, HIGH + .2), (-1.22, -1.5, HIGH + .18), (-1.2, -1.5, 2.2)], .018, 6, tint="#d8d4c6")
    fittings.cable(m, (-3.6, -1.35, HIGH + .6), (X0 + .2, FRONT + .05, HIGH + .12), .1)


def yard(m):
    """Sacks with a board over them, two seats out of a car, the fire, a cool box, tyres to step on."""
    rounds.wall(m, ((-.95, 1.06), (1.66, 1.06)), .8, worn=.2), beam(m, "dock", (-.7, 1.08, .88), (1.5, 1.05, .87), .26, .04, None, .005)
    for x, y, turn in ((.55, -.55, 8), (1.45, -.82, -14)):
        with m.at(x, y, 0, turn=turn):
            box(m, "iron", (-.22, -.18, 0), (.22, .3, .2), .01, tint="#3a3530"), gear.seat(m, 0, .0, .2, .52, "#7d3b33" if x < 1 else "#57584f", .6)
    with m.at(1.0, -.2, 0):
        props.prop(m, "crate_wood", 0, -.1, 0, 86, light=True), base.cards(m, 0, -.1, .345, 8, .16)
    household.coolbox(m, -.35, -1.2, 0, 15, tint="#b0302c"), fires.fire(m, -.45, -.25, "basket", 4)
    heap.stones(m, [(2.2, .95, 0, 88, 0, 0, .8), (2.2, .0, 0, 92, 0, 0, .8), (2.24, 1.95, 0, 84, 0, 0, .8)])
    with m.at(1.95, 1.45, 0, turn=170, tip=-9):
        box(m, "paint", (-.3, 0, 0), (.3, .02, .5), .003, tint="#c9a23a"), flat(m, "gloss", [("#2b2724", moved(lay("MOTOR|APAGADO", "block", fit=(.5, .3)), 0, .25))], -.002)

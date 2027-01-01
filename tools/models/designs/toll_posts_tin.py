"""The first one: a room made of other rooms. Ply, two doors, the lid of a crate, whatever tin there was, and under it a game of dominoes that has gone on
since the spring."""
import numpy as np

from parts import animals, cloth, fittings, furniture, props, yard_more
from parts.steel_more import sheeting
from shop.letters import flat, lay, moved
from shop.solids import beam, box, rod

from . import fights_fire as fires
from . import fights_heap as heap
from . import fights_post as base
from . import fights_round as rounds

X0, X1, BACK, FRONT = -4.28, -1.32, -2.06, .86
OCHRE, BRICK, SKY = "#c9963f", "#9a4536", "#86adb8"


DOOR = BACK + 1.94          # where the curtain begins


def post(m):
    """All of it: the hut, what is in it, the yard, the pole."""
    frame(m), walls(m), roof(m), inside(m), yard(m)
    base.pole(m, ("#b0362c", "#e4ddc9"), 80, "wheel", "PARE", "octagon")
    furniture.umbrella(m, 1.05, -1.05, 0, 1.25, 2.4, "round", ("#c9963f", "#dfd6bf"), pole="#8f8c84", lean=5, turn=14)


def frame(m):
    """Six posts cut from one telegraph pole's worth of timber, and the rails that the walls are nailed to."""
    for x in (X0 + .04, (X0 + X1) / 2 + .1, X1 - .04):
        beam(m, "dock", (x, BACK, -.1), (x, BACK, 2.72), .09, .09, (0, 1, 0), .006), beam(m, "dock", (x, FRONT, -.1), (x, FRONT, 2.42), .09, .09, (0, 1, 0), .006)
    for y, z in ((BACK, 2.68), (FRONT, 2.38), (BACK, 1.2)):
        beam(m, "dock", (X0 - .1, y, z), (X1 + .1, y, z), .07, .1, None, .005)
    for x in (X0 + .04, X1 - .04):
        beam(m, "dock", (x, BACK - .15, 2.735), (x, FRONT + .75, 2.34), .07, .1, None, .005), beam(m, "dock", (x, BACK, 1.15), (x, FRONT if x < -3 else DOOR, 1.15), .05, .08, None, .004)
    beam(m, "dock", (X1 - .04, DOOR, 0), (X1 - .04, DOOR, 2.46), .07, .07, (0, 1, 0), .004)          # a jamb: the rail must not bar the way in


def board(m, x0, x1, z0, z1, tint=None, stuff="paint", age=.5):
    """One flat piece of somebody's wall, nailed up as it came."""
    box(m, stuff, (x0, -.03, z0), (x1, 0, z1), .004, tint=tint, vary=.06)
    if tint:
        heap.patches(m, "chips", x0 + .01, x1 - .01, z0 + .01, z1 - .01, age, y=-.031, cut=.25, low=.6)
    for x in (x0 + .05, x1 - .05):
        for z in (z0 + .06, z1 - .06):
            rod(m, "rust", (x, -.03, z), (x, -.036, z), .008, 5)


def walls(m):
    """Each side in its own frame, seen from outside."""
    with m.along((X0, FRONT), (X0, BACK), .0):                            # towards the sea
        board(m, .02, .95, .05, 1.5, BRICK), board(m, .97, 1.9, -.02, 1.5, SKY), board(m, .0, 1.25, 1.52, 2.36), board(m, 1.9, 2.9, .0, 1.3, "#dcd4be"), board(m, 1.27, 2.9, 1.52, 2.4, OCHRE)
        sheeting(m, 1.85, 2.92, 2.2, 2.62, "wave", tint="#a39a86", age=.9, screws=0, back="ribs", dents=0)
    with m.along((X0, BACK), (X1, BACK), 0):
        sheeting(m, -.02, 1.55, .0, 2.55, "wave", y=-.03, tint="#8fa3a0", age=.9, dents=0, back="ribs", screws=.9), board(m, 1.55, 2.98, .0, 1.25, "#7f9a6f"), board(m, 1.57, 2.3, 1.27, 2.62)
        for x in (.0, 1.56):
            beam(m, "dock", (x, -.055, .0), (x, -.055, 2.56), .07, .06, (0, 1, 0), .003)          # a batten down each edge of the tin
        with m.at(2.63, .02, 1.27):
            box(m, "varnish", (-.31, -.03, 0), (.31, .0, .05), 0, tint="#8a6a48"), box(m, "varnish", (-.31, -.03, 1.05), (.31, 0, 1.12), 0, tint="#8a6a48")
            for k in range(7):
                rod(m, "iron", (-.27 + .09 * k, -.015, .05), (-.27 + .09 * k, -.015, 1.05), .008, 5, tint="#4a443c")
    with m.along((X1, BACK), (X1, FRONT), 0):                                # towards the chairs, with the doorway
        with m.at(.5, 0, .02):
            heap.leaf(m, None, .95, 2.02, "#4f7f86", age=.55)
        board(m, .0, 1.0, 2.06, 2.55, BRICK), board(m, 1.0, 1.72, .0, 1.1, "#d9d0ba"), board(m, 1.0, 1.95, 1.1, 2.4, SKY)
        with m.at(1.42, -.035, 1.5):
            heap.painted(m, "HAY|CAMBIO", 0, 0, (.62, .36), "#a8332b", y=0)
        cloth.sheet(m, np.array([[(1.98 + .88 * u, .02 + .035 * np.sin(u * 19), 2.25 - 2.05 * v) for u in np.linspace(0, 1, 13)] for v in np.linspace(0, 1, 5)]), "flowers", "#dcae9c")
    with m.along((X1, FRONT), (X0, FRONT), 0):                               # the counter on the road
        board(m, .03, 1.3, .03, .93, OCHRE), board(m, 1.32, 2.9, .0, .9, "#c9c2ae")
        box(m, "dock", (-.05, -.24, .93), (3.0, .2, .975), .006), heap.painted(m, "PEAJE", 2.05, .46, (1.15, .42), "#2f4a5c", y=-.036)
        with m.at(.66, -.034, .12):
            base.prices(m, (("MOTO", 20), ("CARRO", 50), ("CAMIÓN", 200), ("SONRISA", "GRATIS")), "TARIFA", .78, .74)


def roof(m):
    """Three lengths of tin that do not match, tyres and a stone on them against the wind."""
    slope = np.degrees(np.arctan2(.45, 4.))
    with m.at(0, BACK - .24, 2.84, tip=-90 - slope):
        sheeting(m, X0 - .24, X0 + 1.24, 0, 4.02, "wave", tint="#b3aa98", age=.9, dents=0, back="ribs", screws=1.2), sheeting(m, X0 + 1.1, X0 + 2.3, .1, 3.8, "wave", y=-.03, tint="#9a5a44", age=.6, dents=0, back="ribs", screws=1.2)
        sheeting(m, X0 + 2.2, X1 + .32, 0, 4.1, "wave", tint="#8fa3a0", age=.8, dents=0, back="ribs", screws=1.2)
    for x, y in ((X0 + .5, -.9), (X1 - .6, .7), (X1 - .5, -1.4)):
        with m.at(x, y, 2.87 - .1125 * (y - BACK + .24), tip=-slope):
            props.prop(m, "tyre", 0, 0, 0, 0, light=True)
    props.prop(m, "bucket", X0 + 1.7, -1.2, 2.79, 30, size=.8, light=True)


def inside(m):
    """A bed board, a shelf with the radio, cans, a calendar page; a bulb over it."""
    base.floor(m, X0 + .05, X1 - .05, BACK + .05, FRONT - .05, .09), base.bunk(m, X0 + 1.1, BACK + .42, .09)
    z = 1.35
    box(m, "ply", (X0 + .05, -.9, z), (X0 + .32, .6, z + .025), 0), props.prop(m, "radio", X0 + .18, -.5, z + .025, 270, size=.8, light=True), props.prop(m, "jug", X0 + .18, .05, z + .025, 100, light=True), props.prop(m, "lantern", X0 + .18, .35, z + .025, 90, light=True)
    props.prop(m, "stool_white", X0 + 1.9, .25, .09, 20, light=True), props.prop(m, "crate_plastic", X1 - .5, -.9, .09, 90, tint="#b0302c", light=True), props.prop(m, "gas_small", X1 - .45, .4, .09, light=True)
    fittings.bulb(m, -2.8, -.3, 2.5, .035, .45)
    fittings.cable(m, (-2.8, -.3, 2.5), (X1, -.5, 2.42), .08)
    props.prop(m, "ammo_box", -3.4, .78, .975, 12), props.prop(m, "jug", -2.3, .82, .975, 60, light=True)


def yard(m):
    """Sacks, the fire, a table made of a cable drum's side, chairs, the dog that knows everybody."""
    rounds.wall(m, ((-.95, 1.06), (1.66, 1.06)), .82, worn=.3)
    fires.fire(m, -.45, -.3)
    yard_more.reel(m, 1.05, -.78, 0, .44, .56, lying=True, cable=None, tint="#b9a88c"), base.dominoes(m, 1.02, -.75, .565), base.cards(m, 1.05, -.8, .562, 4, .25)
    props.prop(m, "jug", 1.3, -.95, .56, 30, light=True, size=.8)
    for x, y, turn, tint in ((.42, -.62, -75, "#d8d2c0"), (1.72, -.5, 112, "#3f6f96"), (1.15, -1.5, 5, "#a5503c")):
        props.prop(m, "chair_plastic", x, y, 0, turn, tint=tint, light=True)
    animals.dog(m, .3, .45, 0, 200, "chin", "tan")
    with m.at(2.35, 1.1, 0, turn=184):
        props.prop(m, "toolbox", 0, 0, 0, 0, light=True)
    with m.at(-3.0, FRONT + .93, 2.3, turn=180):
        box(m, "paint", (-1.1, -.03, -.06), (1.1, 0, .42), .004, tint=BRICK)
        flat(m, "gloss", [("#ecd9a0", moved(lay("PUESTO 7", "slab", fit=(1.7, .24)), 0, .2)), ("#ecd9a0", moved(lay("AQUÍ SE PAGA CON GUSTO", "small", fit=(1.5, .05)), 0, .01))], -.0315)

"""What stands about on a golf course: flag and cup, balls, a rake, the ball washer, tee markers, the board with the hole's map, benches, and the greenkeeper's scarecrow."""
import math

import numpy as np

from parts import cloth, fittings, household, shells
from shop import letters
from shop.mesh import net_normals, unit
from shop.outline import circle, oblong
from shop.solids import beam, box, lathe, plate, rod, tube

from .sol_golf_ground import curve

WHITE, GREEN, CREAM = "#f0ece0", "#2c5a45", "#efe3c0"


def flagstick(m, land, tint="red", second=None, turn=40.):
    """The cup, white inside, and the stick in it with its flag, which a swivel lets turn with the wind. 180 triangles."""
    (x, y), z = land.cup, land.on(*land.cup)
    with m.at(x, y, z):
        lathe(m, "smooth", [(.0605, .001), (.0585, -.028), (.054, -.03), (.052, -.16)], seg=10, tint=WHITE)
        lathe(m, "dark", [(.055, -.155), (0, -.155)], seg=10, tint="#55504a")
        for k, c in enumerate(("#f3f0e6", "black", "#f3f0e6")):
            rod(m, "gloss", (0, 0, -.15 if k == 0 else .5 * k), (0, 0, .5 + .5 * k if k < 2 else 2.5), .0125, 6, end="none", tint=c)
        lathe(m, "gloss", [(0, 2.49), (.022, 2.5), (.022, 2.53), (0, 2.55)], seg=6, limit=100, tint="gold")
        with m.at(0, 0, 0, turn=turn):
            s, t = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-1, 1, 5))
            wave = .07 * s ** .8 * np.sin(s * 8 + t * .7) + .03 * s * np.sin(s * 15 + 1)
            p = np.stack([.014 + s * .66, wave, 2.27 + t * (.21 - .05 * s) - .1 * s ** 2], -1)
            m.both("canvas", p, None, None, thick=.003, tint=tint)
            if second:
                mid = np.array([.33, 2.24])
                spot = circle(.1, 12) + mid
                letters.flat(m, "canvas", [(second, [[spot]])], over=lambda q: (np.column_stack([q[:, 0], .07 * (q[:, 0] / .66) ** .8 * np.sin(q[:, 0] / .66 * 8) + .03 * q[:, 0] / .66 * np.sin(q[:, 0] / .66 * 15 + 1) - .008, q[:, 1]]), np.repeat([[0, -1., 0]], len(q), 0)))


def ball(m, x, y, z, tint="#f7f5ee"):
    """A golf ball, half a hand across so that one sees it in the grass. 50 triangles."""
    lathe(m, "gloss", [(0, 0), (.016, .004), (.023, .018), (.023, .03), (.014, .042), (0, .046)], x, y, z, 7, limit=100, tint=tint)


def rake(m, a, b, tint="#c99a3a"):
    """A bunker rake from its grip at a to its head at b: a pole, a board and its teeth. 130 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = unit(b - a)
    side = unit(np.cross(way, (0, 0, 1.)))
    rod(m, "gloss", a, b, .014, 6, tint=tint)
    beam(m, "gloss", b - side * .28, b + side * .28, .045, .03, bevel=0, tint="#3d4a3c")
    for s in np.linspace(-.26, .26, 9):
        beam(m, "gloss", b + side * s, b + side * s + way * .03 - (0, 0, .07), .012, .012, bevel=0, end="none", tint="#3d4a3c")


def washer(m, x, y, z, turn=0., tint="red", towel="white"):
    """A ball washer on its post: a box with a plunger on top, a brush inside, a towel on a ring and a bin for broken tees. 400 triangles."""
    with m.at(x, y, z, turn=turn):
        rod(m, "gloss", (0, 0, -.3), (0, 0, .86), .032, 8, tint=GREEN)
        lathe(m, "gloss", [(.11, 0), (.11, .015), (.04, .05), (.032, .06)], seg=10, tint=GREEN)
        box(m, "gloss", (-.085, -.11, .74), (.085, .11, 1.08), bevel=.022, tint=tint)
        box(m, "gloss", (-.1, -.125, 1.07), (.1, .125, 1.105), bevel=.01, tint=WHITE)
        rod(m, "chrome", (0, 0, 1.1), (0, 0, 1.26), .01, 6, tint="silver"), lathe(m, "gloss", [(0, 1.25), (.035, 1.26), (.035, 1.29), (0, 1.31)], seg=8, limit=100, tint="black")
        letters.flat(m, "gloss", [(WHITE, [[circle(.05, 12, 0, .92)]]), (tint, [[circle(.028, 10, 0, .92)]])], y=-.1125)
        tube(m, "iron", [(.08, 0, 1.), (.19, 0, 1.), (.19, .05, .94), (.19, 0, .9), (.19, -.05, .94), (.19, 0, 1.)], .006, 5, tint="black")
        cloth.towel(m, .19, .0, .905, turn=90, w=.2, front=.34, back=.26, r=.012, tint=towel) if towel else None
        lathe(m, "gloss", [(.075, .3), (.085, .58), (.078, .58), (.068, .32), (0, .32)], -.12, 0, 0, 10, tint=WHITE)
        beam(m, "iron", (-.05, 0, .5), (-.02, 0, .5), .03, .012, bevel=0, tint="black")


def markers(m, land, kind, turn, x, y, wide=1.7):
    """A pair of tee markers and the broken tees between them. kind: conch, coconut or float."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for k in (-1, 1):
        a, b = x + c * k * wide / 2, y + s * k * wide / 2
        z = land.on(a, b)
        if kind == "conch":
            shells.conch(m, a, b, z - .01, turn + 90 * k, .25, 1, tints=("#f4f0e6", "#e58a80", "#c8484a"), fleck="#ded6c4")
        elif kind == "coconut":
            lathe(m, "smooth", [(0, -.02), (.08, .0), (.115, .07), (.1, .15), (.05, .2), (0, .215)], a, b, z, 10, limit=100, tint="#e8c53a")
            lathe(m, "smooth", [(.1165, .055), (.118, .08), (.1115, .11)], a, b, z, 10, limit=100, tint="#2f4f8c")
        else:
            lathe(m, "gloss", [(0, 0), (.06, .01), (.1, .05), (.115, .11), (.1, .17), (.06, .21), (0, .22)], a, b, z, 10, limit=100, tint="#d9542f")
            fittings.hoop(m, (a, b, z + .11), r=.117, thick=.008, stuff="rope", seg=10, tint="tan")
    for _ in range(5):
        a, b = x + m.rnd(-.5, .5), y + m.rnd(-.3, .3)
        t = m.rnd(0, 6.3)
        p = np.array([a, b, land.on(a, b) + .006])
        rod(m, "gloss", p, p + (.055 * math.cos(t), .055 * math.sin(t), .004), .0035, 3, end="none", tint=m.pick((WHITE, "#e0a13c", "#d9542f")))


# the board ------------------------------------------------------------------------------------------------------------

def chart(land, wide, tall):
    """The hole as the board shows it, cut from the same lines as the ground itself: rough, fringe, green, sand and the flag."""
    size = min(wide / 23, tall / 19)
    wind = lambda q: [[np.asarray(q)[::2][::-1] * (-size, size)]]
    x, z = land.cup * (-size, size)
    pole = [[oblong(.008, .13, x, z + .065)]]
    flag = [[np.array([(x, z + .13), (x, z + .075), (x + .07, z + .1)])]]
    return [("#5f8a3c", wind(land.edge)), ("#8fb552", wind(land.fringe)), ("#b9d77a", wind(land.green))] + [("#f0dfae", wind(k.loop)) for k in land.bunkers] + [(WHITE, pole), ("red", flag)]


def mapboard(m, land, x, y, z, turn=0., words="PAR 3", line="Gracias por|rastrillar", tint=GREEN, ink=CREAM):
    """A painted board on two posts with the hole's map on it, a word above and a request below, and the club's name on its back. 900 triangles."""
    with m.at(x, y, z, turn=turn + 180):                        # turned so that the front of a wall looks to +y
        for s in (-1, 1):
            box(m, "gloss", (s * .46 - .04, -.04, -.35), (s * .46 + .04, .04, 1.62), bevel=.01, tint=tint)
            lathe(m, "gloss", [(.058, 1.62), (.058, 1.645), (.03, 1.66), (.045, 1.7), (.03, 1.74), (0, 1.75)], s * .46, 0, 0, 8, limit=100, tint=ink)
        box(m, "gloss", (-.44, -.02, .62), (.44, .02, 1.54), bevel=.006, tint=tint)
        for lo, hi in (((-.44, -.034, .62), (-.405, -.019, 1.54)), ((.405, -.034, .62), (.44, -.019, 1.54)), ((-.404, -.033, 1.505), (.404, -.019, 1.54)), ((-.404, -.033, .62), (.404, -.019, .655))):
            box(m, "gloss", lo, hi, bevel=.004, hide="f", tint=ink)
        with m.at(0, 0, 1.13):
            letters.flat(m, "gloss", chart(land, .76, .5), y=-.0225)
        letters.flat(m, "gloss", [(ink, letters.moved(letters.lay(words, "slab", .07), 0, 1.45))], y=-.0225)
        letters.flat(m, "gloss", [(ink, letters.moved(letters.lay(line, "hand", .045), 0, .75))], y=-.0225)
        with m.at(0, 0, 0, turn=180):
            letters.flat(m, "gloss", [(ink, letters.moved(letters.lay("PALM|GROVE", "slab", .17, arch=.03), 0, 1.06))], y=-.0225)


# seats --------------------------------------------------------------------------------------------------------------------

def stonebench(m, x, y, z, turn=0., w=1.5):
    """A slab of coral rock on two lumps of it. 120 triangles."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            box(m, "coral", (s * w * .33 - .13, -.17, -.3), (s * w * .33 + .13, .17, .36), bevel=.03, tint="bone")
        box(m, "coral", (-w / 2, -.23, .36), (w / 2, .23, .47), bevel=.035, tint="#efe6d2")


def boatbench(m, x, y, z, turn=0., tint="aqua"):
    """A bench with the transom of a rowing boat for its back. 300 triangles."""
    with m.at(x, y, z, turn=turn):
        back = [(-.55, .28), (.55, .28), (.68, .78), (.45, .9), (0, .94), (-.45, .9), (-.68, .78)]
        plate(m, "paint", back, .04, y=-.25, tint=tint)
        plate(m, "paint", [(-.5, .8), (.5, .8), (.45, .855), (0, .89), (-.45, .855)], .008, y=-.262, tint=CREAM), plate(m, "paint", [(-.5, .8), (.5, .8), (.45, .855), (0, .89), (-.45, .855)], .008, y=-.208, tint=CREAM)
        for k in range(3):
            beam(m, "bare", (-.7, -.12 + k * .155, .44), (.7, -.12 + k * .155, .44), .14, .035, vary=.08)
        for s in (-1, 1):
            beam(m, "bare", (s * .48, -.23, -.3), (s * .48, -.23, .74), .08, .06), beam(m, "bare", (s * .48, .17, -.3), (s * .48, .17, .42), .08, .07)
            beam(m, "bare", (s * .48, -.24, .39), (s * .48, .25, .39), .06, .06)


# the greenkeeper --------------------------------------------------------------------------------------------------------

def scarecrow(m, x, y, z, turn=0.):
    """Two poles in a club shirt and a straw hat, a bucket for a head, who keeps the gulls off the green and has a handicap of 54. 800 triangles."""
    with m.at(x, y, z, turn=turn, lean=3):
        rod(m, "bare", (0, 0, -.3), (0, 0, 1.62), .03, 6, tint="tan")
        rod(m, "bare", (-.72, 0, 1.33), (.72, .02, 1.38), .022, 6, tint="tan")
        shirt(m, 1.42, "#e9b7bd", "#2c5a45")
        with m.at(0, 0, 1.52):
            lathe(m, "plastic", [(0, .003), (.1, 0), (.135, .02), (.15, .27), (.14, .3), (0, .3)], seg=12, tint="#ece4cf")
            letters.flat(m, "gloss", [("#33302c", [[circle(.02, 8, -.055, .18)], [circle(.02, 8, .055, .18)], [curve([(-.07, .09), (0, .06), (.07, .09), (0, .075)], 3)]])], over=_round(.147))
            hat(m, 0, 0, .27)
        rod(m, "chrome", (.73, .05, 1.52), (.5, .25, .55), .008, 5, tint="silver"), beam(m, "chrome", (.5, .25, .56), (.5, .35, .52), .05, .03, bevel=.005, tint="silver")
        rod(m, "rubber", (.735, .045, 1.55), (.69, .08, 1.3), .014, 6, tint="charcoal")


def _round(r):
    """Flat points bent round a bucket that looks to +y."""
    return lambda q: (np.column_stack([-r * np.sin(q[:, 0] / r), r * np.cos(q[:, 0] / r), q[:, 1]]), np.column_stack([-np.sin(q[:, 0] / r), np.cos(q[:, 0] / r), 0 * q[:, 0]]))


def shirt(m, top, tint, trim, belly=.27):
    """A polo shirt on a cross pole, blown full by the wind: a body open below, two sleeves, a collar. 300 triangles."""
    a = np.linspace(0, math.tau, 23)
    rows = [(.66, .98, .03), (.5, .9, .02), (.34, .86, .0), (.18, .9, .0), (.07, .9, 0), (.015, .62, 0), (-.035, .26, 0)]
    fold = lambda t, d: (.016 * math.sin(5 * t + 1.1 + d * 6) + .011 * math.sin(9 * t + d * 11)) * min(1, d * 4) + .012 * math.sin(3 * t + d * 9)
    net = np.array([[((belly * w + fold(t, d)) * math.cos(t) * (1 + .1 * (d > .6)), (.15 * w + fold(t, d)) * math.sin(t) + sway, top - d - .05 * abs(math.cos(t)) ** 3 * (d < .05) + .014 * math.sin(3 * t) * (d > .6)) for t in a] for d, w, sway in rows])
    m.both("canvas", net, None, None, thick=.005, tint=tint, under="#b98d93")
    for s in (-1, 1):
        arm = np.array([[(s * (.16 + .32 * u), .085 * r * math.sin(t), top - .075 + .09 * r * math.cos(t) - .05 * u) for t in np.linspace(0, math.tau, 10)[::-s]] for u, r in ((0, .9), (.55, .95), (.93, 1.02), (1, 1.04))])
        m.both("canvas", arm[:3], None, None, thick=.004, tint=tint), m.both("canvas", arm[2:], None, None, thick=.004, tint=trim)
    ring = lambda r, h: [(r * math.cos(t), r * .8 * math.sin(t), top + h) for t in a]
    m.both("canvas", np.array([ring(.1, .0), ring(.085, .07)]), None, None, thick=.004, tint=trim)


def hat(m, x, y, z, tint="#e2c789", band="#a53a30", r=.24):
    """A straw hat with a wavy brim. 200 triangles."""
    with m.at(x, y, z):
        a = np.linspace(0, math.tau, 17)
        net = np.array([[(q * math.cos(t), q * math.sin(t), h + .025 * (q > .2) * math.sin(2 * t + .6)) for t in a] for q, h in ((r, -.0), (.15, .02), (.135, .03), (.125, .11), (.07, .145), (.001, .135))])
        m.both("wicker", net, net_normals(net), None, thick=.004, tint=tint)
        lathe(m, "canvas", [(.139, .028), (.1345, .062)], seg=16, limit=100, tint=band)


def stakes(m, land, spots, tint="red"):
    """Little painted stakes round where the land crabs dig, each hole with its heap of earth. 60 triangles each."""
    for x, y in spots:
        z = land.on(x, y)
        lathe(m, "soil", [(.16, -.01), (.07, .045), (.045, .04), (.035, -.02)], x, y, z, 9, limit=100, tint="#b59d78")
        lathe(m, "dark", [(.04, .005), (0, .004)], x, y, z, 8, tint="#2a211a")
        beam(m, "gloss", (x + .2, y + .05, z - .1), (x + .2, y + .05, z + .42), .03, .012, bevel=0, tint=tint)


def bell(m, x, y, z, turn=0.):
    """A ship's bell on a gallows of driftwood, rung when the green is clear, for those who can't see it from the tee. 420 triangles."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            beam(m, "dock", (s * .5, 0, -.35), (s * .44, 0, 2.05), .1, .1, bevel=.012)
            beam(m, "dock", (s * .47, 0, 1.55), (s * .16, 0, 2.03), .06, .07, bevel=.006)
        beam(m, "dock", (-.68, 0, 2.1), (.68, 0, 2.1), .11, .12, bevel=.012)
        lathe(m, "brass", [(0, 1.95), (.09, 1.85), (.12, 1.74), (.155, 1.715), (.165, 1.72), (.13, 1.75), (.1, 1.86), (.085, 1.97), (.04, 2.01), (.0, 2.02)], seg=16, limit=60, tint="#b98d3c")
        fittings.rope(m, [(0, 0, 1.9), (.01, .01, 1.6), (-.01, .02, 1.25)], .012, tint="bone"), lathe(m, "iron", [(0, 1.68), (.03, 1.7), (.03, 1.73), (0, 1.75)], seg=8, limit=100, tint="black")
        lathe(m, "rope", [(0, 1.2), (.028, 1.22), (.03, 1.26), (0, 1.3)], -.01, .02, 0, 8, limit=100, tint="bone")


def bucket(m, x, y, z, tint="#e4dfd0", full="#ecd9ad"):
    """A pail of sand and seed to fill what the clubs tear out, with its scoop in it."""
    household.pail(m, x, y, z, 30, tint, full)
    rod(m, "bare", (x + .03, y, z + .3), (x + .11, y + .05, z + .5), .014, 6, tint="tan")

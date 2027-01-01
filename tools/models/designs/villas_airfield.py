"""What a pilot has round his house: a letterbox that flies, a windsock, a lamp of burst glass, a chimney of the stone they dug out for his pool, and the ramp his runway ends in."""
import math

import numpy as np

from parts.modern import bars
from parts.mouldings import blocks
from shop.colour import shade
from shop.solids import box, lathe, plate, rod, tube

from .villas_shell import FLOOR, lantern, panelled
from .villas_things import rags

CREAM, TANGERINE, MUSTARD, CHALK, INK = "#efe5cf", "#e8702a", "#dfa52e", "#f7f3ea", "#24272b"
STONE = "#f3dcc0"


# what flies, and what shines -------------------------------------------------------------------------------------------

def burst(m, r, far, rods=16, hung=3.):
    """The lamp everybody had that year: a globe with rods shooting out of it and a little ball on every one. 380 triangles."""
    lathe(m, "lamp", [(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], seg=10, limit=80, tint="#ffe2ae"), rod(m, "steel", (0, 0, r), (0, 0, hung), .012, 5, end="none", tint="gold")
    for k in range(rods):
        h = 1 - 2 * (k + .5) / rods
        a, w = k * 2.39996, math.sqrt(1 - h * h)
        way = np.array([w * math.cos(a), w * math.sin(a), h])
        long = far * (1 if k % 3 else .72)
        rod(m, "steel", way * r * .9, way * long, .007, 3, end="none", tint="gold"), lathe(m, "gloss", [(0, -.045), (.045, 0), (0, .045)], *(way * long), 6, limit=90, tint=(CHALK, TANGERINE, MUSTARD)[k % 3])


def letterbox(m, x, y, turn=0.):
    """A letterbox that is an aeroplane, its propeller turning in the trade wind. 200 triangles."""
    rod(m, "steel", (x, y, FLOOR), (x, y, FLOOR + 1.05), .035, 7, end="none", tint=CHALK)
    with m.at(x, y, FLOOR + 1.2, turn=turn, tip=-5):
        with m.at(tip=-90):
            lathe(m, "gloss", [(0, -.5), (.05, -.46), (.1, -.1), (.13, .15), (.12, .36), (.05, .42), (0, .44)], seg=10, limit=50, tint=TANGERINE)
        for lo, hi, paint in (((-.62, .06, .02), (.62, .28, .05), CHALK), ((-.24, -.48, .02), (.24, -.36, .04), CHALK), ((-.012, -.5, .02), (.012, -.34, .22), TANGERINE), ((-.2, .46, -.02), (.2, .475, .02), "#2b2622")):
            box(m, "gloss", lo, hi, bevel=0, tint=paint)


def windsock(m, x, y, high=6.3, turn=152.):
    """An airfield's windsock on a tall mast. 260 triangles."""
    lathe(m, "stone", [(.24, 0), (.2, .2), (.06, .24)], x, y, FLOOR, 8, limit=40, tint=CHALK), lathe(m, "steel", [(.055, .2), (.035, high), (0, high + .03)], x, y, FLOOR, 8, limit=60, tint=CHALK)
    with m.at(x, y, FLOOR + high - .28, turn=turn):
        t = np.linspace(0, 2 * math.pi, 11)
        ring = lambda s: np.stack([.3 + s * 1.95 + 0 * t, (.27 - .13 * s) * np.cos(t) + .08 * math.sin(4 * s), (.27 - .13 * s) * np.sin(t) * (1 - .25 * s) - .5 * s ** 2], -1)
        for k in range(6):
            p, q = ring(k / 6), ring((k + 1) / 6)
            rags(m, np.stack([p[:-1], p[1:], q[1:], q[:-1]], 1), TANGERINE if k % 2 == 0 else CHALK)
        tube(m, "steel", [tuple(v) for v in ring(0)], .012, 4, tint=INK), rod(m, "steel", (0, 0, .2), (.3, .0, .26), .012, 4, end="none", tint=INK), rod(m, "steel", (0, 0, -.2), (.3, .0, -.26), .012, 4, end="none", tint=INK)


# what stands about ------------------------------------------------------------------------------------------------------

def barrel(m, x, y, z, r, ribs=12):
    """A barrel cactus: a green ball in ribs with a few yellow flowers on its crown. 190 triangles."""
    a, t = np.meshgrid(np.linspace(0, 2 * math.pi, 2 * ribs + 1), np.radians([-50, -10, 35, 68, 90]))
    far = r * np.where(np.arange(2 * ribs + 1) % 2, 1., .84)[None] * np.cos(t)
    m.grid("stucco", np.stack([x + far * np.cos(a), y + far * np.sin(a), z + r * .75 + r * np.sin(t)], -1), tint="#5f7f45")
    for k in range(3):
        lathe(m, "gloss", [(.0, 0), (.035, .04), (.0, .03)], x + .4 * r * math.cos(k * 2.1), y + .4 * r * math.sin(k * 2.1), z + r * 1.66, 5, limit=90, tint="#f2c33a")


def kettle(m, x, y, tint=MUSTARD):
    """A round kettle grill on three legs, its lid hooked on its side. 170 triangles."""
    with m.at(x, y, FLOOR, turn=m.rnd(0, 360)):
        lathe(m, "gloss", [(.1, .5), (.26, .58), (.33, .76), (.33, .8), (.315, .8), (.315, .78)], seg=14, limit=50, tint=tint), lathe(m, "steel", [(.32, .79), (0, .79)], seg=14, tint="#2a2a2a")
        for a in (90, 210, 330):
            a = math.radians(a)
            rod(m, "steel", (.2 * math.cos(a), .2 * math.sin(a), .58), (.34 * math.cos(a), .34 * math.sin(a), 0), .014, 5, end="none", tint="silver")
        with m.at(.36, 0, .62, turn=90, tip=-70):
            lathe(m, "gloss", [(.34, 0), (.27, .15), (.1, .24), (0, .25)], seg=14, limit=50, tint=tint), lathe(m, "steel", [(0, .0), (.34, .0)], seg=14, tint="#2a2a2a")


# his chimney ------------------------------------------------------------------------------------------------------------

def stack(m, x=-8.75):
    """All the stone they dug out for the pool, built up into a chimney that holds the house down: the floor slab runs through it, single stones stand out of it, and three cranes of
    sheet steel fly up across it. The wall it leans on is at x. 1,000 triangles."""
    for y0, y1, x0, z0, z1 in ((1.1, 4.9, -9.68, FLOOR, 5.2), (1.9, 4.9, -9.62, 5.2, 7.2), (2.9, 4.9, -9.56, 7.2, 10.1)):
        box(m, "rubble", (x0, y0, z0), (x + (.02 if z1 < 7 else .9), y1, z1), bevel=.03, cut=1.6, hide="b" if z0 < 1 else "", tint=STONE)
    box(m, "stone", (-9.76, .98, 3.4), (x - .03, 5.02, 3.66), bevel=.015, cut=2., tint=CHALK), box(m, "stone", (-9.8, 2.7, 10.1), (-7.6, 5.1, 10.26), bevel=.02, cut=2., tint=CHALK)
    for y in (3.4, 4.3):
        lathe(m, "steel", [(.17, 0), (.17, .34), (.24, .36), (.24, .44), (0, .5)], -8.7, y, 10.26, 10, limit=40, tint=INK)
    for z, low, high, count in ((.5, 1.2, 4.6, 4), (1.25, 1.2, 4.5, 4), (2.1, 1.3, 4.5, 4), (2.8, 1.2, 4.6, 4), (4., 1.3, 4.5, 3), (4.6, 1.3, 4.5, 4), (5.6, 2., 4.5, 3), (6.4, 2., 4.5, 3)):
        for k in range(count):
            y, up, wide = low + (k + m.rnd(.1, .8)) * (high - low) / count, z + m.rnd(-.12, .16), m.rnd(.24, .46)
            box(m, "rubble", (-9.68 - m.rnd(.045, .1), y, up), (-9.6, y + wide, up + m.rnd(.13, .24)), bevel=.012, hide="r", tint=shade(STONE, m.rnd(.86, 1.12)))
    crane = [(-.62, -.05), (-.2, -.09), (.12, -.07), (.42, .05), (.66, .07), (.45, .12), (.14, .06), (.2, .5), (.04, .36), (-.14, .05), (-.34, .01)]
    for y, z, size, lean in ((3.9, 4.15, .95, -12), (2.95, 4.75, 1.1, -18), (2.35, 5.9, .9, -24)):
        with m.at(-9.8, y, z, turn=-90), m.at(lean=lean, size=size):
            plate(m, "steel", crane, .03, tint=INK), plate(m, "steel", [(-.1, .04), (.1, .05), (-.16, .46), (-.24, .36)], .03, y=.05, tint="#4b5157")
            rod(m, "steel", (0, .02, 0), (0, .2, 0), .012, 4, end="none", tint=INK)


def woodpile(m, x, y0, y1, high=1.25, deep=.46):
    """Logs for the fire under a slab, their cut ends looking out to -x. 16 triangles a log."""
    box(m, "stone", (x - deep - .08, y0, FLOOR + high + .09), (x, y1 + .1, FLOOR + high + .17), bevel=.01, tint=CHALK), box(m, "block", (x - deep, y1 - .02, FLOOR), (x, y1 + .1, FLOOR + high + .09), bevel=0, hide="tb", tint=CREAM)
    m.quads("stucco", [[(x - deep + .1, y1, FLOOR), (x - deep + .1, y0, FLOOR), (x - deep + .1, y0, FLOOR + high + .09), (x - deep + .1, y1, FLOOR + high + .09)]], tint="#2a2119")
    r = .078
    spots = np.array([(y0 + r + (k + (row % 2) / 2) * 1.92 * r, FLOOR + r + row * 1.66 * r) for row in range(int(high / (1.66 * r))) for k in range(int((y1 - y0 - 2 * r) / (1.92 * r)))])
    spots = spots[m.dice.random(len(spots)) > .02 + .5 * (spots[:, 1] > FLOOR + high - .2)]
    a = np.arange(6) * math.pi / 3 + m.dice.uniform(0, 1, (len(spots), 1))
    size = r * m.dice.uniform(.9, 1.1, (len(spots), 1)) * m.dice.uniform(.9, 1.08, (len(spots), 6))
    face = lambda off: np.stack([np.broadcast_to(x - deep + off, a.shape), spots[:, :1] - size * np.cos(a), spots[:, 1:] + size * np.sin(a)], -1)
    front, back = face(m.dice.uniform(-.05, .05, (len(spots), 1))), face(.12)
    m.quads("dock", np.concatenate([front[:, [0, 1, 2, 3]], front[:, [0, 3, 4, 5]]]), tint=np.repeat(np.tile(m.dice.uniform(.82, 1.1, (len(spots), 1)), (2, 1)), 4, 0) * [[.82, .64, .43]])
    m.quads("dock", np.stack([front, back, np.roll(back, -1, 1), np.roll(front, -1, 1)], 2).reshape(-1, 4, 3), tint="#6b5443")


# the way in, and the yard -----------------------------------------------------------------------------------------------

def chevrons(m, y, drop, long, tint=MUSTARD):
    """Yellow arrows across a ramp that begins at y: here the runway ends. 8 triangles."""
    for far in (.3, .78):
        for s in (-1, 1):
            p = [(0, far - .12), (1.2 * s, far + .34), (1.2 * s, far + .52), (0, far + .06)][::s]
            m.quads("stone", [[(u, y + v, FLOOR - drop * v / long + .006) for u, v in p]], tint=tint)


def yard_door(m, x, w=.86, h=2.1):
    """The kitchen's door in a wall's frame, its step, its lamp. 200 triangles."""
    with m.at(x, 0, FLOOR):
        bars(m, "gloss", [(-.07, 0, 0, h + .07), (w, 0, w + .07, h + .07), (0, h, w, h + .07)], -.05, 0, tint=CHALK)
        panelled(m, 0, w, h, -.02, TANGERINE, [(.12, .9), (1., 2.)])
        bars(m, "steel", [(w - .15, .98, w - .11, 1.12)], -.08, -.02, tint="gold"), blocks(m, "stone", [(-.07, -.34, 0)], [(w + .07, 0, .03)], "klrt", "#b9b2a4")
    lantern(m, x - .22, FLOOR + 2.15)

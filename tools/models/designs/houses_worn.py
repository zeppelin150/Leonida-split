"""Where hands, feet and rain have taken the paint off a house's timber: the feet of its posts, handrails, sills, and the boards along floors and eaves.

All of it is one stuff, "chips", laid a hair before faces that are drawn elsewhere. Below a strength of a half nothing of it shows, so a strip may run along a
whole board and lay its wood bare in two or three places; the calm stretches between them are left out and cost nothing.
"""
import math

import numpy as np

from shop.mesh import unit

CALM, LIFT = .4, .0013                                 # a strength at which the paint is whole, and how far before a face its damage lies


def strip(m, a, b, out, wide, much, lift=LIFT):
    """Lost paint on the face of a board. a and b are the ends of the middle of that face, out the way it looks. much holds how far gone the paint is at stops
    evenly spaced from a to b: one row for the lower edge and one for the upper, of a board whose a is on the left."""
    a, b, out, much = np.asarray(a, float), np.asarray(b, float), unit(np.asarray(out, float)), np.clip(np.asarray(much, float), 0, 1)
    stops = much.shape[1]
    calm = [j for j in range(stops - 1) if much[:, j:j + 2].max() < .5]
    if len(calm) == stops - 1:
        return
    up, far = unit(np.cross(out, b - a)) * wide / 2, np.linspace(0, math.dist(a, b), stops)
    line = np.linspace(a, b, stops) + out * lift
    uv = np.stack(np.broadcast_arrays(far, [[0.], [wide]]), -1) + m.dice.uniform(0, 5, 2)
    m.grid("chips", np.array([line - up, line + up]), np.broadcast_to(out, (2, stops, 3)), uv, calm, fade=much.ravel())


def spots(m, stops, age, share, low=1.1, high=.6):
    """Strengths for strip: bare wood at a share of so many stops, the more of it the older the paint is. low and high are for the two edges: water hangs on
    the lower one."""
    bare = m.dice.random(stops) < share
    return np.where(bare, .5 + .36 * age * m.dice.uniform(.5, 1.1, (2, stops)) * [[low], [high]], CALM)


def board(m, a, b, out, wide, age, share=.35, gap=.8, **edges):
    """A long board that has lost its paint here and there."""
    if age > .12:
        strip(m, a, b, out, wide, spots(m, max(3, round(math.dist(a, b) / gap) + 1), age, share, **edges))


def foot(m, x, y, z, half, age, high=.8, wet=1.):
    """The four sides of a square post that stands at z: bare where the floor keeps it damp, and chipped here and there on its edges further up, where people
    and furniture go past."""
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        at = np.array([x + dx * half, y + dy * half, z])
        much = .5 + .36 * age * m.dice.uniform(.4, 1.15, (2, 5)) * [wet, .55 * wet, 0, .8, .5]
        much[:, 2:] = np.where(m.dice.random((2, 3)) < (0, .4 * age, .3 * age), much[:, 2:], CALM)
        strip(m, at, at + (0, 0, high), (dx, dy, 0), 2 * half - .008, much)


def post(m, x, y, z0, z1, style, w, age):
    """A porch post from z0 to z1 in one of the shared styles. What is round has nothing flat to lay damage on."""
    if age < .12 or style not in ("square", "turned", "chamfer", "boxed"):
        return
    base, out = dict(chamfer=(.12, .02), boxed=(.19, .03)).get(style, (0., 0.))
    if base:                                          # the foot is a block that stands out a little
        for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            at, high = np.array([x + dx * (w / 2 + out), y + dy * (w / 2 + out), z0 + .004]), min(base, .16) - .008
            strip(m, at, at + (0, 0, high), (dx, dy, 0), w + 2 * out - .01, .5 + .4 * age * m.dice.uniform(.3, 1.1, (2, 2)) * (1, .45))
    foot(m, x, y, z0 + base, w / 2, age, .8 if style != "square" else min(1.9, z1 - z0 - .5), .45 if base else 1.)


def handrail(m, a, b, z, age, planks=()):
    """The top of a rail between a and b (x, y), whose upper side is at z: smooth and bare where arms lean on it, chipped along its outer edge, and the bar
    near the floor below it. planks are the heights of a rail's boards, if it has any: a few of them have flaked."""
    if age < .12:
        return
    a, b = np.array([*a, z], float), np.array([*b, z], float)
    way = unit(b - a)
    out, stops = np.array([way[1], -way[0], 0]), max(4, round(math.dist(a, b) / .45) + 1)
    strip(m, a, b, (0, 0, 1), .084, spots(m, stops, age, .25 + .4 * age, 1., .8))
    for drop, side, wide in ((.025, .05, .036), (.85, .0225, .048)):
        strip(m, *(p + out * side - (0, 0, drop) for p in (a, b)), out, wide, spots(m, stops, age, .12 + .3 * age))
    for down in planks:
        if m.chance(.3 + .4 * age):
            strip(m, *(p + out * .012 - (0, 0, down) for p in (a, b)), out, .135, spots(m, stops, age, .2 + .3 * age))


def window(m, w, c, age, legs=True):
    """The sill of a window w wide either way with casings c wide, in the window's own frame, and the feet of those casings if no shutter covers them."""
    if age < .3:
        return
    far = w + c + .034
    strip(m, (-far, -.068, .0035), (far, -.068, .0035), (0, 0, 1), .058, spots(m, 5, age, .3 + .45 * age, 1.1, .7))
    strip(m, (-far, -.1, -.024), (far, -.1, -.024), (0, -1, 0), .05, spots(m, 5, age, .2 + .4 * age, 1.1, .8))
    for s in (-1, 1) if legs else ():
        x = s * (w + c / 2 - .008)
        if m.chance(.35 + .6 * age):
            strip(m, (x, -.036, .004), (x, -.036, m.rnd(.2, .5)), (0, -1, 0), c - .004, .5 + .34 * age * m.dice.uniform(.4, 1.1, (2, 2)) * (1, 0) - (0, .04))


def corner(m, x, y, z0, z1, wide, age):
    """A corner board on a wall's face at y, from z0 to z1: bare at its foot, where it stands in the wet, and chipped further up."""
    much = spots(m, 7, age, .1 + .35 * age, .9, .9)
    much[:, 0], much[:, 1] = .5 + .36 * age * m.dice.uniform(.8, 1.1, 2), .46 + .2 * age * m.dice.uniform(.3, 1., 2)
    strip(m, (x, y, z0), (x, y, z1), (0, -1, 0), wide, much)

"""The governor of wrecks_governor.py, modelled in clay as the Liberator on Sol is (sol_state_sculpt.py): 1.83 m tall, looking to +y, both arms up, a full coat and a wig."""
import math

import numpy as np

from parts.bodies import limb, outside
from shop.kept import kept

from . import sol_state_sculpt as clay
from .sol_state_sculpt import ball, block, chain, cut, join, stick

TORSO = dict(body=limb([(0, 0, .9), (0, 0, 1.0), (0, .012, 1.1), (0, .01, 1.22), (0, -.01, 1.36), (0, -.02, 1.46), (0, -.02, 1.53)], (.155, .168, .172, .176, .182, .15, .07), (.12, .135, .142, .138, .128, .088, .06), up=(0, 1., 0)))
RIGHT, LEFT = ((.17, -.02, 1.455), (.36, .03, 1.665), (.315, .1, 1.93)), ((-.17, -.02, 1.455), (-.395, -.02, 1.6), (-.455, .09, 1.85))
LEGS = (((.095, 0, .93), (.12, .07, .51), (.14, .02, .1)), ((-.095, 0, .93), (-.125, .03, .5), (-.15, -.06, .1)))


def _legs(q):
    """Breeches, stockings, shoes with buckles."""
    d = None
    for hip, knee, ankle in LEGS:
        hip, knee, ankle = map(np.array, (hip, knee, ankle))
        calf = ankle + (knee - ankle) * .66 - (0, .018, 0)
        one = join(.02, chain(q, (hip, (hip + knee) / 2, knee - (0, 0, .03)), (.1, .088, .066), .03), chain(q, (knee, calf, ankle), (.052, .061, .036), .02))
        band = np.maximum(stick(q, knee + (0, 0, .03), knee - (0, 0, .08), .07, .066), np.abs(q[:, 2] - knee[2] + .05) - .014)
        toe = ankle + (.04 * np.sign(ankle[0]), .19, -.07)
        shoe = np.maximum(join(.02, chain(q, (ankle + (0, -.03, -.06), ankle + (0, .08, -.045), toe), (.044, .046, .036), .02)), .012 - q[:, 2])
        buckle = block(q, ankle + (-.03, .075, -.012), ankle + (.03, .115, .012), .006)
        heel = block(q, (ankle[0] - .034, ankle[1] - .07, 0), (ankle[0] + .034, ankle[1], .035), .006)
        one = join(.003, one, band, shoe, buckle, heel)
        d = one if d is None else join(.02, d, one)
    return d


def _skirts(q):
    """A full coat to the knee, stiff with buckram, lifted by the water that took him."""
    t = np.clip((1.05 - q[:, 2]) / .5, 0, 1.15)
    x, y = q[:, 0] - .03 * t * t, q[:, 1] + .02 + .06 * t ** 1.4
    a = np.arctan2(y, x)
    wave = np.cos(8 * a + 2 * np.sin(2.1 * a) + 1.2 * t) + .4 * np.cos(13 * a - 2 * t + 1)
    rx, ry = .18 + .17 * t ** .9, .145 + .15 * t ** .9
    far = (np.hypot(x / rx, y / ry) - 1) * np.minimum(rx, ry) * 1.05 - .024 * t ** .8 * wave
    return np.maximum(np.maximum(np.abs(far) - .012, (.55 + .03 * np.cos(3 * a) - q[:, 2]) * .8), q[:, 2] - 1.07)


def _sleeve(q, arm):
    """Creased at the elbow, with a wide turned-back cuff and lace coming out of it."""
    a, b, c = map(np.array, arm)
    near = np.exp(-(np.linalg.norm(q - b, axis=1) / .11) ** 2)
    crease = .007 * np.sin(q @ (c - a) / np.linalg.norm(c - a) * 80 + 8 * q[:, 1]) * near
    way = (c - b) / np.linalg.norm(c - b)
    low = c - way * .15
    cuff = np.maximum(stick(q, low, c, .066, .086), np.maximum((q - c) @ way + .015, -((q - c) @ way) - .14))
    r = np.linalg.norm(q - c - ((q - c) @ way)[:, None] * way, axis=1)
    turn = np.arctan2(*(q - c)[:, :2].T)
    lace = np.maximum(np.abs(r - .05 - .35 * np.clip((q - c) @ way + .03, 0, 1) - .007 * np.cos(9 * turn)) - .006, np.abs((q - c) @ way - .01) - .04)
    return join(.003, chain(q, (a, (a + b) / 2, b, c - way * .05), (.08, .07, .062, .048), .02) + crease, cuff, lace)


def _coat(q):
    body = outside(TORSO, .01, None)(q)
    gap = np.where(q[:, 1] > -.03, np.abs(q[:, 0]) - np.interp(q[:, 2], (.5, .9, 1.1, 1.3, 1.5), (.2, .13, .085, .06, .05)), 9.)
    edge = .012 * np.clip(1 - np.abs(gap - .022) / .022, 0, 1) ** .5 * (q[:, 1] > 0)          # a braided border
    coat = join(.02, join(.04, np.maximum(body - .02 - edge, 1.02 - q[:, 2]), _sleeve(q, RIGHT), _sleeve(q, LEFT)), _skirts(q) - edge * .8)
    a = np.abs(q * (1, 0, 0)) + q * (0, 1, 1)
    frogs = [chain(a, ((.1, .165 - .012 * k, 1.07 + .075 * k), (.15, .12 - .01 * k, 1.075 + .075 * k)), (.011, .008)) for k in range(5)]
    boards = join(.004, ball(a, (.185, -.02, 1.53), (.06, .05, .022)), *[stick(a, (.185 + .055 * math.cos(s), -.02 + .05 * math.sin(s), 1.525), (.185 + .075 * math.cos(s), -.02 + .07 * math.sin(s), 1.47), .009, .007) for s in np.linspace(-1.9, 1.9, 9)])
    sash = np.maximum(np.maximum(body - .034, np.abs((q - (0, 0, 1.25)) @ (.72, 0, .69)) - .05), .95 - q[:, 2])
    return join(.003, np.maximum(coat, -gap), *frogs, boards, sash + .003 * np.sin(120 * (q @ (.72, 0, .69))))


def _vest(q):
    body = outside(TORSO, .01, None)(q)
    cloth = np.maximum(body - .009, .87 + .5 * np.abs(np.abs(q[:, 0]) - .05) - q[:, 2])
    fall = join(.006, *[ball(q, (.006 * (-1) ** k, .1 + .012 * k, 1.5 - .038 * k), (.03 + .006 * k, .018, .024)) for k in range(4)])
    studs = [ball(q, (0, .158 - .05 * max(0, z - 1.2), z), .0095) for z in np.arange(.96, 1.36, .06)]
    return join(.004, np.maximum(cloth, q[:, 2] - 1.5), fall + .003 * np.sin(170 * q[:, 0]), stick(q, (0, -.03, 1.47), (0, -.02, 1.57), .066, .06), *studs)


def _head(q):
    """A full wig, three rolls over each ear, a tail with a bow, and a mouth open to give an order."""
    a = np.abs(q * (1, 0, 0)) + q * (0, 1, 1)
    d = cut(clay.face(q), ball(q, (0, .098, -.066), (.02, .03, .017)), .006)
    d = join(.008, d, ball(q, (0, .03, -.13), (.05, .05, .03)))          # he ate well
    hair = np.maximum(ball(q, (0, -.02, .036), (.085, .1, .096)), .03 - q[:, 2] - .9 * np.clip(.02 - q[:, 1], 0, .1)) + .0035 * np.sin(95 * q[:, 1] + 30 * q[:, 2])
    rolls = [stick(a, (.088, -.035, z), (.094, .035, z - .006), .021) + .0015 * np.sin(200 * q[:, 1]) for z in (.026, -.018, -.06)]
    tail = chain(q, ((0, -.11, 0), (0, -.135, -.08), (0, -.125, -.2)), (.03, .026, .012))
    bow = join(.004, *[ball(q, (s * .035, -.145, -.05), (.036, .012, .02)) for s in (-1, 1)])
    return join(.004, d, hair, *rolls, tail, bow)


def _hand(q, arm, curl, spread):
    c, b = np.array(arm[2]), np.array(arm[1])
    return clay.hand(clay.turned(q, c + (c - b) * .1, c - b + (0, .03, .1), (0, -1., .2)), curl, spread)


def _right(q):
    return _hand(q, RIGHT, (.0, .05, .12, .2), 1.3)


def _left(q):
    return _hand(q, LEFT, (.25, .1, .1, .22), 1.5)


PIECES = dict(legs=(_legs, (-.3, -.25, -.018), (.32, .36, 1.05), .009, 1700), coat=(_coat, (-.62, -.5, .48), (.56, .46, 1.98), .009, 5200), vest=(_vest, (-.24, -.16, .84), (.24, .24, 1.62), .007, 1300),
              head=(_head, (-.15, -.19, -.25), (.15, .15, .17), .0042, 2800), right=(_right, (.12, -.1, 1.86), (.52, .3, 2.26), .004, 1000), left=(_left, (-.68, -.1, 1.78), (-.26, .34, 2.2), .004, 1000))


def _made(name):
    far, low, high, step, count = PIECES[name]
    return clay.skin(far, low, high, step, count, clay.bronze)


def shape(name):
    """One of his pieces: points, normals, colours, triangles."""
    return kept(_made, name)

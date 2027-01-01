"""Justice, in soft stone, on the gable of the Law Courts: blindfolded, her sword lowered, one pan of her scales. The other fell into a lawyer's car in 1998, and a
beer crate has been wired up to the beam in its place, so that it hangs level.
"""
import numpy as np

from parts import wear
from parts.bodies import soft
from shop.kept import kept
from shop.solids import beam, box, lathe, tube

from . import sol_state_sculpt as clay
from .sol_state_sculpt import ball, chain, cut, flip, join, stick

UP, DOWN = ((.15, 0, 1.42), (.34, .04, 1.52), (.36, .16, 1.78)), ((-.15, 0, 1.41), (-.25, -.03, 1.13), (-.2, .19, 1.0))
METAL = "#8b8a5c"


def _robe(q):
    """A long dress belted high, its folds falling from the belt to the ground over one bent knee, and a shawl across it."""
    z, a = q[:, 2], np.arctan2(q[:, 1], q[:, 0])
    wide = np.interp(z, (0, .12, .5, .9, 1.13, 1.18, 1.32, 1.42, 1.5), (.285, .255, .215, .185, .128, .13, .165, .17, .08))
    deep = np.interp(z, (0, .12, .5, .9, 1.13, 1.18, 1.32, 1.42, 1.5), (.245, .215, .18, .15, .105, .11, .14, .11, .07))
    fall = soft(1.14 - z, 0, .9)
    fold = np.abs(np.sin(5.5 * a + .9 * np.sin(3 * a) + .6 * z)) ** .7 + .4 * np.sin(17 * a + 3 * z)
    far = (np.hypot(q[:, 0] / wide, q[:, 1] / deep) - 1) * np.minimum(wide, deep) * .9 + .034 * fall * (.55 - fold) + .006 * np.sin(13 * a + 20 * z) * (z > 1.2)
    far = np.maximum(np.maximum(far, -z), z - 1.5)
    knee = chain(q, ((.09, .03, .95), (.11, .15, .56), (.1, .07, .1)), (.09, .08, .05)) + .008 * np.sin(60 * q[:, 0] + 20 * z)
    bust = [ball(q, (s * .072, .085, 1.3), (.07, .06, .07)) for s in (-1, 1)]
    belt = np.abs(np.hypot(q[:, 0] / .134, q[:, 1] / .111) - 1) * .11 + np.abs(z - 1.155) * .6 - .014
    shawl = chain(q, ((-.17, -.02, 1.44), (-.06, .15, 1.32), (.09, .165, 1.08), (.2, .05, .9), (.17, -.16, .82)), (.045, .045, .05, .055, .04)) + .007 * np.sin(95 * (q[:, 0] * .6 + z))
    return join(.012, join(.05, far, knee, *bust), belt, shawl, *[_sleeve(q, arm) for arm in (UP, DOWN)], *[ball(flip(q, s), (.1, .24, .025), (.045, .09, .035)) for s in (1, -1)])


def _sleeve(q, arm):
    a, b, _ = map(np.array, arm)
    return chain(q, (a, (a + b) / 2, b), (.066, .068, .062), .02) + .006 * np.sin(70 * q[:, 2] + 50 * q[:, 0])


def _arms(q):
    d = []
    for (_, b, c), up in ((UP, (1, 0, .2)), (DOWN, (-1, 0, .4))):
        b, c = np.array(b), np.array(c)
        d.append(join(.01, stick(q, b, c, .043, .028), clay.hand(clay.turned(q, c + (c - b) * .06, c - b, up), (.75, .8, .8, .85), 0, .9)))
    return join(.004, *d)


def _head(q):
    """A quiet face with a band over its eyes, its ends knotted behind, hair parted and rolled up."""
    d = clay.face(q * (1.06, 1.04, 1.03)) / 1.06
    hair = np.maximum(ball(q, (0, -.02, .035), (.083, .096, .09)), .052 - q[:, 2] - 1.1 * np.clip(.045 - q[:, 1], 0, .13)) + .003 * np.sin(160 * np.abs(q[:, 0]) + 50 * q[:, 2])
    band = np.maximum(cut(ball(q, (0, .0, .004), (.083, .104, .11)), ball(q, (0, 0, .004), (.06, .08, .1))), np.abs(q[:, 2] - .008) - .019)
    return join(.004, d, hair, band, ball(q, (0, -.115, .03), (.046, .04, .042)), chain(q, ((.01, -.1, .0), (.03, -.125, -.06), (.02, -.12, -.12)), (.014, .014, .01)))


PIECES = dict(robe=(_robe, (-.42, -.36, -.03), (.44, .4, 1.62), .0105, 2200), arms=(_arms, (-.34, -.1, .9), (.46, .36, 1.95), .007, 700), head=(_head, (-.13, -.18, -.16), (.13, .15, .16), .0052, 1100))


def _made(name, cast):
    return clay.skin(*PIECES[name], clay.limestone)


def justice(m):
    """She stands at the origin, looks to +y, and is 1.8 m tall. 5,000 triangles with what she holds."""
    for name in PIECES:
        with m.at(0, .0, 1.645, turn=9, tip=5) if name == "head" else m.at():
            clay.put(m, "stone", kept(_made, name, clay.CAST))
    _scales(m), _sword(m)
    for x, y, z, w in ((0., -.02, 1.775, .09), (.17, -.0, 1.5, .1)):
        wear.splat(m, x, y, z, w, w, much=1.)


def _scales(m):
    """The beam, the pan that is left, and the crate."""
    top = np.array((.37, .2, 1.84))
    a, b = top + (-.05, .33, .035), top + (.05, -.33, -.035)
    beam(m, "brass", a, b, .016, .03, None, .004, 9., tint=METAL), tube(m, "brass", [top + (0, 0, -.1), top + (0, 0, .07)], .012, 6, tint=METAL)
    for end in (a, b):
        for x, y in ((.1, 0), (-.05, .085), (-.05, -.085)):
            tube(m, "iron", [end, end + (x, y, -.38)], .003, 3, end="none", tint="#4a4538")
    lathe(m, "brass", [(0, 0), (.07, .012), (.115, .045), (.11, .045), (0, .01)], *(a - (0, 0, .42)), 12, limit=30, tint=METAL)
    with m.at(*(b - (0, 0, .47)), turn=14, tip=5):
        _crate(m)


def _crate(m):
    for lo, hi in (((-.13, -.1, 0), (.13, .1, .015)), ((-.13, -.1, 0), (-.118, .1, .12)), ((.118, -.1, 0), (.13, .1, .12)), ((-.118, -.1, .0), (.118, -.09, .12)), ((-.118, .09, 0), (.118, .1, .12))):
        box(m, "plastic", lo, hi, 0, tint="#c9473c")


def _sword(m):
    """Point down, resting on the slab before her feet."""
    grip = np.array((-.17, .27, 1.02))
    foot = np.array((-.2, .33, .02))
    way = (foot - grip) / np.linalg.norm(foot - grip)
    beam(m, "brass", grip, foot, .012, .05, (1, 0, 0), 0, 9., taper=.5, tint="#8f9478"), beam(m, "brass", grip + (-.12, 0, 0), grip + (.12, 0, 0), .022, .03, None, .005, 9., tint=METAL)
    tube(m, "brass", [grip, grip - way * .17], .015, 6, tint="#5d4a34"), lathe(m, "brass", [(0, -.03), (.028, 0), (0, .03)], *(grip - way * .19), 8, tint=METAL)


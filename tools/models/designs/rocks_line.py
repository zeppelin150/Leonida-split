"""The line that cave divers have laid from El Ojo to the back door, with its arrows, and the sign that tells everybody else to turn round."""
import numpy as np

from parts import signs
from shop.mesh import unit
from shop.solids import box, rod, tube


def _down(hole, x, y, z, way):
    """The height at which the floor (-1) or the roof (1) of the cave begins over a spot."""
    zs = z + way * np.arange(0, 16, .1)
    return zs[(hole.rock(np.stack([np.full_like(zs, x), np.full_like(zs, y), zs], -1)) < 0).argmax()]


def guide_line(m, hole, way):
    """White cord from weight to weight along the cave's floor, an arrow every thirty metres that points to the nearer way out."""
    spots = []
    for a in way[3:-6:2]:
        x, y = a[0] - .35 * a[3], a[1]
        floor = _down(hole, x, y, a[2], -1)
        spots.append(np.array((x, y, floor)))
        rod(m, "zinc", (x, y, floor - .1), (x, y, floor + .22), .09, 8)
        rod(m, "plastic", (x, y, floor + .2), (x, y, floor + .95), .02, 5, tint="white")
    tops = [p + (0, 0, .9) for p in spots]
    for a, b in zip(tops, tops[1:]):
        tube(m, "plastic", [a + (b - a) * t - np.array((0, 0, .5 * t * (1 - t))) for t in np.linspace(0, 1, 5)], .008, 3, tint="#f2efe2", end="none")
    for k in range(3, len(tops) - 1, 4):
        a, b = tops[k], tops[k + 1]
        _arrow(m, (a + b) / 2 - np.array((0, 0, .12)), unit(a - b) if k < len(tops) / 2 else unit(b - a))
    _turn_back(m, hole, way[5])


def _arrow(m, at, to):
    """A plastic arrow clipped on the line."""
    up = np.array((0, 0, 1.))
    net = np.array([at - to * .09 + up * .07, at + to * .13, at - to * .09 - up * .07])
    m.both("plastic", np.array([[net[0], net[2]], [net[1], net[1]]]), tint="orange")


def _turn_back(m, hole, a):
    """The plate at the last place from which daylight can be seen."""
    x, y = a[0] + .3 * a[3], a[1]
    floor = _down(hole, x, y, a[2], -1)
    for s in (-.3, .3):
        rod(m, "zinc", (x + s, y, floor - .3), (x + s, y, floor + 1.75), .022, 6)
    box(m, "zinc", (x - .46, y - .005, floor + .75), (x + .46, y + .012, floor + 1.72), bevel=0)
    with m.at(x, y - .012, floor + 1.23):
        signs.lettered(m, (("ALTO", "block", "white", 0, .3, .7, .26), ("SIN LINEA NO HAY", "block", "white", 0, .03, .8, .1), ("REGRESO", "block", "white", 0, -.13, .7, .13),
                           ("10 BUZOS NO VOLVIERON", "block", "yellow", 0, -.34, .8, .07)), .92, .95, tint="#a5301f", rim="white", age=.3)

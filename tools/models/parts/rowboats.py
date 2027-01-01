"""A dinghy for two, on a beach, in the grass or behind a yacht: 360 triangles, and 75 more with the oars in her."""
import numpy as np

from shop.letters import flat, lay, moved
from shop.mesh import net_cells, net_normals, unit
from shop.solids import beam, box, rod, tube

from .dice import aside, shaped

STEMS = np.array([0, .22, .45, .68, .87, 1.])                                                  # where a dinghy's frames are from her stern to her bow,
HALF, DEEP = np.array([.43, .485, .5, .42, .23, .02]), np.array([.4, .42, .42, .41, .38, .3])   # half her width there, as a share, and how deep she is
BILGE = np.array([(1, 0), (.9, .55), (.62, .9), (0, 1), (-.62, .9), (-.9, .55), (-1, 0)])      # and the line from rail to rail


def dinghy(m, x=0., y=0., z=0., turn=0., long=2.7, wide=1.25, paint="white", bottom="oxblood", inside="sky", over=False, oars=True, name=None, ink="navy", age=.6):
    """A small rowing boat, her bow to +y: on a beach, in the grass, behind a yacht. 360 triangles, oars laid in her 75 more, a name on her stern 20 a letter.
    over turns her keel up on four blocks until the weather is better (the oars are not with her then)."""
    rail = (.42 + .19 * (STEMS - .42) ** 2) * long / 2.7
    net = np.array([[(b * wide * u, (s - .5) * long, h - d * long / 2.7 * v) for u, v in BILGE] for s, b, d, h in zip(STEMS, HALF, DEEP, rail)])
    with m.at(x, y, z, turn):
        for s in (-1, 1) if over else ():
            for v in (-.29, .25):
                a = s * (.5 - .08 * (v > 0)) * wide - s * .07
                box(m, "cinder", (a - .1, v * long - .2, 0), (a + .1, v * long + .2, .2), 0, hide="b", tint="silver")
        with m.at(0, 0, .22 + .43 * long / 2.7 if over else .035, lean=180 * over):
            _hull(m, net, paint, bottom, inside, age)
            _fitted(m, net, rail, long, wide, bottom, oars and not over)
            if name:
                flat(m, "smooth", [(ink, moved(lay(name, "slab", fit=(wide * .6, .1), fine=.08), 0, rail[0] - .15 * long / 2.7))], -long / 2 - .003)


def _hull(m, net, paint, bottom, inside, age):
    """Her two skins, paint worn thin on the outer one, and a stern of thick board."""
    n = net_normals(net)
    for cols, tint in ((slice(0, 3), paint), (slice(2, 5), bottom), (slice(4, 7), paint)):
        skin = net[:, cols]
        m.grid("paint", skin, tint=tint)
        if age > .1:
            fade = np.clip(age * (.5 + .8 * m.dice.random(skin.shape[:2])) * (1 if cols.start == 2 else .8), 0, 1)
            m.grid("chips", skin + n[:, cols] * .0016, fade=fade.ravel(), tint="#c9b99c")
    within = net - n * .018
    m.put("paint", within, net_cells(net)[:, ::-1], -n, tint=inside)                            # cut along the same lines as the outer one, or they poke through each other
    for end, out, tint in ((net[0], 1, paint), (within[0] + (0, .015, 0), -1, inside)):
        fan = np.array([(0, k + 1, k) for k in range(1, len(end) - 1)])
        m.put("paint", end, fan[:, ::out], uv=end[:, ::2], tint=tint)


def _breadth(net, y, z):
    """How far her skin is from her middle at y, z."""
    return np.interp(y, net[:, 0, 1], [np.interp(z, rib[3::-1, 2], rib[3::-1, 0]) for rib in net])


def _fitted(m, net, rail, long, wide, bottom, oars):
    """Rails, keel and stem, two thwarts, the oars laid over them."""
    line = np.concatenate([net[::-1, 0] - (.008, 0, 0), net[:, -1] + (.008, 0, 0)]) + (0, 0, .004)
    tube(m, "gloss", line + (0, .006, 0), .024, 4, tint=bottom)
    tube(m, "gloss", net[:, 3] - (0, 0, .012), .022, 4, tint=bottom)
    beam(m, "gloss", net[-1, 3] - (0, 0, .03), net[-1, 0] * (0, 1, 1) + (0, .01, .035), .045, .05, up=(0, 1, 0), bevel=0, tint=bottom)
    for k in (1, 3):
        half, y, top = HALF[k] * wide * .93, (STEMS[k] - .5) * long, rail[k] - .11
        fit = lambda p: np.array([(np.sign(a) * (_breadth(net, b, c) - .009), b, c) for a, b, c in p])          # its ends are cut along her sides and stop between the two skins
        shaped(m, fit, box, "bare", (-half, y - .11, top - .02), (half, y + .11, top), 0, tint="tan")
    for s in (-1, 1) if oars else ():
        a, b = np.array((s * .16, -.44 * long, rail[1] - .09)), np.array((s * .2, .36 * long, rail[3] - .085))
        with aside(m):
            rod(m, "varnish", b - unit(b - a) * .1, b + unit(b - a) * .004, .0215, 5)          # the grip, closed at its end
        rod(m, "varnish", a, b, .02, 5, end="none"), box(m, "varnish", (a[0] - .065, a[1] - .03, a[2] - .008), (a[0] + .065, a[1] + .42, a[2] + .008), 0)

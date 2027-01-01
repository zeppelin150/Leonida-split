"""How things stand on a roof: how high each covering is, what keeps the rain out round their feet, and what it washes down from them. For rooftop.py, chimneys.py
and things of your own. As everywhere there, a thing stands upright at 0, 0, 0 and the roof falls away to +y at slope degrees; on is its covering."""
import math

import numpy as np

from pictures.tiles import bit
from shop import stuffs
from shop.outline import circle
from shop.solids import box

from .clay import MORTAR
from .sheets import LEAD
from .walls import aside
from .wear import stain

stuffs.add("atlas_roof", "roof_bits", 1., gain=1., dirt=.5, alpha="MASK", two=True)

# How far each covering stands up from the roof it lies on.
HIGH = dict(seam=.036, crimp=.016, corrugated=.032, patched=.036, claytile=.108, shingle=.016, shake=.036, thatch=.12, tar=.006, coated=.006,
            copper=.036, tin=.016, paleshingle=.016, milky=.032, membrane=.006, paletile=.108, stepped=.045)
# Where a stain lies: on the sheets, not over their seams.
LIES = {**HIGH, "seam": .0105, "crimp": .0105, "shingle": .015, "shake": .03, "tar": .0105, "coated": .0105, "copper": .0105, "tin": .015, "paleshingle": .015, "membrane": .0105}
EVEN = ("seam", "crimp", "shingle", "shake", "tar", "coated", "copper", "tin", "paleshingle", "membrane", "stepped")          # which of them are even enough to show one


def stick(m, name, q, **look):
    """One thing from the picture atlas_roof on a four-cornered face, whose corners run from its bottom left round to its top left."""
    a, b, c, d = bit(name)
    m.quads("atlas_roof", [q], [(a, b), (c, b), (c, d), (a, d)], **look)


def sides(m, w, d, z=0.):
    """The four sides of a block in turn. Inside each, x runs along it, z up, and outside is -y. Gives how long it is."""
    c = [(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)]
    for k in range(4):
        with m.along(c[k], c[(k + 1) % 4], z):
            yield (w, d)[k % 2]


def disc(m, r, z, seg=10, stuff="dark", tint=(.11, .11, .11), down=False):
    """A flat round thing facing up, such as the dark inside of a pipe, or down, such as the bottom of a tank."""
    s = -1 if down else 1
    m.put(stuff, [(*p, z) for p in circle(r, seg)], [(0, k, k + 1)[::s] for k in range(1, seg - 1)], np.repeat([[0, 0, float(s)]], seg, 0), None, tint=tint)


def seal(m, w, d, slope, on, closed=False):
    """What keeps the rain out round a thing's foot: a plate of lead, a collar of mortar on clay, nothing on leaf. closed: also from below, for what may stand
    at an edge or on a ridge."""
    h = HIGH.get(on, .02)
    with m.at(tip=-slope):
        if on in ("claytile", "paletile"):
            a, r, k = np.linspace(0, 2 * np.pi, 11)[:, None], np.resize(m.dice.uniform(.9, 1.1, 10), (11, 1)), math.tan(math.radians(slope))
            rings = ((.68, h * .3), (.56, h + .03), (.36, h + .085), (.05, h + .1))          # each round the thing itself, which stands upright and not square to the roof
            m.grid("cement", [np.concatenate([np.cos(a) * r * w * far, np.sin(a) * r * d * far - z * k, np.full_like(a, z)], 1) for far, z in rings], None, tint=MORTAR)
        elif on != "thatch":
            box(m, "seam", (-w / 2, -d / 2, .001), (w / 2, d * .7, h + .005), bevel=.002, hide="" if closed else "b", tint=LEAD)


def boot(m, r, slope=0., on="seam", seg=9):
    """The rubber collar round a pipe of radius r that stands upright in a slope: its foot lies on the roof, its top closes round the pipe. 54 triangles."""
    k, lift, a = math.tan(math.radians(slope)), HIGH.get(on, .02) / math.cos(math.radians(slope)), np.linspace(0, 2 * np.pi, seg + 1)
    rings = ((2.3, -.01, 1.), (2.1, .02, 1.), (1.15, .085, .4), (1.02, .1, 0.))          # how far out, how high, and how much it follows the slope there
    net = [np.c_[np.cos(a) * r * far, np.sin(a) * r * far, lift + z - np.sin(a) * r * far * k * lies] for far, z, lies in rings]
    m.grid("rubber", net, None, np.array([np.c_[a * r * 2, np.full(seg + 1, z)] for _, z, _ in rings]) + m.slide(), tint=(.5, .5, .5))


def streak(m, slope=0., on="seam", kind="drip", w=.3, h=1.1, strength=.6, fall=9.):
    """What the rain has carried down the roof from here, where the covering is even enough to show it. fall: how far it is to the edge."""
    if on in EVEN and (h := min(h, fall)) > .2:
        with m.at(tip=-slope), m.at(0, 0, LIES[on], turn=180):
            if on in EVEN[:6]:
                return stain(m, kind, 0, -h / 2, w, h, strength, flat=True)
            with aside(m):
                stain(m, kind, 0, -h / 2, w, h, strength, flat=True)

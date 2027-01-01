"""What lies on a roof, flat: mends, what the gulls leave, and standing water. rooftop.py knows all of it by the same names; spread() strews it, stand() puts one piece
where you want it. Everything here is drawn about 0, 0, 0 on a roof that falls away to +y at slope degrees; on is its covering."""
import math
from contextlib import nullcontext

import numpy as np

from shop.solids import box

from .names import Names
from .rooftop_foot import HIGH, LIES, stick
from .walls import aside
from .wear import stain


def patch(m, kind="metal", w=.8, h=.6, slope=0., on="seam", tint=None):
    """A mend in a roof that falls to +y at slope degrees. kind: metal (a new sheet screwed down), tar (a smear of black), shingle (a few new ones), skin (a
    piece welded onto a membrane). Up to 64 triangles. On a roof with seams that is drawn already, metal is new sheets that lie in their places between the
    seams, as many as w covers: 50 each."""
    z, way = HIGH.get(on, .02) + .003, m.rnd(-4, 4)
    with m.at(tip=-slope):
        bays = _bays(m, w, h, on) if kind == "metal" else []
        if bays:
            return _between(m, h, bays, tint)
        with m.at(0, 0, z, turn=way):
            return PATCHES[kind](m, w, h, z, tint)


def _bays(m, w, h, on):
    """Between which seams a mend of w by h about 0, 0 belongs, as (from, to) in x. They are looked for in what is drawn there already."""
    if "seam" not in m.piles or on not in ("seam", "copper", "crimp"):
        return []
    p = (m.piles["seam"].whole()[0] - m.moved) @ np.linalg.inv(m.turned).T
    lines = next(filter(len, (_ribs(p, w, h, high) for high in RIBS)), [])
    found = sorted(((a + .006, b - .006) for (_, a), (b, _) in zip(lines, lines[1:]) if b - a > .15), key=lambda bay: abs(sum(bay)))
    return sorted(found[:max(1, round(w / (found[0][1] - found[0][0]) - .2))]) if found else []


def _ribs(p, w, h, high):
    """The seams among the corners p, each as (from, to) in x: lines of corners that stand so high above the roof and run past both ends of the mend."""
    p = p[(np.abs(p[:, 2] - high) < .004) & (np.abs(p[:, 0]) < w / 2 + 1.)]
    p = p[p[:, 0].argsort()]
    lines = np.split(p, np.flatnonzero(np.diff(p[:, 0]) > .03) + 1)
    return [(q[0, 0], q[-1, 0]) for q in lines if len(q) and q[:, 1].min() < -h / 2 and q[:, 1].max() > h / 2]


def _between(m, h, bays, tint):
    """New sheets in the roof's own bays, each screwed down at its head and at its foot."""
    for k, (a, b) in enumerate(bays):
        with aside(m) if k else nullcontext():          # throws the dice once, as the one big sheet does
            box(m, "seam", (a, -h / 2, -.004), (b, h / 2, .0115), bevel=.002, cut=9., hide="b", tint=tint or "#a6a9aa")          # any thicker, and a corner of the old sheet under it spreads its dark up and down the whole bay
        x, y = np.meshgrid((a + .05, b - .05), (-h / 2 + .04, h / 2 - .04))
        m.quads("iron", np.stack([x, y, 0 * x + .016], -1).reshape(-1, 1, 3) + .011 * np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]), tint="rust")


def _sheet(m, w, h, z, tint):
    box(m, "seam", (-w / 2, -h / 2, -z), (w / 2, h / 2, .003), bevel=.002, hide="b", tint=tint or "#a6a9aa")
    x, y = np.meshgrid(np.linspace(-w * .44, w * .44, max(2, round(w / .25))), (-h * .44, h * .44))
    m.quads("iron", np.stack([x, y, 0 * x + .0065], -1).reshape(-1, 1, 3) + .011 * np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]), tint="rust")


def _smear(m, w, h, z, tint):
    rim = _rim(m, w, h)
    m.grid("tar", [np.c_[rim * s, np.full(17, t)] for s, t in ((1, -.002), (.94, .007), (0, .01))], None, tint=(.55, .55, .55))


def _shingles(m, w, h, z, tint):
    q = [[(x, y, .004), (x + .29, y, .004), (x + .29, y + .135, .004), (x, y + .135, .004)] for y in np.arange(-h / 2, h / 2 - .1, .145) for x in np.arange(-w / 2, w / 2 - .2, .3) if m.chance(.7)]
    m.quads("asphalt", q, tint=tint or "#8d8f92", vary=.1)


def _skin(m, w, h, z, tint):
    p = np.array([(1, -.88), (1, .88), (.88, 1), (-.88, 1), (-1, .88), (-1, -.88), (-.88, -1), (.88, -1)]) * (w / 2, h / 2)
    m.put("membrane", np.c_[p, np.full(8, .003)], [(0, k, k + 1) for k in range(1, 7)], np.repeat([[0, 0, 1.]], 8, 0), None, tint=tint or "#dcdad2")


PATCHES = Names("mends", dict(metal=_sheet, tar=_smear, shingle=_shingles, skin=_skin))
RIBS = (.032, .024, .013)          # how high seams stand: folded ones, those of Style(plain=True), and the ridges of crimp


def _rim(m, w, d):
    """The edge of a smear or a puddle about w by d: a wobbly ring, its first point again at its end."""
    a = np.append(np.arange(16), 0) * np.pi / 8
    r = .44 + .07 * np.cos(a * 2 + m.rnd(0, 6)) + .044 * np.cos(a * 3 + m.rnd(0, 6)) + .022 * np.cos(a * 5 + m.rnd(0, 6))
    return np.stack([np.cos(a) * r * w, np.sin(a) * r * d], -1)


def mess(m, w=1.4, d=1., slope=0., on="seam", much=1.):
    """What gulls leave where they like to sit: splashes over w by d, none on top of another, on a roof that falls to +y at slope degrees. 2 triangles each."""
    put, half = [], np.array([w, d]) / 2
    with m.at(tip=-slope):
        for _ in range(round(20 * much * w * d) + 1):
            size = m.rnd(.05, .13) + m.rnd(0, .1) * m.chance(.25)
            x, y = np.clip(m.dice.normal(0, .5, 2) * half, size - half, half - size)
            if all(math.hypot(x - u, y - v) > .62 * (size + s) for u, v, s in put):
                put.append((x, y, size))
                with m.at(x, y, LIES.get(on, .006), turn=180 + m.rnd(-14, 14) + 90 * (slope < 3) * int(m.rnd(0, 4))):
                    stick(m, f"mess{int(m.rnd(0, 5.99))}", [(-size, -size * .84, 0), (size, -size * .84, 0), (size, size * .84, 0), (-size, size * .84, 0)])


def puddle(m, x=0., y=0., z=0., w=1.2, d=.8, wet=True):
    """Standing water on a flat roof or a yard, and the ring of silt it leaves when it dries. 20 triangles."""
    stain(m, "mud", x, y, w * 1.5, d * 1.5, .8, z, flat=True)
    p = np.c_[np.r_[_rim(m, w, d), [(0, 0)]] + (x, y), np.full(18, z + .009)]
    if wet:
        m.put("water", p, [(17, k, k + 1) for k in range(16)], np.repeat([[0, 0, 1.]], 18, 0), None, tint="#3c4038", fade=np.r_[np.full(17, .35), .72])

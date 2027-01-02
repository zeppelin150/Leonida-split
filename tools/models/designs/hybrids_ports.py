"""The windows in the sides of a hybrid cruiser that light the owner's cabin: a hole through her skin, glass that is dark from outside and clear from inside, and the cabin's lining
round it. On the 42 it is the forward end of the black wedge under her rail, on the 56 the slanted pane below that."""
import numpy as np

from parts import hulls, marine
from shop.outline import wound

from .hybrids_house import DARK, OUTER
from .hybrids_plan import CREAM, WHITE
from .yachts_inside import INNER

GAP = .085                                       # from her side to the lining


def wedge(h, p):
    """The black wedge under her rail: its lower and its upper edge, lines of (y, z) from aft to bow."""
    a, b = ((p.loa / 2 - share * p.loa) for share in ((.33, .17) if p.fly else (.41, .20)))
    under = lambda y, drop: h.rail(y)[1] - drop
    return [(a, under(a, .2)), (a + .25, under(a, .44)), (b - .5, under(b, .46)), (b, under(b, .22))], [(a, under(a, .2)), (b, under(b, .22))]


def part(h, p, a, b):
    """The wedge between two places along her."""
    def piece(line):
        y, z = np.transpose(line)
        at = np.unique(np.r_[a, y[(y > a) & (y < b)], b])
        return [*zip(at, np.interp(at, y, z))]
    return tuple(piece(line) for line in wedge(h, p))


def view(h, p):
    """The lower and the upper edge of the window one sees out of."""
    if p.fly:
        return [(4.5, 1.46), (4.6, 1.15), (6.33, 1.22), (6.5, 1.5)], [(4.5, 1.46), (6.5, 1.5)]
    return part(h, p, p.bulk + .25, wedge(h, p)[1][1][0])


def outline(edges):
    """Both edges as one outline."""
    low, top = edges
    q = np.array([*low, *top[::-1]], float)
    return q[np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-6]


def knuckle(m, h, p):
    """The fine moulding half way up her sides. It stops short of a window that lies in its way."""
    way = hulls.loop(h, .5 * h.free)
    tip = int(np.argmax(way[:, 1]))
    way, line = way[1:2 * tip], outline(view(h, p))
    a, b = line[:, 0].min() - .1, line[:, 0].max() + .1
    shape = [(-.01, -.0175), (.0096, -.0175), (.016, -.0035), (.016, .007), (.008, .0175), (-.01, .0175)]
    half = way[:tip]
    at = lambda v: np.array([np.interp(v, half[:, 1], half[:, k]) for k in range(3)])
    if at(a)[2] < line[:, 1].min():
        return marine.trim(m, "gelcoat", shape, way, solid=False, tint=p.paint)
    port, fore = np.array([-1, 1, 1]), way[way[:, 1] > b]
    aft = np.array([*half[half[:, 1] < a], at(a)])
    for q in (aft, np.array([at(b), *fore, at(b) * port]), aft[::-1] * port):
        marine.trim(m, "gelcoat", shape, q, solid=False, tint=p.paint)


def side(h, y, z, gap=GAP):
    """How far from the middle the lining of her side stands."""
    return np.maximum(h.out(y, z) - gap, .02)


def _net(h, y, low, top, gap, rows=4):
    """Places on her starboard side between two heights at each y, gap inside her skin, the lowest first."""
    y = np.asarray(y, float)
    z = low + (top - low) * np.linspace(0, 1, rows)[:, None]
    y, z = np.broadcast_arrays(y, z)
    return np.stack([side(h, y, z, gap), y, z], -1)


def _both(m, stuff, net, **look):
    """A net of her starboard side as one sees it from within, on both sides of her."""
    for port in (False, True):
        with m.at(mirror=port):
            m.grid(stuff, net[:, ::-1], **look)


def along(h, p, y0, y1):
    """Where the cabin's lining has its corners along her: close together, and at each corner of the window."""
    fixed = np.array([y0, y1, *[y for line in view(h, p) for y, _ in line]])
    y = np.linspace(y0, y1, 17)
    return np.unique(np.r_[fixed, y[np.abs(y[:, None] - fixed).min(1) > .05]].round(6))


def lining(m, h, p, y, end):
    """Wood below, cream above, and the window's hole in that. end: as far forward the floor goes; past it the wood begins higher, or it would come out through her bottom."""
    knee = (p.low + p.under) / 2
    _both(m, "gloss", _net(h, y, p.low + .3 * (y > end), knee, GAP), tint=p.oak)
    low, top = (np.interp(y, *np.transpose(line)) for line in view(h, p))
    a, b = (view(h, p)[1][k][0] for k in (0, -1))
    for on, hole in ((y <= a + 1e-5, False), ((y >= a - 1e-5) & (y <= b + 1e-5), True), (y >= b - 1e-5, False)):
        _both(m, "satin", _net(h, y[on], knee, low[on], GAP), tint=CREAM), _both(m, "satin", _net(h, y[on], top[on], p.under, GAP, 2), tint=CREAM)
        if not hole and np.ptp(np.r_[low[on][[0, -1]], top[on][[0, -1]]]) > .1:
            _both(m, "satin", _net(h, y[on], low[on], top[on], GAP, 2), tint=CREAM)


def pane(m, h, p):
    """The glass and its deep white sill and head."""
    low, top = view(h, p)
    y = np.unique(np.r_[np.linspace(top[0][0], top[-1][0], 9), [v for v, _ in low]].round(6))
    a, b = (np.interp(y, *np.transpose(line)) for line in (low, top))
    _both(m, "glass", _net(h, y, a, b, .004, 3)[:, ::-1], tint=OUTER[0], fade=OUTER[1]), _both(m, "glass", _net(h, y, a, b, .02, 3), tint=INNER[0], fade=INNER[1])
    for line, way in ((low, 1), (top, -1)):
        for q0, q1 in zip(line, line[1:]):
            v, z = np.linspace(q0, q1, 5).T
            _both(m, "satin", np.stack([np.column_stack([side(h, v, z, gap), v, z]) for gap in (-.002, GAP + .004)])[:, ::-way], tint=WHITE)
    z = np.linspace(low[0][1], top[0][1], 4)
    if np.ptp(z) > .01:
        _both(m, "satin", np.stack([np.column_stack([side(h, 0 * z + y[0], z, gap), 0 * z + y[0], z]) for gap in (-.002, GAP + .004)]), tint=WHITE)
    _rim(m, h, outline((low, top)))


def _rim(m, h, line):
    """A black frame round the window outside."""
    for left in (False, True):
        way = -1 if left else 1
        with h.sheet(m, left=left) as s:
            q = (wound(line) * (way, 1))[::way]
            marine.trim(s, "steel", [(-.022, -.007), (.004, -.007), (.004, .005), (-.004, .011), (-.022, .009)], np.insert(q, 1, -.005, 1), closed=True, up=(0, -1, 0), sharp=60, tint=DARK)

"""The classical orders: columns, pilasters, entablatures, pediments, colonnades and arcades. Mouldings and carving come from mouldings.py.

Columns stand at x, y from z0 to z1. Pilasters, pediments and arcades are drawn in a wall's own frame (outside is -y). Paths are as in mouldings.py:
a number, two numbers, or points walked with the building on the left.
"""
from types import SimpleNamespace

import numpy as np

from shop.mesh import Model, unit
from shop.outline import area, circle, creased, fill, lines, oblong
from shop.solids import box, extrude, floor, lathe, panel, plate, sweep, tube

from .doors import Arch, archivolt
from .mouldings import CELLS, blocks, carved, carved_strip, cornice, face, frieze, legs, moulding, ribbon, run, stone_tone, stones_of, sunk, trace, weep


# pedestals ------------------------------------------------------------------------------------------------------

def pedestal(m, x=0., y=0., z0=0., z1=1., w=.5, d=None, out=.045, base=.16, cap=.13, panel=True, stuff="stone", tint="stone", turn=0.):
    """A square block with a moulded foot and cap, for columns, urns and the piers of a balustrade. 300 triangles, 190 without panels."""
    d = d or w
    square, look = oblong(w, d), dict(stuff=stuff, tint=tuple(stone_tone(m, tint)))
    with m.at(x, y, 0, turn=turn):
        moulding(m, square, "base", z0, base, out, True, **look)
        moulding(m, square, "cap", z1 - cap, cap, out * 1.25, True, **look)
        floor(m, stuff, square, z1, tint=look["tint"])
        for a, b, *_ in legs(square, True):
            with m.along(a, b):
                long = float(np.linalg.norm(b - a))
                if panel and min(long, z1 - z0 - base - cap) > .24:
                    sunk(m, 0, z0 + base, long, z1 - cap, min(.07, long * .18), .016, **look)
                else:
                    face(m, x0=0, z0=z0 + base, x1=long, z1=z1 - cap, **look)


# columns --------------------------------------------------------------------------------------------------------

FOOT = [(1.25, .34), (1.25, .6, "bead"), (1.18, .6), (1.18, .66), (1.1, .84, "hollow"), (1.1, 1.03, "bead"), (1.05, 1.03), (1.05, 1.09), (1., 1.2, "hollow")]
PLAIN_FOOT = [(1.3, .34), (1.3, .6), (1.1, .8), (1.1, 1.05), (1., 1.1)]
NECK = [(.84, 0), (.84, .1, "bead"), (.84, .42), (.93, .42), (.93, .48), (1.18, .74, "round")]
PLAIN_NECK = [(.84, 0), (.84, .4), (.93, .46), (1.18, .74)]
SLAB = [(0, 0), (.9, 0), (.9, .6), (1, .7), (1, .94), (.95, 1), (0, 1)]
TALL = dict(round=7.5, tuscan=7., ionic=9., leafy=10., twisted=7.)       # how many times its own thickness a column stands
CROWN = dict(round=1., tuscan=1., ionic=1.15, leafy=2.35, twisted=2.35)  # the capital's height, in half thicknesses


def column(m, x=0., y=0., z0=0., z1=3., style="tuscan", r=None, flutes=0, tint="white", stuff="stone", plain=False, seg=None, turn=0.):
    """A free-standing column from z0 to z1. style: round, tuscan, ionic, leafy, twisted. flutes: how many, 16 is usual. plain is for backs and upper floors.

    r is the half thickness at the foot; left out, it follows from the height. 1,050 triangles round or tuscan, 1,300 ionic, 1,450 leafy, 1,800 twisted; flutes add 480. Plain ones 180, 180, 310, 290 and 580.
    """
    c = SimpleNamespace(r=r or (z1 - z0) / TALL[style] / 2, seg=seg or (9 if plain else 16 if (r or .2) < .3 else 20), plain=plain, flutes=flutes, style=style, look=dict(tint=tuple(stone_tone(m, tint, .03))), stuff=stuff)
    c.top = z1 - z0 - CROWN[style] * c.r
    with m.at(x, y, z0, turn=turn):
        _foot(m, c)
        (_twist if style == "twisted" else _flutes if flutes and not plain else _shaft)(m, c)
        with m.at(0, 0, c.top):
            dict(round=_neck, tuscan=_neck, ionic=_ionic).get(style, _leafy)(m, c)


def _foot(m, c):
    r, half = c.r, 1.42 * c.r
    if c.plain:
        blocks(m, c.stuff, (-half, -half, 0), (half, half, .34 * r), "klfrt", vary=0, **c.look)
    else:
        box(m, c.stuff, (-half, -half, 0), (half, half, .34 * r), bevel=min(.012, .08 * r), hide="b", vary=0, **c.look)
    lathe(m, c.stuff, trace(PLAIN_FOOT if c.plain else FOOT, r, r), seg=c.seg, limit=50, **c.look)


def swell(t):
    """Entasis: straight for a third of the way, then curving in to five sixths."""
    return 1 - .16 * np.clip((np.asarray(t, float) - .3) / .7, 0, 1) ** 1.5


def _shaft(m, c):
    t, low = np.array([0, .33, 1.] if c.plain else [0, .1, .3, .53, .77, 1.]), (1.1 if c.plain else 1.2) * c.r
    lathe(m, c.stuff, np.stack([c.r * swell(t), low + (c.top - low) * t], -1), seg=c.seg, **c.look)


def _flutes(m, c):
    """Hollows up the shaft, dying out just short of its ends."""
    t, deep = np.array([0, .02, .045, .5, .965, 1.]), np.array([0, 0, 1, 1, 1, 0.])
    step, low = 2 * np.pi / c.flutes, 1.2 * c.r
    a = (np.arange(c.flutes)[:, None] * step + np.array([-.38, -.19, .19, .38]) * step).ravel()
    cut = np.tile([0, .8, .8, 0], c.flutes) * step * .3
    rows = [np.stack([(c.r * s * (1 - cut * d)) * np.cos(a), (c.r * s * (1 - cut * d)) * np.sin(a), 0 * a + z], -1) for s, d, z in zip(swell(t), deep, low + (c.top - low) * t)]
    p, n, _, gaps = creased(rows[3][:, :2], limit=45)
    net = np.array([row[_same(p, rows[3])] for row in rows])
    nrm = np.broadcast_to(np.column_stack([n, 0 * n[:, 0]]), net.shape).copy()
    nrm[deep == 0] = unit(net[deep == 0] * (1, 1, 0))
    m.grid(c.stuff, net, nrm, drop=gaps, **c.look)


def _same(p, row):
    """Which corner of a ring each point of its creased copy came from."""
    return np.linalg.norm(p[:, None] - row[None, :, :2], axis=-1).argmin(1)


def _twist(m, c):
    """A shaft wound like a rope: its middle goes round as it climbs."""
    low = (1.1 if c.plain else 1.2) * c.r
    turns = max(2, round((c.top - low) / c.r / (4. if c.plain else 2.9)))
    thin = c.plain and c.r < .1          # nobody counts the sides of one as thick as an arm
    sides = 6 if thin else c.seg if c.plain else 10
    t = np.linspace(0, 1, turns * (4 if thin else 6) + 1)[:, None]
    a = np.linspace(0, 2 * np.pi, sides + 1)[None]
    off = .17 * np.clip(np.minimum(t, 1 - t) * turns * 1.6, 0, 1)
    r, off, turn = c.r * swell(t) * (1 - .6 * off), off * c.r, 2 * np.pi * turns * t
    wrap = np.concatenate([a[:, -2:-1] - 2 * np.pi, a, a[:, 1:2] + 2 * np.pi], 1)
    net = np.stack(np.broadcast_arrays(off * np.cos(turn) + r * np.cos(wrap), off * np.sin(turn) + r * np.sin(wrap), low + (c.top - low) * t), -1)
    n = unit(np.cross(np.gradient(net, axis=1), np.gradient(net, axis=0)))
    uv = np.stack(np.broadcast_arrays(a * c.r + turn * c.r * .5, (c.top - low) * t), -1)
    m.grid(c.stuff, net[:, 1:-1], n[:, 1:-1], uv, **c.look)
    if sides != c.seg:
        _lids(m, c, low)


def _lids(m, c, low):
    """Closes the foot and the neck where they have more sides than the shaft, or one looks into them past its flat sides."""
    for r, z, way in ((c.r, low, 1), (.84 * c.r, c.top, -1)):
        m.put(c.stuff, np.insert(circle(r, c.seg), 2, z, 1)[::way], [(0, k, k + 1) for k in range(1, c.seg - 1)], **c.look)


def _slab(m, c, half, z0, z1):
    """The square slab on top of a capital."""
    if c.plain:
        blocks(m, c.stuff, (-half, -half, z0), (half, half, z1), "klfrbt", vary=0, **c.look)
        return
    sweep(m, c.stuff, trace(SLAB, half * .35, z1 - z0) + (0, z0), np.column_stack([oblong(half * 1.3, half * 1.3), np.zeros(4)]), closed=True, limit=50, ring_closed=False, **c.look)
    floor(m, c.stuff, oblong(half * 1.3, half * 1.3), z1, **c.look)


def _neck(m, c):
    lathe(m, c.stuff, trace(PLAIN_NECK if c.plain else NECK, c.r, c.r), seg=c.seg, limit=50, **c.look)
    _slab(m, c, 1.25 * c.r, .74 * c.r, c.r)


def _ionic(m, c):
    r, n = c.r, 6 if c.plain else 12
    lathe(m, c.stuff, trace([(.84, 0), (.84, .4), (.94, .68), (.7, .74)] if c.plain else [(.84, 0), (.84, .1, "bead"), (.84, .34), (1.1, .68, "round"), (.8, .74)], r, r), seg=c.seg, limit=50, **c.look)
    if not c.plain:
        a = np.linspace(0, 2 * np.pi, c.seg + 1)
        ribbon(m, "egg", *[np.stack([k * r * np.cos(a), k * r * np.sin(a), 0 * a + z * r], -1) for k, z in ((.9, .32), (1.13, .66))], **c.look)
    for s in (-1, 1):
        tube(m, c.stuff, [(s * 1.06 * r, y * r, .5 * r) for y in (-.98, -.5, 0, .5, .98)], np.array([.47, .44, .33, .44, .47]) * r, n, **c.look)
        for front in (-1, 1):
            with m.at(0, 0, 0, turn=0 if front < 0 else 180):
                carved(m, "volute", s * 1.06 * r, .5 * r, .96 * r, y=-.98 * r, flip=s < 0, stuff="atlas_relief", **c.look)
    blocks(m, c.stuff, (-1.06 * r, -.95 * r, .68 * r), (1.06 * r, .95 * r, .96 * r), "kfblr", vary=0, **c.look)
    _slab(m, c, 1.2 * r, .96 * r, 1.15 * r)


def _leafy(m, c):
    """Two rings of leaves round a bell, a scroll at each corner and a slab with hollowed sides."""
    r, bell = c.r, np.array([(.84, 0), (.84, .9), (.92, 1.5), (1.14, 2.02)]) * c.r
    lathe(m, c.stuff, trace([(.84, 0), (.84, .1, "bead"), (.84, .9), (.92, 1.5), (1.14, 2.02)], r, r), seg=c.seg, limit=50, **c.look)
    if c.plain:
        a = np.linspace(0, 2 * np.pi, c.seg + 1)
        for (p, low), (q, high) in (((.9, .1), (1.02, 1.)), ((.88, .9), (1.2, 1.9))):
            ribbon(m, "leaf", *[np.stack([k * r * np.cos(a), k * r * np.sin(a), 0 * a + z * r], -1) for k, z in ((p, low), (q, high))], **c.look)
        _slab(m, c, 1.3 * r, 2.02 * r, 2.35 * r)
        return
    for count, tall, first, wide in ((8, 1.05, 0, .76), (8, 1.74, 22.5, .74)):
        for k in range(count):
            with m.at(turn=first + 360 * k / count + m.rnd(-2, 2)):
                _sprig(m, c, bell, tall * r, wide * r)
    for k in range(4):
        with m.at(turn=45 + 90 * k):
            _horn(m, c)
        with m.at(turn=90 * k):
            carved(m, "rose", 0, 2.16 * r, .5 * r, y=-1.19 * r, **c.look)
    _hollow_slab(m, c, 1.5 * r, 2.02 * r, 2.35 * r)


def _sprig(m, c, bell, tall, wide):
    """One leaf against the bell, its tip rolled outwards."""
    hug = lambda z: np.interp(z, bell[:, 1], bell[:, 0]) + .05 * c.r
    line = [(0, -hug(.1 * c.r), .1 * c.r), (0, -hug(tall * .5) - .03 * c.r, tall * .5), (0, -hug(tall * .84) - .12 * c.r, tall * .86), (0, -hug(tall) - .3 * c.r, tall), (0, -hug(tall) - .4 * c.r, tall * .9)]
    carved_strip(m, "acanthus", line, np.array([.9, 1., .95, .8, .5]) * wide, sag=.07 * c.r, **c.look)


def _horn(m, c):
    """The scroll under one corner of a leafy capital, with the stalk that bears it."""
    r, y, z = c.r, -1.34 * c.r, 1.74 * c.r
    tube(m, c.stuff, [(-.13 * r, y, z), (.13 * r, y, z)], .27 * r, 9, **c.look)
    for s in (-1, 1):
        with m.along((s * .135 * r, y - r), (s * .135 * r, y)) if s > 0 else m.along((s * .135 * r, y), (s * .135 * r, y - r)):
            carved(m, "volute", r if s > 0 else 0, z, .54 * r, flip=s < 0, **c.look)
    line = np.array([(0, -.9, 1.2), (0, -1.02, 1.62), (0, -1.16, 1.9), (0, -1.36, 2.01)]) * r
    m.grid(c.stuff, np.stack([line + (d * r, 0, 0) for d in (-.12, .12)], 1), **c.look)


def _hollow_slab(m, c, half, z0, z1):
    """A slab with its corners drawn out and its sides bent in."""
    t = np.linspace(-1, 1, 5)
    side = np.stack([t * half * .9, -half * (.78 + .22 * t ** 2)], -1)
    ring = np.concatenate([side @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) for a in np.arange(4) * np.pi / 2])
    with m.at(0, 0, z1, tip=-90):
        plate(m, c.stuff, ring, z1 - z0, limit=35, **c.look)


def pair(m, x=0., y=0., z0=0., z1=3.6, gap=.55, foot=1., style="tuscan", r=.17, tint="stone", stuff="stone", block=.3, wall=False, **how):
    """Two columns side by side on one pedestal, with a block across their tops to carry an arch or a beam. foot is the pedestal's height.

    wall: they stand before a wall, in its own frame. Pedestal and block run back to it at y = 0, and a flat column stands behind each. 2,700 triangles, 3,000 before a wall.
    """
    wide, deep = gap + 2.9 * r, 2.9 * r
    back = deep / 2 - y if wall else deep          # from front to back, and the middle of that
    mid = y - deep / 2 + back / 2
    if foot:
        pedestal(m, x, mid, z0, z0 + foot, wide, back, stuff=stuff, tint=tint)
    for s in (-1, 1):
        column(m, x + s * gap / 2, y, z0 + foot, z1 - block, style, r, tint=tint, stuff=stuff, **how)
        if wall:
            pilaster(m, x + s * gap / 2, z0 + foot, z1 - block, 2 * r, .3 * r, "leafy" if style in ("leafy", "twisted") else "tuscan", tint=tint, stuff=stuff)
    if block:
        ring = oblong(wide - .3 * r, back - .15 * r * (1 if wall else 2), x, mid + .075 * r * wall)
        entablature(m, ring, z1 - block, block, out=.35 * block, under=None, closed=True, tint=tint, stuff=stuff, age=0)
        floor(m, stuff, ring, z1, tint=tint), floor(m, stuff, ring, z1 - block, flip=True, tint=tint)


def pilaster(m, x=0., z0=0., z1=3., w=.4, out=.09, style="tuscan", flutes=0, husk=False, panel=False, tint="white", stuff="stone", y=0.):
    """A flat column against a wall. style: tuscan, leafy. husk hangs a string of carved buds on it. 140 to 260 triangles."""
    look, top = dict(stuff=stuff, tint=tuple(stone_tone(m, tint, .03))), z1 - w * (.45 if style == "tuscan" else 1.05)
    low, half = z0 + w * .55, w / 2
    with m.at(x, y, 0):
        way = [(-half, .02), (-half, -out), (half, -out), (half, .02)]
        moulding(m, way, "base", z0, low - z0, w * .16, **look)
        if flutes:
            _grooved(m, half, out, flutes, low, top, look)
        else:
            _plain_pilaster(m, half, out, low, top, panel or husk, look)
        if husk:
            carved(m, "husk", 0, top - w * .95, w * .5, y=-out + .012, tint=look["tint"])
        if style == "leafy":
            _leaf_cap(m, half, out, top, z1, look)
        else:
            moulding(m, way, [(0, 0), (0, .12), (.25, .12), (.25, .2), (0, .2), (0, .45), (.3, .45), (.8, .7, "round"), (1, .7), (1, 1), (0, 1)], top, z1 - top, w * .17, **look)
        floor(m, stuff, way, z1, tint=look["tint"])


def _plain_pilaster(m, half, out, low, top, panel, look):
    if panel:
        sunk(m, -half, low, half, top, half * .36, .014, y=-out, **look)
    else:
        face(m, x0=-half, z0=low, x1=half, z1=top, y=-out, **look)
    blocks(m, look["stuff"], (-half, -out, low), (half, .02, top), "lr", look["tint"], 0)


def _grooved(m, half, out, count, low, top, look):
    """Upright grooves in the face, each a third of a circle."""
    step = 2 * half / (count + .4)
    row = [(-half, .02), (-half, -out)]
    for k in range(count):
        a = -half + step * (k + .36)
        row += [(a, -out), (a + step * .18, -out + step * .26), (a + step * .5, -out + step * .26), (a + step * .68, -out)]
    extrude(m, look["stuff"], creased(row + [(half, -out), (half, .02)], closed=False, limit=50), (0, 0, low), (0, 0, top), up=(0, 1, 0), end="none", tint=look["tint"])
    for z, flip in ((low, False), (top, True)):
        floor(m, look["stuff"], [(-half, -out), (half, -out), (half, .02), (-half, .02)], z, flip=flip, tint=look["tint"])


def _leaf_cap(m, half, out, top, z1, look):
    """Leaves, two corner scrolls and a slab, flat against the wall."""
    tint, high = look["tint"], z1 - top
    blocks(m, look["stuff"], (-half, -out, top), (half, .02, z1 - high * .14), "klr", tint, 0)
    for x, tall, wide in ((-.62, .55, .6), (0, .55, .6), (.62, .55, .6), (-.3, .84, .5), (.3, .84, .5)):
        line = [(x * half, -out - .006 - d * half, top + tall * high * t) for t, d in ((0, 0), (.5, .03), (.86, .14), (1, .3), (.92, .38))]
        carved_strip(m, "acanthus", line, wide * half * 1.25, tint=tint)
    for s in (-1, 1):
        carved(m, "volute", s * half * .86, z1 - high * .28, half * .62, y=-out - half * .16, flip=s < 0, tint=tint)
    moulding(m, [(-half, .02), (-half, -out), (half, -out), (half, .02)], SLAB, z1 - high * .16, high * .16, half * .34, **look)


# what columns carry ---------------------------------------------------------------------------------------------

def entablature(m, path=6., z=0., h=.8, out=None, half=0., carve=None, under="dentils", closed=False, tint="white", stuff="stone", age=.4, returns=False):
    """Beam, frieze and cornice with their foot at z. half is half the beam's thickness when it stands on columns along the path; 0 puts it on a wall.

    carve: egg, knot, leaf or vine along the frieze. under: as for cornice. returns takes the cornice round both ends of a beam that stands free.
    190 triangles a metre, 90 of them for the dentils.
    """
    low, high, flat = .3 * h, .6 * h, .02 * h
    rest = [(flat, low + (high - low) * t) for t in (0, .14, .86, 1)]       # corners close to the ledges, so that only they go dark
    shape = np.concatenate([[(0, 0)], trace("architrave", .07 * h, low), rest, [(flat, h), (0, h)]]) + (half, 0)
    if half:
        shape[0], shape[-1] = (-half, 0), (-half, h)
    run(m, stuff, shape, stones_of(m, path, z, closed, 1.5), closed, bool(half), tint, .03)
    cornice(m, _round_ends(path, half + flat, half) if returns and half and not closed else path, z + high, h - high, out or .42 * h, under, closed, half + flat, stuff, tint)
    if carve:
        frieze(m, path, carve, z + low + .03 * h, z + high - .01 * h, half + flat + .003, closed, tint=tint)
    if age:
        weep(m, path, z, .7 * h, age * .8, half, closed)


def _round_ends(path, face, half):
    """A beam's middle line with a turn added at each end, so that what runs beside it goes round to the back."""
    sides = legs(path)
    a, b, c, d = (np.asarray(p, float)[:2] for p in (*sides[0][:2], *sides[-1][:2]))
    way, way2 = unit(b - a), unit(d - c)
    back = lambda w: np.array([-w[1], w[0]]) * half
    a, d = a + way * face, d - way2 * face
    return np.array([a + back(way), a, *[np.asarray(s[1], float)[:2] for s in sides[:-1]], d, d + back(way2)])


def _rake(m, stuff, shape, a, b, tint):
    """A moulding climbing or falling from a to b (x, z), with its ends cut upright so that two meet cleanly at a peak."""
    p, n, v, gaps = creased(shape, limit=50)
    long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
    cos, sin = (b[0] - a[0]) / long, (b[1] - a[1]) / long
    at = lines(0, 1, 1.2 / long)
    net = np.array([[(a[0] + (b[0] - a[0]) * t, -o, a[1] + (b[1] - a[1]) * t + u / cos) for o, u in p] for t in at])
    nrm = np.broadcast_to(np.stack([-sin * n[:, 1], -n[:, 0], cos * n[:, 1]], -1), net.shape)
    uv = np.stack(np.broadcast_arrays(at[:, None] * long, v[None]), -1) + m.dice.uniform(0, 5, 2)
    m.grid(stuff, net[:, ::-1], nrm[:, ::-1], uv[:, ::-1], drop={len(p) - 2 - g for g in gaps}, tint=tint, vary=.03)
    flat, t = fill(shape)
    for x, z, s in ((a[0], a[1], -1), (b[0], b[1], 1)):
        m.put(stuff, [(x, -o, z + u / cos) for o, u in flat], t[:, ::-s], np.repeat([[s, 0., 0]], len(flat), 0), flat, tint=tint)


def pediment(m, w=3., rise=None, z=0., h=.24, out=.26, kind="point", field="shell", base=True, x=0., y=0., tint="stone", stuff="stone"):
    """A gable over a door, a window or a portico, w wide, its middle at x. kind: point, round, broken (open at the top). field: a carving, or None.

    base draws the shelf under it; leave it out on top of an entablature. Its back is open, so it needs a wall or a roof behind it. 440 triangles, 750 round.
    """
    half, rise, shape = w / 2 + out, rise or w * .2, trace("shelf", out, h * .8)
    with m.at(x, y, 0):
        if base:
            moulding(m, (-w / 2, w / 2), "shelf", z, h * .8, out, stuff=stuff, tint=tint)
        foot = z + (h * .8 if base else 0)
        low, peak = foot - h * .28, foot + rise
        if kind == "round":
            curve = lambda s, up=0.: np.stack([s * half, peak + up - (peak - low) * s ** 2], -1)
            path = curve(np.linspace(-1, 1, 13))
            sweep(m, stuff, shape, np.insert(path, 1, 0, axis=1), smooth=True, limit=50, tint=tint)
            _field(m, curve(np.linspace(-1, 1, 13) * ((peak + .01 - foot) / (peak - low)) ** .5, .01), stuff, tint)          # from the shelf up to just inside the moulding
        else:
            stop = .3 if kind == "broken" else 0.
            _rake(m, stuff, shape, (-half, low), (-half * stop, peak - (peak - low) * stop), tint)
            _rake(m, stuff, shape, (half * stop, peak - (peak - low) * stop), (half, low), tint)
            _field(m, [(-half * .94, foot), (half * .94, foot), (half * stop, peak - (peak - low) * stop), (-half * stop, peak - (peak - low) * stop)][:4 if stop else 3], stuff, tint)
        if field:
            tall = rise * dict(point=.84, round=.94, broken=1.05)[kind]
            carved(m, field, 0, foot + tall * .53, tall * CELLS[field][2] / CELLS[field][3], y=-.02, bulge=.05 * tall, tint=tint)


def _field(m, outline, stuff, tint):
    pts = np.asarray(outline, float)
    panel(m, stuff, pts if area(pts) > 0 else pts[::-1], y=-.012, cut=.5, tint=tint)


def colonnade(m, path=9., z0=0., z1=3.6, gap=2.4, style="tuscan", r=None, tint="white", stuff="stone", h=.6, carve=None, under="dentils", closed=False, pairs=0., plain=False, flutes=0, returns=True):
    """Columns along a line, one at every corner and no more than gap apart, with a beam, frieze and cornice h high on top.

    pairs sets them two and two, so far apart. path as for mouldings, through the middles of the columns; the beam runs on past the last of them.
    returns=False stops the cornice short where the ends meet a wall. 7,500 triangles for 9 m, plain 3,200, and 2,000 without dentils as well.
    """
    r = r or (z1 - z0) / TALL[style] / 2
    kit = Model("column", 3)
    column(kit, 0, 0, 0, z1 - z0, style, r, flutes, tint, stuff, plain)
    m.place(kit, _stands(path, closed, gap, pairs, r, z0), vary=.03)
    sides = legs(path, closed)
    line = np.array([s[0] for s in sides] + [sides[-1][1]] * (not closed), float)
    if not closed:
        line = np.concatenate([line[:1] - unit(line[1] - line[0]) * .84 * r, line[1:-1], line[-1:] + unit(line[-1] - line[-2]) * .84 * r])
    entablature(m, line, z1, h, half=.84 * r, carve=carve, under=under, closed=closed, tint=tint, stuff=stuff, returns=returns)


def _stands(path, closed, gap, pairs, r, z):
    """Where the columns go: x, y, z and how each is turned. Two stretches that meet share the one at the corner."""
    spots = []
    for a, b, *_ in legs(path, closed):
        a, b = np.asarray(a, float), np.asarray(b, float)
        long, turn = float(np.linalg.norm(b - a)), np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0]))
        at = np.linspace(0, 1, max(1, int(np.ceil(long / gap - 1e-6))) + 1)
        spots += [(*(a + (b - a) * (t + s / long)), z, turn) for s in ([-pairs / 2, pairs / 2] if pairs else [0.]) for t in at]
    return [s for k, s in enumerate(spots) if all(np.hypot(s[0] - q[0], s[1] - q[1]) > r for q in spots[:k])]


def arcade(m, w=9., h=3.8, bays=3, spring=2.3, pier=.5, deep=.4, on="tuscan", r=None, wall="stucco", tint="stucco", stone="stone", rise=None, band=(.16, .05), back=True, plain=False):
    """A wall on arches, in a wall's own frame from x = 0 to w and up to h, its underside open. on: a column style, or "pier" for square ones.

    spring is where the arches start; rise is how high they curve, half their width if left out, and never above the wall. Leave the gallery over it to another arcade or a rail.
    3,900 triangles for three bays on columns, 1,500 plain.
    """
    clear = w / bays - pier
    arch = Arch(clear, _under(rise or clear / 2, h - spring - .02, band), 0, wall, tint, deep, steps=(16, 10)[plain])
    mids, line = (np.arange(bays) + .5) * w / bays, arch.line()
    _over_arches(m, arch, mids, (w, spring, h), min(band[0] + .05, pier / 2 - .01) if band else 0, back)
    for x in mids:
        with m.at(x, 0, spring):
            m.grid(wall, [[(a, y, b) for a, b in line] for y in (0, deep)], tint=tint)
            if band:
                archivolt(m, arch, *band, "stone", stone)
    stops = np.concatenate([[0], np.sort(np.concatenate([mids - clear / 2, mids + clear / 2])), [w]]).reshape(-1, 2)
    m.quads(wall, [[(a, deep, spring), (b, deep, spring), (b, 0, spring), (a, 0, spring)] for a, b in stops], tint=tint)
    m.quads(wall, [[(0, deep, spring), (0, 0, spring), (0, 0, h), (0, deep, h)], [(w, 0, spring), (w, deep, spring), (w, deep, h), (w, 0, h)]], tint=tint)
    floor(m, wall, [(0, 0), (w, 0), (w, deep), (0, deep)], h - .004, tint=tint)       # just under whatever floor is laid on it
    _legs_of(m, stops, spring, deep, on, r, stone, plain)


def _under(rise, most, band):
    """How high an arch curves: as much as asked, or if the wall is too low for it, so far that the wall covers its band too."""
    return rise if rise <= most else most - (band[0] if band else 0)


def _over_arches(m, arch, mids, size, clear, back):
    """The wall's two faces, cut in upright strips that follow the curves, so that the shade of what stands out above lies evenly over them and not in blocks.

    clear: how far from the arch they begin, or a corner would lie behind the band, where it is dark, and the dark would show beside it. Nor is there a corner
    halfway up over a pier, where somebody may hang a shield."""
    w, spring, h = size
    inner, outer = arch.line()[::-1], np.minimum(arch.line(clear)[::-1], (1e9, h - spring - .01))
    rows = [inner] * (clear > 0) + [outer * (1, 1 - s) + (0, (h - spring) * s) for s in ((0, .3, .86, 1) if arch.steps > 12 else (0, .4, 1))]
    for y, way in ((0, 1), (arch.deep, -1))[:1 + bool(back)]:
        net = np.array([[(0, y, r[0, 1]), *[(x + q, y, z) for q in mids for x, z in r], (w, y, r[-1, 1])] for r in rows])[:, ::way] + (0, 0, spring)
        m.grid(arch.stuff, net, np.broadcast_to((0., -way, 0), net.shape), net[..., [0, 2]] + m.slide(), tint=arch.tint)


def _legs_of(m, stops, spring, deep, on, r, tint, plain):
    """What an arcade stands on: columns in the middle, half piers at the ends."""
    for k, (a, b) in enumerate(stops):
        if on == "pier" or k in (0, len(stops) - 1):
            pedestal(m, (a + b) / 2, deep / 2, 0, spring, b - a - .06, deep - .06, out=.03, panel=not plain and on != "pier", tint=tint)
        else:
            column(m, (a + b) / 2, deep / 2, 0, spring, on, r or min(b - a, deep) * .36, tint=tint, plain=plain)

"""What stands on boats: wheelhouses, cabins, flybridges, masts, winches, rails, ladders, lights, hatches. Engines, nets and tackle are in marine_more.py.

+y is towards the bow. Houses take corners (x, y) counter-clockwise from above, so for a square one wall 0 is the back, 1 the right side,
2 the front, 3 the left side. Small things stand on x, y, z; things for a wall (porthole, lifebuoy) use a wall's own frame, out is -y.
"""
import numpy as np

import shop.stuffs
from shop.mesh import net_normals, unit
from shop.outline import creased, fill, grow, oblong, rounded
from shop.solids import _lid, beam, box, distinct, lathe, plate, rod, tube

from . import wear
from .fittings import loop

shop.stuffs.add("gelcoat", None, gain=1., rough=.3, dirt=.4)                       # moulded and polished, no grain at all
shop.stuffs.add("atlas_tide", "tide", 1., gain=1., dirt=0., alpha="BLEND")       # weed, barnacles and slime: two metres round and 1.5 high
shop.stuffs.add("smoked", None, gain=1., rough=.07, dirt=0.)                      # dark glass nobody sees through
DARK = (.035, .045, .05)


# shapes the rest is made from ---------------------------------------------------------------------------------

def trim(m, stuff, outline, path, closed=False, up=(0, 0, 1), sharp=32., caps=True, solid=True, **look):
    """A moulding along a fair curve: shaded round, but mitred where the way turns a corner. outline is (out to the right of the way, up).
    solid=False leaves the side between its last and first points open, where it lies against something."""
    q = distinct(path, closed)                                                     # a step of no length has no way, and would give corners that are no numbers
    q = np.concatenate([q, q[:1]]) if closed else q
    p, n, v, gaps = creased(outline, solid)
    k, way, mid = _ways(q, closed, sharp)
    right = unit(np.cross(way, np.broadcast_to(np.asarray(up, float), way.shape)))
    top = np.cross(right, way)
    off = p[None, :, :1] * right[:, None] + p[None, :, 1:] * top[:, None]
    slide, reach = np.einsum("kpx,kx->kp", off, mid) / (way * mid).sum(1)[:, None], np.abs(p).max() * 1.1
    off = off - way[:, None] * np.clip(slide, -reach, reach)[..., None]          # a very sharp corner is cut off, not run to a spike
    nrm = n[None, :, :1] * right[:, None] + n[None, :, 1:] * top[:, None]
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])[k] + m.rnd(0, 5)
    out = q[k][:, None] + off
    m.grid(stuff, out[:, ::-1], nrm[:, ::-1], np.stack(np.broadcast_arrays(run[:, None], v[None]), -1)[:, ::-1], drop={len(p) - 2 - g for g in gaps}, **look)
    if caps and solid and not closed:
        for end, tip in ((0, -way[0]), (-1, way[-1])):
            _lid(m, stuff, p, out[end], tip, {a: b for a, b in look.items() if a != "vary"})


def _ways(q, closed, sharp):
    """For every corner of a line which point it is, which way the moulding runs there, and the way its mitre is cut."""
    leg = unit(np.diff(q, axis=0))
    before, after = np.concatenate([leg[-1:] if closed else leg[:1], leg]), np.concatenate([leg, leg[:1] if closed else leg[-1:]])
    turns = (before * after).sum(1) < np.cos(np.radians(sharp))
    k = np.repeat(np.arange(len(q)), 1 + turns)          # a sharp corner is there twice, shaded once for each side
    again, mid = np.concatenate([[False], k[1:] == k[:-1]]), unit(before + after)[k]
    return k, np.where(turns[k, None], np.where(again[:, None], after[k], before[k]), mid), mid


def slab(m, stuff, outline, z=0., thick=.04, soft=.008, crown=0., under=True, **look):
    """A level board, lid, roof or cushion with a softened rim. z is the top of its rim, crown how much higher the middle is."""
    shape = np.asarray(outline, float)
    p, n, v, gaps = creased(shape)
    which = np.abs(shape[None] - p[:, None]).sum(2).argmin(1)
    rows, ways = [np.column_stack([p, np.full(len(p), z - thick)])], [np.column_stack([n, 0 * v])]
    for a in np.radians([0, 90] if soft < .015 else [0, 30, 60, 90]):
        rows.append(np.column_stack([grow(shape, -soft * (1 - np.cos(a)))[which] if a else p, np.full(len(p), z - soft * (1 - np.sin(a)))]))
        ways.append(np.column_stack([n * np.cos(a), np.full(len(p), np.sin(a))]))
    q = np.array(rows)
    m.grid(stuff, q, np.array(ways), np.stack(np.broadcast_arrays(v, q[..., 2]), -1), drop=gaps, **look)
    top, slide = grow(shape, -soft), m.dice.uniform(0, 5, 2)
    if crown:
        hub = np.append(top, [top.mean(0)], 0)
        t = [(k, (k + 1) % len(top), len(top)) for k in range(len(top))]
        lean = np.column_stack([(top - top.mean(0)) * crown * 1.2 / np.abs(top - top.mean(0)).max() ** 2, np.ones(len(top))])
        m.put(stuff, np.column_stack([hub, [z] * len(top) + [z + crown]]), t, np.append(lean, [(0, 0, 1.)], 0), hub + slide, **look)
    else:
        q, t = fill(top)
        m.put(stuff, np.column_stack([q, np.full(len(q), z)]), t, np.tile((0., 0, 1), (len(q), 1)), q + slide, **look)
    if under:
        q, t = fill(shape)
        m.put(stuff, np.column_stack([q, np.full(len(q), z - thick)]), t[:, ::-1], np.tile((0., 0, -1), (len(q), 1)), q + slide, **look)


def pod(m, stuff, rings, seg=16, lids=True, **look):
    """A smooth moulded body, from slices, lowest first: (height, half width, half length, middle y, squareness: 2 round, 8 square, rise towards +y)."""
    a, rows = np.linspace(0, 2 * np.pi, seg + 1), []
    for z, wide, long, y, square, rise in ((*r, *(0., 2., 0.)[len(r) - 3:]) for r in rings):
        c, s = (np.sign(f) * np.abs(f) ** (2 / square) for f in (np.round(np.cos(a), 9), np.round(np.sin(a), 9)))
        rows.append(np.stack([c * wide, y + s * long, z + s * long * rise], -1))
    p = np.array(rows)
    n = net_normals(np.concatenate([p[:, -2:-1], p, p[:, 1:2]], 1))[:, 1:-1]
    m.grid(stuff, p, n, **look)
    for k, up in ((-1, 1.), (0, -1.)) if lids else ():
        q = p[k, :-1]
        t = np.array([(0, j, j + 1) for j in range(1, seg - 1)])
        m.put(stuff, q, t if up > 0 else t[:, ::-1], np.tile((0, 0, up), (seg, 1)), q[:, :2], **look)


def bent(points, bend=.1, steps=3):
    """A line with its corners rounded off, for pipes."""
    q = np.asarray(points, float)
    out = [q[0]]
    for a, b, c in zip(q, q[1:], q[2:]):
        r = min(bend, np.linalg.norm(a - b) * .48, np.linalg.norm(c - b) * .48)
        u, v = b + unit(a - b) * r, b + unit(c - b) * r
        out += [u * (1 - t) ** 2 + 2 * b * t * (1 - t) + v * t * t for t in np.linspace(0, 1, steps)]
    return np.array([*out, q[-1]])


def pipe(m, points, r=.018, stuff="chrome", bend=.1, seg=6, tint="silver", **look):
    """A bent pipe through points."""
    tube(m, stuff, bent(points, bend), r, seg, tint=tint, **look)


def soft_corners(q, r, steps=2):
    """A flat shape with its corners rounded; r is one radius or one for each corner, and 0 leaves one sharp."""
    q = np.asarray(q, float)
    return np.concatenate([bent([q[k - 1], q[k], q[(k + 1) % len(q)]], a, steps + 1)[1:-1] if a else q[[k]] for k, a in enumerate(np.broadcast_to(r, len(q)))])


# houses -------------------------------------------------------------------------------------------------------

def _shape(outline, lean, soft, steps=3):
    """An outline, the same at the top, where each wall leans in by its own amount, both with their corners rounded by soft, and the new numbers of the walls."""
    q = np.asarray(outline, float)
    lean = [lean.get(k, 0.) if isinstance(lean, dict) else lean for k in range(len(q))]
    way = unit(np.roll(q, -1, 0) - q)
    into, top = np.stack([-way[:, 1], way[:, 0]], -1), []
    for k in range(len(q)):
        a, b = into[k - 1], into[k]
        across = a[0] * b[1] - a[1] * b[0]
        top.append(q[k] + b * lean[k] if abs(across) < 1e-3 else q[k] + np.linalg.solve([a, b], [lean[k - 1], lean[k]]))
    if not np.any(soft):
        return q, np.array(top), np.arange(len(q))
    return soft_corners(q, soft, steps), soft_corners(top, soft, steps), np.arange(len(q)) * (steps + 1) + steps


def _ring(m, stuff, low, top, keep, flat=(), inside=False, **look):
    """The walls named in keep, shaded round wherever the way bends gently. Their ends are shaded to run on into the walls in flat."""
    n = len(low)
    k, j = np.arange(n), np.roll(np.arange(n), -1)
    out = unit(np.cross(low[j] - low, top - low)) * (-1 if inside else 1)
    last, share = np.roll(out, 1, 0), lambda a: np.isin(a, list(flat))[:, None] * 50. + 1
    mid = np.where((out * last).sum(1, keepdims=True) > .8, unit(out * share(k) + last * share(np.roll(k, 1))), np.nan)
    a, b = np.where(np.isnan(mid), out, mid), np.where(np.isnan(mid[j]), out, mid[j])
    way, keep = -1 if inside else 1, list(keep)
    m.quads(stuff, np.stack([low, low[j], top[j], top], 1)[keep][:, ::way], n=np.stack([a, b, b, a], 1)[keep][:, ::way], **look)


def _bands(low, high):
    """A band of windows for every side of a house."""
    far = np.linalg.norm(np.roll(low, -1, 0) - low, axis=1)
    return {k: [(high * .42, high * .84, min(.3 / f, .12), 1 - min(.3 / f, .12), max(1, round(f / 1.5)))] for k, f in enumerate(far) if f > .6}


def house(m, outline, z=0., high=2., lean=0., walls=None, tint="white", stuff="gelcoat", glass="smoked", rim="charcoal", thick=.05, edge=.02, curve=.05, soft=0., floor=None):
    """Walls round an outline, each leaning in by lean metres (a number, or {wall: metres}), with windows. Returns the outline at the top. 1,800 triangles for four walls of windows.

    walls: {wall: rows of windows (foot, head, from, to, how many)}; from and to are shares of the wall's width. A wall that is not named stays
    plain and one set to None is left out. Without walls every side gets a band of windows. soft rounds the corners, by one radius or one for each;
    the walls keep their numbers. floor=(stuff, tint) lays one inside, which clear glass shows wherever the house doesn't stand on a deck of its own.
    """
    flat, top, number = _shape(outline, lean, soft)
    walls = _bands(flat, high) if walls is None else {int(number[k]): rows for k, rows in walls.items()}
    low, up = np.insert(flat, 2, z, 1), np.insert(top, 2, z + high, 1)
    way = unit(np.roll(low, -1, 0) - low)
    sharp = (way * np.roll(way, 1, 0)).sum(1) < .8
    for k in np.nonzero(sharp)[0] if edge else ():
        rod(m, stuff, low[k] + (0, 0, .002), up[k], edge, 6, end="none", tint=tint)
    for k in _bows(m, low, up, sharp, walls, thick, stuff, tint):
        a, b, c, d = low[k], low[(k + 1) % len(low)], up[(k + 1) % len(low)], up[k]
        rise = unit(d - a - way[k] * ((d - a) @ way[k]))
        with m.facing(a, way[k], np.cross(rise, way[k])):
            _wall(m, np.array([((q - a) @ way[k], (q - a) @ rise) for q in (a, b, c, d)]), walls.get(k, ()), tint, stuff, glass, rim, thick, curve, .002 * sharp[[k, (k + 1) % len(low)]])
    if floor:
        q, t = fill(grow(flat, -thick / 2))
        m.put(floor[0], np.insert(q, 2, z + .008, 1), t, np.tile((0., 0, 1), (len(q), 1)), q, tint=floor[1])
    return top


def _bows(m, low, up, sharp, walls, thick, stuff, tint):
    """Draws the walls without windows that bend round a corner, both faces of them, and gives back the numbers of the others."""
    windows, left_out = {k for k in walls if walls[k]}, {k for k in walls if walls[k] is None}
    bent_ = set(np.nonzero(~(sharp & np.roll(sharp, -1)))[0]) - windows - left_out
    if bent_:
        into = np.insert(grow(low[:, :2], -thick) - low[:, :2], 2, 0, 1)
        _ring(m, stuff, low, up, sorted(bent_), windows, tint=tint)
        _ring(m, stuff, low + into, up + into, sorted(bent_), inside=True, tint=tint)
        m.quads(stuff, np.stack([up, np.roll(up, -1, 0), np.roll(up + into, -1, 0), up + into], 1)[sorted(bent_)], tint=tint)
    return sorted(set(range(len(low))) - bent_ - left_out)


def _wall(m, shape, rows, tint, stuff, glass, rim, thick, curve, short):
    """One side of a house with its windows, in its own frame. shape: its four corners."""
    panes = []
    for foot, head, start, stop, count in rows:
        gap = .07 / max(shape[1, 0], .1)
        edges = np.linspace(start, stop + gap, count + 1)
        for f, g in zip(edges, edges[1:] - gap):
            side = lambda v, h: _slope(shape[0], shape[3], h) * (1 - v) + _slope(shape[1], shape[2], h) * v
            panes.append(soft_corners([side(f, foot), side(g, foot), side(g, head), side(f, head)], curve))
    plate(m, stuff, shape + np.outer(short[[0, 1, 1, 0]] * (1, -1, -1, 1), (1, 0)), thick, panes, tint=tint)  # at a sharp corner its end lies just behind the next wall's face
    look = dict(tint=DARK) if glass == "smoked" else dict(tint=(.55, .68, .68), fade=.28)
    for p in panes:
        out, t = fill(p)
        m.put(glass, np.insert(out, 1, .022, 1), t, np.tile((0, -1., 0), (len(out), 1)), out, **look)
        m.put(glass, np.insert(out, 1, .028, 1), t[:, ::-1], np.tile((0, 1., 0), (len(out), 1)), out, **look)
        trim(m, "steel", [(-.012, -.006), (.02, -.006), (.02, .008), (-.012, .008)], np.insert(p, 1, 0., 1), closed=True, up=(0, -1, 0), sharp=60, tint=rim)


def _slope(a, b, h):
    return a + (b - a) * h / b[1] if b[1] else a


def block(m, x0, y0, x1, y1, z, high, **how):
    """A house with square corners; see house()."""
    return house(m, oblong(x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2), z, high, **how)


def roof(m, outline, z, over=.15, brow=0., thick=.07, crown=.05, tint="white", edge=None, stuff="gelcoat", age=.3):
    """A house's roof, over metres wider all round and brow metres longer over the front windows. age streaks it with what the rain leaves. 300 triangles."""
    q = grow(outline, over)
    q = soft_corners(q, .12) if len(q) < 7 else q                        # an outline with rounded corners already keeps them
    front, mid = q[:, 1].max(), q[:, 1].mean()
    q[:, 1] += brow * np.clip((q[:, 1] - mid) / (front - mid), 0, 1)
    slab(m, stuff, q, z + thick, thick, .022, crown, tint=tint)
    if edge:
        trim(m, stuff, [(0, 0), (.022, .005), (.022, .035), (0, .04)], np.insert(q, 2, z + .006, 1), closed=True, tint=edge)
    if age:
        rim = np.insert(np.append(grow(q, -.022), grow(q, -.022)[:1], 0), 2, z + thick + .004, 1)
        rows = np.stack([rim, rim + (np.append(q.mean(0), z + thick + crown + .004) - rim) * .45])
        run = np.append(0, np.cumsum(np.linalg.norm(np.diff(rim, axis=0), axis=1)))
        uv = np.stack(np.broadcast_arrays(run / max(2, round(run[-1] / 3)) * .7, np.array([[wear.STREAKS[1] - .004], [wear.STREAKS[0] + .004]])), -1)        # thickest at the edge, where water stands
        m.grid("atlas_grime", rows, np.broadcast_to((0., 0, 1), rows.shape), uv, fade=np.repeat([age, age * .4], len(rim)))


def wheelhouse(m, x=0., y=0., z=0., wide=2.3, long=1.9, high=2.05, rake=.3, tint="white", edge="teal", roofs="white", stuff="paint", back=False, panes=3, wheel=True, aft=0.):
    """A working boat's wheelhouse: raked front windows you can see through, sliding side windows, open at the back unless told otherwise. 2,100 triangles.

    aft carries the roof so far over the deck behind, on two posts. Gives back the corners of the roof.
    """
    q, row = oblong(wide, long), (high * .47, high * .9)
    walls = {0: [(*row, .1, .9, 2)] if back else None, 1: [(*row, .09, .9, 2)], 2: [(*row, .05, .95, panes)], 3: [(*row, .1, .91, 2)]}
    with m.at(x, y, z):
        top = house(m, q, 0., high, {2: rake, 1: .06, 3: .06}, walls, tint, stuff, "glass", edge, .05, .03)
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))[0 if back else 1:]:                     # a belt under the windows
            beam(m, stuff, *([*(q[k] + (top[k] - q[k]) * .44), high * .44] for k in (a, b)), .05, .05, tint=edge)
        for d, t in [(.05, .09)] * (not back) + [(.05 - aft, .05)] * (aft > 0):
            _goalpost(m, stuff, wide, d - long / 2, high, t, edge)
        over = top - [(0, aft), (0, aft), (0, 0), (0, 0)]
        roof(m, over, high, .12, .2, tint=roofs, edge=edge, stuff=stuff, age=.9)
        if wheel:
            helm(m, wide * .2, long / 2 - .42, 0., tint=tint)
    return [(x + a, y + b, z + high + .07) for a, b in over]


def _goalpost(m, stuff, wide, y, high, thick, tint):
    """Two posts and a beam, where a wheelhouse has no wall."""
    for s in (-1, 1):
        beam(m, stuff, (s * (wide / 2 - .04), y, 0), (s * (wide / 2 - .1), y, high), thick, thick, tint=tint)
    beam(m, stuff, (-wide / 2 + .1, y - .01, high - .07), (wide / 2 - .1, y - .01, high - .07), .06, .14, tint=tint)


def helm(m, x=0., y=0., z=0., wide=.8, tint="white", screens=1, stand=True):
    """A steering stand: wheel, throttle, a lit screen and a compass. She steers facing +y. 390 triangles."""
    with m.at(x, y, z):
        if stand:
            box(m, "gelcoat", (-wide / 2, -.02, 0), (wide / 2, .34, .95), .03, tint=tint)
            with m.at(0, 0, .95, tip=28):
                box(m, "gelcoat", (-wide / 2, -.03, -.05), (wide / 2, .34, .05), .015, tint=tint)
                for k in range(screens):
                    with m.at((k - (screens - 1) / 2) * .36 - .12, .16, .052):
                        box(m, "plastic", (-.15, -.09, 0), (.15, .09, .02), .006, tint="black")
                        glass = [(-.13, -.075), (.13, -.075), (.13, .075), (-.13, .075)]
                        edge = [[(*p, .019), (*q, .019), (*q, .022), (*p, .022)] for p, q in zip(glass, glass[1:] + glass[:1])]
                        m.quads("smoked", [[(*p, .022) for p in glass], *edge], tint=(.05, .16, .22))
                pod(m, "plastic", [(.05, .05, .05), (.09, .05, .05), (.12, .03, .03)], 8, tint="black")
        with m.at(0, -.1, .84, tip=62):
            lathe(m, "chrome", [(.2, 0), (.185, .012), (.17, 0), (.185, -.012), (.2, 0)], seg=16, limit=100, tint="silver")
            for k in range(3):
                with m.at(turn=120 * k + 90):
                    rod(m, "chrome", (0, 0, 0), (.18, 0, 0), .008, 5, end="none", tint="silver")
            lathe(m, "chrome", [(.0, -.1), (.03, -.1), (.03, .012), (.0, .02)], seg=8, tint="silver")
        rod(m, "chrome", (wide * .34, .08, .98), (wide * .34, -.03, 1.13), .009, 5, tint="silver")


def coaming(m, outline, z=0., high=.7, lean=-.06, thick=.08, tint="white", cap=None, screen=.28, front=2, soft=0.):
    """A flybridge's or cockpit's side: a low wall with a rounded top, and a dark screen that wraps round its front wall. soft rounds its corners. 170 triangles, rounded 390."""
    low, top, number = _shape(outline, lean, soft)
    inner = grow(low, -thick)
    _ring(m, "gelcoat", np.insert(low, 2, z, 1), np.insert(top, 2, z + high, 1), range(len(low)), tint=tint)
    _ring(m, "gelcoat", np.insert(inner, 2, z, 1), np.insert(inner + top - low, 2, z + high, 1), range(len(low)), inside=True, tint=tint)
    mid = np.insert((top + inner + top - low) / 2, 2, z + high, 1)
    trim(m, "gelcoat", [(-thick * .62, 0), (thick * .62, 0), (thick * .62, .02), (thick * .3, .045), (-thick * .3, .045), (-thick * .62, .02)], mid, closed=True, sharp=50, tint=cap or tint)
    if screen:
        a, b = (int(number[(front + d) % len(number)]) for d in (-1, 1))                  # from half way along one side to half way along the other
        foot = np.roll(mid, -a, 0)[:(b - a) % len(mid) + 2]
        foot[[0, -1]] = foot[[0, -1]] * .4 + foot[[1, -2]] * .6
        windscreen(m, foot, screen)


def windscreen(m, foot, high=.3, lean=.7):
    """A dark screen on a line of points that runs counter-clockwise round the front (+y) of something, dying away at both ends, however close the points. 12 triangles a point."""
    foot = np.asarray(foot, float)
    far = np.append(0, np.cumsum(np.linalg.norm(np.diff(foot, axis=0), axis=1)))
    up = high * np.clip(np.minimum(far, far[-1] - far) / (.8 * high), 0, 1)[:, None] ** .7
    way, back = unit(np.gradient(foot, axis=0)), foot[[0, -1], :2].mean(0)
    size = np.ptp(foot[:, :2], axis=0) * (.5, 1)
    head = foot + up * (0, 0, 1) + (0, 0, .03)                                # drawn in towards the middle by as much as it leans, so that corners never cross
    head[:, :2] = back + (foot[:, :2] - back) * (1 - up * lean / size)
    out = np.tile(unit(np.stack([way[:, 1], -way[:, 0], way[:, 0] * 0 + .6], -1)), (2, 1))
    p, k, n = np.concatenate([foot, head]), np.arange(len(foot) - 1), len(foot)
    t = np.concatenate([np.stack([k, k + 1, k + n], -1), np.stack([k + 1, k + n + 1, k + n], -1)])
    for side in (1, -1):
        m.put("smoked", p + out * .004 * side, t[:, ::side], out * side, p[:, :2], tint=DARK)
    tube(m, "chrome", head, .01, 5, tint="silver")


# rig ----------------------------------------------------------------------------------------------------------

def line(m, a, b, r=.007, sag=0., stuff="rope", tint=None, seg=4):
    """A rope, wire or aerial lead from a to b, hanging sag metres in the middle."""
    k = np.linspace(0, 1, 9 if sag else 2)[:, None]
    tube(m, stuff, np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k - np.array([0, 0, sag]) * 4 * k * (1 - k), r, seg, end="none", tint=tint)


def mast(m, x=0., y=0., z=0., high=3.5, r=.05, spread=.9, stays=(), tint="white", lamp=True, flag=None):
    """A mast with a crosstree, steps, lights and its stays: points on the deck or rail that wires run down to. 260 triangles."""
    with m.at(x, y, z):
        lathe(m, "steel", [(r * 1.7, 0), (r * 1.7, .02), (r, .03), (r * .9, high * .6), (r * .55, high), (0, high + .01)], seg=8, tint=tint)
        if spread:
            beam(m, "steel", (-spread / 2, 0, high * .78), (spread / 2, 0, high * .78), .04, .05, tint=tint)
            for s in (-1, 1):
                rod(m, "steel", (s * r * .5, 0, high * .66), (s * spread * .38, 0, high * .78), .012, 5, end="none", tint=tint)
        if lamp:
            light(m, 0, 0, high, "white")
            lathe(m, "plastic", [(0, 0), (.03, 0), (.08, .05), (.085, .08), (0, .08)], spread * .3 if spread else r * 2, 0, high * .78 + .03, seg=8, tint="charcoal")
        for a in stays:
            line(m, (0, 0, high * .93), np.subtract(a, (x, y, z)), .005, stuff="steel", tint="silver")
        if flag:
            line(m, (r, 0, high * .2), (spread * .45, 0, high * .78), .003)
            k = np.linspace(0, 1, 7)
            p = np.stack([np.stack([spread * .45 - .012 * np.sin(k * 7), -k * .5, np.full(7, high * .78 - h) - k * .06], -1) for h in (.36, .02)])
            m.grid("canvas", p, tint=flag)


def boom(m, a, b, r=.05, tint="white", lift=None):
    """A boom, gaff or outrigger from its heel a to its tip b, with irons at both ends, a block hung at the tip and a wire up to lift. 230 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = unit(b - a) * r
    rod(m, "steel", a, b, r, 8, taper=.6, tint=tint)
    for p, q, fat in ((a - way, a + way * 5, 1.25), (b - way * 2, b + way * .5, .8)):
        rod(m, "steel", p, q, r * fat, 8, tint="charcoal")
    box(m, "steel", a - r * 1.5, a + np.array([1.5, 1.5, .6]) * r, r * .2, tint="charcoal")
    with m.at(*b):
        pulley(m)
    if lift is not None:
        for share in (.55, .97):
            line(m, a + (b - a) * share, lift, .006, stuff="steel", tint="silver")


def pulley(m, x=0., y=0., z=0., r=.06):
    """A hanging block: two cheeks, a wheel and a hook. 90 triangles."""
    with m.at(x, y, z - r * 2):
        for s in (-1, 1):
            plate(m, "steel", oblong(r * 1.3, r * 2.2), .008, y=s * .022 - .004, tint="charcoal")
        with m.at(tip=90):
            lathe(m, "steel", [(0, -.014), (r * .8, -.014), (r * .6, 0), (r * .8, .014), (0, .014)], seg=8, tint="silver")
        rod(m, "steel", (0, 0, r), (0, 0, r * 2), .008, 5, tint="silver")


# on deck ------------------------------------------------------------------------------------------------------

def cleat(m, x=0., y=0., z=0., long=.24, turn=90., tint="silver", stuff="chrome"):
    """A horned cleat, lying along her side. 110 triangles."""
    with m.at(x, y, z, turn=turn, size=long / .24):
        box(m, stuff, (-.055, -.02, 0), (.055, .02, .008), .003, tint=tint)
        for s in (-1, 1):
            rod(m, stuff, (s * .028, 0, .005), (s * .03, 0, .05), .012, 6, end="none", tint=tint)
        tube(m, stuff, [(-.12, 0, .062), (-.05, 0, .054), (.05, 0, .054), (.12, 0, .062)], np.array([.006, .0125, .0125, .006]), 6, tint=tint)


def railing(m, path, high=.75, wires=1, every=1.1, r=.013, out=0., tint="silver", stuff="chrome", top="rail", closed=False):
    """Stanchions along a path, a rail or wire on top and wires below. out leans them away from the boat, to the right of the way. closed: once round. 50 triangles a metre."""
    q, way = _level(np.asarray(path, float), closed)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    at = np.linspace(0, far[-1], max(2, int(round(far[-1] / every)) + 1))[:-1 if closed else None]
    tip = q + np.stack([way[:, 1], -way[:, 0], 0 * far], -1) * out + (0, 0, high)
    foot, head = (np.stack([np.interp(at, far, v[:, k]) for k in range(3)], -1) for v in (q, tip))
    for a, b in zip(foot, head):
        rod(m, stuff, a, b, r, 6, end="none" if top == "rail" else "flat", tint=tint)
        lathe(m, stuff, [(0, 0), (r * 2.4, 0), (r * 2.2, .012), (r, .022)], *a, seg=6, tint=tint)
    for share in np.arange(1, wires + 1) / (wires + 1):
        _round(m, stuff, foot + (head - foot) * share, .004, 3, closed, "flat", tint)
    _round(m, stuff, *((tip, r * 1.15, 6) if top == "rail" else (head, .004, 3)), closed, "bevel", tint)


def _level(q, closed):
    """A path's points, with the first again at the end if it closes on itself, and the level way in which it runs there."""
    ring = np.concatenate([q[-1:], q, q[:2]]) if closed else q
    way = unit(np.gradient(ring, axis=0) * (1, 1, 0))
    return (ring[1:-1], way[1:-1]) if closed else (q, way)


def _round(m, stuff, points, r, seg, closed, end, tint):
    """A tube that closes on itself, or one with two ends. Bevelled ones run on by its own radius, or one would look into the head of whatever carries them there."""
    q = np.array(points, float)
    if end == "bevel" and not closed:
        q[[0, -1]] += unit(q[[0, -1]] - q[[1, -2]]) * r
    loop(m, stuff, q, r, seg, tint) if closed else tube(m, stuff, q, r, seg, end, tint=tint)


def ladder(m, a=(0, 0, 0), b=(0, 0, 2.), wide=.38, gap=.28, r=.016, stuff="chrome", tint="silver", side=(1, 0, 0), hooks=0.):
    """Two rails and rungs from a up to b. side is the way its rungs run; hooks carries the rails up and over by so much. 60 triangles a metre."""
    a, b, s = np.asarray(a, float), np.asarray(b, float), unit(np.asarray(side, float)) * wide / 2
    over = np.cross(unit(b - a), unit(s))
    for k in (-1, 1):
        tail = [b + k * s + (0, 0, hooks), b + k * s + (0, 0, hooks) + over * hooks * .7, b + k * s + over * hooks * .7] if hooks else []
        pipe(m, [a + k * s, b + k * s, *tail], r, stuff, .12, tint=tint)
    long = np.linalg.norm(b - a)
    for h in np.arange(gap * .6, long, gap):
        p = a + (b - a) * h / long
        rod(m, stuff, p - s, p + s, r * .9, 6, end="none", tint=tint)


def lifebuoy(m, x=0., z=0., y=0., r=.36, tint="orange", band="white", plain=False):
    """A ring on a wall, with white bands and a grab line; out is -y. 640 triangles, plain 160."""
    with m.at(x, y - .075, z, tip=90):
        fat, around = r * .27, np.linspace(0, 2 * np.pi, 6 if plain else 9)
        body = [(r - fat + fat * np.cos(t), fat * .8 * np.sin(t)) for t in around]
        for k in range(4):
            lathe(m, "plastic", body, seg=2 if plain else 3, limit=80, first=k * 90 + 9, sweep=27, tint=band)
            lathe(m, "plastic", body, seg=2 if plain else 4, limit=80, first=k * 90 + 36, sweep=63, tint=tint)
        if not plain:
            loop(m, "rope", [(np.cos(t) * r * (1.01 + .05 * abs(np.sin(t * 2))), np.sin(t) * r * (1.01 + .05 * abs(np.sin(t * 2))), 0) for t in np.linspace(0, 2 * np.pi, 25)], .006, 4)


# lights and aerials -------------------------------------------------------------------------------------------

def light(m, x=0., y=0., z=0., kind="white", lights=True):
    """A navigation light: red to port, green to starboard, white at the masthead and the stern. 115 triangles. lights=False: it is out."""
    stuff, tint = ("led", {"red": "#e00a06", "green": "#00a838"}.get(kind, "#f0dfb8")) if lights else ("gelcoat", {"red": "#d5141b", "green": "#0c9a4a"}.get(kind, "#f2efe2"))
    with m.at(x, y, z):
        lathe(m, "plastic", [(0, 0), (.045, 0), (.045, .02), (.03, .025)], seg=8, tint="charcoal")
        lathe(m, stuff, [(.032, .02), (.036, .05), (.032, .085)], seg=8, tint=tint)
        lathe(m, "plastic", [(.03, .085), (.042, .085), (.042, .1), (0, .115)], seg=8, tint="charcoal")


def dome(m, x=0., y=0., z=0., r=.3, tint="white"):
    """A satellite dome on its foot. 200 triangles."""
    with m.at(x, y, z):
        lathe(m, "gelcoat", [(0, 0), (r * .55, 0), (r * .5, r * .3), (r * .93, r * .42), (r, r * .8), (r * .98, r * 1.1), (r * .84, r * 1.5), (r * .5, r * 1.82), (0, r * 1.92)], seg=14, limit=50, tint=tint)


def radar(m, x=0., y=0., z=0., wide=1.1, turn=20., tint="white"):
    """A turning radar bar on its box. 180 triangles."""
    with m.at(x, y, z):
        pod(m, "gelcoat", [(0, .1, .13, 0, 4), (.14, .11, .15, 0, 4), (.19, .06, .08, 0, 3)], 12, tint=tint)
        with m.at(0, 0, .2, turn=turn):
            slab(m, "gelcoat", soft_corners(oblong(wide, .1), .045), .1, .08, .02, tint=tint)


def whip(m, x=0., y=0., z=0., high=2.4, lean=4., tip=0., tint="white"):
    """A whip aerial on a ratchet foot. 50 triangles."""
    with m.at(x, y, z, lean=lean, tip=tip):
        lathe(m, "chrome", [(0, 0), (.03, 0), (.03, .03), (.018, .04), (.018, .12)], seg=6, tint="silver")
        rod(m, "gelcoat", (0, 0, .1), (0, 0, high), .011, 5, taper=.35, tint=tint)


def arch(m, wide=3.6, high=1.5, y=0., z=0., rake=.9, deep=.55, tint="white", gear=True):
    """A radar arch leaning aft, with its dome, radar, aerials and lights. 840 triangles, 280 without the gear."""
    with m.at(0, y, z):
        w, back = wide / 2, lambda h: -rake * h / high
        path = bent([(w, 0, 0), (w * .9, back(high), high), (-w * .9, back(high), high), (-w, 0, 0)], .55, 5)
        trim(m, "gelcoat", rounded(.13, deep, .06, 2), path, up=(0, 1, 0), sharp=70, tint=tint)
        if gear:
            radar(m, 0, back(high), high + .06)
            dome(m, w * .55, back(high), high + .06, .27)
            for s in (-1, 1):
                whip(m, s * w * .84, back(high) - .1, high + .02, 2.6, s * 3, 12)
            light(m, -w * .5, back(high), high + .06)


# openings -----------------------------------------------------------------------------------------------------

def hatch(m, x=0., y=0., z=0., wide=.6, long=.6, high=.09, tint="white", glass=False, stuff="gelcoat", turn=0.):
    """A hatch on a deck: a coaming, a lid with a lip, two hinges and a handle. glass gives it a dark pane. 270 triangles, 330 with glass."""
    with m.at(x, y, z, turn=turn):
        slab(m, stuff, rounded(wide * .9, long * .9, .05, 2), high * .6, high * .6 + .05, .006, under=False, tint=tint)
        slab(m, stuff, rounded(wide, long, .07, 2), high, high * .45, .012, .012, tint=tint)
        if glass:
            slab(m, "smoked", rounded(wide * .8, long * .8, .05, 2), high + .016, .01, .003, under=False, tint=DARK)
        for s in (-1, 1):
            box(m, "chrome", (s * wide * .3 - .03, -long / 2 - .03, high * .5), (s * wide * .3 + .03, -long / 2 + .04, high + .012), .004, tint="silver")
        tube(m, "chrome", bent([(-.06, long * .38, high), (-.06, long * .38, high + .04), (.06, long * .38, high + .04), (.06, long * .38, high)], .02, 2), .007, 5, tint="silver")


def porthole(m, x=0., z=0., r=.16, tint="brass", stuff=None, y=0.):
    """A round port on a wall, which needs no hole: a bolted ring and dark glass set back in it. 190 triangles."""
    with m.at(x, y, z, tip=90):
        lathe(m, stuff or ("brass" if tint == "brass" else "chrome"), [(r * 1.15, 0), (r * 1.08, .018), (r * .86, .018), (r * .82, .002)], seg=14, tint="mustard" if tint == "brass" else tint)
        lathe(m, "smoked", [(r * .84, .004), (0, .004)], seg=14, tint=DARK)
        for k in range(6):
            lathe(m, "steel", [(.009, .016), (.009, .024), (0, .026)], np.cos(k * 1.0472) * r * .97, np.sin(k * 1.0472) * r * .97, seg=5, tint="grey")

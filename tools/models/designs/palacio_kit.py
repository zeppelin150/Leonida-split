"""What the whole resort is made of: a hotel room seen from outside, drawn once in a few ways and set down a thousand times, each time with another room behind its glass.

All in a wall's own frame, as m.along gives it: x along, z up, outside is -y. A kit is a Model with two things more: its panes, which are left out when it is drawn and get a
room of their own at every place, and frame, what a whole picture would fill.
"""
import numpy as np

from parts.mouldings import blocks, moulding
from parts.rooms import HALLS, TALL
from shop.colour import tint as light
from shop.mesh import Model, unit
from shop.outline import fill

WHITE, GLASS = "#efe9dc", (.62, .84, .82)
TOWELS = ("#e8743b", "#f0c33c", "#2f9fa0", "#e9e6dc", "#d8506a", "#3f74b8", "#e9e6dc")
VEILED = ("sheer", "drapes", "gap", "sheer", "shade", "sheer")           # what hangs in a hotel's windows
SHELLPINK, CORAL, DEEP, TURQUOISE, GOLD = "#f3d6c8", "#eab4a2", "#c9705c", "#3aa6a2", "#d6a43c"


# setting kits down ---------------------------------------------------------------------------------------------------------------

def kit(name):
    k = Model(name)
    k.panes, k.frame = [], None
    return k


def stamp(m, k, spots, paint=None, paints=None, vary=.025, open_=.5):
    """Copies of a kit at spots (x, y, z), all in one go. paint colours its stucco, paints deals one colour out to each copy. open_ is how many rooms show their beds."""
    at = np.asarray(spots, float).reshape(-1, 3)
    n = len(at)
    if not n:
        return
    tone = 1 + m.dice.normal(0, vary, (n, 1, 1))
    hue = light(paint) if paint else np.ones(3)
    each = np.array([light(m.pick(paints)) for _ in range(n)])[:, None] if paints else 1.
    for stuff, pile in k.piles.items():
        p, way, uv, c, t = pile.whole()
        v = len(p)
        rgb = c[None, :, :3] * tone * each * (hue if stuff == "stucco" else 1.)
        slide = m.dice.uniform(0, 5, (n, 1, 2)) * (not stuff.startswith("atlas"))
        m.put(stuff, (p[None] + at[:, None]).reshape(-1, 3), (t[None] + np.arange(n)[:, None, None] * v).reshape(-1, 3), np.tile(way, (n, 1)),
              (uv[None] + slide).reshape(-1, 2), tint=rgb.reshape(-1, 3), fade=np.tile(c[:, 3], n))
    if k.panes:
        _glaze(m, k, at, open_)


def _cells(names, page):
    out = []
    for name in names:
        row, col = divmod(page.index(name), 4 if page is HALLS else 8)
        wide, high = (.25, .25) if page is HALLS else (.125, .375)
        out.append((col * wide + .002, 1 - (row + 1) * high + .004, (col + 1) * wide - .002, 1 - row * high - .004))
    return np.array(out)


def _glaze(m, k, at, open_):
    """The glass of all copies: beds and sofas behind some, curtains behind others, and where one leaf has its curtain drawn and the other not, both."""
    n, (x0, z0, x1, z1) = len(at), k.frame
    lot, flip, tone = m.dice.uniform(.02, .98, n), m.dice.random(n) < .5, m.dice.uniform(.72, 1.1, n)
    wide, tall = _cells(("suite", "living"), HALLS)[m.dice.integers(2, size=n)], _cells(VEILED, TALL)[m.dice.integers(len(VEILED), size=n)]
    share = min(1., (x1 - x0) / (z1 - z0) / 2)
    start = m.dice.uniform(0, 1 - share, n)
    bare, drawn = m.dice.random(n) < open_, m.dice.random((n, len(k.panes))) < .22
    for j, (a, low, b, high, y) in enumerate(k.panes):
        show = bare & ~drawn[:, j]
        for page, use in (("atlas_halls", show), ("atlas_rooms", ~show)):
            i = np.flatnonzero(use)
            if not len(i):
                continue
            box = wide[i] if page == "atlas_halls" else tall[i]
            u = np.array([a, b, b, a])[None], np.array([low, low, high, high])[None]
            s, v = (u[0] - x0) / (x1 - x0), (u[1] - z0) / (z1 - z0)
            s = np.where(flip[i, None], 1 - s, s)
            s = start[i, None] + s * share if page == "atlas_halls" else s
            uv = np.stack([box[:, :1] + s * (box[:, 2:3] - box[:, :1]), box[:, 1:2] + v * (box[:, 3:] - box[:, 1:2])], -1)
            q = np.array([(a, y, low), (b, y, low), (b, y, high), (a, y, high)])[None] + at[i, None]
            lean = m.dice.normal(0, .006, (len(i), 1, 2)) + np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)])[None] * .012
            ways = unit(np.stack([lean[..., 0], np.full((len(i), 4), -1.), lean[..., 1]], -1))
            m.quads(page, q, uv.reshape(-1, 2), ways.reshape(-1, 3), tint=np.repeat(np.repeat(tone[i, None], 3, 1), 4, 0), fade=np.repeat(lot[i], 4))


# pieces --------------------------------------------------------------------------------------------------------------------------

def strip(m, stuff, line, z0, z1, tint, **look):
    """An upright face along points (x, y), seen with them running left to right."""
    a, b = np.asarray(line, float)[:-1], np.asarray(line, float)[1:]
    up = lambda p, z: np.column_stack([p, np.full(len(p), z)])
    m.quads(stuff, np.stack([up(a, z0), up(b, z0), up(b, z1), up(a, z1)], 1), tint=tint, **look)


def shelf(m, stuff, line, back, z, tint, down=False, **look):
    """A level face between a line of points (x, y) and the wall at y = back."""
    a, b = np.asarray(line, float)[:-1], np.asarray(line, float)[1:]
    at = lambda p, y: np.column_stack([p[:, 0], p[:, 1] if y is None else np.full(len(p), y), np.full(len(p), z)])
    q = np.stack([at(a, None), at(b, None), at(b, back), at(a, back)], 1)[np.abs(a[:, 0] - b[:, 0]) > 1e-4]
    m.quads(stuff, q[:, ::-1] if down else q, tint=tint, **look)


def wall(m, w, h, opening, deep=.2, z0=0.):
    """The wall of a room about its middle with one square opening (x0, z0, x1, z1), and the sides of that."""
    x0, a, x1, b = opening
    q = [(-w / 2, z0, x0, h), (x1, z0, w / 2, h), (x0, b, x1, h)] + ([(x0, z0, x1, a)] if a > z0 else [])
    m.quads("stucco", [[(p, 0, r), (s, 0, r), (s, 0, t), (p, 0, t)] for p, r, s, t in q], tint="clean")
    cheeks(m, opening, deep, True)


def cheeks(m, opening, deep, sill=False):
    x0, a, x1, b = opening
    q = [[(x0, 0, a), (x0, deep, a), (x0, deep, b), (x0, 0, b)], [(x1, deep, a), (x1, 0, a), (x1, 0, b), (x1, deep, b)], [(x0, deep, b), (x1, deep, b), (x1, 0, b), (x0, 0, b)]]
    m.quads("stucco", q + ([[(x0, 0, a), (x1, 0, a), (x1, deep, a), (x0, deep, a)]] if sill else []), tint="clean")


def glazing(k, opening, y=.12, leaves=2, tint=WHITE, rail=(), plain=False):
    """The leaves of a glass door or a window: flat frames, one leaf a hand behind the other. Its glass waits for stamp()."""
    x0, a, x1, b = opening
    k.frame = opening
    cut, t, more = np.linspace(x0, x1, leaves + 1), .055, .02 * plain          # the posts of a plain one are flat: its panes reach in behind them
    for j, (p, q) in enumerate(zip(cut, cut[1:])):
        at, rows = y - .035 * (j % 2) * (not plain), [a + .08, *rail, b - .05]
        blocks(k, "smooth", [(p, at, a), (q - t, at, a)], [(p + t, at + .05, b), (q, at + .05, b)], "k" if plain else "klr", tint)
        k.quads("smooth", [[(p + t, at, r), (q - t, at, r), (q - t, at, s), (p + t, at, s)] for r, s in ((a, a + .08), (b - .05, b), *((r - .025, r + .025) for r in rail))], tint=tint)
        k.panes += [(p + t - more, r - .025, q - t + more, s + .025, at + (.005 if plain else .03)) for r, s in zip(rows, rows[1:])]


def handrail(m, line, z, tint=WHITE, stuff="smooth", half=.035, ends=False):
    """The top of a balcony's front: 8 triangles for each piece of its line. ends closes it where it stops in the open."""
    p = np.asarray(line, float)
    way = unit(np.gradient(p, axis=0))
    out = np.column_stack([way[:, 1], -way[:, 0]]) * half
    strip(m, stuff, p + out, z - .05, z, tint), strip(m, stuff, (p - out)[::-1], z - .05, z, tint)
    a, b, up = p + out, p - out, lambda q: np.column_stack([q, np.full(len(q), z)])
    top = np.stack([up(a)[:-1], up(a)[1:], up(b)[1:], up(b)[:-1]], 1)
    m.quads(stuff, np.concatenate([top, top[:, ::-1] - (0, 0, .05)]), tint=tint)
    for k, turn in ((0, 1), (-1, -1)) if ends else ():
        m.quads(stuff, [[(*b[k], z - .05), (*a[k], z - .05), (*a[k], z), (*b[k], z)][::turn]], tint=tint)


def balcony(m, line, front="glass", tint=WHITE, thick=.2, high=1.02, accent=None):
    """A balcony whose edge runs along points (x, y), its floor at z = 0 and its back on the wall. front: glass, solid, bars or none."""
    line = np.asarray(line, float)
    lip = line + (0, .05)
    shelf(m, "smooth", line, 0, 0, "#d9cdb8"), shelf(m, "smooth", lip, 0, -thick, tint, True)
    strip(m, "smooth", line, -.1, .03, tint), strip(m, "smooth", lip, -thick, -.1, accent or tint)
    shelf(m, "smooth", line, line[:, 1].max() + .06, .03, tint), shelf(m, "smooth", line, line[:, 1].max() + .06, -.1, tint, True)
    inner = line + (0, .05)
    if front == "glass":
        strip(m, "glass", inner, .08, high - .04, GLASS, fade=.26), strip(m, "glass", inner[::-1], .08, high - .04, GLASS, fade=.16)
        handrail(m, inner, high)
    elif front == "solid":
        strip(m, "stucco", inner, .03, high - .05, "clean"), strip(m, "stucco", (inner + (0, .1))[::-1], 0, high - .05, "clean")
        handrail(m, inner + (0, .05), high, half=.075)
    elif front == "bars":
        bars(m, inner, high), handrail(m, inner, high)


def ribbon(m, line, front="solid", tint=WHITE, thick=.24, high=1.05, accent=None, paint="clean", under=None):
    """One long balcony along a bent line (x, y), its floor at z = 0 and its back on the wall at y = 0: waves, drums, galleries. 26 triangles for each piece of the line."""
    p = np.asarray(line, float)
    way = unit(np.gradient(p, axis=0))
    out = np.column_stack([way[:, 1], -way[:, 0]])
    shelf(m, "smooth", p - out * .02, 0, 0, "#d9cdb8"), shelf(m, "smooth", p, 0, -thick, under or tint, True)
    strip(m, "smooth", p, -thick, -thick + .09, accent or tint), strip(m, "smooth", p, -thick + .09, .03, tint)
    flat = lambda a, b, z: np.stack([np.column_stack([q, np.full(len(q), z)]) for q in (a[:-1], a[1:], b[1:], b[:-1])], 1)
    m.quads("smooth", flat(p, p - out * .2, .03), tint=tint)
    _ribbon_ends(m, p, out, thick, high - .07 if front == "solid" else None, tint)
    if front == "solid":
        _breast(m, p, out, high, tint, paint, flat)
    elif front == "glass":
        strip(m, "glass", p - out * .05, .05, high - .04, GLASS, fade=.26), strip(m, "glass", (p - out * .05)[::-1], .05, high - .04, GLASS, fade=.16), handrail(m, p - out * .05, high, tint)
    elif front == "bars":
        bars(m, p - out * .05, high), handrail(m, p - out * .05, high, tint, ends=True)


def _ribbon_ends(m, p, out, thick, top, tint):
    """The two ends of a ribbon: that of its floor, that of the kerb on it, and that of its wall, which is so high, if it has one."""
    for k, way in ((0, 1), (-1, -1)):
        (x, y), (u, v), (r, s) = p[k], p[k] - out[k] * .2, p[k] - out[k] * .15
        faces = [[(x, 0, -thick), (x, y, -thick), (x, y, 0), (x, 0, 0)], [(u, v, 0), (x, y, 0), (x, y, .03), (u, v, .03)]]
        if top:
            faces.append([(r, s, .03), (x, y, .03), (x, y, top), (r, s, top)])
        m.quads("smooth", [face[::way] for face in faces], tint=tint)


def _breast(m, p, out, high, tint, paint, flat):
    """The solid wall before a ribbon, with its coping."""
    a, b, c, d = p - out * .03, p - out * .13, p + out * .01, p - out * .17
    strip(m, "stucco", a, .03, high - .07, paint), strip(m, "stucco", b[::-1], 0, high - .07, paint)
    strip(m, "smooth", c, high - .07, high, tint), strip(m, "smooth", d[::-1], high - .07, high, tint)
    m.quads("smooth", np.concatenate([flat(c, d, high), flat(c, d, high - .07)[:, ::-1]]), tint=tint)
    for k, turn in ((0, 1), (-1, -1)):                           # the coping's own ends
        m.quads("smooth", [[(*d[k], high - .07), (*c[k], high - .07), (*c[k], high), (*d[k], high)][::turn]], tint=tint)


def bars(m, line, high, gap=.155, tint=WHITE):
    """Upright bars with three sides along a line: 6 triangles each."""
    p = np.asarray(line, float)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    s = np.linspace(0, far[-1], round(far[-1] / gap) + 1)[1:-1]
    xs, ys, foot = np.interp(s, far, p[:, 0]), np.interp(s, far, p[:, 1]), .08 if abs(np.ptp(p[:, 1])) < .01 else .02          # on the lower rail, or in the floor
    at = [np.column_stack([xs + .015 * np.cos(a), ys + .015 * np.sin(a)]) for a in np.radians((-150, -30, 90, 210))]
    up = lambda q, z: np.column_stack([q, np.full(len(q), z)])
    m.quads("steel", np.concatenate([np.stack([up(a, foot), up(b, foot), up(b, high - .05), up(a, high - .05)], 1) for a, b in zip(at, at[1:])]), tint=tint)
    blocks(m, "steel", [(p[k, 0], min(p[k, 1], p[k + 1, 1]) - .01, .08) for k in range(len(p) - 1) if abs(p[k, 1] - p[k + 1, 1]) < .01],
           [(p[k + 1, 0], max(p[k, 1], p[k + 1, 1]) + .01, .12) for k in range(len(p) - 1) if abs(p[k, 1] - p[k + 1, 1]) < .01], "klrftb", tint) if abs(np.ptp(p[:, 1])) < .01 else None


def bow(w, out, back=.5, n=8):
    """The edge of a balcony that swells from back at its ends to out in the middle."""
    x = np.linspace(-w / 2, w / 2, n + 1)
    swell = np.column_stack([x, -back - (out - back) * np.clip(np.cos(np.pi * x / w), 0, 1) ** .8])
    return np.vstack([(-w / 2 - .001, 0), swell, (w / 2 + .001, 0)])


def fin(m, x, h, out, t=.16, tint="clean", stuff="stucco"):
    """The wall between two balconies."""
    blocks(m, stuff, [(x - t / 2, -out, -.2)], [(x + t / 2, 0, h - .2)], "klr", tint)
    m.quads(stuff, [[(x + t / 2, -.002, -.2), (x - t / 2, -.002, -.2), (x - t / 2, -.002, h - .2), (x + t / 2, -.002, h - .2)]], tint=tint)


def wall_lamp(m, x, z):
    blocks(m, "led", [(x - .05, -.09, z)], [(x + .05, 0, z + .2)], "klrtb", "#ffe3b0")


# rooms ---------------------------------------------------------------------------------------------------------------------------

def room(w=4.2, h=3.1, kind="flat", front="glass", side=1, out=1.4, tint=WHITE, accent=None, walls=True, plain=False):
    """One hotel room from floor to floor about its middle. kind: flat (between two walls), bow (a round balcony that stands free), french (a door with a rail before it), bare (the door alone), window.
    60 to 190 triangles."""
    k = kit(f"room{kind}{front}{side}")
    if kind == "window":
        return _window(k, w, h, plain)
    half, x = min(1.35, w / 2 - .45), side * .12 * w / 4.2
    hole = (x - half, 0., x + half, min(2.32, h - .5))
    wall(k, w, h, hole), glazing(k, hole, tint=tint, plain=plain)
    wall_lamp(k, x - side * (half + .25), 1.9)
    if kind == "bare":                                           # its balcony is drawn apart from it
        return k
    if kind == "flat":
        balcony(k, [(-w / 2, -out), *([] if plain else [(0, -out)]), (w / 2, -out)], front, tint, accent=accent)
        if walls:
            fin(k, w / 2, h, out + .06)
    elif kind == "bow":
        balcony(k, bow(w - .2, out + .5, n=6 if plain else 8), front, tint, accent=accent)
    else:
        balcony(k, [(hole[0] - .2, 0), (hole[0] - .2, -.34), (hole[2] + .2, -.34), (hole[2] + .2, 0)], "bars", tint, .14)
    return k


def _window(k, w, h, plain):
    """A window with a sill and a flat hood: bathrooms, corridors, backs. 50 triangles."""
    hole = (-.75, .85, .75, 2.35)
    wall(k, w, h, hole, .18), glazing(k, hole, .11, plain=plain)
    blocks(k, "smooth", [(-.9, -.1, .75), (-.9, -.14, 2.4)], [(.9, 0, .85), (.9, 0, 2.5)], "klrtb", WHITE)
    return k


def porthole(w, h, r=.62):
    """A bay with a round window in a white ring, as on a ship: stair towers and corridors. 90 triangles."""
    k, a = kit(f"porthole{w}{h}"), np.linspace(0, 2 * np.pi, 17)
    hole = np.column_stack([r * np.cos(a), 1.6 + r * np.sin(a)])
    p, t = fill([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], [hole[:-1]])
    k.put("stucco", np.column_stack([p[:, 0], np.zeros(len(p)), p[:, 1]]), t, np.repeat([(0, -1., 0)], len(p), 0), tint="clean")
    rim = lambda far, y: np.column_stack([far * np.cos(a), np.full(17, float(y)), 1.6 + far * np.sin(a)])
    k.grid("smooth", np.stack([rim(r + .16, 0), rim(r + .13, -.09), rim(r, -.07), rim(r, .14)]), tint=WHITE)
    (u0, v0, u1, v1), q = _cells(("gap",), TALL)[0], rim(r, .13)
    uv = np.column_stack([u0 + (u1 - u0) * (.5 + q[:, 0] / r * .48), v0 + (v1 - v0) * (.5 + (q[:, 2] - 1.6) / r * .3)])
    k.put("atlas_rooms", q[:-1], [(0, j, j + 1) for j in range(1, 15)], np.repeat([(0, -1., 0)], 16, 0), uv[:-1], tint="clean", fade=.4)
    return k


def arched(w, h, r, spring, out=.34, tint=WHITE, door=True, fan=True, n=11):
    """A bay with a round-headed French window, its fanlight and a shelf for a balcony: the top storeys and the bridge. 200 triangles."""
    k = kit(f"arched{w}{h}")
    a = np.linspace(0, np.pi, n)
    low = 0. if door else .9
    hole = [(-r, low), (r, low), *zip(r * np.cos(a), spring + r * np.sin(a))]
    shape, cut = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], [hole]
    if door:                                                     # the opening reaches the floor: a notch, not a hole
        shape, cut = [(-w / 2, 0), (-r, 0), *hole[:1:-1], (r, 0), *shape[1:]], []
    p, t = fill(shape, cut)
    k.put("stucco", np.column_stack([p[:, 0], np.zeros(len(p)), p[:, 1]]), t, np.repeat([(0, -1., 0)], len(p), 0), tint="clean")
    _ring(k, hole, .16, tint), _jamb(k, hole, .22, tint)
    k.frame = (-r, low, r, spring + r)
    cut = np.linspace(-r, r, 3)
    for p, q in zip(cut, cut[1:]):
        k.panes.append((p, low + .05, q, spring, .2))
        blocks(k, "smooth", [(p, .17, low), (q - .05, .17, low)], [(p + .05, .22, spring), (q, .22, spring)], "k", tint)
    k.quads("smooth", [[(-r, .165, z0), (r, .165, z0), (r, .165, z1), (-r, .165, z1)] for z0, z1 in ((low, low + .1), (spring - .05, spring + .05))], tint=tint)
    k.quads("smooth", [[(-r, 0, low), (r, 0, low), (r, .22, low), (-r, .22, low)]], tint=tint)
    if fan:
        _fan(k, r, spring, tint, n if fan == "plain" else 9, fan != "plain")
    if door:
        balcony(k, [(-r - .25, 0), (-r - .25, -out), (r + .25, -out), (r + .25, 0)], "bars", tint, .18)
    return k


def _ring(k, hole, wide, tint, out=.07):
    """A raised band up both sides of an arched opening and round its head: its face and its outer edge."""
    near = np.array([hole[1], *hole[2:], hole[0]], float)
    mid, r = np.array([0, near[1, 1]]), near[0, 0]
    far = np.where(near[:, 1:] > mid[1], mid + (near - mid) * (1 + wide / r), near * (1 + wide / r, 1))
    up = lambda p, y: np.column_stack([p[:, 0], np.full(len(p), y), p[:, 1]])
    k.grid("smooth", np.stack([up(far, -out), up(near, -out)]), np.broadcast_to((0, -1., 0), (2, len(near), 3)), tint=tint)
    k.grid("smooth", np.stack([up(far, 0), up(far, -out)]), tint=tint)
    if near[0, 1] > 0:          # a window's has two feet, which one sees from the street
        feet = [[(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], -out, b[1]), (a[0], -out, a[1])] for a, b in ((near[0], far[0]), (far[-1], near[-1]))]
        k.quads("smooth", feet, tint=tint)


def _jamb(k, hole, deep, tint):
    """The inside of an arched opening, seen from before it."""
    p = np.array([hole[1], *hole[2:], hole[0]], float)
    up = lambda y: np.column_stack([p[:, 0], np.full(len(p), y), p[:, 1]])
    way = np.gradient(p, axis=0)
    n = unit(np.column_stack([-way[:, 1], np.zeros(len(p)), way[:, 0]]))
    k.grid("smooth", np.stack([up(-.07), up(deep)]), np.stack([n, n]), tint=tint)


def _fan(k, r, spring, tint, n=9, bars_=True):
    """The glass over an arched door is a fan of dark panes with bars like a shell."""
    a = np.linspace(0, np.pi, n)
    rim = np.column_stack([r * np.cos(a), np.full(n, .2), spring + r * np.sin(a)])
    (u0, v0, u1, v1), p = _cells(("dark",), TALL)[0], np.array([(0, .2, spring), *rim])
    uv = np.column_stack([u0 + (u1 - u0) * (.5 + p[:, 0] / r / 2.2), v1 - (v1 - v0) * .3 * (1 - (p[:, 2] - spring) / r)])
    k.put("atlas_rooms", p, [(0, j, j + 1) for j in range(1, n)], unit(np.column_stack([p[:, 0] * .03, -np.ones(n + 1), (p[:, 2] - spring) * .05])), uv, tint="#b9cfd2", fade=.99)
    for p in rim[1:-1:2] if bars_ else ():
        side = unit(np.array([p[2] - spring, 0, -p[0]])) * .02
        mid = np.array([0, .17, spring])
        k.quads("smooth", [[mid - side, mid + side, p * (1, 0, 1) + (0, .17, 0) + side, p * (1, 0, 1) + (0, .17, 0) - side]], n=np.repeat([(0, -1., 0)], 4, 0), tint=tint)


# what guests put on their balconies ------------------------------------------------------------------------------------------------

def chairs(tint=WHITE, plain=False):
    """Two low chairs and a table, good from ten metres off. 84 triangles, plain 44."""
    k = kit("chairs")
    if plain:
        for s in (-1, 1):
            blocks(k, "smooth", [(s * .75 - .28, -.95, .1), (s * .75 - .28, -.42, .4)], [(s * .75 + .28, -.4, .4), (s * .75 + .28, -.36, .95)], "klrtf", tint)
        blocks(k, "smooth", [(-.22, -.83, 0)], [(.22, -.47, .46)], "klrtf", tint)
        return k
    for s in (-1, 1):
        blocks(k, "smooth", [(s * .75 - .28, -.95, .34), (s * .75 - .28, -.42, .4)], [(s * .75 + .28, -.4, .4), (s * .75 + .28, -.36, .95)], "klrtbf", tint)
        blocks(k, "smooth", [(s * .75 - .3, -.93, 0), (s * .75 + .24, -.93, 0)], [(s * .75 - .24, -.405, .55), (s * .75 + .3, -.405, .55)], "klrtf", tint)
    blocks(k, "smooth", [(-.24, -.85, .42)], [(.24, -.45, .46)], "klrtbf", tint), blocks(k, "smooth", [(-.04, -.69, 0)], [(.04, -.61, .42)], "klrf", tint)
    return k


def towel(y=-1.35, high=1.02, wall=False):
    """A beach towel over the rail, or over the top of a solid wall whose outer edge is at y. 16 triangles."""
    k, w = kit("towel"), .36
    line = [(y - .065, high - .62), (y - .06, high - .3), (y - .05, high + .005), (y + .07, high + .005), (y + .075, high - .4)]
    if wall:
        line = [(y - .05, high - .6), (y - .045, high - .3), (y - .035, high + .014), (y + .19, high + .014), (y + .2, high - .4)]
    net = np.array([[(x, b, c) for x in (-w, w * .1, w)] for b, c in line])
    k.grid("canvas", net, tint="clean")
    return k


def greenery(leaf, spots=(-.9, 0, .9), long=.75, trough=None):
    """A trough of trailing green on the edge of a balcony: sheets of leaves hanging from spots, others standing up. leaf is its place in the foliage picture.
    trough is the colour of the box itself, where it stands on a wall and can be seen."""
    k, (u0, v0, u1, v1) = kit("green"), leaf
    uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for j, x in enumerate(spots):
        for y0, z0, y1, z1, turn in ((-.28, -long * (1 - .35 * (j % 2)), -.12, .2, 1), (-.02, .0, -.3, .4 + .12 * (j % 3), 0), (.1, .0, .05, .45, 0)):
            y0, y1 = y0 - .023 * j, y1 - .017 * j
            q = [(x - .55, y0, z0), (x + .55, y0, z0), (x + .55, y1, z1), (x - .55, y1, z1)]
            k.quads("atlas_leaves", [q], uv[::-1] if turn else uv, np.repeat([(0, -.8, .6)], 4, 0), tint="#cfd8b8")
    if trough:
        blocks(k, "smooth", [(min(spots) - .42, -.1, .0)], [(max(spots) + .42, .12, .19)], "klrftb", trough)
    return k


def weeps(wide=.5, long=1.5):
    """Rain running down from the end of a slab."""
    from parts.wear import stain
    k = kit("weep")
    stain(k, "drip", 0, 0, wide, long, .5)
    return k


# long lines ----------------------------------------------------------------------------------------------------------------------

def belt(m, path, z, h, out, kind="string", tint=WHITE, closed=False, ends=True):
    """A plain moulding along a path of (x, y) with the building on its left."""
    moulding(m, path, kind, z=z, h=h, out=out, stuff="smooth", tint=tint, joint=0, steps=1, closed=closed, ends=ends and not closed)


def parapet(m, path, z, high=.9, thick=.25, paint=CORAL, coping=WHITE, closed=True):
    """A low wall round a flat roof, its outer face on the path. 24 triangles for each straight piece, and its coping."""
    p = np.asarray(path, float)
    ring = np.vstack([p, p[:1]]) if closed else p
    for a, b in zip(ring, ring[1:]):
        with m.along(a, b, z):
            long = np.hypot(*(b - a))
            cut = np.linspace(0, long, max(2, round(long / 4.5)) + 1)
            strip(m, "stucco", np.column_stack([cut, np.zeros(len(cut))]), 0, high, paint), strip(m, "stucco", [(long, thick), (0, thick)], 0, high, paint)
    for a, b, turn in () if closed else ((p[0], p[1], -1), (p[-1], p[-2], 1)):
        with m.along(a, b, z):
            inner = -thick * turn
            m.quads("stucco", [[(0, max(inner, 0), 0), (0, min(inner, 0), 0), (0, min(inner, 0), high), (0, max(inner, 0), high)]], tint=paint)
    belt(m, path, z + high, .14, .07, "cap", coping, closed)
    for a, b in zip(ring, ring[1:]):
        with m.along(a, b, z + high):
            long = np.hypot(*(b - a))
            m.quads("smooth", [[(0, -.064, .1325), (long, -.064, .1325), (long, 0, .153), (0, 0, .153)], [(0, 0, .153), (long, 0, .153), (long - thick, thick + .05, .165), (thick, thick + .05, .165)],
                                  [(long, thick + .05, -.001), (0, thick + .05, -.001), (thick, thick + .05, .165), (long - thick, thick + .05, .165)]], tint=coping)

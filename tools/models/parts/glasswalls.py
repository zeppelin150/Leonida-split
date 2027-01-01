"""Glass walls and long low windows for modern houses and offices, and the rooms behind them at their true size: a squeezed sofa, or the same two palms in every pane, gives a
painted room away.

All in a wall's own frame: x along, z up, outside is -y. modern.py builds whole fronts from these, where chance lets the rooms. Here a plan can say which room is where.
The iron windows of factories and stores are at the end.
"""
import numpy as np

from shop.colour import shade, tint as light
from shop.mesh import unit
from shop.solids import sweep

from .rooms import GROUPS, HALLS, cell, lot, one_room, pane, slice_of
from .walls import aside, reveals

INK, LINEN, STOREY = "#24272b", "#e9e4d8", 2.9          # a storey is from the floor to the ceiling


# what stands round the glass ------------------------------------------------------------------------------------

def bars(m, stuff, rects, y0, y1, hide="", back=False, **look):
    """Many square members at once, each (x0, z0, x1, z1) with its face at y0 and its back at y1. Ten triangles each, less what hide names. The back is left off, as against a wall:
    a frame that one can walk round needs back=True."""
    r = np.asarray(rects, float).reshape(-1, 4)
    if not len(r):
        return
    (a, b, c, d), p, q = r.T, np.full(len(r), y0), np.full(len(r), y1)
    faces = dict(k=((a, p, b), (c, p, b), (c, p, d), (a, p, d)), l=((a, q, b), (a, p, b), (a, p, d), (a, q, d)), r=((c, p, b), (c, q, b), (c, q, d), (c, p, d)),
                 t=((a, p, d), (c, p, d), (c, q, d), (a, q, d)), b=((a, q, b), (c, q, b), (c, p, b), (a, p, b)), f=((c, q, b), (a, q, b), (a, q, d), (c, q, d)))
    m.quads(stuff, np.concatenate([np.stack([np.stack(v, -1) for v in f], 1) for k, f in faces.items() if k not in hide + "f" * (not back)]), **look)


def sash(m, x0, z0, x1, z1, y, stuff="steel", tint="charcoal", parts=2, wide=.06, thick=.07, cross=()):
    """An aluminium window frame split into parts, its face at y. cross lists heights for level bars. Returns the lights left for glass."""
    xs = np.linspace(x0 + wide / 2, x1 - wide / 2, parts + 1)
    rects = [(x0, z0, x1, z0 + wide), (x0, z1 - wide, x1, z1)] + [(x - wide / 2, z0 + wide, x + wide / 2, z1 - wide) for x in xs]
    bars(m, stuff, rects, y, y + thick, tint=tint)
    bars(m, stuff, [(x0 + wide, z - wide / 2, x1 - wide, z + wide / 2) for z in cross], y + .004, y + thick, "lr", tint=tint)
    levels = [z0 + wide] + [z for c in cross for z in (c - wide / 2, c + wide / 2)] + [z1 - wide]
    return [(a + wide / 2, low, b - wide / 2, top) for a, b in zip(xs, xs[1:]) for low, top in zip(levels[::2], levels[1::2])]


def folds(m, a, b, z0, z1, y, tint=LINEN, each=.085):
    """A curtain from a to b seen through the glass, both its edges lying against that; drawn aside it hangs in close folds, drawn right across in wider ones. 2 triangles a fold."""
    count = 2 * max(2, round((b - a) / (each if b - a < 1 else 1.6 * each) / 2))
    xs, deep = np.linspace(a, b, count + 1), np.where(np.arange(count + 1) % 2, .022, .0)
    at = lambda z: np.column_stack([xs, y - deep, np.full(count + 1, z)])
    tone = np.repeat(np.where(np.arange(count) % 2, .72, .82), 4)[:, None]
    m.quads("stucco", np.stack([at(z0)[:-1], at(z0)[1:], at(z1)[1:], at(z1)[:-1]], 1), tint=tone * light(tint))


# rooms as chance has it -----------------------------------------------------------------------------------------

def is_wide(place):
    """Whether a picture is one of those that show a whole room, twice as wide as it is high. The others are made for one window."""
    return abs(place[2] - place[0]) > .2


def true_part(m, place, w, h):
    """As much of a wide picture as one sees of such a room through glass w by h, somewhere in it; any other picture whole."""
    share = min(1., w / (2 * h)) if is_wide(place) else 1.
    with aside(m):
        at = m.rnd(0, 1 - share)
    return slice_of(place, at, at + share)


def look_in(m, lights, whole, y, room="work", drawn=.35, tone=None, place=None):
    """Glass in those lights, looking into one room. drawn is how often there is a blind, let down to some height of its own in each light."""
    place, tone = place or true_part(m, cell(m, room), whole[2] - whole[0], whole[3] - whole[1]), tone or m.rnd(.7, 1.)
    kind, usual = m.pick(("blind", "blind", "shade", "sheer")), m.pick((.2, .35, .5, .8)) if m.chance(drawn) else 0
    cover, full = cell(m, kind), .62 if kind == "shade" else 1.                    # the cloth of a roller blind fills only the top of its picture
    with one_room(m, whole):
        for x0, z0, x1, z1 in lights:
            down = usual and np.clip(usual + m.dice.normal(0, .06), .08, 1) * (z1 - z0)
            if z1 - down - z0 > .02:
                pane(m, place, x0, z0, x1, z1 - down, whole, y, tone)
            if down:
                pane(m, cover, x0, z1 - down, x1, z1, (x0, z1 - max(1.35, down / full), x1, z1), y, min(tone * 1.05, 1.))


def rooms_along(m, count, room, most=4, step=1.4, high=2.5):
    """Splits a row of bays into rooms: (first bay, last bay + 1, its picture, its tone). A wide picture serves two to four bays, or the one that is left at the end.

    step is how wide a bay is and high how high the whole picture stands in it, so that a room shows as much of its picture as is true, and no more. Half of them are
    mirrored, and where two neighbours have the same picture, one shows another part of it.
    """
    out, at, last, middle = [], 0, None, 0.
    while at < count:
        place, long, share = cell(m, room), 1, 1.
        if is_wide(place):
            long = min(m.pick(range(2, most + 1)), count - at)
            share = min(1., long * step / (2 * high) * m.rnd(.92, 1.08))
        a, turned = m.rnd(0, 1 - share), m.chance(.5)
        if place == last:
            place = _another(m, room, place)
            a = a if place != last else 0. if middle > .5 else 1 - share
        out.append((at, at + long, slice_of(place, *((a, a + share) if turned else (a + share, a))), m.rnd(.68, 1.)))
        at, last, middle = at + long, place, a + share / 2
    return out


def _another(m, room, place):
    """A picture out of the same group, and just as wide, for a room whose neighbour has this one. There may be none: then it is this one."""
    with aside(m):
        rest = [c for c in (cell(m, name) for name in GROUPS.get(room, ())) if c != place and is_wide(c) == is_wide(place)]
        return m.pick(rest) if rest else place


# rooms as a plan has it -----------------------------------------------------------------------------------------

def planned(m, plan, edges, low, high):
    """What lies behind a row of sheets of glass: for each sheet its room's place in the pictures, the rectangle the whole picture would fill, and its tone.

    plan names the rooms from left to right as (picture, sheets, where in it they begin, as a share of its width); a minus before the name turns one round. edges are the
    ends of the sheets, low and high the floor and the ceiling. A picture is twice as wide as it is high, and only a room longer than that stretches it. The last room takes
    the sheets that the plan leaves over.
    """
    out, last = [], len(edges) - 1
    for k, (name, sheets, start) in enumerate(plan):
        sheets = last if k == len(plan) - 1 else sheets
        a, b = edges[len(out)], edges[min(len(out) + sheets, last)]
        full = max(2 * (high - low), b - a)
        left = a - min(start, 1 - (b - a) / full) * full
        place = slice_of(cell(m, name.strip("-")), *((1, 0) if name[0] == "-" else (0, 1)))
        out += [(place, (left, low, left + full, high), m.rnd(.8, 1.))] * min(sheets, last - len(out))
    return out


def behind(m, lights, seen, y, rows=1):
    """Glass in those lights, so many to a sheet, each looking into its sheet's room, as planned gives them, or into the same one in the storey it stands in. 2 triangles each."""
    for k, (place, whole, tone) in enumerate(seen):
        with one_room(m, whole):                                 # its sheets light up together at night
            for one in lights[k * rows:(k + 1) * rows]:
                mid, storey = (one[1] + one[3]) / 2, whole[3] - whole[1] + .3             # a slab is .3 thick
                up = max(0, (mid - whole[1]) // storey) * storey
                if mid > whole[3] + up:                          # before the slab itself the glass is dark
                    m.quads("gloss", [[(one[0], y, one[1]), (one[2], y, one[1]), (one[2], y, one[3]), (one[0], y, one[3])]], tint="#20262a")
                else:
                    pane(m, place, *one, (whole[0], whole[1] + up, whole[2], whole[3] + up), y, tone)


def glass_wall(m, x0, x1, z0, z1, count, plan, y=.12, tint=INK, cross=(), storey=None, wide=.05, curtains=(), linen=LINEN, jambs="", jamb="white", handle=True):
    """Count sheets of glass between thin frames, looking into the rooms of plan, a list as planned takes it. 35 triangles a sheet.

    storey is the floor and the ceiling in there, where the glass doesn't reach from one to the other; glass over several storeys wants a level bar at every ceiling. cross lists
    heights for those. curtains hang from one place to another, both counted in sheets. jambs are the sides, l, r or t for its head, where it meets a wall whose thickness
    shows, in the paint jamb: left and right the hole in that wall is three centimetres wider than the glass.
    """
    lights, edges = sash(m, x0, z0, x1, z1, y - .07, "steel", tint, count, wide, .08, cross), np.linspace(x0, x1, count + 1)
    if jambs:
        reveals(m, [(x0 - .029, z0, x1 + .029, z1)], y, "stucco", jamb, sides=jambs)
        ends = [(x0 - .029, x0)] * ("l" in jambs) + [(x1, x1 + .029)] * ("r" in jambs)
        m.quads("steel", [[(a, y - .01, z0), (b, y - .01, z0), (b, y - .01, z1), (a, y - .01, z1)] for a, b in ends], tint=tint)
    behind(m, lights, planned(m, plan, edges, *(storey or (z0, z1))), y - .03, len(cross) + 1)
    for a, b in np.interp(curtains, np.arange(count + 1), edges):
        folds(m, a + .03, b - .03, z0 + .05, z1 - .06, y - .036, linen)
    if handle:                                                   # on the sheet that slides
        x = edges[count // 2] + wide / 2 + .03
        m.quads("steel", [[(x, y - .1, z0 + .9), (x + .03, y - .1, z0 + .9), (x + .03, y - .1, z0 + 1.35), (x, y - .1, z0 + 1.35)]], tint="silver")


def low_window(m, x, z, w, h, count, plan, storey, tint=INK, sill="white", deep=.24):
    """A long low window in a wall, set back behind a sill that throws off water: w by h from x on, its foot at z. storey is the floor and the ceiling of what lies behind, so
    that one sees what is above the sill and no more. 30 triangles a sheet and 60 over."""
    reveals(m, [(x, z, x + w, z + h)], deep, "stucco", sill, sides="lrt")
    sweep(m, "stone", [(-deep, -.07), (.07, -.07), (.07, -.045), (.09, -.045), (.09, -.01), (-deep, .035)], [(x - .06, 0, z), (x + w + .06, 0, z)], tint=sill, cut=3.)
    glass_wall(m, x, x + w, z + .03, z + h, count, plan, deep - .03, tint, storey=storey, wide=.055, handle=False)


def single(m, room, w, h, y=0., floors=(0.,)):
    """The glass of one window, drawn about the middle of its foot: of a wide picture it shows what one would see of such a room from there. 2 triangles.

    room may say where in the picture that is, as (picture, share of its width). floors are the heights of the house's floors: it looks into the storey it stands in.
    """
    name, start = room if isinstance(room, tuple) else (room, None)
    place, tone, frame = cell(m, name), m.rnd(.75, 1.), (-w / 2, 0, w / 2, h)
    if name in HALLS:
        low = max((f for f in floors if f < m.moved[2] + .3), default=m.moved[2]) - m.moved[2]
        full = 2 * max(STOREY + .2, h - low)
        left = -w / 2 - (m.rnd(0, 1 - w / full) if start is None else start) * full
        frame = left, low, left + full, low + full / 2
    pane(m, place, -w / 2, 0, w / 2, h, frame, y, tone)


def gable_glass(m, x0, x1, z0, z1, y=0., left="#e6dccb", right="#e6dccb", wall="#e6dccb"):
    """The three-cornered glass under a fold of a roof: from below one sees the painted ceiling go on inside, its two sides in the paints left and right, and the top of the far
    wall. 5 triangles."""
    (u0, v0, u1, v1), mid, half, high = cell(m, "suite"), (x0 + x1) / 2, (x1 - x0) / 2, z1 - z0
    p = np.array([(x, y, z) for x, z in ((x0, z0), (x1, z0), (mid, z1), (mid - .6 * half, z0), (mid + .6 * half, z0), (mid, z0 + .6 * high))])
    across, up = (p[:, 0] - x0) / (x1 - x0), (p[:, 2] - z0) / high
    uv = np.column_stack([u0 - 1 + (u1 - u0) * (.16 + .2 * across), v0 + (v1 - v0) * (.72 + .24 * up)])          # a piece of bare plaster
    n = unit(np.column_stack([.06 * (across - .5), np.full(6, -1.), .02 - .04 * up]))                         # large sheets belly out a little
    for corners, paint in (((0, 3, 5, 2), left), ((4, 1, 2, 5), shade(right, .68)), ((3, 4, 5), wall)):
        k = list(corners)
        m.put("atlas_halls", p[k], [(0, j, j + 1) for j in range(1, len(k) - 1)], n[k], uv[k], tint=paint, fade=lot(m, (x0, z0, x1, z1)))


# iron windows ---------------------------------------------------------------------------------------------------

def iron_window(m, x=0., z=1., w=2.4, h=1.8, y=.12, each=(.46, .5), tint="#3f4a48", glass="#a9c4bd", blind=.2, gone=.05, tip=24., room=None, plain=False):
    """A factory's iron window of small panes, about as large as each, set y behind the face of a wall in a hole that is there already: x its middle, z its foot. Some panes
    are painted over or mended with board (blind is their share), some are out (gone), and the light in the middle stands open by tip degrees, 0 for shut. room: a name from
    rooms.py puts a painted room behind the glass, and then the wall must be .4 thick or closed behind it; None lets one look through into a hall that has an inside.
    250 triangles for 5 by 4 panes, plain 140."""
    nx, nz = (max(2, round(long / one)) for long, one in zip((w, h), each))
    xs, zs, whole = np.linspace(-w / 2, w / 2, nx + 1), np.linspace(0, h, nz + 1), (-w / 2, 0, w / 2, h)
    (i, p), (j, q) = opens = _opening(nx, nz) if tip and not plain else ((nx, nx), (nz, nz))
    with m.at(x, y, z):
        bars(m, "iron", [(-w / 2, 0, .05 - w / 2, h), (w / 2 - .05, 0, w / 2, h)], 0, .05, back=True, tint=tint)
        bars(m, "iron", [(.05 - w / 2, 0, w / 2 - .05, .05), (.05 - w / 2, h - .05, w / 2 - .05, h)], 0, .05, "lr", back=True, tint=tint)
        _muntins(m, xs, zs, *opens, tint, plain), _glazed(m, _shut(xs, zs, *opens), whole, glass, blind, gone, room)
        if i < nx:
            _tipped(m, xs[i:p + 1], zs[j:q + 1], tip, whole, glass, tint, room)


def _opening(nx, nz):
    """Which panes the light has that opens: two by two about the middle where there are enough, as (from, to) across and up."""
    wide, high = 1 + (nx > 3), 1 + (nz > 3)
    i, j = (nx - wide) // 2, (nz - high + 1) // 2
    return (i, i + wide), (j, j + high)


def _shut(xs, zs, across, up):
    """The panes that don't open, as (x0, z0, x1, z1)."""
    return [(a, b, c, d) for k, (a, c) in enumerate(zip(xs, xs[1:])) for n, (b, d) in enumerate(zip(zs, zs[1:])) if not (across[0] <= k < across[1] and up[0] <= n < up[1])]


def _pieces(k, at, ends, gap):
    """A thin bar whole, or in two pieces where it is the k-th and the light that opens lies in its way."""
    return [(ends[0], ends[gap[0]]), (ends[gap[1]], ends[-1])] if at[0] < k < at[1] else [(ends[0], ends[-1])]


def _muntins(m, xs, zs, across, up, tint, plain):
    """The thin bars between the panes, in the light form a strip before the glass and one behind it. across and up say which of the panes open."""
    upright = [(xs[k] - .014, a, xs[k] + .014, b) for k in range(1, len(xs) - 1) for a, b in _pieces(k, across, zs, up)]
    level = [(a, zs[k] - .014, b, zs[k] + .014) for k in range(1, len(zs) - 1) for a, b in _pieces(k, up, xs, across)]
    (a, b, hide), (c, d, ends) = ((.023, .027, "lrtb"), (.0235, .0265, "lrtb")) if plain else ((.004, .046, ""), (.009, .041, "lr"))
    bars(m, "iron", upright, a, b, hide, back=True, tint=tint), bars(m, "iron", level, c, d, ends, back=True, tint=tint)


def _glazed(m, panes, whole, glass, blind, gone, room):
    """What is in the panes of an iron window: glass, paint, board or nothing."""
    with one_room(m, whole):
        place, tone = true_part(m, cell(m, room), whole[2], whole[3]) if room else None, m.rnd(.7, 1.)
        for a, b, c, d in panes:
            q, throw = np.array([(a, .025, b), (c, .025, b), (c, .025, d), (a, .025, d)]), m.rnd()
            if throw < blind:
                look = dict(tint=m.pick(("#c9cdbf", "#b9c4b4", "#8fa39b", "#d9d3bd", "#a08a6a")))
                m.quads("gloss", [q] if room else [q, q[::-1]], **look)
            elif room:
                pane(m, place, a, b, c, d, whole, .025, tone * (.45 if throw < blind + gone else 1.))
            elif throw > blind + gone:
                m.quads("glass", [q, q[::-1]], tint=glass, fade=.4)


def _tipped(m, xs, zs, tip, whole, glass, tint, room):
    """The light that turns about its middle, its head inwards, and what one sees past it."""
    (a, b), (c, d) = (xs[0] + .016, xs[-1] - .016), (zs[0] + .016, zs[-1] - .016)
    if room:                                                     # as far past its edges as one can look beside it
        u, v, r, s = (np.clip(at, *ends) for at, ends in ((xs[0] - .4, whole[::2]), (zs[0] - .4, whole[1::2]), (xs[-1] + .4, whole[::2]), (zs[-1] + .4, whole[1::2])))
        with one_room(m, whole):
            pane(m, true_part(m, cell(m, room), whole[2], whole[3]), u, v, r, s, whole, .24, .5)
    with m.at((a + b) / 2, .025, (c + d) / 2, tip=-tip):
        u, v = (b - a) / 2, (d - c) / 2
        bars(m, "iron", [(-u, -v, .025 - u, v), (u - .025, -v, u, v)], -.016, .016, back=True, tint=tint)
        bars(m, "iron", [(.025 - u, -v, u - .025, .025 - v), (.025 - u, v - .025, u - .025, v)], -.016, .016, "lr", back=True, tint=tint)
        bars(m, "iron", [(x - .012, .025 - v, x + .012, v - .025) for x in xs[1:-1] - (a + b) / 2], -.014, .014, "tb", back=True, tint=tint)
        q = np.array([(-u, 0, -v), (u, 0, -v), (u, 0, v), (-u, 0, v)])
        m.quads("glass", [q, q[::-1]], tint=glass, fade=.4)

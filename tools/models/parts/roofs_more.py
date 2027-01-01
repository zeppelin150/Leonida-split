"""More roofs: shakes, towers, domes, dormers, cupolas, wings with valleys, curved porch roofs, flat roofs with what belongs to them. Palm leaf is in thatch.py.
Once this is imported, the roofs in roofs.py also take the finishes "shake" and "patched". Whole roofs stand about the middle of a building
as they do there and give back their slopes for rooftop.spread; what stands in a roof looks out to -y, with the slope rising behind it."""
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import arch, circle, oblong, span
from shop.solids import beam, box, floor, lathe, post, sweep

from . import porch, roofs, walls
from .names import Names
from .rooftop import puddle, spots
from .roofs_small import POLE, canvas, patched          # noqa: F401  they stood here once, and people look for them here, as for those from thatch
from .sheets import LEAD
from .thatch import CANE, DOWN, STRAW, _hanging, _lump, _net, _rake, _run, between, fringe, palapa, thatch          # noqa: F401
from .wear import STREAKS, band, stain, weathered
from .windows import Window, slats

# shakes ----------------------------------------------------------------------------------------------------------------

def shake(m, flat, tint=None, age=.5, step=.2, thick=.018, wide=(.09, .24)):
    """Split wooden shakes, no two alike, over dark felt. 1,300 triangles for ten square metres."""
    for part in roofs.pieces(flat):
        floor(m, "dark", part, 0, cut=2., tint=(.45, .45, .45))
    faces, butts, tones, rows, y1 = [], [], [], [], flat[:, 1].max()
    for low in np.arange(flat[:, 1].min(), y1 - .03, step):
        top = min(low + step * 1.08, y1)
        foot, head = (span(flat, y) or (0, 0) for y in (low + 1e-4, top - 1e-4))
        x, end, trim = min(foot[0], head[0]), max(foot[1], head[1]), _trimmed(foot, head)
        rows.append(len(faces))
        while x < end - .01:
            to = min(x + m.rnd(*wide), end)
            (p, q), (s, r) = ((max(x, a), min(to - .006, b)) for a, b in (foot, head))
            y, h = low - m.rnd(0, .03), thick + m.rnd(0, .008) + m.rnd(.01, .03) * m.chance(age * .06)
            if q > p + .005 and not m.chance(age * .012):
                (p, q), (s, r) = trim(p, q, 0), trim(min(r, s), max(r, s), 1)
                faces.append([(p, y, h), (q, y, h), (r, top, .004), (s, top, .004)])
                butts.append([(p, y, 0), (q, y, 0), (q, y, h), (p, y, h)])
                tones.append(weathered(m, tint, .09) * light(m.pick(("#dcd5ca", "#d3c8b8", "#c9bba8", "#bfae98", "#b3a594", "#9d8f80"))))
            x = to
    faces, tone, slide = np.array(faces), np.repeat(np.array(tones), 4, 0), np.repeat(m.dice.uniform(0, 5, (len(faces), 1, 2)), 4, 1)
    m.quads("bare", faces, faces[..., 1::-1] + slide, tint=tone)
    m.quads("bare", butts, np.array(butts)[..., ::2] + slide, tint=tone * .55)
    _flanks(m, faces, tone[::4] * .55, set(rows))


def _trimmed(foot, head, by=.045):
    """What cuts a shake, which lies from p to q along the foot of its row (0) or its head (1), to end a little before a hip: its lifted foot would come out
    through the strip that lies over one. foot and head say from where to where the row goes there."""
    near, far = by * (head[0] - foot[0] > .02), by * (foot[1] - head[1] > .02)

    def cut(p, q, at):
        a, b = (foot, head)[at]
        p = min(max(p, a + near), b - far - .005)
        return p, max(min(q, b - far), p + .005)
    return cut


def _flanks(m, faces, tone, first):
    """The sides of the shakes that stand higher than the one beside them, or beside a gap: one would look in under them from along the roof."""
    some = []
    for k, (p, q, r, s) in enumerate(faces):
        for by, a, b, turn in ((k - 1, p, s, 1), (k + 1, q, r, -1)):
            if (k if by < k else by) in first or by == len(faces):
                continue                     # at the end of its row lies a cap or a board
            near = abs(faces[by][1 if by < k else 0][0] - a[0]) < .02
            if a[2] - faces[by][0][2] * near > .006:
                some.append((k, [(a[0], a[1], 0), a, b][::turn], (-turn, 0, 0)))
    if some:
        which, p, n = zip(*some)
        p = np.array(p).reshape(-1, 3)
        m.put("bare", p, np.arange(len(p)).reshape(-1, 3), np.repeat(n, 3, 0), p[:, 1:], tint=np.repeat(tone[list(which)], 3, 0))


# towers -------------------------------------------------------------------------------------------------------

def finial(m, z=0., kind="ball", tint=None, size=1., stuff="brass"):
    """What a pointed roof ends in: ball, spike, urn, or None for nothing. 150 triangles."""
    shapes = Names("finials", dict(ball=[(.05, -.05), (.05, .02), (.022, .05), (.022, .16), (.05, .185), (.075, .235), (.05, .285), (.012, .31), (.008, .42), (0, .43)],
                  spike=[(.06, -.05), (.06, .03), (.03, .06), (.045, .12), (.02, .17), (.014, .5), (0, .62)],
                  urn=[(.07, -.05), (.07, .02), (.03, .06), (.085, .16), (.09, .22), (.05, .29), (.03, .31), (.045, .35), (0, .43)]))
    if kind:
        lathe(m, stuff, np.array(shapes[kind]) * size, 0, 0, z, 9, limit=50, tint=tint or ("gold" if stuff == "brass" else None))


def spire(m, r=1.5, rise=2.2, sides=8, finish="seam", tint="silver", trim="white", over=.22, flare=0., knob="ball", cap=None, **how):
    """A pointed roof for a tower whose walls are r from its middle and end at 0: four sides make a pyramid, more than twelve a smooth cone.
    flare (0 to 1) sweeps the foot out, cap paints the hips. Eight sides in sheet metal: 1,400 triangles, with plain=True 700; a cone: 1,000."""
    out, low = (r + over) / math.cos(math.pi / sides), .1 - over * rise / r * (1 - flare)
    if sides > 12:
        return _round_spire(m, r + over, low, rise + .1, tint, trim, knob, flare)
    ring = lambda far, z: np.c_[circle(far, sides, first=180 / sides), np.full(sides, z)]
    rings = [ring(out, low)] + ([ring(out * .6, low + (rise + .1 - low) * (.4 - .22 * flare))] if flare else []) + [ring(0, rise + .1)]
    for k, (foot, top) in enumerate(zip(rings, rings[1:])):
        planes = _faces(foot, top, 3 if k == len(rings) - 2 else 4)
        for j, p in enumerate(planes):
            roofs.cover(m, finish, p, tint, **how)
            _edge(m, finish, j, foot, top, planes, cap or tint)
            if k == 0:
                roofs.fascia(m, p[0], p[1], .13, tint=trim, **roofs.Style(finish).edge)
        how = {**how, "real": False} if finish == "claytile" else how        # only the lowest tiles show their ends
    floor(m, "paint", rings[0][:, :2], low - .09, cut=1.2, flip=True, tint=trim)
    finial(m, rise + .13, knob)


def _edge(m, finish, j, foot, top, planes, tint):
    """The cap over one edge of a pyramid. They lie on one another at the top, none quite in the plane of the next."""
    up = (0, 0, .008 * (2 if j and j % 2 == 0 and j == len(foot) - 1 else j % 2))
    roofs.cap(m, finish, foot[j] + up, top[j] + up, roofs.normal(planes[j - 1]), roofs.normal(planes[j]), tint, .09)


def _faces(foot, top, corners):
    """The sides of a pyramid between one ring of points and the next."""
    return [[foot[j], foot[(j + 1) % len(foot)], top[(j + 1) % len(foot)], top[j]][:corners] for j in range(len(foot))]


def _round_spire(m, r, low, top, tint, trim, knob, flare):
    t = np.linspace(0, 1, 7)
    line = np.stack([r * ((1 - t) + flare * .5 * (1 - t) ** 3 - flare * .5 * (1 - t) ** 1), low + (top - low) * t], -1)
    _ribbed(m, line, "seam", tint, 14, 26)
    lathe(m, "gloss", [(0, low - .1), (r * .97, low - .1), (r * .97, low - .005), (r, low)], seg=26, tint=trim)
    finial(m, top + .02, knob)


def _ribbed(m, line, stuff, tint, ribs, seg, high=.022):
    """A turned skin with raised seams running up it, and what the rain has washed down it from the top."""
    lathe(m, stuff, line, seg=seg, limit=60, tint=tint)
    way = unit(np.gradient(line, axis=0))
    for a in np.arange(ribs) * 2 * np.pi / ribs:
        out, side = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        p, n = line[:, :1] * out + line[:, 1:] * (0, 0, 1), way[:, 1:] * out - way[:, :1] * (0, 0, 1)
        half = np.minimum(.014, line[:, :1] * .1)
        m.grid(stuff, np.stack([p - side * half - n * .004, p + n * high, p + side * half - n * .004], 1), None, tint=tint)
    for k in range(seg):
        rows, u, fade = np.arange(int(m.rnd(0, len(line) * .6)), len(line) - 1), m.rnd(), m.rnd(-.3, .7)
        if fade > .08:
            p = [[(r * math.cos(a), r * math.sin(a), z) for a in (np.arange(2) + k) * 2 * np.pi / seg] for r, z in line[rows] + way[rows][:, ::-1] * (.005, -.005)]
            m.grid("atlas_grime", p, None, [[(u, v), (u + .05, v)] for v in np.linspace(STREAKS[0] + .004, STREAKS[1] - .004, len(rows))], fade=fade)


DOMES = Names("domes", dict(low=[(math.cos(a), .42 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 9)], half=[(math.cos(a), math.sin(a)) for a in np.linspace(0, math.pi / 2, 11)],
             onion=[(1, 0), (1.1, .14), (1.17, .32), (1.13, .55), (.96, .8), (.72, 1.), (.48, 1.18), (.28, 1.36), (.14, 1.58), (.05, 1.86), (0, 1.9)],
             bell=[(1, 0), (.93, .05), (.84, .13), (.76, .26), (.7, .45), (.62, .66), (.48, .86), (.28, 1.), (0, 1.08)]))


def dome(m, r=1.4, kind="half", tint="white", stuff="seam", ribs=12, knob="ball", seg=24, trim=None):
    """A round roof on a tower whose walls are r from its middle, standing on 0: low, half, onion or bell. 1,300 to 1,500 triangles, without ribs (ribs=0) 850."""
    line = np.array(DOMES[kind]) * r
    _ribbed(m, line, stuff, tint, ribs, seg) if ribs else lathe(m, stuff, line, seg=seg, limit=60, tint=tint)
    lathe(m, "gloss", [(r * .9, -.1), (r * 1.03, -.1), (r * 1.06, -.06), (r * 1.06, -.02), (r * 1.01, .015), (r * .97, .02)], seg=seg, tint=trim or tint)
    finial(m, line[-1, 1] + .03, knob, size=max(.7, min(1.6, r * .7)))


# roofs that run into roofs ------------------------------------------------------------------------------------

VALLEYS = dict(claytile=(.112, .05), shingle=(.022, .018), shake=(.036, .036), patched=(.038, .044))          # how high at the sides, and in the middle
VALLEYS.update(paletile=VALLEYS["claytile"], stepped=VALLEYS["patched"], paleshingle=VALLEYS["shingle"], tin=VALLEYS["shingle"])
VALLEYS.update(corrugated=(-.002, -.004), milky=(-.002, -.004))          # below the sheets, or it would fill their hollows with slivers of itself


def valley(m, a, b, left, right, finish="seam", wide=.16, tint=None):
    """The gutter where two slopes meet, from its foot a up to b, laid over the cut ends: bare metal, or painted with tint. left and right are the
    slopes' outward ways; the right one is the smaller roof, whose ridge ends at b and narrows the gutter there. Between the ribs of seam, copper and crimp
    it lies flat on the sheets, for over them it looked like a loose flap from the street. 16 to 32 triangles,
    in clay 50 a metre."""
    a, b, clay = np.asarray(a, float), np.asarray(b, float), finish in ("claytile", "paletile")
    way, top = unit(b - a), unit(left + right)
    high, mid = VALLEYS.get(finish, (.006, .004))
    line = np.concatenate([between(a, b - way * .22, .18 if clay else 1.2, 2), [b]])
    left_, right_ = (unit(np.cross(n, way)) * np.sign(np.cross(n, way) @ top) for n in (left, right))
    least = high * math.sqrt(max(1 / (right @ top) ** 2 - 1, 0)) + .006 + .03 * clay          # narrower than this at its tip the right side would fold over onto the left
    shut = np.r_[np.ones(len(line) - 1), max(.05, least / wide)][:, None]
    level = np.r_[1. / way[2], np.zeros(len(line) - 1)][:, None]          # its foot is cut along the eaves, or it would stand out over them like two ears
    edge = lambda way_, n, far, h, close=1.: line + (way_ - way * way_[2] * level) * (wide * close + far + m.dice.uniform(-.014, .014, (len(line), 1)) * clay * close) + n * h
    rows = [edge(left_, left, .012, .004), edge(left_, left, 0, high), line + top * mid, edge(right_, right, 0, high, shut), edge(right_, right, .004, .004, shut)]
    if clay:
        _net(m, "cement", np.array(rows), top, tint=roofs.MORTAR)
        end = np.array(rows)[:, 0]           # its end at the eave, or one would look in under it there
        return _net(m, "cement", np.stack([end, end - np.outer((.03, high + .03, mid + .03, high + .03, .03), top)]), -way, tint=roofs.MORTAR)
    for out, off in ((top, 0), (-top, .004))[:1 + (finish == "milky")]:          # through fibreglass one sees it from below as well
        _net(m, "seam", np.array(rows[1:-1] if high < .01 else rows) + out * off, out, tint=tint or LEAD)


def _saddle(m, half, low, top, front, slope, style, end="gable", board=.19, wide=.16, over=.45):
    """A roof that runs back into a slope. x runs out to its front; the slope passes through 0, 0, 0 and falls that way. half is to its eaves."""
    back, run = lambda z: -z / slope, half * (end == "hip")
    planes = [[(front, half, low), (back(low), half, low), (back(top), 0, top), (front - run, 0, top)],
              [(back(low), -half, low), (front, -half, low), (front - run, 0, top), (back(top), 0, top)]]
    planes += [[(front, -half, low), (front, half, low), (front - run, 0, top)]] if end == "hip" else []
    n, main, paint = [roofs.normal(p) for p in planes], unit([slope, 0, 1]), style.cap or style.tint
    for p in planes:
        roofs.dress(m, style, p, (top - low) / half, over, board, 1. if run else None)
    for s, p in ((1, n[0]), (-1, n[1])):
        foot, tip = (front, s * half, low), (front - run, 0, top)
        roofs.cap(m, style.finish, foot, tip, p, n[2], paint) if run else roofs.barge(m, foot, tip, style, 1, board)
        valley(m, (back(low), s * half, low), (back(top), 0, top), main, p, style.finish, wide, style.metal)
    roofs.cap(m, style.finish, (back(top), 0, top), (front - run + .024 * (not run), 0, top), n[1], n[0], paint)
    if not run:     # a block where the two boards meet
        box(m, "gloss", (front + .002, -.05, top - board * 1.3), (front + .038, .05, top + .004), bevel=.003, tint=style.trim)


def winged(m, w=8., d=5., z=2.8, rise=1.7, style=None, wings=((-1.5, 3.2, 1.6),), main="hip", end="gable", over=.45):
    """A roof with wings running out of its front slope, with valleys: an L or T in plan, or a cross gable. main and end: hip or gable.
    wings: (middle in x, width, how far its walls stand out from the front wall), none flush with the main roof's ends, which needs over + .2 m beside it. w must be
    at least d. In shingles 5,500 triangles, in clay 19,000."""
    style, k = style or roofs.Style("shingle", tint=None), rise / (d / 2)
    planes = (roofs.hip if main == "hip" else roofs.gable)(m, w, d, z, rise, style, over)
    for x, wide, out in wings:
        with m.at(x, d / 2 + over, z + style.thick - over * k, turn=90):
            _saddle(m, wide / 2 + over, 0, min((wide / 2 + over) * k, rise + over * k - .02), out, k, style, end, over=over)
    return planes


def dormer(m, kind="gable", w=1.3, h=1.25, slope=.7, style=None, tint="white", window=None, age=.4, rise=None, windows=None, over=.13):
    """A window standing up out of a roof. It looks out to -y; the roof passes through 0, 0, 0 and rises slope for each metre back.
    kind: gable, shed or arch. h is its wall's height. 1,100 to 1,600 triangles with its window. windows: several of them, each (x from the middle, z, Window),
    for a dormer as wide as a room; rise: how high its gable or arch is; over: how far its eaves stand out. h=0 makes a gable that grows straight out of the slope."""
    style = style or roofs.Style("seam", open_=False)
    small = roofs.Style(style.finish, style.tint, style.trim, open_=False, thick=.05, age=style.age, how=style.how, cap=style.cap, plain=style.plain, sawn=style.sawn)
    windows = windows or [(0, .2, window or Window(min(w - .46, .85), h - .34, trim=style.trim, wide=.075, age=age))]
    lean, crown = slope * .28 if kind == "shed" else 0, w * dict(arch=.42, gable=.4).get(kind, 0) if rise is None else rise
    _dormer_face(m, kind, w, h, crown, windows, tint, style.trim, age)
    far = h / (slope - lean)
    if far > .05:
        _cheeks(m, w, h, far, slope, tint, age)
    box(m, "gloss", (-w / 2, -.035, -.08), (w / 2, .01, .15), hide="b", tint=style.trim)
    with m.at(tip=math.degrees(math.atan(slope))):
        box(m, "seam", (-w / 2 - .08, -.16, .002), (w / 2 + .08, .02, .05), bevel=.004, tint=LEAD)
    if kind == "gable":
        return _dormer_gable(m, w / 2 + over, h, crown, slope, small, over)
    return _dormer_roof(m, kind, w / 2 + over, h, crown, slope, lean, far, small)


def _dormer_face(m, kind, w, h, crown, windows, tint, trim, age):
    """Its front: boards, their corners and the windows."""
    face = arch(w, h, h + crown, 8) + (w / 2, 0) if kind == "arch" else walls.gable(w, h, crown) if crown else walls.slab(w, h)
    with m.at(-w / 2, 0, 0):
        walls.siding(m, face[h < .05:], [u.hole(x + w / 2, z) for x, z, u in windows], tint=tint, age=age)
        for x, side in ((0, 1), (w, -1)) * (h > .2):
            walls.corner(m, x, -.05, h, .07, tint=trim, side=side)
    for x, z, u in windows:
        with m.at(x, 0, z):
            u.draw(m)


def _cheeks(m, w, h, far, slope, tint, age):
    """The boards on both sides of a dormer, back to where they run into the slope, and the zinc along their feet."""
    for a, b, tri in (((w / 2, 0), (w / 2, far), [(0, 0), (far, far * slope), (0, h)]), ((-w / 2, far), (-w / 2, 0), [(far, 0), (far, h), (0, far * slope)])):
        with m.along(a, b):
            walls.siding(m, tri, tint=tint, age=age)
    for s in (-1, 1):
        beam(m, "seam", (s * (w / 2 + .03), -.1, .02 - .1 * slope), (s * (w / 2 + .03), far, far * slope + .02), .094, .06, up=(0, -slope, 1), bevel=.004, tint=LEAD)
        _upstand(m, s, w / 2 + .042, far * (1 - .12 / h), slope)          # as far as the dormer's own roof


def _upstand(m, side, x, far, slope):
    """Zinc turned up against a dormer's side, x from its middle, over the cut ends of the boards."""
    a, b, up, back = np.array([side * x, -.03, -.03 * slope]), np.array([side * x, far, far * slope]), np.array([0, 0, .125]), np.array([-side * .04, 0, 0])
    for q, way in (((a, b, b + up, a + up), -back), ((a + up, b + up, b + up + back, a + up + back), up), ((a, a + up, a + up + back, a + back), a - b)):
        m.quads("seam", [roofs.facing(q, way)], tint=LEAD)


def _dormer_gable(m, half, h, crown, slope, style, over):
    low, big = h - over * crown / (half - over) + .05, half > 1.2
    with m.at(turn=-90):          # its ends must lie in front of where its eaves leave the slope
        _saddle(m, half, low, h + crown + .05, max(.2, over, .08 - low / slope), slope, style, board=.19 if big else .12, wide=.13 if big else .09)


def _dormer_roof(m, kind, half, h, crown, slope, lean, far, style):
    if kind == "shed":
        p = [(x, y, h + .05 + y * lean) for x, y in ((-half, -.22), (half, -.22), (half, far * 1.03), (-half, far * 1.03))]
        roofs.dress(m, style, p, lean, .2, .1)
        return [roofs.barge(m, p[a], p[b], style, s, .1) for a, b, s in ((0, 3, -1), (1, 2, 1))]
    top = np.array([(half * math.cos(a), h + (crown + .13) * math.sin(a)) for a in np.linspace(0, math.pi, 13)])
    rows = np.array([[(x, y(z), z) for x, z in top] for y in (lambda z: -.2, lambda z: z / slope)])
    inner = rows * (.985, 1, 1) - (0, 0, .03)
    _net(m, "seam", rows, np.array([0, 0, 1.]), tint=style.tint)
    _net(m, "paint", inner, np.array([0, 0, -1.]), tint=style.under)
    for j, s in ((0, 1.), (-1, -1.)):          # its lower edges
        m.quads("paint", [roofs.facing((*rows[:, j], *inner[::-1, j]), np.array([s, 0, -1.]))], tint=style.trim)
    return sweep(m, "gloss", [(-.05, -.02), (.045, -.02), (.045, .02), (-.05, .02)], [(x, -.2, z - .03) for x, z in top], up=(0, -1, 0), limit=50, tint=style.trim)


def cupola(m, w=1.1, h=.75, tint="white", style=None, shade="teal", top="hip", sink=.5, knob="spike"):
    """A louvred lantern for a ridge. It stands on 0 and its foot reaches sink below, into the roof: no less than w / 2 + .1 times how far the roof rises in a metre,
    or one looks in under it from the street. top: hip, bell or dome. 1,050 to 1,450 triangles."""
    style, half, c = style or roofs.Style("seam", open_=False), w / 2, np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)])
    box(m, "seam", (-half - .06, -half - .06, -sink), (half + .06, half + .06, .05), hide="b", bevel=.01, tint=LEAD)
    box(m, "gloss", (-half - .035, -half - .035, .05), (half + .035, half + .035, .13), hide="b", tint=tint)
    for a, b in zip(c, np.roll(c, -1, 0)):
        post(m, "gloss", *a * (half - .05), .13, h + .13, .1, tint=tint)
        with m.along(a * (half - .03), b * (half - .03), .13):
            slats(m, .06, w - .12, .03, h - .02, shade, .07, .0, .05)                          # into the posts, whose corners are rounded
            m.quads("dark", [[(.06, .045, 0), (w - .12, .045, 0), (w - .12, .045, h), (.06, .045, h)]], tint=(.2, .2, .2))
    sweep(m, "gloss", [(0, 0), (.07, 0), (.1, .04), (.1, .08), (0, .08)], [(x * half, y * half, h + .13) for x, y in c], closed=True, tint=tint)
    floor(m, "gloss", oblong(w + .02, w + .02), h + .212, tint=tint)
    e, z = half + .01, h + .131                                                                # a ceiling, or one looks up into its roof past the slats
    m.quads("gloss", [[(-e, -e, z), (-e, e, z), (e, e, z), (e, -e, z)]], tint=tint)
    with m.at(0, 0, h + .17):
        spire(m, half + .02, w * .55, 4, style.finish, style.tint, style.trim, .16, knob=knob, cap=style.cap) if top == "hip" else \
            dome(m, half * 1.02, "bell" if top == "bell" else "half", style.tint or "silver", ribs=8, knob=knob, seg=16, trim=tint)


def walk(m, w=2.8, d=2.2, tint="white", rails="picket", high=.9, sink=.6, hatch=True, deck=None):
    """A widow's walk: a railed platform for the top of a roof. Its boards are at 0 and its panelled base reaches sink below. 2,700 triangles."""
    c = np.array([(w, d), (-w, d), (-w, -d), (w, -d)]) / 2
    porch.deck(m, -w / 2, -d / 2, w / 2, d / 2, 0, tint=deck, joists=False)
    for a, b in zip(c, np.roll(c, -1, 0)):
        long = math.dist(a, b)
        with m.along(a * .97, b * .97):
            walls.siding(m, walls.slab(long * .97, sink - .04, -sink), tint=tint)
        beam(m, "gloss", (*a, -.075), (*b, -.075), .05, .12, tint=tint)
        for p in (a - np.sign(a) * .05, (a + b) / 2 - unit(a + b) * .05)[:1 + (long > 2.6)]:
            post(m, "gloss", *p, 0, high + .08, .1, tint=tint), porch.plate_cap(m, *p, high + .08, .1, tint)
        porch.rail(m, (*(a * .965), 0), (*(b * .965), 0), rails, high, tint)
    if hatch:
        box(m, "paint", (-.38, -.38, .004), (.38, .38, .09), hide="b", tint=tint), box(m, "duct", (-.42, -.42, .09), (.42, .42, .115), bevel=.01)


# curved and flat ----------------------------------------------------------------------------------------------

BENDS = Names("bent roofs", dict(      # from the wall out, and down
    bull=[(0, 0), (.388, .207), (.775, .413), (.84, .465), (.897, .559), (.945, .689), (.98, .847), (1, 1.02)], bell=[(t, 1 - (1 - t) ** 2) for t in np.linspace(0, 1, 8)]))


def porch_roof(m, w=5., d=2., high=3., low=2.4, bend="bull", finish="corrugated", tint=None, trim="white", age=.4):
    """A curved roof over a porch: it leaves a wall along y = 0 at height high and comes down to low at y = d. bull curls over at its edge,
    bell sweeps out. finish: corrugated or seam. 5 m wide: 3,200 triangles corrugated, 1,000 seamed. A light one without rafters: tops.curled."""
    line = (np.array(BENDS[bend]) * (d, low - high) + (0, high))[::-1]
    out = unit(np.gradient(line, axis=0))[:, ::-1] * (1, -1)
    _bent_sheets(m, w, line, out, finish, tint)
    e = w / 2 - .012          # the ceiling ends within the outer boards, or one would see its back from above
    _net(m, "paint", [[(x, *p) for x in np.linspace(-e, e, 5)] for p in line - out * .02], np.array([0, -.2, -1.]), tint=trim)
    foot, head = (line[0] + out[0] * k for k in (-.02, dict(corrugated=.032).get(finish, .016)))          # from the ceiling to the tops of the waves
    both = ((foot, 1), (foot + unit(line[1] - line[0]) * .004, -1))          # its upper side as well, which one sees in the hollows of the waves
    m.quads("paint", [[(x, *p) for x, p in zip((e, -e, -e, e)[::s], (q, q, head, head)[::s])] for q, s in both], tint=trim)
    for x in np.linspace(-w / 2 + .03, w / 2 - .03, max(2, round(w / .8) + 1)):
        a, b = (-.085, .07) if abs(x) > w / 2 - .05 else (-.028, .05)      # the outer two stand up past the sheets' edge
        sweep(m, "gloss", [(a, -.02), (b, -.02), (b, .02), (a, .02)], [(x, *p) for p in (line - out * .05)[::-1]], up=(1, 0, 0), tint=trim)


def _bent_sheets(m, w, line, out, finish, tint):
    """Sheets that follow a curve given as (y, z) from its foot up, seen from above."""
    wavy = finish == "corrugated"
    stuff, ends = "duct" if wavy and tint is None else "seam", np.linspace(w / 2 - .03, .03 - w / 2, max(1, round(w / (.8 if wavy else .42))) + 1)
    for k, (a, b) in enumerate(zip(ends, ends[1:])):          # the first and the last end inside the boards at the sides
        xs = np.linspace(a, b - .03 * (b > ends[-1]), max(4, round((a - b) / .1 * 4)) + 1) if wavy else np.array([a, a - .008, a - .016, b])
        h = .012 * np.cos(xs / .1 * 2 * np.pi) + .014 + .004 * (k % 2) + m.rnd(0, .002) if wavy else np.array([0, .034, 0, 0])
        h[[0, -1]] -= .0095 * wavy * (k % 2)          # the upper ones bend down to the lower at their edges, or one could look in between
        net = [[(x, *p + o * up) for x, up in zip(xs, h)] for p, o in zip(line, out)]
        uv = np.stack(np.broadcast_arrays(xs, _run(line)[:, None]), -1) + m.dice.uniform(0, 5, 2)
        m.grid(stuff, net, None, uv, tint=tint, vary=.06)
        m.put(stuff, net[0][:3], [(0, 2, 1)][wavy:], tint=tint)          # the open end of a seam


def terrace(m, w=6., d=5., z=3., parapet=.5, tint="stucco", coping="stone", scuppers=2, puddles=3, age=.5, thick=.2, finish="tar", stuff="stucco", felt=None, at=None, fall=9.):
    """A flat roof on walls w by d: streaked parapet, a ledge where the walls end, up to four spouts, puddles. 720 triangles. Gives its floor's corners, for rooftop.spread.
    at: where the spouts are, in place of how many, as (wall, metres from its left end seen from outside), walls 0 in front, 1 at -x, 2 behind, 3 at +x. fall: how far
    down the walls their stains may run, where there is a gallery or a beam below."""
    roofs.flat(m, w, d, z, parapet, thick, tint, coping, stuff, finish, felt=felt)
    ring, c = (np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)]) * (w / 2 - far, d / 2 - far) for far in (0, thick))
    corners = [(*p, z) for p in c]
    sweep(m, "tar", [(-.1, .011), (.004, .011), (.004, .17), (-.012, .17), (-.022, .07)], corners, closed=True, tint=(.8, .8, .8))
    sweep(m, stuff, [(0, -.07), (.045, -.07), (.045, -.015), (0, .006)], [(x, y, z) for x, y in ring], closed=True, ring_closed=False, cut=3., tint=tint)
    spouts = [(0, .7), (2, .7), (0, w - .7), (2, w - .7)][:scuppers] if at is None else at
    for k, (a, b) in enumerate(zip(ring, np.roll(ring, -1, 0))):
        with m.along(a, b, z):
            band(m, "streaks", 0, math.dist(a, b), parapet, parapet, .25 + .5 * age)
            _scuppers(m, [x for wall, x in spouts if wall == k], thick, age, fall)
    for x, y in filter(None, spots(m, c, [(1.5, 1.1)] * puddles, .15)):
        puddle(m, x, y, z + .0145, m.rnd(.8, 1.3), m.rnd(.5, .9))
    return corners


def _scuppers(m, spots, thick, age, fall):
    """Sheet-metal spouts through a parapet at each x of spots, in the outer wall's frame with the roof at 0, and what they have done to the wall."""
    for x in spots:
        m.quads("dark", [[(x - s, y, .012), (x + s, y, .012), (x + s, y, .15), (x - s, y, .15)] for y, s in ((-.006, .13), (thick + .006, -.13))], tint=(.12, .12, .12))
        for a, b in (((-.15, -.2, -.02), (.15, .004, .008)), ((-.15, -.17, .008), (-.13, .004, .17)), ((.13, -.17, .008), (.15, .004, .17)), ((-.15, -.03, .17), (.15, .004, .185))):
            box(m, "duct", np.add(a, (x, 0, 0)), np.add(b, (x, 0, 0)), bevel=0)
        stain(m, "drip", x, -.03, .5, min(fall, m.rnd(1.4, 2.2)), .75 * min(1, age * 1.5), -.003)
        stain(m, "rustrun", x + m.rnd(-.05, .05), -.03, .28, min(fall, m.rnd(.7, 1.4)), .6 * age, -.006)


roofs.COVERS.update(shake=shake, patched=patched)

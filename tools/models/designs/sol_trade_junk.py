"""The shack where a parade is glued together from August to Christmas: an old tin shed, and before it a front of boards that is one great mask. The middle door is its
mouth, its feathers are the skyline. What stands inside and comes out of the doors is in sol_trade_paper.py.
"""
import math

import numpy as np

from parts import crests, lamps, signs_more, steel_more, wear
from shop.letters import flat, lay, moved, raised
from shop.outline import arch, clip, grow, wound
from shop.solids import beam, box, lathe, panel, tube

from . import sol_trade_mural as mural, sol_trade_paper as paper

FLOOR, FACE, SHOULDER = .12, 8.75, 6.3                                # the floor, where the boards stand, how high they are beside the face
MAGENTA, YELLOW, SEA, ORANGE, WHITE, NIGHT, LIME, RED, VIOLET = "#d6246e", "#f6c21c", "#0fa3a3", "#f2741f", "#f8f1df", "#2a1f4e", "#8cc63a", "#d3262f", "#5b3fa0"
MID = 3.6                                                             # the height from which face, rays and feathers all spread


def hall(m):
    _floor(m), _shed(m), _boards(m), _face(m), _features(m), _crown(m), _behind(m), _name(m), _roof_things(m), _walls(m)
    mural.inside(m), mural.half_done(m, _solid, _feather, paper.frills), mural.bench(m, 4.9)
    paper.everything(m, FLOOR)


def _floor(m):
    """Concrete that has had thirty Christmases of paint spilt on it."""
    x, y = np.linspace(-15, 15, 25), np.linspace(-10, 10, 17)
    m.grid("concrete", np.array([[(a, b, FLOOR) for a in x] for b in y]), tint="#d8cdb9", vary=.03)
    for a, b in (((15, 10), (-15, 10)), ((-15, 10), (-15, -10)), ((-15, -10), (15, -10)), ((15, -10), (15, 10))):
        with m.along(a, b):
            panel(m, "concrete", [(0, -.6), (math.dist(a, b), -.6), (math.dist(a, b), FLOOR), (0, FLOOR)], cut=3, tint="#b8ad99")
    for k in range(44):
        x, y = m.rnd(-13.5, 13.5), m.rnd(-7.5, 9.6)
        wear.splat(m, x, y, FLOOR + .004 + .0006 * (k % 5), m.rnd(.25, .9), m.rnd(.25, .8), tint=(MAGENTA, YELLOW, SEA, ORANGE, WHITE, RED, LIME)[k % 7], much=.9)


def _shed(m):
    """Sheets that were sky blue once, a few of other blues, and no wall to speak of in front."""
    holes = (("right", 0, 7.4, 4.6, "hole"), ("right", -10., 5.2, 4., "hole"), ("right", 10., 5.2, 4., "hole"), ("back", -4.2, 1.9, 2.5, "hole"), ("left", 9.5, 1., 2.1, "door"), ("left", -4., 3.4, 3.2, "roller"), ("front", 3.5, 1., 2.1, "door"))
    with m.at(0, -.6, 0, turn=90):
        steel_more.shed(m, 17.6, 29.4, 6., 2.1, "wave", "#86b9c9", "seam", "#d9c9a8", WHITE, holes, 4, None, lights=5, age=.8, plain=True, odd=("#d98aa6", "#e6c75a", "#86b9c9", "#6fa59a"))
    _bones(m)


def _bones(m):
    """Five portals of round timber painted red, and rails on the three walls that have any. None of it crosses a door."""
    look = dict(bevel=0, cut=3, tint="#c9604a")
    for x in (-14.5, -5.4, 5.4, 14.5):
        for y in (-9.1, 7.9):
            beam(m, "paint", (x, y, FLOOR), (x, y, 6.05), .18, .18, **look)
        for a, b in (((-9.1, 5.9), (-.6, 8.0)), ((7.9, 5.9), (-.6, 8.0)), ((-9.1, 5.6), (7.9, 5.6))):
            beam(m, "paint", (x, a[0], a[1]), (x, b[0], b[1]), .14, .2, **look)
        for y, z in ((-4.8, 6.95), (3.6, 6.95)):
            beam(m, "paint", (x, y, 5.6), (x, y, z), .1, .1, up=(0, 1, 0), **look)
    _rails(m), _bulbs(m)


def _rails(m):
    """What the sheets are nailed to, over the portals and along the walls."""
    for y, z in ((-9.1, 6.), (-6.3, 6.55), (-3.4, 7.25), (-.6, 7.95), (2.2, 7.25), (5.1, 6.55), (7.9, 6.)):
        beam(m, "paint", (-14.6, y, z), (14.6, y, z), .09, .12, bevel=0, cut=5, tint="#d9c9a8")
    for s, z, near, far in ((-1, 1.5, -9., -4.75), (-1, 1.5, -3.4, 4.5), (1, 1.5, -9., -5.8), (1, 1.5, -3.8, 4.5), (-1, 3.6, -9., 7.9), (1, 3.6, -9., 7.9)):
        beam(m, "paint", (s * 14.6, near, z), (s * 14.6, far, z), .05, .08, bevel=0, cut=5, tint="#d9c9a8")
    beam(m, "paint", (-14.6, -9.25, 3.6), (14.6, -9.25, 3.6), .05, .08, bevel=0, cut=5, tint="#d9c9a8")


def _bulbs(m):
    """Tubes over the tables, and coloured bulbs on a wire from post to post."""
    for x in (-9.5, 0., 9.5):
        for y in (-5., 3.):
            lamps.tube_light(m, x, y, 5.45, 1.5, 90 * (y > 0), plain=True, lights=y > 0)
    for (x0, y0), (x1, y1) in (((-14.3, 7.6), (-5.4, -2.)), ((-5.4, -2.), (5.4, 7.6)), ((5.4, 7.6), (14.3, -2.))):
        lamps.party_lights(m, ((x0, y0, 5.3), (x1, y1, 5.3)), .17, .7, lights=False)


def _inside(theta, a, b):
    """How far it is from the middle to the edge of an ellipse in a direction."""
    return 1 / math.hypot(math.cos(theta) / a, math.sin(theta) / b)


def _mouth(w, by=0.):
    return [(x, z + FLOOR) for x, z in grow(arch(w, 2.5, 4.3, 12), by)]


def _boards(m):
    """The wall beside the face: rays of four paints from behind the head, and two doors with the clubs' colours round them."""
    with m.at(0, FACE, 0, turn=180):
        frame = [(-15, FLOOR), (15, FLOOR), (15, SHOULDER), (-15, SHOULDER)]
        doors = [np.array([(x - 2.35, FLOOR), (x + 2.35, FLOOR), (x + 2.35, 3.5), (x + 1.7, 3.95), (x - 1.7, 3.95), (x - 2.35, 3.5)]) for x in (-10., 10.)]
        trims = [(tone, [[grow(d, by)] for d in doors]) for tone, by in ((NIGHT, .62), (SEA, .5), (WHITE, .2))]
        cuts = [[(x, FLOOR), (x, SHOULDER)] for x in np.arange(-13.6, 14, 1.7)] + [[(-15, z), (15, z)] for z in (1.7, 3.3, 4.9)]
        flat(m, "paint", [(ORANGE, [[np.array(frame)]]), *_rays(frame), *trims, ("-", [[d] for d in doors] + [[np.array(_mouth(7.))]])], 0, cuts, vary=.03)
        for d in doors:
            _lining(m, d, .0149, NIGHT, -.001)
        _sequins(m, -10.), _sequins(m, 10.)
        wear.band(m, "splash", -15, 15, FLOOR, .6, .7, y=-.01, holes=[(-12.4, 0, -7.6, 5), (-6, 0, 6, 5), (7.6, 0, 12.4, 5)])


def _rays(frame):
    """Wedges that spread from behind the head over the whole wall, as layers of paint."""
    out, edge = [], np.radians(np.linspace(-22, 202, 29))
    for k, (a, b) in enumerate(zip(edge, edge[1:])):
        wedge = clip([(0, MID), (20 * math.cos(a), MID + 20 * math.sin(a)), (20 * math.cos(b), MID + 20 * math.sin(b))], frame)
        if len(wedge) > 2:
            out.append(((ORANGE, YELLOW, MAGENTA, YELLOW)[k % 4], [[np.array(wedge)]]))
    return out


def _sequins(m, x):
    """Diamonds round a door, like the stones on a collar."""
    for k, z in enumerate(np.arange(.9, 3.6, .62)):
        _stone(m, x - 2.63, z, .15, (YELLOW, MAGENTA)[k % 2]), _stone(m, x + 2.63, z, .15, (YELLOW, MAGENTA)[k % 2])
    for u in np.linspace(-1.6, 1.6, 6):
        _stone(m, x + u, 4.24, .15, YELLOW)


def _lining(m, outline, deep, tint, first=-.05):
    """The edge of an opening in boards, seen from inside the opening."""
    ring = wound(np.asarray(outline))
    for (a, b), (c, d) in zip(ring, np.roll(ring, -1, 0)):
        if max(b, d) > FLOOR + .01:
            q = [(a, first, b), (c, first, d), (c, deep, d), (a, deep, b)]
            m.quads("paint", [q], tint=tint), m.quads("paint", [q[::-1]], tint="#cbb893")          # bare behind: from the corner one looks in between the boards and the shed


def _stone(m, x, z, r, tint):
    """A glass stone, or half an egg box painted to look like one: four faces. """
    p = [(x - r, -.01, z), (x, -.01, z - r), (x + r, -.01, z), (x, -.01, z + r), (x, -.01 - r * .6, z)]
    m.put("gloss", p, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], tint=tint)


def _solid(m, outline, tint, out, deep, holes=(), stuff="paint", cuts=(), back=False, stands=True):
    """A shape sawn out of board: face, edges, and with back the bare wood behind. What stands on the floor has no edge there."""
    p = np.asarray(outline, float)
    flat(m, stuff, [(tint, [[p]])] + [("-", [[np.array(h)] for h in holes])] * bool(holes), -out, cuts, vary=.02)
    q = np.roll(p, -1, 0)
    if back:
        with m.at(0, deep - out, 0, turn=180):
            flat(m, "ply", [("#c8a878", [[p[::-1] * (-1, 1)]])] + [("-", [[np.array(h)[::-1] * (-1, 1)] for h in holes])] * bool(holes), 0)
    if stands:
        p, q = (v[np.maximum(p[:, 1], q[:, 1]) > FLOOR + .01] for v in (p, q))
    m.quads(stuff, [[(a[0], deep - out, a[1]), (b[0], deep - out, b[1]), (b[0], -out, b[1]), (a[0], -out, a[1])] for a, b in zip(p, q)], tint=tint)


def _round_head(a, b, n=40):
    """The outline of the head: an egg whose chin stands on the ground."""
    low = math.asin((MID - FLOOR) / b)                                                 # where the chin meets the floor
    ring = [(a * math.cos(t), MID + b * math.sin(t)) for t in np.linspace(-low, math.pi + low, n)]
    return [(max(3.5, ring[0][0]), FLOOR), *ring[1:-1], (min(-3.5, ring[-1][0]), FLOOR)]                  # never inside the mouth


def _face(m):
    """The head: a border of frills, sea green skin, and the mouth cut out of it, with lips and teeth."""
    with m.at(0, FACE, 0, turn=180):
        mouth = _mouth(6.9)
        for a, b, tint, out in ((6.55, 4.95, NIGHT, .1), (6.3, 4.72, MAGENTA, .16), (5.95, 4.4, YELLOW, .2), (5.7, 4.15, SEA, .26)):
            _solid(m, _round_head(a, b), tint, out, .1 if out > .1 else .25, [mouth], back=out == .1)
        lip = np.array(_mouth(6.9, .46))
        lip[:, 1] = np.maximum(lip[:, 1], FLOOR)
        _solid(m, lip, RED, .36, .12, [mouth])
        _lining(m, mouth, .3, "#7a1420", -.36)
        _shine(m), _teeth(m)


def _shine(m):
    """A stroke of light along the lip."""
    shine = [(x, z) for x, z in _mouth(6.9, .3) if z > 2.2][::-1]
    tube(m, "gloss", [(x, -.365, z) for x, z in shine], .022, 4, end="none", tint="#ff8a80")


def _teeth(m):
    """Eleven, one of them gold."""
    top = [(x, z) for x, z in _mouth(6.84) if z > 2.55]
    for k, x in enumerate(np.linspace(-2.9, 2.9, 11)):
        z = float(np.interp(x, [p[0] for p in top][::-1], [p[1] for p in top][::-1]))
        _solid(m, [(x - .25, z - .46), (x, z - .58), (x + .25, z - .46), (x + .25, z + .1), (x - .25, z + .1)], "#e9b53a" if k == 7 else WHITE, .2, .07, stuff="gloss", back=True)


def _features(m):
    """Eyes as big as cartwheels, a nose folded out of two boards, brows, and dots as they paint them on their own faces on the night."""
    with m.at(0, FACE, 0, turn=180):
        for s in (-1, 1):
            almond = [(s * 2.55 + x * 1.5, 6.1 + z * .9) for x, z in ((-1, -.1), (-.6, -.62), (0, -.85), (.6, -.7), (1, -.1), (.62, .6), (0, .85), (-.6, .62))]
            _solid(m, grow(almond, .22), NIGHT, .34, .09), _solid(m, almond, WHITE, .4, .07)
            with m.at(s * 2.45, -.4, 6.08, tip=90):
                lathe(m, "gloss", [(.68, 0), (.64, .08), (.5, .12)], seg=20, limit=40, tint=ORANGE), lathe(m, "gloss", [(.5, .12), (.3, .17)], seg=20, limit=40, tint=YELLOW), lathe(m, "gloss", [(.3, .17), (0, .2)], seg=16, limit=40, tint="#17131c")
            lathe_dot(m, s * 2.45 - .2, 6.32, .11, WHITE, -.6)
            brow = [(s * x, z) for x, z in ((.9, 6.95), (1.9, 7.22), (3.1, 7.12), (4.3, 6.55), (4.2, 6.9), (3.2, 7.56), (1.9, 7.66), (.8, 7.3))]
            _solid(m, brow if s > 0 else brow[::-1], MAGENTA, .36, .1)
            _cheek(m, s * 4.55, s)
        for s in (-1, 1):
            side = [(0, -.95, 5.05), (s * .82, -.27, 4.98), (s * .24, -.27, 6.5), (0, -.5, 6.5)]
            m.quads("paint", [side if s > 0 else side[::-1]], tint=ORANGE if s > 0 else "#d85c10")
        m.quads("paint", [[(-.82, -.27, 4.98), (.82, -.27, 4.98), (0, -.95, 5.05), (0, -.95, 5.05)]], tint="#8f3a10")


def _cheek(m, x, s):
    """A round cheek and a row of dots that follows it."""
    for k, a in enumerate(np.radians(np.arange(-58, 70, 15))):
        lathe_dot(m, x + s * .78 * math.cos(a), 4.35 + .78 * math.sin(a), .12, WHITE if k % 2 else YELLOW, -.27)
    lathe_dot(m, x, 4.35, .46, MAGENTA, -.27), lathe_dot(m, x, 4.35, .22, YELLOW, -.33)


def lathe_dot(m, x, z, r, tint, y):
    """A low dome on a wall."""
    with m.at(x, y, z, tip=90):
        lathe(m, "gloss", [(r, 0), (r * .8, r * .22), (0, r * .34)], seg=12 if r > .15 else 7, limit=50, tint=tint)


def _crown(m):
    """Twenty-five feathers sawn out of plywood, no two neighbours in the same paint, each with a stripe and a mirror from a broken bathroom."""
    paints = ((YELLOW, MAGENTA), (SEA, YELLOW), (ORANGE, WHITE), (MAGENTA, LIME), (LIME, NIGHT), (RED, YELLOW), ("#5b3fa0", ORANGE))
    with m.at(0, FACE + .12, 0, turn=180):
        for k, t in enumerate(np.linspace(22, 158, 25)):
            a, short = math.radians(t), k % 2
            far = _inside(a, 14.6, 6.5) * (.9 if short else 1.)
            half = min(.64, far * .05) * (1.1 if short else 1.)
            near = _inside(a, 5.6, 4.2)
            with m.at(0, .05 * short, MID, lean=90 - t):
                leaf = [(-half * .5, near), (half * .5, near), (half, far - half * 2.2), (half * .92, far - half), (half * .5, far - .22 * half), (0, far), (-half * .5, far - .22 * half), (-half * .92, far - half), (-half, far - half * 2.2)]
                _feather(m, leaf, paints[k % 7], half, far)


def _feather(m, leaf, paints, half, far):
    p = np.array(leaf)
    _solid(m, p, paints[0], .0, .035, stands=False), panel(m, "paint", leaf, y=.036, flip=True, tint="#cbb893")
    middle = [(x * .55, z) for x, z in leaf[:2]] + [(x * .55, z - half * .5) for x, z in leaf[2:]]
    panel(m, "paint", middle, y=-.008, tint=paints[1])
    panel(m, "paint", [(-.035, leaf[0][1]), (.035, leaf[0][1]), (.02, far - half * 1.6), (-.02, far - half * 1.6)], y=-.016, tint=paints[0])
    with m.at(0, -.01, far - half * 1.25, tip=90):
        lathe(m, "gloss", [(half * .34, 0), (half * .3, .03)], seg=10, limit=50, tint=YELLOW), lathe(m, "chrome", [(half * .3, .03), (0, .032)], seg=10, tint="#dfe8ec")


def _behind(m):
    """The side nobody photographs: posts, rails and raking props that hold the boards to the shed."""
    back = FACE - .04
    with m.at(0, back, 0):
        for x in (-14.9, -12.5, -7.5, -5.9, 5.9, 7.5, 12.5, 14.9):
            beam(m, "bare", (x, -.08, FLOOR), (x, -.08, SHOULDER if abs(x) > 6.2 else 7.4), .1, .1, bevel=0, cut=3, tint="#c9b08a")
        for z in (4.9, 6.2):
            beam(m, "bare", (-15, -.1, z), (15, -.1, z), .08, .12, bevel=0, cut=3, tint="#c9b08a")
        for x, z in ((-9.3, 7.), (-6.1, 8.3), (-2.6, 9.2), (2.6, 9.2), (6.1, 8.3), (9.3, 7.)):
            beam(m, "bare", (x, -.03, 5.), (x, -.03, z), .08, .07, bevel=0, cut=3, tint="#c9b08a"), beam(m, "bare", (x, 0, z - .2), (x, -2.1, 7.1), .07, .07, bevel=0, tint="#c9b08a")
    spans = [(s * a, s * b, z) for s in (-1, 1) for a, b, z in ((15, 12.35, FLOOR), (7.65, 3.5, FLOOR), (12.35, 7.65, 3.95))] + [(-3.5, 3.5, 4.4)]
    m.quads("ply", [[(min(a, b), back + .025, z), (max(a, b), back + .025, z), (max(a, b), back + .025, SHOULDER), (min(a, b), back + .025, SHOULDER)] for a, b, z in spans], tint="#c8a878")
    _behind_edges(m, back)


def _behind_edges(m, back):
    """What closes the slit between the boards and their plywood."""
    for s in (-1, 1):                                                                  # the corners of the two doors, then the boards' upper and outer edges
        for u, v in ((7.65, 8.3), (12.35, 11.7)):
            q = [(s * u, back + .025, 3.5), (s * v, back + .025, 3.95), (s * u, back + .025, 3.95)]
            m.put("ply", q, [(0, 1, 2)[::1 if (v - u) * s > 0 else -1]], tint="#c8a878")
        e = [(s * 15, FACE, FLOOR), (s * 15, back + .025, FLOOR), (s * 15, back + .025, SHOULDER), (s * 15, FACE, SHOULDER)]
        m.quads("paint", [e[::-s]], tint=ORANGE)
        a, b = sorted((s * 15, s * 5.7))
        m.quads("paint", [[(a, FACE, SHOULDER), (a, back + .025, SHOULDER), (b, back + .025, SHOULDER), (b, FACE, SHOULDER)]], tint=ORANGE)


def _name(m):
    """Across the forehead, as on a headband; who works here is painted on the boards by the doors, and lamps on a wire from ear to ear."""
    with m.at(0, FACE, 0, turn=180):
        plate = [(x, 7.18 + .36 * (1 - (x / 2.9) ** 2)) for x in np.linspace(-2.9, 2.9, 9)]
        _solid(m, [*plate, *[(x * 1.04, z + 1.06) for x, z in plate[::-1]]], NIGHT, .375, .03, back=True)
        raised(m, "gloss", moved(lay("JUNKANOO", "retro", .74, arch=.34), 0, 7.72), .09, -.35, YELLOW, ORANGE, soft=0)
        m.under = "chips"
        signs_more.painted(m, "LOS GALLOS", -10., 5.72, .74, "retro", WHITE, shadow=NIGHT, left=.95, y=-.003)
        signs_more.painted(m, "RUSH!", 10., 5.72, .8, "retro", WHITE, shadow=NIGHT, left=.95, y=-.003)
        for x, words in ((-10., "DEL PUERTO · DESDE 1961"), (10., "NADIE DUERME EN DICIEMBRE")):
            signs_more.painted(m, words, x, 4.92, .27, "block", WHITE, field=NIGHT, fit=(3.7, .27), left=.97, y=-.004)
    for a, b in (((-14.6, 6.55), (-5.4, 6.9)), ((5.4, 6.9), (14.6, 6.55))):
        lamps.party_lights(m, ((a[0], FACE + .42, a[1]), (b[0], FACE + .42, b[1])), .1, .62, lights=False)
    for x in (-4.6, 4.6):                                                              # two lamps on the ground light the face from under the chin
        with m.at(x, 9.84, FLOOR, turn=x * 4):
            beam(m, "steel", (0, -.02, 0), (0, -.02, .3), .05, .05, bevel=0, tint="charcoal"), lamps.floodlight(m, 0, -.03, .28, .3, tilt=-52)
    for x in (-10., 10.):
        with m.at(x, FACE, 0, turn=180):
            lamps.gooseneck(m, 0, -.02, 6.14, .62, .19, tint="bottle", plain=True)


def _roof_things(m):
    """What a helicopter sees: fans that the wind turns, tar over the nail holes, and a rooster somebody painted for it."""
    slope = 2.1 / 8.8
    for x in (-9., 1.5, 10.5):
        z = 8.12 - slope * 2.6
        lathe(m, "zinc", [(0, -.075), (.24, -.075), (.24, .25), (.36, .32), (.42, .5), (.34, .68), (0, .76)], x, -3.2, z, seg=12, limit=25, tint="#dfe2dc")
    for x, y, w, h in ((-11, 2.6, 1.7, 1.2), (4.2, -6.2, 1.2, 2.), (-3.3, 4.9, 2.2, .9), (12., 3.4, 1.2, 1.6)):
        with m.facing((x, y, 8.16 - slope * abs(y + .6)), (1, 0, 0), (0, 1, -slope * np.sign(y + .6))):
            box(m, "tar", (-w / 2, -h / 2, .02), (w / 2, h / 2, .05), bevel=0, hide="b", tint="#8a8478")


def _walls(m):
    """The club's rooster on the side that looks to the street corner, a fish and a shell behind; inside, a banner for every time they came second."""
    for a, b, x, z, picture, size in (((15, -9.4), (15, 8.), 12.6, 3.1, "cock", 4.5), ((15, -9.4), (15, 8.), 3.2, 3.6, "sun", 2.4), ((-15, 8.), (-15, -9.4), 9.5, 3., "parrot", 3.6), ((-14.7, -9.4), (14.7, -9.4), 16.6, 3.2, "fish", 3.4)):
        with m.along(a, b):
            crests.cutout(m, picture, x, z, size, .03, .05, plain=True)
    with m.along((-14.7, -9.4), (14.7, -9.4)):
        mural.old_face(m, 4.5, 2.75, .62, _solid, _feather), mural.notice(m, 22.4, 4.75, _solid)
    with m.at(0, -9.18, 0, turn=180):
        for k, (year, tone) in enumerate(((1968, RED), (1974, SEA), (1975, ORANGE), (1983, NIGHT), (1991, MAGENTA), (1992, LIME), (2006, VIOLET), (2013, RED), (2019, SEA))):
            signs_more.banner(m, f"2º LUGAR {year}", 2.3, .5, -12. + 3.02 * k, 5.25 - .18 * (k % 2), ink=WHITE, edge=YELLOW, tint=tone, pictures=(), plain=True)
        signs_more.posted(m, 9., 2.3, 3., 1.3, 7)


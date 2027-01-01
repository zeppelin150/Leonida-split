"""Old stone quays and sea walls: squared blocks down into the water with coping stones along their edge, ladders let into them, stairs along them or straight out,
iron rings, and lanterns hung on piers. Walls of concrete, timber and steel sheets are docks.seawall.

All of it is drawn in the frame of a wall, with m.along(a, b): x along it, the water outside at -y, its face at y = 0. Heights are true ones. top is the top of the
quay, low how far down one could see, and the sea stands at water, 0 unless told otherwise.
"""
from contextlib import contextmanager

import numpy as np

from shop.colour import mix
from shop.outline import lines
from shop.solids import box, panel, rod, tube

from . import docks, fittings, lamps, stone, wear

STONE, TREAD, IRON = "#d9ccb2", "#d6cebd", "#8a5f48"          # the wall, its steps and coping stones, and iron that the sea has rusted
TIDE, SLIME = .8, "#6a7150"                                 # how far up weed and slime reach, and the green of a step they have settled on
SLOT, NICHE = .52, .2                                       # a ladder's place in a wall: how wide, how deep


@contextmanager
def _coursed(m):
    """Blocks drawn inside share one picture, so that the courses of a wall run on round its corners and in the stairs beside it."""
    old, m.still = m.still, True
    yield
    m.still = old


# the wall -------------------------------------------------------------------------------------------------------

def wall(m, long=9., top=1.5, low=-1.5, water=0., ladders=(), rings=(), stuff="ashlar", tint=STONE, cap=TREAD, deep=.62, age=.7, ends="", plain=False):
    """A quay of squared blocks from x = 0 to long, with coping stones deep metres wide along its edge, weed and slime where the tide reaches, and streaks under the
    stones. ladders: where one is let into it (their middles along x). rings: the same for iron rings. ends: l and r, where it stops and one sees its side.
    38 triangles a metre, plain 10; a ladder 320, plain 160; a ring 160, plain 70."""
    slots = [(x - SLOT / 2, low - .01, x + SLOT / 2, top + .01) for x in ladders]
    with _coursed(m):
        panel(m, stuff, [(0, low), (long, low), (long, top - .28), (0, top - .28)], slots, cut=3. if plain else 1.5, tint=tint)
        for side, x, way in (("l", 0, 1), ("r", long, -1)):
            m.quads(stuff, [[(x, deep - .1, low), (x, 0, low), (x, 0, top - .28), (x, deep - .1, top - .28)][::way]] * (side in ends), tint=tint)
    _tide(m, long, water, top, [(a, b) for a, _, b, _ in slots], ends)
    _coping(m, long, top, deep, [(a, b) for a, _, b, _ in slots], cap, plain)
    _streaked(m, long, top, slots, age)
    for x in ladders:
        ladder(m, x, top, low, water, let_in=True, stuff=stuff, tint=tint, plain=plain)
    for x in rings:
        ring(m, x, top - .62, rust=age, plain=plain)


def _tide(m, long, water, top, slots, ends):
    """Weed and slime along the wall, into every slot and out again."""
    way = [(0, .5)] * ("l" in ends) + [(x, 0) for x in lines(0, long, 2.2)] + [(long, .5)] * ("r" in ends)
    way = [p for p in way if not any(a - .05 < p[0] < b + .05 and p[1] == 0 for a, b in slots)]
    for a, b in slots:
        way += [(a, 0), (a, NICHE), (b, NICHE), (b, 0)]
    order = sorted(range(len(way)), key=lambda k: (way[k][0], k))
    docks.tideline(m, water=water, high=min(TIDE, top - .3 - water), folds=[way[k] for k in order])


def _coping(m, long, top, deep, slots, tint, plain):
    """Big flat stones along the edge, each a little out of line and higher or lower than the next. Behind a ladder's slot they begin further in."""
    stops = sorted([0, long, *[v for s in slots for v in s]])
    for k, (a, b) in enumerate(zip(stops, stops[1:])):
        cuts = lines(a, b, 2.6 if plain else 1.3)
        for p, q in zip(cuts, cuts[1:]):
            lift, out = m.dice.normal(0, .004), m.dice.normal(0, .006)
            box(m, "stone", (p + .002, NICHE if k % 2 else out - .05, top - .29), (q - .002, deep, top + lift), .022 * (not plain), 1.4, hide="b", tint=tint, vary=.06)


def _streaked(m, long, top, slots, age):
    """What the rain has washed out of the joints, and rust and moss here and there below them."""
    if not age:
        return
    wear.band(m, "streaks", 0, long, top - .28, 1.1, .75 * age, holes=slots)
    for x in np.arange(.9, long - .5, 1.9):
        x, w = x + m.rnd(-.5, .5), m.rnd(.3, .8)
        kind, high = m.pick(("drip", "moss", "blot", "drip")), m.rnd(.5, .9)
        if all(x + w / 2 < a or x - w / 2 > b for a, _, b, _ in slots):
            wear.stain(m, kind, x, top - .28, w, high, .8 * age)


# what is let into it ---------------------------------------------------------------------------------------------

def ladder(m, x=0., top=1.5, low=-1.2, water=0., wide=.4, let_in=False, grab=True, every=.3, stuff="ashlar", tint=STONE, iron=IRON, plain=False):
    """Iron rungs up a quay. let_in=False: bent bars standing out of any wall, its face at y = 0, 560 triangles for nine with their rust, plain 260. let_in=True: straight
    bars across a slot in a wall that has a hole for it, SLOT wide, as wall(ladders=) makes one; it lines the slot too. grab: two bars on the quay to hold on to."""
    if let_in:
        _niche(m, x, top, low, stuff, tint)
        for z in np.arange(top - .32, low + .05, -every):
            rod(m, "rust", (x - SLOT / 2, .075, z), (x + SLOT / 2, .075, z), .014, 4 if plain else 6, end="none", tint=iron)
    else:
        for z in np.arange(top - .12, low + .05, -every):
            _rung(m, x, z, wide, iron, .8 * (z > water + .5 and not plain), plain)
    for s in (-1, 1) if grab else ():
        u, near, far = x + s * (SLOT / 2 + .09), (.0, .04)[let_in], (.42, .5)[let_in]
        _bent(m, [(u, near, top - .01), (u, near, top + .3), (u, far, top + .3), (u, far, top - .01)], .017, .09, iron, plain)


def _rung(m, x, z, wide, iron, rust, plain):
    """One bent bar standing out of a wall, and what has run down from its two ends."""
    _bent(m, [(x - wide / 2, .01, z), (x - wide / 2, -.15, z), (x + wide / 2, -.15, z), (x + wide / 2, .01, z)], .013, .04, iron, plain)
    for s in (-1, 1) if rust else ():
        wear.stain(m, "rustrun", x + s * wide / 2, z - .01, .1, m.rnd(.27, .45), rust)


def _bent(m, path, r, round_, iron, plain):
    """A bar bent at its corners."""
    tube(m, "rust", path if plain else fittings.bend(path, round_, 1), r, 4 if plain else 5, end="none", tint=iron)


def _niche(m, x, top, low, stuff, tint):
    """The back and the cheeks of a slot for a ladder, darker than the wall, and its sill."""
    a, b, dark = x - SLOT / 2, x + SLOT / 2, mix(tint, "black", .25)
    with _coursed(m):
        panel(m, stuff, [(a, low), (b, low), (b, top - .28), (a, top - .28)], y=NICHE, cut=1.5, tint=dark)
        for e, s in ((a, 1), (b, -1)):
            m.quads(stuff, [[(e, 0, low), (e, NICHE, low), (e, NICHE, top - .28), (e, 0, top - .28)][::s]], tint=dark)
    m.quads(stuff, [[(a, 0, low), (b, 0, low), (b, NICHE, low), (a, NICHE, low)]], tint=dark)


def ring(m, x=0., z=.9, r=.11, rust=.8, tint=IRON, plain=False):
    """An iron ring to tie a boat to, hanging in an eye that is leaded into the wall, its rust run down the stone. 160 triangles, plain 70."""
    with m.at(x, 0, z):
        box(m, "rust", (-.05, -.016, -.05), (.05, .004, .05), 0 if plain else .005, hide="f", tint=tint)
        t = np.linspace(-.5, np.pi + .5, 3 if plain else 6)
        tube(m, "rust", [(0, -.012 - .05 * np.sin(v), .028 * np.cos(v)) for v in t], .011, 4, end="none", tint=tint)
        fittings.hoop(m, (.01, -.042, -r * .82), (.06, 1, .22), r, .013, "rust", 7 if plain else 12, tint)
        if rust:
            wear.stain(m, "rustrun", m.rnd(-.03, .03), -.03, m.rnd(.24, .36), m.rnd(.6, 1.), rust)


# stairs ----------------------------------------------------------------------------------------------------------

def stair(m, x=0., top=1.5, low=-.9, water=0., wide=1.6, landing=1.2, hand=1, out=False, riser=.19, going=.3, stuff="ashlar", tint=STONE, step=TREAD, bed=None, rope=True, weed=.7,
          worn=.014, plain=False):
    """A solid stone stair down from a quay into the water, its steps worn hollow: along the wall to the right (hand=1) or to the left (-1) of x, a landing so long
    before it, or with out=True straight out from the wall, x its middle. The wall itself is drawn by somebody else, and behind the landing nothing may stand on it.
    rope: a handrope through rings in the wall beside it. 1,200 triangles for 13 steps, 960 without the rope, plain 430. Gives back how far it reaches from x, or from the wall."""
    n = max(2, round((top - low) / riser))
    rise, far, bed = (top - low) / n, n * going, low - .5 if bed is None else bed
    with m.at(x + wide / 2, -landing, 0, turn=-90) if out else m.at(x, mirror=hand < 0):
        with docks.weedy(m, water, TIDE, weed):
            for k in range(-1, n):
                a, b = (-landing, 0) if k < 0 else (k * going, (k + 1) * going)
                z = top - rise * (k + 1)
                _step(m, a, b, wide, z, rise + .03, out, worn * (k >= 0), mix(step, SLIME, .8 * np.clip((water + TIDE - z) / TIDE, 0, 1)), plain)
            m.quads("stone", [[(-landing, y, z) for y, z in ((0, top - rise - .03), (-wide - .03, top - rise - .03), (-wide - .03, top), (0, top))]] * (not out), tint=step)
            _flank(m, -landing, far, wide, top, rise, going, bed, out, stuff, tint)
        if rope and not out:
            _handrope(m, far, top, rise / going, plain)
    return far + landing * bool(out)


def _step(m, a, b, wide, z, high, free, worn, tint, plain):
    """One step from a to b, its top at z and its nose at b, hollowed where people tread. free: one sees its far end too."""
    nose, parts, across = ([(a, 0), (b, 0), (b, -high)], ((0, 2), (1, 3)), 2) if plain else ([(a, 0), (b - .03, 0), (b - .008, -.006), (b, -.03), (b, -high)], ((0, 5),), 6)
    y = np.linspace(-wide - .03, .03 * free, across)
    dip = np.sin(np.linspace(0, np.pi, len(y))) ** 1.5 * worn * m.rnd(.4, 1.6)
    p = np.array([[(u, v, z + w - d * (w > -.05)) for v, d in zip(y, dip)] for u, w in nose])
    slide, tone = m.dice.uniform(0, 3, 2), tint if plain else tuple(stone.stone_tone(m, tint, .07))
    uv = np.array([[(v + slide[0], run + slide[1]) for v in y] for run in np.append(0, np.cumsum(np.hypot(*np.diff(nose, axis=0).T)))])
    for lo, hi in parts:                                                                   # a light one has a sharp edge
        m.grid("stone", p[lo:hi][::-1], uv=uv[lo:hi][::-1], tint=tone)
    for e, s in ((0, 1), (-1, -1))[:1 + free]:
        _cheek(m, p[:, e], a, z - high, s, slide, tone)


def _cheek(m, rim, a, low, s, slide, tone):
    """The end of a step, and the lip of it that hangs over the masonry: below, and behind, where the step above doesn't cover it."""
    y = rim[0, 1]
    rim = np.concatenate([rim, [(a, y, low)]])
    fan = np.array([(0, k + 1, k) for k in range(1, len(rim) - 1)])[:, ::s]
    m.put("stone", rim, fan, np.tile((0., -s, 0), (len(rim), 1)), rim[:, [0, 2]] + slide, tint=tone)
    b, top, y1 = rim[-2, 0], rim[0, 2], y + s * .05
    m.quads("stone", [[(a, y, low), (a, y1, low), (b, y1, low), (b, y, low)][::s], [(a, y, low), (a, y, top), (a, y1, top), (a, y1, low)][::s]], tint=tone)


def _flank(m, start, far, wide, top, rise, going, bed, free, stuff, tint):
    """The masonry a stair stands on: its sides under the steps, and both its ends."""
    with _coursed(m):
        for y, flip in ((-wide, False), (0., True))[:1 + free]:
            panel(m, stuff, [(start, bed), (0, bed), (0, top - rise - .01), (start, top - rise - .01)], y=y, flip=flip, cut=1.5, tint=tint)
            panel(m, stuff, [(0, bed), (far, bed), (far, top - rise * (far / going + 1) - .01), (0, top - rise - .01)], y=y, flip=flip, cut=1.5, tint=tint)
        foot = top - rise * far / going - .02
        m.quads(stuff, [[(far - .004, -wide, bed), (far - .004, 0, bed), (far - .004, 0, foot), (far - .004, -wide, foot)],
                        [(start, 0, bed), (start, -wide, bed), (start, -wide, top - rise - .03), (start, 0, top - rise - .03)]], tint=tint)


def _handrope(m, far, top, slope, plain):
    """A slack rope through rings in the wall beside a stair, a knot at its upper end."""
    spots = [(u, -.075, min(top - u * slope + .9, top - .38)) for u in np.arange(.15, far - .4, 1.7)]
    for p in spots:
        fittings.hoop(m, p, (1, 0, 0), .045, .01, "rust", 7, IRON)
        box(m, "rust", (p[0] - .03, -.036, p[2] - .03), (p[0] + .03, .004, p[2] + .03), 0, hide="f", tint=IRON)
    line = [q for a, b in zip(spots, spots[1:]) for q in fittings.hang(a, b, .1, 3 if plain else 6)[:-1]] + spots[-1:]
    end = np.array(spots[-1]) + [(.05, 0, -.03), (.07, .01, -.34)]                                # its tail hangs down from the last ring
    if len(spots) > 1:
        tube(m, "rope", [*line, *end], .018, 4 if plain else 6, tint="tan")
        m.grid("rope", *_knot(spots[0]), tint="tan")


def _knot(at, r=.034):
    """A stopper knot before the first ring, as a little ball."""
    a, b = np.linspace(0, 2 * np.pi, 7), np.linspace(-1.35, 1.35, 4)[:, None]
    n = np.stack(np.broadcast_arrays(np.sin(b), np.cos(b) * np.cos(a), np.cos(b) * np.sin(a)), -1)
    return n[::-1] * r + np.add(at, (-.03, 0, 0)), n[::-1]


# lights ----------------------------------------------------------------------------------------------------------

def lantern(m, x=0., y=0., z=0., high=1.1, w=.5, size=.9, tint=TREAD, iron="black", turn=0., hoop=45., plain=False, lights=True):
    """A stone pier high metres tall with a hoop of iron on it and a lantern hanging in the hoop, 1.1 m above the stone at size 1: for quays, bridges and garden walls.
    hoop: how the hoop stands to the pier, in degrees. 1,140 triangles, plain 470. It makes one light, unless lights=False."""
    with m.at(x, y, z, turn=turn):
        stone.pier(m, 0, 0, 0, high, w, None, not plain, tint=tint)
        with m.at(0, 0, high - .01, turn=hoop, size=size):
            a = np.linspace(0, np.pi, 7 if plain else 12)
            tube(m, "iron", [(.34 * np.cos(t) * (1 + .14 * np.sin(t)), 0, 1.1 * np.sin(t) ** .7) for t in a], .02, 4 if plain else 6, tint=iron)
            lamps.spanish_lantern(m, 0, 0, 1.09, .16, 1.15, tint=iron, plain=plain, lights=lights)

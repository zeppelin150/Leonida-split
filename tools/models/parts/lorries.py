"""Flat-nosed lorries of thirty and forty years ago, for yards, quays, markets and back streets. They are scenery like the cars of cars.py and not to be driven.

lorry() stands on z = 0 with its middle at the origin, its nose to +y. What is behind the cab is a choice (BACKS), and its floor is DECK above the ground: what you
load on it stands there, in the lorry's own frame from y = .1 - long / 2 to long / 2 - 2.
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.letters import flat, lay, moved, onto
from shop.mesh import box_uv, net_normals
from shop.solids import beam, box, lathe, rod

from .bodies import noise
from .cars import LENS, _coat, _frame, _looking
from .dice import shaped
from .fittings import hoop
from .modern import bars
from .wear import band

REAR, CORNER = -1.72, .17                                               # of the cab, whose nose is at y = 0: its back, and how round its front corners are
SILL, CREASE, BELT, TOP, DECK = .5, 1.02, 1.36, 2.2, 1.                 # heights: its lower edge, a fold in its sheet, the foot of the windows, the roof, the floor behind it
R, ARCH, AXLE, BEHIND = .41, .5, -1.12, 1.3                             # its wheels, the arch over one, where the front axle is, and how far the rear one is from the tail
SIDE, SCREEN, HIGH = (0, .13, .88, 1), (-1, -.94, 0, .94, 1), (0, .08, .87, 1)     # where the windows are cut out of the upper cab, as shares
WIDE, SEEN = 1.05, (None, "flat", "stakes")                             # half the width of what is behind the cab, and behind what one sees its rear window
FLANK = 17.                                                             # a tank's sides are flat for so many degrees up and down, where words stand on them


def lorry(m, x=0., y=0., z=0., turn=0., tint="#3f6f8f", back="box", second="cream", long=6.2, rust=.3, stands="wheels", words=None, ink="navy", plate=None, glass=True, plain=False):
    """An old flat-nosed lorry, its nose to +y, 2.1 m wide and long from end to end. 1,800 to 2,400 triangles, plain 1,000 to 1,450 with dark windows.
    back: box (closed, with doors behind), flat (boards and a headboard), stakes (a flat one between slatted sides), tipper (a steel trough), tank (for water or fuel)
    or None (the bare frame). tint paints the cab, second what is behind it. words: what both its sides say in ink, 15 to 30 a letter: large on a box or a tank, otherwise on the
    doors. stands: wheels or blocks (its wheels are gone). rust, glass and plate as in cars.car. The floor of its back is 1 m up, for what you load on it."""
    end, coat = long / 2, _coat(tint, .3 + .7 * rust, m.rnd(0, 9), SILL)
    behind, rear = _coat(second, .3 + .7 * rust, m.rnd(0, 9), DECK), (-end, end + REAR - .1)
    with m.at(x, y, z, turn):
        with m.at(0, end, 0):
            _cab(m, coat, back in SEEN), _panes(m, back in SEEN, glass, plain), _well(m), _nose_things(m, plate, plain, LENS[bool(glass)]), _mirrors(m, plain)
            if not plain:
                _inside(m), _seams(m)
        _chassis(m, end, plain)
        for s in (-1, 1):
            _wheel(m, s, end + AXLE, False, stands, plain), _wheel(m, s, BEHIND - end, True, stands, plain)
        if back:
            BACKS[back](m, *rear, behind, second, plain)
        with m.at(0, -end, 0):
            _tail(m, plate, plain)
        if words:
            _words(m, words, ink, end, rear, back)
        if rust > .15:
            _rust(m, end, rear, rust, back)


# the cab, in a frame of its own with its nose at y = 0 -----------------------------------------------------------------

def _half(z):
    return np.interp(z, (SILL, CREASE, BELT, TOP), (.95, .99, .975, .91))


def _fore(z):
    return -.06 - .3 * np.clip((np.asarray(z) - BELT) / (TOP - BELT), 0, 1)


def _round(z):
    """Its front at a height, from the right corner to the left one."""
    w, f, c = _half(z), _fore(z), CORNER * .293
    right = [(w, f - CORNER), (w - c, f - c), (w - CORNER, f)]
    return np.array([(*p, z) for p in [*right, (0, f + .04), *((-a, b) for a, b in right[::-1])]])


def _flank(s):
    """Its side above the belt: u from its back to the front corner, v from the belt to the roof."""
    def at(u, v):
        z = BELT + (TOP - BELT) * v
        return s * _half(z), REAR + (_fore(z) - CORNER - REAR) * u, z
    return at


def _windscreen(u, v):
    z = BELT + (TOP - BELT) * v
    return u * (_half(z) - CORNER), _fore(z) + .04 * (1 - np.abs(u)), z          # straight on either side of the middle, as the nose below and the roof above


def _behind(u, v):
    z = BELT + (TOP - BELT) * v
    return u * _half(z), REAR, z


def _openings(rear):
    """Each opening of the cab: its surface, the places of its cuts, which cells are window, and a place that its faces look at."""
    sides = [(_flank(s), SIDE, {(1, 1)}, (s * 9., 0, 1.8)) for s in (-1, 1)]
    return sides + [(_windscreen, SCREEN, {(1, 1), (2, 1)}, (0, 9., 3.)), (_behind, (-1, -.62, .62, 1), {(1, 1)} if rear else {}, (0, -9., 2.))]


def _foot(y):
    """The lower edge of its side: the sill, or the arch over the wheel."""
    return np.maximum(SILL, R + np.sqrt(np.clip(ARCH ** 2 - (np.asarray(y) - AXLE) ** 2, 0, None)))


YS = np.unique([REAR, *(AXLE + ARCH * np.cos(np.linspace(math.pi, 0, 7))), -.06 - CORNER])


def _cab(m, coat, rear):
    """Its sheet: sides, nose, the frames round the windows, and the roof."""
    for s in (-1, 1):
        z = np.stack([_foot(YS), np.maximum(_foot(YS), CREASE), 0 * YS + BELT])
        p = np.stack([s * _half(z), np.broadcast_to(YS, z.shape), z], -1)[:, ::s]
        m.grid("bodywork", p, tint=coat(p))
    nose = np.stack([_round(z) for z in (SILL, CREASE, BELT)])
    m.grid("bodywork", nose, tint=coat(nose))
    over = np.stack([_round(z) for z in (BELT, TOP)])
    for part in (over[:, :3], over[:, 4:]):
        m.grid("bodywork", part, tint=coat(part))
    for S, us, holes, to in _openings(rear):
        q = _looking(_frame(S, us, HIGH, holes), to)
        m.quads("bodywork", q, tint=coat(q))
    low = np.array([[(-_half(a), REAR, a), (_half(a), REAR, a), (_half(c), REAR, c), (-_half(c), REAR, c)] for a, c in ((SILL, CREASE), (CREASE, BELT))])
    m.quads("bodywork", low, tint=coat(low))
    edge = np.array([(_half(TOP), REAR, TOP), *_round(TOP), (-_half(TOP), REAR, TOP)])
    middle = edge.mean(0) * (0, 1, 0) + (0, 0, TOP + .075)
    edge = np.concatenate([edge, edge[:1]])
    inner = middle * (1, 1, 0) + (edge - middle) * (.84, .84, 0) + (0, 0, TOP + .06)
    roof = np.stack([edge, inner])
    m.grid("bodywork", roof, tint=coat(roof))
    fan, n = np.concatenate([inner[:-1], middle[None]]), len(inner) - 1
    m.put("bodywork", fan, np.array([(k, (k + 1) % n, n) for k in range(n)]), np.broadcast_to((0., 0, 1), fan.shape), tint=coat(fan))


def _panes(m, rear, glass, plain):
    """Green glass, or nearly black panes where nothing is drawn behind them."""
    q = np.concatenate([_looking([f for i, j in holes for f in _frame(S, us[i:i + 2], HIGH[j:j + 2])], to) for S, us, holes, to in _openings(rear) if holes])
    if plain:
        m.quads("gelcoat", q, tint=np.tile([light("#101517"), light("#101517"), light("#3c4a4f"), light("#3c4a4f")], (len(q), 1)) if glass else "#0b0b0b")
    elif glass:
        m.quads("glass", [*q, *(p[::-1] for p in q)], tint="#4f5d56", fade=.42)


def _well(m):
    """What is dark behind its front arches, and between them, the floor that one would look through, and what is below, for a lorry on a ramp."""
    y = YS[np.abs(YS - AXLE) < ARCH + .003]
    for s in (-1, 1):
        out = np.stack([s * _half(_foot(y)), y, _foot(y)], -1)
        back = out * (0, 1, 1) + (s * .52, 0, 0)
        m.quads("smooth", _looking([[out[k], out[k + 1], back[k + 1], back[k]] for k in range(len(y) - 1)], (s * .7, AXLE, R)), tint="#141210")
        low = back * (1, 1, 0) + (0, 0, SILL)
        m.quads("smooth", _looking([[back[k], back[k + 1], low[k + 1], low[k]] for k in range(1, len(y) - 2)], (s * 9., AXLE, R)), tint="#0d0c0b")
    box(m, "iron", (-.52, REAR + .004, .46), (.52, -.12, .9), 0, hide="t", tint="#1d1a18")
    w, nose = _half(SILL), _round(SILL)
    low = [[(s * .5, a, SILL), (s * w, a, SILL), (s * w, c, SILL), (s * .5, c, SILL)] for s in (-1, 1) for a, c in ((REAR, y[0]), (y[-1], nose[0, 1]))]
    low += [[nose[k], nose[k + 1], nose[5 - k], nose[6 - k]] for k in (0, 1)] + [[nose[2], nose[3], nose[3], nose[4]]]
    m.quads("iron", _looking(low, (0, -.9, -99.)), tint="#1d1a18")
    m.quads("smooth", [[(-a, y, .95), (a, y, .95), (c, x, .95), (-c, x, .95)] for a, y, c, x in ((.97, REAR, .97, -.24), (.97, -.24, .8, -.07))], tint="#1d1b1a")          # narrower where its front corners are round


def _inside(m):
    """A bench over the engine, a dashboard and the wheel, which lies flatter than a car's."""
    box(m, "smooth", (-.86, REAR + .1, .95), (.86, REAR + .62, 1.26), 0, hide="b", tint="#4a3c31")
    with m.at(0, REAR + .2, 1.24, tip=10):
        box(m, "smooth", (-.86, -.07, 0), (.86, .05, .56), .03, 9., "b", tint="#4a3c31")
    box(m, "smooth", (-.94, -.5, .95), (.94, -.24, BELT + .03), 0, hide="b", tint="#201e1c")
    lean = lambda p: p - ((p[:, 1:2] > -.1) & (p[:, 2:] > BELT)) * (0, .022, 0)          # back with the nose, or its corners come out below the windscreen
    shaped(m, lean, box, "smooth", (-.79, -.24, 1.), (.79, -.06, BELT + .03), 0, hide="bk", tint="#201e1c")
    hoop(m, (-.42, -.62, 1.43), (0, -.35, .93), .21, .013, "plastic", 10, "#1a1817")


def _nose_things(m, plate, plain, lens):
    """Grille, lamps, bumper and number plate, as on a wall whose outside is -y."""
    with m.at(0, -.06, 0, turn=180):
        m.quads("smooth", [[(-.56, -.044, .98), (.56, -.044, .98), (.56, -.044, 1.2), (-.56, -.044, 1.2)]], tint="#121314")
        bars(m, "steel", [(-.57, v - .011, .57, v + .011) for v in np.linspace(.99, 1.19, 3 if plain else 5)], -.062, -.03, tint="silver")
        for s in (-1, 1):
            box(m, "steel", (s * .68 - .11, -.05, .69), (s * .68 + .11, .03, .87), 0, hide="f", tint="silver")
            box(m, "smooth", (s * .68 - .09, -.058, .71), (s * .68 + .09, -.04, .85), 0, hide="f", tint=lens)
            box(m, "plastic", (s * .845 - .035, -.02, .7), (s * .845 + .035, .09, .86), 0, hide="f", tint="orange")
        box(m, "steel", (-1., -.085, .4), (1., .1, .62), 0 if plain else .02, 9., tint="#26282a")
        m.quads("smooth", [[(-.16, -.088, .445), (.16, -.088, .445), (.16, -.088, .575), (-.16, -.088, .575)]], tint="cream")
        if plate:
            flat(m, "smooth", [("navy", moved(lay(plate, "block", fit=(.28, .08), fine=.1), 0, .51))], -.09)


def _mirrors(m, plain):
    """On two arms each, in the light form on one."""
    for s in (-1, 1):
        a = s * (_half(1.9) + .2)
        for z in (1.76,) if plain else (1.52, 2.):
            rod(m, "iron", (s * (_half(z) - CORNER * .31), _fore(z) - CORNER * .31, z), (a, -.22, z), .009 + .005 * plain, 3 if plain else 4, end="none", tint="#1c1d1f")
        box(m, "plastic", (a - .085, -.245, 1.5), (a + .085, -.2, 2.02), 0, tint="#1c1d1f")
        m.quads("smooth", [[(a - .07, -.2465, 1.52), (a + .07, -.2465, 1.52), (a + .07, -.2465, 2.), (a - .07, -.2465, 2.)]], tint="#aebcc2")


def _seams(m):
    """The gaps round its doors, handles, a step under each, and the wipers."""
    for s in (-1, 1):
        for at, low in ((-1.685, SILL + .01), (-.34, SILL + .01)):
            z = np.array([low, CREASE, BELT])
            p = np.stack([np.stack([s * (_half(z) + .0036), 0 * z + at + d, z], -1) for d in (-.005, .005)], 1)[:, ::s]
            m.grid("smooth", p, tint="#15130f")
        box(m, "plastic", (min(s * .98, s * 1.), -1.62, 1.2), (max(s * .98, s * 1.), -1.48, 1.235), 0, hide="lr"[s < 0], tint="#1c1d1f")
    for u in (0., -.62):
        net = np.array([[_windscreen(u + d, v + .06 * (d < .1)) for d in (.58, .04)] for v in (.1, .125)]) + (0, .012, .004)
        m.both("plastic", net, thick=.001, tint="#15130f")


# under it --------------------------------------------------------------------------------------------------------------

def _chassis(m, end, plain):
    """Two rails from the cab to the tail, the rear axle, a tank for fuel, flaps behind the wheels."""
    at = BEHIND - end
    for s in (-1, 1):
        box(m, "iron", (s * .42 - .035, .06 - end, .66), (s * .42 + .035, end + REAR, .84), 0, tint="#2a2622")
        m.both("rubber", [[(s * .78 - .24, at - .56, .2), (s * .78 + .24, at - .56, .2)], [(s * .78 - .24, at - .52, .84), (s * .78 + .24, at - .52, .84)]], thick=.001, tint="#22201e")
    rod(m, "iron", (-.62, at, R), (.62, at, R), .06, 6, end="none", tint="#2a2622")
    if not plain:
        lathe(m, "iron", [(0, -.17), (.15, -.09), (.15, .09), (0, .17)], 0, at, R, 8, tint="#2a2622")
    lo, hi = at + .72, end + REAR - .12
    box(m, "steel", (.5, lo, .42), (.94, min(hi, lo + .9), .82), 0 if plain else .05, 9., tint="#5c5f5e")
    box(m, "iron", (-.9, lo + .1, .5), (-.5, min(hi, lo + .6), .8), 0, tint="#2f2c29")


def _wheel(m, s, y, rear, stands, plain):
    """A wheel, behind a pair of them, the outer one hollow; or the hub that is left, and a block under the axle."""
    seg = 9 if plain else 12
    with m.at(s * .95, y, R, lean=90 * s):
        if stands == "blocks":
            return lathe(m, "iron", [(0, -.3), (.17, -.3), (.17, -.14), (.08, -.13), (.07, -.02), (0, -.02)], seg=9, limit=40, tint="#7a5a46"), _block(m, s, y)
        tyre = [(R, -.21), (R, -.04), (R * .93, 0), (R * .6, -.006)]
        lathe(m, "rubber", [(R * .8, -.215) if rear else (0, -.2), *tyre[:2], *tyre[2 + plain:]], seg=seg, limit=50, tint="#2b2a28")
        dish = [(R * .61, -.006), (R * .54, -.12), (.11 - .11 * plain, -.14)] if rear else [(R * .61, -.006), (R * .57, -.05), (.11 - .11 * plain, -.02)]
        lathe(m, "steel", dish, seg=seg, limit=50, tint="#a7a69c")
        if rear:
            lathe(m, "rubber", [(.05, -.43), (R, -.44), (R, -.21 - .06 * (not plain)), (R * .8, -.21)][:3 + (not plain)], seg=seg, limit=50, tint="#22211f")
        if not plain:
            lathe(m, "steel", [(.112, dish[-1][1] - .005), (.095, dish[-1][1] + .07), (0, dish[-1][1] + .08)], seg=7, limit=40, tint="#77756c")
            a = np.arange(6)[:, None] * math.pi / 3
            way, across, z = np.concatenate([np.cos(a), np.sin(a), 0 * a], 1), np.concatenate([-np.sin(a), np.cos(a), 0 * a], 1), np.array([0, 0, (-.13 if rear else -.03) + .008])
            m.quads("smooth", np.stack([way * .15 - across * .022 + z, way * .2 - across * .026 + z, way * .2 + across * .026 + z, way * .15 + across * .022 + z], 1), tint="#171512")


def _block(m, s, y):
    """Under an axle whose wheel is gone; drawn from the wheel's own frame."""
    with m.at(0, 0, 0, lean=-90 * s), m.at(-s * .95, -y, -R):
        box(m, "cinder", (s * .6 - .1, y - .2, 0), (s * .6 + .1, y + .2, R - .11), 0, hide="b", tint="silver")
        box(m, "bare", (s * .6 - .15, y - .14, R - .11), (s * .6 + .15, y + .14, R - .06), 0, tint="tan")


def _tail(m, plate, plain):
    """A bar low at the back that no car gets under, its lamps and the plate; outside is -y."""
    box(m, "steel", (-.98, .03, .5), (.98, .11, .62), 0, tint="#26282a")
    for s in (-1, 1):
        box(m, "iron", (s * .42 - .03, .05, .62), (s * .42 + .03, .1, .68), 0, hide="tb", tint="#2a2622")
        box(m, "plastic", (s * .8 - .15, .005, .66), (s * .8 + .15, .05, .78), 0, tint="#a3201c")
        if not plain:
            box(m, "plastic", (s * .7 - .035, -.001, .67), (s * .7 + .035, .01, .77), 0, hide="f", tint="orange")
    m.quads("smooth", [[(-.16, .027, .5), (.16, .027, .5), (.16, .027, .62), (-.16, .027, .62)]], tint="cream")          # no higher than the bar, for its back is open
    if plate:
        flat(m, "smooth", [("navy", moved(lay(plate, "block", fit=(.28, .08), fine=.1), 0, .56))], .025)


# what is behind the cab ---------------------------------------------------------------------------------------------------

def _sheet(m, coat, o, across, up, n=(3, 2), stuff="bodywork"):
    """A flat side from its lower left corner, with corners enough for the blotches of old paint."""
    i, j = np.meshgrid(np.linspace(0, 1, n[1] + 1), np.linspace(0, 1, n[0] + 1), indexing="ij")
    p = np.asarray(o, float) + j[..., None] * np.asarray(across, float) + i[..., None] * np.asarray(up, float)
    m.grid(stuff, p, tint=coat(p))


def _deck(m, y0, y1, tint="#33353a", boards=True):
    """The floor: a steel edge, boards on top, dark from below."""
    box(m, "steel", (-WIDE, y0, DECK - .14), (WIDE, y1, DECK), 0, hide="tb", tint=tint)
    m.quads("iron", [[(-WIDE, y1, DECK - .14), (WIDE, y1, DECK - .14), (WIDE, y0, DECK - .14), (-WIDE, y0, DECK - .14)]], tint="#1d1a18")
    xs = np.linspace(-WIDE, WIDE, 8 if boards else 2)
    for a, b in zip(xs, xs[1:]):
        m.quads("dock" if boards else "steel", [[(a, y0, DECK), (b, y0, DECK), (b, y1, DECK), (a, y1, DECK)]], tint=light("#ddd2bd") * m.rnd(.75, 1.) if boards else tint)


def _closed(m, y0, y1, coat, tint, plain, top=2.95):
    """A closed box in an edge of metal, with two doors behind."""
    low, long, w = DECK - .14, y1 - y0, WIDE - .004
    for s in (-1, 1):
        _sheet(m, coat, (s * w, y0 if s > 0 else y1, low), (0, s * long, 0), (0, 0, top - low), (4, 2))
    _sheet(m, coat, (w, y1 - .01, low), (-2 * w, 0, 0), (0, 0, top - low), (2, 2)), _sheet(m, coat, (-w, y0 + .01, low), (2 * w, 0, 0), (0, 0, top - low), (2, 2))
    _sheet(m, coat, (-w, y0 + .01, top), (2 * w, 0, 0), (0, long - .01, 0), (2, 4))
    m.quads("iron", [[(-w, y1, low), (w, y1, low), (w, y0, low), (-w, y0, low)]], tint="#1d1a18")
    edge = dict(bevel=0, tint="silver", vary=0.)
    for s in (-1, 1):
        for z in (low + .03, top - .03):
            beam(m, "steel", (s * (WIDE - .02), y0, z), (s * (WIDE - .02), y1, z), .05, .07, **edge)
        for y in (y0 + .025, y1 - .025):
            beam(m, "steel", (s * (WIDE - .02), y, low + .06), (s * (WIDE - .02), y, top - .06), .05, .05, end="none", up=(0, 1, 0), **edge)
    for z in (low + .03, top - .03):
        for y in (y0 + .025, y1 - .025):
            beam(m, "steel", (.045 - WIDE, y, z), (WIDE - .045, y, z), .05, .07, end="none", **edge)
    with m.at(0, y0, 0):
        _doors(m, low + .07, top - .07, plain)


def _doors(m, low, top, plain):
    """Two doors: the gap between them, a rod down each with its handle, hinges."""
    m.quads("smooth", [[(-.006, .008, low), (.006, .008, low), (.006, .008, top), (-.006, .008, top)]], tint="#15130f")
    for s in (-1, 1):
        box(m, "steel", (s * .16 - .014, -.03, low), (s * .16 + .014, -.006, top), 0, hide="f", tint="#9a9b98")
        box(m, "steel", (s * .29 - .13, -.045, 1.45), (s * .29 + .13, -.03, 1.49), 0, tint="#8d8e8b")
        for z in () if plain else np.linspace(low + .25, top - .25, 3):
            box(m, "steel", (s * .93 - .09, -.012, z - .035), (s * .93 + .09, .011, z + .035), 0, hide="f", tint="#9a9b98")


def _flat(m, y0, y1, coat, tint, plain):
    """Boards, and a board at their head that keeps the load out of the cab."""
    _deck(m, y0, y1)
    for s in (-1, 1):
        box(m, "steel", (s * (WIDE - .04) - .035, y1 - .07, DECK), (s * (WIDE - .04) + .035, y1, DECK + 1.), 0, hide="b", tint=tint)
    for z in (.14, .42, .7, .94):
        box(m, "gloss", (.075 - WIDE, y1 - .055, DECK + z - .09), (WIDE - .075, y1 - .02, DECK + z + .05), 0, hide="lr", tint=tint, vary=.05)


def _stakes(m, y0, y1, coat, tint, plain):
    """Slatted sides round the boards: what goes to market on it, goats or melons or cane, needs air."""
    _deck(m, y0, y1)
    rows = (.17, .47, .77) if plain else (.12, .34, .56, .78)
    runs = [((WIDE - .02, y0 + .04), (WIDE - .02, y1)), ((WIDE - .06, y1 - .02), (.06 - WIDE, y1 - .02)), ((.02 - WIDE, y1), (.02 - WIDE, y0 + .04)), ((.06 - WIDE, y0 + .03), (WIDE - .06, y0 + .03))]
    for a, b in runs:
        long = math.dist(a, b)
        with m.along(a, b):
            for v in rows:
                box(m, "gloss", (0, -.012, DECK + v - .07), (long, .014, DECK + v + .07), 0, tint=tint, vary=.06)
            for u in np.linspace(.07, long - .07, max(2, round(long / (1.3 if plain else .9)) + 1)):
                box(m, "gloss", (u - .035, .014, DECK), (u + .035, .05, DECK + rows[-1] + .09), 0, hide="b", tint=tint, vary=.06)


def _tipper(m, y0, y1, coat, tint, plain, high=.62):
    """A trough of sheet steel with ribs, and a shield over the cab's back."""
    w, top = WIDE - .03, DECK + high
    _deck(m, y0 + .02, y1, tint, False)
    for a, b in (((w, y0 + .04), (w, y1)), ((w, y1), (-w, y1)), ((-w, y1), (-w, y0 + .04)), ((-w, y0 + .04), (w, y0 + .04))):
        a, b = np.array([*a, DECK]), np.array([*b, DECK])
        up = (0, 0, high + .5 * (a[1] == b[1] == y1))
        _sheet(m, coat, a, b - a, up, (3, 1))
        with m.along(a[:2], b[:2]):
            long = math.dist(a, b)
            m.quads("steel", [[(long, .002, DECK), (0, .002, DECK), (0, .002, DECK + up[2]), (long, .002, DECK + up[2])]], tint="#8f8172")
            box(m, "steel", (-.03, -.05, DECK + up[2] - .03), (long + .03, .03, DECK + up[2] + .035), 0, tint=tint)
            for u in np.linspace(.05, long - .05, max(2, round(long / (1.2 if plain else .7)) + 1)):
                box(m, "steel", (u - .035, -.045, DECK), (u + .035, .001, DECK + up[2] - .03), 0, hide="tf", tint=tint)


def _tank(m, y0, y1, coat, tint, plain):
    """An oval tank on two saddles, its lid on top, a ladder behind."""
    a, b, c, n = .98, .66, DECK + .72, 4 if plain else 7
    angle = np.radians([-FLANK, *np.linspace(FLANK, 180 - FLANK, n), *np.linspace(180 + FLANK, 360 - FLANK, n)])
    ends = [(0., y0 + .1), (.55, y0 + .12), (.93, y0 + .2), (1., y0 + .3)]
    line = ends + [(1., (y0 + y1) / 2)] + [(r, y0 + y1 - y) for r, y in ends[::-1]]
    net = np.array([[(a * r * math.cos(v), y, c + b * r * math.sin(v)) for r, y in line] for v in angle])
    n, paint = net_normals(net), np.reshape(coat(net), net.shape)
    for cols, uv in ((slice(0, 4), net[:, :4, ::2]), (slice(3, -3), None), (slice(-4, None), net[:, -4:, ::2])):          # its ends have their grain laid on from behind and from in front
        m.grid("bodywork", net[:, cols], n[:, cols], uv, tint=paint[:, cols].reshape(-1, 3))
    _deck(m, y0, y1, "#33353a", False)
    for y in (y0 + .75, y1 - .75):
        box(m, "steel", (-.62, y - .06, DECK), (.62, y + .06, c - .42), 0, hide="b", tint="#33353a")
    lathe(m, "steel", [(.25, c + b - .03), (.25, c + b + .07), (.28, c + b + .075), (.28, c + b + .11), (0, c + b + .13)], 0, (y0 + y1) / 2, 0, 8 if plain else 12, tint=tint)
    if not plain:
        with m.at(0, y0 + .035, 0):
            _ladder(m, DECK, c + b + .05)


def _ladder(m, z0, z1):
    for s in (-1, 1):
        box(m, "steel", (s * .19 - .015, -.015, z0), (s * .19 + .015, .015, z1), 0, hide="b", tint="#9a9b98")
    for z in np.arange(z0 + .2, z1 - .05, .28):
        box(m, "steel", (-.175, -.01, z - .012), (.175, .01, z + .012), 0, hide="lr", tint="#9a9b98")


BACKS = dict(box=_closed, flat=_flat, stakes=_stakes, tipper=_tipper, tank=_tank)


# paint and rust ------------------------------------------------------------------------------------------------------------

def _words(m, words, ink, end, rear, back):
    """On both flanks: large on a box or a tank, otherwise small on the doors."""
    large, long = back in ("box", "tank"), rear[1] - rear[0]
    y, z, out = ((rear[0] + rear[1]) / 2, 2.05 if back == "box" else DECK + .72, WIDE + .03) if large else (end - 1.02, 1.17, 1.02)
    size = ((long * .74, .62) if back == "box" else (long * .6, .29)) if large else (.84, .15)
    for s in (-1, 1):
        with m.along((s * out, y - s), (s * out, y + s)):
            flat(m, "smooth", [(ink, moved(lay(words, "block", fit=size, fine=.08), 1., z))], over=onto(m, .003, .3, .4))


def _rust(m, end, rear, much, back):
    """Rust along the sills and over the front wheels, and what rain has washed down the sides of a box."""
    for s in (-1, 1):
        z = np.stack([_foot(YS), np.maximum(_foot(YS), CREASE)])
        p = np.stack([s * (_half(z) + .0025), np.broadcast_to(YS + end, z.shape), z], -1)[:, ::s]
        q = p.reshape(-1, 3)
        fade = np.clip(.3 + much * np.repeat([.95, .1], len(YS)) * (.35 + .65 * (1 + noise(q, .5, 3.))), 0, 1)
        m.grid("rustspots", p, uv=box_uv(q, np.broadcast_to((s * 1., 0, 0), q.shape)) + m.slide(2), tint="#c2ab95", fade=fade)
        if back == "box":
            y0, y1 = rear
            with m.along((s * WIDE, y0 if s > 0 else y1), (s * WIDE, y1 if s > 0 else y0)):
                band(m, "streaks", .05, y1 - y0 - .05, 2.89, 1.1, .5 * much + .1, .0015)

"""Gardens of the villas of Islas del Sol: palms taller than the roofs, beds grown full, lawns, climbers with a stem to them, and the different ways up from the street. Trees and
shrubs are the shared ones in their light form, 200 to 500 triangles each, for every villa stands on the islands twenty times over."""
import math

import numpy as np

from parts import gardens, plants_more, planting
from parts.leaves import cards, stalk
from parts.mouldings import blocks
from shop.mesh import unit
from shop.solids import box, floor, lathe, sweep

from .villas_shell import EDGE, FLOOR, FOOT

# what stands up over the roofs ------------------------------------------------------------------------------------------

PALMS = {
    "coconut": lambda m, h, p: plants_more.palm(m, h, (.12 * h, .03 * h), nuts=0 if p else 5, plain=p), "royal": lambda m, h, p: plants_more.royal(m, h, plain=p),
    "christmas": lambda m, h, p: plants_more.royal(m, h, 8, 1.3, .07, plain=p), "date": lambda m, h, p: plants_more.datepalm(m, h, plain=p),
    "cabbage": lambda m, h, p: plants_more.cabbage(m, h, plain=p),
}


def trees(m, *spots, z=FLOOR, full=()):
    """Palms and small trees: (kind, x, y, how high, turn), and for a tree how wide if that isn't about as much. Kinds are those of PALMS, or a tree of plants_more.TREES. A
    coconut palm leans towards turn, counted in degrees from +x. full lists those, counted from 0, that get all their leaves."""
    for k, (kind, x, y, high, turn, *wide) in enumerate(spots):
        with m.at(x, y, z, turn=turn):
            if kind in PALMS:
                PALMS[kind](m, high, k not in full)
            else:
                plants_more.tree(m, kind, high, *(wide or (high * .95,)), plain=k not in full)


# what grows at their feet -----------------------------------------------------------------------------------------------

SIDE = dict(k=0, r=1, f=2, l=3)                                  # the sides of a bed by their letters, as planting numbers them


def planted(m, x0, y0, x1, y1, mix="yard", high=1.1, back="", kerb="chalk", edge=.1, rise=.14, z=FLOOR, stuff="stone", bevel=.012, plain=True, **how):
    """A bed grown full of shrubs that run into each other, with a kerb round it. back names the sides that lean on a wall, where there is no kerb and nothing grows through: l, r,
    k (-y) and f (+y). kerb=None leaves it out everywhere, so that the plants stray over the floor. About 130 triangles a square metre."""
    if kerb:
        for side, lo, hi in (("l", (x0, y0), (x0 + edge, y1)), ("r", (x1 - edge, y0), (x1, y1)), ("k", (x0 + edge, y0), (x1 - edge, y0 + edge)), ("f", (x0 + edge, y1 - edge), (x1 - edge, y1))):
            if side not in back:
                box(m, stuff, (*lo, z - .04), (*hi, z + rise), bevel=bevel, cut=2.5, hide="b", tint=kerb)
        x0, x1, y0, y1 = (v + s * .05 * (c not in back) for v, s, c in ((x0, 1, "l"), (x1, -1, "r"), (y0, 1, "k"), (y1, -1, "f")))
    with m.at(0, 0, z + (rise * .6 if kerb else 0)):
        planting.thicket(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], mix, high, [SIDE[c] for c in back], plain=plain, **how)


def lawn(m, x0, y0, x1, y1, z=FLOOR, high=.05, kerb=None, tufts=3., tint=None, soil="#7c8456"):
    """Grass laid on the terrace, a little over its paving, its cut edge showing; longer blades stand along it where the mower doesn't reach, so many to a metre."""
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    floor(m, "lawn", ring, z + high, cut=2., tint=tint)
    m.quads("stone" if kerb else "lawn", [[(*a, z - .01), (*b, z - .01), (*b, z + high), (*a, z + high)] for a, b in zip(ring, ring[1:] + ring[:1])], tint=kerb or soil)
    t = m.dice.uniform(0, 1, int(tufts * 2 * (x1 - x0 + y1 - y0)))
    a = np.array(ring, float)[m.dice.choice(4, len(t), p=np.array([x1 - x0, y1 - y0] * 2) / (2 * (x1 - x0 + y1 - y0)))]
    step = {tuple(p): np.subtract(q, p) for p, q in zip(ring, ring[1:] + ring[:1])}
    spots = a + np.array([step[tuple(p)] for p in a]) * t[:, None] + m.dice.normal(0, .03, a.shape)
    gardens.tuft(m, "grass", np.column_stack([spots, np.full(len(t), z + high - .01)]), m.dice.uniform(.07, .15, len(t)), 2)


def climbing(m, *runs, colour="magenta", thick=.26, share=.5, foot=.22, each=30, wall=True, size=1.):
    """A climber along runs of points in a wall's frame, the first from the ground: bare wood below, leaves all along, small sprays of flowers where the sun gets at them. The
    shared one is nearly all flowers in its light form and looks like pink balls on a string. each: how many sprays a metre, size: how big they are. 130 triangles a metre."""
    for k, run in enumerate(runs):
        run = np.asarray(run, float)
        stalk(m, "bark", run, .03 if k == 0 else .018, .4, 4, .8)
        far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(run, axis=0), axis=1))]
        count = int(far[-1] * each)
        t = m.dice.uniform(0 if k else foot, 1, count)
        at = np.stack([np.interp(t * far[-1], far, run[:, c]) for c in range(3)], -1)
        d = unit(m.dice.normal(0, 1, (count, 3)) + (0, -.45, .3))
        lump = thick * (.62 + .38 * np.sin(t * far[-1] * 4.7 + m.rnd(0, 6))) * (1 - .45 * t ** 2) * m.dice.uniform(.55, 1., count)
        p = at + d * lump[:, None]
        if wall:
            p[:, 1] = np.minimum(p[:, 1], -.05)
        red = m.dice.random(count) < share * np.clip(.75 + .7 * d[:, 2] - .3 * d[:, 1], .05, 1.5)
        _sprays(m, "vine", p[~red], d[~red], at[~red], .33 * size, -.5), _sprays(m, colour, p[red] + d[red] * .03, d[red], at[red], .25 * size, 0.)


def quilt(m, spine, colour="magenta", deep=.5, share=.6, size=.5, each=15.):
    """A climber that has won: it hangs over a wall like a quilt, in folds, in flower where the sun gets at it and green in the hollows. spine: its middle line in the wall's frame,
    as (x, z, half its width there); each: how many sprays a square metre. 60 triangles a square metre."""
    spine = np.asarray(spine, float)
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(spine[:, :2], axis=0).T))]
    wide = lambda t: np.interp(t, far, spine[:, 2])
    t = m.dice.uniform(0, far[-1], int(far[-1] * 2 * spine[:, 2].max() * each))
    t = t[m.dice.random(len(t)) < wide(t) / spine[:, 2].max()]
    wave, first = m.dice.normal(0, 1, (6, 2)) * m.dice.uniform(1., 3.2, (6, 1)), m.dice.uniform(0, 6.3, 6)
    fold = lambda q: np.clip(.5 + np.sin(q @ wave.T + first).sum(1) / 5, 0, 1)
    way = unit(np.diff(spine[:, :2], axis=0))[np.clip(np.searchsorted(far, t) - 1, 0, len(far) - 2)]
    v = m.dice.uniform(-1, 1, len(t))
    q = np.stack([np.interp(t, far, spine[:, c]) for c in (0, 1)], -1)
    q += np.stack([-way[:, 1], way[:, 0]], -1) * (v * wide(t) * (.55 + .9 * fold(q + 7.)))[:, None]
    lump = fold(q)
    out = .07 + deep * np.sqrt(1 - v ** 2) * (.25 + .75 * lump) * m.dice.uniform(.75, 1., len(t))
    p, d = np.stack([q[:, 0], -out, q[:, 1]], -1), unit(np.stack([v * .6, -np.ones(len(t)), np.full(len(t), .35)], -1) + m.dice.normal(0, .42, (len(t), 3)))
    red = fold(q * .8 + 3.) + .35 * (lump - .5) + m.dice.normal(0, .07, len(t)) > 1 - share
    middle = np.stack([q[:, 0], np.full(len(t), .15), q[:, 1] - .1], -1)
    _sprays(m, "vine", p[~red], d[~red], middle[~red], size, -.5), _sprays(m, colour, p[red] + d[red] * .04, d[red], middle[red], size * .8, 0.)


def _sprays(m, name, p, d, middle, long, fold):
    """Sprays on spots p of a climber, looking out along d, darker near its wood."""
    if not len(p):
        return
    size = long * m.dice.uniform(.7, 1.2, len(p))
    way = unit(d * .45 + (0, 0, .45) + m.dice.normal(0, .5, d.shape))
    cards(m, name, p - way * size[:, None] * .5, way, d + m.dice.normal(0, .25, d.shape), size, droop=m.dice.uniform(.1, .8, len(p)), fold=fold, tone=m.dice.uniform(.68, 1., len(p)),
          centre=middle + (0, .12, -.08), bent=.6)


# ways up from the street ------------------------------------------------------------------------------------------------

TREADS = (.165, .03, -.11, -.25)                                 # how high the steps are; the lower ones lie under the grass, and show where the hill falls away


def floating(m, wide, x=0., y=EDGE, going=.44, thick=.075, tint="#e4dfd4", under="#33322f", stuff="stone"):
    """Slabs that seem to hang in the air: each reaches out over a dark block that stands back under it. 90 triangles."""
    half = wide / 2
    for k, z in enumerate(TREADS):
        a, b = y + k * going, y + (k + 1) * going
        blocks(m, "stone", [(x - half + .16, a - .02, FOOT + .05)], [(x + half - .16, b - .12, z - thick)], "lrf", under)
        box(m, stuff, (x - half, a - (.06 if k else 0), z - thick), (x + half, b + .03, z), bevel=.006, hide="k", cut=3., tint=tint)


def brick_up(m, wide, x=0., y=EDGE, going=.34, riser="whitebrick", riser_tint="#efe9df", tread="brickfloor", tread_tint="#e9c9b6", edge=.07):
    """Steps of whitewashed brick, their treads laid with red ones. 70 triangles."""
    half = wide / 2
    for k, z in enumerate(TREADS):
        a, b = y + k * going - (.05 if k else 0), y + (k + 1) * going
        box(m, riser, (x - half, a, FOOT + .05), (x + half, b, z), bevel=.008 if z > 0 else 0, hide="bk", cut=9., tint=riser_tint)
        m.quads(tread, [[(x - half + .02, a, z + .003), (x + half - .02, a, z + .003), (x + half - .02, b - edge, z + .003), (x - half + .02, b - edge, z + .003)]], tint=tread_tint)


def round_steps(m, r=.55, x=0., y=EDGE, going=.29, wide=2.4, stuff="saltillo", tint=None, nose="stone", nose_tint="chalk", riser=None, seg=18):
    """Steps that spread into the street like half a dish, each with a nosing of its own. wide is how much broader they are than deep, riser a stuff for their fronts. 900 triangles."""
    with m.at(x, y, size=np.array([wide, 1., 1.])):
        for k, z in enumerate(TREADS):
            out, foot = r + k * going, FOOT + .05 if k > 1 else TREADS[k + 1] - .02
            lathe(m, riser or nose, [(out, foot), (out, z - .03)], 0, 0, 0, seg, limit=35, first=0, sweep=180, tint=None if riser else nose_tint)
            lathe(m, nose, [(out, z - .03), (out + .02, z - .025), (out + .015, z), (out - .08, z)], 0, 0, 0, seg, limit=35, first=0, sweep=180, tint=nose_tint)
            floor(m, stuff, [(s * math.cos(a), s * math.sin(a)) for s in (out - .08,) for a in np.linspace(0, math.pi, seg + 1)], z, cut=9., tint=tint)


def cheeks(m, wide, x=0., y=EDGE, long=1.25, top=.62, thick=.34, stuff="stone", tint="white", cap="white", ball=.15):
    """Low walls down both sides of broad steps, each ending in a pier with a ball on it. 170 triangles."""
    for s in (-1, 1):
        mid = x + s * (wide / 2 + thick / 2)
        box(m, stuff, (mid - thick / 2, y - .02, FOOT + .05), (mid + thick / 2, y + long, top), bevel=0, hide="bt", cut=2., tint=tint)
        box(m, "stone", (mid - thick / 2 - .04, y - .05, top), (mid + thick / 2 + .04, y + long + .04, top + .07), bevel=.012, cut=2., tint=cap)
        if ball:
            lathe(m, "stone", [(ball * .7, 0), (ball * .5, .05), *((ball * math.cos(a), ball * 1.15 + ball * math.sin(a)) for a in np.radians((-50, -20, 10, 40, 68))), (0, ball * 2.15)],
                  mid, y + long - .2, top + .07, 10, limit=60, tint=cap)


def sloped(m, wide, x=0., y=EDGE, long=1.6, drop=.5, stuff="paleasphalt", tint="#8b8882", side="stone", side_tint="chalk", edge=.14):
    """A ramp from the street to the floor between two kerbs, for a house without a step. 30 triangles."""
    half, low = wide / 2, FLOOR - drop
    m.quads(stuff, [[(x - half, y - .01, FLOOR), (x - half, y + long, low), (x + half, y + long, low), (x + half, y - .01, FLOOR)][::-1]], tint=tint)
    for s in (-1, 1):
        a, b = sorted((x + s * half, x + s * (half + edge)))
        sweep(m, side, [(y - .02, FOOT + .05), (y + long, FOOT + .05), (y + long, low + .07), (y - .02, FLOOR + .07)], [(b, 0, 0), (a, 0, 0)], ring_closed=False, caps="all", cut=3., limit=20, tint=side_tint)
    blocks(m, side, [(x - half, y + long - .12, FOOT + .05)], [(x + half, y + long, low - .004)], "f", side_tint)

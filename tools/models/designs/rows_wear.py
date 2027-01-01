"""What time does to the walls of the rows. Render doesn't come off evenly: it goes where a wall is wet or gets knocked, at the foot, at a corner, under the end of a
sill, along a crack, and on an old house somewhere in one large piece. Between such places a wall is only dirty, and that not everywhere either. The shared render sows
its chips all over, and a long back wall then looks as if somebody had stuck them on.

Everything is in a wall's own frame: x along, z up, outside is -y.
"""
import numpy as np

from parts import walls, wear
from parts.wear import CLEAR, LIES, SPLASH, STREAKS
from shop.solids import panel

STEP = .3          # metres between the points that say how much has gone
SPELL = .6         # and between those that say how dirty a wall is
DIRT = dict(streaks=(STREAKS, 1, .0), splash=(SPLASH, 0, .3))          # where on the picture, 1 for what runs down from z, and how much of it is everywhere


# dirt ------------------------------------------------------------------------------------------------------------------------------------

def band(m, kind, x0, x1, z, h, strength=.7, y=0., holes=(), tint=None):
    """parts.wear.band for the walls of the rows: the same dirt, but gathered. Water comes down where a joint leaks or a gutter spills over, and leaves the rest of
    a wall nearly clean; the shared band is as dark at one end of a street as at the other, and twenty-four houses of that look like one."""
    if x1 - x0 < 1.3:
        return wear.band(m, kind, x0, x1, z, h, strength, y, holes, tint)
    own = np.random.default_rng(int(m.rnd() * 2 ** 32))          # one throw of the model's dice, however long the wall is
    (v0, v1), below, least = DIRT[kind]
    low, rise = z - h * below, (v1 - v0 - .008) / h
    near = [q for q in holes if q[1] < low + h and q[3] > low]
    xs = _lines(x0, x1, [e for q in near for e in (q[0], q[2])], SPELL)
    fade, look = strength * _spells(own, xs, least), (own.random(), h, v0 + .004 - low * rise, rise, tint)
    for a, b, p, q in zip(xs, xs[1:], fade, fade[1:]):
        if max(p, q) > .05:          # elsewhere there is nothing to see
            _strips(m, (a, b), wear.free(low, low + h, _above(near, (a + b) / 2)), y - CLEAR, (p, q), look)


def _above(holes, x):
    """From where to where the openings of a wall reach at x."""
    return [(h[1], h[3]) for h in holes if h[0] < x < h[2]]


def _strips(m, xs, spans, y, fade, look):
    """What there is of such a band between two places, each of them as dark as its own. look: how the picture lies on the wall, and its tint."""
    slide, h, foot, rise, tint = look
    ring = ((0, 0), (1, 0), (1, 1), (0, 1))
    for zs in spans:
        m.quads("atlas_grime", [[(xs[i], y, zs[k]) for i, k in ring]], [(slide + xs[i] / 4 / h, foot + rise * zs[k]) for i, k in ring], tint=tint,
                fade=np.array([fade[i] for i, _ in ring]))


def _spells(own, xs, least):
    """How dirty a wall is at each of these places, 0 to 1: one wet place for every two to three metres, each of its own width, and no more than least between."""
    out = np.full(len(xs), float(least))
    for _ in range(max(1, round((xs[-1] - xs[0]) / 2.7 + own.uniform(-.5, .5)))):
        x, r = own.uniform(xs[0], xs[-1]), own.uniform(.55, 1.5)
        out = np.maximum(out, own.uniform(.55, 1.) * np.clip(1 - ((xs - x) / r) ** 2, 0, 1))
    return out


# where it comes off ----------------------------------------------------------------------------------------------------------------------

def _wet(m, x0, x1, z0, age, holes):
    """At the foot, where the ground is wet, first of all at one of the corners; and under the ends of sills, where the water drips."""
    low = round((x1 - x0) * age * .3 + m.rnd(-.3, .5)) if z0 < 1 else 0
    out = [(m.pick((x0, x1)) if k == 0 else m.rnd(x0, x1), z0, m.rnd(.5, 1.3), m.rnd(.35, .5 + .6 * age), m.rnd(.75, 1.1)) for k in range(low)]
    return out + [(h[m.pick((0, 2))], h[1] - .12, m.rnd(.28, .5), m.rnd(.35, .7), m.rnd(.65, .95)) for h in holes if h[1] > z0 + .5 and m.chance(age * .5)]


def crack(m, x, z):
    """Losses along a crack that runs down a wall at a slant from some place, large enough to join into one."""
    a, b = np.array((x, z)), (m.rnd(-1., 1.), -m.rnd(.9, 1.8))
    return [(*(a + np.multiply(b, t) + m.dice.normal(0, .06, 2)), m.rnd(.26, .38), m.rnd(.3, .46), m.rnd(.7, 1.)) for t in np.linspace(0, 1, m.pick((4, 5, 6)))]


def wounds(m, x0, x1, z0, z1, age, holes=()):
    """Where a wall has lost its render: x, z, half the width and the height of each place, and how far it has gone (1: down to the stones). Above the foot
    there is one story at most on each wall: a large piece with a crack that runs on from it, or a corner that has been knocked."""
    out, high = _wet(m, x0, x1, z0, age, holes), z1 - z0
    if m.chance(age * 1.4 - .25) and min(high, x1 - x0) > 1.8:
        x, z = m.rnd(x0 + .8, x1 - .8), z0 + high * m.rnd(.45, .9)
        out += [(x, z, m.rnd(.6, 1.) * (.7 + .6 * age), m.rnd(.45, .75) * (.7 + .6 * age), m.rnd(.95, 1.2)), *crack(m, x + m.rnd(-.4, .4), z - .2)]
    elif m.chance(age) and high > 1.5:
        out.append((m.pick((x0, x1)), z0 + high * m.rnd(.3, .95), m.rnd(.28, .45), m.rnd(.4, .9), m.rnd(.75, 1.)))
    return out


def _lines(a, b, edges, step=STEP):
    """A grid's lines from a to b that also runs along the edges of the openings."""
    edges = [e for e in edges if a < e < b]
    even = [v for v in np.linspace(a, b, max(2, round((b - a) / step) + 1))[1:-1] if all(abs(v - e) > step / 3 for e in edges)]
    return np.unique(np.round([a, b, *even, *edges], 4))


def _upper(shape):
    """A wall's upper edge from left to right. Shapes begin at the lower left corner and run round counter-clockwise; a gable comes down to its own corners."""
    top = [tuple(q) for q in shape[2:][::-1]]
    left, right = tuple(shape[0]), tuple(shape[1])
    return ([] if abs(top[0][0] - left[0]) < 1e-6 else [left]) + top + ([] if abs(top[-1][0] - right[0]) < 1e-6 else [right])


def fallen(m, x0, x1, z0, z1, age, holes=(), y=0., places=None, edge=None):
    """The places themselves: two triangles for each STEP square that has lost something, none for the rest. edge is the wall's upper line where that slopes."""
    places = wounds(m, x0, x1, z0, z1, age, holes) if places is None else places
    if not places or x1 - x0 < .1 or z1 - z0 < .1:
        return
    box_ = np.reshape(holes, (-1, 4))
    xs, zs = _lines(x0, x1, box_[:, (0, 2)].ravel()), _lines(z0, z1, box_[:, (1, 3)].ravel())
    gx, gz = np.meshgrid(xs, zs)
    gone = np.max([strong * (1 - ((gx - x) / a) ** 2 - ((gz - z) / b) ** 2) for x, z, a, b, strong in places], 0).clip(0)
    if edge is not None:
        gone *= gz < np.interp(gx, *np.transpose(edge)) - STEP * 1.1
    fade = np.clip(.33 + .64 * gone + .16 * (m.dice.random(gx.shape) - .5) * (gone > .05), 0, 1)
    i, j = (v.ravel() for v in np.meshgrid(np.arange(len(zs) - 1), np.arange(len(xs) - 1), indexing="ij"))
    ring = np.stack([i, i, i + 1, i + 1], 1), np.stack([j, j + 1, j + 1, j], 1)
    at = np.stack([gx[ring], gz[ring]], -1)
    mid = at.mean(1)[:, None]
    inside = ((mid > box_[None, :, :2]) & (mid < box_[None, :, 2:])).all(-1).any(-1)
    keep = (fade[ring].max(1) > .5) & ~inside
    if keep.any():
        at, flat = at[keep], np.full(at[keep].shape[:2], y - CLEAR * LIES["spall"])
        m.quads(m.under, np.stack([at[..., 0], flat, at[..., 1]], -1), (at + m.dice.uniform(0, 5, 2)).reshape(-1, 2), fade=fade[ring][keep].ravel())


# the walls ------------------------------------------------------------------------------------------------------------------------------------

def plastered(m, shape, holes, tint, kind, age, top=True):
    """A rendered wall with its dirt and its losses. top=False says that it goes on above, so that nothing has run down from there. walls.render lays both over a
    square as high as the highest corner, out in the air too where the top slopes."""
    (x0, z0), (x1, z1) = np.min(shape, 0), np.max(shape, 0)
    edge = _upper(shape)
    level = max(z for _, z in edge) - min(z for _, z in edge) < .02
    panel(m, kind, shape, holes, cut=1., tint=tint), fallen(m, x0, x1, z0, z1, age, holes, edge=None if level else edge)
    if z0 < .5:          # the street splashes up a wall; nothing does that to the rooms upstairs, or above a rail
        band(m, "splash", x0, x1, z0, .7, .55 + .4 * age, holes=holes)
    if top and level:
        band(m, "streaks", x0, x1, z1, min(1.6, (z1 - z0) * .6), .25 + .5 * age, holes=holes)
    elif top:
        washed(m, edge, age, holes)


def dry(m, shape, holes, tint, kind, age):
    """The same under a gable."""
    plastered(m, shape, holes, tint, kind, age, False)


def sided(m, shape, holes, tint, kind, age, rise=.17):
    """Lapped boards: sound ones that are worn at the foot of the wall, and one place where the weather has got at the paint. Left alone the shared siding
    takes a flake off boards all over the wall."""
    walls.siding(m, shape, holes, tint, rise, age=age * .45, cut=2.4)
    (x0, z0), (x1, z1) = np.min(shape, 0), np.max(shape, 0)
    room = int((min(z for _, z in _upper(shape)) - z0) / rise)          # courses below the eave
    if age > .4 and x1 - x0 > 3 and room > 7:
        wide, n, k = m.rnd(1.2, 2.1), m.pick((4, 5, 6)), m.pick(range(3, room - 6))
        x, z = m.rnd(x0 + .3, x1 - wide - .3), z0 + rise * k
        with m.at(0, -.004, 0):          # its boards lie before the sound ones
            walls.siding(m, [(x, z), (x + wide, z), (x + wide, z + rise * n), (x, z + rise * n)], holes, tint, rise, age=1.3, cut=2.4, vary=.02)


def _room(xs, zs, hole):
    """How much wall there is between a sloping edge and the top of an opening below it."""
    return min(np.interp(np.clip((hole[0], hole[2]), *xs), xs, zs)) - hole[3] - .06


def washed(m, edge, age, holes=(), high=1.15):
    """What the rain has washed down a gable from its coping, along every bend of it. The shared gable wall has a straight line of it in the middle of the face."""
    (v0, v1), slide = STREAKS, m.rnd()
    for (x0, a), (x1, b) in zip(edge, edge[1:]):
        if x1 - x0 > .02:
            drop = min([high, *(_room((x0, x1), (a, b), h) for h in holes if h[0] < x1 and h[2] > x0)])
            if drop < .15:
                continue
            u, v = [slide + x / high / 4 for x in (x0, x1)], v1 - .004 - (v1 - v0 - .01) * drop / high
            m.quads("atlas_grime", [[(x0, -CLEAR, a - drop), (x1, -CLEAR, b - drop), (x1, -CLEAR, b), (x0, -CLEAR, a)]],
                    [(u[0], v), (u[1], v), (u[1], v1 - .004), (u[0], v1 - .004)], fade=.25 + .5 * age)

"""The hill of old conch shells behind the fish dock: sixty years of them, grey and green at the foot, pink where this week's were tipped.

The hill is a height map with a step dug out of one side, where the lime burner fetches what he needs. A net of broken shell lies under it all; on that lie whole shells of two
finenesses, the good ones where somebody can stand beside them. A bucket line on a pulley brings the new ones up, and its man has a chair at the top.
"""
import math

import numpy as np

from parts import birds, cloth, fittings, furniture, furniture_light, gardens, household, kitchen, lamps, plants_more, shells, wear
from shop import letters
from shop.colour import tint
from shop.mesh import Model, unit
from shop.order import model
from shop.solids import beam, box, lathe, rod

GREY, CREAM, BROWN, PINK, MOSS = (tint(c) for c in ("#cfc8b8", "#e9ddc4", "#c8a27a", "#f0a493", "#8d9072"))
TOP = (-.6, -.9, 4.55)                                       # the hill's summit, flat enough for a chair
POST = (4.1, 9.2, 2.35)                                      # where the bucket line ends at the foot


class Hill:
    """Heights, and how fresh the shells lie: 0 is sixty years ago, 1 this morning."""

    def __init__(self, m):
        self.wave = m.dice.uniform(0, math.tau, 6)

    def high(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        a = np.arctan2(y, x)
        reach = 1 + .05 * np.sin(3 * a + self.wave[0]) + .035 * np.sin(5 * a + self.wave[1])
        main = 4.62 * (1 - np.clip(np.hypot((x - TOP[0]) / 8.9, (y - TOP[1]) / 8.5) / reach, 0, 1.2)) * 1.12
        side = 2.9 * (1 - np.clip(np.hypot((x + 4.7) / 4.4, (y - 3.3) / 5.2) / reach, 0, 1.3)) * 1.05
        spill = 1.5 * (1 - np.clip(np.hypot((x - 4.2) / 3.4, (y - 6.) / 4.), 0, 1.4))
        z = np.logaddexp(np.logaddexp(main * 4, side * 4), spill * 4) / 4 - .28
        z = np.minimum(z, TOP[2] + .03 * np.sin(x * 3))
        z = z + .09 * np.sin(x * 1.3 + self.wave[2]) * np.sin(y * 1.1 + self.wave[3]) * np.clip(z, 0, 1)
        dug = np.clip((6.4 - np.hypot((x - 10.6) / 1.0, (y + 3.2) / .82)) / .55, 0, 1)          # the lime burner's step
        floor = .1 + .1 * np.clip(9.8 - x, 0, 8)
        return np.where(z > floor, z * (1 - dug) + floor * dug, z)

    def normal(self, x, y):
        e = .12
        return unit(np.stack([self.high(x - e, y) - self.high(x + e, y), self.high(x, y - e) - self.high(x, y + e), np.full(np.shape(x), 2 * e)], -1))

    def fresh(self, x, y):
        """Pink at the top, where the buckets are tipped, and down the front as far as they roll; the newest heap at the foot."""
        z = self.high(x, y)
        roll = np.exp(-((x - TOP[0] - .32 * (y - TOP[1])) / 1.9) ** 2) * np.clip((y + 1.5) / 2, 0, 1) * np.clip((z - .9) / 1.6, 0, 1)
        heap = np.exp(-np.hypot((x - 4.2) / 1.9, (y - 6.3) / 2.) ** 4)
        return np.clip(np.maximum(np.maximum(np.clip((z - 3.2) / 1.1, 0, 1), roll * .95), heap), 0, 1)


def _tones(m, hill, x, y):
    """The colour of a shell that lies there: by its age, and no two alike."""
    new, low = hill.fresh(x, y), np.clip(1 - hill.high(x, y) / .8, 0, 1)
    dice = m.dice.random((3, len(x)))
    c = np.where((dice[0] < .55)[:, None], GREY, CREAM) * 1.
    c = np.where((dice[0] > .84)[:, None], BROWN, c)
    c = np.where((dice[1] < new * .8)[:, None], np.where((dice[2] < .45)[:, None], PINK, tint("#f3cdb0")), c)
    c = c * (1 - .45 * low[:, None] * dice[2][:, None]) + MOSS * (.45 * low * dice[2])[:, None]
    return c * m.dice.uniform(.72, 1.05, (len(x), 1))


@model("sol_conch_hill_01", dirt=.8)
def conch_hill(m, n):
    """All of it: the hill, its shells, the bucket line, the chair, the dug step, and the table where they are emptied."""
    hill = Hill(m)
    _whole(m, hill, _bed(_broken(m, hill)))
    _line(m, hill), _summit(m, hill), _dug(m, hill), _work(m), _sign(m), _green(m, hill)


# shells -----------------------------------------------------------------------------------------------------------------------

def _broken(m, hill, cells=54):
    """What lies between and under the whole ones: crushed shell, lumpy, paler and darker in patches. In the lime burner's step it lies in the layers it was tipped in. 5,000 triangles.

    Gives back the corners of its net."""
    line = np.linspace(-10.9, 10.9, cells + 1)
    x, y = np.meshgrid(line, line)
    x, y = (q + m.dice.uniform(-.1, .1, q.shape) for q in (x, y))
    z = hill.high(x, y)
    p = np.stack([x, y, z - .035 + m.dice.uniform(-.035, .02, z.shape) * np.clip(z * 3 + .6, 0, 1)], -1)
    steep = 1 - hill.normal(x, y)[..., 2]
    new = hill.fresh(x, y)[..., None]
    tone = ((GREY * .5 + CREAM * .3) * (1 - .55 * new) + tint("#d99c88") * .5 * new) * m.dice.uniform(.22, .6, (*z.shape, 1))
    bed = (.75 + .25 * np.sin(z * 11 + .5 * np.sin(x + y)))[..., None] * np.where(np.sin(z * 4.3 + 1)[..., None] > .3, BROWN, CREAM)
    cut = np.clip((steep - .42) / .12, 0, 1)[..., None] * (x > 2)[..., None]
    tone = tone * (1 - cut) + bed * cut
    i, j = np.meshgrid(np.arange(cells), np.arange(cells), indexing="ij")
    a = (i * (cells + 1) + j)[np.max([z[:-1, :-1], z[1:, 1:], z[1:, :-1], z[:-1, 1:]], 0) > -.06]
    t = np.concatenate([np.stack([a, a + 1, a + cells + 2], -1), np.stack([a, a + cells + 2, a + cells + 1], -1)])
    m.put("grit", p, t, None, None, tint=np.clip(tone, 0, 1).reshape(-1, 3))
    return p


def _bed(p):
    """The height of the net of broken shell at any place, from its corners; nan beside it. Nine cells are tried for each place, for the corners don't stand quite in line."""
    n, turn = len(p) - 1, lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]

    def at(x, y):
        z = np.full(np.shape(x), np.nan)
        i, j = (np.clip(((q + 10.9) * n / 21.8).astype(int), 1, n - 2) for q in (y, x))
        for k in range(18):
            r, c = i + k // 6 - 1, j + k // 2 % 3 - 1
            a, b, d = p[r, c], p[r + 1, c + 1], p[r, c + 1] if k % 2 else p[r + 1, c]
            u, v, w = b - a, d - a, np.stack([x, y], -1) - a[..., :2]
            s, t = turn(w, v) / turn(u, v), turn(u, w) / turn(u, v)
            z = np.where((s > -1e-6) & (t > -1e-6) & (s + t < 1 + 1e-6), a[..., 2] + s * u[..., 2] + t * v[..., 2], z)
        return z
    return at


BACK = np.array([(.5, 0, -.18), (.2, .26, -.25), (-.24, .17, -.25), (-.5, .02, -.2), (-.2, -.34, -.18), (.17, -.27, -.25), (.14, .02, .2), (-.16, -.03, .1), (.31, .0, .035)])          # its rim goes well into the heap
SKIN = np.array([(0, 1, 8), (0, 8, 5), (8, 1, 6), (8, 6, 5), (6, 1, 2), (6, 2, 7), (7, 2, 3), (7, 3, 4), (6, 7, 4), (6, 4, 5)])
WORN = np.array([(.5, .42, .36), (.95, .9, .84), (.7, .66, .62), (.6, .55, .52), (1.25, .74, .66), (1., .95, .88), (1.35, 1.3, 1.2), (1., .93, .85), (.6, .5, .42)])


def _back(m):
    """What shows of a shell that lies mouth down in the heap, half sunk: the spire, the shoulder with its worn knobs, the flare of the lip. 10 triangles."""
    kit = Model("back", int(m.dice.integers(1 << 30)))
    p = BACK * m.dice.uniform(.8, 1.2, 3) * (1, m.pick((-1, 1)), 1) + m.dice.normal(0, .025, BACK.shape)
    t = SKIN if np.cross(p[1] - p[0], p[8] - p[0])[2] > 0 else SKIN[:, ::-1]
    way, n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), np.zeros_like(p)
    np.add.at(n, t.ravel(), np.repeat(way, 3, 0))
    kit.put("smooth", p, t, unit(n), p[:, :2] * 2, tint=WORN * m.dice.uniform(.9, 1.1, (9, 1)))
    return kit


def _kits(m):
    """Good shells lying every which way, six of this year and eight old ones."""
    good = []
    for k in range(14):
        kit = Model("conch", int(m.dice.integers(1 << 30)))
        new, j = k < 6, k % 7
        skin = ("#e3c49c", "#d2a878", "#ecd7b2", "#d9b184", "#e6c9a4", "#dcb78c")[k] if new else ("#ded8ca", "#cfc8b9", "#e6dfd0", "#bfb9aa", "#d9d0bd", "#c9b79c", "#ebe4d6")[j]
        with kit.at(tip=(0, 35, -50, 80, 155, 15, 110)[j], lean=(0, 16, -14, 30, -22, -25, 8)[j]):
            shells.conch(kit, z=-.19, size=1., fine=0, tints=(skin, "#f7a596" if new else "#ead0c2", "#dc6a6a" if new else "#a98a7c"), slot=j % 2 == 0, fleck=shells.FLECK if new else "#9a978a")
        good.append(kit)
    return good


def _rooted(q, bed):
    """Plain shells at their places, one a row: the flanks of each are drawn on downwards until no part of its open rim (the first six corners) is in the air, or one looks in under it.
    Where that isn't enough, on an edge of the hill, the shell sinks in."""
    heart, all_, down = q[:, 6:].mean(1, keepdims=True), q.copy(), np.zeros(len(q))
    for more in (1.45, 1.2, 1):
        rim = heart + more * (q[:, :6] - heart)
        line = np.concatenate([rim, (rim + rim[:, (1, 2, 3, 4, 5, 0)]) / 2], 1)
        air = np.nan_to_num(line[..., 2] - bed(line[..., 0], line[..., 1]), nan=-1).max(1) + .004
        some = (air < 0) | (more == 1.45)
        all_[some, :6], down[some] = rim[some], np.clip(air[some], 0, .3)
    return all_ - np.stack([0 * down, 0 * down, down], -1)[:, None]


def _strew(m, kits, x, y, z, up, size, bed, tone=None, loose=.28, plain=False):
    """Copies of a few models at many places, each lying on the slope there and turned its own way, without the faces that lie hidden under the net below (bed)."""
    a = m.dice.uniform(0, math.tau, len(x))
    way = np.stack([np.cos(a), np.sin(a), np.zeros(len(a))], -1)
    lean = unit(up + m.dice.normal(0, loose, up.shape))
    way = unit(way - lean * (way * lean).sum(1, keepdims=True))
    frames = np.stack([way, np.cross(lean, way), lean], -1)
    for k, kit in enumerate(kits):
        some = np.arange(len(x)) % len(kits) == k
        at, f, s = np.column_stack([x, y, z])[some], frames[some], size[some]
        for stuff, pile in kit.piles.items():
            p, nn, uv, c, t = pile.whole()
            q = np.einsum("nij,kj->nki", f, p) * s[:, None, None] + at[:, None]
            q = _rooted(q, bed) if plain else q
            paint = np.broadcast_to(c[None, :, :3], q.shape) * (m.dice.uniform(.82, 1.04, (len(s), 1, 1)) if tone is None else tone[some][:, None])
            t = (t[None] + (np.arange(len(s)) * len(p))[:, None, None]).reshape(-1, 3)
            t = t[~(bed(q[..., 0], q[..., 1]) - q[..., 2] > .01).ravel()[t].all(1)]
            m.put(stuff, q, t, np.einsum("nij,kj->nki", f, nn), np.tile(uv, (len(s), 1)) + np.repeat(m.dice.uniform(0, 5, (len(s), 2)), len(p), 0), tint=np.clip(paint, 0, 1).reshape(-1, 3))


def _whole(m, hill, bed, good=515, plain=4550):
    """The shells one sees as shells: real ones wherever somebody can walk up to them, at the foot, in the new heap and round the chair, and plain ones on the slopes."""
    kits = _kits(m)
    golden = np.arange(16000) * 2.39996
    far = np.sqrt((np.arange(16000) + .5) / 16000) * 10.9
    x, y = far * np.cos(golden) + m.dice.normal(0, .05, 16000), far * np.sin(golden) + m.dice.normal(0, .05, 16000)
    z = hill.high(x, y)
    some = np.flatnonzero((z > -.02) & (np.hypot(x - TOP[0], y - TOP[1]) > .75) & ~((x > 6.9) & (np.abs(y + 2.9) < .75)))          # the chair and the barrow's way stay free
    x, y, z = x[some], y[some], z[some]
    near = np.exp(-(z / 1.15) ** 2) + .9 * np.exp(-np.hypot((x - 4.2) / 2.2, (y - 6.3) / 2.3) ** 4) + .5 * (np.hypot(x - TOP[0], y - TOP[1]) < 2.)
    wish = .1 + near + .25 * (y > 4) * (z < 2.5)
    a = np.unique(np.searchsorted(np.cumsum(wish) / wish.sum(), (np.arange(good) + .5) / good))
    rest = np.setdiff1d(np.flatnonzero(z > .05), a)
    wish = 1 + .35 * np.clip(near[rest], 0, 1)                                # thickest at the foot, where they have rolled to
    b = rest[np.searchsorted(np.cumsum(wish) / wish.sum(), (np.arange(plain) + .5) / plain)]                  # evenly strewn, not by luck
    new = m.dice.random(len(a)) < hill.fresh(x[a], y[a]) * .95 + .05
    for which, lot in ((new, kits[:6]), (~new, kits[6:])):
        q = a[which]
        _strew(m, lot, x[q], y[q], z[q] - .015, hill.normal(x[q], y[q]), m.dice.uniform(.25, .36, len(q)), bed, _tones(m, hill, x[q], y[q]) ** .4)
    _strew(m, [_back(m) for _ in range(12)], x[b], y[b], z[b] + .018, hill.normal(x[b], y[b]), m.dice.uniform(.3, .44, len(b)), bed, _tones(m, hill, x[b], y[b]), .12, plain=True)
    a = m.dice.uniform(0, math.tau, 46)                                     # those that rolled away
    x, y = 9.9 * np.cos(a) + m.dice.normal(0, .5, 46), 9.7 * np.sin(a) + m.dice.normal(0, .5, 46)
    keep = (np.abs(x) < 10.8) & (np.abs(y) < 10.8) & (hill.high(x, y) < .1)
    _strew(m, kits[4:], x[keep], y[keep], np.full(keep.sum(), .02), np.tile((0, 0, 1.), (keep.sum(), 1)), m.dice.uniform(.2, .3, keep.sum()), bed, loose=.1)


# what stands on it ------------------------------------------------------------------------------------------------------------

def _line(m, hill):
    """A rope from a tripod at the top to a post at the foot, over a wheel at either end, and two buckets on it: one full going up, one empty coming down."""
    head = np.array([TOP[0] + .15, TOP[1] + .55, TOP[2] + 1.62])
    for a in (20, 140, 260):
        foot = head + (1.0 * math.cos(math.radians(a)), .85 * math.sin(math.radians(a)), 0)
        rod(m, "bare", (foot[0], foot[1], float(hill.high(foot[0], foot[1])) - .25), head + (-.05 * math.cos(math.radians(a)), -.05 * math.sin(math.radians(a)), .12), .05, 7, 1.2, taper=.8, tint="#b7a88e")
    fittings.rope(m, [head + (.07 * math.cos(t), .07 * math.sin(t), .02 * k / 5) for k, t in enumerate(np.linspace(0, 12, 15))], .014, tint="tan")
    foot = np.array(POST)
    beam(m, "dock", (POST[0], POST[1], -.5), (POST[0], POST[1], POST[2] + .2), .16, .16, bevel=.015), beam(m, "dock", (POST[0] + .35, POST[1] + 1., -.2), (POST[0], POST[1] + .05, 1.7), .1, .1, bevel=.01)
    way = unit(foot - head)
    side = unit(np.cross(way, (0, 0, 1.)))
    a, b = head - (0, 0, .25), foot - way * .18
    for at in (a, b):
        with m.facing(at, way, np.cross(side, way)):
            lathe(m, "iron", [(0, -.02), (.1, -.02), (.115, -.022), (.1, 0), (.115, .022), (.1, .02), (0, .02)], seg=12, limit=60, tint="#6b3a25")
    rod(m, "iron", head + (0, 0, .05), a, .012, 5, tint="black"), rod(m, "iron", foot, b, .014, 5, tint="black")
    lines = [fittings.hang(a + np.cross(side, way) * s * .1, b + np.cross(side, way) * s * .1, .3 + .12 * s, 16) for s in (1, -1)]
    for line in lines:
        fittings.rope(m, line, .011, 5, tint="bone")
    for line, k, full in ((lines[0], 11, PAINT_FULL), (lines[1], 6, None)):
        x, y, z = line[k]
        rod(m, "iron", (x, y, z), (x, y, z - .28), .008, 4, tint="black")
        household.pail(m, x, y, z - .66, 20, "#dfe3dc" if full else "#e3b23c", full)
        if full:
            shells.conch(m, x - .03, y, z - .36, 40, .26, 0), shells.conch(m, x + .06, y + .04, z - .33, 200, .24, 0)


PAINT_FULL = "#c98f78"


def _summit(m, hill):
    """The chair of whoever has the line today, under an umbrella that says nothing any more, with a tin of water and a radio's worth of view."""
    x, y, z = TOP
    furniture.umbrella(m, x - .55, y - .65, z - .12, 1.05, 2.05, "round", ("#e2604c", "#f2e3c2"), plain=True, foot=False, lean=6)
    with m.at(x - .1, y - .45, z + .0, turn=-14):
        box(m, "dock", (-.5, -.45, -.1), (.5, .5, .02), bevel=.01)
        furniture_light.chair(m, 0, 0, .02, 0, "white", "shell")
    lamps.hurricane(m, x + .1, y + .5, z + 1.3, 30, "#3f7f8a", hung=True)
    kitchen.jerrycan(m, x + .62, y - .5, z - .02, 40, "aqua")
    for a, b, t in ((-4.1, -4.2, 130), (2.2, -3.6, 200), (-6.9, 3.4, 30)):
        c = float(hill.high(a, b))
        birds.gull(m, a, b, c + .1, t)
    for a, b, c in ((x + .2, y - .1, .25), (x - .5, y - .2, .18), (x + .1, y - .75, .2)):          # what the gulls think of it
        wear.splat(m, a, b, z + .024, c, c * .8)
    birds.gull(m, POST[0], POST[1], POST[2] + .2, 200, "herring"), wear.splat(m, POST[0] + .02, POST[1] - .01, POST[2] + .203, .14, .13)


def _dug(m, hill):
    """The step cut out of the hill for the lime kiln: planks for the barrow, a shovel in the face, full sacks waiting."""
    for k in range(3):
        x0 = 7.4 + k * 1.25
        beam(m, "dock", (x0, -3.1 + .03 * k, float(hill.high(x0, -3.1)) + .05), (x0 + 1.5, -3.06, float(hill.high(x0 + 1.5, -3.1)) + .05), .26, .045, vary=.1)
    with m.at(5.9, -2.1, float(hill.high(5.9, -2.1)) - .1, turn=70, tip=-22):
        rod(m, "bare", (0, 0, .25), (0, 0, 1.15), .018, 6, tint="tan"), rod(m, "bare", (-.07, 0, 1.15), (.07, 0, 1.15), .017, 6, tint="tan")
        m.both("steel", np.array([[(a, .04 * (abs(a) / .13) ** 2, b) for a in (-.13, 0, .13)] for b in (-.05, .28)]), None, None, thick=.005, tint="#7c8084")
    for x, y, z, t in ((9.2, -1.45, 0, 20), (9.75, -1.3, 0, -10), (9.5, -.95, 0, 80), (9.45, -1.38, .13, 50)):
        cloth.sack(m, x, y, z, .62, .38, .17, t, "#d9c59c")


def _work(m):
    """Where the catch is emptied: a table of boards on drums, a tub, a hammer, an upturned crate to sit on, an awning of nothing but a hat on a nail."""
    with m.at(7.6, 8.6, 0, turn=24):
        for x in (-.62, .62):
            lathe(m, "seam", [(.27, 0), (.28, .02), (.265, .26), (.28, .28), (.265, .5), (.28, .74), (0, .76)], x, 0, 0, 14, limit=40, tint="#3f7f8a" if x < 0 else "#a9482f")
        for k in range(4):
            beam(m, "dock", (-1.05, -.3 + .2 * k, .785), (1.05 - .1 * (k == 2), -.3 + .2 * k, .785), .19, .045, vary=.1)
        for x, y, t, k in ((-.75, .1, 30, 1), (-.4, -.1, 200, 1), (-.62, .28, 110, 0), (.2, .2, 300, 1)):
            shells.conch(m, x, y, .81, t, .25, k)
        rod(m, "bare", (.35, -.2, .84), (.68, -.05, .84), .014, 6, tint="tan"), box(m, "steel", (.64, -.13, .81), (.72, .05, .87), bevel=.01, tint="#4c5054")
        kitchen.wash_tub(m, -1.5, .35, 0, 20, suds=False), household.pail(m, 1.45, .1, 0, 50, "#e4dfd0", PAINT_FULL)
        household.crate(m, .1, -.95, 0, 8, lid=True)
        for t in range(7):
            shells.conch(m, 1.25 + m.rnd(0, .9), -.9 + m.rnd(-.4, .5), 0, m.rnd(0, 360), .25, 0)


def _sign(m):
    """Lettered by the same hand that empties them: take one, there are enough."""
    with m.at(-4.6, 9.9, 0, turn=8):
        for s in (-1, 1):
            beam(m, "bare", (s * .62, -.03, -.4), (s * .6, -.03, 1.72 + .06 * s), .09, .07, bevel=.008, tint="grey")
        with m.at(0, 0, 0, turn=180):
            for k, (z, w, c, words) in enumerate(((1.44, 1.72, "#f0e6cf", "LLÉVESE UNO"), (1.14, 1.6, "#8cc4bd", "NOS SOBRAN"), (.85, 1.1, "#f0e6cf", "take one"))):
                with m.at(.03 * (k - 1), 0, z, lean=(1.5, -1, 2)[k]):
                    box(m, "paint", (-w / 2, -.035, -.13), (w / 2, -.008, .13), bevel=.005, tint=c, vary=.03)
                    letters.flat(m, "gloss", [("#a5372f" if k != 1 else "#24465a", letters.lay(words, "marker" if k < 2 else "hand", .15))], y=-.0375)
                    fittings.bolts(m, [(s * .6 * min(1, w / 1.45), -.035, .0) for s in (-1, 1)] if w > 1.3 else [(-.5, -.035, 0), (.5, -.035, 0)], plain=True)
            shells.conch(m, -.6, .03, 1.66, 0, .27, 1)


def _green(m, hill):
    """What grows on lime: a sea grape where nobody has tipped for years, weeds and railroad vine round the foot."""
    for x, y, h, r in ((-9.1, -3.6, 1.9, 1.5), (-8.3, -5., 1.3, 1.1)):
        plants_more.shrub(m, "seagrape", h, r * 1.3, x=x, y=y, z=max(0., float(hill.high(x, y))) - .1, plain=False)
    spots = []
    for _ in range(70):
        a = m.rnd(0, math.tau)
        x, y = 10.2 * math.cos(a) + m.rnd(-.6, .6), 10. * math.sin(a) + m.rnd(-.6, .6)
        if max(abs(x), abs(y)) < 10.8 and (x < 2 or y < 2) and not (x > 6 and -5 < y < 0):
            spots.append((x, y, max(0., float(hill.high(x, y))) - .03))
    for name, size, part in (("grass", .34, spots[::3]), ("weed", .3, spots[1::3]), ("straw", .36, spots[2::3])):
        gardens.tuft(m, name, part, size, 3)

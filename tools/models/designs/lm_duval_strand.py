"""The Stranded from the street, above its canopy: a tall middle block under a low gable, one huge arch in it, and two lower wings with pierced breast walls,
all of it run in plaster in 1924 and painted like a fairground organ. The arch is in lm_duval_strand_arch.py, the canopy and its letters in
lm_duval_strand_canopy.py, doors and lobby in lm_duval_strand_door.py, the long house behind in lm_duval_strand_house.py.

Everything here is drawn in the frame of the front: u from the middle to the right as you look at it, outside is -y, the street lies at -y.
"""
import math

import numpy as np

from parts import mouldings, screens
from parts.walls import slab
from parts.wear import band
from parts.windows import Window
from shop import letters as writing
from shop.letters import grown, lay, moved, shapes
from shop.mesh import unit
from shop.solids import box, lathe, panel, plate, rod, sweep

from .lm_duval_bits import OUT, follow, gas, lace, sheet
from .lm_duval_strand_faces import ISLE, LADY, SOLDIER, lady, mask, medal, soldier

FACE, HALF, MIDDLE, FIELD = 14.5, 7.8, 4.25, 3.                     # the plane of the wings, half the front, half the middle block, half its field
SOFFIT, DECK, LEDGE, TOP, APEX = 3.1, 3.86, 7.84, 9.95, 11.95       # underside and top of the canopy, foot of the wings' cornice, of the gable, its peak
WHITE, SKY, AQUA, PLUM, GOLD, LEAF = "#f3f0e7", "#a9d8ee", "#35b3ba", "#4b2338", "#dba92a", "#3f8b4e"
MID, PIL = -.3, -.52                                                # how far the middle block's field and its flat columns stand out


class Ring:
    """A round arch on straight jambs. line(by) runs so far outside it, from the right foot over the top to the left one."""

    def __init__(self, r, spring, foot, x=0., steps=24, flat=1.):
        self.r, self.spring, self.foot, self.x, self.steps, self.flat = r, spring, foot, x, steps, flat

    def line(self, by=0., jambs=True):
        r, a = self.r + by, np.linspace(0, np.pi, self.steps + 1)
        bow = np.stack([self.x + r * np.cos(a), self.spring + (self.r * self.flat + by) * np.sin(a)], -1)
        return np.concatenate([[(self.x + r, self.foot)], bow, [(self.x - r, self.foot)]]) if jambs else bow


def front(m):
    """All that is plaster, from the canopy to the finials."""
    middle(m)
    for s in (1, -1):
        with m.at(mirror=s < 0):
            wing(m, s > 0)
            flat_column(m, s > 0)
    gable(m)
    title(m)


# small ornaments ---------------------------------------------------------------------------------------------------------

def spaced(line, step):
    """Points so far apart along a flat line, and the way it goes at each."""
    line = np.asarray(line, float)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    count = max(1, round(run[-1] / step))
    at = (np.arange(count) + .5) * run[-1] / count
    p = np.stack([np.interp(at, run, line[:, k]) for k in (0, 1)], -1)
    ahead = np.stack([np.interp(np.minimum(at + .02, run[-1]), run, line[:, k]) for k in (0, 1)], -1) - np.stack([np.interp(np.maximum(at - .02, 0), run, line[:, k]) for k in (0, 1)], -1)
    return p, unit(ahead)


def garland(m, line, y=0., wide=.22, step=.17, leaf=LEAF, berry="#b3262b"):
    """A pair of plaster leaves and a red berry, over and over along a flat line on a wall. 12 triangles a step."""
    p, way = spaced(line, step)
    side, up = np.stack([-way[:, 1], way[:, 0]], -1), lambda q, d: np.stack([q[:, 0], np.full(len(q), y - d), q[:, 1]], -1)
    for s in (-1, 1):
        foot, tip = p - way * step * .42 + side * s * wide * .06, p + way * step * .4 + side * s * wide * .46
        mid, across = foot * .45 + tip * .55, unit(tip - foot) @ np.array([[0, 1], [-1, 0]]) * wide * .17
        a, b, c, d, r = up(foot, .004), up(mid + across, .004), up(tip, .008), up(mid - across, .004), up(mid, .026)
        net = np.stack([a, b, c, d, r], 1).reshape(-1, 3)
        t = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
        t = t if _faces_out(net, t[0]) else t[:, ::-1]
        m.put("gloss", net, (t[None] + 5 * np.arange(len(p))[:, None, None]).reshape(-1, 3), None, tint=leaf, vary=.1)
    studs(m, p - way * step * .36, y, wide * .17, berry)


def _faces_out(p, t):
    a, b, c = p[list(t)]
    return np.cross(b - a, c - a)[1] < 0


def studs(m, spots, y, r, tint, deep=.8, stretch=1., turn=None):
    """Little domes on a wall: berries, bulbs, eggs. 8 triangles each, all in one go. turn: the way each egg points."""
    a = np.linspace(0, 2 * np.pi, 9)[:-1]
    ring = np.stack([np.cos(a), np.sin(a) * stretch], -1) * r
    spots = np.asarray(spots, float)
    for k, (x, z) in enumerate(spots):
        q = ring if turn is None else ring @ np.array([turn[k], (-turn[k][1], turn[k][0])])
        p = np.concatenate([np.stack([x + q[:, 0], np.full(8, y), z + q[:, 1]], -1), [(x, y - r * deep, z)]])
        n = unit(np.concatenate([np.stack([q[:, 0], np.full(8, -r * .55), q[:, 1]], -1), [(0, -1., 0)]]))
        m.put("gloss", p, [(k_, (k_ + 1) % 8, 8) for k_ in range(8)], n, tint=tint, vary=.05)


def eggs(m, a, b, y, high=.09, step=.15, ground="#7c2620", tint=GOLD):
    """Gold eggs on an oxblood band between two flat points, the band's upper edge on the line from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = (b - a) / np.linalg.norm(b - a)
    down = np.array([way[1], -way[0]])
    q = [np.array([p[0], y, p[1]]) for p in (a + down * high * 1.3, b + down * high * 1.3, b, a)]
    m.quads("gloss", [q], tint=ground)
    p, w = spaced(np.array([a, b]) + down * high * .65, step)
    studs(m, p, y, high * .3, tint, 1.2, 1.7, w)


def finial(m, x, y, z, high=1.25, block=.42):
    """A turned and gilded finial with a flame on top, on a white block. 420 triangles."""
    k = high / 1.25
    box(m, "smooth", (x - block / 2, y - block / 2, z - .02), (x + block / 2, y + block / 2, z + .24 * k), bevel=.015, hide="b", tint=WHITE)
    box(m, "smooth", (x - block / 2 - .03, y - block / 2 - .03, z + .2 * k), (x + block / 2 + .03, y + block / 2 + .03, z + .26 * k), bevel=.012, tint=WHITE)
    for tint, line in ((WHITE, [(.17, .26), (.17, .3), (.1, .36)]), ("#e3bf45", [(.1, .36), (.165, .43), (.165, .47), (.085, .55)]), ("#5b9a4f", [(.085, .55), (.13, .6), (.08, .66)]),
                       ("#e3bf45", [(.08, .66), (.11, .74), (.1, .8), (.05, .86)]), (WHITE, [(.05, .86), (.09, .89), (.05, .92)]), ("#5b9a4f", [(.05, .92), (.075, .97), (.045, 1.02)]),
                       ("#c8402f", [(.045, 1.02), (.075, 1.08), (.05, 1.17), (0, 1.25)])):
        lathe(m, "gloss", [(r * k, v * k) for r, v in line], x, y, z, 9, limit=70, tint=tint)


def plaque(m, x, z, w, h, y=0., fruit=True, weeps=False):
    """A framed panel of coloured plaster: a mask among fruit and leaves. 1,200 triangles with fruit, 700 without."""
    with m.at(x, y, z):
        panel(m, "gloss", slab(w, h, -h / 2) - (w / 2, 0), y=-.012, cut=9., tint="#d9b64a" if not fruit else "#3a5f7c")
        for a, b in (((-w / 2, -h / 2), (w / 2, -h / 2)), ((w / 2, -h / 2), (w / 2, h / 2)), ((w / 2, h / 2), (-w / 2, h / 2)), ((-w / 2, h / 2), (-w / 2, -h / 2))):
            rod(m, "smooth", (a[0], -.02, a[1]), (b[0], -.02, b[1]), .035, 6, tint=WHITE)
        mask(m, 0, 0, h * .84, h * .9, weeps, -.014)
        if fruit:
            basket(m, w, h)
        for s in (-1, 1) if not fruit else ():
            screens.scroll(m, s * w * .37, 0, h * .78, "S", flip=s > 0, y=-.03, r=.012, tint=LEAF, count=26, back=False)
            garland(m, np.array([(s * w * .29, -h * .4), (s * w * .33, 0), (s * w * .29, h * .4)]), -.014, .13, .11)


def basket(m, w, h):
    """Oranges, limes, plums and bananas heaped to both sides of a mask."""
    for s in (-1, 1):
        for k in range(11):
            x, z = s * (h * .42 + (k % 4) * (w / 2 - h * .5) / 3.6 + m.rnd(-.02, .02)), h * (.3 - .24 * (k // 4) + m.rnd(-.03, .03)) - .03 * (k % 2)
            studs(m, [(x, z)], -.014, m.rnd(.055, .075), m.pick(("#e08a2c", "#c43a2e", "#7a3a5e", "#a8b83a", "#e6c33c", "#3f8b4e")), 1.1)
        line = np.array([(s * h * .36, -h * .36), (s * w * .28, -h * .42), (s * w * .46, -h * .2)])
        garland(m, line[::s], -.014, .12, .13)


def arms(m, x, z, y):
    """The arms of a town that never had any: three stars on red, the sea below, a crown, and a wreath round them. 500 triangles."""
    half, u, t = np.array([(0, 0), (.09, .05), (.155, .14), (.18, .26), (.18, .42)]), np.linspace(-1, 1, 11), np.linspace(0, 1, 9)
    line = np.concatenate([half, (half * (-1, 1))[::-1][:-1]])
    wave = lambda w, v: np.stack([u * w, v + .018 * np.sin(u * w * 42)], -1)
    sea = [("#3b8db5", [[np.concatenate([wave(w, v), wave(w, v + .04)[::-1]])]]) for w, v in ((.165, .2), (.15, .13), (.1, .06))]
    stars = [(GOLD, moved(letters, at, .35)) for at in (-.11, 0, .11) for _, letters in shapes("x/* 50 0 5 4.2 1.8 -.25")]
    crown = np.array([(-.11, 0), (.11, 0), (.15, .15), (.075, .07), (.05, .17), (0, .08), (-.05, .17), (-.075, .07), (-.15, .15)])
    with m.at(x, y, z - .3):
        plate(m, "gloss", line * (1.12, 1.1) - (0, .022), .05, y=-.05, back=False, tint=GOLD), plate(m, "gloss", crown + (0, .47), .045, y=-.045, back=False, tint=GOLD)
        writing.flat(m, "gloss", [("#f1eee5", [[line]]), ("#a8322d", [[slab(.36, .14, .28) - (.18, 0)]])] + sea + stars, -.053)
        for s in (-1, 1):
            garland(m, np.stack([s * (.02 + .24 * np.sin(t * 2.25)), -.07 + .58 * t ** 1.1], -1), -.004, .15, .085, "#2f6b45", "#b3342c")


# the middle block ------------------------------------------------------------------------------------------------------------

BIG = Ring(2.5, 6.35, DECK)


def middle(m):
    """The field round the great arch, sky blue, and the sides of the block where it stands over the wings."""
    shape = np.concatenate([[(-FIELD, DECK), (-BIG.r, DECK)], BIG.line(0.)[::-1][1:-1], [(BIG.r, DECK), (FIELD, DECK), (FIELD, TOP), (-FIELD, TOP)]])
    nets = [[(x, 0), (x, 12)] for x in np.arange(-2.4, 2.5, .8)] + [[(-4, z), (4, z)] for z in np.arange(4.4, 9.9, .8)]
    writing.flat(m, "stucco", [(SKY, [[shape]])], MID, nets)
    band(m, "streaks", -FIELD, FIELD, TOP - .05, 1., .32, y=MID)
    for s in (-1, 1):
        with m.at(s * MIDDLE, 0, 0, turn=90 * s):
            panel(m, "stucco", np.array([(-.013, LEDGE), (3.6, LEDGE), (3.6, TOP + .1), (-.013, TOP + .1)]) if s > 0 else np.array([(-3.6, LEDGE), (.013, LEDGE), (.013, TOP + .1), (-3.6, TOP + .1)]), cut=.9, tint=WHITE)
            band(m, "streaks", 0 if s > 0 else -3.6, 3.6 if s > 0 else 0, TOP + .1, 1.2, .7)


def flat_column(m, right):
    """The flat column right of the arch: a portrait, a cap in line with the cornice of the wings, and over it a mask with scrolls. Mirrored on the other side."""
    a, b = FIELD, MIDDLE
    box(m, "stucco", (a, PIL, DECK - .1), (b, 0, TOP + .05), bevel=.012, cut=.8, hide="tb", tint=WHITE)
    medal(m, (a + b) / 2, 7.14, .42, SOLDIER if right else LADY, soldier if right else lady, PIL)
    line = mouldings.trace("cornice", .24, .44)
    sweep(m, "smooth", line, [(a, MID, LEDGE), (a, PIL, LEDGE), (b, PIL, LEDGE), (b, 0, LEDGE)], cut=.7, tint=WHITE)
    for d, z in ((.02, LEDGE + .05), (.0, LEDGE - .1)):
        mouldings.moulding(m, [(a, MID), (a, PIL - d), (b, PIL - d), (b, 0)], "string", z - .06, .05, .03, stuff="gloss", tint="#a33a30", joint=0)
    plaque(m, (a + b) / 2, 8.88, .98, .6, PIL, fruit=False, weeps=right)
    band(m, "streaks", a, b, LEDGE, 1.1, .38, y=PIL - .002), band(m, "streaks", a, b, TOP, .6, .4, y=PIL - .002)


def gable(m):
    """The low gable: mouldings with a carved band in them, a row of eggs under each, a lion in the middle of the field, finials on the three corners."""
    half, foot, slope = MIDDLE + .42, TOP + .44, math.atan2(APEX - TOP - .44, MIDDLE + .42)
    line = mouldings.trace("cornice", .42, .44)
    sweep(m, "smooth", line, [(-MIDDLE, .2, TOP), (-MIDDLE, PIL, TOP), (MIDDLE, PIL, TOP), (MIDDLE, .2, TOP)], cut=.8, tint=WHITE)
    shelf = [(-MIDDLE, PIL - .02), (MIDDLE, PIL - .02), (MIDDLE, .2), (-MIDDLE, .2)]
    m.quads("seam", [[(x, y, foot - .012) for x, y in shelf], [(x, y, foot - .02) for x, y in shelf[::-1]]], tint="#b7b9b4")
    field = [(-MIDDLE - .02, foot - .03), (MIDDLE + .02, foot - .03), (0, APEX - .36)]
    panel(m, "stucco", field, y=MID, cut=.8, tint=SKY)
    rake = [(0, -.24), (.0, .42), (.05, .44), (.1, .4), (.13, .34), (.3, .32), (.34, .24), (.4, .22), (.46, .1), (.46, -.24)]
    sweep(m, "smooth", rake[::-1], [(-half, PIL, foot + .02), (0, PIL, APEX), (half, PIL, foot + .02)], up=OUT, cut=.8, caps="all", tint=WHITE)
    roof_edge(m, half, foot)
    for s in (-1, 1):
        a, b = np.array([(s * (half - .6), foot - .0), (0, APEX - .52)])
        pair = (a, b) if s < 0 else (b, a)
        eggs(m, *pair, MID - .004, .1, .15)
        up = lambda p, v: np.array([p[0], PIL - .325, p[1] + v])
        low, high = (np.array([up((-half * (s < 0) + .0 * s, foot + .02 if s < 0 else APEX), v), up((half * (s > 0), foot + .02 if s > 0 else APEX), v)]) for v in (-.315, -.145))
        mouldings.ribbon(m, "vine", low, high, tint="#c9c6c8")
    eggs(m, (-MIDDLE, TOP - .005), (MIDDLE, TOP - .005), PIL - .004, .1, .15)
    mouldings.ribbon(m, "vine", [(-MIDDLE - .0, PIL - .06, TOP + .12), (MIDDLE, PIL - .06, TOP + .12)], [(-MIDDLE, PIL - .1, TOP + .2), (MIDDLE, PIL - .1, TOP + .2)], tint="#c9c6c8")
    medal(m, 0, foot + .52, .5, ISLE, y=MID, ring=.24)
    finial(m, 0, PIL + .1, APEX - .06, 1.28, .5)
    for s in (-1, 1):
        finial(m, s * (half - .32), PIL + .1, foot + .05, 1.15, .42)
    return slope


def roof_edge(m, half, foot):
    """What lies on top of the raking mouldings: a strip of lead, seen from the roofs and from the air."""
    for s in (-1, 1):
        q = [(s * half, PIL - .42, foot + .024), (0, PIL - .42, APEX + .004), (0, .304, APEX + .004), (s * half, .304, foot + .024)]
        sheet(m, "seam", q if s < 0 else q[::-1], .03, "#a9aca8")


def title(m):
    """The name in thin hollow letters under the gable, a tube in each, off since the war."""
    thin = moved(lay("STRANDED", "slab", fit=(3.5, .42), space=.16, fine=.02), 0, 9.56)
    writing.raised(m, "gloss", grown(thin, .012), .07, MID - .01, tint="#c9ccc8", edge="#7f8583", back=False, soft=0)
    gas(m, [q for word in thin for q in word], "white", MID - .1, .008, .12, seg=4)


# the wings --------------------------------------------------------------------------------------------------------------------

def wing(m, right):
    """The wing right of the middle block, mirrored on the other side: a window under a flat arch, fruit over it, a coat of arms on the corner."""
    a, b, c, x = MIDDLE, 7.05, HALF, 5.6
    arch = Ring(.92, 6.05, DECK + .1, x, 12, .42)
    shape = np.concatenate([[(a - .05, DECK), (x - arch.r, DECK), (x - arch.r, DECK + .1)], arch.line(0.)[::-1][1:-1], [(x + arch.r, DECK + .1), (x + arch.r, DECK), (b, DECK), (b, LEDGE), (a - .05, LEDGE)]])
    writing.flat(m, "stucco", [(SKY, [[shape]])], 0., [[(u, 0), (u, 12)] for u in (4.8, 5.4, 6., 6.6)] + [[(3, z), (9, z)] for z in (4.6, 5.3, 6., 6.9)])
    recess(m, arch)
    box(m, "stucco", (b, -.14, LEDGE - 4.02), (c, 3.4, LEDGE + .05), bevel=.012, cut=.8, hide="bf", tint=WHITE)
    m.quads("stucco", [[(c, 3.38, z0), (c, 3.4, z0), (c, 3.4, z1), (c, 3.38, z1)] for z0, z1 in ((LEDGE - 4.02, LEDGE - 2.), (LEDGE - 2., LEDGE + .05))], tint=WHITE)
    arms(m, (b + c) / 2, 6.9, -.14)
    plaque(m, x + .02, 7.12, 1.5, .62, weeps=not right)
    cornice(m, [(a, 0), (b, 0), (b, -.14), (c, -.14), (c, 3.4)])
    breastwork(m, a + .05, b + .1, c)
    band(m, "streaks", a, b, LEDGE, 1.1, .4), band(m, "streaks", b, c, LEDGE, 1.5, .45, y=-.142)


def recess(m, u):
    """The deep white reveal of a wing's window, its leafy border, and the window itself far back in the shade."""
    follow(m, u.line, "smooth", [(-.1, .5), (-.1, .2), (-.03, .05), (0., 0.)], WHITE)
    follow(m, u.line, "smooth", [(0., 0.), (0., -.035), (.03, -.05), (.2, -.05), (.23, -.03), (.23, 0.)], WHITE)
    garland(m, u.line(.115), -.052, .17, .15)
    line = u.line(-.1)
    writing.flat(m, "smooth", [(WHITE, [[line[::-1]]]), ("-", [[np.array([(u.x - .62, 4.05), (u.x + .62, 4.05), (u.x + .62, 5.62), (u.x - .62, 5.62)])]])], .5)
    with m.at(u.x, .5, 4.05):
        Window(1.24, 1.57, "casement", (2, 3), case="none", trim="white", deep=.05, room="blind").draw(m)
    box(m, "smooth", (u.x - .82, .0, DECK - .02), (u.x + .82, .5, DECK + .1), bevel=0, hide="bf", tint=WHITE)
    leads(m, u.x, 5.72, 1.3, .24, .49)


def leads(m, x, z, w, h, y, size=.12):
    """A strip of old glass over a window, its leads crossing in diamonds."""
    box(m, "gloss", (x - w / 2 - .04, y - .02, z - .04), (x + w / 2 + .04, y + .01, z + h + .04), bevel=.005, hide="f", tint=WHITE)
    m.quads("glass", [[(x - w / 2, y - .024, z), (x + w / 2, y - .024, z), (x + w / 2, y - .024, z + h), (x - w / 2, y - .024, z + h)]], tint=(.08, .12, .14), fade=.9)
    for k in range(round((w - h) / size) + 1):
        for s in (0, 1):
            a = x - w / 2 + k * size
            rod(m, "gloss", (a + s * h, y - .03, z), (a + (1 - s) * h, y - .03, z + h), .006, 4, end="none", tint=WHITE)


def cornice(m, path):
    """The cornice of the wings, its edge picked out in red, and the dirt under it."""
    sweep(m, "smooth", mouldings.trace("cornice", .3, .44), [(x, y, LEDGE - .004) for x, y in path], cut=.8, tint=WHITE)
    sweep(m, "gloss", [(.285, .335), (.312, .335), (.312, .375), (.285, .375)], [(x, y, LEDGE - .004) for x, y in path], cut=2., tint="#a33a30")


def breastwork(m, a, b, c, z=LEDGE + .46, high=.72):
    """A breast wall of straps cast in cement, between small piers, one of them with a finial; round the corner it is only a wall."""
    lace(m, a + .2, b, z + .09, z + high - .1, -.02, .09, tint=WHITE)
    for v0, v1, out in ((z, z + .09, .03), (z + high - .1, z + high, .05)):
        box(m, "smooth", (a, -.02 - out, v0), (b, .07 + out, v1), bevel=.01, cut=1., hide="lr", tint=WHITE)
    for x0, x1 in ((a - .02, a + .2), (b, c + .02)):
        box(m, "smooth", (x0, -.14, z - .02), (x1, .5, z + high + .02), bevel=.012, hide="b", tint=WHITE), box(m, "smooth", (x0 - .03, -.18, z + high), (x1 + .03, .54, z + high + .08), bevel=.012, tint=WHITE)
    finial(m, (b + c) / 2, .18, z + high + .08, 1.15, .4)
    box(m, "smooth", (c - .13, .5, z - .02), (c, 3.4, z + high - .06), bevel=0, cut=1.1, hide="bkf", tint=WHITE)
    box(m, "smooth", (c - .18, .5, z + high - .1), (c + .05, 3.44, z + high), bevel=.01, cut=1.1, hide="k", tint=WHITE)

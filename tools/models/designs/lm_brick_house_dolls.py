"""Clothes that dance without anybody in them: a ball gown and a tailcoat on dressmaker's stands, the pride of the Old Costume House.

Drawn in metres for somebody of ordinary size, fronts to -y. In the hall a gown stands as it is; out by the steps the pair is made of painted tin, five metres high.
"""
import math

import numpy as np

from shop.mesh import unit
from shop.solids import box, lathe, rod, tube

LINEN, WOOD = "#d8c7a4", "#8a5a34"
SHEET, GILT = "canvas", "#c9a24a"


def skin(m, rows, around=40, wave=None, gap=None, stuff=SHEET, **look):
    """A skin round an upright line. rows go up from the foot: (z, half its width, half its depth, how far back it sits, how deep its folds are).

    wave(a) says how the folds run round it. gap(z) leaves it open in front by so many degrees to either side.
    """
    turns, out = np.linspace(0, 1, around + 1), []
    for z, wide, deep, back, fold in rows:
        half = math.radians(gap(z)) if gap else 0.
        a = half - math.pi / 2 + turns * 2 * (math.pi - half)
        r = 1 + fold * (wave(a) if wave else 0.)
        out.append(np.stack([wide * np.cos(a) * r, back + deep * np.sin(a) * r, np.full(len(a), z)], -1))
    p = np.array(out)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[0], axis=0), axis=1))])
    m.grid(stuff, p, None, [np.stack([run, np.full(len(run), q[0, 2])], -1) for q in p], **look)


def folds(count, loose=.5, first=0.):
    """Folds like those of a full skirt: sharp on their crests and never quite even."""
    return lambda a: np.abs(np.sin((count * a + loose * np.sin(3 * a + first) + first) / 2)) * 2 - 1


def limb(m, points, r0, r1, seg=10, stuff=SHEET, **look):
    """A sleeve along points, r0 thick where it starts and r1 where it ends, with creases across it."""
    p = np.asarray(points, float)
    t = np.linspace(0, len(p) - 1, 3 * len(p))
    path = np.stack([np.interp(t, range(len(p)), p[:, k]) for k in range(3)], -1)
    path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
    way = unit(np.gradient(path, axis=0))
    side = unit(np.cross(way, (.13, .31, 1.)))
    top = np.cross(side, way)
    a = np.linspace(0, 2 * np.pi, seg + 1)
    r = np.linspace(r0, r1, len(path)) * (1 + .09 * np.sin(np.arange(len(path)) * 2.1))
    net = path[:, None] + r[:, None, None] * (np.cos(a)[:, None] * side[:, None] + np.sin(a)[:, None] * top[:, None])
    m.grid(stuff, net[:, ::-1], None, None, **look)
    return path[-1], way[-1]


def knob(m, z, tint=WOOD):
    lathe(m, "varnish", [(0, 0), (.053, 0), (.058, .012), (.03, .03), (.026, .045), (.04, .06), (.044, .08), (.03, .1), (0, .107)], z=z, seg=14, tint=tint)


# the gown ------------------------------------------------------------------------------------------------------------

def gown(m, tint="seafoam", trim="cream", sash="coral", hat=True, fine=1.):
    """A ball gown with three flounces, puffed sleeves and a bow behind. 5,300 triangles, a third of that at fine=.5."""
    n = lambda k: max(8, int(k * fine))
    pleats = folds(n(15))
    line = [(.02, .63, .6, .1, 0), (.16, .625, .595, .095, 0), (.36, .57, .54, .08, 0), (.55, .485, .465, .06, .0), (.63, .445, .43, .05, .03), (.76, .37, .36, .036, .045), (.88, .255, .25, .022, .035), (.97, .165, .15, .008, .02), (1.03, .122, .104, 0, 0)]
    skin(m, line, n(75), pleats, tint=tint)
    for k, (z, high) in enumerate(((.0, .19), (.21, .18), (.41, .17))):
        at = lambda h: [np.interp(h, [q[0] for q in line], [q[j] for q in line]) for j in (1, 2, 3)]
        low, top = at(z), at(z + high)
        rows = [(z, low[0] + .075, low[1] + .075, low[2], .05), (z + high * .55, (low[0] + top[0]) / 2 + .045, (low[1] + top[1]) / 2 + .045, top[2], .03), (z + high, top[0] + .012, top[1] + .012, top[2], .01)]
        skin(m, rows, n(104), folds(n(26), .8, k), tint=trim if k % 2 == 0 else tint)
    skin(m, [(1.02, .124, .106, 0, 0), (1.1, .135, .115, 0, 0), (1.18, .158, .132, -.008, 0), (1.25, .172, .15, -.018, 0), (1.32, .172, .14, -.014, 0), (1.385, .166, .112, 0, 0)], n(24), tint=tint)
    skin(m, [(1.38, .165, .11, 0, 0), (1.43, .145, .082, 0, 0), (1.47, .09, .068, 0, 0), (1.5, .06, .058, 0, 0), (1.565, .053, .053, 0, 0)], n(24), tint=LINEN)
    skin(m, [(1.3, .2, .17, -.01, .09), (1.35, .192, .155, -.008, .05), (1.4, .168, .114, 0, .01)], n(66), folds(n(16)), tint=trim)
    skin(m, [(.985, .15, .132, .006, .01), (1.02, .131, .113, 0, 0), (1.06, .132, .114, 0, 0)], n(24), tint=sash)
    for s in (-1, 1):
        puff(m, s, tint, trim, n)
    bow(m, 0, .13, 1.02, sash)
    knob(m, 1.565)
    if hat:
        with m.at(.0, .0, 1.66, tip=-9, lean=8):
            wide_hat(m, trim, sash, n)


def puff(m, s, tint, trim, n):
    with m.at(s * .205, .0, 1.33, lean=s * 24):
        a = np.linspace(-1.25, 1.35, 7)
        skin(m, [(.1 * math.sin(k), .1 * math.cos(k), .098 * math.cos(k), 0, .09 * math.cos(k)) for k in a], n(36), folds(n(9)), tint=tint)
        skin(m, [(-.135, .07, .07, 0, .1), (-.09, .045, .045, 0, 0)], n(24), folds(n(8)), tint=trim)
        lathe(m, "varnish", [(0, -.1), (.04, -.1), (.04, -.09)], seg=10, tint=WOOD)


def bow(m, x, y, z, tint, size=1.):
    """Two loops and two tails, tied behind."""
    with m.at(x, y, z, size=size):
        for s in (-1, 1):
            a = np.linspace(0, 2 * np.pi, 11)
            loop = [[(s * (.085 - .085 * math.cos(k)), .035 + .03 * math.sin(k) * w, .012 + d * (.05 + .03 * math.sin(k / 2))) for k in a] for w, d in ((1., -1), (1.25, 0), (1., 1))]
            m.grid(SHEET, loop, tint=tint)
            tail = [[(s * (.02 + .09 * t + d * .035), .03 + .17 * t ** .6 + .012 * math.sin(7 * t + d), -.62 * t) for d in (-1, 0, 1)] for t in np.linspace(0, 1, 6)]
            m.grid(SHEET, tail, tint=tint)
        box(m, SHEET, (-.03, .0, -.02), (.03, .07, .05), bevel=.015, tint=tint)


def wide_hat(m, tint, trim, n):
    """A garden-party hat with roses and a plume."""
    brim = folds(3, .4, 1.)
    for up, back in ((.0, False), (.008, True)):
        rows = [(up + .025, .095, .1, 0, 0), (up + .012, .18, .19, 0, .0), (up + .0, .25, .27, 0, .03), (up + .012, .285, .305, 0, .05)]
        skin(m, rows[::-1] if back else rows, n(40), brim, tint=tint)
    skin(m, [(.02, .1, .105, 0, 0), (.09, .098, .102, 0, 0), (.125, .088, .09, 0, 0), (.145, .04, .04, 0, 0), (.147, .002, .002, 0, 0)], n(24), tint=tint)
    skin(m, [(.022, .106, .111, 0, 0), (.06, .104, .109, 0, 0)], n(24), tint=trim)
    for k in range(6):
        a = math.radians(-160 + 32 * k)
        with m.at(.13 * math.cos(a), .135 * math.sin(a), .076, tip=42 * math.sin(a), lean=42 * math.cos(a)):
            lathe(m, "gloss", [(0, -.03), (.045, -.02), (.05, .0), (.04, .018), (.026, .02), (.022, .03), (0, .032)], seg=8, limit=30, tint=trim if k % 2 else "peach")
    for s, far in ((1, .44), (.35, .36)):
        t = np.linspace(0, 1, 9)
        spine = np.stack([.1 + .1 * s * t, .06 + far * t, .07 + .26 * np.sin(t * 2.3) * s ** .5 - .05 * t], -1)
        w = .055 * np.sin(np.pi * np.clip(t * .9 + .1, 0, 1)) ** .6
        m.grid(SHEET, [spine + np.stack([d * w, 0 * w, -.35 * np.abs(d) * w], -1) for d in (1., 0., -1.)], tint="white")


# the tailcoat ------------------------------------------------------------------------------------------------------------

def tailcoat(m, tint="#232c45", lining="oxblood", vest="cream", fine=1., arms=True):
    """A gentleman's evening coat on a turned stand, his tall hat on the knob. 4,400 triangles."""
    n = lambda k: max(8, int(k * fine))
    stand(m)
    body = [(.83, .155, .11, 0), (.95, .16, .116, 0), (1.06, .154, .116, 0), (1.2, .176, .132, -.006), (1.32, .188, .134, -.006), (1.42, .182, .108, 0), (1.47, .135, .085, .004), (1.5, .07, .066, .004), (1.57, .058, .058, 0)]
    skin(m, [(*q, 0) for q in body[:6]], n(28), tint=vest)
    skin(m, [(*q, 0) for q in body[5:]], n(28), tint="white")
    m.quads("varnish", [[(.11 * math.cos(a), .08 * math.sin(a), .835) for a in (3.9, 2.36, .79, -.79)]], tint=WOOD)
    knob(m, 1.57)
    opening = lambda z: float(np.interp(z, [.3, .84, .93, .99, 1.1, 1.3, 1.42, 1.5], [112, 96, 74, 15, 9, 21, 24, 40]))
    tails = [(.34, .175, .165, .05), (.5, .185, .16, .04), (.66, .186, .15, .028), (.8, .182, .138, .014), (.9, .178, .13, .004), (.99, .174, .13, 0)]
    shell = tails + [(1.06, .17, .13, 0), (1.2, .192, .146, -.006), (1.32, .204, .148, -.006), (1.42, .198, .122, 0), (1.475, .145, .098, .004), (1.5, .09, .084, .004)]
    skin(m, [(z, w, d, b, .02 if z < .9 else 0) for z, w, d, b in shell], n(36), folds(5), opening, tint=tint)
    lapels(m, shell, opening)
    for s in (-1, 1):
        for z in (1.04, 1.1, 1.16):
            a = math.radians(opening(z) + 13)
            with m.at(s * .178 * math.sin(a), -.142 * math.cos(a), z, tip=90):
                lathe(m, "brass", [(0, 0), (.012, 0), (.012, .006), (0, .009)], seg=7, tint=GILT)
        with m.at(0, 0, 0, mirror=s < 0):
            wing = [(0, -.078, 1.487), (.075, -.07, 1.525), (.08, -.068, 1.455)]
            m.put(SHEET, wing, [(0, 1, 2)], tint="coral")
    if arms:
        sleeves(m, tint)
    top_hat(m, lining)


def lapels(m, shell, opening):
    """Satin along both edges of the coat, broad at the chest."""
    rows = [q for q in shell if q[0] >= .99]
    for s in (-1, 1):
        net = []
        for z, w, d, b in rows:
            a0 = math.radians(opening(z))
            a1 = a0 + math.radians(4 + 20 * math.sin(math.pi * min(max((z - .99) / .5, 0), 1)))
            net.append([(s * w * 1.035 * math.sin(a), b - d * 1.045 * math.cos(a), z) for a in (a0, (a0 + a1) / 2, a1)])
        m.grid(SHEET, net if s > 0 else [r[::-1] for r in net], tint="#0e1018")


def sleeves(m, tint):
    """One arm round whoever is before him, the other held out for a hand that isn't there."""
    for path in ([(.17, .01, 1.39), (.265, -.1, 1.3), (.27, -.33, 1.2), (.2, -.56, 1.15), (.12, -.72, 1.14)], [(-.17, .01, 1.39), (-.3, -.06, 1.33), (-.42, -.22, 1.36), (-.5, -.42, 1.46), (-.53, -.52, 1.5)]):
        end, way = limb(m, path, .078, .05, tint=tint)
        limb(m, [end - way * .01, end + way * .02, end + way * .045], .045, .047, tint="white")
        rod(m, "varnish", end + way * .02, end + way * .035, .043, 10, tint=WOOD)


def top_hat(m, band="oxblood"):
    with m.at(0, 0, 1.66, tip=5, lean=-7):
        line = [(0, .012), (.09, .012), (.14, .0), (.165, .01), (.167, .018), (.14, .01), (.098, .022), (.088, .09), (.092, .17), (.102, .215), (.098, .222), (0, .224)]
        lathe(m, "gloss", line, seg=24, tint="#15171d")
        lathe(m, SHEET, [(.1, .024), (.0945, .06)], seg=24, tint=band)


def stand(m, high=.84):
    """A turned post on three iron feet."""
    lathe(m, "varnish", [(.05, .2), (.05, .23), (.03, .26), (.022, .33), (.03, .42), (.034, .5), (.026, .6), (.024, .72), (.045, .76), (.05, high)], seg=12, tint=WOOD)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        c, s = math.cos(a), math.sin(a)
        tube(m, "iron", [(.02 * c, .02 * s, .21), (.1 * c, .1 * s, .2), (.19 * c, .19 * s, .12), (.25 * c, .25 * s, .03), (.3 * c, .3 * s, .02)], .016, 6, tint="black")


# the pair by the steps ------------------------------------------------------------------------------------------------------

def dancers(m, size=2.65):
    """Both together on a low black platform with a brass plate, as they turn past each other."""
    wide, deep, high = 4.9, 3.3, .32
    box(m, "gloss", (-wide / 2, -deep / 2, -.1), (wide / 2, deep / 2, high - .05), bevel=.02, cut=1.5, tint="#22262a")
    box(m, "gloss", (-wide / 2 - .05, -deep / 2 - .05, high - .05), (wide / 2 + .05, deep / 2 + .05, high), bevel=.015, cut=1.5, tint="#2d3236")
    with m.at(.12, 0, high, turn=12, size=size):
        with m.at(-.34, .02, 0, turn=90):
            gown(m, "seafoam", "cream", "coral", fine=.72)
        with m.at(.45, 0, 0, turn=-90):
            tailcoat(m, fine=.72)

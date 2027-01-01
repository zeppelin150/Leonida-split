"""Cardboard, crepe paper and glue: the costumes of the shack, half of them finished, and the tables, pots, drums and bells among which they grow. Crepe paper is cut into
fringes and pasted on in rows from the bottom up, so that every row hangs over the one below: that is how everything here is drawn.
"""
import math

import numpy as np

from parts import barroom, crests, furniture_light, props, wear
from shop.mesh import Model
from shop.solids import beam, box, lathe, panel, rod, tube

from .sol_trade_goods import drum, kit

MAGENTA, YELLOW, SEA, ORANGE, WHITE, NIGHT, LIME, RED, VIOLET = "#d6246e", "#f6c21c", "#0fa3a3", "#f2741f", "#f8f1df", "#2a1f4e", "#8cc63a", "#d3262f", "#5b3fa0"
BOX = "#b98f5e"                                                       # bare cardboard
ALL = (MAGENTA, YELLOW, SEA, ORANGE, LIME, RED, VIOLET, WHITE)


def everything(m, z):
    """Three things come out of the three doors; the rest waits its turn behind them."""
    plumes = [kit(m, plume, a, b) for a, b in ((YELLOW, MAGENTA), (SEA, YELLOW), (ORANGE, RED), (MAGENTA, VIOLET), (LIME, SEA), (WHITE, ORANGE))]
    with m.at(0, 0, z):
        with m.at(9.6, 6.6, 0, turn=62):
            fish(m, plumes)
        with m.at(-9.8, 7.0, 0, turn=8):
            sun(m)
        with m.at(-1.9, 5.2, 0, turn=12):
            king(m, plumes)
        with m.at(2.4, 2.9, 0, turn=-14):
            dancer(m, plumes, 1)
        for k, (x, y, t) in enumerate(((-5.6, 3.2, 20), (5.9, 1.6, -30), (-12.4, 1.2, 30))):
            with m.at(x, y, 0, turn=t):
                dancer(m, plumes, k + 2, done=(1., .55, .8)[k])
        with m.at(10.6, -.6, 0, turn=-25):
            bare_head(m)
        with m.at(-6.9, -2.9, 0, turn=15):
            cutout_on_stand(m, "cock", 2.5, plumes)
        with m.at(1.2, -4.9, 0, turn=-5):
            cutout_on_stand(m, "turtle", 2.2, plumes)
        _before_the_doors(m, plumes), _tables(m, plumes), _on_the_walls(m, plumes), _noise(m), _scraps(m), _yard(m)


def _before_the_doors(m, plumes):
    """What was carried out to dry in the sun: a costume at each corner, tins, and nobody to keep the goats off."""
    with m.at(-13.75, 9.3, 0, turn=12), m.at(size=.86):
        dancer(m, plumes, 5)
    with m.at(13.8, 9.3, 0, turn=-10), m.at(size=.86):
        dancer(m, plumes, 3)
    pots = [kit(m, _pot, t) for t in (MAGENTA, SEA, YELLOW)]
    m.place(pots[0], [(6.9, 9.25, 0, 30, 1.3)]), m.place(pots[1], [(7.2, 9.4, 0, 80, 1.3)]), m.place(pots[2], [(-7.1, 9.3, 0, 10, 1.3)])


def plume(m, paint, heart, long=1., wide=.15):
    """A feather, foot at 0, upright, seen from both sides, its tip nodding forward. 24 triangles."""
    zs = np.linspace(0, 1, 5)
    half = wide * np.array([.16, .62, .95, 1., .14])
    line = [(0., .34 * long * t ** 2.4, long * t * (1 - .1 * t)) for t in zs]
    for scale, tint, off in ((1., paint, 0), (.34, heart, .006)):
        rows = [[(-h * scale, y + off, z), (h * scale, y + off, z)] for h, (_, y, z) in zip(half, line)]
        (m.both if off == 0 else m.grid)("canvas", [r[::-1] for r in rows], tint=tint)


def fan(m, plumes, r, n, a0=10., a1=170., size=1., y=0.):
    """Plumes in a half circle that stand on a hoop of radius r."""
    for k, a in enumerate(np.linspace(a0, a1, n)):
        t = math.radians(a)
        with m.at(r * math.cos(t), y + .003 * (k % 2), r * math.sin(t), lean=90 - a), m.at(turn=14):          # like the blades of a fan, or they would cut each other
            m.place(plumes[k % len(plumes)], [(0, 0, 0, 0, size * (1. if k % 2 else .86))])


def frills(m, profile, paints, seg=24, flare=.05, bare=0, x=0., y=0., z=0.):
    """A round body of fringes: a profile (r, z) bottom up, a row to a step, each hanging over the one below with a hem cut into teeth. The uppermost bare rows are
    still cardboard. 2 seg triangles a row."""
    a, n = np.linspace(0, 2 * math.pi, seg + 1), len(profile) - 1
    for k, ((r0, z0), (r1, z1)) in enumerate(zip(profile, profile[1:])):
        out, teeth = (0, 0) if k >= n - bare else (flare, _teeth(seg))
        drop = out * (.5 + 1.1 * teeth)
        low, hem = r0 + out + drop * min(3., max(0., (r0 - r1) / max(z1 - z0, .01))), z0 - drop
        net = [np.stack([x + r * np.cos(a), y + r * np.sin(a), z + 0 * a + h], -1) for r, h in ((low, hem), (r1, z1))]
        m.grid("canvas", np.array(net), tint=paints[k % len(paints)] if out else BOX, vary=.06)


def _teeth(seg):
    """1, 0, 1, 0: how far each corner of a fringe hangs down."""
    return (np.arange(seg + 1) % 2).astype(float)


def body(m, stations, paints, seg=22, bare=0, flare=.05, smooth=2):
    """The same for something that lies along x: stations (x, half as wide, half as high, height of the middle), from the head to the tail.
    The first smooth rows are pasted down flat, as on a face."""
    a, n = np.linspace(0, 2 * math.pi, seg + 1), len(stations) - 1
    for k, (s, t) in enumerate(zip(stations, stations[1:])):
        out, teeth = (0, 0) if k >= n - bare or k < smooth else (flare, _teeth(seg))
        back = out * (1. + 1.8 * teeth)
        wider = out + back * max(0., (t[1] - s[1]) / (s[0] - t[0]))                     # where the next row is thicker the hem has to climb over it
        rows = [np.stack([0 * a + x, (w + o) * np.cos(a), c + (h + o) * np.sin(a)], -1) for x, w, h, c, o in ((*s, 0), (t[0] - back, *t[1:], wider))]
        m.grid("canvas", np.array(rows[::-1]), tint=BOX if k >= n - bare else paints[k % len(paints)], vary=.06)


def eye(m, x, y, z, r, turn=0.):
    """An eye made from a bowl: white, a ring, a pupil. 60 triangles."""
    with m.at(x, y, z, turn=turn), m.at(tip=-90):
        lathe(m, "gloss", [(0, -.012), (r, 0)], seg=12, limit=50, tint=WHITE)
        for a, b, tint in (((r, 0), (r * .85, r * .3), WHITE), ((r * .85, r * .3), (r * .45, r * .5), YELLOW), ((r * .45, r * .5), (0, r * .58), "#17131c")):
            lathe(m, "gloss", [a, b], seg=12, limit=50, tint=tint)


def fish(m, plumes):
    """A grouper as long as a car on a trolley from the supermarket's yard: head done, tail still cardboard with its hoops showing. Looks to +x."""
    at = [(1.95, .1, .1, 1.45), (1.85, .3, .36, 1.45), (1.6, .5, .66, 1.48), (1.25, .62, .86, 1.52), (.85, .68, .98, 1.55), (.45, .7, 1.03, 1.56), (.05, .68, 1.0, 1.55), (-.35, .62, .9, 1.53), (-.75, .53, .76, 1.5), (-1.1, .42, .6, 1.48), (-1.4, .31, .45, 1.46), (-1.65, .22, .34, 1.45)]
    body(m, at, (ORANGE, ORANGE, YELLOW, SEA, "#1d7fc4", SEA, LIME, SEA, "#1d7fc4", SEA), bare=3)
    x, w, h, mid = at[-1]
    m.put("canvas", [(x, w * math.cos(t), mid + h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 23)[:-1]], [(0, k + 1, k) for k in range(1, 21)], tint=BOX)          # the tail's end is stopped with card
    _lips(m), _fins(m, plumes), _trolley(m)


def _lips(m):
    """A hoop wrapped in red round a dark mouth, sulking as groupers do."""
    with m.at(1.9, 0, 1.4):
        m.put("dark", [(.07, .27 * math.cos(t), .15 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], [(0, k, k + 1) for k in range(1, 7)], tint="#2a1618")
        ring = [(.09 - .12 * math.cos(t) ** 2, .32 * math.cos(t), .19 * math.sin(t) - .1 * math.cos(t) ** 2) for t in np.linspace(0, 2 * math.pi, 13)]
        tube(m, "canvas", ring, .075, 6, end="none", tint=RED)


def _fins(m, plumes):
    """Eyes, a fan of plumes on each side, a comb of them along the back, and the tail."""
    for s in (-1, 1):
        eye(m, 1.28, s * .55, 1.86, .24, 0 if s > 0 else 180)
        for k in range(5):
            with m.at(.75, s * (.66 + .004 * k), 1.3, turn=90 if s > 0 else -90, lean=0), m.at(tip=-34, lean=-50 + 22 * k), m.at(turn=14):          # no two in one plane
                m.place(plumes[k % 2 * 4 + (0 if k % 2 else 1)], [(0, 0, 0, 0, .8)])
    for k, x in enumerate(np.linspace(1.15, -.9, 12)):
        with m.at(x, 0, 2.42 - .22 * ((x - .4) / 1.1) ** 2, turn=90, tip=0):
            m.place(plumes[(0, 2, 3)[k % 3]], [(0, 0, 0, 0, .78 - .02 * k)])
    for k, a in enumerate(np.linspace(-58, 58, 7)):                                    # the tail: flat cardboard fingers, two of them painted
        with m.at(-1.6, 0, 1.45, turn=90):
            _finger(m, a, SEA if k in (0, 1) else BOX, .004 * (k % 2))


def _trolley(m):
    for x in (-1.1, 0, 1.1):
        beam(m, "bare", (x, 0, .3), (x, 0, 1.0), .05, .05, bevel=0, tint="#c9b08a")
    box(m, "ply", (-1.5, -.45, .22), (1.5, .45, .3), bevel=.006, tint="#c8a878")
    for x in (-1.3, 1.3):
        for y in (-.36, .36):
            lathe_wheel(m, x, y, .11)


def _finger(m, a, tint, x=0.):
    """A strip of board from 0 into the plane at x, pointing backwards and up by a degrees."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    q = [(-.06, .2), (.06, .2), (.15, 1.15), (0, 1.3), (-.15, 1.15)]
    p = [(x, v * c - u * s, u * c + v * s) for u, v in q]
    m.put("canvas", p, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (2, 1, 0), (3, 2, 0), (4, 3, 0)], tint=tint)


def lathe_wheel(m, x, y, r):
    with m.at(x, y - .03, r, tip=-90):
        lathe(m, "rubber", [(0, 0), (r, 0), (r, .06), (0, .06)], seg=9, limit=50)


def sun(m):
    """Nine feet across and it has to go through the door sideways. Its face is done, its rays wait for gold leaf."""
    with m.at(0, 0, 1.95):
        with m.at(tip=-90):
            frills(m, [(1.05, 0), (1.0, .14), (.9, .25), (.76, .34), (.58, .41)], (ORANGE, YELLOW, ORANGE, YELLOW), 22, .04)
            lathe(m, "gloss", [(.6, .39), (.4, .47), (0, .5)], seg=22, limit=40, tint=YELLOW), lathe(m, "ply", [(0, -.02), (1.05, -.02)], seg=22, tint=BOX)
        for s in (-1, 1):
            eye(m, s * .22, .46, .12, .1)
            beam(m, "gloss", (s * .12, .47, .29), (s * .36, .43, .33), .05, .04, bevel=0, tint=RED)
        smile = [(.3 * math.cos(t), .48, -.06 + .24 * math.sin(t)) for t in np.linspace(math.pi * 1.05, math.pi * 1.95, 8)]
        tube(m, "gloss", smile, .03, 5, tint=RED)
        for k in range(16):
            with m.at(lean=22.5 * k):
                _ray(m, 1.62 if k % 2 else 1.42, (BOX, *[YELLOW] * 7, *[ORANGE] * 3, *[BOX] * 5)[k])
    _stand(m, 1.1)


def _ray(m, long, tint):
    """A ray of the sun, folded down its middle, bare cardboard behind."""
    for s, turn in ((1, 1), (-1, -1)):
        front, behind = [(0, .1, 1.0), (s * .17, .02, 1.02), (0, .03, long)], [(0, 0, 1.0), (s * .17, .0, 1.02), (0, .01, long)]
        m.put("canvas", front, [(0, 1, 2)[::-turn]], tint=tint), m.put("canvas", behind, [(0, 1, 2)[::turn]], tint=BOX)


def _stand(m, high, tint="#c9b08a"):
    """Two crossed feet and a post."""
    for a, b, wide, z in (((-.6, 0), (.6, 0), .08, .04), ((0, -.5), (0, .5), .09, .055)):
        beam(m, "bare", (*a, z), (*b, z), .09, wide, bevel=0, tint=tint)
    beam(m, "bare", (0, -.06, .05), (0, -.06, high + .1), .07, .07, bevel=0, tint=tint)


def dancer(m, plumes, k, done=1.):
    """A costume on its stand, waiting for somebody to get in: skirt, breast, shoulders like shelves, a hat with plumes and a great fan on the back."""
    a = [ALL[(k * 3 + j * 2 + j // 2) % 7] for j in range(5)]
    _stand(m, 1.75)
    bare = round(9 * (1 - done))
    frills(m, [(.56, .42), (.52, .55), (.47, .68), (.42, .81), (.36, .94), (.3, 1.05)], a, 16, .06)
    frills(m, [(.26, 1.02), (.3, 1.13), (.33, 1.24), (.34, 1.35), (.3, 1.46), (.16, 1.55)], a[::-1], 14, .04, min(bare, 3))
    for s in (-1, 1):
        frills(m, [(.34, 1.36), (.3, 1.43), (.2, 1.5), (.02, 1.55)], a[1:] + a[:1], 12, .05, x=s * .46)
    frills(m, [(.3, 1.72), (.22, 1.8), (.18, 1.94), (.2, 2.06)], a[2:] + a[:2], 14, .04)
    lathe(m, "canvas", [(.13, 1.53), (.14, 1.68), (.09, 1.74)], seg=10, limit=60, tint=BOX)
    with m.at(0, -.12, 1.96):
        fan(m, plumes[k % 3:k % 3 + 3], .1, 7, 35, 145, .62)
    if done > .7:
        with m.at(0, -.3, 1.2):
            fan(m, plumes[(k + 1) % 3:(k + 1) % 3 + 4], .36, 13, -8, 188, 1.0), _hoop(m, .38, a[0])


def _hoop(m, r, tint):
    ring = [(r * math.cos(t), 0, r * math.sin(t)) for t in np.linspace(-.2, math.pi + .2, 12)]
    tube(m, "canvas", ring, .035, 5, tint=tint)


def king(m, plumes):
    """The lead piece, in the mouth of the door: a mask two metres high with a beard of fringes, and a wheel of plumes behind it."""
    _stand(m, 1.2)
    with m.at(0, 0, 1.0):
        rows = [(.25, -.28), (.42, -.05), (.56, .2), (.64, .5), (.66, .8), (.62, 1.1), (.5, 1.35), (.3, 1.52)]
        for k, ((r0, z0), (r1, z1)) in enumerate(zip(rows, rows[1:])):
            out = .05 if k < 3 else 0
            lathe(m, "canvas" if k < 3 else "gloss", [(r0 + out, z0 - out), (r1, z1)], seg=18, limit=50, tint=(WHITE, LIME, WHITE, VIOLET, VIOLET, VIOLET, VIOLET)[k])
        _king_face(m)
        frills(m, [(.66, 1.2), (.6, 1.34), (.56, 1.48)], (YELLOW, MAGENTA), 24, .07), lathe(m, "canvas", [(.56, 1.48), (0, 1.56)], seg=12, tint=MAGENTA)
        with m.at(0, -.1, 1.2):
            fan(m, plumes, .5, 15, 8, 172, 1.25)
        with m.at(0, -.28, 1.0):
            fan(m, plumes[2:] + plumes[:2], .62, 17, -12, 192, 1.55)


def _king_face(m):
    """Eyes, ears, a mouth that sings, and a nose like a ship's bow."""
    for s in (-1, 1):
        eye(m, s * .27, .53, .88, .17, -s * 20)
        beam(m, "gloss", (s * .1, .62, 1.1), (s * .46, .46, 1.2), .09, .07, bevel=0, tint=YELLOW)
        with m.at(s * .66, 0, .75, lean=s * 90):
            lathe(m, "gloss", [(.16, 0), (.2, .05), (.1, .12), (0, .13)], seg=12, limit=50, tint=YELLOW)
    m.put("dark", [(.26 * math.cos(t), .6 - .02 * abs(math.cos(t)), .33 + .08 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], [(0, k + 1, k) for k in range(1, 7)], tint="#2a1618")
    for s in (-1, 1):
        q = [(0, .95, .42), (s * .15, .6, .42), (0, .6, .95)]
        m.put("gloss", q, [(0, 2, 1) if s > 0 else (0, 1, 2)], tint=ORANGE)
    m.put("gloss", [(0, .95, .42), (.15, .6, .42), (-.15, .6, .42)], [(0, 1, 2)], tint="#a8480c")
    tube(m, "gloss", [(.3 * math.cos(t), .62 - .1 * abs(math.cos(t)), .33 + .1 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)], .045, 6, end="none", tint=RED)


def bare_head(m):
    """Begun on Tuesday: a head of cardboard strips over a frame of cane, one eye on, glue still wet."""
    _stand(m, .9)
    with m.at(0, 0, .85):
        rows = [(.3, 0), (.58, .3), (.7, .7), (.66, 1.1), (.44, 1.42)]
        for k, (a, b) in enumerate(zip(rows, rows[1:])):
            lathe(m, "canvas", [a, b], seg=14, limit=20, tint=(BOX, "#a97f50", BOX, "#c59c6a")[k], vary=.08)
        for j in range(10):
            a = j * math.pi / 5
            tube(m, "bare", [(.44 * math.cos(a), .44 * math.sin(a), 1.4), (.32 * math.cos(a), .32 * math.sin(a), 1.62), (.04 * math.cos(a), .04 * math.sin(a), 1.78)], .012, 4, end="none", tint="#d8c08a")
        eye(m, .28, .6, .85, .18, -20)


def cutout_on_stand(m, picture, size, plumes):
    """A figure sawn flat, painted, and leaned on a prop, with a few plumes stuck on to see how it will look."""
    with m.at(0, 0, .25 + size / 2, turn=180):
        crests.cutout(m, picture, 0, 0, size, .05, 0, back=True, plain=True)
    for s in (-1, 1):
        beam(m, "bare", (s * .5, -.06, .0), (s * .5, -.06, .25 + size * .6), .06, .05, bevel=0, tint="#c9b08a"), beam(m, "bare", (s * .5, -.9, 0), (s * .5, -.08, .2 + size * .5), .05, .05, bevel=0, tint="#c9b08a")
    with m.at(0, -.1, .3 + size * .7):
        fan(m, plumes[:4], size * .22, 7, 30, 150, .8)


def _pot(m, paint, r=.085, h=.19, lid=False):
    """A tin of paint, open, with a run down its side. 70 triangles."""
    lathe(m, "gloss", [(r, 0), (r, h), (r * .95, h * .9)], seg=9, limit=60, tint="#c9cdc8"), lathe(m, "gloss", [(r * 1.02, h * .35), (r * 1.02, h * .8)], seg=9, limit=60, tint=paint)
    lathe(m, "gloss", [(r * .95, h * .9), (0, h * .9)], seg=9, tint=paint)
    run = [(.03, -r * 1.03, h * .3), (.06, -r * .99, h * .3), (.06, -r * .99, h), (.03, -r * 1.03, h)]
    m.quads("gloss", [run, run[::-1]], tint=paint)


def _bell(m, tint="#b9a46a"):
    """A cowbell with its handle, hanging from 0; one sees up into it. 50 triangles."""
    lathe(m, "brass", [(0, -.1), (.082, -.27), (.085, -.27), (.08, -.25), (.05, -.05), (0, -.045)], seg=4, limit=20, tint=tint)
    tube(m, "iron", [(-.03, 0, -.05), (-.02, 0, 0), (.02, 0, 0), (.03, 0, -.05)], .008, 4, end="none", tint="charcoal")


def _roll(m, tint):
    lathe(m, "canvas", [(.05, 0), (.05, .5), (0, .5)], seg=7, limit=60, tint=tint)


def _tables(m, plumes):
    """Two long tables along the back and one in the middle: tins, rolls of crepe paper, scissors somewhere under it all."""
    pots, rolls, bells = [kit(m, _pot, t) for t in ALL], [kit(m, _roll, t) for t in ALL], kit(m, _bell)
    for x, y, t, long in ((-3.4, -7.4, 0, 3.6), (4.6, -7.4, 0, 3.6), (-8.3, .9, 75, 2.6), (13.2, -7.4, 90, 2.8)):
        with m.at(x, y, 0, turn=t):
            _table(m, long, pots, rolls)
    for x, y in ((-4.6, 5.9), (-4.35, 6.15), (-4.8, 6.25), (4.6, 5.3), (4.85, 5.1), (12.6, 4.3), (-7.2, 5.6), (7.3, 4.2)):
        m.place(m.pick(pots), [(x, y, 0, m.rnd(0, 360), 1.3)])
    _drums_of_plumes(m, plumes), _bell_rail(m, bells)


def _table(m, long, pots, rolls):
    """A sheet of plywood on trestles and whatever was last put down on it."""
    box(m, "ply", (-long / 2, -.45, .8), (long / 2, .45, .84), bevel=.006, cut=1.2, tint="#d2b184")
    for s in (-1, 1):
        for u in (-.38, .38):
            beam(m, "bare", (s * (long / 2 - .5) - .22 * np.sign(u), u, 0), (s * (long / 2 - .5), u * .8, .8), .05, .05, bevel=0, tint="#c9b08a")
    for u in np.linspace(-long / 2 + .2, long / 2 - .2, 7):
        m.place(m.pick(pots if m.chance(.6) else rolls), [(u, m.rnd(-.3, .3), .84, m.rnd(0, 360), 1.)])
    with m.at(m.rnd(-.6, .6), .05, .85, tip=90, lean=60):
        m.place(m.pick(rolls), [(0, 0, -.2)])
    for _ in range(5):
        wear.splat(m, m.rnd(-long / 2 + .3, long / 2 - .3), m.rnd(-.25, .25), .844, .3, .25, tint=m.pick(ALL), much=.9)


def _drums_of_plumes(m, plumes):
    """Plumes wait in two blue drums."""
    for x, y in ((-12.9, 6.9), (5.2, 4.4)):
        props.prop(m, "drum_plastic", x, y, 0, light=True)
        for k in range(9):
            with m.at(x + m.rnd(-.15, .15), y + m.rnd(-.15, .15), .55, turn=m.rnd(0, 360), tip=m.rnd(-16, 0)):
                m.place(m.pick(plumes), [(0, 0, 0, 0, m.rnd(.9, 1.15))])


def _bell_rail(m, bells):
    """Cowbells on a pole, each tuned with a hammer."""
    rod(m, "bare", (-6.4, 7.0, 2.35), (-3.9, 7.0, 2.35), .025, 6, tint="tan")
    for x in (-6.3, -4.0):
        beam(m, "bare", (x, 7.0, 0), (x, 7.0, 2.42), .07, .07, bevel=0, tint="#c9b08a")
    m.place(bells, [(x, 7., 2.33, m.rnd(-25, 25), 1.25) for x in np.linspace(-6.1, -4.2, 9)], vary=.15)


def _noise(m):
    """Goatskin drums by the big door, warmed over a fire before they are beaten, and a radio's worth of loudspeakers."""
    skins = [kit(m, drum, .17, .62, p) for p in ((RED, YELLOW, SEA), (NIGHT, MAGENTA, YELLOW), (LIME, WHITE, RED))]
    for k, (x, y, t) in enumerate(((3.2, 7.1, 0), (3.75, 6.8, 30), (3.35, 6.4, 80), (4.3, 7.15, 10))):
        m.place(skins[k % 3], [(x, y, 0, t, 1. + .12 * (k % 2))])
    with m.at(4.1, 6.3, .18, tip=90, turn=50):
        m.place(skins[1], [(0, 0, -.3)])
    barroom.congas(m, 5.2, 6.9, 0, 20, (SEA, MAGENTA))
    barroom.steel_pan(m, -3.2, 6.9, 0, 15, ORANGE)
    for x, y, t, tone in ((-4.9, 4.7, 200, YELLOW), (4.3, 4.4, 150, SEA), (-10.6, 3.6, 40, WHITE), (8.6, 3.2, 210, MAGENTA)):
        furniture_light.chair(m, x, y, 0, t, tone, "folding")
    for x, y, z, t in ((-13.9, -2.4, 0, 90), (-13.9, -2.4, .62, 84)):
        box_speaker(m, x, y, z, t)


def box_speaker(m, x, y, z, t):
    with m.at(x, y, z, turn=t - 180):
        box(m, "dark", (-.35, -.3, 0), (.35, .3, .6), bevel=.01, hide="b", tint="#3a3430")
        with m.at(0, .3, .3, tip=-90):
            lathe(m, "rubber", [(.24, 0), (.24, .015), (.06, -.04 + .05), (0, .02)], seg=14, limit=50, tint="#55504c")


def _scraps(m):
    """What fell off the tables this week, and sheets of cardboard against the wall."""
    for _ in range(190):
        x, y, a, r = m.rnd(-13.6, 13.6), m.rnd(-7.6, 9.4), m.rnd(0, 6.28), m.rnd(.03, .1)
        c, s = r * math.cos(a), r * math.sin(a)
        z = .006 + m.rnd(0, .008)
        m.quads("canvas", [[(x - c, y - s, z), (x + s * .5, y - c * .5, z), (x + c, y + s, z + .004), (x - s * .5, y + c * .5, z)]], tint=m.pick(ALL))
    for k, (x, w, h) in enumerate(((9.3, 2.1, 1.7), (9.9, 1.8, 2.1), (10.9, 2.3, 1.5))):
        with m.at(x, -8.9 + .07 * k, 0, tip=7):
            box(m, "canvas", (-w / 2, 0, 0), (w / 2, .012, h), bevel=0, cut=1, hide="b", tint=(BOX, "#a97f50", "#c59c6a")[k])


def _yard(m):
    """Behind: the bins, a drum for burning what the glue has spoilt, and last year's sun, whom nobody had the heart to."""
    for x, y in ((-2.6, -9.72), (-1.9, -9.72)):
        lathe(m, "rust", [(.28, 0), (.28, .86), (.25, .86), (.24, .3), (0, .3)], x, y, 0, seg=12, limit=50)
    with m.at(7.4, -9.66, .95, turn=180, tip=10, lean=34):
        with m.at(tip=-90):
            frills(m, [(.8, 0), (.74, .1), (.62, .18), (.46, .24)], ("#c9a878", "#d8bf94", "#c9a878"), 16, .03), lathe(m, "canvas", [(.48, .23), (0, .3)], seg=16, limit=40, tint="#d8bf94")
        for k in range(12):
            if k not in (2, 7, 8):
                with m.at(lean=30 * k):
                    m.both("canvas", [[(-.14, .02, .76), (.14, .02, .76)], [(-.01, .03, 1.2), (.01, .03, 1.2)]], tint="#cdb183")
    for k, (x, w, h, tone, t) in enumerate(((-5.4, 1.2, 2.3, MAGENTA, 2), (-6.3, 1.5, 1.7, BOX, -3), (-5.9, .8, 1.3, YELLOW, 5), (11.3, 1.2, 2.4, SEA, -4), (12.2, 1.6, 1.3, ORANGE, 3))):
        with m.at(x, -9.88 + .05 * (k % 3), 0, tip=-8, lean=t):                        # boards with last year's paint on them, good for next year's
            box(m, "paint", (-w / 2, 0, .02), (w / 2, .018, h), bevel=0, cut=1, tint=tone)
            box(m, "paint", (-w / 2 + .1, -.004, h * .45), (w / 2 - .1, .01, h * .62), bevel=0, tint=NIGHT if k % 2 else WHITE)
    lathe(m, "bare", [(.42, 0), (.42, .05), (.2, .05), (.2, .5), (.42, .5), (.42, .55), (0, .55)], 9.6, -9.75 + .1, 0, seg=14, limit=50, tint="#c9b08a")


def _on_the_walls(m, plumes):
    """Finished fans hang where nobody steps on them, each on its hoop, and figures for which there was no glue left lean below."""
    for k, (x, y, z, t) in enumerate(((14.35, .8, 2.3, 90), (14.35, 3.9, 2.5, 90), (-14.35, 1.8, 2.4, -90), (-10.6, -9.05, 2.2, 0), (1.6, -9.05, 2.5, 0), (13., -9.05, 2.4, 0))):
        with m.at(x, y, z, turn=t):
            fan(m, plumes[k % 3:k % 3 + 3], .34, 11, -5, 185, 1.1 + .1 * (k % 2)), _hoop(m, .36, ALL[k])
    for x, y, t, picture, size in ((13.9, -1.4, 90, "pineapple", 2.1), (-13.9, 4.6, -90, "conch", 1.7), (-9., -8.8, 0, "ship", 2.1)):
        with m.at(x, y, .1 + size / 2, turn=t), m.at(turn=180, tip=-7):
            crests.cutout(m, picture, 0, 0, size, .04, 0, plain=True)

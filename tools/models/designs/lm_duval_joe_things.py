"""What stands about in Soggy Joe's: a band's gear, a marlin that was bigger when he told it, bottles, beer taps, high tables."""
import math

import numpy as np

from parts import fittings
from parts import props  # noqa: F401 (it brings the stuff that bottles are made of)
from parts.rooms import INKS, LABELS
from parts.walls import aside
from shop.mesh import Model
from shop.outline import arc
from shop.solids import beam, box, lathe, plate, rod, tube

GLASS = ("#20402c", "#6b3f16", "#8a5a1c", "#2c4a52", "#a9b9b4", "#3a1a12", "#1b2a22", "#9a6a28")


# the fish ---------------------------------------------------------------------------------------------------------

def _loft(m, stuff, spine, tall, wide, tints, seg=10):
    """A body drawn through ellipses: spine holds their middles (x, z), tall and wide their halves; tints gives the back, the side and the belly."""
    a = np.linspace(0, 2 * np.pi, seg + 1)
    p = np.stack([np.repeat(spine[:, :1], seg + 1, 1), wide[:, None] * np.sin(a)[None], spine[:, 1:] + tall[:, None] * np.cos(a)[None]], -1)
    from shop.colour import tint as light
    back, side, belly = (light(t) for t in tints)
    share = np.clip(np.cos(a) * 1.6, -1, 1)[:, None]
    tone = np.where(share > 0, side + (back - side) * share, side + (belly - side) * -share)
    m.grid(stuff, p, None, None, tint=np.tile(tone, (len(spine), 1)))


def marlin(m, long=3., way=1):
    """A blue marlin on a wall in its frame, its middle at 0, 0, its bill to +x (way -1 turns it round). 560 triangles."""
    t = np.array([0, .05, .12, .22, .34, .46, .58, .7, .8, .87, .93, 1.])
    tall = np.array([.012, .03, .06, .088, .1, .105, .098, .078, .055, .035, .02, .016]) * long * .82
    rise = .05 * np.sin(t * np.pi * 1.1) * long
    spine = np.stack([(.24 - t * .74) * long, rise], -1)
    with m.at(0, -.17, 0, mirror=way < 0):
        _loft(m, "gloss", spine, tall, np.maximum(tall * .58, .01), ("#173a5e", "#5f86a0", "#cfd3cc"))
        rod(m, "gloss", (spine[0, 0] - .02, 0, spine[0, 1] + .01), (long * .52, 0, rise[0] + long * .055), .017, 6, taper=.25, tint="#2a3c48")
        at = lambda u: np.array([np.interp(u, t, spine[:, 0]), np.interp(u, t, spine[:, 1] + tall * .9)])
        sail = [at(u) for u in (.15, .3, .45, .6, .74)]
        fin = sail + [at(.74) + (0, .05), at(.55) + (.02, .09), at(.36) + (-.05, .14), at(.2) + (-.09, .42 * long / 3)]
        plate(m, "gloss", fin[::-1], .014, y=-.007, tint="#1d4a78")
        tail = np.array([(.05, .03), (-.17, .5), (-.3, .56), (-.15, .1), (-.13, 0), (-.15, -.1), (-.28, -.52), (-.16, -.46), (.05, -.03)]) * long / 3.2 + (spine[-1, 0], rise[-1])
        plate(m, "gloss", tail, .016, y=-.008, tint="#1b3550")
        for s in (-1, 1):
            plate(m, "gloss", np.array([(0, 0), (-.34, -.28), (-.3, -.3), (.04, -.05)]) * long / 3 + (spine[3, 0], rise[3] - tall[3] * .3), .01, y=s * tall[3] * .56, tint="#22405a")
        plate(m, "gloss", np.array([(0, 0), (-.16, -.17), (-.19, -.16), (-.13, .01)]) * long / 3 + (at(.66)[0], rise[7] - tall[7] * .75), .012, y=-.006, tint="#22405a")
        with m.at(spine[2, 0] + .03, -tall[2] * .56, rise[2] + .02, tip=90):
            lathe(m, "gloss", [(.034, -.01), (.03, .008), (0, .012)], seg=8, tint="butter"), lathe(m, "gloss", [(.016, .008), (0, .017)], seg=6, tint="black")
        for x in (spine[3, 0], spine[7, 0]):
            box(m, "varnish", (x - .03, 0, rise[4] - .05), (x + .03, .17, rise[4] + .03), bevel=.004, hide="f")


# bottles ------------------------------------------------------------------------------------------------------------

def bottles(m, x0, x1, y, z, high=.3, gaps=.1, step=.1, labels=True):
    """A row of spirits shoulder to shoulder, labels to the front. 42 triangles each, 25 without the labels."""
    kits = []
    for k in range(4):
        kit, r, v = Model("bottle", k), .033 + .006 * (k % 3), .55 + .05 * (k % 3)
        lathe(kit, "bottleglass", [(r, 0), (r, high * v), (r * .38, high * (v + .17)), (r * .34, high), (0, high)], seg=6 if labels else 5, limit=75, tint=GLASS[k])
        if labels:
            lathe(kit, "smooth", [(r * 1.05, high * .12), (r * 1.05, high * .42)], seg=6, tint=LABELS[k])
        kits.append(kit)
    at = x0 + .05
    while at < x1 - .03:
        if not m.chance(gaps):
            kit = m.pick(kits)
            m.place(kit, [(at, y + m.rnd(-.012, .012), z, m.rnd(0, 360), m.rnd(.84, 1.08))], vary=.25)
        at += step * m.rnd(.9, 1.15)


def taps(m, x=0., y=0., z=0., n=4):
    """A chrome beer tower with its handles, each of another brewery. 90 triangles a tap."""
    half = n * .07
    lathe(m, "chrome", [(.05, 0), (.045, .02), (.035, .05), (.035, .3)], x, y, z, 10, tint="silver")
    rod(m, "chrome", (x - half, y, z + .33), (x + half, y, z + .33), .045, 10, tint="silver")
    for k in range(n):
        u = x - half + (k + .5) * 2 * half / n
        tube(m, "chrome", [(u, y - .04, z + .33), (u, y - .1, z + .33), (u, y - .115, z + .27)], .012, 6, tint="silver")
        box(m, "gloss", (u - .016, y - .115, z + .36), (u + .016, y - .085, z + .53), bevel=.008, tint=INKS[(k * 3 + 1) % len(INKS)])


def perch(m, x, y, z, high=.76, turn=0.):
    """A bar stool of turned wood, its rungs worn by heels. 150 triangles."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "varnish", [(0, high - .05), (.15, high - .05), (.168, high - .03), (.155, high), (.1, high - .008), (0, high - .01)], seg=10)
        for k in range(4):
            a, b = (np.array([c * r, s * r, v]) for r, v in ((.125, high - .05), (.2, 0)) for c, s in ((math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)),))
            c = np.array([-b[1], b[0], 0])
            rod(m, "dark", b, a, .017, 5, end="none", tint="#8a5f3c")
            v = .2 + .07 * (k % 2)
            rod(m, "dark", b + (a - b) * v / high, c + (np.array([-a[1], a[0], a[2]]) - c) * v / high, .011, 4, end="none", tint="#8a5f3c")


def hightable(m, x, y, z, seats=3, r=.36, high=1.06, tint=None):
    """A round of varnished wood on an iron foot, with stools pushed back from it."""
    lathe(m, "iron", [(.24, 0), (.24, .012), (.05, .04), (.032, .08), (.032, high - .06), (.12, high - .035)], x, y, z, 10, tint="black")
    lathe(m, "varnish", [(0, high - .04), (r - .01, high - .04), (r, high - .025), (r, high - .008), (r - .01, high), (0, high)], x, y, z, 16, tint=tint)
    for k in range(seats):
        a, far = math.radians(k * 360 / seats + m.rnd(-25, 25)), r + m.rnd(.16, .36)
        perch(m, x + math.cos(a) * far, y + math.sin(a) * far, z, .74, m.rnd(0, 90))


# the band's ----------------------------------------------------------------------------------------------------------

def drum(m, r, deep, tint="oxblood", seg=14):
    """One drum standing on its skin about 0, 0, its hoops of chrome. 170 triangles."""
    lathe(m, "gloss", [(r, .02), (r, deep - .02)], seg=seg, tint=tint)
    for z in (0., deep - .03):          # the inner side of a hoop goes down past the skin
        lathe(m, "chrome", [(r - .004, z), (r + .012, z), (r + .012, z + .03), (r - .003, z + .03), (r - .003, z + .02)], seg=seg, tint="silver")
    lathe(m, "smooth", [(r, deep - .006), (0, deep - .006)], seg=seg, tint="bone")


def cymbal(m, x, y, z, high, r=.2, lean=12):
    """A cymbal on its tripod. 90 triangles."""
    rod(m, "chrome", (x, y, z), (x, y, z + high), .009, 5, tint="silver")
    for k in range(3):
        a = k * 2.1 + .4
        rod(m, "chrome", (x + .22 * math.cos(a), y + .22 * math.sin(a), z), (x, y, z + .3), .007, 4, end="none", tint="silver")
    with m.at(x, y, z + high, lean=lean, tip=-8):
        lathe(m, "brass", [(r, 0), (.05, .02), (0, .035)], seg=12, limit=60, tint="gold"), lathe(m, "brass", [(0, .03), (.05, .016), (r, -.0002)], seg=12, limit=60, tint="gold")


def kit(m, name="DAMP"):
    """A drummer's kit, its big drum to -y with the band's name on it. 1,900 triangles."""
    from shop import letters as writing
    with m.at(0, -.28, .29, tip=90):
        drum(m, .28, .42), lathe(m, "smooth", [(.287, .416), (.287, .4215), (0, .4215)], seg=14, tint="bone")
        with aside(m):
            lathe(m, "smooth", [(0, .0025), (.28, .0025)], seg=14, tint="bone")          # the skin that the drummer sees
    writing.flat(m, "smooth", [("oxblood", writing.moved(writing.lay(name, "marker", fit=(.42, .16)), 0, .29))], -.7035)
    for x, y, r, deep, z, lean in ((-.2, -.35, .15, .2, .62, 9), (.18, -.35, .16, .22, .62, -9), (.52, .05, .2, .38, .2, 0), (-.5, .05, .17, .14, .56, 0)):
        with m.at(x, y, z, lean=lean, tip=8 if lean else 0):
            drum(m, r, deep, seg=12)
    for x, y in ((.52, .05), (-.5, .05)):
        for k in range(3):
            a = k * 2.1
            rod(m, "chrome", (x + .2 * math.cos(a), y + .2 * math.sin(a), 0), (x + .15 * math.cos(a), y + .15 * math.sin(a), .6), .008, 4, end="none", tint="silver")
    cymbal(m, -.72, -.3, 0, 1.15), cymbal(m, .7, -.35, 0, 1.25, .24, -14), cymbal(m, -.85, .12, 0, .85, .17, 0)
    lathe(m, "plastic", [(.17, .42), (.18, .47), (.16, .52), (0, .52)], 0, .45, 0, 12, tint="black"), rod(m, "chrome", (0, .45, 0), (0, .45, .42), .02, 6, tint="silver")


def amp(m, x, y, z, w=.62, h=.56, d=.28, turn=0., grille="#55564f"):
    """A loudspeaker box in black cloth with brass corners: cloth front, a row of knobs. 110 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "plastic", (-w / 2, -d / 2, .03), (w / 2, d / 2, h), bevel=.012, tint="#1b1b1d")
        m.quads("canvas", [[(.04 - w / 2, -d / 2 - .003, .07), (w / 2 - .04, -d / 2 - .003, .07), (w / 2 - .04, -d / 2 - .003, h - .13), (.04 - w / 2, -d / 2 - .003, h - .13)]], tint=grille)
        m.quads("chrome", [[(.04 - w / 2, -d / 2 - .004, h - .1), (w / 2 - .04, -d / 2 - .004, h - .1), (w / 2 - .04, -d / 2 - .004, h - .04), (.04 - w / 2, -d / 2 - .004, h - .04)]], tint="grey")
        for k in range(6):
            u = (k - 2.5) * w * .13
            box(m, "plastic", (u - .01, -d / 2 - .018, h - .08), (u + .01, -d / 2, h - .06), bevel=0, hide="f", tint="bone")


def mic(m, x, y, z, high=1.5, turn=0.):
    """A microphone on a straight stand with a round foot, its lead dropped on the boards. 150 triangles."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "iron", [(.14, 0), (.14, .012), (.02, .03)], seg=12, tint="black"), rod(m, "chrome", (0, 0, .02), (0, 0, high), .01, 6, tint="silver")
        rod(m, "plastic", (0, .03, high - .03), (0, -.1, high + .05), .013, 6, tint="black"), lathe(m, "iron", [(0, -.03), (.026, -.01), (.026, .02), (0, .04)], 0, -.12, high + .06, 8, limit=100, tint="slate")
        t = np.linspace(0, 1, 12)
        tube(m, "rubber", np.stack([.02 + .3 * np.sin(t * 7) * t, .1 + .8 * t, 0 * t + .012], -1), .006, 4, end="none", tint="black")


def guitar(m, x, y, z, turn=0., tint="#b06a2c"):
    """A guitar leaning in its stand. 190 triangles."""
    body = np.concatenate([arc(.2, -200, 20, 10, 0, .2), arc(.15, -10, 190, 8, 0, .5)])
    with m.at(x, y, z + .05, turn=turn, tip=-14):
        plate(m, "gloss", body, .09, y=-.045, tint=tint), beam(m, "dark", (0, -.05, .55), (0, -.05, 1.1), .05, .025, up=(0, -1, 0), bevel=.004)
        box(m, "dark", (-.045, -.06, 1.08), (.045, -.035, 1.22), bevel=.004), soundhole(m)
        for s in (-1, 1):
            rod(m, "iron", (s * .14, -.07, -.05), (0, .12, .5), .008, 5, tint="black")


def soundhole(m):
    """The dark round under a guitar's strings, and its bridge."""
    a = np.linspace(0, 2 * np.pi, 11)[:-1]
    m.put("plastic", np.stack([.05 * np.cos(a), 0 * a - .0465, .42 + .05 * np.sin(a)], -1), [(0, k, k + 1) for k in range(1, 9)], np.repeat([[0, -1., 0]], 10, 0), tint="black")
    box(m, "dark", (-.07, -.055, .2), (.07, -.045, .225), bevel=0, hide="f")


def bulbs(m, a, b, sag=.16, gap=.62):
    """Small bulbs on a black cable from a to b that glow and light nothing round them: a room this size has lamps enough. 90 triangles a metre."""
    long = math.dist(a, b)
    line, many = fittings.hang(a, b, sag * (long / 4) ** 1.5, max(6, int(long * 3))), max(1, round(long / gap))
    tube(m, "rubber", line, .005, 4, end="none", tint="black")
    for t in (np.arange(many) + .5) / many * (len(line) - 1):
        spot = line[int(t)] + (line[int(t) + 1] - line[int(t)]) * (t % 1)
        with m.at(*spot, tip=m.rnd(-9, 9), lean=m.rnd(-9, 9)):
            lathe(m, "plastic", [(.016, -.038), (.018, -.008), (0, 0)], seg=4, limit=60, tint="black")
            lathe(m, "led", [(0, -.094), (.018, -.085), (.024, -.064), (.008, -.036)], seg=5, limit=100, tint="#ffcf8a")

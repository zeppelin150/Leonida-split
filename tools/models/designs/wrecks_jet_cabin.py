"""What is inside Flight 419 and round it: rows of seats, lockers sprung open, masks on their tubes, the bar upstairs, cases on the sand."""
import math

import numpy as np

from parts import fittings, resort, rooms
from shop.solids import beam, box, lathe, rod, tube

from . import wrecks_air as air
from .wrecks_air import DOORS, LOW, UP, jumbo, middle, reach_at
from .wrecks_loot import packet
from .wrecks_skin import lifted

LOUNGE = UP + 2.05          # the floor upstairs
PANES = [(-18 + k * .98, middle(-18 + k * .98) + .55) for k in range(44) if not any(a - .35 < -18 + k * .98 < b + .35 for a, b in DOORS)] + [(12.4 + k * 1.3, UP + 3.35) for k in range(9)]
OUT = (1, 2, 7, 11, 12, 19, 24, 28, 29, 37, 41, 44, 48)          # the windows whose panes are gone
CLOTH = ("#23606e", "#23606e", "#c9742c", "#2b4f66")


def side_at(y, z):
    """How far out the skin is at a height, and which way it looks there."""
    a = np.radians(np.linspace(-60, 80, 57))
    x, up = jumbo(y, a)
    k = int(np.abs(up - z).argmin())
    k = min(max(k, 1), 55)
    way = np.array((up[k + 1] - up[k - 1], -(x[k + 1] - x[k - 1])))
    return float(np.interp(z, up, x)), way / np.linalg.norm(way)


RIM = ((-.09, -.27), (.09, -.27), (.17, -.17), (.17, .17), (.09, .27), (-.09, .27), (-.17, .17), (-.17, -.17))


def panes(m, look, left, y0, y1):
    """The windows: dark panes in their frames, and bare frames where a pane is out. 60 triangles each."""
    for k, (y, z) in enumerate(PANES):
        if y0 < y < y1:
            x, way = side_at(y, z)
            for s in (-1, 1):
                _pane(m, look, left, np.array((s * x, y, z)), np.array((s * way[0], 0, way[1])), s, k in OUT)


def _pane(m, look, left, at, out, s, gone):
    far = left(at[None])[0]
    off, grown = lifted(m, at, out, far, look)
    apart, clean, lift = (.35, .06, .012) if gone else (.5, -.04, .03)
    if far < apart or grown > clean:          # no skin there to hold it, or the sea has closed it
        return
    at = at + out * (off + lift)
    up = np.cross(out, (0, 1., 0)) * s
    edge = np.array([at + (0, u, 0) + up * v for u, v in RIM])
    if not gone:
        loop = edge if np.cross(edge[1] - edge[0], edge[2] - edge[1]) @ out > 0 else edge[::-1]
        for ring in (loop, loop[::-1] - out * .0005, loop[::-1] - out * .1):          # from her seats they are as dark, and from above one looks down behind them
            m.quads("smoked", ring[np.array(((1, 2, 3, 4), (0, 1, 4, 5), (7, 0, 5, 6)))], tint="#1f2a30")
    tube(m, "steel", [*edge, edge[0]], .022, 4, end="none", tint="#9aa09e")


def floor(m, y0, y1, seed):
    """Panels on beams, some lifted out."""
    for k, y in enumerate(np.arange(y0, y1 - .6, 1.3)):
        beam(m, "steel", (-2.85, y, LOW - .17), (2.85, y, LOW - .17), .07, .2, bevel=0, cut=3., tint=air.PRIMER)
        for j, (a, b) in enumerate(((-2.9, -1.45), (-1.45, 0), (0, 1.45), (1.45, 2.9))):
            if (k * 5 + j * 3 + seed) % 13 == 4:
                continue
            box(m, "ply", (a + .01, y + .01, LOW - .05), (b - .01, min(y + 1.3, y1) - .01, LOW + m.rnd(-.01, .01)), bevel=0, tint="#6f7468", vary=.1)
    for x in (-1.2, 1.2):
        m.grid("canvas", [[(x - .24, y, LOW + .014), (x + .24, y, LOW + .014)] for y in np.arange(y0 + .2, y1, 1.4)], tint="#23505a")


def rows(m, y0, y1, seed):
    """Three seats, four, three; a few rows torn loose, some gone."""
    for k, y in enumerate(np.arange(y0, y1, 1.15)):
        if any(a - .55 < y < b + .55 for a, b in DOORS) or (k + seed) % 11 == 7:
            continue
        for j, (x, n, wide) in enumerate(((-2.1, 2, .56), (0, 3, .6), (2.1, 2, .56))):
            loose = (k * 3 + j * 5 + seed) % 17
            if loose == 3:
                continue
            look = dict(tint=m.pick(CLOTH), second="#d8d2c0", arms=j == 1 or k % 2 == 0)
            if loose == 9:
                air.seats(m, x + .2, y + .1, LOW + .12, n, turn=24, wide=wide, tip=-38, **look)
            else:
                air.seats(m, x, y + .25, LOW, n, wide=wide, back=m.rnd(-3, 9), **look)


def lockers(m, y0, y1, seed):
    """Over the seats: bins with their flaps up, down or away, and under them whatever hangs."""
    for k, y in enumerate(np.arange(y0, y1 - 1.6, 1.75)):
        for s in (-1, 1):
            if (k * 2 + (s > 0) + seed) % 7 != 3:
                with m.at(s * 2.05, y, UP + 1.15, lean=-14 * s * ((k + s + seed) % 5 == 0)):
                    _bin(m, s, k)
    _hanging(m, y0, y1)


def _hanging(m, y0, y1):
    """Masks, strips of ceiling and wires: what comes down from above the seats."""
    for y in np.arange(y0 + .8, y1, 1.15):
        for x in (-1.75, 0, 1.8):
            if m.chance(.45):
                mask(m, x + m.rnd(-.2, .2), y, UP + (1.12 if x else 1.75), m.rnd(.45, .8))
    for k, y in enumerate(np.arange(y0 + 1.5, y1, 4.3)):
        u, v = np.meshgrid(np.linspace(-.5, .5, 4), np.linspace(0, 1, 7))
        m.both("foam", np.stack([u + .2, y + v * 1.1, UP + 2. - (1.3 if k % 2 else .7) * v ** 1.7 + .05 * np.sin(u * 5)], -1), thick=.006, tint="#c8c7b8")
    air.wires(m, [(m.rnd(-1.6, 1.6), m.rnd(y0, y1), UP + 2.1, m.pick((-1, 1))) for _ in range(int((y1 - y0) * .8))], 1.4)


def _bin(m, s, k):
    """One locker; two in three keep a flap, one in four still has somebody's bag."""
    x0, x1, y0, y1 = -.42, .42, .01, 1.71
    box(m, "foam", (x0, y0, 0), (x1, y1, .05), bevel=0, tint="#c4c3b2"), box(m, "foam", (x0, y0, .44), (x1, y1, .48), bevel=0, tint="#b4b3a2")
    box(m, "foam", (s * .395 - .02, y0 + .004, .05), (s * .395 + .02, y1 - .004, .44), bevel=0, tint="#b4b3a2")
    for e in (y0 + .006, y1 - .036):
        box(m, "foam", (x0 + .006, e, .05), (x1 - .03, e + .03, .44), bevel=0, tint="#c4c3b2")
    if k % 3 != 1:
        with m.at(-s * .445, 0, .46, lean=-s * m.pick((0, 75, 110, 60))):
            box(m, "foam", (-.02, .02, -.42), (.02, 1.7, 0), bevel=.01, tint="#d0cfc0")
    if k % 4 == 0:
        box(m, "canvas", (-.25, .4, .052), (.2, .95, .36), bevel=.06, tint=m.pick(("#7a3a2c", "#2f4f66", "#8a7a4a")))


def mask(m, x, y, z, long):
    """A yellow cup on its clear tube, and the bag below it. 60 triangles."""
    tube(m, "plastic", [(x, y, z), (x + .03, y + .02, z - long * .5), (x, y, z - long)], .005, 3, end="none", tint="#cfd6cf")
    with m.at(x, y, z - long - .07, tip=m.rnd(-25, 25), lean=m.rnd(-25, 25)):
        lathe(m, "plastic", [(.05, 0), (.045, .05), (.015, .075)], seg=7, tint="#e2a81f"), lathe(m, "plastic", [(.015, .07), (.04, .045), (.045, .0)], seg=7, tint="#b07c12")


def forward(m):
    floor(m, -8.3, 25.5, 0), rows(m, -7.6, 24.6, 0), lockers(m, -7.6, 11, 1), lockers(m, 11.5, 24, 3)
    upstairs(m), break_(m, -8.3, -1), slide(m)
    for x, y in ((-1.1, 26.2), (1.1, 26.2)):
        air.seats(m, x, 27.1, LOW + .2, 1, tint="#3a3f42", second="#55595a", arms=False)
    box(m, "steel", (-1.7, 28., LOW + .1), (1.7, 28.5, LOW + 1.1), bevel=.05, tint="#33383a")
    for k in range(14):
        x, z = -1.4 + .4 * (k % 7) + .2, LOW + .62 + .3 * (k // 7)
        box(m, "smoked", (x - .14, 27.985, z - .1), (x + .14, 28.01, z + .1), bevel=0, tint="#26343a")


def aft(m):
    floor(m, -20, -11.2, 5), rows(m, -19, -11.6, 4), lockers(m, -19, -11.4, 0), break_(m, -11.2, 1)
    for s in (-1, 1):          # the last galley, its trolley out
        box(m, "foam", (s * 1.2 - .7, -21.6, LOW), (s * 1.2 + .7, -20.9, LOW + 1.9), bevel=.02, tint="#b9b8a8")
        for k in range(3):
            box(m, "steel", (s * 1.2 - .6 + k * .42, -20.9, LOW + .08), (s * 1.2 - .24 + k * .42, -20.87, LOW + .98), bevel=.01, tint="#8f9696")
    with m.at(.15, -19.6, LOW, turn=20):
        box(m, "steel", (-.16, -.4, .08), (.16, .4, 1.), bevel=.015, tint="#a9b0b0")
        for k in range(4):
            rooms.bottle(m, .08 * (-1) ** k, -.25 + .16 * k, 1., .22)


def upstairs(m):
    """The bar behind the cockpit: for passengers who had paid not to sit with the others. One swims up through its floor."""
    for k, y in enumerate(np.arange(12.4, 24.9, 1.25)):
        w = jumbo(y, np.radians([40.]))[0][0] - .32
        beam(m, "steel", (-w, y, LOUNGE - .1), (w, y, LOUNGE - .1), .06, .14, bevel=0, cut=3., tint=air.PRIMER)
        if not 15.5 < y < 18.3:          # where it cracked, and the way up
            box(m, "ply", (-w, y + .01, LOUNGE - .03), (w, y + 1.24, LOUNGE), bevel=0, cut=2., tint="#6a4f3c")
    box(m, "varnish", (-1.75, 20.4, LOUNGE), (-1.15, 23., LOUNGE + 1.02), bevel=.02, tint="#8a6a4c"), box(m, "brass", (-1.8, 20.3, LOUNGE + 1.02), (-1.05, 23.1, LOUNGE + 1.07), bevel=.01, tint="#b59a52")
    for k in range(6):
        rooms.bottle(m, -1.45 + m.rnd(-.2, .2), 20.6 + k * .42, LOUNGE + 1.07)
    for x, y, turn in ((-.5, 20.9, 90), (-.45, 22., 70), (.9, 21.4, -120), (1.2, 13.4, 200), (-1.1, 13.7, 30)):
        with m.at(x, y, LOUNGE, turn=turn):
            lathe(m, "chrome", [(0, .0), (.24, .0), (.24, .02), (.04, .05), (.04, .4)], seg=12, tint="silver")
            lathe(m, "canvas", [(0, .38), (.3, .4), (.34, .48), (.3, .54), (0, .55)], seg=12, tint="#c9742c")
            a = np.radians(np.linspace(200, 340, 8))
            m.both("canvas", np.array([[(.33 * np.cos(t), .33 * np.sin(t), h) for t in a] for h in (.5, .95)]), thick=.07, tint="#c9742c")


def break_(m, y, way):
    """The torn edge: cables, ducts, beams bent out of line."""
    air.wires(m, [(m.rnd(-2.6, 2.6), y, m.rnd(UP + .9, UP + 2.4), way) for _ in range(11)] + [(m.rnd(-2.5, 2.5), y, LOW - .2, way) for _ in range(7)], 1.9, .016, reach=.8)
    for x, z, r in ((-1.3, UP + 2.3, .14), (.9, UP + 2.5, .1), (-2., LOW - .6, .12), (1.7, LOW - .8, .09)):
        tube(m, "zinc", [(x, y - way * 3.5, z), (x, y, z), (x + .15, y + way * .5, z - .25), (x + .2, y + way * .8, z - .7)], [r, r, r * .95, r * .8], 9, tint="#a9aeac")
    for x in (-2.2, -.7, .8, 2.3):
        beam(m, "steel", (x, y - way * .6, LOW - .3), (x + m.rnd(-.3, .3), y + way * m.rnd(.4, 1.1), LOW - .3 - m.rnd(.1, .6)), .06, .16, bevel=0, tint=air.PRIMER)


def slide(m):
    """The slide at the left door over the wing's root lost its air and hangs there, a yellow tongue down to the sand."""
    v = np.linspace(0, 1, 15)
    for s, tint in ((-1, "#d8a524"), (0, "#6a7174"), (1, "#d8a524")):
        u = np.linspace(-.34, .34, 5) + s * .62
        net = np.array([[(-3.1 - 4.2 * t ** .8, 20.8 + a * (1 + .1 * t) + .16 * math.sin(5 * t), LOW + .03 - 3.15 * t ** 1.4 + (.11 if s else .03) * math.cos((a - s * .62) / .34 * 1.5) + .05 * math.sin(11 * t + 3 * a)) for a in u] for t in v])
        m.both("plastic", net, thick=.015, tint=tint)


def strewn(m):
    """Cases, life vests, a trolley, a row of seats and pieces of skin, out to where the current took them."""
    for k in range(20):
        a, r = k * 2.4, 6 + k * .95
        x, y = math.cos(a) * r, math.sin(a) * r * 1.4 - 6
        if abs(x) < 4.2 and -37 < y < 32:
            x = math.copysign(4.6, x)
        if k % 4 == 3:
            vest(m, x, y, m.rnd(0, 360))
            continue
        tip = m.pick((88, 88, 88, 6))
        with m.at(x, y, .14 if tip > 9 else -.06, turn=m.rnd(0, 360), tip=tip, lean=m.rnd(-9, 9)):
            resort.suitcase(m, 0, 0, 0, tint=m.pick(("teal", "oxblood", "#c9a46a", "#3b4a57", "#d8842c")), out=.3 * (k % 2))
    air.seats(m, -5.6, -10.4, .05, 3, turn=130, wide=.6, tip=-70, tint=CLOTH[0], second="#d8d2c0")
    air.seats(m, 5.2, -12.6, .0, 2, turn=40, wide=.56, tint=CLOTH[2], second="#d8d2c0")
    for x, y in ((4.9, -9.6), (-4.9, -8.9)):
        for _ in range(7):
            packet(m, x + m.rnd(-.8, .8), y + m.rnd(-.8, .8), .02, m.rnd(0, 360), m.rnd(-15, 15), tint=m.pick(("#e6e4d8", "#c9742c", "#23606e")))          # meals, sealed
    line = fittings.hang((4.3, -8.2, .5), (8.5, -12.4, .05), .0, 7)
    tube(m, "rubber", line, .03, 5)


def vest(m, x, y, turn):
    """A life vest, blown up and dropped."""
    with m.at(x, y, .03, turn=turn):
        for s in (-1, 1):
            tube(m, "plastic", [(s * .05, .3, .05), (s * .15, .22, .07), (s * .16, .0, .08), (s * .15, -.22, .07), (s * .06, -.26, .04)], [.05, .08, .1, .09, .04], 7, tint="#e2a81f")
        tube(m, "canvas", [(-.3, -.1, .03), (0, -.12, .17), (.3, -.1, .03), (.5, .1, .01)], .015, 4, tint="#33383a")

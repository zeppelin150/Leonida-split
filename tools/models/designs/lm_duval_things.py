"""Things on the main street that more than one of its houses has in front of it or inside: a bicycle, a swimming ring, rolled towels, a beach umbrella."""
import numpy as np

from parts.fittings import loop
from shop.solids import box, lathe, rod, tube

CHEER = ("aqua", "coral", "butter", "white", "orange", "conch", "seafoam", "sky", "red", "mustard", "royal")


def hoop(r, n=18, at=(0., 0., 0.), flat=False):
    """A circle of points, its first again at the end, standing in x and z, or lying."""
    a = np.linspace(0, 2 * np.pi, n + 1)
    q = [r * np.cos(a), 0 * a, r * np.sin(a)]
    return np.stack([q[0], q[2], q[1]] if flat else q, -1) + at


def bicycle(m, x, y, z=0., turn=0., tint="#4aa39c", lean=9., basket=True):
    """A beach cruiser leaning a little, its front wheel to +x: fat tyres, swept bars, a wide seat, a basket, salt on everything. 1,150 triangles."""
    with m.at(x, y, z, turn=turn, lean=0, tip=lean):
        look, back, front = dict(tint=tint), np.array([-.53, 0, .33]), np.array([.56, 0, .33])
        for hub, guard in ((back, (.2, 2.9)), (front, (.5, 2.5))):
            loop(m, "rubber", hoop(.31, 18, hub), .025, 6, tint="#3a3833"), loop(m, "chrome", hoop(.277, 18, hub), .012, 4, tint="silver")
            for k in range(6):
                a = k * np.pi / 6 + .2
                d = np.array([np.cos(a), 0, np.sin(a)]) * .275
                rod(m, "zinc", hub - d, hub + d, .0035, 3, end="none", tint="silver")
            rod(m, "chrome", hub - (0, .05, 0), hub + (0, .05, 0), .022, 6, tint="silver")
            a = np.linspace(*guard, 8)
            p = hub + np.stack([np.cos(a), 0 * a, np.sin(a)], -1) * .352
            m.grid("gloss", np.stack([p + (0, .03, -.008), p, p + (0, -.03, -.008)]), None, None, **look)
            m.grid("gloss", np.stack([p + (0, -.03, -.009), p - (0, 0, .001), p + (0, .03, -.009)]), None, None, **look)
        crank, seat, head = np.array([-.06, 0, .3]), np.array([-.2, 0, .74]), np.array([.36, 0, .82])
        for line, r in (([crank, seat], .016), ([crank, (.2, 0, .44), (.38, 0, .74)], .019), ([seat - (0, 0, .03), (.1, 0, .71), head - (0, 0, .03)], .015), ([back, crank], .012), ([back, seat - (0, 0, .03)], .01),
                        ([front + (0, .04, 0), (.44, .04, .62), (.39, 0, .72)], .011), ([front - (0, .04, 0), (.44, -.04, .62), (.39, 0, .72)], .011), ([(.39, 0, .7), head + (-.03, 0, .1)], .02)):
            tube(m, "gloss", [np.asarray(q, float) for q in line], r, 6, **look)
        tube(m, "chrome", [(.02, .31, .93), (.2, .27, .97), (.31, .1, .96), (.33, 0, .93), (.31, -.1, .96), (.2, -.27, .97), (.02, -.31, .93)], .011, 5, tint="silver")
        for s in (-1, 1):
            rod(m, "rubber", (.1, s * .29, .948), (.0, s * .313, .926), .016, 6, tint="#4a3526")
        rod(m, "chrome", seat, seat + (-.03, 0, .13), .012, 6, tint="silver")
        _saddle(m, seat + (-.04, 0, .15))
        rod(m, "chrome", crank - (0, .07, 0), crank + (0, .07, 0), .035, 8, tint="silver")
        for s in (-1, 1):
            tube(m, "chrome", [crank + (0, s * .07, 0), crank + (s * .11, s * .08, s * .1), crank + (s * .11, s * .17, s * .1)], .008, 4, tint="silver")
            box(m, "rubber", crank + (s * .11 - .04, s * .14 - .04, s * .1 - .012), crank + (s * .11 + .04, s * .14 + .04, s * .1 + .012), bevel=0, tint="charcoal")
        box(m, "gloss", (-.56, -.065, .28), (.0, -.045, .37), bevel=.008, **look)
        if basket:
            _basket(m)


def _saddle(m, at):
    """A wide spring seat with a narrow nose."""
    x = np.array([-.13, -.1, -.02, .06, .13])
    wide, high = np.array([.05, .11, .1, .045, .018]), np.array([.02, .045, .035, .035, .025])
    rows = np.array([[(at[0] + u, at[1] + w * c, at[2] + h * (1 - .7 * c * c)) for c in (-1, -.5, 0, .5, 1)] for u, w, h in zip(x, wide, high)])
    m.grid("rubber", rows[::-1], None, None, tint="#5a3d28")
    under = rows.copy()
    under[..., 2] = rows[:, :1, 2]
    m.grid("rubber", under, None, None, tint="#3a281c")
    for s, net in ((-1., (rows[0], under[0])), (1., (under[-1], rows[-1]))):          # its two ends
        m.grid("rubber", np.array(net), np.full((2, 5, 3), (s, 0, 0)), None, tint="#5a3d28")


def _basket(m):
    """A wicker basket on the bars, with a towel nobody has come back for."""
    rows = [[(.4 + sx * (.1 + k * .03), sy * (.14 + k * .03), .74 + k * .2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))] for k in (0, 1)]
    m.grid("wicker", np.array(rows), None, None, tint="#c9a673"), m.grid("wicker", (np.array(rows)[::-1] - (.415, 0, 0)) * np.reshape([(1, 1, 1), (.95, .95, 1)], (2, 1, 3)) + (.415, 0, 0), None, None, tint="#8d7049")
    loop(m, "wicker", [(*p[:2], .945) for p in rows[1]], .015, 4, tint="#c9a673")
    box(m, "canvas", (.31, -.13, .8), (.5, .12, .93), bevel=.03, hide="b", tint="coral")


def ring(m, x, y, z, r=.36, tint="coral", second="white", turn=0., tip=0.):
    """A swimming ring, blown up, in two colours by turns. 190 triangles."""
    p, a = np.linspace(0, 2 * np.pi, 13)[:, None], np.linspace(0, 2 * np.pi, 9)[None]
    n = np.stack(np.broadcast_arrays(-np.sin(a) * np.cos(p), np.cos(a), -np.sin(a) * np.sin(p)), -1)
    skin = np.stack([np.cos(p), 0 * p, np.sin(p)], -1) * r + n * r * .3
    with m.at(x, y, z, turn=turn, tip=tip):
        for k in range(4):
            part = slice(3 * k, 3 * k + 4)
            m.grid("plastic", skin[part], n[part], None, tint=second if k % 2 else tint)


def rolls(m, x, y, z, n=5, wide=.4, tints=CHEER):
    """Towels rolled up and stacked like logs, their ends to -y: as many as n, or as a heap so wide can carry. 32 triangles each."""
    r, left, row = .065, n, 0
    across = max(1, int(wide / (2 * r) + .01))
    while left > 0 and row < across:
        for k in range(min(left, across - row)):
            u = x + (k - (across - row - 1) / 2) * 2 * r
            rod(m, "canvas", (u, y - .16, z + r + row * 1.72 * r), (u, y + .14, z + r + row * 1.72 * r), r * .97, 7, end="flat", tint=m.pick(tints), vary=.08)
        left, row = left - (across - row), row + 1


def umbrella(m, a, b, tints=("red", "white"), r=.075):
    """A beach umbrella furled round its pole, in two colours that wind up it. 130 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = (b - a) / np.linalg.norm(b - a)
    side = np.cross(way, (0, 1., 0)) if abs(way[1]) < .9 else np.array([1., 0, 0])
    side /= np.linalg.norm(side)
    other, long = np.cross(way, side), float(np.linalg.norm(b - a))
    turns, up = np.linspace(0, 2 * np.pi, 9), ((.3, .9), (.36, 1.), (.62, .8), (.9, .3), (.93, .12))
    for tint, pick in zip(tints, ((0, 1, 4, 5), (2, 3, 6, 7))):
        for k in pick:
            net = [[a + way * long * s + (side * np.cos(t + 2 * s) + other * np.sin(t + 2 * s)) * r * f * (1 + .16 * (j % 2)) for j, t in enumerate(turns[k:k + 2])] for s, f in up]
            m.grid("canvas", np.array(net), None, None, tint=tint)
    rod(m, "varnish", a, b, .014, 5, tint="#d9c9a6")


def queue_rope(m, a, b, sag=.28, tint="#7a2230"):
    """A red rope between two brass posts that keeps nobody out. 420 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    for p in (a, b):
        lathe(m, "brass", [(.16, 0), (.16, .02), (.05, .05), (.022, .09), (.022, .9), (.04, .92), (.04, .95), (.03, .97), (.035, 1.01), (0, 1.03)], *p, 10, tint="gold")
    u = np.linspace(0, 1, 9)
    line = a + (b - a) * u[:, None] + np.stack([0 * u, 0 * u, .88 - sag * 4 * u * (1 - u)], -1)
    tube(m, "rope", line, .022, 6, tint=tint)

"""Small things the streets and yards of Isla Rosa share: crooked poles, lashings, washing of every size, rugs over a bar, pots, tubs, sacks, painted words."""
import math

import numpy as np

from parts import cloth
from parts.cloth_moulds import sewn
from parts.fittings import hang, hoop, rope
from shop.colour import shade
from shop.letters import flat, lay, moved, size_of
from shop.mesh import net_normals
from shop.solids import beam, box, lathe, rod, tube

SOOT, TIN_PAINT = "#2a2724", "#c9cbc8"


# wood -----------------------------------------------------------------------------------------------------------

def pole(m, a, b, r=.045, crook=.05, tint="tan", stuff="bare", seg=7, knots=2, taper=.75):
    """A pole as it was cut: never straight, thinner at its top, the stubs of its branches still on it. 90 triangles, and 20 a stub."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t, (p, q) = np.linspace(0, 1, 5), m.dice.uniform(0, 6, 2)
    off = np.stack([np.sin(t * 4.2 + p) - np.sin(p) * (1 - t) - np.sin(4.2 + p) * t, np.sin(t * 3.4 + q) - np.sin(q) * (1 - t) - np.sin(3.4 + q) * t, 0 * t], -1)
    line = a + (b - a) * t[:, None] + off * crook
    thick = r * (1 + (taper - 1) * t) * m.dice.uniform(.93, 1.07, 5)
    tube(m, stuff, line, tuple(thick), seg, tint=tint, vary=.1)
    for _ in range(knots):
        k, way = int(m.dice.integers(1, 4)), m.rnd(0, 6.28)
        out = np.array([math.cos(way), math.sin(way), .9])
        rod(m, stuff, line[k] + out * r * .3, line[k] + out * r * m.rnd(1.6, 2.6), r * .38, 5, tint=shade(tint, .8), vary=.1)
    return line


def lashing(m, at, r=.055, turns=4, tint="sand", up=(0, 0, 1)):
    """Cord wound round a joint. 42 triangles a turn."""
    at, up = np.asarray(at, float), np.asarray(up, float)
    for k in range(turns):
        hoop(m, at + up * (k - turns / 2) * .014, up + m.dice.uniform(-.16, .16, 3), r * m.rnd(.97, 1.05), .006, "rope", 6, tint)


# cloth ----------------------------------------------------------------------------------------------------------

def washing(m, a, b, sag, pieces, edge=.15, slip=.03, pegs=("sand", "sand", "sky", "red", "yellow", "white")):
    """A line from a to b with exactly these pieces on it, the same room between them. Each is (kind, pattern, paint) and, if wanted, its size and a dict
    for cloth.garment. Give a kind of your own as a function of m."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, way = float(np.linalg.norm(b - a)), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    tube(m, "plastic", hang(a, b, sag, 14), .004, 4, end="none", tint="white")
    wide = np.array([(.3 if callable(k[0]) else cloth.WIDE[k[0]]) * (k[3] if len(k) > 3 else 1) for k in pieces])
    free = (long - 2 * edge - wide.sum()) / max(1, len(pieces) - 1)
    for x, piece in zip(edge + np.cumsum(wide) - wide / 2 + free * np.arange(len(pieces)), pieces):
        kind, what, tint, size, more = (*piece, *(1., {})[len(piece) - 3:])
        x += m.rnd(-slip, slip)
        t = x / long
        slope = (b[2] - a[2] - 4 * sag * (1 - 2 * t)) / long
        with m.at(*(a + (b - a) * t - (0, 0, 4 * sag * t * (1 - t))), turn=way, lean=-math.degrees(math.atan(slope)), size=size):
            spots = kind(m) if callable(kind) else cloth.garment(m, kind, what, tint, **more)
            for peg in spots:
                with m.at(peg, 0, 0, turn=m.rnd(-12, 12), lean=m.rnd(-10, 10), size=1 / size):
                    beam(m, "plastic", (0, 0, -.045), (0, 0, .03), .011, .02, up=(0, 1, 0), bevel=0, tint=m.pick(pegs))


def numbered(number, tint="pink", ink="navy", take=None, high=.25):
    """A football shirt with its number on both sides, for washing() and for a stall. 300 triangles."""
    def draw(m):
        how = int(m.dice.integers(3)) if take is None else take
        pegs = cloth.garment(m, "shirt", "tee", tint, how)
        net = [[(-.3, z), (.3, z)] for z in np.arange(-.44, -.2, .06)] + [[(x, -.5), (x, -.18)] for x in np.arange(-.15, .2, .06)]          # to follow the folds
        for turn in (0, 180):
            with m.at(turn=turn):
                flat(m, "paint", [(ink, moved(lay(number, "block", high, fine=.06), 0, -.34))], cuts=net, over=_skin(how, turn))
        return pegs
    return draw


def _skin(how, turn):
    """Lays flat letters on the side of a hanging shirt that looks to -y once it is turned: each corner a hair off the cloth that is outermost there."""
    p, quads = sewn("shirt", how)[:2]
    p = p * ((-1, -1, 1) if turn else 1)
    tri = p[np.concatenate([quads[:, (0, 1, 2)], quads[:, (0, 2, 3)]])]
    (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = (tri[:, k].T for k in range(3))
    area = (x1 - x0) * (z2 - z0) - (x2 - x0) * (z1 - z0)
    keep = np.abs(area) > 1e-9

    def over(q):
        x, z = q[:, :1], q[:, 1:]
        with np.errstate(divide="ignore", invalid="ignore"):
            b, c = ((x - x0) * (z2 - z0) - (x2 - x0) * (z - z0)) / area, ((x1 - x0) * (z - z0) - (x - x0) * (z1 - z0)) / area
            y = np.where(keep & (b > -.01) & (c > -.01) & (b + c < 1.01), y0 + b * (y1 - y0) + c * (y2 - y0), 9.)
        return np.stack([q[:, 0], np.where(y.min(1) < 9, y.min(1), 0) - .0045, q[:, 1]], -1), np.repeat([[0., -1, 0]], len(q), 0)
    return over


def rug_over(m, x, y, z, w=1.3, front=1.1, back=.9, r=.03, what="ragrug", tint=None, **look):
    """A rug or a carpet over a bar along x. Heavy, so it hangs almost flat. 200 triangles."""
    p = cloth.over(m, w, front, back, r, 5, 9, .02)[::-1]
    with m.at(x, y, z):
        if what == "kilim":                                         # the picture is a quarter of it, mirrored both ways
            s, t = np.meshgrid(np.linspace(-1, 1, p.shape[1]), np.linspace(1, -1, p.shape[0]))
            cloth.lay(m, p, cloth._quads(*p.shape[:2]), np.stack([np.abs(s), np.abs(t)], -1), what, tint, fold=.05)
        else:
            cloth.sheet(m, p, what, tint, fold=.06, **look)


def socks(tint, second="white"):
    """A pair of football socks on one peg."""
    def draw(m):
        for s in (-1, 1):
            x = s * .06
            line = [(x, .01 * s, .0), (x + .004, .01 * s, -.2), (x - .006, .012 * s, -.36), (x + .035, .02 * s, -.44), (x + .1, .02 * s, -.47)]
            tube(m, "canvas", line, (.036, .04, .034, .036, .026), 6, tint=tint, vary=.08)
            tube(m, "canvas", [(x, .01 * s, .006), (x + .002, .01 * s, -.05)], .043, 6, tint=second)
        return (-.06, .06)
    return draw


# vessels --------------------------------------------------------------------------------------------------------

def pot(m, x, y, z, r=.2, h=.2, tint=TIN_PAINT, soot=.5, lid=False, ears=True, full=None, seg=12, stuff="steel", turn=0.):
    """A cooking pot of beaten aluminium, black from below. 110 to 170 triangles. full is the paint of what is in it."""
    low = shade(tint, 1 - .8 * soot if soot < .7 else .09)
    with m.at(x, y, z, turn=turn):
        lathe(m, stuff, [(0, 0), (r * .86, 0), (r * .97, h * .16), (r, h * .3)], seg=seg, limit=50, tint=SOOT if soot > .7 else low)
        lathe(m, stuff, [(r, h * .3), (r, h), (r * 1.05, h + .004), (r * 1.05, h + .012), (r * .96, h + .012)], seg=seg, limit=40, tint=tint if soot < .7 else low)
        if lid:
            lathe(m, stuff, [(r * 1.03, h + .012), (r * .9, h + .03), (r * .25, h + .055), (.018, h + .06), (.026, h + .085), (0, h + .09)], seg=seg, limit=40, tint=shade(tint, 1.05))
        else:
            lathe(m, stuff, [(r * .96, h + .012), (r * .95, h * .7)], seg=seg, tint=shade(tint, .6))
            lathe(m, "smooth" if full else stuff, [(r * .955, h * .74), (0, h * .76)], seg=seg, limit=70, tint=full or SOOT)
        for s in (-1, 1) if ears else ():
            tube(m, stuff, [(s * r * .98, -.05, h * .8), (s * (r + .045), -.035, h * .84), (s * (r + .045), .035, h * .84), (s * r * .98, .05, h * .8)], .007, 4, end="none", tint=shade(tint, .8))


def ladle(m, x, y, z, turn=0., long=.42, lean=35., tint="silver"):
    """A ladle leaning in a pot. 50 triangles."""
    with m.at(x, y, z, turn=turn, lean=lean):
        rod(m, "steel", (0, 0, 0), (0, 0, long), .007, 4, tint=tint)
        lathe(m, "tin", [(0, -.04), (.035, -.02), (.045, .01)], seg=7, limit=70, tint=tint)


def tub(m, x, y, z=0., r=.34, h=.26, tint=None, stuff="zinc", suds=True, seg=14):
    """A wash tub: a rolled rim, two handles, and suds on grey water. 190 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 90)):
        lathe(m, stuff, [(0, .012), (r * .78, .012), (r * .79, 0), (r * .82, .02), (r * .98, h - .01), (r * 1.03, h), (r * 1.03, h + .016), (r * .97, h + .014), (r * .9, h * .6), (r * .9, h * .5)], seg=seg, limit=40, tint=tint)
        lathe(m, "smooth", [(r * .96, h * .74), (0, h * .74)], seg=seg, limit=70, tint="#a9b7ba")
        for k in range(9 if suds else 0):
            a, far, size = k * 2.4, r * .25 * math.sqrt(k), m.rnd(.05, .1)
            lathe(m, "foam", [(size, 0), (size * .8, size * .45), (0, size * .62)], far * math.cos(a), far * math.sin(a), h * .73, 6, limit=80, tint="clean")
        for s in (-1, 1):
            tube(m, "iron", [(s * r * .96, -.07, h * .78), (s * (r * .98 + .05), -.05, h * .86), (s * (r * .98 + .05), .05, h * .86), (s * r * .96, .07, h * .78)], .007, 4, end="none", tint="grey")


def basin(m, x, y, z, r=.2, h=.09, tint="red", full=None, tip=0., turn=0., seg=12, stuff="plastic"):
    """A bowl of plastic or enamel. 100 triangles."""
    with m.at(x, y, z, turn=turn, tip=tip):
        lathe(m, stuff, [(0, .006), (r * .62, .006), (r * .64, 0), (r * .96, h * .92), (r * 1.04, h * .96), (r * 1.03, h), (r * .95, h), (r * .6, .014), (0, .014)], seg=seg, limit=50, tint=tint)
        if full:
            lathe(m, "smooth", [(r * .88, h * .8), (0, h * .86)], seg=seg, limit=70, tint=full)


def sack(m, x, y, z=0., w=.42, h=.62, tint="#b9a27a", spill=None, turn=0., what="burlap"):
    """A sack standing up, its neck rolled open or tied. 150 triangles. spill: the paint of what is in it, lying to the brim."""
    a, t = np.linspace(0, 2 * math.pi, 10), np.array([0, .04, .3, .62, .86, .97, 1.03])
    wide = np.array([.8, .98, 1.06, 1., .88, .86, .94]) if spill else np.array([.8, .98, 1.06, .98, .7, .28, .36])
    lump = 1 + .05 * np.sin(a * 3 + m.rnd(0, 6)) * np.ones((7, 1)) + .03 * np.sin(t[:, None] * 9 + a * 2)
    lump[:, -1] = lump[:, 0]
    p = np.stack([np.cos(a) * wide[:, None] * w / 2 * lump, np.sin(a) * wide[:, None] * w * .42 * lump, t[:, None] * h * np.ones(10)], -1)
    with m.at(x, y, z, turn=turn, lean=m.rnd(-4, 4)):
        cloth.lay(m, p[::-1], cloth._quads(7, 10), np.stack([np.ones((7, 1)) * a * w / 2 / .4, t[::-1, None] * h / .4 * np.ones(10)], -1), what, tint, fold=.08, stuff=cloth.SACK)
        if spill:
            lathe(m, "foam", [(w * .4, h * .93), (w * .22, h * 1.03), (0, h * 1.08)], seg=9, limit=70, tint=spill)
        else:
            lashing(m, (0, 0, h * .97), w * .15, 2)


def crumple(m, x, y, z, r=.2, h=.12, tint="white", what="plain", second=None):
    """Cloth thrown down in a heap, its skirt tucked under. 110 triangles."""
    a, t = np.linspace(0, 2 * math.pi, 12), np.array([1., .96, .74, .46, .2, 0])[:, None]
    p = m.dice.uniform(0, 6, 3)
    ridge = np.sin(a * 3 + p[0] + t * 5) * .5 + np.sin(a * 5 + p[1] - t * 7) * .5
    ridge[:, -1] = ridge[:, 0]
    far = r * t * (1 + .1 * ridge)
    high = h * np.array([-.2, .35, .8, .95, 1.02, 1.])[:, None] + h * .3 * ridge * np.sin(t * math.pi)
    cloth.sheet(m, np.stack([x + far * np.cos(a), y + far * np.sin(a) * .9, z + high * np.ones(12)], -1)[::-1], what, tint, second, fold=.3)


def pegbasket(m, x, y, r=.27, h=.3, pile=("white", "haint", "pink"), turn=0.):
    """A wicker basket with damp washing heaped in it."""
    with m.at(x, y, 0, turn=turn):
        lathe(m, "wicker", [(r * .74, 0), (r * .95, h * .6), (r, h), (r * 1.05, h + .015), (r * .92, h + .01), (r * .84, h * .5), (0, h * .5)], seg=11, limit=60, tint="sand")
        for k, paint in enumerate(pile):
            crumple(m, .09 * math.cos(k * 2.1) * (k > 0), .07 * math.sin(k * 2.1), h * .84 + .03 * k, r * (.84 - .2 * (k > 0)), .11, paint)


# words ----------------------------------------------------------------------------------------------------------

def words(m, text, x, z, w, high, ink="navy", font="marker", y=-.004, stuff="paint", turn=0., fine=.045, fade=1.):
    """One line of writing no wider than w and no higher than high, its middle at x, z on a wall's face at y."""
    flat(m, stuff, [(ink, moved(lay(text, font, fit=(w, high), fine=fine), x, z, turn))], y, fade=fade)


def placard(m, x, z, w, h, rows, tint="#f4ead2", lean=0., y=0., stuff="paint", thick=.012):
    """A piece of board with lines of paint on it, in a wall's frame, seen from both sides. rows: (words, how high, paint, font) from the top down."""
    with m.at(x, y, z, lean=lean):
        box(m, stuff, (-w / 2, 0, -h / 2), (w / 2, thick, h / 2), bevel=.002, tint=tint)
        at = h / 2 - .1 * h
        for text, high, paint, font in rows:
            word = lay(text, font, high, fine=.045)
            word = moved(word, size=min(1., (w - .05) / size_of(word)[0]))
            tall = size_of(word)[1]
            flat(m, "paint", [(paint, moved(word, 0, at - tall / 2, m.rnd(-1.5, 1.5)))], -.0035)
            at -= tall + .035 + .1 * high


def guy(m, a, b, sag=.05, r=.006, tint="sand", peg=True):
    """A rope from a pole's head down to a stake in the ground."""
    rope(m, hang(np.asarray(a, float), np.asarray(b, float), sag, 5), r, 3, tint)
    if peg:
        x, y, z = b
        rod(m, "bare", (x, y, z - .25), (x + (x - a[0]) * .05, y + (y - a[1]) * .05, z + .09), .02, 5, tint="tan")


def awned(m, stuff, p, tint, under=None, thick=.004, **look):
    """A net of canvas seen from above and from below, cut into the same triangles on both sides so that neither shows through the other. Outside is the side of
    Model.grid: where the columns run left to right while the rows run up."""
    p = np.asarray(p, float)
    rows, cols = p.shape[:2]
    a = (np.arange(rows - 1)[:, None] * cols + np.arange(cols - 1)).ravel()
    q = p.reshape(-1, 3)
    split = np.linalg.norm(q[a] - q[a + cols + 1], axis=1) <= np.linalg.norm(q[a + 1] - q[a + cols], axis=1) + 1e-6
    one, two = np.stack([a, a + 1, a + cols + 1, a, a + cols + 1, a + cols], -1), np.stack([a, a + 1, a + cols, a + 1, a + cols + 1, a + cols], -1)
    faces = np.where(split[:, None], one, two).reshape(-1, 3)
    n = net_normals(p).reshape(-1, 3)
    at = np.stack(np.meshgrid(np.append(0, np.cumsum(np.linalg.norm(np.diff(p[0], axis=0), axis=1))), np.append(0, np.cumsum(np.linalg.norm(np.diff(p[:, 0], axis=0), axis=1)))), -1).reshape(-1, 2)
    m.put(stuff, q, faces, n, at, tint=tint, **look), m.put(stuff, q - n * thick, faces[:, ::-1], -n, at, tint=under or shade(tint, .72), **look)

"""What two people took with them when they moved aboard Doña Paciencia: a kettle, enamel mugs on hooks, a clock and a barometer of brass, a crocheted blanket, charts, photographs,
books behind rails, the cat's basket, and a curtain for every window. Whatever hangs is drawn in a wall's frame, the room at -y."""
import numpy as np

from parts.glasswalls import bars
from shop.solids import beam, box, lathe, rod, tube

from . import owned_rooms as own
from .yachts_slow_plan import BRASS, LINEN, PANEL, WOOD

INK, PAPER, ENAMEL = "#23262a", "#ece5cc", ("#f0ede2", "#3f6f9a", "#c9503e", "#4f7f63", "#e3b24a")
YARN = ("#c9503e", "#e3b24a", "#3f6f9a", "#4f7f63", "#b9647a", "#d98a4a")


# the galley ---------------------------------------------------------------------------------------------------

def kettle(m, x, y, z, tint=ENAMEL[1], turn=0.):
    """An enamel kettle with a chipped spout and a wooden grip."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "gloss", [(0, 0), (.085, 0), (.1, .025), (.092, .08), (.055, .125), (.05, .13), (.045, .14), (.014, .148), (.016, .165), (0, .17)], seg=14, limit=60, tint=tint)
        tube(m, "gloss", [(.08, 0, .04), (.12, 0, .07), (.145, 0, .125), (.165, 0, .135)], [.022, .017, .012, .011], 7, tint=tint)
        tube(m, "chrome", [(-.065, 0, .11), (-.075, 0, .19), (-.04, 0, .225), (.04, 0, .225), (.075, 0, .19), (.065, 0, .11)], .005, 4, end="none", tint="silver")
        rod(m, "gloss", (-.035, 0, .226), (.035, 0, .226), .011, 6, tint=WOOD)


def mug(m, x, y, z, tint=ENAMEL[0], turn=0., full=None):
    """An enamel mug with a dark rim; full is the paint of what is in it."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "gloss", [(0, 0), (.038, 0), (.04, .078)], seg=10, limit=50, tint=tint), lathe(m, "gloss", [(.041, .078), (.041, .084), (.036, .084), (.035, .05), (0, .05)], seg=10, limit=50, tint=INK if not full else full)
        tube(m, "gloss", [(.038, 0, .066), (.064, 0, .062), (.064, 0, .026), (.038, 0, .016)], .005, 4, end="none", tint=tint)


def hooks(m, x0, x1, z, n=5, out=.07):
    """A brass rail with mugs hung from it by their handles."""
    rod(m, "brass", (x0, -out, z), (x1, -out, z), .008, 6, tint=BRASS)
    for x in (x0 + .01, x1 - .01):
        rod(m, "brass", (x, -out, z), (x, 0, z), .007, 5, tint=BRASS)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + .5) / n
        tube(m, "brass", [(x, -out, z), (x, -out - .012, z - .02), (x, -out, z - .035)], .003, 3, end="none", tint=BRASS)
        with m.at(x, -out, z - .083, turn=90 + 12 * (k % 3 - 1), lean=90):
            mug(m, -.05, 0, -.04, ENAMEL[k % 5])


# on the walls -------------------------------------------------------------------------------------------------

def dial(m, x, z, r=.1, hands=((-40, .55), (60, .8)), glass=False):
    """A round instrument in a brass case on a wooden back: a clock with two hands, or a barometer with one and a mark."""
    with m.facing((x, 0, z), (1, 0, 0), (0, 0, 1)):
        lathe(m, "gloss", [(r * 1.35, 0), (r * 1.35, .014), (r * 1.25, .022), (0, .022)], seg=20, limit=50, tint="#5b341d")
        lathe(m, "brass", [(r * 1.1, .02), (r * 1.1, .05), (r, .062), (r * .9, .05)], seg=18, limit=50, tint=BRASS)
        lathe(m, "gloss", [(r * .93, .05), (0, .05)], seg=18, tint=PAPER)
        for k in range(12):
            a, far = np.radians(30 * k), .74 if k % 3 else .66
            c, s = np.sin(a), np.cos(a)
            beam(m, "smooth", (r * far * c, r * far * s, .052), (r * .85 * c, r * .85 * s, .052), r * .06, .002, bevel=0, tint=INK)
        for turn, long in hands:
            a = np.radians(turn)
            beam(m, "smooth", (0, 0, .0555), (r * long * np.sin(a), r * long * np.cos(a), .0555), r * .07, .003, bevel=0, tint="#a5402c" if glass and long < .6 else INK)
        lathe(m, "brass", [(r * .08, .05), (r * .07, .06), (0, .062)], seg=8, tint=BRASS)


def pair(m, w, h):
    """An old photograph: the two of them on the quay, arm in arm, she in white."""
    own.band(m, w, -h / 2, h / 2, "#cbb893"), own.band(m, w, -h / 2, -.16 * h, "#9d8a69", -.0205), own.band(m, w, -.16 * h, -.06 * h, "#b5a27d", -.0205)
    for s, coat in ((-1, "#4d4335"), (1, "#eadfc6")):
        x = s * .105 * h
        own.flat(m, [(x - .1 * h, -.42 * h), (x + .1 * h, -.42 * h), (x + .075 * h, .1 * h), (x - .075 * h, .1 * h)], coat, -.021 - .0005 * (s > 0))
        own.disc(m, x, .18 * h, .06 * h, "#d9c19a", -.022), own.disc(m, x, .225 * h, .058 * h, "#3c3226", -.0225, squash=.55)


def boat(m, w, h):
    """Herself on the day they bought her, in black and white."""
    own.band(m, w, -h / 2, h / 2, "#c9c7bf"), own.band(m, w, -h / 2, -.14 * h, "#8f908c", -.0205, .015 * h, 3)
    own.flat(m, np.array([(-.36, -.03), (-.33, -.2), (.3, -.2), (.4, .05)]) * h, "#4a4d4c", -.021), own.flat(m, np.array([(-.2, -.03), (.16, 0), (.15, .09), (-.2, .08)]) * h, "#eeece4", -.0213)
    own.flat(m, np.array([(-.02, .085), (.12, .09), (.13, .17), (-.02, .17)]) * h, "#77756e", -.0216), own.flat(m, np.array([(-.3, .12), (-.1, .09), (-.1, .42)]) * h, "#6d625a", -.0216)


def house(m, w, h):
    """The house they sold."""
    own.band(m, w, -h / 2, h / 2, "#b9cfd0"), own.band(m, w, -h / 2, -.2 * h, "#8aa06a", -.0205)
    own.flat(m, np.array([(-.25, -.24), (.25, -.24), (.25, .05), (-.25, .05)]) * h, "#e9cf9a", -.021), own.flat(m, np.array([(-.31, .04), (.31, .04), (.12, .24), (-.12, .24)]) * h, "#a5543c", -.0213)
    for x in (-.16, .16):
        own.flat(m, (np.array([(-.045, -.12), (.045, -.12), (.045, 0), (-.045, 0)]) + (x, 0)) * h, "#3f5f5c", -.0216)
    own.flat(m, np.array([(-.04, -.24), (.04, -.24), (.04, -.04), (-.04, -.04)]) * h, "#7a4a2c", -.0216)


def gallery(m, spots):
    """Framed photographs: (x, z, wide, high, which)."""
    for x, z, w, h, draw in spots:
        own.framed(m, x, z, w, h, draw, "gloss", "#6b4022", "#efe9d8", .018, -.004, .025)


def curtain(m, x0, x1, z0, z1, out=.06, tie=.45, tint=LINEN, folds=5, hem=None):
    """A curtain hung from x0 to x1 and gathered by a band at the share tie of its height; 100 triangles. hem: a stripe along its foot."""
    u, v = np.meshgrid(np.linspace(0, 1, folds * 2 + 1), np.array([0, .1, tie * .6, tie, tie + .18, .8, 1.]))
    slim = np.interp(v, (0, tie * .6, tie, tie + .18, 1), (.8, .62, .4, .66, 1))
    y = -out - .018 * np.where(np.arange(folds * 2 + 1) % 2, 1, -1) * (1.2 - .5 * (slim < .5))
    p = np.stack([x0 + (x1 - x0) * u * slim, y, z0 + (z1 - z0) * v], -1)
    m.grid("canvas", p, tint=tint)
    if hem:
        m.grid("canvas", p[:2] - (0, .003, 0), tint=hem)
    a, b = x0 - .004, x0 + (x1 - x0) * .41
    bars(m, "canvas", [(a, z0 + (z1 - z0) * (tie - .025), b, z0 + (z1 - z0) * (tie + .025))], -out - .042, -out + .035, tint=hem or BRASS)


def oilskin(m, x, y, z, tint="#dba92c", dark="#a87c1a"):
    """A long oilskin hung by its loop from a peg at x, y, z: the shoulders slump, folds run down from them, the sleeves hang straight. 600 triangles."""
    a = np.linspace(-np.pi, np.pi, 25)
    rows = np.array([(-1.08, .2, .085, 1.), (-.8, .185, .08, .9), (-.5, .165, .075, .7), (-.28, .155, .072, .45), (-.15, .14, .065, .2), (-.08, .1, .05, .05), (-.03, .055, .035, 0), (-.005, .05, .034, 0)])
    drop, wide, deep, fold = (rows[:, k][:, None] for k in range(4))
    grow = 1 + fold * (.16 * np.sin(5 * a + .7) + .1 * np.sin(8 * a + 2.1))
    with m.at(x, y, z):
        skin = np.stack([wide * grow * np.cos(a) + .012 * fold, np.minimum(deep * grow * np.sin(a) - .005, -y - .012), drop * np.ones(25)], -1)
        m.grid("canvas", skin, tint=tint, vary=.03)
        front = skin[:-2, 11:13] - (0, .004, 0)                   # the flap over its clasps, and the clasps
        m.grid("canvas", front, tint=dark)
        for k in (2, 3, 4):
            c = front[k].mean(0)
            box(m, "brass", c - (.016, .008, .007), c + (.016, 0, .007), 0, hide="f", tint=BRASS)
        for s in (-1, 1):
            arm = [(s * .1, -.005, -.1), (s * .155, -.01, -.16), (s * .185, -.02, -.34), (s * .195, -.03, -.62)]
            tube(m, "canvas", arm, [.045, .056, .056, .062], 8, tint=tint), tube(m, "canvas", [(s * .1945, -.029, -.55), (s * .1955, -.0305, -.625)], .066, 8, tint=dark)
        tube(m, "canvas", [(.05 * np.cos(v), .036 * np.sin(v) - .004, -.03 - .012 * np.sin(v)) for v in a[::2]], .016, 5, end="none", tint=dark)          # its collar


# on tables and seats ------------------------------------------------------------------------------------------

def crochet(m, x0, x1, path, size=.15):
    """A blanket of crocheted squares laid over a settee, in its frame: path is how it falls, (y, z) from the front edge to over the back."""
    q = np.asarray(path, float)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    across, along = max(1, round((x1 - x0) / size)), max(1, round(run[-1] / size))
    at = lambda d: np.array([np.interp(d, run, q[:, k]) for k in (0, 1)])
    piles = {}
    for i in range(across):
        for j in range(along):
            a, b, lo, hi = x0 + (x1 - x0) * i / across, x0 + (x1 - x0) * (i + 1) / across, run[-1] * j / along, run[-1] * (j + 1) / along
            for inset, lift, paint in ((0, 0, "#3b3330"), (.1, .002, YARN[(i * 2 + j * 3) % 6]), (.27, .004, "#efe6cf"), (.38, .006, YARN[(i + j * 2 + 3) % 6])):
                e, f = (b - a) * inset, (hi - lo) * inset
                (y0, z0), (y1, z1) = at(lo + f), at(hi - f)
                n = np.array([z0 - z1, y1 - y0]) / max(np.hypot(z1 - z0, y1 - y0), 1e-6) * lift
                piles.setdefault(paint, []).append([(a + e, y0 + n[0], z0 + n[1]), (b - e, y0 + n[0], z0 + n[1]), (b - e, y1 + n[0], z1 + n[1]), (a + e, y1 + n[0], z1 + n[1])])
    for paint, faces in piles.items():
        m.quads("canvas", faces, tint=paint)


def chart(m, x, y, z, turn=0., wide=.78, deep=.54, tools=True):
    """A paper chart with two islands, a pencilled course and the dividers left on it."""
    with m.at(x, y, z, turn=turn):
        box(m, "smooth", (-wide / 2, -deep / 2, 0), (wide / 2, deep / 2, .003), 0, hide="b", tint="#dfe8e0")
        m.quads("smooth", [[(a * wide, b * deep, .0045) for a, b in ((-.47, -.45), (.47, -.45), (.47, -.437), (-.47, -.437))], [(a * wide, b * deep, .0045) for a, b in ((-.47, .437), (.47, .437), (.47, .45), (-.47, .45))]], tint="#6f7f86")
        for cx, cy, r, squash, seed in ((-.2, .1, .15, .6, 1.), (.22, -.14, .11, .8, 2.3)):
            t = np.linspace(0, 2 * np.pi, 13)[:-1]
            for grow, high, paint in ((1.5, .0045, "#b9d6d8"), (1., .006, "#dcc78f")):
                far = r * grow * (1 + .22 * np.sin(3 * t + seed) + .12 * np.sin(5 * t))
                p = np.column_stack([cx * wide + far * np.cos(t), cy * deep + far * squash * np.sin(t), np.full(12, high)])
                m.put("smooth", p, [(0, i, i + 1) for i in range(1, 11)], np.tile((0., 0, 1), (12, 1)), p[:, :2], tint=paint)
        course = np.array([(-.42, -.3), (-.1, -.28), (.05, .12), (.4, .3)]) * (wide, deep)
        for a, b in zip(course, course[1:]):
            beam(m, "smooth", (*a, .0078), (*b, .0078), .0035, .001, bevel=0, tint="#a5402c")
        if tools:
            for s in (-1, 1):
                rod(m, "brass", (.05, .12, .012), (.05 + .045 * s, -.02, .008), .0035, 4, tint=BRASS)
            box(m, "gloss", (-.32, -.2, .004), (.06, -.17, .012), 0, hide="b", tint="#c99a58")


def rolled(m, x, y, z, long=.7, n=5):
    """Charts rolled up and laid side by side, along x."""
    for k in range(n):
        rod(m, "smooth", (x - long / 2 + .02 * (k % 2), y + .062 * (k - (n - 1) / 2), z), (x + long / 2 - .015 * (k % 3), y + .062 * (k - (n - 1) / 2), z), .028, 8, tint=("#ece5cc", "#dfe8e0", "#e3d8b6")[k % 3])


def spectacles(m, x, y, z, turn=0.):
    with m.at(x, y, z + .006, turn=turn):
        t = np.linspace(0, 2 * np.pi, 10)
        for s in (-1, 1):
            tube(m, "brass", np.column_stack([s * .032 + .025 * np.cos(t), .02 * np.sin(t), 0 * t]), .002, 3, end="none", tint=BRASS), rod(m, "brass", (s * .057, 0, .001), (s * .05, .11, .001), .002, 3, tint=BRASS)
        rod(m, "brass", (-.008, .004, 0), (.008, .004, 0), .002, 3, tint=BRASS)


def basket(m, x, y, z, r=.27):
    """The cat's basket, its cushion pressed flat on one side."""
    t = np.linspace(0, 2 * np.pi, 17)
    for k, (grow, high) in enumerate(((.9, .03), (.97, .08), (1., .125))):
        low = high - .05 * np.clip(np.cos(t + 2.2), .6, 1) * (k == 2)
        tube(m, "wicker", np.column_stack([x + r * grow * np.cos(t), y + r * grow * np.sin(t), z + low]), .03, 6, end="none", tint="#c9a06a")
    lathe(m, "canvas", [(r * .92, .02), (r * .85, .07), (r * .5, .085), (0, .06)], x, y, z, 14, limit=70, tint="#b9574a")


def shelves(m, x0, x1, z, rows=2, high=.84, deep=.27):
    """A low case of books, a brass rail before each row so that they stay where they are at sea."""
    for k, v in enumerate(own.bookcase(m, x0, x1, z, z + high, deep, rows, tint=PANEL)):
        cut = x1 - .05 - (.35 if k else 0)
        own.books(m, x0 + .04, cut, -.05, v, high / rows - .07)
        rod(m, "brass", (x0 + .02, -deep + .012, v + .1), (x1 - .02, -deep + .012, v + .1), .006, 5, tint=BRASS)
        if k:
            own.vase(m, x1 - .2, -.13, v, .22, .07, "#4f8a8a")


def binoculars(m, x, y, z, turn=0.):
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            lathe(m, "rubber", [(0, 0), (.028, 0), (.03, .06), (.02, .09), (.018, .15), (0, .15)], s * .035, 0, 0, 9, tint=INK)
        box(m, "rubber", (-.03, -.012, .05), (.03, .012, .11), 0, tint=INK)


def wireless(m, x, y, z, turn=0., wide=.34):
    """An old valve radio: a wooden case, a cloth front, a dial that glows."""
    with m.at(x, y, z, turn=turn):
        box(m, "gloss", (-wide / 2, -.09, 0), (wide / 2, .09, .21), .02, hide="b", tint="#7a4526")
        m.quads("canvas", [[(-wide * .44, -.0915, .03), (wide * .08, -.0915, .03), (wide * .08, -.0915, .18), (-wide * .44, -.0915, .18)]], tint="#c9b283")
        m.quads("led", [[(wide * .14, -.0915, .11), (wide * .44, -.0915, .11), (wide * .44, -.0915, .17), (wide * .14, -.0915, .17)]], tint="#e8b45a")
        for s in (.2, .38):
            with m.facing((wide * s, -.09, .06), (1, 0, 0), (0, 0, 1)):
                lathe(m, "plastic", [(.02, 0), (.018, .02), (0, .022)], seg=9, tint="#efe3c4")

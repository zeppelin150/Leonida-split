"""The saloon of Force Majeure: two sofas that face one another over marble, a bar lit from behind, a table for ten on the far side of it, and on walls and pedestals what paid for it all.

One walks in through the glass doors aft, between x = -.62 and .62, past either side of the table to the bar at y = -8.5, round it, and along the dining table to two shut doors.
"""
import numpy as np

from parts import cloth, marine, resort, rooms as glimpses
from shop import letters
from shop.outline import rounded
from shop.solids import box, lathe, plate, rod, tube

from . import owned_rooms as own, owned_things as made
from . import yachts_form as form
from . import yachts_inside as inside
from . import yachts_mega_things as hers
from . import yachts_mega_trophies as won
from .yachts_mega_plan import AFT, CARPET, CEIL, CREAM, F, GLOW, GOLD, HOUSE, MAIN, NAVY, PAD, RED, WALL, WALNUT

INK, MARBLE, SCREEN = "#1f1d1c", "#e9e4da", -7.4                 # the wall between lounge and dining room stands at SCREEN


def saloon(m):
    floor = MAIN.inner(F, -.05, WALL + .06)
    q = np.column_stack([floor[:, 0], np.maximum(floor[:, 1], AFT + .06)])
    inside.level(m, "marble", np.column_stack([q[:, 0], np.minimum(q[:, 1], -13.0)]), F, tint=MARBLE)
    inside.level(m, "canvas", np.column_stack([q[:, 0], np.maximum(q[:, 1], -13.0)]), F, tint=CARPET)
    box(m, "brass", (-3.6, -13.015, F - .005), (3.6, -12.985, F + .004), 0, hide="b", tint=GOLD)
    overhead(m), drapes(m), lounge(m), bar(m), dining(m), ends(m)
    for x, y, turn, case in ((3.22, -12.55, -90, won.spill), (-3.22, -12.55, 90, won.toaster), (3.22, -9.7, -90, won.lift), (-3.22, -9.7, 90, won.crane), (3.2, -6.55, -90, won.shrimp), (-3.2, -6.55, 90, won.floor_)):
        with m.at(x, y, F, turn=turn):
            case(m)


def overhead(m):
    """A pale ceiling with two panels hung under it; the light comes over their edges."""
    top = MAIN.inner(CEIL, -.03, WALL + .06)
    top = np.column_stack([top[:, 0], np.maximum(top[:, 1], AFT + .06)])
    inside.ceiling(m, top, CEIL, [(-2.6, -4.0, 0), (2.6, -4.0, 0), (0., -6.95, 1), (2.75, -7.6, 0), (-2.75, -7.6, 0), (0., -13.4, 1)], tint="white", stuff="gelcoat",
                   lines=[(s * 2.45, a, b) for s in (-1, 1) for a, b in ((-6.7, -1.3),)])
    for x in (-2.45, 2.45):                                      # behind the sofas the same bands are lamps, for the long walls and for whoever looks in from the water
        m.quads("lamp", [[(x - .05, -13.3, CEIL - .005), (x - .05, -8.5, CEIL - .005), (x + .05, -8.5, CEIL - .005), (x + .05, -13.3, CEIL - .005)]], tint="#ffe2b8")
    for x, y0, y1 in ((1.75, -12.75, -9.3), (1.5, -6.5, -1.5)):
        rim = [(-x, y0), (x, y0), (x, y1), (-x, y1)]
        marine.slab(m, "gelcoat", rim, CEIL - .03, .04, .01, tint="white")
        for a, b in zip(rim, rim[1:] + rim[:1]):
            _halo(m, np.array(a), np.array(b))


def _halo(m, a, b):
    """A strip of light on the ceiling just outside a panel's edge."""
    way = (b - a) / np.linalg.norm(b - a)
    out = np.array([way[1], -way[0]])
    p = [a + out * .015, b + out * .015, b + (out + way) * .15, a + (out - way) * .15]
    m.quads("led", [[(*v, CEIL - .005) for v in p]], tint=GLOW)


def drapes(m):
    """Linen gathered at both ends of every window."""
    for s in (-1, 1):
        for y in (-13.45, -8.3, -6.95, -1.4):
            x = HOUSE.half(y, 3.4) - .1 - .11
            with m.along((s * x, y - s), (s * x, y + s)), m.at(1., 0, F + .02):
                cloth.drape(m, .46, 2.13, 1.2, 0, 1, tint="#e4d8bf", plain=True)


# the lounge ---------------------------------------------------------------------------------------------------

def lounge(m):
    marine.slab(m, "canvas", rounded(3.5, 3.9, .06, 2, 0, -11.05), F + .022, .02, .01, tint=NAVY)
    for a, b in ((-1.66, -1.62), (1.62, 1.66)):
        box(m, "canvas", (a, -12.9, F + .0215), (b, -9.2, F + .0265), 0, hide="b", tint=GOLD)
    for y in (-12.9, -9.24):
        box(m, "canvas", (-1.62, y, F + .0215), (1.62, y + .04, F + .0265), 0, hide="b", tint=GOLD)
    for s in (-1, 1):
        sofa(m, s)
        with m.at(s * 1.78, -9.27, F):                           # a lamp on a low table at the end of each sofa
            lathe(m, "gloss", [(.24, 0), (.24, .02), (.04, .05), (.04, .44), (.25, .47), (.25, .5), (0, .5)], seg=16, limit=50, tint=WALNUT)
            lathe(m, "brass", [(.07, .5), (.07, .515), (.02, .54), (.045, .66), (.015, .78), (.012, .84)], seg=10, tint=GOLD)
            own.glass(m, 0, 0, .78, .15, .22)
    table(m)


def sofa(m, s):
    """Three metres of pale leather in a shell of walnut; whoever sits on it sees who sits on the other."""
    a, b = (-9.6, -12.5) if s > 0 else (-12.5, -9.6)
    form.settee(m, (s * 1.28, a), (s * 1.28, b), F, .86, CREAM, base=INK, back=.42, pillows=((.35, NAVY), (.82, PAD), (2.5, RED)))
    box(m, "gloss", (min(s * 2.1, s * 2.2), -12.66, F), (max(s * 2.1, s * 2.2), -9.44, F + .68), .02, hide="b", tint=WALNUT)
    for y in (-12.68, -9.58):
        box(m, "gloss", (min(s * 1.28, s * 2.12), y, F), (max(s * 1.28, s * 2.12), y + .16, F + .58), .03, hide="b", tint=WALNUT)
        box(m, "brass", (min(s * 1.262, s * 1.285), y + .02, F + .1), (max(s * 1.262, s * 1.285), y + .14, F + .5), 0, tint=GOLD)


def table(m):
    """Marble on two blocks of marble: champagne, a gavel, a cigar that is still warm, a book about himself."""
    top = F + .4
    for y in (-11.65, -10.45):
        box(m, "marble", (-.3, y - .16, F + .02), (.3, y + .16, F + .35), .01, hide="tb", tint="#3a4038")
    marine.slab(m, "marble", rounded(.86, 1.9, .05, 3, 0, -11.05), top, .05, .012, tint=MARBLE)
    resort.wine_cooler(m, -.1, -11.7, top, glasses=0), hers.glasses(m, [(.2, -11.5), (.27, -11.1), (-.26, -11.3)], top)
    with m.at(.05, -10.95, top, turn=12):                        # the book, his face on it left to the imagination
        box(m, "gloss", (-.13, -.17, 0), (.13, .17, .03), .003, hide="b", tint=RED), box(m, "smooth", (-.124, -.164, .006), (.134, .164, .024), 0, tint="white")
        with m.at(0, 0, .0305, tip=-90):
            letters.flat(m, "smooth", [(GOLD, letters.lay("NOT MY|FAULT", "roman", fit=(.19, .12), fine=.05))], -.0015)
    with m.at(-.1, -10.45, top, turn=-35):
        rod(m, "gloss", (0, -.16, .035), (0, .05, .05), .011, 7, tint=WALNUT)
        with m.at(0, .06, .05):
            rod(m, "gloss", (-.06, 0, 0), (.06, 0, 0), .034, 10, tint=WALNUT), rod(m, "brass", (-.012, 0, 0), (.012, 0, 0), .0355, 10, end="none", tint=GOLD)
        lathe(m, "gloss", [(.06, 0), (.06, .018), (.05, .024), (0, .024)], .16, .02, 0, 12, tint=WALNUT)
    with m.at(.24, -10.4, top):
        lathe(m, "marble", [(.08, 0), (.085, .03), (.07, .03), (.06, .012), (0, .012)], seg=14, limit=50, tint="#3a4038")
        rod(m, "paint", (.02, 0, .03), (.12, .03, .042), .009, 7, tint="#5a3a22"), rod(m, "led", (.005, -.004, .0285), (.02, 0, .03), .0085, 7, tint="#ff7a3a")


# the bar ------------------------------------------------------------------------------------------------------

def bar(m):
    """Bottles before a wall of amber light, a counter of marble with a brass rail before them, four stools."""
    plate_z = CEIL - F + .01
    with m.at(0, SCREEN, F):
        box(m, "gloss", (-1.95, 0, 0), (1.95, .12, plate_z), .006, hide="bt", tint=WALNUT)
        for s in (-1, 1):
            box(m, "brass", (s * 1.95 - .03, -.03, 0), (s * 1.95 + .03, .15, plate_z), .004, hide="bt", tint=GOLD)
        made.cupboards(m, -1.9, 1.9, .42, high=.9, tint=WALNUT, panels=False, width=.63), made.top(m, -1.9, 1.9, .46, .9, "marble", "#3a4038")
        m.quads("led", [[(-1.4, -.006, .96), (1.4, -.006, .96), (1.4, -.006, 2.06), (-1.4, -.006, 2.06)]], tint="#d98a3c")
        for k, z in enumerate((.935, 1.3, 1.66)):
            if k:
                box(m, "glass", (-1.4, -.26, z - .014), (1.4, -.01, z), 0, hide="f", tint="#e8d9b8", fade=.55)
            glimpses.row(m, -1.35, 1.35, -.14, z, ("bottle", "spirit"), .29 + .02 * (k == 0), 7, gaps=.14)
        for s in (-1, 1):
            box(m, "gloss", (min(s * 1.4, s * 1.9), -.3, .93), (max(s * 1.4, s * 1.9), 0, 2.08), .004, hide="f", tint=WALNUT)
    with m.at(0, SCREEN - 1.35, F):                              # the counter; who pours stands behind it
        box(m, "marble", (-1.5, -.24, .0), (1.5, .2, 1.03), .02, hide="tb", tint="#3a4038")
        for x in np.linspace(-1.2, 1.2, 9):
            box(m, "brass", (x - .012, -.25, .12), (x + .012, -.238, .95), 0, hide="f", tint=GOLD)
        m.quads("led", [[(-1.48, -.2415, 1.0), (1.48, -.2415, 1.0), (1.48, -.2415, 1.018), (-1.48, -.2415, 1.018)]], tint=GLOW)
        marine.slab(m, "marble", rounded(3.2, .68, .06, 3, 0, -.06), 1.075, .05, .014, tint=MARBLE)
        tube(m, "brass", [(-1.45, -.36, .2), (1.45, -.36, .2)], .018, 7, tint=GOLD)
        for x in (-1.3, 0, 1.3):
            rod(m, "brass", (x, -.36, .2), (x, -.22, .2), .01, 5, tint=GOLD)
        hers.glasses(m, [(-.9, -.2), (-.75, -.12), (.5, -.22)], 1.075), resort.fruit_bowl(m, 1.15, -.05, 1.075, "lemon", 6, .14), resort.wine_cooler(m, -1.2, .0, 1.075, glasses=0)
        box(m, "smooth", (.05, -.3, 1.075), (.27, -.02, 1.078), 0, hide="b", tint="white"), box(m, "smooth", (.07, -.12, 1.0785), (.25, -.1, 1.0795), 0, hide="b", tint=NAVY)          # an agreement, signed on a napkin
    for k, x in enumerate((-1.2, -.4, .4, 1.2)):
        stool(m, x, SCREEN - 2.0, (8, -12, 4, 20)[k])


def stool(m, x, y, turn):
    """A bar stool of navy leather with a low back, on one brass foot."""
    with m.at(x, y, F, turn):
        lathe(m, "brass", [(.2, 0), (.2, .014), (.04, .035), (.025, .07), (.025, .68)], seg=14, limit=50, tint=GOLD)
        lathe(m, "canvas", [(0, .66), (.17, .67), (.2, .7), (.2, .74), (.16, .77), (0, .775)], seg=14, limit=60, tint=NAVY)
        t = np.radians(np.linspace(200, 340, 7))
        ring = lambda r, z: np.column_stack([r * np.cos(t), r * np.sin(t), np.full(7, z)])
        m.both("canvas", np.stack([ring(.19, .72), ring(.215, .95)]), tint=NAVY), tube(m, "brass", ring(.215, .955), .012, 5, tint=GOLD)
        tube(m, "brass", np.column_stack([.15 * np.cos(u := np.linspace(0, 2 * np.pi, 11)), .15 * np.sin(u), np.full(11, .27)]), .009, 5, end="none", tint=GOLD)


# the table ----------------------------------------------------------------------------------------------------

def dining(m):
    """Ten places, a runner, candles; at the head lies what the guest has to sign before there is anything to eat."""
    long, wide, top = 3.7, 1.15, F + .76
    with m.at(0, -4.0, F):
        marine.slab(m, "gloss", rounded(wide, long, .12, 3), .76, .05, .014, tint=WALNUT)
        for y in (-1.15, 1.15):
            box(m, "gloss", (-.3, y - .1, 0), (.3, y + .1, .71), .01, hide="tb", tint=INK), box(m, "brass", (-.32, y - .12, 0), (.32, y + .12, .03), .004, hide="b", tint=GOLD)
        box(m, "canvas", (-.17, -1.6, .76), (.17, 1.6, .764), 0, hide="b", tint=NAVY)
        for y in (-.95, 0, .95):
            _candles(m, y)
        places = [(s * .39, y, 90 * s) for s in (1, -1) for y in (-1.28, -.43, .43, 1.28)] + [(0, 1.68, 180), (0, -1.68, 0)]
        for k, (x, y, turn) in enumerate(places):
            far = .44 + .22 * (k == 2)
            with m.at(x, y, 0, turn=turn):                       # in here whoever sits looks to +y
                chair(m, far)
                if k < 9:
                    place(m, k)
                else:
                    _waiver(m)
    with m.at(0, -4.0, 0):                                       # one long lamp
        box(m, "brass", (-.05, -1.3, 3.72), (.05, 1.3, 3.79), .006, tint=GOLD), m.quads("led", [[(-.036, -1.27, 3.718), (-.036, 1.27, 3.718), (.036, 1.27, 3.718), (.036, -1.27, 3.718)]], tint="#ffe2b0")
        m.quads("lamp", [[(-.03, -.5, 3.793), (.03, -.5, 3.793), (.03, .5, 3.793), (-.03, .5, 3.793)]], tint="#ffe2b0")          # and it shines at the ceiling
        for y in (-1.1, 1.1):
            rod(m, "brass", (0, y, 3.78), (0, y, CEIL - .06), .006, 5, end="none", tint=GOLD)


def chair(m, back):
    """A dining chair in leather, its seat starting back metres behind the table's place. 190 triangles."""
    with m.at(0, -back, 0):
        for x in (-.19, .19):
            rod(m, "gloss", (x, .2, 0), (x, .19, .42), .016, 6, tint=WALNUT), rod(m, "gloss", (x * 1.05, -.24, 0), (x, -.2, .42), .016, 6, tint=WALNUT)
        box(m, "canvas", (-.24, -.23, .41), (.24, .23, .49), .03, tint=CREAM)
        with m.at(0, -.2, .47, tip=-7):
            box(m, "canvas", (-.235, -.05, 0), (.235, .015, .48), .028, tint=CREAM), box(m, "gloss", (-.24, -.064, .02), (.24, -.046, .49), .004, tint=WALNUT)


def place(m, k):
    """A plate with a folded napkin on it, a knife and a fork, a glass."""
    for r, z, paint in ((.145, .76, GOLD), (.135, .765, "white")):
        lathe(m, "gloss", [(r * .6, z), (r, z + .012), (0, z + .009)], seg=14, limit=50, tint=paint)
    box(m, "canvas", (-.05, -.06, .775), (.05, .06, .79), .004, hide="b", tint=NAVY)
    for x in (-.18, .18):
        box(m, "chrome", (x - .008, -.09, .7605), (x + .008, .09, .764), 0, hide="b", tint="silver")
    hers.glasses(m, [(.16, .17)], .76)


def _waiver(m):
    """The release in ten pages, a pen, yellow flags where to sign."""
    box(m, "smooth", (-.15, -.1, .76), (.13, .28, .772), 0, hide="b", tint="white")
    with m.at(-.01, .19, .7725, tip=-90):
        letters.flat(m, "smooth", [(INK, letters.lay("RELEASE", "roman", .03, fine=.08))], -.001)
    for y in (-.02, .03, .08, .13):
        box(m, "smooth", (-.12, y, .7722), (.09 - .05 * (y < 0), y + .008, .773), 0, hide="b", tint="#8a8f94")
    for y, paint in ((-.07, "#f2d13c"), (.05, "#f2d13c")):
        box(m, "smooth", (.1, y, .7722), (.18, y + .025, .7735), 0, tint=paint)
    rod(m, "gloss", (.2, -.05, .768), (.24, .09, .768), .006, 6, tint=NAVY)


def _candles(m, y):
    for x, h in ((-.07, .2), (.07, .28)):
        lathe(m, "brass", [(.04, .764), (.01, .775), (.009, .74 + h), (.018, .76 + h), (0, .76 + h)], x, y, 0, 8, tint=GOLD)
        rod(m, "gelcoat", (x, y, .755 + h), (x, y, .9 + h), .01, 6, tint="white"), lathe(m, "led", [(0, 0), (.008, .012), (0, .04)], x, y, .9 + h, 5, tint="#ffcf7a")


# both walls ---------------------------------------------------------------------------------------------------

def ends(m):
    """The back of the bar's wall with six cheques in frames, and the forward wall of walnut: a storm in oil between two shut doors."""
    with m.at(0, SCREEN + .12, F, turn=180):
        for k, (case, sum_) in enumerate(won.CHEQUES):
            x, z = (k % 3 - 1) * 1.12, 1.72 - .62 * (k // 3)
            own.framed(m, x, z, .92, .44, won.cheque(case, sum_, 1041 + 37 * k), "gloss", "#b08d4a", "#efe9da", y=0., margin=.03, bar=.025)
            m.quads("led", [[(x - .2, -.08, z + .27), (x + .2, -.08, z + .27), (x + .2, -.06, z + .262), (x - .2, -.06, z + .262)][::-1]], tint=GLOW)
            box(m, "brass", (x - .22, -.09, z + .272), (x + .22, -.05, z + .29), .003, tint=GOLD), rod(m, "brass", (x, -.07, z + .28), (x, 0, z + .28), .006, 5, end="none", tint=GOLD)
    half = lambda z: HOUSE.half(WALL, z) - .05
    z = (F - .01, 3.3, CEIL + .01)
    with m.at(0, WALL, 0):
        plate(m, "gloss", [(-half(z[0]), z[0]), (half(z[0]), z[0]), (half(z[1]), z[1]), (half(z[2]), z[2]), (-half(z[2]), z[2]), (-half(z[1]), z[1])], .07, tint=WALNUT, back=False)
        with m.at(0, 0, F):
            own.framed(m, 0, 1.3, 2.3, 1.15, won.storm, "gloss", "#b08d4a", "#1d2a33", y=0., bar=.06, margin=0)
            box(m, "brass", (-.3, -.012, .56), (.3, 0, .64), .002, hide="f", tint=GOLD), letters.flat(m, "smooth", [(INK, letters.moved(letters.lay("ACT OF GOD   UNINSURED", "roman", .03, fine=.07), 0, .6))], -.0135)
            for s, words in ((-1, "PRIVATE|AND PRIVILEGED"), (1, "GALLEY|STAFF ONLY")):
                _door(m, s * 2.3, words)


def _door(m, x, words):
    box(m, "gloss", (x - .44, -.03, .01), (x + .44, 0, 2.06), .004, hide="fb", tint="#8a6243")
    for a in (-.48, .44):
        box(m, "brass", (x + a, -.04, 0), (x + a + .04, 0, 2.1), .003, hide="fb", tint=GOLD)
    box(m, "brass", (x - .48, -.04, 2.06), (x + .48, 0, 2.1), .003, hide="f", tint=GOLD)
    lathe(m, "brass", [(.028, .0), (.028, .01), (.012, .014), (.012, .04)], x + .35, -.055, 1., 8, tint=GOLD), rod(m, "brass", (x + .35, -.06, 1.02), (x + .22, -.06, 1.02), .01, 6, tint=GOLD)
    box(m, "gloss", (x - .2, -.036, 1.46), (x + .2, -.03, 1.62), 0, hide="f", tint=INK)
    letters.flat(m, "smooth", [(GOLD, letters.moved(letters.lay(words, "plain", fit=(.34, .11), fine=.06), x, 1.54))], -.038)

"""Captain Terry's from the street: a tall front of yellow boards, lower at its left end, black shutters, a long white name board, and over the door a cement fish
standing on a yellow sign. A clapboard wing leans on its right. The bar is in lm_bars_terry_hall.py, the old ice house and its yard in lm_bars_terry_back.py.

The street runs along +y. In the frame of the front wall u runs left to right as you stand before it.
"""
import numpy as np

from parts import fittings, lamps, plants_more, roofs, signs, signs_more, windows
from parts.walls import battened, corner, reveals, siding, slab
from parts.wear import band, patches, stain
from parts.windows import Window
from shop import letters as writing
from shop.outline import grow, oblong
from shop.solids import beam, box, floor, lathe, panel, plate, rod, sweep, tube

from . import lm_bars_bits as bits
from .lm_bars_bits import OUT, sized
from .lm_duval_bits import case

LEFT, STEP, TALL, WING, FRONT, BACK, KERB = 5.5, 4., -3.7, -6.3, 8.7, 3.5, 10.35          # x of the walls from the viewer's left to his right; y of the front, of the tall part's back, of the kerb
PAVE, FLOOR, CEIL = .07, .12, 2.92
RIDGE, EAVE, CREST = -.4, 3.1, 4.5                                 # the low house behind: where its ridge runs, how high its eaves and its ridge are
YELLOW, PALE, BLACK, TRIM = "#e7cf80", "#e6d6a0", "#26282a", "#d9bd68"
DOOR = (4.35, 3.3, 2.47)                                          # its middle along the front, how wide, how high
SIDE_DOOR = (2.5, 2.2, 2.35)


def tops(u):
    """How high the front is at u: a low end, then the long rise to the right."""
    return np.interp(u, (0, 1.5), (4.1, 4.36)) if u < 1.5 else np.interp(u, (1.5, 9.2), (4.72, 5.5))


def front(m):
    """The yellow front, all its boards, and what hangs on it."""
    x, w, h = DOOR
    door, low = (x - w / 2, -.6, x + w / 2, h), LEFT - STEP
    units = [(3., 3.36, upper(.95)), (7.3, 3.5, upper(1.05)), (.72, 3.28, Window(.56, .6, "fixed", (2, 2), trim=TRIM, room="dark", hood=None, wide=.07))]
    holes = [door] + [u.hole(a, z) for a, z, u in units]
    with m.along((LEFT, FRONT), (TALL, FRONT)):
        battened(m, [(0, -.6), (low, -.6), (low, tops(1.49)), (0, tops(0))], [holes[3]], tint=YELLOW, wide=.31, age=.35, spots=2)
        battened(m, [(low, -.6), (9.2, -.6), (9.2, tops(9.2)), (low, tops(low))], holes[:3], tint=YELLOW, wide=.31, age=.35, spots=2)
        for a, z, u in units:
            with m.at(a, 0, z):
                u.draw(m)
        corner(m, 0, -.6, tops(0), .13, tint=TRIM), corner(m, 9.2, -.6, tops(9.2), .13, tint=TRIM, side=-1)
        box(m, "gloss", (low - .057, -.047, -.3), (low + .057, 0, tops(1.5)), bevel=.004, hide="f", tint=TRIM)
        beam(m, "gloss", (5.95, -.036, 2.52), (8.9, -.036, 2.5), .17, .03, up=OUT, bevel=.004, tint=TRIM)          # the shutter that hung here went in some storm; its rail stayed
        band(m, "splash", 0, x - w / 2, PAVE, .55, .6, y=-.034), band(m, "splash", x + w / 2, 9.2, PAVE, .55, .6, y=-.034)
        band(m, "streaks", low, 9.2, 4.7, 1.1, .35, y=-.034, holes=holes)
        patches(m, "chips", .1, x - w / 2 - .2, .05, 1.1, .2, y=-.033, tint="#a39a86", cut=.4, low=.6)
        patches(m, "chips", x + w / 2 + .2, 9.1, .05, 1.0, .2, y=-.033, tint="#a39a86", cut=.4, low=.6)
        m.quads("paint", [[(a, .004, b), (a, .004, tops(1.5) - .05), (low + .08, .004, tops(1.5) - .05), (low + .08, .004, b)] for a, b in ((low - .055, 3.8),)], tint=YELLOW)          # the back of the upper corner
        doorway(m, x, w, h), named(m), hung(m)


def upper(w):
    """An upstairs window: dark, many small panes, and the black shutters that the whole town knows."""
    return Window(w, 1.3, "sash", (4, 3), trim=BLACK, sash="#3a3b3a", shutters="louvre", shade=BLACK, room="dark", hood=None, wide=.07, age=.7)


def doorway(m, x, w, h):
    """The mouth of the bar: a black frame, a sill that fifty years of heels have hollowed, and glazed leaves folded back against the boards."""
    half = w / 2
    with m.at(x, 0, 0):
        reveals(m, [(-half, FLOOR, half, h)], .14, "gloss", BLACK, sides="lrt")
        box(m, "concrete", (-half - .05, -.2, -.6), (half + .05, .2, FLOOR), bevel=.02, hide="b", tint="#a99f8c")
        box(m, "concrete", (-half - .06, -.21, FLOOR - .07), (half + .06, -.1, FLOOR + .003), bevel=.014, hide="bf", tint="mustard")
        patches(m, "chips", -half, half, FLOOR - .07, FLOOR, .5, y=-.212, tint="grey", cut=.3)
        for s in (-1, 1):
            beam(m, "gloss", (s * (half + .05), -.03, PAVE), (s * (half + .05), -.03, h), .12, .07, up=OUT, bevel=.006, tint=BLACK)
        beam(m, "gloss", (-half - .2, -.04, h + .075), (half + .2, -.04, h + .075), .17, .09, up=OUT, bevel=.008, tint=BLACK)
        beam(m, "zinc", (-half - .24, -.07, h + .17), (half + .24, -.07, h + .17), .17, .016, bevel=0)
        for s, swing in ((-1, 166), (1, 158)):                        # two and two, hinged to each other
            with m.at(s * half, -.075, FLOOR + .03, turn=s * (swing - 180) + (180 if s < 0 else 0), mirror=False):
                bits.glazed(m, .76, h - .2, BLACK)
        for s in (-1, 1):
            with m.at(s * (half - .03), .03, FLOOR + .03, turn=-s * 84 + (180 if s > 0 else 0)):
                bits.glazed(m, .74, h - .2, BLACK)
        beam(m, "gloss", (half + .45, -.13, FLOOR + .3), (half + .45, -.16, PAVE + .02), .05, .05, bevel=0, tint=BLACK)          # a stick keeps the leaf from swinging


def named(m):
    """The long white board with the name, the small one by the door, and the wheel of the ice cart."""
    with m.at(5.42, -.03, 3.0):
        signs.lettered(m, [("CAPT. TERRY'S", "roman", "#1f2022", -1.98, 0, 2.3, .24), ("SALOON", "roman", "#1f2022", .62, 0, 1.85, .27),
                           ("THE OLDEST BAR", "roman", "#1f2022", 2.37, .068, 1.3, .09), ("STILL STANDING", "roman", "#1f2022", 2.37, -.068, 1.3, .09)],
                       6.5, .38, tint="#e6e2d4", rim="#1f2022", age=.35, thick=.035)
    with m.at(7.55, -.03, 1.74):
        words = [("CAPT. TERRY'S", "carved", "black", .17, .14, .74, .11), ("SALOON", "carved", "black", .19, -.02, .7, .17), ("a cool place since the ice melted", "script", "oxblood", .0, -.2, 1.04, .08)]
        signs.lettered(m, words, 1.24, .62, tint="#e9e5d8", rim="black", more=face(-.43, .06, .145), thick=.03, age=.2)
    wheel(m, .72, 2.66, .43)
    case(m, "bar_menu", .72, .98, .5, .92, y=-.032, stuff="gloss", tint=BLACK)


def face(x, z, s=.17):
    """The captain as his brother-in-law drew him: a cap, one eyebrow, a pipe and a good deal of beard."""
    q = lambda *v: [[np.array(v, float).reshape(-1, 2) * s + (x, z)]]
    dot = lambda u, v, r: [[np.array([(u + r * np.cos(a), v + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]]) * s + (x, z)]]
    return [("black", q(-.95, .35, .95, .35, .85, .6, .7, .62, .75, 1.05, -.75, 1.05, -.7, .62, -.85, .6)), ("conch", dot(0, 0, .72)), ("white", q(-.75, .05, -.3, -.25, .3, -.25, .75, .05, .6, -.8, 0, -1.25, -.6, -.8)),
            ("black", q(-.7, .25, .7, .25, .95, .42, -.95, .42)), ("black", dot(-.26, .08, .08)), ("black", dot(.28, .08, .08)), ("black", q(.1, .2, .5, .26, .5, .34, .1, .26)),
            ("oxblood", q(-.14, -.42, .3, -.5, .3, -.42, -.14, -.34)), ("black", q(.25, -.5, 1.0, -.62, 1.0, -.2, .8, -.2, .8, -.5, .3, -.42))]


def wheel(m, x, z, r):
    """A cart's iron wheel nailed to a wall, its rust on the boards below it."""
    a = np.linspace(0, 2 * np.pi, 21)
    fittings.loop(m, "rust", np.stack([x + r * np.cos(a), 0 * a - .06, z + r * np.sin(a)], -1), .016, 6)
    lathe_hub(m, x, z)
    for t in np.linspace(0, np.pi, 5)[:-1]:
        c, s = r * np.cos(t), r * np.sin(t)
        rod(m, "rust", (x - c, -.058, z - s), (x + c, -.058, z + s), .01, 5, end="none")
    stain(m, "rustrun", x - .2, z - r + .05, .25, .7, .6, -.034), stain(m, "rustrun", x + .18, z - r + .05, .2, .5, .5, -.034)


def lathe_hub(m, x, z):
    with m.at(x, -.03, z, tip=90):
        lathe(m, "rust", [(.05, 0), (.05, .05), (.03, .07), (0, .07)], seg=8)


# the fish and its sign ------------------------------------------------------------------------------------------------

def hung(m):
    """The yellow sign on its iron arm at right angles to the front, a cement fish on top of it that has been swum past by every drunk since the war, and the lamps."""
    x, z0, w, h, out = 3.62, 2.72, 1.35, 1.2, .5
    with m.at(x, -out - w / 2, z0, turn=90):                          # in here x runs out from the wall, and the two faces look along the street
        box(m, "steel", (-w / 2, -.09, 0), (w / 2, .09, h), bevel=.012, tint=BLACK)
        for s in (0, 180):
            with m.at(turn=s):
                with m.at(0, -.092, h / 2):
                    sign_face(m, w - .1, h - .1)
        for u in (-.36, .36):
            rod(m, "iron", (u, 0, h), (u, 0, h + .2), .02, 6, tint="black")
        with m.at(0, 0, h + .14):
            bits.grouper(m, 1.36)
        for u in (-.5, .5):
            tube(m, "iron", [(u, 0, h - .02), (u, 0, h + .09)], .014, 5, tint="black")
        for s in (-1, 1):
            lamps.gooseneck(m, 0, s * .12, h + .02, reach=.34, r=.1, tint="black", plain=True) if s < 0 else other_side(m, h)
    arms(m, x, z0, w, h, out)
    for u in (2.3, 6.4):
        lamps.coach_lantern(m, u, -.03, 2.68, .3, age=.6, lights=u > 3)


def arms(m, x, z0, w, h, out):
    """Two iron arms that hold the sign, and the wires that keep it from turning in a storm."""
    for z in (z0 + .12, z0 + h - .08):
        beam(m, "iron", (x, 0, z), (x, -out - .02, z), .05, .05, bevel=.004, tint="black")
        box(m, "iron", (x - .09, -.055, z - .11), (x + .09, -.03, z + .11), bevel=.004, tint="black")
        fittings.bolts(m, [(x + a, -.056, z + b) for a in (-.06, .06) for b in (-.07, .07)], OUT, .01)
        stain(m, "rustrun", x, z - .1, .2, .55, .7, -.034)
    for u in (-.4, .4):
        rod(m, "iron", (x + u * 3, -.03, 4.3), (x, -out - w * .8, z0 + h), .006, 4, end="none", tint="black")


def other_side(m, h):
    """The lamp on the far face of the sign."""
    with m.at(turn=180):
        lamps.gooseneck(m, 0, -.12, h + .02, reach=.34, r=.1, tint="black", plain=True, lights=False)


def sign_face(m, w, h):
    """Yellow enamel, red letters with a shadow, the captain in an oval, and a line of small print that is nearly true."""
    plate_ = [[oblong(w, h)]]
    one, two = sized("CAPT. TERRY'S", w * .9, h * .26, "western", 0, h * .31, arch=.22), sized("SALOON", w * .8, h * .22, "western", 0, -h * .2)
    shadow = lambda q: writing.moved(q, .012, -.012)
    oval = [[np.array([(.17 * np.cos(a), .03 + .2 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 21)[:-1]]) * (h / 1.1)]]
    layers = [("#e9bf1f", plate_), ("#7c1f14", [[grow(oblong(w, h), -.03), grow(oblong(w, h), -.042)[::-1]]]), ("#4a130d", shadow(one) + shadow(two)), ("#b8281b", one + two), ("#2a2420", oval), ("#d9cfae", [[q * .86 + (0, .004) for q in oval[0]]])]
    layers += face(0, .035 * h / 1.1, .13) + [("#4a130d", sized("COLD SINCE 1851 · ASK THE UNDERTAKER", w * .88, h * .07, "small", 0, -h * .4, fine=.08))]
    writing.flat(m, "gloss", layers, 0.)
    band(m, "streaks", -w / 2, w / 2, h / 2, h * .8, .5, y=-.003)


# the sides -------------------------------------------------------------------------------------------------------------

def sides(m):
    """The wall along the lane with its black awning, the cheek over the low end, the high bare wall over the wing, and the back of it all."""
    x, w, h = SIDE_DOOR
    with m.along((LEFT, BACK), (LEFT, FRONT)):
        hole = (x - w / 2, -.6, x + w / 2, h)
        battened(m, slab(FRONT - BACK, 4.7, -.6), [hole], tint=YELLOW, wide=.31, age=.35, spots=3)
        corner(m, 0, -.6, 4.1, .12, tint=TRIM), corner(m, FRONT - BACK, -.6, 4.1, .12, tint=TRIM, side=-1)
        side_door(m, x, w, h)
        awning(m, .35, 4.6)
        with m.at(3.0, -.03, 3.42):
            signs.lettered(m, [("Formerly", "script", "#e9e0c4", -.42, .25, .8, .17), ("ICE HOUSE · CITY MORGUE", "heavy", "#e9e0c4", 0, .03, 2.0, .17), ("STILL COLD", "heavy", "#e7b93c", 0, -.23, 1.6, .2)], 2.25, .84, tint="#1f4a4a", rim="#e9e0c4", age=.4)
        fittings.conduit(m, [(4.95, -.03, 3.9), (4.95, -.03, 1.5), (4.4, -.03, 1.5)], tint="grey", boxes=(2,))
        band(m, "splash", 0, x - w / 2, .02, .6, .7, y=-.034), band(m, "splash", x + w / 2, FRONT - BACK, .02, .6, .7, y=-.034), band(m, "streaks", 0, FRONT - BACK, 4.1, 1.2, .5, y=-.034, holes=[(1.8, 2.9, 4.2, 3.9)])
    with m.along((STEP, BACK), (STEP, FRONT)):
        panel(m, "paint", slab(FRONT - BACK, .7, 4.1), cut=1.2, tint=YELLOW)
    with m.along((TALL, FRONT), (TALL, BACK)):
        u = Window(.8, 1.0, "fixed", (2, 2), trim=BLACK, room="dark", hood=None, wide=.07)
        battened(m, slab(FRONT - BACK, 2.7, 2.8), [u.hole(3.4, 4.05)], tint=YELLOW, wide=.31, age=.65, spots=3)
        with m.at(3.4, 0, 4.05):
            u.draw(m)
            box(m, "freshply", (-.52, -.06, -.06), (.52, -.045, .62), bevel=0, hide="f")
        panel(m, "paint", slab(.5, 3.4, -.6), cut=1., tint=YELLOW)
        corner(m, 0, -.6, 5.5, .13, tint=TRIM), corner(m, FRONT - BACK, 2.8, 5.5, .13, tint=TRIM, side=-1)
        signs_more.painted(m, "ICE", 1.5, 4.55, .62, "slab", "#6d7f86", left=.7, y=-.036)
        band(m, "streaks", 0, FRONT - BACK, 5.45, 1.2, .6, y=-.034)
    with m.along((TALL, BACK), (LEFT, BACK)):
        battened(m, [(0, 2.96), (7.7, 2.96), (7.7, 4.72), (0, 5.5)], tint=YELLOW, wide=.31, age=.8, spots=4), panel(m, "paint", [(7.7, 2.96), (9.2, 2.96), (9.2, 4.1), (7.7, 4.36)], cut=1.2, tint=YELLOW)
        m.quads("paint", [[(7.7, -.0135, 2.96), (7.7, .001, 2.96), (7.7, .001, 4.73), (7.7, -.0135, 4.73)]], tint=YELLOW)          # the boards' end where the tall part ends


def side_door(m, x, w, h):
    """The second way in, half of it always shut."""
    with m.at(x, 0, 0):
        half = w / 2
        reveals(m, [(-half, FLOOR, half, h)], .16, "gloss", BLACK, sides="lrt")
        box(m, "concrete", (-half, -.28, -.6), (half, .16, FLOOR), bevel=.014, hide="b", tint="#a99f8c")
        for s in (-1, 1):
            beam(m, "gloss", (s * (half + .05), -.03, .02), (s * (half + .05), -.03, h + .1), .11, .07, up=OUT, bevel=.006, tint=BLACK)
        beam(m, "gloss", (-half, -.03, h + .05), (half, -.03, h + .05), .11, .07, up=OUT, bevel=.006, tint=BLACK)
        for k in (0, 1):
            with m.at(-half + .005 + k * .73, .03, FLOOR + .02):
                bits.glazed(m, .72, h - FLOOR - .03, BLACK)
        with m.at(half - .01, .03, FLOOR + .02, turn=86):
            bits.glazed(m, .72, h - FLOOR - .03, BLACK)


def awning(m, a, b, z=3., out=.92, drop=.42):
    """Black canvas gone green with age, on a pipe frame, its hem straight and torn in one place."""
    t, x = np.linspace(0, 1, 4)[:, None], np.linspace(a, b, 15)
    sag = .03 * np.sin(np.pi * t) * (1 - np.cos(x * 5.2))
    p = np.stack(np.broadcast_arrays(x[None], -out * (1 - t), z - drop * (1 - t) - sag), -1)
    m.both("canvas", p, tint="#33383a", under="#1d2021", vary=.02)
    hem = np.stack([np.stack([x, 0 * x - out, z - drop - .2 - .012 * np.sin(x * 7)], -1), np.stack([x, 0 * x - out, z - drop + 0 * x], -1)])
    m.both("canvas", hem, tint="#2e3335", under="#1d2021")
    for u, s in ((a, 1), (b, -1)):
        q = np.array([(u, 0, z - drop), (u, -out, z - drop), (u, -out, z - drop + .002), (u, 0, z)])
        m.quads("canvas", [q[::s], q[::-s]], tint="#2b2f31")
        tube(m, "zinc", [(u, 0, z - drop - .02), (u, -out + .02, z - drop - .02)], .014, 5)
    rod(m, "zinc", (a, -out + .02, z - drop - .02), (b, -out + .02, z - drop - .02), .014, 6)
    for u in (a + .9, (a + b) / 2, b - .9):
        windows.bracket(m, (u, -.01, z - drop - .55), (u, -out + .03, z - drop - .03), .01)


def wing(m):
    """The low clapboard end, built when beer began to pay, painted from what was left in the tin. Its window has been black since somebody looked in."""
    top = lambda x: EAVE + (CREST - EAVE) * (x - WING) / (RIDGE - WING)
    y, u = FRONT - .35, Window(1.15, 1.0, "fixed", (3, 2), trim=BLACK, room="bar", hood=None, wide=.08)
    with m.along((TALL, y), (WING, y)):
        long = TALL - WING
        siding(m, [(0, .45), (long, .45), (long, top(WING) + .06), (0, top(TALL) + .06)], [u.hole(1.35, 1.25)], tint=PALE, age=.5, spots=1)
        box(m, "concrete", (0, -.05, -.6), (long + .03, .1, .45), bevel=.012, hide="f", tint="#4c4b49")
        with m.at(1.35, 0, 1.25):
            u.draw(m)
            with m.at(0, -.02, 0):
                windows.awning(m, 1.6, .75, .42, tint="#2e3335", second="#2e3335", z=1.42)
        corner(m, long, .45, 3.1, .1, tint=PALE, side=-1)
        band(m, "streaks", 0, long, 3.1, 1., .5, y=-.024, holes=[u.hole(1.35, 1.25)])
    with m.along((WING, y), (WING, BACK - 1)):
        long = y - BACK + 1
        siding(m, slab(long, EAVE - .4, .45), tint=PALE, age=.7, spots=3)
        box(m, "concrete", (0, -.05, -.6), (long, .1, .45), bevel=.012, hide="f", tint="#5b5a56")
        corner(m, 0, .45, EAVE, .1, tint=PALE), corner(m, long, .45, EAVE, .1, tint=PALE, side=-1)


# the roofs of the front, and the street ---------------------------------------------------------------------------------------

def roof(m):
    """Two sheets of rippled tin, one a step above the other, their ends hanging over the front on old rafters."""
    style = roofs.Style("corrugated", None, trim="#8b8a82", under="#b9973d", thick=.07, age=.45, how=dict(under="foot"))
    deep, mid = FRONT - BACK, (FRONT + BACK) / 2
    with m.at((STEP + TALL) / 2, mid, 0, turn=-90):
        high = roofs.shed(m, deep, STEP - TALL, 4.72, 5.5, style, over=.28, side=.4)
    with m.at((LEFT + STEP) / 2 + .0, mid, 0, turn=-90):
        roofs.cover(m, "corrugated", [(deep / 2 + .4, .75 + .3, 4.1 + .02 - .3 * .17), (-deep / 2 - .1, .75 + .3, 4.1 + .02 - .3 * .17), (-deep / 2 - .1, -.75, 4.36 + .02), (deep / 2 + .4, -.75, 4.36 + .02)][::1], age=.55, under=True)
        roofs.fascia(m, (deep / 2 + .4, 1.05, 4.1), (-deep / 2 - .1, 1.05, 4.1), .12, tint="#8b8a82")
    for u in np.linspace(.3, 8.9, 9):                                   # rafters that come through the boards
        z = tops(u) - .05
        with m.along((LEFT, FRONT), (TALL, FRONT)):
            beam(m, "paint", (u, 0, z), (u, -.34, z), .05, .09, bevel=.003, tint=TRIM)
    return high


def street(m):
    """Red brick to the kerb, a palm, a lamp post, and the chalk board that tells you not to ask."""
    x0, x1 = -6.9, 6.9
    m.still = True
    floor(m, "brickfloor", [(x0, FRONT - .4), (x1, FRONT - .4), (x1, KERB - .2), (x0, KERB - .2)], PAVE, cut=.8, tint="#d3a999")
    m.still = False
    line = [(-.0, -.6), (.2, -.6), (.2, PAVE - .02), (.17, PAVE + .02), (-.0, PAVE + .02)]
    sweep(m, "concrete", [(a - .2, b) for a, b in line], [(x1, KERB, 0), (x0, KERB, 0)], ring_closed=True, caps=True, cut=1., tint="#c8c3b6")
    floor(m, "concrete", [(2.9, KERB - .22), (5.6, KERB - .22), (5.6, KERB - .03), (2.9, KERB - .03)], PAVE + .0215, cut=.9, tint="mustard")
    for x, s in ((x1, 1), (x0, -1)):
        q = np.array([(x, FRONT - .4, -.6), (x, KERB - .2, -.6), (x, KERB - .2, PAVE), (x, FRONT - .4, PAVE)])
        m.quads("concrete", [q[::s]], tint="#8f8a80")
    bits.dropped(m, ("blot", "oil", "mud"), 22, x0 + .3, FRONT + .1, x1 - .3, KERB - .3, PAVE + .002, (.3, 1.1))
    plants_more.cabbage(m, 5.6, (.35, .1), x=-6.2, y=9.7, z=PAVE)
    lathe(m, "iron", [(.5, 0), (.5, .012), (.22, .012), (.2, 0)], -6.2, 9.7, PAVE, 16, tint="charcoal")
    lamps.lamp_post(m, 6.1, 9.85, PAVE, lights=True)
    signs_more.sandwich(m, x=-1.55, y=9.45, turn=194, lines=(("LIVE MUSIC", "butter"), ("DEAD CUSTOMERS", "chalk"), ("BOTH QUIET", "chalk"), ("BEFORE NOON", "aqua")))
    fittings.bollard(m, 4.3, 10.0, PAVE, "cast", .7, "black")

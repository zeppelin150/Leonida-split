"""The tower of La Caracola: five floors of windows, each under its own green awning, and along the top a crown of tiles that curls up in the middle round a shell."""
import numpy as np

from parts import mouldings, rooftop, signs, signs_more, tops
from parts.walls import aside, slab
from parts.wear import stain
from parts.windows import Window
from shop.letters import flat, grown, lay, moved
from shop.solids import box, panel, tube

from .lm_hotels_cara_plan import BLOCK, DECK, GATE, GREEN, LEFT, LOBBY, SHOP, STOREY, STYLE, TERRACE, TOP, TRIM, WALL, ring
from .lm_hotels_kit import canopy, girdle, halo, wall

PALE = "#8a5d52"                                                        # what is left of the letters painted on the blind side
FADED = ("#2c6350", "#2c6350", "#376b58", "#4b7a66", "#2a5a4b")


def sash(w=.94, h=1.62, **how):
    return Window(w, h, panes=(2, 2), trim=TRIM, case="band", wide=.09, room="hotel", plain=True, **how)


def french(w=1.02):
    return Window(w, 2.3, "casement", panes=(1, 3), trim=TRIM, case="band", wide=.09, room="hotel", plain=True)


def face(m, a, b, bays, shade=.93, doors=False, more=(), floors=5):
    """One side of the tower, from a to b. bays are (x, how many windows side by side); doors: the lowest ones open on the terrace."""
    long = float(np.hypot(*(np.asarray(b) - a)))
    with m.along(a, b):
        units = []
        for k in range(floors):
            for x, n in bays:
                units += window(m, x, n, k, shade, doors and k == 0)
        wall(m, long, TERRACE - .25, TOP, units + list(more), WALL, .25, 1.2)
    return long


def window(m, x, n, k, shade, low):
    """What belongs to one bay of floor k: the awning over it or what is left of one, and the marks under its sill. Gives its windows."""
    wide = 1.16 + 1.1 * (n - 1)
    sill, over, drop, apart, unit = (.08, 2.72, .36, .65, french) if low else (.92, 1.82, .62, .57, sash)      # over the terrace doors an awning high enough to walk under
    z = TERRACE + k * STOREY + sill
    if m.chance(shade):
        with m.at(x, 0, z + over):
            canopy(m, wide, .78, drop, m.pick(FADED), stripes=2 * n)
    elif m.chance(.5) and not low:
        relic(m, x, z + 1.82, wide)
    stain(m, "drip", x, z - .1, 1. * n, m.rnd(.5, 1.2), m.rnd(.2, .55))
    return [(x + s, z, unit()) for s in np.linspace(-1, 1, n) * (n - 1) * apart]


def relic(m, x, z, w):
    """Where an awning was before the last storm: its two irons and a paler patch."""
    for s in (-1, 1):
        stain(m, "rustrun", x + s * w / 2, z, .25, .9, .6)
        box(m, "zinc", (x + s * w / 2 - .012, -.62, z - .5), (x + s * w / 2 + .012, 0, z - .47), bevel=0, hide="f")


def tower(m):
    main = [(1.9, 1), (5.4, 2), (9.2, 2), (13., 2), (17.3, 2), (21.6, 2), (25.4, 2), (29.2, 2), (32.7, 1)]
    face(m, BLOCK[1], BLOCK[2], main, doors=True)
    face(m, BLOCK[0], BLOCK[1], [(1.9, 1), (5.5, 2), (9.1, 2), (12.3, 1)], doors=True)
    girdle(m, BLOCK, DECK - STOREY + .1, .3, .12, "string", TRIM, closed=True), girdle(m, BLOCK, TOP - .36, .34, .2, "cornice", TRIM, closed=True)
    half = [(13., TERRACE + k * STOREY + 2.3, sash(.7, 1.1)) for k in range(4)]                            # the stairs' windows, between the floors
    face(m, BLOCK[3], BLOCK[0], [(x, 1) for x, _ in main if x != 13.], .45, more=half)
    face(m, BLOCK[2], BLOCK[3], [(1.9, 1), (12.7, 1)], .8)
    for k, at in enumerate(((1.9, 1, 1), (21.6, 2, 0), (29.2, 3, 0), (5.4, 3, 0))):
        with m.along(BLOCK[3], BLOCK[0]):
            rooftop.split(m, at[0] + .95, TERRACE + at[1] * STOREY + .2)
    shells(m)
    ghost(m)
    crown(m)


def shells(m):
    """Stone shells between the windows of the top floor, the mark of the house: one is a snail's."""
    z = DECK - 1.35
    with m.along(BLOCK[1], BLOCK[2]):
        for x in (3.5, 7.3, 11.1, 15.15, 19.45, 23.5, 27.3, 31.):
            mouldings.carved(m, "shell", x, z, .92, y=-.012, bulge=.05, tint=TRIM)
    with m.along(BLOCK[0], BLOCK[1]):
        for x in (3.6, 7.3, 10.9):
            mouldings.carved(m, "shell", x, z, .92, y=-.012, bulge=.05, tint=TRIM)


def ghost(m):
    """What the side without windows told the harbour in 1926, and the line a guest asked them to add."""
    with m.along(BLOCK[2], BLOCK[3]):
        for text, z, high, font, wide in (("HOTEL", 17.0, .95, "block", 4.4), ("LA CARACOLA", 15.2, 1.15, "block", 7.6), ("100 ROOMS  60 BATHS", 13.7, .62, "block", 7.2),
                                          ("EVERY ROOM WITH CEILING", 12.5, .6, "block", 7.4)):
            signs_more.painted(m, text, 7.3, z, high, font, PALE, fit=(wide, high), left=.8)


# the crown ------------------------------------------------------------------------------------------------------------------

def crown(m):
    """Tiles along the top of the parapet on all four sides, and in the middle of the front the curled gable with the name."""
    out, back = ring(.42), ring(-GATE)
    low, high = TOP - .02, TOP + .4
    mid, half = (LEFT + LOBBY) / 2, 5.25
    runs = [(out[3], out[0], back[0], back[3]), (out[0], out[1], back[1], back[0]), (out[2], out[3], back[3], back[2])]
    for x0, x1, i0, i1 in ((out[1][0], mid + half, back[1][0], mid + half), (mid - half, out[2][0], mid - half, back[2][0])):
        runs.append(((x0, SHOP + .42), (x1, SHOP + .42), (i1, SHOP - GATE), (i0, SHOP - GATE)))
    for a, b, c, d in runs:
        tops.slope(m, STYLE, [(*a, low), (*b, low), (*c, high), (*d, high)], .42, high=.14)
    with aside(m):
        for p, q in zip(out, back):                                                        # at the corners the cut tiles of two slopes leave a gap
            tops.ridgetiles(m, (*p, low + .02), (*q, high + .02), "#cf9f88", stop="both")          # and one sees both their ends
    (x0, y0), (x1, y1) = ring(-GATE)[3], ring(-GATE)[1]
    for lo, hi in (((x0, y0), (x1, y0 + .1)), ((x0, y1 - .1), (x1, y1)), ((x0, y0 + .2), (x0 + .1, y1 - .2)), ((x1 - .1, y0 + .2), (x1, y1 - .2))):
        box(m, "smooth", (lo[0] - .055, lo[1] - .055, high - .14), (hi[0] + .055, hi[1] + .055, high + .1), bevel=.01, cut=3., tint=TRIM)          # over the open ends of the tiles
    for a, b in zip(ring(-GATE - .012), np.roll(ring(-GATE - .012), -1, 0)):               # its inner side, seen from the bar on the roof
        long = float(np.hypot(*(b - a)))
        with m.along(b, a):
            panel(m, "stucco", slab(long, high + .02 - DECK, DECK), cut=3., tint=WALL)
    with m.along(BLOCK[1], BLOCK[2]), m.at((LOBBY - LEFT) / 2, 0, 0):
        tops.gablewall(m, tops.scrolled(half, TOP, 24.9), TOP, WALL, TRIM, thick=GATE, age=.3)
        mouldings.carved(m, "shell", 0, 24.0, 1.3, y=-.012, bulge=.12, tint=TRIM)
        halo(m, "LA CARACOLA", .82, 0, 22.75, "roman", (6.6, .82))
        signs.raised(m, "LA CARACOLA", .82, 0, 22.75, "roman", GREEN, side="#163f33", fit=(6.6, .82), deep=.07, off=.02, rust=.3)
        for s in (-1, 1):
            tops.vase(m, s * half, .2, TOP + .3, 1.05, TRIM)


def blade(m):
    """The sign that hangs from the corner over the main street: a name in lit letters from the fifth floor to the second."""
    with m.at(LOBBY, SHOP - .55, 0):
        x0, x1, z0, z1, t = .42, 1.72, 8.6, 18.7, .15
        a = np.linspace(0, np.pi, 13)
        mid, r = (x0 + x1) / 2, (x1 - x0) / 2
        shape = np.vstack([[(x0, z0 + .25), (x0 + .25, z0), (x1 - .25, z0), (x1, z0 + .25)], np.stack([mid + r * np.cos(a), z1 + r * .9 * np.sin(a)], -1)])
        for turn, s in ((0, 1), (180, -1)):
            with m.at(turn=turn), m.at(0, -t, 0):
                side = shape if s > 0 else (shape * (-1, 1))[::-1]
                panel(m, "gloss", side, cut=3., tint=GREEN)
                signs.raised(m, "C|A|R|A|C|O|L|A", .8, s * mid, 13.55, "block", "#f3dfc0", side="#b98f5a", deep=.03, off=.002, rust=0)
                flat(m, "led", [("#ffdf9e", grown(moved(lay("C|A|R|A|C|O|L|A", "block", .8), s * mid, 13.55), -.022))], -.036)
                snail(m, s * mid, z1 + .02, .5)
        edge = np.vstack([shape, shape[:1]])
        rim = np.stack([np.column_stack([edge[:, 0], np.full(len(edge), y), edge[:, 1]]) for y in (t, -t)])
        m.grid("steel", rim, tint="#d9b45c")
        for z in (9.4, 13.5, 17.6):
            box(m, "iron", (0, -.04, z - .04), (x0 + .02, .04, z + .04), bevel=0, hide="lr", tint="#26332e")
            box(m, "iron", (0, -.14, z - .14), (.03, .14, z + .14), bevel=0, hide="l", tint="#26332e")


def snail(m, x, z, r):
    """Two turns of orange light, the sign of the house."""
    a = np.linspace(.3, 4.6 * np.pi, 40)
    far = r * (a / a[-1]) ** .8
    tube(m, "led", np.stack([x + far * np.cos(a), np.full(40, -.04), z + far * np.sin(a)], -1), .026, 5, "none", tint="#ff9a3c")

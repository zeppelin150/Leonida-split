"""Below decks on Dolce Debito: the landing at the foot of the stair, a passage aft, the owner's cabin with real windows a hand above the sea, and its bathroom. Two doors stay shut."""
import numpy as np

from parts import openings
from shop import letters
from shop.solids import box, lathe

from . import sport_62_things as things
from . import yachts_inside as inside
from .sport_62_plan import BLACK, COGNAC, DOWN, LINER, LOW, NAVY, OAK, OUTER, SAND, STEP, UNDER, WALNUT

BACK, FRONT = -3.36, .2                          # the owner's cabin, from the headboard to the wall with the doors
SIDE, TOP = 1.72, .4                             # the cabinets along her sides: where their faces stand, how high they are
PORT, STARBOARD = -.57, .22                      # the passage
FOOT = DOWN[2] + (DOWN[3] - 1) * DOWN[4]         # where the stair ends
NOSE = 4.0                                       # the door of the bow cabin
WINDOW = (-1.85, .15, .58, 1.34)
SKIN = .1                                        # from her side to the lining
SEAL = [(-.004, .025), (.016, .025), (.016, .02), (-.004, .02)]          # the rubber round her windows: how far into the opening, how far from her side


def cabins(m, h):
    walls(m), sides(m, h), floors(m, h), owner(m), bath(m), lamps(m)


def walls(m):
    """Bulkheads with their doors, the one behind the stair, the shut ones of the other two cabins."""
    z0 = LOW - .02
    box(m, "satin", (-2.3, BACK - .05, z0), (2.3, BACK, UNDER + .02), 0, hide="lrbt", tint=LINER)
    hole = lambda x, w: (x, LOW - .012, x + w, LOW + 1.91)
    things.wall(m, (-2.25, FRONT), (2.25, FRONT), z0, UNDER + .02, [hole(1.67, .8), hole(2.66, .8)])
    with m.along((-2.25, FRONT), (2.25, FRONT)):
        openings.door(m, "door_cabin", .78, 1.9, 1.68, LOW - .006, 0, 92, "Owner's cabin", WALNUT)
    with m.at(mirror=True), m.along((-1.2, FRONT), (1., FRONT)):
        openings.door(m, "door_bath", .76, 1.9, 0, LOW - .006, 0, 92, "Bathroom", WALNUT)
    things.wall(m, (STARBOARD + .05, FRONT + .05), (STARBOARD + .05, NOSE), z0, UNDER + .12, (), .05)          # to starboard of the passage, and under the stair
    box(m, "satin", (PORT - .05, FRONT + .062, z0), (PORT, FOOT - .01, UNDER + .02), 0, hide="bt", tint=LINER)
    with m.along((STARBOARD, 3.5), (STARBOARD, 2.5)):
        things.shut_door(m, .15, .66, LOW, 1.9)
    things.wall(m, (-1.5, NOSE), (STARBOARD + .05, NOSE), z0, UNDER + .12)
    with m.at(0, NOSE, 0):
        things.shut_door(m, -.6, .66, LOW, 1.9)
    with m.along((STARBOARD, 1.9), (STARBOARD, .7)):          # the only picture in the passage
        box(m, "gloss", (.3, -.02, 1.05), (.9, 0, 1.47), .003, hide="f", tint=BLACK), box(m, "smooth", (.33, -.022, 1.08), (.87, -.02, 1.44), 0, hide="f", tint="#f3efe4")
        with m.at(.6, -.0225, 0):
            letters.flat(m, "smooth", [("#23262a", letters.moved(letters.lay("PAYMENT RECEIVED", "plain", .04, fine=.05), 0, 1.36)), ("#a8322a", letters.moved(letters.lay("1 OF 240", "motel", .085, fine=.05), 0, 1.25)),
                                       ("#23262a", letters.moved(letters.lay("THE BANK OF CAYO HUESO|THANKS YOU, CAPTAIN", "plain", .022, fine=.06), 0, 1.15))], 0)


def strip(m, h, y0, y1, low, top, stuff="satin", tint=LINER, off=SKIN):
    """Lining along both her sides between two heights, following her skin."""
    y, k = np.linspace(y0, y1, max(2, int((y1 - y0) / .3) + 1)), np.linspace(0, 1, max(2, int((top - low) / .25) + 1))[:, None]
    z = low + (top - low) * k + 0 * y
    p = np.stack([h.out(y + 0 * z, z) - off, y + 0 * z, z], -1)
    for port in (False, True):
        with m.at(mirror=port):
            m.grid(stuff, p[:, ::-1], tint=tint)


def sides(m, h):
    """Her sides in the cabin: cabinets, a padded band, the windows with their deep reveals."""
    y0, y1, z0, z1 = WINDOW
    for a, b, low, top in ((BACK, y0, TOP, UNDER), (y1, FRONT, TOP, UNDER), (y0, y1, TOP, z0), (y0, y1, z1, UNDER)):
        strip(m, h, a, b, low, top)
    for port in (False, True):
        with m.at(mirror=port):
            cabinet(m, h)
    for s in (-1, 1):                                            # somewhere to sit and watch the fish
        box(m, "canvas", (min(s * 1.73, s * 2.12), -1.75, TOP), (max(s * 1.73, s * 2.12), -.1, TOP + .1), .035, hide="b", tint=COGNAC if s > 0 else SAND)
    reveals(m, h)


def reveals(m, h):
    """The deep frames of the cabin's windows, from behind the pane to the lining, with a black seal all round that is seen from both sides."""
    y0, y1, z0, z1 = WINDOW
    y, ends = np.linspace(y0, y1, 13), np.linspace(z0, z1, 4)
    edge = lambda y, z, off: np.stack([h.out(y, z) - off, y + 0 * z, z + 0 * y], -1)
    for port in (False, True):
        with m.at(mirror=port):
            for z, flip in ((z0, -1), (z1, 1)):
                m.grid("gloss", np.stack([edge(y, z, .007), edge(y, z, SKIN)])[:, ::-flip], tint=WALNUT)
                m.grid("rubber", np.stack([edge(y, z - flip * lap, off) for lap, off in SEAL])[:, ::flip], tint=BLACK)
            for v, flip in ((y0, -1), (y1, 1)):
                m.grid("gloss", np.stack([edge(v, ends, .007), edge(v, ends, SKIN)])[:, ::flip], tint=WALNUT)
                m.grid("rubber", np.stack([edge(v - flip * lap, ends, off) for lap, off in SEAL])[:, ::-flip], tint=BLACK)


def cabinet(m, h):
    """Along her starboard side: a row of low cupboards, a line of light under their top, and the bulkheads behind the lining."""
    x = h.out(np.array([BACK, -2.5, -1.5, -.5, FRONT]), TOP) - SKIN + .02
    for v, flip in ((BACK, -1), (FRONT, 1)):          # the two bulkheads go on behind the lining
        a, b = (h.out(v, z) - .03 for z in (TOP, UNDER))
        m.quads("satin", [[(2.1, v, TOP), (a, v, TOP), (b, v, UNDER), (2.1, v, UNDER)][::flip]], tint=LINER)
    m.grid("gloss", np.stack([np.column_stack([np.full(5, SIDE - .01), [BACK, -2.5, -1.5, -.5, FRONT], np.full(5, TOP)]), np.column_stack([x, [BACK, -2.5, -1.5, -.5, FRONT], np.full(5, TOP)])])[:, ::-1], tint=WALNUT)
    box(m, "satin", (SIDE, BACK, LOW), (SIDE + .03, FRONT, TOP), 0, hide="bt", tint=SAND)
    for v in np.linspace(BACK, FRONT, 6)[1:-1]:
        box(m, "dark", (SIDE - .002, v - .003, LOW + .06), (SIDE + .002, v + .003, TOP - .02), 0, tint=BLACK)
    m.quads("led", [[(SIDE - .008, BACK, TOP - .012), (SIDE - .008, FRONT, TOP - .012), (SIDE + .001, FRONT, TOP - .012), (SIDE + .001, BACK, TOP - .012)][::-1]], tint="#ffdba6")


def floors(m, h):
    y = np.linspace(BACK, FRONT, 5)
    inside.level(m, "smooth", [(SIDE + .02, BACK), (SIDE + .02, FRONT + .02), (-SIDE - .02, FRONT + .02), (-SIDE - .02, BACK)], LOW, tint="#cfc6b6")
    inside.level(m, "teak", [(PORT, FRONT - .0), (STARBOARD, FRONT), (STARBOARD, NOSE), (-1.47, NOSE), (-1.47, FOOT - .01), (PORT, FOOT - .01)], LOW, tint=OAK)
    x = h.out(y, UNDER) - SKIN + .02
    inside.level(m, "satin", np.concatenate([np.column_stack([x, y]), np.column_stack([-x, y])[::-1]]), UNDER, down=True, tint=LINER)
    inside.level(m, "satin", [(PORT, FRONT), (STARBOARD, FRONT), (STARBOARD, STEP), (PORT, STEP)], UNDER, down=True, tint=LINER)
    inside.level(m, "satin", [(-1.5, STEP - .01), (STARBOARD, STEP - .01), (STARBOARD, NOSE), (-1.5, NOSE)], UNDER + .11, down=True, tint=LINER)
    m.quads("satin", [[(PORT - .05, STEP, UNDER), (STARBOARD, STEP, UNDER), (STARBOARD, STEP, UNDER + .12), (PORT - .05, STEP, UNDER + .12)][::-1]], tint=LINER)
    v = np.linspace(FOOT - .01, NOSE, 5)                          # the landing's outer wall leans in with her side
    m.grid("satin", np.stack([np.column_stack([-np.minimum(1.47, h.out(v, z) - .04), v, np.full(5, z)]) for z in (LOW, .2, .8, UNDER + .12)]), tint=LINER)


# what stands in them ------------------------------------------------------------------------------------------

def owner(m):
    """The owner's cabin: a wide bed with its head aft, a padded wall, two lamps, a wardrobe with a mirror, a television that hides in the wall."""
    things.bed(m, 0, BACK + .09, LOW)
    with m.along((1.7, BACK), (-1.7, BACK)):
        box(m, "gloss", (0, -.03, LOW), (3.4, -.001, UNDER - .1), 0, hide="bf", tint=WALNUT)
        for k in range(5):
            box(m, "hide", (.72 + .4 * k, -.085, .3), (1.08 + .4 * k, -.03, 1.1), .02, hide="f", tint=COGNAC)
    for s in (-1, 1):
        box(m, "satin", (s * 1.28 - .36, BACK + .03, .02), (s * 1.28 + .36, BACK + .42, .3), .01, tint=SAND)
        with m.at(s * 1.2, BACK + .2, .3):
            lathe(m, "chrome", [(0, 0), (.07, 0), (.07, .012), (.012, .02), (.012, .2)], seg=12, limit=50, tint="gold"), lathe(m, "lamp" if s > 0 else "led", [(.06, .2), (.11, .2), (.08, .37), (0, .37)], seg=14, limit=50, tint="#ffe2ad")
    box(m, "gloss", (-SIDE, FRONT - .5, LOW), (-.68, FRONT, UNDER), .004, hide="bt", tint=WALNUT)
    m.quads("looking", [[(-SIDE + .05, FRONT - .503, LOW + .08), (-1.22, FRONT - .503, LOW + .08), (-1.22, FRONT - .503, UNDER - .08), (-SIDE + .05, FRONT - .503, UNDER - .08)]], tint="#b4bdc0")
    box(m, "chrome", (-1.18, FRONT - .53, .75), (-1.165, FRONT - .5, 1.05), .003, tint="silver")


def bath(m):
    """A bathroom to starboard of the passage: basin on her side, the toilet, a shower in the forward corner."""
    x0, x1, y0, y1 = STARBOARD + .05, 1.86, FRONT + .05, 2.02
    inside.level(m, "marble", [(x0, y0 - .06), (x1, y0 - .06), (x1, y1), (x0, y1)], LOW + .003, tint="#cfc8bc")
    inside.level(m, "satin", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], UNDER, down=True, tint=LINER)
    for a, b, tint in (((x1, y1), (x1, y0), "#d9d4cb"), ((x0, y1), (x1, y1), "#8f8a84"), ((x0, y0), (x0, y1), LINER)):
        with m.along(a, b):
            long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            m.quads("marble" if tint != LINER else "gloss", [[(0, -.002, LOW), (long, -.002, LOW), (long, -.002, UNDER), (0, -.002, UNDER)]], tint=tint)
    with m.along((x1, 1.15), (x1, y0), LOW):
        things.basin(m, .84, .42)
    with m.at(x0 + .32, y1, LOW):
        things.toilet(m)
    with m.at(x0 + .7, y1, LOW):
        things.shower(m, x1 - x0 - .7, .78)


def lamps(m):
    spots = [(-.9, -2.3), (.9, -2.3), (0, -.5), (-.3, 1.5), (1., .8), (-.6, 3.55)]
    inside.lamps.downlights(m, [(x, y, UNDER + .11 * (y > STEP)) for x, y in spots], .045)
    m.rig(lights=[dict(what="cabin", at=(x, y, UNDER - .1), tint="#ffe0b4") for x, y in spots])

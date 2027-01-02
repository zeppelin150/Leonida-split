"""The house of Dolce Debito, one sheet of black glass over the side decks, and her saloon: dining table and galley aft, sofas, the helm behind the windscreen, a stair down beside it.

One walks in through the sliding door between x = -.3 and .7 and straight on to the helm. The stair to the flybridge stands in a corner of the saloon that is open to the cockpit.
"""
import numpy as np

from parts import helms_more, marine, openings
from shop import letters
from shop.outline import rounded
from shop.solids import beam, box, plate, rod, tube

from . import owned_rooms as own
from . import owned_things as made
from . import sport_62_things as things
from . import yachts_form as form
from . import yachts_inside as inside
from .sport_62_plan import (AFT, BLACK, CEIL, COGNAC, DECK, DOWN, F, FLY, HATCH, HOUSE, LINER, LOFT, LOOK, NAVY, OAK, OUTER, PAINT, RECESS, RIM, ROOM, SAND, STAIR, STEP, UNDER, WALNUT, side)

SILL = [(AFT, 2.3), (1., 2.36), (2.6, 2.64), (9., 2.72)]          # where her paint ends and the black begins
CORNER = .72                                     # the stair's corner begins here
HELM = (.53, 1.9)
SHELF, LEDGE = 2.84, 2.66                        # the shelf under the windscreen: its height, and where it begins
WELL = (DOWN[0] - DOWN[1] / 2, DOWN[0] + DOWN[1] / 2, DOWN[2])          # the hole for the stair down: from x to x, and its after edge


def outside(m):
    ROOM.skin(m, PAINT, top=SILL), ROOM.skin(m, BLACK, "gloss", low=SILL)
    ROOM.lining(m, LINER, low=[(AFT + .07, DECK), (9., DECK)], top=[(AFT + .07, 4.1), (9., 4.1)])
    ROOM.reveals(m, "#3a3633")
    for s in (-1, 1):                                            # the posts beside the after windows
        box(m, "gloss", (min(s * 1.49, s * 1.545), AFT + .06, DECK), (max(s * 1.49, s * 1.545), -4.54, 4.07), 0, hide="tb", tint=BLACK)
    ROOM.panes(m, OUTER, joints=[((y, 2.47), (y, 3.92)) for y in (-3.1, -1.2)] + [((.55, 2.48), (.45, 3.92))], front=[((s * .42, 2.9), (s * .38, 3.92)) for s in (-1, 1)], bar=.035)
    half = np.array([HOUSE.half(AFT, z) - .004 for z in (1.93, 3., 4.1)])
    rim = [*zip(half, (1.93, 3., 4.1)), (1.53, 4.1), (1.56, 1.951), (CORNER + .02, 1.951), (CORNER + .02, 4.1), *zip(-half[::-1], (4.1, 3., 1.93))]          # open to starboard, for the stair
    door = [(-1.44, 1.951), (.67, 1.951), (.67, 3.96), (-1.44, 3.96)]
    with m.at(0, AFT, 0):
        plate(m, "gloss", rim, .07, holes=[door], tint=BLACK)
    with m.at(0, AFT + .005, 0):
        openings.sliding_door(m, "door_saloon", -1.44, .67, F - .004, 3.96, (-.34, .66), outer=OUTER)
    for a in (-.75, .1, .8):                                     # a wiper parked on each front window
        turn = 1 if a < .5 else -1
        x, z = [a - .04, a + .3 * turn, a - .1 * turn, a + .5 * turn], np.array([2.84, 3.1, 3.12, 3.08])
        p = ROOM.spot(ROOM.front(x, z), z, np.array([-.03, -.03, -.014, -.014]))[0]
        marine.pipe(m, p[:2], .009, tint=BLACK), marine.pipe(m, p[2:], .007, tint=BLACK)
    for s in (-1, 1):
        form.handrail(m, [(s * (HOUSE.half(y, 2.4) + .055), y, 2.4) for y in np.linspace(-4.3, 1.4, 6)], .013, off=(-s * .055, 0, 0))


def saloon(m):
    shell(m), corner(m), well(m), galley(m), dining(m), lounge(m), bridge(m), lit(m)


def notched(q):
    """An outline of the room without the stair's corner."""
    q = np.asarray(q)
    keep = q[~((q[:, 0] > .3) & (q[:, 1] < RECESS + .01))]
    return np.concatenate([[(CORNER, AFT + .05), (CORNER, RECESS), (side(3., RECESS, -.03), RECESS)], keep])


def shell(m):
    """Floor and ceiling: teak aft and at the helm, a pale carpet between, panels overhead with lines of light in them."""
    a, b, y = WELL
    aft = notched(ROOM.inner(DECK, -.05, y))
    inside.level(m, "teak", np.column_stack([aft[:, 0], np.maximum(aft[:, 1], AFT + .05)]), F, tint=OAK)
    v = np.linspace(y, STEP + .02, 9)
    inside.level(m, "teak", np.concatenate([[(b, STEP + .02), (b, y)], np.column_stack([side(DECK, v, -.05), v])]), F, tint=OAK)
    m.quads("teak", [[(-side(DECK, y, -.05), y, F), (a, y, F), (a, LEDGE, F), (-side(DECK, LEDGE, -.05), LEDGE, F)]], tint=OAK)
    marine.slab(m, "canvas", rounded(2.5, 2.35, .05, 3, -.2, -1.35), F + .012, .012, .005, under=False, tint="#dcd4c4")
    m.quads("teak", [[(CORNER - .05, AFT - .04, DECK), (1.57, AFT - .04, DECK), (1.57, RECESS + .03, DECK), (CORNER - .05, RECESS + .03, DECK)]], tint="white")          # under the stair
    over = notched(ROOM.inner(CEIL, -.03))
    inside.level(m, "satin", over, CEIL, down=True, tint=LINER)
    for x0, y0, x1, y1 in ((-1.2, -4.5, -1.2, -1.9), (.45, -4.5, .45, -1.3), (-.9, -1.2, .9, -1.2), (.45, -.9, .45, 1.1), (-.95, -.9, -.95, .9)):
        q = [(min(x0, x1) - .012, y0), (max(x0, x1) + .012, y0), (max(x0, x1) + .012, y1 + .024 * (y0 == y1)), (min(x0, x1) - .012, y1 + .024 * (y0 == y1))]
        m.quads("led", [[(*p, CEIL - .004) for p in q[::-1]]], tint="#ffe9c9")
    for y in (-3.2, -1.1, .9):                                   # joints of the ceiling's panels
        w = side(CEIL - .02, y, -.01)
        box(m, "gloss", (-w, y - .012, CEIL - .006), (w if y > RECESS else CORNER, y + .012, CEIL + .002), 0, hide="t", tint=WALNUT)


def lit(m):
    spots = [(-.9, -3.55), (.1, -2.3), (-.3, -.6), (.9, .2), (0, 1.4)]
    inside.lamps.downlights(m, [(x, y, CEIL) for x, y in spots], .05)
    m.rig(lights=[dict(what="cabin", at=(x, y, CEIL - .1), tint="#ffe3bd") for x, y in spots])


# the stair up, the stair down ---------------------------------------------------------------------------------

def corner(m):
    """The corner that the stair to the flybridge takes out of the saloon: ribbed walnut inside, plain black outside. Then the stair itself."""
    x0, x1, top = CORNER - .05, side(2.2, RECESS, -.02), CEIL + .07
    box(m, "gloss", (x0, AFT + .06, DECK), (CORNER, RECESS + .05, top), 0, hide="bt", tint=BLACK), box(m, "gloss", (CORNER, RECESS, DECK), (x1 - .03, RECESS + .05, top), 0, hide="btl", tint=BLACK)
    things.ribs(m, (x0, RECESS + .05), (x0, AFT + .1), F, CEIL, WALNUT)
    x, wide, y0, y1 = STAIR
    things.flight(m, x, y0, y1, DECK, FLY, wide - .08, 11, BLACK, closed=False)
    for s in (-1, 1):                                            # the two strings that carry it
        beam(m, "gelcoat", (x + s * (wide / 2 - .02), y0 - .02, DECK + .1), (x + s * (wide / 2 - .02), y1, FLY - .12), .035, .2, tint=BLACK)
    rise = (FLY - DECK) / 11
    box(m, "teak", (x - wide / 2 + .03, y1 - .19, FLY - rise - .03), (x + wide / 2 - .03, y1 + .05, FLY - rise + .008), 0)          # the last tread runs on under the deck's edge, or the game's collision misses it
    form.banister(m, (x, y0 + .15, DECK + .1), (x, y1 - .1, FLY - .1), -wide / 2 - .05, .85, .016)


def well(m):
    """The stair down to the cabins with a low wall of smoked glass beside it."""
    a, b, y0 = WELL
    _, wide, _, n, go = DOWN
    rise = (F + .15) / n
    for k in range(1, n):
        y, z = y0 + (k - 1) * go, F - k * rise
        box(m, "teak", (a, y - .02, z - .035), (b, y + go - .003, z), .004, hide="lr", tint=OAK), m.quads("satin", [[(b, y, z), (a, y, z), (a, y, z + rise - .01), (b, y, z + rise - .01)]], tint=LINER)
        m.quads("led", [[(a + .06, y - .016, z + rise - .036), (b - .06, y - .016, z + rise - .036), (b - .06, y - .003, z + rise - .036), (a + .06, y - .003, z + rise - .036)][::-1]], tint="#ffe0b0")
    end, low = y0 + (n - 1) * go, -.18
    m.quads("satin", [[(b, end, -.15), (a, end, -.15), (a, end, -.15 + rise), (b, end, -.15 + rise)]], tint=LINER)
    for x, s in ((a, 1), (b, -1)):
        q = [(x, y0 - .002, low), (x, end + .02, low), (x, STEP + .01, UNDER + .1), (x, STEP + .01, F), (x, y0 - .002, F)]
        m.quads("satin", [[q[0], q[1], (x, end + .02, F), q[4]][::s], [(x, end + .02, UNDER - .05), (x, STEP + .01, UNDER - .05), q[3], (x, end + .02, F)][::s]], tint=LINER)
    c = b + .02
    box(m, "gloss", (b, y0 - .04, F), (b + .04, LEDGE + .05, F + .12), .004, hide="b", tint=WALNUT)
    m.both("glass", np.array([[(c, y0, F + .12), (c, LEDGE, F + .12)], [(c, y0, F + .86), (c, LEDGE, F + .86)]]), tint=(.1, .09, .08), fade=.5)
    box(m, "gloss", (b - .005, y0 - .045, F + .86), (b + .045, LEDGE + .05, F + .9), .008, tint=WALNUT)
    rod(m, "chrome", (c, y0 - .02, F), (c, y0 - .02, F + .87), .018, 10, tint="silver")
    # the underside of the shelf and of the foredeck over the stair
    p, q = -side(2.5, LEDGE, -.04), -side(2.12, STEP, -.04)
    m.quads("satin", [[(p, LEDGE, 2.5), (b + .04, LEDGE, 2.5), (b + .04, STEP + .02, 2.1), (q, STEP + .02, 2.1)][::-1]], tint=LINER)
    m.quads("satin", [[(q, STEP - .01, UNDER + .1), (b + .04, STEP - .01, UNDER + .1), (b + .04, STEP - .01, 2.14), (q, STEP - .01, 2.14)]], tint=LINER)
    m.quads("gloss", [[(p, LEDGE, 2.5), (b + .04, LEDGE, 2.5), (b + .04, LEDGE, SHELF), (-side(SHELF, LEDGE, -.04), LEDGE, SHELF)]], tint=BLACK)
    m.both("satin", np.array([[(b + .002, LEDGE, F), (b + .002, STEP + .02, F)], [(b + .002, LEDGE, SHELF - .004), (b + .002, STEP + .02, SHELF - .004)]]), tint=LINER, rim=False)


# the room -----------------------------------------------------------------------------------------------------

def galley(m):
    """A galley along the starboard side: the tall refrigerator beside the stair, a worktop with sink and hob, the note on the door."""
    back, y0, y1, y2 = side(2.3, -2.), RECESS + .05, RECESS + .69, -.95
    with m.along((back, y1), (back, y0), F):
        long = y1 - y0
        box(m, "satin", (0, -.6, .05), (long, .004, 1.98), .004, hide="b", tint=SAND), box(m, "dark", (.02, -.56, 0), (long - .02, 0, .05), 0, hide="bt")
        for a, b in ((.07, 1.2), (1.215, 1.96)):
            box(m, "gloss", (.008, -.622, a), (long - .008, -.6, b), .004, hide="f", tint=WALNUT)
        rod(m, "chrome", (.06, -.65, .5), (.06, -.65, 1.1), .009, 7, tint="silver"), rod(m, "chrome", (.06, -.65, 1.3), (.06, -.65, 1.7), .009, 7, tint="silver")
        with m.at(.36, -.6235, 1.47, lean=-3):
            box(m, "smooth", (-.1, 0, -.085), (.1, .0015, .085), 0, hide="f", tint="#f6e7a0")
            letters.flat(m, "smooth", [("#2c3f6b", letters.lay("PAY BERTH|(AGAIN)", "marker", fit=(.15, .08), fine=.06))], -.001)
    with m.along((back, y2), (back, y1), F):
        long = y2 - y1
        hole = (1.15, -.46, 1.55, -.14)
        things.carcass(m, long, .56)
        made.cupboards(m, 0, long, .56, high=.88, tint=SAND, knobs="chrome", panels=False, width=.6, drawers=(1,))
        made.top(m, 0, long, .59, .88, "marble", "#d9d4cb", hole=hole), made.sink(m, hole, .915, tint="#b9bdbd", stuff="steel", tap="chrome", tall=.28)
        box(m, "smoked", (.25, -.5, .915), (.83, -.1, .92), 0, hide="b", tint="#0c0d0f")
        for x, y in ((.41, -.2), (.41, -.4), (.67, -.3)):
            tube(m, "smooth", [(x + .07 * np.cos(t), y + .07 * np.sin(t), .9212) for t in np.linspace(0, 2 * np.pi, 15)], .0012, 3, end="none", tint="#8d9294")
        things.espresso(m, 1.0, -.2, .915)
        things.bowl_of(m, 1.72, -.3, .915, "orange")
    strip = np.linspace(y1, y2, 6)
    m.grid("marble", np.array([[(back + .002, y, F + .912), (side(2.9, y, -.03), y, F + .912)] for y in strip]), tint="#d9d4cb")


def dining(m):
    """A round marble table for four by the port window."""
    x, y = -.93, -3.6
    things.round_table(m, x, y, F, .47, .74)
    for a in (-90, 5, 90):
        things.tub_chair(m, x + .78 * np.cos(np.radians(a)), y + .78 * np.sin(np.radians(a)), F, a + 90, COGNAC)
    things.glasses(m, [(x + .2, y - .15), (x - .2, y + .2)], F + .742)
    own.bowl(m, x, y, F + .742, .14, .06, NAVY, "#d9a441")


def lounge(m):
    """A sofa to port, a table with the only book aboard, a sideboard with the television to starboard."""
    form.settee(m, (-.7, -2.45), (-.7, -.44), F, .76, SAND, "#3b3430", back=.36, high=.42, cut=.67, pillows=((.3, COGNAC), (.7, NAVY), (1.7, "white")))
    box(m, "hide", (-1.5, -.43, F), (-.68, -.36, F + .62), .03, hide="b", tint=COGNAC)
    things.coffee_table(m, -.24, -1.4, F + .012)
    with m.at(-.24, -1.27, F + .375, turn=80):
        box(m, "smooth", (-.16, -.12, 0), (.16, .12, .03), .003, tint=NAVY)
        with m.at(0, 0, .0306, tip=-90):
            letters.flat(m, "smooth", [("#f2c14b", letters.lay("HOW TO DRIVE|A YACHT", "plain", fit=(.26, .1), fine=.05)), ("white", letters.moved(letters.lay("VOLUME 1 OF 9", "plain", .016, fine=.07), 0, -.085))], -.0006)
    back = side(2.2, -.2)
    with m.along((back, .62), (back, -.9), F):
        box(m, "gloss", (0, -.4, .1), (1.52, 0, .46), .006, hide="b", tint=WALNUT), box(m, "dark", (.03, -.36, 0), (1.49, 0, .1), 0, hide="bt")
        for x in (.507, 1.013):
            box(m, "dark", (x - .002, -.402, .12), (x + .002, -.395, .45), 0, tint=BLACK)
        box(m, "plastic", (.18, -.2, .48), (1.34, -.17, 1.13), .006, tint="#0c0d0f"), box(m, "chrome", (.6, -.24, .46), (.92, -.12, .48), .003, tint="silver")
        m.quads("led", [[(.2, -.2015, .5), (1.32, -.2015, .5), (1.32, -.2015, 1.11), (.2, -.2015, 1.11)]], tint="#14242f")
        things.evening(m, .76, .8, -.2035, 1.1, .6)


def bridge(m):
    """The lower helm with two seats, the second outboard so that the way to the wheel stays free, the shelf under the windscreen as far as the glass, a card with advice."""
    x, y = HELM
    helms_more.station(m, 1, x, y, F, -.76, .68, name="Saloon helm", places=2, wide=.56, beside=.28, look=LOOK)
    line = ROOM.inner(SHELF, -.05)
    fore = line[line[:, 1] > LEDGE]
    w = side(SHELF, LEDGE, -.05)
    inside.level(m, "hide", np.concatenate([[(w, LEDGE)], fore, [(-w, LEDGE)]]), SHELF, tint=LOOK.skin)
    for a, b in ((x + .68, side(2.3, 2.3, -.05)), (WELL[1] + .04, x - .76)):          # what is left open beside the dashboard
        box(m, "gloss", (a, y + .34, F), (b, y + .37, SHELF), 0, hide="b", tint=BLACK), m.quads("hide", [[(a, y + .34, SHELF), (b, y + .34, SHELF), (b, LEDGE + .01, SHELF), (a, LEDGE + .01, SHELF)]], tint=LOOK.skin)
    with m.at(-.48, y + .338, F + .74):
        box(m, "gloss", (-.13, -.004, -.05), (.13, 0, .05), 0, hide="f", tint="#c9a24a")
        letters.flat(m, "smooth", [(BLACK, letters.lay("IN AN EMERGENCY|LOOK CONFIDENT", "plain", fit=(.22, .06), fine=.05))], -.0045)


def soffit(m, hole):
    """The underside of the flybridge all round the house, warm wood over the cockpit."""
    inside.level(m, "gelcoat", RIM.rim(LOFT), LOFT, holes=[hole], down=True, tint="#e6e0d6")
    for x0, x1, y0, y1 in ((-1.75, hole[0][0] - .01, -7., -4.95), (hole[0][0] - .01, 1.75, -7., hole[0][1] - .03)):
        form.soffit(m, x0, y0, x1, y1, LOFT - .002, (), round((x1 - x0) / .13), OAK)
    spots = [(-1.2, -6.4), (.3, -6.4), (-1.2, -5.4), (.3, -5.4)]
    inside.lamps.downlights(m, [(x, y, LOFT - .019) for x, y in spots[1:3]], .05), inside.lamps.downlights(m, [(x, y, LOFT - .019) for x, y in spots[::3]], .05, lights=False)
    m.rig(lights=[dict(what="deck", at=(x, y, LOFT - .1), tint="#ffe3bd") for x, y in spots])

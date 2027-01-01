"""What is kept at the Dry Storage Company: two long racks of other people's boxes, a skiff on trestles that will be ready next month, a motor car under its cover,
nets hung up to dry, and everything a fisherman's widow could not throw away.

z counts from the floor.
"""
import numpy as np

from parts import cloth, games, household, household_more, hulls_more, lamps, machines, marine_more, signs, signs_more, trades, wheels, wheels_more, yard_more
from shop.solids import beam, box, lathe, rod, tube


BLUE, ORANGE = "#2f5f86", "#c9662b"
CARD = ("#b08a5c", "#a67f52", "#bb9868", "#9c7850")
SHELVES = (.12, 1.7, 3.3)


def goods(m):
    for x, spots in ((-1.6, -1), (3.2, 1)):
        rack(m, x, spots)
    skiff(m), bay(m), car(m), corner(m), nets(m), wall(m)


# racks --------------------------------------------------------------------------------------------------------

def rack(m, x, side, y0=-8., y1=3.4, half=.55):
    """Uprights of punched blue steel, orange beams, decks of boards, and on them whatever the years have brought."""
    posts = np.linspace(y0, y1, 5)
    for y in posts:
        for s in (-1, 1):
            box(m, "steel", (x + s * half - .045, y - .04, 0), (x + s * half + .045, y + .04, 4.5), bevel=0, hide="b", tint=BLUE), box(m, "steel", (x + s * half - .08, y - .07, 0), (x + s * half + .08, y + .07, .012), bevel=0, hide="b", tint=BLUE)
        for z in (.5, 1.7, 2.9):
            beam(m, "steel", (x - half, y, z), (x + half, y, z + 1.0), .035, .03, bevel=0, tint=BLUE), beam(m, "steel", (x - half, y, z), (x + half, y, z), .035, .03, bevel=0, tint=BLUE)
    for z in SHELVES:
        for s in (-1, 1):
            box(m, "steel", (x + s * half - .03, y0, z - .11), (x + s * half + .03, y1, z), bevel=0, tint=ORANGE)
        box(m, "ply", (x - half + .03, y0, z - .02), (x + half - .03, y1, z + .012), bevel=0, tint="#c2a77c")
        for a, b in zip(posts, posts[1:]):
            load(m, x, a + .1, b - .1, z + .012, half)
    with m.along((x + .6, y1), (x - .6, y1)):
        signs_more.notice(m, "danger", .6, 2.2, .24, "plate", rust=.1)
    with m.at(x, y1 + .045, 2.3):
        box(m, "paint", (-.24, -.012, 0), (.24, .0, .4), bevel=0, tint="#f1ecdd")
        with m.along((.24, .001), (-.24, .001)), m.at(0, 0, .2):
            letter(m, "A" if side < 0 else "B")


def letter(m, text):
    signs.lettered(m, ((text, "block", "navy", 0, 0, .3, .28),), .46, .38, None, "#f1ecdd", thick=.012, back=True)


def load(m, x, a, b, z, half):
    """One bay of a shelf, filled from one end to the other; every thing knows how much room it needs."""
    y = a
    while y < b - .5:
        kind = m.pick(("box", "box", "box", "box", "crates", "trunk", "fish", "coil", "bins", "net", "paint"))
        wide = THINGS[kind][0]
        if y + wide > b:
            kind, wide = "box", min(.55, b - y)
        with m.at(x, y + wide / 2, z):
            THINGS[kind][1](m, half)
        y += wide + m.rnd(.03, .12)


def boxes(m, half):
    """Two stacks of cartons back to back, taped, one open now and then."""
    for s in (-1, 1):
        z = 0
        for _ in range(m.dice.integers(1, 4)):
            w, d, h = m.rnd(.2, .27), m.rnd(.19, .25), m.rnd(.26, .44)
            if z + h > 1.25:
                break
            carton(m, s * .27, 0, z, w, d, h, m.rnd(-6, 6), s)
            z += h


def carton(m, x, y, z, w, d, h, turn, s):
    """A box of brown board with its tape and a label on the side one reads."""
    with m.at(x, y, z, turn=turn):
        box(m, "smooth", (-w, -d, 0), (w, d, h), bevel=0, tint=m.pick(CARD), vary=.06)
        m.quads("plastic", [[(-w - .0, -.03, h + .002), (w, -.03, h + .002), (w, .03, h + .002), (-w, .03, h + .002)]], tint="#c9a878")
        x = s * (w + .002)
        m.quads("smooth", [[(x, -.09 * s, h * .45), (x, .09 * s, h * .45), (x, .09 * s, h * .72), (x, -.09 * s, h * .72)]], tint=m.pick(("#eee8d8", "#e2c9a0", "#c9573f", "#9fc0c4")))


def crates(m, half):
    for s in (-1, 1):
        household.crate(m, s * .27, 0, 0, 90, .71, .4, .33, lid=m.chance(.6))
    if m.chance(.5):
        household.crate(m, .27, 0, .345, 94, .71, .4, .33, m.pick(("#8fb0a0", "#d8c4a0")))


def trunk(m, half):
    """A tin trunk with a label from a ship."""
    tint = m.pick(("#3a5f6b", "#6b3a30", "#3f5a3a"))
    box(m, "paint", (-.42, -.28, 0), (.42, .28, .36), bevel=.02, tint=tint), box(m, "paint", (-.43, -.29, .27), (.43, .29, .31), bevel=.006, tint="#c9a04a")
    for s in (-.34, 0, .34):
        for x in (-.425, .42):
            box(m, "brass", (x, s * .75 - .02, .2), (x + .005, s * .75 + .02, .37), bevel=0, tint="gold")
    cloth.dropped(m, .05, 0, .365, .5, .4, "plain", m.pick(("#b9a581", "#8fa9a0", "#c9785e")), 20, .6)


def fish(m, half):
    for k in range(m.dice.integers(2, 5)):
        for s in (-1, 1):
            paint = m.pick(("blue", "#d9743c", "white", "#3f8f6a"))
            marine_more.fishbox(m, s * .26, 0, .29 * k, .6, .42, .27, 90 + m.rnd(-4, 4), paint)
            m.quads("plastic", [[(s * .26 - .18, .26, .29 * k), (s * .26 + .18, .26, .29 * k), (s * .26 + .18, -.26, .29 * k), (s * .26 - .18, -.26, .29 * k)]], tint=paint)


def coils(m, half):
    """One rope coiled down towards each side, six turns high."""
    wall = [(.205, 0), (.23, .025), (.208, .05), (.226, .075), (.2, .1), (.215, .125), (.185, .15), (.14, .152), (.12, .12), (.115, 0)]
    for s in (-1, 1):
        lathe(m, "rope", wall, s * .27, m.rnd(-.02, .02), 0, 14, limit=80, tint=m.pick(("#e6dcc0", "#c9743c", "#3f7f6a", "#d9c8a4")))


def bins(m, half):
    for s in (-1, 1):
        for k in range(2):
            household.plastic_crate(m, s * .28, 0, .255 * k, 90, m.pick(("red", "yellow", "#3f8f6a", "#2f5f86")), bottles=0)


def net(m, half):
    cloth.cushion(m, 0, 0, 0, .95, .7, .42, "burlap", m.pick(("#5d6b4a", "#8a7a5c", "#3a5f6b")), soft=.5, pinch=.05)
    tube(m, "rope", [(-.3, -.36, .02), (-.3, -.2, .36), (-.3, .2, .36), (-.3, .36, .02)], .012, 5, tint="#d9c8a4"), tube(m, "rope", [(.3, -.36, .02), (.3, -.2, .36), (.3, .2, .36), (.3, .36, .02)], .012, 5, tint="#d9c8a4")


def paint(m, half):
    for k in range(7):
        x, y = -.36 + .24 * (k % 4), -.13 + .26 * (k // 4)
        rod(m, "steel", (x, y, 0), (x, y, .21), .09, 12, tint="#a9afb1"), rod(m, "paint", (x, y, .03), (x, y, .17), .0915, 12, end="none", tint=m.pick(("#2f7f86", "#d9743c", "#f1ecdd", "#8c2f2b", "#2f4f86", "#e0b45a")))


THINGS = dict(box=(.52, boxes), crates=(.72, crates), trunk=(.6, trunk), fish=(.7, fish), coil=(.5, coils), bins=(.55, bins), net=(.75, net), paint=(.55, paint))


# the floor ----------------------------------------------------------------------------------------------------

def skiff(m):
    """Somebody's skiff on two trestles, one strake new, her motor on a stand, shavings under her."""
    with m.at(-10.9, 3.4):
        for y in (-1.5, 1.4):
            for s in (-.62, .62):
                beam(m, "bare", (s - .14, y - .1, 0), (s, y, .62), .07, .045, bevel=0, tint="#c2a77c"), beam(m, "bare", (s + .14, y + .1, 0), (s, y, .62), .07, .045, bevel=0, tint="#c2a77c")
            box(m, "bare", (-.95, y - .05, .6), (.95, y + .05, .7), bevel=.004, tint="#c2a77c")
        box(m, "bare", (-.3, 1.36, .7), (.3, 1.44, .735), bevel=0, tint="#c2a77c")          # a slip of wood where her keel rises
        with m.at(0, 0, .776):
            hulls_more.skiff(m, 5.6, 1.7, "#4f9a94", "#e9d9b0", "white", bare=(2, True), age=.6)
        for k in range(26):
            x, y = m.rnd(-1.1, 1.3), m.rnd(-2.4, 2.4)
            with m.at(x, y, .006, turn=m.rnd(0, 360)):
                m.quads("bare", [[(-.05, -.012, 0), (.05, -.012, .003), (.05, .012, .004), (-.05, .012, 0)]], tint="#d9bf8f")
    motor(m, -12.1, -1.2, 90), motor(m, -12.1, -2.2, 90, "#2c6e8a")
    with m.at(-9.35, 6.9):
        household.pail(m, 0, 0, 0, 0, "#8c2f2b"), cloth.dropped(m, .5, .2, .002, .5, .4, "plain", "#c9785e", 20, .9), rod(m, "steel", (.3, -.3, 0), (.3, -.3, .2), .09, 12, tint="#2f7f86")


def motor(m, x, y, turn, tint="#3a3f42"):
    """An outboard clamped to a stand of timber."""
    with m.at(x, y, 0, turn=turn):
        for s in (-.25, .25):
            beam(m, "bare", (s, -.35, 0), (s, 0, .95), .07, .045, bevel=0, tint="#b0966e"), beam(m, "bare", (s, .4, 0), (s, .02, .95), .07, .045, bevel=0, tint="#b0966e")
        box(m, "bare", (-.33, -.03, .72), (.33, .03, .97), bevel=0, tint="#b0966e")
        marine_more.outboard(m, 0, -.03, .97, False, tint)


def bay(m):
    """Goods on pallets that came today, a sack truck, and the drums by the door."""
    for k, x in enumerate((-6.9, -4.1)):
        household.pallet(m, x, 1.75, 0, 2 - 5 * k)
        with m.at(x, 1.75, .145):
            (sacking, cartons)[k](m)
    jack(m, -6.1, -1.3, 20), household.pallet(m, -6.02, -1.52, .11, 20)
    with m.at(-6.02, -1.52, .255, turn=20):
        cartons(m)
    machines.sack_truck(m, -2.85, 5.6, 0, 200, "#b3372c"), yard_more.drums(m, 4, -11.9, 8.6, 0, 2, ("#2f5f86", "#3f6a5c", "#b3372c", "#c9a13a"))
    household.broom(m, -12.5, 1.0, 0, 90, 12), lamps.hurricane(m, -7., 1.6, .92, 0, "red", lights=False)


def jack(m, x, y, turn):
    """A hand pallet truck that somebody has left under his load: two forks, a pump, a long handle tipped back."""
    with m.at(x, y, 0, turn=turn):
        for s in (-.2, .2):
            box(m, "paint", (s - .08, -.6, .06), (s + .08, .62, .11), bevel=.004, tint="#c9662b"), rod(m, "rubber", (s - .05, -.48, .045), (s + .05, -.48, .045), .045, 9)
        box(m, "paint", (-.28, .6, .05), (.28, .72, .42), bevel=.01, tint="#c9662b"), rod(m, "rubber", (-.09, .8, .09), (.09, .8, .09), .09, 12), rod(m, "steel", (0, .78, .1), (0, .78, .55), .045, 9, tint="#8d9193")
        rod(m, "paint", (0, .8, .5), (0, 1.12, 1.2), .02, 7, tint="#2a2c2e"), rod(m, "rubber", (-.2, 1.13, 1.22), (.2, 1.13, 1.22), .018, 7)


def sacking(m):
    """Sacks of coffee laid across each other, a tarpaulin half over them."""
    for layer in range(3):
        for k in range(3):
            a = (-.38 + .38 * k, 0) if layer % 2 == 0 else (0, -.32 + .32 * k)
            cloth.cushion(m, *a, .24 * layer, .42 if layer % 2 == 0 else .98, .9 if layer % 2 == 0 else .36, .27, "burlap", "#c9b083", soft=.45, pinch=.03)


def cartons(m):
    for layer in range(3):
        for a in (-.29, .29):
            for b in (-.24, .24):
                if layer < 2 or a < 0:
                    carton(m, a, b, .36 * layer, .28, .23, .355, m.rnd(-2, 2), 1 if a > 0 else -1)


def car(m):
    """A motor car under its cover since her owner went to sea; he still pays."""
    wheels_more.covered_car(m, 8.9, -3.6, 0, 92, "#b9b3a2")
    for x in (6.35, 11.4):
        household.crate(m, x, -5.3, 0, 12, lid=True)
    yard_more.tyres(m, 3, 12., -5.3, 0, tints=None), trades.bale(m, 12.0, -1.9, 0, 80)


def corner(m):
    """The back of the store: traps to the ceiling, floats, nets that wait for hands, a bicycle, a machine that takes coins."""
    marine_more.traps(m, 10.9, -8.5, 0, 4, 1, 3, 0), marine_more.traps(m, 6.9, -8.8, 0, 2, 1, 3, 4)
    yard_more.reel(m, 5.1, -8.7, 0, .62, .6, False, 0, "#c9743c"), marine_more.anchor(m, -4.1, -8.9, 0, 1.0, stands=False)
    wheels.bicycle(m, -3.6, -6.9, 0, 82, "#c9573f", "cruiser", basket=None)
    games.arcade(m, .8, -9.1, 0, 0, "CRAB RUSH")
    with m.at(-6.6, -9.7, 0, turn=180):          # with their open side to the wall
        household.gas_bottles(m, n=2)


def nets(m):
    """Nets hauled up under the trusses to dry, and planks laid across the lower chords."""
    for x, y, tint in ((6.6, 1.2, "#7f9c8c"), (12., 1.1, "#8c7a5c")):
        marine_more.trawl(m, x, y, 5.7, 2.6 if x < 7 else 3.2, .4, tint)
    with m.at(0, 0, 6.455):
        for y in (.6, .95, 1.25):
            box(m, "bare", (-10.9, y, 0), (-6.4, y + .22, .05), bevel=0, tint="#c2a77c")


def wall(m):
    """Along the walls: buoys on hooks, oars, ropes in hanks, a lifebuoy with a name nobody knows."""
    with m.along((-12.7, -9.7), (-12.7, 9.7)):          # x = y + 9.7
        household_more.oars(m, 12.6, 3.0)
        for k in range(6):
            marine_more.hank(m, 8.1 + .42 * k, 2.2, 0, .6, 4, .014, ("#d9c8a4", "#c9743c", "#3f7f6a", "#d9c8a4", "#3a5f86", "#e6dcc0")[k])
        box(m, "bare", (7.8, -.03, 2.18), (10.5, 0, 2.26), bevel=0, hide="f", tint="#9a7a58")
        household.floats(m, 15.6, 2.9, 8, 1.8, light=True)
    with m.along((-12.7, 9.7), (-9.1, 9.7)):
        household.floats(m, 1.8, 2.8, 6, 1.6, light=True)
    with m.along((12.7, 2.0), (12.7, -9.7)):          # x = 2 - y
        for k in range(4):
            marine_more.hank(m, 1. + .5 * k, 2.1, 0, .7, 4, .014, ("#3f7f6a", "#d9c8a4", "#c9743c", "#d9c8a4")[k])
        box(m, "bare", (.6, -.03, 2.08), (2.9, 0, 2.16), bevel=0, hide="f", tint="#9a7a58")

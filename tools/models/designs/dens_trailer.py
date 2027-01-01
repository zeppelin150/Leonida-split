"""The pickpockets' trailer: a single-wide of 1973 in cream and harvest gold that stopped rolling long ago. Its skirt is made of whatever was the right size, its
porch of pallets. This is not just where they sleep, it is their school: on the porch stands the dummy that every new one practises on, in a tourist's shirt and
straw hat, with little bells sewn to all its pockets. Who takes the wallet and doesn't ring, may go to Duval Street. The inside is in dens_den.py.
"""
import math

import numpy as np

from parts import cloth, fittings, gardens, lamps, porch, props, rooftop, rooms, signs_more, steel_more, wear
from parts.household import gas_bottles, pallet
from parts.resort import beach_bag, suitcase
from parts.signs import lettered
from parts.wheels import trolley
from parts.windows import Window
from parts.windows import cooler as cooler_unit
from shop.solids import beam, box, lathe, plate, rod, tube

from . import dens_den
from .dens_loot import CARDS, wallet

HALF, END, FLOOR, TOP, RIDGE, LOW = 1.8, 7., .75, 3.25, 3.62, .58
CREAM, GOLD, BROWN, METAL = "#d9d0b4", "#b48b4a", "#6b4428", "#a9aca8"
DOOR = (6.5, FLOOR - .04, 7.5, 2.8)          # in the frame of the right wall: along, up


def trailer(m):
    m.under = "chips"
    right, left = ((HALF, -END), (HALF, END)), ((-HALF, END), (-HALF, -END))
    with m.along(*right):
        side(m, 14., [(3.2, 1.6, pane("dark")), (10.6, 1.6, pane("blind"))], DOOR), doorway(m), on_the_right(m)
    with m.along(*left):
        side(m, 14., [(4.4, 1.6, pane("sheer")), (10.8, 1.6, pane("drapes", cooler=True))]), on_the_left(m)
    with m.along((HALF, END), (-HALF, END)):
        side(m, 3.6, [(1.8, 1.45, pane("drapes", 1.9, 1.15))]), nose(m)
    with m.along((-HALF, -END), (HALF, -END)):
        side(m, 3.6, [(.95, 1.9, pane("dark", .6, .6))]), rear(m)
    roof(m), skirting(m), porch_of_pallets(m), dummy(m), around(m)
    dens_den.den(m)


def pane(room, w=1.2, h=.9, cooler=False):
    """A window of aluminium with glass slats, half of them cranked open for good."""
    return Window(w, h, "jalousie", trim=METAL, sash=METAL, case="wood", wide=.05, room=room, age=.8, extra=cooler_unit if cooler else None)


# the body -----------------------------------------------------------------------------------------------------

def side(m, long, things, door=None):
    """Ribbed aluminium in three colours: gold below, a brown stripe, cream above; rails along foot and top."""
    holes = [u.hole(x, z) for x, z, u in things] + [door] * (door is not None)
    sheets(m, long, holes), rusty(m, long, things, holes)
    for x, z, u in things:
        with m.at(x, -.03, z):
            u.draw(m)
        wear.stain(m, "rustrun", x + m.rnd(-.4, .4), z - .04, .3, .6, .7, y=-.036)
    rails(m, long, [(door[0], door[2])] if door else [])
    wear.band(m, "splash", .05, long - .05, LOW, .9, .8, y=-.03, holes=holes), wear.band(m, "streaks", .05, long - .05, TOP - .08, 1.1, .85, y=-.03, holes=holes)


def sheets(m, long, holes):
    """The sheets of one wall in their three colours."""
    for z0, z1, tint, dents, age in ((LOW, 1.42, GOLD, .35, .5), (1.42, 1.54, BROWN, .5, 0), (1.54, TOP, CREAM, 0, 0)):          # rust climbs from the foot, not from a stripe
        mine = [(h[0], max(h[1], z0), h[2], min(h[3], z1)) for h in holes if h[1] < z1 - .01 and h[3] > z0 + .01]
        steel_more.sheeting(m, 0, long, z0, z1, "rib", mine, tint=tint, stuff="seam", age=age, dents=dents, screws=0, back=None)
    for a, b in wear.free(0, long, [(h[0], h[2]) for h in holes if h[1] < 1.6]):          # behind the brown stripe: its dents are not those of the sheets above and below
        m.quads("seam", [[(a, .03, 1.14), (b, .03, 1.14), (b, .03, 1.58), (a, .03, 1.58)]], tint="#3f2414")


def rusty(m, long, things, holes):
    """Rust where water stands: in one or two lower corners of each window, and under a joint of the roof rail that leaks."""
    for k, (x, z, u) in enumerate(things):
        for s in ((-1,), (1,), (-1, 1))[k % 3]:
            a = x + s * (u.w / 2 + .05)
            wear.patches(m, "rustspots", a - .32, a + .32, z - .5, z + .3, .45, y=-.034, holes=holes, cut=.16, runs_on="lrtb")
    for x in (long * .29, long * .83) if long > 5 else ():
        wear.patches(m, "rustspots", x - .55, x + .55, TOP - .6, TOP - .04, .42, y=-.034, holes=holes, cut=.16, runs_on="lrb")
        wear.stain(m, "rustrun", x, TOP - .2, .45, 1.1, .6, y=-.036)


def rails(m, long, gaps):
    """Rails along foot and top, and on the long walls a post at each corner."""
    for z, h, out, free in ((LOW - .05, .1, .045, gaps), (TOP - .06, .1, .05, [])):
        for a, b in wear.free(0, long, free):
            box(m, "steel", (a - .02, -out, z), (b + .02, 0, z + h), bevel=.008, cut=1.5, hide="f", tint=METAL)
    for x in (0, long) if long > 5 else ():
        box(m, "steel", (x - .045, -.045, LOW - .04), (x + .045, .02, TOP), bevel=.012, cut=1.2, hide="b", tint=METAL)


def doorway(m):
    """The frame of the door and a step plate. The leaf is hung by the game."""
    x0, z0, x1, z1 = DOOR
    for a, b in ((x0 - .05, x0 + .004), (x1 - .004, x1 + .05)):
        box(m, "steel", (a, -.05, z0), (b, .13, z1 + .05), bevel=.006, tint=METAL)
    box(m, "steel", (x0 - .05, -.05, z1 - .004), (x1 + .05, .13, z1 + .05), bevel=.006, hide="lr", tint=METAL)
    box(m, "tread", (x0, -.07, FLOOR - .04), (x1, .13, FLOOR + .006), bevel=0, tint="#8f9492")


def on_the_right(m):
    """A lamp, a number, the paper from the landlord, a dish."""
    lamps.bulkhead(m, 7.75, -.03, 2.62, age=.8), fittings.house_number(m, 7.95, -.035, 2.15, "7", .17, "charcoal", "plate", "#d9cfa8")
    signs_more.notice(m, "notice", 8.0, 1.75, .24, hold="paper", y=-.035)
    with m.at(9.1, -.04, 2.75):
        rooftop.dish(m, .3, wall=True)


def on_the_left(m):
    """What a trailer has on the side nobody looks at: the meter, pipes, a flue, a split on two blocks."""
    fittings.meter(m, 7.4, -.03, 1.5, top=3.5, foot=.1), fittings.vent(m, 8.8, -.03, 1.1, .4, .4, "louvre", "#8d9294", .9)
    rooftop.split(m, 2.1, .26, wall=False)          # on the ground: on the wall its pipes would run into the earth
    for s in (-.27, .27):
        box(m, "cement", (2.1 + s - .1, -.42, 0), (2.1 + s + .1, -.03, .2), bevel=.01, hide="b", tint="#a9a69c")
    tube(m, "zinc", [(9.6, 0, 2.3), (9.6, -.16, 2.3), (9.6, -.18, 2.5), (9.6, -.18, 3.8)], .055, 9), lathe(m, "zinc", [(.055, 3.8), (.12, 3.82), (0, 3.92)], 9.6, -.18, seg=9)
    wear.stain(m, "soot", 9.6, 2.9, .9, .9, .6, y=-.036)
    for x in (11.9, 12.2):
        tube(m, "plastic", [(x, -.02, .75), (x, -.1, .7), (x, -.1, -.05)], .045 if x < 12 else .02, 7, tint="#d8d4c8")
    gardens.weeds(m, 14, .6, plain=True)


def nose(m):
    """The end to the street: its bay window under a little roof of tin, and two lights of which one works."""
    box(m, "steel", (.7, -.42, 2.72), (2.9, 0, 2.76), bevel=.005, hide="f", tint=GOLD)
    for x in (.75, 2.85):
        rod(m, "steel", (x, -.4, 2.72), (x, -.03, 2.45), .01, 5, tint=METAL)
    signs_more.notice(m, "no_parking", 3.2, 1.9, .34, hold="plate", y=-.035)
    for x in (.3, 3.3):
        box(m, "plastic", (x - .07, -.06, 2.98), (x + .07, -.03, 3.05), bevel=.008, tint="#d9822e")
    gardens.weeds(m, 3.6, .5, plain=True)


def rear(m):
    """The drawbar it came on, rust all over, with the gas on it."""
    for s in (-1, 1):
        beam(m, "rust", (1.8 + s * .7, .2, .5), (1.8, -.62, .42), .07, .12, bevel=.006)
    lathe(m, "rust", [(0, 0), (.06, 0), (.07, .05), (.05, .13), (0, .15)], 1.8, -.63, .36, 10), rod(m, "rust", (1.8, -.5, -.05), (1.8, -.5, .62), .03, 8), box(m, "cinder", (1.6, -.64, -.02), (2., -.36, .12), bevel=.008)
    gas_bottles(m, 2.65, -.33, 0, 2, cage=False, tint="#c9c5b8"), gardens.weeds(m, 3.6, .7, plain=True)


# the roof -----------------------------------------------------------------------------------------------------

def height(x):
    """The roof is bowed like the lid of a trunk."""
    return TOP + .03 + (RIDGE - TOP) * (1 - (x / (HALF + .1)) ** 2)


def roof(m):
    """Tin, painted silver and painted silver again, held down by tyres, with an aerial and the cooler."""
    xs, ys = np.linspace(HALF + .1, -HALF - .1, 11), np.linspace(-END - .1, END + .1, 17)
    m.grid("seam", [[(x, y, height(x) + m.rnd(-.008, .008)) for x in xs[::-1]] for y in ys], tint="#b9b8b0")
    seams(m, xs, ys[1::2])
    for s in (-1, 1):
        roof_edge(m, s)
    for x, y, t in ((-1.0, -5.1, 0), (.9, -3.4, 30), (-.7, .9, 60), (1.0, 2.6, 10), (-1.1, 4.9, 80)):
        slope = math.degrees(math.atan(-2 * (RIDGE - TOP) * x / (HALF + .1) ** 2))
        with m.at(x, y, height(x) + .005, lean=-slope):
            rooftop.tyre(m, turn=t), lathe(m, "rubber", [(.187, .115), (.187, .065)], seg=14, tint="#2b2a28")          # the shared one is open along its inside
    with m.at(.1, -1.3, height(.1) - .02):
        cooler_box(m)
    with m.at(0, 4., height(0) - .02):
        rooftop.aerial(m, 1.3, on="seam")
    for x, y, r, long in ((.55, -.4, .3, 2.1), (-.5, -3.5, .34, 1.3), (.2, 5.25, .26, 2.6), (-1.2, 2.2, .24, 1.2)):
        tar(m, x, y, r, long)


def seams(m, xs, ys):
    """The strips over the joints of the tin, with edges, which one sees from the ground against the sky."""
    for y in ys:
        net = [[(x, y + d, height(x) + up) for x in xs[::-1]] for d, up in ((-.046, -.012), (-.04, .016), (.04, .016), (.046, -.012))]
        for a, b in zip(net, net[1:]):
            m.grid("seam", [a, b], tint="#8f8d86")


def roof_edge(m, s):
    """The gable at one end and the gutter along one side."""
    bow, cuts = np.linspace(HALF + .1, -HALF - .1, 11), np.linspace(-END - .05, END + .05, 9)
    with m.at(0, s * (END + .066), 0, turn=90 + 90 * s):
        tube(m, "steel", [(x, -.027, height(x) - .008) for x in bow], .03, 6, tint=METAL)
        plate(m, "seam", [(-HALF - .1, TOP - .02), (HALF + .1, TOP - .02)] + [(x, height(x) - .012) for x in bow], .03, y=0, tint=CREAM)
    box(m, "steel", (s * (HALF + .11) - .02, -END - .1, TOP - .03), (s * (HALF + .11) + .02, END + .1, TOP + .05), bevel=.006, cut=1.5, tint=METAL)
    near, far, z = s * (HALF - .02), s * (HALF + .1), TOP - .015
    m.quads("seam", [[(near, a, z), (near, b, z), (far, b, z), (far, a, z)][::s] for a, b in zip(cuts, cuts[1:])], tint="#8f8d86")


def cooler_box(m):
    """The cooler in the middle of the roof, with slats at one end."""
    box(m, "paint", (-.42, -.5, 0), (.42, .5, .34), bevel=.05, tint="#cfcabb"), box(m, "dark", (-.3, -.505, .08), (.3, -.5, .24), bevel=0)
    for z in np.arange(.1, .25, .035):
        box(m, "paint", (-.31, -.515, z), (.31, -.5, z + .012), bevel=0, tint="#bdb8a8")


def tar(m, x, y, r, long):
    """Tar over a leaking joint, laid on with a broom: long across the roof, with a ragged edge, and thicker in the middle."""
    t, k = np.linspace(0, 2 * math.pi, 23)[:-1], m.rnd(0, 6)
    ragged = r * (1 + .07 * np.sin(3 * t + k) + .05 * np.sin(8 * t + 2 * k) + m.dice.uniform(-.05, .05, 22))
    rings = [[(x + s * long * u, y + s * v, height(x + s * long * u) + up) for u, v in zip(ragged * np.cos(t), ragged * np.sin(t))] for s, up in ((1, -.012), (.84, .02), (.4, .024))]
    m.grid("tar", [ring + ring[:1] for ring in rings], tint="#55524d")
    m.put("tar", rings[2], [(0, j, j + 1) for j in range(1, 21)], [(0, 0, 1.)] * 22, tint="#55524d")


# the foot -----------------------------------------------------------------------------------------------------

def skirting(m):
    """What closes the gap under the floor: tin, ply, a door on its side, a piece of fence, half a sign. One piece has gone, and there is the axle."""
    for a, b in (((HALF - .04, 1.3), (HALF - .04, END)), ((HALF - .04, -END), (HALF - .04, -1.3)), ((-HALF + .04, END), (-HALF + .04, -END)), ((HALF, END - .04), (-HALF, END - .04)), ((-HALF, -END + .04), (HALF, -END + .04))):
        with m.along(a, b):
            long, x, k = math.dist(a, b), 0., m.dice.integers(0, 5)
            while x < long - .05:
                w = min(m.rnd(.8, 1.5), long - x)
                SKIRTS[k % len(SKIRTS)](m, x, x + w)
                x, k = x + w, k + 1
    for sx in (-1, 1):          # a post in each corner, or light shows through the joint
        for sy in (-1, 1):
            box(m, "steel", (sx * (HALF - .046) - .04, sy * (END - .046) - .04, 0), (sx * (HALF - .046) + .04, sy * (END - .046) + .04, LOW), bevel=.005, hide="tb", tint=METAL)
    for y in (-.45, .35):
        for s in (-1, 1):
            with m.at(s * 1.5, y - 1.8, .33, turn=90):
                wheel(m)
    for x in (-1.3, 0, 1.3):
        for y in (-6., -3.6, 2.2, 5.9):
            box(m, "cinder", (x - .2, y - .2, -.3), (x + .2, y + .2, LOW), bevel=.006, hide="tb")
    m.quads("dark", [[(-HALF, -END, LOW + .02), (-HALF, END, LOW + .02), (HALF, END, LOW + .02), (HALF, -END, LOW + .02)]])


def wheel(m):
    """A wheel with a flat tyre, standing in a wall's frame."""
    with m.facing((0, 0, 0), (1, 0, 0), (0, 0, 1)):
        lathe(m, "rubber", [(.19, -.09), (.3, -.09), (.33, -.05), (.33, .05), (.3, .09), (.19, .09)], seg=16, tint="#2b2a28"), lathe(m, "rust", [(.19, .07), (.15, .02), (.05, .04), (0, .05)], seg=14)


def _tin(m, a, b):
    steel_more.sheeting(m, a, b, 0, LOW, "wave", tint=m.pick(("#a8a59a", "#8fa39a", "#b08a6a")), stuff="seam", age=.9, dents=.3, screws=0, plain=True)          # with a back: past the next piece one looks in at its end


def _ply(m, a, b):
    box(m, "ply", (a + .01, -.015, 0), (b - .01, 0, LOW), bevel=.003, cut=.5, hide="f", tint=m.pick(("#c4ab84", "#a8a294")))


def _door_on_its_side(m, a, b):
    box(m, "paint", (a + .01, -.035, .01), (b - .01, 0, LOW), bevel=.005, hide="f", tint="#6f8f9a")
    w = (b - a - .16) / 3
    for k in range(3):
        for z0, z1 in ((.07, .28), (.33, .52)):
            box(m, "paint", (a + .05 + k * (w + .03), -.045, z0), (a + .05 + k * (w + .03) + w, -.035, z1), bevel=.006, hide="f", tint="#7d9ba5")


def _fence(m, a, b):
    for x in np.arange(a + .06, b - .04, .125):
        box(m, "paint", (x - .05, -.02, 0), (x + .05, 0, LOW + m.rnd(-.05, .03)), bevel=.004, hide="f", tint=m.pick(("#d8d4c6", "#cfc8b6", "#b8ae9a")))
    m.quads("dark", [[(a, .03, 0), (b, .03, 0), (b, .03, LOW), (a, .03, LOW)], [(b - .015, .032, 0), (a + .015, .032, 0), (a + .015, .032, LOW), (b - .015, .032, LOW)]])          # one sees its back under the floor


def _old_sign(m, a, b):
    words, tint, ink = m.pick((("HELADOS", "#d9a5a0", "#7b2f35"), ("CARNADA", "#d8c9a0", "#2f4f6a"), ("MOTEL", "#8fb0aa", "#f0e6c8")))
    with m.at((a + b) / 2, 0, LOW / 2):
        lettered(m, ((words, "slab", ink, .05, 0, (b - a) * .85, LOW * .5),), b - a - .02, LOW, tint=tint, age=.8)


SKIRTS = (_tin, _ply, _old_sign, _tin, _door_on_its_side, _fence)


# the porch ----------------------------------------------------------------------------------------------------

def porch_of_pallets(m):
    """Pallets on blocks with boards over them, steps of more pallets, and a tarpaulin on two pipes."""
    for x, y, z in [(x, y, z) for x in (2.1, 2.72) for y in (-.8, 0, .8) for z in (.02, .165, .31, .455)]:
        with m.at(x, y, z, turn=m.rnd(-2, 2)):
            low_pallet(m)
    for k, y in enumerate(np.arange(-1.18, 1.19, .1475)):
        box(m, "dock", (HALF + .02, y, .6), (3.02 + m.rnd(-.02, .05), y + .135, .635), bevel=.005, tint=m.pick(("#a39a8a", "#b8a98c", "#8f8a80", "#9fb0a8" if k % 5 == 0 else "#a39a8a")), vary=.08)
    box(m, "dock", (HALF + .02, -.6, .635), (HALF + .4, .6, .7), bevel=.01, tint="#8f8a80")
    for x, z in ((3.18, .42), (3.5, .22)):
        box(m, "cinder", (x - .14, -.6, -.1), (x + .14, -.4, z), bevel=.006, hide="b"), box(m, "cinder", (x - .14, .4, -.1), (x + .14, .6, z), bevel=.006, hide="b")
        box(m, "dock", (x - .17, -.72, z), (x + .17, .72, z + .045), bevel=.006, tint="#a39a8a")
    for y in (-2.35, 2.35):
        rod(m, "zinc", (4.15, y, -.05), (4.15, y, 2.72), .024, 8), rod(m, "zinc", (4.15, y, 2.72), (HALF + .05, y * 1.05, 3.16), .016, 6)
    cloth.tarp(m, ((HALF + .04, -2.5, 3.2), (HALF + .04, 2.5, 3.2), (4.2, 2.4, 2.75), (4.2, -2.4, 2.75)), .2, "#b5713c", ties=None)
    lamps.party_lights(m, ((1.9, -2.4, 3.05), (4.12, -2.35, 2.62), (4.12, 0, 2.5), (4.12, 2.35, 2.62), (1.9, 2.45, 3.05)), .16, .36, lights=False)
    lanyards(m)
    with m.at(1.97, -1.95, 1.95, turn=90):
        lettered(m, (("ESCUELA", "block", "#2f4a5a", 0, .14, .9, .16), ("de las siete campanas", "script", "#a33a30", 0, -.06, .95, .13), ("se aprende callando", "marker", "#2f4a5a", 0, -.2, .8, .08)), 1.1, .6, tint="#e6dcc0", age=.45, back=True)


def low_pallet(m):
    """Half a pallet, boards on three blocks."""
    box(m, "bare", (-.28, -.38, 0), (.28, .38, .022), bevel=0, tint="#a8987c", vary=.1)
    for y in (-.34, 0, .34):
        box(m, "bare", (-.28, y - .045, .022), (.28, y + .045, .12), bevel=0, tint="#8f8068", vary=.1)


def lanyards(m):
    """Key cards and passes of other people, hung along the edge of the awning like a fisherman's floats."""
    for k in range(17):
        y = -2.1 + .25 * k + m.rnd(-.05, .05)
        z = 2.56 - .16 * (1 - (y / 2.3) ** 2) + .1
        drop = m.rnd(.3, .48)
        for s in (-1, 1):
            rod(m, "canvas", (4.14, y + s * .05, z), (4.14, y, z - drop), .004, 4, end="none", tint=CARDS[(k * 3) % 8])
        with m.at(4.14, y, z - drop, turn=90 + m.rnd(-50, 50)):
            box(m, "gloss", (-.032, -.002, -.1), (.032, .002, 0), bevel=0, tint="#ece8dc"), box(m, "gloss", (-.032, -.003, -.035), (.032, .003, -.004), bevel=0, tint=CARDS[k % 8])


def dummy(m, x=2.24, y=-.93, z=.635):
    """The tourist they practise on: a shop's dummy on a pole, a shirt with flowers, a camera, a straw hat, a bum bag, a wallet that looks out of it, seven bells."""
    with m.at(x, y, z, turn=78):
        rooms.tee(m, 0, 0, 1.22, "#d86f5a", 1.22, 0)
        for s in (-1, 1):          # trousers: two tubes that end on nothing
            tube(m, "canvas", [(s * .09, 0, .9), (s * .1, -.01, .7), (s * .11, 0, .42)], np.array([.105, .1, .095]), 9, tint="#c9b48c")
        lathe(m, "smooth", [(0, 1.66), (.05, 1.67), (.085, 1.74), (.095, 1.83), (.08, 1.92), (.04, 1.97), (0, 1.975)], seg=12, tint="#dcb896")
        lathe(m, "wicker", [(0, 1.9), (.24, 1.87), (.245, 1.88), (.115, 1.925), (.1, 1.935), (.09, 2.03), (.05, 2.06), (0, 2.055)], seg=18, tint="straw"), lathe(m, "canvas", [(.112, 1.93), (.1, 1.97)], seg=18, tint="#a33a30")
        box(m, "gloss", (-.075, -.105, 1.8), (.075, -.09, 1.84), bevel=.006, tint="#1c1c1e")          # sunglasses
        tube(m, "rubber", [(-.1, .02, 1.56), (-.09, -.13, 1.4), (0, -.155, 1.28), (.09, -.13, 1.4), (.1, .02, 1.56)], .006, 4, tint="#2b2b2b"), box(m, "plastic", (-.06, -.2, 1.2), (.06, -.15, 1.28), bevel=.008, tint="#2b2c2e")
        with m.facing((0, -.2, 1.24), (1, 0, 0), (0, 0, 1)):
            lathe(m, "gloss", [(.03, 0), (.032, .04), (.022, .045), (0, .035)], seg=10, tint="#1c1c1e")
        tube(m, "canvas", [(.14 * math.cos(a), .125 * math.sin(a), .93) for a in np.linspace(0, 2 * math.pi, 13)], .018, 5, tint="#2f6f6a"), box(m, "canvas", (-.13, -.2, .86), (.13, -.1, .99), bevel=.03, tint="#2f6f6a")
        with m.at(.12, .13, .9, tip=80):
            wallet(m)
        for bx, by, bz in ((-.16, -.13, 1.34), (.15, -.13, 1.36), (-.19, -.06, 1.02), (.19, -.08, .99), (0, -.215, .9), (.12, .14, .86), (-.12, .13, .84)):
            bell(m, bx, by, bz)


def bell(m, x, y, z):
    """A small round bell on a loop of red thread."""
    rod(m, "canvas", (x, y, z), (x, y, z + .05), .004, 4, end="none", tint="#b3261e"), lathe(m, "gloss", [(0, -.026), (.022, -.018), (.03, 0), (.022, .018), (0, .026)], x, y, z - .02, 9, limit=60, tint="#e0b548")


# about it -----------------------------------------------------------------------------------------------------

def around(m):
    """A shopping trolley full of other people's bags, suitcases that have been opened with a screwdriver, chairs, a grill made of a drum."""
    trolley(m, 2.45, 3.35, 0, 24, "#b33a2c", .6)
    for x, y, z, t, tint in ((2.35, 3.5, .62, 10, "white"), (2.5, 3.15, .7, 80, "#c9a23a")):
        beach_bag(m, x, y, z, t, tint)
    for x, y, t, tint, out in ((2.2, 4.4, 100, "#3f6f8f", .3), (2.25, 5.0, 82, "#c2506a", 0.), (2.75, 4.7, 130, "#3b3d42", .35)):
        suitcase(m, x, y, 0, t, tint=tint, out=out)
    open_case(m, 2.6, 5.9), props.prop(m, "chair_plastic", 2.35, -2.2, 0, 60), props.prop(m, "chair_blue", 3.1, -2.9, 0, 130), props.prop(m, "crate_plastic", 2.5, -2.95, 0, 12), props.prop(m, "binbag", 2.3, -4.6, 0, 40, light=True), props.prop(m, "binbag", 2.5, -5.1, 0, 140, light=True)
    with m.along((HALF, -END), (HALF, END)):
        gardens.weeds(m, 5.2, .6, plain=True)


def open_case(m, x, y, z=0., turn=35., tint="#8a3f3a"):
    """A suitcase lying open, emptied of everything that can be sold: what is left is clothes."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            with m.at(0, 0, 0, lean=-6 * (s > 0)):
                x0, x1 = sorted((s * .02, s * .48))
                box(m, "canvas", (x0, -.33, 0), (x1, .33, .02), bevel=0, tint=tint)
                for lo, hi in (((x0, -.33, 0), (x1, -.31, .13)), ((x0, .31, 0), (x1, .33, .13)), ((x0, -.33, 0), (x0 + .02, .33, .13)), ((x1 - .02, -.33, 0), (x1, .33, .13))):
                    box(m, "canvas", lo, hi, bevel=0, tint=tint)
        for dx, paint, w in ((-.25, "#d8d4c6", .2), (.25, "#5d87a0", .19), (.3, "#d9a5a0", .26)):
            rows = [[(dx + w * u, .28 * v, .09 + .05 * math.sin(u * 5 + v * 3) * math.cos(v * 6 + dx * 9) + .03) for u in np.linspace(-1, 1, 8)] for v in np.linspace(-1, 1, 9)]
            m.both("canvas", rows, tint=paint)

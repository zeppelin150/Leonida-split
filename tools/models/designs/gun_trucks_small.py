"""The fishmonger's pickup: small, square, sea green, with a door from another truck and the stop sign from the corner for a shield."""
import numpy as np

from parts import fittings, props
from pictures.signs import drawing
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, plate, rod, tube

from . import fights_beds as beds
from . import fights_fit as fit
from . import fights_gear as gear
from .fights_cars import Cab, Car, cab, lid, on_side, shoulder, side
from .fights_skin import bent, curve, eaten, rubbed, sheet, steps

SEA, CREAM, OXIDE, NOSE, TAIL = "#5b9a94", "#d9d2bb", "#8c4331", 2.62, -2.62
WELL = .74          # the floor of the bed


def body():
    """The shape of its sides, its dents and where it rusts."""
    knocks = [(.86, 2.25, .72, .22, .045), (.86, -2.2, .62, .2, .05), (.86, .5, .62, .25, .02)], [(-.86, 2.45, .8, .2, .06), (-.86, -.9, .7, .3, .03), (-.86, .7, .66, .18, .03)]
    rust = eaten(.75, [(.86, 1.67, .9, .3), (-.86, 1.67, .9, .3), (.86, -1.67, .92, .35), (-.86, -1.67, .92, .3), (.86, -.45, .5, .3), (-.86, 1.1, .5, .3)], seed=1)
    return Car(curve((-2.65, .8), (-2.35, .845), (-1., .86), (.9, .86), (2.2, .848), (2.5, .828), (2.64, .79)), bent((.34, -.06), (.5, -.018), (.755, 0), (.785, -.013), (1.02, -.026)),
               [.34, .43, .497, .5, .59, .68, .755, .785, .86, .94, 1.1], curve((-2.65, .995), (1.1, .99), (2.2, .95), (2.5, .925), (2.64, .885)),
               [(1.674, .42, .47, 2.7), (-1.674, .42, .47, 2.7)], paint=SEA, low=CREAM, split=.499, mud=.5, rust=rust, knocks=knocks,
               primer=rubbed(.8, [((s * .84, TAIL, 1.02), (s * .84, -.5, 1.02), .14) for s in (1, -1)] + [((-.8, 2.6, .92), (.8, 2.6, .92), .2), ((.86, .15, .9), (.86, .05, .85), .15)], seed=3))


def truck(m):
    """All of it, in the order it was put together."""
    c = body()
    shell(m, c), nose(m, c), tail(m, c), bed(m, c), fishmonger(m, c)
    fit.interior(m, c), fit.rolling(m, c, (("#c6c0ae", 8), ("#c6c0ae", 8), ("#c6c0ae", 8), ("#4d4b47", 5)))


def shell(m, c):
    """Wings, doors, the corners of the cab, the sides of the bed; then the cab itself."""
    for s in (1, -1):
        door = OXIDE if s < 0 else None
        for y0, y1, paint, inner in ((1.06, 2.6, None, "#3f5a56"), (.0, 1.06, door, None), (-.42, .0, None, None), (TAIL, -.47, None, "#3f5a56")):
            side(m, c, s, y0, y1, paint, inner=inner)
            shoulder(m, c, s, y0, y1, paint, drop=.1 if y1 < -.4 else 0, inset=.05 if y1 < -.4 or y0 > 1 else .012)
        gear.handle(m, s * c.half(.12, .88), .13, .885, s), gear.mirror(m, s * .8, .93, 1.07, s)
    g = Cab((-.405, 1.1), (-.3, .5), 1.03, .655, (.788, .655), ((.1, .82),))
    cab(m, c, g, glass=("front", 1), rust=eaten(.5, [(0, .5, 1.72, .3)], low=1., seed=4))
    for s in (1, -1):
        tube(m, "rubber", [(s * .795, 1.13, 1.03), (s * .67, .53, 1.69), (s * .668, .1, 1.715), (s * .668, -.3, 1.69)], .011, 5, tint="#4a4843")          # the gutter
    beam(m, "iron", (-.74, 1.12, 1.02), (.74, 1.12, 1.02), .1, .02, tint="#1f1d1b")
    for x in (-.3, .28):          # the wipers
        tube(m, "iron", [(x, 1.14, 1.035), (x + .18, 1.1, 1.08), (x + .36, 1.08, 1.11)], .006, 4, tint="#191817")
    lid(m, c, 1.15, 2.6, crown=.025, bulge=(.42, .018), knocks=[(.3, 2.2, 1., .25, .03)], rust=eaten(.45, [(-.3, 2.5, .97, .3), (.5, 1.3, 1., .2)], low=.9, seed=2))


def nose(m, c):
    """A black grille between two square lamps, one of them dead, under a bumper that has met a wall."""
    lip = lambda x, z: np.stack([x, NOSE + .012 - .05 * (np.abs(x) / .8) ** 6, z], -1)
    holes = [(-.5, .7, .5, .87), (-.76, .7, -.54, .87), (.54, .7, .76, .87)]
    xs, zs = np.array([-.785, -.76, -.54, -.5, 0, .5, .54, .76, .785]), np.array([.5, .6, .7, .87, .938])
    sheet(m, lip, xs, zs, (0, 1, 0), holes=holes, lip=.05, tint=c.paint, rust=eaten(.5, seed=6, low=.6))
    box(m, "iron", (-.78, NOSE - .07, .6), (.78, NOSE - .06, .93), 0, tint="#141312")
    box(m, "iron", (-.72, NOSE - .09, .36), (.72, NOSE - .07, .62), 0, tint="#211e1b")
    for z in np.linspace(.725, .845, 5):
        beam(m, "plastic", (-.5, NOSE - .012, z), (.5, NOSE - .012, z), .03, .011, None, 0, tint="#2b2926")
    for x in (-.25, .25):
        beam(m, "plastic", (x, NOSE - .02, .7), (x, NOSE - .02, .87), .012, .02, (0, 1, 0), 0, tint="#2b2926")
    for s in (1, -1):
        gear.lamp_square(m, s * .65, NOSE - .018, .785, .2, .15, broken=s < 0)
        gear.block_lamp(m, (s * .735 - .045, NOSE + .012, .575), (s * .735 + .045, NOSE + .03, .65), "#c87522")
    gear.bumper(m, NOSE + .035, .47, .84, 1, .15, knock=.05, tint="#8d8a80")
    gear.plate(m, .12, NOSE + .13, .47, 1, "ROSA 2206", lean=5)
    for x in (-.55, .55):          # a hook welded to each end of the frame, for when it gets stuck
        tube(m, "iron", [(x, NOSE - .1, .36), (x, NOSE + .1, .36), (x, NOSE + .13, .4), (x, NOSE + .06, .43)], .012, 5, tint="#4a3a30")


def tail(m, c):
    """The tailgate with what is left of a name, lamps in their corners, and a step of pipe where the bumper was."""
    face = lambda x, z: np.stack([x, TAIL - .012 + 0 * x - .012 * np.exp(-((z - .84) / .05) ** 2), z], -1)
    sheet(m, face, steps(-.66, .66, .22), np.array([.5, .58, .7, .78, .84, .9, 1.035]), (0, -1, 0), tint=c.coat("#4f8d87"), inner="#33423f", rust=eaten(.7, [(.4, TAIL, .55, .3)], seed=8))
    words = lay("PACIENCIA", "slab", fit=(.95, .17))
    with m.at(0, TAIL - .0285, 0):
        flat(m, "steel", [("#2f5a56", moved(words, .008, .742)), (CREAM, moved(words, 0, .75))], fade=1.)
    for s in (1, -1):
        sheet(m, lambda x, z: np.stack([x, TAIL + .002 + 0 * x, z], -1), np.sort(s * np.array([.667, .8])), np.array([.35, .44, .6, .62, 1.03]), (0, -1, 0), tint=c.paint)
        gear.block_lamp(m, (min(s * .69, s * .785), TAIL - .03, .62), (max(s * .69, s * .785), TAIL, .9), cells=((.3, "#d8d4c6"), (.3, "#c87522"), (.4, "#8f2018")))
        beam(m, "iron", (s * .42, TAIL + .1, .45), (s * .42, TAIL - .12, .4), .05, .05, None, 0, tint="#4a3a30")
    rod(m, "steel", (-.8, TAIL - .12, .4), (.8, TAIL - .1, .4), .032, 8, tint="#8b8578")
    gear.plate(m, -.3, TAIL - .03, .58, -1, "ROSA 2206", lean=-4)


def bed(m, c):
    """Plate on both sides, a deck of boards at the back for the gunner, and below it in front the post, the cans and a spare."""
    fit.well(m, TAIL, paint="#5d6a62")
    beds.planks(m, -.84, .84, TAIL + .03, -1.42, odd="#b94f3a")
    for y in (-1.44, -2.):
        beam(m, "dock", (-.7, y, WELL + .15), (.7, y, WELL + .15), .07, .3, None, .004)
    with m.along((-.872, -.5), (-.872, TAIL + .04)):
        beds.armour(m, 0., 1.16, .8, 1.64, "#6b675d", cut=.16, shots=3)
        with m.at(0, -.0125):          # the second lies on the first
            beds.armour(m, 1.1, 2.06, .92, 1.52, "#7d5a45", cut=.0, rust=.8, tilt=-1.5)
    with m.along((.872, TAIL + .04), (.872, -.5)):
        beds.armour(m, .1, 1.1, .9, 1.6, "#585d52", cut=.1), beds.armour(m, 1.12, 2.06, .86, 1.67, "#6b675d", cut=.22, slit=(1.5, 1.36, 1.84, 1.42), shots=2)
    for s in (-1, 1):
        for y in (-2.5, -1.5, -.55):
            beam(m, "iron", (s * .845, y, .95), (s * .845, y, 1.55), .04, .03, (0, 1, 0), 0, tint="#4a443c")
    beds.gun(m, WELL, shield, back=dict(y=.008))
    props.prop(m, "tyre", -.35, -.8, WELL + .01, 20, tip=14), props.prop(m, "jerrycan_green", .55, -.62, WELL, 90, light=True), props.prop(m, "jerrycan", .55, -.82, WELL, 84, light=True)
    props.prop(m, "ammo_box", .3, -2.25, beds.DECK, 20), props.prop(m, "ammo_box", .42, -2.38, beds.DECK, 35), props.prop(m, "crate_army", -.52, -2.3, beds.DECK, 86, light=True)


def shield(m):
    """The stop sign from Calle Ocho with a notch burnt in it for the barrel, and a plate on either side."""
    for s in (-1, 1):
        with m.at(s * .43, .03, .05, turn=s * 24, lean=s * 3):
            beds.armour(m, -.17, .17, -.33, .33, "#6b675d", rust=.5, shots=1, weld=False, thick=.01)
    for k, part in enumerate(beds.slotted(beds.octagon(.4) + (0, .09))):
        plate(m, "steel", part, .006, tint="#8f2a22")
        beds.wear(m, part, .35)
    words = moved(lay("ALTO", "plain", fit=(.47, .2)), 0, .23)
    flat(m, "steel", [("#dcd6c6", words)], -.003)
    beds.shot(m, -.2, -.05, -.003), beds.shot(m, .24, .32, -.003), beds.shot(m, .16, -.1, -.003)
    beam(m, "iron", (-.55, .02, -.12), (.55, .02, -.12), .03, .03, None, 0, tint="#4a443c")


def fishmonger(m, c):
    """What he painted himself, and what the new owners haven't noticed."""
    fish = [(p, moved(q, 0, -.24, size=.48)) for p, q in drawing("fish")]
    flat(m, "steel", fish, over=on_side(c, 1, .76, .7), fade=1.)
    words = lay("PESCADO|DEL DÍA", "hand", fit=(.44, .24))
    flat(m, "steel", [(CREAM, words)], over=on_side(c, 1, .3, .68))
    with m.at(-.6, -2.68, 1.28):
        scale(m)
    fittings.rope(m, fittings.hang((-.88, -2.5, 1.1), (-.88, -1.5, 1.12), .12), .009, tint="#b0a587")
    tube(m, "steel", [(.72, 1.28, 1.02), (.735, 1.22, 1.5), (.76, 1.1, 2.25)], [.006, .004, .0025], 4, tint="#77746c")
    props.prop(m, "crate_plastic", -.5, -1.72, beds.DECK, 6, tint="#d8d6cc", light=True), props.prop(m, "crate_plastic", -.48, -1.7, beds.DECK + .25, 14, tint="#2f5f9e", light=True)


def scale(m):
    """His scale, still hanging from the plate at the back: a round dial, a hook and a pan on three chains."""
    beam(m, "iron", (.02, 0, .2), (-.26, .2, .2), .025, .025, None, 0, tint="#4a443c"), rod(m, "iron", (0, 0, .2), (0, 0, .15), .005, 5, tint="#4a443c")
    with m.at(0, 0, .07, tip=90):
        lathe(m, "steel", [(0, -.03), (.085, -.03), (.09, -.025), (.09, .025), (.083, .03), (.08, .021), (0, .021)], seg=16, limit=40, tint="#a2473a")
        lathe(m, "steel", [(.0795, .0255), (0, .0255)], seg=16, tint="#e6e0cd")
    for a in range(0, 360, 30):
        with m.at(0, -.0275, .07, lean=a):
            box(m, "iron", (-.002, -.001, .055), (.002, 0, .073), 0, hide="lrtbf", tint="black")
    with m.at(0, -.029, .07, lean=35):
        box(m, "iron", (-.003, -.001, -.01), (.003, 0, .062), 0, hide="lrtbf", tint="red")
    for a in (30, 150, 270):
        x, y = .13 * np.cos(np.radians(a)), .13 * np.sin(np.radians(a))
        rod(m, "iron", (0, 0, -.03), (x, y, -.27), .003, 4, tint="#77746c")
    with m.at(0, 0, -.31):
        lathe(m, "zinc", [(0, 0), (.09, .008), (.14, .045), (.134, .047), (.085, .014), (0, .006)], seg=14, limit=30)

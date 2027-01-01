"""The customs' old four-wheel drive: flat as a box, cream and green. Its roof and doors came off for the heat, so one sees right through the cab; planks
of pierced steel for driving over sand are bolted along the bed, which stop nothing but look as if they did."""
import numpy as np

from parts import cloth, fittings, props
from shop.letters import flat, lay, moved
from shop.mesh import Model
from shop.outline import circle, rounded
from shop.solids import beam, box, lathe, plate, rod, tube

from . import fights_beds as beds
from . import fights_fit as fit
from . import fights_gear as gear
from .fights_cars import Car, lid, on_side, shoulder, side
from .fights_skin import curve, eaten, rubbed, sheet

BONE, GREEN, DARK, TAIL, NOSE = "#cdc19c", "#476e55", "#2e2b27", -2.6, 2.5


def body():
    """The shape of its sides, its dents and where it rusts."""
    knocks = [(.87, 1.3, .8, .2, .04), (.87, -2.35, .7, .22, .05)], [(-.87, 2.3, .7, .25, .06), (-.87, -.9, .85, .3, .03)]
    rust = eaten(.8, [(s * .87, y, .95, .25) for s in (1, -1) for y in (1.67, -1.67)] + [(.87, .1, .6, .35), (-.87, 1., .6, .35), (-.87, -.45, .9, .3)], low=.5, seed=11)
    return Car(curve((-2.62, .868), (0, .87), (2.52, .862)), lambda z: np.where(np.asarray(z) < .87, 0., -.012), [.46, .52, .6, .68, .699, .701, .78, .869, .8701, .96, 1.05, 1.2],
               curve((-2.62, 1.0), (1.1, 1.0), (2.52, .985)), [(1.674, .44, .5, 4.5), (-1.674, .44, .5, 4.5)], sill=.46, round_=.028, inset=.03, paint=BONE, low=GREEN, split=.7,
               mud=.75, rust=rust, knocks=knocks, primer=rubbed(.6, [((s * .86, TAIL, 1.0), (s * .86, 0, 1.0), .12) for s in (1, -1)], seed=3))


def truck(m):
    """All of it, in the order it was put together."""
    c = body()
    shell(m, c), flares(m, c), nose(m, c), spare(m), cockpit(m, c), screen(m), cage(m), tail(m, c), bed(m), marks(m, c)
    fit.rolling(m, c, ((BONE, 10), (BONE, 10), (BONE, 10), (BONE, 10)), x=.8, flaps=-2.24, back=-2.45, front=2.55)


def shell(m, c):
    """Wings, a sill where each door was, the corner behind it, the sides of the bed."""
    for s in (1, -1):
        for y0, y1, paint in ((1.02, NOSE, None), (-.42, .1, None), (TAIL, -.47, "#8d8a6b" if s > 0 else None)):
            bed_ = y1 < -.45
            side(m, c, s, y0, y1, paint, inner="#4a4a3c" if y0 > 1 or bed_ else "#8f8768")
            shoulder(m, c, s, y0, y1, paint, drop=.1 if bed_ else .04, inset=.05, inner="#4a4a3c" if y0 > 1 else None)
        side(m, c, s, .1, 1.02, GREEN, top=lambda y: np.full(np.shape(y), .6))
        box(m, "steel", (min(s * .87, s * .72), .1, .57), (max(s * .87, s * .72), 1.02, .605), .006, tint=GREEN)
        box(m, "iron", (min(s * .74, s * .845), -.5, .48), (max(s * .74, s * .845), -.38, .96), 0, tint="#1d1b19")          # the dark behind the joints
        box(m, "steel", (min(s * .8, s * .86), .085, .5), (max(s * .8, s * .86), .1, .975), 0, tint="#8f8768")
        _rounded_end(m, s)
        for z in (.68, .94):          # the hinges stayed
            box(m, "steel", (min(s * .87, s * .89), 1.0, z), (max(s * .87, s * .89), 1.09, z + .05), .006, tint="#a39a7c")
        beds.hung_chain(m, (s * .86, .08, .97), (s * .86, 1.05, .95), .13, .01)
    lid(m, c, 1.14, NOSE - .01, crown=.012, bulge=(.62, .035), rust=eaten(.5, [(.4, 1.3, 1., .3), (-.5, 2.4, 1., .25)], low=.9, seed=2), knocks=[(.35, 2.2, 1., .2, .02)])


def _rounded_end(m, s):
    """Closes the round edge over the corner behind the door, which the plate below it leaves open. It lies just inside that edge."""
    rows = [((.784, .97), (.857, .97), (.857, 1.0), (.784, 1.0)), ((.784, 1.0), (.857, 1.0), (.8537, 1.0135), (.784, 1.0265)), ((.784, 1.0265), (.8537, 1.0135), (.8445, 1.0225), (.833, 1.0265))]
    m.quads("steel", [[(s * x, .0958, z) for x, z in row[::-s]] for row in rows], tint="#8f8768")


def flares(m, c):
    """Black rubber lips over the square wheel arches, bolted on, and the steps below the doors."""
    for s in (1, -1):
        for at, high, reach, square in c.arches:
            a = np.linspace(.06, np.pi - .06, 13)
            y = at + (reach + .012) * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / square)
            z = high + (reach + .012) * np.sin(a) ** (2 / square)
            x = c.half(y, z)
            far = np.stack([y - at, z - high], -1) * .045 / reach
            edge = np.stack([np.stack([s * (x + .002), y + far[:, 0], z + far[:, 1]], -1), np.stack([s * (x + .05), y + far[:, 0] * .6, z + far[:, 1] * .6], -1), np.stack([s * (x + .05), y, z - .01], -1),
                             np.stack([s * (x - .02), y, z - .01], -1)])
            m.grid("rubber", edge if s > 0 else edge[::-1], tint="#9c968c")
            for end in (edge[:, 0], edge[:, -1]):
                m.quads("rubber", [end, end[::-1]], tint="#9c968c")
        tube(m, "steel", [(s * .8, 1.05, .46), (s * .9, 1.0, .36), (s * .9, .1, .36), (s * .8, .05, .46)], .022, 7, tint=DARK)


def nose(m, c):
    """A flat face: mesh between round lamps, one blinker missing, a beam of channel steel with a winch and its hook."""
    face = lambda x, z: np.stack([x, NOSE + 0 * x, z], -1)
    sheet(m, face, np.array([-.86, -.47, 0, .47, .86]), np.array([.47, .6, .68, .94, 1.005]), (0, 1, 0), holes=[(-.47, .68, 0, .94), (0, .68, .47, .94)], lip=.04, tint=c.paint, inner="#8f8768", rust=eaten(.5, low=.6, seed=7))
    box(m, "iron", (-.82, NOSE - .07, .5), (.82, NOSE - .05, .96), 0, tint="#151412")
    for x in np.linspace(-.43, .43, 11):
        beam(m, "steel", (x, NOSE - .015, .68), (x, NOSE - .015, .94), .022, .012, (0, 1, 0), 0, tint="#6e6a5c")
    for s in (1, -1):
        z = np.linspace(.48, .985, 8)                                # the folded corner between wing and face
        tube(m, "steel", np.stack([s * (c.half(0 * z + NOSE - .01, z) - .006), 0 * z + NOSE - .008, z], -1), .013, 7, tint=BONE)
        gear.lamp_round(m, s * .655, NOSE, .81, .1, ring="#a8a293", broken=s > 0)
        gear.lamp_round(m, s * .8, NOSE, .9, .032, ring="#a8a293"), gear.lamp_round(m, s * .8, NOSE, .72, .032, ring="#a8a293", broken=s < 0)
    with m.at(0, 0, .5):
        for z0, z1, y1 in ((-.08, .08, .14), (.065, .08, .2), (-.08, -.065, .2)):
            box(m, "steel", (-.9, NOSE + .1, z0), (.9, NOSE + y1, z1), .006, tint=DARK, hide="")
    for s in (1, -1):
        beam(m, "iron", (s * .42, 2.3, .5), (s * .42, NOSE + .12, .5), .06, .1, None, 0, tint=DARK)
        tube(m, "iron", [(s * .7, NOSE + .18, .44), (s * .7, NOSE + .25, .47), (s * .7, NOSE + .25, .53), (s * .7, NOSE + .18, .56)], .012, 5, tint="#8a3a2a")
    rod(m, "rope", (-.2, NOSE + .1, .64), (.2, NOSE + .1, .64), .05, 10, tint="#8c8a82")
    for s in (1, -1):
        box(m, "steel", (s * .25 - .06, NOSE + .02, .57), (s * .25 + .06, NOSE + .18, .72), .012, tint="#7b3527")
    tube(m, "rope", [(0, NOSE + .15, .63), (.02, NOSE + .2, .58), (.05, NOSE + .215, .45), (.04, NOSE + .21, .4)], .008, 5), tube(m, "iron", [(.04, NOSE + .21, .41), (.04, NOSE + .23, .36), (.07, NOSE + .23, .33), (.09, NOSE + .22, .37)], .011, 5, tint="#b0552f")
    gear.plate(m, -.47, NOSE + .202, .5, 1, "ADU 031", lean=2)
    tube(m, "plastic", [(.83, 1.2, .95), (.93, 1.19, 1.0), (.935, 1.15, 1.1), (.935, .99, 1.68), (.935, .97, 1.78), (.935, 1.0, 1.82)], .034, 8, tint="#272522")          # the snorkel
    box(m, "plastic", (.89, .96, 1.76), (.98, 1.1, 1.86), .02, tint="#272522")


def spare(m):
    """The spare wheel lies on the bonnet, as it was meant to."""
    with m.at(-.02, 1.84, 1.2, turn=10), m.at(lean=-90):
        gear.wheel(m, 0, 0, 0, 1, .39, .22, BONE, 10, lugs=False, seg=22)
    lathe(m, "iron", [(.05, 0), (.05, .03), (.02, .035), (.02, .06), (0, .06)], -.02, 1.84, 1.17, seg=8, tint=DARK)


def cockpit(m, c):
    """Everything that a cab without a roof shows: two seats, one in a sack, the wheel, the levers, a rifle rack that is empty, a radio."""
    fit.interior(m, c, .8, vinyl="#3d4a3f", card="#8f8768", bench=False, seat_y=.0, doors=False)
    for s, x in ((1, .28), (1, .36)):
        rod(m, "iron", (x - .16, .62, .5), (x - .2, .5, .74), .009, 5, tint="#3a3836"), lathe(m, "plastic", [(0, 0), (.022, .008), (.022, .03), (0, .04)], x - .2, .5, .735, seg=8, tint="#8f2018" if x > .3 else "black")
    box(m, "steel", (-.1, .82, .74), (.16, .98, .84), .01, tint="#54594a")
    props.prop(m, "radio", .48, .97, 1.055, 184, size=.6, light=True)
    cloth.cushion(m, -.4, .0, .675, .5, .48, .07, what="plain", tint="#9c5b3c", turn=6)
    box(m, "rubber", (-.72, .1, .482), (.72, .95, .492), 0, tint="#7b756b")


def screen(m):
    """Two flat panes in a frame that folds, one of them starred by a bullet; the wipers hang."""
    with m.at(0, 1.1, 1.03, tip=8):
        for a, b in ((-.76, -.72), (-.025, .025), (.72, .76)):
            box(m, "steel", (a, -.02, 0), (b, .02, .6), .008, tint=BONE)
        for a, b in ((0, .05), (.55, .6)):
            box(m, "steel", (-.76, -.021, a), (.76, .021, b), .008, tint=BONE)
        for s in (-1, 1):
            a, b = sorted((s * .025, s * .72))
            box(m, "glass", (a, -.004, .05), (b, .004, .55), 0, tint="#46524b", fade=.42, hide="lrtb")
            tube(m, "iron", [(s * .4, .03, .57), (s * .36, .035, .4), (s * .3, .03, .22)], .006, 4, tint="#191817")
            tube(m, "steel", [(s * .74, 0, .0), (s * .79, -.03, -.06)], .018, 6, tint=DARK)
        with m.at(.36, .007, .33, turn=180):
            beds.shot(m, 0, 0, 0, .2)
    gear.mirror(m, .78, 1.1, 1.12, 1, .12, .16), gear.mirror(m, -.78, 1.1, 1.12, -1, .12, .16)


def cage(m):
    """Roll bars of pipe behind the seats, a third one forward to the screen, and a roll of old canvas tied along the top."""
    look = dict(tint="#3b4a40")
    tube(m, "steel", [(-.78, -.3, .6), (-.78, -.3, 1.55), (-.73, -.3, 1.66), (-.62, -.3, 1.7), (.62, -.3, 1.7), (.73, -.3, 1.66), (.78, -.3, 1.55), (.78, -.3, .6)], .028, 8, **look)
    for s in (1, -1):
        tube(m, "steel", [(s * .66, -.3, 1.69), (s * .68, .3, 1.69), (s * .7, 1.02, 1.62)], .022, 7, **look)
    tube(m, "canvas", [(-.7, -.35, 1.78), (-.35, -.36, 1.79), (0, -.35, 1.765), (.35, -.34, 1.79), (.69, -.35, 1.775)], [.05, .075, .066, .078, .05], 9, tint="#7a7a5e")
    for x in (-.5, 0, .48):
        fittings.hoop(m, (x, -.35, 1.77), (1, 0, 0), .082, .012, "canvas", 9, "#4a4636"), rod(m, "canvas", (x, -.33, 1.7), (x, -.34, 1.72), .02, 5, tint="#4a4636")


def tail(m, c):
    """A flat tailgate on chains, let down a hand's breadth; round lamps, one of them a tin lid painted red."""
    with m.at(0, TAIL - .005, .56, tip=7):
        face = lambda x, z: np.stack([x, 0 * x - .012 * ((np.abs(x) < .55) & (z > .08) & (z < .36)), z], -1)
        sheet(m, face, np.array([-.68, -.56, -.54, 0, .54, .56, .68]), np.array([0, .07, .09, .35, .37, .45]), (0, -1, 0), tint=c.coat(BONE), inner="#8f8768", rust=eaten(.8, [(-.4, 0, .1, .3)], low=0, seed=8))
        flat(m, "steel", [(GREEN, moved(lay("ADUANA", "army", fit=(.85, .16)), 0, .22))], -.0145)
    for s in (1, -1):
        beds.hung_chain(m, (s * .7, TAIL, 1.0), (s * .66, TAIL - .05, .97), .02, .008)
        sheet(m, lambda x, z: np.stack([x, TAIL + 0 * x, z], -1), np.sort(s * np.array([.69, .868])), np.array([.46, .7, 1.022]), (0, -1, 0), tint=c.paint, inner="#4a4a3c")
        for z, paint in ((.86, "#8f2018"), (.72, "#c87522" if s > 0 else "#8f2018")):
            with m.at(s * .78, TAIL, z, tip=90):
                lathe(m, "steel", [(.052, 0), (.05, .016), (.042, .02)], seg=14, tint=DARK), lathe(m, "plastic", [(.042, .016), (.03, .028), (0, .03)], seg=14, limit=60, tint=paint)
    box(m, "steel", (-.88, TAIL - .09, .42), (.88, TAIL - .01, .52), .01, tint=DARK)
    gear.plate(m, .45, TAIL - .092, .47, -1, "ADU 031"), rod(m, "iron", (0, TAIL - .2, .5), (0, TAIL - .05, .46), .03, 6, tint=DARK)


def ladder():
    """A plank of pierced steel plate 2 m long and .38 high: two rows of holes between folded edges. Standing in a wall's frame."""
    kit = Model("plank", 7)
    holes = [circle(.052, 8, x, z) for x in np.arange(.14, 1.95, .1925) for z in (.11, .27)]
    plate(kit, "steel", rounded(2.0, .38, .03, 2, 1., .19), .006, holes=holes, tint="#70746a", back=True)
    for z in (.01, .36):
        box(kit, "steel", (.03, -.03, z), (1.97, 0, z + .012), .002, tint="#70746a")
    return kit


def bed(m):
    """Steel planks along both sides over a rail, boards to stand on, a box of tools, a drum of petrol."""
    fit.well(m, TAIL, half=.79, paint="#7f795e", hump=(-2.2, -1.15))
    beds.planks(m, -.84, .84, TAIL + .03, -1.44, stuff="dock", wide=.24)
    beam(m, "dock", (-.7, -1.46, .89), (.7, -1.46, .89), .07, .3, None, .004)
    kit = ladder()
    for s, a, b, low in ((-1, (-.9, -.52), (-.9, TAIL), 0.), (1, (.9, TAIL), (.9, -.52), .03)):
        with m.along(a, b, 1.0 - low):
            m.place(kit, [(.02, 0, .0)])
            with m.at(0, .012, .3 + low, lean=-1.5 if s > 0 else 0):
                m.place(kit, [(.06, 0, 0)] if s < 0 else [(.3, 0, 0, 0, .8)])
        for y in (-2.5, -1.55, -.6):
            beam(m, "steel", (s * .865, y, .9), (s * .865, y, 1.66), .035, .035, (0, 1, 0), .003, tint="#3b4a40")
    beds.gun(m, .74, shield, tint="#454a45", back=dict(y=.085))
    props.prop(m, "drum_rust", .5, -.8, .74, 30, size=.8, light=True), props.prop(m, "toolbox", -.45, -.66, .745, 12), props.prop(m, "crate_army", -.55, -2.36, beds.DECK, 0, light=True), props.prop(m, "ammo_box", -.5, -2.34, beds.DECK + .3, 70)
    fittings.rope(m, [(.5 + .13 * np.cos(t) * (1 + .03 * t / 6), -2.32 + .13 * np.sin(t), beds.DECK + .012 + .007 * t) for t in np.linspace(0, 19, 40)], .011, 5)


def shield(m):
    """Two halves of a water boiler's shell, curved away from whoever shoots, with the gun between them."""
    for s in (-1, 1):
        shell_ = lambda a, z: np.stack([s * (.06 + .42 * np.sin(a)), .46 * (1 - np.cos(a)), z], -1)
        net = sheet(m, shell_, np.linspace(0, 1.15, 7), np.linspace(-.36, .4, 5), (0, -1, 0), tint="#8b9a8e", inner="#5f6a61", lip=.008, rust=lambda p: eaten(.9, [(s * .3, .1, -.3, .4)], low=-.36, seed=5 + s)(p))
        for z in (-.358, .396):
            tube(m, "steel", net[0] + (0, .004, z + .36), .011, 5, tint="#4a5048")
        for k in (0, -1):
            rod(m, "steel", net[0, k] + (0, .004, 0), net[-1, k] + (0, .004, 0), .009, 5, tint="#4a5048")
        beam(m, "iron", (s * .06, .03, -.1), (s * .44, .2, -.1), .02, .03, None, 0, tint=DARK)
    with m.at(.25, .085, .18, turn=32):
        beds.shot(m, 0, 0), beds.shot(m, .07, -.2), beds.shot(m, -.1, .05)
    box(m, "steel", (-.07, -.016, .11), (.07, -.004, .4), .002, tint="#8b9a8e")


def marks(m, c):
    """The service's name along the bonnet, what somebody sprayed over its crest, and a red rag on a whip."""
    for s in (1, -1):
        flat(m, "steel", [("#d8cfb0", lay("ADUANA · ISLA ROSA", "block", fit=(.78, .085)))], over=on_side(c, s, .56, .535, .004))
    flat(m, "steel", [("#a02f25", lay("NO|PASAN", "marker", fit=(.62, .3)))], over=on_side(c, -1, -.83, .84, .005))
    tube(m, "steel", [(-.84, -.5, 1.0), (-.85, -.56, 1.7), (-.86, -.68, 2.5), (-.86, -.82, 3.1)], [.009, .007, .005, .003], 5, tint="#4a4843")
    wave = np.array([[(-.86 + .03 * np.sin(u * 7 + v * 2), -.68 - .09 * v - .52 * u, 2.52 + .33 * v - .1 * u * u - .05 * u * (1 - v)) for u in np.linspace(0, 1, 7)] for v in (0, .5, 1)])
    cloth.sheet(m, wave[::-1], "plain", "#a8332b", vary=0)

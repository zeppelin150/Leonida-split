"""The fruit carrier's lorry: a flat-nosed cab, royal blue with a white band, and a bed fenced with painted boards, each from another market. Whoever
stands at the gun has hung up the parasol from the juice stand."""
import numpy as np

from parts import fittings, furniture, props
from parts.wear import band, patches
from pictures.signs import drawing
from shop.letters import flat, lay, moved
from shop.outline import rounded
from shop.solids import beam, box, lathe, plate, rod, tube

from . import fights_beds as beds
from . import fights_fit as fit
from . import fights_gear as gear
from . import fights_round as rounds
from .fights_cars import Cab, Car, cab, shoulder, side
from .fights_skin import curve, eaten, rubbed, sheet

ROYAL, BAND, DARK, NOSE, TAIL = "#2c5a92", "#ddd6c2", "#2b2826", 2.62, -2.62
BOARDS = ("#c09a45", "#96392e", "#4b7d61", "#c9bfa4", "#3f6a8d", "#b56a42")


def body():
    """The shape of its sides, its dents and where it rusts."""
    knocks = [(.86, 1.3, .7, .2, .03)], [(-.86, 2.3, .75, .25, .06), (-.86, 1.2, 1., .2, .02)]
    rust = eaten(.7, [(s * .86, 1.67, .95, .22) for s in (1, -1)] + [(.86, 1.02, .6, .3), (-.86, 2.5, .5, .3)], low=.5, seed=21)
    return Car(curve((.9, .87), (2., .87), (2.4, .85), (2.5, .815), (2.56, .765)), curve((.4, -.03), (.6, -.006), (.85, 0), (1.2, -.014)),
               [.42, .5, .58, .66, .74, .82, .819, .9, .98, 1.06, 1.1, 1.3], lambda y: np.full(np.shape(y), 1.17), [(1.674, .42, .48, 2.3)], sill=.42, round_=.03, inset=.006, paint=ROYAL, chalk=.3, mud=.55, rust=rust,
               knocks=knocks, primer=rubbed(.7, [((.86, 1.2, 1.1), (.86, 1.3, .9), .15), ((-.8, 2.5, .6), (-.8, 2.5, 1.1), .1)], seed=9))


def truck(m):
    """All of it, in the order it was put together."""
    c = body()
    shell(m, c), nose(m, c), visor(m), deck(m), fence(m), load(m), parasol(m)
    fit.interior(m, c, .8, 1.0, 2.42, 1.17, "#7a3d33", "#2f4a6b", wheel=(-.36, 2.02), seat_y=1.4, seat_z=.9, lip=.17, head=-.03)
    _sills(m)
    box(m, "iron", (-.79, 1.14, .46), (.79, 2.22, .92), .02, tint="#2b2724")          # the engine, which the driver sits on
    wheels(m, c)


def _sills(m):
    """Under the windows, from the door cards up to the cab's lining, and a shelf in each corner beside the dashboard: there one looked into the bare door."""
    for s in (1, -1):
        m.quads("plastic", [[(s * .803, 1.03, 1.177), (s * .803, 2.45, 1.177), (s * .795, 2.45, 1.199), (s * .795, 1.03, 1.199)][::-s]], tint="#2f4a6b")
        m.quads("plastic", [[(s * x, y, 1.176) for x, y in q[::s]] for q in (((.803, 2.3), (.84, 2.3), (.833, 2.38), (.79, 2.4)), ((.79, 2.4), (.833, 2.38), (.81, 2.462), (.7, 2.42)),
                                                                          ((.7, 2.42), (.81, 2.462), (.765, 2.53), (.7, 2.55)))], tint="#22201e")


def shell(m, c):
    """A door that is cut by the wheel arch, a corner before and behind it, and a tall cab with a little window at the back."""
    for s in (1, -1):
        for y0, y1, paint in ((2.2, 2.56, None), (1.22, 2.2, "#3a6a9e" if s > 0 else None), (.96, 1.22, None)):
            side(m, c, s, y0, y1, paint), shoulder(m, c, s, y0, y1, paint, gap=.1)
        gear.handle(m, s * c.half(1.33, 1.04), 1.34, 1.045, s), gear.mirror(m, s * .86, 2.24, 1.42, s, .14, .26)
        for z in (.66, 1.02):
            rod(m, "steel", (s * .875, 2.205, z), (s * .875, 2.205, z + .07), .012, 6, tint=ROYAL)
    g = Cab((.975, 2.53), (1.0, 2.2), 1.2, .72, (.825, .735), ((.1, .8),), crown=.07, bow=.05)
    cab(m, c, g, rust=eaten(.45, [(.3, 1.1, 1.95, .3)], low=1.2, seed=4), glass=("front", "rear", 1))
    back = lambda x, z: np.stack([x, .962 + 0 * x, z], -1)
    sheet(m, back, np.linspace(-.868, .868, 7), np.array([.45, .7, .95, 1.205]), (0, -1, 0), tint=c.paint)
    for s in (1, -1):
        box(m, "steel", (min(s * .8, s * .866), .952, .45), (max(s * .8, s * .866), .968, 1.2), 0, tint="#27486f")
    for x in (-.36, .24):
        tube(m, "iron", [(x, 2.6, 1.215), (x + .2, 2.57, 1.27), (x + .42, 2.55, 1.3)], .007, 4, tint="#191817")


def nose(m, c):
    """A flat face with a white band across it, four round lamps in black surrounds and a mouthful of teeth along the bumper."""
    bow = lambda x: NOSE - .01 - .055 * (np.abs(x) / .77) ** 5
    face = lambda x, z: np.stack([x, bow(x), z], -1)
    xs = np.array([-.77, -.7, -.56, -.36, -.18, 0, .18, .36, .56, .7, .77])
    coat = c.coat(ROYAL)
    sheet(m, face, xs, np.array([.44, .56, .68, .8, .8599, .8601, .9, 1.12, 1.1201, 1.198]), (0, 1, 0), tint=lambda p: np.where(((p[:, 2:] > .86) & (p[:, 2:] < 1.12005)), c.coat(BAND)(p), coat(p)),
          rust=eaten(.6, [(.5, NOSE, .6, .3), (-.3, NOSE, 1.15, .2)], low=.6, seed=7), primer=c.primer, inner="#27486f")
    for s in (1, -1):
        tube(m, "steel", [(s * .768, 2.563, .44), (s * .768, 2.563, 1.196)], .011, 7, tint="#27486f")          # where the corner is folded on to the face
        with m.at(0, bow(.56) + .004, 0, turn=180):
            plate(m, "plastic", rounded(.4, .2, .09, 3, s * .5, .72), .05, tint=DARK, y=-.014)          # goes back into the face, which bends away behind it
        gear.lamp_round(m, s * .41, bow(.5) + .024, .72, .075), gear.lamp_round(m, s * .59, bow(.5) + .024, .72, .075, broken=s < 0)
        gear.block_lamp(m, (s * .7 - .05, bow(.7) - .02, .95), (s * .7 + .05, bow(.7) + .03, 1.03), "#c87522")
    for z in np.linspace(.63, .81, 6):
        beam(m, "plastic", (-.28, NOSE - .006, z), (.28, NOSE - .006, z), .02, .014, None, 0, tint=DARK)
    with m.at(0, NOSE - .004, 0, turn=180):
        on_it = lambda q: (np.stack([q[:, 0], .004 + .055 * (np.abs(q[:, 0]) / .77) ** 5, q[:, 1]], -1), np.repeat([[0, -1., 0]], len(q), 0))          # the face's own bend
        flat(m, "steel", [("#a8332b", moved(lay("FRUTAS MILAGRO", "lobster", fit=(1.05, .17)), 0, .992))], over=on_it)
    gear.bumper(m, NOSE + .04, .48, .87, 1, .2, stuff="steel", tint="#8f2a22", bend=.04, rusty=.35)
    with m.at(0, NOSE + .118, 0, turn=180):
        for k in range(13):
            x, w, h = (k - 6) * .115, m.rnd(.045, .055), m.rnd(.07, .1)
            part = .025 / h          # the bumper's face turns in at .54, and the tooth with it
            shape = np.array([(x - w, .565), (x - w + w * part, .54), (x, .565 - h), (x + w - w * part, .54), (x + w, .565)])
            lie = .076 - np.interp(shape[:, 1], (.48, .54, .582), (.034, .03, .016)) - .04 * (1 - np.abs(shape[:, 0]) / .82)
            m.put("steel", np.insert(shape, 1, lie, 1), [(1, 2, 3), (0, 1, 3), (0, 3, 4)], np.repeat([[0, -1., 0]], 5, 0), tint="#e6dfca")
    gear.plate(m, 0, NOSE + .128, .385, 1, "ROSA 0913"), box(m, "iron", (-.7, NOSE - .12, .36), (.7, NOSE - .1, .6), 0, tint="#211e1b")


def visor(m):
    """The saying over the windscreen, on a board in front of the roof, with horns beside it."""
    with m.at(0, 2.32, 1.93, turn=180, tip=-10):
        plate(m, "steel", rounded(1.5, .27, .05, 3, 0, .14), .014, tint="#e0bd52"), flat(m, "steel", [("#7d2a24", moved(lay("DIOS PERDONA", "slab", fit=(1.32, .17)), 0, .142))], -.003)
        beds.wear(m, [(-.74, .02), (.74, .26)], .3, -.0035)
        for x in (-.6, .6):
            rod(m, "iron", (x, .02, .06), (x, .24, .0), .01, 5, tint=DARK)
    for s in (1, -1):
        with m.at(s * .3, 1.55, 2.02, tip=-90):
            lathe(m, "chrome", [(0, -.25), (.02, -.25), (.02, 0), (.028, .1), (.05, .2), (.085, .26), (.08, .262), (.045, .19), (.02, .12), (0, .12)], seg=12, limit=60, tint="#9a968a")
        rod(m, "iron", (s * .3, 1.5, 1.95), (s * .3, 1.5, 2.01), .014, 5, tint=DARK), rod(m, "iron", (s * .3, 1.4, 1.95), (s * .3, 1.4, 2.01), .014, 5, tint=DARK)


def deck(m):
    """A flat bed of thick boards on cross bearers, an iron edge round it with rope hooks, its tail lamps hanging below."""
    for k, x in enumerate(np.linspace(-.81, .81, 10)):
        beam(m, "dock", (x, TAIL + m.rnd(-.015, .015), beds.DECK - .025), (x, .86 + m.rnd(-.015, .015), beds.DECK - .025), .172, .05, None, .005, .8, "bevel", vary=.12)
    for y in np.linspace(TAIL + .15, .7, 8):
        beam(m, "iron", (-.88, y, .965), (.88, y, .965), .07, .12, None, 0, tint="#2f2a26")
    for s in (1, -1):
        beam(m, "iron", (s * .44, TAIL + .05, .84), (s * .44, 1.0, .84), .07, .14, None, 0, tint="#2f2a26")
        beam(m, "steel", (s * .915, TAIL - .02, 1.02), (s * .915, .88, 1.02), .03, .1, None, .005, tint=BOARDS[1])
        for y in np.arange(-2.4, .8, .46):
            fittings.hoop(m, (s * .94, y, .96), (0, 1, 0), .03, .007, "iron", 7, "#4a443c")
        for y in (1.0, -.9):
            box(m, "iron", (min(s * .44, s * .5), y - .3, .42), (max(s * .44, s * .5), y - .2, .9), 0, tint="#2f2a26")
    for y in (TAIL - .02, .88):
        beam(m, "steel", (-.93, y, 1.02), (.93, y, 1.02), .03, .1, None, .005, tint=BOARDS[1])
    for s in (1, -1):
        gear.block_lamp(m, (s * .72 - .11, TAIL - .05, .8), (s * .72 + .11, TAIL - .01, .9), "#8f2018"), gear.block_lamp(m, (s * .48 - .07, TAIL - .05, .8), (s * .48 + .07, TAIL - .01, .9), "#c87522")
        beam(m, "iron", (s * .6, TAIL - .01, .78), (s * .6, TAIL - .01, .99), .05, .02, (0, 1, 0), 0, tint=DARK)
    with m.at(0, TAIL - .03, 0):
        box(m, "steel", (-.3, -.012, .77), (.3, 0, .93), .003, tint="#e0bd52"), flat(m, "steel", [("#7d2a24", moved(lay("YO NO", "slab", fit=(.48, .1)), 0, .85))], -.0145)
    gear.plate(m, 0, TAIL - .05, .7, -1, "ROSA 0913", lean=3)


def fence(m):
    """Painted boards between stakes on both sides, higher in front, and two that were put back upside down."""
    fruit = ("pineapple", "sun", "palm", "fish")
    for s, a, b in ((-1, (-.9, .84), (-.9, TAIL)), (1, (.9, TAIL), (.9, .84))):
        with m.along(a, b, beds.DECK):
            long = .84 - TAIL
            for x in np.linspace(.06, long - .06, 6):
                box(m, "paint", (x - .035, .0, -.1), (x + .035, .045, .68), .005, tint=BOARDS[3])
            rows = []
            for k, z in enumerate((.03, .245, .46)):
                for j, (x0, x1) in enumerate(((.01, long * .48), (long * .485, long - .01))):
                    rows.append((x0, x1, z, m.rnd(-.6, .6)))
                    with m.at(x0, -.012, z, lean=rows[-1][-1]):
                        board(m, x1 - x0, BOARDS[(k * 2 + j + (s > 0) * 3) % 6], .2)
            for k in range(3):
                painted(m, long * (.17 + .33 * k), fruit[(k + (s > 0)) % 4], rows)
            if s > 0:
                for x, z in ((.6, .5), (.72, .46), (1.9, .2), (2.05, .24), (2.2, .31)):
                    beds.shot(m, x, z, -.04, .12)


def painted(m, x, name, rows):
    """One picture of the signwriter across three boards; between the boards there is nothing to paint."""
    flat(m, "gloss", [(p, moved(q, x, .1, size=.48)) for p, q in drawing(name)] + [("-", [gaps(rows)])], -.0395)


def gaps(rows, edge=.006, high=.2):
    """What lies open between the boards of a fence, and the edge of each that falls away towards it. rows: from, to, how high, and how far it was nailed on crooked."""
    at = lambda row, x: row[2] - (x - row[0]) * np.sin(np.radians(row[3]))
    out = [np.array([(rows[0][1] - edge, -.05), (rows[1][0] + edge, -.05), (rows[1][0] + edge, .75), (rows[0][1] - edge, .75)])]
    for low, up in zip(rows, rows[2:]):
        ends = [(x, at(low, x) + high, at(up, x)) for x in low[:2]]
        out.append(np.array([(x, a - edge) for x, a, _ in ends] + [(x, max(a, b) + edge) for x, a, b in ends[::-1]]))
    return out


def board(m, long, tint, high):
    """One painted board of the fence, from 0 to long, scuffed where crates were dragged over it, with rain streaks from its upper edge."""
    box(m, "paint", (0, -.024, 0), (long, 0, high), .005, .6, tint=tint, vary=.04)
    patches(m, "chips", .01, long - .01, .01, high - .01, .62, y=-.024, cut=.22, low=.4), band(m, "streaks", .01, long - .01, high - .01, high * .9, .5, y=-.0268)


def load(m):
    """Sandbags across the front of the bed and behind the boards, crates that still smell of mango, the gun on its post."""
    sacks(m)
    beds.sacks(m, [(-.66, -2.1 + .5 * k, beds.DECK) for k in range(4)], turn=90), beds.sacks(m, [(-.66, -1.85 + .5 * k, beds.DECK + .18) for k in range(3)], turn=90)
    beds.gun(m, beds.DECK, shield, back=dict(y=.05, x=.2))
    props.prop(m, "crate_wood", .62, -.55, beds.DECK, 86, light=True), props.prop(m, "crate_wood", .6, -.5, beds.DECK + .34, 99, light=True), props.prop(m, "crate_wood", .15, .2, beds.DECK, 4, light=True)
    props.prop(m, "ammo_box", .6, -1.2, beds.DECK, 80), props.prop(m, "ammo_box", .68, -1.34, beds.DECK, 95), props.prop(m, "gas", -.45, .18, beds.DECK, tint="#b9c2c4", light=True)


def sacks(m):
    """The wall behind the cab that stops what the cab doesn't."""
    with m.at(z=beds.DECK):
        rounds.wall(m, ((.82, .6), (-.82, .6)), .62, worn=.35, much=1)


def shield(m):
    """The lid of a chest freezer with a slot sawn in it: thick, rounded, white once."""
    for part in beds.slotted(rounded(.86, .74, .08, 3, 0, .06), .08, -.06, .1):
        plate(m, "steel", part, .05, tint="#c9c5b6")
    beds.wear(m, [(-.44, -.34), (-.05, .4)], .55), beds.wear(m, [(.05, -.34), (.44, .4)], .4)
    for x, z in ((-.3, .2), (-.18, -.12), (.22, .28), (.3, -.1), (.16, .05)):
        beds.shot(m, x, z, 0, .12)
    with m.at(.24, -.003, .32, lean=-4):
        flat(m, "steel", [("#3d6f9a", lay("FRÍO POLO", "motel", fit=(.3, .07)))], 0)


def parasol(m):
    """The juice stand's parasol, lashed to the corner stake, its stripes gone pale."""
    with m.at(-.78, -2.3, beds.DECK - .25):
        furniture.umbrella(m, 0, 0, 0, 1.02, 2.35, "round", ("#c9553f", "#e6dcc0"), pole="#a29a86", foot=False, lean=6, turn=20)
    for z in (1.3, 1.6):
        fittings.hoop(m, (-.8, -2.3, z), (0, 0, 1), .045, .012, "rope", 8, "#b0a587")


def wheels(m, c):
    """Two wheels in front under the cab and two behind under guards of bent plate, a spare slung between, the tank on its side."""
    fit.rolling(m, c, (("#b9452f", 6), ("#b9452f", 6), ("#b9452f", 6), ("#7d7a70", 8)), x=.765, flaps=-2.24, back=-2.5, front=2.45, z=.62, tank=False)
    for s in (1, -1):
        a = np.linspace(.12, np.pi - .12, 9)
        y, z = -1.674 + .49 * np.cos(a), .41 + .47 * np.sin(a)
        for flip, r in ((1, 1.), (-1, .985)):
            net = np.stack([np.stack([0 * a + x, -1.674 + (y + 1.674) * r, .41 + (z - .41) * r], -1) for x in (s * .9, s * .6)][::-s * flip])
            m.grid("steel", net, tint=DARK)
        for x in (s * .9, s * .6):                                   # the rolled edge of the guard
            tube(m, "steel", np.stack([0 * a + x, y, z], -1), .011, 5, tint=DARK)
    with m.at(.58, -.3, .62, tip=90), m.at(z=-.35):
        lathe(m, "steel", [(0, 0), (.16, 0), (.19, .02), (.19, .68), (.16, .7), (0, .7)], seg=14, limit=35, tint="#77746a")
    with m.at(-.5, -.35, .66, lean=90):
        gear.wheel(m, 0, 0, 0, 1, .36, .2, "#8a8678", 6, lugs=False)

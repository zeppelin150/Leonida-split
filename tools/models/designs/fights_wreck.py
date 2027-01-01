"""A family saloon of the eighties, as the barricades have it: burnt out on its rims, or turned over on its roof. Front to +y, wheels down."""
import numpy as np

from parts import military
from parts.fittings import bend, hoop
from shop.colour import tint as light
from shop.finish import noise
from shop.letters import flat, lay
from shop.solids import beam, box, lathe, rod, tube

from . import fights_gear as gear
from .fights_cars import Cab, Car, arches, cab, lid, on_side, shoulder, side
from .fights_skin import curve, dented, eaten, rubbed, sheet

NOSE, TAIL = 2.08, -2.1
AXLES = (1.33, -1.33)


def saloon(paint, knocks=((), ()), **how):
    """The shape of it. The sides are cut low enough for a car that has sunk."""
    return Car(curve((-2.16, .74), (-1.9, .82), (-1., .865), (.8, .865), (1.7, .84), (2.14, .745)), curve((.18, -.08), (.3, -.03), (.52, 0), (.7, -.012), (.95, -.045)),
               [.2, .29, .38, .47, .56, .65, .74, .82, .98], curve((-2.16, .8), (-1.3, .85), (.9, .86), (1.6, .81), (2.14, .7)), [(1.33, .3, .37, 2.2), (-1.33, .3, .37, 2.2)],
               sill=.2, round_=.045, inset=.035, paint=paint, knocks=knocks, **how)


def ash(tint="#553325", pale=.5, char=.95, seed=0.):
    """Steel that has been through a fire: brown and orange where it got hottest, grey ash along its upper edges, black where the tyres burned."""
    rust, orange, grey, black = light(tint), light("#94562f"), light("#a8a196"), light("#26211d")

    def at(p):
        lumps, fine, wide = noise(p, .45, seed + 1), noise(p, .15, seed + 2), noise(p, 1.1, seed + 3)
        mix = lambda rgb, other, how: rgb * (1 - np.clip(how, 0, 1))[:, None] + other * np.clip(how, 0, 1)[:, None]
        rgb = mix(np.repeat(rust[None], len(p), 0), orange, 1.8 * (lumps - .42))
        rgb = mix(rgb, grey, pale * np.clip(3.2 * (wide + .35 * fine - .72), 0, 1))
        near = np.min([np.hypot(np.abs(p[:, 1]) - 1.33, p[:, 2] - .3), np.full(len(p), 9.)], 0)
        return mix(rgb, black, char * np.clip(1.35 - near / .6 + 1.2 * (fine - .5) + .9 * np.clip(.42 - p[:, 2], 0, 1), 0, 1))
        up = np.clip((p[:, 2] - .78) / .06, 0, 1)
        rgb = mix(rgb, grey * 1.25, pale * up * np.clip(3.5 * (noise(p * (1, .3, 1), .12, seed + 4) - .45), 0, 1))                    # ash that the rain has washed into streaks
        over = np.exp(-((p[:, 2] - 1.) / .2) ** 2) * (np.abs(p[:, 1] + .25) < 1.2) * (.35 + 1.1 * noise(p, .28, seed + 5))
        return mix(rgb, black, char * over)                                                              # soot where the flames came out of the windows
    return at


PANELS = (("wing", .87, NOSE), ("front door", 0., .87), ("rear door", -.93, 0.), ("quarter", -2.1, -.93))


def shell(m, c, coats, gone=(), stuff="steel", inner="#4a3a30", **look):
    """The four panels of each side with their shoulders. coats gives a panel (its name and side) another look than the rest; gone are missing ones."""
    for s in (1, -1):
        for name, y0, y1 in PANELS:
            if (name, s) in gone:
                continue
            what, tint = coats.get((name, s), (stuff, None))
            side(m, c, s, y0, y1, tint, stuff=what, inner=inner, **look), shoulder(m, c, s, y0, y1, tint, stuff=what, inner=inner, inset=.035 if "door" not in name else .0, rust=None)


def glasshouse(crush=0.):
    """The upper half of the saloon, with its roof pressed down by crush."""
    return Cab((-1.36, .96), (-.98, .22), .895, .44 - crush, (.805, .6), ((.17, .46), (.51, .84)), crown=.045, bow=.05, posts=.07, sash=(.06, .92))


def ends(m, c, look, lamps=True, front=True, back=True):
    """Nose and tail: pressed panels with holes where the lamps and the grille were."""
    for s, on in ((1, front), (-1, back)):
        y = (NOSE if s > 0 else TAIL) - s * .008
        face = lambda x, z, y=y, s=s: np.stack([x, y - s * .05 * (np.abs(x) / .75) ** 4, z], -1)
        top = .745 if s > 0 else .84
        holes = [(-.7, .52, -.46, .67), (.46, .52, .7, .67)] + ([(-.4, .52, .4, .67)] if s > 0 else [])
        if on:
            sheet(m, face, np.array([-.755, -.7, -.46, -.4, 0, .4, .46, .7, .755]), np.array([.24, .38, .52, .67, top]), (0, s, 0), holes=holes, lip=.06, inner="#3a2e27", **look)
    for s in (1, -1) if lamps else ():
        for x in (-.58, .58):
            hoop(m, (x, NOSE - .07, .595), (0, 1, 0), .06, .008, "iron", 8, "#4a3a30")


def burnt(m, paint="#c9a23a"):
    """The taxi: on its rims, glass and rubber gone, one wing still yellow, the bonnet sprung and its springs showing where the seats were. 11,000 triangles."""
    knocks = [(.86, 1.5, .6, .3, .07), (.86, -.4, .5, .35, .05)], [(-.86, .4, .55, .35, .09), (-.86, -1.9, .6, .3, .08)]
    fire = ash(seed=1.)
    c = saloon(fire, knocks)
    left = Car.coat(c, paint, mud=.5, soot=.55), eaten(1., [(-.8, 1.2, .8, .5)], low=.2, seed=3)
    look = dict(tint=fire, stuff="steel")
    with m.at(0, 0, -.1):
        for name, s in (("wing", 1),):
            side(m, c, s, .87, NOSE, left[0], inner="#4a3a30"), shoulder(m, c, s, .87, NOSE, left[0], inner="#4a3a30", rust=left[1])
        shell(m, c, {}, gone=(("wing", 1), ("front door", -1)))
        cab(m, c, glasshouse(), inside="#4a3a30", glass=(), tint=fire, seal=False, knocks=[(.2, -.3, 1.38, .4, .07), (-.35, .1, 1.38, .25, .04)])
        with m.at(0, .93, .9, tip=9), m.at(0, -.93, -.9):
            lid(m, c, .96, NOSE - .06, crown=.02, bulge=(.5, .02), knocks=[(0, 1.6, .9, .3, .06), (.5, 1.2, .9, .2, -.05)], inner="#4a3a30", **look)
        lid(m, c, -2.06, -1.38, crown=.02, knocks=[(.2, -1.8, .9, .3, .07)], inner="#4a3a30", **look)
        ends(m, c, look), arches(m, c, tint="#2a211c", both=True), guts(m)
        for s in (1, -1):
            beam(m, "rust", (-.8, (2.1 if s > 0 else -2.13), .4), (.8, (2.05 if s > 0 else -2.12), .38 if s > 0 else .46), .03, .12, None, .006, tint="#8f7563")
    for k, (s, y) in enumerate(((1, 1.33), (-1, 1.33), (1, -1.33), (-1, -1.33))):
        with m.at(0, 0, 0, lean=(3, -4, 0, 5)[k]):
            gear.wheel(m, s * .74, y, .17, s, .285, .19, "#7a5a48", 8, bare=True, hub="#4a3a30", seg=16)
        hoop(m, (s * .74, y, .03), (0, 0, 1), .19, .012, "iron", 11, "#3a322c")          # the wires of the tyre, which is all that is left of it


def guts(m, open_=-1):
    """What one sees through the empty windows: a floor of ash, seat frames and their springs, a bare wheel, the engine under the sprung bonnet."""
    box(m, "rust", (-.8, -2.04, .2), (.8, 2.0, .24), 0, .6, tint="#57483e")
    for y in (.93, -1.4):
        box(m, "rust", (-.78, y, .24), (.78, y + .03, .88), 0, .6, tint="#57483e")
    for x in (-.4, .4):
        springs(m, x, .1, .3, .5), springs(m, x, -.85, .3, .62)
    with m.at(-.38, .62, .82, tip=62):
        hoop(m, (0, 0, 0), (0, 0, 1), .18, .007, "iron", 14, "#3a2e28"), rod(m, "iron", (0, 0, -.4), (0, 0, 0), .018, 6, tint="#3a2e28"), beam(m, "iron", (-.17, 0, 0), (.17, 0, 0), .02, .006, None, 0, tint="#3a2e28")
    box(m, "rust", (-.3, 1.15, .3), (.28, 1.75, .66), .03, tint="#6b5a4e"), box(m, "iron", (-.16, 1.2, .66), (.14, 1.7, .76), .03, tint="#4a423a")
    for x in (-.55, .2, .5):
        military.spill(m, x, m.rnd(-.8, .5), .24, .3, .07, tint="#6e675e")


def springs(m, x, y, z, w):
    """The frame of a seat and the zigzag wires that held its foam. 300 triangles."""
    for a, b in (((-w / 2, -.25, 0), (-w / 2, .25, 0)), ((w / 2, -.25, 0), (w / 2, .25, 0))):
        rod(m, "iron", np.add(a, (x, y, z)), np.add(b, (x, y, z)), .012, 5, tint="#5b463a")
    loop = [(x - w / 2, y - .27, z), (x - w / 2, y - .4, z + .52), (x + w / 2, y - .4, z + .52), (x + w / 2, y - .27, z)]
    tube(m, "iron", bend(loop, .08, 2), .013, 5, tint="#5b463a")
    for k in range(4):
        a = x - w * .36 + w * .24 * k
        tube(m, "iron", [(a + .03 * (-1) ** j, y - .28 - .02 * j, z + .04 + .07 * j) for j in range(7)], .0035, 3, tint="#7a5c4b")
        tube(m, "iron", [(a + .03 * (-1) ** j, y - .22 + .075 * j, z + .01) for j in range(7)], .0035, 3, tint="#7a5c4b")


def upturned(m, paint="#b9c7bd", sign="AUTO ESCUELA"):
    """A small car on its crushed roof, its wheels in the air: floor, tunnel, exhaust and tank for everybody to see. 10,000 triangles. Its belly is 1.18 up."""
    rust = eaten(.8, [(s * .86, y, .6, .4) for s in (1, -1) for y in (1.3, -1.3, 0)], low=.2, seed=6)
    c = saloon(paint, ([(.86, .2, .7, .4, .1), (.86, 1.6, .6, .25, .06)], [(-.86, -.5, .7, .35, .08)]), mud=.7, rust=rust, primer=rubbed(.7, [((.84, -2, .8), (.84, 2, .8), .12)], seed=2))
    with m.at(0, 0, 1.3, lean=180), m.at(lean=2):
        shell(m, c, {("front door", 1): ("steel", c.coat("#7f4a38"))}, stuff="steel")
        cab(m, c, glasshouse(.06), inside="#3d3a36", glass=("rear",), knocks=[(.4, .1, 1.3, .5, .1), (-.5, -.5, 1.3, .5, .08)], seal=True)
        lid(m, c, .96, NOSE - .02, crown=.02, rust=rust, inner="#3d3a36"), lid(m, c, -2.08, -1.38, crown=.02, rust=rust, inner="#3d3a36")
        ends(m, c, dict(tint=c.paint, rust=rust), lamps=False), arches(m, c, both=True)
        belly(m)
        for s in (1, -1):
            flat(m, "steel", [("#a8332b", lay(sign, "block", fit=(.78, .13)))], over=on_side(c, s, .43 if s < 0 else -.46, .62, .004))
            gear.bumper(m, NOSE + .02 if s > 0 else TAIL - .02, .4, .78, s, .12, tint="#6e6b64")
        gear.plate(m, 0, NOSE + .12, .4, 1, "ROSA 1180"), gear.seat(m, 0, .1, .3, 1.3, "#57584f", .5), gear.seat(m, 0, -.8, .3, 1.3, "#57584f", .5, torn=False)
        for s in (1, -1):
            for y in AXLES:
                gear.wheel(m, s * .74, y, .28, s, .29, .17, "#a9a8a2", 7, lugs=False, seg=16)


def belly(m):
    """The underside of a saloon: a ribbed floor with a tunnel, box members, arms and axle, a tank, the exhaust with a hole in it."""
    oil = "#4a423a"
    sheet(m, dented(lambda x, y: np.stack([x, y, .205 + .07 * np.exp(-(x / .13) ** 2) * (y > -1.2) + .007 * np.sin(y * 24) * (np.abs(x) > .2)], -1), (0, 0, 1), []),
          np.array([-.79, -.6, -.4, -.2, -.1, 0, .1, .2, .4, .6, .79]), np.linspace(-2.06, 1.0, 33), (0, 0, -1), tint=lambda p: light("#5f5a50") * (.55 + .9 * noise(p, .5, 3))[:, None],
          rust=eaten(.9, [(.5, -.3, .2, .6), (-.5, .6, .2, .4)], low=-.2, seed=4), stuff="steel")
    over = [(-.74, .214), (-.2, .214), (-.1, .284), (.1, .284), (.2, .214), (.74, .214)]          # its other side, plain, for whoever looks in through the arches
    m.grid("steel", np.array([[(x, y, h if y > -1.25 else .214) for x, h in over] for y in (-2.03, -1.31, -1.2, .95)]), tint="#3a3630")          # flat where the tunnel has not begun
    look = dict(tint=oil, bevel=0)
    for s in (1, -1):
        beam(m, "iron", (s * .5, -2., .17), (s * .5, 2., .17), .08, .07, **look), rod(m, "iron", (s * .3, 1.25, .2), (s * .7, 1.33, .24), .03, 6, tint=oil)
        lathe(m, "iron", [(0, .2), (.05, .2), (.055, .3), (.035, .32), (.035, .5)], s * .58, 1.33, 0, seg=8, tint="#2f2a26")
    rod(m, "iron", (-.68, -1.33, .28), (.68, -1.33, .28), .035, 7, tint=oil), lathe(m, "iron", [(0, -.12), (.1, -.08), (.12, 0), (.1, .08), (0, .12)], 0, -1.33, .28, seg=9, tint=oil)
    box(m, "iron", (-.28, 1.05, .12), (.26, 1.75, .6), .04, tint="#37322d"), box(m, "iron", (-.7, 1.9, .2), (.7, 1.98, .28), 0, tint=oil)
    box(m, "steel", (-.6, -1.02, .13), (.6, -.72, .22), .03, tint="#57534a"), rod(m, "iron", (.03, 1.05, .22), (.0, -1.25, .26), .03, 7, tint="#5e584e")
    tube(m, "rust", [(.2, 1.1, .2), (.3, .6, .14), (.3, -.1, .14), (.3, -.6, .1), (.34, -1.25, .12), (.45, -1.6, .15), (.45, -2.18, .18)], .024, 6, tint="#9c8272")
    with m.at(.45, -1.95, .16, tip=90):
        lathe(m, "rust", [(0, -.305), (.03, -.3), (.08, -.28), (.08, .1), (0, .13)], seg=9, limit=40, tint="#a89684")

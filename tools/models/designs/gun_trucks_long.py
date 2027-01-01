"""The show truck: long, round-shouldered, dark red with a gold stripe its owner paid for by instalments. Now there is plate over the glass, sandbags lie
on the bonnet, and a lorry's tyre is chained to its nose."""
import numpy as np

from parts import props
from shop.letters import flat, lay, moved
from shop.outline import rounded
from shop.solids import beam, box, lathe, plate, rod, tube

from . import fights_beds as beds
from . import fights_fit as fit
from . import fights_gear as gear
from .fights_cars import Cab, Car, cab, lid, on_side, shoulder, side
from .fights_skin import curve, eaten, rubbed, sheet, steps

WINE, GOLD, TAIL, NOSE = "#6d2a2b", "#c19a4a", -2.64, 2.6
TREAD = "#8a8880"


def body():
    """The shape of its sides, its dents and where it rusts."""
    knocks = [(.9, 2.1, .7, .3, .05), (.9, -2.3, .7, .25, .06), (.9, -.9, .62, .25, .03)], [(-.9, 1.1, .62, .3, .035), (-.9, -2.2, .66, .2, .04)]
    rust = eaten(.55, [(s * .9, y, .9, .25) for s in (1, -1) for y in (1.67, -1.67)] + [(-.9, -.5, .5, .3)], seed=5)
    return Car(curve((-2.68, .8), (-2.4, .87), (-1., .9), (.9, .9), (2., .89), (2.4, .845), (2.62, .76)), curve((.3, -.07), (.5, -.022), (.72, 0), (.9, -.012), (1.1, -.05)),
               [.32, .4, .48, .56, .64, .72, .8, .88, .96, 1.2], curve((-2.68, .97), (1.1, .97), (2., .93), (2.4, .875), (2.64, .8)), [(1.674, .42, .475, 2.), (-1.674, .42, .475, 2.)],
               sill=.32, round_=.075, inset=.03, paint=WINE, low="#4d4a47", split=.399, mud=.4, rust=rust, knocks=knocks, flare=.022,
               primer=rubbed(.75, [((-.9, 1.9, .9), (-.85, 2.5, .8), .22), ((.9, -2.6, 1.), (.9, -1.9, 1.), .14), ((-.9, -.5, 1.), (-.9, 0, .9), .12)], seed=6))


def truck(m):
    """All of it, in the order it was put together."""
    c = body()
    shell(m, c), stripe(m, c), nose(m), face(m, c), tail(m, c), bed(m), bonnet(m), blinds(m)
    fit.interior(m, c, .8, vinyl="#3b3a3d", card="#35312f", bench=False, torn=False)
    fit.rolling(m, c, (("#a9a8a2", 6), ("#a9a8a2", 6), ("#a9a8a2", 6), ("#5a4a3e", 8)), x=.775, exhaust=-1)


def shell(m, c):
    """The panels of its sides and its bonnet."""
    for s in (1, -1):
        for y0, y1, inner in ((1.06, 2.47, "#3a2224"), (-.02, 1.06, None), (-.42, -.02, "#2b2927"), (TAIL, -.47, "#3a2224")):          # one sees in beside the seats
            bed_ = y1 < -.4
            side(m, c, s, y0, y1, inner=inner)
            shoulder(m, c, s, y0, y1, drop=.1 if bed_ else 0, inset=.03 if bed_ or y0 > 1 else .004, inner=None if bed_ else inner)
        gear.handle(m, s * c.half(.1, .86), .1, .865, s, "plastic", "#2a2826"), gear.mirror(m, s * .83, .95, 1.05, s, .15, .2, "#2a2826")
    g = Cab((-.405, 1.12), (-.24, .42), 1.043, .655, (.795, .66), ((.08, .85),), crown=.06, bow=.09)
    cab(m, c, g, inside="#2b2927", glass=("front", "rear"), rust=eaten(.3, low=1., seed=4))
    beam(m, "plastic", (-.7, 1.17, 1.035), (.7, 1.17, 1.035), .12, .02, tint="#1f1d1b")
    lid(m, c, 1.14, NOSE - .01, crown=.05, pull=.12, rust=eaten(.35, [(.3, 2.4, .9, .3)], low=.8, seed=2), knocks=[(-.2, 2.1, .95, .3, .035)])


def stripe(m, c):
    """Two gold lines that run the length of it and end in a flourish, broken where a wing was changed."""
    for s in (1, -1):
        for y0, y1, lines in ((1.08, 2.3, ((.905, .94),)), (.0, 1.04, ((.905, .94), (.68, .695))), (-.4, -.04, ((.905, .94), (.68, .695))), (-2.5, -.5, ((.905, .94),)), (-1.13, -.5, ((.68, .695),))):
            y = steps(y0, y1, .15)
            for low, high in lines:
                wave = -.05 * np.clip(y - 1.6, 0, 1) ** 2 - .012
                loop = np.concatenate([np.stack([s * y, low + wave], -1), np.stack([s * y, high + wave], -1)[::-1]])
                flat(m, "steel", [(GOLD, [[loop if s > 0 else loop[::-1]]])], over=on_side(c, s, 0, 0, .003), fade=1.)
    flat(m, "steel", [(GOLD, lay("EL FAVORITO", "script", fit=(.6, .16)))], over=on_side(c, -1, .5, .8, .004))


def nose(m):
    """A bull bar out of water pipe, welded to the frame by somebody in a hurry, with the tyre of a lorry chained across it."""
    y = NOSE + .09
    for s in (1, -1):
        tube(m, "steel", [(s * .5, 2.3, .42), (s * .5, y, .42), (s * .5, y + .02, .6), (s * .47, y, 1.02), (s * .4, y - .05, 1.08), (0, y - .05, 1.1)], .03, 8, tint="#57534c")
        tube(m, "steel", [(s * .5, y, .8), (s * .78, y - .08, .8), (s * .83, y - .2, .72), (s * .8, y - .25, .5), (s * .5, y, .46)], .024, 7, tint="#57534c")
    for z in (.46, .8):
        rod(m, "steel", (-.5, y, z), (.5, y, z), .026, 7, tint="#57534c")
    with m.at(.05, y + .03, .62, tip=-90):
        lathe(m, "rubber", [(.17, 0), (.18, -.015), (.3, -.02), (.34, .02), (.34, .14), (.3, .17), (.19, .165), (.17, .15), (.17, 0)], seg=22, limit=40, tint="#8f887c")
        lathe(m, "rubber", [(.27, .1705), (.265, .176), (.25, .1735)], seg=22, tint="#a79b85")
        with m.at(z=.076):
            gear._lugs(m, .336, .352, .062, 20)
    beds.hung_chain(m, (-.14, y + .05, .84), (.2, y + .05, .84), .0), beds.hung_chain(m, (-.05, y + .17, .87), (-.05, y + .21, .4), .0), beds.hung_chain(m, (.16, y + .17, .87), (.16, y + .21, .4), .0)
    gear.plate(m, -.3, y + .035, .55, 1, "ROSA 7150", lean=-3)
    for half, far in ((.5, .04), (.68, .1), (.77, .15)):                 # the dark under the lip of the bonnet
        box(m, "iron", (-half, NOSE - .4, .79), (half, NOSE - far, .862), 0, tint="#171412")


def face(m, c):
    """Long low lamps that reach round the corners, a bar of grille between them, a plastic bumper with a split in it."""
    front = lambda x, z: np.stack([x, NOSE - .14 * (np.abs(x) / .825) ** 4 + .03 * np.clip(.7 - z, 0, 1), z], -1)
    xs = np.array([-.825, -.77, -.66, -.52, -.36, -.18, 0, .18, .36, .52, .66, .77, .825])
    sheet(m, front, xs, np.array([.33, .42, .5, .575]), (0, 1, 0), stuff="plastic", tint=c.coat("#4d4a47"), lip=.03, inner="#211f1d")
    sheet(m, lambda x, z: front(x, z) - (0, .03, 0), xs, np.array([.54, .85]), (0, 1, 0), stuff="plastic", tint="#191817", lip=0)
    sheet(m, front, xs, np.array([.78, 1.1]), (0, 1, 0), hi=lambda x: c.top(front(x, 0 * x + .8)[..., 1]) + c.round - .002, tint=c.paint, inner="#3a2224")
    sheet(m, front, xs[4:9], np.array([.66, .69]), (0, 1, 0), tint=c.coat(GOLD))
    for s in (1, -1):
        part = np.sort(s * np.array([.36, .44, .54, .63, .7, .76, .805]))
        sheet(m, front, part, np.array([.595, .61, .755, .77]), (0, 1, 0), stuff="plastic", tint="#b9c0ba" if s > 0 else "#33322f", lip=.02)
        sheet(m, lambda x, z: front(x, z) + (0, .004, 0), part[-3:] if s > 0 else part[:3], np.array([.6, .765]), (0, 1, 0), stuff="plastic", tint="#c0792a", lip=.01)
    box(m, "iron", (-.55, NOSE - .2, .3), (.55, NOSE - .17, .6), 0, tint="#211e1b")


def tail(m, c):
    """No tailgate any more: a grating of bars welded across, cans strapped behind it, tall lamps in the corners."""
    for s in (1, -1):
        sheet(m, lambda x, z: np.stack([x, TAIL + .004 + 0 * x, z], -1), np.sort(s * np.array([.66, .8])), np.array([.33, .5, .7, 1.03]), (0, -1, 0), tint=c.paint)
        gear.block_lamp(m, (min(s * .69, s * .78), TAIL - .02, .6), (max(s * .69, s * .78), TAIL + .01, .98), cells=((.25, "#d8d4c6"), (.25, "#c87522"), (.5, "#8f2018")))
        beam(m, "iron", (s * .63, TAIL, .5), (s * .63, TAIL, 1.42), .05, .05, (0, 1, 0), .004, tint="#4a443c")
    for z in (.6, .78, .96, 1.18, 1.4):
        beam(m, "iron", (-.66, TAIL - .01, z), (.66, TAIL - .01, z), .03, .04, None, .003, tint="#4a443c")
    gear.bumper(m, TAIL - .05, .44, .82, -1, .15, tint="#77746c", bend=.02, knock=.04)
    gear.plate(m, .3, TAIL - .118, .47, -1, "ROSA 7150")
    box(m, "iron", (-.56, TAIL - .2, .66), (.28, TAIL - .03, .68), .003, tint="#4a443c"), beam(m, "iron", (-.56, TAIL - .2, .86), (.28, TAIL - .2, .86), .02, .03, None, 0, tint="#4a443c")
    for k, (kind, paint) in enumerate((("jerrycan", None), ("jerrycan_green", None), ("jerrycan", "#c9b38a"), ("jerrycan_green", None))):
        props.prop(m, kind, -.46 + k * .205, TAIL - .115, .68, 90 + m.rnd(-4, 4), tint=paint, light=True)


def bed(m):
    """Chequered plate on both sides in one long piece, a lower floor in front with cans of belts, a roll bar with four lamps."""
    fit.well(m, TAIL, half=.795, paint="#4b2a2a")
    box(m, "tread", (-.86, TAIL + .05, beds.DECK - .03), (.86, -1.44, beds.DECK), .004, tint="#77756d")
    for y in (-1.47, -2.5):
        beam(m, "iron", (-.8, y, 1.03), (.8, y, 1.03), .05, .06, None, .003, tint="#4a443c")
    for s, a, b in ((-1, (-.905, -.47), (-.905, TAIL)), (1, (.905, TAIL), (.905, -.47))):
        with m.along(a, b):
            long = -.47 - TAIL
            beds.armour(m, 0, long, .9, 1.6, TREAD, cut=.3 if s < 0 else 0., rust=.35, shots=3, slit=(long * (.3 if s < 0 else .62), 1.33, long * (.3 if s < 0 else .62) + .3, 1.39), stuff="tread")
            flat(m, "steel", [("#d8cfb8", moved(lay("NO TOCAR" if s < 0 else "ISLA ROSA", "stencil", fit=(.8, .14)), long * .52, 1.12))], -.0165)
        for y in (-2.45, -1.5, -.6):
            beam(m, "iron", (s * .875, y, .9), (s * .875, y, 1.52), .04, .03, (0, 1, 0), 0, tint="#4a443c")
    tube(m, "steel", [(-.74, -.58, 1.04), (-.74, -.58, 1.7), (-.69, -.58, 1.8), (-.6, -.58, 1.84), (.6, -.58, 1.84), (.69, -.58, 1.8), (.74, -.58, 1.7), (.74, -.58, 1.04)], .032, 8, tint="#2f2c29")
    for k, x in enumerate((-.56, -.33, .33, .56)):
        rod(m, "iron", (x, -.58, 1.86), (x, -.58, 1.91), .01, 5, tint="#2b2826"), gear.lamp_round(m, x, -.55, 1.96, .075, broken=k == 2, ring="#2b2926")
        with m.at(x, -.55, 1.96, tip=90):
            lathe(m, "plastic", [(.088, -.01), (.085, .03), (.05, .065), (0, .07)], seg=12, limit=60, tint="#2b2926")
    beds.gun(m, .74, shield, tint="#3a3d3b")
    props.prop(m, "crate_army", -.5, -.78, .745, 4, light=True), props.prop(m, "crate_army", -.48, -.8, 1.05, -8, light=True), props.prop(m, "ammo_box", .42, -.66, .745, 70), props.prop(m, "ammo_box", .58, -.68, .745, 84)
    beds.sacks(m, [(-.62, -2.42, beds.DECK), (-.6, -2.44, beds.DECK + .18), (-.1, -2.46, beds.DECK), (.45, -2.45, beds.DECK), (.2, -2.47, beds.DECK + .18)], turn=8)


def shield(m):
    """One broad plate with sloping shoulders, its wings folded back, a window of thick glass beside the barrel."""
    shape = np.array([(-.3, -.4), (.3, -.4), (.34, .22), (.2, .42), (-.2, .42), (-.34, .22)])
    for k, part in enumerate(beds.slotted(shape, .08, -.06, .1)):
        plate(m, "steel", part, .012, tint="#5c6152", holes=[rounded(.1, .07, .01, 2, x=.2, y=.2)] if k == 1 else ())
    box(m, "glass", (.14, .004, .16), (.26, .008, .24), 0, tint="#3d4f45", fade=.7)
    for s in (-1, 1):
        with m.at(s * .325, 0, 0, turn=s * 38):
            beds.armour(m, *sorted((0., s * .26)), -.36, .2, "#6b675d", rust=.4, weld=False, thick=.01)
    beds.wear(m, [(-.32, -.35), (-.06, .2)], .5), beds.shot(m, -.18, .1), beds.shot(m, .1, .34), beds.shot(m, .2, -.2)


def bonnet(m):
    """Sandbags across the bonnet under the slit, held by a strap."""
    spots = [(x, 1.5 + m.rnd(-.03, .03), 1.075) for x in (-.52, 0, .52)] + [(x, 1.48, 1.235) for x in (-.3, .25)]
    beds.sacks(m, spots, turn=3, size=(.54, .34, .19))
    beds.strap(m, (-.84, 1.5, 1.07), (-.58, 1.5, 1.28)), beds.strap(m, (-.58, 1.5, 1.43), (.53, 1.5, 1.43)), beds.strap(m, (.53, 1.5, 1.43), (.84, 1.5, 1.07))


def blinds(m):
    """Plate over the windscreen with a long slit for the driver, and plate hung in the windows of both doors."""
    with m.at(0, 1.2, 1.06, turn=180, tip=-46):
        beds.armour(m, -.66, .66, 0, .74, "#66655c", cut=.07, rust=.45, shots=4, slit=(.06, .42, .58, .5))
        with m.at(0, -.002, 0):          # so that its back and the other's don't lie in one plane
            beds.armour(m, -.6, -.16, .36, .56, "#7d5a45", rust=.5, slit=(-.5, .44, -.24, .48), thick=.02)
        for x in (-.5, .5):
            box(m, "iron", (x - .03, -.02, -.05), (x + .03, .06, .04), .004, tint="#3a3834")
    for s, a, b in ((1, (.86, -.05), (.86, .98)), (-1, (-.86, .98), (-.86, -.05))):
        with m.along(a, b, 1.06), m.at(tip=-9):
            beds.armour(m, .04, .8 if s > 0 else .92, .0, .52, TREAD, cut=.18 * (s > 0), rust=.3, slit=(.3, .3, .62, .36), shots=1, stuff="tread")

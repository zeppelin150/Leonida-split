"""The shrimper: sixty-eight feet of white timber, double-rigged. Her house takes up a third of her length: a rounded wheelhouse forward and a lower cabin behind it with the
official number on its sides. Right behind that stands the mast with two ladder-like outriggers folded up higher than itself, and a boom that leans out over her stern on two
ladders; her two nets hang from its end, folded into bundles as tall as a house.

Heights over the sea: the deck .85 aft to 1.5 before the house, the rail 1.6 amidships, 1.9 aft and 3.3 at the bow, the wheelhouse roof 4.6, the boom's end 9.9, the masthead 12.2,
the outriggers 13.7. The crew stand on the after deck at (1.6, -3.5) and (-1.5, -5.5).
"""
import numpy as np

from parts import birds, cloth, fittings, hulls, hulls_more, lamps, marine, marine_more, props, wear
from shop import letters
from shop.outline import oblong
from shop.solids import beam, box, lathe, plate, rod, tube

from . import small_boats_gear as gear
from . import small_boats_marks as marks

HALF, AFT, MID, FORE = 1.65, .1, 3.2, 6.85             # half the house's width; where the cabin starts, where the wheelhouse does, where that ends
FOOT, LOW, HIGH, SOLE = .8, 3.5, 4.4, 2.05             # the foot of its walls, the undersides of the two roofs, what the helmsman stands on
MAST, TIP = -.45, (-6.85, 9.85)                         # where the mast stands; the boom's end, along her and up
WHITE, HOUSE, GREEN, NET, PIPE = "#dad7ca", "#e0ddd1", "#3f7560", "#5c9276", "#d3cfc0"          # a house stays white whatever the hull is painted


def shrimper(m):
    """Doña Mercedes drags for pink shrimp all night and sleeps at the dock all day."""
    h = hulls.hull(m, "shrimp", long=20.7, wide=6.2, paint=WHITE, bottom="#5c2724", stripe=GREEN, sheer=GREEN, trims="#4b7d68", age=.75, free=1.6, up=1.72, aft=.3, low=.4, draught=2.1,
                   wall=(.75, .85), band=.24, boot=(.08, .2, .2), deck_tint="#a79c86", fine_low=2.9, flare=.6, mid=.44, rake=2.1, scuppers=0)
    marks.taffrail(m, h, GREEN)
    freeing_ports(m, h)
    hulls_more.name(m, h, "DOÑA MERCEDES", "KEY LENTO", ink="#2c3a36", font="heavy", high=.32, at=.31, drop=.52)
    hulls_more.hawse(m, h, rust=.7)
    hulls_more.fenders(m, h, (-1.7,), low=.95, r=.23)
    wheelhouse(m), cabin(m), on_the_roofs(m)
    mast(m, h), outriggers(m, h), boom(m, h), nets(m, h)
    afterdeck(m, h), stern(m, h), foredeck(m, h), rust(m, h)


# the house ----------------------------------------------------------------------------------------------------

def wheelhouse(m):
    """Seven planes round its front, a window in each, under a roof with a deep brow; a door on either side behind the windows."""
    q = np.array([(-HALF, MID), (HALF, MID), (HALF, 5.75), (1.3, 6.52), (.62, FORE), (-.62, FORE), (-1.3, 6.52), (-HALF, 5.75)])
    row, tall = (2.33, 3.1), HIGH - FOOT
    one, side, other = [(*row, .08, .92, 1)], [(*row, .4, .95, 2)], [(*row, .05, .6, 2)]
    lean = {1: .05, 2: .16, 3: .26, 4: .3, 5: .26, 6: .16, 7: .05}
    top = marine.house(m, q, FOOT, tall, lean, {0: (), 1: side, 2: one, 3: one, 4: [(*row, .04, .96, 2)], 5: one, 6: one, 7: other}, HOUSE, "paint", "glass", "charcoal", .05, .025, .06)
    marine.roof(m, top, HIGH, .34, .24, .09, .1, HOUSE, GREEN, "paint", .7)
    for a, b in ((1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 0)):                          # one thin moulding under the windows
        beam(m, "paint", *([*(q[k] + (top[k] - q[k]) * .612), FOOT + tall * .612] for k in (a, b)), .035, .06, tint=GREEN)
    for s in (-1, 1):
        with m.along((HALF, MID), (HALF, 5.75), FOOT) if s > 0 else m.along((-HALF, 5.75), (-HALF, MID), FOOT):
            leaf(m, .55 if s > 0 else 2., .55, 2.6)
    within(m)


def leaf(m, x, z0, z1, w=.72, glass=True):
    """A plain wooden door in a wall's frame, its foot over the coaming, half of it a window."""
    box(m, "paint", (x - w / 2 - .06, -.022, z0 - .06), (x + w / 2 + .06, .0, z1 + .06), .006, tint=GREEN), box(m, "paint", (x - w / 2, -.034, z0), (x + w / 2, -.02, z1), .006, tint=HOUSE)
    if glass:
        box(m, "rubber", (x - .24, -.04, z1 - .78), (x + .24, -.033, z1 - .12), .01, tint="charcoal"), box(m, "smoked", (x - .21, -.045, z1 - .75), (x + .21, -.039, z1 - .15), .01, tint=marine.DARK)
    rod(m, "chrome", (x + w * .36, -.085, z0 + .92), (x + w * .36 - .13, -.085, z0 + .92), .009, 6, tint="silver"), rod(m, "chrome", (x + w * .36, -.02, z0 + .92), (x + w * .36, -.085, z0 + .92), .011, 6, tint="silver")
    wear.stain(m, "drip", x, z0 + .5, w, .5, .4, -.036)


def within(m):
    """What shows through her windows: a floor, the wheel, a chair with a shirt over its back, charts, screens, a faded curtain."""
    z = SOLE
    box(m, "paint", (-HALF + .1, MID + .06, z - .06), (HALF - .1, 5.75, z), .004, tint="#8b7a62"), box(m, "paint", (-1.25, 5.75, z - .06), (1.25, 6.45, z), .004, tint="#8b7a62")
    box(m, "paint", (-1.22, 5.95, z), (1.22, 6.42, z + .95), .012, tint="#a8895f"), marine.helm(m, .2, 5.6, z, 1.05, "#b9b29c", 2)
    for x, w in ((-.8, .46), (.85, .4)):
        box(m, "plastic", (x - w / 2, 6.02, z + .96), (x + w / 2, 6.2, z + 1.32), .012, tint="black"), box(m, "smoked", (x - w / 2 + .03, 6.012, z + 1.), (x + w / 2 - .03, 6.021, z + 1.28), 0, tint=(.05, .15, .2))
    box(m, "canvas", (-.5, 5.98, z + .955), (-.05, 6.38, z + .965), .002, tint="cream")
    with m.at(.2, 4.75, z):
        lathe(m, "steel", [(.24, 0), (.24, .02), (.04, .04), (.04, .6), (.1, .62)], seg=9, tint="silver"), box(m, "canvas", (-.27, -.25, .6), (.27, .25, .72), .04, tint="#7a3b33")
        box(m, "canvas", (-.27, -.3, .7), (.27, -.2, 1.3), .03, tint="#7a3b33")
        with m.at(0, -.25, 1.32):
            cloth.garment(m, "shirt", "plain", "#c9a13c", 0)
    k = np.linspace(0, 1, 9)
    for s in (-1, 1):
        m.grid("canvas", np.stack([np.stack([s * (HALF - .16) + .02 * np.sin(k * 30), 3.5 + k * .5 * (1 - .15 * (v > .9)), np.full(9, v)], -1) for v in (z + .85, z + 1.3, z + 1.95)]), tint="#c98a5e")


def cabin(m):
    """Galley and bunks: lower than the wheelhouse, sliding windows, her official number a foot high on both sides, and the wall that faces the nets."""
    long, tall = MID - AFT, LOW - FOOT
    q = oblong(2 * HALF, long, 0, (MID + AFT) / 2)
    row = (1.34, 2.0)
    top = marine.house(m, q, FOOT, tall, 0., {0: None, 1: [(*row, .68, .95, 2)], 2: (), 3: [(*row, .05, .32, 2)]}, HOUSE, "paint", "smoked", "silver", .05, .025, .03)
    marine.roof(m, top - [(0, .45), (0, .45), (0, 0), (0, 0)], LOW, .2, 0., .08, .06, HOUSE, GREEN, "paint", .8)
    for s in (-1, 1):
        with m.along((HALF, AFT), (HALF, MID), FOOT) if s > 0 else m.along((-HALF, MID), (-HALF, AFT), FOOT):
            letters.flat(m, "paint", [("#2c3a36", letters.moved(letters.lay("LN 771 SH", "heavy", .46, fit=(1.7, .46)), 1.05 if s > 0 else long - 1.05, 1.5))], -.006)
            marine.lifebuoy(m, 1.1 if s > 0 else long - 1.1, 1.05, -.05, .35)
            wear.band(m, "streaks", .1, long - .1, tall - .04, .9, .45, -.004)
    with m.along((-HALF, AFT), (HALF, AFT), FOOT):
        hole = [(1.95, 1.3), (2.9, 1.3), (2.9, 2.0), (1.95, 2.0)]
        plate(m, "paint", [(.006, .002), (2 * HALF - .006, .002), (2 * HALF - .006, tall), (.006, tall)], .05, [hole], tint=HOUSE)
        m.quads("glass", [[(x, .03, z) for x, z in hole]], tint=(.55, .68, .68), fade=.28)
        marine.trim(m, "steel", [(-.012, -.006), (.02, -.006), (.02, .008), (-.012, .008)], np.insert(np.array(hole), 1, 0., 1), closed=True, up=(0, -1, 0), sharp=60, tint="silver")
        leaf(m, 1.0, .3, 2.25, .78, glass=False)
        wear.band(m, "streaks", .1, 2 * HALF - .1, tall - .02, 1., .6, -.002, [(1.9, 1.25, 2.95, 2.05)])
        props.hang(m, "tyre", 2.45, .78, -.03, light=True), marine_more.hank(m, .32, 1.6, -.05, .8, 5, .016, "#4f86a6")
        lamps.bulkhead(m, 1.0, 0, 2.45, .09, plain=True, cage=False, back="white")


def on_the_roofs(m):
    """Forward the scanner on its post, a dome, horns, a searchlight, aerials; aft the exhaust in its white casing, the raft, a ladder, and gulls."""
    z, low = HIGH + .17, LOW + .13
    rod(m, "steel", (0, 5.2, z - .05), (0, 5.2, z + .5), .05, 8, tint="white"), marine.radar(m, 0, 5.2, z + .5, 1.25, 35)
    marine.dome(m, .9, 4.1, z - .03, .27), marine.light(m, 1.8, 4.6, z - .1, "green"), marine.light(m, -1.8, 4.6, z - .1, "red")
    for s in (-.09, .09):
        with m.at(.5 + s, 6.05, z + .06, tip=-90):
            lathe(m, "chrome", [(0, -.28), (.03, -.28), (.03, .0), (.075, .11), (.03, .0)], seg=9, limit=70, tint="silver")
    lamps.floodlight(m, -.6, 6.3, z + .1, .24, 10), lamps.floodlight(m, 1.2, MID - .28, HIGH + .02, .26, 40), lamps.floodlight(m, -1.2, MID - .28, HIGH + .02, .26, 40)
    box(m, "plastic", (-1.25, 3.55, z - .04), (-.25, 4.25, z + .28), .04, tint="white"), box(m, "rubber", (-1.2, 3.542, z + .04), (-.3, 3.552, z + .22), 0, tint="charcoal")          # it is hot in there
    marine.whip(m, 1.45, 3.6, z - .03, 5.2, 4), marine.whip(m, -1.45, 3.65, z - .03, 4.2, -5)
    lathe(m, "steel", [(.3, 0), (.3, .03), (.25, .05), (.25, 1.55), (.19, 1.62), (.19, 1.55)], .85, .9, low, 12, tint="white")
    lathe(m, "rust", [(.08, .9), (.08, 3.1), (.1, 3.12), (.1, 3.2), (.075, 3.2), (.07, 2.9), (0, 2.9)], .85, .9, low, 9, limit=60)
    wear.stain(m, "soot", .7, .6, 1., .8, .8, low + .012, flat=True)
    marine_more.raft(m, -.85, 2.2, low, .29, 1.05, "#dcd8cb", 0), marks.coil(m, .3, 2.6, low, .28, 5, "#4f86a6", .018), gear.basket(m, -.1, .7, low, "#d87a34")
    marine.ladder(m, (-1.3, AFT - .3, FOOT + .08), (-1.3, AFT - .24, low + .1), .4, .3, .02, "steel", "#8d9a86", hooks=.5)
    birds.gull(m, -.3, 4.7, z + .02, 30), birds.gull(m, 1.1, 2.3, low, 200, "young")
    gear.whitewash(m, 0, 4.5, z + .005, 5, .7)


# the rig ------------------------------------------------------------------------------------------------------

WIRE = "#6d6a62"


def mast(m, h):
    """A pipe behind the house with two legs to her rails and two struts to the cabin's roof; a crosstree with lamps, a ladder up the port leg, stays to the bow."""
    z = h.deck(MAST)
    for s in (-1, 1):
        rod(m, "steel", (s * 1.95, MAST, z), (s * .16, MAST, 8.9), .075, 9, tint=PIPE), lathe(m, "steel", [(.17, 0), (.17, .02), (.09, .05)], s * 1.95, MAST, z, 8, tint=PIPE)
        rod(m, "steel", (s * 1.35, 2.9, LOW + .1), (s * .2, MAST + .05, 8.2), .055, 8, tint=PIPE)
        marine.line(m, (s * 1.75, MAST, 7.9), (0, MAST, 11.7), .011, 0., "steel", WIRE, 4)
        marine.line(m, (0, MAST, 11.6), (s * .5, 9.4, h.rail(9.4)[1] + .05), .011, .05, "steel", WIRE, 4)
        lamps.floodlight(m, s * 1.35, MAST - .14, 7.8, .34, 52, tint="#4b5356")
        lathe(m, "plastic", [(.05, 0), (.1, .07), (.1, .1), (0, .1)], s * .8, MAST, 7.96, 8, tint="charcoal")
    rod(m, "steel", (0, MAST, z), (0, MAST, 9.6), .1, 12, tint=PIPE), rod(m, "steel", (0, MAST, 9.6), (0, MAST, 12.15), .065, 10, tint=PIPE), marine.light(m, 0, MAST, 12.15, "white")
    beam(m, "steel", (-1.85, MAST, 7.9), (1.85, MAST, 7.9), .1, .12, tint=PIPE), beam(m, "steel", (-1.2, MAST, 5.1), (1.2, MAST, 5.1), .07, .07, tint=PIPE)
    marine.ladder(m, (-1.72, MAST - .1, z + .6), (-.55, MAST - .1, 7.5), .32, .34, .014, "steel", "#8d9a86")


def outriggers(m, h):
    """The arms that hold a net out on either side, folded up: forty feet of pipe stiffened with rods and rungs, its last two metres bare; near the tip the block for the
    towing wire and the steel bird that keeps her from rolling. Nothing but wires hangs on them."""
    for s in (-1, 1):
        x, z = h.rail(MAST)
        foot, tip = np.array((s * (x - .16), MAST, z + .18)), np.array((s * 4.5, MAST - .6, 13.7))
        along = lambda share: foot + (tip - foot) * share
        box(m, "rust", (foot[0] - .16, MAST - .28, z), (foot[0] + .16, MAST + .28, z + .14), .02), rod(m, "iron", foot - (0, .27, 0), foot + (0, .27, 0), .055, 8, tint="charcoal")
        rod(m, "steel", foot, tip, .055, 9, tint="#b9b29c", taper=.8), marine.ladder(m, along(.05), along(.84), .36, .5, .018, "steel", "#b9b29c", (0, 1, 0))
        rod(m, "steel", along(.845), along(.998), .062, 9, tint=PIPE)
        with m.at(*(along(.93) - (0, .16, .15))):
            marine.pulley(m, 0, 0, 0, .19)
        bird(m, along(.965) + (0, .28, 0), 20 * s)
        marine.line(m, along(.62), (s * 1.75, MAST, 7.95), .01, .0, "steel", WIRE, 4), marine.line(m, along(.97), (0, MAST, 11.9), .01, .08, "steel", WIRE, 4)
        marine.line(m, along(.93), (s * (h.rail(-7.4)[0] - .3), -7.4, h.rail(-7.4)[1]), .01, .25, "steel", WIRE, 4), marine.line(m, along(.93), (s * .6, 9., h.rail(9.)[1]), .01, .25, "steel", WIRE, 4)
        marine.line(m, along(.9) - (0, .1, 0), (s * .55, -1.7, h.deck(-1.7) + .7), .009, .35, "steel", "#4e4a42", 4)


def bird(m, at, turn):
    """A stabilizer: a delta of steel plate with an upright fin, hung from an outrigger's tip."""
    with m.at(*at, turn=turn):
        for flip in (1, -1):
            m.quads("rust", [[(0, .5, .006 * flip), (-.34, -.4, .006 * flip), (0, -.34, .006 * flip), (.34, -.4, .006 * flip)][::flip]], tint="#c9c6bd")
        box(m, "rust", (-.008, -.38, 0), (.008, .1, .3), .002, tint="#b7aea4"), marine.line(m, (0, .05, .3), (0, -.28, .55), .008, stuff="steel", tint=WIRE)


def boom(m, h):
    """The boom over her stern: a pipe from the foot of the mast, a bar across its end for the blocks, held up by a wire to the masthead and by two ladders to her quarters."""
    heel, tip = np.array((0, MAST - .2, 3.1)), np.array((0, *TIP))
    rod(m, "steel", heel, tip, .095, 11, tint=PIPE), box(m, "steel", (-.2, MAST - .32, 2.96), (.2, MAST - .05, 3.24), .02, tint=PIPE)
    for off in (-.17, .17):                                                                       # a light girder along it
        rod(m, "steel", heel + (tip - heel) * .12 + (0, 0, -.02), tip + (off * 4, .5, -.5), .028, 6, tint=PIPE)
    rod(m, "steel", tip - (.95, 0, 0), tip + (.95, 0, 0), .07, 9, tint=PIPE)
    for s in (-1, 1):
        y = h.ends[0] + .95
        x, z = h.rail(y)
        marine.ladder(m, (s * (x - .5), y, z + .06), (s * .92, TIP[0] - .02, TIP[1] + .02), .35, .42, .026, "steel", PIPE), box(m, "rust", (s * (x - .5) - .3, y - .1, z + .03), (s * (x - .5) + .3, y + .1, z + .08), .01)
        marine.line(m, tip + (s * .8, 0, .05), (s * .1, MAST, 11.9), .011, .03, "steel", WIRE, 4)
        for off in (.35, .8):
            marine.line(m, tip + (s * off, 0, -.05), tip + (s * off, 0, -.3), .012, 0., "steel", WIRE, 4), marine.pulley(m, s * off, TIP[0], TIP[1] - .42, .13)
        marine.line(m, tip + (s * .35, .05, -.45), (s * .5, -1.7, h.deck(-1.7) + .6), .009, .3, "rope", "#9a927e", 4)
    lamps.floodlight(m, 0, TIP[0] + .9, TIP[1] - 1.05, .3, 50), birds.gull(m, .3, TIP[0], TIP[1] + .08, 250)


def nets(m, h):
    """Her two nets hang from the boom's end, folded double into bundles that reach the rail, the bags at their feet of thick red twine; the small try net lies on deck."""
    for s, tint in ((1, NET), (-1, "#4b7a86")):
        head = (s * .78, TIP[0] + .02, TIP[1] - .6)
        gear.leaning_net(m, (s * 1.35, -8.15, 2.75), head, .56, tint), gear.leaning_net(m, (s * .95, -7.45, 3.6), (s * .7, TIP[0] + .1, TIP[1] - .7), .34, tint)
        gear.bunched(m, (s * 1.34, -8.15, 3.0), (s * 1.5, -8.5, 1.35), "#7a3b33", .2, 6, 7)
        hoop = [(s * 1.1 + .42 * np.cos(a), -7.95, 4.3 + .42 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 17)]
        tube(m, "steel", hoop, .016, 5, tint="silver")
        for k in range(5):
            marine_more.trap_float(m, s * (1.62 + m.rnd(-.06, .06)), -8.1 + m.rnd(-.1, .1), 3.1 + .42 * k, .075, tint=("#3f6f9c", "#d9a33a")[k % 2])
    with m.at(0, -8.75, 0):
        gear.slack(m, 2.2, .3, "#8a6a4a", .9, .2)


def freeing_ports(m, h):
    """Three slots a side at the height of the deck that let a sea run off it, their edges rubbed to rust, a thin run under each."""
    for s, way in marks.both(h, m):
        for y in (-2.7, -5.9, -9.0):
            z = h.deck(y) + .15
            box(s, "rust", (way * y - .3, -.012, z - .145), (way * y + .3, -.001, z + .145), .01, tint="#b59a86"), box(s, "rubber", (way * y - .265, -.016, z - .11), (way * y + .265, -.011, z + .11), .01, tint="black")
            for d in (-.2, .05, .24):
                wear.stain(s, "rustrun", way * y + d, z - .12, m.rnd(.03, .06), m.rnd(.2, .6), .8, -.008)


# her decks ----------------------------------------------------------------------------------------------------

def afterdeck(m, h):
    """The winch right behind the house, the ice hatch, the sorting table and last night's catch."""
    z = h.deck
    marine_more.winch(m, 0, -1.75, z(-1.8) + .02, 1.6, .42, 3, GREEN)
    marine.hatch(m, 0, -4.5, z(-4.5), 1.45, 2.3, .46, "#b9b29c", stuff="paint")
    for kind, x, y, w, v in (("oil", 0, -1.9, 2.2, 1.2), ("rustwide", .2, -2.7, 1.6, .5), ("blot", -1.6, -3.4, 1.1, 1.8), ("blot", 1.5, -4.6, 1.3, 1.9), ("mud", 0, -6.6, 2.8, 1.3), ("moss", 2.45, -3.6, .4, 3.), ("moss", -2.5, -5.2, .4, 3.)):
        wear.stain(m, kind, x, y, w, v, .75, z(y, x) + .006, flat=True)
    for x, y, tint, full in ((2.1, -4.75, "#d87a34", "#d39a86"), (2.2, -5.3, "#d87a34", None), (1.65, -5.05, "#3f6f9c", "#d39a86"), (-2.3, -3.6, "#d87a34", None)):
        gear.basket(m, x, y, z(y, x), tint, full)
    for k, tint in enumerate(("#3f6f9c", "#d8d2bf", "#3f6f9c", "#b04a33")):
        marine_more.fishbox(m, -2.2 + m.rnd(-.04, .04), -1.9, z(-1.9, 2.1) + k * .29, .85, .55, .3, 88 + m.rnd(-5, 5), tint, ice=k == 3)
    marks.coil(m, -1.2, -3.1, z(-3.1, 1.1), .34, 5, thick=.02), marks.coil(m, 1.5, -6.1, z(-6.1, 1.2), .28, 4, "#4f86a6", .018)
    gear.barrel(m, 2.3, -1.6, z(-1.6, 2.3), "#4f7f9a", r=.28, high=.86)
    x, y, k = -.35, AFT, z(AFT)
    tube(m, "zinc", [(x, y + .02, k + .05), (x, y - .03, k + .1), (x, y - .03, k + .72)], .014, 5), rod(m, "brass", (x, y - .02, k + .72), (x, y - .12, k + .72), .018, 6)
    tube(m, "plastic", fittings.bend([(x, y - .12, k + .66), (x - .02, y - .25, k + .04), (x + .5, y - .5, k + .03), (x + 1.2, y - .35, k + .03)], .2, 3), .02, 5, tint="#4f8f6a")


def stern(m, h):
    """The doors that hold her nets open, leaning in the quarters; chain, a heap of net, bitts, and the pelican that owns the corner."""
    z = h.deck(-8.)
    for s in (-1, 1):
        gear.otter_board(m, (s * (h.rail(-6.2)[0] - .36), -6.2, h.deck(-6.2, 2.4) + .02), 90 * s + 3, -11, 2.5, 1.08)
        marine_more.bitts(m, s * (h.rail(-9.6)[0] - .5), -9.6, h.deck(-9.6), .5, .08, "charcoal", 90)
    marine_more.chain(m, [(-1.4, -9.9, z + .06), (-.6, -9.6, z + .06), (.3, -9.9, z + .06), (1.2, -9.65, z + .06)], .11)
    marks.net_heap(m, -1.0, 1.05, -7.5, -6.6, h.deck(-7.) + .01, .42, NET, n=8, rows=(11, 9))
    x, up = h.rail(-9.3)
    birds.pelican(m, -x + .14, -9.2, up + .07, 160)
    with h.sheet(m, stern=True) as s:
        for kind, a, top, w, v, much in (("rustrun", -1.1, 1.45, .12, .7, .8), ("rustrun", 1.5, 1.5, .1, .8, .8), ("soot", .9, .7, .6, .5, .8), ("drip", 0, 1.5, 1., .8, .6), ("rustrun", -.3, 1., .09, .5, .7)):
            wear.stain(s, kind, a, top, w, v, much, -.008)


def foredeck(m, h):
    """Windlass, chain, a hatch, and her anchor carried out ahead of the stem on a plank."""
    z, tip = h.deck(7.6), h.net[-1, -1]
    marine_more.winch(m, 0, 7.7, z + .03, .85, .2, 1, "#8d9a86")
    marine_more.chain(m, [(0, 7.9, z + .32), (.02, 8.7, h.deck(8.7) + .35), (.0, tip[1] - .5, tip[2] + .12)], .09)
    marine.hatch(m, 0, 6.85, h.deck(6.85) + .05, .7, .6, .18, WHITE, stuff="paint")
    marks.coil(m, .8, 7.5, h.deck(7.5, .8) + .02, .26, 5, thick=.02)
    box(m, "dock", (-.17, tip[1] - .9, tip[2] + .06), (.17, tip[1] + .6, tip[2] + .13), .012, tint="tan"), rod(m, "iron", (-.12, tip[1] + .56, tip[2] + .17), (.12, tip[1] + .56, tip[2] + .17), .05, 8, tint="charcoal")
    with m.at(0, tip[1] - .15, tip[2] + .2, tip=84):
        marine_more.anchor(m, 0, 0, 0, 1.15)
    for s in (-1, 1):
        x, up = h.rail(7.6)
        marine.cleat(m, s * (x - .05), 7.6, up + .07, .38, 90 - 24 * s, "silver")
    way = hulls.loop(h, -.08, .08)
    marine.railing(m, way[way[:, 1] > 6.9], .5, 1, 1.2, .018, tint="#c9c6b8", stuff="steel")


def rust(m, h):
    """Rust under the irons, as wide as what it comes from; a weeping nail here and there along the planks; the grey where nets have dragged."""
    for s, way in marks.both(h, m):
        for y, down, w, v in ((MAST, .14, .16, .9), (-.6, .3, .07, .5), (-4.2, .28, .08, .6), (-7.5, .2, .1, .8), (4.4, .3, .07, .6), (6.9, .26, .08, .9), (2.9, .3, .06, .5)):
            wear.stain(s, "rustrun", y * way + m.rnd(-.1, .1), h.rail(y)[1] - down, w, v, .85, -.008)
        wear.patches(s, "chips", *sorted((-8.2 * way, -6.4 * way)), .7, 1.25, .34, -.006, cut=.15)
        for y in np.arange(-9.4, 8.8, 1.3):
            wear.stain(s, "rustrun", y * way + m.rnd(-.5, .5), h.rail(y)[1] - m.rnd(.35, .9), m.rnd(.03, .07), m.rnd(.2, .55), m.rnd(.5, .9), -.009)
        for y in np.arange(-9., 8.4, 2.3):
            wear.stain(s, "drip", y * way, h.rail(y)[1] - .32, 1.2, .8, .6, -.007)

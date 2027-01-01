"""The shrimper: nineteen metres of white timber and rust, with her booms up, her nets spread to dry, and a gull for every net.

Her after deck is at 1.35, where the crew stand at (1.6, -3.5) and (-1.5, -5.5).
"""
import numpy as np

from parts import birds, cloth, fittings, hulls, hulls_more, lamps, marine, marine_more, props, wear
from parts.doors import Door
from shop.outline import oblong
from shop.solids import beam, box, lathe, plate, rod, tube

from . import small_boats_gear as gear
from . import small_boats_marks as marks

DECK, W, Y0, Y1, TOP = 1.35, 1.8, .95, 4.94, 4.42
WHITE, GREEN, NET = "#dad7ca", "#3f7560", "#5c9276"


def shrimper(m):
    """Doña Mercedes drags for pink shrimp all night and sleeps at the dock all day."""
    h = hulls.hull(m, "shrimp", paint=WHITE, bottom="#5c2724", stripe=GREEN, sheer=GREEN, trims="#4b7d68", age=1., free=2., up=1.5, aft=.28, wall=(.62, .52), well=(DECK, 5.), band=.3, boot=(.14, .34, .25), deck_tint="#a79c86", fine_low=2.9, flare=.5, mid=.44)
    marks.taffrail(m, h, GREEN)
    hulls.scuppers(m, h, 7, 1.)
    hulls_more.name(m, h, "DOÑA MERCEDES", "KEY LENTO", ink="#2c3a36", font="heavy", high=.44, at=.235, drop=.72)
    marks.number(m, h, "LN 771 SH", .265, "#2c3a36", "heavy", .25, .86)
    hulls_more.hawse(m, h, rust=1.)
    hulls_more.fenders(m, h, (-7.3, -5.2, -3.1, -1.1), low=.95, r=.32)
    deckhouse(m), aft_wall(m), roof(m), rig(m, h), nets(m, h)
    afterdeck(m, h), stern(m, h), foredeck(m, h), rust(m, h)


def deckhouse(m):
    """Galley and bunks below, the wheel above: a door aft, ports in the sides, raked windows forward."""
    q = oblong(2 * W, Y1 - Y0) + (0, (Y0 + Y1) / 2)
    high = TOP - DECK
    row = (1.72, 2.66)
    top = marine.house(m, q, DECK, high, {1: .1, 2: .42, 3: .1, 0: 0.}, {0: None, 1: [(*row, .1, .93, 3)], 2: [(*row, .05, .95, 4)], 3: [(*row, .07, .9, 3)]}, WHITE, "paint", "glass", GREEN, .06, .035)
    bridge(m)
    belts(m, q, top)
    with m.along((W, Y0), (W, Y1), DECK):
        marine.lifebuoy(m, 1.5, 1.05, -.06, .36), marine_more.hank(m, .45, 1.45, -.06, .7, 5, .016)
        for x in (2.45, 3.25):
            marine.porthole(m, x, .95, .15, y=-.045)
        wear.stain(m, "rustrun", 2.45, .78, .2, .7, .8, -.035), wear.stain(m, "rustrun", 3.25, .78, .2, .7, .8, -.035)
    with m.along((-W, Y1), (-W, Y0), DECK):
        for x in (.85, 1.75):
            marine.porthole(m, x, .95, .15, y=-.045)
        fittings.conduit(m, ((3.5, -.01, 2.9), (3.5, -.01, .3)), .022, straps=.8)
        marine_more.hank(m, 2.9, 1.5, -.06, .8, 5, .016, "#4f86a6")
    marine.roof(m, top, TOP, .2, .25, .09, .08, WHITE, GREEN, "paint", 1.)


def bridge(m):
    """What shows through her windows: a floor, the wheel, a chair with a shirt over its back, charts, a faded curtain."""
    z = DECK + .95
    box(m, "paint", (-W + .12, Y0 + .07, z - .06), (W - .12, Y1 - .07, z), .004, tint="#8b7a62")
    box(m, "paint", (-1.2, Y0 + .09, z), (-.05, Y0 + .13, z + 1.25), .004, tint="#b9b29c")         # the back of the galley door
    marine.helm(m, .35, 4.1, z, 1.1, "#b9b29c", 2)
    box(m, "paint", (-1.55, 3.9, z), (-.45, 4.5, z + .86), .01, tint="#a8895f"), box(m, "canvas", (-1.45, 3.97, z + .86), (-.6, 4.4, z + .875), .003, tint="cream")
    with m.at(.35, 3.2, z):
        lathe(m, "steel", [(.24, 0), (.24, .02), (.04, .04), (.04, .6), (.1, .62)], seg=9, tint="silver"), box(m, "canvas", (-.27, -.25, .6), (.27, .25, .72), .04, tint="#7a3b33"), box(m, "canvas", (-.27, -.3, .7), (.27, -.2, 1.32), .04, tint="#7a3b33")
        with m.at(0, -.25, 1.34):
            cloth.garment(m, "shirt", "plain", "#c9a13c", 0)
    for s in (-1, 1):
        k = np.linspace(0, 1, 9)
        m.grid("canvas", np.stack([np.stack([s * (W - .2) + .02 * np.sin(k * 30), 1.35 + k * .7 * (1 - .15 * (v > .9)), np.full(9, v)], -1) for v in (z + .8, z + 1.3, z + 1.78)]), tint="#c98a5e"), m.grid("canvas", np.stack([np.stack([s * (W - .2) + .02 * np.sin(k * 30) - .012 * s, 1.35 + k[::-1] * .7, np.full(9, v)], -1) for v in (z + .8, z + 1.78)]), tint="#b0764e")


def aft_wall(m):
    """The wall that faces the nets: the galley door, a window to watch them by, a tyre on a hook."""
    high = TOP - DECK
    door = Door(.8, 1.9, "plank", tint=GREEN, plain=True)
    a, b, c, d = door.hole(1.15, .12)
    holes = [(a - .005, b, c + .005, d + .005), (2.2, 1.72, 3.2, 2.5)]
    with m.along((-W, Y0), (W, Y0), DECK):
        plate(m, "paint", [(.04, .002), (2 * W - .04, .002), (2 * W - .14, high), (.14, high)], .05, [[(a, b), (c, b), (c, d), (a, d)] for a, b, c, d in holes], tint=WHITE)
        with m.at(1.15, -.006, .12):
            door.draw(m)
        m.quads("glass", [[(2.2, .03, 1.72), (3.2, .03, 1.72), (3.2, .03, 2.5), (2.2, .03, 2.5)]], tint=(.55, .68, .68), fade=.28)
        for a, b in (((2.15, 1.7), (3.25, 1.7)), ((2.15, 2.52), (3.25, 2.52)), ((2.18, 1.7), (2.18, 2.52)), ((3.22, 1.7), (3.22, 2.52)), ((2.7, 1.7), (2.7, 2.52))):
            beam(m, "paint", (a[0], -.01, a[1]), (b[0], -.01, b[1]), .06, .06, up=(0, 1, 0), tint=GREEN)
        wear.band(m, "streaks", .1, 2 * W - .1, high - .02, 1.5, .8, -.002, holes)
        props.hang(m, "tyre", 2.6, .75, -.03, light=True)


def belts(m, q, top):
    """A moulding under the windows and a skirting, all the way round but across the door."""
    for a, b in ((1, 2), (2, 3), (3, 0)):
        for share in (.5, .035):
            beam(m, "paint", *([*(q[k] + (top[k] - q[k]) * share), DECK + (TOP - DECK) * share] for k in (a, b)), .07, .07, tint=GREEN)


def roof(m):
    """On the wheelhouse: a raft, a searchlight, the horns, a dome, a rail, a broken chair and a gull."""
    z = TOP + .15
    marine_more.raft(m, -.85, 2.3, z, .29, 1., "#dcd8cb", 90), marine.dome(m, .95, 3.2, z, .3), marine.radar(m, 0, 4.35, z + .25, 1.2, 35)
    rod(m, "steel", (0, 4.35, z - .05), (0, 4.35, z + .26), .05, 7, tint="silver")
    marine.railing(m, [(1.72, 4.2, z - .04), (1.72, 1.0, z - .04), (-1.72, 1.0, z - .04), (-1.72, 4.2, z - .04)], .68, 1, 1.05, .018, tint="#c9c6b8", stuff="steel")
    marine.ladder(m, (-1.35, Y0 - .3, DECK), (-1.35, Y0 - .1, z), .42, .3, .022, "steel", "#8d9a86", hooks=.0)
    lamps.floodlight(m, 1.1, .78, TOP + .05, .3, 40), lamps.floodlight(m, -.75, .78, TOP + .05, .3, 40)
    marine.light(m, 1.9, 3.4, z - .05, "green"), marine.light(m, -1.9, 3.4, z - .05, "red")
    marine.whip(m, 1.5, 1.4, z, 4.2, 4), marine.whip(m, -1.5, 1.5, z, 3.6, -5), marine.whip(m, 1.4, 4.0, z, 2.6, 8)
    with m.at(.45, 4.6, z, turn=0):
        for s in (-.09, .09):
            with m.at(s, 0, .1, tip=-90):
                lathe(m, "chrome", [(0, -.3), (.03, -.3), (.03, .0), (.08, .12), (.03, .0)], seg=9, limit=70, tint="silver")
    marks.coil(m, .5, 1.9, z, .3, 5, "#4f86a6", .018)
    birds.gull(m, -.1, 3.0, z + .03, 30), birds.gull(m, .75, 1.3, z, 200, "young")
    gear.whitewash(m, 0, 2.7, z + .035, 7, .75)


def rig(m, h):
    """Mast, boom and outriggers, with the wires that hold them."""
    y, high = -.76, 12. - DECK
    lathe(m, "steel", [(.3, 0), (.3, .03), (.19, .05), (.19, 1.2), (.15, high * .6), (.09, high), (0, high + .02)], 0, y, DECK, 11, tint="#c4bda8")
    beam(m, "steel", (-1.1, y, 9.4), (1.1, y, 9.4), .09, .12, tint="#c4bda8"), marine.light(m, 0, y, 12.0, "white"), lamps.floodlight(m, 0, y - .17, 6.3, .42, 52, tint="#4b5356")
    lathe(m, "plastic", [(.05, 0), (.12, .08), (.12, .12), (0, .12)], .5, y, 9.46, 8, tint="charcoal")
    for z in np.arange(2.3, 9., .42):
        rod(m, "steel", (-.24, y, z), (.24, y, z), .013, 4, tint="#8a8472")
    tip = (0, -6.3, 7.2)
    marine.boom(m, (0, y - .2, 4.0), tip, .1, "#c4bda8", (0, y, 11.4))
    for s in (-1, 1):
        x, z = h.rail(-.5)
        a, b = (s * (x - .2), -.5, z + .12), (s * 5.3, -1.9, 11.)
        box(m, "rust", (s * (x - .2) - .16, -.68, z), (s * (x - .2) + .16, -.32, z + .12), .02)
        marine.boom(m, a, b, .095, "#b9b29c", (0, y, 11.3))
        for p, q in (((0, y, 11.4), (s * .5, 8.3, h.rail(8.3)[1] + .05)), ((s * 4.5, -1.65, 9.2), (s * (h.rail(-7.5)[0] - .1), -7.5, h.rail(-7.5)[1] + .05)), ((s * 1.05, y, 9.4), (s * (h.rail(1.2)[0] - .1), 1.2, h.rail(1.2)[1] + .05)),
                     (tip, (s * 1.6, -8.3, 2.3)), ((s * .9, y, 9.4), (0, y, 11.5))):
            marine.line(m, p, q, .011, .03, "steel", "#6d6a62", 4)
    wear.wrap(m, "streaks", [(.2 * np.cos(a), y + .2 * np.sin(a)) for a in np.linspace(0, 6.28, 9)], 5.5, 3., .8, closed=True)


def nets(m, h):
    """Two nets hauled up to dry with their mouths on the rail, and the mended one spread from her port boom."""
    gear.leaning_net(m, (2.3, -2.55, 2.2), (4.35, -1.95, 8.4), .52, NET)
    gear.leaning_net(m, (-2.35, -2.9, 2.2), (-4.0, -1.8, 7.6), .46, "#4b7a86")
    x, z = h.rail(-.5)
    for s, tint in ((-1, "#c4ffdc"), (1, "#f2e2b0")):                       # each one fills the corner between the mast and its boom
        heel, tip = np.array((s * (x - .2), -.62, z + .12)), np.array((s * 5.3, -2.02, 11.))
        top = [heel + (tip - heel) * share for share in (.3, .95)]
        gear.spread(m, top, ((s * .24, -1.1, 4.9 + .5 * s), (s * .24, -1.0, 9.0)), tint, (21, 11), .7, bights=.95)
        gear.bunched(m, *(p - (0, .06, .05) for p in top), ("#4b7a86", NET)[s > 0])              # what isn't spread stays lashed along the boom
    with m.at(0, -5.4, 0):
        gear.slack(m, 6.5, .36, "#8a6a4a", 3.0, .2)


def afterdeck(m, h):
    """Ice hatch, winch, the sorting table and last night's catch."""
    marine.hatch(m, 0, -2.75, DECK, 1.5, 1.25, .36, "#b9b29c", stuff="paint")
    marine_more.winch(m, 0, -5.1, DECK, 1.7, .4, 2, GREEN)
    with m.at(0, 0, DECK):
        wear.stain(m, "oil", 0, -5.2, 2.2, 1.4, .9, .004, flat=True), wear.stain(m, "rustwide", .2, -4.3, 1.8, .8, .8, .005, flat=True)
        for kind, x, y, w, v in (("blot", -1.6, -3.4, 1.4, 2.6), ("blot", 1.5, -3.2, 1.8, 2.4), ("mud", 0, -6.6, 3.6, 1.8), ("moss", 2.35, -3.6, .6, 4.), ("moss", -2.4, -5.2, .6, 4.), ("rustwide", -1.6, -6.9, 1.4, .8), ("rustwide", 1.9, -6.9, 1.4, .8), ("blot", 0, -1.2, 3., 1.2)):
            wear.stain(m, kind, x, y, w, v, .9, .003 + .0004 * abs(x), flat=True)
    for x, y, tint, full in ((1.95, -4.55, "#d87a34", "#d39a86"), (2.05, -5.1, "#d87a34", None), (1.5, -4.85, "#3f6f9c", "#d39a86"), (-2.1, -3.6, "#d87a34", None)):
        gear.basket(m, x, y, DECK, tint, full)
    gear.basket(m, -2.1, -3.6, DECK + .1, "#d87a34", None)
    for k, tint in enumerate(("#3f6f9c", "#d8d2bf", "#3f6f9c", "#b04a33")):
        marine_more.fishbox(m, -2.0 + m.rnd(-.04, .04), -1.75, DECK + k * .29, .85, .55, .3, 88 + m.rnd(-5, 5), tint, ice=k == 3)
    marks.coil(m, -1.0, -3.5, DECK, .36, 5, thick=.02), marks.coil(m, 1.2, -6.1, DECK, .3, 4, "#4f86a6", .018), marks.coil(m, .95, -1.6, DECK, .28, 4, thick=.018)
    tap(m)
    gear.barrel(m, 2.0, .48, DECK, "#4f7f9a", r=.29, high=.88)
    gear.barrel(m, 2.3, -.02, DECK, "#3c3f42", "#4a5b55", .29, .88)
    tube(m, "plastic", fittings.bend([(.02, .84, DECK + .66), (.0, .72, DECK + .03), (.55, .2, DECK + .03), (.5, -.9, DECK + .03), (1.3, -1.1, DECK + .03), (.9, -1.5, DECK + .03)], .35, 3), .022, 5, tint="#4f8f6a")


def tap(m):
    """Where the deck hose is screwed on, beside the galley door."""
    tube(m, "zinc", [(.02, Y0 + .02, DECK + .05), (.02, Y0 - .03, DECK + .1), (.02, Y0 - .03, DECK + .72)], .014, 5)
    rod(m, "brass", (.02, Y0 - .02, DECK + .72), (.02, Y0 - .12, DECK + .72), .018, 6), rod(m, "brass", (.02, Y0 - .11, DECK + .73), (.02, Y0 - .11, DECK + .63), .016, 6)
    box(m, "gloss", (-.03, Y0 - .1, DECK + .755), (.07, Y0 - .085, DECK + .77), .003, tint="red"), rod(m, "brass", (.02, Y0 - .09, DECK + .72), (.02, Y0 - .09, DECK + .76), .007, 5)


def stern(m, h):
    """The gallows over her stern, the doors leaning in the quarters, chain, floats and the pelican that owns the corner."""
    gear.gallows(m, 2.05, -7.9, DECK, 4.5)
    for s in (-1, 1):
        x = h.rail(-6.9)[0] - .42
        gear.otter_board(m, (s * x, -6.9, DECK + .02), 90 * s + 4, -13)
        marine.pulley(m, s * 1.1, -7.9, 4.3, .1), marine.line(m, (s * 1.1, -7.9, 4.2), (s * (x - .1), -7.0, DECK + 1.1), .01, .0, "steel", "#6d6a62")
    marine_more.chain(m, [(-1.4, -8.0, DECK + .04), (-.6, -7.7, DECK + .04), (.3, -8.0, DECK + .04), (1.2, -7.75, DECK + .04)], .11)
    marks.net_heap(m, -1.35, 1.3, -8.35, -7.0, DECK, .5, NET, n=8, rows=(11, 9))
    x, z = h.rail(-8.4)
    birds.pelican(m, -x + .15, -8.3, z + .08, 160), birds.gull(m, .9, -7.9, 4.57, 250)
    gear.whitewash(m, -1.9, -8.1, DECK + .006, 3, .25)
    for s in (-1, 1):
        marine_more.bitts(m, s * (x - .5), -8.5, DECK, .5, .08, "charcoal", 90)
    lamps.bulkhead(m, .0, -7.97, 4.35, .1, plain=True, cage=False, back="white")
    with h.sheet(m, stern=True) as s:
        for kind, a, top, w, v, much in (("rustwide", -1.1, 1.9, .9, 1.5, 1.), ("rustrun", 1.5, 2., .4, 1.6, 1.), ("soot", .9, .9, .9, .8, .9), ("drip", 0, 1.9, 1.5, 1.6, .8), ("rustrun", -.3, 1.3, .3, 1., .9)):
            wear.stain(s, kind, a, top, w, v, much, -.008)


def foredeck(m, h):
    """Windlass, chain, a hatch, and a line of rope round the samson post."""
    z = h.deck(6.9)
    marine_more.winch(m, 0, 7.15, z + .03, .8, .2, 1, "#8d9a86")
    marine_more.chain(m, [(0, 7.3, z + .3), (.1, 7.9, h.deck(7.9) + .1), (.3, 8.5, h.deck(8.5) + .15)], .1)
    marine.hatch(m, 0, 6.0, h.deck(6.) + .06, .75, .7, .2, WHITE, stuff="paint")
    marks.coil(m, .85, 6.5, h.deck(6.5) + .02, .28, 5, thick=.02)
    for s in (-1, 1):
        marine.cleat(m, s * (h.rail(7.)[0] - .05), 7., h.rail(7.)[1] + .07, .4, 90 - 22 * s, "silver")
    way = hulls.loop(h, -.08, .08)
    marine.railing(m, way[way[:, 1] > 6.1], .62, 1, 1.15, .02, tint="#c9c6b8", stuff="steel")


def rust(m, h):
    """Rust that has run from chain plates, scuppers and bolts since she was last hauled out, and the grey where nets have dragged."""
    for s, way in marks.both(h, m):
        for y, z, w, v in ((-.5, 1.95, .55, 1.6), (1.2, 2., .3, 1.3), (-4.2, 1.8, .3, 1.3), (-7.5, 1.95, .35, 1.5), (4.4, 2.2, .3, 1.5), (6.2, 2.6, .35, 1.9), (-2.7, 1.5, .2, 1.1), (2.9, 1.6, .24, 1.1)):
            wear.stain(s, "rustrun" if w < .4 else "rustwide", y * way + m.rnd(-.1, .1), z + m.rnd(-.08, .08), w * m.rnd(.9, 1.3), v, .95, -.008)
        wear.patches(s, "chips", *sorted((-3.6 * way, -1.6 * way)), .7, 1.9, .55, -.006)
        for y in np.arange(-8.4, 7.6, 1.35):                                # a weeping nail or a strap every few planks, all the way along
            top = h.rail(y)[1] - m.rnd(.42, .9)
            wear.stain(s, m.pick(("rustrun", "rustwide", "rustrun")), y * way + m.rnd(-.5, .5), top, m.rnd(.15, .5), m.rnd(.7, 1.) * top, m.rnd(.7, 1.), -.009)
        for y in np.arange(-8.2, 7.4, 2.1):
            wear.stain(s, "drip", y * way, h.rail(y)[1] - .36, 2.2, 1.35, .9, -.007)
        wear.patches(s, "chips", *sorted((-8.8 * way, 7.5 * way)), .35, 1.25, .42, -.005, low=.5)

"""The armory of Merryweather's base: a box of bare concrete with one steel door and one roller door, and nothing on it that isn't a warning. Every joint of the
boards it was cast in shows. Outside the door stands the barrel of sand that every rifle is pointed into before it may come near."""
from itertools import product

import numpy as np

from parts import fittings, lamps, machines, military, props, rooftop, roofs, steel, street, yard_more
from parts.hatches import padlock
from parts.steel_more import mark, roller, steel_door
from parts.walls import render
from parts.wear import band, patches, stain
from shop.letters import flat, lay, moved
from shop.order import model
from shop.outline import circle, oblong
from shop.solids import beam, box, lathe, rod, sweep, tube

from . import base_bits as bits
from . import fights_round as rounds
from .base_bits import DULL, FIRE, GREY, PALE, STEEL, WARN

W, D, ROOF, TOP = 10., 6., 4.3, 5.          # half its length and depth, its roof, its parapet
GATE, DOOR = -5., 5.          # the middles of the roller door and the steel door
WALLS, CAST, ORANGE = "#eeebe2", "#d3d5d2", "#cf6f2c"          # the cast walls, smooth concrete beside them, the octagon


@model("cayo_mw_armory_01", dirt=.9)
def armory(m, n):
    """Blank on all four sides but for slits under the roof."""
    m.under = "spallraw"
    box(m, "concrete", (-W - .08, -D - .08, -1.2), (W + .08, D + .08, .1), .01, 2., hide="b", tint=GREY)
    front(m), back(m), side(m, 1), side(m, -1)
    corners(m), lid(m), on_the_roof(m)
    way_in(m), loading(m), barrel(m), buckets(m)
    cage(m), plant(m)


# the walls ----------------------------------------------------------------------------------------------------

def cast(m, long, holes=()):
    """Concrete as it came out of its boards: a shadow line at every joint of the panels, the holes of the ties, runs from the parapet down."""
    m.still = True
    render(m, [(0, 0), (long, 0), (long, TOP), (0, TOP)], holes, WALLS, "form", .2)
    m.still = False
    stops = np.linspace(0, long, round(long / 2.5) + 1)
    for z in (1.25, 2.5, 3.75):
        for a, b in _free(0, long, z, holes):
            box(m, "concrete", (a, -.003, z - .012), (b, 0, z + .012), 0, 3., hide="flr", tint="#77766e")
    for x in stops[1:-1]:
        for a, b in _free(0, TOP, x, [(h[1], h[0], h[3], h[2]) for h in holes]):
            box(m, "concrete", (x - .012, -.003, a), (x + .012, 0, b), 0, 3., hide="ftb", tint="#77766e")
    tie_holes(m, stops, holes)
    band(m, "streaks", 0, long, TOP - .04, 2.2, .75, holes=holes), patches(m, "spallraw", 0, long, 0, TOP, .05, holes=holes, low=.5, big=1.)
    bits.salt(m, 0, long, .1, .6, .14, holes, "#e6e3d8")


def tie_holes(m, stops, holes):
    """Four by two in every panel, where the bolts went through that held the boards together."""
    near = lambda h, x, z: h[0] - .1 < x < h[2] + .1 and h[1] - .1 < z < h[3] + .1
    ties = [t for t in product([x + dx for x in stops[:-1] for dx in (.45, 2.05)], (.62, 1.88, 3.12, 4.4)) if not any(near(h, *t) for h in holes)]
    flat(m, "dark", [("#4a4842", [[circle(.022, 6) + np.array(t)] for t in ties])], -.004)


def _free(a, b, at, holes):
    """What is left of a line from a to b at a height once the openings are taken out."""
    out, last = [], a
    for h in sorted(h for h in holes if h[1] - .02 < at < h[3] + .02):
        out, last = out + [(last, h[0])], h[2]
    return [(p, q) for p, q in out + [(last, b)] if q - p > .05]


def slits(m, xs):
    """Vents under the roof, too narrow for a shoulder: a steel frame, slats, a bar."""
    for x in xs:
        for box_ in ((x - .6, 3.1, x - .585, 3.4), (x + .585, 3.1, x + .6, 3.4), (x - .6, 3.385, x + .6, 3.4), (x - .6, 3.1, x + .6, 3.115)):          # the sides of the hole
            box(m, "steel", (box_[0], -.006, box_[1]), (box_[2], .12, box_[3]), 0, hide="f", tint=STEEL)
        machines.louvres(m, x - .6, 3.1, x + .6, 3.4, 0, "#5b605c", .09, .08)
        for a, b in (((-.64, 3.08), (.64, 3.08)), ((-.64, 3.42), (.64, 3.42))):
            beam(m, "steel", (x + a[0], -.012, a[1]), (x + b[0], -.012, b[1]), .05, .05, (0, -1, 0), 0, tint=STEEL)
        for s in (-1, 1):
            beam(m, "steel", (x + s * .62, -.012, 3.1), (x + s * .62, -.012, 3.4), .05, .05, (0, -1, 0), 0, tint=STEEL)
        stain(m, "rustrun", x + m.pick((-.5, .5)), 3.06, .3, 1.1, .6), stain(m, "drip", x, 3.06, .9, 1.4, .6)


def front(m):
    with m.along((W, D), (-W, D)):
        gate, door = W - GATE, W - DOOR
        cast(m, 2 * W, [(gate - 1.6, 0, gate + 1.6, 3.), (door - .55, 0, door + .55, 2.1)])
        roller(m, gate, 0, 3.2, 3., .1, tint="#8c9488", hood=False, age=.45, dents=.5)
        for s in (-1, 1):
            box(m, "concrete", (gate + s * 1.6, 0, 0), (gate + s * 1.62, .14, 3.), 0, hide="f", tint=CAST)
            box(m, "steel", (gate + s * 1.68 - .08, -.03, 0), (gate + s * 1.68 + .08, .0, 3.05), .005, hide="f", tint=STEEL)
            for k in range(5):
                mark(m, "hazard", gate + s * 1.68, .2 + k * .4, .15, .4, -.034)
        box(m, "concrete", (gate - 2., -.62, 3.12), (gate + 2., 0, 3.34), .012, 2., hide="f", tint=CAST)
        bits.hazard(m, gate - 2., gate + 2., 3.23, .18, -.62)
        stain(m, "rustrun", gate + 1.2, 3.1, .4, 1.2, .5, .09)
        steel_door(m, door, 0, 1.06, 2.07, .05, FIRE, STEEL, sign=False, louvre=False, age=.4)
        for s in (-1, 1):
            box(m, "concrete", (door + s * .55 - .005, 0, 0), (door + s * .55 + .005, .08, 2.1), 0, hide="f", tint=CAST)
        box(m, "concrete", (door - .55, 0, 2.09), (door + .55, .08, 2.1), 0, hide="ft", tint=CAST)
        box(m, "steel", (door - .55, .052, 0), (door + .55, .08, 2.1), 0, hide="f", tint=STEEL)          # behind the leaf, or daylight shows round it
        painted(m, door, gate)


def painted(m, door, gate):
    """What is painted or screwed on the front: an orange octagon that firemen know how to read, the number, three warnings."""
    mid = (door + gate) / 2

    with m.at(mid, 0, 3.15):
        flat(m, "paint", [(PALE, [[_eight(1.02)]]), (ORANGE, [[_eight(.95)]]), ("#22231f", moved(lay("1", "heavy", fit=(.9, .86)), 0, .12)), ("#22231f", moved(lay("EXPLOSIVE", "army", fit=(1.1, .15)), 0, -.52))], -.007)
        patches(m, "wallpaint", -.9, .9, -.9, .9, .12, -.004, tint=CAST, big=1.)
    bits.stencil(m, "ARMORY", door + 1.35, 3.25, .62, "#3c3f39")
    bits.placard(m, [("TWO-PERSON RULE", "army", FIRE, 0, .15, .82, .12), ("IF YOU ARE ALONE IN HERE", "plain", "#33372f", 0, .0, .8, .07), ("ONE OF YOU IS MISSING", "plain", "#33372f", 0, -.12, .8, .07)], door + 1.35, 1.72, .95, .52)
    bits.placard(m, [("NO PHONES  NO FLAMES", "army", "#22231f", 0, .09, .74, .09), ("NO SOUVENIRS", "army", "#22231f", 0, -.07, .74, .12)], gate - 2.45, 1.7, .86, .4, WARN)
    bits.chevrons(m, 18.6, 3.45, .95, DULL), bits.drift(m, .3, 3.1, .2, .5, -.08), bits.drift(m, 17.2, 19.8, .24, .55, -.08)


def _eight(r):
    return circle(r, 8, first=np.pi / 8)


def back(m):
    with m.along((-W, -D), (W, -D)):
        cast(m, 2 * W)
        for x in (2.5, 10., 17.5):          # spouts through the parapet, and a hundred rains below them
            box(m, "concrete", (x - .14, -.22, ROOF + .02), (x + .14, 0, ROOF + .2), .01, hide="f", tint=CAST)
            stain(m, "drip", x, ROOF, 1., 3.4, .9), stain(m, "moss", x, 1.3, 1.1, 1.3, .7)
        buffed(m)
        bits.stencil(m, "KEEP 5 M CLEAR", 6.3, 2.05, .34, "#3c3f39"), bits.drift(m, 4., 16.5, .34, .62, -.08)
        with m.at(14.4, 0, .1):
            steel.caged(m, ROOF + .6, start=2.2, over=.9, tint=STEEL, plain=True)


def side(m, s):
    with m.along((s * W, -s * D), (s * W, s * D)):
        cast(m, 2 * D, [(x - .6, 3.1, x + .6, 3.4) for x in (1.5, 4.5, 7.5, 10.5)])
        slits(m, (1.5, 4.5, 7.5, 10.5))
        if s > 0:
            bits.stencil(m, "A", 2.3, 1.75, 1.35, "#3c3f39", "army"), bits.drift(m, .2, 7., .26, .6, -.08)
        street.camera(m, 11.6, 0, 4.25, "box", tint=PALE)


def corners(m):
    """The corners of the cast walls are cut off; here with a strip of steel, for lorries."""
    for x in (-1, 1):
        for y in (-1, 1):
            with m.at(x * W, y * D, 0, turn=45 if x == y else -45):
                box(m, "concrete", (-.022, -.022, .08), (.022, .022, TOP - .02), 0, 2.5, hide="tb", tint="#a3a29a")
    for x in (-W, W):
        box(m, "steel", (x - .03, D - .03, .1), (x + .03, D + .03, 1.1), .006, hide="b", tint=WARN)


def lid(m):
    """The flat roof behind its parapet: the inner faces, a metal coping, the white skin."""
    for a, b in (((-W + .25, D - .25), (W - .25, D - .25)), ((W - .25, D - .25), (W - .25, -D + .25)), ((W - .25, -D + .25), (-W + .25, -D + .25)), ((-W + .25, -D + .25), (-W + .25, D - .25))):
        with m.along(a, b):
            long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            render(m, [(0, ROOF), (long, ROOF), (long, TOP), (0, TOP)], (), CAST, "concrete", .2)
    ring = [(-W + .125, -D + .125, TOP), (W - .125, -D + .125, TOP), (W - .125, D - .125, TOP), (-W + .125, D - .125, TOP)]
    sweep(m, "seam", [(-.16, 0), (.16, 0), (.16, .045), (-.16, .055)], ring, closed=True, cut=2., tint="#9ba096")
    roofs.cover(m, "membrane", [(-W + .2, -D + .2, ROOF + .012), (W - .2, -D + .2, ROOF + .012), (W - .2, D - .2, ROOF + .012), (-W + .2, D - .2, ROOF + .012)], "#c9c6b9")


def on_the_roof(m):
    """A cooling plant that runs day and night, a mast with a red lamp, rods and their cable against lightning, puddles where the roof has sunk."""
    with m.at(3.6, -1.2, ROOF + .02, turn=180):
        rooftop.packaged(m, 2.2, 1.3, 1.1)
    with m.at(-1.4, 1.6, ROOF + .02):
        rooftop.hatch(m, tint=STEEL)
    for x, y in ((-6.8, -2.8), (7.6, 2.8)):
        with m.at(x, y, ROOF + .02):
            rooftop.stack(m, "mushroom", .7, .2, on="membrane", greasy=.1)
    rooftop.puddle(m, -6., 2.1, ROOF + .02, 3., 1.7), rooftop.puddle(m, 1., -4.2, ROOF + .02, 2.2, 1.1, wet=False)
    for x in (-1, 1):
        for y in (-1, 1):
            rod(m, "zinc", (x * (W - .13), y * (D - .13), TOP + .04), (x * (W - .13), y * (D - .13), TOP + .55), .012, 5)
    for a, b in (((-1, -1), (1, -1)), ((-1, 1), (1, 1))):
        tube(m, "zinc", [(a[0] * (W - .13), a[1] * (D - .13), TOP + .075), (b[0] * (W - .13), b[1] * (D - .13), TOP + .075)], .009, 4)
    with m.at(8.3, -4.5, ROOF):
        steel.lattice(m, 1.15, .28, .28, 3, "pipe", "z", .03, .018, tint="silver", bolted=0, feet=False, plain=True)
        lamps.beacon(m, 0, 0, 1.15)


# the doors ----------------------------------------------------------------------------------------------------

def way_in(m):
    """Round the steel door: a lamp, an eye, a box that wants a card, a slab to stand on."""
    box(m, "concrete", (DOOR - .9, D + .08, -.5), (DOOR + .9, D + .66, .08), .012, hide="bk", tint=GREY)
    with m.along((W, D), (-W, D)):
        door = W - DOOR
        lamps.bulkhead(m, door, 0, 2.42, .12, STEEL, age=.5)
        street.camera(m, door - .95, 0, 2.75, "box", tint=PALE), street.intercom(m, door + .82, 0, 1.2, slot=False)
        fittings.conduit(m, [(door - .95, 0, 2.65), (door - .95, 0, 4.1), (door + 7.2, 0, 4.1)], .016, boxes=(1,))
        for x in (.8, 12.1, 19.2):
            lamps.floodlight(m, x, 0, 4.55, tint=STEEL, age=.5)


def loading(m):
    """Before the roller door: a worn apron, posts so that nobody reverses into it, a steel table on wheels with two crates waiting for a signature."""
    box(m, "concrete", (GATE - 2.1, D + .08, -.5), (GATE + 2.1, D + .7, .04), .01, 1.5, hide="bk", tint="#b3aea1")
    for x in (GATE - 1.95, GATE + 1.95):
        fittings.bollard(m, x, D + .46, .04, high=1., tint=WARN, r=.08)
    with m.at(-1.75, D + .33, 0):
        for x in (-.75, .75):
            for y in (-.22, .22):
                beam(m, "steel", (x, y, .1), (x, y, .86), .05, .05, (0, 1, 0), 0, tint=STEEL), lathe(m, "rubber", [(0, 0), (.05, 0), (.05, .09), (0, .09)], x, y, .0, 8)
        box(m, "tread", (-.85, -.3, .86), (.85, .3, .91), .006, tint="#8d918b"), box(m, "steel", (-.8, -.26, .3), (.8, .26, .33), .004, tint=STEEL)
        props.prop(m, "crate_army", -.38, 0, .91, 3), props.prop(m, "crate_army", -.36, .02, 1.21, -5, light=True)
        props.prop(m, "ammo_box", .33, .02, .91, 80), props.prop(m, "ammo_box", .5, .05, .91, 92, light=True)
        box(m, "ply", (.36, -.26, .91), (.6, -.1, .925), 0, tint="#c9a877"), props.prop(m, "crate_army", .2, 0, .33, 90, light=True)


def barrel(m):
    """The clearing barrel: a red drum of sand, tipped in an angle-iron stand, its mouth turned to the man who comes up the path."""
    with m.at(2.35, D + .32, 0, turn=-20):
        for s in (-1, 1):
            beam(m, "steel", (s * .36, -.24, 0), (s * .36, .05, 1.02), .05, .05, None, 0, tint=STEEL), beam(m, "steel", (s * .36, .36, 0), (s * .36, .0, .72), .05, .05, None, 0, tint=STEEL)
        beam(m, "steel", (-.36, -.2, .2), (.36, -.2, .2), .05, .05, None, 0, tint=STEEL), beam(m, "steel", (-.36, .3, .2), (.36, .3, .2), .05, .05, None, 0, tint=STEEL)
        with m.at(0, -.05, .32, tip=-38):
            lathe(m, "steel", yard_more._drum_line(.29, .8, "empty", False), seg=20, limit=35, tint=FIRE)
            lathe(m, "sand", [(.286, .74), (.15, .77), (0, .755)], seg=14, limit=60, tint="#cdbd98")
    with m.along((W, D), (-W, D)):
        bits.placard(m, [("CLEAR WEAPON HERE", "army", FIRE, 0, .15, .72, .1), ("1 MAGAZINE OUT", "plain", "#33372f", 0, .04, .6, .055), ("2 POINT AT SAND", "plain", "#33372f", 0, -.05, .6, .055), ("3 APOLOGIZE", "plain", "#33372f", 0, -.14, .6, .055)],
                     7.72, 1.72, .84, .46)
        military.bullets(m, 8.5, 1.15, .5, .5, on="render", size=.7)


def buckets(m):
    """Five red buckets of sand on a rail. They have been there longer than the sprinklers, and work more often."""
    with m.along((W, D), (-W, D)):
        x0 = 1.0
        box(m, "gloss", (x0 - .15, -.03, 1.28), (x0 + 1.95, 0, 1.44), .006, hide="f", tint=PALE), bits.lettered(m, "FIRE", x0 + .9, 1.36, (.5, .1), FIRE, y=-.034)
        for k in range(5):
            x = x0 + .1 + k * .4
            rod(m, "iron", (x, 0, 1.2), (x, -.2, 1.22), .009, 5, tint="#3c3f39")
            with m.at(x, -.17, .84, lean=m.rnd(-4, 4)):
                lathe(m, "gloss", [(0, 0), (.1, 0), (.142, .262), (.149, .27), (.142, .278), (.134, .268), (.1, .06)], seg=12, limit=40, tint=FIRE)
                lathe(m, "sand", [(.135, .22), (.07, .245), (0, .235)], seg=10, limit=60)
                tube(m, "iron", [(-.14, 0, .27), (-.1, 0, .345), (0, 0, .375), (.1, 0, .345), (.14, 0, .27)], .005, 4, tint="#3c3f39")


# the sides ----------------------------------------------------------------------------------------------------

def cage(m):
    """Against the left end, under lock: fuel, drums and crates that may not stand inside."""
    x0, x1, y0, y1, high, look = -W - 1.16, -W, -3.4, .8, 2.2, dict(tint=STEEL)
    box(m, "concrete", (x0 - .06, y0 - .06, -.6), (x1, y1 + .06, .118), .01, 2., hide="br", tint="#b3aea1")
    runs = [((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0))]
    for a, b in runs:
        for z in (.16, 1.2, high):
            beam(m, "steel", (*a, z), (*b, z), .04, .04, None, 0, **look)
        welded(m, a, b, .16, high)
    for x, y in ((x0, y0), (x0, y1), (x0, -2.), (x0, -.6), (x1 + -.03, y0), (x1 - .03, y1)):
        beam(m, "steel", (x, y, .1), (x, y, high), .05, .05, (0, 1, 0), 0, **look)
    m.grid("mesh", [[(x0, y1, high), (x0, y0, high)], [(x1, y1, high), (x1, y0, high)]], uv=np.array([[(0, 0), (4.2, 0)], [(0, 1.1), (4.2, 1.1)]]))
    for k, (y, tint) in enumerate(((-2.95, "#7b8068"), (-2.3, "#7b8068"), (-1.66, FIRE))):
        rounds.drum(m, x0 + .6, y, .1, tint, None, .35)
    props.prop(m, "crate_army", x0 + .62, -.6, .1, 88, light=True), props.prop(m, "crate_army", x0 + .6, -.58, .4, 93, light=True)
    for k in range(3):
        props.prop(m, "jerrycan_green", x0 + .3 + .24 * k, .2, .1, 8 - 7 * k, light=True)
    with m.along((x0, y1), (x0, y0)):
        bits.placard(m, [("FUEL CAGE", "army", FIRE, 0, .07, .62, .12), ("SIGN FOR IT", "army", "#33372f", 0, -.08, .6, .08)], 2.1, 1.45, .76, .36, y=-.026)
        padlock(m, 2.75, -.03, 1.14)


def welded(m, a, b, z0, z1, gap=.1):
    """A panel of welded wire from a to b, every wire drawn: the picture of a mesh is gone at five metres. 6 triangles a wire."""
    a, b, look = np.array(a, float), np.array(b, float), dict(seg=3, end="none", tint="#a3a8a0")
    for t in np.linspace(0, 1, round(np.hypot(*(b - a)) / gap) + 1)[1:-1]:
        rod(m, "steel", (*(a + (b - a) * t), z0), (*(a + (b - a) * t), z1), .005, **look)
    for z in np.linspace(z0, z1, round((z1 - z0) / gap) + 1)[1:-1]:
        rod(m, "steel", (*a, z), (*b, z), .005, **look)


def buffed(m):
    """On the back: what the men had to say about their pay, rolled over twice with what paint there was."""
    for x, z, w, h, tint, words in ((12.05, 1.5, 2.9, .95, "#9d968a", "3 MONTHS LATE"), (11.3, 2.3, 1.5, .55, "#aeaa9d", ""), (18.4, 2.1, 1.7, .8, "#949489", "HAZARD PAY?")):
        ring = oblong(w, h, x, z)
        ring = np.concatenate([np.linspace(p, q, 9)[:-1] for p, q in zip(ring, np.roll(ring, -1, 0))])
        layers = [(tint, [[ring + m.dice.normal(0, .008, ring.shape)]])]
        if words:
            layers.append(("#847d74" if x < 15 else "#7e7f77", moved(lay(words, "marker", fit=(w * .84, h * .5)), x, z)))
        flat(m, "gloss", layers, -.0065)


def plant(m):
    """Behind, in the lee: the cabinet of the alarm, a generator that is tested on Mondays and a stack of spare bags."""
    with m.at(-6.2, -D - .36, 0, turn=180):
        street.street_cabinet(m, tint="#8d9488", tags=0, age=.4)
    with m.along((-W, -D), (W, -D)):
        fittings.conduit(m, [(3.8, 0, 1.35), (3.8, 0, 4.), (9., 0, 4.)], .018, boxes=(0,)), lamps.bulkhead(m, 9., 0, 3.85, .11, STEEL, age=.6)
    with m.at(W + .62, 2.4, 0, turn=90):
        machines.generator(m, w=2.5, d=1., h=1.35, tint="#8f9684", stack=0)
    rounds.bags(m, [(x, -D - .34, .16 * z) for z in range(3) for x in np.arange(5.9 + .25 * (z % 2), 8.4 - .5 * z, .54)], 0, much=1)

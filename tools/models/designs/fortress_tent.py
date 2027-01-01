"""The tent of the hired company. Everything in it is squared, labelled and on the invoice, in a fort where nothing else is."""
import math

import numpy as np

from parts import cloth, furniture_light, household, household_more, lamps, military, military_more, props
from parts.wear import stain
from shop.colour import tint as light
from shop.letters import flat, lay, moved
from shop.solids import beam, box, rod, tube

from . import fortress_walls as w

TINT = "#74745a"
GROUND = .03
POLE = "#8c8f88"


def tent(m):
    """Front at +y, its right side rolled up over the last quarter; three cots on the left, work on the right, a walk of boards between them."""
    canvas(m)
    marks(m)
    walk(m)
    for k in range(3):
        cot(m, -1.9, -2.7 + 2.2 * k, k)
    office(m)
    stores(m)
    outside(m)
    for y in (-2., 1.6):
        lamps.tube_light(m, 0, y, 2.72, 1.25, 90, plain=True)
    tube(m, "rubber", [(0, 2.3, 2.76), (0, 0, 2.77), (0, -4., 2.77), (1.4, -4.06, 2.25), (2.5, -4.06, 1.6), (2.52, -4.06, .1)], .01, 5, tint="#c9762a")
    hides(m)


def canvas(m):
    """The cloth of the shared frame tent on a frame of our own, because the stuff of that one turns blue in the shade. Here and there it has been mended."""
    military_more._tent(m, 5.4, 8.4, 3., 1.8, 4, TINT, .09, (1.6, 0), ((1, 3),), False)
    for c in np.linspace(-4.15, 4.15, 5):
        tube(m, "steel", [(-2.61, c, 0), (-2.61, c, 1.7), (0, c, 2.9), (2.61, c, 1.7), (2.61, c, 0)], .024, 6, end="none", tint=POLE)
        for s in (-1, 1):
            rod(m, "steel", (s * 2.61, c, GROUND), (s * 2.61, c, GROUND + .012), .07, 10, tint=POLE)
    for a, b in ((-2.61, 1.67), (0, 2.86), (2.61, 1.67)):
        rod(m, "steel", (a, -4.15, b), (a, 4.15, b), .02, 6, tint=POLE)
    military_more._ropes(m, 5.4, 8.4, 3., 1.8, 4, 1.2, False)
    for a, b, clear in (((-2.7, 4.2), (-2.7, -4.2), (3.4, 7.8)), ((2.7, -4.2), (2.7, 2.1), (.6, 2.4)), ((-2.7, -4.2), (2.7, -4.2), (.6, 4.5))):          # where no letters are
        with m.along(a, b):
            for _ in range(2):
                x, z, wide = m.rnd(*clear), m.rnd(.45, .8), m.rnd(.2, .36)
                box(m, "canvas", (x, -.03, z), (x + wide, .004, z + wide * .8), .004, hide="f", tint=m.pick(("#8f8a68", "#5f624a", "#a39a76")))


def hides(m):
    """A net over the back half: the client asked for a tent nobody sees, and then for the letters on it to be larger."""
    u, v = np.meshgrid(np.linspace(-3.25, 3.25, 17), np.linspace(-4.75, .2, 13))
    high = 3.06 - np.abs(u) * (1.2 / 2.7)
    wave = .05 * np.sin(u * 3.1 + v) + .05 * np.sin(v * 4.3 - u)
    z = high + .07 + np.maximum(wave, 0) - np.clip(np.abs(u) - 2.9, 0, 1) * (1.4 + .6 * np.sin(v * 2.9)) - np.clip(-4.42 - v, 0, 1) * (1.1 + .6 * np.sin(u * 3.3))
    edge = .25 * np.sin(u * 2.3) * (v > 0)
    blotch = np.sin(u * 1.5 + 2) + np.sin(v * 1.9) + .8 * np.sin((u + v) * 2.4)
    paint = np.array([light(c) for c in ("#6b6b3e", "#a08f63", "#47502f")])[np.digitize(blotch, (-.7, .8))].reshape(-1, 3) * 1.2
    m.grid("camonet", np.stack([u, v + edge, z], -1)[::-1], uv=np.stack([u, v], -1)[::-1] * 1.08, tint=paint.reshape(*u.shape, 3)[::-1].reshape(-1, 3))


def marks(m):
    """The company's two letters and the number of the tent, sprayed on canvas."""
    for a, b in (((-2.7, 4.2), (-2.7, -4.2)), ((2.7, -4.2), (2.7, 4.2))):
        with m.along(a, b):
            x = 2. if a[0] < 0 else 5.3
            box(m, "canvas", (x - .92, -.044, .44), (x + .92, .006, 1.56), .006, hide="f", tint="#7d7c60")          # a cloth sewn on for them, flat where the wall sags
            w.stencil(m, "MW", x, 1.22, (1.4, .6), "#22241e", -.0455, fade=.97)
            w.stencil(m, "PROPERTY OF CLIENT|UNTIL PAID", x, .66, (1.7, .3), "#22241e", -.0455, fade=.97)
    with m.along((2.7, 4.2), (-2.7, 4.2)):
        w.stencil(m, "07", 4.55, 1.15, (.6, .42), "#22241e", -.0455, fade=.97)


def walk(m):
    """Duckboards from the door to the back, laid end to end."""
    stretch(m, (-2.6, -4.1, 2.6, 4.1))
    for k in range(4):
        y = -3.7 + 1.95 * k
        for x in (-.3, .3):
            beam(m, "dock", (x, y, GROUND + .02), (x, y + 1.88, GROUND + .02), .06, .035, None, 0)
        for c in np.arange(y + .06, y + 1.88, .125):
            beam(m, "dock", (-.42, c, GROUND + .048), (.42, c, GROUND + .048), .09, .02, None, 0, vary=.1, tint="#efe6d2")
    stain(m, "mud", 0, 3.4, 1.3, 1.6, .6, GROUND + .0, flat=True)


def cot(m, x, y, k):
    """A folding cot along the wall, blanket squared, a net tied up over it, a kit bag at its foot with a name on it."""
    z = .42
    for s in (-.36, .36):
        rod(m, "steel", (x + s, y - .92, z), (x + s, y + .92, z), .016, 7)
    for c in (-.75, 0, .75):
        for s in (-1, 1):
            rod(m, "steel", (x - .36 * s, y + c, z - .01), (x + .33 * s, y + c, GROUND), .012, 6)
    t = np.linspace(0, 1, 7)
    u, v = np.meshgrid(np.linspace(-.37, .37, 5), t * 1.84 - .92)
    net = np.stack([x + u, y + v, z + .012 - .035 * np.cos(u / .37 * math.pi / 2)], -1)
    m.grid("canvas", net, tint="#6d6a4c"), m.grid("canvas", (net - (0, 0, .006))[::-1], tint="#57543c")
    box(m, "canvas", (x - .35, y - .88, z + .005), (x + .35, y + .42, z + .06), .025, tint="#7d8664"), box(m, "canvas", (x - .352, y + .3, z + .01), (x + .352, y + .46, z + .068), .02, tint="#d8d2c0")
    cloth.cushion(m, x, y + .7, z + .01, .5, .32, .1, tint="#d8d2c0", plain=True)
    poles = [(x + a, y + b) for a in (-.4, .4) for b in (-.95, .95)]
    for a, b in poles[:2]:
        rod(m, "steel", (a, b, GROUND), (a, b, 1.55 if a < x else 1.9), .01, 5)
    tube(m, "canvas", [(x - .4, y - .95, 1.5), (x - .1, y - .95, 1.62), (x + .4, y - .95, 1.86)], .05, 7, tint="#c9c6b2")
    household.coil(m, x + .1, y - .62, z + .06, .1, 3, .01) if k == 2 else cloth.folded(m, x, y - .6, z + .06, .3, .24, 2, ("#8b8b6c", "#59624a"), plain=True)
    props.prop(m, "boots", x + .5, y + .55, GROUND, 90, light=True)
    with m.at(x + .28, y - .2, GROUND):
        box(m, "plastic", (-.17, -.3, 0), (.17, .3, .3), .02, tint="#3b3f38"), box(m, "plastic", (-.18, -.31, .2), (.18, .31, .23), .004, tint="#2b2e2a")


def office(m):
    """Along the right side: a folding table with what they are really paid for, which is the report."""
    x, y = 2.05, -1.2
    with m.at(x, y, GROUND, turn=-90):
        furniture_light.table(m, 0, 0, 0, 1.8, .74, .74, tint="#c9c6b8", stuff="plastic")
        top = .742
        laptop(m, -.3, .02, top), flat_map(m, .45, -.02, top)
        props.prop(m, "radio", -.72, -.2, top, 8, light=True), household_more.flashlight(m, .62, .24, top, 30, "#2b2e2a")
        box(m, "paint", (-.05, .1, top), (.05, .2, top + .11), .004, tint="#d8d2c0")
    props.prop(m, "chair_fold" if "chair_fold" in props.PROPS else "chair_plastic", 1.2, -1.45, GROUND, 80, light=True)
    with m.at(1.15, -3.85, 0, turn=180):
        invoice(m)


def laptop(m, x, y, z):
    """A machine in a rubber coat, its picture a list that grows."""
    with m.at(x, y, z, turn=6):
        box(m, "plastic", (-.17, -.13, 0), (.17, .12, .025), .006, tint="#2b2e2a"), box(m, "plastic", (-.14, -.02, .025), (.14, .09, .028), 0, tint="#50554e")
        with m.at(0, -.13, .02, tip=14):
            box(m, "plastic", (-.17, -.015, 0), (.17, .004, .23), .005, tint="#2b2e2a")
            m.quads("led", [[(.15, .0055, .025), (-.15, .0055, .025), (-.15, .0055, .21), (.15, .0055, .21)]], tint="#24505c")
            for k in range(6):
                m.quads("led", [[(.13, .0065, .19 - .027 * k), (.13 - m.rnd(.08, .2), .0065, .19 - .027 * k), (.13 - m.rnd(.08, .2), .0065, .2 - .027 * k), (.13, .0065, .2 - .027 * k)]], tint="#9fd6d0")


def flat_map(m, x, y, z):
    """The island on a sheet held down by four rounds."""
    m.quads("paint", [[(x - .34, y - .25, z + .002), (x + .34, y - .25, z + .002), (x + .34, y + .25, z + .002), (x - .34, y + .25, z + .002)]], tint="#a9c2bd")
    a = np.linspace(0, math.tau, 31)[:-1]                                           # a coast of bays and capes, longer than it is deep
    r = .17 + .03 * np.sin(2 * a + .6) + .018 * np.sin(5 * a) + .012 * np.sin(9 * a + 1.)
    ring = np.stack([1.35 * r * np.cos(a), r * np.sin(a)], -1)
    for size, lift, tint in ((1.1, .003, "#8fb0aa"), (1., .004, "#cdbf92"), (.72, .005, "#a9ab78"), (.4, .006, "#7f8c5e")):
        m.quads("paint", [[(x + a * size, y + b * size, z + lift) for a, b in (ring[k], ring[(k + 1) % 30], (0, 0), (0, 0))] for k in range(30)], tint=tint)
    for a in (-.3, .3):
        for b in (-.21, .21):
            rod(m, "brass", (x + a, y + b, z), (x + a, y + b, z + .06), .008, 7)


def invoice(m):
    """The board that faces the door, where other armies have the map of the front."""
    for s in (-.5, .5):
        rod(m, "steel", (s, .0, GROUND), (s, .0, 1.72), .014, 6), rod(m, "steel", (s, -.25, GROUND + .01), (s, .25, GROUND + .01), .014, 6)
    box(m, "gloss", (-.62, -.02, .82), (.62, .01, 1.68), .006, tint="#eceae0")
    rows = (("SHOTS FIRED", "214 x $9"), ("HITS", "ASK AGAIN"), ("STANDING ABOUT", "96 h x $400"), ("LOOKING BUSY", "INCL."))
    shapes = [("#a8332b", moved(lay("INVOICE THIS WEEK", "marker", fit=(.9, .09), fine=.1), 0, 1.58))]
    for k, (what, much) in enumerate(rows):
        z = 1.43 - .125 * k
        shapes += [("#28323a", moved(lay(what, "marker", .05, fine=.14), -.3, z)), ("#2f5f8a", moved(lay(much, "marker", .05, fine=.14), .32, z))]
    flat(m, "gloss", [*shapes, ("#2f7a4a", moved(lay("CLIENT HAPPY? :)", "marker", .052, fine=.14), 0, .9))], -.0215)


def stores(m):
    """Cases in two rows by the open side, water, a rack of radios on charge."""
    military.crates(m, 1, 2, 2, 2.05, 1.05, GROUND, 90, open=False, tins=2)
    for k, (x, y, z, turn, tint) in enumerate(((2.05, 3.3, 0, 0, "#3b3f38"), (2.08, 3.32, .32, 2, "#4a4e42"), (2.05, 2.55, 0, -2, "#3b3f38"))):
        with m.at(x, y, GROUND + z, turn=turn):
            box(m, "plastic", (-.3, -.33, 0), (.3, .33, .3), .025, tint=tint)
            for c in (-.18, .18):
                box(m, "iron", (.298, c - .035, .15), (.314, c + .035, .25), .004, tint="#8d938e"), box(m, "iron", (-.314, c - .035, .15), (-.298, c + .035, .25), .004, tint="#8d938e")
            w.stencil(m, "MW-%d" % (11 + k), 0, .1, (.34, .09), w.CREAM, -.332, fade=.95)
    for k in range(2):
        props.prop(m, "jerrycan_green", 1.95 + .22 * k, 1.85, GROUND, 90, light=True)
    military.crates(m, 1, 1, 1, 2.15, -3.2, GROUND, 90, open=False, tins=1)
    household.coolbox(m, -2.1, 3.6, GROUND, 88, "#d8d2c0")


def outside(m):
    """The generator a cable's length away, a mat to wipe one's boots on, sandbags on the corners."""
    props.prop(m, "generator", 3.25, -3.3, 0, 90, light=True), props.prop(m, "jerrycan", 3.3, -2.5, 0, 10, light=True)
    tube(m, "rubber", [(3.1, -3.0, .18), (2.95, -2.6, .04), (3.15, -1.9, .02), (2.85, -1.3, .02), (2.72, -1.0, .05), (2.55, -1.1, .3), (2.5, -1.2, .6)], .014, 6, tint="#c9762a")
    cooler(m, 3.3, -.95)
    props.prop(m, "chair_plastic", 1.75, 4.95, 0, 165, light=True, tint="#4a4e42"), props.prop(m, "jerrycan_green", 2.3, 4.9, 0, 20, light=True)
    household.door_mat(m, 0, 4.55, 0, 1.3, .6, "#5b5d46", "#33352b")
    with m.along((2.7, 4.3), (-2.7, 4.3)):
        with m.at(.95, 0, 0):
            rod(m, "bare", (0, -.35, 0), (0, -.35, 1.05), .02, 6), box(m, "paint", (-.33, -.39, .72), (.33, -.37, 1.06), .003, tint="#dfe0d0")
            flat(m, "gloss", [("#2f3128", moved(lay("KNOCK FIRST.|KNOCKING IS|BILLED.", "stencil", fit=(.56, .26), fine=.06), 0, .89))], -.3915)
    military.sandbags(m, [(s * 2.75, y, z) for s in (-1, 1) for y, z in ((4.05, 0), (-4.05, 0), (-4.0, .17))], [90] * 6)


def cooler(m, x, y):
    """Cold air by the hour, through a hose as thick as a thigh."""
    with m.at(x, y, 0, turn=-90):
        box(m, "steel", (-.5, -.36, .12), (.5, .36, .95), .02, tint="#8b8c70")
        for a in (-.42, .42):
            beam(m, "steel", (a, -.5, .07), (a, .5, .07), .07, .07, None, .004, tint="#3b3f38")
        for z in np.arange(.3, .82, .065):
            box(m, "iron", (-.42, .358, z), (.02, .366, z + .035), 0, tint="#2b2e2a")
        box(m, "plastic", (.12, .358, .5), (.4, .37, .8), .004, tint="#2b2e2a")
        m.quads("led", [[(.36, .3715, .66), (.18, .3715, .66), (.18, .3715, .76), (.36, .3715, .76)]], tint="#7a2f1c")
    line = np.array([(x - .36, y, .6), (x - .48, y - .02, .55), (x - .56, y - .03, .36), (x - .62, y - .03, .22), (x - .8, y - .03, .2)])
    fine = np.stack([np.interp(np.linspace(0, 4, 21), range(5), line[:, k]) for k in range(3)], -1)
    tube(m, "canvas", fine, .15 + .014 * (np.arange(21) % 2), 10, tint="#c9a14a")


def stretch(m, area):
    """A groundsheet the company bills as flooring."""
    x0, y0, x1, y1 = area
    m.quads("canvas", [[(x0, y0, GROUND - .003), (x1, y0, GROUND - .003), (x1, y1, GROUND - .003), (x0, y1, GROUND - .003)]], tint="#a8a48a")

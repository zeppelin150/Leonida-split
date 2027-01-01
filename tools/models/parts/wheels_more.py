"""More things on wheels: a car under its dust cover, a trailer made of half a pickup, a golf cart. Bicycles, mopeds, carts and the boat trailer are in wheels.py.

These lie along y, as cars do in a drive: the nose, or the tailgate of the trailer, is at +y, and they stand on z = 0.
"""
import math

import numpy as np

from shop.colour import mix
from shop.colour import tint as light
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, plate, rod, tube

from .cloth import sheet
from .fittings import hoop, loop
from .wear import patches
from .wheels import rolling


# a car under its cover ----------------------------------------------------------------------------------------

# Where the cabin begins at the back, where its roof does, where that ends and where the bonnet begins; how high the roof is and the boot
CARS = {"saloon": (-1.5, -.86, .42, 1.12, 1.4, .93), "wagon": (-2.06, -1.9, .35, 1.16, 1.66, 1.02), "coupe": (-1.72, -.55, .3, .98, 1.26, .9)}


def _ring(half, rear, front, r, across, ys):
    """A rounded rectangle from above, counter-clockwise from the middle of its back edge. Its sides have a corner at each of ys, squeezed together when it is
    too short for them, so that rings of any size lie side by side without twisting."""
    arcs = [np.stack([x + r * np.cos(a), y + r * np.sin(a)], -1) for x, y, a in zip((r - half, half - r, half - r, r - half), (rear + r, rear + r, front - r, front - r), np.radians(np.array((180, 270, 0, 90))[:, None] + (0, 45, 90)))]
    even = np.linspace(front - r, rear + r, len(ys) + 2)[1:-1]
    left = np.column_stack([ys * 0 - half, .8 * np.clip(ys, rear + r, front - r) + .2 * even])
    back, nose = (np.column_stack([np.linspace(a, -a, across + 1)[1:-1], np.full(across - 1, y)]) for a, y in ((r - half, rear), (half - r, front)))
    line = np.concatenate([back[across // 2 - 1:], arcs[1], left[::-1] * (-1, 1), arcs[2], nose, arcs[3], left, arcs[0], back[:across // 2]])
    return line


def _pushed(ring, by):
    """The same ring with each corner moved outwards by so much."""
    way = np.roll(ring[:-1], -1, 0) - np.roll(ring[:-1], 1, 0)
    way = np.stack([way[:, 1], -way[:, 0]], -1) / np.linalg.norm(way, axis=1)[:, None] * by[:, None]
    return ring + np.concatenate([way, way[:1]])


def covered_car(m, x=0., y=0., z=0., turn=0., tint="silver", kind="saloon", long=4.4, plain=False):
    """A car under a dust cover that hangs in folds, its tyres showing below the hem, 1.8 m wide. 770 triangles, plain 340. kind: saloon, wagon (an off-roader too)
    or coupe. tint is any paint, while the scan "car_cover" among the props is nearly black.
    Without its cover it is cars.car."""
    end, (tail, rise, fall, nose), (top, boot) = long / 2, np.array(CARS[kind][:4]) * long / 4.4, CARS[kind][4:]
    across, ys = (4, np.linspace(end - .5, .5 - end, 6)) if plain else (5, np.linspace(end - .5, .5 - end, 13))
    lid = lambda y: np.interp(y, (-end, tail, nose, end), (boot - .06, boot, .97, .66))                    # boot, waist and bonnet
    # The sheet from the top down, line by line: half its width, from where to where it goes, how round its corners are, how high it is and how deep its folds.
    # The edges of the roof and of the bonnet have a line on either side of them, because smooth light over one wide face would look like a dent.
    rings = [(.52, rise + .06, fall - .06, .11, top, 0), (.59, rise, fall, .15, top - .05, 0), (.76, tail, nose, .2, .015, 0), (.805, .13 - end, end - .15, .25, .005, 0),
             (.875, .04 - end, end - .05, .3, -.04, 0), (.89, -end, end, .32, .46, .025), (.82, .07 - end, end - .09, .26, .19, .04)]
    rows = []
    for k, (half, rear, front, r, high, deep) in enumerate(rings):
        if plain and k in (0, 3, 5):
            continue
        ring = _ring(half, rear, front, r, across, ys)
        fold = np.where(np.arange(len(ring) - 1) % 2, 1, -1) * m.dice.uniform(.3, 1, len(ring) - 1)
        rows.append(np.column_stack([_pushed(ring, fold * deep * (not plain)), lid(ring[:, 1]) + high if 2 <= k <= 4 else ring[:, 1] * 0 + high]))
    rows[-1][:, 2] += .03 * np.sin(np.arange(len(ring)) * 6 * np.pi / (len(ring) - 1) + m.rnd(0, 6))
    ridge = np.column_stack([ring[:, 0] * 0, np.clip(rows[0][:, 1], rise + .35, fall - .35), ring[:, 0] * 0 + top + .01])
    with m.at(x, y, z, turn=turn):
        sheet(m, np.array([ridge] + rows), "plain", tint)
        for a in (-.615, .6):
            for s in (-1, 1):
                rod(m, "rubber", (s * .6, a * end, .3), (s * .8, a * end, .3), .3, 7 if plain else 9, tint="charcoal")


# a trailer made of half a pickup ------------------------------------------------------------------------------

WIDE, LONG, BED, RAIL, AXLE = .68, 1.02, .62, 1.06, .34               # half as wide as the bed is inside, half as long; its floor, its rails and its axle above the ground


def pickup_bed(m, x=0., y=0., z=0., turn=0., tint="#4f9f9c", second="cream", words=None, load=None, blocks=True, rust=.5):
    """The back half of an old pickup, cut off behind the cab and made into a trailer: the tailgate at +y, the tongue at the back on a jack, 1.9 by 3 m.
    1,400 triangles, words on the tailgate 17 a letter. load fills it: "sand", "mulch", "gravel", "soil" or any other stuff, or a kind of fruit from
    market.py ("papaya", "mango"), which is 1,900 triangles more, limes 5,400. blocks props it up, as if it had stood there for years."""
    with m.at(x, y, z, turn=turn):
        _bed(m, tint, rust), _tailgate(m, tint, second, words, rust), _chassis(m, blocks)
        for s in (-1, 1):
            _mudguard(m, s, tint)
            with m.at(s * .84, 0, 0, turn=90 * s):
                rolling(m, 0, 0, AXLE, AXLE, .09, hub=second)
        if load:
            _load(m, load)


def _bed(m, tint, rust):
    """Sides of pressed steel with a rolled rail and pockets for stakes, and the higher panel that was behind the cab."""
    m.quads("steel", [[(-WIDE, -LONG, BED), (WIDE, -LONG, BED), (WIDE, LONG, BED), (-WIDE, LONG, BED)], [(s * (WIDE - .012), t * (LONG + .012), BED - .049) for s, t in ((1, -1), (-1, -1), (-1, 1), (1, 1))]], tint=mix(tint, "#3a332c", .6))
    for s in (-1, 1):
        box(m, "steel", (s * WIDE - .012, -LONG, BED - .05), (s * WIDE + .012, LONG, RAIL - .012), bevel=0, hide="t", tint=tint)
        tube(m, "steel", [(s * (WIDE + .016), -LONG - .01, RAIL), (s * (WIDE + .016), LONG, RAIL)], .03, 7, tint=tint)
        for y in (-.78, 0., .78):
            box(m, "steel", (s * (WIDE + .024) - .016, y - .035, BED - .04), (s * (WIDE + .024) + .016, y + .035, RAIL - .012), bevel=0, hide="t", tint=tint)
        with m.along((WIDE + .0125, -LONG), (WIDE + .0125, LONG)) if s > 0 else m.along((-WIDE - .0125, LONG), (-WIDE - .0125, -LONG)):
            patches(m, "rustspots", .05, 2 * LONG - .05, BED, RAIL - .05, rust, y=-.003, low=.3, big=.3)
    box(m, "steel", (-WIDE - .012, -LONG - .024, BED - .05), (WIDE + .012, -LONG, RAIL + .12), bevel=.008, tint=tint)
    for z in (.76, .92):
        beam(m, "steel", (-WIDE + .08, -LONG - .03, z), (WIDE - .08, -LONG - .03, z), .05, .014, up=(0, 1, 0), bevel=0, tint=tint)


def _tailgate(m, tint, second, words, rust):
    """Shut, with two chains and a plank for a bumper, and the round lamps on their stalks; the right one has lost its glass."""
    with m.at(0, LONG, 0, turn=180):                                                                                  # as one reads it
        box(m, "steel", (-WIDE - .01, -.03, BED - .052), (WIDE + .01, 0, RAIL - .01), bevel=.01, tint=tint)
        frame = [(-WIDE + .09, BED + .03), (WIDE - .09, BED + .03), (WIDE - .09, RAIL - .07), (-WIDE + .09, RAIL - .07)]
        for a, b in zip(frame, frame[1:] + frame[:1]):
            rod(m, "steel", (a[0], -.03, a[1]), (b[0], -.03, b[1]), .009, 5, end="none", tint=tint)
        if words:
            flat(m, "gloss", [(second, moved(lay(words, "slab", fit=(1.02, .2), space=.1, fine=.03), 0, (BED + RAIL - .04) / 2))], -.0365, fade=.97)
        patches(m, "rustspots", -WIDE + .05, WIDE - .05, BED - .02, BED + .16, rust, y=-.033, low=.2, big=.25)
        box(m, "paint", (-.84, -.15, .385), (.84, -.105, .535), bevel=.008, tint=second)
        for s in (-1, 1):
            box(m, "iron", (s * .42 - .025, -.105, .42), (s * .42 + .025, .05, .48), bevel=0, hide="k", tint="charcoal")
            tube(m, "iron", [(s * (WIDE - .01), -.045, RAIL - .04), (s * (WIDE - .1), -.05, RAIL - .075), (s * (WIDE - .2), -.04, RAIL - .085)], .007, 4, tint="silver")
            rod(m, "iron", (s * (WIDE - .02), -.01, .74), (s * (WIDE + .13), -.02, .74), .01, 5, end="none", tint="charcoal")
            with m.at(s * (WIDE + .15), -.02, .74, tip=90):
                lathe(m, "chrome", [(0, -.06), (.05, -.04), (.06, .012), (.05, .02)], seg=10, limit=50, tint="silver")
                lathe(m, "plastic", [(.052, .014), (.04, .03), (0, .036)] if s < 0 else [(.05, .02), (.03, -.02), (0, -.026)], seg=10, limit=60, tint="red" if s < 0 else "#3a1210")


def _mudguard(m, side, tint, r=.45, seg=10):
    """It swells out from the side of the bed over the wheel, and its two ends flare away from it."""
    a = np.radians(np.linspace(-26, 206, seg))
    wide = 1 + .1 * np.clip(np.abs(np.degrees(a) - 90) - 70, 0, 99) / 48
    net = np.array([[(side * x, h * k * np.cos(t), AXLE + h * k * np.sin(t)) for x, h in ((WIDE, r + .02), (.86, r + .02), (.935, r - .01), (.965, r - .07))] for t, k in zip(a, wide)])
    m.grid("tin", net[:, ::-1] if side > 0 else net, tint=tint)


def _chassis(m, blocks):
    """Two rails, an axle, the tongue on its jack, and the blocks it has stood on for years."""
    dark = "#4a3026"
    for s in (-1, 1):
        beam(m, "iron", (s * .42, -LONG + .01, .515), (s * .42, LONG - .01, .515), .06, .108, bevel=0, tint=dark)
        beam(m, "iron", (s * .38, -LONG + .1, .47), (s * .03, -LONG - .84, .47), .05, .08, bevel=0, tint=dark)
        if blocks:
            box(m, "cinder", (s * .42 - .1, .62, .002), (s * .42 + .1, 1., .2), bevel=0, hide="b", tint="silver"), box(m, "cinder", (s * .42 - .1, .65, .2), (s * .42 + .1, .97, .4), bevel=0, hide="b", tint="grey")
            box(m, "bare", (s * .42 - .12, .7, .4), (s * .42 + .12, .9, .461), bevel=0, tint="tan")
    rod(m, "iron", (-.8, 0, AXLE), (.8, 0, AXLE), .035, 7, end="none", tint=dark)
    box(m, "iron", (-.045, -LONG - .97, .43), (.045, -LONG - .76, .52), bevel=.01, tint="charcoal")
    rod(m, "iron", (0, -LONG - .7, .01), (0, -LONG - .7, .64), .025, 7, tint="rust"), box(m, "bare", (-.14, -LONG - .84, .002), (.14, -LONG - .56, .05), bevel=0, hide="b", tint="tan")


def _load(m, what):
    """Heaped from rail to rail and well above them."""
    from . import market
    what, bark = ("soil", "#a8714a") if what == "mulch" else (market.NAMES.get(what, what), None)
    top = lambda u, v: BED + .3 + .33 * (1 - np.abs(u) ** 2.4) * (1 - np.abs(v) ** 3) ** .8
    u, v = np.meshgrid(np.linspace(-1, 1, 8), np.linspace(-1, 1, 10))
    w, d, ripe = WIDE - .014, LONG - .004, what in market.KINDS
    net = np.stack([u * w, v * d, top(u, v) + (.035 if ripe else .02 * np.sin(u * 7 + v * 5))], -1)
    m.grid("smooth" if ripe else what, net, None, net[..., :2], tint=tuple(light(market.KINDS[what][4]) * .5) if ripe else bark)
    if ripe:
        market.heap(m, 2 * w, 2 * d, what, top, 30., fine=0)


# a golf cart --------------------------------------------------------------------------------------------------

def golf_cart(m, x=0., y=0., z=0., turn=0., tint="white", seat="#c9b48a", roof=None, mark=None, ink="navy", bag=False):
    """A golf cart for two, its front to +y: screen, wheel, lamps and a shelf behind. 860 triangles. mark is a word or initials for both its flanks, 17 a letter;
    bag straps a bag of clubs on behind, 130 more."""
    from . import marine  # noqa: F401 (it brings the stuff gelcoat)
    with m.at(x, y, z, turn):
        with m.at(turn=90):                                                 # profiles from the side: x forward
            for profile, half, paint in (([(.5, .3), (1.2, .3), (1.27, .55), (1.1, .82), (.76, .94), (.62, .6), (.5, .42)], .56, tint), ([(-.5, .3), (.52, .3), (.52, .37), (-.5, .37)], .5, "charcoal"),
                                         ([(-1.22, .36), (-.02, .32), (-.02, .72), (-1.1, .74), (-1.26, .62)], .58, tint)):
                plate(m, "gelcoat", profile, 2 * half, y=-half, back=True, tint=paint)
        box(m, "foam", (-.55, -.64, .735), (.55, -.06, .87), .04, 1., "b", tint=seat)
        with m.at(0, -.66, .88, tip=-10):
            box(m, "foam", (-.55, -.1, 0), (.55, 0, .45), .04, 1., tint=seat)
        box(m, "gelcoat", (-.64, -1.05, 1.86), (.64, .86, 1.93), .025, 1.2, tint=roof or tint)
        for s in (-1, 1):
            rod(m, "steel", (s * .54, -.98, .72), (s * .56, -.92, 1.87), .02, 6, end="none", tint="charcoal"), rod(m, "steel", (s * .5, .84, .9), (s * .53, .62, 1.87), .02, 6, end="none", tint="charcoal")
            with m.at(s * .36, 1.17, .68, tip=-78):
                lathe(m, "plastic", [(.085, -.03), (.08, .03), (.06, .04), (0, .045)], seg=9, tint="chalk")
            for b in (.84, -.8):
                with m.at(turn=90):
                    rolling(m, b, -s * .5, .225, .225, .09, hub="silver", plain=True)
            if mark:
                with m.along(*[((.585, -1.1), (.585, 0)), ((-.585, 0), (-.585, -1.1))][s < 0]):
                    flat(m, "paint", [(ink, moved(lay(mark, "block", fit=(.7, .16), fine=.06), .55, .53))], -.002)
        _cart_wheel(m)
        if bag:
            _clubs(m)


def _cart_wheel(m):
    """Its windscreen, which one sees through, and the steering wheel on its stem."""
    pane = [(-.48, .82, .96), (.48, .82, .96), (.5, .66, 1.8), (-.5, .66, 1.8)]
    m.quads("glass", [pane, pane[::-1]], tint=(.8, .86, .88), fade=.3)
    rod(m, "steel", (-.25, .68, .66), (-.25, .42, 1.02), .018, 6, tint="charcoal")
    hoop(m, (-.25, .41, 1.03), (0, -.58, .81), .17, .014, "plastic", 12, "black")
    rod(m, "plastic", (-.41, .41, 1.03), (-.09, .41, 1.03), .012, 4, end="none", tint="black")


def _clubs(m):
    """A bag of clubs standing on the shelf behind the seats."""
    with m.at(.25, -1.0, .74, tip=6):
        lathe(m, "canvas", [(.1, 0), (.11, .7), (.125, .72), (.1, .74), (0, .66)], seg=9, limit=50, tint="oxblood"), box(m, "canvas", (-.07, -.16, .12), (.07, -.09, .45), bevel=.01, cut=9, hide="f", tint="charcoal")
        for a, h in ((.3, 1.02), (1.7, 1.08), (3., .98), (4.4, 1.05)):
            u, v = .05 * np.cos(a), .05 * np.sin(a)
            rod(m, "chrome", (u, v, .6), (u * 1.3, v * 1.3, h), .006, 4, end="none", tint="silver"), box(m, "steel", (u * 1.3 - .02, v * 1.3 - .012, h - .01), (u * 1.3 + .05, v * 1.3 + .012, h + .035), bevel=0, tint="silver")


def wooden_wheel(m, x=0., y=0., z=None, turn=0., r=.5, tint="red", line="cream", spokes=10, tip=0.):
    """A wooden cart wheel with an iron tyre, standing at x, y and rolling along y: z is its hub; without one it stands or lies on the ground at 0. 470 triangles
    with 10 spokes. tip leans it back against something, tip=90 lays it down."""
    up, k = math.radians(tip), min(1., r / .4)                                              # a small wheel has a small hub
    with m.at(x, y, max(r * math.cos(up) + .032 * math.sin(up), .07 * k * math.sin(up)) if z is None else z, turn), m.at(lean=90 - tip):
        a = np.linspace(0, 2 * np.pi, 19)
        loop(m, "gloss", np.stack([(r - .035) * np.cos(a), (r - .035) * np.sin(a), 0 * a], -1), .032, 5, tint)
        lathe(m, "iron", [(r - .012, .026), (r - .012, -.026), (r + .004, -.026), (r + .004, .026), (r - .012, .026)], seg=18, limit=60, tint="charcoal")
        lathe(m, "gloss", [(a * k, b * k) for a, b in ((0, -.07), (.05, -.07), (.065, -.03), (.065, .03), (.05, .07), (0, .085))], seg=8, limit=40, tint=line)
        for b in np.arange(spokes) * 2 * np.pi / spokes:
            beam(m, "gloss", (np.cos(b) * .05 * k, np.sin(b) * .05 * k, 0), (np.cos(b) * (r - .05), np.sin(b) * (r - .05), 0), .03 * k, .036 * k, bevel=0, end="none", tint=tint)


def vendor_cart(m, x=0., y=0., z=0., turn=0., tint="#2f7d78", panel="#efe6cb", title="GRANIZADO", small="coco · mango · anís", ink="#a3322c", load="ices", shade=("coral", "cream")):
    """A street vendor's cart, its words to +y, 1 m long on two wheels with a push bar: a square, a pier, the way to the beach. 500 triangles, what is on it
    460 more, words 17 a letter, its umbrella 320 (shade=None: none). load: ices (syrups in bottles, a block of ice under a cloth) or any fruit of market.py in a box ("coconut"); None: an empty counter."""
    from .furniture import umbrella
    with m.at(x, y, z, turn):
        box(m, "gloss", (-.5, -.28, .38), (.5, .28, .86), .012, tint=tint), box(m, "steel", (-.54, -.32, .86), (.54, .32, .9), .006, tint="silver")
        for side in (0, 180):
            with m.at(turn=side):
                box(m, "gloss", (-.46, -.287, .43), (.46, -.28, .8), 0, hide="b", tint=panel)
        words = [(ink, moved(lay(title, "western", fit=(.84, .15), space=.05, fine=.07), 0, .7))] if title else []
        with m.at(turn=180):
            flat(m, "gloss", words + ([("navy", moved(lay(small, "script", fit=(.7, .07), fine=.1), 0, .55))] if small else []), -.2885)
        for s in (-1, 1):
            _light_wheel(m, .17, s * .335, .26)
        rod(m, "steel", (.17, -.36, .26), (.17, .36, .26), .018, 6, tint="silver"), box(m, "varnish", (-.45, -.03, 0), (-.39, .03, .4), 0, hide="t")
        tube(m, "chrome", [(-.49, -.22, .8), (-.76, -.22, .92), (-.76, .22, .92), (-.49, .22, .8)], .014, 5, tint="silver")
        if load:
            _on_counter(m, load)
        if shade:
            umbrella(m, .4, -.2, .9, .85, 1.3, tints=shade, foot=False, plain=True, turn=11)


def _light_wheel(m, x, y, r):
    """A wheel with eight thin spokes and a rubber tyre, rolling along x."""
    a, hub = np.linspace(0, 2 * np.pi, 15), np.array([x, y, r])
    loop(m, "rubber", np.stack([x + (r - .02) * np.cos(a), 0 * a + y, r + (r - .02) * np.sin(a)], -1), .022, 5, "#3a3833")
    for b in np.arange(4) * np.pi / 4:
        spoke = np.array([np.cos(b), 0, np.sin(b)]) * (r - .03)
        rod(m, "gloss", hub - spoke, hub + spoke, .008, 3, end="none", tint="#d9a23c")


def _on_counter(m, load):
    """What a vendor has before him: bottles of syrup, ice and a scoop, or a box of fruit."""
    if load != "ices":
        from . import market
        market.tray(m, -.13, 0, .92, .68, .48, load, 0.), market.fruit(m, [(a, b, .97 + .8 * market.known(load)[2], c) for a, b, c in ((-.25, .06, 20), (-.03, .04, 75), (-.13, -.11, 160))], load)
        return
    for k, tint in enumerate(("#c9302c", "#e7a13a", "#3f9a4e", "#2f6fb0", "#c94f8a")):
        lathe(m, "gloss", [(.036, 0), (.04, .02), (.04, .16), (.014, .21), (.013, .26), (0, .265)], -.42 + k * .1, .16, .9, 7, tint=tint)
    box(m, "smooth", (-.06, -.16, .9), (.2, .1, 1.07), .02, 9., tint="#dfeef0"), box(m, "canvas", (-.09, -.19, 1.055), (.18, .12, 1.09), .012, 9., tint="#e6dcc0")
    lathe(m, "steel", [(.05, 0), (.07, .12), (.065, .12), (.045, .01), (0, .01)], -.3, -.14, .9, 8, tint="silver")

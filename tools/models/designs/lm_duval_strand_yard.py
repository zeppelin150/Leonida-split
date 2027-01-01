"""What hangs on the walls behind The Stranded and stands at their feet: the old advertisement that one still sees from the street, an iron stair to the balcony's
way out, posters, meters, the stage door, and a row of the seats.

In the frame of the lot; each wall in its own frame.
"""
import numpy as np

from parts import fittings, gardens, props, rooftop, signs_more, steel, steel_more
from parts.wear import band, patches, stain
from shop import letters as writing
from shop.letters import grown, lay, moved
from shop.solids import beam, box, lathe, plate, rod

from .lm_duval_bits import OUT, coat, follow, sheet
from .lm_duval_joe_yard import wheelie
from .lm_duval_strand_house import EAVE, END, GROUND, NEAR, REAR, SIDE, STAGE, WAYS, way_out

LONG = NEAR - REAR


def yard(m):
    """Once round the house."""
    with m.along((SIDE, REAR), (SIDE, NEAR)):
        east(m)
    with m.along((-SIDE, NEAR), (-SIDE, REAR)):
        west(m)
    with m.along((-STAGE, END), (STAGE, END)):
        rear(m)
    leftovers(m)


# towards +x, where the next house is low ------------------------------------------------------------------------------------

def east(m):
    """The painted wall, the iron stair, and what the electrician and the bill poster have added."""
    ghost(m, 15.9, 4.35)
    escape(m, 5.1)
    fittings.vent(m, 2.5, 0, 5.1, .95, .6, "louvre", "#b9b2a2", .9), fittings.vent(m, 6.9, 0, 5.1, .95, .6, "louvre", "#b9b2a2", .9)
    for x in (1.5, 2.9):
        rooftop.split(m, x, 2.7, drop=2.45)
    for x in (4.95, 11.2):
        fittings.downpipe(m, x, 0, GROUND + .05, EAVE - .12, out=.3, tint="#8c8f88")
    fittings.meter(m, 12.1, 0, 1.55, 2.9, tint="silver", age=.8)
    fittings.conduit(m, [(12.5, 0, 1.3), (12.5, 0, 2.25), (16.6, 0, 2.25), (16.6, 0, 1.55)], tint="silver", boxes=(0, 3), straps=1.4)
    signs_more.posted(m, 18.9, 1.42, 2.3, 1.25, 5)
    signs_more.notice(m, "tag_c", 14.4, 1.1, 1.1, hold="stuck"), signs_more.notice(m, "no_parking", 17., 1.9, .42, hold="plate")
    with m.at(0, -.06, GROUND):
        gardens.weeds(m, 9., .35, plain=True)
    with m.at(13., -.06, GROUND):
        gardens.weeds(m, 6.5, .3, plain=True)


def ghost(m, x, z, w=8.4, h=3.25):
    """What the wall said when the pictures had just learnt to talk. The sea side of it has gone first."""
    some = m.dice.uniform(0, 6, 3)
    worn = lambda q: np.clip(.86 + .16 * np.sin(q[:, 0] * 1.1 + some[0]) * np.sin(q[:, 1] * 1.9 + some[1]) - .08 * np.sin(q[:, 0] * 3.7 + some[2]), .5, .96)
    block = lambda a, b: [[np.array([(x - a, z - b), (x + a, z - b), (x + a, z + b), (x - a, z + b)])]]
    name, line = moved(lay("STRANDED", "western", fit=(6.9, 1.12), fine=.07), x, z + .28), lambda text, font, wide, high, v: moved(lay(text, font, fit=(wide, high), fine=.1), x, z + v)
    cuts = [[(u, 0), (u, 9)] for u in np.arange(x - w / 2 + 1.4, x + w / 2, 1.5)] + [[(0, v), (30, v)] for v in np.arange(z - h / 2 + 1., z + h / 2, 1.2)]
    writing.flat(m, "wallpaint", [("#3f6f78", block(w / 2, h / 2)), ("#e6dcc0", block(w / 2 - .14, h / 2 - .14)), ("#4c7f86", block(w / 2 - .2, h / 2 - .2)), ("#2b3f4a", moved(name, .07, -.08)), ("#eadfc2", grown(name, .035)), ("#9c4436", name),
                                  ("#eadfc2", line("TALKING PICTURES", "roman", 5.4, .42, 1.14)), ("#eadfc2", line("COOLED BY THE SEA", "block", 5., .36, -.62)), ("#e2c56a", line("Balcony five cents, floor ten", "script", 4.4, .36, -1.12))], -.0045, cuts, fade=worn)


def escape(m, x0, rise=3.05):
    """The way out of the balcony: a steel door, a landing on brackets, sixteen steps that ring, and a second door below."""
    out, wide = -.5, .78
    with m.at(x0, out, GROUND, turn=-90):
        run = steel.stair(m, rise, wide=wide, tint="#5d5149", rail="#6b5a50", plain=True)
    a, b, z = x0 + run, x0 + run + 1.55, GROUND + rise
    steel.grating(m, a, out - wide / 2, b, out + wide / 2, z, along="x", tint="#7a6a5e")
    for y in (out - wide / 2, out + wide / 2 - .02):
        beam(m, "rust", (a, y, z - .09), (b, y, z - .09), .05, .16, bevel=0, tint="#7d5f4e")
    for x in (a + .12, b - .06):
        beam(m, "rust", (x, out - wide / 2, z - .18), (x, -.01, z - .95), .05, .05, bevel=0, tint="#7d5f4e"), beam(m, "rust", (x, out - wide / 2, z - .18), (x, 0, z - .18), .05, .05, bevel=0, tint="#7d5f4e")
        stain(m, "rustrun", x, z - .2, .2, 1.5, .9), stain(m, "rustrun", x, z - .95, .14, .9, .9)
    steel.guard(m, [(a, out - wide / 2, z), (b, out - wide / 2, z), (b, -.04, z)], 1., tint="#6b5a50", toe=0, plain=True)
    steel_more.steel_door(m, a + .82, z, .95, 2.08, tint="#7b6a5c", sign=False, age=.9)
    m.quads("steel", [[(a + .346, 0, z - .001), (a + 1.294, 0, z - .001), (a + 1.294, -.0695, z - .001), (a + .346, -.0695, z - .001)]], tint="#5d5149")          # its sill from below, through the grating
    fittings.bulkhead(m, a + .82, 0, z + 2.36, tint="white", age=.9)
    steel_more.steel_door(m, a + .86, GROUND + .04, 1.1, 2.08, tint="#5b6f72", sign=False, age=.8)
    signs_more.notice(m, "danger", a + 1.72, 1.6, .3, hold="plate")


# towards -x ------------------------------------------------------------------------------------------------------------------------

def west(m):
    """Three ways out that were walled up, coolers on brackets, the flue of a generator, a hint for people who have come to the wrong side."""
    for k, x in enumerate(WAYS):
        walled(m, k, x)
    for x, z in ((6.5, 2.6), (11.6, 2.7), (14.3, 2.7)):
        rooftop.split(m, x, z, drop=z - .25)
    for x in (5.1, 14.75):
        fittings.downpipe(m, x, 0, GROUND + .05, EAVE - .12, out=.3, tint="#8c8f88")
    signs_more.painted(m, "ROUND THE FRONT", 2.9, 4.1, .42, "block", "#8f3b34", (4.2, .42), left=.78)
    fittings.conduit(m, [(10.9, 0, .6), (10.9, 0, 4.1), (16.9, 0, 4.1), (16.9, 0, 2.6)], tint="silver", boxes=(0, 3), straps=2.)
    shed(m, 15.9)
    signs_more.notice(m, "tag_a", 9.9, 1.2, 1.1, hold="stuck"), signs_more.notice(m, "tag_d", 1.2, 1.1, .8, hold="stuck")
    with m.at(0, -.06, GROUND):
        gardens.weeds(m, 15., .3, plain=True)


def walled(m, number, x):
    """A door's arch filled with brick, each by another mason, the plaster ring and the step still there, and the number over it."""
    u, (stuff, tint) = way_out(x), (("redbrick", "#f3ddd0"), ("redbrick", "#e6cdbf"), ("whitebrick", "#c6a088"))[number]
    writing.flat(m, stuff, [(tint, [[u.line(0.)[::-1]]])], .1, [[(0, v), (30, v)] for v in (.8, 1.6)])
    if number == 1:
        coat(m, u.line(0.)[::-1], left=.8, tint="#e9e3d2", y=.0984)
    follow(m, u.line, "stucco", [(0., .1), (0., -.05), (.16, -.05), (.18, 0.)], "#dcd6c6")
    box(m, "concrete", (x - .95, -.34, GROUND - .1), (x + .95, .1, GROUND + .1), bevel=.015, hide="bf", tint="#aaa496")
    writing.flat(m, "wallpaint", [("#8f3b34", moved(lay(f"EXIT {number + 1}", "block", fit=(.95, .24), fine=.08), x, 2.82))], -.0055, fade=.9)
    band(m, "splash", x - u.r, x + u.r, GROUND + .1, .7, .8, y=.097)


def shed(m, x, w=2.9, d=.78):
    """A tin lean-to for a generator that hums when the town goes dark."""
    for a, b in (((x, 0), (x, -d)), ((x, -d), (x + w, -d)), ((x + w, -d), (x + w, 0))):
        with m.along(a, b):
            long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            tops = (2.25, 1.95) if a[0] == b[0] == x else (1.95, 2.25) if a[0] == b[0] else (1.95, 1.95)
            steel_more.sheeting(m, 0, long, GROUND, [(0, tops[0]), (long, tops[1])] if long < w else tops[0], "wave", tint="#9fb0ae", age=.9, plain=True)
    for at in (x, x + w):
        box(m, "steel", (at - .025, -d - .025, GROUND - .05), (at + .025, -d + .025, 1.97), bevel=.004, hide="tb", tint="#8d9c9a")
    sheet(m, "seam", [(x - .08, -d - .1, 1.94), (x + w + .08, -d - .1, 1.94), (x + w + .08, .0, 2.3), (x - .08, 0, 2.3)], .035, "#a7aaa4")
    with m.at(0, -d - .02, 0):
        fittings.vent(m, x + .8, 0, 1.25, .8, .5, "louvre", "#77827f", .9)
        steel_more.steel_door(m, x + 2.1, GROUND + .03, .85, 1.8, tint="#77827f", sign=True, louvre=False, age=.9)
    rod(m, "rust", (x + 1.2, -.3, 2.1), (x + 1.2, -.3, 5.2), .07, 8, tint="#8d6a55")
    stain(m, "soot", x + 1.2, 5.6, 1.1, 1.6, .7)


# behind ----------------------------------------------------------------------------------------------------------------------------

def rear(m):
    """The scene door, the stage door, the name again for the boats, a ladder to the tank."""
    was, m.under = m.under, "spall"                                # the stage house is younger than the rest, and of block
    signs_more.painted(m, "STRANDED", 5.6, 7.35, 1.05, "western", "#46707c", (7.6, 1.05), left=.78)
    m.under = was
    scenes(m, 4.4)
    door(m, 8.55)
    for x in (1.35, 7.6):
        box(m, "ply", (x - .48, -.03, 4.25), (x + .48, 0, 5.45), bevel=.004, hide="f", tint="#8d9a98"), box(m, "concrete", (x - .58, -.07, 5.45), (x + .58, 0, 5.62), bevel=.01, hide="f", tint="#b9b2a2")
        box(m, "concrete", (x - .6, -.09, 4.15), (x + .6, 0, 4.25), bevel=.01, hide="f", tint="#b9b2a2")
        for k in range(6):
            rod(m, "rust", (x - .4 + k * .16, -.09, 4.26), (x - .4 + k * .16, -.09, 5.5), .009, 4, tint="#8d6a55")
        stain(m, "rustrun", x - .3, 4.14, .3, 1.2, .8), stain(m, "rustrun", x + .35, 4.14, .22, 1.5, .8)
    steel.caged(m, 8.6, x=10.45, z=GROUND + .1, tint="#7d6455", start=2.9, over=1., gap=.31)
    fittings.downpipe(m, .35, 0, GROUND + .05, 8.3, out=.12, tint="#8c8f88")


def scenes(m, x, w=2.6, h=3.7):
    """A door as high as a forest: planks on a rail, rolled shut for the last time in 1979, and a beam over it for hoisting castles."""
    box(m, "concrete", (x - w / 2 - .2, -.75, -.1), (x + w / 2 + .2, 0, .34), bevel=.02, cut=1.3, hide="bf", tint="#aaa496")
    count = 9
    for k in range(count):
        a, b = x - w / 2 + k * w / count, x - w / 2 + (k + 1) * w / count
        box(m, "paint", (a + .004, -.1 - m.rnd(0, .006), .38 + m.rnd(0, .03)), (b - .004, -.05, h), bevel=.004, cut=1.2, hide="ft", tint="#7c4a3c", vary=.12)
    for z in (.62, 2., 3.4):
        beam(m, "paint", (x - w / 2 + .03, -.125, z), (x + w / 2 - .03, -.125, z), .2, .04, up=OUT, bevel=.006, cut=1.2, tint="#6b3f34")
    beam(m, "paint", (x - w / 2 + .15, -.122, .72), (x + w / 2 - .15, -.122, 1.9), .18, .035, up=OUT, bevel=.006, tint="#6b3f34")
    beam(m, "rust", (x - w / 2 - .5, -.09, h + .08), (x + w / 2 + 1.1, -.09, h + .08), .12, .07, up=OUT, bevel=0, tint="#7d5f4e")
    for s in (-1, 1):
        box(m, "rust", (x + s * .9 - .05, -.14, h - .3), (x + s * .9 + .05, -.1, h + .12), bevel=0, tint="#6d5243")
    steel.bar(m, (x, .2, h + 1.05), (x, -1.15, h + 1.05), "i", .2, tint="#7d5f4e")
    rod(m, "rust", (x, -1.0, h + .95), (x, -1.0, h + .35), .01, 4, tint="#8d6a55"), lathe(m, "rust", [(0, .2), (.06, .24), (.05, .34), (0, .38)], x, -1., h, 8, tint="#7d5f4e")
    writing.flat(m, "wallpaint", [("#d9cfae", moved(lay("SCENERY", "stencil", fit=(1.3, .26)), x + .2, 2.55))], -.112, fade=.7)
    for u in (x - .9, x + .9):
        stain(m, "rustrun", u, h + .02, .3, 1.6, .8, -.108)


def door(m, x):
    """Where they came out with flowers: a step, a lamp, a tin roof as wide as two people, and the words."""
    box(m, "concrete", (x - .8, -.6, -.1), (x + .8, 0, .2), bevel=.015, hide="bf", tint="#aaa496")
    steel_more.steel_door(m, x, .2, .95, 2.08, tint="#8b3a36", sign=False, age=.8), writing.flat(m, "gloss", [("#efe9d4", moved(lay("towels only", "marker", fit=(.56, .11)), x - .03, 1.62))], -.049, fade=.85)
    with m.at(x, 0, 2.62):
        sheet(m, "seam", [(-.75, -.7, 0), (.75, -.7, 0), (.75, 0, .28), (-.75, 0, .28)], .03, "#9b5a4c")
        for s in (-1, 1):
            beam(m, "iron", (s * .68, -.62, 0), (s * .68, -.01, -.45), .025, .025, bevel=0, tint="charcoal")
    box(m, "gloss", (x - .62, -.03, 3.), (x + .62, 0, 3.3), bevel=.006, hide="f", tint="#efe9d4")
    writing.flat(m, "gloss", [("#8b3a36", moved(lay("STAGE DOOR", "block", fit=(1.06, .17)), x, 3.15))], -.0315)
    fittings.bulkhead(m, x, 0, 3.55, tint="white", age=.8)
    patches(m, "rustspots", x - .6, x + .6, 3., 3.3, .3, y=-.032, cut=.3)


def leftovers(m):
    """Four of the seats, a letter that did not fit, bins, and crates."""
    with m.at(-3.9, -15.25, GROUND, turn=172):
        seats(m)
    for x, turn, tint in ((6.35, 6, "#3b4f5a"), (7.1, -7, "#3b4f5a")):
        with m.at(x, -13.6 + .1 * turn / 6, GROUND, turn=turn):
            wheelie(m, tint)
    with m.at(0, 0, GROUND):
        props.pile(m, ["binbag", "carton", "binbag", "carton"], 6.4, -12.2, wide=1., deep=1.1, light=True)
        props.pallet(m, 2.1, -15.3, 0, 8), props.pallet(m, 2.15, -15.25, .14, -4)
        props.prop(m, "drum", 7.45, -6.4, .003, 30, light=True, tint="#5d6a6c"), props.prop(m, "carton", -6.5, -11.4, .003, 12, light=True), props.prop(m, "crate_plastic", -6.45, -10.6, .003, -9, light=True, tint="royal")
        rooftop.puddle(m, -.9, -15.3, .001, 1.9, .7)
    with m.along((-STAGE, END), (STAGE, END)):
        with m.at(10., -.42, GROUND, tip=-12, turn=-9):
            writing.raised(m, "gloss", grown(moved(lay("N", "western", .95, fine=.02), 0, .475), .02), .16, 0, tint="#5a3146", edge="#d9d2c0", back=True)


def seats(m, n=4, step=.53):
    """A row of tip-up seats with iron sides, as it came off the floor: one still down, the plush gone pink. 420 triangles."""
    wing = np.array([(-.24, 0), (.2, 0), (.17, .05), (.1, .3), (.24, .55), (.24, .6), (-.2, .62), (-.27, .9), (-.33, .9), (-.27, .5), (-.14, .28), (-.24, .05)])
    for k in range(n + 1):
        with m.at(k * step, 0, 0, turn=90):
            plate(m, "iron", (wing * (-1, 1))[::-1], .03, y=-.015, tint="#4a3c3a")
        box(m, "varnish", (k * step - .03, -.24, .6), (k * step + .03, .2, .63), bevel=.008, tint="#8a5a38")
    for k in range(n):
        a, b = k * step + .03, (k + 1) * step - .03
        rows = [[(x, .19 + .1 * v + .04 * (1 - u * u), .46 + .5 * v) for x, u in zip(np.linspace(a, b, 5), np.linspace(-1, 1, 5))] for v in (0, .5, 1)]
        m.grid("canvas", np.array(rows), None, None, tint="#a9505a", vary=.08), m.grid("varnish", np.array(rows)[::-1] + (0, .03, 0), None, None, tint="#6a4630")
        face, back = np.array(rows), np.array(rows) + (0, .03, 0)
        for rim in ((back[:, 0], face[:, 0]), (face[:, -1], back[:, -1])):
            m.grid("varnish", np.stack(rim, 1), None, None, tint="#6a4630")
        m.grid("varnish", np.stack([face[2], back[2]]), None, None, tint="#6a4630")
        down = k == 2
        with m.at((a + b) / 2, .16, .44, tip=0 if down else 76):
            box(m, "canvas", (a - (a + b) / 2, -.4, 0), (b - (a + b) / 2, 0, .07), bevel=.02, tint="#a9505a", vary=.08)

"""Everyday Cayo Hueso, first part: rows of lock-ups with roller doors on both long sides, as in storage_units of kit_services.py.

Eleven doors to a side, 3.09 m apart, as the stand-in has them. The walls stand .2 m back from the edge of the lot, so that there is an apron in
front of the doors for what people leave out. Strip shops, raised shops, yards and the tank farm are in the other services files.
"""
from types import SimpleNamespace

import numpy as np

from parts import barroom, fittings, furniture, furniture_light, gardens, household, household_more, machines, props, roofs, roofs_small, rooftop, signs_more, site, walls, wear, wheels, yard_more
from parts.steel_more import roller, steel_door
from shop.letters import flat, lay, moved
from shop.colour import mix
from shop.order import model
from shop.outline import oblong
from shop.solids import beam, box, lathe, panel, rod

from .services_bits import box_heap, ground_strip, hasp, shell, stripe

HALF, WALL, COUNT = 17., 4.3, 11
STEP = 2 * HALF / COUNT
WIDE, TALL = 2.45, 2.32          # a door

ORANGE = SimpleNamespace(
    block="cream", pier="#d9a45e", door="#c8642c", faded="#dcaa78", odd={4: "#c9b08c", 8: "#8d9691", 15: "#a8502a"}, band="#6e4230", ink="cream", trim="#6e4230", sign="#c8642c", eaves=3.06, age=.55, roof="#cfccc0",
    name="STOWAWAY", small="self storage, 24 hours", open={2: ("band", 1.), 6: ("boxes", .62), 17: ("couch", .36)}, ajar={9: .1, 13: .12})
BLUE = SimpleNamespace(
    block="#dfe6e2", pier="#e0b23c", door="#1f6f8c", faded="#8fb0ba", odd={7: "#7f8f94", 12: "#2a8a8a", 20: "#1b5a75"}, band="#1f6f8c", ink="#f4f0e2", trim="#e0b23c", sign="#1f6f8c", eaves=3.0, age=.45, roof="#c7cfcc",
    name="LOCK & LEAVE", small="first month free", open={8: ("home", .5), 3: ("gym", 1.), 14: ("boxes", .8)}, ajar={1: .1, 18: .14})


@model("cayo_storage_units_{:02d}", (1, 2), dirt=1.15)
def storage_units(m, n):
    """01 is an old row under a low gable roof, in orange; a band practises in one of its units. 02 is newer, blue, with a stepped front wall before a roof
    that falls to the back; somebody lives in one of its units."""
    look = ORANGE if n == 1 else BLUE
    for side in (0, 1):
        with m.at(turn=180 * side):
            long_side(m, look, side)
            ground_strip(m, HALF + .25, WALL, WALL + .95, look.age)
    (gabled if n == 1 else stepped)(m, look)


# one long side -------------------------------------------------------------------------------------------------------

def long_side(m, look, side):
    """Eleven doors between piers, seen from outside, left to right."""
    spots = [STEP * (k + .5) for k in range(COUNT)]
    holes = [(x - WIDE / 2, 0, x + WIDE / 2, TALL) for x in spots]
    with m.along((HALF, WALL), (-HALF, WALL)):
        m.still = True
        walls.render(m, [(0, -.4), (2 * HALF, -.4), (2 * HALF, look.eaves), (0, look.eaves)], holes, look.block, "block", look.age, 1.1)
        m.still = False
        walls.reveals(m, holes, .16, "block", look.block, "lrt")
        stripe(m, 0, 2.5, 2 * HALF, 2.86, look.band)
        for k in range(COUNT + 1):
            pier(m, look, min(max(STEP * k, .2), 2 * HALF - .2), k)
        for k, x in enumerate(spots):
            with m.at(x, 0, 0):
                unit(m, look, k + COUNT * side)
        rod(m, "zinc", (.5, -.02, 2.94), (2 * HALF - .5, -.02, 2.94), .014, 5, 50.)
        gardens.weeds(m, 2 * HALF, .1, plain=True)
        if look.age:
            wear.band(m, "streaks", 0, 2 * HALF, look.eaves - .05, .75, .6, 0, holes), wear.band(m, "splash", 0, 2 * HALF, .03, .5, .8, 0, holes)


def pier(m, look, x, k):
    """A pier between two doors, in a second paint up to the height of a truck's bumper, with a lamp on every third."""
    box(m, "block", (x - .2, -.07, -.3), (x + .2, .0, 2.5), 0, cut=3., hide="fb", tint=look.block)
    box(m, "paint", (x - .206, -.077, .05), (x + .206, -.001, .95), 0, hide="fb", tint=look.pier)
    wear.patches(m, "chips", x - .2, x + .2, .08, .9, .5, -.0785, low=.6)
    with m.at(x, -.07):
        if k % 3 == 1:
            fittings.bulkhead(m, 0, 0, 2.18, cage=False, plain=True, tint="silver")
            wear.stain(m, "rustrun", 0, 2.05, .12, .7, .5, -.001)
        elif k == 7 or k == 2 and look.age < .5:
            fittings.bollard(m, 0, -.3, .05, tint="yellow", r=.06, high=.85 + m.rnd(-.04, .04))


def unit(m, look, k):
    """One lock-up: its number over the door, and the door shut, a hand up, or open on what somebody keeps there."""
    flat(m, "paint", [(look.ink, moved(lay(f"{101 + k}", "block", .24, fine=.04), 0, 2.68))], y=-.0075)
    kind, up = look.open.get(k, (None, look.ajar.get(k, 0.)))
    door(m, look, k, up)
    if kind or up:
        m.quads("block", [[(1.42, .157, TALL - .05), (-1.42, .157, TALL - .05), (-1.42, .157, TALL + .03), (1.42, .157, TALL + .03)]], tint="#b5b0a3")          # the lintel, behind the curtain
        shell(m, 1.42, .155, 3.3, TALL + .03, "#d8d3c6", door=WIDE / 2)
    if kind:
        STORIES[kind](m)
    if up < .5:
        hasp(m, WIDE / 2 - .2, .16 - .078, .32 + up * TALL)
    if k % 3 == 0 and not kind:
        yard_more.oil(m, m.rnd(-.5, .5), -.48, .062, .42)


def door(m, look, k, up):
    """A roller door, up by so much, most of them faded by the sun and rusty at the foot."""
    with m.at(0, .16, 0):
        roller(m, 0, 0, WIDE, TALL, open=up, tint=look.odd.get(k) or mix(look.door, look.faded, m.rnd(0, .5)), kind="sheet", hood=False, age=.55, plain=True)
        if not up:          # every second door rusts, and hardly two of them in the same way
            wear.band(m, "streaks", -WIDE / 2, WIDE / 2, TALL, m.rnd(.6, 1.9), m.rnd(.3, .8), -.071)
            if m.chance(look.age):
                a = m.rnd(-WIDE / 2 + .05, .2)
                wear.patches(m, "rustspots", a, min(a + m.rnd(.8, 2.4), WIDE / 2 - .05), .04, m.rnd(.3, 1.1), m.rnd(.2, .55), -.071, low=.8)
            if m.chance(.3):
                wear.stain(m, m.pick(("blot", "mud", "soot")), m.rnd(-.7, .7), m.rnd(.9, 1.6), m.rnd(.6, 1.2), m.rnd(.6, 1.), .7, -.0725)


# what is kept in them --------------------------------------------------------------------------------------------------

def band(m):
    """The Low Tides practise here on Thursdays: a kit, an amp, a rug, a mattress nailed up against the noise."""
    barroom.drum_kit(m, .1, 1.9, .03, 180, "#1f5f73", "LOW TIDES", "cream")
    barroom.amp(m, 1.02, 1.5, .03, 205, tint="#5b2a22")
    barroom.mic(m, -.35, .55, .03, 180)
    furniture.rug(m, .1, 1.25, .035, 2.1, 1.6, fringe=None)
    with m.along((-1.38, .4), (-1.38, 3.)):
        site.mattress(m, 1.2, .9, 0, 1.9, 1.2, lean=0, plain=True)
    household_more.guitar(m, 1.05, .75, .03, 200)
    fittings.string_lights(m, [(-1.3, .35, 2.2), (1.3, .35, 2.2)], sag=.16, plain=True, lights=False)
    with m.at(1.95, -.55, .05):
        props.prop(m, "crate_plastic", 0, 0, 0, 8, light=True, tint="red")
        household.bottles(m, 0, 0, .25, 3, .3, light=True)
    with m.at(-2.05, -.55, .05, turn=180):
        barroom.speaker(m, 0, 0, 0, 6)


def boxes(m):
    """A house that did not sell, packed to the door."""
    box_heap(m, -1.3, 1.9, 1.3, 2.9, 2.)
    with m.at(.85, .62, .03, turn=12):
        household_more.fridge(m, 0, 0, 0, 180)
    wheels.bicycle(m, -.35, .5, .03, 178, "magenta", rust=.5, flat=True, plain=True)
    box(m, "ply", (-2.15, -.55, .05), (-1.75, -.2, .5), .004, tint="#c9a877")


def couch(m):
    """A couch that would not go in."""
    furniture_light.sofa(m, .1, -.52, .05, 1.9, 0, "#8a6a3f", "bare")
    box_heap(m, -1.3, 2.3, 1.3, 2.9, 1.1)
    with m.at(-1.55, -.45, .05, turn=200):
        machines.sack_truck(m)


def gym(m):
    """Two brothers and a set of weights: the cheapest gym on the island."""
    for x, y, n in ((-.95, 2.6, 4), (1.05, 2.5, 3)):
        yard_more.tyres(m, n, x, y, .03, tints=("#26272a",))
    with m.at(0, 1.5, .03):
        box(m, "plastic", (-.16, -.6, .36), (.16, .6, .46), .02, tint="#7a1f1f")
        for s in (-1, 1):
            beam(m, "steel", (s * .5, .45, 0), (s * .5, .45, 1.1), .06, .06, tint="charcoal")
            for y in (-.5, .5):
                beam(m, "steel", (s * .14, y, 0), (s * .14, y, .36), .05, .05, tint="charcoal")
        rod(m, "chrome", (-1., .45, 1.14), (1., .45, 1.14), .014, tint="silver")
        for s in (-1, 1):
            for dx, r in ((.72, .22), (.78, .22), (.84, .16)):
                rod(m, "rubber", (s * dx, .45, 1.14), (s * (dx + .045), .45, 1.14), r, 14, tint="#2c2d30")
    signs_more.painted(m, "NO EXCUSES", 0, 1.8, .24, ink="#a02c22", fit=(2.1, .3), y=3.28, left=.95)
    with m.at(-2.05, -.55, .05):
        props.prop(m, "stool_white", light=True), household.coolbox(m, .62, .05, 0, 10, "royal")


def home(m):
    """Somebody lives here, and hopes that nobody asks: a camp bed, a lamp, sandals at the door, a plant that is watered."""
    with m.at(-.55, 2., .03):
        furniture.bed(m, 0, 0, 0, .9, 0, cover="quilt")
    fittings.bulb(m, .5, 1.5, 2.1, cord=.55, plain=True)
    with m.at(.95, 2.75, .03, turn=180):
        props.prop(m, "crate_wood", light=True), props.prop(m, "radio", 0, 0, .35, light=True)
    furniture.rug(m, .5, 1.3, .035, 1.2, .9, 90, what="ragrug", fringe=None)
    household_more.sandals(m, .35, .5, .03, 170), fittings.door_mat(m, .3, -.3, .05)
    with m.at(1.05, .55, .03):
        gardens.potted(m, "aloe", plain=True)
    with m.at(-1.5, -.45, .05):
        gardens.potted(m, "geranium", "bucket", plain=True)
    furniture_light.chair(m, 1.55, -.5, .05, 168, "#3f6f9a", "folding")
    household.pail(m, 2.05, -.42, .05, tint="#d9d4c4")


STORIES = dict(band=band, boxes=boxes, couch=couch, gym=gym, home=home)


# the two shapes ---------------------------------------------------------------------------------------------------------

def ends(m, look, shape, back=None):
    """Both short walls, with the name painted on them."""
    for side in (0, 1):
        with m.at(turn=180 * side), m.along((-HALF, WALL), (-HALF, -WALL)):
            out, hole = (back or shape, [(.9, 0, 1.85, 2.08)]) if side else (shape, [])
            m.still = True
            walls.render(m, [*out[:2], (2 * WALL, look.eaves), (0, look.eaves)], hole, look.block, "block", look.age, 1.)
            panel(m, "block", [(0, look.eaves), (2 * WALL, look.eaves)] + [p for p in out if p[1] > look.eaves], cut=1.2, tint=look.block)
            m.still = False
            stripe(m, 0, 2.5, 2 * WALL, 2.86, look.band)
            if side:
                signs_more.painted(m, look.name, WALL + .75, 1.72, .62, "heavy", look.sign, fit=(4.9, .75), left=.94)
                end_things(m, look)
                flat(m, "paint", [(look.band, moved(lay(look.small, "script", .26, fine=.06), WALL + .75, 1.02))], y=-.004)
            else:
                FAR[look.name](m, look)
                fittings.bulkhead(m, WALL, 0, 2.34, plain=True)


def far_padlock(m, look):
    """A padlock as tall as a door, which one sees before one can read the name."""
    a, b = np.linspace(0, np.pi, 11), np.linspace(0, 2 * np.pi, 13)[:-1]
    arch = [[(.5 * np.cos(t), .28 + .5 * np.sin(t)) for t in a] + [(-.5, 0), (-.28, 0)] + [(.28 * np.cos(t), .28 + .28 * np.sin(t)) for t in a[::-1]] + [(.28, 0), (.5, 0)]]
    body, eye = [oblong(1.5, 1.1, 0, -.5)], [[(.15 * np.cos(t), -.38 + .15 * np.sin(t)) for t in b]]
    flat(m, "wallpaint", [(tint, [[np.array(q) * 1.02 + (2.1, 1.42) for q in shape]]) for tint, shape in ((look.band, arch), (look.pier, body), (look.band, eye), (look.band, [oblong(.1, .42, 0, -.6)]))], y=-.0055)
    signs_more.painted(m, "101 - 122", 5.6, 1.45, .7, "heavy", look.sign, fit=(4., .8), left=.95)


def far_tunes(m, look):
    """A parrot, which is what the band painted on the far end in lieu of rent, under the owner's own word."""
    signs_more.painted(m, look.name, 2.9, 1.9, .5, "heavy", look.sign, fit=(3.9, .62), left=.94), signs_more.mural(m, "parrot", 6.9, 1.28, 1.9, .95)
    signs_more.painted(m, "THE LOW TIDES", 2.9, 1.1, .3, "marker", "#2f6f78", fit=(3.4, .32), left=.96)


FAR = {"STOWAWAY": far_tunes, "LOCK & LEAVE": far_padlock}


def end_things(m, look):
    """The plant room behind a steel door, the meters, the cameras that may or may not work."""
    with m.at(1.375, .0):
        steel_door(m, 0, 0, .95, 2.08, tint=look.door)
    fittings.meter(m, 2.35, 0, 1.5, top=2.9, plain=True, head=False)
    signs_more.notice(m, "camera", 7.5, 1.5, .26), signs_more.notice(m, "no_parking", 8.1, 1.9, .3)
    gardens.weeds(m, 2 * WALL, .12, plain=True)


def gabled(m, look):
    """A low gable roof of old tin, patched, with a gutter on both sides."""
    rise = .74
    ends(m, look, [(0, -.4), (2 * WALL, -.4), (2 * WALL, look.eaves), (WALL, look.eaves + rise), (0, look.eaves)])
    tin = roofs.Style("seam", tint=look.roof, under="white", age=.85, trim=look.trim, gutter=None, open_=False, plain=True, how=dict(age=.9, gap=1.2))
    slopes = roofs.gable(m, 2 * HALF, 2 * WALL, look.eaves, rise, tin, over=.34, rake=.3)
    for k, slope in enumerate(slopes):
        for x in ((-11., -3.2, 6.1), (-7.4, 9.5))[k]:
            rooftop.stand(m, slope, rooftop.patch, x, m.rnd(1.3, 2.6), "seam", w=m.rnd(1.2, 2.2), h=1.1, tint=("#a9a79b", "#8a6a50", "#c9b7a0")[k])
        for x in np.linspace(-12.4, 12.4, 4) if k else ():
            rooftop.stand(m, slope, lambda m, slope, on: rod(m, "iron", (0, 0, -.1), (0, 0, .34), .045, 7, tint="charcoal"), x, 3.4, "seam")
    for side in (0, 1):
        with m.at(turn=180 * side), m.along((HALF, WALL), (-HALF, WALL)):
            roofs_small.drain(m, .1, 2 * HALF - .1, look.eaves + .02, at=.2 if side else 2 * HALF - .2, over=.34, tint="silver", plain=True)
    with m.at(HALF - 4.5 * STEP, WALL - .05, look.eaves + .06, turn=180):
        roof_board(m, look.name, 4.8, .8, .26)


def roof_board(m, text, w, h, lift):
    """A board with a name on feet near the eave, stayed to the roof behind it."""
    for x in (-w * .38, 0, w * .38):
        beam(m, "steel", (x, .05, 0), (x, .05, lift + h * .8), .05, .05, tint="charcoal")
        beam(m, "steel", (x, .05, lift + h * .6), (x, .9, .1), .04, .04, tint="charcoal")
    box(m, "paint", (-w / 2, 0, lift), (w / 2, .03, lift + h), 0, cut=1.2, tint="#b85c2a")
    with m.at(0, 0, lift + h / 2):
        flat(m, "paint", [("cream", lay(text, "heavy", fit=(w * .9, h * .66)))], y=-.003)
    wear.patches(m, "rustspots", -w / 2 + .05, w / 2 - .05, lift + .03, lift + h - .03, .14, -.005), wear.band(m, "streaks", -w / 2, w / 2, lift + h, h, .6, -.006)


def stepped(m, look):
    """A front wall that climbs in two steps to the middle, and behind it one slope down to the back."""
    low, high = look.eaves, 3.62
    shape = [(0, -.4), (2 * WALL, -.4), (2 * WALL, low), (0, high)]
    ends(m, look, shape, [(0, -.4), (2 * WALL, -.4), (2 * WALL, high), (0, low)])
    steps = [(0, 3.72), (4 * STEP, 3.72), (4 * STEP, 4.18), (7 * STEP, 4.18), (7 * STEP, 3.72), (2 * HALF, 3.72)]
    with m.along((HALF, WALL), (-HALF, WALL)):
        for (a, z), (b, _) in zip(steps[::2], steps[1::2]):
            panel(m, "block", [(a, low), (b, low), (b, z), (a, z)], cut=1.2, tint=look.block)
            box(m, "block", (a + .004, .001, low - .02), (b - .004, .2, z), 0, hide="kb", cut=2., tint=look.block)
            box(m, "stone", (a - .05, -.06, z), (b + .05, .26, z + .09), .01, cut=2., tint=look.trim)
            wear.band(m, "streaks", a, b, z, .5, .7)
        signs_more.painted(m, look.name, HALF, 3.55, .62, "heavy", look.band, fit=(8.2, .78), left=.95)
    tin = roofs.Style("seam", tint=look.roof, under="white", age=.5, trim=look.trim, plain=True, open_=False, how=dict(gap=.85))
    with m.at(0, -.245, 0, turn=180):          # its upper edge ends behind the front wall
        slope = roofs.shed(m, 2 * HALF, 2 * WALL - .49, low, high - .1, tin, over=.3, side=.02)
        slope = slope if np.ndim(slope) == 2 else slope[0]
        for x, back in ((-11.4, 5.), (2.6, 5.6), (12.2, 4.6)):          # hoods over the stairless middle of the row, where the heat collects
            rooftop.stand(m, slope, hood, x, back, "seam")
        for x, back, w, tint in ((-4.2, 2.2, 2.4, "#8fa6ab"), (8.3, 3., 1.5, "#a08a70")):
            rooftop.stand(m, slope, rooftop.patch, x, back, "seam", w=w, h=1.2, tint=tint)
    with m.along((-HALF, -WALL), (HALF, -WALL)):
        roofs_small.drain(m, .1, 2 * HALF - .1, low + .02, at=.2, over=.3, tint="silver", plain=True)


def hood(m, slope, on):
    """A round vent under a lid. 70 triangles."""
    rod(m, "iron", (0, 0, -.1), (0, 0, .3), .14, 8, tint="#8d9698"), lathe(m, "seam", [(.23, .28), (.23, .31), (0, .4)], seg=9, tint="#b7bfbe"), rod(m, "iron", (0, 0, .28), (0, 0, .281), .22, 9, tint="charcoal")

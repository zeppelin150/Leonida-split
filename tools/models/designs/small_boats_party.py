"""Two pontoon boats that are let by the hour: one is a dance floor with a motor, the other a slide with a motor.

The deck is at .5 on both. Seven people stand on it (see CLEAR), so seats and tables keep out of their way.
"""
import math

import numpy as np

from parts import barroom, beach, cloth, household, hulls_more, lamps, marine, marine_more, resort, wear
from shop import letters
from shop.outline import circle, rounded
from shop.solids import beam, box, lathe, rod, sweep, tube

from . import small_boats_marks as marks

DECK, SIDE, AFT, FORE, ROOF = .5, 1.5, -4.32, 4.02, 2.72
CLEAR = ((-1.1, -3.2), (-.05, -2.5), (1., -3.2), (-1.1, .1), (-.05, -.6), (1., .1), (-1.1, 2.))


def dance(m):
    """La Fiesta: aqua and hot pink, a striped top, loudspeakers, a bar of lights along her deck, and last night still lying about."""
    hulls_more.pontoons(m, 9.1, 3.2, DECK, .33, tint="silver", deck="#a9c4c4", edge="#d8508f")
    fences(m, "#4fb3b5", (("#f2d6a2", .1, .05), ("#d8508f", .17, .09)), "LA FIESTA", "#f7f0e0", "script")
    canopy(m, ("#d8508f", "#f4ead6"), 9)
    barroom.decks(m, 0, -3.78, DECK + .004, 0, 1.45, .98, "#4fb3b5", ("#f2b84b", "#d8508f"))
    for s in (-1, 1):
        barroom.speakers(m, s * 1.17, -4.0, DECK + .004, -6 * s, 2, "#2c2b30", ("#e8c34f", "#3a3a3c"), .56, .7, wire=s > 0)
    helm(m, "#f4ead6", "#d8508f")
    for run in ((1, .75, 3.85), (-1, .55, 1.55), (-1, 2.5, 3.85), (-1, -2.65, -.5)):
        seat(m, *run, "#f4ead6", "#d8508f", "#4fb3b5")
    table(m, .25, 2.75, "#f4ead6")
    household.coolbox(m, .45, 1.2, DECK, 78, "#d8508f"), barroom.cups(m, .4, 1.3, DECK, 5, .45), barroom.cups(m, 1.27, 2.3, DECK + .49, 3, .1)
    barroom.confetti(m, -1.05, -3.1, .9, 3.6, DECK + .002, 130, size=.04)
    for x, y, a in ((.15, -1.35, 30), (-.75, 3.35, 110)):
        sandals(m, x, y, a)
    with m.along((SIDE, AFT), (SIDE, FORE), DECK):
        cloth.towel(m, 6.4, .0, .74, 0, .5, .38, .3, .035, "plain", "#f2b84b", "white")
    beach.swim_ring(m, -1.68, 2.0, DECK + .42, 90, .33, .1, ("#f2b84b", "#f4ead6"), tip=90)
    resort.beach_bag(m, -1.25, 1.25, DECK + .5, 20, "white", "#4fb3b5", "#d8508f")
    glow(m, "#ff5fb0")
    engine(m, "#2c2b30", "#d8508f"), ladders(m), lines(m), tired(m, .5)


def slide(m):
    """El Resbalón, ten summers older: a hard roof to climb on and a slide from its front edge, patched with tape and bleached by the sun."""
    hulls_more.pontoons(m, 9.1, 3.2, DECK, .33, tint="#b9bbb6", deck="#c9c2a4", edge="#e5dfcd")
    fences(m, "#ece5d2", (("#d9732f", .1, .1), ("#e9a63a", .2, .07), ("#b8452f", .27, .04)), "EL RESBALÓN", "#33566b", "heavy", chute=True)
    hard_top(m), chute(m)
    helm(m, "#ece5d2", "#33566b", (("FEET FIRST", "UNO A LA VEZ", "NO REFUNDS"), "#b8452f", "#f7f0e0"))
    tubes(m), under_roof(m)
    for run in ((1, .75, 3.1), (-1, .55, 1.55), (-1, -2.65, -.5), (1, -4.25, -3.55)):
        seat(m, *run, "#d8ccb0", "#33566b", "#ece5d2")
    galley(m), table(m, -.1, 2.9, "#ece5d2")
    household.coolbox(m, .35, 1.25, DECK, 84, "#33566b"), household.coolbox(m, .36, 1.9, DECK, 95, "#b8452f", size=.85)
    barroom.cups(m, .2, .9, DECK, 4, .4, "#3b6fa8"), marks.coil(m, .55, 3.6, DECK, .2, 3)
    sandals(m, -.55, 1.15, 200), sandals(m, .2, -2.95, 60)
    for k, tint in enumerate(("#e9a63a", "#3f9c9a", "#d86a86", "#8fb04a")):                       # foam noodles under the roof
        tube(m, "plastic", [(-1.05 + k * .09, -2.9 + .1 * k, ROOF - .12), (-1.0 + k * .09, -1.8, ROOF - .15), (-1.03 + k * .09, -.9 + .08 * k, ROOF - .12)], .034, 7, tint=tint)
    for y in (-2.5, -1.2):
        beam(m, "canvas", (-1.15, y, ROOF - .17), (-.68, y, ROOF - .17), .05, .012, bevel=0, tint="charcoal")
    engine(m, "white", "#33566b"), ladders(m), lines(m), tired(m, 1.)


def fences(m, paint, bands, words, ink, font, chute=False):
    """Panels in a frame of square tube all round her deck, with a gate at the bow and a gap at the stern; stripes and her name on them.

    chute leaves the starboard bow open, where the slide goes out."""
    for a, b, name in (((SIDE, AFT), (SIDE, FORE), 1), ((-SIDE, FORE), (-SIDE, AFT), 1), *(() if chute else (((SIDE, FORE), (.45, FORE), 0),)), ((-.45, FORE), (-SIDE, FORE), 0), ((-.95, AFT), (SIDE, AFT), 0)):
        long = math.dist(a, b)
        with m.along(a, b, DECK):
            panel(m, long, paint, bands)
            if name:
                letters.flat(m, "paint", [(ink, letters.moved(letters.lay(words, font, .27), long / 2, .5))], -.022)
                wear.patches(m, "chips", .1, long - .1, .1, .7, .25, -.014), wear.band(m, "splash", .05, long - .05, .13, .5, .8, -.016)
    for s in (-1, 1):                                                                            # the gate, folded back against the fence
        beam(m, "steel", (s * .45, FORE, DECK), (s * .45, FORE, DECK + .78), .035, .035, tint="silver")
    with m.along((.42, FORE + .035), (-.42, FORE + .035), DECK):
        for z in (.2, .46, .74):
            rod(m, "chrome", (.02, 0, z), (.82, 0, z), .012, 6, tint="silver")
        for x in (.04, .8):
            rod(m, "chrome", (x, 0, .1), (x, 0, .76), .012, 6, tint="silver")


def panel(m, long, paint, bands, foot=.1, head=.7):
    """One run of fence in a wall's own frame: posts every metre, rails above and below, a painted sheet and its stripes."""
    n = max(1, round(long / 1.05))
    for x in np.linspace(.02, long - .02, n + 1):
        beam(m, "steel", (x, 0, 0), (x, 0, head + .06), .035, .035, tint="silver")
    for z in (foot, head + .06):
        beam(m, "steel", (0, 0, z), (long, 0, z), .035, .035, tint="silver")
    box(m, "gelcoat", (.02, -.012, foot), (long - .02, .012, head + .05), bevel=0, tint=paint, vary=.02)
    for tint, z, high in bands:
        for side, flip in ((-.0145, False), (.0145, True)):
            q = [(.03, side, foot + z), (long - .03, side, foot + z), (long - .03, side, foot + z + high), (.03, side, foot + z + high)]
            m.quads("paint", [q[::-1] if flip else q], tint=tint)


def canopy(m, tints, n, y0=-4.38, y1=.3):
    """A canvas top in stripes on bent hoops, a scalloped edge, and a string of coloured bulbs under it."""
    wide, rise = 1.52, .17
    k = np.linspace(-1, 1, 4 * n + 1)
    y = np.linspace(y0, y1, 13)
    sag = .05 * np.abs(np.sin((y - y0) / (y1 - y0) * 3 * np.pi))
    over = lambda e: ROOF + rise * (1 - np.abs(k) ** 2.4) - e
    top = np.stack([np.stack([k * wide, np.full(len(k), v), over(e)], -1) for v, e in zip(y, sag)])
    for c in range(n):
        part = top[:, c * 4:c * 4 + 5]
        m.grid("canvas", part, tint=tints[c % 2]), m.grid("canvas", (part - (0, 0, .012))[:, ::-1], tint=tints[c % 2])
    for s in (-1, 1):
        scallops(m, s, wide, tints, y0, y1)
    for v in np.linspace(y0 + .1, y1 - .06, 4):
        foot = -4.2 if v < -2 else .0
        hoop = [(-SIDE, foot, DECK + .7), *[(a * wide * .99, v, ROOF + rise * (1 - abs(a) ** 2.4) - .03) for a in np.linspace(-1, 1, 9)], (SIDE, foot, DECK + .7)]
        marine.pipe(m, hoop, .016, bend=.08, tint="silver")
    edge = [(s * 1.44, v, ROOF - .06) for s, v in ((-1, y1 - .1), (-1, -2), (-1, y0 + .15), (1, y0 + .15), (1, -2), (1, y1 - .1), (-1, y1 - .1))]
    lamps.party_lights(m, edge, .1, .36)


def scallops(m, s, wide, tints, y0, y1):
    """The edge that hangs from one side of the top, in half moons of both colours."""
    for c in range(12):
        a, b = (y0 + (y1 - y0) * v / 12 for v in (c, c + 1))
        arc = [(v, -.03 - .13 * math.sin(math.pi * (v - a) / (b - a)) ** .6) for v in np.linspace(a, b, 7)]
        p = np.array([[(s * wide, v, ROOF - .0 - .05 * abs(math.sin((v - y0) / (y1 - y0) * 3 * np.pi))) for v, _ in arc], [(s * (wide + .02), v, ROOF + d) for v, d in arc]])
        for q in (p, p[::-1] + (-s * .006, 0, 0)):
            m.grid("canvas", q if s < 0 else q[:, ::-1], tint=tints[(c + 1) % 2])


def hard_top(m, y0=-4.35, y1=.3):
    """A flat roof to lie on: six posts, a rail with two gaps, sun pads, towels, and somebody's straw bag."""
    marine.slab(m, "gelcoat", rounded(2.96, y1 - y0, .12, 3) + (0, (y0 + y1) / 2), ROOF + .07, .09, .02, .012, tint="#e9e3d2")
    marine.trim(m, "rubber", circle(.022, 6), np.insert(rounded(2.98, y1 - y0 + .02, .13, 3) + (0, (y0 + y1) / 2), 2, ROOF + .03, 1), closed=True, tint="#33566b")
    for s in (-1, 1):
        for y in (-4.2, -2.1, -.0):
            marine.pipe(m, [(s * SIDE, y, DECK + .7), (s * (SIDE - .1), y, ROOF)], .026, bend=0, tint="silver")
        tube(m, "steel", [(s * 1.38, -4.2, ROOF - .05), (s * 1.38, 0, ROOF - .05)], .02, 6, tint="silver")
    top = ROOF + .075
    for way in ([(-.25, y0 + .06, top), (1.42, y0 + .06, top), (1.42, y1 - .07, top), (1.36, y1 - .07, top)], [(.5, y1 - .07, top), (-1.42, y1 - .07, top), (-1.42, y0 + .06, top), (-.98, y0 + .06, top)]):
        marine.railing(m, way, .62, 1, 1.1, .015, tint="silver")
    marine_more.pad(m, wide=1.1, long=1.8, z=top + .09, thick=.09, tint="#d8ccb0", piping="#33566b", x=-.8, y=-1.2)
    with m.at(-.8, -1.15, top + .095, turn=4):
        cloth.sheet(m, flat_towel(.7, 1.6), "plain", "#d9732f", "cream", "ends")
    beach.lilo(m, .7, -2.8, top + .01, 12, tints=("#3f9c9a", "#f4ead6")), resort.beach_bag(m, -1.1, -2.6, top, 40, "cream", "#33566b", "#e9a63a")
    barroom.cups(m, .1, -1.5, top, 3, .35, "#3b6fa8"), sandals(m, .35, -.5, 150, top)
    wear.stain(m, "mud", .6, -1.2, 1.2, 2.2, .7, top + .012, flat=True), wear.stain(m, "blot", -.3, -3.5, 1.4, .9, .6, top + .012, flat=True)
    marine.ladder(m, (-.62, AFT - .1, DECK + .03), (-.62, y0 - .02, top + .3), .4, .27, .018, hooks=.28)


def tubes(m):
    """Rubber tubes for hire, stacked by the gate where the other boat has a seat, and roped to the fence."""
    for k, (x, y, r, a, b) in enumerate(((-1.03, 3.35, .42, "#2f3134", "#3b3d40"), (-1.0, 3.38, .42, "#e9a63a", "#ece5d2"), (-1.07, 3.33, .4, "#3f9c9a", "#ece5d2"), (-1.01, 3.37, .36, "#d86a86", "#ece5d2"))):
        beach.swim_ring(m, x, y, DECK + .13 + .235 * k, 25 * k, r - .11, .125, (a, b))
    tube(m, "rope", [(-1.46, 3.1, DECK + .77), (-1.1, 3.2, DECK + 1.0), (-.75, 3.36, DECK + .85), (-1.1, 3.55, DECK + 1.0), (-1.46, 3.62, DECK + .77)], .009, 4)


def under_roof(m):
    """What one sees from the deck: ribs across, two lamps, rust where the rail is bolted through."""
    for y in (-3.45, -2.3, -1.15, -.1):
        beam(m, "steel", (-1.38, y, ROOF - .045), (1.38, y, ROOF - .045), .05, .05, tint="silver")
    for x, y in ((.1, -3.0), (.1, -.6)):
        with m.at(x, y, ROOF - .022, tip=90):
            lamps.bulkhead(m, 0, 0, 0, .09, plain=True, cage=False, back="white")
    for x, y, w in ((1.2, -3.9, .5), (-1.15, -4.0, .6), (1.25, .0, .5), (-1.2, .05, .4), (.5, -1.7, .9)):
        with m.at(x, y, ROOF - .0235, lean=180):
            wear.stain(m, "blot", 0, 0, w, w * .8, .8, 0, flat=True)


def flat_towel(w, long, n=(6, 9)):
    """A net of points for a towel that lies flat with a wrinkle or two."""
    a, b = np.meshgrid(np.linspace(-w / 2, w / 2, n[0]), np.linspace(-long / 2, long / 2, n[1]))
    return np.stack([a, b, .006 + .008 * np.abs(np.sin(b * 9 + a * 5))], -1)


def chute(m):
    """The slide itself: a trough in two halves of orange and yellow bolted together, on tube legs, its mouth out over the bow."""
    x, way = .93, np.array([(.18, 2.9), (.45, 2.88), (.8, 2.72), (1.35, 2.33), (2.2, 1.74), (3.0, 1.26), (3.7, .99), (4.3, .9), (4.85, .9)])
    trough = [(-.34, .25), (-.37, .24), (-.35, 0), (-.24, -.06), (.24, -.06), (.35, 0), (.37, .24), (.34, .25), (.3, .07), (.2, 0), (-.2, 0), (-.3, .07)]
    for part, tint in ((way[:5], "#e8742c"), (way[4:], "#f0b13a")):
        sweep(m, "gelcoat", [(-a, b) for a, b in trough][::-1], [(x, y, z) for y, z in part], smooth=True, limit=60, cut=9., tint=tint)
    scuffed(m, x, way)
    with m.at(x, 2.2, 1.74, tip=-35):
        sweep(m, "steel", [(-.37, -.07), (-.39, .27), (-.33, .27), (-.345, 0), (-.23, -.055)][::-1], [(0, -.03, 0), (0, .03, 0)], cut=9., tint="silver")
        sweep(m, "steel", [(.23, -.055), (.345, 0), (.33, .27), (.39, .27), (.37, -.07)][::-1], [(0, -.03, 0), (0, .03, 0)], cut=9., tint="silver")
    for y, z, spread in ((1.75, 1.98, .42), (3.35, 1.05, .42)):
        for s in (-1, 1):
            foot = (1.5, y + .05, DECK + .77) if s > 0 and y < 3 else (x + s * spread, y + .05, DECK)           # the seat is in the way of one: it stands on the fence
            rod(m, "steel", foot, (x + s * .38, y, z + .1), .022, 7, tint="silver"), lathe(m, "steel", [(.05, 0), (.045, .015), (.022, .02)], *foot, 8, tint="silver")
        rod(m, "steel", (x - .39, y, z), (x + .39, y, z), .022, 7, tint="silver")
    for s in (-1, 1):
        marine.pipe(m, [(x + s * .4, .1, ROOF + .07), (x + s * .4, .15, ROOF + .8), (x + s * .4, .75, ROOF + .55), (x + s * .385, .95, 2.85)], .018, bend=.15, tint="silver")


def scuffed(m, x, way):
    """Ten summers of wet shorts down the middle of the slide, and tape over a crack."""
    for (a, c), (b, d), kind, w in zip(way[1:], way[2:], ("mud", "blot", "mud", "blot", "mud", "moss", "blot"), (.4, .3, .42, .38, .34, .4, .44)):
        with m.at(x, a, c, tip=math.degrees(math.atan2(d - c, b - a))):
            wear.stain(m, kind, 0, math.hypot(b - a, d - c) / 2, w, math.hypot(b - a, d - c) * 1.02, .62, .004, flat=True)
    with m.at(x - .1, 1.05, 2.557, tip=-35.3):
        for turn, w in ((18, .17), (-31, .12)):
            with m.at(turn=turn):
                box(m, "canvas", (-w, -.027, 0), (w, .027, .003 + .002 * (turn > 0)), 0, hide="b", tint="#a9aaa6")


def helm(m, tint, edge, rules=(("NO VIDRIO", "NO DIVING", "NO LLORAR"), "#f2c53d", "#2b2b2d")):
    """Where she is steered: a console on the starboard side with a low screen, and a captain's chair."""
    marine.helm(m, 1.02, -1.45, DECK + .004, .78, tint)
    with m.at(1.02, -1.45, DECK):
        beam(m, "paint", (-.4, -.025, .5), (.4, -.025, .5), .02, .1, bevel=0, tint=edge)
        pane = np.array([[(-.36, .3, 1.06), (0, .36, 1.06), (.36, .3, 1.06)], [(-.3, .24, 1.34), (0, .3, 1.36), (.3, .24, 1.34)]])
        m.grid("glass", pane, tint=(.4, .5, .52), fade=.4), m.grid("glass", pane[:, ::-1] - (0, .004, 0), tint=(.4, .5, .52), fade=.4)
        tube(m, "chrome", [*pane[0, ::2][:1], *pane[1], pane[0, 2]], .009, 5, tint="silver")
    with m.along((1.41, -1.11), (.63, -1.11), DECK):                                            # her front: a locker door, a band, the rules of the house
        box(m, "gelcoat", (.08, -.012, .08), (.7, .01, .62), .008, tint=tint, vary=.04), lathe(m, "chrome", [(0, 0), (.02, .0), (.02, .012), (0, .012)], .64, -.02, .36, 7, tint="silver")
        box(m, "paint", (.02, -.006, .66), (.76, .01, .76), .002, tint=edge)
        box(m, "paint", (.2, -.02, .2), (.58, -.008, .54), .002, tint=rules[1])
        for k, words in enumerate(rules[0]):
            letters.flat(m, "paint", [(rules[2], letters.moved(letters.lay(words, "heavy", .062, fit=(.35, .062)), .39, .43 - k * .09))], -.0215)
        wear.band(m, "splash", .02, .76, .005, .3, .8, -.0145)
    with m.at(1.02, -2.08, DECK, turn=14):
        lathe(m, "chrome", [(.2, 0), (.2, .02), (.045, .05), (.045, .42), (.12, .44)], seg=12, tint="silver")
        box(m, "canvas", (-.27, -.24, .44), (.27, .27, .57), .045, tint=tint), box(m, "canvas", (-.27, -.31, .52), (.27, -.18, 1.02), .05, tint=tint), box(m, "canvas", (-.2, -.17, .66), (.2, -.165, .9), 0, tint=edge)
        for s in (-1, 1):
            box(m, "canvas", (s * .31 - .04, -.24, .66), (s * .31 + .04, .2, .72), .025, tint=edge)


def seat(m, side, y0, y1, vinyl, piping, shell):
    """A bench along the fence: a moulded box, cushions a metre long with piping, backs with a stripe of the second colour, a split and a cup."""
    x0, x1 = sorted((side * .98, side * 1.47))
    box(m, "gelcoat", (x0 + .03 * (side > 0), y0 + .02, DECK), (x1 - .03 * (side < 0), y1 - .02, DECK + .34), .02, hide="b", tint=shell)
    n = max(1, round((y1 - y0) / .95))
    for k in range(n):
        a, b = (y0 + (y1 - y0) * v / n for v in (k, k + 1))
        marine_more.pad(m, rounded(.49, b - a - .012, .07, 2), DECK + .48, .13, vinyl, seams=.3, piping=piping, x=(x0 + x1) / 2, y=(a + b) / 2)
        with m.at(side * 1.41, (a + b) / 2, DECK + .5, lean=side * 7):
            box(m, "canvas", (-.06, -(b - a) / 2 + .008, 0), (.06, (b - a) / 2 - .008, .4), .045, tint=vinyl, vary=.03)
            face = -side * .0615
            q = [(face, v, h) for v, h in ((-(b - a) / 2 + .06, .2), ((b - a) / 2 - .06, .2), ((b - a) / 2 - .06, .31), (-(b - a) / 2 + .06, .31))]
            m.quads("canvas", [q if side < 0 else q[::-1]], tint=piping)
        if m.chance(.55):                                                                       # where the sun has split it, somebody has used tape
            with m.at((x0 + x1) / 2 + m.rnd(-.1, .1), (a + b) / 2 + m.rnd(-.2, .2), DECK + .4815, m.rnd(0, 180)):
                box(m, "canvas", (-.13, -.024, 0), (.13, .024, .002), 0, hide="b", tint="#a9aaa6")
        wear.stain(m, m.pick(("mud", "blot")), (x0 + x1) / 2, (a + b) / 2 + m.rnd(-.2, .2), .44, .5, .55, DECK + .4812, flat=True)
        face = side * (.98 + .03)
        with m.along((face, b), (face, a), DECK) if side > 0 else m.along((face, a), (face, b), DECK):
            box(m, "gelcoat", (.08, -.008, .06), (b - a - .08, .01, .27), .006, tint=shell, vary=.05), wear.band(m, "splash", .03, b - a - .03, .003, .2, .8, -.0095)
    for y in (y0, y1):                                                                           # a grab rail at either end
        rod(m, "chrome", (x0 + .08, y, DECK + .28), (x1 - .1, y, DECK + .28), .009, 5, tint="silver")


def table(m, x, y, tint):
    """A round table on one leg with cup holders, drinks, and cups nobody came back for."""
    lathe(m, "chrome", [(.15, 0), (.15, .015), (.04, .03), (.035, .66), (.1, .68)], x, y, DECK, 12, tint="silver")
    lathe(m, "gelcoat", [(0, .67), (.3, .67), (.335, .69), (.335, .715), (.31, .72), (.3, .71), (0, .71)], x, y, DECK, 20, limit=50, tint=tint)
    barroom.drinks(m, [(x + .18, y + .05), (x - .1, y + .16)], DECK + .712), barroom.cups(m, x - .04, y - .08, DECK + .712, 4, .13)


def sandals(m, x, y, turn, z=DECK):
    """A pair kicked off."""
    for s in (-1, 1):
        with m.at(x, y, z, turn + m.rnd(-25, 25)), m.at(s * .07, s * .03, 0):
            marine.slab(m, "rubber", [(a * .045, b * .125) for a, b in ((-.7, -1), (.7, -1), (.85, 0), (1, .6), (.5, 1), (-.5, 1), (-1, .6), (-.85, 0))], .02, .018, .004, tint=("#e9a63a", "#3f9c9a")[int(y * 10) % 2])
            tube(m, "rubber", [(-.04, -.02, .018), (0, .07, .04), (.04, -.02, .018)], .005, 4, end="none", tint="charcoal")


def galley(m):
    """At the stern: a little barbecue on a bracket, its gas, tongs on a hook, and smoke on the fence."""
    with m.at(.35, -3.95, DECK):
        for s in (-1, 1):
            beam(m, "steel", (s * .24, 0, 0), (s * .24, 0, .78), .035, .035, tint="silver")
        box(m, "steel", (-.34, -.2, .76), (.34, .2, .93), .02, tint="#8d8f8c")
        with m.at(0, -.2, .93, tip=-64):
            box(m, "steel", (-.34, 0, 0), (.34, .4, .1), .035, tint="#3b3d3f"), rod(m, "chrome", (-.2, .43, .06), (.2, .43, .06), .011, 6, tint="silver")
        for k in range(9):
            rod(m, "iron", (-.3 + k * .075, -.17, .935), (-.3 + k * .075, .17, .935), .006, 4, tint="charcoal")
        for k in range(4):
            rod(m, "rubble", (-.2 + .11 * k, -.1, .955), (-.2 + .11 * k, .06, .955), .018, 6, end="bevel", tint="#8a4a33")
        lathe(m, "gloss", [(0, 0), (.13, 0), (.15, .04), (.15, .26), (.1, .33), (.04, .34), (.04, .4), (0, .4)], .0, .02, -.004, 12, limit=50, tint="#e5dfcd")


def engine(m, tint, band):
    """The outboard on its bracket between the floats, and the gas tank with its hose."""
    box(m, "steel", (-.34, -4.56, .12), (.34, -4.42, .52), .015, tint="silver")
    marine_more.outboard(m, 0, -4.57, .55, True, tint, band)
    box(m, "plastic", (-1.45, -4.53, DECK), (-.98, -4.35, DECK + .24), .03, hide="b", tint="#b8452f"), lathe(m, "plastic", [(.035, 0), (.035, .03), (0, .03)], -1.3, -4.44, DECK + .24, 8, tint="black")
    tube(m, "rubber", [(-1.1, -4.44, DECK + .24), (-.95, -4.44, DECK + .26), (-.75, -4.47, DECK + .03), (-.3, -4.5, DECK + .1), (-.1, -4.75, DECK + .2)], .012, 5)


def ladders(m):
    """A swim ladder at the bow gate, folded up, and another let down astern."""
    marine.ladder(m, (.0, FORE + .62, -.55), (.0, FORE + .58, DECK + .05), .42, .27, .015, hooks=.35)


def lines(m):
    """Cleats, mooring ropes, fenders along both sides."""
    for s in (-1, 1):
        for y in (4.3, -4.3):
            marine.cleat(m, s * 1.5, y, DECK + .02, .2, 90, "silver")
        for y, tint in ((-2.9, "white"), (1.2, "navy"), (3.3, "white")):
            lathe(m, "gelcoat", [(0, -.25), (.03, -.25), (.085, -.18), (.085, .18), (.03, .25), (0, .25)], s * 1.7, y, .3, 10, limit=60, tint=tint)
            tube(m, "rope", [(s * 1.7, y, .55), (s * 1.66, y, .8), (s * 1.55, y, DECK + .77)], .007, 4)
    marks.coil(m, -1.2, 4.28, DECK + .005, .15, 3), tube(m, "rope", [(1.5, 4.3, DECK + .06), (1.3, 4.38, DECK + .02), (1.05, 4.25, DECK + .015), (.75, 4.4, DECK + .015)], .011, 5)


def glow(m, tint):
    """A strip of light under the edge of her deck, which paints the water at night."""
    for s in (-1, 1):
        box(m, "led", (s * 1.632 - .006, -4.3, .447), (s * 1.632 + .006, 4.3, .457), 0, tint=tint)
        for y in (-2.9, 2.6):                                                                    # the strip itself only shines: these light the water
            box(m, "neon", (s * 1.6 - .012, y - .3, .335), (s * 1.6 + .012, y + .3, .345), 0, tint=tint)
    box(m, "led", (-1.4, 4.582, .447), (1.4, 4.594, .457), 0, tint=tint)


def tired(m, much):
    """Spilt drinks, footprints, and green in the corners of her carpet."""
    for kind, x, y, w, v, a in (("blot", .2, 2.4, 1.1, 1.3, .8), ("mud", 0, -.8, 1.6, 2.4, .7), ("blot", -.3, -2.9, 1.6, 1., .8), ("oil", -.6, -4., 1.1, .6, .8), ("mud", -.1, 3.9, 1., .7, .9), ("moss", 1.43, -1.5, .16, 5., .8), ("moss", -1.43, 1.9, .16, 4., .8)):
        wear.stain(m, kind, x, y, w, v, a * (.55 + .45 * much), DECK + .0025 + .0003 * len(kind), flat=True)

"""La Medianoche: a step van that used to carry bread and now sells the sandwich of the same name. Its side to the promenade is a night sky with the hatch in it; on
the other the moon holds what everybody comes for.

The hatch, its counter at 1.36 and its flap stand where kit_waterfront.py has them; the cab is at +x. Gas bottles and the generator ride on a step at the back.
"""
import math

import numpy as np

from parts import fittings, household, lamps, rooftop, signs_more, yard_more
from parts.hatches import hatch
from parts.shopfront import Opening
from parts.signs_more import mural
from parts.wear import band, stain
from pictures.signs import drawing
from shop.letters import flat, lay, moved
from shop.order import model
from shop.outline import arc, circle, clip, oblong, rounded
from shop.solids import beam, box, lathe, panel, plate, rod, sweep, tube

from .fights_gear import wheel
from .waterfront import ENDS, solid_words, street, striped

TAIL, BROW, NOSE, HALF = -2.92, 2.3, 3.22, 1.28          # the ends of the body, the foot of its bonnet, half its width
FOOT, WAIST, EAVE, CROWN = .46, 1.06, 2.66, 2.98
NIGHT, DUSK, GLOW, MOON, GOLD, SEA = "#232b55", "#4b2f68", "#b5426b", "#f4e7bd", "#e9b13c", "#1f6c78"
AXLES, WELL = (-1.95, 2.3), .53


@model("cayo_food_truck_01", dirt=.9)
def truck(m, n):
    _roof(m)
    for s in ENDS:
        _flank(m, s)
    _tail(m)
    _nose(m)
    _screen(m)
    _wheels(m)
    _menu_side(m)
    _far_side(m)
    _on_top(m)
    _behind(m)


# the body -----------------------------------------------------------------------------------------------------

def _side(m, s):
    """The frame of one flank: for both, along = how far from the tail, or back from it, as x in the model times -s."""
    return street(m, HALF) if s > 0 else m.along((0, -HALF), (1, -HALF))


def _span(s, a, b):
    """A stretch of the model's x as it lies in the frame of that flank."""
    return (-b, -a) if s > 0 else (a, b)


def _section(x):
    """Half a hoop over the body from one eave to the other, lower where it runs out over the windscreen."""
    drop = .1 * max(0, (x - BROW + .2) / .42) ** 2
    bow = [(HALF, EAVE), *[(HALF - .3 + .3 * math.cos(a), EAVE + .24 * math.sin(a)) for a in np.radians((20, 45, 70, 88))]]
    bow += [(.5, CROWN - .03), (0, CROWN)]
    half = np.array([(y, z - drop * (z > EAVE)) for y, z in bow])
    return np.concatenate([half, (half * (-1, 1))[-2::-1]])


def _roof(m):
    stations = [TAIL, -2.1, -1.2, -.3, .6, 1.5, 2.1, 2.3, 2.52]
    net = np.array([[(x, y, z) for y, z in _section(x)] for x in stations])
    m.both("gloss", net[:, ::-1], thick=.004, tint=MOON, under="#8f8a78")
    for x in stations[1:-2]:
        line = [(x, y, z + .004) for y, z in _section(x)]
        tube(m, "gloss", line, .012, 4, end="none", tint="#ded1a8")
    for s in ENDS:
        sweep(m, "chrome", [(0, -.02), (.018, -.016), (.018, .016), (0, .02)], [(BROW - .004, s * HALF, EAVE - .004), (2.52, s * HALF, EAVE - .004)][::s], tint="silver")          # where there is no wall under it


def _flank(m, s):
    """Sheet steel over the sill, the sill itself cut round the wheels, the seams of the doors, a rubbing strip."""
    a, b = _span(s, TAIL, BROW)
    sky = [(a, WAIST), (b, WAIST), (b, EAVE + .012), (a, EAVE + .012)]
    door = (*_span(s, 1.52, 2.12), 1.62, 2.42)
    door = (door[0], door[2], door[1], door[3])
    gone = [door] + [(-.9, 1.36, 2.5, 2.42)] * (s > 0)
    with _side(m, s):
        for z0, z1, tint in ((WAIST, 1.5, GLOW), (1.5, 1.9, "#7d3868"), (1.9, EAVE + .012, NIGHT)):
            panel(m, "gloss", clip(np.array(sky), np.array([(a - 1, z0), (b + 1, z0), (b + 1, z1), (a - 1, z1)])), gone, tint=tint)
        panel(m, "gloss", np.array(sky), gone, y=.006, flip=True, tint="#8f8a78")
        m.quads("gloss", [[(-s * BROW, .03, WAIST), (-s * BROW, 0, WAIST), (-s * BROW, 0, 1.53), (-s * BROW, .03, 1.53)][::s]], tint=GLOW)          # its front edge, seen past the bonnet
        _sill(m, s, a, b)
        _cab_door(m, s, door)
        for z in (WAIST, WAIST - .1):
            box(m, "chrome", (a + .01, -.014, z - .012), (b - .0, 0, z + .012), bevel=.003, hide="f", tint="silver")
        for x in np.arange(a + .09, b, .3):
            fittings.bolts(m, [(x, 0, EAVE - .07)], r=.006, plain=True)
        hubs = sorted(-s * x for x in AXLES)
        band(m, "splash", hubs[0] + WELL + .03, hubs[1] - WELL - .03, FOOT + .03, .45, .8, y=-.001)
        if s > 0:
            _hidden(m)


def _hidden(m):
    """The inside of this flank, round the hatch, for whoever looks up into the kitchen."""
    for x0, x1, z0, z1 in ((-1.39, 1.38, .5, 1.03), (-1.39, 2.8, 1.03, 1.34), (-1.39, -.95, 1.34, 2.43), (2.55, 2.8, 1.34, 2.43), (-1.39, 2.8, 2.43, 2.66)):
        m.quads("smooth", [[(x0, .06, z0), (x0, .06, z1), (x1, .06, z1), (x1, .06, z0)]], tint="#8f8768")


def _sill(m, s, a, b):
    """The lowest strip with an arch over each wheel and a dark well behind it."""
    hubs = sorted(-s * x for x in AXLES)
    line = [(a, FOOT)][:hubs[0] > a + .01]
    for c in hubs:
        line += _well(m, c, a, b)
    line += [(b, FOOT)][:hubs[1] < b - .01] + [(b, WAIST), (a, WAIST)]
    plate(m, "gloss", line, .03, tint="#1b2145")
    a, b = hubs[0] + WELL + .02, hubs[1] - WELL - .02
    box(m, "iron", (a, .034, FOOT - .1), (b, .1, FOOT + .02), bevel=0, tint="#26242a")


def _well(m, c, a, b):
    """One arch with its gold lip and the dark behind it. Gives back the curve as far as it lies between a and b."""
    low = math.asin((FOOT - .42) / WELL)
    t = np.linspace(math.pi - low, low, 11)
    arch = np.stack([c + WELL * np.cos(t), .42 + WELL * np.sin(t)], -1)
    m.both("iron", [[(p[0], y, p[1]) for p in arch] for y in (.348, .02)], tint="#1d1b1b", under="#1d1b1b")
    back = [(0, k + 2, k + 1) for k in range(10)]
    for way in ENDS:
        fan = [(c, .343 + way * .003, .42)] + [(p[0], .343 + way * .003, p[1]) for p in arch]
        m.put("iron", fan, [q[::-way] for q in back], np.repeat([[0, way, 0.]], 12, 0), tint="#1d1b1b")
    seen = arch[(arch[:, 0] > a - .001) & (arch[:, 0] < b + .001)]
    tube(m, "gloss", [(p[0], 0, p[1]) for p in seen], .022, 6, tint=GOLD)
    return [tuple(p) for p in seen]


def _cab_door(m, s, hole):
    """A sliding door with its window, and a mirror on two arms."""
    x0, z0, x1, z1 = hole
    box_ = [(x0 - .07, x0 - .055), (x1 + .055, x1 + .07)]
    for a, b in box_:
        box(m, "iron", (a, -.005, .62), (b, 0, 2.54), bevel=0, hide="f", tint="#15182f")
    for lo, hi in (((x0 - .012, z0 - .012), (x0 + .014, z1 + .012)), ((x1 - .014, z0 - .012), (x1 + .012, z1 + .012)), ((x0, z0 - .012), (x1, z0 + .014)), ((x0, z1 - .014), (x1, z1 + .012))):
        box(m, "rubber", (lo[0], -.014, lo[1]), (hi[0], .03, hi[1]), bevel=.004)
    c, d = _span(s, 1.4, BROW)
    m.quads("smooth", [[(p[0], .026, p[1]) for p in q] for q in (((c, WAIST + .01), (c, z0), (d, z0), (d, WAIST + .01)), ((c, z1), (c, EAVE), (d, EAVE), (d, z1)), ((c, z0), (c, z1), (x0 - .01, z1), (x0 - .01, z0)), ((x1 + .01, z0), (x1 + .01, z1), (d, z1), (d, z0)))], tint="#5f5a50")
    m.quads("glass", [[(x0, .02, z0), (x1, .02, z0), (x1, .02, z1), (x0, .02, z1)]], tint="#26343a", fade=.45)
    hand = x0 + .06 if s > 0 else x1 - .06
    box(m, "chrome", (hand - .012, -.05, 1.34), (hand + .012, -.035, 1.52), bevel=.004, tint="silver"), box(m, "chrome", (hand - .01, -.04, 1.36), (hand + .01, 0, 1.38), bevel=0, tint="silver"), box(m, "chrome", (hand - .01, -.04, 1.48), (hand + .01, 0, 1.5), bevel=0, tint="silver")
    far = (x0 - .1) if s > 0 else (x1 + .1)
    for z in (1.75, 2.2):
        rod(m, "chrome", (far, 0, z), (far - s * .1, -.3, z + .0), .009, 5, tint="silver")
    box(m, "gloss", (far - s * .1 - .03, -.38, 1.72), (far - s * .1 + .03, -.2, 2.24), bevel=.015, tint="charcoal")


def _tail(m):
    """The back: two doors, lamps, a bumper, the number plate."""
    hoop = [(y, z) for y, z in _section(TAIL)]
    with m.along((TAIL, HALF), (TAIL, -HALF)):
        face = [(HALF - y, z) for y, z in hoop]
        plate(m, "gloss", [(.002, WAIST)] + [(2 * HALF - .002, WAIST)] + face[::-1], .02, tint=NIGHT)
        panel(m, "gloss", [(0, FOOT), (2 * HALF, FOOT), (2 * HALF, WAIST), (0, WAIST)], tint="#1b2145")
        for x in (.3, HALF, 2 * HALF - .3):
            box(m, "iron", (x - .006, -.004, .6), (x + .006, 0, 2.6), bevel=0, hide="f", tint="#12142a")
        for x in (HALF - .5, HALF + .5):
            box(m, "rubber", (x - .3, -.012, 1.72), (x + .3, 0, 2.3), bevel=.004, hide="f"), m.quads("plastic", [[(x - .27, -.0135, 1.75), (x + .27, -.0135, 1.75), (x + .27, -.0135, 2.27), (x - .27, -.0135, 2.27)]], tint="#26343a")
        for x in (.14, 2 * HALF - .14):
            for z, paint in ((1.0, "#b3261e"), (1.13, "#d98a2c"), (2.5, "#b3261e")):
                with m.at(x, 0, z, tip=90):
                    lathe(m, "gloss", [(.05, 0), (.05, .02), (.03, .032), (0, .034)], seg=10, limit=50, tint=paint)
        signs_more.notice(m, "plate_leonida", HALF, .78, .305, rust=.3)
        fittings.hook(m, HALF + .08, 0, 1.5, "eye")
    box(m, "tread", (-3.32, -1.2, .4), (TAIL - .004, 1.2, .45), bevel=.008, tint="silver")
    m.quads("iron", [[(-2.757, 1.19, .35), (-2.757, .7, .35), (-2.757, .7, .475), (-2.757, 1.19, .475)]], tint="#26242a")          # the kitchen hangs a hand lower than the sill
    for y in (-1.0, 0, 1.0):
        beam(m, "iron", (TAIL, y, .36), (-3.3, y, .375), .06, .06, bevel=.004, tint="charcoal")
    for s in ENDS:
        rod(m, "chrome", (-3.3, s * 1.17, .45), (-3.3, s * 1.17, 1.0), .018, 6, tint="silver"), rod(m, "chrome", (-3.3, s * 1.17, .98), (TAIL, s * 1.17, .98), .018, 6, tint="silver")
    rod(m, "chrome", (-3.3, -1.17, .98), (-3.3, .1, .98), .018, 6, tint="silver")


def _nose(m):
    """A short bonnet with round shoulders, a grille like a mouth organ, two eyes and a chrome bumper."""
    rows = []
    for x, half, top in ((BROW + .004, HALF - .002, 1.6), (2.6, HALF - .01, 1.52), (2.95, HALF - .06, 1.44), (3.12, HALF - .14, 1.36), (3.2, HALF - .26, 1.24)):
        r = .24
        ring = [(half, .5), (half, top - r), *[(half - r + r * math.cos(a), top - r + r * math.sin(a)) for a in np.radians((30, 60, 90))], (0, top + .025)]
        rows.append([(x, y, z) for y, z in ring] + [(x, -y, z) for y, z in ring[-2::-1]])
    wells = _open_wheel(np.array(rows))
    m.both("gloss", wells, tint="#2a3160", under="#1d1b1b")
    face = np.array(rows[-1])
    with m.along((3.2, -HALF), (3.2, HALF)):
        plate(m, "gloss", [(HALF + y, z) for y, z in face[::-1][:, 1:]][::1], .02, tint="#2a3160")
        _grille(m)
    for s in ENDS:
        with m.at(3.19, s * .82, 1.02, lean=90):
            lathe(m, "chrome", [(.14, 0), (.145, .03), (.12, .05), (.115, .035)], seg=16, limit=45, tint="silver"), lathe(m, "led", [(.118, .035), (.08, .055), (0, .062)], seg=14, limit=60, tint="#fff1d0")
    sweep(m, "chrome", [(0, -.09), (.03, -.08), (.045, 0), (.03, .08), (0, .09), (-.01, 0)], [(3.06, -1.3, .52), (3.27, -1.2, .52), (3.3, 0, .52), (3.27, 1.2, .52), (3.06, 1.3, .52)], caps="all", tint="silver")
    box(m, "iron", (3.0, -1.1, .4), (3.25, 1.1, .5), bevel=0, tint="charcoal")
    with m.at(2.86, 0, 1.49):
        lathe(m, "chrome", [(.05, 0), (.03, .03), (.03, .05), (0, .07)], seg=8, limit=50, tint="silver")


def _open_wheel(rows):
    """Lifts the lower edge of the bonnet's side over the front wheel, a little in front of its hub."""
    for row in rows:
        gap = WELL ** 2 - (row[0, 0] - AXLES[1]) ** 2
        low = max(.5, .42 + math.sqrt(gap)) if gap > 0 else .5
        row[0, 2] = row[-1, 2] = min(low, row[1, 2] - .02)
    return rows


def _grille(m):
    for k in range(6):
        z = .78 + k * .085
        box(m, "chrome", (HALF - .56, -.03, z), (HALF + .56, -.0, z + .045), bevel=.008, hide="f", tint="silver")
    box(m, "iron", (HALF - .58, -.008, .75), (HALF + .58, 0, 1.31), bevel=0, hide="", tint="#121212")
    signs_more.notice(m, "plate_leonida", HALF, .55, .26, rust=.2)


def _screen(m):
    """Two flat panes that lean back, a steel post between them, and a cab one can look into."""
    low, high = (2.56, 1.53), (2.36, 2.62)
    for s in ENDS:
        q = [(low[0], s * .05, low[1]), (low[0], s * 1.14, low[1]), (high[0], s * 1.14, high[1]), (high[0], s * .05, high[1])]
        m.quads("glass", [q[::-s]], tint="#26343a", fade=.42)
        rod(m, "rubber", (low[0] + .012, s * .5, low[1] + .02), (high[0] + .07, s * .25, low[1] + .55), .008, 4)
        tri = [(BROW, s * HALF, 1.53), (low[0], s * 1.2, 1.53), (high[0], s * 1.2, EAVE), (BROW, s * HALF, EAVE)]
        m.both("gloss", [[tri[0], tri[1]][::-s], [tri[3], tri[2]][::-s]], tint=NIGHT, under=NIGHT)
    for y, w in ((0, .09), (1.17, .08), (-1.17, .08)):
        beam(m, "gloss", (low[0], y, low[1]), (high[0], y, high[1]), w, .05, up=(1, 0, 0), bevel=.006, tint=NIGHT)
    for (x, z), h in ((low, .07), (high, .08)):
        beam(m, "gloss", (x, -1.2, z), (x, 1.2, z), .06, h, bevel=.006, tint=NIGHT)
    box(m, "gloss", (2.4, -1.14, 2.58), (2.68, 1.14, 2.61), bevel=.01, tint=GOLD)
    with m.along((2.515, -HALF), (2.515, HALF)):
        plate(m, "gloss", [(HALF + y, z) for y, z in _section(2.52)] + [(0, 2.6), (2 * HALF, 2.6)], .02, tint=MOON)
        flat(m, "gloss", [(NIGHT, moved(lay("LA MEDIANOCHE", "motel", fit=(1.3, .13), fine=.04), HALF, 2.72))], -.003)
    m.quads("smooth", [[(1.4, 1.25, .8), (1.4, -1.25, .8), (1.4, -1.25, 2.64), (1.4, 1.25, 2.64)][::-1]], tint="#5f5a50")
    m.quads("smooth", [[(x, 1.25 - .1 * k, z) for k, z in ((j, .6), (1 - j, .6), (1 - j, 2.6), (j, 2.6))] for x, j in ((1.398, 0), (TAIL + .0225, 1))], tint="#8f8768")          # both corners of the kitchen beside the hatch
    m.quads("iron", [[(1.4, -1.25, .985), (2.56, -1.25, .985), (2.56, 1.25, .985), (1.4, 1.25, .985)]], tint="#3a3733")
    box(m, "plastic", (2.3, -1.2, 1.3), (2.54, 1.2, 1.5), bevel=.02, hide="b", tint="charcoal")
    with m.at(2.22, -.5, 1.52, lean=-55):
        t = np.linspace(0, math.tau, 15)
        tube(m, "plastic", np.stack([.2 * np.cos(t), .2 * np.sin(t), 0 * t], -1), .014, 5, end="none", tint="black"), rod(m, "plastic", (-.2, 0, 0), (.2, 0, 0), .012, 5, tint="black")
    box(m, "canvas", (1.62, -.75, 1.0), (2.02, -.28, 1.3), bevel=.03, tint="oxblood"), box(m, "canvas", (1.52, -.75, 1.25), (1.64, -.28, 1.95), bevel=.03, tint="oxblood")


def _wheels(m):
    for x in AXLES:
        for s in ENDS:
            with m.at(x, s * 1.13, 0, turn=90):
                wheel(m, 0, 0, .41, s, .41, .22, rim=MOON, hub="#b9b6aa", holes=6)
        rod(m, "iron", (x, -1.1, .4), (x, 1.1, .4), .05, 6, tint="#26242a")
    beam(m, "iron", (TAIL + .05, 0, .42), (3.0, 0, .42), 1.5, .12, bevel=0, tint="#201e1e")


# its paint ----------------------------------------------------------------------------------------------------

def stars(m, spots, y=-.003):
    a = np.arange(8) * math.pi / 4 + math.pi / 8
    star = lambda r: np.stack([np.cos(a), np.sin(a)], -1) * np.where(np.arange(8) % 2, r, r * .34)[:, None]
    flat(m, "gloss", [(MOON, [[star(r) + (x, z)] for x, z, r in spots])], y)


def _palms(m, spots, y):
    """The town's palms black against the sky."""
    for x, z, size in spots:
        layers = [q for p, letters in drawing("palm") if p != "-" for word in letters for q in word]
        flat(m, "gloss", [("#171a33", [[q * size + (x, z)] for q in layers])], y)


def _menu_side(m):
    with _side(m, 1):
        with m.at(.8, 0, 1.36):
            Opening(3.4, 1.06, hatch, deep=1.9, counter=.4, flap=101, tint=GLOW, trim="silver", inside="#e9dcb2", goods=("bottle", "jar"), lamps=3, steel=True, spare=.25,
                    back=("fryer", "stove", "shelf", "fridge"), plain=True).draw(m)
        striped(m, -.93, 2.53, (-1.1, 2.68), (-1.17, 2.62), 15, (GOLD, MOON), drop=.15, sag=0)
        stars(m, [(2.74, 2.2, .07), (2.82, 1.72, .04), (2.68, 1.45, .045), (-1.06, 2.5, .05), (-1.3, 2.52, .035), (-2.2, 2.5, .05)])
        _handwritten(m)
        stain(m, "drip", .5, 1.3, 1.6, .5, .6, y=-.004), stain(m, "drip", 1.9, 1.3, .5, .4, .5, y=-.004)
        flat(m, "gloss", [(MOON, moved(lay("PAN · PUERCO · PECADO", "plain", fit=(2.5, .2), fine=.05), -.17, .78))], -.003)
        signs_more.notice(m, "stick_manana", -1.17, 1.27, .2, hold="stuck", y=-.002)


def _handwritten(m):
    """The menu on a board hung beside the hatch, and the one they always run out of."""
    with m.at(-1.14, -.02, 0):
        signs_more.chalkboard(m, (("NUESTRA | 8", GOLD), ("CUBANA | 9", "chalk"), ("LECHÓN | 9", "chalk"), ("YUCA | 4", "chalk"), ("FLAN | 3", "#e9a08c")), -.1, 1.74, .48, .66, 0)


def _far_side(m):
    """The moon over the palms with a sandwich in its hand, and the name as large as it will go."""
    with _side(m, -1):
        moon = circle(.62, 28, -1.9, 1.98)
        bite = circle(.5, 24, -1.62, 2.14)
        crescent = _crescent((-1.9, 1.96), .62, (-1.58, 2.1), .5)
        flat(m, "gloss", [(MOON, [[crescent]])], -.003)
        flat(m, "gloss", [("#171a33", [[circle(.03, 8, -2.18, 2.1)], [arc(.1, 200, 320, 6, -2.06, 1.86)]])], -.0045)
        _sandwich(m, -1.42, 1.72)
        words_ = lay("La Medianoche", "lobster", fit=(2.35, .6), fine=.02)
        flat(m, "gloss", [("#171a33", moved(words_, .33, 2.345)), (MOON, moved(words_, .31, 2.365))], -.003)
        _palms(m, ((-2.72, WAIST + .01, .5), (.62, WAIST + .01, .46), (1.16, WAIST + .01, .62)), -.003)
        stars(m, [(-2.7, 2.45, .07), (-2.55, 2.1, .04), (-1.25, 2.5, .05), (-.98, 2.05, .04), (1.25, 1.95, .05), (.9, 2.06, .04), (.5, 2.0, .05), (-2.78, 1.8, .045)])
        x = np.linspace(TAIL + .02, 2.28, 50)
        fittings.vent(m, -.25, 0, 1.82, .95, .5, "louvre", "silver")
        box(m, "chrome", (1.28, -.02, 1.2), (1.46, 0, 1.38), bevel=.02, hide="f", tint="silver")
        flat(m, "gloss", [(GOLD, moved(lay("SE ABRE CUANDO SALE", "plain", fit=(2.5, .2), fine=.05), .17, .78))], -.003)
        stain(m, "soot", -.25, 1.6, .9, .6, .5, y=-.005)
        with m.at(-1.25, 0, 0):
            fittings.conduit(m, ((0, 0, .5), (0, 0, 1.3), (.0, 0, 1.32)), boxes=(2,))


def _crescent(c, r, d, q):
    """A crescent: the rim of one circle with another taken out of it."""
    (cx, cz), (dx, dz) = c, d
    far = math.dist(c, d)
    toward = math.atan2(dz - cz, dx - cx)
    a = math.acos((r * r + far * far - q * q) / (2 * r * far))
    b = math.acos((q * q + far * far - r * r) / (2 * q * far))
    outer = np.linspace(toward + a, toward + math.tau - a, 24)
    inner = np.linspace(toward + math.pi + b, toward + math.pi - b, 16)
    return np.concatenate([np.stack([cx + r * np.cos(outer), cz + r * np.sin(outer)], -1), np.stack([dx + q * np.cos(inner), dz + q * np.sin(inner)], -1)[1:-1]])


def _sandwich(m, x, z):
    """Cut in half on the slant: bread, ham, cheese, pickle, bread."""
    bar = lambda z0, z1, w, paint: (paint, [[np.array([(-w, z0), (w, z0), (w - .05, z1), (.05 - w, z1)])]])
    lid = np.array([(-.3, .1), (.3, .1), (.29, .17), (.2, .22), (-.2, .22), (-.29, .17)])
    layers = [("#171a33", [[lid * 1.12 + (0, -.03)]]), ("#d99a45", [[lid]]), bar(.07, .11, .33, "#7fa33c"), bar(.03, .08, .31, "#f2c14b"), bar(-.02, .04, .33, "#d9727c"), bar(-.1, -.01, .3, "#d99a45")]
    with m.at(x, 0, z, lean=14):
        flat(m, "gloss", layers, -.0055)


# what it carries ------------------------------------------------------------------------------------------------

def _on_top(m):
    """The fan over the fryer, a cooler, the name in bulbs, an aerial with a fox's tail."""
    with m.at(-1.2, -.35, CROWN - .03):
        rooftop.stack(m, "mushroom", .36, .17, on="seam")
    with m.at(.85, -.3, CROWN - .02):
        box(m, "gloss", (-.42, -.34, 0), (.42, .34, .2), bevel=.05, tint="white")
        for k in range(5):
            box(m, "iron", (-.3, -.28 + k * .13, .2), (.3, -.24 + k * .13, .204), bevel=0, hide="b", tint="grey")
    with street(m, .98):
        for x in (-1.0, .1, 1.3, 2.3):
            beam(m, "iron", (x, 0, CROWN - .2), (x, 0, CROWN + .36), .025, .025, bevel=0, tint="charcoal"), beam(m, "iron", (x, 0, CROWN + .3), (x, .5, CROWN - .03), .018, .018, bevel=0, tint="charcoal")
        plate(m, "gloss", rounded(3.7, .46, .2, 4, .65, CROWN + .19), .035, y=-.045, tint=NIGHT)
        solid_words(m, "LA MEDIANOCHE", "motel", (2.9, .26), .65, CROWN + .19, MOON, GOLD, .035, -.046, back=False)
        edge = rounded(3.58, .36, .16, 3, .65, CROWN + .19)
        for a, b in zip(edge, np.roll(edge, -1, 0)):
            for t in np.arange(0, 1, .17 / max(.17, math.dist(a, b))):
                x, z = a + (b - a) * t
                with m.at(x, -.046, z, tip=90):
                    lathe(m, "led", [(.014, 0), (.018, .014), (0, .03)], seg=5, limit=100, tint="#ffd68a")
    lamps.string_lights(m, [(-2.6, 2.42, 2.5), (-.8, 2.45, 2.46), (1.0, 2.42, 2.5)], sag=.05, gap=.3, plain=True)
    rod(m, "chrome", (2.1, -1.1, CROWN - .15), (1.9, -1.16, CROWN + .9), .005, 4, tint="silver")


def _behind(m):
    with m.along((TAIL, HALF), (TAIL, -HALF)):
        with m.at(.75, -.02, .45):
            household.gas_bottles(m, n=2, cage=False, plain=True)
    with m.at(-3.1, -.62, .45, turn=90):
        box(m, "gloss", (-.3, -.17, .1), (.3, .17, .44), bevel=.03, tint="#a33227"), box(m, "iron", (-.34, -.18, 0), (.34, .18, .1), bevel=.01, tint="charcoal")
        for z in (.18, .25, .32):
            box(m, "iron", (-.2, .168, z), (.1, .174, z + .035), bevel=0, hide="k", tint="black")
        tube(m, "iron", [(-.32, 0, .1), (-.32, 0, .5), (.32, 0, .5), (.32, 0, .1)], .014, 5, tint="charcoal")
    fittings.cable(m, (-3.1, -.4, .8), (TAIL, .0, 1.3), .15, .012)
    yard_more.oil(m, 2.4, 0, .012, .7)

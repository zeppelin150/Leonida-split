"""The garden on the arcade, the beds along the drive, and who waits there: a shuttle whose driver sleeps, a television crew that has been about to leave for two years."""
import math

import numpy as np

from parts import barroom, cars, furniture, furniture_light, gardens, machines, planting, plants_more, resort, signs_more
from parts.wear import stain
from shop.solids import box, lathe, rod

from .resort_hotel_kit import square_floor
from .resort_hotel_plan import DECK, FLOORS, GREEN, HALF, INNER, MAIN, TRIM, WALK, WING, YELLOW


def garden(m):
    terrace(m), beds(m), drive(m), press(m)
    with m.at(0, 0, WALK):                                              # the porter's corner under the arches
        resort.luggage_cart(m, 4.6, 9.9, 0, 15, cases=("#7a4a2c", "#c9a46a", "#3f6f66"))
        for s in (-1, 1):
            with m.at(s * 3.1, 8.9, 0):
                gardens.potted(m, "areca", "glazed", tint=GREEN, plain=True)
        for x, y, t in ((14., 7.6, 30), (15.4, 9.2, 200), (-14.2, 7.9, 140), (-20.5, 8.6, 20), (21.2, 8.3, 300)):
            furniture_light.chair(m, x, y, 0, t, "#e9dcc0"), furniture_light.chair(m, x + 1.3, y + .2, 0, 180 + t, "#e9dcc0")
            furniture_light.round_table(m, x + .65, y + .1, 0, .36, things=2)


def planter(m, x0, y0, x1, y1, tint=TRIM):
    """A trough of white stone with its earth."""
    box(m, "smooth", (x0, y0, DECK), (x1, y1, DECK + .55), bevel=.03, hide="b", cut=3., tint=tint)
    square_floor(m, "soil", x0 + .12, y0 + .12, x1 - .12, y1 - .12, DECK + .556)


def terrace(m):
    """Palms in troughs, tables under yellow canvas, a piano under a sheet."""
    for s in (-1, 1):
        for k, x in enumerate((12.4, 18.2, 24.1, 29.3)):
            x *= s
            planter(m, x - 1., MAIN + .9, x + 1., MAIN + 1.9)
            with m.at(x, MAIN + 1.4, DECK + .55):
                plants_more.palm(m, 3.3 + .5 * (k % 2), plain=True) if k % 2 else plants_more.royal(m, 3.2, leaves=9, long=1.4, r=.07, plain=True)
                gardens.tuft(m, ("arrow", "geranium")[k % 2], [(d, 0, 0) for d in (-.7, -.4, .4, .7)], .35)
        for k, x in enumerate((9.9, 15.2, 21., 27.)):
            x *= s
            if (s, k) == (-1, 3):
                continue
            furniture.umbrella(m, x, 9.9, DECK, 1.45, 2.5, "round", (YELLOW, "#fbf3df"), up=(s, k) != (1, 2), plain=True)
            furniture_light.round_table(m, x + .03, 9.9, DECK + .01, .45, things=3)
            for a in (40, 160, 275):
                a = math.radians(a + 31 * k)
                furniture_light.chair(m, x + .95 * math.cos(a), 9.9 + .95 * math.sin(a), DECK, math.degrees(a) + 90 + m.rnd(-25, 25), TRIM)
    barroom.piano(m, -27., 9.4, DECK, 200, stool=True)
    with m.at(-27., 9.4, DECK, turn=200):
        dust_sheet(m)
    for _ in range(14):
        x = m.rnd(-30, 30)
        stain(m, m.pick(("moss", "blot", "mud")), x, m.rnd(6.5, 11.), m.rnd(1., 2.6), m.rnd(.6, 1.3), .45, DECK + .004, flat=True)


def dust_sheet(m):
    """A bed sheet over the piano, pulled off its keys by somebody who played last night: up the back, over the lid, down the front, its hem in folds."""
    line = [(.5, .12), (.44, .6), (.36, 1.2), (.3, 1.262), (0., 1.268), (-.06, 1.262), (-.11, 1.2), (-.15, 1.0), (-.18, .84)]
    fold = np.array([1., .6, .15, 0, 0, 0, .15, .6, 1.])
    u = np.linspace(-1, 1, 15)
    wave = .05 * np.sin(u * 13.) + .03 * np.sin(u * 23. + 1)
    net = np.array([[(x * (.86 + .05 * f) + .1, -y - (1 if y > 0 else -1) * abs(w) * f, z + .06 * f * np.sin(4 * x)) for x, w in zip(u, wave)] for (y, z), f in zip(line, fold)])
    m.both("canvas", net, thick=.006, tint="#efe7d3", under="#d9cfb8")


def beds(m):
    """Along the drive: hedges of everything that flowers, four royal palms, two urns with agaves."""
    for s in (-1, 1):
        for a, b in ((8.9, 18.4), (20.8, 30.4)):
            x0, x1 = sorted((s * a, s * b))
            planting.thicket(m, [(x0, WING + .05), (x1, WING + .05), (x1, WING + 2.), (x0, WING + 2.)], "show", .75, back=(0,), dense=.5, standing=.15, rim="stone", plain=True)
        for a, b in ((32.3, 36.9), (40.4, 45.)):
            x0, x1 = sorted((s * a, s * b))
            planting.thicket(m, [(x0, WING + .05), (x1, WING + .05), (x1, WING + 1.5), (x0, WING + 1.5)], "yard", .9, back=(0,), dense=.5, standing=.2, rim="stone", plain=True)
        for k, (x, h) in enumerate(((13.6, 10.4), (25.6, 11.3), (34.6, 9.6), (42.7, 10.1))):
            plants_more.royal(m, h, x=s * x, y=WING + 1.05, turn=77 * k + 20 * s, plain=k > 0, leaves=12, long=2.5)


def drive(m):
    """Under the porch: the hotel's own car, which is older than its driver; and the crew's van."""
    cars.car(m, .9, 15.9, .02, 90, "#f0e3c4", "saloon", .3, roof="#dc8d86", plate="COL 1")
    cars.car(m, 38., 17.2, .0, 82, "#e9e6dc", "van", .5, words="TELE ISLAS", ink="#a3262c")
    for x, y in ((38.3, 17.), (.6, 16.1), (2.2, 15.6)):
        stain(m, "oil", x, y, 1.4, .9, .7, .004, flat=True)


def press(m):
    """A sheet from room 412 with a word on it, a camera on three legs, a dish that looks at the same satellite as all the others."""
    with m.along((HALF, WING), (INNER, WING)):
        mid = (HALF - INNER) / 2
        with m.at(0, -1.2, 0):
            signs_more.banner(m, "PRENSA", 5.4, 2.1, mid, FLOORS[3] + .86, "press  -  do not shoot, we are asleep", ink="#a3262c", edge=None, tint="white", pictures=(), sag=.1, reach=.35, out=.02, plain=True)
    machines.big_dish(m, 28.9, 9.3, DECK, 200, .62)
    camera(m, 24.9, 11., DECK, 25)
    for k in range(3):
        box(m, "plastic", (25.9 + .5 * k, 10.9, DECK), (26.3 + .5 * k, 11.35, DECK + .34 + .12 * (k % 2)), bevel=.02, hide="b", tint="#2c2e30")
    line = [(28.9, 9.3, DECK + .03), (28.3, 7.3, DECK + .03), (27.4, 5.4, DECK + .03), (27.2, 5.02, DECK + .2), (27.2, 4.9, DECK + .7)]
    for a, b in zip(line, line[1:]):
        rod(m, "rubber", a, b, .018, 4, end="none", tint="black")


def camera(m, x, y, z, turn):
    with m.at(x, y, z, turn=turn):
        for a in (30, 150, 270):
            a = math.radians(a)
            rod(m, "iron", (.42 * math.cos(a), .42 * math.sin(a), 0), (.03 * math.cos(a), .03 * math.sin(a), 1.35), .018, 5, tint="black")
        box(m, "plastic", (-.1, -.3, 1.38), (.1, .22, 1.64), bevel=.02, tint="#2c2e30"), box(m, "plastic", (-.05, -.22, 1.64), (.05, .1, 1.72), bevel=.01, tint="#2c2e30")
        with m.at(0, .22, 1.52, tip=-90):
            lathe(m, "plastic", [(.06, 0), (.06, .12), (.085, .14), (.085, .2), (.07, .2)], seg=10, limit=50, tint="#1d1f21"), lathe(m, "glass", [(.07, .19), (0, .195)], seg=10, tint="#31445a")

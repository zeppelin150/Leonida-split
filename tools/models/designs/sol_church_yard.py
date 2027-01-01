"""What stands round the cathedral of the shipwrecked: the side porch, whose roof is the longboat the founders came ashore in, turned over on four posts; the graves of those the sea
gave back, with an anchor for the rest; the cistern and the cracked old bell behind."""
import numpy as np

from parts import fences, fittings, gardens, hulls, lamps, marine_more, masonry, plants_more, signs, wear
from shop.solids import beam, box, lathe, rod

from .lm_churches import cross
from .lm_churches_saul_yard import _box as tomb
from .lm_churches_saul_yard import _stone as headstone
from .sol_church import AISLE, NAVE, TRIM

MID, WOOD = (NAVE + AISLE) / 2, "#d2b58c"                     # the middle of the aisle, and so of the porch
LOST = (("SANTA RITA", "1846"), ("DOS HERMANAS", "1871"), ("ESPERANZA", "1909"), ("EL GALGO", "1935"), ("ROSALIA II", "1962"), ("LADY FERN", "1988"), ("NUEVO DIA", "2004"))
GRAVES = (("UN MARINERO", "1846", "THE SEA KNOWS HIM"), ("MATEO VIDAL", "1811 - 1879", "HE SWAM THE LAST MILE"), ("INES CARDONA", "1840 - 1921", "SHE KEPT THE LAMP"),
          ("TWO BROTHERS", "1909", "FOUND HAND IN HAND"))


def draw(m):
    porch(m)
    graves(m)
    plates(m)
    behind(m)
    board(m)
    names(m)


# the porch -----------------------------------------------------------------------------------------------------------

def porch(m):
    """Seven metres of longboat, keel to the sky, her stern against the church; a ship under full sail hangs in her for luck, as it does in every church of the islands."""
    masonry.flags(m, (MID - 2.3, 13.15, MID + 2.3, 20.2), .05, plain=True)
    with m.at(MID, 16.85, 4.55, lean=180):
        h = hulls.hull(m, "lobster", 6.9, 3.9, paint="#2f6b9c", bottom="#a3392c", stripe="white", sheer="white", trims="#e9e4d4", age=.9, up=.34, aft=.1, stern=.72, stern_low=.5, draught=.62,
                       wall=(.95, .9), deck_tint="#c9b48c", cap=(.13, .05), skeg=.16, rake=.9, band=.12, cols=22)
    low = lambda y: 4.55 - float(h.rail(y)[1])
    for y in (-2.3, 2.1):
        z = low(y) - .06
        for s in (-1, 1):
            x, p = MID + s * 1.5, 16.85 + y
            box(m, "stone", (x - .2, p - .2, -.3), (x + .2, p + .2, .5), bevel=.03, hide="b", tint=TRIM)
            beam(m, "bare", (x, p, .5), (x, p, z - .17), .17, .17, bevel=.02, tint=WOOD, vary=.06)
            beam(m, "bare", (x, p, z - .85), (x - s * .75, p, z - .17), .1, .1, bevel=.01, tint=WOOD)
            fittings.bolts(m, [(x, p - .088, v) for v in (.62, .8)], r=.016, stuff="iron", tint="black", plain=True)
        beam(m, "bare", (MID - 1.95, 16.85 + y, z - .09), (MID + 1.95, 16.85 + y, z - .09), .17, .2, up=(0, 0, 1), bevel=.02, tint=WOOD, vary=.06)
    _votive(m, MID, 16.7, 3.95)
    for s in (-1, 1):                                                                   # benches made of her own thwarts
        with m.at(MID + s * 1.75, 16.8):
            box(m, "bare", (-.19, -1.5, .42), (.19, 1.5, .48), bevel=.01, tint="#d9c19c")
            for y in (-1.2, 1.2):
                box(m, "stone", (-.15, y - .09, 0), (.15, y + .09, .42), bevel=.015, hide="b", tint=TRIM)
    lamps.onion_lantern(m, MID + 1.15, 18.92, 2.95, drop=.16, size=1.1)
    with m.at(MID - 1.85, 19.5), m.at(turn=-15):
        gardens.potted(m, "agave", "clay")
    with m.at(MID + 1.85, 19.55):
        gardens.potted(m, "geranium", "clay")


def _votive(m, x, y, z):
    """A brig as long as an arm, sails and all, turning on two cords."""
    marine_more.dinghy(m, x, y, z - 1.15, 22, .95, .3, "#2f6b9c", "#a3392c", "#b59a72", oars=False)
    with m.at(x, y, z - 1.15, turn=22):
        for k, high in ((-.2, .62), (.16, .7)):
            rod(m, "bare", (0, k, .12), (0, k, high), .007, 5, tint="#7b5a38")
            for z0, z1, w in ((.2, .36, .17), (.38, .52, .13)):
                rod(m, "bare", (-w, k + .012, z1), (w, k + .012, z1), .005, 4, tint="#7b5a38")
                t, s = np.meshgrid(np.linspace(0, 1, 4), np.linspace(-1, 1, 6), indexing="ij")
                m.both("canvas", np.stack([-s * w * (1.06 - .1 * t), k + .015 + .06 * np.sin(np.pi * t) * (1 - .4 * s ** 2), z0 + (z1 - z0) * t], -1), thick=.003, tint="#efe6d0")
        rod(m, "bare", (0, .42, .17), (0, .66, .27), .006, 5, tint="#7b5a38")
        for k in (-.38, .4):
            rod(m, "rope", (0, k, .17), (0, k * .2, 1.15), .004, 4)


# the yard on the other side ---------------------------------------------------------------------------------------------

def graves(m):
    """Inside iron railings: two tombs, two stones, the anchor of the Santa Rita, and a palm that came up by itself."""
    fences.railings(m, [(-AISLE + .15, 13.3), (-AISLE + .15, 23.2), (-9.1, 23.2)], high=1.25, wall=.35, tint="#26332f", tips=None, plain=True, ends=True)
    fences.railings(m, [(-7.7, 23.2), (-5., 23.2)], high=1.25, wall=.35, tint="#26332f", tips=None, plain=True, ends=True)
    for words, x, y, what, turn in zip(GRAVES, (-11.6, -11.5, -9.6, -6.), (20.2, 16.2, 15.4, 16.4), (headstone, tomb, tomb, headstone), (4, -3, 2, -5)):
        with m.at(x, y, .02, turn=turn):
            what(m, words)
    with m.at(-6.5, 20.3):
        box(m, "stone", (-.75, -.5, -.3), (.75, .5, .42), bevel=.04, hide="b", tint=TRIM)
        box(m, "stone", (-.58, -.36, .42), (.58, .36, .62), bevel=.03, hide="b", tint=TRIM)
        with m.at(0, 0, .58, turn=180, tip=8):
            marine_more.anchor(m, size=2.3, stands=True)
        marine_more.chain(m, [(.1, .2, 2.72), (.5, .46, 1.5), (.62, .6, .46), (1.05, .8, .06), (1.5, .5, .06)], .11)
        with m.at(0, .37, .2, turn=180):
            signs.lettered(m, [("LOS QUE SIGUEN EN EL MAR", "roman", "#6b5a2c", 0, 0, 1., .08)], 1.1, .15, tint=TRIM, stuff="stone", thick=.012)
    plants_more.cabbage(m, 6.2, (.5, -.3), 22, x=-10.6, y=18.3, plain=True)
    for x, y in ((-11.7, 21.1), (-9.4, 16.8), (-6.3, 17.6)):
        with m.at(x, y, .02):
            gardens.potted(m, "geranium", plain=True)
    gardens.tuft(m, "grass", [(x, y, .0) for x, y in ((-12.5, 14.), (-12.4, 18.9), (-8., 14.), (-10.6, 21.9), (-5.2, 21.9), (-8.3, 18.6), (-12.3, 22.6), (-9.9, 18.9))], .34)
    gardens.tuft(m, "periwinkle", [(x, y, .0) for x, y in ((-11.1, 21.5), (-7.5, 20.6), (-7.4, 19.5), (-9.3, 14.1))], .27)


def plates(m):
    """Marble plates with the names of ships on the aisles' walls, each with a nail for a wreath."""
    spots = [(1, y) for y in (-17.9, -11.9, .1, 6.1)] + [(-1, y) for y in (-11.9, -5.9, .1)]
    for (s, y), (ship, year) in zip(spots, LOST):
        y = y + .15 if s > 0 else y
        a, b = ((AISLE, y - .5), (AISLE, y + .5)) if s > 0 else ((-AISLE, y + .5), (-AISLE, y - .5))
        with m.along(a, b), m.at(.5, -.022, 2.3):
            signs.lettered(m, [(ship, "roman", "#4a4438", 0, .07, .5, .085), (year, "roman", "#4a4438", 0, -.08, .26, .085)], .62, .4, tint="#e9e7df", stuff="marble", thick=.035)
            fittings.bolts(m, [(x, -.036, z) for x in (-.27, .27) for z in (-.16, .16)], r=.012, stuff="brass", tint="gold", plain=True)
            wear.stain(m, "drip", 0, -.21, .45, .8, .5, -.008)


BOARDS = (("SANTA RITA", "roman", "#20242b", "gold", 3.9, 5.1, 2.5, .6), ("ESPERANZA", "roman", "#2f6b9c", "white", 2.7, 3.1, 3.55, -1.4), ("EL GALGO", "slab", "#a3392c", "cream", 2.5, 6.05, 3.6, 2.2),
          ("DOS HERMANAS", "script", "#e9e4d4", "#27405c", 3.7, 4.7, 4.65, -.5), ("LADY FERN", "roman", "#3b6a52", "butter", 2.9, 3.4, 5.75, 1.1), ("NUEVO DIA", "block", "#d9a640", "#20242b", 2.2, 6.2, 5.7, -3.))


def names(m):
    """The boards from the sterns of the ships themselves, on the tower's side by the porch, hung as each of them came ashore. The Santa Rita's is the lowest, so that it can be touched."""
    with m.along((4.4, 14.6), (4.4, 23.4)):
        for name, font, paint, ink, wide, x, z, lean in BOARDS:
            w, h = wide / 2, .2 + .018 * wide
            shape = [(-w, -.03), (-w + .1, -h * .62), (-w + .34, -h * .7), (-w + .46, -h), (w - .46, -h), (w - .34, -h * .7), (w - .1, -h * .62), (w, -.03), (w, .03), (w - .1, h * .62), (w - .34, h * .7), (w - .46, h), (-w + .46, h), (-w + .34, h * .7), (-w + .1, h * .62), (-w, .03)]
            with m.at(x, -.03, z, lean=lean):
                signs.lettered(m, [(name, font, ink, 0, 0, wide - 1.15, h * 1.25)], shape=shape, tint=paint, rim=ink, thick=.055, age=.3)
                fittings.bolts(m, [(s * (w - .3), -.06, 0) for s in (-1, 1)], r=.028, stuff="iron", tint="#5a4034", plain=True)
                wear.stain(m, "rustrun", w - .3, -.02, .12, h * 1.2, .7, -.066)
            wear.stain(m, "drip", x + m.rnd(-.3, .3), z - h, wide * .7, 1., .55, -.032)


# behind -------------------------------------------------------------------------------------------------------------------

def behind(m):
    """A cistern that takes the rain from the copper, and the bell that cracked on the day of the armistice, on two balks."""
    with m.at(-10.2, -22.1):
        line = [(1.15, 0), (1.15, 1.35), (1.22, 1.4), (1.22, 1.55), (1.1, 1.6), (.9, 1.95), (.4, 2.2), (.3, 2.22)]
        lathe(m, "stone", [(1.25, -.4), (1.25, .18), *line[:1], *line[1:]], seg=20, limit=30, tint="#d9d3c2")
        lathe(m, "dark", [(.33, 2.2), (.33, 2.27), (0, 2.28)], seg=14, limit=40, tint="#8a7357")
        rod(m, "brass", (-.9, -.72, .42), (-1.02, -.84, .42), .025, 6, tint="gold")
        a = np.linspace(0, 2 * np.pi, 21)[:-1]
        wear.wrap(m, "splash", np.stack([1.16 * np.cos(a), 1.16 * np.sin(a)], -1), .18, .7, .6, closed=True)
    for k in (1, 2):                                                                           # up to the back door
        box(m, "stone", (10.14 - .8 - .12 * k, -20.05 - .36 * k, -.3), (10.14 + .8 + .12 * k, -20.2 - .3 * (k - 1), .32 - .15 * k), bevel=.02, hide="bf", tint="#bdb5a2")
    with m.at(8.35, -22.2, turn=24):
        for y in (-.45, .45):
            beam(m, "bare", (-.95, y, .09), (.95, y, .09), .2, .18, up=(0, 0, 1), bevel=.015, tint="#8c7b62")
        shape = [(.84, 0), (.87, .04), (.85, .1), (.8, .14), (.81, .19), (.77, .22), (.62, .5), (.55, .86), (.57, .88), (.57, .93), (.53, .95), (.5, 1.2), (.42, 1.36), (.2, 1.46), (0, 1.5)]
        with m.at(0, 0, .18):
            lathe(m, "iron", shape, seg=24, limit=40, tint="#5c6a52"), lathe(m, "iron", [(.1, 1.44), (.14, 1.6), (.08, 1.72), (0, 1.74)], seg=8, limit=50, tint="#5c6a52")
            _aged(m, shape)
    with m.at(12.2, -23.4, .0, turn=12):
        cross(m, 1.1, .11, .6, .66, "stone", "#c9c5b8", flare=.03)
    gardens.tuft(m, "grass", [(x, y, 0.) for x, y in ((9.3, -23.1), (12.2, -20.7), (11.9, -23.4), (-8., -20.6), (-12.3, -20.8), (-8.3, -23.5))], .36)
    plants_more.palmetto(m, 1.9, 1.2, x=12.25, y=-21.7, plain=True)


def _aged(m, shape):
    """Green where the rain runs down the old bell, brown where hands have been, and the crack, as wide as a thumb at her lip."""
    z, r = np.array(shape)[2:12, 1], np.array(shape)[2:12, 0] + .004
    for k in range(7):
        t = np.radians(15) * (round(24 * k / 7 + m.rnd(-.5, .5)) + np.arange(-2, 3))                      # on the bell's own 24 edges, so that it lies flat
        net = np.stack([r[:, None] * np.cos(t), r[:, None] * np.sin(t), np.repeat(z[:, None], 5, 1)], -1)
        fade = np.clip(.95 - .75 * np.abs(np.linspace(-1, 1, 5))[None] ** 1.5 + m.dice.uniform(-.3, .3, (len(z), 5)), 0, 1)
        fade[[0, -1]] = fade[:, [0, -1]] = 0.
        m.grid("wallpaint", net, uv=np.stack(np.broadcast_arrays(t[None], z[:, None]), -1) * 1.3 + k, tint=m.pick(("#7fae98", "#8ab5a0", "#6f9c88")), fade=fade.ravel())
    line = [(-.95, 0., .04), (-.93, .05, .035), (-.98, .22, .03), (-.9, .36, .026), (-.94, .5, .02), (-.89, .68, .014), (-.9, .84, .003)]
    at = lambda a, h, w: [((np.interp(h, *np.array(shape)[:, ::-1].T) + .012) * np.cos(a * np.pi + s * w), (np.interp(h, *np.array(shape)[:, ::-1].T) + .012) * np.sin(a * np.pi + s * w), h) for s in (-1, 1)]
    m.grid("dark", np.array([at(*p) for p in line]), tint="black")


def board(m):
    """When mass is said, and for whom the candles are; by the corner of the porch, where the path comes up."""
    with m.at(6.1, 24.3 - .9, turn=180 - 14):
        for x in (-.62, .62):
            box(m, "gloss", (x - .045, -.045, -.3), (x + .045, .045, 2.05), bevel=.01, hide="b", tint="#e9e4d4")
            lathe(m, "gloss", [(.06, 0), (.07, .05), (0, .12)], x, 0, 2.05, 8, tint="#e9e4d4")
        lines = [("CATEDRAL DE LOS NAUFRAGOS", "roman", "gold", 0, .36, 1.02, .12), ("OUR LADY OF THE WRECKED", "roman", "cream", 0, .2, .86, .075), ("MASS  SUNDAY 8 AND 11", "block", "cream", 0, -.05, .8, .07),
                 ("ALL WHO FLOAT ARE WELCOME", "script", "butter", 0, -.3, .94, .11)]
        with m.at(0, -.0, 1.42):
            signs.lettered(m, lines, 1.16, 1.06, tint="#1f3a6e", rim="gold", thick=.05, back=True, age=.1, stuff="gloss")

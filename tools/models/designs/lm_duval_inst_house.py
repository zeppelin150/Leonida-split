"""What stands behind the front of the Instituto: the sides of the front block, each with one more arch into the open hall, and the long house with the theatre in
it, five bays of green shutters a side under a clay roof with a lantern on its ridge. The side everybody passes has a picture in tiles of the man who read to
the cigar makers; the other side has the meters.

In the frame of the lot, the street at +y, except flank(), which is drawn in the frame of the front.
"""
import numpy as np

from parts import doors, fittings, gardens, mouldings, plants, rooms, roofs, roofs_more, rooftop, signs_more, stone, windows
from parts.clay import BARREL, COURSE, MORTAR, PITCH, half_tile
from parts.walls import reveals, slab
from parts.wear import band, patches, stain, weathered
from shop import letters as writing
from shop.letters import lay, moved
from shop.outline import upright
from shop.solids import beam, box, floor, panel, sweep, tube

from .lm_duval_bits import follow, sheet, slices, walls
from .lm_duval_inst import BEAD, CHALK, CREAM, DEEP, FACE, FLOOR, HALF, OCHRE, PAVE, RED, SIDE, SPRING, THICK, face, round_pier
from .lm_duval_inst_crown import CROWN, PARAPET
from .lm_duval_inst_loggia import CEIL, SHADE
from .lm_duval_inst_upper import FOOT
from .lm_duval_strand import Ring

HALL, BACK, END, REAR, LOT = 7.5, FACE - SIDE, -8.2, -16., 9.       # half the long house; where the front block, the long house and the lot end; half the lot
EAVE, RISE, ROOF, DADO = 8.5, 2.05, 10.35, .95                      # the long house's walls, its roof, the front block's roof, the ochre foot
LONG = BACK - END
BAYS = tuple(LONG * (k + .5) / 5 for k in range(5))
GREEN, OLD = "#2f5a47", "#fdddb4"
SIDEARCH = .95, 2.                                                  # half the arch in the side, and how far back its middle is


def house(m):
    """Ground, walls, roofs, and what hangs on them."""
    ground(m)
    with m.at(0, FACE, 0, turn=180):
        for s in (1, -1):
            with m.at(mirror=s < 0):
                flank(m)
    motto(m)
    step_up(m)
    sunny(m)
    shady(m)
    mouldings.moulding(m, [(-HALL, BACK), (-HALL, END), (HALL, END), (HALL, BACK)], "shelf", z=EAVE - .26, h=.26, out=.14, stuff="smooth", tint=CHALK, joint=0)
    clay(m)
    flat_roof(m)


def ground(m):
    """Brick in the passage on the sunny side, concrete on the other, and the lot's edge all round."""
    for s, stuff, tint in ((1, "brickfloor", "#c9a58f"), (-1, "concrete", "#b7b0a0")):
        a, b = sorted((s * (HALL - .1), s * LOT))
        floor(m, stuff, [(a, END + .02), (b, END + .02), (b, FACE + .02), (a, FACE + .02)], PAVE, cut=1.1, tint=tint)
        for _ in range(13):
            stain(m, m.pick(("mud", "blot", "oil", "blot")), s * m.rnd(7.9, 8.7), m.rnd(END, 14), m.rnd(.4, 1.2), m.rnd(.4, 1.1), m.rnd(.3, .7), PAVE + .004, flat=True)
        box(m, "concrete", (s * (LOT - .07) - .07, END, PAVE), (s * (LOT - .07) + .07, FACE, PAVE + .07), bevel=.012, cut=1.4, hide="b", tint="#aaa496")
    walls(m, [(-LOT, 15.82), (-LOT, REAR), (LOT, REAR), (LOT, 15.82)], [(-.6, PAVE, "concrete", "#a39d90")], 1.6)


# the front block --------------------------------------------------------------------------------------------------------------

def flank(m):
    """The side of the front block as one looks at it: an arch into the open hall, a window over it, the lines of the front carried round."""
    r, mid = SIDEARCH
    foot, arch = PAVE - .1, Ring(r, SPRING, PAVE - .1, mid, 14)
    u = Tall("open", 2.15, 1.05, "#f0efe8")
    with m.along((HALF, 0), (HALF, SIDE)):
        x0, z0, x1, z1 = u.hole(mid + .55, 6.5)
        face(m, np.concatenate([[(0, foot)], arch.line(0.)[::-1], [(SIDE, foot), (SIDE, FOOT + .1), (0, FOOT + .1)]]), holes=[[(x0, z0), (x1, z0), (x1, z1), (x0, z1)]])
        with m.at(mid + .55, 0, 6.5):
            u.draw(m)
        follow(m, arch.line, "stucco", [(0., THICK), (0., 0.)], CREAM)
        follow(m, lambda by: arch.line(by, jambs=False), "smooth", BEAD, CHALK, feet=True)
        round_pier(m, [(DEEP, THICK), (mid + r, THICK), (mid + r, 0), (SIDE, 0)], False)
        box(m, "marble", (mid - r, -.03, -.3), (mid + r, .03, FLOOR - .003), bevel=.008, hide="bflr", tint="#d8cdb4")
        holes = slices(arch) + [(x0, z0, x1, z1)]
        band(m, "streaks", 0, SIDE, FOOT, 1.4, .34, holes=holes), band(m, "splash", mid + r, SIDE, PAVE, .6, .6, y=-.065), patches(m, "spall", 0, SIDE, 1., 9.6, .1, holes=holes, cut=.5, big=.5)
        with m.at(0, THICK, 0, turn=180):
            back = Ring(r, SPRING, foot, -mid, 14)
            face(m, np.concatenate([[(-DEEP, foot)], back.line(0.)[::-1], [(-.48, foot), (-.48, CEIL + .03), (-DEEP, CEIL + .03)]]), tint=SHADE, cut=1.3)
    box(m, "stucco", (HALF - .36, SIDE - .32, ROOF - .1), (HALF - .06, SIDE + .01, PARAPET + .02), bevel=.01, hide="b", tint=CREAM)
    sheet(m, "gloss", [(HALF - .4, SIDE - .36, PARAPET + .07), (HALF, SIDE - .36, PARAPET + .07), (HALF, SIDE + .05, PARAPET + .07), (HALF - .4, SIDE + .05, PARAPET + .07)], .055, RED)


def motto(m):
    """What is taught here, painted over the side arch by the man who also teaches the guitar; the sun has had thirty summers to read it."""
    with m.along((HALF, BACK), (HALF, FACE)):
        words = [("#a5563f", moved(lay("MÚSICA · BAILE · AJEDREZ", "slab", fit=(4.5, .4), space=.1, fine=.08), SIDE / 2, 4.47))]
        writing.flat(m, "stucco", words, -.004, vary=.06, tone=lambda q: .96 + .1 * np.sin(q[:, 0] * 1.7 + 2.) * np.sin(q[:, 1] * 9.))


def step_up(m):
    """The back of the front block, where it looks over the clay roof."""
    for a, b, z in ((-HALF, -HALL, -.1), (HALL, HALF, -.1), (-HALL, HALL, EAVE - .4)):
        walls(m, [(a, BACK), (b, BACK)], [(z, CROWN, "stucco", OLD)], 1.1)
    with m.along((-HALF, BACK), (HALF, BACK)):
        box(m, "smooth", (-.03, -.05, CROWN - .02), (2 * HALF + .03, .26, CROWN + .08), bevel=.01, cut=1.5, tint=CHALK)
        band(m, "streaks", 0, 2 * HALF, CROWN, 1.3, .6), patches(m, "spall", .2, 2 * HALF, EAVE + .4, CROWN - .2, .3, cut=.5, big=1.)
        for s in (.3, 2 * HALF - .3):
            stain(m, "drip", s, CROWN - .1, .5, 2.4, .7)
        for z, x in ((9.75, 3.6), (9.75, 12.2)):
            fittings.vent(m, x, 0, z, .5, .34, "louvre", "bone")


def flat_roof(m):
    """Felt behind the breast wall, a cooler for the library, a hatch, a puddle that never goes."""
    x, near, far = HALF - .34, BACK + .24, FACE - .22
    roofs.cover(m, "tar", [(-x, near, ROOF), (x, near, ROOF), (x, far, ROOF), (-x, far, ROOF)], "#a39d8f")
    panel(m, "stucco", slab(2 * x, CROWN - ROOF, ROOF) - (x, 0), y=near, flip=True, cut=1.4, tint="#ecceaa")
    with m.at(0, FACE - .25, 0):
        panel(m, "stucco", slab(2.7, .62, ROOF - .08) - (1.35, 0), cut=1.4, tint="#ecceaa")
    with m.at(-4.4, 11.1, ROOF, turn=90):
        rooftop.packaged(m, 1.9, 1.15, 1.)
    with m.at(4.6, 10.6, ROOF, turn=m.rnd(-5, 5)):
        rooftop.condenser(m)
    with m.at(1.6, 11.6, ROOF):
        rooftop.hatch(m, ajar=0)
    with m.at(-1.2, 12.5, ROOF):
        rooftop.puddle(m, 0, 0, 0, 2.2, 1.1), rooftop.vent(m, .5, on="tar")
    with m.at(6.3, 13., ROOF):
        rooftop.mess(m, 1.4, 1., on="tar")


# the long house ---------------------------------------------------------------------------------------------------------------

class Tall:
    """A tall window in a wall's frame: two glazed leaves, and two louvred ones that are open, shut, or one of each (half). 240 to 450 triangles."""

    hole, wide, trim = windows.Window.hole, .12, "#ffedd6"

    def __init__(self, kind, h=2.1, w=1.1, tint=GREEN, room="sheer", pitch=.1):
        self.kind, self.h, self.w, self.tint, self.room, self.pitch = kind, h, w, tint, room, pitch

    def draw(self, m):
        half = self.w / 2
        with m.at(0, .02, 0):
            reveals(m, [(-half, 0, half, self.h)], .14, "stucco", self.trim)
        windows.surround(m, self)
        if self.kind != "shut":
            self.glass(m, half)
        else:
            m.quads("dark", [[(-half, .15, 0), (half, .15, 0), (half, .15, self.h), (-half, .15, self.h)]], tint="#2a2721")
        for s in (-1, 1):
            if self.kind == "open" or (self.kind == "half" and s > 0):
                with m.at(s * (half + .11), -.045, .015, turn=-s * m.pick((2, 4, 7, 24)), mirror=s < 0):
                    self.louvres(m, half)
                    board = [(half, 0, 0), (0, 0, 0), (0, 0, self.h - .03), (half, 0, self.h - .03)]
                    m.quads("gloss", [board], tint=self.tint), m.quads("gloss", [[(x, -.0012, z) for x, _, z in board[::-1]]], tint=(.03, .05, .045))
            else:
                with m.at(s * (half - .004), .05, .015, mirror=s > 0):
                    self.louvres(m, half - .006)
        stain(m, "drip", -half - .05, -.06, .2, .8, .5), stain(m, "drip", half + .05, -.06, .2, m.rnd(.3, .9), .5)

    def glass(self, m, half):
        """Both glazed leaves, shut, and the room behind them."""
        look = dict(bevel=0, hide="f", tint="#e9e4d2")
        for x, wide in ((.025 - half, .05), (0., .09), (half - .025, .05)):
            box(m, "gloss", (x - wide / 2, .05, 0), (x + wide / 2, .09, self.h), **look)
        for z, high in ((.045, .086), (self.h * .36, .03), (self.h * .68, .03), (self.h - .032, .06)):
            box(m, "gloss", (-half, .055, z - high / 2), (half, .088, z + high / 2), **look)
        rooms.pane(m, rooms.cell(m, self.room), -half, 0, half, self.h, (-half, 0, half, self.h), .1, m.rnd(.75, 1.))

    def louvres(self, m, w):
        """One leaf, its left edge at 0."""
        h, look = self.h - .03, dict(bevel=0, hide="f", tint=self.tint, vary=.05)
        for x in (0, w - .05):
            box(m, "gloss", (x, -.032, 0), (x + .05, 0, h), **look)
        rails = ((0, .09), (h * .52, h * .52 + .06), (h - .07, h))
        for lo, hi in rails:
            box(m, "gloss", (.05, -.031, lo), (w - .05, 0, hi), **look)
        for (_, lo), (hi, _) in zip(rails, rails[1:]):
            windows.slats(m, .046, w - .046, lo, hi, self.tint, self.pitch, deep=.03, stop=-.002)


def long_wall(m, holes, gaps=(), clear=LONG):
    """A side of the long house in its own frame: cream over an ochre foot, a line under the upper windows, flat piers between the bays. Beyond clear the lower wall keeps its paint."""
    panel(m, "stucco", slab(LONG, EAVE + .1, -.1), holes, cut=1.9, tint=OLD)
    ends = [0.] + [v for gap in gaps for v in gap] + [LONG]
    for a, b in zip(ends[::2], ends[1::2]):
        box(m, "stucco", (a, -.045, -.05), (b, 0, DADO), bevel=.012, cut=1.9, hide="bf", tint=OCHRE)
    mouldings.moulding(m, [(.03, 0), (LONG - .03, 0)], "string", z=4.9, h=.13, out=.06, stuff="smooth", tint=CHALK, joint=0)
    for k in range(6):
        x = min(max(LONG * k / 5, .24), LONG - .24)
        box(m, "stucco", (x - .22, -.11, DADO), (x + .22, 0, EAVE - .26), bevel=.02, cut=2.1, hide="fbt", tint=OLD), box(m, "stucco", (x - .26, -.15, -.05), (x + .26, 0, DADO + .04), bevel=.015, hide="fb", tint=OCHRE)
        box(m, "smooth", (x - .27, -.16, EAVE - .62), (x + .27, 0, EAVE - .5), bevel=.02, hide="f", tint=CHALK)
    weathering(m, holes, gaps, list(zip(ends[::2], ends[1::2])), clear)


def weathering(m, holes, gaps, feet, clear):
    """Streaks under the eaves and under the line, mud along the foot, and the places where the render has let go."""
    band(m, "splash", 0, LONG, PAVE, .8, .9, y=-.05, holes=[(a, 0, b, DADO) for a, b in gaps])
    band(m, "streaks", 0, LONG, EAVE - .26, 1.2, .36, holes=[h for h in holes if h[3] > 5]), band(m, "streaks", 0, LONG, 4.9, .7, .32, holes=[h for h in holes if h[1] < 5])
    patches(m, "spall", 0, clear, 1.1, 7.9, .24, holes=holes, cut=.6, big=1.), [patches(m, "spall", a, b, .1, .9, .16, y=-.048, cut=.4, low=.5) for a, b in feet]


def side(m, lower, upper, others=(), gaps=(), clear=LONG, coarse=1.):
    """Draws a long wall and what is in it. lower and upper: for each bay open, shut, half or None; others: (x, z, opening) besides; coarse: slats further apart."""
    spots = [(x, z, Tall(kind, h, room=m.pick(("sheer", "office", "dark", "gap", "drapes")), pitch=pitch * coarse)) for row, z, h, pitch in ((lower, 1.25, 2.3, .108), (upper, 5.45, 2.05, .145)) for x, kind in zip(BAYS, row) if kind] + list(others)
    long_wall(m, [u.hole(x, z) for x, z, u in spots], gaps, clear)
    for x, z, u in spots:
        with m.at(x, 0, z):
            u.draw(m)


def sunny(m):
    """The side towards +x: a side door to the theatre, and next to the front block the reader in tiles."""
    from .lm_duval_inst_street import reader
    way_in = doors.Door(1.5, 2.45, "panel", tint=GREEN, double=True, transom=.42, step=False)
    with m.along((HALL, END), (HALL, BACK)):
        side(m, ("open", "shut", None, "half", None), ("shut", "open", "half", "shut", "open"), [(BAYS[2], PAVE, way_in)], [(BAYS[2] - .86, BAYS[2] + .86)], 13.9)
        porch(m, BAYS[2])
        reader(m, BAYS[4], 2.35)
        for x in (LONG / 5 + .42, LONG * 4 / 5 + .42):
            spout(m, x)
        for x, z, w, h in ((3.1, 4.1, 1.3, .9), (6.6, 7.4, .7, 1.), (11., 4.3, 1.1, .7), (13.4, 2.3, .8, 1.4)):
            mend(m, x, z, w, h)
        passage(m)
        box(m, "marble", (BAYS[2] - .95, -.42, -.05), (BAYS[2] + .95, .1, PAVE + .1), bevel=.015, hide="bf", tint="#d8cdb4")


def mend(m, x, z, w, h, tint="#f3d8b6", y=-.007):
    """New render where the old came off, painted from another tin. It lies over the dirt, which was there first."""
    a = np.linspace(0, 2 * np.pi, 15)[:-1]
    r = 1 + m.dice.uniform(-.16, .1, 14)
    edge = np.stack([x + np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6 * w / 2 * r, z + np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6 * h / 2 * r], -1)
    writing.flat(m, "stucco", [(tint, [[edge]])], y)


def passage(m):
    """What stands along the sunny wall: a stone bench under the reader, and everything green that somebody was given and could not take upstairs."""
    stone.bench(m, BAYS[4], -.36, PAVE, 1.7, tint="#cfc8b6")
    for x, out, plant, kind, size in ((BAYS[2] - 1.35, -.3, "geranium", "clay", .34), (BAYS[2] + 1.35, -.3, "geranium", "clay", .34), (LONG / 5 + .95, -.36, "croton", "glazed", .44), (.95, -.5, "areca", "concrete", .46), (LONG * .8 - .55, -.32, "snake", "glazed", .36)):
        with m.at(x, out, PAVE):
            gardens.potted(m, plant, kind, size, plain=True)
    plants.bougainvillea(m, wall=(2.9, 0, .4, 4.6), colour="magenta", plain=True)


def porch(m, x):
    """A little tiled roof over the side door on two iron brackets."""
    with m.at(x, -.001, 3.5, turn=180):
        slope = np.array([(1.15, .72, -.28), (-1.15, .72, -.28), (-1.15, 0, .12), (1.15, 0, .12)])
        tiles(m, slope)
        with roofs.laid(m, slope - (0, 0, .03)) as flat:
            floor(m, "paint", flat, 0, cut=9., flip=True, tint="#d9c9a0")
        beam(m, "gloss", (1.19, .7, -.33), (-1.19, .7, -.33), .03, .13, bevel=.004, tint="#e6d6ab")
        for s in (-1, 1):                                              # the ends bedded in mortar, and a strip of it along the wall
            beam(m, "cement", (s * 1.16, .74, -.275), (s * 1.16, 0, .135), .05, .13, bevel=.006, tint=MORTAR)
            for k, (a, b) in enumerate(((.0, .56), (.48, 1.))):
                p, q = (np.array([s * 1.12, .76 * (1 - t), -.27 + .42 * t + .014 * k]) for t in (a, b))
                half_tile(m, p, q, .11, None, (0, .485, .875), 4, stop=.05)
                bed = np.array([p + (s * .04, 0, 0), p + (s * .108, 0, 0), q + (s * .091, 0, 0), q + (s * .04, 0, 0)]) - (0, 0, .012)
                m.quads("cement", [bed[::s]], tint=MORTAR)
        m.quads("cement", [[(1.18, .1, .13), (-1.18, .1, .13), (-1.18, 0, .25), (1.18, 0, .25)]], tint=MORTAR)
    for s in (-1, 1):
        tube(m, "iron", [(x + s * .98, -.01, 2.75), (x + s * .98, -.3, 2.84), (x + s * .98, -.55, 3.1)], .016, 5, tint="#1b1c1e"), beam(m, "iron", (x + s * .98, -.005, 3.12), (x + s * .98, -.66, 3.12), .03, .03, bevel=0, tint="#1b1c1e")
    fittings.bulkhead(m, x - 1.15, 0, 2.7)


def pictures(m, x):
    """The walled-up window, painted by the film club: a moon over the sea, and when to come."""
    box_ = lambda a, b, c, d: [[np.array([(x + a, b), (x + c, b), (x + c, d), (x + a, d)])]]
    a = np.linspace(0, 2 * np.pi, 21)[:-1]
    moon = [[np.stack([x + .18 + .22 * np.cos(a), 2.42 + .22 * np.sin(a)], -1)]]
    sea = [[np.array([(x - .5, 1.95), (x + .5, 1.95), (x + .5, 2.16), (x + .25, 2.2), (x, 2.15), (x - .25, 2.2), (x - .5, 2.16)])]]
    line = lambda text, font, wide, high, z, fine=.07: moved(lay(text, font, fit=(wide, high), fine=fine), x, z)
    writing.flat(m, "stucco", [("#2f5a68", box_(-.5, 1.3, .5, 3.5)), ("#f0d58a", moon), ("#4f8792", sea), ("#f3e9d0", line("CINE", "slab", .86, .42, 3.1)),
                               ("#f0d58a", line("los jueves", "script", .8, .24, 1.72)), ("#f3e9d0", line("A LAS 8", "block", .56, .15, 1.45))], -.04, vary=.05)


def spout(m, x, tint="#e6dcba"):
    """A downpipe from the gutter, its foot kicked in by something with wheels."""
    path = [(x, -.5, EAVE - .1), (x, -.5, EAVE - .2), (x, -.16, EAVE - .75), (x, -.16, .5), (x + .03, -.17, .3), (x, -.34, .14)]
    tube(m, "steel", path, .045, 7, tint=tint)
    for z in (1.6, 3.6, 5.6, 7.3):
        box(m, "steel", (x - .07, -.2, z - .015), (x + .07, 0, z + .015), bevel=0, hide="f", tint=tint)
    stain(m, "rustrun", x, 1.58, .16, .63, .8)


def shady(m):
    """The side towards -x: meters, pipes, a steel door, and a window that was walled up when the film room moved in."""
    from parts.steel_more import steel_door
    with m.along((-HALL, BACK), (-HALL, END)):
        side(m, ("shut", None, None, "open", "shut"), ("open", "shut", "shut", "half", "shut"), coarse=1.2)
        x = BAYS[2]
        box(m, "stucco", (x - .69, -.03, 1.1), (x + .69, 0, 3.69), bevel=.01, hide="f", tint="#f0e6c6"), box(m, "stucco", (x - .55, -.036, 1.25), (x + .55, 0, 3.55), bevel=0, hide="f", tint="#cfc19a")
        stain(m, "drip", x, 1.1, 1., .8, .6)
        pictures(m, x)
        signs_more.posted(m, 7.6, 1.75, .8, 1., 3)
        steel_door(m, BAYS[1] + .72, .1, .95, 2.08, y=-.05, tint="#6b7568")
        fittings.meter(m, 4.4, -.05, 1.5)
        for k in range(2):
            box(m, "steel", (4.68 + k * .35, -.16, 1.35 + .1 * k), (4.98 + k * .35, -.05, 1.9), bevel=.008, hide="f", tint="#8d958f", vary=.05), stain(m, "rustrun", 4.83 + k * .35, 1.36 + .1 * k, .14, .4, .8)
        fittings.conduit(m, [(4.1, -.05, 1.9), (4.1, -.05, 4.6), (11.6, -.05, 4.6), (11.6, -.05, 6.9)], tint="silver", boxes=(1, 2), straps=1.3)
        rooftop.split(m, 9.6, 4.0, drop=3.75), rooftop.split(m, 16.2, 4.1, tint="bone", drop=3.85)
        for x in (LONG / 5 + .42, LONG * 4 / 5 + .42):
            spout(m, x)


# roofs ------------------------------------------------------------------------------------------------------------------------

def clay(m):
    """Three slopes of clay tile that run into the back of the front block, mended where a mast once stood, and a lantern that lets the heat out."""
    over, k = .41, RISE / HALL
    e, r, f, low, top = HALL + over, END - over, BACK + .02, EAVE + .1 - over * k, EAVE + .1 + RISE
    planes = [np.array(p) for p in ([(e, r, low), (e, f, low), (0, f, top), (0, r + e, top)], [(-e, f, low), (-e, r, low), (0, r + e, top), (0, f, top)], [(-e, r, low), (e, r, low), (0, r + e, top)])]
    for p in planes:
        tiles(m, p)
        with roofs.laid(m, p - (0, 0, .03)) as flat:
            floor(m, "paint", flat, 0, cut=2.2, flip=True, tint="#cdba9d")
        eave(m, p[0], p[1], k, over, len(p) < 4)
    n = [roofs.normal(p) for p in planes]
    for a, b, left, right in (((0, r + e, top), (0, f, top), n[1], n[0]), ((e, r, low), (0, r + e, top), n[2], n[0]), ((-e, r, low), (0, r + e, top), n[1], n[2])):
        ridge(m, np.array(a), np.array(b), left, right)
    for s in (-1, 1):
        beam(m, "seam", (s * e, f - .05, low + .11), (0, f - .05, top + .11), .14, .04, bevel=.004, cut=1.5, tint="silver")
    with m.at(0, 1.6, top + .05, turn=90):
        roofs_more.cupola(m, 1.75, .95, tint="#efe6cb", style=roofs.Style("seam", tint="#8fa59a", trim="#efe6cb", open_=False), shade=GREEN, sink=.75)
    for x, y, w, d, tint in ((4.2, 4.1, 1.1, 1.5, "#a8a79c"), (-3.1, -2.2, 1.2, 1.2, "#8d6a55")):
        with m.at(x, y, top - abs(x) * k + .1, turn=-90 if x > 0 else 90):
            rooftop.patch(m, "metal", d, w, slope=np.degrees(np.arctan(k)), on="seam", tint=tint)
    with m.at(-4.6, 5.2, top - 4.6 * k):
        rooftop.aerial(m, 2., slope=0, on="seam")


def eave(m, a, b, k, over, hipped=False, gap=.97):
    """The board and the gutter along a roof's edge from a to b, left to right from outside, and the rafters' ends. hipped: both ends are corners. 12 triangles a rafter."""
    way = (b - a) / np.linalg.norm(b - a)
    back = np.array([-way[1], way[0], 0])
    beam(m, "gloss", a - (0, 0, .1), b - (0, 0, .1), .028, .19, bevel=0, cut=3., tint="#e9dfc2")
    sweep(m, "seam", [(0, -.1), (.075, -.1), (.105, -.06), (.11, 0), (.1, 0), (.07, -.085), (.0, -.09)], [a - back * .014 - (0, 0, .03), b - back * .014 - (0, 0, .03)], cut=3., limit=25, tint="#b9ab86")
    long = float(np.linalg.norm(b - a))
    for s in np.linspace(.15, long - .15, round(long / gap)):
        p, far = a + way * s - (0, 0, .085), min(over + .1, min(s, long - s) - .07 if hipped else 9)
        if far > .1:
            beam(m, "paint", p + back * .03 + (0, 0, .03 * k), p + back * far + (0, 0, far * k), .05, .09, bevel=0, hide="t", tint="#c2b38a", vary=.05)


def tiles(m, corners):
    """Barrel tile on a roof nobody gets close to: the shared wave with half its corners, and mortar in its ends along the eave. A third of the triangles."""
    line = BARREL[[0, 2, 4, 5, 6]]
    with roofs.laid(m, corners) as flat:
        (x0, low), x1 = flat.min(0), flat[:, 0].max()
        count = round((x1 - x0) / PITCH)
        for k in range(count + 1):
            near = line[(line[:, 0] + k > -1e-6) & (line[:, 0] + k < count + 1e-6)]
            if len(near) > 1:
                _column(m, flat, near, x0 + (k + near[:, 0]) * (x1 - x0) / count, low)


def _column(m, flat, near, xs, low):
    """One cover and the pan beside it, from the eave up to where the slope ends."""
    ends = np.array([upright(flat, v) for v in xs])
    if (ends[:, 1] - ends[:, 0]).max() < .02:
        return
    share = np.linspace(0, 1, max(2, int((flat[:, 1].max() - low) / 4.2) + 2))[:, None]
    y = ends[:, 0] + (ends[:, 1] - ends[:, 0]) * share
    lean = np.radians(near[:, 2])
    n = np.stack([np.sin(lean), 0 * lean, np.cos(lean)], -1)
    uv = np.stack([np.broadcast_to(near[:, 0] * PITCH, y.shape), y - low], -1) + (round(m.rnd(0, 7)) * PITCH, round(m.rnd(0, 5)) * COURSE)
    p = np.stack([np.broadcast_to(xs, y.shape), y, np.broadcast_to(near[:, 1], y.shape)], -1)
    m.grid("claytile", p, np.broadcast_to(n, p.shape), uv, tint=weathered(m, None, .03) * m.rnd(.7, .96) * np.array([1., .93, .88]))
    foot = ends[:, 0] < low + .3
    if foot.sum() > 1:
        head = np.stack([xs, ends[:, 0], near[:, 1]], -1)[foot]
        m.grid("cement", [head * (1, 1, 0) + (0, .004, -.03), head], None, tint="#7d6c58", vary=.03)


def ridge(m, a, b, left, right):
    """Covers up a hip or along the ridge, and the mortar they lie in on both sides."""
    long = float(np.linalg.norm(b - a))
    way, top = (b - a) / long, (left + right) / np.linalg.norm(left + right)
    count = round(long / .62)
    for k in range(count):
        p, q = (a + way * (long * t) + top * high for t, high in (((k - .04) / count, .066), ((k + 1.05) / count, .05)))
        half_tile(m, p, q, .125, None, top, 4, stop=None if k else .06)
    hip, across = b[2] > a[2] + .1, np.cross(way, top) * .124
    if hip:                                                            # one looks up into the lowest tile, which hangs out over the gutters' corner
        foot, across = a + way * .035 + top * .066, across * .97
        m.quads("cement", [[foot + across, foot - across, foot + way * .5 - across, foot + way * .5 + across]], tint=MORTAR)
        a = a + way * .3
    for n in (left, right):
        down = np.cross(n, way) * (1 if np.cross(n, way)[2] < 0 else -1)
        q = [a + n * .1, b + n * .1, b + down * .17 + n * .03, a + down * .17 + n * .03]
        m.quads("cement", [q if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else q[::-1]], tint=MORTAR)

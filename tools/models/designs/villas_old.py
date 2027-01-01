"""The eighth villa of Islas del Sol: the yellow house of a lemon estate. Four heirs have been in court over it since 1987, an aunt still lives in three of its rooms, and a
bougainvillea is taking the rest."""
import math

import numpy as np

from parts import arcades, cloth, furniture, gardens, rooftop, roofs
from parts import tops as shared
from parts.doors import Arch
from parts.modern import bars
from parts.mouldings import blocks
from parts.rooms import cell, pane
from parts.walls import reveals
from parts.wear import stain
from shop.order import model
from shop.solids import beam, box, floor, lathe, rod

from .villas_gardens import climbing, planted, quilt, trees
from .villas_ground import fig, pool_in, pool_lamps, retaining
from .villas_masonry import arcade, barred, garden_wall, gatepost, iron, jar
from .villas_ruin import SAIL, canary, dead_palm, lemons, lemon_tree, lily_pond, old_ladder, old_sail, oven, raw_gap, rocker, scaffold, sheeted, stall, worn_steps
from .villas_shell import EAVE, EDGE, FLOOR, HALF, LOT, SEA, UPPER, Glazed, architrave, block, fan, frames, gather, hipped, lantern, lathe_knob, leaf, ledge, mottled, panelled, style, wall, words
from .villas_things import bins, chair, chimney, gas, meters, table
from .villas_timber import gallery

YELLOW, FRESH, CREAM, BLUE, TILE, RUST, GLASS = "#f0cd7c", "#fbd23c", "#f2e7ce", "#4a7fae", "#d39a78", "#8a4f33", ("#d8402f", "#e9b530", "#2f6fc0", "#3f9a58", "#e07a2c", "#7b4aa0")
OUT, IN, FRONT, REAR, LOGGIA, GALLERY, EAVES, RIM = 8.6, 4.9, 9.6, -2.6, 8.9, -2.2, 6.9, .28          # the wings' sides and ends, and what lies between them


@model("sol_villa_{:02d}", (8,), dirt=.9)
def limonar(m, n):
    """Two wings with arches between them, a mirror image until time got at it: flowers on the one side, a painter who was never paid on the other."""
    retaining(m, "stucco", "#dfbd78", coping="#d9cbaa", age=.6, piers=5.1, pier="#d9b873", weeps=3.4, rust=True)
    fig(m, LOT[0], LOT[1], [(1.2, -3, 4.2, 3.1, .85), (15.5, -3, 3., 2.5, .7)]), fig(m, LOT[3], LOT[0], [(8., -3, 5.2, 3.1, .8)]), fig(m, LOT[2], LOT[3], [(3., -3, 4.4, 3., .85)])
    _wings(m), _middle(m), _upstairs(m), _name(m), _sunroom(m), _roofs(m), _wild(m), _painter(m), _floors(m), _gate(m), _terrace(m), _aunt(m), _works(m)
    mottled(m, "claytile", .45, 1.5)
    gather(m, "spall", pooltiles=("gloss", None), cement=("stone", None), varnish=("dock", None), plastic=("gloss", None), paint=("gloss", None), bare=("dock", None), chips=("stucco", None), block=("stone", None), canvas=("stucco", None))


# the house --------------------------------------------------------------------------------------------------------------

class Shuttered(Glazed):
    """A window whose shutters nobody has opened for years. hangs: that leaf, -1 or 1, has lost a hinge. gone: that one has come down altogether."""

    def __init__(self, w=1.15, h=2., hangs=0, gone=0, sill=True, **rest):
        super().__init__(w, h, **{**dict(shut=BLUE, trim=CREAM, wide=.13), **rest})
        self.hangs, self.gone, self.sill = hangs, gone, sill

    def draw(self, m):
        w, h = self.w / 2, self.h
        reveals(m, [(-w, 0, w, h)], .15, "stucco", self.trim), architrave(m, w, h, self.wide, self.trim)
        m.quads("gloss", [[(-w, .14, 0), (w, .14, 0), (w, .14, h), (-w, .14, h)]], tint="#26231f")
        if self.hangs or self.gone:
            pane(m, cell(m, "home"), -w, 0, w, h, (-w, 0, w, h), .135, .6), frames(m, -w, 0, w, h, .12, BLUE, 2, (1, 3))
        for s in (-1, 1):
            loose = s == self.hangs
            if s != self.gone:
                with m.at(s * w, -.05 if loose else .08, 0, lean=s * 6. * loose, turn=s * 9. * loose, mirror=s > 0):
                    leaf(m, w - .004, h - .01, m.pick((BLUE, "#5b8db5", "#44769f")), .16, back=loose)
        if self.sill:
            box(m, "stone", (-w - .17, -.1, -.08), (w + .17, .0, 0), bevel=.01, hide="f", tint="#d8caa8")
        if self.extra:
            self.extra(m, self)


def rainbow(solid=False, tint=BLUE):
    """What fills an arch: louvred leaves, or for the front door panelled ones, under a half round of coloured glass. The Cuban who built the house had it from home."""
    def draw(m, u):
        w, y = u.w / 2, u.deep - .06
        if solid:
            _sealed(m, y)
        m.quads("gloss", [[(-w, y + .045, 0), (w, y + .045, 0), (w, y + .045, u.spring), (-w, y + .045, u.spring)]], tint="#26231f")
        coloured(m, u, y + .03), fan(m, u, y, CREAM, 5), bars(m, "gloss", [(-w, u.spring - .05, w, u.spring + .05)], y - .05, y + .04, "lr", tint=CREAM)
        for s in (-1, 1):
            if solid:
                panelled(m, *sorted((0, s * w)), u.spring - .05, y, tint, ((.12, .5), (.62, 1.3), (1.42, 1.95)))
            else:
                with m.at(s * w, y + .04, 0, mirror=s > 0):
                    leaf(m, w - .004, u.spring - .05, tint, .21)
        m.quads("stone", [[(-w, 0, .008), (w, 0, .008), (w, u.deep, .008), (-w, u.deep, .008)]], tint="#cbbfa4")
    return draw


def _sealed(m, y):
    """Two old knobs, and over the crack between the leaves a strip of paper with the stamp of the court. 200 triangles."""
    for s in (-.09, .09):
        lathe_knob(m, s, y - .03, 1.02, "#8b7a55")
    bars(m, "gloss", [(-.2, 1.3, .2, 1.43)], y - .038, y - .03, tint="#efe6cf"), bars(m, "gloss", [(-.2, 1.31, .2, 1.335), (-.2, 1.395, .2, 1.42)], y - .041, y - .038, tint="#b5322a")


def coloured(m, u, y, sectors=6):
    """Six wedges of red, yellow, blue, green glass round a white half moon. 30 triangles."""
    w, rise = u.w / 2, u.h - u.spring
    at = lambda r, a: (w * r * math.cos(a), y, u.spring + rise * r * math.sin(a))
    for k in range(sectors):
        a = np.linspace(k, k + 1, 3) * math.pi / sectors
        for lo, hi, paint in ((0., .26, "#f6ecd2"), (.26, .99, GLASS[k % len(GLASS)])):
            q = [[at(lo, p), at(lo, r), at(hi, r), at(hi, p)][::-1] for p, r in zip(a, a[1:])]
            m.quads("gloss", q, tint=paint)


def _round(w, h, wide=.12, **how):
    return Arch(w, h, None, "stucco", CREAM, .22, (wide, .035, "stucco", CREAM), 12, rainbow(**how))


def _wings(m):
    """Two of them, each four windows deep. Behind the shutters there is furniture under sheets."""
    low, door, high, small = dict(w=1.15, h=1.85, extra=barred(.17, RUST)), dict(w=1.15, h=2.35, sill=False), dict(w=1.05, h=1.55), dict(w=.8, h=1.2)
    look = dict(tint=YELLOW, age=.66, spall=True, cut=1.3)
    wall(m, (OUT, FRONT), (IN, FRONT), [(1.85, .95, Shuttered(**low)), (1.85, UPPER, Shuttered(**door, hangs=1))], **look)
    wall(m, (-IN, FRONT), (-OUT, FRONT), [(1.85, .95, Shuttered(**low)), (1.85, UPPER, Shuttered(**door, gone=-1))], **look)
    wall(m, (OUT, REAR), (OUT, FRONT), [(1.7, 1., Shuttered(**low)), (5., 1., Shuttered(**low)), (1.7, 4.5, Shuttered(**high)), (5., 4.5, Shuttered(**high, hangs=-1)), (8.6, 4.5, Shuttered(**high))], **look)
    wall(m, (-OUT, FRONT), (-OUT, REAR), [(2.2, 4.5, Shuttered(**high)), (5.6, 4.5, Shuttered(**high, gone=1)), (9., 4.5, Shuttered(**high)), (2.2, 1., Shuttered(**low)), (5.6, 1.5, Shuttered(**small)),
                                                  (8.9, FLOOR + .012, Glazed(.95, 2.1, leaves=1, panes=(2, 2), kick=1.1, trim=CREAM, sash=BLUE))], **look)
    wall(m, (-OUT, REAR), (-IN, REAR), [(1.85, .95, Glazed(1.15, 1.6, panes=(1, 3), trim=CREAM, sash=BLUE, shut=BLUE, room="home")), (1.85, 4.5, Shuttered(**high))], **look)
    wall(m, (IN, REAR), (OUT, REAR), [(1.85, FLOOR + .012, Glazed(1.3, 2.35, panes=(1, 4), kick=.5, trim=CREAM, sash=BLUE, shut=BLUE, room="home")), (1.85, UPPER, Glazed(1.15, 2.3, panes=(1, 4), kick=.5, trim=CREAM, sash=BLUE, shut=BLUE, room="home"))], **look)
    for a, b in (((IN, FRONT), (IN, 6.5)), ((-IN, 6.5), (-IN, FRONT)), ((IN, -.6), (IN, REAR)), ((-IN, REAR), (-IN, -.6))):
        wall(m, a, b, tint=YELLOW, age=.4)
    for s in (-1, 1):
        ring = block(*sorted((s * IN, s * OUT))[:1], REAR, max(s * IN, s * OUT), FRONT)
        ledge(m, ring, 7.04, .24, .12, CREAM, "stucco")
    _corners(m)
    for x, y, turn in ((6.75, FRONT, 180), (-6.75, FRONT, 180), (6.75, REAR, 0)):
        with m.at(x, y, UPPER, turn=turn):
            _balconet(m, turn == 0)


def _corners(m):
    """Flat piers up the corners of both wings, and a foot of old cream paint all round."""
    for a, b in (((OUT, FRONT), (IN, FRONT)), ((-IN, FRONT), (-OUT, FRONT)), ((-OUT, REAR), (-IN, REAR)), ((IN, REAR), (OUT, REAR)), ((OUT, REAR), (OUT, FRONT)), ((-OUT, FRONT), (-OUT, REAR))):
        long = math.dist(a, b)
        with m.along(a, b):
            bars(m, "stucco", [(0, FLOOR, .3, 7.06), (long - .3, FLOOR, long, 7.06)], -.045, 0, "tb", tint=CREAM)
            doors = [s for s in (1.85,) if a == (IN, REAR)] + [s for s in (8.9,) if a == (-OUT, FRONT)]
            edges = [.3, *(d + s * .85 for d in doors for s in (-1, 1)), long - .3]
            bars(m, "stucco", [(p, FLOOR, q, FLOOR + .5) for p, q in zip(edges[::2], edges[1::2])], -.03, 0, "b", tint="#c9a56a")


def _balconet(m, whole):
    """A slab and a railing before a window, some of its iron gone."""
    box(m, "stone", (-1., -.72, -.14), (1., 0, 0), bevel=.02, hide="f", tint="#d8caa8")
    for s in (-1, 1):
        beam(m, "stone", (s * .7, 0, -.5), (s * .7, -.5, -.16), .14, .12, bevel=0, tint="#d8caa8")
    for a, b in (((-.94, -.0), (-.94, -.66)), ((-.94, -.66), (.94 if whole else .3, -.66)), ((.94, -.66), (.94, 0))):
        iron(m, a, b, 0, .95, RUST, .17)


def _middle(m):
    """Three arches, and in their shade three doors with coloured glass over them."""
    openings = [(.575, 3.075), (3.65, 6.15), (6.725, 9.225)]
    arcade(m, (IN, LOGGIA), (-IN, LOGGIA), openings, UPPER - FLOOR, 1.42, .42, YELLOW, CREAM, foot=.5, foot_tint="#c9a56a", steps=12)
    wall(m, (IN, 6.5), (-IN, 6.5), [(1.825, FLOOR, _round(1.5, 2.6)), (4.9, FLOOR, _round(1.7, 2.8, solid=True, tint="#3c6a8f")), (7.975, FLOOR, _round(1.5, 2.6))], z1=3.4, tint="#f3dca0", age=.4, spall=True)
    floor(m, "stucco", [(-IN, 6.5), (IN, 6.5), (IN, 8.5), (-IN, 8.5)], 3.4, cut=2.5, flip=True, tint="#cfe0dc")
    lantern(m, 0, 7.6, 2.45, 1.5, RUST, hung=.45)
    gaps = [(.37 + 1.86 * k, 1.87 + 1.86 * k) for k in range(5)]
    arcade(m, (-IN, GALLERY), (IN, GALLERY), gaps, UPPER - FLOOR, 1.95, .36, YELLOW, CREAM, foot=.5, foot_tint="#c9a56a", steps=7)
    back = [(1.12 + 1.86 * k, FLOOR, _round(1.15, 2.5, .1)) if k != 3 else (1.12 + 1.86 * k, FLOOR + .012, Glazed(1.15, 2.4, panes=(1, 4), kick=.5, trim=CREAM, sash=BLUE, room="home")) for k in range(5)]
    wall(m, (-IN, -.6), (IN, -.6), back, z1=3.4, tint="#f3dca0", age=.4, spall=True), floor(m, "stucco", [(-IN, GALLERY + .36), (IN, GALLERY + .36), (IN, -.6), (-IN, -.6)], 3.4, cut=2.5, flip=True, tint="#cfe0dc")


def _upstairs(m):
    """The upper gallery, where the aunt has her chair. Two bays of the rail have gone for firewood."""
    door = dict(w=1.1, h=2.3, sill=False)
    wall(m, (IN, 6.5), (-IN, 6.5), [(1.3, UPPER, Shuttered(**door)), (3.7, UPPER, Shuttered(**door)), (6.1, UPPER, Glazed(1.1, 2.3, panes=(1, 4), kick=.5, trim=CREAM, sash=BLUE, shut=BLUE, room="glow")), (8.5, UPPER, Shuttered(**door))],
         z0=UPPER, z1=6.64, tint="#f3dca0", age=.4)
    floor(m, "terracotta", [(-IN, 6.5), (IN, 6.5), (IN, LOGGIA), (-IN, LOGGIA)], UPPER + .012, cut=2.5), floor(m, "gloss", [(-IN, 6.5), (IN, 6.5), (IN, 8.75), (-IN, 8.75)], 6.63, cut=2., flip=True, tint="#a9cdd0")
    at = [.14, 1.72, 3.3, 4.9, 6.5, 8.08, 9.66]
    gallery(m, (IN, 8.78), (-IN, 8.78), UPPER, 6.62, at, "picket", None, CREAM, open_=(1, 4), w=.15, brackets=.45, cell=.17)
    box(m, "stone", (-IN, 8.84, UPPER - .1), (IN, 9., UPPER + .03), bevel=.015, hide="lrk", tint="#d8caa8")
    box(m, "gloss", (-IN, 8.68, 6.62), (IN, 8.88, 6.86), bevel=.01, hide="lr", tint=CREAM)
    with m.along((IN, 8.78), (-IN, 8.78), UPPER):
        beam(m, "dock", (1.72, 0, .93), (3.3, 0, .86), .12, .04, bevel=0), beam(m, "dock", (1.72, 0, .4), (3.3, 0, .52), .03, .14, bevel=0)
        rod(m, "steel", (6.5, 0, .9), (8.08, 0, .9), .024, 6, end="none", tint=RUST), rod(m, "steel", (6.5, 0, .5), (8.08, 0, .44), .024, 6, end="none", tint=RUST)
    canary(m, -.35, 8.25, 5.3, 6.63), rocker(m, -1.3, 7.7, UPPER + .012, 10, CREAM), lantern(m, -1.2, 7.6, 5.75, 1.3, RUST, hung=.4)
    with m.at(-2.6, 8., UPPER + .012):
        jar(m, 0, 0, "geranium", .2, .36, "#b9654a", .9, z=0)


def _name(m):
    """Seven glazed tiles over the arches. The N came down in a storm, and she painted it back."""
    with m.along((IN, LOGGIA), (-IN, LOGGIA)):
        for k, a in enumerate("LIMONAR"):
            x = 4.9 + .56 * (k - 3)
            if a == "N":
                bars(m, "stucco", [(x - .2, 3.15, x + .2, 3.55)], -.006, 0, "b", tint="#a99c84"), words(m, a, x, 3.35, .3, "hand", "#4a4540", -.01)
            else:
                bars(m, "gloss", [(x - .22, 3.13, x + .22, 3.57)], -.03, 0, tint="royal"), bars(m, "gloss", [(x - .185, 3.165, x + .185, 3.535)], -.034, -.03, "", tint="#f8f3e4"), words(m, a, x, 3.35, .28, "slab", "royal", -.038)


def _sunroom(m):
    """Over the arches at the back a long glazed gallery of blue timber, coloured lights in its heads. Here and there a board does for a pane."""
    with m.along((-IN, GALLERY), (IN, GALLERY)):
        box(m, "stucco", (0, -.1, UPPER - .02), (2 * IN, .3, UPPER + .14), bevel=.015, hide="lrf", tint=CREAM), box(m, "gloss", (0, -.05, 6.38), (2 * IN, .2, 6.86), bevel=.01, hide="lrf", tint=BLUE)
        step, z0, z1 = 2 * IN / 7, UPPER + .14, 6.38
        bars(m, "gloss", [(max(0, k * step - .07), z0, min(2 * IN, k * step + .07), z1) for k in range(8)], -.04, .1, "tb", tint=BLUE)
        for k, what in enumerate("gbgglgb"):
            a, b = k * step + .07, k * step + step - .07
            pane(m, cell(m, "home"), a, z0, b, z1, (a, z0, b, z1), .07, .8), frames(m, a, z0, b, z1, .03, m.pick((BLUE, "#5b8db5")), 2, (2, 4), .62, .05)
            tops(m, a, b, z1)
            if what == "l":
                for s, x in ((-1, a), (1, b)):
                    with m.at(x, .03, z0 + .62, mirror=s > 0):
                        leaf(m, (b - a) / 2, 1.4, "#5b8db5")
            if what == "b":
                x = m.rnd(a + .1, b - .5)
                bars(m, "dock", [(x, z0 + 1.1, x + .42, z0 + 1.62)], -.01, .03, tint=m.pick(("#d8c39a", "#b59a6e"))), beam(m, "dock", (a, -.01, z0 + .9), (b, -.01, z0 + 2.), .02, .13, bevel=0)


def tops(m, a, b, z1, high=.34):
    """A row of little coloured panes along the head of a window."""
    xs = np.linspace(a + .05, b - .05, 5)
    for k, (p, q) in enumerate(zip(xs, xs[1:])):
        m.quads("gloss", [[(p, .045, z1 - high - .05), (q, .045, z1 - high - .05), (q, .045, z1 - .05), (p, .045, z1 - .05)]], tint=GLASS[(k * 2 + int(a)) % 6])


def _roofs(m):
    """Three roofs of clay tiles that have gone dark in the wet. Ospreys have had the east chimney since anyone can remember."""
    roof = style("paletile", TILE, CREAM, "#8d6a4c", age=.85)
    between(m, roof, GALLERY, LOGGIA, EAVES, 2.2)
    for s in (-1, 1):
        hipped(m, roof, min(s * IN, s * OUT), REAR, max(s * IN, s * OUT), FRONT, EAVE, 1., .42)
    chimney(m, 2.5, 1.2, 7.8, 10.1, .95, .7, YELLOW, "stucco", CREAM, pots=0), chimney(m, -3.4, 5., 7.8, 9.7, .85, .65, YELLOW, "stucco", CREAM, pots=2)
    with m.at(2.5, 1.2, 10.15):
        nest(m)
    with m.at(-1.2, 1.4, 8.36, lean=13, tip=5):
        rooftop.aerial(m, 1.9, guys=False)


def between(m, roof, y0, y1, z, rise, over=.42, half=8.):
    """A hipped roof whose ends run in under those of the wings. Only what shows is drawn: to where its slopes go down into theirs."""
    mid, k, c = (y0 + y1) / 2, rise / ((y1 - y0) / 2), half - (y1 - y0) / 2
    high = lambda y: z + .015 + k * (min(y - y0, y1 - y))
    for s in (1, -1):
        at = lambda x, y: (x * s, mid + (y - mid) * s, high(y))
        ridge, foot = at(c, mid), at(half - 2.1, y1 - 2.1)
        edge = [at(IN + .1, y1 + over), at(-IN - .1, y1 + over), at(-IN - .1, y1 - .44), at(2.1 - half, y1 - 2.1), at(-c, mid), ridge, foot, at(IN + .1, y1 - .44)]
        shared.slope(m, roof, edge, over)
        roofs.cover(m, roof.finish, [(foot[0], 2 * mid - foot[1], foot[2]), foot, ridge], roof.tint, age=roof.age)
        for y in (foot[1], 2 * mid - foot[1]):
            shared.ridgetiles(m, (foot[0], y, foot[2]), ridge, roof.tint)
    shared.ridgetiles(m, (-c, mid, z + .015 + rise), (c, mid, z + .015 + rise), roof.tint)


def nest(m, r=.62):
    """An osprey's heap of sticks, and the osprey. 330 triangles."""
    lathe(m, "stucco", [(0, -.03), (r * .7, -.03), (r * .86, .22), (r * .4, .26), (0, .18)], seg=9, limit=20, tint="#6a5745")
    for k in range(38):
        a, h = k * 2.4 + m.rnd(-.3, .3), .02 + .3 * (k % 7) / 7
        p, way = np.array([r * .78 * math.cos(a), r * .78 * math.sin(a), h]), np.array([-math.sin(a + m.rnd(-.5, .7)), math.cos(a + m.rnd(-.5, .7)), m.rnd(-.18, .25)])
        rod(m, "dock", p - way * m.rnd(.3, .55), p + way * m.rnd(.3, .6), .017, 3, end="flat", tint=m.pick(("#8f7c66", "#a39380", "#6e5d4b")))
    with m.at(.05, 0, .3, turn=35):
        lathe(m, "stucco", [(0, 0), (.1, .06), (.12, .2), (.08, .32), (.05, .36)], seg=7, limit=70, tint="#f3efe6"), lathe(m, "stucco", [(.05, .35), (.065, .41), (.04, .47), (0, .48)], .0, .02, 0, 6, limit=70, tint="#efe9dc")
        for s in (-1, 1):                                        # its folded wings, a hand thick
            beam(m, "stucco", (s * .085, -.03, .33), (s * .07, -.2, -.02), .05, .15, bevel=.02, tint="#4e3c2e")
        beam(m, "stucco", (0, .06, .42), (0, .13, .39), .025, .03, bevel=0, tint="#2a2420")


def _wild(m):
    """Somebody set a bougainvillea by the corner in 1950. It has had the wing to itself since: up both of its walls, along the eave and over the tiles."""
    shoots = dict(each=20, size=1.4, foot=.1, thick=.22)
    with m.along((OUT, FRONT), (IN, FRONT), FLOOR):
        quilt(m, [(.25, .0, .3), (.3, 1.6, .5), (.35, 3.4, .6), (.5, 5.2, .55), (1., 6.5, .6), (2.3, 6.8, .4), (3.2, 6.7, .2)], share=.72, each=18)
        climbing(m, [(.5, -.06, 0), (.42, -.1, 2.), (.5, -.12, 4.4)], [(.5, -.1, 3.), (1.1, -.5, 3.45), (2., -.72, 3.4)], **shoots)
    with m.along((OUT, REAR), (OUT, FRONT), FLOOR):
        quilt(m, [(11.7, .0, .5), (11.5, 1.6, .8), (11.2, 3.4, 1.05), (10.7, 5.2, 1.1), (9.7, 6.5, .75), (7.8, 6.85, .45), (6.2, 6.8, .2)], deep=.6, share=.7, each=18)
        climbing(m, [(10.6, -.14, 2.6), (9.3, -.16, 3.35), (7.3, -.14, 3.6)], **shoots)
    for a, b, spine in (((OUT, FRONT), (IN, FRONT), [(-.1, -.1, .6), (.6, .9, .75), (1.5, 1.7, .5), (1.8, 2.3, .2)]), ((OUT, REAR), (OUT, FRONT), [(12.3, -.1, .6), (11.3, .8, .8), (9.6, 1., .5), (8., .8, .25)])):
        with m.along(a, b, EAVE + .16), m.at(tip=-61.6):         # on the two slopes over it
            quilt(m, spine, deep=.4, share=.68)


def _painter(m):
    """The first coat of the new paint got as far as the money did."""
    with m.along((-IN, FRONT), (-OUT, FRONT)):
        patch = [(.3, 4.9, 1.13, 7.04), (2.58, 4.35, 3.4, 7.04), (1.13, 6.2, 2.58, 7.04)]
        patch += [(x, z - m.rnd(.1, .55), x + .17, z) for x0, x1, z in ((.3, 1.1, 4.9), (2.58, 3.38, 4.35)) for x in np.arange(x0, x1 - .1, .2)]
        m.quads("stucco", [[(a, -.007, b), (c, -.007, b), (c, -.007, d), (a, -.007, d)] for a, b, c, d in patch], tint=FRESH)
    with m.along((-4.55, 9.75), (-8.95, 9.75), FLOOR):
        scaffold(m, 4.4)
    old_sail(m, -OUT, 5.6, -IN, FRONT, EAVE, 1. / 1.85)


# the ground -------------------------------------------------------------------------------------------------------------

def _floors(m):
    """Clay tiles that have been coming loose since the war, and everything that grows between them."""
    worn_steps(m, 3.1)
    floor(m, "terracotta", [(RIM - HALF, -5.6), (HALF - RIM, -5.6), (HALF - RIM, EDGE - RIM), (RIM - HALF, EDGE - RIM)], FLOOR, cut=2.4, tint="#e8cdb0")
    for x0, y0, x1, y1, much in ((-1.3, 9.2, 1.3, 11.6, .3), (-4.4, -5.5, 4.4, -3.6, .2), (5.4, -11.2, 8.4, -7.6, .22), (-9.2, -6.6, -6.2, -4., .2)):
        with m.at(0, 0, FLOOR):
            gardens.cracks(m, x0, y0, x1, y1, .8, much, plain=True), gardens.litter(m, x0, y0, x1, y1, .35, plain=True)
    old = dict(kerb="#cdbd98", edge=.16, rise=.2, bevel=0)
    planted(m, 1.7, 9.35, 4.75, 11.6, ("twiggy 1 ivy 2", "agave", "grass periwinkle fern"), .5, dense=.8, standing=.15, **old), planted(m, -4.75, 9.35, -1.7, 11.6, ("ivy 2 button 1", "ti", "grass fern"), .5, dense=.8, standing=.2, **old)
    planted(m, 5.05, 10.1, 9.6, 11.6, ("croton 1 hibiscus 2 twiggy 1", "agave banana yucca", "grass periwinkle"), .95, **old), planted(m, -9.6, 10.95, -5.05, 11.6, ("hibiscus 1 twiggy 2", "ti agave", "grass fern"), .8, **old)
    planted(m, 8.64, .3, 9.2, 4.3, ("schefflera 1 glossy 2", "banana banana areca", "fern grass"), .95, "l", None, standing=1.1)
    lemon_tree(m, 3.9, 10.5, FLOOR + .1, 1.05), lemon_tree(m, -3.9, 10.5, FLOOR + .1, .9), dead_palm(m, -5.35, 11.28, 6.3)
    trees(m, ("royal", 5.35, 11.25, 8., 0), ("gumbo", -8.2, -4.75, 5.6, 40, 3.8))
    lemons(m, [(x, y, FLOOR + (.2 if 1.8 < abs(x) < 4.7 else .0)) for x, y in ((3.2, 10.2), (4.3, 11.1), (2.6, 10.6), (1.3, 10.3), (-3.3, 10.1), (-4.3, 10.9), (-1.1, 11.), (3.6, 9.9))])


def _gate(m):
    """Two piers with stone lemons on them. One lemon has rolled into the flowers. The heirs' board, and what she thinks of it."""
    lemon = lambda m: lathe(m, "stone", [(0, 0), (.11, 0), (.06, .05), (.13, .1), (.22, .22), (.235, .34), (.17, .5), (.07, .58), (.06, .65), (0, .67)], seg=10, limit=60, tint="#e9cf72")
    for s in (-1, 1):
        gatepost(m, 1.82 * s, 11.45, 1.5, .46, tint=YELLOW, trim=CREAM, top=lemon if s > 0 else None)
    iron(m, (1.56, 11.3), (1.5, 9.9), FLOOR, 1.25, RUST, .18)
    with m.at(-2.5, 10.8, FLOOR + .22, tip=80, turn=40):
        lemon(m)
    with m.at(-3.35, 11.72, FLOOR - .1, turn=174, lean=-4):
        blocks(m, "dock", [(-.62, .02, -.2), (.54, .02, -.2)], [(-.54, .09, 1.75), (.62, .09, 1.75)], "klrft", "#a08a6c"), box(m, "gloss", (-.9, -.02, .85), (.9, .02, 1.95), bevel=.005, tint="#e9e4d4")
        words(m, "SE VENDE", .0, 1.36, .3, "block", "#33597f", -.024, fit=1.6), words(m, "PREGUNTAR AL JUEZ", 0, 1.03, .115, "plain", "#33597f", -.024, fit=1.6)
        with m.at(-.42, 0, 1.72, lean=8):
            words(m, "NO", 0, 0, .34, "marker", "#c2281f", -.028)
    stall(m, 2.9, 11.62)


def _terrace(m):
    """Lilies moved into the pool the year the pump died, and frogs after them. The sea has had a piece of the balustrade."""
    at, z = np.array([.4, -8.3]), FLOOR - .14
    a, b, c = 4.3, 1.9, .78
    ring = np.array([(a - c, -b), (a - c, -b + c), (a, -b + c), (a, b - c), (a - c, b - c), (a - c, b), (c - a, b), (c - a, b - c), (-a, b - c), (-a, c - b), (c - a, c - b), (c - a, -b)]) + at
    pool_in(m, ring, RIM - HALF, SEA + RIM, HALF - RIM, -5.6, "terracotta", "#e8cdb0", tint="#d5c6a4", band="#3d6a7f", level=.14, wet="#56702f", deep=("#6f8a45", "#3c5526"))
    lily_pond(m, at, a - .7, b - .5, z), pool_lamps(m, [(-2.2, -6.42, 180)]), old_ladder(m, 4.78, -7.9, 90)
    for path in ([(9.78, -11.78), (5.1, -11.78)], [(2.3, -11.78), (-9.78, -11.78)]):
        arcades.balusters(m, path, FLOOR, .84, .46, 2.4, "#dccfae")
    raw_gap(m, 5.1, 2.3, -11.78)
    garden_wall(m, (-9.9, -3.), (-9.9, -11.6), .84, .2, tint=YELLOW, trim="#d5c6a4"), garden_wall(m, (9.9, -11.6), (9.9, -3.), .84, .2, tint=YELLOW, trim="#d5c6a4")
    for x, plant in ((9.78, "agave"), (-9.78, None), (-4.9, "fern")):
        jar(m, x, -11.78, plant, .26, .5, "#c8b98f", .8, z=FLOOR + .86)
    oven(m, -8.6, -10.2, -90), sheeted(m, 7.6, -10.2, 20), sheeted(m, 8.4, -6.2, 95, 1.7, 1.)
    furniture.umbrella(m, -6.2, -11., FLOOR, 1.3, 2.5, "round", ("sky", CREAM), up=False, lean=7, plain=True)
    lemon_tree(m, -7.1, -6.6, FLOOR, .9, True), lemon_tree(m, 6.1, -4.6, FLOOR, .8, True)
    for x, y, t in ((-5.3, -9.3, 100), (-5.5, -7.9, 82)):
        chair(m, x, y, t, BLUE, CREAM if y < -9 else None)


def _aunt(m):
    """Where she lives: a table under the other sail, by the kitchen, a lamp over it, washing on the line, a shower made of a watering can."""
    with m.at(0, 0, 0):
        cloth.tarp(m, ((5.2, -2.7, 2.95), (8.4, -2.7, 2.95), (8.7, -5.1, 2.4), (4.9, -5., 2.5)), .16, SAIL, "plain", 6, 9., second="#7d97b4", stripes="ends")
    for x, y in ((8.72, -5.12), (4.88, -5.02)):
        rod(m, "dock", (x, y, FLOOR), (x, y, 2.55), .035, 6, end="none")
    with m.at(7.2, -3.9, FLOOR, turn=4):
        table(m, 0, 0, 1.3, .8, .74, "dock", z=0), cloth.tablecloth(m, 1.34, .84, .755, .24, "gingham", "red")
        lathe(m, "gloss", [(.05, .76), (.07, .8), (.045, .94), (.06, .98), (0, .97)], .2, .1, 0, 8, limit=60, tint="royal"), box(m, "gloss", (-.45, -.08, .76), (-.17, .06, .95), bevel=.01, tint="#a33f2c")
    lantern(m, 7., -3.9, 2.02, 1.15, RUST, hung=.2), chair(m, 6.9, -4.7, 0, BLUE, "coral"), chair(m, 7.7, -3.1, 178, BLUE)
    cloth.washing(m, (-5.3, -2.9, 2.35), (-5.3, -5.9, 2.3), .14, ("sheet", "shirt", "towel", "dress", "case"), .9)
    rod(m, "dock", (-5.3, -5.95, FLOOR), (-5.3, -5.95, 2.45), .04, 6, end="none")


def _works(m):
    """The side that the heirs never saw: gas, meter, bins, an old cooler in a window, a tank."""
    with m.along((-OUT, FRONT), (-OUT, REAR)):
        words(m, "LIMONES FINOS", 3.9, 3.72, .82, "block", "#bdb389", -.007, fit=6.4)              # when the trees still paid for the house
        meters(m, 7.4, top=5.2), box(m, "steel", (5.2, -.34, 2.75), (5.95, .0, 3.2), bevel=.02, hide="f", tint="#cfc8b4"), stain(m, "rustrun", 5.6, 1.4, .5, 1.05, .9)
        for z in (.95, 1.65, 2.35):
            stain(m, "rustwide", 10.9, z, .6, .6, .6)
    gas(m, -8.84, 2.85, 1, "#c98f3c"), gas(m, -8.84, 3.28, 1, "#b9b6ab"), bins(m, -9.2, 4.6, 90, ("#3f6a4a",), lid="charcoal"), bins(m, -9.25, 5.5, 97, ("#50606a",), lid="charcoal")
    for x in (-2.75, 2.85):
        lantern(m, x, -1.35, 2.5, 1.3, RUST, hung=.4)

"""Tapia Trust, 2014: a box of pale coral stone and a box of glass behind cedar fins, set half a room apart, the door in the gap between them.

The wall of plants was in every magazine the year it opened. The pump for its lowest corner has failed, and the gardener has until Friday.
"""
import math

import numpy as np

from parts import fittings, gardens, modern, plants, props, rooftop, rooms, walls, wear
from shop.solids import beam, box, lathe, panel, rod, sweep, tube

from .banks_back import louvres, service, wheelie
from .banks_blind import cistern, letterboxes, rainchain, waterer
from .banks_crate import monogram
from .banks_glass import Skin, corner, frame, pane, wall
from .banks_roof import deck, plant
from .banks_shell import apron, cladding, downlight, flags, lifts, lobby, name, over, proud, reveal, settee, under
from .banks_street import bollard, dome, front, intercom, planter, sheet, swing

SX0, SX1, SY0, SY1, STOP, SROOF = .6, 9.7, -8.7, 6.7, 16., 15.3            # the stone box
GX0, GX1, GY0, GY1, GTOP, GROOF = -9.7, -1.4, -7., 8.1, 13.2, 12.7         # the glass box
LOW, GAP = 4.3, 5.                                                        # where the glass starts, and how far back the door stands in the gap
STONE, CEDAR, DARK = "#dccfb4", "#c08850", "#4a4038"
CEDARS = (("#f0b583", "#dd9f6d", "#e8ab78"), ("#dcae86", "#d0a582", "#e3b184"), ("#cdb59c", "#bfae9c", "#d6b899"))     # cedar silvers from the top, where the sun gets at it
FLOORS = [(LOW, 4.95, 7.2, 7.2), (7.2, 7.85, 10.1, 10.1), (10.1, 10.75, 12.65, GTOP)]
SKIN = Skin((.74, .88, .86), "#7f958f", "steel", "#d9d5ca", .05, 0., .045, .05, .35)
SLITS = ([(1.9, 5.1, 2.35, 7.7), (3.3, 5.1, 3.75, 7.7), (6.2, 5.1, 6.65, 7.7), (7.4, 5.1, 8.5, 7.7), (11.3, 5.1, 11.75, 7.7), (13.5, 5.1, 13.95, 7.7)]
         + [(1.1, 8.6, 1.55, 11.2), (4.6, 8.6, 5.05, 11.2), (5.3, 8.6, 5.75, 11.2), (8.1, 8.6, 8.55, 11.2), (10.1, 8.6, 11.2, 11.2), (13.1, 8.6, 13.55, 11.2)]
         + [(2.6, 12.1, 3.05, 14.7), (3.3, 12.1, 3.75, 14.7), (6.4, 12.1, 7.5, 14.7), (9.2, 12.1, 9.65, 14.7), (12.1, 12.1, 12.55, 14.7), (14.2, 12.1, 14.65, 14.7)]
         + [(2.2, 1.2, 2.65, 3.8), (3.6, 1.2, 4.05, 3.8), (4.3, 1.2, 4.75, 3.8)])


def green(m):
    """The whole building."""
    apron(m, 10., 9., tint="#d4ccbd")
    _stone(m)
    _glass(m)
    _gap(m)
    _hall(m)
    _ground(m)
    _roofs(m)
    _yard(m)


# the stone box ------------------------------------------------------------------------------------------------

def _clad(m, w, z0, z1, holes=(), ends=(1, 1)):
    cladding(m, w, z0, z1, holes, 1.5, .78, "stone", STONE, .04, .009, .37, .055, "#57503f", (1., 1.), ends)


def _stone(m):
    """Four walls of keystone, slits where the offices need light, the garden hung on the front."""
    with m.along((SX1, SY1), (SX0, SY1)):
        holes = [(7.55, 5.1, 8., 7.7), (7.55, 9.4, 8., 12.)]
        _clad(m, 9.1, .05, STOP, holes)
        slits(m, holes)
        with m.at(.75, -.04, 4.85):
            living_wall(m, 5.9, 9.3)
        name(m, "TAPIA TRUST", .5, 3.7, 4.2, "small", "brass", "#57432f", deep=.04, off=.05, space=.22, halo="neon_white")
        wear.stain(m, "moss", 1.15, 4.8, 1.1, 1.6, .8, -.045)
        wear.stain(m, "drip", 1.0, 4.8, .6, 4.2, .8, -.046)
        wear.stain(m, "drip", 1.45, 4.8, .35, 2.6, .6, -.046)
    with m.along((SX1, SY0), (SX1, SY1)):
        _clad(m, 15.4, .05, STOP, SLITS)
        slits(m, SLITS, crooked=8)
        proud(m, 15.4, .05, STOP, SLITS, 1.5, .78, "stone", STONE, .37)
        wear.band(m, "streaks", .1, 15.3, STOP, 1.4, .4, -.045)
        for x0, z0, x1, _ in SLITS:
            wear.stain(m, "drip", (x0 + x1) / 2 + .05, z0, .35, 1.2, .45, -.045)
    with m.along((SX0, SY0), (SX1, SY0)):
        holes = [(5.2, 5.1, 5.65, 7.7), (7.2, 8.6, 7.65, 11.2), (2.4, 12.1, 2.85, 14.7)]
        _clad(m, 9.1, .05, STOP, holes)
        slits(m, holes)
        proud(m, 9.1, .05, STOP, holes, 1.5, .78, "stone", STONE, .37, keep=((.9, 0, 3.8, 3.), (7.4, 0, 9.1, 5.)))
        wear.band(m, "streaks", .1, 9., STOP, 1.4, .4, -.045)
    with m.along((SX0, SY1), (SX0, GAP)):
        _clad(m, SY1 - GAP, .05, STOP, (), (1, 0))
    with m.along((SX0, GAP), (SX0, SY0)):
        _clad(m, GAP - SY0, GROOF - .1, STOP, (), (0, 1))
    with m.along((SX0, GY0), (SX0, SY0)):
        _clad(m, GY0 - SY0, .05, GROOF - .1, (), (0, 1))
    path = [(SX1, SY0, STOP), (SX1, SY1, STOP), (SX0, SY1, STOP), (SX0, SY0, STOP)]
    sweep(m, "steel", [(-.0, -.06), (.06, -.06), (.06, .04), (-.34, .04), (-.34, SROOF - STOP)], path, closed=True, ring_closed=False, tint=DARK)


def slits(m, holes, crooked=None):
    """Narrow windows deep in the stone, a dark frame round each."""
    for k, (x0, z0, x1, z1) in enumerate(holes):
        reveal(m, (x0, z0, x1, z1), -.04, .34, "stone", STONE)
        modern.bars(m, "steel", [(x0, z0, x1, z0 + .05), (x0, z1 - .05, x1, z1), (x0, z0 + .05, x0 + .04, z1 - .05), (x1 - .04, z0 + .05, x1, z1 - .05)], .24, .3, tint=DARK)
        kind = "halfblind" if k == crooked else m.pick(("blind", "blind", "dark", "office", "shade", "sheer"))
        pane(m, rooms.cell(m, kind), x0, z0, x1, z1, (x0 - .3, z0, x1 + .3, z1), .29, 1., SKIN.glass)


def living_wall(m, w, h):
    """A hanging garden w by h in a wall's frame: a dark felt back in a steel tray, and waves of ferns, ivy, arrowhead and croton rooted in it.
    One corner has dried out. 4 triangles a plant, 21 plants a square metre."""
    m.grid("canvas", [[(x, -.09, z) for x in np.linspace(0, w, 5)] for z in np.linspace(0, h, 7)], tint="#2f3a2a")
    for a, b, c, d in ((-.05, -.05, w + .05, 0), (-.05, h, w + .05, h + .05), (-.05, 0, 0, h), (w, 0, w + .05, h)):
        box(m, "steel", (a, -.17, b), (c, 0, d), 0, 3., "f", tint=DARK)
    n = int(w * h * 21)
    x, z = m.dice.uniform(.08, w - .08, n), m.dice.uniform(.02, h - .12, n)
    wave = np.sin(x * .9 + 1.7 * np.sin(z * .55)) + .8 * np.sin(z * .8 - x * .45 + 1.) + m.dice.normal(0, .16, n)
    dead = ((x - 1.1) / 1.25) ** 2 + ((z - .9) / 1.5) ** 2 < 1 + .25 * np.sin(x * 9)
    kinds = ("glossy", "ivy", "fern", "arrow", "schefflera", "croton", "grass")
    which = np.clip(((wave + 1.8) / 3.6 * len(kinds)).astype(int), 0, len(kinds) - 1)
    for k, kind in enumerate(kinds):
        _rooted(m, kind, x[(which == k) & ~dead], z[(which == k) & ~dead], .95 if kind == "fern" else .62)
    dry = dead & (m.dice.random(n) < .5)
    _rooted(m, "straw", x[dry], z[dry], .5)
    _rooted(m, "wrack", x[dry][::2], z[dry][::2], .42)


def _rooted(m, kind, x, z, long):
    """Plants of one kind growing out of a wall at x, z: up and out at first, then over and down."""
    n = len(x)
    if not n:
        return
    way = np.stack([m.dice.normal(0, .45, n), -m.dice.uniform(.35, .8, n), m.dice.uniform(.2, 1., n) * np.where(kind == "fern", -.3, 1.)], -1)
    face = np.stack([m.dice.normal(0, .3, n), -np.ones(n), m.dice.uniform(.2, .9, n)], -1)
    at = np.stack([x, np.full(n, -.07), z], -1)
    plants.cards(m, kind, at, way, face, long * m.dice.uniform(.75, 1.15, n), droop=m.dice.uniform(.1, .7, n), tone=m.dice.uniform(.72, 1., n), bent=.5, rows=2,
                 centre=at + (0, .5, -.3))


# the glass box ------------------------------------------------------------------------------------------------

def _glass(m):
    """Three floors of glass with a comb of cedar blades before them, each turned a little further than the last."""
    sides = [((GX1, GY1), (GX0, GY1), 7), ((GX0, GY1), (GX0, GY0), 12), ((GX0, GY0), (SX0, GY0), 8), ((GX1, GAP), (GX1, GY1), 2)]
    for k, (a, b, n) in enumerate(sides):
        with m.along(a, b):
            w = math.dist(a, b)
            wall(m, w, n, FLOORS, SKIN, "work", haze=(lambda i, f: .3) if k == 2 else None, askew=(2, 0) if k == 0 else None)
            if k < 2:
                _blades(m, w, k)
            wear.band(m, "streaks", .1, w - .1, GTOP - .02, .5, .4, -.008)
    for x, y in ((GX0, GY1), (GX1, GY1), (GX0, GY0)):
        corner(m, x, y, FLOORS, SKIN, .05)
    box(m, "steel", (GX1 - .05, GAP - .03, LOW), (GX1 + .05, GAP + .06, GTOP), 0, 9., "tb", tint=SKIN.tint)
    under(m, "smooth", GX0, GY0, GX1, GY1, LOW + .004, [(GX0 + .05, 1.6, GX1, GY1 - .05)], tint="#d9d5ca")
    path = [(SX0, GAP, GTOP), (GX1, GAP, GTOP), (GX1, GY1, GTOP), (GX0, GY1, GTOP), (GX0, GY0, GTOP), (SX0, GY0, GTOP)]
    sweep(m, "steel", [(-.0, -.1), (.06, -.1), (.06, .05), (-.25, .05), (-.25, GROOF - GTOP)], path, ring_closed=False, caps=False, tint="#d9d5ca")


def _blades(m, w, k, step=.59):
    """Upright blades .3 deep hung on brackets half a metre before the glass; they turn like a shoal as one walks past."""
    n = round(w / step)
    for z in (LOW - .02, 7.2, 10.1, GTOP + .1):
        box(m, "steel", (-.02, -.36, z - .03), (w + (.35 if k == 0 else 0), -.3, z + .03), 0, 9., tint=DARK)
        for x in np.arange(.3, w, 2.36):
            box(m, "steel", (x - .02, -.3, z - .03), (x + .02, 0, z + .03), 0, 9., "fk" if z < GTOP else "k", tint=DARK)
    for i in range(n + (k == 0)):
        x = (i + .5) * w / n
        with m.at(x, -.33, 0, turn=14 + 58 * (.5 + .5 * math.sin(x * .42 + 1.9 * k))):
            for lo, hi in ((LOW - .2, 7.2), (7.2, 10.1), (10.1, GTOP + .35)):
                beam(m, "dock", (0, 0, lo), (0, 0, hi), .04, .3, (0, 1, 0), 0, 9., tint=m.pick(CEDARS[(lo > 7) + (lo > 10)]), vary=.07)


def _gap(m):
    """Between the boxes: glass from over the door to the roof, and a thin steel blade to walk in under."""
    with m.along((SX0, GAP), (GX1, GAP)):
        wall(m, 2., 2, FLOORS, SKIN, "tower")
    x0, x1, y0, y1, z = GX1 + .02, 5.3, GAP + .02, 9.5, 3.16
    for a, b, c, d in ((x0, y0, SX0 - .05, SY1 + .05), (x0, SY1 + .05, x1, y1)):
        box(m, "steel", (a, b, z), (c, d, z + .11), 0, 2., tint=DARK)
    box(m, "neon_white", (x0 + .1, y1 - .12, z - .012), (x1 - .1, y1 - .08, z + .01), 0, 9., "t")
    for x in (1.9, 4.9):
        rod(m, "steel", (x, y1 - .4, z + .1), (x, SY1 + .04, z + 1.5), .018, 6, tint=DARK)
    for x in (-.4, 1.6, 3.6):
        downlight(m, x, 7.9, z, lit=x == 1.6)


def _hall(m):
    """Cedar, white stone, a ring of light, two chairs nobody sits in, and the turnstile of plants that stops one from going further."""
    look = dict(wall="#e6dfd0", ground=("marble", "#e3ddd0"), back=("ply", "#f0d8b4"))
    lobby(m, GX0 + .05, GX1, 1.6, GY1 - .02, LOW, sides=(0, 0), lit=1, **look)
    lobby(m, GX1, SX0, 1.6, GAP, LOW, sides=(0, 1), **look)
    wide, deep = GX1 - GX0, GY1 - 1.6
    with m.along((GX1, GY1), (GX0, GY1)):
        front(m, wide, LOW, list(np.linspace(0, wide, 6)), None, 3.1, "steel", "#d9d5ca", SKIN.glass, .2, ends=(2, 2))
    with m.along((GX0, GY1), (GX0, 1.6)):
        front(m, deep, LOW, list(np.linspace(0, deep, 5)), None, 3.1, "steel", "#d9d5ca", SKIN.glass, .2, ends=(0, 1))
    with m.along((GX1, GAP), (GX1, GY1)):
        front(m, GY1 - GAP, LOW, [0, 1.55, 3.1], None, 3.1, "steel", "#d9d5ca", SKIN.glass, .2, ends=(0, 0))
    with m.along((SX0, GAP), (GX1, GAP)):
        frame(m, 2., "steel", [(0, 2.9, 1.93, 3.0), (0, .06, .05, 2.9), (1.93, .06, 2.07, LOW), (.97, 3., 1.03, LOW)], .07, tint="#d9d5ca")
        sheet(m, [[(a, 0, 3.), (b, 0, 3.), (b, 0, LOW), (a, 0, LOW)] for a, b in ((0, .97), (1.03, 2.))], SKIN.glass, .2)
        with m.at(1., 0, .06):
            swing(m, 1.88, 2.83, 2, 0, "steel", DARK, "silver", SKIN.glass)
    with m.at(-5.6, 3.4, .055):
        box(m, "marble", (-1.7, -.4, 0), (1.7, .35, 1.04), .01, 1.4, "b", tint="#efeae0")
        box(m, "plastic", (-1.6, .351, .04), (1.6, .37, .07), 0, 9., "k", tint="white")
        box(m, "plastic", (-.5, -.1, 1.06), (.1, -.07, 1.42), .004, 2., tint="charcoal")
        rooms.chair(m, .2, -.95, 180, "plastic", "charcoal")
    lathe(m, "lamp", [(1.25, 0), (1.3, 0), (1.3, .05), (1.25, .05), (1.25, 0)], -5.6, 4.6, 3.2, seg=30, limit=20)
    for a in (0, 120, 240):
        rod(m, "steel", (-5.6 + 1.27 * math.cos(math.radians(a)), 4.6 + 1.27 * math.sin(math.radians(a)), 3.25), (-5.6, 4.6, LOW), .006, 4, end="none", tint="silver")
    with m.along((SX0, 1.6), (GX0, 1.6)):
        with m.at(1.9, -.02, .055):
            lifts(m, 1.3, tint="#bdb8ac")
        with m.at(0, -.03):
            monogram(m, 6.2, 2.55, .5)
            letterboxes(m, 7.5, .8)
    with m.at(-8.2, 6.6, .055):
        gardens.potted(m, "monstera", plain=True)
    for x, turn in ((-3.2, 60), (-2.6, -40)):
        with m.at(x, 6.2 - turn * .01, .055, turn):
            settee(m, 1.0, "#7f8f78")


# street, roofs, yard ------------------------------------------------------------------------------------------

def _ground(m):
    """Paving up to the door, a long trough of grass under the garden, a bench on its edge, bicycles, and the gardener's things."""
    flags(m, GX1 + .02, GAP, 5.3, 8.98, .06, .9, .9, "stone", STONE, .01, 0, .05)
    planter(m, 5.5, SY1 + .1, 9.5, SY1 + 1.1, .05, .45, "concrete", "#cfc8b8", "grass", wall=.12)
    for k in range(4):
        box(m, "dock", (5.5, SY1 + 1.12 + .102 * k, .36), (9.5, SY1 + 1.212 + .102 * k, .44), .008, 1.3, tint=CEDARS[1][k % 3])
    for x in (5.9, 7.5, 9.1):
        box(m, "steel", (x - .03, SY1 + 1.12, .05), (x + .03, SY1 + 1.48, .36), 0, 3., "tb", tint=DARK)
    with m.along((SX1, SY1), (SX0, SY1)):
        dome(m, 8.75, 3.7, -.04, tint=DARK)
    with m.along((SX0, SY1), (SX0, GAP)):
        intercom(m, .9, 1.4, -.04, "chrome", "silver")
    for x in (-8.6, -7.2, -5.8):
        _hoop(m, x, 8.62)
    bicycle(m, -7.05, 8.66, .05, 3, "#c65a34")
    for x in (-3.6, -2.2):
        bollard(m, x, 8.72, high=.8, tint="#6b655c", stuff="steel")
    with m.at(7.9, SY1 + 2.0, .05):
        props.prop(m, "stepladder", 1.1, -.2, 0, 15, light=True)
        props.prop(m, "wateringcan", -.1, .0, 0, 40, light=True)
        for dx, dy, kind in ((-.7, .05, "fern"), (-1.05, -.1, "ivy"), (-.95, .25, "croton")):
            lathe(m, "plastic", [(.09, 0), (.12, .2), (.1, .2), (.1, .17), (0, .17)], dx, dy, seg=9, tint="black")
            plants.cards(m, kind, [(dx, dy, .17)] * 4, [(math.cos(a) * .5, math.sin(a) * .5, 1) for a in (0, 1.6, 3.1, 4.7)], [(math.cos(a), math.sin(a), .4) for a in (0, 1.6, 3.1, 4.7)], .42, droop=.5, both=True)
    rooftop.puddle(m, 8.2, SY1 + 1.75, .052, 1.5, .6)


def _hoop(m, x, y):
    tube(m, "chrome", fittings.bend([(x, y - .3, .05), (x, y - .3, .85), (x, y + .3, .85), (x, y + .3, .05)], .12, 4), .024, 8, "none", tint="silver")


def bicycle(m, x, y, z, turn, tint="red"):
    """A town bicycle locked to a hoop by its frame, somebody else has its front wheel. About 900 triangles."""
    with m.at(x, y, z, turn, lean=4):
        r, hub, head, crank, seat = .33, (-.48, 0, .33), (.38, 0, .86), (-.05, 0, .29), (-.17, 0, .86)
        t = np.linspace(0, 2 * np.pi, 17)
        tube(m, "rubber", [(hub[0] + math.cos(a) * r, 0, hub[2] + math.sin(a) * r) for a in t], .017, 5, "none", tint="black")
        for a in np.linspace(0, np.pi, 7)[:-1]:
            rod(m, "chrome", (hub[0] - math.cos(a) * r, 0, hub[2] - math.sin(a) * r), (hub[0] + math.cos(a) * r, 0, hub[2] + math.sin(a) * r), .002, 3, end="none")
        for a, b, w in ((hub, crank, .01), (hub, seat, .009), (crank, seat, .015), (crank, head, .018), (seat, (.36, 0, .93), .015)):
            rod(m, "gloss", a, b, w, 7, tint=tint)
        rod(m, "gloss", (.35, 0, 1.0), (.52, 0, .36), .015, 7, tint=tint)
        rod(m, "chrome", seat, (-.2, 0, .98), .012, 6)
        box(m, "rubber", (-.33, -.07, .97), (-.07, .07, 1.03), .02, 2., tint="black")
        tube(m, "chrome", [(.28, -.3, 1.08), (.36, -.22, 1.06), (.36, .22, 1.06), (.28, .3, 1.08)], .012, 6)
        with m.at(*crank, tip=90):
            lathe(m, "steel", [(0, -.01), (.09, -.008), (.09, .008), (0, .01)], seg=12, tint="charcoal")
        rod(m, "steel", (-.05, -.06, .29), (.05, -.07, .15), .009, 5, tint="silver")
        rod(m, "steel", (-.05, .06, .29), (-.15, .07, .43), .009, 5, tint="silver")


def _roofs(m):
    """Panels on the stone box; a thin meadow on the glass one, which is doing better than the wall."""
    deck(m, SX0 + .3, SY0 + .3, SX1 - .3, SY1 - .3, SROOF, "cement", "#d8d2c4", puddles=2)
    for y in (4.6, 1.4):
        with m.at(5.2, y, SROOF):
            rooftop.solar(m, 4, 2, tilt=12)
    plant(m, [("packaged", 3.0, -5.4, 0), ("packaged", 6.4, -5.4, 0), ("hatch", 8.3, -2.3, 0), ("vent", 1.6, -2.4, 0), ("stack", 1.7, -7.4, 0, dict(kind="mushroom", h=.6)), ("dish", 8.7, -7.7, 0, dict(r=.45, on="tar"))], SROOF)
    deck(m, GX0 + .2, GY0 + .2, SX0, GY1 - .2, GROOF, "cement", "#d8d2c4", [(-8.6, -5.6, -2.4, 7.), (GX1 - .2, GAP - .1, SX0, GY1 - .2)], puddles=1)
    over(m, "lawn", -8.6, -5.6, -2.4, 7., GROOF + .05, [(-6.9, -.9, -4.1, 1.9)], tint="#a9b07a")
    for a, b, c, d in ((-8.66, -5.66, -8.6, 7.06), (-2.4, -5.66, -2.34, 7.06), (-8.6, -5.66, -2.4, -5.6), (-8.6, 7., -2.4, 7.06)):
        box(m, "steel", (a, b, GROOF), (c, d, GROOF + .1), 0, 3., "b", tint=DARK)
    box(m, "steel", (-6.9, -.9, GROOF), (-4.1, 1.9, GROOF + .35), 0, 2., "tb", tint="silver")
    m.quads("coloured", [[(-6.9, -.9, GROOF + .33), (-4.1, -.9, GROOF + .33), (-4.1, 1.9, GROOF + .33), (-6.9, 1.9, GROOF + .33)]], tint="#8fb0b4")
    for a, b, c, d in ((-6.95, -.95, -4.05, -.85), (-6.95, 1.85, -4.05, 1.95), (-6.95, -.85, -6.85, 1.85), (-4.15, -.85, -4.05, 1.85), (-5.53, -.85, -5.47, 1.85)):
        box(m, "steel", (a, b, GROOF + .3), (c, d, GROOF + .37), 0, 3., "b", tint="silver")
    for x, y, kind in ((-7.8, 5.9, "grass"), (-3.3, 3.2, "grass"), (-7.6, -3.1, "straw"), (-3.5, -3.9, "grass"), (-5.2, 5.1, "straw")):
        gardens.tuft(m, kind, [(x + m.rnd(-.5, .5), y + m.rnd(-.5, .5), GROOF + .05) for _ in range(4)], .5, 3)


def _yard(m):
    """Behind the glass box: a charging post with a bay nobody has used, bins in three colours, the staff door."""
    with m.along((GX0, GY0), (SX0, GY0)):
        panel(m, "stucco", walls.slab(SX0 - GX0, LOW - .04, .05), [(5.6, 1.2, 8.8, 3.2)], cut=1.4, tint="#cfc6b4")
        louvres(m, 5.6, 1.2, 8.8, 3.2, tint="#8a7f70")
        service(m, 4.2, "#6b6257")
        fittings.meter(m, 2.9, 0, 1.5, 4.)
        waterer(m, 9.62)
        wear.band(m, "splash", 0, 10.3, .05, .8, .5)
        wear.stain(m, "soot", 7.2, 4.2, 2.6, .94, .6)
    with m.along((GX0, 1.6), (GX0, GY0)):
        _clad(m, 1.6 - GY0, .05, LOW + .01, (), (0, 0))
        wear.band(m, "splash", 0, 8.6, .05, .8, .5, -.045)
    _charger(m, -8.9, -7.35)
    cistern(m, SX0 - .8, -8.16, r=.58)                                       # the rain off the stone box, for the pump that feeds the wall of plants
    box(m, "steel", (SX0 - .86, -8.25, SROOF - .32), (SX0 + .02, -8.07, SROOF - .2), .01, 2., "", tint=DARK)
    rainchain(m, SX0 - .8, -8.16, 1.35, SROOF - .25)
    for k, paint in enumerate(("#2f6b4a", "#2f5b94", "#b98a2c")):
        wheelie(m, -3.6 + k * .72, -7.5, turn=180 + m.rnd(-6, 6), tint="#4a4d4a", lid=paint, open_=(0, 0, 18)[k])
    with m.along((SX0, SY0), (SX1, SY0)):
        louvres(m, 1.2, .6, 3.4, 2.6, -.15, "#8a7f70")
        fittings.conduit(m, ((8.2, -.04, 4.6), (8.2, -.04, 1.4)), .02, boxes=(1,))
        props.hang(m, "powerbox_wide", 8.2, .9, -.04, light=True)
        wear.band(m, "splash", 0, 9.1, .05, .8, .5, -.045)


def _charger(m, x, y):
    """A post for electric cars, its cable on the ground."""
    with m.at(x, y, .05, turn=180):
        box(m, "steel", (-.16, -.11, 0), (.16, .11, 1.45), .03, 2., "b", tint="white")
        with m.at(0, .11, 0, 180):
            modern.bars(m, "plastic", [(-.12, 1.02, .12, 1.34)], -.006, 0, "", tint="black")
            modern.bars(m, "plastic", [(-.12, .94, .12, .96)], -.008, 0, "", tint="#7dff9a")
            modern.bars(m, "paint", [(-.06, .6, .06, .8)], -.004, 0, "", tint="#3f8a5a")
        tube(m, "rubber", [(.16, 0, .95), (.3, .12, .6), (.34, .3, .03), (.1, .62, .02), (-.35, .5, .02), (-.3, .2, .02), (.1, .3, .03), (.5, .5, .02)], .014, 6, tint="black")

"""Lamps of the rows. After dark the walkthrough lights the street with what glows in a model, so every shop that trades has at least one, where its people would want
it: under the arcade before the door, over the sign, by the back door. Each costs a hundred triangles at most, since the rows stand in the town by the dozen.

All are made for a look's lists of things: a function of m and the house, in the frame of the wall they hang on or before (x along, z up, outside is -y).
"""
import math

import numpy as np

from shop.solids import beam, box, lathe, rod

from .rows_house import CEILING

WARM, PALE = "#ffd08a", "#fff0cf"          # a bulb behind old glass, and a new one


def _shade(m, tint, r, glow):
    """A dish of enamelled tin with its bulb, opening downwards from the origin. 120 triangles."""
    rim, neck = (r, -r * .62), (r * .26, -r * .1)
    lathe(m, "gloss", [rim, neck, (r * .2, r * .16), (0, r * .2)], seg=13, limit=50, tint=tint)
    lathe(m, "gloss", [(0, -r * .12), rim], seg=13, tint="white")
    lathe(m, "lamp", [(0, -r * .72), (r * .3, -r * .5), (r * .2, -r * .22)], seg=7, limit=70, tint=glow)


def hung(*xs, out=1.15, drop=.5, tint="bottle", r=.17, glow=PALE, z=CEILING):
    """Tin shades on cords from what covers the walk. 130 triangles each."""
    def draw(m, h=None):
        for x in xs:
            low = z - drop + m.rnd(-.03, .03)
            rod(m, "iron", (x, -out, low), (x, -out, z + .02), .006, 3, end="none", tint="black")
            with m.at(x, -out, low):
                _shade(m, tint, r, glow)
    return draw


def bare(*xs, out=1.1, drop=.35, z=CEILING, glow=WARM):
    """Bulbs on a wire, nothing round them. 45 triangles each."""
    def draw(m, h=None):
        for x in xs:
            low = z - drop + m.rnd(-.06, .06)
            rod(m, "iron", (x, -out, low), (x, -out, z + .02), .006, 3, end="none", tint="black")
            lathe(m, "lamp", [(0, -.115), (.036, -.085), (.036, -.06), (.016, -.03)], x, -out, low, 7, limit=70, tint=glow)
            lathe(m, "iron", [(.02, -.035), (.02, .01), (0, .012)], x, -out, low, 6, tint="black")
    return draw


def lantern(*xs, z=2.35, size=1., tint="black", glow=WARM):
    """A lantern of four panes on an iron arm beside a door. 90 triangles each."""
    def draw(m, h=None):
        for x in xs:
            with m.at(x, -.24 * size, z, size=size):
                ring = lambda r, v: [(-r, -r, v), (r, -r, v), (r, r, v), (-r, r, v)]
                low, high, tip = ring(.055, 0), ring(.09, .26), ring(.012, .38)
                roof = ring(.115, .26)
                sides = lambda a, b: [(a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]) for k in range(4)]
                m.quads("lamp", sides(low, high), tint=glow)
                m.quads("iron", sides(roof, tip) + [roof[::-1]], tint=tint), box(m, "iron", (-.067, -.067, -.014), (.067, .067, .002), bevel=0, tint=tint)
                for a, b in zip(low, high):
                    beam(m, "iron", a, b, .016, .016, bevel=0, end="none", tint=tint)
                beam(m, "iron", (0, 0, .37), (0, 0, .47), .016, .016, bevel=0, tint=tint)
                beam(m, "iron", (0, 0, .46), (0, .24, .46), .018, .018, bevel=0, tint=tint), beam(m, "iron", (0, .04, .46), (0, .236, .28), .014, .014, bevel=0, tint=tint)
                beam(m, "iron", (0, .234, .22), (0, .234, .52), .05, .012, up=(0, -1, 0), bevel=0, tint=tint)
    return draw


def globe(*xs, z=2.5, r=.13, out=.3, tint="gold", glow=PALE):
    """Balls of milk glass on brass arms. 190 triangles each."""
    turn = np.linspace(-math.pi / 2, math.pi * .42, 8)
    def draw(m, h=None):
        for x in xs:
            lathe(m, "lamp", [(max(0., r * math.cos(a)), r * math.sin(a)) for a in turn], x, -out, z, 13, limit=90, tint=glow)
            lathe(m, "brass", [(r * .3, r * .86), (r * .44, r * .86), (r * .3, r * 1.15), (0, r * 1.2)], x, -out, z, 7, limit=40, tint=tint)
            rod(m, "brass", (x, -out, z + r * 1.1), (x, 0, z + r * 1.5), .012, 5, end="none", tint=tint)
            box(m, "brass", (x - .04, -.02, z + r * 1.5 - .07), (x + .04, 0, z + r * 1.5 + .07), bevel=0, hide="f", tint=tint)
    return draw


def bulkhead(*xs, z=2.5, r=.11, tint="grey", glow=WARM):
    """Round glass in an iron ring, screwed to the wall of a yard. 60 triangles each."""
    def draw(m, h=None):
        for x in xs:
            with m.at(x, 0, z, tip=90):
                lathe(m, "iron", [(r, 0), (r, .035), (r * .8, .045)], seg=9, limit=40, tint=tint)
                lathe(m, "lamp", [(r * .8, .04), (r * .55, .09), (0, .105)], seg=9, limit=80, tint=glow)
            box(m, "iron", (x - .008, -.118, z - r), (x + .008, -.108, z + r), bevel=0, hide="f", tint=tint)
    return draw


def warning(*spots, r=.07, glow="#ff4a30"):
    """Red lamps that hang on what stands in the way, each at x, y, z. 50 triangles each."""
    def draw(m, h=None):
        for x, y, z in spots:
            lathe(m, "led", [(0, -.01), (r * .9, .0), (r, .07), (r * .6, .135)], x, y, z, 7, limit=70, tint=glow)          # they glow and light nothing else
            lathe(m, "iron", [(r * .5, .128), (r * 1.1, .13), (r * .5, .17), (0, .18)], x, y, z, 7, limit=40, tint="black")
    return draw


def batten(x, long=1.2, out=1.1, z=CEILING, turn=0., tilt=0., glow="#eaf6ff"):
    """A tube on a sheet of tin under the ceiling; with tilt one end of it has come down. 30 triangles."""
    def draw(m, h=None):
        with m.at(x, -out, z - .03, turn=turn, lean=tilt):
            box(m, "gloss", (-long / 2, -.05, -.035), (long / 2, .05, .01), bevel=0, tint="white")
            rod(m, "lamp", (-long / 2 + .04, 0, -.06), (long / 2 - .04, 0, -.06), .018, 6, end="none", tint=glow)
    return draw
